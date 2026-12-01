import asyncio
import json
import re
from urllib.parse import urlparse, parse_qs
from playwright.async_api import async_playwright

BASE = "https://www.wibly.shop"
LANDING = "https://www.wibly.shop/es?pageCode=accesorios-para-auto&countryCode=MX&channelNo=AT1"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

async def scroll_bounded(page):
    await page.evaluate("""async () => {
        const delay = ms => new Promise(r => setTimeout(r, ms));
        const total = Math.min(document.body.scrollHeight || 0, 12000);
        for (let y = 0; y <= total; y += 800) {
            window.scrollTo(0, y);
            await delay(120);
        }
        window.scrollTo(0, 0);
    }""")
    await page.wait_for_timeout(800)

async def audit_page(page, url, label, viewport, do_scroll=True):
    print(f"Probing {label}: {url}", flush=True)
    await page.set_viewport_size(viewport)
    console_msgs, page_errors, failed_reqs, bad_resps = [], [], [], []

    def on_console(msg):
        if msg.type in ("error", "warning"):
            console_msgs.append({"type": msg.type, "text": msg.text[:240]})
    def on_pageerror(err):
        page_errors.append(str(err)[:240])
    def on_req_failed(req):
        failed_reqs.append({"url": req.url[:200], "type": req.resource_type, "err": str(req.failure)[:120]})
    def on_resp(resp):
        if resp.status >= 400:
            bad_resps.append({"url": resp.url[:200], "status": resp.status, "type": resp.request.resource_type})

    page.on("console", on_console)
    page.on("pageerror", on_pageerror)
    page.on("requestfailed", on_req_failed)
    page.on("response", on_resp)

    resp = await page.goto(url, wait_until="domcontentloaded", timeout=20000)
    try:
        await page.wait_for_load_state("networkidle", timeout=4000)
    except Exception:
        pass
    await page.wait_for_timeout(600)

    if do_scroll:
        await scroll_bounded(page)

    data = await page.evaluate("""() => {
        const imgs = Array.from(document.querySelectorAll('img'));
        const brokenImgs = imgs.filter(i => !i.complete || i.naturalWidth === 0).map(i => {
            const rect = i.getBoundingClientRect();
            const style = getComputedStyle(i);
            return {
                src: (i.currentSrc || i.getAttribute('src') || '').slice(0, 220),
                alt: (i.alt || '').slice(0, 80),
                loading: i.getAttribute('loading'),
                visible: style.display !== 'none' && style.visibility !== 'hidden' && rect.width > 0 && rect.height > 0,
                w: Math.round(rect.width),
                h: Math.round(rect.height),
            };
        });
        const missingAlt = imgs.filter(i => !i.hasAttribute('alt') || i.getAttribute('alt').trim() === '').length;
        const links = Array.from(document.querySelectorAll('a[href]')).map(a => ({
            text: (a.innerText || a.getAttribute('aria-label') || '').trim().slice(0, 80),
            href: a.getAttribute('href'),
            abs: a.href,
        }));
        const navLinks = Array.from(document.querySelectorAll('header a, nav a')).map(a => {
            const r = a.getBoundingClientRect();
            return {
                text: (a.innerText || '').trim(),
                href: a.getAttribute('href'),
                right: Math.round(r.right),
                vw: window.innerWidth,
                clippedRight: r.right > window.innerWidth + 1,
            };
        }).filter(x => x.text);
        const hreflangs = Array.from(document.querySelectorAll('link[rel="alternate"][hreflang]')).map(l => ({
            lang: l.getAttribute('hreflang'),
            href: l.getAttribute('href'),
        }));
        const navTiming = performance.getEntriesByType('navigation')[0];
        const paints = performance.getEntriesByType('paint').map(p => ({name: p.name, startTime: Math.round(p.startTime)}));
        const bodyText = (document.body?.innerText || '').trim();
        const prices = Array.from(new Set(bodyText.match(/(?:MX\\$|\\$|USD|MXN)\\s?[\\d,.]+/g) || [])).slice(0, 15);
        return {
            title: document.title,
            finalUrl: location.href,
            htmlLang: document.documentElement.lang || null,
            metaDesc: document.querySelector('meta[name="description"]')?.content || null,
            canonical: document.querySelector('link[rel="canonical"]')?.href || null,
            hreflangs,
            h1s: Array.from(document.querySelectorAll('h1')).map(h => (h.innerText || '').trim().slice(0, 100)),
            hOverflow: document.documentElement.scrollWidth > document.documentElement.clientWidth,
            scrollWidth: document.documentElement.scrollWidth,
            clientWidth: document.documentElement.clientWidth,
            imgTotal: imgs.length,
            brokenImgs,
            missingAltCount: missingAlt,
            linksCount: links.length,
            links,
            navLinks,
            prices,
            ttfbMs: navTiming ? Math.round(navTiming.responseStart - navTiming.requestStart) : null,
            loadEventMs: navTiming ? Math.round(navTiming.loadEventEnd) : null,
            paints,
            bodyTextLen: bodyText.length,
        };
    }""")

    page.remove_listener("console", on_console)
    page.remove_listener("pageerror", on_pageerror)
    page.remove_listener("requestfailed", on_req_failed)
    page.remove_listener("response", on_resp)

    return {
        "label": label,
        "requestedUrl": url,
        "status": resp.status if resp else None,
        "viewport": viewport,
        "console_errors": [c for c in console_msgs if c["type"] == "error"],
        "page_errors": page_errors,
        "failed_requests": failed_reqs,
        "bad_responses": bad_resps,
        **data,
    }

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path=CHROME, headless=True)
        context = await browser.new_context(locale="es-MX")
        page = await context.new_page()

        landing_desktop = await audit_page(page, LANDING, "landing_desktop", {"width": 1440, "height": 900})
        await page.screenshot(path="/tmp/wibly_audit_desktop.png", full_page=False)

        landing_mobile = await audit_page(page, LANDING, "landing_mobile", {"width": 390, "height": 844})
        await page.screenshot(path="/tmp/wibly_audit_mobile.png", full_page=False)

        seen = set()
        internal_links = []
        for l in landing_desktop["links"]:
            u = l["abs"]
            parsed = urlparse(u)
            if parsed.netloc.endswith("wibly.shop") and u not in seen:
                seen.add(u)
                internal_links.append(l)

        non_prod = [l for l in internal_links if not re.search(r"/products/\d+$", urlparse(l["abs"]).path)]
        prod = [l for l in internal_links if re.search(r"/products/\d+$", urlparse(l["abs"]).path)]

        print(f"Found {len(internal_links)} unique internal links: {len(non_prod)} non-prod, {len(prod)} prod", flush=True)

        targets = [(l["abs"], f"func:{l['href']}") for l in non_prod] + [(l["abs"], f"prod:{l['href']}") for l in prod[:5]]
        subpages = []
        for u, lbl in targets:
            try:
                res = await asyncio.wait_for(audit_page(page, u, lbl, {"width": 1440, "height": 900}), timeout=35)
                res.pop("links", None)
                subpages.append(res)
            except Exception as e:
                subpages.append({"label": lbl, "requestedUrl": u, "error": str(e)[:200]})

        # Mobile audit on 1st product and /es/cart
        mobile_subpages = []
        for u, lbl in [(prod[0]["abs"], "mobile_prod"), (f"{BASE}/es/cart", "mobile_cart")]:
            try:
                res = await asyncio.wait_for(audit_page(page, u, lbl, {"width": 390, "height": 844}), timeout=35)
                res.pop("links", None)
                mobile_subpages.append(res)
            except Exception as e:
                mobile_subpages.append({"label": lbl, "requestedUrl": u, "error": str(e)[:200]})

        # E2E flow with short explicit timeouts
        print("Probing E2E flow...", flush=True)
        await context.clear_cookies()
        await page.set_viewport_size({"width": 1440, "height": 900})
        await page.goto(LANDING, wait_until="domcontentloaded", timeout=20000)
        await page.wait_for_timeout(1200)
        flow_events = []
        def on_flow_resp(resp):
            if "/api/" in resp.url or resp.status >= 400:
                flow_events.append({"url": resp.url[:200], "status": resp.status, "method": resp.request.method})
        page.on("response", on_flow_resp)

        e2e = {"landingUrl": page.url}
        first_prod = page.locator("a[href*='/products/']").first
        if await first_prod.count() > 0:
            e2e["clickedHref"] = await first_prod.get_attribute("href")
            await first_prod.click(timeout=8000)
            try:
                await page.wait_for_url("**/products/**", timeout=8000)
            except Exception:
                pass
            await page.wait_for_timeout(1200)
            e2e["afterProductClickUrl"] = page.url
            e2e["productQueryParams"] = parse_qs(urlparse(page.url).query)
            e2e["cookiesAfterProductClick"] = [{"name": c["name"], "value": c["value"][:40]} for c in await context.cookies()]
            await page.screenshot(path="/tmp/wibly_audit_product.png", full_page=False)

            e2e["productButtons"] = await page.evaluate("""() => Array.from(document.querySelectorAll('button')).map(b => ({text: (b.innerText || '').trim(), disabled: b.disabled})).filter(b => b.text)""")
            add_btn = page.locator("button:has-text('Agregar'), button:has-text('Añadir'), button:has-text('Add'), button:has-text('Comprar')").first
            if await add_btn.count() > 0:
                e2e["addBtnText"] = (await add_btn.inner_text()).strip()
                await add_btn.click(timeout=5000)
                await page.wait_for_timeout(1800)
                e2e["afterAddClickUrl"] = page.url
                e2e["bodyAfterAddSample"] = await page.evaluate("() => (document.body.innerText || '').slice(0, 500)")

            cart_link = page.locator("a[href*='/cart']").first
            if await cart_link.count() > 0:
                await cart_link.click(timeout=5000)
                await page.wait_for_timeout(1500)
                e2e["cartUrl"] = page.url
                e2e["cartQueryParams"] = parse_qs(urlparse(page.url).query)
                e2e["cartBodySample"] = await page.evaluate("() => (document.body.innerText || '').slice(0, 500)")
                await page.screenshot(path="/tmp/wibly_audit_cart.png", full_page=False)

        # Search bar test
        print("Probing search bar...", flush=True)
        await page.goto(LANDING, wait_until="domcontentloaded", timeout=20000)
        await page.wait_for_timeout(1000)
        search_input = page.locator("input[placeholder*='Search']:visible, input[type='search']:visible, header input:visible").first
        search_test = {}
        if await search_input.count() > 0:
            search_test["placeholder"] = await search_input.get_attribute("placeholder")
            await search_input.fill("auto")
            await search_input.press("Enter")
            await page.wait_for_timeout(1800)
            search_test["urlAfterSearch"] = page.url
            search_test["queryParamsAfterSearch"] = parse_qs(urlparse(page.url).query)

        # Broken img direct check with curl/fetch in python? Let's collect unique broken URLs
        broken_urls = set()
        for b in landing_desktop["brokenImgs"] + landing_mobile["brokenImgs"]:
            if b["src"]:
                broken_urls.add(b["src"])
        for s in subpages + mobile_subpages:
            for b in s.get("brokenImgs", []):
                if b["src"]:
                    broken_urls.add(b["src"])

        await browser.close()

        result = {
            "landing_desktop": {k: v for k, v in landing_desktop.items() if k != "links"},
            "landing_mobile": {k: v for k, v in landing_mobile.items() if k != "links"},
            "all_internal_links_count": len(internal_links),
            "non_prod_links": [{"href": l["href"], "text": l["text"]} for l in non_prod],
            "prod_links_count": len(prod),
            "subpages": subpages,
            "mobile_subpages": mobile_subpages,
            "e2e": e2e,
            "flow_events": flow_events,
            "search_test": search_test,
            "unique_broken_img_urls": sorted(broken_urls),
        }
        with open("/tmp/wibly_deep_probe.json", "w") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        print("DEEP PROBE DONE", flush=True)

asyncio.run(main())

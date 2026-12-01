import json
from playwright.sync_api import sync_playwright

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
LANDING = "https://www.wibly.shop/es?pageCode=accesorios-para-auto&countryCode=MX&channelNo=AT1"

res = {}
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=CHROME, headless=True)
    ctx = browser.new_context(viewport={"width": 1440, "height": 900})
    page = ctx.new_page()

    # 1. Landing landmarks & promos
    page.goto(LANDING, wait_until="domcontentloaded", timeout=30000)
    page.wait_for_timeout(2500)
    res["landmarks_landing"] = page.evaluate("""() => ({
        header: document.querySelectorAll('header').length,
        nav: document.querySelectorAll('nav').length,
        main: document.querySelectorAll('main').length,
        footer: document.querySelectorAll('footer').length,
        h1: document.querySelectorAll('h1').length,
        bodyTop: document.body.innerText.slice(0, 600)
    })""")

    # 2. PDP 573 full analysis (landmarks, sections, ATC, variants, shipping, reviews)
    page.goto("https://www.wibly.shop/es/products/573", wait_until="domcontentloaded", timeout=30000)
    page.wait_for_timeout(2500)
    res["pdp573_landmarks"] = page.evaluate("""() => ({
        header: document.querySelectorAll('header').length,
        nav: document.querySelectorAll('nav').length,
        main: document.querySelectorAll('main').length,
        footer: document.querySelectorAll('footer').length,
        h1: document.querySelector('h1')?.innerText?.trim(),
        h2s: Array.from(document.querySelectorAll('h2')).map(h => h.innerText.trim()),
        h3s: Array.from(document.querySelectorAll('h3')).map(h => h.innerText.trim()),
        text: document.body.innerText
    })""")

    net_atc = []
    page.on("response", lambda r: net_atc.append({"url": r.url, "status": r.status, "method": r.request.method}) if "/api/" in r.url and "mon.wibly.shop" not in r.url else None)
    cart_before = page.locator("a[href*='/cart'], button[aria-label*='Cart' i]").first.inner_text()
    page.locator("button:has-text('Añadir al Carrito')").first.click()
    page.wait_for_timeout(2500)
    cart_after = page.locator("a[href*='/cart'], button[aria-label*='Cart' i]").first.inner_text()
    res["atc_check"] = {
        "cart_before": cart_before.strip(),
        "cart_after": cart_after.strip(),
        "url_after": page.url,
        "hasModalOrDrawer": page.evaluate("() => !!document.querySelector('[role=\"dialog\"], [data-state=\"open\"]')"),
        "bodyTopAfter": page.evaluate("() => document.body.innerText.slice(0, 400)"),
        "net_atc": net_atc
    }

    # 3. Cart page & quantity '+' test (using page.locator('button') visible)
    net_cart = []
    def on_resp(r):
        if "/api/" in r.url and "mon.wibly.shop" not in r.url:
            try:
                body = r.text()[:400]
            except Exception:
                body = ""
            net_cart.append({"url": r.url, "status": r.status, "method": r.request.method, "body": body})
    page.on("response", on_resp)

    page.goto("https://www.wibly.shop/es/cart", wait_until="domcontentloaded", timeout=30000)
    page.wait_for_timeout(3500)

    btns = page.evaluate("""() => Array.from(document.querySelectorAll('button')).map((b, i) => ({
        i, text: (b.innerText||'').replace(/\\s+/g,' ').trim(), disabled: b.disabled,
        aria: b.getAttribute('aria-label'), w: Math.round(b.getBoundingClientRect().width),
        h: Math.round(b.getBoundingClientRect().height), top: Math.round(b.getBoundingClientRect().top),
        hasPlusSvg: b.innerHTML.includes('M5 12h14') || b.innerHTML.includes('plus') || b.innerHTML.includes('M12 5v14')
    }))""")
    cart_before_txt = page.evaluate("() => document.body.innerText.replace(/\\s+/g, ' ').trim()")

    # Locate the '+' button (the button immediately after the disabled '-' button or with plus SVG)
    plus_idx = None
    for b in btns:
        if b["hasPlusSvg"]:
            plus_idx = b["i"]
            break
    if plus_idx is None:
        # fallback: button right after disabled qty '-' button (top > 100)
        for idx, b in enumerate(btns):
            if b["disabled"] and b["top"] > 100 and idx + 1 < len(btns):
                plus_idx = btns[idx + 1]["i"]
                break

    snapshots = []
    if plus_idx is not None:
        page.locator("button").nth(plus_idx).click()
        for sec in [0.5, 2.0, 4.5, 7.0]:
            page.wait_for_timeout(500 if sec == 0.5 else 2000)
            txt = page.evaluate("() => document.body.innerText.replace(/\\s+/g, ' ').trim()")
            pay_btn = page.locator("button:has-text('Pagar')")
            snapshots.append({
                "after_s": sec,
                "pay_disabled": pay_btn.is_disabled() if pay_btn.count() else None,
                "snippet": txt[:600]
            })

    res["cart_qty_test"] = {
        "btns": btns,
        "plus_idx": plus_idx,
        "cart_before": cart_before_txt[:600],
        "snapshots": snapshots,
        "net_cart": net_cart
    }

    # 4. Checkout page (click Pagar if enabled, do NOT submit)
    pay_btn = page.locator("button:has-text('Pagar')")
    if pay_btn.count() and not pay_btn.is_disabled():
        pay_btn.click()
        page.wait_for_timeout(4000)
        page.screenshot(path="/tmp/wibly_checkout_desktop.png")
        res["checkout_page"] = {
            "url": page.url,
            "fields": page.evaluate("""() => Array.from(document.querySelectorAll('input, select, textarea')).map(el => ({
                tag: el.tagName, type: el.type, name: el.name, placeholder: el.placeholder,
                aria: el.getAttribute('aria-label'), autocomplete: el.getAttribute('autocomplete'),
                inputmode: el.getAttribute('inputmode'),
                visible: el.getBoundingClientRect().width > 0
            }))"""),
            "textSnippet": page.evaluate("() => document.body.innerText.replace(/\\s+/g, ' ').trim().slice(0, 2000)")
        }

    # 5. PDP 569 reviews, ratings, description, shipping
    page.goto("https://www.wibly.shop/es/products/569", wait_until="domcontentloaded", timeout=30000)
    page.wait_for_timeout(2000)
    res["pdp569_check"] = page.evaluate("""() => {
        const text = document.body.innerText || '';
        const idx = text.search(/reseña|opiniones|reviews|calificaci|valoraci/i);
        return {
            topSnippet: text.slice(0, 900),
            reviewsSnippet: idx >= 0 ? text.slice(idx, idx + 1500) : 'NO_REVIEWS_SECTION',
            hasJsonLd: document.querySelectorAll('script[type="application/ld+json"]').length
        };
    }""")

    # 6. PLP /es/products?category=648
    page.goto("https://www.wibly.shop/es/products?category=648", wait_until="domcontentloaded", timeout=30000)
    page.wait_for_timeout(2000)
    res["plp648_check"] = page.evaluate("""() => ({
        cards: document.querySelectorAll('a[href*="/products/"]').length,
        hasSort: !!document.querySelector('select, [role="combobox"], [aria-label*="Sort" i]'),
        hasFilter: document.querySelectorAll('input[type="checkbox"], input[type="radio"]').length,
        snippet: document.body.innerText.replace(/\\s+/g, ' ').trim().slice(0, 600)
    })""")

    browser.close()

with open("/tmp/wibly_ecom_verify.json", "w") as f:
    json.dump(res, f, ensure_ascii=False, indent=2)
print("SAVED_OK")

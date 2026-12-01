import json
from playwright.sync_api import sync_playwright

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
LANDING = "https://www.wibly.shop/es?pageCode=accesorios-para-auto&countryCode=MX&channelNo=AT1"

res = {}
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=CHROME, headless=True)
    ctx = browser.new_context(viewport={"width": 1440, "height": 900})
    page = ctx.new_page()

    apis = []
    def on_resp(r):
        if "/api/" in r.url and "mon.wibly.shop" not in r.url:
            try:
                body = r.text()[:400]
            except Exception:
                body = ""
            apis.append({"url": r.url, "status": r.status, "method": r.request.method, "body": body})
    page.on("response", on_resp)

    page.goto(LANDING, wait_until="load", timeout=45000)
    page.wait_for_timeout(3000)
    res["cookies_landing"] = [{"name": c["name"], "value": c["value"]} for c in ctx.cookies()]

    # Click product 573 from landing
    page.locator("a[href*='/products/573']").first.click()
    page.wait_for_load_state("load")
    page.wait_for_timeout(3000)

    # Click Añadir al Carrito and watch POST /api/order/cart
    page.locator("button:has-text('Añadir al Carrito')").first.click()
    page.wait_for_timeout(3500)
    res["after_atc_url"] = page.url
    res["after_atc_toast"] = page.evaluate("() => document.body.innerText.slice(0, 300)")

    # Navigate via Cart icon click
    page.locator("a[href*='/cart'], button[aria-label*='Cart' i]").first.click()
    page.wait_for_timeout(4000)
    res["cart_url"] = page.url
    res["cart_initial"] = page.evaluate("() => (document.querySelector('main') || document.body).innerText.replace(/\\s+/g,' ').trim()")

    # Find '+' button inside cart item row
    btns = page.evaluate("""() => Array.from(document.querySelectorAll('main button')).map((b, i) => ({
        i, text: (b.innerText||'').trim(), disabled: b.disabled, w: Math.round(b.getBoundingClientRect().width), h: Math.round(b.getBoundingClientRect().height)
    }))""")
    res["cart_btns"] = btns
    if len(btns) >= 3:
        page.locator("main button").nth(2).click()
        snaps = []
        for s in [0.5, 2.0, 5.0, 10.0]:
            page.wait_for_timeout(500 if s == 0.5 else (1500 if s == 2.0 else (3000 if s == 5.0 else 5000)))
            pay = page.locator("button:has-text('Pagar')")
            snaps.append({
                "s": s,
                "pay_disabled": pay.is_disabled() if pay.count() else None,
                "text": page.evaluate("() => (document.querySelector('main') || document.body).innerText.replace(/\\s+/g,' ').trim()")
            })
        res["cart_plus_snaps"] = snaps

    pay = page.locator("button:has-text('Pagar')")
    if pay.count() and not pay.is_disabled():
        pay.click()
        page.wait_for_timeout(4500)
        page.screenshot(path="/tmp/wibly_checkout_desktop.png")
        res["checkout"] = {
            "url": page.url,
            "fields": page.evaluate("""() => Array.from(document.querySelectorAll('input, select, textarea')).map(el => ({
                tag: el.tagName, type: el.type, name: el.name, placeholder: el.placeholder,
                autocomplete: el.getAttribute('autocomplete'), inputmode: el.getAttribute('inputmode'),
                visible: el.getBoundingClientRect().width > 0
            }))"""),
            "text": page.evaluate("() => (document.querySelector('main') || document.body).innerText.replace(/\\s+/g,' ').trim().slice(0, 1800)")
        }

    res["apis"] = apis
    browser.close()

with open("/tmp/wibly_cart_checkout_deep.json", "w") as f:
    json.dump(res, f, ensure_ascii=False, indent=2)
print("OK")

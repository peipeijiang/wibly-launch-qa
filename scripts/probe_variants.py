import json
from playwright.sync_api import sync_playwright

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
LANDING = "https://www.wibly.shop/es?pageCode=accesorios-para-auto&countryCode=MX&channelNo=AT1"

res = {}
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=CHROME, headless=True)
    ctx = browser.new_context(viewport={"width": 1440, "height": 900})
    page = ctx.new_page()

    page.goto(LANDING, wait_until="domcontentloaded", timeout=45000)
    page.wait_for_timeout(2000)

    # Check landing sections & category/promo presentation + product ratings/counts
    res["landing_sections"] = page.evaluate("""() => {
        const h2s = Array.from(document.querySelectorAll('h2')).map(h => h.innerText.trim());
        const cards = Array.from(document.querySelectorAll('a[href*="/products/"]')).map(a => (a.innerText||'').replace(/\\s+/g,' ').trim()).filter(Boolean);
        return { h2s, sampleCards: cards.slice(0, 10) };
    }""")

    # Visit PDP 573 and inspect active main image + thumbnail src + after clicking variant 2
    page.goto("https://www.wibly.shop/es/products/573", wait_until="domcontentloaded", timeout=45000)
    page.wait_for_timeout(2000)

    def get_gallery_state():
        return page.evaluate("""() => {
            const imgs = Array.from(document.querySelectorAll('main img')).map(img => {
                const r = img.getBoundingClientRect();
                return {
                    src: img.getAttribute('src'),
                    alt: img.getAttribute('alt'),
                    w: Math.round(r.width), h: Math.round(r.height),
                    x: Math.round(r.x), y: Math.round(r.y),
                    nw: img.naturalWidth
                };
            });
            const counter = Array.from(document.querySelectorAll('main *')).find(el => el.children.length === 0 && /^\\d+\\s*\\/\\s*\\d+$/.test((el.innerText||'').trim()));
            const price = Array.from(document.querySelectorAll('main *')).find(el => el.children.length === 0 && /MXN\\$|\\$\\d/.test((el.innerText||'').trim()));
            return {
                counter: counter ? counter.innerText.trim() : null,
                price: price ? price.innerText.trim() : null,
                visibleLargeImgs: imgs.filter(i => i.w > 300 && i.x >= 0 && i.x < 900),
                allThumbs: imgs.filter(i => i.w > 20 && i.w <= 120)
            };
        }""")

    before_573 = get_gallery_state()
    v2 = page.locator("button:has-text('Modelo Mejorado con Malla Grande')").first
    v2.click()
    page.wait_for_timeout(1500)
    after_573 = get_gallery_state()
    page.screenshot(path="/tmp/wibly_pdp573_v2.png")

    res["pdp573_variant_switch"] = {"before": before_573, "after": after_573}

    # Check PDP 575 (8 variants) and PDP 569 (15 variants)
    page.goto("https://www.wibly.shop/es/products/575", wait_until="domcontentloaded", timeout=45000)
    page.wait_for_timeout(2000)
    before_575 = get_gallery_state()
    page.locator("button:has-text('Gancho de aleación de ante【Gris】')").first.click()
    page.wait_for_timeout(1200)
    after_575 = get_gallery_state()
    res["pdp575_variant_switch"] = {"before": before_575, "after": after_575}

    browser.close()

with open("/tmp/wibly_variant_check.json", "w") as f:
    json.dump(res, f, ensure_ascii=False, indent=2)
print("OK")

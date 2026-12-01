# Wibly Pre-Launch QA & E-Commerce UX Audit Report

**Audit Date:** 2026-12-01  
**Target URL:** `https://www.wibly.shop/es?pageCode=accesorios-para-auto&countryCode=MX&channelNo=AT1`  
**Scope:** Landing Page, 1st-level functional & category subpages (`/es`, `/es/cart`, `/es/orders`, `/es/help`, `/es/shipping`, `/es/terms`, `/es/privacy`, `/es/returns`, `/es/products?category=*`), sampled PDPs (`/es/products/{573,569,553,575,559}`), Search, Add-to-Cart, Server Quote, COD Address Modal, and Checkout (stopping before order submission).  
**Viewports:** Desktop `1440×900`, Mobile `390×844` (Chromium / Playwright).  
**Methodologies Applied:** `gstack` (`qa-only`, `design-review`), `addyosmani/agent-skills` (`shipping-and-launch`, `accessibility-engineering`, `performance-optimization`), `llizell/pdp-audit`, `lgboim/ux-builder` (Baymard / WCAG 2.2), and `checkout-page/ecommerce-skills`.

---

## 1. Executive Summary

Black-box probing and e-commerce UX evaluation identified **9 actionable engineering & UX issues** across 4 areas:

1. **Attribution & Region Context Loss (Critical):** Internal navigation drops `countryCode=MX` and `channelNo=AT1` from URLs. Cold-opening PDPs or PLPs without cookies falls back to `USD` (`$9.00`) or `JPY` (`¥3,193`) and triggers `GET /api/promotion/shipping/country/JP` returning business `code: 500 (SHIPPING_CONFIG_ERROR)`.
2. **Cart Server Quote & Rendering Defects (Critical):** Updating quantity in `/es/cart` has an async lag before Server Quote refreshes, locks `Pagar` with `"Updating server quote..."` (stalling completely when Region Context falls back to `JP`), fails to render item thumbnails via `/img-proxy/img/ibank/...` (`naturalWidth=0`), and uses `32×32px` stepper buttons without `aria-label`.
3. **PDP Variant & Scroll Friction (High):** On PID `573`, switching to the larger size variant (`105x51 cm`) fails to update the main gallery image (`1 / 5`) and mislabels size options under `Color`. On PID `569`, 15 variants (`3 types × 5 colors`) are flattened into one grid. Long PDPs (`15277px` desktop / `7620px` mobile, 9 screens) lack a sticky price/ATC bar, and mobile `Añadir al Carrito` is below the fold (`y=1299px`).
4. **Performance, Checkout UX, Localization & SEO (High/Medium):** 67 of 195 checked images exceed `500 KB` (47 exceed `2 MB`, max `8.38 MB` PNG), causing `2768ms` desktop FCP and undecoded thumbnails. Checkout exposes an always-visible coupon box (`Ingresa el código`) and a broken PayPal icon; desktop nav overflows `1440px`; `/es` retains English labels and full English support/legal pages; `http://` is used in `Link` `hreflang` headers; landing lacks `<h1>`/`<header>` and PDPs lack breadcrumbs and `application/ld+json`.

---

## 2. Colleague Feedback Triage & Detection Boundary

| Colleague Feedback | Classification | Verification Result | Overlap & Handling |
| :--- | :--- | :--- | :--- |
| 1. 多型号另一个尺寸没有图片示例 | **Objective Bug** | **Confirmed on PID `573`:** clicking `Modelo Mejorado con Malla Grande (105x51 cm)` keeps gallery at `ba44b2b3...jpg` (`1 / 5`); `Color` label is also wrong for size. Variant thumbnails also fail decode (`nw=0`) under heavy image load. | Tracked in Ticket #4 (PDP Variants & Gallery Sync). |
| 2. 多类型产品到最下面看不到价格了，需要重新划上去 | **Objective Bug** | **Confirmed on PID `573`, `569`, `575`:** `priceVisibleAfterScroll=False` at bottom; only `73–77px` search header is sticky; mobile ATC is below fold (`1299px`) across 9-screen scroll. | Tracked in Ticket #5 (Sticky Buy Bar & Mobile ATC). |
| 3. 购物车价格一直不变 | **Objective Bug (Conditional)** | **Root-caused:** In valid MX sessions, `+` calls `PUT /api/order/cart/1029` + `POST /api/order/orders/checkout` and updates after `~1.5–2s`. However, `0.5–1.5s` async lag has no optimistic update, `Pagar` locks with `"Updating server quote..."`, and missing `country` cookie falls back to `JP` (`code: 500 SHIPPING_CONFIG_ERROR`), freezing quotes. | Tracked in Ticket #3 (Cart Quote & Stepper UX) + Ticket #2 (`JP` fallback). |
| 4. 类别优惠不如之前直观 | **Mixed (UX + Merchandising)** | **Partially confirmed:** Landing has `Los Más Vendidos` (`-40%`) and `Favoritos para tu Carro` (`7 products` in English), but lacks category promo framing, mixes `Save $118.15 (40% OFF)` English copy without `MXN`, uses `>40%` markdowns (`-57%`/`-60%`), and PLP lacks sort/filter controls. | Actionable UX/copy items tracked in Tickets #7 and #9; visual creative direction remains with Design. |
| 5. 图片中国味很重 | **Subjective Aesthetic** | Outside black-box functional/UX defect scope; depends on brand positioning and supplier photography (`1688` source assets observed in API responses). | Documented as **Out of Scope** (Design/Merchandising review note in Spec). |

**Detection Boundary:** URL-only black-box probing verifies runtime DOM state, network responses, asset payloads, layout geometry, and empirical UX heuristics (`pdp-audit`, Baymard, WCAG 2.2). Source-code root causes, CMS catalog completeness, payment gateway live transactions, and brand aesthetic direction require repository/design-team ownership.

---

## 3. Verified Metrics & Evidence Summary

- **Image Payload Audit (`HEAD` on 195 flagged URLs):** `non-200: 0`, `>500 KB: 67`, `>2 MB: 47`, largest `8.38 MB` (`image/png`).
- **Desktop Landing (`1440×900`):** `TTFB=473ms`, `FCP=2768ms`, `brokenAfterScroll=31` (undecoded images), `<header>=0`, `<h1>=0`, nav overflow (`Home & Kitchen` right=`1445px`, `Gifts for her` right=`1573px`).
- **Category / PLP Checks:** `/es/products?category=635|637|642` and cold-loaded `648` rendered `0` cards; `hasSort=False`, `filters=0`.
- **PDP `573` & `569`:** `application/ld+json` count `0`; `breadcrumbs=False`; mobile `390×844` `scrollHeight=7620px` (9.0 viewports), `atcTop=1299px` (`atcAboveFold=False`).
- **Cart & Checkout:** `/img-proxy/img/ibank/O1CN01yNTBz720qiOYfqyfV_!!2222493706901-0-cib.jpg` returns HTTP `200` (`60895 B`, `image/jpeg`) directly yet renders `naturalWidth=0` inside `/es/cart`; stepper buttons `32×32px`; checkout exposes `Ingresa el código` coupon input and broken PayPal icon; COD modal defaults `País` to `Japan` without `autocomplete`/`inputmode`.

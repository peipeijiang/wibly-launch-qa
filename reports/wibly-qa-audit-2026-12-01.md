# Wibly Pre-Launch QA & E-Commerce UX Audit Report

**Audit Date:** 2026-12-01  
**Target URL:** `https://www.wibly.shop/es?pageCode=accesorios-para-auto&countryCode=MX&channelNo=AT1`  
**Scope:** Landing Page, 1st-level functional & category subpages (`/es`, `/es/cart`, `/es/orders`, `/es/help`, `/es/shipping`, `/es/terms`, `/es/privacy`, `/es/returns`, `/es/products?category=*`), sampled PDPs (`/es/products/{573,569,553,575,559}`), Search, Add-to-Cart, Server Quote, COD Address Modal, and Checkout (stopping before order submission).  
**Viewports:** Desktop `1440×900`, Mobile `390×844` (Chromium / Playwright).  
**Methodologies Applied:** `gstack` (`qa-only`, `design-review`), `addyosmani/agent-skills` (`shipping-and-launch`, `accessibility-engineering`, `performance-optimization`), `llizell/pdp-audit`, `lgboim/ux-builder` (Baymard / WCAG 2.2), and `checkout-page/ecommerce-skills`.

---

## 1. Executive Summary

Black-box probing and e-commerce UX evaluation identified **9 actionable engineering & UX issues** (1 Parent Spec + 6 Bugs + 2 Enhancements) across 4 areas:

1. **Attribution & Region Context Loss (Critical — [#2](https://github.com/peipeijiang/wibly-launch-qa/issues/2)):** Internal navigation drops `countryCode=MX` and `channelNo=AT1` from URLs. Cold-opening PDPs or PLPs without cookies falls back to `USD` (`$9.00`) or `JPY` (`¥3,193`) and triggers `GET /api/promotion/shipping/country/JP` returning business `code: 500 (SHIPPING_CONFIG_ERROR)`.
2. **Cart Server Quote & Rendering Defects (Critical — [#3](https://github.com/peipeijiang/wibly-launch-qa/issues/3)):** Updating quantity in `/es/cart` has an async lag before `Server Quote` refreshes, locks `Pagar` with `"Updating server quote..."` (stalling completely when `Region Context` falls back to `JP`), fails to render item thumbnails via `/img-proxy/img/ibank/...` (`naturalWidth=0`), and uses `32×32px` stepper buttons without `aria-label`.
3. **PDP Variant & Scroll Friction (High — [#4](https://github.com/peipeijiang/wibly-launch-qa/issues/4), [#5](https://github.com/peipeijiang/wibly-launch-qa/issues/5)):** On PID `573`, switching to the larger size variant (`105x51 cm`) fails to update the main gallery image (`1 / 5`) and mislabels size options under `Color`. On PID `569`, 15 variants (`3 types × 5 colors`) are flattened into one grid. Long PDPs (`15277px` desktop / `7620px` mobile, 9 screens) lack a sticky price/ATC bar, and mobile `Añadir al Carrito` is below the fold (`y=1299px`).
4. **Performance, Checkout UX, Localization & SEO (High/Medium — [#6](https://github.com/peipeijiang/wibly-launch-qa/issues/6)–[#9](https://github.com/peipeijiang/wibly-launch-qa/issues/9)):** 67 of 195 checked images exceed `500 KB` (47 exceed `2 MB`, max `8.38 MB` PNG), causing `2768ms` desktop FCP and undecoded thumbnails. Checkout exposes an always-visible coupon box (`Ingresa el código`), a broken PayPal icon, and lacks cards/OXXO; desktop nav overflows `1440px`; `/es` retains English labels and full-English support/legal pages; `http://` is used in `Link` `hreflang` headers; landing lacks `<h1>`/`<header>` and PDPs lack breadcrumbs and `application/ld+json`.

---

## 2. E-Commerce Logic Audit Breakdown (By Funnel & Rule Reference)

### 2.1 Storefront Architecture, Categories & Promotions (`store-audit` / `discounts` / `ux-builder` Part 9–11, 16)

- **PLP 列表页缺少排序与筛选（`ux-builder` Part 9 — [#7](https://github.com/peipeijiang/wibly-launch-qa/issues/7)）：** 访问 `/es/products?category=648` 时，`select`/`combobox` 数量为 `0`、`checkbox`/`radio` 筛选器为 `0`，既不能按价格/销量排序，也不能按属性筛选；此外直接访问部分分类（`635` / `637` / `642`，以及冷启动下的 `648`）返回 `0` 个商品卡片。
- **顶部导航 1440px 溢出（`ux-builder` Part 10 — [#7](https://github.com/peipeijiang/wibly-launch-qa/issues/7)）：** 桌面端 `1440×900` 视口下，顶部英文类目导航向右溢出裁切（`Home & Kitchen` `right=1445px`，`Gifts for her` `right=1573px`）。
- **折扣文案、深度与货币符号不一致（`discounts` Step 3–6 / `pdp-audit` P2 — [#9](https://github.com/peipeijiang/wibly-launch-qa/issues/9)）：**
  - 落地页头部商品普遍标出 `−57%`、`−60%` 折扣（`discounts` 规则指出：非知名品牌折扣 `>40%` 尤其达到 `60%` 时，买家容易质疑质量并降低信任）。
  - MX 模式下详情页显示 `MXN$177.23` / `MXN$295.38`，但下方省钱标签写成 `Save $118.15 (40% OFF)`（既残留英文，又丢掉了 `MXN` 前缀，且小数尾数 `.15` 未规整）。
- **优惠与类目展示清晰度不足（[#7](https://github.com/peipeijiang/wibly-launch-qa/issues/7) + [#9](https://github.com/peipeijiang/wibly-launch-qa/issues/9)）：** 当前落地页 `h2` 只有 `Los Más Vendidos` 和 `Favoritos para tu Carro`，缺少全站或分品类的活动/满减/促销说明区；类目卡片仍混用英文计数（`7 products` / `16 products`），顶部导航全部为英文。
- **语义地标缺失（`ux-builder` Part 16 — [#9](https://github.com/peipeijiang/wibly-launch-qa/issues/9)）：** 落地页 `header=0`、`h1=0`；详情页 `header=0`、`nav=0`；HTTP `Link` `hreflang` 使用 `http://` 而非 `https://`。

### 2.2 Product Detail Page — PDP (`pdp-audit` / `ecommerce-product-page` / `ecommerce-reviews`)

- **[Critical] `B5` / `M2` 移动端首屏无加购按钮，长页滚动丢失价格与 CTA（[#5](https://github.com/peipeijiang/wibly-launch-qa/issues/5)）：**
  - 在 `390×844` 手机端，主图与标题已占满首屏（`h1Bottom=751px`），`Añadir al Carrito` 位于 `y=1299px`（`atcAboveFold=false`），价格框也在首屏折叠边缘。
  - 详情页总高在桌面端达 `15277px`（~17 屏）、手机端 `7620px`（~9 屏），但页面 `sticky` 元素只有顶部的空白/搜索栏（`73–77px`），既没有底部 Sticky 价格 + 购买栏，也没有桌面端右侧粘性 `Buy Box`，滑到底部后（`priceVisibleAfterScroll=False`）必须滑回顶部才能看价或下单。
- **[Critical] `G10` / `V4` 尺寸变体切换不联动主图，且属性分组混乱（[#4](https://github.com/peipeijiang/wibly-launch-qa/issues/4)）：**
  - 在 PID `573` 中，两个尺寸规格（`90x46x26 cm` 与 `105x51 cm`）被错误归在 `Color` 标签下；点击第二个尺寸 `Modelo Mejorado con Malla Grande (105x51 cm)` 后，左侧主图（`ba44b2b3...jpg`）和计数器（`1 / 5`）完全没有切换，大尺寸只在小按钮上有一个缩略图标。
  - 在 PID `569` 中，15 个规格（`3 款式 × 5 颜色`）全部平铺在一个网格里，违反 `ecommerce-product-page` 第 4 条（超过 5 个选项应拆分为先选款式、再选颜色的分步选择）。多图负载下变体缩略图大面积出现 `naturalWidth=0`。
- **[High] `B2` / `B1` 加购反馈弱 & CTA 视觉层级冲突（[#5](https://github.com/peipeijiang/wibly-launch-qa/issues/5)）：**
  - 点击 `Añadir al Carrito` 后停留在当前页，没有弹出购物车抽屉（`hasModalOrDrawer=false`），仅顶部闪现瞬态 toast `"Agregado al Carrito"` 并更新右上角角标。
  - `Buy Box` 中 `Añadir al Carrito`（橙色）、`Pago contra entrega`（描边）、`Pagar con PayPal`（整行亮黄色）等宽堆叠，`PayPal` 视觉权重与主 CTA 竞争。
- **[High] `S7` 冷启动国家兜底错误指向 Japan，触发接口 500（[#2](https://github.com/peipeijiang/wibly-launch-qa/issues/2)）：**
  - 无落地页 Cookie 直接打开 `/es/products/573` 或 `/es/products/569` 时，页面退化为 `USD $9.00` 或 `JPY ¥3,193`，并请求 `GET /api/promotion/shipping/country/JP`，接口返回 `{"code":500,"message":"SHIPPING_CONFIG_ERROR"}`。
  - 未带 MX Cookie 时点击 `Pago contra entrega` 弹出的 `COD Address Modal` 中，`País` 默认选中 `Japan`，且中英西混排（`Agregar Nueva Dirección` + `We'll use this address...` + `(optional)`）。
- **[High] `T2` / `T5` / `R1–R3` 缺少面包屑、结构化数据与可信评价分布（[#9](https://github.com/peipeijiang/wibly-launch-qa/issues/9)）：**
  - PDP 只有 `← Volver` 按钮，无分类面包屑（广告直达流量无法向上跳转类目）；`application/ld+json` 为 `0`（影响 Google Shopping 抓取）；图片大面积缺 `alt`。
  - 标题旁无评分锚点；评价区只展示全 5 星好评且无总评价数与星级分布柱状图（`ecommerce-reviews` 规则：全 4.9–5.0 无低分与无商家回复反而降低可信度）。

### 2.3 Cart & Checkout Flow (`checkout-ux` / `ux-builder` Part 1–6)

- **购物车价格更新机制精确定位（[#2](https://github.com/peipeijiang/wibly-launch-qa/issues/2) + [#3](https://github.com/peipeijiang/wibly-launch-qa/issues/3)）：**
  - 在带有正常 `country=MX` Cookie 的会话中，点击购物车 `+` 会依次触发 `PUT /api/order/cart/1029` → `GET /api/order/cart` → `POST /api/order/orders/checkout`，约 `1.5–2s` 后数量、运费和总价从 `MXN$177.23` / `Total MXN$310.35` 更新为 `2` / `MXN$354.46` / `Total MXN$561.62`。
  - 探针复现“价格延迟刷新”与 `Updating server quote…` 卡死的原因由三层叠加：① 点击 `+` 后前 `0.5–1.5s` 无乐观 UI 或加载提示，且算价期间锁死 `Pagar` 按钮；② 缺少 `country=MX` Cookie 兜底到 `JP` 时，`shipping/country/JP` 返回 `code: 500 (SHIPPING_CONFIG_ERROR)` 导致报价失败；③ 购物车行内缩略图（`/img-proxy/img/ibank/...`）在浏览器中渲染失败（`naturalWidth=0`），`+/-` 按钮尺寸仅 `32×32px`（低于 WCAG 2.2 / `ux-builder` `44×44px` 最小触控标准）且缺少 `aria-label`。
- **结账页与 COD 地址表单（`checkout-ux` — [#6](https://github.com/peipeijiang/wibly-launch-qa/issues/6)）：**
  - **正向基线：** 支持免登录直接结账（Guest Checkout），商品价、运费与总价在点击支付前全部明示。
  - **待修缺陷：**
    1. 订单摘要下方常驻暴露优惠码输入框（`Ingresa el código`）—— `checkout-ux #6` 与 Baymard 实证表明，常驻优惠码框会诱发没有码的买家跳出结账去搜券，应折叠为文本链接（如 `¿Tienes un código de descuento?`）。
    2. `COD Address Modal` 采用多列并排布局、`Apt, suite, etc. (optional)`（Address Line 2）默认展开、全部字段缺少 `autocomplete` 与移动端 `inputmode="tel"`/`"numeric"`、标签靠 `placeholder` 上浮显示且缺乏必填/选填标识。
    3. 结账页 `Pago` 单选框左侧的 `PayPal` 图标显示残缺/异常，且除 PayPal 外未提供银行卡或墨西哥本地支付方式（如 OXXO）。

---

## 3. Detection Boundary & Out of Scope

- **Detection Boundary:** URL-only black-box probing verifies runtime DOM state, network responses, asset payloads, layout geometry, and empirical UX heuristics (`pdp-audit`, Baymard, WCAG 2.2). Source-code root causes, CMS catalog completeness, payment gateway live transactions, and brand aesthetic direction require repository/design-team ownership.
- **Out of Scope:** Live production order submission (PayPal / COD), internal `wibly.shop` source-code refactoring, and subjective product photography / supplier creative direction (`1688` source assets observed in API responses) routed to Design & Merchandising.

---

## 4. Verified Metrics & Evidence Summary

- **Image Payload Audit (`HEAD` on 195 flagged URLs):** `non-200: 0`, `>500 KB: 67`, `>2 MB: 47`, largest `8.38 MB` (`image/png`) — tracked in [#8](https://github.com/peipeijiang/wibly-launch-qa/issues/8).
- **Desktop Landing (`1440×900`):** `TTFB=473ms`, `FCP=2768ms`, `brokenAfterScroll=31` (undecoded images), `<header>=0`, `<h1>=0`, nav overflow (`Home & Kitchen` right=`1445px`, `Gifts for her` right=`1573px`).
- **Category / PLP Checks:** `/es/products?category=635|637|642` and cold-loaded `648` rendered `0` cards; `hasSort=False`, `filters=0`.
- **PDP `573` & `569`:** `application/ld+json` count `0`; `breadcrumbs=False`; mobile `390×844` `scrollHeight=7620px` (9.0 viewports), `atcTop=1299px` (`atcAboveFold=False`).
- **Cart & Checkout:** `/img-proxy/img/ibank/O1CN01yNTBz720qiOYfqyfV_!!2222493706901-0-cib.jpg` returns HTTP `200` (`60895 B`, `image/jpeg`) directly yet renders `naturalWidth=0` inside `/es/cart`; stepper buttons `32×32px`; checkout exposes `Ingresa el código` coupon input and broken PayPal icon; COD modal defaults `País` to `Japan` without `autocomplete`/`inputmode`.

<div align="center">

[简体中文](README.md) · **English**

<img src="assets/logo.svg" alt="Wibly Sentinel" width="110" />

# Wibly Sentinel

**Pre-launch black-box QA probe suite, e-commerce conversion Spec, and defect handoff hub for Wibly Mexico (`MX` / `AT1` / `es`).**

[![Open Issues](https://img.shields.io/github/issues/peipeijiang/wibly-launch-qa?style=for-the-badge&color=ef4444&label=Open%20Issues)](https://github.com/peipeijiang/wibly-launch-qa/issues)
[![Bilingual](https://img.shields.io/badge/Docs-简体中文%20%7C%20English-2563eb?style=for-the-badge)](README.md)
[![Python 3](https://img.shields.io/badge/Python-3.10%2B-3776ab?style=for-the-badge&logo=python&logoColor=white)](#quick-start)
[![Playwright](https://img.shields.io/badge/Playwright-Chromium-2ead33?style=for-the-badge&logo=playwright&logoColor=white)](#black-box-probe-suite-scripts)
[![gh CLI](https://img.shields.io/badge/Issue%20Tracker-gh%20CLI-181717?style=for-the-badge&logo=github&logoColor=white)](docs/agents/issue-tracker.md)

</div>

> [!IMPORTANT]
> **Target & Non-Destructive Boundary:** All probes inspect the live campaign storefront `https://www.wibly.shop/es?pageCode=accesorios-para-auto&countryCode=MX&channelNo=AT1` via read-only navigation, Add-to-Cart, Cart `Server Quote`, and Checkout modal inspection. **Never submit real PayPal or Cash-on-Delivery (COD) orders.** This repository holds QA evidence, Specs, and vertical-slice Tickets separately from the `wibly.shop` application source code.

---

## Core Audit Findings

![Core Findings 01-02: Attribution & Cart Quote](assets/highlights-1-en.svg)

![Core Findings 03-04: PDP Variants, Checkout & Performance](assets/highlights-2-en.svg)

---

## Audit & Handoff Workflow

```mermaid
flowchart TD
    T["🎯 Target Storefront<br/>wibly.shop/es (MX / AT1)"] --> P["🧪 4 Playwright Black-Box Probes<br/>scripts/*.py"]
    M1["📐 Evaluation Methodologies<br/>gstack · pdp-audit · ux-builder · ecommerce-skills"] -.->|Heuristic criteria| P
    P -->|API states · DOM geometry · /tmp captures| R["📄 Audit Report & Glossary<br/>reports/wibly-qa-audit-2026-12-01.md · GLOSSARY.md"]
    R --> S["📋 Parent Spec #1<br/>Scope · Verification Seam · Boundaries"]
    S --> ENG["⚙️ Core Funnel &amp; Engineering Stability"]
    S --> ECOM["🛒 E-Commerce Logic &amp; Conversion UX"]
    S -.->|Out of Scope| OOS["🚫 Excluded Boundaries<br/>Live Order Submit · Source Code · Visual Direction"]

    ENG --> B2["🔴 Bug #2 [Critical]<br/>Attribution Drop & JP 500 Fallback"]
    B2 -->|Blocks #3| B3["🔴 Bug #3 [Critical]<br/>Cart Quote Freeze · Broken Thumbnails · 32×32 Steppers"]
    ENG --> E8["🟣 Enhancement #8 [High]<br/>8.38MB PNG Opt &amp; FCP Speed"]

    ECOM --> B45["🟠 Bugs #4 – #5 [High]<br/>PDP Variant Sync · Sticky CTA &amp; Cart Drawer"]
    ECOM --> B67["🟠 Bugs #6 – #7 [High]<br/>Checkout/COD Form · 1440px Nav &amp; Empty PLPs"]
    ECOM --> E9["🟣 Enhancement #9 [Medium]<br/>/es L10n · Trust Signals · SEO Semantics"]

    style T fill:#0f172a,stroke:#38bdf8,color:#f8fafc
    style P fill:#1e293b,stroke:#34d399,color:#f8fafc
    style M1 fill:#f8fafc,stroke:#94a3b8,stroke-dasharray: 5 5,color:#334155
    style R fill:#eff6ff,stroke:#3b82f6,color:#1e3a8a
    style S fill:#e0f2fe,stroke:#0284c7,color:#0c4a6e
    style ENG fill:#f1f5f9,stroke:#475569,color:#0f172a
    style ECOM fill:#fef3c7,stroke:#d97706,color:#78350f
    style B2 fill:#fee2e2,stroke:#dc2626,color:#7f1d1d
    style B3 fill:#fee2e2,stroke:#dc2626,color:#7f1d1d
    style E8 fill:#ede9fe,stroke:#7c3aed,color:#4c1d95
    style B45 fill:#ffedd5,stroke:#ea580c,color:#7c2d12
    style B67 fill:#ffedd5,stroke:#ea580c,color:#7c2d12
    style E9 fill:#ede9fe,stroke:#7c3aed,color:#4c1d95
    style OOS fill:#f1f5f9,stroke:#64748b,color:#334155
```

---

## Spec, Bug & Enhancement Breakdown

### 1. Spec — Launch Baseline & Boundaries ([#1](https://github.com/peipeijiang/wibly-launch-qa/issues/1))

- **Role:** Defines the Mexico pre-launch quality bar and governs the two ticket tracks below (`#2`–`#9` closed + Playwright probe regression pass completes the Spec).
- **Verification Seam:** Headless Chromium / Playwright journeys on desktop (`1440×900`) and mobile (`390×844`) asserting visible DOM text, computed viewport geometry, `/api/` payloads, image `naturalWidth`, and asset payload sizes.
- **Covered Journeys:** `Landing Page`, `PLP` (`/es/products?category=*` & `?q=auto`), sampled `PDP`s (`573`, `569`, `553`, `575`, `559`), `/es/cart`, `COD Address Modal`, Checkout (pre-submit), and 5 info/legal routes (`/es/help`, `/es/shipping`, `/es/terms`, `/es/privacy`, `/es/returns`).
- **Out-of-Scope Boundaries:** Never submit real production PayPal or COD orders; application source-code refactoring happens in the separate `wibly.shop` codebase; subjective product photography style and creative merchandising direction rest with Design.

---

### 2. Core Funnel & Engineering Stability (`2 Bugs` + `1 Enhancement`)

> Covers URL attribution persistence, backend error fallbacks, Cart async state handling, and media payload performance—failures here directly block checkout or stall asset decoding.

| Issue | Type / Priority | Sub-domain | Verified Defect & Evidence | Acceptance Target | Dependency |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [#2](https://github.com/peipeijiang/wibly-launch-qa/issues/2) | `Bug` · Critical | Attribution & Region Routing | Internal links drop `countryCode=MX&channelNo=AT1`; cold-opened PDPs fall back to `$9.00 USD` / `¥3,193 JPY`, call `/api/promotion/shipping/country/JP` (`500 SHIPPING_CONFIG_ERROR`), and default COD `País` to `Japan` | Preserve `Attribution Params` across navigation; cold `/es` routes default to `MX` / `MXN$` and return HTTP `200` on shipping config | — |
| [#3](https://github.com/peipeijiang/wibly-launch-qa/issues/3) | `Bug` · Critical | Cart Quote & Rendering | `+` suffers `1.5–2s` async lag locking `Pagar` on `"Updating server quote..."`; `/img-proxy/img/ibank/...` thumbnails return `200` yet decode at `nw=0`; steppers measure `32×32px` without `aria-label` | Guard duplicate clicks with pending state & recoverable error UI; render thumbnails (`naturalWidth > 0`); enlarge steppers to `>=44×44px` | Blocked by [#2](https://github.com/peipeijiang/wibly-launch-qa/issues/2) |
| [#8](https://github.com/peipeijiang/wibly-launch-qa/issues/8) | `Enhancement` · High | Media Payloads & FCP | Of `195` audited image URLs, `67 >500KB` and `47 >2MB` (max `8.38 MB` PNG), causing `2768ms` FCP and `31` undecoded images (`nw=0`) after scroll | Serve responsive WebP/AVIF (`<300KB` cards, zero `>2MB`); set eager hero loading & explicit dimensions; achieve `0` `nw=0` & `<1800ms` FCP | — |

---

### 3. E-Commerce Logic & Conversion UX (`4 Bugs` + `1 Enhancement`)

> Conversion, merchandising, and usability defects audited against `pdp-audit`, `ux-builder` (Baymard / WCAG 2.2), `checkout-ux`, `discounts`, and `ecommerce-reviews`, separated from core infrastructure stability:

| Issue | Type / Priority | E-Commerce Module & Rules | Heuristic Violation & Evidence | Acceptance Target | Dependency |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [#4](https://github.com/peipeijiang/wibly-launch-qa/issues/4) | `Bug` · High | **PDP Merchandising & Variants**<br/>`pdp-audit G10/V4` · `product-page` | PID `573` labels sizes as `Color` and keeps gallery at `1 / 5` on `105x51 cm`; PID `569` flattens `3 types × 5 colors` (15 SKUs) into one grid; `Variant Swatch` thumbnails decode at `nw=0` | Sync `PDP` gallery & price on `Variant Swatch` click; label sizes as `Tamaño`/`Modelo`; split multi-attribute SKUs; decode all swatch thumbnails | — |
| [#5](https://github.com/peipeijiang/wibly-launch-qa/issues/5) | `Bug` · High | **PDP Fold & Scroll Decision Flow**<br/>`pdp-audit B5/M2/B2/B1` | Scroll height (`15277px` desktop / `7620px` mobile) hides price at bottom; mobile `Añadir al Carrito` sits at `y=1299px`; toast-only feedback & competing bright-yellow `PayPal` CTA | Add sticky `Buy Box` price/CTA bar on scroll; surface mobile ATC above fold; subdue `PayPal` hierarchy; open persistent Cart drawer on add | — |
| [#6](https://github.com/peipeijiang/wibly-launch-qa/issues/6) | `Bug` · High | **Checkout Retention & COD Form**<br/>`checkout-ux #6` · `Baymard` | Always-exposed coupon input (triggers coupon-hunting exits); broken `PayPal` icon & missing card/OXXO options; multi-column `COD Address Modal` with expanded `Apt, suite`, English copy, missing required markers & `autocomplete`/`inputmode` | Collapse coupon behind link; fix PayPal icon & surface local payment options; localize single-column COD form with required/optional labels, `autocomplete`, and `inputmode` | Align `País` with [#2](https://github.com/peipeijiang/wibly-launch-qa/issues/2) |
| [#7](https://github.com/peipeijiang/wibly-launch-qa/issues/7) | `Bug` · High | **Navigation & PLP Discovery**<br/>`ux-builder Part 9–10` | `1440px` nav clips `Home & Kitchen` (`right=1445`) & `Gifts for her` (`right=1573`); categories `635/637/642` & cold `648` render `0` cards; PLPs lack sort/filters | Keep `1440×900` nav within viewport or overflow menu; populate or clean up empty categories; add working PLP sort & basic filters | — |
| [#9](https://github.com/peipeijiang/wibly-launch-qa/issues/9) | `Enhancement` · Medium | **Localization, Trust & SEO**<br/>`discounts` · `reviews` · `ux-builder Part 16` | English leakage on `/es` chrome & 5 legal/help pages; `>40%` markdowns, unrounded savings, no title rating anchor & 5★-only reviews; `http://` `hreflang`; missing `<header>`, `<h1>`, breadcrumbs & `JSON-LD` | Complete Mexican Spanish translation; clean savings rounding, title rating anchor & histogram UI; `https://` `hreflang`; semantic landmarks, breadcrumbs & `Product` `JSON-LD` | — |

---

## Black-Box Probe Suite (`scripts/`)

All scripts accept zero CLI arguments, target the live `wibly.shop` storefront, and write structured evidence into `/tmp`:

| Script | Coverage & Assertions | Generated Artifacts |
| :--- | :--- | :--- |
| [probe_storefront.py](scripts/probe_storefront.py) | Async crawl across `LANDING` (`1440×900` & `390×844`), 1st-level internal links, first 5 PDPs, cookie-cleared E2E ATC, and search (`auto`); logs nav clipping, `hreflang`, broken images & FCP | `/tmp/wibly_deep_probe.json`, `/tmp/wibly_audit_*.png` |
| [probe_ecommerce_ux.py](scripts/probe_ecommerce_ux.py) | Checks semantic landmarks, `Añadir al Carrito` badge/drawer response, Cart `+` polling (`0.5/2/4.5/7s`), checkout input attributes, PID `569` reviews/`JSON-LD`, and category `648` | `/tmp/wibly_ecom_verify.json`, `/tmp/wibly_checkout_desktop.png` |
| [probe_cart_checkout.py](scripts/probe_cart_checkout.py) | Stateful trace across Landing → PDP `573` → ATC → Cart → `+` `Server Quote` API calls (`/api/` status & `Pagar` lock at `0.5/2/5/10s`) | `/tmp/wibly_cart_checkout_deep.json`, `/tmp/wibly_checkout_desktop.png` |
| [probe_variants.py](scripts/probe_variants.py) | Compares counter, price, main image, and swatch `naturalWidth` before/after selecting `Variant Swatch` options on PID `573` (`105x51 cm`) and `575` | `/tmp/wibly_variant_check.json`, `/tmp/wibly_pdp573_v2.png` |

---

## Quick Start

### Prerequisites
- **Python:** 3.10+ with `playwright` installed (`pip install playwright`)
- **Browser:** Scripts default to macOS Chrome (`/Applications/Google Chrome.app/Contents/MacOS/Google Chrome`); update the `CHROME` constant in `scripts/*.py` on Linux/Windows
- **Issue Workflow (optional):** [GitHub CLI (`gh`)](https://cli.github.com/) authenticated via `gh auth login`

### Run Any Probe

```bash
git clone git@github.com:peipeijiang/wibly-launch-qa.git
cd wibly-launch-qa

python3 scripts/probe_storefront.py
python3 scripts/probe_ecommerce_ux.py
python3 scripts/probe_cart_checkout.py
python3 scripts/probe_variants.py
```

---

## Handoff Guide & Governance

- **Black-Box QA Handoff:** This repository delivers the complete **Spec (`#1`) + vertical-slice Tickets (`#2`–`#9`) + reproducible probes**. After application fixes ship, re-run `scripts/*.py` for regression verification.
- **Source-Repo Execution Split:** Inside the `wibly.shop` codebase, only 3 cross-cutting tickets need sub-tasking by discipline—`#2` (Frontend param propagation + Backend `MX` default fallback), `#7` (Frontend nav/filter UI + CMS empty category audit), and `#8` (Media pipeline WebP conversion + Frontend `srcset`). Route `#9` and visual creative direction to Localization/Design; `#3`–`#6` can be picked up directly by Frontend engineers or coding agents from their Acceptance Criteria.

| Reference Document | Purpose |
| :--- | :--- |
| [reports/wibly-qa-audit-2026-12-01.md](reports/wibly-qa-audit-2026-12-01.md) | Full executive summary, e-commerce heuristic audit, and verified metrics |
| [GLOSSARY.md](GLOSSARY.md) | Canonical domain terms (`Attribution Params`, `Region Context`, `Server Quote`, `COD Address Modal`, etc.) |
| [docs/agents/issue-tracker.md](docs/agents/issue-tracker.md) | `gh` CLI conventions for creating, blocking, and claiming issues |
| [docs/agents/triage-labels.md](docs/agents/triage-labels.md) | 1:1 triage roles (`needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`) |
| [docs/agents/domain.md](docs/agents/domain.md) | Single-context domain rule and `docs/adr/` decision convention |

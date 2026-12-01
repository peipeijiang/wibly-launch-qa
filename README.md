<div align="center">

**简体中文** · [English](README.en.md)

<img src="assets/logo.svg" alt="Wibly Sentinel" width="110" />

# Wibly Sentinel

**Wibly 墨西哥站（`MX` / `AT1` / `es`）上线前黑盒 QA 探针、电商转化 Spec 与缺陷交接台。**

[![Open Issues](https://img.shields.io/github/issues/peipeijiang/wibly-launch-qa?style=for-the-badge&color=ef4444&label=Open%20Issues)](https://github.com/peipeijiang/wibly-launch-qa/issues)
[![Bilingual](https://img.shields.io/badge/Docs-简体中文%20%7C%20English-2563eb?style=for-the-badge)](README.en.md)
[![Python 3](https://img.shields.io/badge/Python-3.10%2B-3776ab?style=for-the-badge&logo=python&logoColor=white)](#快速复现)
[![Playwright](https://img.shields.io/badge/Playwright-Chromium-2ead33?style=for-the-badge&logo=playwright&logoColor=white)](#黑盒探针套件)
[![gh CLI](https://img.shields.io/badge/Issue%20Tracker-gh%20CLI-181717?style=for-the-badge&logo=github&logoColor=white)](docs/agents/issue-tracker.md)

</div>

> [!IMPORTANT]
> **审计目标与黑盒边界**：所有探针针对线上落地页 `https://www.wibly.shop/es?pageCode=accesorios-para-auto&countryCode=MX&channelNo=AT1` 执行只读浏览、加购、购物车报价与弹窗表单探测，**严禁提交真实 PayPal 或货到付款（COD）生产订单**。本仓库仅承载 QA 证据、Spec 与 Issue 拆解，不包含 `wibly.shop` 业务源码。

---

## 核心审计发现

![核心发现 01-02：归因链路与购物车报价](assets/highlights-1-zh.svg)

![核心发现 03-04：PDP 多规格、结账阻力与资源性能](assets/highlights-2-zh.svg)

---

## 审计与交接工作流

```mermaid
flowchart TD
    T["🎯 目标站点<br/>wibly.shop/es (MX / AT1)"] --> P["🧪 4 个 Playwright 黑盒探针<br/>scripts/*.py"]
    M1["📐 评估方法论参考<br/>gstack · pdp-audit · ux-builder · ecommerce-skills"] -.->|启发式规则核验| P
    P -->|网络状态 · DOM 几何 · /tmp 截图| R["📄 事实审计报告 & 领域词汇<br/>reports/wibly-qa-audit-2026-12-01.md · GLOSSARY.md"]
    R --> S["📋 父级 Spec #1<br/>范围 · 验收接缝 · 边界定义"]
    S --> ENG["⚙️ 核心链路与工程稳定性"]
    S --> ECOM["🛒 电商购物逻辑与转化体验"]
    S -.->|Out of Scope| OOS["🚫 边界排除<br/>真实订单支付 · 业务源码 · 主观视觉方向"]

    ENG --> B2["🔴 Bug #2 [Critical]<br/>归因参数丢失与 JP 500 兜底"]
    B2 -->|Blocks #3| B3["🔴 Bug #3 [Critical]<br/>购物车报价卡死 · 裂图 · 32×32px 步进器"]
    ENG --> E8["🟣 Enhancement #8 [High]<br/>8.38MB PNG 压缩与 FCP 性能"]

    ECOM --> B45["🟠 Bugs #4 – #5 [High]<br/>PDP 规格联动 · 吸顶 CTA 与抽屉反馈"]
    ECOM --> B67["🟠 Bugs #6 – #7 [High]<br/>结账表单/优惠码 · 1440px 导航与空类目"]
    ECOM --> E9["🟣 Enhancement #9 [Medium]<br/>/es 本地化 · 折扣/评价可信度 · SEO"]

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

## Spec、Bug 与 Enhancement 分类拆解

### 1. Spec — 全局上线规格与边界（[#1](https://github.com/peipeijiang/wibly-launch-qa/issues/1)）

- **定位**：定义墨西哥站上线基线与验收标准，统领下方两类共 8 个垂直切片 Tickets（`#2`–`#9` 全部关闭且探针回归通过即达成 Spec）。
- **验证接缝（Verification Seam）**：通过无头 Chromium / Playwright 驱动桌面端（`1440×900`）与移动端（`390×844`）真实交互，断言可见 DOM、计算几何位置、`/api/` 返回码、图片 `naturalWidth` 与资源体积。
- **覆盖链路**：`Landing Page`、`PLP`（`/es/products?category=*` 与 `?q=auto`）、抽样 `PDP`（`573`、`569`、`553`、`575`、`559`）、`/es/cart`、`COD Address Modal`、Checkout（止步于提交订单前）以及 `/es/help` 等 5 个信息页。
- **边界定义（Out of Scope）**：不提交生产环境真实 PayPal / COD 订单；不直接改动外部 `wibly.shop` 业务源码仓库；商品摄影风格与选品美学等主观方向交由设计与选品团队评估。

---

### 2. 核心链路与工程稳定性（`2 Bugs` + `1 Enhancement`）

> 聚焦 URL 归因、服务端接口报错、购物车异步报价状态与媒体资源加载性能——底层链路异常会直接阻断下单或导致页面未解码。

| Issue | 类型 / 优先级 | 归属子域 | 已核实缺陷与实测证据 | 验收目标 | 依赖 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [#2](https://github.com/peipeijiang/wibly-launch-qa/issues/2) | `Bug` · Critical | 归因与地区链路 | 内部跳转丢失 `countryCode=MX&channelNo=AT1`；冷开 PDP 回落 `$9.00 USD` / `¥3,193 JPY`，请求 `/api/promotion/shipping/country/JP` 返回 `500 SHIPPING_CONFIG_ERROR`，COD 弹窗默认 `Japan` | 内部导航全链路透传 `Attribution Params`；无 cookie 访问 `/es` 默认解析为 `MX` / `MXN$`，运费接口返回 `200` | — |
| [#3](https://github.com/peipeijiang/wibly-launch-qa/issues/3) | `Bug` · Critical | 购物车报价与渲染 | 点击 `+` 存在 `1.5–2s` 滞后且锁死 `Pagar`；`/img-proxy/img/ibank/...` 缩略图返回 `200` 但 `naturalWidth=0`；步进按钮仅 `32×32px` 且无 `aria-label` | 步进点击防连击并立即展示报价刷新态；报价异常可重试不卡死；缩略图 `naturalWidth > 0`；按钮热区 `>=44×44px` | Blocked by [#2](https://github.com/peipeijiang/wibly-launch-qa/issues/2) |
| [#8](https://github.com/peipeijiang/wibly-launch-qa/issues/8) | `Enhancement` · High | 资源体积与加载性能 | `195` 张被检图片中 `67` 张 `>500KB`、`47` 张 `>2MB`（最大 `8.38 MB` PNG），导致桌面 `FCP=2768ms`、滚动后 `31` 张图处于 `nw=0` 未解码 | 全站产品/头图改用 WebP/AVIF 响应式 `srcset`，单图 `<300KB`；首屏 `eager` 加载并写明尺寸；桌面 `FCP <1800ms` | — |

---

### 3. 电商购物逻辑与转化体验（`4 Bugs` + `1 Enhancement`）

> 对照 `pdp-audit`、`ux-builder`（Baymard / WCAG 2.2）、`checkout-ux`、`discounts` 与 `ecommerce-reviews` 规则核查出的电商购物漏斗逻辑问题，按购物路径拆解如下：

| Issue | 类型 / 优先级 | 电商逻辑模块 & 规则依据 | 违背逻辑与实测证据 | 验收目标 | 依赖 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [#4](https://github.com/peipeijiang/wibly-launch-qa/issues/4) | `Bug` · High | **PDP 选品与多规格逻辑**<br/>`pdp-audit G10/V4` · `product-page` | `573` 尺码误标 `Color` 且切 `105x51 cm` 主图停留在 `1 / 5`；`569` 将 `3 类型 × 5 颜色` 共 15 个 SKU 平铺；`Variant Swatch` 缩略图大量 `nw=0` | 切换 `Variant Swatch` 同步主图与价格；尺码改标 `Tamaño`/`Modelo`；多属性拆分为独立选择器；缩略图正常解码 | — |
| [#5](https://github.com/peipeijiang/wibly-launch-qa/issues/5) | `Bug` · High | **PDP 首屏与滚屏决策逻辑**<br/>`pdp-audit B5/M2/B2/B1` | 桌面 `15277px` / 移动 `7620px`（9 屏）滑到底部无价格；移动 `Añadir al Carrito` 在 `y=1299px`；加购仅 Toast 无抽屉，且亮黄 `PayPal` 抢主 CTA 权重 | 增加吸顶 `Buy Box` 价格与 CTA 条；移动首屏露出加购按钮并弱化 `PayPal` 视觉抢夺；加购后弹出持久化 Cart 抽屉 | — |
| [#6](https://github.com/peipeijiang/wibly-launch-qa/issues/6) | `Bug` · High | **结账防流失与 COD 表单逻辑**<br/>`checkout-ux #6` · `Baymard` | 结账页常驻展开优惠码（诱发跳出搜券）；`PayPal` 图标裂图且缺银行卡/OXXO；`COD Address Modal` 多栏混排、默认展开 `Apt, suite`、混杂英文、缺必填标识与 `autocomplete`/`inputmode` | 折叠优惠码为次级链接；修复 PayPal 图标并评估补齐本地支付入口；改为西语单栏渐进式表单并补齐必填标识、`autocomplete` 与 `inputmode` | 国家默认值协同 [#2](https://github.com/peipeijiang/wibly-launch-qa/issues/2) |
| [#7](https://github.com/peipeijiang/wibly-launch-qa/issues/7) | `Bug` · High | **导航与 PLP 导购逻辑**<br/>`ux-builder Part 9–10` | `1440px` 顶部导航裁切 `Home & Kitchen`（`right=1445`）与 `Gifts for her`（`right=1573`）；类目 `635/637/642` 与冷开 `648` 均 `0` 商品；PLP 无排序与筛选 | `1440×900` 下导航无溢出或收进溢出菜单；空类目补全商品或下线重定向；PLP 提供可用排序与基础筛选 | — |
| [#9](https://github.com/peipeijiang/wibly-launch-qa/issues/9) | `Enhancement` · Medium | **本地化、折扣/评价信任与 SEO**<br/>`discounts` · `reviews` · `ux-builder Part 16` | `/es` 混杂英文 UI 及 5 个全英文服务/法律页；`-57%`/`-60%` 高折扣与未取整金额、PDP 标题旁无评分锚点且评价仅显 5★；`hreflang` 用 `http://`；缺 `<header>`、`<h1>`、面包屑与 `JSON-LD` | 全站及 5 个政策页完整译为墨西哥西语；规范折扣取整、标题评分锚点与评价直方图；`hreflang` 改 `https://`；补齐语义标签与 `Product` 结构化数据 | — |

---

## 黑盒探针套件

所有脚本均无命令行参数，直接针对 `wibly.shop` 线上目标运行并将结构化证据写入 `/tmp`：

| 脚本 | 验证链路与核心观测项 | 输出产物 |
| :--- | :--- | :--- |
| [probe_storefront.py](scripts/probe_storefront.py) | 异步爬虫遍历落地页（`1440×900` 与 `390×844`）、1 级站内链接、前 5 个 PDP、清 cookie E2E 加购与搜索 `auto`；采集导航裁切、`hreflang`、坏图与 FCP | `/tmp/wibly_deep_probe.json`、`/tmp/wibly_audit_*.png` |
| [probe_ecommerce_ux.py](scripts/probe_ecommerce_ux.py) | 检查语义地标、`Añadir al Carrito` 角标/抽屉反应、购物车 `+` 轮询（`0.5/2/4.5/7s`）、结账表单属性、`569` 评价/`JSON-LD` 与类目 `648` | `/tmp/wibly_ecom_verify.json`、`/tmp/wibly_checkout_desktop.png` |
| [probe_cart_checkout.py](scripts/probe_cart_checkout.py) | 有状态追踪 Landing → PDP `573` → 加购 → Cart → `+` 报价 API（记录 `/api/` 响应与 `Pagar` 禁用态在 `0.5/2/5/10s` 的变化） | `/tmp/wibly_cart_checkout_deep.json`、`/tmp/wibly_checkout_desktop.png` |
| [probe_variants.py](scripts/probe_variants.py) | 对比 PDP `573`（切换 `105x51 cm`）与 `575` 切换 `Variant Swatch` 前后的计数器、价格、主图与缩略图 `naturalWidth` | `/tmp/wibly_variant_check.json`、`/tmp/wibly_pdp573_v2.png` |

---

## 快速复现

### 前置依赖
- **Python**：3.10+，安装 `playwright`：`pip install playwright`
- **浏览器**：脚本默认调用 macOS 本地 Chrome（`/Applications/Google Chrome.app/Contents/MacOS/Google Chrome`）；Linux / Windows 环境请修改脚本顶部的 `CHROME` 常量
- **Issue 协作（可选）**：[GitHub CLI (`gh`)](https://cli.github.com/) 并完成 `gh auth login`

### 运行任意探针

```bash
git clone git@github.com:peipeijiang/wibly-launch-qa.git
cd wibly-launch-qa

python3 scripts/probe_storefront.py
python3 scripts/probe_ecommerce_ux.py
python3 scripts/probe_cart_checkout.py
python3 scripts/probe_variants.py
```

---

## 交接指南与仓库规范

- **黑盒 QA 交接边界**：本仓库已完成 **Spec（`#1`）+ 可测 Bug/Enhancement（`#2`–`#9`）+ 复现探针** 交付；研发团队修完代码后，可直接重跑 `scripts/*.py` 作为回归验收。
- **源码侧落地分工**：拿到 `wibly.shop` 业务代码仓库后，仅需对 3 个跨层单据按端拆分——`#2` 拆为「前端参数透传 + 服务端 `MX` 默认兜底」、`#7` 拆为「前端导航/筛选 UI + CMS 空类目核查」、`#8` 拆为「媒体管线 WebP 压缩 + 前端 `srcset`」；`#9` 与视觉创意方向交由本地化/设计侧；`#3`–`#6` 可由前端工程师按单票 Acceptance Criteria 直接开工。

| 规范文档 | 作用 |
| :--- | :--- |
| [reports/wibly-qa-audit-2026-12-01.md](reports/wibly-qa-audit-2026-12-01.md) | 完整执行摘要、电商逻辑核查与实测指标汇总 |
| [GLOSSARY.md](GLOSSARY.md) | 统一 `Attribution Params`、`Region Context`、`Server Quote`、`COD Address Modal` 等领域词汇 |
| [docs/agents/issue-tracker.md](docs/agents/issue-tracker.md) | 基于 `gh` CLI 的 Issue 创建、依赖阻塞与认领规范 |
| [docs/agents/triage-labels.md](docs/agents/triage-labels.md) | `needs-triage` / `needs-info` / `ready-for-agent` / `ready-for-human` / `wontfix` 标签映射 |
| [docs/agents/domain.md](docs/agents/domain.md) | 单一上下文领域文档与 `docs/adr/` 决策记录约定 |

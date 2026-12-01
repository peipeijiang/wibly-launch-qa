# Wibly Storefront QA

Pre-launch QA, e-commerce conversion UX, and attribution integrity domain vocabulary for Wibly Mexico (`MX` / `AT1` / `es`) storefront audits.

## Language

**Attribution Params**:
The `countryCode` and `channelNo` URL query parameters (e.g., `countryCode=MX&channelNo=AT1`) that must persist across landing, product, search, and cart navigation so shared links retain regional pricing and channel attribution.
_Avoid_: Tracking tags, UTM params, URL args

**Region Context**:
The resolved country, currency (`MXN$`), and shipping tier state carried via `country` and `channel_no` cookies alongside Attribution Params.
_Avoid_: Locale only, session currency

**Landing Page**:
The campaign or category entry storefront route (`/es?pageCode=accesorios-para-auto&countryCode=MX&channelNo=AT1`).
_Avoid_: Homepage

**Product Detail Page (PDP)**:
Individual product route (`/es/products/<id>`) containing gallery, Buy Box, variants, reviews, shipping summary, and specifications.
_Avoid_: Item page, SKU view

**Product Listing Page (PLP)**:
Category or search results listing route (`/es/products` or `/es/products?category=<id>`).
_Avoid_: Catalog grid, search page

**Buy Box**:
The primary purchase module on a PDP holding price, discount anchor, variant swatches, quantity stepper, and CTA buttons (`Añadir al Carrito`, `Pago contra entrega`, `PayPal`).
_Avoid_: Action panel, order widget

**Variant Swatch**:
Selectable product option control (size, model, or color) that must display its own preview thumbnail and synchronize the PDP gallery, price, and SKU on selection.
_Avoid_: Attribute chip, option button

**Server Quote**:
The asynchronous shipping and order total calculation triggered on Cart and Checkout pages via `/api/order/orders/checkout` and `/api/promotion/shipping/country/<countryCode>`.
_Avoid_: Price refresh, cart sync

**COD Address Modal**:
The shipping address modal opened from the PDP `Pago contra entrega` CTA.
_Avoid_: Quick buy popup, delivery dialog

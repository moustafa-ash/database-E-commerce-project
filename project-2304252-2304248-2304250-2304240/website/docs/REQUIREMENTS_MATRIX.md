# Requirement traceability

## Phase 4A visual evidence

Preview 4 also offers a [photographic hero](DESIGN_PREVIEWS.md) for comparison. Tests cover the default illustration, the optional photo, motion and pause, reduced motion on reload, and retaining the hero across RTL/LTR switches.

19 December revision for Preview 4 covers C2 product presentation and bilingual usability. The smoke suite checks Arabic font families, slider boundaries, recipe quantities and cup count retention across language switches. [Arabic brew guide capture](previews/4-brew-ar.jpg).

The [Preview 4 revision](DESIGN_PREVIEWS.md) extends C2 browsing with featured slides, a full searchable preview grid and product recommendations. It adds bilingual informational pages, rounded product choices and pausable animation. The preview smoke suite covers the added navigation, arithmetic, reduced motion and contact preview. These additions are design feedback, separate from academic requirements.

All five [bilingual static previews](DESIGN_PREVIEWS.md) passed the same 20 combined browser scenarios. These are mock interactions only. Phase 3 remains the implementation evidence for the backend. Explicit selection and application to Flask are pending.

| Area | Screens and checks |
|---|---|
| C2 | Catalog, mixed-language search, categories, empty state, unavailable kettle, drink and bean detail |
| C3 | Independent cart lines, quantities, persistence across reload, removal and empty cart |
| C4 and customer confirmation | Zone fee, promo validation, EGP 309.75 quote, simulated decline and success |
| A2–A3, A5 and fulfillment | Dashboard status advance, low inventory, reorder and receipt, sales view |
| Bilingual UI | Both directions at desktop and mobile widths, keyboard checks, local image decoding, accessibility spot checks and linked captures |

Account workflows, full order history, admin CRUD and complete reporting screens belong to the real UI in Phase 4B.

Phases 1 and 2 verify the normalized schema, sample data and native MySQL database behavior. The remaining application, UI, integration and report evidence is assigned to later phases.

## Phase 3 verified native application acceptance

| Requirement | Implemented route or service | Native evidence |
|---|---|---|
| A1 | Admin catalog, table-specific product/category/variant/group/option/supplier forms, recipe editor, upload | Native catalog creation/edit and recipe changes, invalid product activation, upload and retrieval, malformed upload rejection |
| A2 | Inventory thresholds, stock movement listing, adjustments and reorder | Native threshold and adjustment routes, stock movement display, reorder, quantity checks and invalid threshold rejection |
| A3 | Procurement receive/cancel via stored procedures | Real native route receipt idempotency, stock quantity reconciliation, cancellation and invalid order rejection |
| A4 | Promotion management | Native promotion creation, invalid percentage rejection and correct signed discounted checkout |
| A5 | Dated daily/monthly sales, customer and product ranking, pending orders and promo usage | Route results independently reconciled to paid payments, order lines, redemption and procurement facts at Cairo date boundaries |
| C1 | Signup, login/logout, profile/password, saved addresses, language switch | Native authentication, failed-login lockout, password session invalidation, profile/address edits, locale persistence and address ownership rejection |
| C2 | Bilingual catalog search, filters, sort, pagination, product configuration availability | Native English/Arabic catalog and product, search/filter requests, injection-safe validation, out-of-stock display and alternate configuration unit case |
| C3 | Cart mutation and quote | Native cart creation/options, updates, validation, XSS escaping, ownership and stale version rejection |
| C4 | Signed quote and checkout procedure using simulated payment | Native decline rollback, tampering rejection, replay, exact EGP 309.75 charge and 277 g coffee deduction with shared drink/bean recipes |
| C5 | History, order detail, cancellation and admin fulfillment | Native history, IDOR, full allowed fulfillment sequence, invalid transition and cancellation with refund and stock restoration |
| D2–D3 | Restricted grants script, parameterized SQL, server validation, transaction calls | Native smoke and 164 Phase 2 tests passed. Each restricted principal has seven public procedure EXECUTE grants with denied direct stock, order, role and cross-schema access. The Phase 3 suite also denies direct ledger and finalized-record mutations. |

Final native Phase 3 application suite: 33 passed (13 unit and 20 native integration cases), plus real HTTP 200 English/Arabic page checks. Phase 1 native smoke passed and Phase 2 regression passed 164 cases. Both schemas were cleanly reseeded and the original server setting was restored. The verified Phase 2 evidence below remains applicable to the unchanged physical schema. Final design, full browser testing, coverage and academic submission remain assigned to subsequent phases.

| Requirement | Schema and database logic | Planned route/screen and acceptance evidence | Phase 2 status |
|---|---|---|---|
| A1 Products | categories, products, product_variants, option_groups, product_options, recipes, inventory_items, suppliers; catalog locks, audit | Admin product and recipe CRUD, upload and bilingual edits | 64 bilingual products, 176 variants; catalog mutations and audit guards tested |
| A2 Stock | stock, stock_movements, inventory_items, v_low_stock, adjust_stock, create_reorder, generated unique pending key, stock guards | Inventory, movements, procurement and low-stock alerts; concurrency and threshold tests | 40 items, 7 low-stock alerts, 1 out of stock; ledger reconciles, concurrent last shared item and reorder verified |
| A3 Supplier orders | supplier_orders, receipt and immutability triggers, receive_supplier_order, cancel_supplier_order | Procurement list/receive/cancel; duplicate receipt tests | 25 fixtures (all statuses), concurrent receipt creates one movement, terminal guards tested |
| A4 Promos | promo_codes, promo_redemptions, calculate_discount, promo trigger, v_promo_usage | Promo form and usage; dates and limits tests | 10 fixtures covering all eligibility states; fixed/percentage discount, global/per-user limits, rollback, usage release and race verified |
| A5 Reports | v_sales_daily, v_sales_monthly, v_top_customers, v_best_sellers, v_pending_supplier_orders, v_promo_usage, dated supporting views | Reports, filters and reconciliation | Independently reconciled dates, customers, best sellers, promo, payment, stock and procurement; 149 paid orders, EGP 37,567.00 net sales |
| C1 Account | users, customer_profiles, addresses; role guard and cart creation | Signup/login/logout/profile/password; RBAC/session tests | 2 admins, 15 customers, distinct Argon2id salts; database role/session/audit tests |
| C2 Search | categories/products/variants/options, recipes, default availability and stock | Bilingual catalog/details, search filters and pagination; alternate configuration tests | Eight categories, localized seed labels and options, availability and catalog EXPLAIN checked |
| C3 Cart | carts, cart_items, cart_item_options; version triggers, duplicate group and compatibility guard | Persistent cart and option selection; ownership/quantity tests | Cart version, required/duplicate/foreign/inactive options, quantity, preservation and clear verified |
| C4 Checkout | checkout, orders/items/options, stock_movements, payment/promo rules, unique token, explicit locks | Delivery checkout and confirmation; failure/replay/race tests | Shared drink/bean stock, alternate milk, partial-stock rollback, stale price/cart, decline, UUID and replay, promo and concurrency verified |
| C5 Order history | orders/items/options, payments, historical snapshot triggers, cancel_order, update_order_status | History/detail/tracking; IDOR, cancellation and fulfillment tests | 150 orders over six months, all public statuses, immutable snapshots, full cancellation after recipe edits and refund tested |
| D1 Normalization | 26 tables; ERD and DATABASE_DESIGN.md | Report ERD, candidate keys, FDs, 1NF–3NF/BCNF | Phase 1 design documented |
| D2 Integrity | PK/FK/NOT NULL/UNIQUE/CHECK/ENUM/DEFAULT and triggers; transactional roles | Phase 5 app-layer and boundary integration | Native metadata-driven and direct guard tests exercise 144 non-nullable columns, 36 FKs, 48 unique indexes, 63 check constraints, ENUMs, defaults and trigger operations |
| D3 Transactions | checkout, supplier receipt/cancel, adjust_stock, cancel_order, create_reorder, update_order_status | Concurrent last unit/promo/reorders, rollback and retries | Native smoke and full Phase 2 suite pass, including bounded-retry multi-connection races |

Additional required deliverables: exact submission folder (created); DDL (Phase 1, Phase 2 token validation refinement); DML (Phase 2, clean rebuild and deterministic asset inventory verified); connected bilingual website (Phases 3–4B); full app tests and >=85% backend coverage (Phase 5); editable report and real screenshots, README, contribution placeholders, private GitHub repository (Phase 6). Five previews and user selection are mandatory before final UI.

# Requirement traceability

## Phase 6 submission

The submission-root academic report (editable HTML/CSS and PDF) and README cover the original A1–A5, C1–C5 and D1–D3 requirements. Phase 6 added 46 native screenshots covering previously uncaptured account, administration and reporting pages in both languages. The final fresh native DDL rebuild, smoke, seed and gate passed with 164 database tests, 58 application tests, 95.31% backend coverage and 478 browser checks. See the [Phase 6 record](PHASE6_VERIFICATION.md) for the requirement-to-report/screen mapping, full measured evidence, preservation checks and private submission destination.

## Phase 5 — final application verification

All academic feature requirements A1–A5 and C1–C5 are implemented and verified against native MySQL with the approved bilingual UI. The complete native and browser evidence, including statement coverage, is in [PHASE5_VERIFICATION.md](PHASE5_VERIFICATION.md). Phase 6 will assemble the final academic report and submission.

| Requirement | Phase 5 tested evidence |
|---|---|
| A1 | Native and bilingual desktop CRUD of suppliers, categories, inventory items, products, variants, option groups/options and recipes; activation/invalid parent guards; valid uploaded image and hostile-image rejection. |
| A2 | Stock thresholds, quantities, ledger, adjustment, low-stock reorder, shared-recipe availability and concurrent competing last-unit and duplicate-reorder checks. |
| A3 | Pending supplier order reception and cancellation in actual routes and browser flows; simultaneous receipt with exact stock and one ledger movement. |
| A4 | Native fixed and percentage promo eligibility and limits, invalid dates, race on final use, stale discount rejection, successful BREW15 checkout at EGP 309.75 and released usage on cancellation. |
| A5 | Daily/monthly totals, customer and product rankings, pending supplier orders and promotion reports independently reconciled to native facts. All six report types in both directions and three viewport sizes. |
| C1 | Full browser signup/login/profile/address add-edit-delete/password-change/relogin/logout, session expiry and password revocation, duplicate registration, role injection and localized XSS escaping. |
| C2 | Mixed-language queries, categories, price-range and sort, pagination, empty and unavailable results, configuration-aware availability, actual image/translation coverage and bilingual motion/keyboard checks. |
| C3 | Persistent separate cart configurations, update/remove/clear, quantity and options validation, unchanged data on rejected configuration edits and cross-owner line rejection. |
| C4 | Signed server totals, expired or tampered quote, stale price/fee/promo, foreign-customer replay rejection, concurrent duplicate checkout, decline/rollback and actual paid total and stock reconciliation. |
| C5 | Customer history/detail, ownership checks, all allowed fulfillment transitions, invalid transitions and concurrent cancellation with exact per-inventory-item movement reversal and refunded payment. |
| D1 | Phase 1 normalization evidence remains in DATABASE_DESIGN.md and ERD assets; final report narrative is Phase 6. |
| D2 | Physical schema object verification, smoke plus 164 native database cases, runtime denials, server validation, CSRF, restrictive headers, image limits and malformed input handling. |
| D3 | Real MySQL multi-connection transaction races, rollback, checkout token idempotency, ledger, receipt and cancellation; development data checksums remained identical. |
| Coverage and bilingual acceptance | 58 application tests, 95.31% backend statement coverage, six browser scenarios with 478 screen/interaction checks and zero reported axe violations in the included checks, 40 new screenshots. `verify.py` exited 0. |

## Phase 4B — selected bilingual functional website

The user explicitly approved Bayt Al-Bun Preview 4 with the realistic photographic hero. [UI verification evidence](UI_VERIFICATION.md) links representative captures, commands and results. The database and earlier Phase 1–3 traceability continue to apply.

| Requirement | Implemented interface and Phase 4B evidence |
|---|---|
| A1 | Searchable database-backed admin catalog; category, supplier, product, variant, recipe, option group/option and upload forms. Browser creation, upload, recipe and activation in both languages. |
| A2 | Actual dashboard counts, stock threshold and low-stock display, movement lists, adjustment and reorder controls. Browser threshold, adjustment and reorder with a test inventory item. |
| A3 | Procurement status and receive/cancel controls backed by transaction procedures. Browser receipt and cancellation; native duplicate-receipt and stock reconciliation regression. |
| A4 | Localized promo CRUD and real signed checkout discount, including browser promo creation and BREW15 purchase. |
| A5 | All six report types, dates and category/supplier filters, responsive accessible table regions and native reporting regression. |
| C1 | Bilingual signup, login, logout, account/password and addresses with status/error feedback. Browser signup, profile edit, address, password change, and localized navigation. |
| C2 | Photographic animated storefront, actual available popular picks, all eight category images, searchable paginated menu, real availability and product recommendations. Native seed/asset matching and browser bilingual search, filter and unavailable-item checks. |
| C3 | Real independently configurable cart lines, radio choices for variants/options, visible item estimate, notes and quantity edit. Browser edit selection persistence and cart totals; server validates options and exact requirements. |
| C4 | Actual delivery address, reviewable signed quote, discount and simulated approve/decline. Browser EGP 309.75 total, decline/retry and checkout; native procedure and payment/stock reconciliation. |
| C5 | Orders, order detail, localized fulfillment tracker and eligible cancellation. Browser order history, cancellation at mobile width and all administrator fulfillment steps at desktop/tablet widths. |
| D2–D3 | Existing constrained schema, stored procedure calls and restricted runtime credentials remain in use. No physical schema, DML or grant modifications. Native route tests cover validation, ownership, transactions and regression behavior. |
| Bilingual visual acceptance | Arabic RTL/effective Lalezar and Alexandria, English LTR/Fraunces and DM Sans, both directions on desktop/tablet/mobile, local imagery, status/error states, manual and reduced motion, keyboard and axe spot checks. Live FAQ queries zones; story, brewing and simulated contact pages are available. |

The subsequent Phase 5 verification is recorded above. Final submission remains assigned to Phase 6.

Final Phase 4B results were 34 application tests passed in 12.92 seconds, and six desktop/tablet/mobile browser scenarios with 430 screen and interaction checks, including automated accessibility spot checks. The additional service-error unit regression verified localized HTTP 503 rendering with an existing session during a simulated database connection failure.

## Phase 4A visual evidence

Preview 4 also offers a [photographic hero](DESIGN_PREVIEWS.md) for comparison. Tests cover the default illustration, the optional photo, motion and pause, reduced motion on reload, and retaining the hero across RTL/LTR switches.

19 December revision for Preview 4 covers C2 product presentation and bilingual usability. The smoke suite checks Arabic font families, slider boundaries, recipe quantities and cup count retention across language switches. [Arabic brew guide capture](previews/4-brew-ar.jpg).

The [Preview 4 revision](DESIGN_PREVIEWS.md) extends C2 browsing with featured slides, a full searchable preview grid and product recommendations. It adds bilingual informational pages, rounded product choices and pausable animation. The preview smoke suite covers the added navigation, arithmetic, reduced motion and contact preview. These additions are design feedback, separate from academic requirements.

All five [bilingual static previews](DESIGN_PREVIEWS.md) passed the same 20 combined browser scenarios. Those static interactions are mock demonstrations. The explicit selection and application to Flask are documented in Phase 4B above.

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

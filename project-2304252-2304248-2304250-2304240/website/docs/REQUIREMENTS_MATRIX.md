# Requirement traceability

Phase 1 verifies schema and representative database smoke paths. The implementation, full tests, UI and report evidence will be updated in later phases.

| Requirement | Phase 1 schema and database logic | Planned route/screen and acceptance evidence | Status |
|---|---|---|---|
| A1 Products | categories, products, product_variants, option_groups, product_options, recipes, inventory_items, suppliers; catalog locks, audit | Admin product and recipe CRUD, upload and bilingual edits | Schema built; full feature pending |
| A2 Stock | stock, stock_movements, inventory_items, v_low_stock, adjust_stock, create_reorder, generated unique pending key, stock guards | Inventory, movements, procurement and low-stock alerts; concurrency and threshold tests | Smoke covers low stock/adjustment/reorder |
| A3 Supplier orders | supplier_orders, receipt and immutability triggers, receive_supplier_order, cancel_supplier_order | Procurement list/receive/cancel; duplicate receipt tests | Smoke covers repeated receipt |
| A4 Promos | promo_codes, promo_redemptions, calculate_discount, promo trigger, v_promo_usage | Promo form and usage; dates and limits tests | Smoke covers applied discount and release |
| A5 Reports | v_sales_daily, v_sales_monthly, v_top_customers, v_best_sellers, v_pending_supplier_orders, v_promo_usage, dated supporting views | Reports, filters and reconciliation | Smoke checks daily sales and cancelled exclusion |
| C1 Account | users, customer_profiles, addresses; role guard and cart creation | Signup/login/logout/profile/password; RBAC/session tests | Schema built |
| C2 Search | categories/products/variants/options, recipes, default availability and stock | Bilingual catalog/details, search filters and pagination; alternate configuration tests | Schema/views built |
| C3 Cart | carts, cart_items, cart_item_options; version triggers, duplicate group and compatibility guard | Persistent cart and option selection; ownership/quantity tests | Smoke checks cart preservation and clear |
| C4 Checkout | checkout, orders/items/options, stock_movements, payment/promo rules, unique token, explicit locks | Delivery checkout and confirmation; failure/replay/race tests | Smoke covers success, decline rollback, replay, shared ingredients |
| C5 Order history | orders/items/options, payments, historical snapshot triggers, cancel_order, update_order_status | History/detail/tracking; IDOR, cancellation and fulfillment tests | Smoke covers cancellation after recipe change and refund |
| D1 Normalization | 26 tables; ERD and DATABASE_DESIGN.md | Report ERD, candidate keys, FDs, 1NF–3NF/BCNF | Phase 1 design documented |
| D2 Integrity | PK/FK/NOT NULL/UNIQUE/CHECK/ENUM/DEFAULT and triggers; transactional roles | Every direct invalid constraint and trigger paths tested in Phase 2 | Representative smoke passed, exhaustive tests pending |
| D3 Transactions | checkout, supplier receipt/cancel, adjust_stock, cancel_order, create_reorder, update_order_status | Concurrent last unit/promo/reorders, rollback and retries | Smoke checkout rollback/replay/receipt/cancel passed, concurrency pending |

Additional required deliverables: exact submission folder (created); DDL (Phase 1); DML (Phase 2); connected bilingual website (Phases 3–4B); full tests and >=85% backend coverage (Phase 5); editable report and real screenshots, README, contribution placeholders, private GitHub repository (Phase 6). Five previews and user selection are mandatory before final UI.

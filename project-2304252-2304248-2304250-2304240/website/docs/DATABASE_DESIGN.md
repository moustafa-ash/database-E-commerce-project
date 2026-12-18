# Relational design and normalization

The physical schema is database_DDL.sql. The full DDL-derived ERD contains 26 entities and 36 foreign-key relationships. The editable Mermaid file and SVG/PNG show fields, primary keys, foreign keys, single-column alternate keys and cardinalities. Composite UNIQUE constraints are defined in DDL. For ongoing orders, the payment relationship is optional until checkout commits; each committed order has exactly one payment. Children may be absent for a draft catalog item. A published variant must have base requirements and required options at checkout.

## Unnormalized record to normalized relations

Start with one unnormalized order record:
Order(order_id, customer_email, customer_name, phone, delivery_zone, zone_fee, address, status, payment_reference, amount, promo_code, promo_rules, {variant_id, product_name, category, size, price, quantity, {option_id, option_name, extra_price}, {ingredient_id, item_name, unit, supplier_name, supplier_email, required_quantity, stock_quantity, threshold}}).

- UNF contains nested repeating lists of items, options and ingredients. A single customer or supplier change would need edits to many records, and joining unrelated repeating groups would multiply rows.
- 1NF makes the values atomic. Create an order header and item rows with a distinct line key (two identical variants may have different customizations). Separate option selections and ingredient requirements into atomic rows. Keep an address and delivery-fee snapshot on the order.
- 2NF removes attribute dependence on part of a composite key: an ingredient name and unit depend on ingredient ID alone, and a product name depends on product ID alone. A recipe's amount depends on (variant, ingredient); an option amount depends on (variant, option, ingredient). A selection depends on (cart line, option), and purchase-time option surcharge depends on (order line, option). Extract ingredients, product metadata, and options.
- 3NF removes transitive dependencies: product -> category -> category names; inventory item -> supplier -> contact; address -> delivery zone -> current fee; customer -> user -> account details; variant -> product -> product attributes; promo redemption -> promo -> current eligibility rules. Separate categories, suppliers, zones, users/customer profiles, products/variants, option groups/options, promo codes/redemptions. Stock and stock movements are separate current-state and historical facts; carts and orders are separate life cycles. One payment per order is a separate financial event. Audit log represents independent events.
- Each decomposition is a key-foreign-key join, e.g. product(category_id) references category(category_id). Every child retains the key of its parent, so the natural join on that key reconstructs the original projected information without spurious rows. Many-to-many relationships use the intersecting keys as compound keys. History snapshots and current master values are purposely distinguishable by time and meaning.

## Functional dependencies and candidate keys

The determinant lists below specify all key-based FDs for business attributes. PK is the primary candidate key; alternate unique natural/composite keys are listed where present. Stored generated keys used for conditional uniqueness (default_group and pending_item) are nullable, and therefore are not candidate keys for the complete relation.

| Relation | Candidate keys / determinants | Dependent business attributes |
|---|---|---|
| users | user_id; email | email, password hash, role, locale, active, lockout, session version, timestamps |
| customer_profiles | user_id | first/last names, phone, timestamps |
| delivery_zones | zone_id; name_en; name_ar | names, fee, time range, active, timestamps |
| addresses | address_id | customer, zone, address fields, timestamps |
| categories | category_id; name_en; name_ar | localized names, image, timestamps |
| products | product_id | category, bilingual content, image, type, active, timestamps |
| product_variants | variant_id; sku | product, labels, price, active, timestamps |
| option_groups | group_id; (product_id,name_en); (product_id,name_ar) | product, names, requirement, timestamps |
| product_options | option_id; (group_id,name_en); (group_id,name_ar) | group, names, surcharge, default/active, timestamps |
| suppliers | supplier_id; email | name, email, phone, active, timestamps |
| inventory_items | inventory_item_id; name_en; name_ar | supplier, localized names, unit, type, timestamps |
| stock | inventory_item_id | quantity, threshold, updated time |
| recipe_items | (variant_id,inventory_item_id) | required_quantity |
| option_recipe_items | (variant_id,option_id,inventory_item_id) | required_quantity |
| supplier_orders | supplier_order_id | inventory item, supplier at creation, quantity, status, actor, timestamps |
| carts | cart_id; customer_id | customer, version, updated time |
| cart_items | cart_item_id | cart, variant, quantity, notes |
| cart_item_options | (cart_item_id,option_id) | selection membership |
| orders | order_id; checkout_token | customer, delivery zone and historical names/fee/address, status, timestamps |
| order_items | order_item_id | order, purchased variant, quantity, historical price/names, notes |
| order_item_options | (order_item_id,option_id) | historic option names, surcharge |
| payments | payment_id; order_id; reference | amount, status, paid/refunded timestamp |
| promo_codes | promo_id; code | type, value, date range, minimum spend, limits, active, timestamps |
| promo_redemptions | order_id | promo, actual discount, redemption timestamp |
| stock_movements | movement_id | inventory, signed delta, type, order or supplier order, actor, reason, timestamp |
| audit_log | audit_id | actor, action, entity key/type, safe historical values, timestamp |

Each relation has atomic columns and key-dependent business attributes; no nonkey attribute of a current master relation determines another nonkey business attribute. Most relations meet BCNF under the stated business FDs. Historical supplier choice, price, name, fee and address are facts at a purchase/event time, so there is no invariant variant_id -> historical price or current zone_id -> historical fee across order lines. For the special case in which supplier receipt movements refer to a single supplier order, supplier_order_id determines receipt item and quantity when present; these are deliberate ledger facts enforced by triggers and unique nullable origin, not a global FD across all movements. Conditional generated keys are implementation aids, not independent business facts. JSON audit details describe an event and are not used as core relational master data.

## Transaction boundaries and database interfaces

Use READ COMMITTED and explicit product/variant/stock/promo locks. Procedures own BEGIN/COMMIT/ROLLBACK and return controlled SQLSTATE 45000 messages. See DECISIONS.md for exact procedure parameters, error recovery, audit actor and application access requirements. Atomic checkout consumes aggregate ingredient requirements with Sale movements, snapshots price/options/delivery, validates promo and compares server total against the previously confirmed quote, records Paid, transitions Building -> Placed, clears cart and commits. Decline/shortage/promo errors roll back. Receipt trigger inserts one Receipt movement. A cancellation reverses original Sale rows even after recipe edits, changes payment to Refunded and keeps promo redemption as a historical fact while excluding it from usage. All movements are immutable. Threshold-crossing audit records are automatic, and unique pending supplier order keys enforce duplicate prevention.

## Views and index rationale

v_variant_requirements and v_default_variant_requirements describe base/default recipe. v_product_availability is for default configurations. v_cart_requirements aggregates exact selected-option requirements across all configured cart items and is used by checkout. v_low_stock exposes threshold alerts and pending order. v_order_line_totals and v_order_totals aggregate extras before summing, preserving historical pricing. v_successful_sales excludes Building/Cancelled and covers Paid orders. v_sales_daily/v_sales_monthly aggregate UTC dates; v_top_customers and v_best_sellers aggregate over all dates while dated v_successful_sales/v_best_seller_lines support filtered rankings. v_pending_supplier_orders, v_promo_usage and v_inventory_history cover procurement, promo and ledger. Use promo redemption/order dates for report range filters.

Unique keys support account login, SKU/code lookups, alternate business identities and replay prevention. ix_products_catalog and ix_variants_catalog support category/activity and price filters. FK indexes support child joins, including recipe ingredient lookup and product option groups. ix_orders_customer_date supports order history, ix_orders_status_date admin fulfillment and sales. ix_supplier_orders_status supports pending report, ix_redemptions_promo_date redemption counts and reporting, ix_movements_item_time stock chronology. Search uses bound bilingual keyword predicates and whitelisted ordering. Phase 2 sample data supports EXPLAIN checks and report reconciliation. A1 catalog supplier relationships are traversed from variant recipe -> inventory item -> supplier.

## Database verification commands (Windows PowerShell)

Use the existing native MySQL 8.4 installation. The MySQL84 Windows service was observed running and responds on 127.0.0.1:3306. The installed client reports version 8.4.11. If the service stops, start MySQL84 through Windows Services using the existing installation. No additional database server is required.

From the repository root, configure the setup login path once using the existing authorized MySQL account (the example uses root). The native MySQL tool prompts locally for the existing password. An existing login path can also be supplied via the rebuild script's -LoginPath parameter.

    & 'D:\MySQL\MySQL Server 8.4\bin\mysql_config_editor.exe' set --login-path=finjan-setup --host=127.0.0.1 --port=3306 --user=root --password
    & 'D:\MySQL\MySQL Server 8.4\bin\mysql.exe' --login-path=finjan-setup --protocol=TCP --host=127.0.0.1 --port=3306 --execute="SELECT VERSION(); SHOW DATABASES LIKE 'finjan%';"

First build the isolated test schema and run the smoke test:

    & .\project-2304252-2304248-2304250-2304240\website\scripts\rebuild-db.ps1 -Smoke

Create the empty application schema separately:

    & .\project-2304252-2304248-2304250-2304240\website\scripts\rebuild-db.ps1 -Database finjan

The script finds mysql.exe on PATH or uses the verified D: installation. Override with -MysqlExe, -ServerHost, -Port or -LoginPath when needed. It accepts only finjan_test or finjan. If a named schema already exists, inspect it and confirm it belongs to this project before passing -Reset explicitly. This drops/recreates the selected schema. -Smoke is permitted only with finjan_test. Do not reset an unrelated native database. After confirming ownership, the smoke regression (with repeatable reset) is:

    & .\project-2304252-2304248-2304250-2304240\website\scripts\rebuild-db.ps1 -Reset -Smoke

The application uses its own local credentials later. Configure website/.env using .env.example and native server values, never the earlier container password or port. Phase 2 creates the sample DML and full database tests. No password should be committed or printed.

ERD regeneration: run python website/scripts/generate-erd.py from the submission root, then use Mermaid CLI 12.2.0 to export docs/erd.mmd to docs/erd.svg and docs/erd.png (scale 2). The CLI is a diagram-development tool and is not a runtime dependency.

# Project status — Phase 2 complete

Date: 2026-12-18. Branch: `phase-1`. Next chat: Phase 3 backend and bilingual functionality only.

## Completed

- Academic requirements re-read from the original one-page project brief. Phase 1 schema and editable ERD retained: 26 InnoDB tables, 16 views, 63 triggers, 15 stored procedures, 36 foreign keys and 3NF/BCNF reasoning. Physical schema is unchanged. Checkout UUID validation has been tightened.
- Native MySQL84 service and server 8.4.11 verified on 127.0.0.1:3306. The user configured `finjan_setup@localhost` through their DBeaver root connection, using the private `finjan-setup` login path with project-scoped grants. Both `finjan` and `finjan_test` were built on native MySQL. The project-owned schemas were inspected before reset.
- `database_DML.sql` repeatedly loaded on fresh DDL. The seed includes bilingual catalog data, measured recipes, variants, customization options, public Argon2id demo accounts with distinct salts, delivery zones, dated procurement, promotions and orders. The asset inventory and demo account documentation are in `SEED_DATA.md`.
- `website/tests/database/test_phase2.py` runs native MySQL constraint, trigger, history, reconciliation, rollback and multi-session concurrency tests. The test runner uses the native CLI login path. `website/requirements-test.txt` pins test dependencies. The application schema is reserved for development, and disposable test fixtures run only on `finjan_test`.
- `website/scripts/rebuild-db.ps1` accepts explicit `-Database finjan` or `finjan_test` with `-Seed`. The smoke and seed workflows cannot be combined. PowerShell parsed successfully and preflight guards rejected seed without an explicit schema, smoke on the application schema, and combined smoke/seed.

## Verified native seed counts

| Entity or state | Actual count |
|---|---:|
| Admins | 2 |
| Customers | 15 |
| Suppliers | 8 |
| Categories | 8 |
| Products | 64 |
| Variants | 176 |
| Inventory items | 40 |
| Delivery zones | 6 |
| Historical orders / months | 150 / 6 |
| Promo codes | 10 |
| Supplier orders | 25 |
| Low / empty stock | 7 / 1 |
| Stock movements | 786 |
| Unique demo hashes | 17 |
| Stock-ledger mismatches | 0 |

Order statuses: 1 Placed, 1 Preparing, 1 Ready, 1 Out for Delivery, 145 Delivered, 1 Cancelled. Supplier orders: 5 Pending, 15 Received, 5 Cancelled. Payments: 149 Paid, 1 Refunded. Native application report net sales: EGP **37,567.00** across 149 paid orders.

## Verification evidence

Executed from the repository root on MySQL 8.4.11:

```powershell
$submission = '.\project-2304252-2304248-2304250-2304240'
& "$submission\website\scripts\rebuild-db.ps1" -Database finjan_test -Reset -Smoke
& "$submission\website\scripts\rebuild-db.ps1" -Database finjan_test -Reset -Seed
& "$submission\website\.venv\Scripts\python.exe" -m pytest "$submission\website\tests\database\test_phase2.py" -q
& "$submission\website\scripts\rebuild-db.ps1" -Database finjan -Reset -Seed
```

Native smoke output (exit 0):

```text
mysql_version: 8.4.11
BASE TABLE: 26
VIEW: 16
triggers_count: 63
procedures_count: 15
PASS: schema, stock, reorder, receipt, shared ingredients, checkout, rollback, replay, reports, refund
```

Phase 2 final pytest output (exit 0):

```text
164 passed in 30.14s
```

Phase 2 DDL and DML rebuilt successfully more than twice on the test schema, and once from empty and again on confirmed demo-only application data. The seed ended with `Finjan seed loaded`. Each demo order was created using checkout, and the final order was cancelled using `cancel_order`. Both schemas were left cleanly seeded after the tests.

Tests enumerate 144 non-nullable base-table columns, 36 foreign keys and 48 unique indexes, including two generated conditional unique keys tested through specific cases. Direct test inputs exercise the 63 CHECK declarations through invalid inputs, immutable record guards or enforced snapshot values. They also exercise ENUM domains, defaults, catalog insert/update/delete, account and inventory audits, cart versions, order/supplier status boundaries, price/address snapshots, required and duplicate options, promotions, exact ingredient aggregation, partial-write rollback, token/replay, cancellations and independent dated report reconciliation. Multiple native sessions test shared-stock competition, promo limits, duplicate pending reorders and idempotent receipts. The first race run exposed actual transient MySQL 1213 deadlocks, requiring the planned bounded whole-call retry that later passed.

Representative EXPLAIN results on native seeded application data: the category/activity catalog query used `ix_products_catalog` (range) and `ix_variants_catalog` (ref), with temporary sorting for the cross-product variant price order. The date-filtered `v_successful_sales` query scanned 150 orders and aggregated snapshot lines before joining payment/redemption rows by key. Both plans are suitable at demo size. Reassess larger volumes and filtered aggregations if needed.

Historical Phase 1 container evidence remains in Git commit `1c03fa5` and `handoffs/phase-1.md`. The native setup is now the current verified environment. The original `log_bin_trust_function_creators` value was 0 and temporary value 1 was required during scoped-account trigger creation. After all builds it was restored to 0 through the user's existing local DBeaver root connection and confirmed by a native CLI query. Both schemas retained 150 orders and 15 procedures. DBeaver's localhost database tree displayed `finjan` and `finjan_test`, with the application tables expanded.

## Remaining work

Phase 3 implements Flask, all customer/admin routes and services, least-privilege application SQL grants, authentication, authorization, parameterized queries, server-side quotation, bounded transaction retry, localization, functional semantic Jinja templates, and route/unit integration tests. The private application-account password is pending Phase 3. The local `.env` currently contains native example values and an application password placeholder.

Actual product images, the five selectable design previews, final styling, full browser E2E, coverage, report PDF, README, member contribution placeholders and private remote submission remain in later phases. See `MASTER_PLAN.md` and the Phase 2 handoff.

# Project status — Phase 6 complete

Coverage extension (2026-12-20): eight additional backend edge-case tests raised measured Python statement coverage to **100.00%** (896/896 statements, zero missed) across eight modules. The full native gate passed 164 database tests, 66 application tests and 478 browser checks. The expanded results and original fresh-build baseline are retained in the report and [verification evidence](PHASE6_VERIFICATION.md).

Date: 2026-12-19. The submission-root README and editable HTML/CSS academic report with 71-page PDF are present. Phase 6 created 46 real bilingual screenshots from the native test application to cover the additional academic report screens. The academic report preserves placeholders for the names, roles and actual contributions of all four known student IDs.

The isolated checkout installed the pinned Python and browser requirements, compiled translations and reproduced the report with local assets. On 2026-12-20, both clean native test-only DDL builds succeeded, including the original smoke and demo seed. With the DBA's restoration of the original trigger setting and restricted procedure grants verified, the full gate on the newly installed DDL exited 0: 164 database tests (32.56s), 58 application tests (27.26s), 95.31% backend coverage and 478 bilingual Chrome interactions with the included axe checks clean. All 26 development table checksums matched their pre-DDL values. Both schema object sets, restricted runtime identities, seven grants each, original global setting 0 and final test seed were verified.

The verified submission package is committed for the [private GitHub repository](https://github.com/moustafa-ash/project-2304252-2304248-2304250-2304240) on `main`. Group member names, roles and contributions remain placeholders for the group to complete. See [Phase 6 verification](PHASE6_VERIFICATION.md) and [final handoff](handoffs/phase-6.md).

## Phase 5 complete (historical)

Date: 2026-12-19. Branch: `phase-1`. The approved Bayt Al-Bun bilingual storefront and photographic Alexandria balcony hero are retained. The verified Phase 5 implementation is `b240849088ec2ca80d698d543fc2ec7bd8dee536`.

The full single-command gate `website/.venv/Scripts/python.exe website/scripts/verify.py`, run from the submission folder, exited 0. Native MySQL Phase 1 smoke passed, all 164 database cases passed in 40.01s, and all 58 unit/native application cases passed in 36.43s. Backend statement coverage was **95.31%** (854/896 statements), meeting the required 85%. Both languages passed the six complete desktop/tablet/mobile Chrome scenarios with 478 screen/interaction checks. The included axe WCAG A/AA audits reported zero violations. Ruff lint and format, dependency consistency, JavaScript syntax, the translation catalog and all 72 distinct local seed images passed their checks. [Phase 5 evidence](PHASE5_VERIFICATION.md) includes exact results and new screenshots.

The test gate compared checksums of all 26 development tables before and after the full execution, verifying identical values. It restored `finjan_test` to 150 orders, 64 products and eight categories. The same counts were confirmed for `finjan`; both schemas retain 26 tables, 16 views, 63 triggers and 15 routines and the two restricted accounts retain seven public procedure grants apiece. The global trigger-creation setting remains 0. The isolated browser server stopped. The verified development Flask app was restarted on port 5000 and returned 200 in English LTR and Arabic RTL. Both saved Preview 4 references returned 200. Phase 6 is the remaining report, README rebuild and private submission phase.

## Phase 4B reference (historical)

Date: 2026-12-19. Branch: `phase-1`. **Approved Preview 4 — Bayt Al-Bun (بيت البن), realistic photographic hero.**

The actual Flask/Jinja application at [Arabic storefront](http://127.0.0.1:5000/ar/) and [English storefront](http://127.0.0.1:5000/en/) now implements the selected visual system throughout the bilingual customer and administrator workflows. The imagery library includes 64 unique product photos and eight category photos at their seeded paths. The home panorama, pausable animated water, birds and steam, featured carousel, searchable and paginated catalog, grouped customization, relevant suggestions, V60 calculator, FAQ, story and simulated contact preview are integrated into the real application.

The visual implementation preserves the Phase 3 runtime grants, database constraints and transactions, signed server quotation, persistent native cart, simulated payment, customer account/ownership and admin operations. A localized standalone error page can render when database authentication or connection is unavailable. Phase 4B native and browser checks, asset inspection and screenshots are in [UI_VERIFICATION.md](UI_VERIFICATION.md). The subsequent comprehensive verification is recorded above.

The final native application rerun passed **34 tests in 12.92 seconds** (14 unit and 20 actual native MySQL integration cases). The complete Chrome workflow run passed all six locale/viewport combinations, with **430 screen and interaction checks** and zero reported violations in the included axe WCAG 2.0/2.1 A/AA spot checks. Both desktop sessions exercised real administrator CRUD, upload, recipe, procurement and stock operations. All six sessions exercised the real customer workflow and exact EGP 309.75 quote. The 72 seeded image files were verified as distinct, decodable WebPs and visually checked against the seeded catalog.

Six further clean-demo browser checks verified the final report layouts/labels and identifier formatting, localized 404 pages, and clean catalog/admin captures. Native MySQL84 is running, with both schemas at 150 orders, 64 products and eight categories and global trigger setting 0. The real website and both saved Preview 4 references returned 200 after the test-only schema was restored. The test-only browser server has been stopped.

## Phase 4A reference (historical)

The [revised preview](http://127.0.0.1:8001/preview-4/) pairs the animated illustrated balcony with nine photorealistic product images. The optional photographic variant was subsequently approved. Arabic uses Lalezar headings and Alexandria text. The bilingual V60 guide uses a one-to-four-cup slider. The expanded browser suite passed 20 runs and the read-only catalog and unit checks passed 14 tests. See [revision evidence](DESIGN_PREVIEWS.md).

## Phase 4A verified previews

Compare the [photographic hero](http://127.0.0.1:8001/preview-4/?hero=photo&lang=ar) with the [saved illustrated hero](http://127.0.0.1:8001/preview-4/?lang=ar). The two versions share the same menu, products, navigation and brew guide.

All five directions are available in the [bilingual gallery](http://127.0.0.1:8001/). The existing Python service on 8000 was left intact. [Preview verification](DESIGN_PREVIEWS.md) includes individual links, ten screenshots, commands, the parallel-load issue and the sequential rerun. Final Phase 4A result was 20 passing browser flows plus 14 passing unit and read-only native catalog checks. Both schemas retained 150 orders. No database reset or Flask change occurred during 4A. The subsequent explicit user selection authorized Phase 4B.

## Phase 3 verified implementation (2026-12-18)

- Implemented Flask factory, PyMySQL connection/transaction/retry layer, authentication, ownership and role checks, localized catalog/customer/admin routes, persistent cart and exact ingredient quotes, simulated signed checkout, orders, catalog and inventory management, procurement, promotions and Cairo date-filtered reports. Semantic Jinja templates render English LTR and Arabic RTL content. Runtime dependencies and local startup instructions are in `BACKEND_SETUP.md`.
- Resumed from the prior Phase 3 implementation `cd35a386a5f086d2ae2971c82a1e583bb83fa7de` after the local desktop administrator connection became accessible. Verified native MySQL84 `8.4.11`, TCP `127.0.0.1:3306`, authenticated project setup principal, the existing DBeaver `root@localhost` connection, original global `log_bin_trust_function_creators=0` and absence of both intended runtime user names. Temporarily enabled scoped trigger creation and ran only test-schema DDL rebuilds. Applied the ignored private runtime-grants file via DBeaver's native script runner and the user's MySQL 8.4.11 client home. Both app/test accounts authenticated. No development schema reset was performed.
- Live application tests caught empty PyMySQL result tuples that could not be concatenated in Jinja. Fixed the database read model to always return a list and reuse one autocommit connection per app/request context. Dedicated procedure and mutation connections remain separate. Expanded the suite to 13 unit and 20 real native integration cases (33 total), including independent dated report reconciliation, exact EGP 309.75 checkout/payment, the shared 277 g coffee deduction/refund, invalid admin operations and direct runtime privilege denial. The admin-fulfillment test now creates its own placed order so it is repeatable.
- Added a guarded, test-only `-Database finjan_test -Reseed` mode to restore disposable sample rows while preserving existing runtime grants. Both guards for missing explicit schema and development reseed rejected before any SQL. Final reseed retained seven public procedure EXECUTE grants per runtime account, and verified direct stock/order/role mutations and cross-schema SELECT are denied for each account. Both schemas have 150 orders and 15 routines after testing.
- The user stopped desktop automation by pressing Escape. No further desktop actions were taken. The user subsequently restored `log_bin_trust_function_creators` through the existing authorized administrator connection. Native CLI confirmed the original value 0 and both schemas retained 150 orders and 15 routines. The native setting and test data are fully restored.

Actual Phase 3 commands from the repository root and results:

```powershell
$website = '.\project-2304252-2304248-2304250-2304240\website'
& "$website\scripts\rebuild-db.ps1" -Database finjan_test -Reset -Smoke
& "$website\scripts\rebuild-db.ps1" -Database finjan_test -Reset -Seed
& "$website\.venv\Scripts\python.exe" -m pytest "$website\tests\database\test_phase2.py" -q
& "$website\scripts\rebuild-db.ps1" -Database finjan_test -Reset -Seed
# DBA applies the private runtime grants after the final DDL rebuild.
& "$website\scripts\rebuild-db.ps1" -Database finjan_test -Reseed
& "$website\.venv\Scripts\python.exe" -m pytest "$website\tests\application" -q
& "$website\scripts\rebuild-db.ps1" -Database finjan_test -Reseed
```

- Native Phase 1 smoke: `PASS: schema, stock, reorder, receipt, shared ingredients, checkout, rollback, replay, reports, refund` (exit 0, 26 tables, 16 views, 63 triggers, 15 routines).
- Native Phase 2 regression: `164 passed in 39.46s` (exit 0).
- Final Phase 3 application suite: `33 passed in 15.77s` (exit 0, no skips). The earlier first native application run before the read-model fix exposed an empty tuple template failure. A repeat against previously mutated fixtures exposed a test that relied on the seed Placed order; the test was replaced with its own checkout fixture. Final suite ran on a freshly reseeded test schema.
- An actual short-lived local HTTP server using the development runtime principal returned HTTP 200 for `/en/`, `/ar/` and `/ar/product/9` with verified locale, direction or Arabic product content. Both development and test database principal checks returned the expected `@localhost` identity, 150 orders and seven public procedure EXECUTE grants. Four direct-write/cross-schema checks per account were denied. No development data was modified by test fixtures.
- Flask registered 25 routes including the static endpoint, templates compiled, Python compilation passed and `pip check` returned `No broken requirements found`. Git scan checked 54 candidate tracked files for private generated credential values and ignored file paths, finding zero matches.

Implementation, acceptance verification and environment cleanup are complete. See `handoffs/phase-3.md` and `BACKEND_SETUP.md`. Phase 4A is a separate design-only phase and must stop after showing five live bilingual previews for user selection.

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

## Remaining work recorded at end of Phase 2 (historical)

Phase 3 implements Flask, all customer/admin routes and services, least-privilege application SQL grants, authentication, authorization, parameterized queries, server-side quotation, bounded transaction retry, localization, functional semantic Jinja templates, and route/unit integration tests. The private application-account password is pending Phase 3. The local `.env` currently contains native example values and an application password placeholder.

Actual product images, the five selectable design previews, final styling, full browser E2E, coverage, report PDF, README, member contribution placeholders and private remote submission remain in later phases. See `MASTER_PLAN.md` and the Phase 2 handoff.

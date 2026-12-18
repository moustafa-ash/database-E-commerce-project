# Project status — Phase 1 complete

Date: 2026-12-18. Branch: phase-1. Next chat: Phase 2 only.

## Completed

- Git initialized in the specified existing project directory; official one-page brief retained unchanged and excluded from publication.
- Phase 1 verified the schema using MySQL 8.4.13 in an isolated container, with an empty application schema and disposable smoke fixtures in the test schema.
- database_DDL.sql creates 26 InnoDB base tables, 16 views, 63 triggers and 15 stored procedures (7 public transactional entry points and 8 internal helpers).
- Editable ERD and PNG/SVG rendered with Mermaid CLI 12.2.0; 26 entities, 36 foreign keys, PNG 1568 x 2814. Visually inspected scaled preview. Full SVG is suitable for zoom. Use additional partial ERD views in the final report if necessary for print legibility.
- MASTER_PLAN.md, DECISIONS.md, REQUIREMENTS_MATRIX.md, DATABASE_DESIGN.md and root AGENTS.md document the agreed scope, all phase objectives, relational design, FDs, normalization, routines, locking, traceability, and execution policy.

## Verification evidence

Historical commands ran successfully from the repository root on actual MySQL 8.4.13 before the rebuild script was switched to native MySQL (PowerShell):

    & .\project-2304252-2304248-2304250-2304240\website\scripts\rebuild-db.ps1 -Reset -Smoke
    & .\project-2304252-2304248-2304250-2304240\website\scripts\rebuild-db.ps1 -Database finjan -Reset
    python .\project-2304252-2304248-2304250-2304240\website\scripts\generate-erd.py

Final database output (exit 0):

    mysql_version
    8.4.13
    TABLE_TYPE       object_count
    BASE TABLE       26
    VIEW             16
    triggers_count
    63
    procedures_count
    15
    supplier_order_id status
    1                 Received
    1                 Received
    order_id
    2
    2
    order_id status
    2        Cancelled
    2        Cancelled
    smoke_result
    PASS: schema, stock, reorder, receipt, shared ingredients, checkout, rollback, replay, reports, refund

The smoke script contains assertions for genuine database errors (negative stock, fractional pieces, NOT NULL, terminal receipt edit), initial stock/cart creation, low-stock tracking, idempotent supplier receipts, measured ingredient aggregation including drinks and bags of beans, payment decline rollback, replay protection, successful sale payments and totals, historical recipe change cancellation, refund and promo release. Both test and application schema rebuilt successfully. DDL was rebuilt multiple times during development. The generated files remain in the submission folder.

## Native MySQL setup for Phase 2

The user confirmed they already have a native MySQL installation. Verified native client version 8.4.11 at D:\MySQL\MySQL Server 8.4\bin\mysql.exe, Windows service MySQL84 running, and a server response on 127.0.0.1:3306 (authentication required). No authenticated login or schema changes have been performed on the native server. The previous Phase 1 test output applies to the container only.

Native MySQL is now the project's database environment. The rebuild script and environment example have been updated; the obsolete Compose configuration has been removed. Configure the existing user's local login path as documented in DATABASE_DESIGN.md, inspect any existing project schema names, initialize native finjan and finjan_test without destructive resets, and rerun the smoke test on native MySQL before completing Phase 2. Replace the ignored Docker-era .env settings with native settings before using the application/test environment. The prior container and its local data have not been changed.

Native setup change verification: PowerShell parser passed, the smoke guard rejected the application schema, and a missing client was rejected before any SQL execution. Authenticated native database smoke tests remain pending.

## Open work

Phase 2 is responsible for real demo data and the exhaustive direct constraint, trigger, transaction, concurrency and report tests. Phase 1 does not establish that all constraints or race conditions have been tested. No app, final UI, DML, full suite, report PDF, README or remote repository exists yet. Backend role enforcement, quote computation, retry, and restricted MySQL application principal belong to Phase 3. The direct SQL fixtures are test-only, not demo credentials. Review schema issues discovered by tests and fix them before Phase 2 is complete. Design selection still required at the end of Phase 4A.

Use Git log for the implementation and handoff commit identities. See handoffs/phase-1.md for the Phase 2 prompt.

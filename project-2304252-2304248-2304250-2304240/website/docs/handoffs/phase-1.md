# Phase 1 handoff — Phase 2 prompt

Copy the following into a new execution chat in the same project workspace.

# ROLE
You are a senior full-stack engineer and database architect continuing the approved Finjan | فنجان bilingual coffee store university project.

# PROJECT DIRECTORY
D:\Database lab\Project-2304252-2304248-2304250-2304240

Work only inside this directory. Submission folder: project-2304252-2304248-2304250-2304240.

# CURRENT TASK
Execute Phase 2 — Sample data (database_DML.sql) and exhaustive database testing only. The master plan has been approved. Do not restart planning or implement Phase 3.

# REQUIRED CONTEXT
Before modifying anything, read the complete original DB Project Fall2026.pdf, root AGENTS.md, and the files under the submission folder's website/docs/: MASTER_PLAN.md, PROJECT_STATUS.md, DECISIONS.md, DATABASE_DESIGN.md, REQUIREMENTS_MATRIX.md, handoffs/phase-1.md. Inspect database_DDL.sql, website/scripts/rebuild-db.ps1, website/tests/database/phase1_smoke.sql, website/.env.example and Git status/history. Preserve existing work. Check actual MySQL and values without printing credentials.

# VERIFIED PREVIOUS PHASE
Phase 1 implementation commit 31e653f0dd6f6bebba3734e861cccd3af2c82bce on branch phase-1; subsequent documentation and native-MySQL setup changes follow it. The final DDL built 26 InnoDB tables, 16 views, 63 triggers, 15 procedures on MySQL 8.4.13 using a container during Phase 1. Editable ERD plus SVG and PNG, design/normalization and traceability documented. Fresh test/application rebuilds exited 0. Real smoke result: PASS: schema, stock, reorder, receipt, shared ingredients, checkout, rollback, replay, reports, refund. It also asserted negative stock, invalid piece measurement, required name, terminal supplier order, promo release, cart state and report values. These are historical results from Phase 1's database environment. Do not claim exhaustive tests, concurrency or native execution have been verified. No DML, backend, final UI, report or remote yet.

# NATIVE MYSQL ENVIRONMENT — REQUIRED
The user explicitly requested their existing native MySQL, so use the installed MySQL84 Windows service and do not start Docker. Native mysql.exe is at D:\MySQL\MySQL Server 8.4\bin\mysql.exe (client version 8.4.11). MySQL84 is running and its native server responds on 127.0.0.1:3306. Authenticated server version, credentials and existing schemas have not been verified. Use the user's existing authorized native database account and configure the local finjan-setup login path per DATABASE_DESIGN.md (or pass an existing login path using -LoginPath). If authentication requires user input, request local credential entry without collecting or printing passwords in chat. The old ignored .env contains container-era settings; use the native .env.example values, not port 33077 or the old generated password. Preserve all existing unrelated databases. Before resetting, verify that each named schema is project-owned.

From the repository root, first check native server version and existing schemas:

    & 'D:\MySQL\MySQL Server 8.4\bin\mysql.exe' --login-path=finjan-setup --protocol=TCP --host=127.0.0.1 --port=3306 --execute="SELECT VERSION(); SHOW DATABASES LIKE 'finjan%';"

Initialize fresh native schemas (omit -Reset on first use):

    & .\project-2304252-2304248-2304250-2304240\website\scripts\rebuild-db.ps1 -Smoke
    & .\project-2304252-2304248-2304250-2304240\website\scripts\rebuild-db.ps1 -Database finjan

Rerun native smoke and Phase 2 tests with -Reset only on confirmed project-owned schemas. Record native version and actual execution results.

# PHASE 2 OBJECTIVES
1. Create database_DML.sql in the submission root. It must run cleanly on a fresh Phase 1 schema with a documented re-runnable clean-database workflow. The seed requires at least 2 admins, 15 customers, 8 suppliers, 8 categories, 60 distinct products, 140 variants, 40 inventory items, 6 Alexandria delivery zones, 150 historical orders over six months, 10 promo codes and 25 supplier orders. Include both Arabic and English names/descriptions/options; hot and iced drinks, specialty beans, equipment; realistic sizes, milk/sugar/shots, package weight/grind, shared measured recipe inventory and packaging. Include low/out-of-stock items and all procurement and promo states. Use real Argon2id-hashed demo passwords (record demo credentials for Phase 6 README, never actual user secrets). Use local assets or deterministic paths with an image-asset inventory for the UI phase. Preserve historical prices, addresses and ledger reconciliation. Use valid procedure paths/controlled historical fixture timestamps rather than tampering with final order status; maintain movement and payment integrity. Ensure date-relative active/exhausted/expired/future/inactive promotions and all order/supplier statuses.
2. Extend the project reset workflow to load DML safely on an explicitly named project schema. Add reproducible pytest or SQL database tests (including Python multi-connection real-MySQL concurrency tests). Use a dedicated finjan_test schema and safe explicit reset, separate fixture data, no arbitrary database drops. Add only necessary test dependencies in a project-local venv and record exact setup/test commands. Keep Phase 1 smoke regression.
3. Test each declared NOT NULL, UNIQUE, CHECK, FOREIGN KEY, ENUM/domain restriction and relevant defaults and every trigger with applicable positive/negative paths. Catalog validation, duplicate options, whole pieces, supplier and historical status guards, audits, snapshots, role rules, cart version, promo constraints and all transactional procedures. Verify valid and invalid checkout, all-or-nothing rollback for stock shortage, malformed/expired/inactive/overused promo, payment decline and stale/mismatched quote; inspect the actual relevant pre/post rows. Verify ingredient deduction for variants, extras, substitution and shared stock. Concurrent checkouts for last available unit/ingredient must produce exactly one success and no negative stock; also concurrent promo-limit use and duplicate pending supplier orders/receipts. Exercise replay and idempotent cancellation, restore original movement amounts even after recipe edits. Test report numbers against independently computed known fixtures, date filters and cancelled/refunded exclusions. Verify fresh full DDL + DML rebuild at least twice. Apply minimal schema fixes if tests expose bugs, regenerate ERD and documentation when physical schema changes. Document actual counts, exact test commands and output.
4. Ensure Phase 1 behavior still passes, review EXPLAIN for representative searches/reports, verify secret exclusions, update PROJECT_STATUS.md, DECISIONS.md, REQUIREMENTS_MATRIX.md (and DATABASE_DESIGN.md where applicable). Keep agreed public procedure signatures unless a tested, documented correction is necessary. Create meaningful commit test(db): seed bilingual coffee catalog and verify database integrity.

# ACCEPTANCE CRITERIA
All Phase 2 seed counts and scenarios verified against real MySQL 8.4, all required tests pass with no unresolved required skips. Show actual test results including concurrency and dataset counts. Application schema can be seeded separately. Report any residual limitations accurately. No website routes or final design work this chat.

# COMPLETION
Save website/docs/handoffs/phase-2.md with actual state, commit hash, test output, environment and detailed Phase 3 prompt. Commit the handoff and show current Git status. Output a full copy-paste-ready Phase 3 prompt (backend and bilingual functionality only) and STOP. If blocked, record exact blocker and continuation prompt for unfinished Phase 2. Never claim unverified success or move to next phase automatically.

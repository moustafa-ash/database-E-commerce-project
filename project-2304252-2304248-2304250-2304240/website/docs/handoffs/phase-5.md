# Phase 5 handoff — Phase 6 prompt

Copy this document into a new execution chat when ready to begin Phase 6.

## Role, directory and scope

Continue as the senior full-stack engineer, database verification lead and academic submission editor for Finjan | فنجان, the bilingual coffee store for Alexandria National University, Faculty of Engineering, Introduction to Database Systems, Fall 2026. The approved design is Preview 4, Bayt Al-Bun (بيت البن), with the realistic photographic Alexandria balcony hero.

Work inside `D:\Database lab\Project-2304252-2304248-2304250-2304240`. The exact lowercase submission folder is `project-2304252-2304248-2304250-2304240`.

Execute **Phase 6 only** after the user requests it. Complete the English academic report, reproducible README, submission package, fresh verification and new private GitHub repository described in MASTER_PLAN.md and AGENTS.md. Preserve the approved visual design, five saved previews and existing development data. Do not invent names, roles or contributions of group members. The group IDs are 2304252, 2304248, 2304250 and 2304240.

## Read before making changes

Read the complete original `DB Project Fall2026.pdf`, root AGENTS.md, website/docs/MASTER_PLAN.md, PROJECT_STATUS.md, DECISIONS.md, REQUIREMENTS_MATRIX.md, DATABASE_DESIGN.md, SEED_DATA.md, BACKEND_SETUP.md, DESIGN_PREVIEWS.md, UI_VERIFICATION.md, PHASE5_VERIFICATION.md, handoffs/phase-3.md, handoffs/phase-4a.md, handoffs/phase-4b.md, and this handoff. The original PDF governs the academic requirements. Inspect the current Git branch/status, actual SQL and DML files, ERD assets, Flask code, verification script, stored tests and native database. Preserve user changes. Review both locale directions on the actual website and use the existing screenshot evidence as the starting point for the report.

## Verified baseline

- Phase 3 implementation `e8114cb5f06b23c0e528689f9548283dc5d75683`.
- Phase 4A selected photographic hero `508eec1b43320dfcfad18c26b287a92ec95ff3de`, with the illustrated reference retained.
- Phase 4B implementation `ee39b349824421e7b1e2e8429e046e3a880b215d`.
- Phase 5 implementation **`b240849088ec2ca80d698d543fc2ec7bd8dee536`** on `phase-1`. This handoff and supporting verification documentation follow in the documentation commit.

The real site serves native catalog/customer/cart/checkout/order and administrator workflows with bilingual Arabic RTL/English LTR templates and a consistent approved visual identity. Prices, stock, discounts and checkout remain authoritative on the server. Real payment details are never collected. The contact preview remains local and simulated. Phase 5 adds type/length and strict checkout-action validation, separates test uploads and extends native and browser security/concurrency regression coverage. Both original SQL files, the stored procedure interfaces, templates, final image library and five preview source trees were preserved.

### Phase 5 verified run

From the lowercase submission root:

```powershell
& .\website\.venv\Scripts\python.exe website\scripts\verify.py
```

Actual result `Phase 5 verification passed`, exit 0. It verifies schema object names and both runtime identities, compares checksums for all 26 development tables, uses `rebuild-db.ps1 -Database finjan_test -SmokeExisting` and `-Reseed`, runs the database suite, reseeds, runs the application suite with the 85% backend coverage threshold, reseeds, starts the isolated loopback browser server on port 5001, runs all browser scenarios, stops the test server, reseeds and checks the final state.

| Check | Result |
|---|---|
| Original Phase 1 smoke | PASS: schema, stock, reorder, receipt, shared ingredients, checkout, rollback, replay, reports, refund |
| Phase 2 native SQL suite | 164 passed in 40.01s |
| Complete Phase 3–5 application suite | 58 passed in 36.43s |
| Backend statement coverage | 95.31%, 854/896 statements, required 85% |
| Real English/Arabic browser suite | Six scenarios, 478 screen/interaction checks, zero reported axe violations in the included WCAG 2.0/2.1 A/AA checks |
| Supporting checks | pip check, Ruff E4/E7/E9/F/I lint, 15-file Python format check, Node syntax, compiled Arabic translation and 72 distinct decoded seed WebPs |

There were no skipped or failed required cases. The browser totals were 103 checks per desktop scenario, 69 per tablet and 67 per mobile. The actual purchase flow reached EGP 309.75 with BREW15, including decline/approve, stock and payment reconciliation. Separate native connections tested competing shared ingredients, promo limits, duplicate procurement and rollback. Separate Flask clients raced duplicate checkout submission, cancellation and receipt. Browser and native tested all A1–A5 and C1–C5 requirements, including authorization, ownership, CSRF, expiry/revocation, stale price/fee/promotion, tampering, unsafe upload, boundary inputs and report reconciliation. See PHASE5_VERIFICATION.md for the coverage breakdown, actual commands, screenshots and test scope. Forty new captured JPEGs are in `website/docs/phase5/`. Earlier clean-demo captures are in `website/docs/phase4b/`, referenced in UI_VERIFICATION.md. New browser evidence contains fictional workflow data and may show products created earlier in the same test run.

### Native environment and preservation

MySQL84 Windows service is running MySQL 8.4.11 on 127.0.0.1:3306. Native client `D:\MySQL\MySQL Server 8.4\bin\mysql.exe`, private saved setup login path `finjan-setup` authenticates as `finjan_setup@localhost`. The ignored local `.env` supplies the separate runtime users `finjan_app` and `finjan_test_app`. Never expose credentials, commit private runtime-grants.sql or include ignored uploads/caches. Both authenticated to their own schema with seven public procedure EXECUTE grants. The global `log_bin_trust_function_creators` setting was 0 and remains 0. The existing installed DDL had matching names for all 26 tables, 16 views, 63 triggers and 15 procedures per schema, so Phase 5 used the original smoke and reseeds on that installed schema, preserving grants and avoiding server-wide changes. The fresh DDL installation from documented README instructions is a Phase 6 requirement.

The final gate matched every development table checksum against its baseline. `finjan` and `finjan_test` each contain 150 orders, 64 products and eight categories. The isolated test server was stopped and the development storefront was restarted using verified Phase 5 code. [English](http://127.0.0.1:5000/en/) and [Arabic](http://127.0.0.1:5000/ar/) returned 200 and their expected directions. The [photographic](http://127.0.0.1:8001/preview-4/?hero=photo&lang=ar) and [illustrated](http://127.0.0.1:8001/preview-4/?lang=ar) references also returned 200. Public fictional application demo accounts are in SEED_DATA.md.

The installed project virtual environment uses Python 3.14.4. Updated `requirements-test.txt` pins pytest, pytest-cov and Ruff; coverage 7.18.0 was installed by pytest-cov. For browser verification, follow UI_VERIFICATION.md for Chrome, Playwright Node module and axe-core setup; `verify.py` chooses the existing local setup module path and writes the default `docs/phase5` captures. There is no Docker dependency.

## Phase 6 objectives and acceptance criteria

1. Create a professional, readable English academic report from editable HTML/CSS source printed to `report.pdf` using Chromium. Include the university, faculty, course/semester, project/group, cover, group table with each known student ID and editable placeholders for name, role and actual contribution, domain and business assumptions, all A1–A5/C1–C5/D1–D3 requirements, ERD and cardinalities, relational schema and data dictionary, all functional dependencies, primary/candidate keys and explicit 1NF–3NF lossless reasoning and BCNF assessment. Explain database constraints, triggers, views, routines, transaction boundaries, shared recipe inventory, checkout and supplier concurrency, security and least privilege, Flask architecture, bilingual/localization design, dated report reconciliation, the actual native and browser results, coverage, traceability, limitations and conclusion. Include actual readable screenshots of every required customer and administrator screen in English and Arabic. Use the verified Phase 4B and Phase 5 captures together with new real captures where needed, preserving the approved design. Use the existing editable Mermaid/SVG/PNG ERD in the report and retain editable report source and screenshot assets in the submission folder. Inspect every PDF page for legibility, overflow, missing glyphs, proper page breaks and accurate labels. Do not infer actual group contributions; leave placeholders where the user has not supplied information.
2. Write `README.md` inside the submission folder as the complete Windows-first setup and run guide. Include prerequisites, project layout, virtual environment and pinned dependencies, native MySQL84 service, scoped setup and runtime accounts, saved login path, local environment template, DDL/DML creation (explicit schema), grants, trigger-setting restoration, startup and review URLs, fictional demo logins, sample product/option/promo/zone/payment flow, Arabic/English switch, admin workflows and stock examples, tests, report and preview regeneration, and troubleshooting. Include exact reproducible browser prerequisites (Chrome, Playwright and axe-core) and the one-command gate. Keep private credentials in ignored local files.
3. Perform the full README-based fresh rebuild in an isolated fresh checkout inside the project directory. Use the explicitly authorized test schema only for destructive test resets. Verify credentials, schema identity and scope before any reset. Follow DATABASE_DESIGN.md and BACKEND_SETUP.md for the existing native setup account and authorized DBA setting/grant procedure when fresh DDL requires it. Check and restore the original server setting, reapply the restricted runtime test procedure grants after a DDL rebuild, run native Phase 1 smoke, seed and the complete Phase 5 gate on real MySQL, and record actual command output/exit codes. Never reset `finjan` to verify the README. Confirm the development data is preserved and the disposable schema is clean and original setting restored. Validate the final PDF from the fresh checkout and ensure the README alone suffices.
4. Confirm the exact submission folder contains `report.pdf`, `database_DDL.sql`, `database_DML.sql`, `website/` and `README.md` plus the approved editable report/ERD/screenshots. Verify every requirement against the original one-page project PDF and add final traceability, actual commands/results, scope and limitations to documentation. Review Git candidate paths and contents for private passwords, .env, runtime grants, cache, local test uploads, or unrelated user data. Preserve the real source and necessary assets. Commit logically with `docs`/submission scope.
5. Create the approved new **private** GitHub repository for this verified project. Publish the verified submission package, check remote visibility is private and verify the uploaded commit and required files. Do not publish other databases or local secrets. Report the private repository URL, exact final commit, tests, PDF path and actual remaining placeholders. If the authorized repository creation or verification is blocked, record the exact blocker and provide a same-phase continuation prompt.

Stop after completing Phase 6 and providing the final submission links and verification evidence. Do not invoke Phase 6 until the user explicitly requests it in a new turn.

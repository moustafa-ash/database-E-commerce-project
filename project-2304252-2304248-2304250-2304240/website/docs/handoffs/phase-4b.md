# Phase 4B handoff — Phase 5 prompt

Copy this document into a new execution chat when you are ready for Phase 5.

## Role and current task

Continue as the senior full-stack engineer and database verification lead for the approved Finjan | فنجان bilingual coffee store university project. The design identity is Preview 4, Bayt Al-Bun (بيت البن), with the new realistic photographic Alexandria balcony hero explicitly chosen by the user.

Work within `D:\Database lab\Project-2304252-2304248-2304250-2304240`. The submission folder is `project-2304252-2304248-2304250-2304240`.

Execute **Phase 5 only** — the full end-to-end verification, critical hardening, complete native regressions and coverage gate described in the master plan. Preserve Phase 4B's approved design and the five standalone preview references. Do not start Phase 6, generate the final academic report/README, publish the repository or invent team member contributions.

## Required reading and baseline

Read root AGENTS.md, the complete original DB Project Fall2026.pdf, website/docs/MASTER_PLAN.md, PROJECT_STATUS.md, DECISIONS.md, REQUIREMENTS_MATRIX.md, DATABASE_DESIGN.md, SEED_DATA.md, BACKEND_SETUP.md, DESIGN_PREVIEWS.md, UI_VERIFICATION.md, handoffs/phase-3.md, handoffs/phase-4a.md and this handoff. The original PDF governs the academic requirements. Inspect Git status and branch, the actual application source, SQL scripts, tests and native database before changing anything. Preserve user changes.

Verified commits:

- Phase 3 backend implementation `e8114cb5f06b23c0e528689f9548283dc5d75683`.
- Phase 4A approved photographic hero `508eec1b43320dfcfad18c26b287a92ec95ff3de`, with the illustrated reference retained.
- Phase 4B actual implementation `ee39b349824421e7b1e2e8429e046e3a880b215d` on `phase-1`. The Phase 4B handoff follows as a documentation commit.

The site serves real database catalog, configurable products, persistent cart, signed quote/payment simulation, accounts, addresses, order tracking/cancellation and administrator catalog, recipes, stock, supplier orders, promos, delivery zones, fulfillment and reports. All customer and admin templates share the approved visual identity and both locale directions. The catalog has 64 unique generated product photos and eight unique category photos, all decoded and checked against actual seeded paths. The homepage uses the photographic hero, separate canvas sea reflections, animated steam and birds, pausable featured carousel and full searchable catalog. The brewing slider, story, FAQ and local simulated contact preview are integrated. The database schema, DML and restricted grants are unchanged from Phase 3. Product estimates help presentation, and the backend remains authoritative for all price, stock, promo and checkout operations.

The local review site was left running at [English](http://127.0.0.1:5000/en/) and [Arabic](http://127.0.0.1:5000/ar/). Both returned HTTP 200. Use the public customer and admin demo logins in SEED_DATA.md. The [photographic selection](http://127.0.0.1:8001/preview-4/?hero=photo&lang=ar) and [saved illustrated alternative](http://127.0.0.1:8001/preview-4/?lang=ar) also returned HTTP 200. The test-only server was stopped.

## Native environment and verified results

The existing MySQL84 service runs MySQL 8.4.11 on TCP 127.0.0.1:3306. Native client is `D:\MySQL\MySQL Server 8.4\bin\mysql.exe`. The saved private login path `finjan-setup` verifies the project-restricted setup principal `finjan_setup@localhost`. The existing ignored local environment supplies the separate restricted runtime principals `finjan_app` and `finjan_test_app`. Never print, copy or commit their secrets. No Docker service is needed. Check identity, schema ownership, permissions and original trigger setting before any reset. Development must remain untouched by test resets/writes. Only `finjan_test` is disposable.

Final verified counts after restoring test fixtures:

| Schema | Orders | Products | Categories |
|---|---:|---:|---:|
| finjan | 150 | 64 | 8 |
| finjan_test | 150 | 64 | 8 |

The global log_bin_trust_function_creators value is still 0. Phase 1/2 native evidence includes a smoke pass and 164 database regression cases. Phase 3 verified 33 application tests. Phase 4B added an error-handler unit regression and recorded:

- Final native application rerun: **34 passed in 12.92 seconds**, exit 0, comprising 14 unit and 20 actual restricted native integration tests. A prior complete run passed 34 in 13.21s. A simulated connection failure with an existing session now returns localized 503 without exposing private connection details.
- Full Phase 4B Chromium/Chrome workflow suite: six scenarios in English/Arabic at 1440×900, 768×900 and 390×844, 95 checks per desktop scenario, 61 per tablet and 59 per mobile, **430 total screen and interaction checks**, exit 0. Included axe-core WCAG 2.0/2.1 A/AA spot checks with zero reported violations, keyboard and responsive checks, decoded imagery, flight/steam/canvas animation, pause, slideshow, reduced motion and V60 calculator. The real purchase scenario reached EGP 309.75 with BREW15, declined/retried payment, confirmed orders, cancellation and fulfillment. Both desktop sessions additionally exercised actual supplier, category, inventory, product upload, variant, recipe, activation, options, promo, zone, threshold, adjustment, reorder, receipt and procurement cancellation flows.
- Final clean-demo browser pass: six more locale/viewport checks, including all report types with readable localized headings and EGP money columns, the compact filters, seeded order detail and identifiers, and localized 404/error display. Clean storefront and admin captures were refreshed. Screenshot links and image contact sheets are in UI_VERIFICATION.md.
- Python and JS syntax checks, pip check, 124 literal Jinja translation keys and 72 distinct decoded WebPs all verified. The staged implementation audit checked 159 files without private .env values or excluded paths. The current project SQL and preview source files were preserved.

Commands from the repo root for the existing native app suite:

```powershell
$website = '.\project-2304252-2304248-2304250-2304240\website'
& "$website\scripts\rebuild-db.ps1" -Database finjan_test -Reseed
& "$website\.venv\Scripts\python.exe" -m pytest "$website\tests\application" -q
& "$website\scripts\rebuild-db.ps1" -Database finjan_test -Reseed
```

From website, launch the isolated browser server separately, then run the existing Phase 4B browser tests:

```powershell
& .\.venv\Scripts\python.exe tests\phase4b_server.py
# Separate shell from website:
$env:NODE_PATH="$env:APPDATA\npm\node_modules\@playwright\cli\node_modules"
node tests/phase4b.cjs
```

The server asserts that MYSQL_DATABASE is finjan_test and CURRENT_USER is finjan_test_app; the browser suite requires its test-only header before any writes. The browser suite depends on the local Chrome installation, Playwright module and axe-core in ignored instance/node_modules. See UI_VERIFICATION.md for reproducible setup and evidence. Reseed the test schema after completing writes. The regular app may continue running on port 5000.

## Phase 5 objectives and acceptance

1. Verify the complete native database and app regression gate against MySQL84, using an explicitly verified disposable test schema and existing restricted users. Run native schema/smoke, seed, the full Phase 2 database suite (all constraints, triggers, routines, concurrency and rollback), all Phase 3–4B application tests and browser checks. Follow BACKEND_SETUP.md and DATABASE_DESIGN.md for the existing authorized native rebuild, DBA setting and scoped grant procedure. Preserve development data. If full test DDL restoration is required, verify current setting and schema ownership, obtain necessary authorized native DBA access and restore the original global setting and clean seed afterward.
2. Exercise all academic customer and admin requirements A1–A5 and C1–C5, including full signup/login/password/profile/address lifecycle, bilingual catalog search/category/range/sort/pagination and availability, drink and bean configuration, persistent separate cart lines, exact stock/promo/fee quote, simulated decline and approve, idempotency, order detail/tracking/cancellation, supplier and catalog/variant/recipe management, image upload, adjustments/threshold/reorder/receipt/cancel, fulfillment, dated reports and report reconciliation. Preserve all Phase 4B appearance and accessibility feedback.
3. Expand security, validation and failure coverage using the existing implementation patterns. Check invalid/empty/null/large/negative/type/Unicode/special-character inputs, SQL injection, XSS, CSRF, unauthorized roles and object ownership, tampered price/cart version/variant/options/quantities/role/replay, expired and revoked session, stale price/fee/promo, malicious uploads, forbidden runtime database writes, transactional rollback and all relevant concurrent races. Confirm customer stock and payment reconciliation, exact cancellation refunds, and supplier receipt once-only semantics. Fix demonstrated issues within Phase 5 scope.
4. Perform comprehensive browser checks across actual Arabic RTL and English LTR customer and admin screens, desktop/tablet/mobile, keyboard focus and accessible names, errors, empty/unavailable states, form behavior, loaded local imagery, layout overflow, language switching, reduced-motion and animation controls. Use real test data and no development test writes. Keep automated and manual evidence, with screenshots for the future report. Verify cross-language label and validation coverage.
5. Implement and run the master plan's single-command isolated verification entry point `website/scripts/verify.py` from the submission root. Include native database checks, unit/integration/concurrency/browser tests, lint/format and backend coverage. Achieve **at least 85% backend coverage** and resolve required skips/failures. Record the exact commands, exit codes, test counts and coverage. Avoid inventing evidence.
6. Reseed and verify the isolated test schema, check the unchanged development database, restore the original global MySQL setting, and ensure the approved website remains locally usable. Review Git changes and staged candidates for secrets, generated caches/private files and unintended changes. Update PROJECT_STATUS.md, DECISIONS.md, REQUIREMENTS_MATRIX.md, applicable setup and verification notes, and commit logically as `test`. Write and commit `website/docs/handoffs/phase-5.md` with actual hashes, measured results, any unresolved blockers and the detailed copy-ready Phase 6 prompt. Phase 6 will handle the academic report, final README/rebuild, actual group contribution placeholders and private GitHub submission.

**Stop after Phase 5 testing, hardening, documentation and local commits.** If blocked, record the exact technical/authorization failure and provide a continuation prompt for Phase 5. Never proceed into Phase 6 automatically.

# Phase 6 submission verification

Baseline: phase-1, 44151a3 (Phase 5 handoff). This record distinguishes fresh Phase 6 checks from the earlier complete Phase 5 regression in [PHASE5_VERIFICATION.md](PHASE5_VERIFICATION.md).

## Fresh environment

The initial native client returned error 2003 (10061), with MySQL84 stopped. The attempted service start failed with service-control access denied. The user then started the existing service. The authenticated native query returned MySQL **8.4.11**, `finjan_setup@localhost`, global `log_bin_trust_function_creators=0` and 150 orders in both schemas. Both schemas had 26 base tables and 16 views. The test schema had 63 triggers and 15 routines. Grant inspection confirmed the setup account has database-specific privileges for finjan and finjan_test. Binary logging is enabled.

Created an isolated local clone in ignored `.phase6-fresh/` inside the project directory from the verified Phase 5 branch, with the new report and README added locally for the reproduction. From its lowercase submission folder, ran:

```powershell
python -m venv website\.venv
& .\website\.venv\Scripts\python.exe -m pip install -r website\requirements.txt -r website\requirements-test.txt
& .\website\.venv\Scripts\python.exe -m pip check
& .\website\.venv\Scripts\python.exe website\scripts\compile-translations.py
& .\website\.venv\Scripts\python.exe website\scripts\prepare-runtime.py
npm install --prefix website\instance --no-save --ignore-scripts --no-fund --no-audit playwright@1.65.0-alpha-2026-10-30 axe-core@4.10.3
```

Dependency installation and translation compilation completed with exit 0. pip check returned `No broken requirements found.` The Playwright and axe-core package versions matched the documented pins. The existing private runtime configuration was reused within the ignored fresh checkout, and the ignored grants script was generated. No native credential is included in the package.

## Bilingual screen evidence

Phase 6 used the real, existing isolated test application at 127.0.0.1:5001. Before requests the test server verified `finjan_test` and the restricted test account; each captured route verified its schema response header, HTTP 200 and expected HTML direction. Using seeded fictional customer and administrator accounts, Chromium captured 23 screens per language at 1440×900 (46 total, exit 0). The test-only server stopped afterward. The new captures are in [phase6/](phase6/). Earlier Phase 4B and Phase 5 images provide the real purchase/cart/delivery and original design evidence. The report references both sets and the physical SVG ERD.

## Submission traceability

| Academic requirement | Report and screen evidence |
|---|---|
| A1 Products | Business requirements, physical catalog/recipe schema and bilingual admin catalogue, product editor, categories, variants, groups, options, suppliers and recipe editor. |
| A2 Stock | Shared-recipe inventory, movement ledger, low-stock thresholds, inventory and procurement screens. |
| A3 Supplier orders | Transactions and concurrency, stock movements and procurement receipt list. |
| A4 Promo codes | Promotion schema and rules, management and usage reports, signed customer checkout. |
| A5 Reports | Views and dated reconciliation, daily/monthly, customers, best sellers, pending supplier orders and promo usage. |
| C1 Account | Signup, login, profile, password, addresses and recorded logout regression. |
| C2 Search | Home, admin and customer catalogue, product configuration and availability. |
| C3 Cart | Persistent cart and configurable drink/bean pages. |
| C4 Checkout | Signed quote/payment flow, transaction and order detail screenshots. |
| C5 Orders | Customer order list and detail, admin fulfillment list/detail and cancellation evidence. |
| D1 Normalization | ERD, all 26 physical table definitions, cardinalities, candidate keys/FDs and 1NF–3NF/BCNF assessment. |
| D2 Constraints | Exact DDL, indexes, trigger overview and native constraint/regression evidence. |
| D3 Transactions | Checkout, cancellation, receipt, adjustment and procurement algorithms with concurrency and rollback results. |

## Academic report and remaining checks

The editable report at the submission root contains all 26 physical schemas directly transcribed from DDL, keys and FDs, normalization, ERD cardinalities, the business rules, integrity and transactions, reporting, localization and security, and bilingual customer/admin screenshots. Every member ID is present; names, roles and actual contributions await the group. The report was printed with headless Chrome. The first print showed pagination overflow in screenshot sections; adjusting the print heights fixed it. The expanded 71-page PDF was printed with exit 0 and no short spill pages. All pages were rendered with pdftoppm and visually reviewed in contact sheets. A separate print from the fresh checkout also exited 0 with 71 pages and 82 resolved local image references.

## Independent fresh-checkout regression against the installed DDL

The following command was run from the isolated checkout's lowercase submission folder using newly installed pinned Python/browser dependencies:

```powershell
$env:NODE_PATH=(Resolve-Path website\instance\node_modules).Path
$env:FINJAN_SCREENSHOTS=(Join-Path (Get-Location) 'website\instance\phase6-gate-captures')
& .\website\.venv\Scripts\python.exe website\scripts\verify.py
```

Actual final result `Phase 5 verification passed`, exit 0 (the gate retains its original name). The already installed DDL matched the physical object names in source, and `-SmokeExisting` plus repeated guarded `-Reseed` exercised disposable fixtures. The measured results are:

| Check | Phase 6 actual result |
|---|---|
| Native SQL smoke | PASS: schema, stock, reorder, receipt, shared ingredients, checkout, rollback, replay, reports, refund |
| Database suite | 164 passed in 74.47s |
| Application suite | 58 passed in 39.97s |
| Backend coverage | 95.31% (854/896 statements, floor 85%) |
| Dependencies / source checks | pip check, Ruff lint and 15 formatted files, Node test syntax passed |
| English/Arabic desktop | 103 checks per language, axe spot checks clean |
| English/Arabic tablet | 69 checks per language, axe spot checks clean |
| English/Arabic mobile | 67 checks per language, axe spot checks clean |
| Total | Six scenarios, 478 checks, zero reported axe violations in the included checks |

The native gate confirmed all 26 tables, 16 views, 63 triggers and 15 routines in both schemas, both restricted runtime identities and seven public procedure grants each. It returned `Verified final test seed, unchanged development checksums, and original global setting`; every development table checksum matched. The test schema was reseeded to 150 orders, 64 products and eight categories, the isolated server stopped and the original global value remained 0. Gate captures stayed in the ignored fresh-checkout instance folder; the 46 academic captures are retained separately. The development review server was then started on loopback port 5000, and both `/en/` and `/ar/` returned HTTP 200 with their expected directions.

The report was updated with these actual results and regenerated from the isolated checkout. The final PDF retained all 71 pages and 82 resolved image references; extracted text changed solely on page 31, which was rendered and visually inspected. Submission package contains README, report.pdf and editable HTML/CSS, DDL, DML and website with original and added evidence.

## Fresh native DDL installation

On the Phase 6 continuation, MySQL84 was running and its saved setup identity was `finjan_setup@localhost` on MySQL 8.4.11. The authorized DBA had temporarily enabled `log_bin_trust_function_creators` (observed value 1, previous baseline 0). The isolated checkout was refreshed to committed baseline `20cfd1916a8f4c1efdc36a96592241ba61522abe`. Both physical schema object sets and restricted runtime identities/grants were verified before any reset, and checksums of all 26 development tables were saved in the ignored local instance directory.

From the isolated submission folder, the actual commands were:

```powershell
& .\website\.venv\Scripts\python.exe website\scripts\prepare-runtime.py
& .\website\scripts\rebuild-db.ps1 -Database finjan_test -Reset -Smoke
& .\website\scripts\rebuild-db.ps1 -Database finjan_test -Reset -Seed
```

Both fresh DDL installations succeeded. The first reported the native smoke PASS for schema, stock, reorder, receipt, shared ingredients, checkout, rollback, replay, reports and refund. The second reported `Finjan seed loaded`. A separate native query confirmed expected object names in both schemas (26 tables, 16 views, 63 triggers, 15 procedures), clean test counts (150 orders, 64 products, eight categories), and all 26 original development table checksums identical. Only `finjan_test` was dropped and recreated. Native smoke and seed output was saved to ignored local logs.

The authorized DBA then restored the original global setting to 0 and reissued EXECUTE grants for the seven public procedures in `finjan_test` to `finjan_test_app@localhost` using the statements generated by prepare-runtime.py. A native check verified the restored setting, both runtime identities and seven public procedure grants per principal, and the original development checksums before the final gate.

## Final regression on freshly installed DDL (2026-12-20)

From the same committed-source isolated checkout:

```powershell
$env:NODE_PATH=(Resolve-Path website\instance\node_modules).Path
$env:FINJAN_SCREENSHOTS=(Join-Path (Get-Location) 'website\instance\phase6-fresh-final-captures')
& .\website\.venv\Scripts\python.exe website\scripts\verify.py
```

Actual result `Phase 5 verification passed`, exit 0. The gate retains its original name and now ran against the freshly installed DDL.

| Check | Final measured result |
|---|---|
| Fresh native SQL smoke and seed | Both clean DDL builds succeeded; smoke PASS and `Finjan seed loaded` |
| Native database tests | 164 passed in 32.56 s |
| Application tests | 58 passed in 27.26 s |
| Backend coverage | 95.31%, 854/896 statements (floor 85%) |
| Dependencies/source checks | pip check, Ruff lint, 15 formatted files, Node syntax passed |
| Desktop | English and Arabic 103 checks each |
| Tablet | English and Arabic 69 checks each |
| Mobile | English and Arabic 67 checks each |
| Browser total | Six scenarios, 478 screen and interaction checks, zero reported axe violations in the included spot checks |

The final gate verified the DDL object names, seven public procedure grants and scoped runtime identity for both schemas, restored the clean test seed (150 orders, 64 products, eight categories), stopped the test server and verified the original global trigger setting 0. Its output included `Verified final test seed, unchanged development checksums, and original global setting`. An independent comparison against the saved pre-DDL baseline also confirmed all 26 development table checksums unchanged. Both rebuilds and the regression completed with exit 0. No project application's source or SQL was modified for the continuation. Development storefront smoke confirmed HTTP 200 and appropriate directions on both English and Arabic loopback routes.

The final report was regenerated using the documented Chrome print command from the isolated checkout, exit 0. It contains 71 pages and all 82 local image references resolved. Every final PDF page was rendered and raster-compared against the previously visually inspected 71-page report. Only page 31 (the updated verification status and results) changed; that page was also visually inspected at full resolution.

**Private GitHub submission:** the explicitly requested repository was created in the authenticated account and independently verified as private with push permissions. The final verified package is committed for submission on `main` in [moustafa-ash/project-2304252-2304248-2304250-2304240](https://github.com/moustafa-ash/project-2304252-2304248-2304250-2304240). The pre-submission history audit checked 447 distinct Git blobs and found zero current private environment values or recognized token/private-key signatures. The candidate paths and final contents are also checked against the local environment and exclusion list before upload.

## Post-submission coverage extension (2026-12-20)

At the group's request, eight focused tests in `tests/application/test_backend_edges.py` exercise the 42 previously uncovered backend statements. The cases verify configuration and session guards, email validation, bilingual information and language navigation, missing-product handling, extra procedure result-set drainage, supported/unsupported upload formats and cleanup on failed writes, draft activation and immutable parents, threshold and promotion edit paths, invalid delivery zones, duplicate/oversized cart options, insufficient stock and stale configurations. Native cases use the restricted disposable schema; the isolated procedure and error tests use controlled test doubles to assert those interfaces. The application code and SQL were unchanged.

The focused suite passed 8/8 in 6.80 s. The same full native verification command used for Phase 6 then exited 0 after the additional tests:

| Check | Expanded suite result |
|---|---|
| Native SQL smoke | Passed |
| Database tests | 164 passed in 28.30 s |
| Application tests | 66 passed in 28.75 s |
| Python statement coverage | 896/896 executed, 0 missed, **100.00%** |
| Browser checks | Six scenarios, 478 checks, included axe spot checks clean |
| Dependency/source checks | pip check, Ruff lint, 16 formatted files and Node syntax passed |

All eight backend modules reported 100% statement coverage. This is statement coverage, with branch and input-combination coverage remaining distinct measurements. The gate retained its documented 85% minimum, verified the unchanged development checksums, restored the clean test seed and confirmed the original global trigger setting of 0. The report's page 31 was updated to distinguish the original fresh-build acceptance from the expanded suite. Native Chrome regenerated the 71-page PDF, all 82 referenced images resolved, and raster comparison found changes only on page 31, which was visually inspected.

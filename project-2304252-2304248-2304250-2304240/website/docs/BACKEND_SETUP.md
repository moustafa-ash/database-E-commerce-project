# Phase 3 Flask setup and verification

The app is in `website/finjan`. It uses native MySQL over TCP at 127.0.0.1:3306. The application factory configures Flask-Login, Flask-WTF and Flask-Babel. The data access module opens dedicated connections for public stored procedures and drains their results. The repository exposes catalog, cart, address and order read models. The services module checks configured options, computes shared-stock availability and calculates Decimal quotes. Templates provide semantic English and Arabic views with an explicit language and direction. No real payment information is collected.

## Local setup

Run from the repository root.

```powershell
$submission = '.\project-2304252-2304248-2304250-2304240'
$website = "$submission\website"
& "$website\.venv\Scripts\python.exe" -m pip install -r "$website\requirements.txt" -r "$website\requirements-test.txt"
& "$website\.venv\Scripts\python.exe" "$website\scripts\compile-translations.py"
& "$website\.venv\Scripts\python.exe" "$website\scripts\prepare-runtime.py"
```

The final command generates private local passwords and a Flask secret if missing, then writes the ignored files `website/.env` and `website/instance/runtime-grants.sql`. It uses separate application/test principals `finjan_app@localhost` and `finjan_test_app@localhost`. Inspect existing account ownership in the local administrator connection before creating accounts. Execute the generated SQL script in the authorized native MySQL administrator connection. Existing accounts are not automatically re-passworded. If an existing account has different credentials, resolve this locally with the database administrator.

On the current native installation, both principals were provisioned using DBeaver's localhost root connection via the schema's **Tools → Execute script** command, selecting the ignored `runtime-grants.sql` file and the existing MySQL 8.4.11 client home at `D:\MySQL\MySQL Server 8.4`. This reads the private script from disk. Both users authenticate with the existing local `.env` values. Do not open a private grant script in a shared editor or print its contents.

The grants allow fixed table-specific reads, catalog/customer/cart writes and stock threshold updates. Only the seven public transaction procedures may mutate finalized orders, stock quantities through movements, payments, promo redemption and supplier-order status. Direct writes to the historical ledger are intentionally unavailable. The setup principal remains reserved for setup and database regressions. The test principal is limited to the test database. Uploaded JPEG/PNG/WebP content is bounded and re-encoded to WebP in ignored `website/instance/uploads`.

The local setup script explicitly opts into HTTP cookies for localhost in `.env`. Use HTTPS and secure cookies outside the development machine. Keep all secrets private. Never add the generated SQL file, .env or uploads to Git.

After the account grants have been applied, from the website directory:

```powershell
Set-Location "$website"
& .\.venv\Scripts\python.exe -m flask --app finjan:create_app run --host 127.0.0.1 --port 5000
```

Visit http://127.0.0.1:5000/en/ and http://127.0.0.1:5000/ar/. Use the fictional demo logins from [SEED_DATA.md](SEED_DATA.md). The customer purchase paths use simulated approval or decline and signed server quotes; no card details are requested.

## Verification and test data

Use native MySQL84. Check setup-account ownership and the previous global setting as documented in [DATABASE_DESIGN.md](DATABASE_DESIGN.md). The project test schema is disposable and must be freshly seeded prior to integration. Do not reset the development database for testing.

The local administrator must temporarily set `log_bin_trust_function_creators=1` before the test DDL rebuild and restore the previous value afterward. The original observed value was 0. Dropping a schema also removes grants on its stored procedures. Apply the private runtime grant script after the final DDL rebuild before integration, and reapply it after any subsequent DDL rebuild.

From the repository root, after the administrator enables trigger creation:

```powershell
$submission = '.\project-2304252-2304248-2304250-2304240'
$website = "$submission\website"
& "$website\scripts\rebuild-db.ps1" -Database finjan_test -Reset -Smoke
& "$website\scripts\rebuild-db.ps1" -Database finjan_test -Reset -Seed
& "$website\.venv\Scripts\python.exe" -m pytest "$website\tests\database\test_phase2.py" -q
& "$website\scripts\rebuild-db.ps1" -Database finjan_test -Reset -Seed
```

Apply `website/instance/runtime-grants.sql` as the local administrator, then run:

```powershell
& "$website\.venv\Scripts\python.exe" -m pytest "$website\tests\application" -q
```

The application fixture explicitly selects and verifies the restricted `finjan_test_app` principal and `finjan_test`. It fails before creating fixture data if authentication fails. It does not use the development schema. When the existing test schema matches the current DDL, reseed its disposable data while keeping triggers, stored procedures and privileges intact:

```powershell
& "$website\scripts\rebuild-db.ps1" -Database finjan_test -Reseed
& "$website\.venv\Scripts\python.exe" -m pytest "$website\tests\application" -q
& "$website\scripts\rebuild-db.ps1" -Database finjan_test -Reseed
```

The reseed mode requires an explicit `finjan_test` argument and verifies the base table names against the DDL before truncating them in the test session and loading DML again. It cannot be combined with other modes. Use a full DDL rebuild for schema changes. After the final rebuild restore the original server setting and verify both schemas and the preserved development orders.

## Current verification

The native Phase 1 smoke passed and the Phase 2 suite passed all 164 tests in 39.46 seconds. After the runtime accounts were provisioned, the final combined Phase 3 unit and native integration suite passed all 33 tests in 15.77 seconds on a fresh test seed. Both schemas were verified at 150 orders, 15 routines and seven public procedure EXECUTE grants per runtime account. Direct stock/order/role writes and cross-schema reads were denied for both accounts. The HTTP server smoke returned 200 with verified English LTR and Arabic RTL content for `/en/`, `/ar/`, and `/ar/product/9`. The test schema was reseeded after the final suite. The user restored the original global server setting and the native client confirmed value 0. See [PROJECT_STATUS.md](PROJECT_STATUS.md) for measured results.

Phase 4B uses the same local startup command above. For the UI regression, reseed the verified test schema and run `tests/phase4b_server.py` on loopback port 5001. This server reads the private test credentials from the existing ignored `.env` and asserts the restricted principal and database before accepting requests. The browser suite refuses to perform writes unless it sees its test schema header. See [UI_VERIFICATION.md](UI_VERIFICATION.md) for the exact commands and results. The preserved design gallery remains on port 8001.

## Phase 5 single-command verification

Install the updated `requirements-test.txt` into the existing project virtual environment. The browser prerequisites are the local Chrome installation, Playwright Node module and axe-core as described in [UI_VERIFICATION.md](UI_VERIFICATION.md). From the lowercase submission folder, run:

```powershell
& .\website\.venv\Scripts\python.exe website\scripts\verify.py
```

The gate verifies MySQL 8.4 setup identity, every expected schema object name and both restricted runtime accounts before any reset. It requires an existing matching `finjan_test` from the documented native setup. It checks all 26 development table checksums before and after the complete gate, including final test reseeding. The smoke case runs using empty test-only rows with the verified installed schema, preserving the public procedure grants and global trigger setting. The gate then runs the native database suite, clean-seed application tests with the 85% line coverage floor, and browser scenarios on port 5001. The test server stops in a `finally` block and the test database is reseeded even when a test fails. Browser output is written under `docs/phase5` by default, or set `FINJAN_SCREENSHOTS` to another project-local folder. Test image uploads use `instance/test/uploads`; development uploads use `instance/uploads`.

If the native schema is missing or the verification rejects its objects, follow the documented authorized DBA procedure for the DDL rebuild and runtime grants before running the gate. Run only one verification at a time and keep the development storefront idle during the checksum comparison. If port 5001 is already occupied, stop the verified test server before rerunning. The local browser server log is in ignored `instance/phase5-browser-server.log`. See [PHASE5_VERIFICATION.md](PHASE5_VERIFICATION.md) for measured evidence.

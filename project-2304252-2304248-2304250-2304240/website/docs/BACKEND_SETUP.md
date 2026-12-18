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

The local administrator must temporarily set `log_bin_trust_function_creators=1` before the test DDL rebuild and restore the previous value afterward. The current observed value is 0. Dropping a schema also removes grants on its stored procedures. Apply the private runtime grant script after the final rebuild before integration, and reapply it after any subsequent rebuild.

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

The application fixture explicitly selects and verifies the restricted `finjan_test_app` principal and `finjan_test`. It fails before creating fixture data if authentication fails. It does not use the development schema. After tests, rebuild and seed finjan_test, reapply runtime grants, and restore the original global setting. Verify both schemas and check that the development orders are preserved.

## Current verification

Phase 3 is blocked at local database administrator access. The runtime grant script has been generated but the two restricted users have not been provisioned or verified. The unit tests pass and the existing native Phase 2 database suite passes. The application route integration suite stopped on MySQL 1045 for the unprovisioned test account. The fresh native smoke rebuild remains pending. See [PROJECT_STATUS.md](PROJECT_STATUS.md) for measured results and the Phase 3 continuation handoff.

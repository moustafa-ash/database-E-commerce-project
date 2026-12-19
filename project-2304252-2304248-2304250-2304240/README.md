# Finjan | فنجان

An English/Arabic coffee store for Alexandria National University, Introduction to Database Systems, Fall 2026. Group 2304252-2304248-2304250-2304240.

The Flask website uses a normalized MySQL database to manage configurable coffee products, shared ingredient stock, customer orders, supplier receipts, promotions and reports. All payments are simulated. The sample accounts and order data are fictional.

## 1. Submission contents

| Location | Contents |
|---|---|
| `report.pdf` | English academic report and bilingual screen evidence |
| `report.html`, `report.css` | Editable print-ready report |
| `database_DDL.sql` | 26 tables, 16 views, 63 triggers and 15 procedures |
| `database_DML.sql` | Repeatable sample data for an empty project schema |
| `website/finjan/` | Flask app, Jinja templates, translations and local images |
| `website/scripts/`, `website/tests/` | Native setup, smoke, database, application and browser verification |
| `website/design-previews/` | Five static bilingual design alternatives |
| `website/docs/` | ERD, design rationale, seed data, traceability and verification evidence |

## 2. Windows prerequisites and Python environment

Use native MySQL 8.4 LTS (verified previously with 8.4.11), PowerShell, Python 3.14 (previously verified 3.14.4), Node.js/npm on PATH and Google Chrome. Git is useful for cloning the submission. The commands below assume the exact lowercase submission folder is the current directory.

```powershell
Get-Service MySQL84
# If stopped, use an administrator PowerShell:
Start-Service MySQL84
$mysqlHome = 'D:\MySQL\MySQL Server 8.4\bin'
$mysql = Join-Path $mysqlHome 'mysql.exe'
& $mysql --version
python -m venv website\.venv
$py = (Resolve-Path website\.venv\Scripts\python.exe).Path
& $py -m pip install -r website\requirements.txt -r website\requirements-test.txt
& $py -m pip check
& $py website\scripts\compile-translations.py
```

If MySQL was installed in another directory, substitute its native bin directory in these steps. The automated verification currently expects the verified D: client path.

## 3. Native MySQL setup

Use an authorized local DBA account in DBeaver or the native mysql client. Inspect existing accounts and schemas first. For a new installation create a schema-scoped setup principal (replace the illustrative password privately). Existing project installations can reuse their authorized setup account and saved credentials.

```sql
CREATE USER 'finjan_setup'@'localhost' IDENTIFIED BY '<your-private-setup-password>';
GRANT ALL PRIVILEGES ON finjan.* TO 'finjan_setup'@'localhost';
GRANT ALL PRIVILEGES ON `finjan\_test`.* TO 'finjan_setup'@'localhost';
```

Save the setup login path. The command prompts for the password locally.

```powershell
& "$mysqlHome\mysql_config_editor.exe" set --login-path=finjan-setup --host=127.0.0.1 --port=3306 --user=finjan_setup --password
& $mysql --login-path=finjan-setup --protocol=TCP --host=127.0.0.1 --port=3306 --execute="SELECT VERSION(),CURRENT_USER(),@@GLOBAL.log_bin_trust_function_creators; SHOW DATABASES LIKE 'finjan%';"
```

Expect MySQL 8.4 and `finjan_setup@localhost`. Inspect any existing schemas against the DDL before changes. To create databases from scratch, a DBA records the original global trigger setting and, if binlogging requires it for the scoped setup user, temporarily executes:

```sql
SELECT @@GLOBAL.log_bin_trust_function_creators;
SET GLOBAL log_bin_trust_function_creators = 1;
```

In PowerShell, create and seed each **absent** schema:

```powershell
& .\website\scripts\rebuild-db.ps1 -Database finjan -Seed -MysqlExe $mysql
& .\website\scripts\rebuild-db.ps1 -Database finjan_test -Seed -MysqlExe $mysql
```

The script selects the schema explicitly, creates it using utf8mb4, loads the DDL, then DML. For a fresh test rebuild on an existing installation, first authenticate and verify that `finjan_test` is the disposable project schema, then use:

```powershell
& .\website\scripts\rebuild-db.ps1 -Database finjan_test -Reset -Smoke -MysqlExe $mysql
& .\website\scripts\rebuild-db.ps1 -Database finjan_test -Reset -Seed -MysqlExe $mysql
```

These commands drop and recreate only the named test schema. The smoke and demo fixtures require separate empty builds. Preserve existing `finjan` application data. Verify the development checksums before and after the fresh test build if it already exists. Have the DBA restore the exact original trigger setting immediately after the builds, even if a build fails. For an original value of 0:

```sql
SET GLOBAL log_bin_trust_function_creators = 0;
SELECT @@GLOBAL.log_bin_trust_function_creators;
```

## 4. Private runtime configuration

`website/.env.example` documents the settings. On a new installation:

```powershell
Copy-Item website\.env.example website\.env
& $py website\scripts\prepare-runtime.py
```

This generates a private Flask secret and two runtime passwords, keeps existing configured values, and writes `website/instance/runtime-grants.sql`. Run the generated SQL file in the authorized DBA connection (DBeaver Tools > Execute script, with the native MySQL client home selected). On an existing installation, reuse the correct private `.env` values and regenerate the grant script. The script creates absent accounts and grants bounded table/column access and seven public procedure EXECUTE privileges to each respective schema. Existing accounts must already match the configured passwords. Reapply this file after a fresh DDL rebuild because dropping routines removes their direct grants.

Keep `.env`, generated grants, uploads and caches local. Runtime users are `finjan_app@localhost` and `finjan_test_app@localhost`; the setup user is reserved for rebuilds and database tests. The example uses HTTP cookies for loopback development only.

## 5. Start the connected website

```powershell
Set-Location website
& .\.venv\Scripts\python.exe -m flask --app finjan:create_app run --host 127.0.0.1 --port 5000
```

- [English storefront](http://127.0.0.1:5000/en/) and [Arabic storefront](http://127.0.0.1:5000/ar/).
- [English administration](http://127.0.0.1:5000/en/admin/) and [Arabic administration](http://127.0.0.1:5000/ar/admin/).
- Use the language switch in the header for LTR/RTL navigation. Customer preference is retained.

| Account | Email | Fictional application password |
|---|---|---|
| Admin | admin@finjan.example | FinjanAdminDemo!2026 |
| Manager | manager@finjan.example | FinjanAdminDemo!2026 |
| Customer | customer01@finjan.example | FinjanCustomerDemo!2026 |

Other seeded customers are customer02 through customer15 at finjan.example. See [SEED_DATA.md](website/docs/SEED_DATA.md).

### Demonstrate customer and admin workflows

1. Register or log in as a customer, edit the profile and save an Alexandria delivery address. Browse or search the catalog, switch languages, filter and inspect availability.
2. Add one large iced latte (F-009-3) with oat milk and an extra shot and one 250 g house blend bag (F-033-1). The regression example uses Smouha with EGP 25 fee, EGP 335 subtotal and BREW15 discount of EGP 50.25, giving EGP 309.75. The selected latte and bag together consume 277 g of shared house espresso beans. Use the signed current quote before simulated decline, then approval. Review order history and cancel a placed order if desired.
3. Log out, then use the admin account. In the catalog management screens add/update products, categories, variants, options, suppliers, recipes, images and promotions. In inventory find a low-stock item, set a threshold or adjust stock, create a reorder, then receive it in Procurement. Receipt adds exactly one movement; terminal orders cannot be received again. Observe the out-of-stock kettle and low-stock travel mug.
4. Inspect order fulfillment and dated daily/monthly sales, top customers, products, pending supplier orders and promotion usage. All seed data is relative to the seed date. Use the calendar date filter covering the prior six months.

## 6. Full verification

From the submission root, install browser prerequisites into ignored local directories. Chrome must be installed. The prior gate used Playwright 1.65.0-alpha-2026-10-30 and axe-core 4.10.3.

```powershell
npm install --prefix website\instance --no-save --ignore-scripts --no-fund --no-audit playwright@1.65.0-alpha-2026-10-30 axe-core@4.10.3
$env:NODE_PATH = (Resolve-Path website\instance\node_modules).Path
& .\website\.venv\Scripts\python.exe website\scripts\verify.py
```

The gate checks both schema and principal identities, compares all development table checksums, uses the original smoke and clean test-only reseeds, executes native pytest cases and the application suite with an 85% coverage floor, and exercises Chrome in both languages at three screen sizes. It uses port 5001 and confines test uploads to the test instance folder. Keep the development website idle during checksum comparison. The gate stops the browser-test server and reseeds the test schema in a finally block. No development reset is required.

The recorded Phase 5 run is in [PHASE5_VERIFICATION.md](website/docs/PHASE5_VERIFICATION.md). Phase 6 verification status is in [PHASE6_VERIFICATION.md](website/docs/PHASE6_VERIFICATION.md).

## 7. Review previews and regenerate the report

From the submission root, serve all five static design alternatives separately (the approved photographic Bayt Al-Bun design is Preview 4):

```powershell
python -m http.server 8001 --bind 127.0.0.1 --directory website/design-previews
```

Open the [comparison gallery](http://127.0.0.1:8001/), [photographic hero](http://127.0.0.1:8001/preview-4/?hero=photo&lang=ar), or [illustrated reference](http://127.0.0.1:8001/preview-4/?lang=ar). Preview interactions are static simulations. For regression evidence use `website/tests/previews.cjs` following [DESIGN_PREVIEWS.md](website/docs/DESIGN_PREVIEWS.md).

Edit `report.html` and `report.css`. From the submission root, print with installed Chrome:

```powershell
$chrome = 'C:\Program Files\Google\Chrome\Application\chrome.exe'
$reportUri = ([System.Uri](Resolve-Path report.html).Path).AbsoluteUri
$pdf = Join-Path (Get-Location) 'report.pdf'
$profile = Join-Path (Get-Location) 'website\instance\report-print-profile'
$arguments = @('--headless','--disable-gpu','--no-pdf-header-footer', ('"--user-data-dir=' + $profile + '"'), ('"--print-to-pdf=' + $pdf + '"'), ('"' + $reportUri + '"'))
$job = Start-Process -FilePath $chrome -ArgumentList $arguments -Wait -PassThru -WindowStyle Hidden
if ($job.ExitCode -ne 0 -or -not (Test-Path $pdf)) { throw 'Report printing failed' }
```

Source screenshots are referenced directly from `website/docs/phase4b/`, `website/docs/phase5/` and `website/docs/phase6/`. The ERD is stored as Mermaid source, SVG and PNG. Rebuild the Mermaid source from DDL with `python website/scripts/generate-erd.py` and export using Mermaid CLI 12.2.0. Inspect the regenerated PDF before submission.

## 8. Troubleshooting

| Symptom | Action |
|---|---|
| MySQL error 2003 | Check MySQL84 service, TCP 127.0.0.1:3306 and installed MySQL client path. |
| Error 1045 | Verify the saved setup login or the private configured runtime credentials with the DBA. |
| Error 1419 in DDL | Check binary logging and temporarily enable the DBA-managed trigger-creation setting, then restore it. |
| Error 1370 after rebuilding | Reapply runtime procedure grants with the authorized DBA. |
| Missing browser dependencies | Make sure Chrome and Node are installed, npm packages are under instance/node_modules, and NODE_PATH points there. |
| Existing port 5001 | Stop the verified Finjan test server before rerunning the gate. |
| Seed conflicts | Seed an empty schema or use guarded `-Database finjan_test -Reseed` for disposable test data only. |
| Arabic messages not translated | Run compile-translations.py and restart Flask. |

Further database, runtime and verification details are in [DATABASE_DESIGN.md](website/docs/DATABASE_DESIGN.md), [BACKEND_SETUP.md](website/docs/BACKEND_SETUP.md) and [REQUIREMENTS_MATRIX.md](website/docs/REQUIREMENTS_MATRIX.md).

![Finjan animated Alexandria café banner, with a coffee cup, sparkling sea, and flying birds](project-2304252-2304248-2304250-2304240/website/docs/readme-banner.gif)

# Finjan | فنجان

Finjan is a bilingual e-commerce coffee store inspired by the cafés of Alexandria. Customers can search and configure drinks, buy coffee beans and brewing equipment, manage their carts, apply promo codes, and track delivered orders. Administrators manage products, ingredient stock, supplier reorders, promotions and sales reports. The application uses a normalized MySQL 8.4 database with shared ingredient recipes, database constraints and transactional procedures to keep inventory and orders consistent.

Built for Alexandria National University, Faculty of Engineering, Introduction to Database Systems (Fall 2026). The interface supports English (LTR) and Arabic (RTL), and payments are simulated. The latest verified suite passed 164 database tests, 66 application tests and 478 browser checks, covering 100% of measured Python backend statements.

## Team

| Student ID | Name |
|---|---|
| 2304252 | Moustafa Mohamed |
| 2304248 | Ibrahim Hossam |
| 2304250 | Omar Nassret |
| 2304240 | Omar Osama |

## Run locally — Windows, macOS or Linux

The application needs Git, Python **3.11 or newer** (verified on 3.14.4), and a native **MySQL 8.4 LTS** server with its command-line client. Install the prerequisites for your operating system, then follow steps 2–6. The application is verified on Windows using MySQL 8.4.11; the macOS and Linux commands use the same SQL files and Python entry point.

### 1. Install prerequisites and start MySQL

<details>
<summary><strong>Windows — PowerShell</strong></summary>

Install Git and Python if needed:

```powershell
winget install --exact --id Git.Git
winget install --exact --id Python.Python.3.14
```

Download the Windows MySQL Community Server **8.4 LTS MSI** from the [official downloads page](https://dev.mysql.com/downloads/mysql/). Install it and complete MySQL Configurator, using port 3306, a local administrator password and a Windows service (usually MySQL84). See the [Windows installation instructions](https://dev.mysql.com/doc/refman/8.4/en/windows-installation.html).

In a new PowerShell window, select your MySQL bin directory and start the service if stopped. Adjust the standard path for a custom installation.

```powershell
$mysqlBin = 'C:\Program Files\MySQL\MySQL Server 8.4\bin'
$env:PATH = "$mysqlBin;$env:PATH"
Get-Service MySQL84
# In administrator PowerShell, if the service is stopped:
Start-Service MySQL84
mysql --version
python --version
git --version
```

On the verified workstation the client directory is `D:\MySQL\MySQL Server 8.4\bin`. Use `Get-Service *mysql*` if you selected a different service name.

</details>

<details>
<summary><strong>macOS — Terminal (Homebrew)</strong></summary>

Install [Homebrew](https://brew.sh/) if needed, then run:

```bash
brew install git python@3.14 mysql@8.4
export PATH="$(brew --prefix mysql@8.4)/bin:$(brew --prefix python@3.14)/bin:$PATH"
brew services start mysql@8.4
mysql --version
python3.14 --version
git --version
```

For a new local server, configure the administrator account with `mysql_secure_installation` before using it. See the [MySQL 8.4 Homebrew formula](https://formulae.brew.sh/formula/mysql@8.4). Reapply the PATH export in new terminal sessions or add it to your shell profile.

</details>

<details>
<summary><strong>Linux — Terminal (Ubuntu/Debian)</strong></summary>

```bash
sudo apt update
sudo apt install git python3 python3-venv python3-pip
python3 --version
```

Use a distribution release with Python 3.11 or newer. Download Oracle's MySQL APT repository configuration package from [MySQL APT Repository](https://dev.mysql.com/downloads/repo/apt/) into Downloads. Check that only the intended configuration package matches the filename pattern, then install it and choose the MySQL 8.4 LTS server series.

```bash
cd ~/Downloads
ls ./mysql-apt-config_*_all.deb
sudo dpkg -i ./mysql-apt-config_*_all.deb
sudo apt update
sudo apt install mysql-server
sudo systemctl enable --now mysql
mysql --version
git --version
```

If MySQL already exists, inspect its version and avoid replacing a working database installation. See the [official MySQL APT setup guide](https://dev.mysql.com/doc/mysql-apt-repo-quick-guide/en/). Fedora and RHEL users can install the MySQL 8.4 LTS series using Oracle's [Yum repository guide](https://dev.mysql.com/doc/mysql-yum-repo-quick-guide/en/) and start the `mysqld` service.

</details>

### 2. Clone the project and install Python packages

Authenticate with GitHub as an account with access to the private repository.

```bash
git clone https://github.com/moustafa-ash/project-2304252-2304248-2304250-2304240.git
cd project-2304252-2304248-2304250-2304240
cd project-2304252-2304248-2304250-2304240
```

The first directory is the Git checkout, and the second is the submission folder containing both SQL files and `website/`. If you downloaded the submission folder directly, open a terminal inside it instead.

**Windows (PowerShell)**

```powershell
python -m venv website\.venv
$py = (Resolve-Path website\.venv\Scripts\python.exe).Path
& $py -m pip install -r website\requirements.txt
& $py -m pip check
& $py website\scripts\compile-translations.py
& $py website\scripts\prepare-runtime.py
```

**macOS (Terminal)**

```bash
python3.14 -m venv website/.venv
```

**Linux (Terminal)**

```bash
python3 -m venv website/.venv
```

Then, on either macOS or Linux:

```bash
py=./website/.venv/bin/python
"$py" -m pip install -r website/requirements.txt
"$py" -m pip check
"$py" website/scripts/compile-translations.py
"$py" website/scripts/prepare-runtime.py
```

The last command creates the ignored `website/.env` and `website/instance/runtime-grants.sql` files, generating private runtime credentials and a Flask signing key. It reuses existing configured passwords. Do not commit either file. Existing MySQL runtime accounts must match these credentials.

### 3. Create the two empty databases and scoped setup account

This step is for a new Finjan installation. If your Finjan schemas already exist, preserve them and use their existing credentials; skip the schema creation and seed imports. Never recreate an unrelated database.

Connect using your authorized local MySQL administrator account. This command prompts for the administrator password:

```bash
mysql -u root -p
```

On Linux with socket-authenticated root, use `sudo mysql` instead. From the MySQL prompt, check existing schema names and the original trigger setting:

```sql
SELECT VERSION(), CURRENT_USER(), @@GLOBAL.log_bin_trust_function_creators;
SHOW DATABASES LIKE 'finjan%';
```

If both project schemas are absent and the setup account has not been created, run the following. Replace the illustrative setup password with a strong private value before executing.

```sql
CREATE DATABASE finjan CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
CREATE DATABASE finjan_test CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
CREATE USER 'finjan_setup'@'localhost' IDENTIFIED BY '<your-private-setup-password>';
GRANT ALL PRIVILEGES ON finjan.* TO 'finjan_setup'@'localhost';
GRANT ALL PRIVILEGES ON `finjan\_test`.* TO 'finjan_setup'@'localhost';
```

Record the original trigger-creation value. When binary logging requires it for the scoped account, temporarily enable trigger creation:

```sql
SET GLOBAL log_bin_trust_function_creators = 1;
EXIT;
```

The administrator must restore the original value immediately after the import, including on failure. No changes to existing schemas or global privileges are needed for normal use.

### 4. Import the schema and fictional sample data

From the submission folder, save the setup login path. Enter the private setup password at the prompt.

```bash
mysql_config_editor set --login-path=finjan-setup --host=127.0.0.1 --port=3306 --user=finjan_setup --password
mysql --login-path=finjan-setup --protocol=TCP --host=127.0.0.1 --port=3306 --execute="SELECT VERSION(),CURRENT_USER();"
```

Expect MySQL 8.4 and `finjan_setup@localhost`. The following native client commands work in PowerShell, Bash and Zsh. Run each on its own, stopping on errors. They require the two newly created **empty** databases from step 3.

```bash
mysql --login-path=finjan-setup --protocol=TCP --default-character-set=utf8mb4 --database=finjan --execute="SOURCE database_DDL.sql"
mysql --login-path=finjan-setup --protocol=TCP --default-character-set=utf8mb4 --database=finjan --execute="SOURCE database_DML.sql"
mysql --login-path=finjan-setup --protocol=TCP --default-character-set=utf8mb4 --database=finjan_test --execute="SOURCE database_DDL.sql"
mysql --login-path=finjan-setup --protocol=TCP --default-character-set=utf8mb4 --database=finjan_test --execute="SOURCE database_DML.sql"
```

Verify the seed:

```bash
mysql --login-path=finjan-setup --protocol=TCP --execute="SELECT COUNT(*) AS products FROM finjan.products; SELECT COUNT(*) AS orders FROM finjan.orders; SELECT COUNT(*) AS test_orders FROM finjan_test.orders;"
```

Expect 64 products and 150 orders in each fresh schema. For the SQL file import syntax, see [MySQL client batch commands](https://dev.mysql.com/doc/refman/8.4/en/mysql-batch-commands.html).

### 5. Restore the administrator setting and grant runtime access

Connect again using the authorized DBA prompt:

```bash
mysql -u root -p
```

Use `sudo mysql` on a socket-authenticated Linux installation. Restore the original trigger value from step 3 (for the usual verified value of 0, use the following):

```sql
SET GLOBAL log_bin_trust_function_creators = 0;
SELECT @@GLOBAL.log_bin_trust_function_creators;
SOURCE website/instance/runtime-grants.sql;
EXIT;
```

The generated file grants two separate accounts access to their own schemas and seven public transaction procedures. It contains private credentials, so keep it local. If a fresh test DDL rebuild removes procedure grants, reapply this script with the authorized DBA.

### 6. Launch Finjan

From the submission folder:

**Windows**

```powershell
Set-Location website
& .\.venv\Scripts\python.exe -m flask --app finjan:create_app run --host 127.0.0.1 --port 5000
```

**macOS / Linux**

```bash
cd website
./.venv/bin/python -m flask --app finjan:create_app run --host 127.0.0.1 --port 5000
```

Use Ctrl+C to stop the server. Open these URLs on the same device:

- [English storefront](http://127.0.0.1:5000/en/) · [Arabic storefront](http://127.0.0.1:5000/ar/)
- [English administration](http://127.0.0.1:5000/en/admin/) · [Arabic administration](http://127.0.0.1:5000/ar/admin/)

The local setup uses HTTP on loopback. For deployment outside your device, configure HTTPS, secure cookies and a production WSGI server.

### 7. Demo accounts and workflows

| Account | Email | Fictional application password |
|---|---|---|
| Admin | admin@finjan.example | FinjanAdminDemo!2026 |
| Manager | manager@finjan.example | FinjanAdminDemo!2026 |
| Customer | customer01@finjan.example | FinjanCustomerDemo!2026 |

Other seeded customers are customer02 through customer15 at finjan.example. These public demo passwords are for the website login only. See [seed data](project-2304252-2304248-2304250-2304240/website/docs/SEED_DATA.md).

1. Sign in as a customer, update the profile and save a delivery address in Smouha.
2. Add a large iced latte (F-009-3) with oat milk and an extra shot, plus a 250 g house blend bag (F-033-1). The verified demo uses an EGP 335 subtotal, an EGP 25 delivery fee and BREW15 for EGP 50.25 off, totaling EGP 309.75. Try a simulated decline, then approval. Review orders and tracking.
3. Log out and sign in as an administrator. Manage the catalog, recipes, suppliers and promos. Inspect the out-of-stock kettle and low-stock travel mug, create a reorder and confirm receipt. Review the movement ledger, fulfillment workflow and dated sales reports.
4. Switch languages at any point. The interface uses RTL in Arabic and LTR in English.

## Project files

| File or directory | Purpose |
|---|---|
| [report.pdf](project-2304252-2304248-2304250-2304240/report.pdf) | Academic report with ERD, relational schema, normalization and bilingual screen evidence |
| [database_DDL.sql](project-2304252-2304248-2304250-2304240/database_DDL.sql) | 26 tables, 16 views, 63 triggers and 15 procedures |
| [database_DML.sql](project-2304252-2304248-2304250-2304240/database_DML.sql) | Fictional demonstration data for an empty project schema |
| [website/](project-2304252-2304248-2304250-2304240/website/) | Flask application, templates, assets, tests and documentation |
| [report.html](project-2304252-2304248-2304250-2304240/report.html) / [report.css](project-2304252-2304248-2304250-2304240/report.css) | Editable academic report |

## Tests, previews and report

The latest measured results are recorded in [Phase 6 verification](project-2304252-2304248-2304250-2304240/website/docs/PHASE6_VERIFICATION.md). The full native regression gate was verified on Windows. Its orchestration uses PowerShell and the documented Windows native MySQL client path.

From the submission folder on the verified Windows setup (with Chrome and Node.js installed and the scoped setup path authenticated):

```powershell
& .\website\.venv\Scripts\python.exe -m pip install -r website\requirements-test.txt
npm install --prefix website\instance --no-save --ignore-scripts --no-fund --no-audit playwright@1.65.0-alpha-2026-10-30 axe-core@4.10.3
$env:NODE_PATH = (Resolve-Path website\instance\node_modules).Path
& .\website\.venv\Scripts\python.exe website\scripts\verify.py
```

The gate verifies project schema ownership and runtime accounts, protects development checksums, runs the native SQL smoke, database/application tests and both languages in Chrome, and restores the clean test seed. Use only the explicitly disposable `finjan_test` schema for destructive verification resets.

For a fresh test-only DDL rebuild on Windows, verify schema ownership, temporarily enable the DBA trigger setting as in step 3, and run from the submission folder:

```powershell
& .\website\scripts\rebuild-db.ps1 -Database finjan_test -Reset -Smoke -MysqlExe (Get-Command mysql.exe).Source
& .\website\scripts\rebuild-db.ps1 -Database finjan_test -Reset -Seed -MysqlExe (Get-Command mysql.exe).Source
```

Restore the original global setting and reapply the generated runtime grants as in step 5 before running the gate. These resets affect only the named test schema.

The saved static design previews can be served independently from the submission folder on any platform:

```bash
python -m http.server 8001 --bind 127.0.0.1 --directory website/design-previews
```

Use `python3` instead if needed. Open the [comparison gallery](http://127.0.0.1:8001/) or [approved photographic reference](http://127.0.0.1:8001/preview-4/?hero=photo&lang=ar).

To regenerate the academic PDF on Windows after editing `report.html` or `report.css`:

```powershell
$chrome = 'C:\Program Files\Google\Chrome\Application\chrome.exe'
$reportUri = ([System.Uri](Resolve-Path report.html).Path).AbsoluteUri
$pdf = Join-Path (Get-Location) 'report.pdf'
$profile = Join-Path (Get-Location) 'website\instance\report-print-profile'
$arguments = @('--headless','--disable-gpu','--no-pdf-header-footer', ('"--user-data-dir=' + $profile + '"'), ('"--print-to-pdf=' + $pdf + '"'), ('"' + $reportUri + '"'))
$job = Start-Process -FilePath $chrome -ArgumentList $arguments -Wait -PassThru -WindowStyle Hidden
if ($job.ExitCode -ne 0 -or -not (Test-Path $pdf)) { throw 'Report printing failed' }
```

On macOS/Linux, use the installed Chrome executable with the same headless print options, an isolated user-data directory and the report's absolute file URI, or print the HTML to PDF from Chrome. Inspect the PDF after regeneration. All referenced screenshots and ERD assets are local. Additional database setup and schema documentation is in [DATABASE_DESIGN.md](project-2304252-2304248-2304250-2304240/website/docs/DATABASE_DESIGN.md) and [BACKEND_SETUP.md](project-2304252-2304248-2304250-2304240/website/docs/BACKEND_SETUP.md).

## Troubleshooting

| Problem | Resolution |
|---|---|
| `git clone` returns 404 or authentication failed | Authenticate with GitHub using an account granted access to this private repository. |
| `mysql` or `mysql_config_editor` command not found | Add the native MySQL 8.4 bin directory to PATH, or use its absolute executable path. On macOS, repeat the Homebrew PATH export. |
| MySQL error 2003 or connection refused | Start the existing MySQL service and check TCP 127.0.0.1:3306. Confirm `mysql --version` and the configured port. |
| MySQL error 1045 (access denied) | Check administrator authentication, saved setup login path, and the private `.env` credentials. Reconcile existing runtime account passwords with your DBA. |
| MySQL error 1419 while installing triggers | Record the original global setting and use the authorized DBA to temporarily enable trigger creation. Restore that setting immediately afterward. |
| MySQL error 1370 or permission denied calling a procedure | Reapply the local generated `website/instance/runtime-grants.sql` as the DBA after DDL creation. |
| Database already exists or duplicate seed rows | Seed into an empty project database. Protect existing development data. The Windows rebuild script supports guarded test-only reset/reseed; avoid resetting development. |
| Python command not found or virtual environment fails | Install Python 3.11+ and ensure it is on PATH; Ubuntu/Debian may need `python3-venv`. |
| `ModuleNotFoundError` or package errors | Use the project's virtual environment executable and reinstall `website/requirements.txt`. Run `pip check`. |
| Flask returns 503 | Verify that MySQL is running, both required schemas exist, and the restricted app account authenticates. Inspect local Flask logs. |
| Arabic untranslated | Run `website/scripts/compile-translations.py` with the project virtual environment, then restart the app. |
| Port 5000 already in use | Stop your verified local Flask server or pass `--port 5002` to Flask and open that port instead. |
| Browser gate missing Playwright or axe-core | On the verified Windows test setup, install the pinned Node dependencies under `website/instance` and set NODE_PATH as shown above. |

Never share the generated environment, runtime grant script, private database passwords or Flask signing key.

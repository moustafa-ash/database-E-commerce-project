param(
    [ValidateSet('finjan_test','finjan')]
    [string]$Database = 'finjan_test',
    [switch]$Reset,
    [switch]$Smoke,
    [switch]$Seed,
    [switch]$Reseed,
    [switch]$SmokeExisting,
    [string]$MysqlExe,
    [string]$ServerHost = '127.0.0.1',
    [ValidateRange(1,65535)]
    [int]$Port = 3306,
    [string]$LoginPath = 'finjan-setup'
)
$ErrorActionPreference = 'Stop'
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$Website = Split-Path -Parent $PSScriptRoot
$Submission = Split-Path -Parent $Website
if ($Smoke -and $Database -ne 'finjan_test') { throw 'Smoke fixtures require finjan_test.' }
if ($Smoke -and $Seed) { throw 'Smoke and demo seed fixtures require separate clean builds.' }
if ($Seed -and -not $PSBoundParameters.ContainsKey('Database')) { throw 'Select -Database finjan or finjan_test explicitly when loading demo data.' }
if (($Reseed -or $SmokeExisting) -and ($Database -ne 'finjan_test' -or -not $PSBoundParameters.ContainsKey('Database') -or $Reset -or $Smoke -or $Seed -or ($Reseed -and $SmokeExisting))) {
    throw 'Reseed/SmokeExisting requires explicit -Database finjan_test and cannot be combined with other modes.'
}
$ddl = Join-Path $Submission 'database_DDL.sql'
$dml = Join-Path $Submission 'database_DML.sql'
if (-not (Test-Path -LiteralPath $ddl -PathType Leaf)) { throw 'database_DDL.sql is missing.' }
if (($Seed -or $Reseed) -and -not (Test-Path -LiteralPath $dml -PathType Leaf)) { throw 'database_DML.sql is missing.' }
if (-not $MysqlExe) {
    $client = Get-Command mysql.exe -ErrorAction SilentlyContinue
    if ($client) {
        $MysqlExe = $client.Source
    } else {
        $MysqlExe = 'D:\MySQL\MySQL Server 8.4\bin\mysql.exe'
    }
}
if (-not (Test-Path -LiteralPath $MysqlExe -PathType Leaf)) {
    throw 'Native mysql.exe not found. Pass -MysqlExe with its absolute path.'
}
function Invoke-FinjanMysql {
    param([string]$Sql, [string]$Schema = '')
    $mysqlArguments = @("--login-path=$LoginPath", '--protocol=TCP', "--host=$ServerHost",
        "--port=$Port", '--connect-timeout=5', '--default-character-set=utf8mb4', '--show-warnings')
    if ($Schema) { $mysqlArguments += "--database=$Schema" }
    $Sql | & $MysqlExe @mysqlArguments
    if ($LASTEXITCODE -ne 0) {
        throw "Native MySQL command failed (exit $LASTEXITCODE). Verify server, port, schema and login path '$LoginPath'."
    }
}
if ($Reseed -or $SmokeExisting) {
    # Preserve the current schema and procedure grants while resetting disposable fixtures.
    $identity = Invoke-FinjanMysql "SELECT CONCAT(DATABASE(), ':', CURRENT_USER());" $Database | Select-Object -Last 1
    if ($identity -ne 'finjan_test:finjan_setup@localhost') { throw 'Unexpected setup identity; refusing to reset test fixtures.' }
    $tables = [regex]::Matches((Get-Content -Raw -Encoding UTF8 $ddl), '(?m)^CREATE TABLE ([a-z_]+) \(') |
        ForEach-Object { $_.Groups[1].Value } | Sort-Object
    $actual = Invoke-FinjanMysql "SELECT GROUP_CONCAT(TABLE_NAME ORDER BY TABLE_NAME) FROM information_schema.TABLES WHERE TABLE_SCHEMA='$Database' AND TABLE_TYPE='BASE TABLE';" $Database |
        Select-Object -Last 1
    if (-not $tables -or $actual -ne ($tables -join ',')) { throw 'Test schema tables differ from the project DDL. Verify ownership and rebuild the schema first.' }
    $truncate = ($tables | ForEach-Object { "TRUNCATE TABLE $_;" }) -join "`n"
    Invoke-FinjanMysql "SET FOREIGN_KEY_CHECKS=0;`n$truncate`nSET FOREIGN_KEY_CHECKS=1;" $Database
    if ($SmokeExisting) {
        try {
            Invoke-FinjanMysql (Get-Content -Raw -Encoding UTF8 (Join-Path $Website 'tests/database/phase1_smoke.sql')) $Database
        } finally {
            Invoke-FinjanMysql 'DROP PROCEDURE IF EXISTS smoke_assert; DROP PROCEDURE IF EXISTS expect_decline; DROP PROCEDURE IF EXISTS expect_negative; DROP PROCEDURE IF EXISTS expect_integrity_errors;' $Database
        }
    } else {
        Invoke-FinjanMysql (Get-Content -Raw -Encoding UTF8 $dml) $Database
    }
    return
}
$create = "CREATE DATABASE $Database CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;"
if ($Reset) { $create = "DROP DATABASE IF EXISTS $Database; $create" }
Invoke-FinjanMysql $create
Invoke-FinjanMysql (Get-Content -Raw -Encoding UTF8 $ddl) $Database
Invoke-FinjanMysql "SELECT VERSION() AS mysql_version; SELECT TABLE_TYPE,COUNT(*) AS object_count FROM information_schema.TABLES WHERE TABLE_SCHEMA='$Database' GROUP BY TABLE_TYPE; SELECT COUNT(*) AS triggers_count FROM information_schema.TRIGGERS WHERE TRIGGER_SCHEMA='$Database'; SELECT COUNT(*) AS procedures_count FROM information_schema.ROUTINES WHERE ROUTINE_SCHEMA='$Database';" $Database
if ($Smoke) {
    Invoke-FinjanMysql (Get-Content -Raw -Encoding UTF8 (Join-Path $Website 'tests/database/phase1_smoke.sql')) $Database
}
if ($Seed) {
    Invoke-FinjanMysql (Get-Content -Raw -Encoding UTF8 $dml) $Database
}

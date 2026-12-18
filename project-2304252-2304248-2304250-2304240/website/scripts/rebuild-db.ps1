param(
    [ValidateSet('finjan_test','finjan')]
    [string]$Database = 'finjan_test',
    [switch]$Reset,
    [switch]$Smoke
)
$ErrorActionPreference = 'Stop'
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$Website = Split-Path -Parent $PSScriptRoot
$Submission = Split-Path -Parent $Website
if ($Smoke -and $Database -ne 'finjan_test') { throw 'Smoke fixtures require finjan_test.' }
function Invoke-FinjanMysql {
    param([string]$Sql, [string]$Schema = '')
    $command = 'export MYSQL_PWD="$MYSQL_ROOT_PASSWORD"; exec mysql --default-character-set=utf8mb4 -uroot --show-warnings'
    if ($Schema) { $command += " $Schema" }
    $Sql | docker compose --project-directory $Website exec -T mysql sh -c $command
    if ($LASTEXITCODE -ne 0) { throw "MySQL command failed (exit $LASTEXITCODE)" }
}
$create = "CREATE DATABASE IF NOT EXISTS $Database CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;"
if ($Reset) { $create = "DROP DATABASE IF EXISTS $Database; $create" }
Invoke-FinjanMysql $create
Invoke-FinjanMysql (Get-Content -Raw -Encoding UTF8 (Join-Path $Submission 'database_DDL.sql')) $Database
Invoke-FinjanMysql "SELECT VERSION() AS mysql_version; SELECT TABLE_TYPE,COUNT(*) AS object_count FROM information_schema.TABLES WHERE TABLE_SCHEMA='$Database' GROUP BY TABLE_TYPE; SELECT COUNT(*) AS triggers_count FROM information_schema.TRIGGERS WHERE TRIGGER_SCHEMA='$Database'; SELECT COUNT(*) AS procedures_count FROM information_schema.ROUTINES WHERE ROUTINE_SCHEMA='$Database';" $Database
if ($Smoke) {
    Invoke-FinjanMysql (Get-Content -Raw -Encoding UTF8 (Join-Path $Website 'tests/database/phase1_smoke.sql')) $Database
}

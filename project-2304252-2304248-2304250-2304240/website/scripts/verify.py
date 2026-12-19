"""Run Phase 5 against the existing native, disposable test schema."""

import os
import re
import socket
import subprocess
import sys
import time
from pathlib import Path
from urllib.request import urlopen

WEBSITE = Path(__file__).resolve().parents[1]
MYSQL = r"D:\MySQL\MySQL Server 8.4\bin\mysql.exe"
LOGIN = "finjan-setup"


def run(*args, **kwargs):
    print("+", subprocess.list2cmdline([str(arg) for arg in args]), flush=True)
    return subprocess.run(args, cwd=WEBSITE, check=True, **kwargs)


def sql(statement):
    return run(
        MYSQL,
        f"--login-path={LOGIN}",
        "--protocol=TCP",
        "--host=127.0.0.1",
        "--port=3306",
        "--connect-timeout=5",
        "--batch",
        "--skip-column-names",
        "-e",
        statement,
        capture_output=True,
        text=True,
    ).stdout.strip()


def reset(mode):
    run(
        "powershell.exe",
        "-NoProfile",
        "-File",
        WEBSITE / "scripts/rebuild-db.ps1",
        "-Database",
        "finjan_test",
        mode,
        "-MysqlExe",
        MYSQL,
        "-LoginPath",
        LOGIN,
    )


def schema_check():
    ddl = (WEBSITE.parent / "database_DDL.sql").read_text(encoding="utf-8")
    for kind, metadata, schema, name in (
        ("TABLE", "TABLES", "TABLE_SCHEMA", "TABLE_NAME"),
        ("VIEW", "VIEWS", "TABLE_SCHEMA", "TABLE_NAME"),
        ("TRIGGER", "TRIGGERS", "TRIGGER_SCHEMA", "TRIGGER_NAME"),
        ("PROCEDURE", "ROUTINES", "ROUTINE_SCHEMA", "ROUTINE_NAME"),
    ):
        expected = sorted(re.findall(rf"^CREATE {kind} ([a-z_]+)\b", ddl, re.MULTILINE))
        extra = " AND TABLE_TYPE='BASE TABLE'" if kind == "TABLE" else ""
        for database in ("finjan", "finjan_test"):
            actual = sql(
                f"SELECT {name} FROM information_schema.{metadata} "
                f"WHERE {schema}='{database}'{extra} ORDER BY {name}"
            ).splitlines()
            if sorted(actual) != expected:
                raise RuntimeError(
                    f"{database} {kind} names differ from the project DDL"
                )
        print(f"Both schemas: {len(expected)} {kind.lower()} objects", flush=True)


def development_checksum():
    tables = sql(
        "SELECT TABLE_NAME FROM information_schema.TABLES WHERE TABLE_SCHEMA='finjan' "
        "AND TABLE_TYPE='BASE TABLE' ORDER BY TABLE_NAME"
    ).splitlines()
    return sql("CHECKSUM TABLE " + ",".join(f"finjan.`{table}`" for table in tables))


def runtime_check():
    sys.path.insert(0, str(WEBSITE))
    from dotenv import dotenv_values

    from finjan import create_app, db

    values = dotenv_values(WEBSITE / ".env")
    for testing, schema, user in (
        (False, "finjan", "finjan_app"),
        (True, "finjan_test", "finjan_test_app"),
    ):
        config = dict(
            TESTING=testing,
            MYSQL_DATABASE=schema,
            MYSQL_HOST="127.0.0.1",
            MYSQL_PORT=3306,
            MYSQL_USER=user,
            MYSQL_PASSWORD=values[
                "MYSQL_TEST_PASSWORD" if testing else "MYSQL_PASSWORD"
            ],
        )
        with create_app(config).app_context():
            identity = db.one("SELECT DATABASE() schema_name, CURRENT_USER() principal")
            if identity != {"schema_name": schema, "principal": user + "@localhost"}:
                raise RuntimeError("Unexpected runtime principal")
            grants = db.select("SHOW GRANTS")
            if (
                sum(
                    "GRANT EXECUTE ON PROCEDURE" in next(iter(row.values()))
                    for row in grants
                )
                != 7
            ):
                raise RuntimeError(f"Incorrect public procedure grants for {user}")
        print(f"Verified restricted runtime {user} on {schema}", flush=True)


def browser():
    with socket.socket() as probe:
        if probe.connect_ex(("127.0.0.1", 5001)) == 0:
            raise RuntimeError("Port 5001 is already occupied")
    env = os.environ.copy()
    env.setdefault(
        "NODE_PATH",
        str(Path(env["APPDATA"]) / "npm/node_modules/@playwright/cli/node_modules"),
    )
    env.setdefault("FINJAN_SCREENSHOTS", str(WEBSITE / "docs/phase5"))
    log_path = WEBSITE / "instance/phase5-browser-server.log"
    with (
        log_path.open("w", encoding="utf-8") as log,
        subprocess.Popen(
            [sys.executable, "tests/phase4b_server.py"],
            cwd=WEBSITE,
            env=env,
            stdout=log,
            stderr=subprocess.STDOUT,
        ) as server,
    ):
        try:
            for _ in range(60):
                if server.poll() is not None:
                    raise RuntimeError("Isolated browser server failed to start")
                try:
                    with urlopen(
                        "http://127.0.0.1:5001/en/login", timeout=1
                    ) as response:
                        if (
                            response.headers.get("X-Finjan-Test-Schema")
                            != "finjan_test"
                        ):
                            raise RuntimeError(
                                "Port 5001 is occupied by a different server"
                            )
                        break
                except OSError:
                    time.sleep(0.5)
            else:
                raise RuntimeError("Isolated browser server did not respond")
            run("node", "tests/phase4b.cjs", env=env)
        finally:
            server.terminate()
            server.wait(timeout=10)


def main():
    identity = sql(
        "SELECT VERSION(),CURRENT_USER(),@@GLOBAL.log_bin_trust_function_creators"
    )
    print("Native server:", identity, flush=True)
    if (
        not identity.startswith("8.4.")
        or identity.split("\t")[1] != "finjan_setup@localhost"
    ):
        raise RuntimeError("Expected the native MySQL 8.4 project setup principal")
    schema_check()
    runtime_check()
    before = development_checksum()
    if not before or "NULL" in before:
        raise RuntimeError("Development table checksums unavailable")
    run(sys.executable, "-m", "pip", "check")
    run(
        sys.executable,
        "-m",
        "ruff",
        "check",
        "--isolated",
        "--select",
        "E4,E7,E9,F,I",
        "finjan",
        "tests/application",
        "tests/database",
        "scripts/verify.py",
        "tests/phase4b_server.py",
    )
    run(
        sys.executable,
        "-m",
        "ruff",
        "format",
        "--isolated",
        "--check",
        "finjan",
        "tests/application",
        "tests/database",
        "scripts/verify.py",
        "tests/phase4b_server.py",
    )
    run("node", "--check", "tests/phase4b.cjs")
    try:
        reset("-SmokeExisting")
        reset("-Reseed")
        run(
            sys.executable,
            "-m",
            "pytest",
            "tests/database",
            "-q",
            env={**os.environ, "FINJAN_MYSQL_EXE": MYSQL, "FINJAN_LOGIN_PATH": LOGIN},
        )
        reset("-Reseed")
        run(
            sys.executable,
            "-m",
            "pytest",
            "tests/application",
            "-q",
            "--cov=finjan",
            "--cov-report=term-missing",
            "--cov-fail-under=85",
        )
        reset("-Reseed")
        browser()
    finally:
        reset("-Reseed")
        schema_check()
        runtime_check()
        if development_checksum() != before:
            raise RuntimeError(
                "Development table checksums changed during verification"
            )
        if (
            sql(
                "SELECT VERSION(),CURRENT_USER(),@@GLOBAL.log_bin_trust_function_creators"
            )
            != identity
        ):
            raise RuntimeError("Native server identity or trigger setting changed")
        counts = sql(
            "SELECT COUNT(*) FROM finjan_test.orders; SELECT COUNT(*) FROM finjan_test.products; "
            "SELECT COUNT(*) FROM finjan_test.categories"
        )
        if counts.splitlines() != ["150", "64", "8"]:
            raise RuntimeError("Unexpected final test fixture counts")
        print(
            "Verified final test seed, unchanged development checksums, and original global setting",
            flush=True,
        )
    print("Phase 5 verification passed", flush=True)


if __name__ == "__main__":
    main()

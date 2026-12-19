"""Loopback browser-test server for the isolated native test schema."""

import sys
from pathlib import Path
from secrets import token_hex

from dotenv import dotenv_values

website = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(website))

from finjan import create_app, db  # noqa: E402 (project path above)

values = dotenv_values(website / ".env")
app = create_app(
    dict(
        TESTING=True,
        SECRET_KEY=token_hex(32),
        MYSQL_HOST="127.0.0.1",
        MYSQL_PORT=3306,
        MYSQL_DATABASE="finjan_test",
        MYSQL_USER=values["MYSQL_TEST_USER"],
        MYSQL_PASSWORD=values["MYSQL_TEST_PASSWORD"],
        SESSION_COOKIE_SECURE=False,
    )
)
with app.app_context():
    identity = db.one("SELECT DATABASE() schema_name, CURRENT_USER() principal")
    assert identity["schema_name"] == "finjan_test"
    assert identity["principal"].startswith("finjan_test_app@")


@app.after_request
def identify_test_server(response):
    response.headers["X-Finjan-Test-Schema"] = "finjan_test"
    return response


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001, use_reloader=False)

import sys
from pathlib import Path
from uuid import uuid4

import pytest
from dotenv import dotenv_values

WEBSITE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(WEBSITE))

from finjan import create_app, db  # noqa: E402 (project path above)


@pytest.fixture(scope="session")
def app():
    values = dotenv_values(WEBSITE / ".env")
    return create_app(
        dict(
            TESTING=True,
            SECRET_KEY="test-only-key",
            MYSQL_HOST="127.0.0.1",
            MYSQL_PORT=3306,
            MYSQL_DATABASE="finjan_test",
            MYSQL_USER=values.get("MYSQL_TEST_USER", "finjan_test_app"),
            MYSQL_PASSWORD=values.get("MYSQL_TEST_PASSWORD", "missing"),
            SESSION_COOKIE_SECURE=False,
        )
    )


@pytest.fixture(scope="session")
def native(app):
    with app.app_context():
        row = db.one("SELECT DATABASE() schema_name,CURRENT_USER() principal")
        assert row["schema_name"] == "finjan_test"
        assert row["principal"].startswith("finjan_test_app@")
    return app


def csrf(client):
    response = client.get("/en/login")
    assert response.status_code == 200
    import re

    return re.search(
        r'name="csrf_token" value="([^"]+)"', response.get_data(as_text=True)
    ).group(1)


def post(client, path, fields):
    from werkzeug.datastructures import MultiDict

    data = MultiDict(fields.items() if isinstance(fields, dict) else fields)
    data.add("csrf_token", csrf(client))
    return client.post(path, data=data)


def sign_in(client, email, password):
    return post(client, "/en/login", dict(email=email, password=password))


@pytest.fixture
def customer(native):
    client = native.test_client()
    email = f"phase3-{uuid4().hex}@example.test"
    password = "NativeDemoTest!2026"
    assert (
        post(
            client,
            "/en/signup",
            dict(
                email=email,
                password=password,
                first_name="Route",
                last_name="Test",
                phone="01000000000",
            ),
        ).status_code
        == 302
    )
    assert sign_in(client, email, password).status_code == 302
    return client, email, password


@pytest.fixture
def admin(native):
    client = native.test_client()
    assert (
        sign_in(client, "admin@finjan.example", "FinjanAdminDemo!2026").status_code
        == 302
    )
    return client

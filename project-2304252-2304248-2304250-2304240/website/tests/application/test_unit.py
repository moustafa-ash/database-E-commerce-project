from datetime import datetime
from decimal import Decimal

import pytest

from finjan import create_app, db
from finjan import validation as v


@pytest.mark.parametrize("data", ["NaN", "Infinity", "-1", "1.001", "100000000", "x"])
def test_decimal_rejects(data):
    with pytest.raises(db.Invalid):
        v.decimal({"value": data}, "value")


def test_decimal_and_cairo_boundary():
    assert v.decimal({"value": "12.50"}, "value") == Decimal("12.50")
    assert v.decimal({"value": "0.01"}, "value", 0.01) == Decimal("0.01")
    assert v.date_range({"start": "2026-12-18", "end": "2026-12-18"}) == (
        datetime(2026, 12, 17, 22),
        datetime(2026, 12, 18, 22),
    )


def test_strict_identifier_and_sort():
    for value in ("0", "-1", "1.0", "1 OR 1"):
        with pytest.raises(db.Invalid):
            v.integer({"id": value}, "id")
    from finjan.repository import catalog

    with pytest.raises(db.Invalid):
        catalog({"sort": "price; DROP TABLE products"})


def test_locale_csrf_templates_and_error_pages(app):
    client = app.test_client()
    for locale, direction, heading in (
        ("en", "ltr", "Log in"),
        ("ar", "rtl", "تسجيل الدخول"),
    ):
        response = client.get(f"/{locale}/login")
        assert response.status_code == 200
        assert f'lang="{locale}" dir="{direction}"' in response.get_data(as_text=True)
        assert heading in response.get_data(as_text=True)
        assert client.get(f"/{locale}/signup").status_code == 200
        assert client.post(f"/{locale}/signup", data={}).status_code == 400
        assert client.get(f"/{locale}/missing").status_code == 404
        assert client.get(f"/{locale}/cart").status_code == 302
    assert client.get("/xx/login").status_code == 404
    assert client.get("/").status_code == 302
    for template in app.jinja_env.list_templates():
        app.jinja_env.get_template(template)


def test_test_configuration_cannot_use_development():
    with pytest.raises(RuntimeError):
        create_app(
            dict(
                TESTING=True,
                SECRET_KEY="example",
                MYSQL_PASSWORD="example",
                MYSQL_DATABASE="finjan",
            )
        )


def test_service_error_renders_with_an_existing_session(app, monkeypatch):
    import pymysql

    def unavailable():
        raise pymysql.OperationalError(2003, "private database connection detail")

    monkeypatch.setattr(db, "connect", unavailable)
    client = app.test_client()
    with client.session_transaction() as session:
        session["_user_id"] = "1:1"
    for locale in ("en", "ar"):
        response = client.get(f"/{locale}/")
        assert response.status_code == 503
        assert f'lang="{locale}"' in response.get_data(as_text=True)
        assert "private database connection detail" not in response.get_data(
            as_text=True
        )


def test_procedure_retries_same_arguments(monkeypatch):
    from contextlib import contextmanager

    import pymysql

    attempts = []

    class Cursor:
        description = True

        def execute(self, sql, params):
            attempts.append((sql, params))
            if len(attempts) < 3:
                raise pymysql.OperationalError(1213, "deadlock")

        def fetchone(self):
            return {"order_id": 42}

        def nextset(self):
            return None

    class Connection:
        @contextmanager
        def cursor(self):
            yield Cursor()

    @contextmanager
    def connect():
        yield Connection()

    monkeypatch.setattr(db, "connect", connect)
    monkeypatch.setattr(db.time, "sleep", lambda _: None)
    args = (1, 2, 3, None, "token", "100.00", True)
    assert db.call("checkout", *args) == {"order_id": 42}
    assert len(attempts) == 3 and all(item == attempts[0] for item in attempts)


def test_read_results_are_lists_and_connection_closes(app, monkeypatch):
    from contextlib import contextmanager

    opened = []

    class Cursor:
        def execute(self, sql, params):
            pass

        def fetchall(self):
            return ()

    class Connection:
        closed = False

        @contextmanager
        def cursor(self):
            yield Cursor()

        def close(self):
            self.closed = True

    def connect():
        connection = Connection()
        opened.append(connection)
        return connection

    monkeypatch.setattr(db, "connect", connect)
    with app.app_context():
        assert db.select("SELECT 1 WHERE FALSE") == []
        assert db.one("SELECT 1 WHERE FALSE") is None
        assert len(opened) == 1 and not opened[0].closed
    assert opened[0].closed


def test_alternate_configuration_stock(monkeypatch):
    from finjan import repository as repo
    from finjan import services

    monkeypatch.setattr(
        repo,
        "requirements",
        lambda _: [
            {
                "inventory_item_id": 1,
                "required_quantity": Decimal(2),
                "quantity": Decimal(3),
            }
        ],
    )
    monkeypatch.setattr(
        repo,
        "option_requirements",
        lambda _: [
            {
                "option_id": 1,
                "inventory_item_id": 2,
                "required_quantity": Decimal(1),
                "quantity": Decimal(0),
            },
            {
                "option_id": 2,
                "inventory_item_id": 3,
                "required_quantity": Decimal(1),
                "quantity": Decimal(2),
            },
        ],
    )
    product = {
        "is_active": True,
        "variants": [{"variant_id": 1, "is_active": True}],
        "groups": [
            {
                "is_required": True,
                "options": [
                    {"option_id": 1, "is_active": True},
                    {"option_id": 2, "is_active": True},
                ],
            }
        ],
    }
    services.availability(product)
    assert product["variants"][0]["available"]
    product["groups"][0]["options"][1]["is_active"] = False
    services.availability(product)
    assert not product["variants"][0]["available"]

import ast
import re
from concurrent.futures import ThreadPoolExecutor
from gettext import GNUTranslations
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from threading import Barrier
from uuid import uuid4

import pytest
from conftest import csrf, post, sign_in
from itsdangerous import TimestampSigner, URLSafeTimedSerializer
from jinja2 import nodes
from PIL import Image

from finjan import db
from finjan import validation as v


@pytest.mark.parametrize("value", [None, 12, [], {}, "", " ", "x" * 81])
def test_text_boundary(value):
    with pytest.raises(db.Invalid):
        v.text({"value": value}, "value", 80)


@pytest.mark.parametrize("value", [None, 123456789012, [], "a" * 11, "a" * 129])
def test_password_boundary(value):
    with pytest.raises(db.Invalid):
        v.password({"password": value})


def test_unicode_validation_and_invalid_dates():
    assert v.text({"name": "  فنجان & café ☕  "}, "name", 80) == "فنجان & café ☕"
    assert v.text({}, "optional", 80, False) is None
    for value in (None, "2026-02-30T01:00", "2026-12-19T00:00+02:00", "2026-12-19"):
        with pytest.raises(db.Invalid):
            v.cairo_datetime(value)
    for data in (
        {"start": "2027-01-01", "end": "2026-01-01"},
        {"end": "9999-12-31"},
        {"start": 1},
    ):
        with pytest.raises(db.Invalid):
            v.date_range(data)


def test_translation_catalog_and_seed_images(native):
    from finjan import admin, routes

    folder = Path(native.root_path)
    keys = set(routes.SQL_ERRORS.values()) | set(admin.TABLE_LABELS.values())
    keys.update(
        label for _, fields in admin.DEFINITIONS.values() for _, label, _, _ in fields
    )
    for path in folder.glob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Call) and node.args:
                name = getattr(node.func, "id", getattr(node.func, "attr", None))
                arg = node.args[0]
                if (
                    name in ("gettext", "Invalid")
                    and isinstance(arg, ast.Constant)
                    and isinstance(arg.value, str)
                ):
                    keys.add(arg.value)
    for path in (folder / "templates").glob("*.html"):
        for node in native.jinja_env.parse(path.read_text(encoding="utf-8")).find_all(
            nodes.Call
        ):
            if (
                isinstance(node.node, nodes.Name)
                and node.node.name == "_"
                and node.args
                and isinstance(node.args[0], nodes.Const)
            ):
                keys.add(node.args[0].value)
    with (folder / "translations/ar/LC_MESSAGES/messages.mo").open("rb") as compiled:
        translations = GNUTranslations(compiled)
    assert not {key for key in keys if key not in translations._catalog}
    with native.app_context():
        paths = db.select(
            "SELECT image_path FROM products WHERE product_id<=64 UNION ALL SELECT image_path FROM categories WHERE category_id<=8"
        )
    assert len(paths) == 72
    hashes = set()
    for entry in paths:
        path = folder / "static" / entry["image_path"]
        with Image.open(path) as photo:
            photo.load()
            assert photo.format == "WEBP" and min(photo.size) > 0
        hashes.add(sha256(path.read_bytes()).digest())
    assert len(hashes) == 72


def test_security_headers_and_bad_routes(app):
    client = app.test_client()
    for locale in ("ar", "en"):
        response = client.get(f"/{locale}/login")
        assert response.status_code == 200
        assert response.headers["X-Content-Type-Options"] == "nosniff"
        assert response.headers["X-Frame-Options"] == "DENY"
        assert "frame-ancestors 'none'" in response.headers["Content-Security-Policy"]
        assert response.headers["Cache-Control"] == "no-store"
        cookie = response.headers["Set-Cookie"]
        assert "HttpOnly" in cookie and "SameSite=Lax" in cookie
        assert (
            client.post(f"/{locale}/login", data={"csrf_token": "tampered"}).status_code
            == 400
        )
        assert client.get(f"/{locale}/logout").status_code == 405
        assert (
            client.post(
                f"/{locale}/language",
                data={"csrf_token": csrf(client), "language": "xx"},
            ).status_code
            == 400
        )
        assert (
            post(
                client,
                f"/{locale}/language",
                dict(language=locale, return_to="//evil.example"),
            ).location
            == f"/{locale}/"
        )
    assert (
        client.post(
            "/en/signup",
            data=b"x" * (4 * 1024 * 1024 + 1),
            content_type="application/x-www-form-urlencoded",
        ).status_code
        == 413
    )


def row(app, sql, params=()):
    with app.app_context():
        return db.one(sql, params)


def prepare(native, customer, variant=571):
    client, email, password = customer
    assert (
        post(
            client,
            "/en/addresses",
            dict(action="add", zone_id=1, street="شارع Test & café", building="1"),
        ).status_code
        == 302
    )
    user = row(native, "SELECT user_id FROM users WHERE email=%s", (email,))["user_id"]
    address = row(
        native, "SELECT address_id FROM addresses WHERE customer_id=%s", (user,)
    )["address_id"]
    assert (
        post(
            client,
            "/en/cart",
            dict(
                action="add", variant_id=variant, quantity=1, price="0.01", role="Admin"
            ),
        ).status_code
        == 302
    )
    return client, email, password, user, address


def signed_quote(client, address, promo=""):
    response = post(
        client, "/en/checkout", dict(action="quote", address_id=address, promo=promo)
    )
    assert response.status_code == 200
    return re.search(
        r'name="quote" value="([^"]+)"', response.get_data(as_text=True)
    ).group(1)


def race_posts(clients, path, data):
    tokens = [csrf(client) for client in clients]
    barrier = Barrier(len(clients))

    def submit(pair):
        client, token = pair
        barrier.wait(timeout=10)
        return client.post(path, data={**data, "csrf_token": token})

    with ThreadPoolExecutor(max_workers=len(clients)) as executor:
        return list(executor.map(submit, zip(clients, tokens)))


def test_signup_role_injection_and_transaction_rollback(native, customer):
    client, email, _ = customer
    assert (
        post(
            client,
            "/en/signup",
            dict(
                email=email,
                password="NativeDemoTest!2026",
                first_name="Duplicate",
                last_name="Test",
                phone="123",
                role="Admin",
            ),
        ).status_code
        == 400
    )
    assert (
        row(native, "SELECT role FROM users WHERE email=%s", (email,))["role"]
        == "Customer"
    )
    bad = f"{uuid4().hex}@example.test"
    assert (
        post(
            client,
            "/en/signup",
            dict(
                email=bad,
                password="NativeDemoTest!2026",
                first_name="",
                last_name="Test",
                phone="123",
                role="Admin",
            ),
        ).status_code
        == 400
    )
    assert row(native, "SELECT user_id FROM users WHERE email=%s", (bad,)) is None
    assert (
        post(
            client,
            "/en/profile",
            dict(
                email=email,
                first_name="<img src=x onerror=alert(1)>",
                last_name="أحمد",
                phone="123",
                role="Admin",
            ),
        ).status_code
        == 302
    )
    response = client.get("/ar/profile").get_data(as_text=True)
    assert "&lt;img" in response and "<img src=x" not in response
    assert client.get("/en/admin/manage/products").status_code == 403


def test_cart_configuration_and_ownership(native, customer):
    client, email, _ = customer
    for quantity in ("", "0", "-1", "100", "1.5", "1e2", "١", "9" * 30):
        assert (
            post(
                client,
                "/en/cart",
                dict(action="add", variant_id=571, quantity=quantity),
            ).status_code
            == 400
        )
    assert (
        post(
            client, "/en/cart", dict(action="add", variant_id=999999, quantity=1)
        ).status_code
        == 409
    )
    assert post(client, "/en/cart", dict(action="unknown")).status_code == 400
    config = [
        ("action", "add"),
        ("variant_id", 93),
        ("quantity", 1),
        ("option_id", 912),
        ("option_id", 921),
        ("option_id", 932),
    ]
    assert post(client, "/en/cart", config + [("option_id", 912)]).status_code == 400
    assert post(client, "/en/cart", config).status_code == 302
    assert (
        post(client, "/en/cart", config + [("notes", "second line")]).status_code == 302
    )
    with native.app_context():
        lines = db.select(
            "SELECT cart_item_id,notes FROM cart_items JOIN carts USING(cart_id) JOIN users ON customer_id=user_id WHERE email=%s ORDER BY cart_item_id",
            (email,),
        )
    assert len(lines) == 2 and lines[0]["notes"] != lines[1]["notes"]
    line = lines[0]["cart_item_id"]
    other = native.test_client()
    assert (
        sign_in(
            other, "customer01@finjan.example", "FinjanCustomerDemo!2026"
        ).status_code
        == 302
    )
    assert (
        post(other, "/en/cart", dict(action="remove", line_id=line)).status_code == 404
    )
    assert other.get(f"/en/product/9?line={line}").status_code == 404
    fields = [
        ("action", "update"),
        ("line_id", line),
        ("variant_id", 93),
        ("quantity", 2),
        ("option_id", 912),
    ]
    assert post(client, "/en/cart", fields).status_code == 400
    assert (
        row(native, "SELECT quantity FROM cart_items WHERE cart_item_id=%s", (line,))[
            "quantity"
        ]
        == 1
    )
    assert (
        post(
            client, "/en/cart", fields + [("option_id", 921), ("option_id", 932)]
        ).status_code
        == 302
    )
    assert (
        post(
            client, "/en/cart", dict(action="remove", line_id=lines[1]["cart_item_id"])
        ).status_code
        == 302
    )
    assert post(client, "/en/cart", dict(action="clear")).status_code == 302
    assert "Empty cart" in client.get("/en/cart").get_data(as_text=True)


def test_stale_fee_price_promo_and_expired_quote(native, customer, monkeypatch):
    client, _, _, user, address = prepare(native, customer)
    original_price = row(
        native, "SELECT price FROM product_variants WHERE variant_id=571"
    )["price"]
    original_fee = row(native, "SELECT fee FROM delivery_zones WHERE zone_id=1")["fee"]
    original_discount = row(
        native, "SELECT discount_value FROM promo_codes WHERE code='COFFEE5'"
    )["discount_value"]
    mutations = [
        ("UPDATE product_variants SET price=%s WHERE variant_id=571", original_price),
        ("UPDATE delivery_zones SET fee=%s WHERE zone_id=1", original_fee),
        (
            "UPDATE promo_codes SET discount_value=%s WHERE code='COFFEE5'",
            original_discount,
        ),
    ]
    before = row(native, "SELECT COUNT(*) n FROM orders WHERE customer_id=%s", (user,))
    for statement, original in mutations:
        quote = signed_quote(client, address, "COFFEE5")
        try:
            with native.app_context(), db.transaction() as cursor:
                cursor.execute(statement, (original + 1,))
            assert (
                post(
                    client,
                    "/en/checkout",
                    dict(action="pay", quote=quote, payment="approve"),
                ).status_code
                == 409
            )
            assert (
                row(
                    native,
                    "SELECT COUNT(*) n FROM orders WHERE customer_id=%s",
                    (user,),
                )
                == before
            )
        finally:
            with native.app_context(), db.transaction() as cursor:
                cursor.execute(statement, (original,))
    serializer = URLSafeTimedSerializer(native.secret_key, salt="checkout")
    payload = serializer.loads(signed_quote(client, address))
    with monkeypatch.context() as patch:
        timestamp = TimestampSigner.get_timestamp
        patch.setattr(
            TimestampSigner, "get_timestamp", lambda self: timestamp(self) - 901
        )
        expired = serializer.dumps(payload)
    assert (
        post(
            client, "/en/checkout", dict(action="pay", quote=expired, payment="approve")
        ).status_code
        == 409
    )
    for promo in ("EXPIRED20", "COMINGSOON", "INACTIVE", "EXHAUSTED", "' OR 1=1 --"):
        assert (
            post(
                client,
                "/en/checkout",
                dict(action="quote", address_id=address, promo=promo),
            ).status_code
            == 400
        )
    assert (
        row(native, "SELECT COUNT(*) n FROM orders WHERE customer_id=%s", (user,))
        == before
    )


def test_duplicate_checkout_and_cancel_concurrently(native, customer):
    client, email, password, user, address = prepare(native, customer)
    other = native.test_client()
    assert sign_in(other, email, password).status_code == 302
    foreign = native.test_client()
    assert (
        sign_in(
            foreign, "customer02@finjan.example", "FinjanCustomerDemo!2026"
        ).status_code
        == 302
    )
    quote = signed_quote(client, address)
    assert (
        post(
            foreign, "/en/checkout", dict(action="pay", quote=quote, payment="approve")
        ).status_code
        == 403
    )
    results = race_posts(
        [client, other],
        "/en/checkout",
        dict(action="pay", quote=quote, payment="approve"),
    )
    assert all(result.status_code == 302 for result in results)
    assert results[0].location == results[1].location
    order_id = int(results[0].location.rsplit("/", 1)[-1])
    assert (
        row(native, "SELECT COUNT(*) n FROM orders WHERE customer_id=%s", (user,))["n"]
        == 1
    )
    assert row(
        native,
        "SELECT p.amount=t.total matched,p.status FROM payments p JOIN v_order_totals t USING(order_id) WHERE p.order_id=%s",
        (order_id,),
    ) == {"matched": 1, "status": "Paid"}
    assert post(foreign, results[0].location, {}).status_code == 404
    assert all(
        result.status_code == 302
        for result in race_posts([client, other], results[0].location, {})
    )
    assert (
        row(native, "SELECT status FROM payments WHERE order_id=%s", (order_id,))[
            "status"
        ]
        == "Refunded"
    )
    assert (
        row(
            native,
            "SELECT SUM(quantity_change) balance FROM stock_movements WHERE order_id=%s",
            (order_id,),
        )["balance"]
        == 0
    )
    assert (
        row(
            native,
            "SELECT COUNT(*) n FROM (SELECT inventory_item_id FROM stock_movements WHERE order_id=%s GROUP BY inventory_item_id HAVING SUM(quantity_change)<>0) x",
            (order_id,),
        )["n"]
        == 0
    )


def test_supplier_receipt_concurrently(native, admin):
    other = native.test_client()
    assert (
        sign_in(other, "manager@finjan.example", "FinjanAdminDemo!2026").status_code
        == 302
    )
    pending = row(
        native,
        "SELECT supplier_order_id,inventory_item_id,quantity FROM supplier_orders WHERE status='Pending' ORDER BY supplier_order_id LIMIT 1",
    )
    original = row(
        native,
        "SELECT quantity FROM stock WHERE inventory_item_id=%s",
        (pending["inventory_item_id"],),
    )["quantity"]
    responses = race_posts(
        [admin, other],
        "/en/admin/procurement",
        dict(action="receive", id=pending["supplier_order_id"]),
    )
    assert all(result.status_code == 302 for result in responses)
    assert (
        row(
            native,
            "SELECT quantity FROM stock WHERE inventory_item_id=%s",
            (pending["inventory_item_id"],),
        )["quantity"]
        == original + pending["quantity"]
    )
    assert (
        row(
            native,
            "SELECT COUNT(*) n FROM stock_movements WHERE supplier_order_id=%s AND movement_type='Receipt'",
            (pending["supplier_order_id"],),
        )["n"]
        == 1
    )


def test_session_expiration_and_password_exactness(native, customer, monkeypatch):
    client, email, current = customer
    password = "a" * 128
    assert (
        post(
            client, "/en/password", dict(current_password=current, password=password)
        ).status_code
        == 302
    )
    assert sign_in(client, email, password).status_code == 302
    assert (
        post(
            client,
            "/en/password",
            dict(current_password=password + "x", password="ChangedPassword!2026"),
        ).status_code
        == 401
    )
    with client.session_transaction() as session:
        data = dict(session)
    assert "_user_id" in data
    serializer = native.session_interface.get_signing_serializer(native)
    with monkeypatch.context() as patch:
        timestamp = TimestampSigner.get_timestamp
        patch.setattr(
            TimestampSigner, "get_timestamp", lambda self: timestamp(self) - 3601
        )
        expired = serializer.dumps(data)
    client.set_cookie(native.config["SESSION_COOKIE_NAME"], expired)
    assert client.get("/en/profile").status_code == 302


@pytest.mark.parametrize(
    "payload,filename",
    [
        (b"<svg onload='alert(1)'/>", "image.svg"),
        (b"<script>alert(1)</script>", "../image.webp"),
        (b"GIF89a", "image.gif"),
    ],
)
def test_malicious_image_rejected(native, admin, payload, filename):
    product = row(native, "SELECT * FROM products WHERE product_id=9")
    fields = {
        key: product[key]
        for key in (
            "category_id",
            "name_en",
            "name_ar",
            "description_en",
            "description_ar",
            "product_type",
        )
    }
    response = admin.post(
        "/en/admin/manage/products",
        data={
            **fields,
            "id": 9,
            "is_active": "1",
            "csrf_token": csrf(admin),
            "image": (BytesIO(payload), filename),
        },
    )
    assert response.status_code == 400
    assert (
        row(native, "SELECT image_path FROM products WHERE product_id=9")["image_path"]
        == product["image_path"]
    )
    assert admin.get("/en/admin/uploads/evil.html").status_code == 404

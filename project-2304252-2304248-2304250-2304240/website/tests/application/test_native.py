import re
from datetime import UTC
from decimal import Decimal
from io import BytesIO
from uuid import uuid4

import pymysql
import pytest
from conftest import csrf, post, sign_in
from flask import template_rendered
from PIL import Image

from finjan import db
from finjan import validation as v


def scalar(app, sql, params=()):
    with app.app_context():
        return db.one(sql, params)


def test_native_account_and_catalog(native):
    client = native.test_client()
    for locale in ("en", "ar"):
        for path in (
            "/",
            "/product/9",
            "/product/64",
            "/?q=لاتيه",
            "/?q=Latte",
            "/?category=2&min=1&max=500&sort=price&page=1",
        ):
            response = client.get(f"/{locale}{path}")
            assert response.status_code == 200
    assert client.get("/en/?sort=DROP%20TABLE").status_code == 400
    assert client.get("/en/?q=%27%20OR%201%3D1").status_code == 200
    assert client.get("/en/product/99999999").status_code == 404
    assert "لاتيه" in client.get("/ar/product/9").get_data(as_text=True)
    assert "Unavailable" in client.get("/en/product/64").get_data(as_text=True)


def test_account_and_permissions(native, customer):
    client, email, password = customer
    assert client.get("/en/admin/").status_code == 403
    assert (
        client.post("/en/profile", data=dict(email="bad@example.test")).status_code
        == 400
    )
    assert client.get("/ar/profile").status_code == 200
    assert (
        post(
            client,
            "/en/profile",
            dict(email=email, first_name="Updated", last_name="Test", phone="0101"),
        ).status_code
        == 302
    )
    assert "Updated" in client.get("/en/profile").get_data(as_text=True)
    assert post(client, "/en/language", dict(language="ar")).location.endswith("/ar/")
    assert client.get("/").location.endswith("/ar/")
    assert client.get("/ar/password").status_code == 200
    second = native.test_client()
    assert sign_in(second, email, password).status_code == 302
    assert (
        post(
            client,
            "/en/password",
            dict(current_password=password, password="ChangedPassword!2026"),
        ).status_code
        == 302
    )
    assert second.get("/en/profile").status_code == 302
    assert sign_in(client, email, password).status_code == 401
    assert sign_in(client, email, "ChangedPassword!2026").status_code == 302
    assert post(client, "/en/logout", {}).status_code == 302
    assert client.get("/en/profile").status_code == 302


def test_throttling(native, customer):
    client, email, password = customer
    post(client, "/en/logout", {})
    for _ in range(5):
        assert sign_in(client, email, "incorrect password").status_code == 401
    assert sign_in(client, email, password).status_code == 401
    row = scalar(
        native, "SELECT failed_logins,locked_until FROM users WHERE email=%s", (email,)
    )
    assert row["failed_logins"] >= 5 and row["locked_until"] is not None


def test_cart_checkout_rollback_cancel(native, customer):
    client, email, _ = customer
    assert client.get("/en/addresses").status_code == 200
    assert (
        post(
            client,
            "/en/addresses",
            dict(action="add", zone_id=1, street="Test Street", building="1"),
        ).status_code
        == 302
    )
    uid = scalar(native, "SELECT user_id FROM users WHERE email=%s", (email,))[
        "user_id"
    ]
    address = scalar(
        native, "SELECT address_id FROM addresses WHERE customer_id=%s", (uid,)
    )["address_id"]
    assert (
        post(
            client,
            "/en/addresses",
            dict(
                action="edit",
                address_id=address,
                zone_id=1,
                street="Changed",
                building="2",
            ),
        ).status_code
        == 302
    )
    assert (
        post(client, "/en/addresses", dict(action="delete", address_id=3)).status_code
        == 404
    )
    assert (
        post(
            client, "/en/cart", dict(action="add", variant_id=93, quantity=1)
        ).status_code
        == 400
    )
    assert (
        post(
            client,
            "/en/cart",
            [
                ("action", "add"),
                ("variant_id", 93),
                ("quantity", 1),
                ("option_id", 111),
            ],
        ).status_code
        == 400
    )
    assert (
        post(
            client,
            "/en/cart",
            [
                ("action", "add"),
                ("variant_id", 93),
                ("quantity", 1),
                ("option_id", 912),
                ("option_id", 921),
                ("option_id", 932),
                ("notes", "<script>alert(1)</script>"),
            ],
        ).status_code
        == 302
    )
    assert (
        post(
            client,
            "/en/cart",
            [
                ("action", "add"),
                ("variant_id", 331),
                ("quantity", 1),
                ("option_id", 3341),
            ],
        ).status_code
        == 302
    )
    body = client.get("/ar/cart").get_data(as_text=True)
    assert "&lt;script&gt;" in body and "<script>alert(1)" not in body
    assert 'lang="ar" dir="rtl"' in body
    line = scalar(
        native,
        "SELECT cart_item_id FROM cart_items JOIN carts USING(cart_id) WHERE customer_id=%s AND variant_id=93",
        (uid,),
    )["cart_item_id"]
    assert client.get(f"/en/product/9?line={line}").status_code == 200
    assert client.get("/en/product/9?line=999999").status_code == 404
    assert (
        post(
            client, "/en/cart", dict(action="update", line_id=line, quantity=0)
        ).status_code
        == 400
    )
    assert (
        post(
            client,
            "/en/cart",
            dict(action="update", line_id=line, quantity=1, notes="Updated"),
        ).status_code
        == 302
    )
    assert (
        post(client, "/en/cart", dict(action="remove", line_id=999999)).status_code
        == 404
    )
    assert client.get("/en/checkout").status_code == 200
    assert (
        post(client, "/en/checkout", dict(action="quote", address_id=3)).status_code
        == 400
    )
    response = post(
        client, "/en/checkout", dict(action="quote", address_id=address, promo="BREW15")
    )
    assert response.status_code == 200
    signed = re.search(
        r'name="quote" value="([^"]+)"', response.get_data(as_text=True)
    ).group(1)
    state = scalar(native, "SELECT quantity FROM stock WHERE inventory_item_id=1")
    assert (
        post(
            client,
            "/en/cart",
            dict(action="update", line_id=line, quantity=1, notes="Updated again"),
        ).status_code
        == 302
    )
    assert (
        post(
            client, "/en/checkout", dict(action="pay", quote=signed, payment="approve")
        ).status_code
        == 409
    )
    response = post(
        client, "/en/checkout", dict(action="quote", address_id=address, promo="BREW15")
    )
    assert response.status_code == 200
    signed = re.search(
        r'name="quote" value="([^"]+)"', response.get_data(as_text=True)
    ).group(1)
    assert (
        post(
            client,
            "/en/checkout",
            dict(action="pay", quote=signed + "bad", payment="approve"),
        ).status_code
        == 409
    )
    assert (
        post(
            client, "/en/checkout", dict(action="pay", quote=signed, payment="decline")
        ).status_code
        == 409
    )
    assert (
        scalar(native, "SELECT quantity FROM stock WHERE inventory_item_id=1") == state
    )
    success = post(
        client, "/en/checkout", dict(action="pay", quote=signed, payment="approve")
    )
    assert success.status_code == 302
    assert scalar(native, "SELECT quantity FROM stock WHERE inventory_item_id=1")[
        "quantity"
    ] == state["quantity"] - Decimal(277)
    assert (
        post(
            client, "/en/checkout", dict(action="pay", quote=signed, payment="approve")
        ).location
        == success.location
    )
    assert client.get(success.location).status_code == 200
    order_id = int(success.location.rsplit("/", 1)[-1])
    assert scalar(
        native, "SELECT amount,status FROM payments WHERE order_id=%s", (order_id,)
    ) == {"amount": Decimal("309.75"), "status": "Paid"}
    assert client.get("/ar/orders").status_code == 200
    assert client.get("/en/orders/1").status_code == 404
    assert post(client, success.location, {}).status_code == 302
    assert (
        scalar(native, "SELECT quantity FROM stock WHERE inventory_item_id=1") == state
    )
    assert (
        scalar(native, "SELECT status FROM payments WHERE order_id=%s", (order_id,))[
            "status"
        ]
        == "Refunded"
    )
    assert post(client, "/en/cart", dict(action="clear")).status_code == 302
    assert (
        post(
            client, "/en/addresses", dict(action="delete", address_id=address)
        ).status_code
        == 302
    )


def test_admin_catalog_and_management(native, admin):
    suffix = uuid4().hex[:8]
    assert admin.get("/ar/admin/").status_code == 200
    assert admin.get("/en/cart").status_code == 403
    for table in (
        "categories",
        "products",
        "product_variants",
        "option_groups",
        "product_options",
        "suppliers",
        "inventory_items",
        "promo_codes",
        "delivery_zones",
    ):
        assert admin.get("/ar/admin/manage/" + table).status_code == 200

    def save(table, **fields):
        assert post(admin, "/en/admin/manage/" + table, fields).status_code == 302

    save("categories", name_en="Test " + suffix, name_ar="اختبار " + suffix)
    category = scalar(
        native,
        "SELECT category_id FROM categories WHERE name_en=%s",
        ("Test " + suffix,),
    )["category_id"]
    save(
        "suppliers",
        name="Test " + suffix,
        email=f"{suffix}@example.test",
        phone="010",
        is_active="1",
    )
    supplier = scalar(
        native,
        "SELECT supplier_id FROM suppliers WHERE email=%s",
        (f"{suffix}@example.test",),
    )["supplier_id"]
    save(
        "inventory_items",
        supplier_id=supplier,
        name_en="Test " + suffix,
        name_ar="اختبار " + suffix,
        unit="piece",
        item_type="Equipment",
    )
    item = scalar(
        native,
        "SELECT inventory_item_id FROM inventory_items WHERE supplier_id=%s",
        (supplier,),
    )["inventory_item_id"]
    product_fields = dict(
        category_id=category,
        name_en="Test " + suffix,
        name_ar="اختبار " + suffix,
        description_en="Description",
        description_ar="وصف",
        product_type="Equipment",
    )
    save("products", **product_fields)
    product = scalar(
        native, "SELECT product_id FROM products WHERE name_en=%s", ("Test " + suffix,)
    )["product_id"]
    save(
        "product_variants",
        product_id=product,
        sku=suffix,
        label_en="Test",
        label_ar="اختبار",
        price="100",
        is_active="1",
    )
    variant = scalar(
        native, "SELECT variant_id FROM product_variants WHERE sku=%s", (suffix,)
    )["variant_id"]
    assert admin.get(f"/en/admin/recipes/{variant}").status_code == 200
    assert (
        post(
            admin,
            f"/en/admin/recipes/{variant}",
            dict(action="save", inventory_item_id=item, required_quantity=1),
        ).status_code
        == 302
    )
    save("products", id=product, **product_fields, is_active="1")
    save("option_groups", product_id=product, name_en="Test group", name_ar="مجموعة")
    group = scalar(
        native, "SELECT group_id FROM option_groups WHERE product_id=%s", (product,)
    )["group_id"]
    save(
        "product_options",
        group_id=group,
        name_en="Test option",
        name_ar="خيار",
        price_delta=5,
        is_active="1",
        is_default="1",
    )
    option = scalar(
        native, "SELECT option_id FROM product_options WHERE group_id=%s", (group,)
    )["option_id"]
    assert (
        post(
            admin,
            f"/en/admin/recipes/{variant}",
            dict(
                action="save",
                inventory_item_id=item,
                option_id=option,
                required_quantity=1,
            ),
        ).status_code
        == 302
    )
    assert (
        post(
            admin,
            f"/en/admin/recipes/{variant}",
            dict(action="delete", inventory_item_id=item, option_id=option),
        ).status_code
        == 302
    )
    save(
        "promo_codes",
        code=suffix,
        discount_type="Fixed",
        discount_value=5,
        minimum_amount=0,
        usage_limit=100,
        per_user_limit=1,
        valid_from="2026-01-01T00:00",
        valid_until="2027-01-01T00:00",
        is_active="1",
    )
    save(
        "delivery_zones",
        name_en="Test " + suffix,
        name_ar="اختبار " + suffix,
        fee=10,
        min_minutes=15,
        max_minutes=30,
        is_active="1",
    )
    assert admin.get(f"/en/admin/inventory/{item}/movements").status_code == 200
    assert admin.get("/en/admin/inventory").status_code == 200
    assert (
        post(
            admin,
            "/en/admin/inventory",
            dict(action="threshold", inventory_item_id=item, quantity=5),
        ).status_code
        == 302
    )
    assert (
        post(
            admin,
            "/en/admin/inventory",
            dict(action="reorder", inventory_item_id=item, quantity=6),
        ).status_code
        == 302
    )
    procurement = scalar(
        native,
        "SELECT supplier_order_id FROM supplier_orders WHERE pending_item=%s",
        (item,),
    )["supplier_order_id"]
    assert admin.get("/ar/admin/procurement").status_code == 200
    for _ in range(2):
        assert (
            post(
                admin, "/en/admin/procurement", dict(action="receive", id=procurement)
            ).status_code
            == 302
        )
    assert (
        scalar(
            native, "SELECT quantity FROM stock WHERE inventory_item_id=%s", (item,)
        )["quantity"]
        == 6
    )
    assert (
        post(
            admin,
            "/en/admin/inventory",
            dict(action="adjust", inventory_item_id=item, quantity="-1", reason="Test"),
        ).status_code
        == 302
    )
    assert (
        post(
            admin,
            "/en/admin/inventory",
            dict(action="reorder", inventory_item_id=item, quantity=2),
        ).status_code
        == 302
    )
    second = scalar(
        native,
        "SELECT supplier_order_id FROM supplier_orders WHERE pending_item=%s",
        (item,),
    )["supplier_order_id"]
    assert (
        post(
            admin, "/en/admin/procurement", dict(action="cancel", id=second)
        ).status_code
        == 302
    )
    image = BytesIO()
    Image.new("RGB", (4, 4)).save(image, format="PNG")
    image.seek(0)
    response = admin.post(
        "/en/admin/manage/products",
        data=dict(
            csrf_token=csrf(admin),
            id=product,
            **product_fields,
            is_active="1",
            image=(image, "test.png"),
        ),
        content_type="multipart/form-data",
    )
    assert response.status_code == 302
    path = scalar(
        native, "SELECT image_path FROM products WHERE product_id=%s", (product,)
    )["image_path"]
    assert admin.get("/en/admin/" + path).status_code == 200
    assert admin.get("/en/admin/uploads/missing.webp").status_code == 404
    response = admin.post(
        "/en/admin/manage/products",
        data=dict(
            csrf_token=csrf(admin),
            id=product,
            **product_fields,
            is_active="1",
            image=(BytesIO(b"not an image"), "bad.png"),
        ),
        content_type="multipart/form-data",
    )
    assert response.status_code == 400


def test_admin_reports_and_orders(native, admin, customer):
    assert admin.get("/en/admin/orders").status_code == 200
    for kind in ("daily", "monthly", "customers", "products", "pending", "promos"):
        assert (
            admin.get(
                f"/ar/admin/reports?kind={kind}&start=2026-07-01&end=2026-12-31"
            ).status_code
            == 200
        )
    assert admin.get("/en/admin/reports?kind=invalid").status_code == 400
    assert admin.get("/en/admin/reports?start=invalid").status_code == 400
    client, email, _ = customer
    assert (
        post(
            client,
            "/en/addresses",
            dict(action="add", zone_id=1, street="Order test", building="1"),
        ).status_code
        == 302
    )
    address = scalar(
        native,
        "SELECT address_id FROM addresses JOIN users ON customer_id=user_id WHERE email=%s",
        (email,),
    )["address_id"]
    assert (
        post(
            client, "/en/cart", dict(action="add", variant_id=571, quantity=1)
        ).status_code
        == 302
    )
    response = post(client, "/en/checkout", dict(action="quote", address_id=address))
    assert response.status_code == 200
    signed = re.search(
        r'name="quote" value="([^"]+)"', response.get_data(as_text=True)
    ).group(1)
    result = post(
        client, "/en/checkout", dict(action="pay", quote=signed, payment="approve")
    )
    assert result.status_code == 302
    path = f"/en/admin/orders/{result.location.rsplit('/', 1)[-1]}"
    assert admin.get(path).status_code == 200
    assert post(admin, path, {"status": "Delivered"}).status_code == 409
    for status in ("Preparing", "Ready", "Out for Delivery", "Delivered"):
        assert post(admin, path, {"status": status}).status_code == 302


def test_report_results_reconcile_to_native_rows(native, admin):
    with native.app_context():
        dates = db.one(
            "SELECT MIN(placed_at) first_order, MAX(placed_at) last_order FROM orders"
        )
    first = dates["first_order"].replace(tzinfo=UTC).astimezone(v.CAIRO).date()
    last = dates["last_order"].replace(tzinfo=UTC).astimezone(v.CAIRO).date()
    query = {"start": first.isoformat(), "end": last.isoformat()}
    bounds = v.date_range(query)
    paid = "p.status='Paid' AND o.status NOT IN ('Building','Cancelled') AND o.placed_at >= %s AND o.placed_at < %s"
    with native.app_context():
        expected = db.one(
            f"SELECT COUNT(*) n,COALESCE(SUM(p.amount),0) amount FROM orders o JOIN payments p USING(order_id) WHERE {paid}",
            bounds,
        )
        products = db.one(
            f"""SELECT SUM(i.quantity) n, SUM(i.quantity*(i.unit_price+COALESCE(x.extra,0))) amount
            FROM orders o JOIN payments p USING(order_id) JOIN order_items i USING(order_id)
            LEFT JOIN (SELECT order_item_id,SUM(price_delta) extra FROM order_item_options GROUP BY order_item_id) x USING(order_item_id)
            WHERE {paid}""",
            bounds,
        )
        promos = db.one(
            """SELECT COUNT(*) n,COALESCE(SUM(r.discount_amount),0) amount FROM promo_redemptions r
            JOIN orders o USING(order_id) WHERE o.status NOT IN ('Building','Cancelled')
            AND r.redeemed_at >= %s AND r.redeemed_at < %s""",
            bounds,
        )
        pending = db.one(
            "SELECT COUNT(*) n FROM supplier_orders WHERE status='Pending' AND created_at >= %s AND created_at < %s",
            bounds,
        )
    assert expected["n"] > 0
    captured = []

    def capture(sender, template, context, **extra):
        captured.append(context.get("rows"))

    def report(kind):
        captured.clear()
        with template_rendered.connected_to(capture, native):
            response = admin.get(
                "/ar/admin/reports", query_string={**query, "kind": kind}
            )
        assert (
            response.status_code == 200
            and 'lang="ar" dir="rtl"' in response.get_data(as_text=True)
        )
        assert len(captured) == 1
        return captured[0]

    for kind in ("daily", "monthly", "customers"):
        rows = report(kind)
        assert sum(row["order_count"] for row in rows) == expected["n"]
        amount = "total_spend" if kind == "customers" else "net_sales"
        assert sum(row[amount] for row in rows) == expected["amount"]
    rows = report("products")
    assert sum(row["units_sold"] for row in rows) == products["n"]
    assert sum(row["gross_revenue"] for row in rows) == products["amount"]
    rows = report("promos")
    assert sum(row["usage_count"] for row in rows) == promos["n"]
    assert sum(row["total_discount"] for row in rows) == promos["amount"]
    assert len(report("pending")) == pending["n"]


def test_administrator_route_guards(native, admin):
    anonymous = native.test_client()
    for path in (
        "/en/admin/",
        "/en/admin/manage/products",
        "/en/admin/inventory",
        "/en/admin/procurement",
        "/en/admin/reports",
        "/en/admin/orders",
        "/en/admin/orders/1",
        "/en/admin/recipes/11",
        "/en/admin/inventory/1/movements",
    ):
        assert anonymous.get(path).status_code == 302
        assert post(anonymous, path, {}).status_code in (302, 405)
    assert admin.get("/en/admin/manage/stock_movements").status_code == 404
    assert admin.get("/en/admin/manage/products?id=999999").status_code == 404
    assert admin.get("/en/admin/recipes/999999").status_code == 404
    assert admin.get("/en/admin/inventory/999999/movements").status_code == 404
    assert admin.get("/en/admin/orders/999999").status_code == 404
    assert (
        post(
            admin,
            "/en/admin/manage/products",
            dict(
                category_id=1,
                name_en="Draft",
                name_ar="مسودة",
                description_en="Draft",
                description_ar="مسودة",
                product_type="Drink",
                is_active="1",
            ),
        ).status_code
        == 400
    )
    assert (
        post(
            admin,
            "/en/admin/manage/promo_codes",
            dict(
                code=uuid4().hex,
                discount_type="Percentage",
                discount_value=101,
                minimum_amount=0,
                usage_limit=2,
                per_user_limit=1,
                valid_from="2026-01-01T00:00",
                valid_until="2027-01-01T00:00",
                is_active="1",
            ),
        ).status_code
        == 400
    )
    assert (
        post(
            admin,
            "/en/admin/inventory",
            dict(action="threshold", inventory_item_id=1, quantity=-1),
        ).status_code
        == 400
    )
    assert (
        post(
            admin, "/en/admin/procurement", dict(action="receive", id=999999)
        ).status_code
        == 409
    )
    assert (
        admin.post(
            "/en/admin/manage/categories", data={"name_en": "Invalid"}
        ).status_code
        == 400
    )


@pytest.mark.parametrize(
    "statement",
    [
        "UPDATE stock SET quantity=quantity WHERE 1=0",
        "UPDATE orders SET status='Ready' WHERE 1=0",
        "UPDATE payments SET amount=amount WHERE 1=0",
        "DELETE FROM order_items WHERE 1=0",
        "DELETE FROM order_item_options WHERE 1=0",
        "DELETE FROM promo_redemptions WHERE 1=0",
        "DELETE FROM stock_movements WHERE 1=0",
        "DELETE FROM audit_log WHERE 1=0",
        "UPDATE supplier_orders SET status='Received' WHERE 1=0",
        "UPDATE users SET role='Admin' WHERE 1=0",
        "UPDATE users SET is_active=0 WHERE 1=0",
        "SELECT order_id FROM finjan.orders LIMIT 1",
    ],
)
def test_runtime_write_denied(native, statement):
    with (
        native.app_context(),
        db.connect() as connection,
        connection.cursor() as cursor,
    ):
        with pytest.raises(pymysql.MySQLError) as error:
            cursor.execute(statement)
        assert error.value.args[0] in (1142, 1143)

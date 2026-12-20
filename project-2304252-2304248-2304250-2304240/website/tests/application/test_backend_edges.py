from contextlib import contextmanager
from io import BytesIO
from uuid import uuid4

import pytest
from conftest import post
from PIL import Image

from finjan import accounts, create_app, db, routes, services
from finjan import repository as repo
from finjan import validation as v


def row(app, sql, params=()):
    with app.app_context():
        return db.one(sql, params)


def test_configuration_session_and_email_guards(app):
    with pytest.raises(RuntimeError, match="Configure FINJAN_SECRET_KEY"):
        create_app({"SECRET_KEY": "", "MYSQL_PASSWORD": "test"})
    with pytest.raises(RuntimeError, match="Development must use finjan"):
        create_app(
            {
                "TESTING": False,
                "SECRET_KEY": "test",
                "MYSQL_PASSWORD": "test",
                "MYSQL_DATABASE": "finjan_test",
            }
        )
    assert accounts.load_user("malformed-session-id") is None
    assert accounts.load_user(None) is None
    with pytest.raises(db.Invalid):
        v.email({"email": "not-an-email"})
    with app.test_request_context("/en/profile"):
        assert app.login_manager.unauthorized().location.endswith("/en/login")


def test_native_information_localization_and_catalog_guards(native):
    client = native.test_client()
    for locale in ("en", "ar"):
        for page in ("brew", "story", "faq", "contact"):
            response = client.get(f"/{locale}/info/{page}")
            assert response.status_code == 200
            assert f'lang="{locale}"' in response.get_data(as_text=True)
        assert client.get(f"/{locale}/info/missing").status_code == 404
    assert client.get("/en/?min=100&max=10").status_code == 400
    assert client.get("/en/product/9?line=1").status_code == 403
    response = post(
        client, "/en/language", dict(language="ar", return_to="/en/product/9")
    )
    assert response.location == "/ar/product/9"
    with native.app_context():
        results = routes.suggestions((99999999, 9), 1)
    assert [item["product_id"] for item in results] == [9]


def test_suggestions_propagates_nonmissing_product_error(monkeypatch):
    def unavailable(_):
        raise db.Invalid("Product unavailable", 409)

    monkeypatch.setattr(repo, "product", unavailable)
    with pytest.raises(db.Invalid) as error:
        routes.suggestions((9,), 1)
    assert error.value.status == 409


def test_procedure_allowlist_and_multiple_result_sets(monkeypatch):
    with pytest.raises(ValueError, match="Unknown procedure"):
        db.call("unlisted_procedure")

    class Cursor:
        description = True
        remaining = [True, False]
        drained = []

        def execute(self, sql, args):
            assert sql.startswith("CALL checkout(")
            assert args == (1,)

        def fetchone(self):
            return {"order_id": 7}

        def nextset(self):
            return self.remaining.pop(0)

        def fetchall(self):
            self.drained.append("extra result")
            return [{"status": "complete"}]

    cursor = Cursor()

    class Connection:
        @contextmanager
        def cursor(self):
            yield cursor

    @contextmanager
    def connect():
        yield Connection()

    monkeypatch.setattr(db, "connect", connect)
    assert db.call("checkout", 1) == {"order_id": 7}
    assert cursor.drained == ["extra result"]


def image_file(format_name):
    stream = BytesIO()
    Image.new("RGB", (8, 8), "brown").save(stream, format=format_name)
    stream.seek(0)
    return stream, "fixture." + format_name.lower()


def test_native_image_validation_cleanup_and_rendering(
    native, admin, tmp_path, monkeypatch
):
    monkeypatch.setattr(native, "instance_path", str(tmp_path))
    name = uuid4().hex
    fields = dict(name_en=name, name_ar=name)
    path = "/en/admin/manage/categories"
    assert post(admin, path, dict(**fields, image=image_file("GIF"))).status_code == 400
    assert not list(tmp_path.glob("uploads/*"))
    assert (
        post(
            admin, path, dict(**fields, id=99999999, image=image_file("PNG"))
        ).status_code
        == 404
    )
    assert not list(tmp_path.glob("uploads/*"))
    assert post(admin, path, dict(**fields, image=image_file("PNG"))).status_code == 302
    category = row(
        native,
        "SELECT category_id,image_path FROM categories WHERE name_en=%s",
        (name,),
    )
    filename = category["image_path"].split("/")[-1]
    url = f"/en/admin/uploads/{filename}"
    assert url in admin.get(f"{path}?id={category['category_id']}").get_data(
        as_text=True
    )
    response = admin.get(url)
    assert response.status_code == 200
    with Image.open(BytesIO(response.data)) as image:
        assert image.format == "WEBP"


def test_native_admin_activation_and_parent_guards(native, admin):
    suffix = uuid4().hex
    fields = dict(
        category_id=1,
        name_en=suffix,
        name_ar=suffix,
        description_en="Draft",
        description_ar="Draft",
        product_type="Equipment",
    )
    products = "/en/admin/manage/products"
    variants = "/en/admin/manage/product_variants"
    options = "/en/admin/manage/product_options"
    assert post(admin, products, dict(**fields)).status_code == 302
    product = row(
        native, "SELECT product_id FROM products WHERE name_en=%s", (suffix,)
    )["product_id"]
    active = dict(**fields, id=product, is_active="1")
    response = post(admin, products, active)
    assert response.status_code == 400
    assert "Add an active variant and recipe" in response.get_data(as_text=True)
    variant_fields = dict(
        product_id=product,
        sku=suffix,
        label_en="Draft",
        label_ar="Draft",
        price=50,
        is_active="1",
    )
    assert post(admin, variants, variant_fields).status_code == 302
    variant = row(
        native, "SELECT variant_id FROM product_variants WHERE sku=%s", (suffix,)
    )["variant_id"]
    assert (
        post(
            admin, variants, dict(variant_fields, id=variant, product_id=1)
        ).status_code
        == 400
    )
    assert (
        row(
            native,
            "SELECT product_id FROM product_variants WHERE variant_id=%s",
            (variant,),
        )["product_id"]
        == product
    )
    assert (
        post(
            admin,
            f"/en/admin/recipes/{variant}",
            dict(action="save", inventory_item_id=1, required_quantity=1),
        ).status_code
        == 302
    )
    assert (
        post(
            admin,
            "/en/admin/manage/option_groups",
            dict(
                product_id=product,
                name_en="Required",
                name_ar="Required",
                is_required="1",
            ),
        ).status_code
        == 302
    )
    response = post(admin, products, active)
    assert response.status_code == 400
    assert "Invalid option" in response.get_data(as_text=True)
    assert (
        post(
            admin,
            options,
            dict(
                group_id=99999999,
                name_en="Missing",
                name_ar="Missing",
                price_delta=0,
                is_active="1",
            ),
        ).status_code
        == 400
    )
    with native.app_context():
        item = repo.product(product, admin=True)
        services.availability(item)
        assert not item["is_active"] and not item["variants"][0]["available"]


def test_native_promo_edit_and_inventory_threshold(native, admin):
    promo = row(native, "SELECT promo_id FROM promo_codes WHERE code='BREW15'")[
        "promo_id"
    ]
    response = admin.get(f"/en/admin/manage/promo_codes?id={promo}")
    assert response.status_code == 200
    assert 'type="datetime-local"' in response.get_data(as_text=True)
    path = "/en/admin/inventory"
    assert (
        post(
            admin,
            path,
            dict(action="threshold", inventory_item_id=99999999, quantity=0),
        ).status_code
        == 404
    )
    current = row(
        native, "SELECT reorder_threshold FROM stock WHERE inventory_item_id=1"
    )["reorder_threshold"]
    assert (
        post(
            admin,
            path,
            dict(action="threshold", inventory_item_id=1, quantity=str(current)),
        ).status_code
        == 302
    )


def test_native_cart_conflicts_stock_promo_and_address(native, customer):
    client, email, _ = customer
    user = row(native, "SELECT user_id FROM users WHERE email=%s", (email,))["user_id"]
    assert (
        post(
            client,
            "/en/addresses",
            dict(action="add", zone_id=99999999, street="Test", building="1"),
        ).status_code
        == 400
    )
    assert (
        post(
            client,
            "/en/addresses",
            dict(action="add", zone_id=1, street="Test", building="1"),
        ).status_code
        == 302
    )
    address = row(
        native, "SELECT address_id FROM addresses WHERE customer_id=%s", (user,)
    )["address_id"]
    response = post(
        client, "/en/checkout", dict(action="quote", address_id=address, promo="BREW15")
    )
    assert response.status_code == 400
    assert "Promotion minimum not met" in response.get_data(as_text=True)
    cart = "/en/cart"
    fields = [("action", "add"), ("variant_id", 93), ("quantity", 1)]
    assert post(client, cart, fields + [("option_id", 911)] * 26).status_code == 400
    assert (
        post(
            client,
            cart,
            fields
            + [
                ("option_id", 911),
                ("option_id", 912),
                ("option_id", 921),
                ("option_id", 932),
            ],
        ).status_code
        == 400
    )
    assert (
        post(
            client,
            cart,
            fields + [("option_91", 912), ("option_92", 921), ("option_93", 932)],
        ).status_code
        == 302
    )
    assert (
        post(client, cart, dict(action="add", variant_id=641, quantity=1)).status_code
        == 302
    )
    with native.app_context():
        assert "Insufficient stock" in services.quote(user)["issues"]
        with db.transaction() as cursor:
            cursor.execute(
                "UPDATE product_variants SET is_active=FALSE WHERE variant_id=641"
            )
        try:
            assert "Product unavailable" in services.quote(user)["issues"]
            response = post(
                client, cart, dict(action="add", variant_id=641, quantity=1)
            )
            assert response.status_code == 409
        finally:
            with db.transaction() as cursor:
                cursor.execute(
                    "UPDATE product_variants SET is_active=TRUE WHERE variant_id=641"
                )

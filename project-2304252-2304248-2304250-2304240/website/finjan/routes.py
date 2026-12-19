from uuid import uuid4

from flask import (
    Blueprint,
    abort,
    current_app,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from flask_babel import gettext
from flask_login import current_user, login_user, logout_user
from itsdangerous import BadSignature, URLSafeTimedSerializer

from . import accounts, db, services
from . import repository as repo
from . import validation as v

bp = Blueprint("store", __name__)
SQL_ERRORS = {
    "STALE_CART": "Cart changed; review again",
    "PRICE_CHANGED": "Price changed; review again",
    "PAYMENT_DECLINED": "Payment declined",
    "INSUFFICIENT_STOCK": "Insufficient stock",
    "PRODUCT_UNAVAILABLE": "Product unavailable",
    "EMPTY_CART": "Empty cart",
    "INVALID_OPTION": "Invalid option",
    "REQUIRED_OPTION": "Invalid option",
    "DUPLICATE_OPTION_GROUP": "Invalid option",
    "PROMO_INVALID": "Invalid promotion",
    "PROMO_LIMIT": "Promotion limit reached",
    "PROMO_MINIMUM": "Promotion minimum not met",
    "DELIVERY_UNAVAILABLE": "Delivery unavailable",
    "ORDER_NOT_CANCELLABLE": "Order cannot be cancelled",
    "NOT_LOW_STOCK": "Stock is above threshold",
    "PENDING_REORDER_EXISTS": "Reorder already pending",
    "INVALID_ORDER_TRANSITION": "Invalid status transition",
    "INVALID_SUPPLIER_ORDER": "Invalid supplier order",
}


@bp.get("/")
def catalog():
    rows, page, more = repo.catalog(request.args)
    for row in rows:
        detail = repo.product(row["product_id"])
        services.availability(detail)
        row["available"] = any(variant["available"] for variant in detail["variants"])
    home = not request.args
    featured = []
    if home:
        featured = suggestions((9, 2, 33, 50, 17, 25, 41, 12), 8)
    return render_template(
        "catalog.html",
        products=rows,
        page=page,
        more=more,
        featured=featured,
        home=home,
        categories=db.select("SELECT * FROM categories ORDER BY category_id"),
    )


def suggestions(ids, limit):
    rows = []
    for identifier in ids:
        try:
            item = repo.product(identifier)
        except db.Invalid as error:
            if error.status == 404:
                continue
            raise
        services.availability(item)
        prices = [
            variant["price"] for variant in item["variants"] if variant["available"]
        ]
        if prices:
            item.update(price=min(prices), available=True)
            rows.append(item)
        if len(rows) == limit:
            break
    return rows


@bp.get("/info/<page>")
def info(page):
    if page not in ("brew", "story", "faq", "contact"):
        abort(404)
    zones = (
        db.select("SELECT * FROM delivery_zones WHERE is_active ORDER BY zone_id")
        if page == "faq"
        else []
    )
    return render_template("info.html", info_page=page, zones=zones)


@bp.get("/product/<int:product_id>")
def product(product_id):
    item = repo.product(product_id)
    services.availability(item)
    line = None
    if request.args.get("line"):
        if not current_user.is_authenticated or current_user.role != "Customer":
            abort(403)
        line_id = v.integer(request.args, "line")
        line = next(
            (
                row
                for row in repo.cart(current_user.id)["lines"]
                if row["cart_item_id"] == line_id and row["product_id"] == product_id
            ),
            None,
        )
        if not line:
            abort(404)
    choices = (33, 25, 17, 12) if item["product_type"] != "Drink" else (33, 9, 2, 41)
    related = suggestions(
        (identifier for identifier in choices if identifier != product_id), 3
    )
    return render_template("product.html", product=item, line=line, related=related)


@bp.post("/language")
def language():
    locale = v.choice(request.form, "language", ("en", "ar"))
    session["locale"] = locale
    if current_user.is_authenticated:
        with db.transaction(current_user.id) as cursor:
            cursor.execute(
                "UPDATE users SET preferred_locale=%s WHERE user_id=%s",
                (locale, current_user.id),
            )
    previous = request.form.get("return_to", "")
    if (
        previous.startswith(("/en/", "/ar/"))
        and "\\" not in previous
        and all(ord(char) >= 32 for char in previous)
    ):
        return redirect(f"/{locale}{previous[3:]}")
    return redirect(
        url_for(
            "admin.catalog"
            if current_user.is_authenticated and current_user.role == "Admin"
            else "store.catalog",
            locale=locale,
        )
    )


@bp.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        accounts.register(request.form, g.locale)
        flash(gettext("Account created. You can now log in."))
        return redirect(url_for("store.login"))
    return render_template("account.html", mode="signup")


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = accounts.authenticate(
            v.email(request.form), request.form.get("password", "")
        )
        if not user:
            raise db.Invalid("Invalid credentials or account locked", 401)
        session.clear()
        login_user(user)
        session.permanent = True
        return redirect(
            url_for(
                "admin.catalog" if user.role == "Admin" else "store.catalog",
                locale=user.locale,
            )
        )
    return render_template("account.html", mode="login")


@bp.post("/logout")
def logout():
    logout_user()
    session.clear()
    return redirect(url_for("store.catalog"))


@bp.route("/profile", methods=["GET", "POST"])
@accounts.customer
def profile():
    if request.method == "POST":
        data = request.form
        with db.transaction(current_user.id) as cursor:
            cursor.execute(
                "UPDATE users SET email=%s WHERE user_id=%s",
                (v.email(data), current_user.id),
            )
            cursor.execute(
                "UPDATE customer_profiles SET first_name=%s,last_name=%s,phone=%s WHERE user_id=%s",
                (
                    v.text(data, "first_name", 80),
                    v.text(data, "last_name", 80),
                    v.text(data, "phone", 30),
                    current_user.id,
                ),
            )
        flash(gettext("Changes saved"))
        return redirect(url_for("store.profile"))
    row = db.one(
        "SELECT u.email,p.* FROM users u JOIN customer_profiles p USING(user_id) WHERE u.user_id=%s",
        (current_user.id,),
    )
    return render_template("account.html", mode="profile", profile=row)


@bp.route("/password", methods=["GET", "POST"])
@accounts.customer
def password():
    if request.method == "POST":
        with db.transaction(current_user.id) as cursor:
            cursor.execute(
                "SELECT password_hash FROM users WHERE user_id=%s FOR UPDATE",
                (current_user.id,),
            )
            current_password = request.form.get("current_password", "")
            if len(current_password) > 128 or not accounts.verify(
                cursor.fetchone()["password_hash"], current_password
            ):
                raise db.Invalid("Invalid credentials or account locked", 401)
            cursor.execute(
                "UPDATE users SET password_hash=%s WHERE user_id=%s",
                (accounts.hasher.hash(v.password(request.form)), current_user.id),
            )
        logout_user()
        session.clear()
        flash(gettext("Password changed. Please log in again."))
        return redirect(url_for("store.login"))
    return render_template("account.html", mode="password")


@bp.route("/addresses", methods=["GET", "POST"])
@accounts.customer
def addresses():
    if request.method == "POST":
        data = request.form
        with db.transaction(current_user.id) as cursor:
            action = v.choice(data, "action", ("add", "edit", "delete"))
            if action != "add":
                identifier = v.integer(data, "address_id")
                cursor.execute(
                    "SELECT address_id FROM addresses WHERE address_id=%s AND customer_id=%s FOR UPDATE",
                    (identifier, current_user.id),
                )
                if not cursor.fetchone():
                    abort(404)
                if action == "delete":
                    cursor.execute(
                        "DELETE FROM addresses WHERE address_id=%s", (identifier,)
                    )
                    flash(gettext("Address removed"))
                    return redirect(url_for("store.addresses"))
            zone = v.integer(data, "zone_id")
            cursor.execute(
                "SELECT zone_id FROM delivery_zones WHERE zone_id=%s AND is_active",
                (zone,),
            )
            if not cursor.fetchone():
                raise db.Invalid("Delivery unavailable")
            fields = (
                zone,
                v.text(data, "street", 200),
                v.text(data, "building", 50),
                v.text(data, "apartment", 50, False),
                v.text(data, "instructions", 500, False),
            )
            if action == "add":
                cursor.execute(
                    "INSERT INTO addresses(customer_id,zone_id,street,building,apartment,instructions) VALUES(%s,%s,%s,%s,%s,%s)",
                    (current_user.id, *fields),
                )
            else:
                cursor.execute(
                    "UPDATE addresses SET zone_id=%s,street=%s,building=%s,apartment=%s,instructions=%s WHERE address_id=%s",
                    (*fields, identifier),
                )
        flash(gettext("Changes saved"))
        return redirect(url_for("store.addresses"))
    return render_template(
        "addresses.html",
        addresses=repo.addresses(current_user.id),
        zones=db.select("SELECT * FROM delivery_zones WHERE is_active"),
    )


@bp.route("/cart", methods=["GET", "POST"])
@accounts.customer
def cart():
    if request.method == "POST":
        data = request.form.copy()
        for key in request.form:
            if key.startswith("option_") and key[7:].isdigit():
                for value in request.form.getlist(key):
                    data.add("option_id", value)
        services.change_cart(current_user.id, data.get("action"), data)
        flash(gettext("Cart updated"))
        return redirect(url_for("store.cart"))
    return render_template("cart.html", quote=services.quote(current_user.id))


@bp.route("/checkout", methods=["GET", "POST"])
@accounts.customer
def checkout():
    serializer = URLSafeTimedSerializer(current_app.secret_key, salt="checkout")
    addresses = repo.addresses(current_user.id)
    if request.method == "POST" and request.form.get("action") == "pay":
        try:
            payload = serializer.loads(request.form.get("quote", ""), max_age=900)
        except BadSignature:
            raise db.Invalid("Cart changed; review again", 409) from None
        if payload["customer"] != current_user.id:
            abort(403)
        approved = (
            v.choice(request.form, "payment", ("approve", "decline")) == "approve"
        )
        result = db.call(
            "checkout",
            current_user.id,
            payload["version"],
            payload["address"],
            payload["promo"],
            payload["token"],
            payload["total"],
            approved,
        )
        flash(gettext("Order placed successfully"))
        return redirect(url_for("store.order", order_id=result["order_id"]))
    if request.method == "POST":
        v.choice(request.form, "action", ("quote",))
        address = v.integer(request.form, "address_id")
        promo = v.text(request.form, "promo", 40, False)
        quote = services.quote(current_user.id, address, promo)
        signed = serializer.dumps(
            dict(
                customer=current_user.id,
                version=quote["cart"]["version"],
                address=address,
                promo=promo,
                token=str(uuid4()),
                total=str(quote["total"]),
            )
        )
        return render_template(
            "checkout.html", addresses=addresses, quote=quote, signed=signed
        )
    return render_template("checkout.html", addresses=addresses)


@bp.get("/orders")
@accounts.customer
def orders():
    return render_template("orders.html", orders=repo.orders(current_user.id))


@bp.route("/orders/<int:order_id>", methods=["GET", "POST"])
@accounts.customer
def order(order_id):
    row = repo.order(order_id, current_user.id)
    if request.method == "POST":
        db.call("cancel_order", current_user.id, order_id)
        flash(gettext("Order cancelled"))
        return redirect(url_for("store.order", order_id=order_id))
    return render_template("order.html", order=row)

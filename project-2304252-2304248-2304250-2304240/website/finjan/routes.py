from uuid import uuid4
from flask import Blueprint, abort, g, redirect, render_template, request, session, url_for
from flask_login import current_user, login_user, logout_user
from itsdangerous import URLSafeTimedSerializer, BadSignature
from flask import current_app

from . import accounts, db, repository as repo, services, validation as v

bp = Blueprint("store", __name__)
SQL_ERRORS = {
    "STALE_CART": "Cart changed; review again", "PRICE_CHANGED": "Price changed; review again",
    "PAYMENT_DECLINED": "Payment declined", "INSUFFICIENT_STOCK": "Insufficient stock",
    "PRODUCT_UNAVAILABLE": "Product unavailable", "EMPTY_CART": "Empty cart",
    "INVALID_OPTION": "Invalid option", "REQUIRED_OPTION": "Invalid option",
    "DUPLICATE_OPTION_GROUP": "Invalid option", "PROMO_INVALID": "Invalid promotion",
    "PROMO_LIMIT": "Promotion limit reached", "PROMO_MINIMUM": "Promotion minimum not met",
    "DELIVERY_UNAVAILABLE": "Delivery unavailable", "ORDER_NOT_CANCELLABLE": "Order cannot be cancelled",
    "NOT_LOW_STOCK": "Stock is above threshold", "PENDING_REORDER_EXISTS": "Reorder already pending",
    "INVALID_ORDER_TRANSITION": "Invalid status transition", "INVALID_SUPPLIER_ORDER": "Invalid supplier order",
}


@bp.get("/")
def catalog():
    rows, page, more = repo.catalog(request.args)
    for row in rows:
        detail = repo.product(row["product_id"])
        services.availability(detail)
        row["available"] = any(variant["available"] for variant in detail["variants"])
    return render_template("catalog.html", products=rows, page=page, more=more,
                           categories=db.select("SELECT * FROM categories ORDER BY category_id"))


@bp.get("/product/<int:product_id>")
def product(product_id):
    item = repo.product(product_id)
    services.availability(item)
    line = None
    if request.args.get("line"):
        if not current_user.is_authenticated or current_user.role != "Customer":
            abort(403)
        line_id = v.integer(request.args, "line")
        line = next((row for row in repo.cart(current_user.id)["lines"]
                     if row["cart_item_id"] == line_id and row["product_id"] == product_id), None)
        if not line:
            abort(404)
    return render_template("product.html", product=item, line=line)


@bp.post("/language")
def language():
    locale = v.choice(request.form,"language",("en","ar"))
    session["locale"] = locale
    if current_user.is_authenticated:
        with db.transaction(current_user.id) as cursor:
            cursor.execute("UPDATE users SET preferred_locale=%s WHERE user_id=%s", (locale,current_user.id))
    return redirect(url_for("admin.catalog" if current_user.is_authenticated and current_user.role=="Admin" else "store.catalog",locale=locale))


@bp.route("/signup", methods=["GET","POST"])
def signup():
    if request.method == "POST":
        accounts.register(request.form,g.locale)
        return redirect(url_for("store.login"))
    return render_template("account.html", mode="signup")


@bp.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        user = accounts.authenticate(v.email(request.form), request.form.get("password",""))
        if not user:
            raise db.Invalid("Invalid credentials or account locked",401)
        session.clear()
        login_user(user)
        session.permanent = True
        return redirect(url_for("admin.catalog" if user.role=="Admin" else "store.catalog",locale=user.locale))
    return render_template("account.html", mode="login")


@bp.post("/logout")
def logout():
    logout_user()
    session.clear()
    return redirect(url_for("store.catalog"))


@bp.route("/profile", methods=["GET","POST"])
@accounts.customer
def profile():
    if request.method == "POST":
        data = request.form
        with db.transaction(current_user.id) as cursor:
            cursor.execute("UPDATE users SET email=%s WHERE user_id=%s",(v.email(data),current_user.id))
            cursor.execute("UPDATE customer_profiles SET first_name=%s,last_name=%s,phone=%s WHERE user_id=%s",
                           (v.text(data,"first_name",80),v.text(data,"last_name",80),v.text(data,"phone",30),current_user.id))
        return redirect(url_for("store.profile"))
    row = db.one("SELECT u.email,p.* FROM users u JOIN customer_profiles p USING(user_id) WHERE u.user_id=%s",(current_user.id,))
    return render_template("account.html",mode="profile",profile=row)


@bp.route("/password", methods=["GET","POST"])
@accounts.customer
def password():
    if request.method == "POST":
        with db.transaction(current_user.id) as cursor:
            cursor.execute("SELECT password_hash FROM users WHERE user_id=%s FOR UPDATE",(current_user.id,))
            if not accounts.verify(cursor.fetchone()["password_hash"],request.form.get("current_password","")[:128]):
                raise db.Invalid("Invalid credentials or account locked",401)
            cursor.execute("UPDATE users SET password_hash=%s WHERE user_id=%s",
                           (accounts.hasher.hash(v.password(request.form)),current_user.id))
        logout_user()
        session.clear()
        return redirect(url_for("store.login"))
    return render_template("account.html", mode="password")


@bp.route("/addresses", methods=["GET","POST"])
@accounts.customer
def addresses():
    if request.method == "POST":
        data = request.form
        with db.transaction(current_user.id) as cursor:
            action = v.choice(data,"action",("add","edit","delete"))
            if action != "add":
                identifier = v.integer(data,"address_id")
                cursor.execute("SELECT address_id FROM addresses WHERE address_id=%s AND customer_id=%s FOR UPDATE",
                               (identifier,current_user.id))
                if not cursor.fetchone():
                    abort(404)
                if action=="delete":
                    cursor.execute("DELETE FROM addresses WHERE address_id=%s",(identifier,))
                    return redirect(url_for("store.addresses"))
            zone = v.integer(data,"zone_id")
            cursor.execute("SELECT zone_id FROM delivery_zones WHERE zone_id=%s AND is_active",(zone,))
            if not cursor.fetchone():
                raise db.Invalid("Delivery unavailable")
            fields = (zone,v.text(data,"street",200),v.text(data,"building",50),
                      v.text(data,"apartment",50,False),v.text(data,"instructions",500,False))
            if action=="add":
                cursor.execute("INSERT INTO addresses(customer_id,zone_id,street,building,apartment,instructions) VALUES(%s,%s,%s,%s,%s,%s)",
                               (current_user.id,*fields))
            else:
                cursor.execute("UPDATE addresses SET zone_id=%s,street=%s,building=%s,apartment=%s,instructions=%s WHERE address_id=%s",
                               (*fields,identifier))
        return redirect(url_for("store.addresses"))
    return render_template("addresses.html",addresses=repo.addresses(current_user.id),
                           zones=db.select("SELECT * FROM delivery_zones WHERE is_active"))


@bp.route("/cart", methods=["GET","POST"])
@accounts.customer
def cart():
    if request.method=="POST":
        services.change_cart(current_user.id,request.form.get("action"),request.form)
        return redirect(url_for("store.cart"))
    return render_template("cart.html",quote=services.quote(current_user.id))


@bp.route("/checkout", methods=["GET","POST"])
@accounts.customer
def checkout():
    serializer = URLSafeTimedSerializer(current_app.secret_key,salt="checkout")
    addresses = repo.addresses(current_user.id)
    if request.method=="POST" and request.form.get("action")=="pay":
        try:
            payload = serializer.loads(request.form.get("quote",""),max_age=900)
        except BadSignature:
            raise db.Invalid("Cart changed; review again",409) from None
        if payload["customer"]!=current_user.id:
            abort(403)
        approved = v.choice(request.form,"payment",("approve","decline"))=="approve"
        result = db.call("checkout",current_user.id,payload["version"],payload["address"],
                         payload["promo"],payload["token"],payload["total"],approved)
        return redirect(url_for("store.order",order_id=result["order_id"]))
    if request.method=="POST":
        address = v.integer(request.form,"address_id")
        promo = v.text(request.form,"promo",40,False)
        quote = services.quote(current_user.id,address,promo)
        signed = serializer.dumps(dict(customer=current_user.id,version=quote["cart"]["version"],
                                      address=address,promo=promo,token=str(uuid4()),total=str(quote["total"])))
        return render_template("checkout.html",addresses=addresses,quote=quote,signed=signed)
    return render_template("checkout.html",addresses=addresses)


@bp.get("/orders")
@accounts.customer
def orders():
    return render_template("orders.html",orders=repo.orders(current_user.id))


@bp.route("/orders/<int:order_id>", methods=["GET","POST"])
@accounts.customer
def order(order_id):
    row = repo.order(order_id,current_user.id)
    if request.method=="POST":
        db.call("cancel_order",current_user.id,order_id)
        return redirect(url_for("store.order",order_id=order_id))
    return render_template("order.html",order=row)

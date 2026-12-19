from datetime import UTC
from pathlib import Path
from uuid import uuid4

from flask import (
    Blueprint,
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    send_from_directory,
    url_for,
)
from flask_babel import gettext
from flask_login import current_user
from PIL import Image, UnidentifiedImageError

from . import db, services
from . import repository as repo
from . import validation as v
from .accounts import administrator

bp = Blueprint("admin", __name__)

# Fixed server-owned table and column allowlist. Fields: name, label, type, constraint.
NAMES = [
    ("name_en", "English name", "text", 150),
    ("name_ar", "Arabic name", "text", 150),
]
ACTIVE = [("is_active", "Active", "bool", None)]
DEFINITIONS = {
    "categories": (
        "category_id",
        [
            ("name_en", "English name", "text", 100),
            ("name_ar", "Arabic name", "text", 100),
        ],
    ),
    "products": (
        "product_id",
        [
            ("category_id", "Category", "ref", "categories"),
            *NAMES,
            ("description_en", "English description", "text", 4000),
            ("description_ar", "Arabic description", "text", 4000),
            ("product_type", "Product type", "choice", ("Drink", "Beans", "Equipment")),
            *ACTIVE,
        ],
    ),
    "product_variants": (
        "variant_id",
        [
            ("product_id", "Product", "ref", "products"),
            ("sku", "SKU", "text", 60),
            ("label_en", "English label", "text", 100),
            ("label_ar", "Arabic label", "text", 100),
            ("price", "Price", "money", True),
            *ACTIVE,
        ],
    ),
    "option_groups": (
        "group_id",
        [
            ("product_id", "Product", "ref", "products"),
            ("name_en", "English name", "text", 100),
            ("name_ar", "Arabic name", "text", 100),
            ("is_required", "Required", "bool", None),
        ],
    ),
    "product_options": (
        "option_id",
        [
            ("group_id", "Option group", "ref", "option_groups"),
            ("name_en", "English name", "text", 100),
            ("name_ar", "Arabic name", "text", 100),
            ("price_delta", "Extra price", "money", False),
            ("is_default", "Default", "bool", None),
            *ACTIVE,
        ],
    ),
    "suppliers": (
        "supplier_id",
        [
            ("name", "Name", "text", 150),
            ("email", "Email", "email", None),
            ("phone", "Phone", "text", 30),
            *ACTIVE,
        ],
    ),
    "inventory_items": (
        "inventory_item_id",
        [
            ("supplier_id", "Supplier", "ref", "suppliers"),
            *NAMES,
            ("unit", "Unit", "choice", ("g", "ml", "piece")),
            (
                "item_type",
                "Item type",
                "choice",
                ("Ingredient", "Packaging", "Equipment"),
            ),
        ],
    ),
    "promo_codes": (
        "promo_id",
        [
            ("code", "Promotion code", "text", 40),
            ("discount_type", "Discount type", "choice", ("Fixed", "Percentage")),
            ("discount_value", "Discount", "money", True),
            ("minimum_amount", "Minimum subtotal", "money", False),
            ("usage_limit", "Usage limit", "count", None),
            ("per_user_limit", "Customer limit", "count", None),
            ("valid_from", "Valid from", "datetime", None),
            ("valid_until", "Valid until", "datetime", None),
            *ACTIVE,
        ],
    ),
    "delivery_zones": (
        "zone_id",
        [
            ("name_en", "English name", "text", 100),
            ("name_ar", "Arabic name", "text", 100),
            ("fee", "Delivery fee", "money", False),
            ("min_minutes", "Minimum minutes", "count", None),
            ("max_minutes", "Maximum minutes", "count", None),
            *ACTIVE,
        ],
    ),
}
TABLE_LABELS = {
    "categories": "Categories",
    "products": "Products",
    "product_variants": "Variants",
    "option_groups": "Option groups",
    "product_options": "Options",
    "suppliers": "Suppliers",
    "inventory_items": "Inventory items",
    "promo_codes": "Promotions",
    "delivery_zones": "Delivery zones",
}


def parse_fields(data, fields):
    parsed = {}
    for column, label, kind, constraint in fields:
        if kind == "text":
            value = v.text(data, column, constraint)
        elif kind == "email":
            value = v.email(data)
        elif kind == "bool":
            value = data.get(column) == "1"
        elif kind == "money":
            value = v.decimal(data, column, 0.01 if constraint else 0)
        elif kind == "choice":
            value = v.choice(data, column, constraint)
        elif kind in ("ref", "count"):
            value = v.integer(
                data, column, 1, 65535 if "minutes" in column else 2**31 - 1
            )
        elif kind == "datetime":
            value = v.cairo_datetime(data.get(column))
        parsed[column] = value
    return parsed


def image_upload():
    uploaded = request.files.get("image")
    if not uploaded or not uploaded.filename:
        return None
    try:
        with Image.open(uploaded.stream) as image:
            if (
                image.format not in ("JPEG", "PNG", "WEBP")
                or image.width * image.height > 12_000_000
            ):
                raise db.Invalid("Invalid image")
            image.thumbnail((1600, 1600))
            folder = Path(current_app.instance_path) / "uploads"
            folder.mkdir(parents=True, exist_ok=True)
            filename = str(uuid4()) + ".webp"
            image.convert("RGB").save(folder / filename, "WEBP", quality=85)
            return "uploads/" + filename
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
        raise db.Invalid("Invalid image") from None


def lock_parent(cursor, table, row):
    if table in ("products", "product_variants", "option_groups"):
        parent = row["product_id"]
    elif table == "product_options":
        cursor.execute(
            "SELECT product_id FROM option_groups WHERE group_id=%s", (row["group_id"],)
        )
        group = cursor.fetchone()
        if not group:
            raise db.Invalid()
        parent = group["product_id"]
    else:
        return
    cursor.execute(
        "SELECT product_id FROM products WHERE product_id=%s FOR UPDATE", (parent,)
    )


@bp.get("/uploads/<filename>")
def upload(filename):
    if not filename.endswith(".webp"):
        abort(404)
    return send_from_directory(Path(current_app.instance_path) / "uploads", filename)


@bp.get("/")
@administrator
def catalog():
    rows, page, more = repo.catalog(request.args, admin=True)
    for row in rows:
        detail = repo.product(row["product_id"], True)
        services.availability(detail)
        row["available"] = any(variant["available"] for variant in detail["variants"])
    metrics = db.one("""SELECT (SELECT COUNT(*) FROM products WHERE is_active) products,
        (SELECT COUNT(*) FROM stock WHERE quantity<=reorder_threshold) low_stock,
        (SELECT COUNT(*) FROM supplier_orders WHERE status='Pending') procurement,
        (SELECT COUNT(*) FROM orders WHERE status='Placed') placed""")
    return render_template(
        "catalog.html",
        products=rows,
        page=page,
        more=more,
        admin=True,
        metrics=metrics,
        categories=db.select("SELECT * FROM categories"),
    )


@bp.route("/manage/<table>", methods=["GET", "POST"])
@administrator
def manage(table):
    if table not in DEFINITIONS:
        abort(404)
    key, fields = DEFINITIONS[table]
    if request.method == "POST":
        values = parse_fields(request.form, fields)
        identifier = v.integer(request.form, "id") if request.form.get("id") else None
        image = image_upload() if table in ("products", "categories") else None
        try:
            with db.transaction(current_user.id) as cursor:
                if identifier:
                    cursor.execute(
                        f"SELECT * FROM {table} WHERE {key}=%s", (identifier,)
                    )
                    existing = cursor.fetchone()
                    if not existing:
                        abort(404)
                    for field in ("product_id", "group_id", "unit"):
                        if (
                            field in values
                            and field in existing
                            and values[field] != existing[field]
                            and table != "products"
                        ):
                            raise db.Invalid("Parent or unit cannot change")
                    lock_parent(cursor, table, existing)
                elif table != "products":
                    lock_parent(cursor, table, values)
                if table == "product_options" and values["is_default"]:
                    cursor.execute(
                        "UPDATE product_options SET is_default=FALSE WHERE group_id=%s AND option_id<>%s",
                        (values["group_id"], identifier or 0),
                    )
                if image:
                    values["image_path"] = image
                elif table == "products" and not identifier:
                    values["image_path"] = "images/placeholder.webp"
                if table == "products" and values["is_active"]:
                    if not identifier:
                        raise db.Invalid(
                            "Add an active variant and recipe before activation"
                        )
                    cursor.execute(
                        """SELECT COUNT(*) active_count,
                        SUM(NOT EXISTS(SELECT 1 FROM recipe_items r WHERE r.variant_id=v.variant_id)) incomplete
                        FROM product_variants v WHERE v.product_id=%s AND v.is_active""",
                        (identifier,),
                    )
                    variants = cursor.fetchone()
                    if not variants["active_count"] or variants["incomplete"]:
                        raise db.Invalid(
                            "Add an active variant and recipe before activation"
                        )
                    cursor.execute(
                        """SELECT group_id FROM option_groups g WHERE product_id=%s AND is_required
                        AND NOT EXISTS(SELECT 1 FROM product_options o WHERE o.group_id=g.group_id AND o.is_active)""",
                        (identifier,),
                    )
                    if cursor.fetchone():
                        raise db.Invalid("Invalid option")
                columns = list(values)
                if identifier:
                    cursor.execute(
                        f"UPDATE {table} SET "
                        + ",".join(f"{c}=%s" for c in columns)
                        + f" WHERE {key}=%s",
                        (*values.values(), identifier),
                    )
                else:
                    cursor.execute(
                        f"INSERT INTO {table} ({','.join(columns)}) VALUES ({','.join(['%s'] * len(columns))})",
                        tuple(values.values()),
                    )
        except BaseException:
            if image:
                (Path(current_app.instance_path) / image).unlink(missing_ok=True)
            raise
        flash(gettext("Changes saved"))
        return redirect(url_for("admin.manage", table=table))
    rows = db.select(f"SELECT * FROM {table} ORDER BY {key} DESC")
    edit = v.integer(request.args, "id") if request.args.get("id") else None
    selected = next((r for r in rows if r[key] == edit), {})
    if edit and not selected:
        abort(404)
    references = {}
    for column, _, kind, ref in fields:
        if kind == "ref":
            ref_key = DEFINITIONS[ref][0]
            references[column] = (
                ref_key,
                db.select(f"SELECT * FROM {ref} ORDER BY {ref_key}"),
            )
    for column, _, kind, _ in fields:
        if kind == "datetime" and selected:
            selected[column] = (
                selected[column]
                .replace(tzinfo=UTC)
                .astimezone(v.CAIRO)
                .strftime("%Y-%m-%dT%H:%M")
            )
    return render_template(
        "manage.html",
        table=table,
        title=TABLE_LABELS[table],
        key=key,
        fields=fields,
        rows=rows,
        selected=selected,
        references=references,
    )


@bp.route("/recipes/<int:variant_id>", methods=["GET", "POST"])
@administrator
def recipes(variant_id):
    variant = db.one(
        "SELECT * FROM product_variants WHERE variant_id=%s", (variant_id,)
    )
    if not variant:
        abort(404)
    if request.method == "POST":
        data = request.form
        item = v.integer(data, "inventory_item_id")
        option = v.integer(data, "option_id") if data.get("option_id") else None
        action = v.choice(data, "action", ("save", "delete"))
        table = "option_recipe_items" if option else "recipe_items"
        values = (variant_id, option, item) if option else (variant_id, item)
        columns = (
            "variant_id,option_id,inventory_item_id"
            if option
            else "variant_id,inventory_item_id"
        )
        with db.transaction(current_user.id) as cursor:
            lock_parent(cursor, "product_variants", variant)
            if action == "delete":
                cursor.execute(
                    f"DELETE FROM {table} WHERE "
                    + " AND ".join(c + "=%s" for c in columns.split(",")),
                    values,
                )
            else:
                quantity = v.decimal(data, "required_quantity", 0.001, 999999999, 3)
                cursor.execute(
                    f"INSERT INTO {table}({columns},required_quantity) VALUES({','.join(['%s'] * (len(values) + 1))}) "
                    "ON DUPLICATE KEY UPDATE required_quantity=%s",
                    (*values, quantity, quantity),
                )
        flash(gettext("Changes saved"))
        return redirect(url_for("admin.recipes", variant_id=variant_id))
    return render_template(
        "recipes.html",
        variant=variant,
        groups=repo.groups(variant["product_id"], True),
        inventory=db.select("SELECT * FROM inventory_items"),
        base=db.select(
            "SELECT * FROM recipe_items JOIN inventory_items USING(inventory_item_id) WHERE variant_id=%s",
            (variant_id,),
        ),
        extras=db.select(
            """SELECT r.*,i.name_en,i.name_ar,o.name_en option_en,o.name_ar option_ar
                               FROM option_recipe_items r JOIN inventory_items i USING(inventory_item_id)
                               JOIN product_options o USING(option_id) WHERE variant_id=%s""",
            (variant_id,),
        ),
    )


@bp.route("/inventory", methods=["GET", "POST"])
@administrator
def inventory():
    if request.method == "POST":
        data = request.form
        item = v.integer(data, "inventory_item_id")
        action = v.choice(data, "action", ("threshold", "adjust", "reorder"))
        if action == "threshold":
            with db.transaction(current_user.id) as cursor:
                cursor.execute(
                    "UPDATE stock SET reorder_threshold=%s WHERE inventory_item_id=%s",
                    (v.decimal(data, "quantity", 0, 999999999, 3), item),
                )
                if not cursor.rowcount:
                    cursor.execute(
                        "SELECT inventory_item_id FROM stock WHERE inventory_item_id=%s",
                        (item,),
                    )
                    if not cursor.fetchone():
                        abort(404)
        elif action == "adjust":
            db.call(
                "adjust_stock",
                current_user.id,
                item,
                v.decimal(data, "quantity", -999999999, 999999999, 3),
                v.text(data, "reason", 255),
            )
        else:
            db.call(
                "create_reorder",
                current_user.id,
                item,
                v.decimal(data, "quantity", 0.001, 999999999, 3),
            )
        flash(gettext("Changes saved"))
        return redirect(url_for("admin.inventory"))
    return render_template(
        "inventory.html",
        items=db.select("""SELECT i.*,s.quantity,s.reorder_threshold,
        sp.name supplier_name,so.supplier_order_id pending_order_id FROM inventory_items i JOIN stock s USING(inventory_item_id)
        JOIN suppliers sp USING(supplier_id) LEFT JOIN supplier_orders so ON so.pending_item=i.inventory_item_id"""),
    )


@bp.get("/inventory/<int:item>/movements")
@administrator
def movements(item):
    if not db.one(
        "SELECT inventory_item_id FROM inventory_items WHERE inventory_item_id=%s",
        (item,),
    ):
        abort(404)
    rows = db.select(
        "SELECT * FROM v_inventory_history WHERE inventory_item_id=%s ORDER BY created_at DESC",
        (item,),
    )
    return render_template(
        "report_table.html",
        title="Stock movements",
        rows=rows,
        columns=["movement_type", "quantity_change", "reason", "created_at"],
    )


@bp.route("/procurement", methods=["GET", "POST"])
@administrator
def procurement():
    if request.method == "POST":
        action = v.choice(request.form, "action", ("receive", "cancel"))
        db.call(
            "receive_supplier_order"
            if action == "receive"
            else "cancel_supplier_order",
            current_user.id,
            v.integer(request.form, "id"),
        )
        flash(gettext("Changes saved"))
        return redirect(url_for("admin.procurement"))
    rows = db.select("""SELECT so.*,i.name_en,i.name_ar,i.unit,s.name supplier_name FROM supplier_orders so
        JOIN inventory_items i USING(inventory_item_id) JOIN suppliers s ON s.supplier_id=so.supplier_id ORDER BY so.created_at DESC""")
    return render_template("procurement.html", orders=rows)


@bp.get("/orders")
@administrator
def orders():
    return render_template("orders.html", orders=repo.orders(), admin=True)


@bp.route("/orders/<int:order_id>", methods=["GET", "POST"])
@administrator
def order(order_id):
    row = repo.order(order_id)
    if request.method == "POST":
        status = v.choice(
            request.form,
            "status",
            ("Preparing", "Ready", "Out for Delivery", "Delivered"),
        )
        db.call("update_order_status", current_user.id, order_id, status)
        flash(gettext("Changes saved"))
        return redirect(url_for("admin.order", order_id=order_id))
    return render_template("order.html", order=row, admin=True)


@bp.get("/reports")
@administrator
def reports():
    start, end = v.date_range(request.args)
    kind = request.args.get("kind", "daily")
    params = (start, end)
    if kind in ("daily", "monthly"):
        rows = db.select(
            "SELECT * FROM v_successful_sales WHERE placed_at >= %s AND placed_at < %s ORDER BY placed_at",
            params,
        )
        totals = {}
        for row in rows:
            day = row["placed_at"].replace(tzinfo=UTC).astimezone(v.CAIRO)
            key = day.strftime("%Y-%m-%d" if kind == "daily" else "%Y-%m")
            target = totals.setdefault(
                key,
                dict(
                    period=key,
                    order_count=0,
                    gross_sales=0,
                    discounts=0,
                    delivery_revenue=0,
                    net_sales=0,
                ),
            )
            target["order_count"] += 1
            for field, source in (
                ("gross_sales", "subtotal"),
                ("discounts", "discount"),
                ("delivery_revenue", "delivery_fee"),
                ("net_sales", "total"),
            ):
                target[field] += row[source]
        rows = list(totals.values())
        columns = [
            "period",
            "order_count",
            "gross_sales",
            "discounts",
            "delivery_revenue",
            "net_sales",
        ]
    elif kind == "customers":
        rows = db.select(
            """SELECT CONCAT(first_name,' ',last_name) name,COUNT(*) order_count,SUM(total) total_spend
            FROM v_successful_sales JOIN customer_profiles ON user_id=customer_id
            WHERE placed_at >= %s AND placed_at < %s GROUP BY customer_id,name ORDER BY total_spend DESC""",
            params,
        )
        columns = ["name", "order_count", "total_spend"]
    elif kind == "products":
        category = (
            v.integer(request.args, "category")
            if request.args.get("category")
            else None
        )
        rows = db.select(
            """SELECT p.name_en,p.name_ar,SUM(b.quantity) units_sold,SUM(b.line_total) gross_revenue
            FROM v_best_seller_lines b JOIN products p USING(product_id) WHERE placed_at >= %s AND placed_at < %s
            AND (%s IS NULL OR b.category_id=%s) GROUP BY p.product_id ORDER BY units_sold DESC""",
            (*params, category, category),
        )
        columns = ["localized_name", "units_sold", "gross_revenue"]
    elif kind == "pending":
        supplier = (
            v.integer(request.args, "supplier")
            if request.args.get("supplier")
            else None
        )
        rows = db.select(
            """SELECT * FROM v_pending_supplier_orders WHERE created_at >= %s AND created_at < %s
            AND (%s IS NULL OR supplier_id=%s) ORDER BY created_at""",
            (*params, supplier, supplier),
        )
        columns = ["supplier_name", "localized_name", "quantity", "unit", "created_at"]
    elif kind == "promos":
        rows = db.select(
            """SELECT p.code,COUNT(o.order_id) usage_count,COALESCE(SUM(IF(o.order_id IS NULL,0,r.discount_amount)),0) total_discount
            FROM promo_codes p LEFT JOIN promo_redemptions r ON p.promo_id=r.promo_id AND redeemed_at >= %s AND redeemed_at < %s
            LEFT JOIN orders o ON r.order_id=o.order_id AND o.status NOT IN ('Cancelled','Building')
            GROUP BY p.promo_id ORDER BY usage_count DESC""",
            params,
        )
        columns = ["code", "usage_count", "total_discount"]
    else:
        abort(400)
    return render_template(
        "report_table.html",
        title="Reports",
        rows=rows,
        columns=columns,
        report=True,
        kind=kind,
        categories=db.select("SELECT * FROM categories"),
        suppliers=db.select("SELECT * FROM suppliers"),
    )

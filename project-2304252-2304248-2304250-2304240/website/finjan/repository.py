"""Read models and SQL for customer workflows."""

from . import db


def catalog(data, admin=False):
    from . import validation as v

    q = v.text(data, "q", 100, False) or ""
    category = v.integer(data, "category") if data.get("category") else None
    low = v.decimal(data, "min") if data.get("min") else 0
    high = v.decimal(data, "max") if data.get("max") else 99999999
    if low > high:
        raise db.Invalid()
    sort = data.get("sort", "name")
    ordering = {
        "name": "p.name_en,p.product_id",
        "price": "price,p.product_id",
        "price_desc": "price DESC,p.product_id",
        "new": "p.product_id DESC",
    }
    if sort not in ordering:
        raise db.Invalid()
    page = v.integer(data, "page", 1, 10000) if data.get("page") else 1
    filters = """WHERE (%s OR (p.is_active AND v.is_active))
        AND (%s IS NULL OR p.category_id=%s)
        AND (LOCATE(%s,p.name_en)>0 OR LOCATE(%s,p.name_ar)>0 OR
             LOCATE(%s,p.description_en)>0 OR LOCATE(%s,p.description_ar)>0)
        AND (v.price BETWEEN %s AND %s OR (%s AND v.variant_id IS NULL))"""
    params = (admin, category, category, q, q, q, q, low, high, admin)
    sql = f"""SELECT p.*,MIN(v.price) price FROM products p
        LEFT JOIN product_variants v USING(product_id) {filters}
        GROUP BY p.product_id ORDER BY {ordering[sort]} LIMIT 13 OFFSET %s"""
    rows = db.select(sql, (*params, (page - 1) * 12))
    return rows[:12], page, len(rows) > 12


def product(product_id, admin=False):
    row = db.one(
        "SELECT * FROM products WHERE product_id=%s AND (%s OR is_active)",
        (product_id, admin),
    )
    if not row:
        raise db.Invalid("Page not found", 404)
    row["variants"] = db.select(
        """SELECT v.*,a.default_available_units FROM product_variants v
        JOIN v_product_availability a USING(variant_id) WHERE v.product_id=%s AND (%s OR v.is_active)
        ORDER BY v.price""",
        (product_id, admin),
    )
    row["groups"] = groups(product_id, admin)
    return row


def groups(product_id, admin=False):
    groups = db.select(
        "SELECT * FROM option_groups WHERE product_id=%s ORDER BY group_id",
        (product_id,),
    )
    for group in groups:
        group["options"] = db.select(
            """SELECT * FROM product_options WHERE group_id=%s AND (%s OR is_active)
            ORDER BY is_default DESC,option_id""",
            (group["group_id"], admin),
        )
    return groups


def requirements(variant_id):
    return db.select(
        """SELECT r.inventory_item_id,r.required_quantity,s.quantity FROM recipe_items r
        JOIN stock s USING(inventory_item_id) WHERE variant_id=%s""",
        (variant_id,),
    )


def option_requirements(variant_id):
    return db.select(
        """SELECT r.option_id,r.inventory_item_id,r.required_quantity,s.quantity
        FROM option_recipe_items r JOIN stock s USING(inventory_item_id) WHERE variant_id=%s""",
        (variant_id,),
    )


def addresses(customer):
    return db.select(
        """SELECT a.*,z.name_en,z.name_ar,z.fee,z.is_active,z.min_minutes,z.max_minutes
        FROM addresses a JOIN delivery_zones z USING(zone_id) WHERE customer_id=%s ORDER BY address_id""",
        (customer,),
    )


def cart(customer):
    header = db.one("SELECT * FROM carts WHERE customer_id=%s", (customer,))
    lines = db.select(
        """SELECT c.*,v.label_en,v.label_ar,v.price,v.product_id,v.is_active variant_active,
        p.name_en,p.name_ar,p.image_path,p.is_active product_active
        FROM cart_items c JOIN product_variants v USING(variant_id) JOIN products p USING(product_id)
        WHERE cart_id=%s ORDER BY cart_item_id""",
        (header["cart_id"],),
    )
    for line in lines:
        line["options"] = db.select(
            """SELECT o.* FROM cart_item_options c
            JOIN product_options o USING(option_id) WHERE cart_item_id=%s""",
            (line["cart_item_id"],),
        )
    header["lines"] = lines
    return header


def orders(customer=None):
    return db.select(
        """SELECT t.*,o.updated_at FROM v_order_totals t JOIN orders o USING(order_id)
        WHERE t.status<>'Building' AND (%s IS NULL OR t.customer_id=%s)
        ORDER BY t.placed_at DESC LIMIT 500""",
        (customer, customer),
    )


def order(order_id, customer=None):
    row = db.one(
        """SELECT o.*,t.subtotal,t.discount,t.total,p.status payment_status,p.reference
        FROM orders o JOIN v_order_totals t USING(order_id) JOIN payments p USING(order_id)
        WHERE o.order_id=%s AND o.status<>'Building' AND (%s IS NULL OR o.customer_id=%s)""",
        (order_id, customer, customer),
    )
    if not row:
        raise db.Invalid("Page not found", 404)
    row["lines"] = db.select("SELECT * FROM order_items WHERE order_id=%s", (order_id,))
    for line in row["lines"]:
        line["options"] = db.select(
            "SELECT * FROM order_item_options WHERE order_item_id=%s",
            (line["order_item_id"],),
        )
    return row

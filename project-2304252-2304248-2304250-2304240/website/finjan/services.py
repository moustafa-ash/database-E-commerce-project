"""Configuration checks and authoritative quote calculation."""

from collections import defaultdict
from decimal import ROUND_HALF_UP, Decimal

from . import db
from . import repository as repo
from . import validation as v


def availability(product):
    for variant in product["variants"]:
        variant["available"] = False
        base = repo.requirements(variant["variant_id"])
        if not product["is_active"] or not variant["is_active"] or not base:
            continue
        options = repo.option_requirements(variant["variant_id"])
        groups = product["groups"]
        choices = [
            [option["option_id"] for option in group["options"] if option["is_active"]]
            + ([] if group["is_required"] else [None])
            for group in groups
        ]

        # Prune configurations once a partial recipe exceeds stock.
        def fits(selected):
            needed = defaultdict(Decimal)
            for row in base + [r for r in options if r["option_id"] in selected]:
                needed[row["inventory_item_id"]] += row["required_quantity"]
                if needed[row["inventory_item_id"]] > row["quantity"]:
                    return False
            return True

        def search(index, selected):
            if not fits(selected):
                return False
            return index == len(choices) or any(
                search(index + 1, (*selected, option)) for option in choices[index]
            )

        variant["available"] = search(0, ())


def validate_options(cursor, variant, selected):
    cursor.execute(
        """SELECT v.product_id,v.is_active,p.is_active product_active,
        EXISTS(SELECT 1 FROM recipe_items r WHERE r.variant_id=v.variant_id) has_recipe
        FROM product_variants v JOIN products p USING(product_id) WHERE variant_id=%s""",
        (variant,),
    )
    row = cursor.fetchone()
    if (
        not row
        or not row["is_active"]
        or not row["product_active"]
        or not row["has_recipe"]
    ):
        raise db.Invalid("Product unavailable", 409)
    cursor.execute(
        """SELECT g.group_id,g.is_required,o.option_id,o.is_active
        FROM option_groups g LEFT JOIN product_options o USING(group_id) WHERE g.product_id=%s""",
        (row["product_id"],),
    )
    required = set()
    selected_groups = set()
    valid = set()
    for option in cursor.fetchall():
        group = option["group_id"]
        if option["is_required"]:
            required.add(group)
        if option["option_id"] in selected and option["is_active"]:
            if group in selected_groups:
                raise db.Invalid("Invalid option")
            selected_groups.add(group)
            valid.add(option["option_id"])
    if (
        valid != set(selected)
        or len(selected) != len(valid)
        or not required <= selected_groups
    ):
        raise db.Invalid("Invalid option")


def change_cart(customer, action, data):
    with db.transaction(customer) as cursor:
        cursor.execute(
            "SELECT cart_id FROM carts WHERE customer_id=%s FOR UPDATE", (customer,)
        )
        cart = cursor.fetchone()["cart_id"]
        if action == "clear":
            cursor.execute("DELETE FROM cart_items WHERE cart_id=%s", (cart,))
            return
        if action not in ("add", "update", "remove"):
            raise db.Invalid()
        if action != "add":
            line = v.integer(data, "line_id")
            cursor.execute(
                "SELECT * FROM cart_items WHERE cart_item_id=%s AND cart_id=%s",
                (line, cart),
            )
            existing = cursor.fetchone()
            if not existing:
                raise db.Invalid("Page not found", 404)
            if action == "remove":
                cursor.execute("DELETE FROM cart_items WHERE cart_item_id=%s", (line,))
                return
            if not data.get("variant_id"):
                cursor.execute(
                    "UPDATE cart_items SET quantity=%s,notes=%s WHERE cart_item_id=%s",
                    (
                        v.integer(data, "quantity", 1, 99),
                        v.text(data, "notes", 500, False),
                        line,
                    ),
                )
                return
            cursor.execute("DELETE FROM cart_items WHERE cart_item_id=%s", (line,))
        variant = v.integer(data, "variant_id")
        quantity = v.integer(data, "quantity", 1, 99)
        notes = v.text(data, "notes", 500, False)
        selected = [
            v.integer({"id": item}, "id") for item in data.getlist("option_id") if item
        ]
        if len(selected) > 25:
            raise db.Invalid()
        cursor.execute(
            "SELECT product_id FROM product_variants WHERE variant_id=%s", (variant,)
        )
        parent = cursor.fetchone()
        if not parent:
            raise db.Invalid("Product unavailable", 409)
        cursor.execute(
            "SELECT product_id FROM products WHERE product_id=%s FOR SHARE",
            (parent["product_id"],),
        )
        validate_options(cursor, variant, selected)
        cursor.execute(
            "INSERT INTO cart_items(cart_id,variant_id,quantity,notes) VALUES(%s,%s,%s,%s)",
            (cart, variant, quantity, notes),
        )
        line = cursor.lastrowid
        if selected:
            cursor.executemany(
                "INSERT INTO cart_item_options(cart_item_id,option_id) VALUES(%s,%s)",
                [(line, option) for option in selected],
            )


def quote(customer, address_id=None, promo_code=None):
    cart = repo.cart(customer)
    subtotal = Decimal(0)
    issues = []
    with db.transaction() as cursor:
        for line in cart["lines"]:
            try:
                validate_options(
                    cursor,
                    line["variant_id"],
                    [o["option_id"] for o in line["options"]],
                )
            except db.Invalid as error:
                issues.append(error.message)
            line["total"] = (
                line["price"] + sum(o["price_delta"] for o in line["options"])
            ) * line["quantity"]
            subtotal += line["total"]
    needs = db.select(
        """SELECT r.*,s.quantity,i.name_en,i.name_ar,i.unit FROM v_cart_requirements r
        JOIN stock s USING(inventory_item_id) JOIN inventory_items i USING(inventory_item_id)
        WHERE cart_id=%s""",
        (cart["cart_id"],),
    )
    if any(row["required_quantity"] > row["quantity"] for row in needs):
        issues.append("Insufficient stock")
    if not cart["lines"]:
        issues.append("Empty cart")
    fee = Decimal(0)
    if address_id is not None:
        address = next(
            (
                a
                for a in repo.addresses(customer)
                if a["address_id"] == address_id and a["is_active"]
            ),
            None,
        )
        if not address:
            raise db.Invalid("Delivery unavailable")
        fee = address["fee"]
    discount = Decimal(0)
    if promo_code:
        promo = db.one(
            """SELECT p.*,(SELECT COUNT(*) FROM promo_redemptions r JOIN orders o USING(order_id)
            WHERE r.promo_id=p.promo_id AND o.status<>'Cancelled') used,
            (SELECT COUNT(*) FROM promo_redemptions r JOIN orders o USING(order_id)
            WHERE r.promo_id=p.promo_id AND o.status<>'Cancelled' AND o.customer_id=%s) used_by_customer
            FROM promo_codes p WHERE code=%s AND is_active AND UTC_TIMESTAMP(6)>=valid_from
            AND UTC_TIMESTAMP(6)<valid_until""",
            (customer, promo_code),
        )
        if not promo:
            raise db.Invalid("Invalid promotion")
        if (
            promo["used"] >= promo["usage_limit"]
            or promo["used_by_customer"] >= promo["per_user_limit"]
        ):
            raise db.Invalid("Promotion limit reached")
        if subtotal < promo["minimum_amount"]:
            raise db.Invalid("Promotion minimum not met")
        discount = min(
            subtotal,
            promo["discount_value"]
            if promo["discount_type"] == "Fixed"
            else (subtotal * promo["discount_value"] / 100).quantize(
                Decimal(".01"), rounding=ROUND_HALF_UP
            ),
        )
    return dict(
        cart=cart,
        subtotal=subtotal,
        fee=fee,
        discount=discount,
        total=subtotal + fee - discount,
        needs=needs,
        issues=list(dict.fromkeys(issues)),
    )

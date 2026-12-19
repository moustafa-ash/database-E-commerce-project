"""Native MySQL integration tests; run against a freshly seeded finjan_test only."""

import concurrent.futures
import os
import subprocess
import threading
import time
from collections import defaultdict
from decimal import Decimal
from uuid import uuid4

import pytest

MYSQL = os.environ.get("FINJAN_MYSQL_EXE", r"D:\MySQL\MySQL Server 8.4\bin\mysql.exe")
LOGIN = os.environ.get("FINJAN_LOGIN_PATH", "finjan-setup")
COMMAND = [
    MYSQL,
    f"--login-path={LOGIN}",
    "--protocol=TCP",
    "--host=127.0.0.1",
    "--port=3306",
    "--database=finjan_test",
    "--default-character-set=utf8mb4",
    "--batch",
    "--raw",
    "--skip-column-names",
    "--connect-timeout=5",
]


def execute(sql):
    # Separate native processes are separate server sessions, including in races.
    return subprocess.run(
        COMMAND,
        input="SET time_zone='+00:00';\n" + sql,
        encoding="utf-8",
        capture_output=True,
        timeout=60,
    )


def rows(sql):
    result = execute(sql)
    assert result.returncode == 0, result.stderr
    return [tuple(line.split("\t")) for line in result.stdout.splitlines() if line]


def reject(sql, message):
    result = execute(sql)
    assert result.returncode != 0, result.stdout
    assert message in result.stderr, result.stderr


def scalar(sql):
    return rows(sql)[0][0]


def race(*statements):
    barrier = threading.Barrier(len(statements))

    def participant(statement):
        barrier.wait(timeout=10)
        for attempt in range(3):
            result = execute(statement)
            if not any(code in result.stderr for code in ("ERROR 1213", "ERROR 1205")):
                return result
            if attempt < 2:
                time.sleep(0.05 * (attempt + 1))
        return result

    with concurrent.futures.ThreadPoolExecutor(max_workers=len(statements)) as pool:
        return list(pool.map(participant, statements))


@pytest.fixture(scope="session", autouse=True)
def seeded_database():
    assert scalar("SELECT DATABASE()") == "finjan_test"
    assert scalar("SELECT COUNT(*) FROM orders") == "150", (
        "Rebuild finjan_test -Reset -Seed before tests"
    )


def test_seed_counts():
    expected = {
        "users": 17,
        "customer_profiles": 15,
        "suppliers": 8,
        "categories": 8,
        "products": 64,
        "product_variants": 176,
        "inventory_items": 40,
        "delivery_zones": 6,
        "orders": 150,
        "promo_codes": 10,
        "supplier_orders": 25,
    }
    for table, count in expected.items():
        assert int(scalar(f"SELECT COUNT(*) FROM {table}")) == count
    assert rows("SELECT role,COUNT(*) FROM users GROUP BY role ORDER BY role") == [
        ("Admin", "2"),
        ("Customer", "15"),
    ]
    assert (
        scalar("SELECT COUNT(DISTINCT DATE_FORMAT(placed_at,'%Y-%m')) FROM orders")
        == "6"
    )
    assert rows(
        "SELECT status,COUNT(*) FROM supplier_orders GROUP BY status ORDER BY status"
    ) == [("Pending", "5"), ("Received", "15"), ("Cancelled", "5")]
    assert rows(
        "SELECT status,COUNT(*) FROM orders GROUP BY status ORDER BY status"
    ) == [
        ("Placed", "1"),
        ("Preparing", "1"),
        ("Ready", "1"),
        ("Out for Delivery", "1"),
        ("Delivered", "145"),
        ("Cancelled", "1"),
    ]
    assert scalar("SELECT COUNT(*) FROM stock WHERE quantity=0") == "1"
    assert int(scalar("SELECT COUNT(*) FROM v_low_stock")) >= 6
    assert (
        scalar("SELECT remaining_usage FROM v_promo_usage WHERE code='EXHAUSTED'")
        == "0"
    )
    assert (
        scalar("SELECT COUNT(*) FROM promo_codes WHERE valid_until<UTC_TIMESTAMP()")
        == "1"
    )
    assert (
        scalar("SELECT COUNT(*) FROM promo_codes WHERE valid_from>UTC_TIMESTAMP()")
        == "1"
    )
    assert scalar("SELECT COUNT(*) FROM promo_codes WHERE NOT is_active") == "1"
    assert (
        scalar(
            "SELECT COUNT(*) FROM products WHERE description_en<>'' AND description_ar<>'' AND image_path LIKE 'images/products/%.webp'"
        )
        == "64"
    )
    assert (
        scalar("SELECT COUNT(*) FROM products WHERE name_en<>'' AND name_ar<>''")
        == "64"
    )
    assert scalar("SELECT COUNT(DISTINCT name_en) FROM products") == "64"
    assert (
        scalar(
            "SELECT COUNT(*) FROM v_product_availability WHERE default_availability='Out of stock'"
        )
        == "1"
    )
    assert (
        scalar(
            "SELECT COUNT(*) FROM orders o JOIN users u ON u.user_id=o.customer_id WHERE o.placed_at<u.created_at"
        )
        == "0"
    )
    assert (
        scalar(
            "SELECT COUNT(*) FROM orders o JOIN order_items i USING(order_id) JOIN product_variants v USING(variant_id) WHERE o.placed_at<v.created_at"
        )
        == "0"
    )


def test_demo_passwords():
    from argon2 import PasswordHasher

    accounts = rows("SELECT role,password_hash FROM users")
    assert len({password_hash for _, password_hash in accounts}) == 17
    for role, password_hash in accounts:
        password = (
            "FinjanAdminDemo!2026" if role == "Admin" else "FinjanCustomerDemo!2026"
        )
        assert PasswordHasher().verify(password_hash, password)


def test_seed_ledger_and_reports():
    assert (
        scalar("""SELECT COUNT(*) FROM stock s LEFT JOIN
        (SELECT inventory_item_id,SUM(quantity_change) total FROM stock_movements GROUP BY inventory_item_id) m
        USING(inventory_item_id) WHERE s.quantity<>COALESCE(m.total,0)""")
        == "0"
    )
    assert scalar("SELECT COUNT(*) FROM payments WHERE status='Paid'") == "149"
    assert scalar("SELECT COUNT(*) FROM payments WHERE status='Refunded'") == "1"
    assert (
        scalar(
            "SELECT COUNT(*) FROM payments p JOIN orders o USING(order_id) WHERE p.paid_at<>o.placed_at"
        )
        == "0"
    )
    # Independently sum snapshot prices, extras, redemptions and delivery fees.
    orders = rows("""SELECT o.order_id,o.customer_id,o.status,DATE(o.placed_at),o.delivery_fee,COALESCE(r.discount_amount,0),p.amount
        FROM orders o JOIN payments p USING(order_id) LEFT JOIN promo_redemptions r USING(order_id)""")
    lines = rows(
        "SELECT order_item_id,order_id,v.product_id,quantity,unit_price FROM order_items JOIN product_variants v USING(variant_id)"
    )
    extras = dict(
        rows(
            "SELECT order_item_id,SUM(price_delta) FROM order_item_options GROUP BY order_item_id"
        )
    )
    subtotals = defaultdict(Decimal)
    best_sellers = defaultdict(lambda: [0, Decimal(0)])
    cancelled = {order for order, _, status, *_ in orders if status == "Cancelled"}
    for line, order, product, qty, price in lines:
        line_total = int(qty) * (Decimal(price) + Decimal(extras.get(line, 0)))
        subtotals[order] += line_total
        if order not in cancelled:
            best_sellers[product][0] += int(qty)
            best_sellers[product][1] += line_total
    daily = defaultdict(lambda: [0, Decimal(0)])
    monthly = defaultdict(lambda: [0, Decimal(0)])
    customers = defaultdict(lambda: [0, Decimal(0)])
    revenue = Decimal(0)
    for order, customer, status, date, fee, discount, payment in orders:
        total = subtotals[order] + Decimal(fee) - Decimal(discount)
        assert total == Decimal(payment)
        if status != "Cancelled":
            revenue += total
            for group in (daily[date], monthly[date[:7]], customers[customer]):
                group[0] += 1
                group[1] += total
    assert Decimal(scalar("SELECT SUM(net_sales) FROM v_sales_daily")) == revenue
    assert Decimal(scalar("SELECT SUM(net_sales) FROM v_sales_monthly")) == revenue
    assert Decimal(scalar("SELECT SUM(total_spend) FROM v_top_customers")) == revenue
    assert {
        key: [int(count), Decimal(total)]
        for key, count, total in rows(
            "SELECT sale_date,order_count,net_sales FROM v_sales_daily"
        )
    } == daily
    assert {
        key: [int(count), Decimal(total)]
        for key, count, total in rows(
            "SELECT sale_month,order_count,net_sales FROM v_sales_monthly"
        )
    } == monthly
    assert {
        key: [int(count), Decimal(total)]
        for key, count, total in rows(
            "SELECT customer_id,order_count,total_spend FROM v_top_customers"
        )
    } == customers
    assert {
        key: [int(count), Decimal(total)]
        for key, count, total in rows(
            "SELECT product_id,units_sold,gross_revenue FROM v_best_sellers"
        )
    } == best_sellers
    first_month = min(monthly)
    assert (
        Decimal(
            scalar(
                f"SELECT SUM(total) FROM v_successful_sales WHERE placed_at>='{first_month}-01' AND placed_at<DATE_ADD('{first_month}-01',INTERVAL 1 MONTH)"
            )
        )
        == monthly[first_month][1]
    )
    assert scalar("SELECT COUNT(*) FROM v_pending_supplier_orders") == "5"
    assert (
        scalar("SELECT COUNT(*) FROM v_successful_sales WHERE status='Cancelled'")
        == "0"
    )
    assert scalar("SELECT COUNT(*) FROM v_inventory_history") == scalar(
        "SELECT COUNT(*) FROM stock_movements"
    )
    assert rows(
        "SELECT code,usage_count,total_discount FROM v_promo_usage WHERE code IN ('EXHAUSTED','WELCOME10') ORDER BY code"
    ) == [("EXHAUSTED", "1", "10.00"), ("WELCOME10", "15", "150.00")]


@pytest.mark.parametrize(
    "statement,message",
    [
        (
            "INSERT INTO users(email,password_hash) VALUES('UPPER@example.test','$argon2id$test')",
            "Check constraint",
        ),
        (
            "INSERT INTO users(email,password_hash) VALUES('a','$argon2id$test')",
            "Check constraint",
        ),
        (
            "INSERT INTO users(email,password_hash) VALUES('new@example.test','plaintext')",
            "Check constraint",
        ),
        (
            "INSERT INTO users(email,password_hash) VALUES('admin@finjan.example','$argon2id$test')",
            "Duplicate entry",
        ),
        (
            "INSERT INTO users(email,password_hash,role) VALUES('new@example.test','$argon2id$test','Supplier')",
            "Data truncated",
        ),
        ("UPDATE users SET role='Customer' WHERE user_id=1", "ROLE_IMMUTABLE"),
        (
            "INSERT INTO customer_profiles(user_id,first_name,last_name,phone) VALUES(1,'Admin','User','0')",
            "CUSTOMER_REQUIRED",
        ),
        (
            "UPDATE customer_profiles SET user_id=1 WHERE user_id=3",
            "IDENTITY_IMMUTABLE",
        ),
        (
            "INSERT INTO categories(name_en,name_ar) VALUES(NULL,'اختبار')",
            "cannot be null",
        ),
        (
            "INSERT INTO categories(name_en,name_ar) VALUES('Hot Coffee','اختبار')",
            "Duplicate entry",
        ),
        (
            "INSERT INTO categories(name_en,name_ar) VALUES('  ','اختبار')",
            "Check constraint",
        ),
        ("UPDATE delivery_zones SET fee=-1 WHERE zone_id=1", "Check constraint"),
        ("UPDATE delivery_zones SET max_minutes=1 WHERE zone_id=1", "Check constraint"),
        (
            "UPDATE addresses SET zone_id=999999 WHERE address_id=3",
            "foreign key constraint fails",
        ),
        (
            "UPDATE products SET category_id=999999 WHERE product_id=1",
            "foreign key constraint fails",
        ),
        ("UPDATE product_variants SET price=0 WHERE variant_id=11", "Check constraint"),
        (
            "UPDATE product_variants SET product_id=2 WHERE variant_id=11",
            "PRODUCT_IMMUTABLE",
        ),
        (
            "UPDATE option_groups SET product_id=2 WHERE group_id=11",
            "PRODUCT_IMMUTABLE",
        ),
        (
            "UPDATE product_options SET group_id=12 WHERE option_id=111",
            "OPTION_GROUP_IMMUTABLE",
        ),
        (
            "UPDATE product_options SET is_default=TRUE WHERE option_id=112",
            "Duplicate entry",
        ),
        (
            "UPDATE product_options SET is_active=FALSE WHERE option_id=111",
            "Check constraint",
        ),
        (
            "UPDATE inventory_items SET unit='ml' WHERE inventory_item_id=1",
            "INVENTORY_UNIT_IMMUTABLE",
        ),
        ("UPDATE stock SET quantity=-1 WHERE inventory_item_id=1", "INVALID_STOCK"),
        (
            "UPDATE stock SET reorder_threshold=0.5 WHERE inventory_item_id=40",
            "INVALID_MEASUREMENT",
        ),
        ("INSERT INTO recipe_items VALUES(11,40,0.5)", "INVALID_MEASUREMENT"),
        (
            "UPDATE recipe_items SET inventory_item_id=40 WHERE variant_id=11 AND inventory_item_id=1",
            "REPLACE_RECIPE_ITEM",
        ),
        ("INSERT INTO option_recipe_items VALUES(11,211,9,1)", "INVALID_OPTION"),
        (
            "UPDATE option_recipe_items SET inventory_item_id=11 WHERE variant_id=11 AND option_id=111",
            "REPLACE_RECIPE_ITEM",
        ),
        (
            "INSERT INTO supplier_orders(supplier_id,inventory_item_id,quantity,created_by) VALUES(1,1,1,3)",
            "ADMIN_REQUIRED",
        ),
        (
            "UPDATE supplier_orders SET status='Cancelled' WHERE supplier_order_id=1",
            "SUPPLIER_ORDER_IMMUTABLE",
        ),
        (
            "DELETE FROM supplier_orders WHERE supplier_order_id=1",
            "SUPPLIER_ORDER_IMMUTABLE",
        ),
        ("CALL receive_supplier_order(3,1)", "ADMIN_REQUIRED"),
        ("CALL cancel_supplier_order(1,1)", "INVALID_SUPPLIER_ORDER"),
        ("CALL create_reorder(1,1,5)", "NOT_LOW_STOCK"),
        ("CALL adjust_stock(1,40,-1,'invalid')", "INVALID_STOCK_ADJUSTMENT"),
        (
            "UPDATE promo_codes SET discount_value=101 WHERE code='BREW15'",
            "Check constraint",
        ),
        (
            "UPDATE promo_codes SET per_user_limit=0 WHERE code='BREW15'",
            "Check constraint",
        ),
        (
            "UPDATE promo_codes SET valid_until=valid_from WHERE code='BREW15'",
            "Check constraint",
        ),
        ("UPDATE orders SET street='Edited' WHERE order_id=1", "ORDER_IMMUTABLE"),
        (
            "UPDATE orders SET status='Placed' WHERE order_id=1",
            "INVALID_ORDER_TRANSITION",
        ),
        ("DELETE FROM orders WHERE order_id=1", "ORDER_IMMUTABLE"),
        ("UPDATE order_items SET quantity=2 WHERE order_id=1", "ORDER_ITEM_IMMUTABLE"),
        ("DELETE FROM order_items WHERE order_id=1", "ORDER_ITEM_IMMUTABLE"),
        (
            "UPDATE order_item_options SET price_delta=1 LIMIT 1",
            "ORDER_OPTION_IMMUTABLE",
        ),
        ("DELETE FROM order_item_options LIMIT 1", "ORDER_OPTION_IMMUTABLE"),
        ("UPDATE payments SET status='Refunded' WHERE order_id=1", "INVALID_REFUND"),
        ("DELETE FROM payments WHERE order_id=1", "PAYMENT_IMMUTABLE"),
        (
            "UPDATE promo_redemptions SET discount_amount=1 WHERE order_id=1",
            "REDEMPTION_IMMUTABLE",
        ),
        ("DELETE FROM promo_redemptions WHERE order_id=1", "REDEMPTION_IMMUTABLE"),
        ("UPDATE stock_movements SET reason='Edited' LIMIT 1", "MOVEMENT_IMMUTABLE"),
        ("DELETE FROM stock_movements LIMIT 1", "MOVEMENT_IMMUTABLE"),
        ("UPDATE audit_log SET action='Edited' LIMIT 1", "AUDIT_IMMUTABLE"),
        ("DELETE FROM audit_log LIMIT 1", "AUDIT_IMMUTABLE"),
        ("CALL cancel_order(3,1)", "ORDER_NOT_CANCELLABLE"),
        ("CALL update_order_status(3,146,'Preparing')", "ADMIN_REQUIRED"),
        ("CALL update_order_status(1,146,'Cancelled')", "INVALID_ORDER_TRANSITION"),
        ("CALL update_order_status(1,999999,'Preparing')", "INVALID_ORDER"),
        ("CALL update_order_status(1,146,'Delivered')", "INVALID_ORDER_TRANSITION"),
        ("UPDATE users SET preferred_locale='fr' WHERE user_id=1", "Data truncated"),
        ("UPDATE users SET is_active=2 WHERE user_id=1", "Check constraint"),
        (
            "UPDATE customer_profiles SET first_name='' WHERE user_id=3",
            "Check constraint",
        ),
        (
            "UPDATE customer_profiles SET last_name=' ' WHERE user_id=3",
            "Check constraint",
        ),
        ("UPDATE customer_profiles SET phone='' WHERE user_id=3", "Check constraint"),
        ("UPDATE delivery_zones SET name_en='' WHERE zone_id=1", "Check constraint"),
        ("UPDATE delivery_zones SET name_ar='' WHERE zone_id=1", "Check constraint"),
        ("UPDATE delivery_zones SET min_minutes=0 WHERE zone_id=1", "Check constraint"),
        ("UPDATE delivery_zones SET is_active=2 WHERE zone_id=1", "Check constraint"),
        ("UPDATE addresses SET street='' WHERE address_id=3", "Check constraint"),
        ("UPDATE addresses SET building='' WHERE address_id=3", "Check constraint"),
        ("UPDATE categories SET name_ar='' WHERE category_id=1", "Check constraint"),
        ("UPDATE products SET name_en='' WHERE product_id=1", "Check constraint"),
        ("UPDATE products SET name_ar='' WHERE product_id=1", "Check constraint"),
        ("UPDATE products SET image_path='' WHERE product_id=1", "Check constraint"),
        (
            "UPDATE products SET product_type='Other' WHERE product_id=1",
            "Data truncated",
        ),
        ("UPDATE products SET is_active=2 WHERE product_id=1", "Check constraint"),
        ("UPDATE product_variants SET sku='' WHERE variant_id=11", "Check constraint"),
        (
            "UPDATE product_variants SET label_en='' WHERE variant_id=11",
            "Check constraint",
        ),
        (
            "UPDATE product_variants SET label_ar='' WHERE variant_id=11",
            "Check constraint",
        ),
        (
            "UPDATE product_variants SET is_active=2 WHERE variant_id=11",
            "Check constraint",
        ),
        ("UPDATE option_groups SET name_en='' WHERE group_id=11", "Check constraint"),
        ("UPDATE option_groups SET name_ar='' WHERE group_id=11", "Check constraint"),
        (
            "UPDATE option_groups SET is_required=2 WHERE group_id=11",
            "Check constraint",
        ),
        (
            "UPDATE product_options SET name_en='' WHERE option_id=111",
            "Check constraint",
        ),
        (
            "UPDATE product_options SET name_ar='' WHERE option_id=111",
            "Check constraint",
        ),
        (
            "UPDATE product_options SET price_delta=-1 WHERE option_id=111",
            "Check constraint",
        ),
        (
            "UPDATE product_options SET is_default=2 WHERE option_id=112",
            "Check constraint",
        ),
        (
            "UPDATE product_options SET is_active=2 WHERE option_id=112",
            "Check constraint",
        ),
        ("UPDATE suppliers SET name='' WHERE supplier_id=1", "Check constraint"),
        ("UPDATE suppliers SET is_active=2 WHERE supplier_id=1", "Check constraint"),
        (
            "UPDATE inventory_items SET name_en='' WHERE inventory_item_id=1",
            "Check constraint",
        ),
        (
            "UPDATE inventory_items SET name_ar='' WHERE inventory_item_id=1",
            "Check constraint",
        ),
        (
            "UPDATE inventory_items SET unit='kg' WHERE inventory_item_id=1",
            "Data truncated",
        ),
        (
            "UPDATE inventory_items SET item_type='Other' WHERE inventory_item_id=1",
            "Data truncated",
        ),
        (
            "UPDATE stock SET reorder_threshold=-1 WHERE inventory_item_id=1",
            "Check constraint",
        ),
        (
            "UPDATE recipe_items SET required_quantity=0 WHERE variant_id=11 AND inventory_item_id=1",
            "Check constraint",
        ),
        (
            "UPDATE option_recipe_items SET required_quantity=0 WHERE variant_id=11 AND option_id=111",
            "Check constraint",
        ),
        (
            "INSERT INTO supplier_orders(supplier_id,inventory_item_id,quantity,created_by) VALUES(1,1,0,1)",
            "Check constraint",
        ),
        (
            "INSERT INTO supplier_orders(supplier_id,inventory_item_id,quantity,status,created_by) VALUES(1,1,5,'Other',1)",
            "Data truncated",
        ),
        (
            "INSERT INTO supplier_orders(supplier_id,inventory_item_id,quantity,status,created_by) VALUES(1,1,5,'Received',1)",
            "INVALID_SUPPLIER_ORDER",
        ),
        (
            "INSERT INTO stock_movements(inventory_item_id,quantity_change,movement_type,actor_id,reason) VALUES(1,0,'Adjustment',1,'Test')",
            "Check constraint",
        ),
        (
            "INSERT INTO stock_movements(inventory_item_id,quantity_change,movement_type,actor_id,reason) VALUES(1,1,'Adjustment',1,'')",
            "Check constraint",
        ),
        (
            "INSERT INTO stock_movements(inventory_item_id,quantity_change,movement_type,actor_id,reason) VALUES(1,1,'Other',1,'Test')",
            "Data truncated",
        ),
        ("UPDATE promo_codes SET code='' WHERE promo_id=1", "Check constraint"),
        (
            "UPDATE promo_codes SET discount_value=0 WHERE promo_id=1",
            "Check constraint",
        ),
        (
            "UPDATE promo_codes SET minimum_amount=-1 WHERE promo_id=1",
            "Check constraint",
        ),
        ("UPDATE promo_codes SET usage_limit=0 WHERE promo_id=1", "Check constraint"),
        ("UPDATE promo_codes SET is_active=2 WHERE promo_id=1", "Check constraint"),
        (
            "UPDATE promo_codes SET discount_type='Other' WHERE promo_id=1",
            "Data truncated",
        ),
        ("UPDATE orders SET status='Other' WHERE order_id=1", "Data truncated"),
        ("UPDATE payments SET status='Other' WHERE payment_id=1", "Data truncated"),
    ],
)
def test_integrity_guards(statement, message):
    reject(statement, message)


BUILDING_ORDER = """START TRANSACTION;
    INSERT INTO orders(customer_id,zone_id,zone_name_en,zone_name_ar,delivery_fee,street,building,phone,checkout_token)
    VALUES(3,1,'Wrong zone','خطأ',-1,'Test','1','01000000000',UUID());
    SET @building=LAST_INSERT_ID();"""
BUILDING_LINE = (
    BUILDING_ORDER
    + """
    INSERT INTO order_items(order_id,variant_id,quantity,unit_price,product_name_en,product_name_ar,variant_name_en,variant_name_ar)
    VALUES(@building,11,1,-1,'Wrong','خطأ','Wrong','خطأ'); SET @building_line=LAST_INSERT_ID();"""
)
CART_LINE = """START TRANSACTION; SET @cart=(SELECT cart_id FROM carts WHERE customer_id=3);
    INSERT INTO cart_items(cart_id,variant_id,quantity) VALUES(@cart,11,1); SET @line=LAST_INSERT_ID();"""


@pytest.mark.parametrize(
    "statement,message",
    [
        (
            "START TRANSACTION; DELETE FROM stock WHERE inventory_item_id=40; INSERT INTO stock(inventory_item_id,quantity) VALUES(40,1)",
            "INITIAL_STOCK_REQUIRES_MOVEMENT",
        ),
        (
            "START TRANSACTION; DELETE FROM stock WHERE inventory_item_id=40; INSERT INTO stock(inventory_item_id,reorder_threshold) VALUES(40,0.5)",
            "INVALID_MEASUREMENT",
        ),
        (
            "INSERT INTO supplier_orders(supplier_id,inventory_item_id,quantity,created_by) VALUES(5,21,1,1)",
            "Duplicate entry",
        ),
        (
            "UPDATE supplier_orders SET status='Cancelled' WHERE supplier_order_id=21",
            "ADMIN_REQUIRED",
        ),
        (
            "SET @finjan_actor=1; UPDATE supplier_orders SET quantity=1,status='Cancelled' WHERE supplier_order_id=21",
            "SUPPLIER_ORDER_IMMUTABLE",
        ),
        (
            "INSERT INTO supplier_orders(supplier_id,inventory_item_id,quantity,created_by) VALUES(8,1,1,1)",
            "INVALID_SUPPLIER_ORDER",
        ),
        (
            "INSERT INTO supplier_orders(supplier_id,inventory_item_id,quantity,created_by) VALUES(8,40,0.5,1)",
            "INVALID_MEASUREMENT",
        ),
        (
            "INSERT INTO supplier_orders(supplier_id,inventory_item_id,quantity,created_by,received_at) VALUES(8,40,1,1,UTC_TIMESTAMP())",
            "INVALID_SUPPLIER_ORDER",
        ),
        (
            "INSERT INTO stock_movements(inventory_item_id,quantity_change,movement_type,actor_id,reason) VALUES(1,1,'Adjustment',3,'Test')",
            "ADMIN_REQUIRED",
        ),
        (
            "INSERT INTO stock_movements(inventory_item_id,quantity_change,movement_type,supplier_order_id,actor_id,reason) VALUES(21,1,'Receipt',21,1,'Test')",
            "INVALID_RECEIPT_MOVEMENT",
        ),
        (
            "INSERT INTO stock_movements(inventory_item_id,quantity_change,movement_type,order_id,actor_id,reason) VALUES(1,-1,'Sale',1,3,'Test')",
            "INVALID_SALE_MOVEMENT",
        ),
        (
            "INSERT INTO stock_movements(inventory_item_id,quantity_change,movement_type,order_id,actor_id,reason) VALUES(1,1,'Cancellation',1,3,'Test')",
            "INVALID_CANCELLATION_MOVEMENT",
        ),
        (
            "INSERT INTO stock_movements(inventory_item_id,quantity_change,movement_type,order_id,actor_id,reason) VALUES(1,1,'Adjustment',1,1,'Test')",
            "Check constraint",
        ),
        (
            "START TRANSACTION; DELETE FROM stock WHERE inventory_item_id=40; INSERT INTO stock_movements(inventory_item_id,quantity_change,movement_type,actor_id,reason) VALUES(40,1,'Adjustment',1,'Test')",
            "STOCK_MISSING",
        ),
        (
            "INSERT INTO orders(customer_id,zone_id,zone_name_en,zone_name_ar,delivery_fee,street,building,phone,checkout_token) VALUES(1,1,'Test','اختبار',0,'Test','1','0',UUID())",
            "CUSTOMER_REQUIRED",
        ),
        (
            "INSERT INTO orders(customer_id,zone_id,zone_name_en,zone_name_ar,delivery_fee,street,building,phone,checkout_token,status) VALUES(3,1,'Test','اختبار',0,'Test','1','0',UUID(),'Placed')",
            "INVALID_ORDER",
        ),
        (
            BUILDING_ORDER
            + " UPDATE orders SET status='Placed' WHERE order_id=@building",
            "INVALID_ORDER_TRANSITION",
        ),
        (
            "UPDATE orders SET status='Cancelled' WHERE status='Placed'",
            "INVALID_ORDER_TRANSITION",
        ),
        (
            "INSERT INTO order_items(order_id,variant_id,quantity,unit_price,product_name_en,product_name_ar,variant_name_en,variant_name_ar) VALUES(1,11,1,1,'Test','اختبار','Test','اختبار')",
            "ORDER_IMMUTABLE",
        ),
        (
            BUILDING_ORDER
            + " UPDATE product_variants SET is_active=FALSE WHERE variant_id=11; INSERT INTO order_items(order_id,variant_id,quantity,unit_price,product_name_en,product_name_ar,variant_name_en,variant_name_ar) VALUES(@building,11,1,1,'Test','اختبار','Test','اختبار')",
            "PRODUCT_UNAVAILABLE",
        ),
        (
            BUILDING_ORDER
            + " INSERT INTO order_items(order_id,variant_id,quantity,unit_price,product_name_en,product_name_ar,variant_name_en,variant_name_ar) VALUES(@building,11,0,1,'Test','اختبار','Test','اختبار')",
            "Check constraint",
        ),
        (
            "INSERT INTO order_item_options VALUES(1,112,'Test','اختبار',0)",
            "ORDER_IMMUTABLE",
        ),
        (
            BUILDING_LINE
            + " INSERT INTO order_item_options VALUES(@building_line,211,'Test','اختبار',0)",
            "INVALID_OPTION",
        ),
        (
            BUILDING_LINE
            + " INSERT INTO order_item_options VALUES(@building_line,111,'Test','اختبار',0); INSERT INTO order_item_options VALUES(@building_line,112,'Test','اختبار',0)",
            "DUPLICATE_OPTION_GROUP",
        ),
        (
            BUILDING_LINE
            + " INSERT INTO promo_redemptions(order_id,promo_id,discount_amount) VALUES(@building,8,10)",
            "PROMO_AMOUNT_INVALID",
        ),
        (
            BUILDING_LINE
            + " INSERT INTO promo_redemptions(order_id,promo_id,discount_amount) VALUES(@building,8,-1)",
            "PROMO_AMOUNT_INVALID",
        ),
        (
            BUILDING_LINE
            + " INSERT INTO payments(order_id,amount,reference) VALUES(@building,99,UUID())",
            "INVALID_PAYMENT",
        ),
        (
            BUILDING_LINE
            + " INSERT INTO payments(order_id,amount,reference) VALUES(@building,-1,UUID())",
            "INVALID_PAYMENT",
        ),
        (
            BUILDING_LINE
            + " INSERT INTO payments(order_id,amount,reference,status) VALUES(@building,100,UUID(),'Refunded')",
            "INVALID_PAYMENT",
        ),
        (
            BUILDING_LINE
            + " INSERT INTO payments(order_id,amount,reference,refunded_at) VALUES(@building,100,UUID(),UTC_TIMESTAMP())",
            "Check constraint",
        ),
        (
            CART_LINE + " UPDATE cart_items SET quantity=0 WHERE cart_item_id=@line",
            "Check constraint",
        ),
        (
            CART_LINE + " UPDATE cart_items SET quantity=100 WHERE cart_item_id=@line",
            "Check constraint",
        ),
        (
            "INSERT INTO product_variants(product_id,sku,label_en,label_ar,price) VALUES(999999,'MISSING','Test','اختبار',1)",
            "PRODUCT_MISSING",
        ),
        (
            "INSERT INTO option_groups(product_id,name_en,name_ar) VALUES(999999,'Test','اختبار')",
            "PRODUCT_MISSING",
        ),
        (
            "INSERT INTO product_options(group_id,name_en,name_ar) VALUES(999999,'Test','اختبار')",
            "PRODUCT_MISSING",
        ),
        (
            "DELETE FROM product_variants WHERE variant_id=11",
            "foreign key constraint fails",
        ),
        ("DELETE FROM option_groups WHERE group_id=11", "foreign key constraint fails"),
        (
            "DELETE FROM product_options WHERE option_id=111",
            "foreign key constraint fails",
        ),
    ],
)
def test_additional_trigger_guards(statement, message):
    reject(statement, message)


def test_snapshot_and_defaults_on_building_order():
    result = rows(
        BUILDING_LINE
        + """INSERT INTO order_item_options VALUES(@building_line,112,'Wrong','خطأ',-1);
        SELECT zone_name_en,delivery_fee,status FROM orders WHERE order_id=@building;
        SELECT product_name_en,variant_name_en,unit_price FROM order_items WHERE order_item_id=@building_line;
        SELECT name_en,name_ar,price_delta FROM order_item_options WHERE order_item_id=@building_line;
        SELECT is_active,failed_logins,session_version FROM users WHERE user_id=3;
        SELECT version FROM carts WHERE customer_id=3;
        SELECT quantity,reorder_threshold FROM stock WHERE inventory_item_id=40;
        ROLLBACK;"""
    )
    assert result[:4] == [
        ("Smouha", "25.00", "Building"),
        ("Caffè Latte", "Small", "75.00"),
        ("Oat milk", "حليب الشوفان", "15.00"),
        ("1", "0", "0"),
    ]
    assert int(result[4][0]) > 0  # Seeded cart versions persist after checkout.
    assert result[5] == ("0.000", "0.000")


def test_catalog_insert_update_delete_guards_and_defaults():
    result = rows("""START TRANSACTION;
        INSERT INTO products(product_id,category_id,name_en,name_ar,description_en,description_ar,image_path,product_type)
        VALUES(9000,1,'Draft','مسودة','Draft','مسودة','draft','Drink');
        INSERT INTO product_variants(variant_id,product_id,sku,label_en,label_ar,price) VALUES(9000,9000,'DRAFT','Small','صغير',50);
        INSERT INTO option_groups(group_id,product_id,name_en,name_ar) VALUES(9000,9000,'Test group','مجموعة');
        INSERT INTO product_options(option_id,group_id,name_en,name_ar) VALUES(9000,9000,'Test option','اختيار');
        INSERT INTO recipe_items VALUES(9000,1,10);
        INSERT INTO option_recipe_items VALUES(9000,9000,1,1);
        SELECT p.is_active,v.is_active,g.is_required,o.is_active,o.is_default,o.price_delta
        FROM products p JOIN product_variants v USING(product_id) JOIN option_groups g USING(product_id)
        JOIN product_options o USING(group_id) WHERE p.product_id=9000;
        UPDATE recipe_items SET required_quantity=12 WHERE variant_id=9000;
        UPDATE option_recipe_items SET required_quantity=2 WHERE variant_id=9000;
        UPDATE product_options SET price_delta=1 WHERE option_id=9000;
        UPDATE option_groups SET is_required=FALSE WHERE group_id=9000;
        DELETE FROM option_recipe_items WHERE variant_id=9000;
        DELETE FROM recipe_items WHERE variant_id=9000;
        DELETE FROM product_options WHERE option_id=9000;
        DELETE FROM option_groups WHERE group_id=9000;
        DELETE FROM product_variants WHERE variant_id=9000;
        DELETE FROM products WHERE product_id=9000;
        SELECT COUNT(*) FROM products WHERE product_id=9000;
        ROLLBACK;""")
    assert result == [("0", "1", "1", "1", "0", "0.00"), ("0",)]


def test_audits_and_session_invalidation():
    before = int(scalar("SELECT session_version FROM users WHERE user_id=17"))
    rows("""SET @finjan_actor=1;
        UPDATE users SET is_active=FALSE WHERE user_id=17;
        UPDATE users SET is_active=TRUE WHERE user_id=17;
        UPDATE products SET name_en=CONCAT(name_en,' Test') WHERE product_id=1;
        UPDATE product_variants SET price=price+1 WHERE variant_id=11;
        UPDATE suppliers SET is_active=FALSE WHERE supplier_id=8;
        UPDATE suppliers SET is_active=TRUE WHERE supplier_id=8;
        UPDATE promo_codes SET discount_value=discount_value+1 WHERE code='INACTIVE';""")
    assert (
        int(scalar("SELECT session_version FROM users WHERE user_id=17")) == before + 2
    )
    for action, entity, identifier in [
        ("account_update", "user", 17),
        ("product_update", "product", 1),
        ("variant_update", "variant", 11),
        ("supplier_update", "supplier", 8),
        ("promo_update", "promo", 6),
    ]:
        assert (
            int(
                scalar(
                    f"SELECT COUNT(*) FROM audit_log WHERE actor_id=1 AND action='{action}' AND entity_type='{entity}' AND entity_id={identifier}"
                )
            )
            > 0
        )
    assert (
        scalar("SELECT product_name_en FROM order_items WHERE order_id=1")
        == "Caffè Latte"
    )
    assert scalar("SELECT unit_price FROM order_items WHERE order_id=1") == "75.00"


def test_every_non_nullable_column_rejects_null():
    columns = rows("""SELECT TABLE_NAME,COLUMN_NAME FROM information_schema.COLUMNS c
        JOIN information_schema.TABLES t USING(TABLE_SCHEMA,TABLE_NAME)
        WHERE TABLE_SCHEMA='finjan_test' AND TABLE_TYPE='BASE TABLE' AND IS_NULLABLE='NO'
        AND c.EXTRA NOT LIKE '%GENERATED%' ORDER BY TABLE_NAME,ORDINAL_POSITION""")
    # A transaction creates temporary cart rows and rolls back on connection close.
    for table, column in columns:
        fixture = """START TRANSACTION; SET @cart=(SELECT cart_id FROM carts WHERE customer_id=3);
            INSERT INTO cart_items(cart_id,variant_id,quantity) VALUES(@cart,11,1);
            SET @line=LAST_INSERT_ID(); INSERT INTO cart_item_options VALUES(@line,111);"""
        result = execute(
            f"{fixture} UPDATE `{table}` SET `{column}`=NULL LIMIT 1; ROLLBACK;"
        )
        assert result.returncode != 0, f"{table}.{column} accepted NULL"
        assert any(
            code in result.stderr
            for code in ("ERROR 1048", "ERROR 1644", "ERROR 1265", "ERROR 3819")
        ), (table, column, result.stderr)


def test_every_foreign_key_rejects_missing_parent():
    foreign_keys = rows("""SELECT TABLE_NAME,COLUMN_NAME FROM information_schema.KEY_COLUMN_USAGE
        WHERE TABLE_SCHEMA='finjan_test' AND REFERENCED_TABLE_NAME IS NOT NULL ORDER BY TABLE_NAME,COLUMN_NAME""")
    for table, column in foreign_keys:
        fixture = """START TRANSACTION; SET @cart=(SELECT cart_id FROM carts WHERE customer_id=3);
            INSERT INTO cart_items(cart_id,variant_id,quantity) VALUES(@cart,11,1);
            SET @line=LAST_INSERT_ID(); INSERT INTO cart_item_options VALUES(@line,111);"""
        result = execute(
            f"{fixture} UPDATE `{table}` SET `{column}`=999999999 LIMIT 1; ROLLBACK;"
        )
        assert result.returncode != 0, f"{table}.{column} accepted a missing parent"
        assert any(code in result.stderr for code in ("ERROR 1452", "ERROR 1644")), (
            table,
            column,
            result.stderr,
        )


def test_every_unique_index_rejects_duplicate():
    indexes = rows("""SELECT TABLE_NAME,INDEX_NAME,GROUP_CONCAT(COLUMN_NAME ORDER BY SEQ_IN_INDEX)
        FROM information_schema.STATISTICS WHERE TABLE_SCHEMA='finjan_test' AND NON_UNIQUE=0
        GROUP BY TABLE_NAME,INDEX_NAME ORDER BY TABLE_NAME,INDEX_NAME""")
    primary_keys = {table: key for table, index, key in indexes if index == "PRIMARY"}
    for table, index, key in indexes:
        if key in ("default_group", "pending_item"):
            # Their generated values are exercised by the default-option and reorder tests.
            continue
        columns = key.split(",")
        ordering = ",".join(f"`{column}`" for column in primary_keys[table].split(","))
        descending = ",".join(
            f"`{column}` DESC" for column in primary_keys[table].split(",")
        )
        eligible = " AND ".join(f"`{column}` IS NOT NULL" for column in columns)
        select_columns = ",".join(f"`{column}`" for column in columns)
        variables = ",".join(f"@unique_{i}" for i in range(len(columns)))
        assignments = ",".join(
            f"`{column}`=@unique_{i}" for i, column in enumerate(columns)
        )
        fixture = """START TRANSACTION; SET @cart=(SELECT cart_id FROM carts WHERE customer_id=3);
            INSERT INTO cart_items(cart_id,variant_id,quantity) VALUES(@cart,11,1);
            SET @line=LAST_INSERT_ID(); INSERT INTO cart_item_options VALUES(@line,111),(@line,121);
            INSERT INTO cart_items(cart_id,variant_id,quantity) VALUES(@cart,12,1);"""
        result = execute(f"""{fixture} SELECT {select_columns} INTO {variables} FROM `{table}` WHERE {eligible}
            ORDER BY {ordering} LIMIT 1; UPDATE `{table}` SET {assignments} ORDER BY {descending} LIMIT 1; ROLLBACK;""")
        assert result.returncode != 0, f"{table}.{index} accepted duplicate {key}"
        assert any(
            code in result.stderr for code in ("ERROR 1062", "ERROR 1451", "ERROR 1644")
        ), (table, index, result.stderr)


def customer_fixture(identifier):
    rows(f"""INSERT INTO users(user_id,email,password_hash)
        VALUES({identifier},'test{identifier}@example.test','$argon2id$test');
        INSERT INTO customer_profiles(user_id,first_name,last_name,phone) VALUES({identifier},'Test','Fixture','01000000000');
        INSERT INTO addresses(address_id,customer_id,zone_id,street,building) VALUES({identifier},{identifier},1,'Test','1');""")


def stock_fixture(identifier, quantity):
    rows(f"""INSERT INTO inventory_items(inventory_item_id,supplier_id,name_en,name_ar,unit,item_type)
        VALUES({identifier},8,'Test item {identifier}','اختبار {identifier}','piece','Equipment');
        INSERT INTO products(product_id,category_id,name_en,name_ar,description_en,description_ar,image_path,product_type,is_active)
        VALUES({identifier},8,'Test product {identifier}','اختبار {identifier}','Test','اختبار','test','Equipment',TRUE);
        INSERT INTO product_variants(variant_id,product_id,sku,label_en,label_ar,price)
        VALUES({identifier},{identifier},'TEST-{identifier}','Standard','قياسي',75);
        INSERT INTO recipe_items VALUES({identifier},{identifier},1);""")
    if quantity:
        rows(f"CALL adjust_stock(1,{identifier},{quantity},'Test opening');")


def cart_fixture(customer, variant):
    rows(f"""SET @cart=(SELECT cart_id FROM carts WHERE customer_id={customer});
        INSERT INTO cart_items(cart_id,variant_id,quantity) VALUES(@cart,{variant},1);""")
    return int(scalar(f"SELECT version FROM carts WHERE customer_id={customer}"))


def checkout_sql(
    customer, version, promo="NULL", total=100, approved="TRUE", token=None
):
    return f"CALL checkout({customer},{version},{customer},{promo},'{token or uuid4()}',{total},{approved});"


def state(customer, item):
    return rows(f"""SELECT
        (SELECT COUNT(*) FROM orders WHERE customer_id={customer}),
        (SELECT COUNT(*) FROM payments JOIN orders USING(order_id) WHERE customer_id={customer}),
        (SELECT COUNT(*) FROM promo_redemptions JOIN orders USING(order_id) WHERE customer_id={customer}),
        (SELECT COUNT(*) FROM stock_movements WHERE inventory_item_id={item}),
        (SELECT quantity FROM stock WHERE inventory_item_id={item}),
        (SELECT COUNT(*) FROM cart_items JOIN carts USING(cart_id) WHERE customer_id={customer}),
        (SELECT version FROM carts WHERE customer_id={customer})""")


def test_checkout_rollback_and_replay():
    customer_fixture(1001)
    stock_fixture(1001, 3)
    version = cart_fixture(1001, 1001)
    before = state(1001, 1001)
    for promo, total, approved, failure in [
        ("NULL", 100, "FALSE", "PAYMENT_DECLINED"),
        ("NULL", 99, "TRUE", "PRICE_CHANGED"),
        ("'UNKNOWN'", 100, "TRUE", "PROMO_INVALID"),
        ("'EXPIRED20'", 100, "TRUE", "PROMO_INVALID"),
        ("'COMINGSOON'", 100, "TRUE", "PROMO_INVALID"),
        ("'INACTIVE'", 100, "TRUE", "PROMO_INVALID"),
        ("'EXHAUSTED'", 100, "TRUE", "PROMO_LIMIT"),
        ("'BIGORDER'", 100, "TRUE", "PROMO_MINIMUM"),
    ]:
        reject(checkout_sql(1001, version, promo, total, approved), failure)
        assert state(1001, 1001) == before
    reject(checkout_sql(1001, version - 1), "STALE_CART")
    reject(checkout_sql(1001, version, token="-" * 36), "INVALID_CHECKOUT_TOKEN")
    reject(
        f"CALL checkout(1,{version},1001,NULL,'{uuid4()}',100,TRUE)",
        "CUSTOMER_REQUIRED",
    )
    reject(
        f"CALL checkout(1001,{version},3,NULL,'{uuid4()}',100,TRUE)",
        "DELIVERY_UNAVAILABLE",
    )
    assert state(1001, 1001) == before
    rows("CALL adjust_stock(1,1001,-3,'Test shortage');")
    before = state(1001, 1001)
    reject(checkout_sql(1001, version), "INSUFFICIENT_STOCK")
    assert state(1001, 1001) == before
    rows("CALL adjust_stock(1,1001,3,'Test recovery');")
    # The first ingredient can be deducted before the second one fails.
    rows("""INSERT INTO inventory_items(inventory_item_id,supplier_id,name_en,name_ar,unit,item_type)
        VALUES(3001,8,'Second item','اختبار 3001','piece','Equipment');
        INSERT INTO recipe_items VALUES(1001,3001,1);""")
    before = state(1001, 1001)
    reject(checkout_sql(1001, version), "INSUFFICIENT_STOCK")
    assert state(1001, 1001) == before
    assert scalar("SELECT quantity FROM stock WHERE inventory_item_id=3001") == "0.000"
    assert (
        scalar("SELECT COUNT(*) FROM stock_movements WHERE inventory_item_id=3001")
        == "0"
    )
    rows("DELETE FROM recipe_items WHERE variant_id=1001 AND inventory_item_id=3001;")
    token = uuid4()
    query = checkout_sql(1001, version, "'WELCOME10'", 90, token=token)
    order = scalar(query)
    assert scalar(query) == order
    assert scalar(f"SELECT amount FROM payments WHERE order_id={int(order)}") == "90.00"
    assert scalar("SELECT quantity FROM stock WHERE inventory_item_id=1001") == "2.000"
    rows("UPDATE recipe_items SET required_quantity=2 WHERE variant_id=1001;")
    rows(f"CALL cancel_order(1001,{int(order)}); CALL cancel_order(1001,{int(order)});")
    assert scalar("SELECT quantity FROM stock WHERE inventory_item_id=1001") == "3.000"
    assert (
        scalar(f"SELECT status FROM payments WHERE order_id={int(order)}") == "Refunded"
    )
    assert (
        scalar(
            f"SELECT COUNT(*) FROM stock_movements WHERE order_id={int(order)} AND movement_type='Cancellation'"
        )
        == "1"
    )


def test_last_unit_checkout_race():
    stock_fixture(1002, 1)
    rows("""INSERT INTO products(product_id,category_id,name_en,name_ar,description_en,description_ar,image_path,product_type,is_active)
        VALUES(2002,8,'Shared item','منتج مشترك','Test','اختبار','test','Equipment',TRUE);
        INSERT INTO product_variants(variant_id,product_id,sku,label_en,label_ar,price)
        VALUES(2002,2002,'TEST-2002','Standard','قياسي',75);
        INSERT INTO recipe_items VALUES(2002,1002,1);""")
    customer_fixture(1002)
    customer_fixture(1003)
    versions = [
        cart_fixture(customer, variant)
        for customer, variant in [(1002, 1002), (1003, 2002)]
    ]
    results = race(
        *(
            checkout_sql(customer, version)
            for customer, version in zip((1002, 1003), versions)
        )
    )
    assert sum(result.returncode == 0 for result in results) == 1, [
        r.stderr for r in results
    ]
    assert "INSUFFICIENT_STOCK" in next(r.stderr for r in results if r.returncode)
    assert scalar("SELECT quantity FROM stock WHERE inventory_item_id=1002") == "0.000"
    assert (
        scalar(
            "SELECT COUNT(*) FROM stock_movements WHERE inventory_item_id=1002 AND movement_type='Sale'"
        )
        == "1"
    )


def test_promo_limit_race():
    stock_fixture(1003, 2)
    stock_fixture(1005, 2)
    customer_fixture(1004)
    customer_fixture(1005)
    rows("""INSERT INTO promo_codes(code,discount_type,discount_value,usage_limit,per_user_limit,valid_from,valid_until)
        VALUES('RACE1','Fixed',10,1,1,UTC_TIMESTAMP()-INTERVAL 1 DAY,UTC_TIMESTAMP()+INTERVAL 1 DAY);""")
    versions = [
        cart_fixture(customer, variant)
        for customer, variant in [(1004, 1003), (1005, 1005)]
    ]
    results = race(
        *(
            checkout_sql(customer, version, "'RACE1'", 90)
            for customer, version in zip((1004, 1005), versions)
        )
    )
    assert sum(result.returncode == 0 for result in results) == 1, [
        r.stderr for r in results
    ]
    assert "PROMO_LIMIT" in next(r.stderr for r in results if r.returncode)
    assert (
        scalar("SELECT SUM(quantity) FROM stock WHERE inventory_item_id IN (1003,1005)")
        == "3.000"
    )
    assert scalar("SELECT usage_count FROM v_promo_usage WHERE code='RACE1'") == "1"


def test_duplicate_reorder_and_receipt_race():
    stock_fixture(1004, 0)
    results = race("CALL create_reorder(1,1004,5);", "CALL create_reorder(2,1004,5);")
    assert sum(result.returncode == 0 for result in results) == 1, [
        r.stderr for r in results
    ]
    assert "PENDING_REORDER_EXISTS" in next(r.stderr for r in results if r.returncode)
    supplier_order = int(
        scalar("SELECT supplier_order_id FROM supplier_orders WHERE pending_item=1004")
    )
    results = race(
        f"CALL receive_supplier_order(1,{supplier_order});",
        f"CALL receive_supplier_order(2,{supplier_order});",
    )
    assert all(result.returncode == 0 for result in results), [
        r.stderr for r in results
    ]
    assert scalar("SELECT quantity FROM stock WHERE inventory_item_id=1004") == "5.000"
    assert (
        scalar(
            f"SELECT COUNT(*) FROM stock_movements WHERE supplier_order_id={supplier_order}"
        )
        == "1"
    )


def test_shared_drink_and_bag_recipe():
    customer_fixture(1006)
    version = cart_fixture(1006, 93)
    reject(checkout_sql(1006, version, total=140), "REQUIRED_OPTION")
    cart = int(scalar("SELECT cart_id FROM carts WHERE customer_id=1006"))
    line = int(scalar(f"SELECT cart_item_id FROM cart_items WHERE cart_id={cart}"))
    rows(f"INSERT INTO cart_item_options VALUES({line},912),({line},921),({line},932);")
    assert int(scalar(f"SELECT version FROM carts WHERE cart_id={cart}")) == version + 3
    reject(
        f"INSERT INTO cart_item_options VALUES({line},911)", "DUPLICATE_OPTION_GROUP"
    )
    reject(f"INSERT INTO cart_item_options VALUES({line},111)", "INVALID_OPTION")
    reject(
        f"UPDATE cart_item_options SET option_id=911 WHERE cart_item_id={line} AND option_id=912",
        "REPLACE_CART_OPTION",
    )
    reject(
        f"UPDATE cart_items SET variant_id=91 WHERE cart_item_id={line}",
        "REPLACE_CART_ITEM",
    )
    rows(
        f"UPDATE cart_items SET quantity=2 WHERE cart_item_id={line}; UPDATE cart_items SET quantity=1 WHERE cart_item_id={line};"
    )
    assert int(scalar(f"SELECT version FROM carts WHERE cart_id={cart}")) == version + 5
    rows(
        f"DELETE FROM cart_item_options WHERE cart_item_id={line} AND option_id=921; INSERT INTO cart_item_options VALUES({line},921);"
    )
    assert int(scalar(f"SELECT version FROM carts WHERE cart_id={cart}")) == version + 7
    rows(
        f"INSERT INTO cart_items(cart_id,variant_id,quantity) VALUES({cart},331,1); SET @line=LAST_INSERT_ID(); INSERT INTO cart_item_options VALUES(@line,3341);"
    )
    version = int(scalar(f"SELECT version FROM carts WHERE cart_id={cart}"))
    rows("UPDATE product_options SET is_active=FALSE WHERE option_id=912;")
    reject(checkout_sql(1006, version, total=360), "INVALID_OPTION")
    rows("UPDATE product_options SET is_active=TRUE WHERE option_id=912;")
    rows("UPDATE products SET is_active=FALSE WHERE product_id=9;")
    reject(checkout_sql(1006, version, total=360), "PRODUCT_UNAVAILABLE")
    rows("UPDATE products SET is_active=TRUE WHERE product_id=9;")
    requirements = {
        int(item): Decimal(quantity)
        for item, quantity in rows(
            f"SELECT inventory_item_id,required_quantity FROM v_cart_requirements WHERE cart_id={cart}"
        )
    }
    assert requirements == {
        1: Decimal(277),
        10: Decimal(250),
        13: Decimal(150),
        14: Decimal(30),
        28: Decimal(1),
        29: Decimal(1),
        30: Decimal(1),
        31: Decimal(1),
    }
    before = {
        int(item): Decimal(quantity)
        for item, quantity in rows("SELECT inventory_item_id,quantity FROM stock")
    }
    version = int(scalar(f"SELECT version FROM carts WHERE cart_id={cart}"))
    order = int(scalar(checkout_sql(1006, version, total=360)))
    after = {
        int(item): Decimal(quantity)
        for item, quantity in rows("SELECT inventory_item_id,quantity FROM stock")
    }
    assert all(
        after[item] == before[item] - requirements.get(item, 0) for item in before
    )
    assert (
        scalar(f"SELECT total FROM v_order_totals WHERE order_id={order}") == "360.00"
    )
    assert scalar(f"SELECT COUNT(*) FROM cart_items WHERE cart_id={cart}") == "0"


def test_percentage_promo_and_per_customer_limit():
    customer_fixture(1007)
    stock_fixture(1007, 5)
    rows("UPDATE product_variants SET price=125 WHERE variant_id=1007;")
    orders = []
    for _ in range(3):
        version = cart_fixture(1007, 1007)
        order = int(scalar(checkout_sql(1007, version, "'BREW15'", total=131.25)))
        orders.append(order)
        assert (
            scalar(
                f"SELECT discount_amount FROM promo_redemptions WHERE order_id={order}"
            )
            == "18.75"
        )
    version = cart_fixture(1007, 1007)
    before = state(1007, 1007)
    reject(checkout_sql(1007, version, "'BREW15'", total=131.25), "PROMO_LIMIT")
    assert state(1007, 1007) == before
    rows(f"CALL cancel_order(1007,{orders[0]});")
    assert scalar("SELECT usage_count FROM v_promo_usage WHERE code='BREW15'") == "2"
    order = int(scalar(checkout_sql(1007, version, "'BREW15'", total=131.25)))
    assert scalar(f"SELECT status FROM payments WHERE order_id={order}") == "Paid"
    assert scalar("SELECT usage_count FROM v_promo_usage WHERE code='BREW15'") == "3"


def test_supplier_cancel_and_stock_audit():
    stock_fixture(1008, 0)
    supplier_order = int(scalar("CALL create_reorder(1,1008,3)"))
    rows(f"CALL cancel_supplier_order(1,{supplier_order});")
    assert (
        scalar(
            f"SELECT status FROM supplier_orders WHERE supplier_order_id={supplier_order}"
        )
        == "Cancelled"
    )
    assert (
        scalar(
            f"SELECT COUNT(*) FROM stock_movements WHERE supplier_order_id={supplier_order}"
        )
        == "0"
    )
    reject(f"CALL receive_supplier_order(1,{supplier_order})", "INVALID_SUPPLIER_ORDER")
    reorder = int(scalar("CALL create_reorder(1,1008,3)"))
    rows(f"CALL receive_supplier_order(1,{reorder});")
    assert scalar("SELECT quantity FROM stock WHERE inventory_item_id=1008") == "3.000"
    rows("CALL adjust_stock(1,1008,-3,'Threshold crossing');")
    assert scalar("SELECT quantity FROM stock WHERE inventory_item_id=1008") == "0.000"
    assert (
        scalar(
            "SELECT COUNT(*) FROM audit_log WHERE entity_type='stock' AND entity_id=1008 AND action='low_stock'"
        )
        == "1"
    )
    assert (
        scalar(
            "SELECT COUNT(*) FROM audit_log WHERE entity_type='stock' AND entity_id=1008 AND action='stock_recovered'"
        )
        == "1"
    )

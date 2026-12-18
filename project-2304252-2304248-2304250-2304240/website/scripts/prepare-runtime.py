"""Generate private local credentials and a DBA SQL script. Run once before app startup."""
from pathlib import Path
from secrets import token_hex
from dotenv import dotenv_values

root = Path(__file__).resolve().parent.parent
environment = root / ".env"
values = dotenv_values(environment)
for key in ("MYSQL_PASSWORD", "MYSQL_TEST_PASSWORD", "FINJAN_SECRET_KEY"):
    if not values.get(key) or values[key].startswith("replace-"):
        values[key] = token_hex(32)
values.update(MYSQL_HOST="127.0.0.1", MYSQL_PORT="3306", MYSQL_DATABASE="finjan",
              MYSQL_TEST_DATABASE="finjan_test", MYSQL_USER="finjan_app",
              MYSQL_TEST_USER="finjan_test_app", FINJAN_LOCAL_HTTP="1")
# Generated passwords are hexadecimal. Existing passwords are safely SQL-quoted.
def literal(value):
    return "'" + value.replace("'", "''").replace("\\", "\\\\") + "'"

statements = []
for schema,user,password_key in (("finjan","finjan_app","MYSQL_PASSWORD"),
                                ("finjan_test","finjan_test_app","MYSQL_TEST_PASSWORD")):
    account = f"'{user}'@'localhost'"
    statements.append(f"CREATE USER IF NOT EXISTS {account} IDENTIFIED BY {literal(values[password_key])};")
    for relation in ("users", "customer_profiles", "delivery_zones", "addresses", "categories", "products",
                     "product_variants", "option_groups", "product_options", "suppliers", "inventory_items",
                     "stock", "recipe_items", "option_recipe_items", "supplier_orders", "carts", "cart_items",
                     "cart_item_options", "orders", "order_items", "order_item_options", "payments", "promo_codes",
                     "promo_redemptions", "stock_movements", "v_product_availability", "v_cart_requirements",
                     "v_order_totals", "v_successful_sales", "v_best_seller_lines", "v_pending_supplier_orders",
                     "v_inventory_history"):
        statements.append(f"GRANT SELECT ON `{schema}`.`{relation}` TO {account};")
    for table in ("customer_profiles","addresses","categories","products","product_variants",
                  "option_groups","product_options","suppliers","inventory_items","promo_codes","delivery_zones"):
        statements.append(f"GRANT INSERT, UPDATE ON `{schema}`.`{table}` TO {account};")
    for table in ("cart_items","cart_item_options","recipe_items","option_recipe_items"):
        statements.append(f"GRANT INSERT, UPDATE, DELETE ON `{schema}`.`{table}` TO {account};")
    statements.extend([
        f"GRANT INSERT (email,password_hash,preferred_locale), UPDATE (email,password_hash,preferred_locale,failed_logins,locked_until) ON `{schema}`.users TO {account};",
        f"GRANT DELETE ON `{schema}`.addresses TO {account};",
        f"GRANT UPDATE (updated_at) ON `{schema}`.carts TO {account};",
        f"GRANT UPDATE (reorder_threshold) ON `{schema}`.stock TO {account};",
    ])
    for procedure in ("checkout","cancel_order","update_order_status","adjust_stock","create_reorder",
                      "receive_supplier_order","cancel_supplier_order"):
        statements.append(f"GRANT EXECUTE ON PROCEDURE `{schema}`.`{procedure}` TO {account};")
environment.write_text("".join(f"{k}={v}\n" for k,v in values.items()),encoding="utf-8")
private=root/"instance"
private.mkdir(exist_ok=True)
(private/"runtime-grants.sql").write_text("\n".join(statements)+"\n",encoding="utf-8")
print("Generated local .env and instance/runtime-grants.sql. Execute the SQL once as the local database administrator.")

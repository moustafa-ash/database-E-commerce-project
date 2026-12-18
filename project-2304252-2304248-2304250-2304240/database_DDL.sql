-- Finjan | MySQL 8.4, InnoDB. Load into a new, empty database.
-- Use the guarded rebuild script to recreate only an explicitly named project schema.
SET NAMES utf8mb4 COLLATE utf8mb4_0900_ai_ci;
SET time_zone = '+00:00';
SET SESSION sql_mode = 'STRICT_TRANS_TABLES,NO_ZERO_DATE,NO_ZERO_IN_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION';
SET SESSION default_storage_engine = InnoDB;

CREATE TABLE users (
    user_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(254) NOT NULL UNIQUE CHECK (CAST(email AS BINARY) = CAST(LOWER(TRIM(email)) AS BINARY) AND CHAR_LENGTH(email) > 3),
    password_hash VARCHAR(255) NOT NULL CHECK (password_hash LIKE '$argon2id$%'),
    role ENUM('Admin','Customer') NOT NULL DEFAULT 'Customer',
    preferred_locale ENUM('en','ar') NOT NULL DEFAULT 'en',
    is_active BOOLEAN NOT NULL DEFAULT TRUE CHECK (is_active IN (0,1)),
    failed_logins INT UNSIGNED NOT NULL DEFAULT 0,
    locked_until DATETIME(6),
    session_version INT UNSIGNED NOT NULL DEFAULT 0,
    created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6)
);
CREATE TABLE customer_profiles (
    user_id BIGINT UNSIGNED PRIMARY KEY,
    first_name VARCHAR(80) NOT NULL CHECK (CHAR_LENGTH(TRIM(first_name)) > 0),
    last_name VARCHAR(80) NOT NULL CHECK (CHAR_LENGTH(TRIM(last_name)) > 0),
    phone VARCHAR(30) NOT NULL CHECK (CHAR_LENGTH(TRIM(phone)) > 0),
    created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);
CREATE TABLE delivery_zones (
    zone_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name_en VARCHAR(100) NOT NULL UNIQUE CHECK (CHAR_LENGTH(TRIM(name_en)) > 0),
    name_ar VARCHAR(100) NOT NULL UNIQUE CHECK (CHAR_LENGTH(TRIM(name_ar)) > 0),
    fee DECIMAL(10,2) NOT NULL CHECK (fee >= 0),
    min_minutes SMALLINT UNSIGNED NOT NULL CHECK (min_minutes > 0),
    max_minutes SMALLINT UNSIGNED NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE CHECK (is_active IN (0,1)),
    created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
    CHECK (max_minutes >= min_minutes)
);
CREATE TABLE addresses (
    address_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    customer_id BIGINT UNSIGNED NOT NULL,
    zone_id BIGINT UNSIGNED NOT NULL,
    street VARCHAR(200) NOT NULL CHECK (CHAR_LENGTH(TRIM(street)) > 0),
    building VARCHAR(50) NOT NULL CHECK (CHAR_LENGTH(TRIM(building)) > 0),
    apartment VARCHAR(50),
    instructions VARCHAR(500),
    created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
    FOREIGN KEY (customer_id) REFERENCES customer_profiles(user_id),
    FOREIGN KEY (zone_id) REFERENCES delivery_zones(zone_id)
);
CREATE TABLE categories (
    category_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name_en VARCHAR(100) NOT NULL UNIQUE CHECK (CHAR_LENGTH(TRIM(name_en)) > 0),
    name_ar VARCHAR(100) NOT NULL UNIQUE CHECK (CHAR_LENGTH(TRIM(name_ar)) > 0),
    image_path VARCHAR(255),
    created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6)
);
CREATE TABLE products (
    product_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    category_id BIGINT UNSIGNED NOT NULL,
    name_en VARCHAR(150) NOT NULL CHECK (CHAR_LENGTH(TRIM(name_en)) > 0),
    name_ar VARCHAR(150) NOT NULL CHECK (CHAR_LENGTH(TRIM(name_ar)) > 0),
    description_en TEXT NOT NULL,
    description_ar TEXT NOT NULL,
    image_path VARCHAR(255) NOT NULL CHECK (CHAR_LENGTH(TRIM(image_path)) > 0),
    product_type ENUM('Drink','Beans','Equipment') NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT FALSE CHECK (is_active IN (0,1)),
    created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
    FOREIGN KEY (category_id) REFERENCES categories(category_id),
    INDEX ix_products_catalog (category_id,is_active,product_id)
);
CREATE TABLE product_variants (
    variant_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    product_id BIGINT UNSIGNED NOT NULL,
    sku VARCHAR(60) NOT NULL UNIQUE CHECK (CHAR_LENGTH(TRIM(sku)) > 0),
    label_en VARCHAR(100) NOT NULL CHECK (CHAR_LENGTH(TRIM(label_en)) > 0),
    label_ar VARCHAR(100) NOT NULL CHECK (CHAR_LENGTH(TRIM(label_ar)) > 0),
    price DECIMAL(10,2) NOT NULL CHECK (price > 0),
    is_active BOOLEAN NOT NULL DEFAULT TRUE CHECK (is_active IN (0,1)),
    created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
    FOREIGN KEY (product_id) REFERENCES products(product_id),
    INDEX ix_variants_catalog (product_id,is_active,price,variant_id)
);
CREATE TABLE option_groups (
    group_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    product_id BIGINT UNSIGNED NOT NULL,
    name_en VARCHAR(100) NOT NULL CHECK (CHAR_LENGTH(TRIM(name_en)) > 0),
    name_ar VARCHAR(100) NOT NULL CHECK (CHAR_LENGTH(TRIM(name_ar)) > 0),
    is_required BOOLEAN NOT NULL DEFAULT TRUE CHECK (is_required IN (0,1)),
    created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
    FOREIGN KEY (product_id) REFERENCES products(product_id),
    UNIQUE (product_id,name_en),
    UNIQUE (product_id,name_ar)
);
CREATE TABLE product_options (
    option_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    group_id BIGINT UNSIGNED NOT NULL,
    name_en VARCHAR(100) NOT NULL CHECK (CHAR_LENGTH(TRIM(name_en)) > 0),
    name_ar VARCHAR(100) NOT NULL CHECK (CHAR_LENGTH(TRIM(name_ar)) > 0),
    price_delta DECIMAL(10,2) NOT NULL DEFAULT 0 CHECK (price_delta >= 0),
    is_default BOOLEAN NOT NULL DEFAULT FALSE CHECK (is_default IN (0,1)),
    is_active BOOLEAN NOT NULL DEFAULT TRUE CHECK (is_active IN (0,1)),
    default_group BIGINT UNSIGNED GENERATED ALWAYS AS (IF(is_default,group_id,NULL)) STORED UNIQUE,
    created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
    FOREIGN KEY (group_id) REFERENCES option_groups(group_id),
    UNIQUE (group_id,name_en),
    UNIQUE (group_id,name_ar),
    CHECK (is_default = FALSE OR is_active = TRUE)
);
CREATE TABLE suppliers (
    supplier_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(150) NOT NULL CHECK (CHAR_LENGTH(TRIM(name)) > 0),
    email VARCHAR(254) NOT NULL UNIQUE,
    phone VARCHAR(30) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE CHECK (is_active IN (0,1)),
    created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6)
);
CREATE TABLE inventory_items (
    inventory_item_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    supplier_id BIGINT UNSIGNED NOT NULL,
    name_en VARCHAR(150) NOT NULL UNIQUE CHECK (CHAR_LENGTH(TRIM(name_en)) > 0),
    name_ar VARCHAR(150) NOT NULL UNIQUE CHECK (CHAR_LENGTH(TRIM(name_ar)) > 0),
    unit ENUM('g','ml','piece') NOT NULL,
    item_type ENUM('Ingredient','Packaging','Equipment') NOT NULL,
    created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
    FOREIGN KEY (supplier_id) REFERENCES suppliers(supplier_id)
);
CREATE TABLE stock (
    inventory_item_id BIGINT UNSIGNED PRIMARY KEY,
    quantity DECIMAL(12,3) NOT NULL DEFAULT 0 CHECK (quantity >= 0),
    reorder_threshold DECIMAL(12,3) NOT NULL DEFAULT 0 CHECK (reorder_threshold >= 0),
    updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
    FOREIGN KEY (inventory_item_id) REFERENCES inventory_items(inventory_item_id)
);
CREATE TABLE recipe_items (
    variant_id BIGINT UNSIGNED NOT NULL,
    inventory_item_id BIGINT UNSIGNED NOT NULL,
    required_quantity DECIMAL(12,3) NOT NULL CHECK (required_quantity > 0),
    PRIMARY KEY (variant_id,inventory_item_id),
    FOREIGN KEY (variant_id) REFERENCES product_variants(variant_id),
    FOREIGN KEY (inventory_item_id) REFERENCES inventory_items(inventory_item_id)
);
CREATE TABLE option_recipe_items (
    variant_id BIGINT UNSIGNED NOT NULL,
    option_id BIGINT UNSIGNED NOT NULL,
    inventory_item_id BIGINT UNSIGNED NOT NULL,
    required_quantity DECIMAL(12,3) NOT NULL CHECK (required_quantity > 0),
    PRIMARY KEY (variant_id,option_id,inventory_item_id),
    FOREIGN KEY (variant_id) REFERENCES product_variants(variant_id),
    FOREIGN KEY (option_id) REFERENCES product_options(option_id),
    FOREIGN KEY (inventory_item_id) REFERENCES inventory_items(inventory_item_id)
);
CREATE TABLE supplier_orders (
    supplier_order_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    supplier_id BIGINT UNSIGNED NOT NULL,
    inventory_item_id BIGINT UNSIGNED NOT NULL,
    quantity DECIMAL(12,3) NOT NULL CHECK (quantity > 0),
    status ENUM('Pending','Received','Cancelled') NOT NULL DEFAULT 'Pending',
    created_by BIGINT UNSIGNED NOT NULL,
    received_at DATETIME(6),
    pending_item BIGINT UNSIGNED GENERATED ALWAYS AS (IF(status='Pending',inventory_item_id,NULL)) STORED UNIQUE,
    created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
    FOREIGN KEY (supplier_id) REFERENCES suppliers(supplier_id),
    FOREIGN KEY (inventory_item_id) REFERENCES inventory_items(inventory_item_id),
    FOREIGN KEY (created_by) REFERENCES users(user_id),
    CHECK ((status='Received') = (received_at IS NOT NULL)),
    INDEX ix_supplier_orders_status (status,created_at)
);
CREATE TABLE carts (
    cart_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    customer_id BIGINT UNSIGNED NOT NULL UNIQUE,
    version BIGINT UNSIGNED NOT NULL DEFAULT 0,
    updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
    FOREIGN KEY (customer_id) REFERENCES customer_profiles(user_id)
);
CREATE TABLE cart_items (
    cart_item_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    cart_id BIGINT UNSIGNED NOT NULL,
    variant_id BIGINT UNSIGNED NOT NULL,
    quantity SMALLINT UNSIGNED NOT NULL CHECK (quantity BETWEEN 1 AND 99),
    notes VARCHAR(500),
    FOREIGN KEY (cart_id) REFERENCES carts(cart_id),
    FOREIGN KEY (variant_id) REFERENCES product_variants(variant_id)
);
CREATE TABLE cart_item_options (
    cart_item_id BIGINT UNSIGNED NOT NULL,
    option_id BIGINT UNSIGNED NOT NULL,
    PRIMARY KEY (cart_item_id,option_id),
    FOREIGN KEY (cart_item_id) REFERENCES cart_items(cart_item_id) ON DELETE CASCADE,
    FOREIGN KEY (option_id) REFERENCES product_options(option_id)
);
CREATE TABLE orders (
    order_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    customer_id BIGINT UNSIGNED NOT NULL,
    zone_id BIGINT UNSIGNED NOT NULL,
    zone_name_en VARCHAR(100) NOT NULL,
    zone_name_ar VARCHAR(100) NOT NULL,
    delivery_fee DECIMAL(10,2) NOT NULL CHECK (delivery_fee >= 0),
    street VARCHAR(200) NOT NULL,
    building VARCHAR(50) NOT NULL,
    apartment VARCHAR(50),
    phone VARCHAR(30) NOT NULL,
    instructions VARCHAR(500),
    checkout_token CHAR(36) CHARACTER SET ascii COLLATE ascii_bin NOT NULL UNIQUE,
    status ENUM('Building','Placed','Preparing','Ready','Out for Delivery','Delivered','Cancelled') NOT NULL DEFAULT 'Building',
    placed_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
    FOREIGN KEY (customer_id) REFERENCES customer_profiles(user_id),
    FOREIGN KEY (zone_id) REFERENCES delivery_zones(zone_id),
    INDEX ix_orders_customer_date (customer_id,placed_at),
    INDEX ix_orders_status_date (status,placed_at)
);
CREATE TABLE order_items (
    order_item_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    order_id BIGINT UNSIGNED NOT NULL,
    variant_id BIGINT UNSIGNED NOT NULL,
    quantity SMALLINT UNSIGNED NOT NULL CHECK (quantity BETWEEN 1 AND 99),
    unit_price DECIMAL(10,2) NOT NULL CHECK (unit_price > 0),
    product_name_en VARCHAR(150) NOT NULL,
    product_name_ar VARCHAR(150) NOT NULL,
    variant_name_en VARCHAR(100) NOT NULL,
    variant_name_ar VARCHAR(100) NOT NULL,
    notes VARCHAR(500),
    FOREIGN KEY (order_id) REFERENCES orders(order_id),
    FOREIGN KEY (variant_id) REFERENCES product_variants(variant_id)
);
CREATE TABLE order_item_options (
    order_item_id BIGINT UNSIGNED NOT NULL,
    option_id BIGINT UNSIGNED NOT NULL,
    name_en VARCHAR(100) NOT NULL,
    name_ar VARCHAR(100) NOT NULL,
    price_delta DECIMAL(10,2) NOT NULL CHECK (price_delta >= 0),
    PRIMARY KEY (order_item_id,option_id),
    FOREIGN KEY (order_item_id) REFERENCES order_items(order_item_id),
    FOREIGN KEY (option_id) REFERENCES product_options(option_id)
);
CREATE TABLE payments (
    payment_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    order_id BIGINT UNSIGNED NOT NULL UNIQUE,
    amount DECIMAL(10,2) NOT NULL CHECK (amount >= 0),
    reference CHAR(36) CHARACTER SET ascii COLLATE ascii_bin NOT NULL UNIQUE,
    status ENUM('Paid','Refunded') NOT NULL DEFAULT 'Paid',
    paid_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    refunded_at DATETIME(6),
    FOREIGN KEY (order_id) REFERENCES orders(order_id),
    CHECK ((status='Refunded') = (refunded_at IS NOT NULL))
);
CREATE TABLE promo_codes (
    promo_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    code VARCHAR(40) NOT NULL UNIQUE CHECK (CHAR_LENGTH(TRIM(code)) > 0),
    discount_type ENUM('Percentage','Fixed') NOT NULL,
    discount_value DECIMAL(10,2) NOT NULL CHECK (discount_value > 0),
    minimum_amount DECIMAL(10,2) NOT NULL DEFAULT 0 CHECK (minimum_amount >= 0),
    usage_limit INT UNSIGNED NOT NULL CHECK (usage_limit > 0),
    per_user_limit INT UNSIGNED NOT NULL,
    valid_from DATETIME(6) NOT NULL,
    valid_until DATETIME(6) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE CHECK (is_active IN (0,1)),
    created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
    CHECK (discount_type <> 'Percentage' OR discount_value <= 100),
    CHECK (per_user_limit BETWEEN 1 AND usage_limit),
    CHECK (valid_until > valid_from)
);
CREATE TABLE promo_redemptions (
    order_id BIGINT UNSIGNED PRIMARY KEY,
    promo_id BIGINT UNSIGNED NOT NULL,
    discount_amount DECIMAL(10,2) NOT NULL CHECK (discount_amount >= 0),
    redeemed_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    FOREIGN KEY (order_id) REFERENCES orders(order_id),
    FOREIGN KEY (promo_id) REFERENCES promo_codes(promo_id),
    INDEX ix_redemptions_promo_date (promo_id,redeemed_at)
);
CREATE TABLE stock_movements (
    movement_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    inventory_item_id BIGINT UNSIGNED NOT NULL,
    quantity_change DECIMAL(12,3) NOT NULL CHECK (quantity_change <> 0),
    movement_type ENUM('Adjustment','Sale','Cancellation','Receipt') NOT NULL,
    order_id BIGINT UNSIGNED,
    supplier_order_id BIGINT UNSIGNED,
    actor_id BIGINT UNSIGNED NOT NULL,
    reason VARCHAR(255) NOT NULL CHECK (CHAR_LENGTH(TRIM(reason)) > 0),
    created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    FOREIGN KEY (inventory_item_id) REFERENCES inventory_items(inventory_item_id),
    FOREIGN KEY (order_id) REFERENCES orders(order_id),
    FOREIGN KEY (supplier_order_id) REFERENCES supplier_orders(supplier_order_id),
    FOREIGN KEY (actor_id) REFERENCES users(user_id),
    UNIQUE (order_id,inventory_item_id,movement_type),
    UNIQUE (supplier_order_id),
    CHECK (
      (movement_type='Adjustment' AND order_id IS NULL AND supplier_order_id IS NULL) OR
      (movement_type='Sale' AND order_id IS NOT NULL AND supplier_order_id IS NULL AND quantity_change<0) OR
      (movement_type='Cancellation' AND order_id IS NOT NULL AND supplier_order_id IS NULL AND quantity_change>0) OR
      (movement_type='Receipt' AND supplier_order_id IS NOT NULL AND order_id IS NULL AND quantity_change>0)
    ),
    INDEX ix_movements_item_time (inventory_item_id,created_at)
);
CREATE TABLE audit_log (
    audit_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    actor_id BIGINT UNSIGNED,
    action VARCHAR(60) NOT NULL,
    entity_type VARCHAR(60) NOT NULL,
    entity_id BIGINT UNSIGNED NOT NULL,
    old_values JSON,
    new_values JSON,
    created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    FOREIGN KEY (actor_id) REFERENCES users(user_id)
);

-- Views expose only committed customer orders to public/report queries.
CREATE VIEW v_order_line_totals AS
SELECT i.order_item_id,i.order_id,i.variant_id,i.quantity,
       i.unit_price+COALESCE(x.extras,0) AS unit_total,
       i.quantity*(i.unit_price+COALESCE(x.extras,0)) AS line_total
FROM order_items i
LEFT JOIN (SELECT order_item_id,SUM(price_delta) extras FROM order_item_options GROUP BY order_item_id) x
ON x.order_item_id=i.order_item_id;
CREATE VIEW v_order_totals AS
SELECT o.order_id,o.customer_id,o.status,o.placed_at,
       COALESCE(i.subtotal,0) AS subtotal,COALESCE(r.discount_amount,0) AS discount,
       o.delivery_fee,COALESCE(i.subtotal,0)-COALESCE(r.discount_amount,0)+o.delivery_fee AS total
FROM orders o
LEFT JOIN (SELECT order_id,SUM(line_total) subtotal FROM v_order_line_totals GROUP BY order_id) i USING(order_id)
LEFT JOIN promo_redemptions r USING(order_id);
CREATE VIEW v_variant_requirements AS
SELECT variant_id,inventory_item_id,required_quantity FROM recipe_items;
CREATE VIEW v_cart_requirements AS
SELECT cart_id,inventory_item_id,SUM(needed) required_quantity
FROM (
    SELECT c.cart_id,r.inventory_item_id,r.required_quantity*c.quantity AS needed
    FROM cart_items c JOIN recipe_items r USING(variant_id)
    UNION ALL
    SELECT c.cart_id,r.inventory_item_id,r.required_quantity*c.quantity
    FROM cart_items c JOIN cart_item_options o USING(cart_item_id)
    JOIN option_recipe_items r ON r.option_id=o.option_id AND r.variant_id=c.variant_id
) requirements GROUP BY cart_id,inventory_item_id;
CREATE VIEW v_default_variant_requirements AS
SELECT variant_id,inventory_item_id,SUM(required_quantity) required_quantity
FROM (
    SELECT variant_id,inventory_item_id,required_quantity FROM recipe_items
    UNION ALL
    SELECT r.variant_id,r.inventory_item_id,r.required_quantity
    FROM option_recipe_items r JOIN product_options o USING(option_id) WHERE o.is_default AND o.is_active
) x GROUP BY variant_id,inventory_item_id;
CREATE VIEW v_product_availability AS
SELECT v.variant_id,v.product_id,v.price,
       COALESCE(MIN(FLOOR(s.quantity/r.required_quantity)),0) default_available_units,
       CASE WHEN NOT p.is_active OR NOT v.is_active OR COUNT(r.inventory_item_id)=0 OR
                 COALESCE(MIN(FLOOR(s.quantity/r.required_quantity)),0)=0 THEN 'Out of stock'
            WHEN SUM(s.quantity<=s.reorder_threshold)>0 THEN 'Low stock' ELSE 'In stock' END default_availability
FROM product_variants v JOIN products p USING(product_id)
LEFT JOIN v_default_variant_requirements r USING(variant_id)
LEFT JOIN stock s USING(inventory_item_id)
GROUP BY v.variant_id,v.product_id,v.price,p.is_active,v.is_active;
CREATE VIEW v_low_stock AS
SELECT i.inventory_item_id,i.name_en,i.name_ar,i.unit,s.quantity,s.reorder_threshold,i.supplier_id,
       so.supplier_order_id pending_order_id
FROM stock s JOIN inventory_items i USING(inventory_item_id)
LEFT JOIN supplier_orders so ON so.pending_item=i.inventory_item_id
WHERE s.quantity<=s.reorder_threshold;
CREATE VIEW v_successful_sales AS
SELECT t.* FROM v_order_totals t JOIN payments p USING(order_id)
WHERE p.status='Paid' AND t.status NOT IN ('Building','Cancelled');
CREATE VIEW v_sales_daily AS
SELECT DATE(placed_at) sale_date,COUNT(*) order_count,SUM(subtotal) gross_sales,
       SUM(discount) discounts,SUM(delivery_fee) delivery_revenue,SUM(total) net_sales
FROM v_successful_sales GROUP BY DATE(placed_at);
CREATE VIEW v_sales_monthly AS
SELECT DATE_FORMAT(placed_at,'%Y-%m') sale_month,COUNT(*) order_count,SUM(subtotal) gross_sales,
       SUM(discount) discounts,SUM(delivery_fee) delivery_revenue,SUM(total) net_sales
FROM v_successful_sales GROUP BY DATE_FORMAT(placed_at,'%Y-%m');
CREATE VIEW v_top_customers AS
SELECT customer_id,COUNT(*) order_count,SUM(total) total_spend FROM v_successful_sales GROUP BY customer_id;
CREATE VIEW v_best_seller_lines AS
SELECT p.product_id,p.category_id,l.variant_id,s.placed_at,l.quantity,l.line_total
FROM v_order_line_totals l JOIN v_successful_sales s USING(order_id)
JOIN product_variants v USING(variant_id) JOIN products p USING(product_id);
CREATE VIEW v_best_sellers AS
SELECT product_id,SUM(quantity) units_sold,SUM(line_total) gross_revenue
FROM v_best_seller_lines GROUP BY product_id;
CREATE VIEW v_pending_supplier_orders AS
SELECT so.*,i.name_en,i.name_ar,i.unit,s.name supplier_name
FROM supplier_orders so JOIN inventory_items i USING(inventory_item_id)
JOIN suppliers s ON s.supplier_id=so.supplier_id WHERE so.status='Pending';
CREATE VIEW v_promo_usage AS
SELECT c.promo_id,c.code,c.usage_limit,COUNT(CASE WHEN o.status NOT IN ('Cancelled','Building') THEN r.order_id END) usage_count,
       COALESCE(SUM(CASE WHEN o.status NOT IN ('Cancelled','Building') THEN r.discount_amount END),0) total_discount,
       GREATEST(0,c.usage_limit-COUNT(CASE WHEN o.status NOT IN ('Cancelled','Building') THEN r.order_id END)) remaining_usage
FROM promo_codes c LEFT JOIN promo_redemptions r USING(promo_id)
LEFT JOIN orders o USING(order_id) GROUP BY c.promo_id,c.code,c.usage_limit;
CREATE VIEW v_inventory_history AS
SELECT m.*,i.name_en,i.name_ar,i.unit FROM stock_movements m JOIN inventory_items i USING(inventory_item_id);

DELIMITER $$
CREATE PROCEDURE require_admin(IN p_actor BIGINT UNSIGNED)
BEGIN
    IF NOT EXISTS(SELECT 1 FROM users WHERE user_id=p_actor AND role='Admin' AND is_active) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='ADMIN_REQUIRED';
    END IF;
END$$
CREATE PROCEDURE require_customer(IN p_actor BIGINT UNSIGNED)
BEGIN
    IF NOT EXISTS(SELECT 1 FROM customer_profiles c JOIN users u USING(user_id)
                  WHERE c.user_id=p_actor AND u.role='Customer' AND u.is_active) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='CUSTOMER_REQUIRED';
    END IF;
END$$
CREATE PROCEDURE check_measure(IN p_item BIGINT UNSIGNED, IN p_qty DECIMAL(12,3))
BEGIN
    IF p_qty IS NULL OR (EXISTS(SELECT 1 FROM inventory_items WHERE inventory_item_id=p_item AND unit='piece')
                        AND p_qty<>TRUNCATE(p_qty,0)) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='INVALID_MEASUREMENT';
    END IF;
END$$
CREATE PROCEDURE check_option(IN p_variant BIGINT UNSIGNED, IN p_option BIGINT UNSIGNED)
BEGIN
    IF NOT EXISTS(SELECT 1 FROM product_variants v JOIN option_groups g USING(product_id)
                  JOIN product_options o USING(group_id)
                  WHERE v.variant_id=p_variant AND o.option_id=p_option AND o.is_active) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='INVALID_OPTION';
    END IF;
END$$
-- The product is the parent mutex for every mutable catalog/recipe row.
CREATE PROCEDURE lock_catalog_product(IN p_product BIGINT UNSIGNED)
BEGIN
    DECLARE v_product BIGINT UNSIGNED;
    SELECT product_id INTO v_product FROM products WHERE product_id=p_product FOR UPDATE;
    IF v_product IS NULL THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='PRODUCT_MISSING'; END IF;
END$$
CREATE PROCEDURE lock_variant_product(IN p_variant BIGINT UNSIGNED)
BEGIN
    DECLARE v_product BIGINT UNSIGNED;
    SELECT product_id INTO v_product FROM product_variants WHERE variant_id=p_variant;
    CALL lock_catalog_product(v_product);
END$$
CREATE PROCEDURE lock_option_group_product(IN p_group BIGINT UNSIGNED)
BEGIN
    DECLARE v_product BIGINT UNSIGNED;
    SELECT product_id INTO v_product FROM option_groups WHERE group_id=p_group;
    CALL lock_catalog_product(v_product);
END$$
CREATE TRIGGER users_bu BEFORE UPDATE ON users FOR EACH ROW
BEGIN
    IF NEW.role<>OLD.role THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='ROLE_IMMUTABLE'; END IF;
    IF NEW.password_hash<>OLD.password_hash OR NEW.is_active<>OLD.is_active THEN
        SET NEW.session_version=OLD.session_version+1;
    END IF;
END$$
CREATE TRIGGER users_au AFTER UPDATE ON users FOR EACH ROW
BEGIN
    IF NEW.email<>OLD.email OR NEW.password_hash<>OLD.password_hash OR NEW.is_active<>OLD.is_active THEN
        INSERT INTO audit_log(actor_id,action,entity_type,entity_id,old_values,new_values)
        VALUES(@finjan_actor,'account_update','user',NEW.user_id,JSON_OBJECT('active',OLD.is_active),
               JSON_OBJECT('active',NEW.is_active,'password_changed',NEW.password_hash<>OLD.password_hash));
    END IF;
END$$
CREATE TRIGGER customer_profiles_bi BEFORE INSERT ON customer_profiles FOR EACH ROW
BEGIN
    IF NOT EXISTS(SELECT 1 FROM users WHERE user_id=NEW.user_id AND role='Customer') THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='CUSTOMER_REQUIRED';
    END IF;
END$$
CREATE TRIGGER customer_profiles_bu BEFORE UPDATE ON customer_profiles FOR EACH ROW
BEGIN
    IF NEW.user_id<>OLD.user_id THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='IDENTITY_IMMUTABLE'; END IF;
END$$
CREATE TRIGGER customer_profiles_ai AFTER INSERT ON customer_profiles FOR EACH ROW
    INSERT INTO carts(customer_id) VALUES(NEW.user_id)$$
CREATE TRIGGER inventory_items_ai AFTER INSERT ON inventory_items FOR EACH ROW
    INSERT INTO stock(inventory_item_id) VALUES(NEW.inventory_item_id)$$
CREATE TRIGGER inventory_items_bu BEFORE UPDATE ON inventory_items FOR EACH ROW
BEGIN
    IF NEW.unit<>OLD.unit OR NEW.inventory_item_id<>OLD.inventory_item_id THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='INVENTORY_UNIT_IMMUTABLE';
    END IF;
END$$
CREATE TRIGGER stock_bi BEFORE INSERT ON stock FOR EACH ROW
BEGIN
    CALL check_measure(NEW.inventory_item_id,NEW.quantity);
    CALL check_measure(NEW.inventory_item_id,NEW.reorder_threshold);
    IF NEW.quantity<>0 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='INITIAL_STOCK_REQUIRES_MOVEMENT'; END IF;
END$$
CREATE TRIGGER stock_bu BEFORE UPDATE ON stock FOR EACH ROW
BEGIN
    IF NEW.inventory_item_id<>OLD.inventory_item_id OR NEW.quantity<0 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='INVALID_STOCK';
    END IF;
    CALL check_measure(NEW.inventory_item_id,NEW.quantity);
    CALL check_measure(NEW.inventory_item_id,NEW.reorder_threshold);
END$$
CREATE TRIGGER stock_au AFTER UPDATE ON stock FOR EACH ROW
BEGIN
    IF OLD.quantity<>NEW.quantity OR OLD.reorder_threshold<>NEW.reorder_threshold THEN
        INSERT INTO audit_log(actor_id,action,entity_type,entity_id,old_values,new_values)
        VALUES(@finjan_actor,
               CASE WHEN OLD.quantity>OLD.reorder_threshold AND NEW.quantity<=NEW.reorder_threshold THEN 'low_stock'
                    WHEN OLD.quantity<=OLD.reorder_threshold AND NEW.quantity>NEW.reorder_threshold THEN 'stock_recovered'
                    ELSE 'stock_update' END,'stock',NEW.inventory_item_id,
               JSON_OBJECT('quantity',OLD.quantity,'threshold',OLD.reorder_threshold),
               JSON_OBJECT('quantity',NEW.quantity,'threshold',NEW.reorder_threshold));
    END IF;
END$$
CREATE TRIGGER recipe_items_bi BEFORE INSERT ON recipe_items FOR EACH ROW
BEGIN
    CALL lock_variant_product(NEW.variant_id);
    CALL check_measure(NEW.inventory_item_id,NEW.required_quantity);
END$$
CREATE TRIGGER recipe_items_bu BEFORE UPDATE ON recipe_items FOR EACH ROW
BEGIN
    IF NEW.variant_id<>OLD.variant_id OR NEW.inventory_item_id<>OLD.inventory_item_id THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='REPLACE_RECIPE_ITEM';
    END IF;
    CALL lock_variant_product(NEW.variant_id);
    CALL check_measure(NEW.inventory_item_id,NEW.required_quantity);
END$$
CREATE TRIGGER recipe_items_bd BEFORE DELETE ON recipe_items FOR EACH ROW
    CALL lock_variant_product(OLD.variant_id)$$
CREATE TRIGGER option_recipe_items_bi BEFORE INSERT ON option_recipe_items FOR EACH ROW
BEGIN
    CALL lock_variant_product(NEW.variant_id);
    CALL check_option(NEW.variant_id,NEW.option_id);
    CALL check_measure(NEW.inventory_item_id,NEW.required_quantity);
END$$
CREATE TRIGGER option_recipe_items_bu BEFORE UPDATE ON option_recipe_items FOR EACH ROW
BEGIN
    IF NEW.variant_id<>OLD.variant_id OR NEW.option_id<>OLD.option_id OR NEW.inventory_item_id<>OLD.inventory_item_id THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='REPLACE_RECIPE_ITEM';
    END IF;
    CALL lock_variant_product(NEW.variant_id);
    CALL check_option(NEW.variant_id,NEW.option_id);
    CALL check_measure(NEW.inventory_item_id,NEW.required_quantity);
END$$
CREATE TRIGGER option_recipe_items_bd BEFORE DELETE ON option_recipe_items FOR EACH ROW
    CALL lock_variant_product(OLD.variant_id)$$
CREATE TRIGGER variants_bi BEFORE INSERT ON product_variants FOR EACH ROW
    CALL lock_catalog_product(NEW.product_id)$$
CREATE TRIGGER variants_bu BEFORE UPDATE ON product_variants FOR EACH ROW
BEGIN
    CALL lock_catalog_product(OLD.product_id);
    IF NEW.product_id<>OLD.product_id THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='PRODUCT_IMMUTABLE'; END IF;
END$$
CREATE TRIGGER variants_bd BEFORE DELETE ON product_variants FOR EACH ROW
    CALL lock_catalog_product(OLD.product_id)$$
CREATE TRIGGER groups_bi BEFORE INSERT ON option_groups FOR EACH ROW
    CALL lock_catalog_product(NEW.product_id)$$
CREATE TRIGGER groups_bu BEFORE UPDATE ON option_groups FOR EACH ROW
BEGIN
    CALL lock_catalog_product(OLD.product_id);
    IF NEW.product_id<>OLD.product_id THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='PRODUCT_IMMUTABLE'; END IF;
END$$
CREATE TRIGGER groups_bd BEFORE DELETE ON option_groups FOR EACH ROW
    CALL lock_catalog_product(OLD.product_id)$$
CREATE TRIGGER options_bi BEFORE INSERT ON product_options FOR EACH ROW
    CALL lock_option_group_product(NEW.group_id)$$
CREATE TRIGGER options_bu BEFORE UPDATE ON product_options FOR EACH ROW
BEGIN
    CALL lock_option_group_product(OLD.group_id);
    IF NEW.group_id<>OLD.group_id THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='OPTION_GROUP_IMMUTABLE'; END IF;
END$$
CREATE TRIGGER options_bd BEFORE DELETE ON product_options FOR EACH ROW
    CALL lock_option_group_product(OLD.group_id)$$
CREATE TRIGGER cart_items_bu BEFORE UPDATE ON cart_items FOR EACH ROW
BEGIN
    IF NEW.cart_id<>OLD.cart_id OR NEW.variant_id<>OLD.variant_id THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='REPLACE_CART_ITEM';
    END IF;
END$$
CREATE TRIGGER cart_items_ai AFTER INSERT ON cart_items FOR EACH ROW
    UPDATE carts SET version=version+1 WHERE cart_id=NEW.cart_id$$
CREATE TRIGGER cart_items_au AFTER UPDATE ON cart_items FOR EACH ROW
    UPDATE carts SET version=version+1 WHERE cart_id=NEW.cart_id$$
CREATE TRIGGER cart_items_ad AFTER DELETE ON cart_items FOR EACH ROW
    UPDATE carts SET version=version+1 WHERE cart_id=OLD.cart_id$$
CREATE TRIGGER cart_options_bi BEFORE INSERT ON cart_item_options FOR EACH ROW
BEGIN
    DECLARE v_variant BIGINT UNSIGNED;
    DECLARE v_group BIGINT UNSIGNED;
    SELECT variant_id INTO v_variant FROM cart_items WHERE cart_item_id=NEW.cart_item_id FOR UPDATE;
    CALL check_option(v_variant,NEW.option_id);
    SELECT group_id INTO v_group FROM product_options WHERE option_id=NEW.option_id;
    IF EXISTS(SELECT 1 FROM cart_item_options c JOIN product_options o USING(option_id)
              WHERE c.cart_item_id=NEW.cart_item_id AND o.group_id=v_group) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='DUPLICATE_OPTION_GROUP';
    END IF;
END$$
CREATE TRIGGER cart_options_bu BEFORE UPDATE ON cart_item_options FOR EACH ROW
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='REPLACE_CART_OPTION'$$
CREATE TRIGGER cart_options_ai AFTER INSERT ON cart_item_options FOR EACH ROW
    UPDATE carts SET version=version+1 WHERE cart_id=(SELECT cart_id FROM cart_items WHERE cart_item_id=NEW.cart_item_id)$$
CREATE TRIGGER cart_options_ad AFTER DELETE ON cart_item_options FOR EACH ROW
    UPDATE carts SET version=version+1 WHERE cart_id=(SELECT cart_id FROM cart_items WHERE cart_item_id=OLD.cart_item_id)$$
CREATE TRIGGER supplier_orders_bi BEFORE INSERT ON supplier_orders FOR EACH ROW
BEGIN
    CALL require_admin(NEW.created_by);
    CALL check_measure(NEW.inventory_item_id,NEW.quantity);
    IF NEW.status<>'Pending' OR NEW.received_at IS NOT NULL OR NOT EXISTS(
        SELECT 1 FROM inventory_items i JOIN suppliers s USING(supplier_id)
        WHERE i.inventory_item_id=NEW.inventory_item_id AND i.supplier_id=NEW.supplier_id AND s.is_active
    ) THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='INVALID_SUPPLIER_ORDER'; END IF;
END$$
CREATE TRIGGER supplier_orders_bu BEFORE UPDATE ON supplier_orders FOR EACH ROW
BEGIN
    IF OLD.status<>'Pending' OR NEW.inventory_item_id<>OLD.inventory_item_id OR NEW.supplier_id<>OLD.supplier_id
       OR NEW.quantity<>OLD.quantity OR NEW.created_by<>OLD.created_by OR NEW.created_at<>OLD.created_at
       OR NEW.status NOT IN ('Received','Cancelled') THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='SUPPLIER_ORDER_IMMUTABLE';
    END IF;
    CALL require_admin(@finjan_actor);
    SET NEW.received_at=IF(NEW.status='Received',UTC_TIMESTAMP(6),NULL);
END$$
CREATE TRIGGER supplier_orders_au AFTER UPDATE ON supplier_orders FOR EACH ROW
BEGIN
    IF NEW.status='Received' THEN
        INSERT INTO stock_movements(inventory_item_id,quantity_change,movement_type,supplier_order_id,actor_id,reason)
        VALUES(NEW.inventory_item_id,NEW.quantity,'Receipt',NEW.supplier_order_id,@finjan_actor,'Supplier receipt');
    END IF;
    INSERT INTO audit_log(actor_id,action,entity_type,entity_id,old_values,new_values)
    VALUES(@finjan_actor,'supplier_order_status','supplier_order',NEW.supplier_order_id,
           JSON_OBJECT('status',OLD.status),JSON_OBJECT('status',NEW.status));
END$$
CREATE TRIGGER supplier_orders_bd BEFORE DELETE ON supplier_orders FOR EACH ROW
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='SUPPLIER_ORDER_IMMUTABLE'$$
CREATE TRIGGER stock_movements_bi BEFORE INSERT ON stock_movements FOR EACH ROW
BEGIN
    CALL check_measure(NEW.inventory_item_id,NEW.quantity_change);
    IF NEW.movement_type IN ('Adjustment','Receipt') THEN CALL require_admin(NEW.actor_id); END IF;
    IF NEW.movement_type='Receipt' AND NOT EXISTS(
        SELECT 1 FROM supplier_orders
        WHERE supplier_order_id=NEW.supplier_order_id AND status='Received'
          AND inventory_item_id=NEW.inventory_item_id AND quantity=NEW.quantity_change
    ) THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='INVALID_RECEIPT_MOVEMENT'; END IF;
    IF NEW.movement_type='Sale' AND NOT EXISTS(
        SELECT 1 FROM orders WHERE order_id=NEW.order_id AND status='Building' AND customer_id=NEW.actor_id
    ) THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='INVALID_SALE_MOVEMENT'; END IF;
    IF NEW.movement_type='Cancellation' AND NOT EXISTS(
        SELECT 1 FROM stock_movements m JOIN orders o USING(order_id)
        WHERE m.order_id=NEW.order_id AND m.inventory_item_id=NEW.inventory_item_id
          AND m.movement_type='Sale' AND m.quantity_change=-NEW.quantity_change
          AND o.status='Placed' AND o.customer_id=NEW.actor_id
    ) THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='INVALID_CANCELLATION_MOVEMENT'; END IF;
END$$
CREATE TRIGGER stock_movements_ai AFTER INSERT ON stock_movements FOR EACH ROW
BEGIN
    UPDATE stock SET quantity=quantity+NEW.quantity_change WHERE inventory_item_id=NEW.inventory_item_id;
    IF ROW_COUNT()<>1 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='STOCK_MISSING'; END IF;
END$$
CREATE TRIGGER stock_movements_bu BEFORE UPDATE ON stock_movements FOR EACH ROW
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='MOVEMENT_IMMUTABLE'$$
CREATE TRIGGER stock_movements_bd BEFORE DELETE ON stock_movements FOR EACH ROW
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='MOVEMENT_IMMUTABLE'$$
CREATE TRIGGER orders_bi BEFORE INSERT ON orders FOR EACH ROW
BEGIN
    DECLARE v_fee DECIMAL(10,2);
    DECLARE v_en VARCHAR(100);
    DECLARE v_ar VARCHAR(100);
    CALL require_customer(NEW.customer_id);
    IF NEW.status<>'Building' OR NOT EXISTS(SELECT 1 FROM delivery_zones WHERE zone_id=NEW.zone_id AND is_active) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='INVALID_ORDER';
    END IF;
    SELECT fee,name_en,name_ar INTO v_fee,v_en,v_ar
    FROM delivery_zones WHERE zone_id=NEW.zone_id;
    SET NEW.delivery_fee=v_fee,NEW.zone_name_en=v_en,NEW.zone_name_ar=v_ar;
END$$
CREATE TRIGGER order_items_bi BEFORE INSERT ON order_items FOR EACH ROW
BEGIN
    DECLARE v_price DECIMAL(10,2);
    DECLARE v_name_en VARCHAR(150);
    DECLARE v_name_ar VARCHAR(150);
    DECLARE v_variant_en VARCHAR(100);
    DECLARE v_variant_ar VARCHAR(100);
    IF NOT EXISTS(SELECT 1 FROM orders WHERE order_id=NEW.order_id AND status='Building') THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='ORDER_IMMUTABLE';
    END IF;
    IF NOT EXISTS(SELECT 1 FROM product_variants v JOIN products p USING(product_id)
                  WHERE v.variant_id=NEW.variant_id AND v.is_active AND p.is_active) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='PRODUCT_UNAVAILABLE';
    END IF;
    SELECT v.price,p.name_en,p.name_ar,v.label_en,v.label_ar
    INTO v_price,v_name_en,v_name_ar,v_variant_en,v_variant_ar
    FROM product_variants v JOIN products p USING(product_id) WHERE v.variant_id=NEW.variant_id;
    SET NEW.unit_price=v_price,NEW.product_name_en=v_name_en,NEW.product_name_ar=v_name_ar,
        NEW.variant_name_en=v_variant_en,NEW.variant_name_ar=v_variant_ar;
END$$
CREATE TRIGGER order_items_bu BEFORE UPDATE ON order_items FOR EACH ROW
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='ORDER_ITEM_IMMUTABLE'$$
CREATE TRIGGER order_items_bd BEFORE DELETE ON order_items FOR EACH ROW
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='ORDER_ITEM_IMMUTABLE'$$
CREATE TRIGGER order_options_bi BEFORE INSERT ON order_item_options FOR EACH ROW
BEGIN
    DECLARE v_variant BIGINT UNSIGNED;
    DECLARE v_group BIGINT UNSIGNED;
    DECLARE v_en VARCHAR(100);
    DECLARE v_ar VARCHAR(100);
    DECLARE v_delta DECIMAL(10,2);
    SELECT i.variant_id INTO v_variant FROM order_items i JOIN orders o USING(order_id)
    WHERE i.order_item_id=NEW.order_item_id AND o.status='Building';
    IF v_variant IS NULL THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='ORDER_IMMUTABLE'; END IF;
    CALL check_option(v_variant,NEW.option_id);
    SELECT group_id,name_en,name_ar,price_delta INTO v_group,v_en,v_ar,v_delta
    FROM product_options WHERE option_id=NEW.option_id;
    SET NEW.name_en=v_en,NEW.name_ar=v_ar,NEW.price_delta=v_delta;
    IF EXISTS(SELECT 1 FROM order_item_options i JOIN product_options o USING(option_id)
              WHERE i.order_item_id=NEW.order_item_id AND o.group_id=v_group) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='DUPLICATE_OPTION_GROUP';
    END IF;
END$$
CREATE TRIGGER order_options_bu BEFORE UPDATE ON order_item_options FOR EACH ROW
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='ORDER_OPTION_IMMUTABLE'$$
CREATE TRIGGER order_options_bd BEFORE DELETE ON order_item_options FOR EACH ROW
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='ORDER_OPTION_IMMUTABLE'$$
CREATE PROCEDURE calculate_discount(IN p_order BIGINT UNSIGNED, IN p_promo BIGINT UNSIGNED, OUT p_discount DECIMAL(10,2))
BEGIN
    DECLARE v_active BOOLEAN;
    DECLARE v_type VARCHAR(16);
    DECLARE v_value DECIMAL(10,2);
    DECLARE v_min DECIMAL(10,2);
    DECLARE v_limit INT;
    DECLARE v_per_user INT;
    DECLARE v_from DATETIME(6);
    DECLARE v_until DATETIME(6);
    DECLARE v_subtotal DECIMAL(16,2);
    DECLARE v_customer BIGINT UNSIGNED;
    DECLARE v_used INT;
    DECLARE v_user_used INT;
    SELECT is_active,discount_type,discount_value,minimum_amount,usage_limit,per_user_limit,valid_from,valid_until
    INTO v_active,v_type,v_value,v_min,v_limit,v_per_user,v_from,v_until
    FROM promo_codes WHERE promo_id=p_promo FOR UPDATE;
    IF v_active IS NULL OR NOT v_active OR UTC_TIMESTAMP(6)<v_from OR UTC_TIMESTAMP(6)>=v_until THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='PROMO_INVALID';
    END IF;
    SELECT subtotal,customer_id INTO v_subtotal,v_customer FROM v_order_totals WHERE order_id=p_order AND status='Building';
    IF v_subtotal IS NULL OR v_subtotal<v_min THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='PROMO_MINIMUM'; END IF;
    SELECT COUNT(*),COUNT(CASE WHEN o.customer_id=v_customer THEN 1 END)
    INTO v_used,v_user_used FROM promo_redemptions r JOIN orders o USING(order_id)
    WHERE r.promo_id=p_promo AND o.status<>'Cancelled';
    IF v_used>=v_limit OR v_user_used>=v_per_user THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='PROMO_LIMIT'; END IF;
    SET p_discount=LEAST(v_subtotal,IF(v_type='Fixed',v_value,ROUND(v_subtotal*v_value/100,2)));
END$$
CREATE TRIGGER promo_redemptions_bi BEFORE INSERT ON promo_redemptions FOR EACH ROW
BEGIN
    DECLARE v_discount DECIMAL(10,2);
    CALL calculate_discount(NEW.order_id,NEW.promo_id,v_discount);
    IF NEW.discount_amount<>v_discount THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='PROMO_AMOUNT_INVALID'; END IF;
END$$
CREATE TRIGGER promo_redemptions_bu BEFORE UPDATE ON promo_redemptions FOR EACH ROW
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='REDEMPTION_IMMUTABLE'$$
CREATE TRIGGER promo_redemptions_bd BEFORE DELETE ON promo_redemptions FOR EACH ROW
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='REDEMPTION_IMMUTABLE'$$
CREATE TRIGGER payments_bi BEFORE INSERT ON payments FOR EACH ROW
BEGIN
    IF NEW.status<>'Paid' OR NOT EXISTS(SELECT 1 FROM v_order_totals
         WHERE order_id=NEW.order_id AND status='Building' AND total=NEW.amount) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='INVALID_PAYMENT';
    END IF;
END$$
CREATE TRIGGER payments_bu BEFORE UPDATE ON payments FOR EACH ROW
BEGIN
    IF OLD.status<>'Paid' OR NEW.status<>'Refunded' OR NEW.amount<>OLD.amount OR NEW.order_id<>OLD.order_id
       OR NEW.reference<>OLD.reference OR NEW.paid_at<>OLD.paid_at
       OR NOT EXISTS(SELECT 1 FROM orders WHERE order_id=OLD.order_id AND status='Placed') THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='INVALID_REFUND';
    END IF;
    SET NEW.refunded_at=UTC_TIMESTAMP(6);
END$$
CREATE TRIGGER payments_bd BEFORE DELETE ON payments FOR EACH ROW
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='PAYMENT_IMMUTABLE'$$
CREATE TRIGGER orders_bu BEFORE UPDATE ON orders FOR EACH ROW
BEGIN
    IF NEW.customer_id<>OLD.customer_id OR NEW.zone_id<>OLD.zone_id OR NEW.checkout_token<>OLD.checkout_token
       OR NEW.delivery_fee<>OLD.delivery_fee OR NEW.placed_at<>OLD.placed_at OR NEW.street<>OLD.street
       OR NEW.building<>OLD.building OR NEW.phone<>OLD.phone OR NOT (NEW.apartment<=>OLD.apartment)
       OR NOT (NEW.instructions<=>OLD.instructions) OR NEW.zone_name_en<>OLD.zone_name_en OR NEW.zone_name_ar<>OLD.zone_name_ar THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='ORDER_IMMUTABLE';
    END IF;
    IF NOT (
        (OLD.status='Building' AND NEW.status='Placed' AND
          EXISTS(SELECT 1 FROM payments WHERE order_id=OLD.order_id AND status='Paid') AND
          EXISTS(SELECT 1 FROM order_items WHERE order_id=OLD.order_id) AND
          EXISTS(SELECT 1 FROM stock_movements WHERE order_id=OLD.order_id AND movement_type='Sale'))
        OR (OLD.status='Placed' AND NEW.status='Preparing')
        OR (OLD.status='Preparing' AND NEW.status='Ready')
        OR (OLD.status='Ready' AND NEW.status='Out for Delivery')
        OR (OLD.status='Out for Delivery' AND NEW.status='Delivered')
        OR (OLD.status='Placed' AND NEW.status='Cancelled' AND
            EXISTS(SELECT 1 FROM payments WHERE order_id=OLD.order_id AND status='Refunded') AND
            NOT EXISTS(SELECT 1 FROM stock_movements m WHERE m.order_id=OLD.order_id AND m.movement_type='Sale'
                AND NOT EXISTS(SELECT 1 FROM stock_movements c WHERE c.order_id=m.order_id
                    AND c.inventory_item_id=m.inventory_item_id AND c.movement_type='Cancellation')))
    ) THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='INVALID_ORDER_TRANSITION'; END IF;
END$$
CREATE TRIGGER orders_au AFTER UPDATE ON orders FOR EACH ROW
    INSERT INTO audit_log(actor_id,action,entity_type,entity_id,old_values,new_values)
    VALUES(@finjan_actor,'order_status','order',NEW.order_id,JSON_OBJECT('status',OLD.status),JSON_OBJECT('status',NEW.status))$$
CREATE TRIGGER orders_bd BEFORE DELETE ON orders FOR EACH ROW
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='ORDER_IMMUTABLE'$$
CREATE TRIGGER products_au AFTER UPDATE ON products FOR EACH ROW
    INSERT INTO audit_log(actor_id,action,entity_type,entity_id,old_values,new_values)
    VALUES(@finjan_actor,'product_update','product',NEW.product_id,JSON_OBJECT('active',OLD.is_active,'name',OLD.name_en),
           JSON_OBJECT('active',NEW.is_active,'name',NEW.name_en))$$
CREATE TRIGGER variants_au AFTER UPDATE ON product_variants FOR EACH ROW
    INSERT INTO audit_log(actor_id,action,entity_type,entity_id,old_values,new_values)
    VALUES(@finjan_actor,'variant_update','variant',NEW.variant_id,JSON_OBJECT('price',OLD.price,'active',OLD.is_active),
           JSON_OBJECT('price',NEW.price,'active',NEW.is_active))$$
CREATE TRIGGER suppliers_au AFTER UPDATE ON suppliers FOR EACH ROW
    INSERT INTO audit_log(actor_id,action,entity_type,entity_id,old_values,new_values)
    VALUES(@finjan_actor,'supplier_update','supplier',NEW.supplier_id,JSON_OBJECT('active',OLD.is_active),
           JSON_OBJECT('active',NEW.is_active))$$
CREATE TRIGGER promos_au AFTER UPDATE ON promo_codes FOR EACH ROW
    INSERT INTO audit_log(actor_id,action,entity_type,entity_id,old_values,new_values)
    VALUES(@finjan_actor,'promo_update','promo',NEW.promo_id,
           JSON_OBJECT('active',OLD.is_active,'value',OLD.discount_value,'limit',OLD.usage_limit),
           JSON_OBJECT('active',NEW.is_active,'value',NEW.discount_value,'limit',NEW.usage_limit))$$
CREATE TRIGGER audit_bu BEFORE UPDATE ON audit_log FOR EACH ROW
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='AUDIT_IMMUTABLE'$$
CREATE TRIGGER audit_bd BEFORE DELETE ON audit_log FOR EACH ROW
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='AUDIT_IMMUTABLE'$$

-- Public transaction entry points. Invoke on dedicated autocommit connections.
-- Callers retry whole CALL on MySQL 1213/1205, with bounded jitter.
CREATE PROCEDURE adjust_stock(IN p_admin BIGINT UNSIGNED, IN p_item BIGINT UNSIGNED,
                              IN p_change DECIMAL(12,3), IN p_reason VARCHAR(255))
BEGIN
    DECLARE v_qty DECIMAL(12,3);
    DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; SET @finjan_actor=NULL; RESIGNAL; END;
    SET TRANSACTION ISOLATION LEVEL READ COMMITTED;
    START TRANSACTION;
    CALL require_admin(p_admin);
    SET @finjan_actor=p_admin;
    SELECT quantity INTO v_qty FROM stock WHERE inventory_item_id=p_item FOR UPDATE;
    IF v_qty IS NULL OR p_change IS NULL OR p_change=0 OR v_qty+p_change<0 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='INVALID_STOCK_ADJUSTMENT';
    END IF;
    INSERT INTO stock_movements(inventory_item_id,quantity_change,movement_type,actor_id,reason)
    VALUES(p_item,p_change,'Adjustment',p_admin,p_reason);
    COMMIT;
    SET @finjan_actor=NULL;
END$$
CREATE PROCEDURE create_reorder(IN p_admin BIGINT UNSIGNED, IN p_item BIGINT UNSIGNED, IN p_quantity DECIMAL(12,3))
BEGIN
    DECLARE v_supplier BIGINT UNSIGNED;
    DECLARE v_qty DECIMAL(12,3);
    DECLARE v_threshold DECIMAL(12,3);
    DECLARE v_order BIGINT UNSIGNED;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; SET @finjan_actor=NULL; RESIGNAL; END;
    SET TRANSACTION ISOLATION LEVEL READ COMMITTED;
    START TRANSACTION;
    CALL require_admin(p_admin);
    SET @finjan_actor=p_admin;
    SELECT supplier_id INTO v_supplier FROM inventory_items WHERE inventory_item_id=p_item FOR UPDATE;
    SELECT quantity,reorder_threshold INTO v_qty,v_threshold FROM stock WHERE inventory_item_id=p_item FOR UPDATE;
    IF v_qty IS NULL OR v_qty>v_threshold THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='NOT_LOW_STOCK'; END IF;
    IF EXISTS(SELECT 1 FROM supplier_orders WHERE pending_item=p_item) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='PENDING_REORDER_EXISTS';
    END IF;
    INSERT INTO supplier_orders(supplier_id,inventory_item_id,quantity,created_by)
    VALUES(v_supplier,p_item,p_quantity,p_admin);
    SET v_order=LAST_INSERT_ID();
    COMMIT;
    SET @finjan_actor=NULL;
    SELECT v_order AS supplier_order_id;
END$$
CREATE PROCEDURE receive_supplier_order(IN p_admin BIGINT UNSIGNED, IN p_order BIGINT UNSIGNED)
BEGIN
    DECLARE v_status VARCHAR(20);
    DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; SET @finjan_actor=NULL; RESIGNAL; END;
    SET TRANSACTION ISOLATION LEVEL READ COMMITTED;
    START TRANSACTION;
    CALL require_admin(p_admin);
    SET @finjan_actor=p_admin;
    SELECT status INTO v_status FROM supplier_orders WHERE supplier_order_id=p_order FOR UPDATE;
    IF v_status IS NULL OR v_status='Cancelled' THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='INVALID_SUPPLIER_ORDER'; END IF;
    IF v_status='Pending' THEN UPDATE supplier_orders SET status='Received' WHERE supplier_order_id=p_order; END IF;
    COMMIT;
    SET @finjan_actor=NULL;
    SELECT p_order AS supplier_order_id,'Received' AS status;
END$$
CREATE PROCEDURE cancel_supplier_order(IN p_admin BIGINT UNSIGNED, IN p_order BIGINT UNSIGNED)
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; SET @finjan_actor=NULL; RESIGNAL; END;
    SET TRANSACTION ISOLATION LEVEL READ COMMITTED;
    START TRANSACTION;
    CALL require_admin(p_admin);
    SET @finjan_actor=p_admin;
    UPDATE supplier_orders SET status='Cancelled' WHERE supplier_order_id=p_order AND status='Pending';
    IF ROW_COUNT()<>1 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='INVALID_SUPPLIER_ORDER'; END IF;
    COMMIT;
    SET @finjan_actor=NULL;
END$$
CREATE PROCEDURE update_order_status(IN p_admin BIGINT UNSIGNED, IN p_order BIGINT UNSIGNED, IN p_status VARCHAR(30))
BEGIN
    DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; SET @finjan_actor=NULL; RESIGNAL; END;
    SET TRANSACTION ISOLATION LEVEL READ COMMITTED;
    START TRANSACTION;
    CALL require_admin(p_admin);
    SET @finjan_actor=p_admin;
    IF p_status IS NULL OR p_status NOT IN ('Preparing','Ready','Out for Delivery','Delivered') THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='INVALID_ORDER_TRANSITION';
    END IF;
    UPDATE orders SET status=p_status WHERE order_id=p_order;
    IF ROW_COUNT()<>1 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='INVALID_ORDER'; END IF;
    COMMIT;
    SET @finjan_actor=NULL;
END$$
CREATE PROCEDURE cancel_order(IN p_customer BIGINT UNSIGNED, IN p_order BIGINT UNSIGNED)
main: BEGIN
    DECLARE v_status VARCHAR(30);
    DECLARE v_promo BIGINT UNSIGNED;
    DECLARE v_item BIGINT UNSIGNED;
    DECLARE v_change DECIMAL(12,3);
    DECLARE v_lock DECIMAL(12,3);
    DECLARE v_done BOOLEAN DEFAULT FALSE;
    DECLARE movements CURSOR FOR SELECT inventory_item_id,-quantity_change FROM stock_movements
        WHERE order_id=p_order AND movement_type='Sale' ORDER BY inventory_item_id;
    DECLARE CONTINUE HANDLER FOR NOT FOUND SET v_done=TRUE;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; SET @finjan_actor=NULL; RESIGNAL; END;
    SET TRANSACTION ISOLATION LEVEL READ COMMITTED;
    START TRANSACTION;
    CALL require_customer(p_customer);
    SET @finjan_actor=p_customer;
    SELECT status INTO v_status FROM orders WHERE order_id=p_order AND customer_id=p_customer FOR UPDATE;
    IF v_status IS NULL OR v_status NOT IN ('Placed','Cancelled') THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='ORDER_NOT_CANCELLABLE'; END IF;
    IF v_status='Placed' THEN
        SET v_done=FALSE;
        OPEN movements;
        movement_loop: LOOP
            FETCH movements INTO v_item,v_change;
            IF v_done THEN LEAVE movement_loop; END IF;
            SELECT quantity INTO v_lock FROM stock WHERE inventory_item_id=v_item FOR UPDATE;
            INSERT INTO stock_movements(inventory_item_id,quantity_change,movement_type,order_id,actor_id,reason)
            VALUES(v_item,v_change,'Cancellation',p_order,p_customer,'Order cancellation');
        END LOOP;
        CLOSE movements;
        -- Serialize release with checkout validation.
        SELECT promo_id INTO v_promo FROM promo_redemptions WHERE order_id=p_order;
        IF v_promo IS NOT NULL THEN SELECT promo_id INTO v_promo FROM promo_codes WHERE promo_id=v_promo FOR UPDATE; END IF;
        UPDATE payments SET status='Refunded' WHERE order_id=p_order AND status='Paid';
        UPDATE orders SET status='Cancelled' WHERE order_id=p_order;
    END IF;
    COMMIT;
    SET @finjan_actor=NULL;
    SELECT p_order AS order_id,'Cancelled' AS status;
END$$
CREATE PROCEDURE checkout(IN p_customer BIGINT UNSIGNED, IN p_version BIGINT UNSIGNED,
                          IN p_address BIGINT UNSIGNED, IN p_promo_code VARCHAR(40),
                          IN p_token CHAR(36), IN p_expected_total DECIMAL(10,2), IN p_approved BOOLEAN)
main: BEGIN
    DECLARE v_cart BIGINT UNSIGNED;
    DECLARE v_version BIGINT UNSIGNED;
    DECLARE v_order BIGINT UNSIGNED;
    DECLARE v_zone BIGINT UNSIGNED;
    DECLARE v_product BIGINT UNSIGNED;
    DECLARE v_variant BIGINT UNSIGNED;
    DECLARE v_item BIGINT UNSIGNED;
    DECLARE v_quantity DECIMAL(18,3);
    DECLARE v_available DECIMAL(12,3);
    DECLARE v_cart_item BIGINT UNSIGNED;
    DECLARE v_order_item BIGINT UNSIGNED;
    DECLARE v_count SMALLINT UNSIGNED;
    DECLARE v_notes VARCHAR(500);
    DECLARE v_promo BIGINT UNSIGNED;
    DECLARE v_discount DECIMAL(10,2);
    DECLARE v_total DECIMAL(18,2);
    DECLARE v_done BOOLEAN DEFAULT FALSE;
    DECLARE products_cursor CURSOR FOR SELECT DISTINCT v.product_id FROM cart_items c
        JOIN product_variants v USING(variant_id) WHERE c.cart_id=v_cart ORDER BY v.product_id;
    DECLARE variants_cursor CURSOR FOR SELECT DISTINCT variant_id FROM cart_items WHERE cart_id=v_cart ORDER BY variant_id;
    DECLARE items_cursor CURSOR FOR SELECT cart_item_id,variant_id,quantity,notes FROM cart_items WHERE cart_id=v_cart ORDER BY cart_item_id;
    DECLARE requirements_cursor CURSOR FOR SELECT inventory_item_id,required_quantity
        FROM v_cart_requirements WHERE cart_id=v_cart ORDER BY inventory_item_id;
    DECLARE CONTINUE HANDLER FOR NOT FOUND SET v_done=TRUE;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; SET @finjan_actor=NULL; RESIGNAL; END;
    SET TRANSACTION ISOLATION LEVEL READ COMMITTED;
    START TRANSACTION;
    CALL require_customer(p_customer);
    SET @finjan_actor=p_customer;
    IF p_token IS NULL OR NOT REGEXP_LIKE(p_token,'^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$') OR p_expected_total IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='INVALID_CHECKOUT_TOKEN';
    END IF;
    SELECT cart_id,version INTO v_cart,v_version FROM carts WHERE customer_id=p_customer FOR UPDATE;
    SELECT order_id INTO v_order FROM orders WHERE checkout_token=p_token AND customer_id=p_customer AND status<>'Building';
    IF v_order IS NOT NULL THEN
        COMMIT;
        SET @finjan_actor=NULL;
        SELECT v_order AS order_id;
        LEAVE main;
    END IF;
    IF v_cart IS NULL OR p_version IS NULL OR v_version<>p_version THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='STALE_CART'; END IF;
    IF NOT EXISTS(SELECT 1 FROM cart_items WHERE cart_id=v_cart) THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='EMPTY_CART'; END IF;
    SELECT a.zone_id INTO v_zone FROM addresses a JOIN delivery_zones z USING(zone_id)
    WHERE a.address_id=p_address AND a.customer_id=p_customer AND z.is_active FOR SHARE;
    IF v_zone IS NULL THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='DELIVERY_UNAVAILABLE'; END IF;
    SET v_done=FALSE;
    OPEN products_cursor;
    lock_products: LOOP
        FETCH products_cursor INTO v_product;
        IF v_done THEN LEAVE lock_products; END IF;
        SELECT product_id INTO v_product FROM products WHERE product_id=v_product FOR UPDATE;
    END LOOP;
    CLOSE products_cursor;
    SET v_done=FALSE;
    OPEN variants_cursor;
    lock_variants: LOOP
        FETCH variants_cursor INTO v_variant;
        IF v_done THEN LEAVE lock_variants; END IF;
        SELECT variant_id INTO v_variant FROM product_variants WHERE variant_id=v_variant FOR UPDATE;
    END LOOP;
    CLOSE variants_cursor;
    IF EXISTS(SELECT 1 FROM cart_items c JOIN product_variants v USING(variant_id) JOIN products p USING(product_id)
              WHERE c.cart_id=v_cart AND (NOT v.is_active OR NOT p.is_active
                OR NOT EXISTS(SELECT 1 FROM recipe_items r WHERE r.variant_id=c.variant_id))) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='PRODUCT_UNAVAILABLE';
    END IF;
    IF EXISTS(SELECT 1 FROM cart_items c JOIN cart_item_options co USING(cart_item_id)
              JOIN product_options po USING(option_id) JOIN option_groups g USING(group_id)
              JOIN product_variants v USING(variant_id)
              WHERE c.cart_id=v_cart AND (NOT po.is_active OR g.product_id<>v.product_id)) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='INVALID_OPTION';
    END IF;
    IF EXISTS(SELECT 1 FROM cart_items c JOIN product_variants v USING(variant_id) JOIN option_groups g USING(product_id)
              WHERE c.cart_id=v_cart AND g.is_required AND NOT EXISTS(
              SELECT 1 FROM cart_item_options co JOIN product_options po USING(option_id)
              WHERE co.cart_item_id=c.cart_item_id AND po.group_id=g.group_id AND po.is_active)) THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='REQUIRED_OPTION';
    END IF;
    INSERT INTO orders(customer_id,zone_id,zone_name_en,zone_name_ar,delivery_fee,street,building,apartment,phone,instructions,checkout_token)
    SELECT p_customer,a.zone_id,z.name_en,z.name_ar,z.fee,a.street,a.building,a.apartment,c.phone,a.instructions,p_token
    FROM addresses a JOIN delivery_zones z USING(zone_id) JOIN customer_profiles c ON c.user_id=a.customer_id
    WHERE a.address_id=p_address AND a.customer_id=p_customer;
    SET v_order=LAST_INSERT_ID();
    SET v_done=FALSE;
    OPEN items_cursor;
    snapshot_items: LOOP
        FETCH items_cursor INTO v_cart_item,v_variant,v_count,v_notes;
        IF v_done THEN LEAVE snapshot_items; END IF;
        INSERT INTO order_items(order_id,variant_id,quantity,unit_price,product_name_en,product_name_ar,variant_name_en,variant_name_ar,notes)
        VALUES(v_order,v_variant,v_count,1,'','','','',v_notes);
        SET v_order_item=LAST_INSERT_ID();
        INSERT INTO order_item_options(order_item_id,option_id,name_en,name_ar,price_delta)
        SELECT v_order_item,option_id,'','',0 FROM cart_item_options WHERE cart_item_id=v_cart_item;
    END LOOP;
    CLOSE items_cursor;
    SET v_done=FALSE;
    OPEN requirements_cursor;
    consume: LOOP
        FETCH requirements_cursor INTO v_item,v_quantity;
        IF v_done THEN LEAVE consume; END IF;
        SET v_available=NULL;
        SELECT quantity INTO v_available FROM stock WHERE inventory_item_id=v_item FOR UPDATE;
        IF v_available IS NULL OR v_available<v_quantity THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='INSUFFICIENT_STOCK'; END IF;
        INSERT INTO stock_movements(inventory_item_id,quantity_change,movement_type,order_id,actor_id,reason)
        VALUES(v_item,-v_quantity,'Sale',v_order,p_customer,'Checkout');
    END LOOP;
    CLOSE requirements_cursor;
    IF p_promo_code IS NOT NULL AND TRIM(p_promo_code)<>'' THEN
        SELECT promo_id INTO v_promo FROM promo_codes WHERE code=TRIM(p_promo_code) FOR UPDATE;
        IF v_promo IS NULL THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='PROMO_INVALID'; END IF;
        CALL calculate_discount(v_order,v_promo,v_discount);
        INSERT INTO promo_redemptions(order_id,promo_id,discount_amount) VALUES(v_order,v_promo,v_discount);
    END IF;
    SELECT total INTO v_total FROM v_order_totals WHERE order_id=v_order;
    IF v_total<>p_expected_total THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='PRICE_CHANGED'; END IF;
    IF p_approved IS NULL OR p_approved<>TRUE THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='PAYMENT_DECLINED'; END IF;
    INSERT INTO payments(order_id,amount,reference) VALUES(v_order,v_total,UUID());
    UPDATE orders SET status='Placed' WHERE order_id=v_order;
    DELETE FROM cart_items WHERE cart_id=v_cart;
    COMMIT;
    SET @finjan_actor=NULL;
    SELECT v_order AS order_id;
END$$
DELIMITER ;

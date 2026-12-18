-- Run on freshly built finjan_test only. These are disposable test fixtures.
SET NAMES utf8mb4;
SET time_zone='+00:00';
DELIMITER $$
CREATE PROCEDURE smoke_assert(IN p_true BOOLEAN, IN p_message VARCHAR(128))
BEGIN
    IF p_true IS NULL OR NOT p_true THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT=p_message; END IF;
END$$
CREATE PROCEDURE expect_decline(IN p_version BIGINT UNSIGNED, IN p_total DECIMAL(10,2))
BEGIN
    DECLARE v_error VARCHAR(128);
    BEGIN
        DECLARE CONTINUE HANDLER FOR SQLEXCEPTION GET DIAGNOSTICS CONDITION 1 v_error=MESSAGE_TEXT;
        CALL checkout(2,p_version,1,'SMOKE10','11111111-1111-4111-8111-111111111111',p_total,FALSE);
    END;
    CALL smoke_assert(v_error='PAYMENT_DECLINED','decline did not signal expected failure');
END$$
CREATE PROCEDURE expect_negative()
BEGIN
    DECLARE v_error VARCHAR(128);
    BEGIN
        DECLARE CONTINUE HANDLER FOR SQLEXCEPTION GET DIAGNOSTICS CONDITION 1 v_error=MESSAGE_TEXT;
        CALL adjust_stock(1,1,-9999,'Invalid');
    END;
    CALL smoke_assert(v_error='INVALID_STOCK_ADJUSTMENT','negative adjustment accepted');
END$$
CREATE PROCEDURE expect_integrity_errors()
BEGIN
    DECLARE v_error BOOLEAN DEFAULT FALSE;
    BEGIN
        DECLARE CONTINUE HANDLER FOR SQLEXCEPTION SET v_error=TRUE;
        UPDATE stock SET quantity=-1 WHERE inventory_item_id=1;
    END;
    CALL smoke_assert(v_error,'database accepted negative stock');
    SET v_error=FALSE;
    BEGIN
        DECLARE CONTINUE HANDLER FOR SQLEXCEPTION SET v_error=TRUE;
        UPDATE supplier_orders SET status='Cancelled' WHERE supplier_order_id=1;
    END;
    CALL smoke_assert(v_error,'database allowed terminal supplier order edit');
    SET v_error=FALSE;
    BEGIN
        DECLARE CONTINUE HANDLER FOR SQLEXCEPTION SET v_error=TRUE;
        UPDATE stock SET reorder_threshold=0.5 WHERE inventory_item_id=3;
    END;
    CALL smoke_assert(v_error,'database accepted fractional piece threshold');
    SET v_error=FALSE;
    BEGIN
        DECLARE CONTINUE HANDLER FOR SQLEXCEPTION SET v_error=TRUE;
        INSERT INTO categories(name_en,name_ar) VALUES(NULL,'اختبار');
    END;
    CALL smoke_assert(v_error,'database accepted missing name');
END$$
DELIMITER ;
INSERT INTO users(user_id,email,password_hash,role) VALUES
(1,'smoke-admin@example.test','$argon2id$smoke-fixture','Admin'),
(2,'smoke-customer@example.test','$argon2id$smoke-fixture','Customer');
INSERT INTO customer_profiles VALUES(2,'Test','Customer','01000000000',DEFAULT,DEFAULT);
INSERT INTO delivery_zones(zone_id,name_en,name_ar,fee,min_minutes,max_minutes) VALUES(1,'Smouha','سموحة',25,25,35);
INSERT INTO addresses(address_id,customer_id,zone_id,street,building) VALUES(1,2,1,'Test street','1');
INSERT INTO categories(category_id,name_en,name_ar) VALUES(1,'Iced Coffee','قهوة مثلجة');
INSERT INTO suppliers(supplier_id,name,email,phone) VALUES(1,'Test supplier','supplier@example.test','01000000001');
INSERT INTO inventory_items(inventory_item_id,supplier_id,name_en,name_ar,unit,item_type) VALUES
(1,1,'Beans','حبوب','g','Ingredient'),
(2,1,'Oat milk','حليب الشوفان','ml','Ingredient'),
(3,1,'Cup','كوب','piece','Packaging');
CALL smoke_assert((SELECT COUNT(*) FROM stock)=3,'inventory stock initialization failed');
CALL adjust_stock(1,1,500,'Opening balance');
CALL adjust_stock(1,2,1000,'Opening balance');
CALL adjust_stock(1,3,10,'Opening balance');
UPDATE stock SET reorder_threshold=500 WHERE inventory_item_id=1;
CALL smoke_assert((SELECT COUNT(*) FROM v_low_stock WHERE inventory_item_id=1)=1,'low stock flag missing');
CALL create_reorder(1,1,100);
CALL receive_supplier_order(1,1);
CALL receive_supplier_order(1,1);
CALL smoke_assert((SELECT quantity FROM stock WHERE inventory_item_id=1)=600,'receipt not idempotent');
CALL smoke_assert((SELECT COUNT(*) FROM stock_movements WHERE supplier_order_id=1)=1,'receipt movement count');
CALL expect_negative();
CALL expect_integrity_errors();
INSERT INTO products(product_id,category_id,name_en,name_ar,description_en,description_ar,image_path,product_type,is_active)
VALUES(1,1,'Iced Latte','لاتيه مثلج','Latte','لاتيه','test.png','Drink',TRUE),
      (2,1,'Pack of beans','كيس قهوة','Beans','حبوب','test.png','Beans',TRUE);
INSERT INTO product_variants(variant_id,product_id,sku,label_en,label_ar,price)
VALUES(1,1,'LAT-L','Large','كبير',100),(2,2,'BEAN250','250 g','٢٥٠ جرام',80);
INSERT INTO option_groups(group_id,product_id,name_en,name_ar) VALUES(1,1,'Milk','حليب'),(2,1,'Shot','إسبريسو');
INSERT INTO product_options(option_id,group_id,name_en,name_ar,price_delta,is_default)
VALUES(1,1,'Oat','شوفان',0,TRUE),(2,2,'Extra shot','جرعة إضافية',15,TRUE);
INSERT INTO recipe_items VALUES(1,1,18),(1,3,1),(2,1,250);
INSERT INTO option_recipe_items VALUES(1,1,2,250),(1,2,1,9);
INSERT INTO promo_codes(promo_id,code,discount_type,discount_value,usage_limit,per_user_limit,valid_from,valid_until)
VALUES(1,'SMOKE10','Fixed',10,2,1,UTC_TIMESTAMP()-INTERVAL 1 DAY,UTC_TIMESTAMP()+INTERVAL 1 DAY);
INSERT INTO cart_items(cart_item_id,cart_id,variant_id,quantity) VALUES(1,1,1,1),(2,1,2,1);
INSERT INTO cart_item_options VALUES(1,1),(1,2);
CALL smoke_assert((SELECT required_quantity FROM v_cart_requirements WHERE cart_id=1 AND inventory_item_id=1)=277,'cart requirements do not aggregate shared beans');
SET @version=(SELECT version FROM carts WHERE cart_id=1);
CALL expect_decline(@version,210);
CALL smoke_assert((SELECT COUNT(*) FROM orders)=0,'declined order not rolled back');
CALL smoke_assert((SELECT quantity FROM stock WHERE inventory_item_id=1)=600,'decline consumed beans');
CALL smoke_assert((SELECT COUNT(*) FROM cart_items)=2,'decline cleared cart');
CALL checkout(2,@version,1,'SMOKE10','22222222-2222-4222-8222-222222222222',210,TRUE);
CALL checkout(2,@version,1,'SMOKE10','22222222-2222-4222-8222-222222222222',210,TRUE);
SET @order=(SELECT order_id FROM orders WHERE status='Placed');
CALL smoke_assert((SELECT COUNT(*) FROM orders)=1,'checkout replay duplicate');
CALL smoke_assert((SELECT total FROM v_order_totals WHERE order_id=@order)=210,'wrong total');
CALL smoke_assert((SELECT quantity FROM stock WHERE inventory_item_id=1)=323,'shared beans not aggregated');
CALL smoke_assert((SELECT quantity FROM stock WHERE inventory_item_id=2)=750,'milk consumption incorrect');
CALL smoke_assert((SELECT quantity FROM stock WHERE inventory_item_id=3)=9,'cup consumption incorrect');
CALL smoke_assert((SELECT COUNT(*) FROM cart_items)=0,'cart not cleared');
CALL smoke_assert((SELECT SUM(net_sales) FROM v_sales_daily)=210,'sales report incorrect');
UPDATE recipe_items SET required_quantity=20 WHERE variant_id=1 AND inventory_item_id=1;
CALL cancel_order(2,@order);
CALL cancel_order(2,@order);
CALL smoke_assert((SELECT quantity FROM stock WHERE inventory_item_id=1)=600,'cancellation did not reverse original recipe');
CALL smoke_assert((SELECT quantity FROM stock WHERE inventory_item_id=2)=1000,'milk not restored');
CALL smoke_assert((SELECT status FROM payments WHERE order_id=@order)='Refunded','refund missing');
CALL smoke_assert((SELECT usage_count FROM v_promo_usage WHERE promo_id=1)=0,'promo usage not released');
CALL smoke_assert((SELECT COUNT(*) FROM v_successful_sales)=0,'cancelled sale counted');
DROP PROCEDURE expect_negative;
DROP PROCEDURE expect_integrity_errors;
DROP PROCEDURE expect_decline;
DROP PROCEDURE smoke_assert;
SELECT 'PASS: schema, stock, reorder, receipt, shared ingredients, checkout, rollback, replay, reports, refund' AS smoke_result;

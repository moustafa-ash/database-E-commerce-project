-- Finjan demonstration fixtures. Load once on a freshly built project schema.
SET NAMES utf8mb4 COLLATE utf8mb4_0900_ai_ci;
SET time_zone = '+00:00';
SET @seed_now = UTC_TIMESTAMP();
SET @seed_day = DATE(@seed_now - INTERVAL 1 DAY);
SET @seed_first = DATE_SUB(DATE_SUB(@seed_day,INTERVAL (DAYOFMONTH(@seed_day)-1) DAY),INTERVAL 5 MONTH);
SET timestamp = UNIX_TIMESTAMP(@seed_first - INTERVAL 2 DAY);

-- These are public demo-only Argon2id hashes, never native database credentials.
INSERT INTO users(user_id,email,password_hash,role,preferred_locale) VALUES
(1,'admin@finjan.example','$argon2id$v=19$m=65536,t=3,p=4$06yFZJOuGbxEywKtAfErdw$+51yyJi74WuZbPpRUXPZOVi0vPFYAKu0kTCRUMnC5zc','Admin','en'),
(2,'manager@finjan.example','$argon2id$v=19$m=65536,t=3,p=4$nHddVTfZbiSqGKy4ymgIvA$caNOvLYN9sQBfxq6nsNrxs8G29FSCeteIm/CXIFaKxE','Admin','ar'),
(3,'customer01@finjan.example','$argon2id$v=19$m=65536,t=3,p=4$8rNMsjRfQUmslXyGmM2kjg$6rZ9EHXZjYa3g8vMYAnHKa5UL4k7MDHTkbqxC14aHaE','Customer','en'),
(4,'customer02@finjan.example','$argon2id$v=19$m=65536,t=3,p=4$PfUr56R6uP06XKQHocYNGg$TOGQWo6/4t005r1valEQOl+UWWrudzUeiiwZoLMvhCc','Customer','ar'),
(5,'customer03@finjan.example','$argon2id$v=19$m=65536,t=3,p=4$06Ec86ConQaD+rFf6HXNcg$R0zRZa5e9bfANMMj7sO7aqlZPW6jRDh4C3p6kTBenlw','Customer','en'),
(6,'customer04@finjan.example','$argon2id$v=19$m=65536,t=3,p=4$DDjSjPEHR726LT2kuJ1pHQ$72+Gbh5KMbXj2s5/82xFlzci8igqwVfcZuE8ca+TycU','Customer','ar'),
(7,'customer05@finjan.example','$argon2id$v=19$m=65536,t=3,p=4$66U1Z/eSC4wd8k/eeOoaXw$oYOyASib3wkBr5x8nl2taJyt9JJAAe1KHwJCwwsbQb8','Customer','en'),
(8,'customer06@finjan.example','$argon2id$v=19$m=65536,t=3,p=4$4ctxMahhhaFuGH7pOFrAhA$xmW5I8OM3I+uF9gvCtJivQ1DfW7k7sYLT+Wz3eHfcuI','Customer','ar'),
(9,'customer07@finjan.example','$argon2id$v=19$m=65536,t=3,p=4$7YDhY4pD2ldpRJN21xeLdg$LTU7b88+IvwT569pc6OuAJdiXLapVDgFREcv6zN8Ldk','Customer','en'),
(10,'customer08@finjan.example','$argon2id$v=19$m=65536,t=3,p=4$1bt5ybWVPQ84hADRNzay8g$geJKP0yQ2ucMvZ7BlbUzRUi0T2Z429kUeWnZzgT44Fc','Customer','ar'),
(11,'customer09@finjan.example','$argon2id$v=19$m=65536,t=3,p=4$MiA6P4eKhAScq5pEqlzCow$pODR0drUZNX8daZjarn/XmY+k+szbHw2busDOZvu4hg','Customer','en'),
(12,'customer10@finjan.example','$argon2id$v=19$m=65536,t=3,p=4$Oz/JEehOTjdVeQ/NYAsE6g$p9DmX/sXSlJFayekX4Y8V9GbpNBP8PtVHVYlNsb870w','Customer','ar'),
(13,'customer11@finjan.example','$argon2id$v=19$m=65536,t=3,p=4$wYr6pBJYSakyF+MKcacqsw$sRfNY4Dij6Dfc9Vt+sJgVdinFy+Tq1El6nWhYDSKziY','Customer','en'),
(14,'customer12@finjan.example','$argon2id$v=19$m=65536,t=3,p=4$2Y1YoTJLL4xfMz2DfMdDjQ$n6PyR7pohA9njEyr0ihQ/cfyqReYuawb1tvPC/HY2+k','Customer','ar'),
(15,'customer13@finjan.example','$argon2id$v=19$m=65536,t=3,p=4$aE6twXJQp5HVHrrtBX/sWQ$z0UP4jN4aGKvSbijl5mPoUM6vO+v/5XxqQi0i6VEqQc','Customer','en'),
(16,'customer14@finjan.example','$argon2id$v=19$m=65536,t=3,p=4$aLpXhJVPoF1aUiQBdF/dJg$mx4ZYXpPMM0o3pljMuT8pofKvrfzN7PGfNCTPGjhYbs','Customer','ar'),
(17,'customer15@finjan.example','$argon2id$v=19$m=65536,t=3,p=4$v7PHbjyfYvXUFvgFAYDjCw$RLSaMI3GdeAXEFv60WOyZCLP3ZVSI5QFSUrBOgqZsFw','Customer','en');
INSERT INTO customer_profiles(user_id,first_name,last_name,phone) VALUES
(3,'Mariam','Hassan','01000000003'),(4,'عمر','خالد','01000000004'),(5,'Nour','Ali','01000000005'),
(6,'سارة','محمود','01000000006'),(7,'Youssef','Adel','01000000007'),(8,'ليلى','أحمد','01000000008'),
(9,'Aya','Samir','01000000009'),(10,'محمد','علي','01000000010'),(11,'Farida','Tarek','01000000011'),
(12,'آدم','حسن','01000000012'),(13,'Lina','Omar','01000000013'),(14,'ملك','إبراهيم','01000000014'),
(15,'Karim','Mostafa','01000000015'),(16,'ندى','سمير','01000000016'),(17,'Hana','Ibrahim','01000000017');
INSERT INTO delivery_zones(zone_id,name_en,name_ar,fee,min_minutes,max_minutes) VALUES
(1,'Smouha','سموحة',25,20,35),(2,'Sidi Gaber','سيدي جابر',30,25,40),
(3,'Gleem','جليم',35,30,45),(4,'Stanley','ستانلي',30,25,40),
(5,'Roushdy','رشدي',35,30,45),(6,'El-Montaza','المنتزه',45,40,60);
INSERT INTO addresses(address_id,customer_id,zone_id,street,building,apartment,instructions)
SELECT user_id,user_id,MOD(user_id-3,6)+1,IF(MOD(user_id,2)=0,'شارع تجريبي','Demo Street'),
       CAST(user_id AS CHAR),'2','Demo delivery address' FROM customer_profiles;

INSERT INTO categories(category_id,name_en,name_ar,image_path) VALUES
(1,'Hot Coffee','قهوة ساخنة','images/categories/hot-coffee.webp'),
(2,'Iced Coffee','قهوة مثلجة','images/categories/iced-coffee.webp'),
(3,'Espresso','إسبريسو','images/categories/espresso.webp'),
(4,'Specialty Coffee','قهوة مختصة','images/categories/specialty.webp'),
(5,'Coffee Beans','حبوب القهوة','images/categories/beans.webp'),
(6,'Flavored Coffee','قهوة بالنكهات','images/categories/flavored.webp'),
(7,'Non-Coffee Drinks','مشروبات بدون قهوة','images/categories/non-coffee.webp'),
(8,'Coffee Equipment','أدوات تحضير القهوة','images/categories/equipment.webp');
INSERT INTO suppliers(supplier_id,name,email,phone) VALUES
(1,'Alexandria Roasters','roastery@supplier.example','030000001'),
(2,'Origin Bean Traders','origin@supplier.example','030000002'),
(3,'Delta Dairy','dairy@supplier.example','030000003'),
(4,'Plant Milk Co','plant@supplier.example','030000004'),
(5,'Mediterranean Ingredients','ingredients@supplier.example','030000005'),
(6,'Syrup House','syrups@supplier.example','030000006'),
(7,'Coastal Packaging','packs@supplier.example','030000007'),
(8,'Barista Supply','equipment@supplier.example','030000008');
INSERT INTO inventory_items(inventory_item_id,supplier_id,name_en,name_ar,unit,item_type) VALUES
(1,1,'House espresso beans','حبوب خلطة الإسبريسو','g','Ingredient'),
(2,2,'Ethiopian beans','حبوب إثيوبية','g','Ingredient'),(3,2,'Colombian beans','حبوب كولومبية','g','Ingredient'),
(4,2,'Brazilian beans','حبوب برازيلية','g','Ingredient'),(5,2,'Guatemalan beans','حبوب غواتيمالية','g','Ingredient'),
(6,2,'Kenyan beans','حبوب كينية','g','Ingredient'),(7,1,'Rwandan beans','حبوب رواندية','g','Ingredient'),
(8,1,'Decaf beans','حبوب منزوعة الكافيين','g','Ingredient'),(9,3,'Whole milk','حليب كامل الدسم','ml','Ingredient'),
(10,4,'Oat milk','حليب الشوفان','ml','Ingredient'),(11,4,'Almond milk','حليب اللوز','ml','Ingredient'),
(12,5,'Sugar','سكر','g','Ingredient'),(13,5,'Ice','ثلج','g','Ingredient'),(14,5,'Filtered water','مياه مفلترة','ml','Ingredient'),
(15,6,'Vanilla syrup','شراب الفانيليا','ml','Ingredient'),(16,6,'Caramel syrup','شراب الكراميل','ml','Ingredient'),
(17,6,'Hazelnut syrup','شراب البندق','ml','Ingredient'),(18,6,'Chocolate syrup','شراب الشوكولاتة','ml','Ingredient'),
(19,5,'Cinnamon','قرفة','g','Ingredient'),(20,5,'Matcha','ماتشا','g','Ingredient'),(21,5,'Hibiscus','كركديه','g','Ingredient'),
(22,5,'Lemon juice','عصير ليمون','ml','Ingredient'),(23,5,'Mint','نعناع','g','Ingredient'),(24,5,'Chai blend','خلطة شاي ماسالا','g','Ingredient'),
(25,5,'Cocoa powder','مسحوق كاكاو','g','Ingredient'),(26,5,'Honey','عسل','g','Ingredient'),
(27,7,'Hot cup','كوب ساخن','piece','Packaging'),(28,7,'Cold cup','كوب بارد','piece','Packaging'),
(29,7,'Cup lid','غطاء كوب','piece','Packaging'),(30,7,'Straw','شفاط','piece','Packaging'),
(31,7,'Bean bag','كيس حبوب','piece','Packaging'),(32,7,'Paper filter','فلتر ورقي','piece','Packaging'),
(33,8,'V60 dripper','قمع في ستين','piece','Equipment'),(34,8,'French press','مكبس فرنسي','piece','Equipment'),
(35,8,'Moka pot','موكا بوت','piece','Equipment'),(36,8,'Manual grinder','مطحنة يدوية','piece','Equipment'),
(37,8,'Coffee scale','ميزان قهوة','piece','Equipment'),(38,8,'Milk pitcher','إبريق حليب','piece','Equipment'),
(39,8,'Travel mug','كوب سفر','piece','Equipment'),(40,8,'Gooseneck kettle','غلاية عنق الإوزة','piece','Equipment');

-- Explicit catalog fixture metadata also drives the variant recipes.
CREATE TEMPORARY TABLE seed_catalog (
    product_id INT PRIMARY KEY, category_id INT, name_en VARCHAR(150), name_ar VARCHAR(150),
    description_en VARCHAR(255), description_ar VARCHAR(255), base_item INT, extra_item INT,
    iced BOOLEAN, milky BOOLEAN, base_price DECIMAL(10,2)
);
INSERT INTO seed_catalog VALUES
(1,1,'Caffè Latte','كافيه لاتيه','Smooth espresso with steamed milk.','إسبريسو ناعم مع حليب مبخر.',1,NULL,0,1,75),
(2,1,'Cappuccino','كابتشينو','Espresso with creamy milk foam.','إسبريسو مع رغوة حليب كريمية.',1,NULL,0,1,70),
(3,1,'Flat White','فلات وايت','Rich espresso with silky milk.','إسبريسو غني مع حليب حريري.',1,NULL,0,1,85),
(4,1,'Americano','أمريكانو','Espresso lengthened with hot water.','إسبريسو مخفف بالماء الساخن.',1,NULL,0,0,55),
(5,1,'Café au Lait','كافيه أو ليه','Balanced brewed coffee and milk.','قهوة محضرة مع الحليب.',1,NULL,0,1,70),
(6,1,'Cortado','كورتادو','Equal coffee and milk character.','توازن بين القهوة والحليب.',1,NULL,0,1,80),
(7,1,'Hot Decaf Latte','لاتيه ساخن منزوع الكافيين','Decaffeinated espresso and milk.','إسبريسو منزوع الكافيين مع الحليب.',8,NULL,0,1,85),
(8,1,'Black Filter Coffee','قهوة فلتر سوداء','Clean brewed house coffee.','قهوة فلتر من خلطة الدار.',1,NULL,0,0,65),
(9,2,'Iced Latte','لاتيه مثلج','Espresso over ice and cold milk.','إسبريسو مع الثلج والحليب البارد.',1,NULL,1,1,85),
(10,2,'Iced Americano','أمريكانو مثلج','Bright espresso over ice.','إسبريسو منعش مع الثلج.',1,NULL,1,0,65),
(11,2,'Iced Flat White','فلات وايت مثلج','Strong chilled espresso and milk.','إسبريسو بارد قوي مع الحليب.',1,NULL,1,1,95),
(12,2,'Cold Brew','كولد برو','Slow-steeped coffee served cold.','قهوة منقوعة ببطء تقدم باردة.',1,NULL,1,0,95),
(13,2,'Iced Cortado','كورتادو مثلج','Chilled espresso with creamy milk.','إسبريسو مثلج مع حليب كريمي.',1,NULL,1,1,85),
(14,2,'Iced Vanilla Latte','لاتيه فانيليا مثلج','Iced espresso with vanilla and milk.','إسبريسو مثلج مع الفانيليا والحليب.',1,15,1,1,95),
(15,2,'Iced Caramel Coffee','قهوة كراميل مثلجة','Chilled coffee with caramel syrup.','قهوة باردة بشراب الكراميل.',1,16,1,1,95),
(16,2,'Iced Decaf Coffee','قهوة مثلجة منزوعة الكافيين','Decaf coffee served over ice.','قهوة منزوعة الكافيين فوق الثلج.',8,NULL,1,0,80),
(17,3,'House Espresso','إسبريسو الدار','Concentrated house espresso.','إسبريسو مركز من خلطة الدار.',1,NULL,0,0,45),
(18,3,'Ethiopian Espresso','إسبريسو إثيوبي','Floral single-origin espresso.','إسبريسو أحادي المنشأ بنفحات زهرية.',2,NULL,0,0,65),
(19,3,'Colombian Espresso','إسبريسو كولومبي','Sweet balanced espresso.','إسبريسو متوازن وحلو النكهة.',3,NULL,0,0,65),
(20,3,'Brazilian Espresso','إسبريسو برازيلي','Nutty full-bodied espresso.','إسبريسو غني بنكهة المكسرات.',4,NULL,0,0,65),
(21,3,'Decaf Espresso','إسبريسو منزوع الكافيين','A mellow caffeine-free shot.','جرعة قهوة خفيفة منزوعة الكافيين.',8,NULL,0,0,60),
(22,3,'Espresso Macchiato','إسبريسو ماكياتو','Espresso marked with milk.','إسبريسو مع لمسة حليب.',1,NULL,0,1,65),
(23,3,'Long Black','لونج بلاك','Intense espresso and hot water.','إسبريسو قوي مع الماء الساخن.',1,NULL,0,0,65),
(24,3,'Ristretto','ريستريتو','A short concentrated espresso.','إسبريسو قصير ومركز.',1,NULL,0,0,50),
(25,4,'Ethiopia V60','في ستين إثيوبيا','Bright floral pour-over.','قهوة مقطرة إثيوبية بنفحات زهرية.',2,NULL,0,0,105),
(26,4,'Colombia V60','في ستين كولومبيا','Balanced caramel-toned filter.','قهوة مقطرة كولومبية بلمسات كراميل.',3,NULL,0,0,105),
(27,4,'Kenya V60','في ستين كينيا','Juicy Kenyan pour-over.','قهوة كينية مقطرة بنكهة فاكهية.',6,NULL,0,0,115),
(28,4,'Rwanda V60','في ستين رواندا','Bright Rwandan filter coffee.','قهوة رواندية مقطرة مشرقة.',7,NULL,0,0,110),
(29,4,'Guatemala French Press','مكبس فرنسي غواتيمالا','Rich immersion-brewed coffee.','قهوة غواتيمالية غنية بالنقع.',5,NULL,0,0,105),
(30,4,'Brazil French Press','مكبس فرنسي البرازيل','Rounded nutty immersion coffee.','قهوة برازيلية غنية بطابع المكسرات.',4,NULL,0,0,100),
(31,4,'Colombia Cold Brew','كولد برو كولومبيا','Cold-steeped Colombian coffee.','قهوة كولومبية منقوعة على البارد.',3,NULL,1,0,115),
(32,4,'Kenya Iced Filter','فلتر كينيا مثلج','Japanese-style chilled filter coffee.','قهوة كينية مقطرة ومثلجة.',6,NULL,1,0,115),
(33,5,'House Blend Beans','حبوب خلطة الدار','Roasted espresso blend for daily brewing.','خلطة إسبريسو محمصة للتحضير اليومي.',1,NULL,0,0,190),
(34,5,'Ethiopia Whole Beans','حبوب إثيوبيا','Single-origin floral roast.','تحميص إثيوبي أحادي المنشأ بنفحات زهرية.',2,NULL,0,0,270),
(35,5,'Colombia Whole Beans','حبوب كولومبيا','Balanced single-origin roast.','تحميص كولومبي أحادي المنشأ ومتوازن.',3,NULL,0,0,250),
(36,5,'Brazil Whole Beans','حبوب البرازيل','Mellow roast with nutty notes.','تحميص برازيلي بنفحات المكسرات.',4,NULL,0,0,220),
(37,5,'Guatemala Whole Beans','حبوب غواتيمالا','Roast with chocolate notes.','تحميص غواتيمالي بنفحات الشوكولاتة.',5,NULL,0,0,260),
(38,5,'Kenya Whole Beans','حبوب كينيا','Lively roast with fruit notes.','تحميص كيني بنفحات الفاكهة.',6,NULL,0,0,285),
(39,5,'Rwanda Whole Beans','حبوب رواندا','Sweet and bright single origin.','تحميص رواندي حلو ومشرق.',7,NULL,0,0,275),
(40,5,'Decaf Whole Beans','حبوب منزوعة الكافيين','Decaffeinated roasted coffee beans.','حبوب قهوة محمصة منزوعة الكافيين.',8,NULL,0,0,255),
(41,6,'Vanilla Latte','لاتيه فانيليا','Espresso, milk and vanilla.','إسبريسو بالحليب والفانيليا.',1,15,0,1,90),
(42,6,'Caramel Latte','لاتيه كراميل','Espresso with buttery caramel.','إسبريسو مع كراميل ناعم.',1,16,0,1,90),
(43,6,'Hazelnut Latte','لاتيه بندق','Milk coffee with hazelnut syrup.','قهوة بالحليب وشراب البندق.',1,17,0,1,95),
(44,6,'Hot Mocha','موكا ساخنة','Espresso and chocolate with milk.','إسبريسو وشوكولاتة مع حليب.',1,18,0,1,100),
(45,6,'Cinnamon Latte','لاتيه قرفة','Espresso with warming cinnamon.','إسبريسو بنكهة القرفة الدافئة.',1,19,0,1,90),
(46,6,'Honey Latte','لاتيه عسل','Smooth espresso sweetened with honey.','إسبريسو ناعم محلى بالعسل.',1,26,0,1,95),
(47,6,'Iced Mocha','موكا مثلجة','Chocolate espresso served over ice.','إسبريسو بالشوكولاتة فوق الثلج.',1,18,1,1,110),
(48,6,'Iced Hazelnut Latte','لاتيه بندق مثلج','Chilled milk coffee with hazelnut.','قهوة باردة بالحليب والبندق.',1,17,1,1,105),
(49,7,'Matcha Latte','لاتيه ماتشا','Whisked green tea and milk.','شاي أخضر ماتشا مخفوق مع الحليب.',20,NULL,0,1,95),
(50,7,'Iced Matcha','ماتشا مثلجة','Chilled matcha with milk.','ماتشا باردة مع الحليب.',20,NULL,1,1,100),
(51,7,'Hibiscus Tea','شاي كركديه','Tangy crimson hibiscus infusion.','منقوع كركديه أحمر منعش.',21,NULL,0,0,55),
(52,7,'Iced Hibiscus','كركديه مثلج','Cold hibiscus infusion.','منقوع كركديه بارد.',21,NULL,1,0,65),
(53,7,'Mint Lemonade','ليمون بالنعناع','Fresh lemon and mint over ice.','ليمون ونعناع طازج مع الثلج.',22,23,1,0,75),
(54,7,'Chai Latte','لاتيه ماسالا','Spiced chai with milk.','شاي ماسالا بالتوابل والحليب.',24,NULL,0,1,85),
(55,7,'Hot Chocolate','شوكولاتة ساخنة','Rich cocoa and steamed milk.','كاكاو غني وحليب مبخر.',25,NULL,0,1,90),
(56,7,'Honey Lemon Tea','شاي ليمون وعسل','Warm lemon and honey infusion.','منقوع ليمون وعسل دافئ.',22,26,0,0,65),
(57,8,'V60 Dripper','قمع في ستين','Pour-over coffee dripper.','قمع تحضير القهوة بالتقطير.',33,NULL,0,0,350),
(58,8,'French Press','مكبس فرنسي','Classic immersion brewer.','أداة تحضير القهوة بالنقع.',34,NULL,0,0,550),
(59,8,'Moka Pot','موكا بوت','Stovetop coffee brewer.','أداة تحضير القهوة على الموقد.',35,NULL,0,0,700),
(60,8,'Manual Grinder','مطحنة يدوية','Adjustable coffee grinder.','مطحنة قهوة قابلة للضبط.',36,NULL,0,0,1200),
(61,8,'Coffee Scale','ميزان قهوة','Digital coffee scale.','ميزان رقمي للقهوة.',37,NULL,0,0,850),
(62,8,'Milk Pitcher','إبريق حليب','Stainless milk frothing pitcher.','إبريق ستانلس لتبخير الحليب.',38,NULL,0,0,400),
(63,8,'Travel Mug','كوب سفر','Reusable insulated coffee mug.','كوب قهوة معزول قابل لإعادة الاستخدام.',39,NULL,0,0,500),
(64,8,'Gooseneck Kettle','غلاية عنق الإوزة','Precise pour-over kettle.','غلاية دقيقة لصب القهوة.',40,NULL,0,0,1400);

INSERT INTO products(product_id,category_id,name_en,name_ar,description_en,description_ar,image_path,product_type,is_active)
SELECT product_id,category_id,name_en,name_ar,description_en,description_ar,
       CONCAT('images/products/',LPAD(product_id,3,'0'),'.webp'),
       CASE category_id WHEN 5 THEN 'Beans' WHEN 8 THEN 'Equipment' ELSE 'Drink' END,TRUE
FROM seed_catalog ORDER BY product_id;
INSERT INTO product_variants(variant_id,product_id,sku,label_en,label_ar,price)
SELECT c.product_id*10+s.n,c.product_id,CONCAT('F-',LPAD(c.product_id,3,'0'),'-',s.n),
       CASE WHEN category_id=8 THEN 'Standard' WHEN category_id=5 THEN ELT(s.n,'250 g','500 g','1 kg') ELSE ELT(s.n,'Small','Medium','Large') END,
       CASE WHEN category_id=8 THEN 'قياسي' WHEN category_id=5 THEN ELT(s.n,'٢٥٠ جرام','٥٠٠ جرام','١ كجم') ELSE ELT(s.n,'صغير','وسط','كبير') END,
       IF(category_id=5,base_price*ELT(s.n,1,1.8,3.3),base_price+15*(s.n-1))
FROM seed_catalog c CROSS JOIN (SELECT 1 n UNION ALL SELECT 2 UNION ALL SELECT 3) s
WHERE category_id<>8 OR s.n=1;

INSERT INTO recipe_items(variant_id,inventory_item_id,required_quantity)
SELECT v.variant_id,c.base_item,
       CASE WHEN c.category_id=8 THEN 1 WHEN c.category_id=5 THEN ELT(MOD(v.variant_id,10),250,500,1000)
            WHEN c.category_id=7 AND c.base_item IN (20,21,24,25) THEN ELT(MOD(v.variant_id,10),4,6,8)
            WHEN c.category_id=7 AND c.base_item=22 THEN ELT(MOD(v.variant_id,10),30,40,50)
            ELSE ELT(MOD(v.variant_id,10),12,15,18) END
FROM product_variants v JOIN seed_catalog c USING(product_id);
INSERT INTO recipe_items
SELECT v.variant_id,c.extra_item, CASE WHEN c.extra_item IN (19,23) THEN 2 WHEN c.extra_item=26 THEN 12 ELSE 15 END
FROM product_variants v JOIN seed_catalog c USING(product_id) WHERE c.extra_item IS NOT NULL;
INSERT INTO recipe_items
SELECT v.variant_id,14,IF(c.milky,30,ELT(MOD(v.variant_id,10),120,180,240))
FROM product_variants v JOIN seed_catalog c USING(product_id) WHERE c.category_id NOT IN (5,8);
INSERT INTO recipe_items
SELECT v.variant_id,IF(c.iced,28,27),1 FROM product_variants v JOIN seed_catalog c USING(product_id) WHERE c.category_id NOT IN (5,8);
INSERT INTO recipe_items
SELECT v.variant_id,29,1 FROM product_variants v JOIN seed_catalog c USING(product_id) WHERE c.category_id NOT IN (5,8);
INSERT INTO recipe_items
SELECT v.variant_id,30,1 FROM product_variants v JOIN seed_catalog c USING(product_id) WHERE c.iced;
INSERT INTO recipe_items
SELECT v.variant_id,13,ELT(MOD(v.variant_id,10),90,120,150) FROM product_variants v JOIN seed_catalog c USING(product_id) WHERE c.iced;
INSERT INTO recipe_items
SELECT v.variant_id,31,1 FROM product_variants v JOIN seed_catalog c USING(product_id) WHERE c.category_id=5;
INSERT INTO recipe_items
SELECT v.variant_id,32,1 FROM product_variants v JOIN seed_catalog c USING(product_id) WHERE c.category_id=4 AND c.product_id NOT IN (29,30,31);

-- Required milk choices replace one another. Sugar, shots and grind have defaults.
INSERT INTO option_groups(group_id,product_id,name_en,name_ar)
SELECT product_id*10+1,product_id,'Milk','الحليب' FROM seed_catalog WHERE milky;
INSERT INTO option_groups(group_id,product_id,name_en,name_ar)
SELECT product_id*10+2,product_id,'Sugar','السكر' FROM seed_catalog WHERE category_id NOT IN (5,8);
INSERT INTO option_groups(group_id,product_id,name_en,name_ar)
SELECT product_id*10+3,product_id,'Shots','جرعات الإسبريسو' FROM seed_catalog WHERE category_id IN (1,2,3,4,6);
INSERT INTO option_groups(group_id,product_id,name_en,name_ar)
SELECT product_id*10+4,product_id,'Grind','درجة الطحن' FROM seed_catalog WHERE category_id=5;
INSERT INTO product_options(option_id,group_id,name_en,name_ar,price_delta,is_default)
SELECT g.group_id*10+s.n,g.group_id,
       CASE MOD(g.group_id,10) WHEN 1 THEN ELT(s.n,'Whole milk','Oat milk','Almond milk')
            WHEN 2 THEN ELT(s.n,'No sugar','Light sugar','Regular sugar')
            WHEN 3 THEN ELT(s.n,'No extra shot','Extra shot','Double extra shot')
            ELSE ELT(s.n,'Whole bean','Medium grind','Fine grind') END,
       CASE MOD(g.group_id,10) WHEN 1 THEN ELT(s.n,'حليب كامل الدسم','حليب الشوفان','حليب اللوز')
            WHEN 2 THEN ELT(s.n,'بدون سكر','سكر خفيف','سكر عادي')
            WHEN 3 THEN ELT(s.n,'بدون جرعة إضافية','جرعة إضافية','جرعتان إضافيتان')
            ELSE ELT(s.n,'حبوب كاملة','طحن متوسط','طحن ناعم') END,
       CASE MOD(g.group_id,10) WHEN 1 THEN IF(s.n=1,0,15) WHEN 3 THEN 15*(s.n-1) ELSE 0 END,s.n=1
FROM option_groups g CROSS JOIN (SELECT 1 n UNION ALL SELECT 2 UNION ALL SELECT 3) s;
INSERT INTO option_recipe_items
SELECT v.variant_id,o.option_id,8+MOD(o.option_id,10),ELT(MOD(v.variant_id,10),150,200,250)
FROM product_variants v JOIN option_groups g USING(product_id) JOIN product_options o USING(group_id) WHERE MOD(g.group_id,10)=1;
INSERT INTO option_recipe_items
SELECT v.variant_id,o.option_id,12,5*(MOD(o.option_id,10)-1)
FROM product_variants v JOIN option_groups g USING(product_id) JOIN product_options o USING(group_id)
WHERE MOD(g.group_id,10)=2 AND MOD(o.option_id,10)>1;
INSERT INTO option_recipe_items
SELECT v.variant_id,o.option_id,c.base_item,9*(MOD(o.option_id,10)-1)
FROM product_variants v JOIN seed_catalog c USING(product_id) JOIN option_groups g USING(product_id) JOIN product_options o USING(group_id)
WHERE MOD(g.group_id,10)=3 AND MOD(o.option_id,10)>1;
DROP TEMPORARY TABLE seed_catalog;

INSERT INTO promo_codes(promo_id,code,discount_type,discount_value,minimum_amount,usage_limit,per_user_limit,valid_from,valid_until,is_active) VALUES
(1,'WELCOME10','Fixed',10,0,100,1,@seed_now-INTERVAL 7 MONTH,@seed_now+INTERVAL 60 DAY,TRUE),
(2,'BREW15','Percentage',15,100,200,3,@seed_now-INTERVAL 7 MONTH,@seed_now+INTERVAL 60 DAY,TRUE),
(3,'EXHAUSTED','Fixed',10,0,1,1,@seed_now-INTERVAL 7 MONTH,@seed_now+INTERVAL 60 DAY,TRUE),
(4,'EXPIRED20','Fixed',20,0,100,2,@seed_now-INTERVAL 90 DAY,@seed_now-INTERVAL 1 DAY,TRUE),
(5,'COMINGSOON','Percentage',20,100,100,1,@seed_now+INTERVAL 1 DAY,@seed_now+INTERVAL 60 DAY,TRUE),
(6,'INACTIVE','Fixed',15,0,100,2,@seed_now-INTERVAL 1 DAY,@seed_now+INTERVAL 60 DAY,FALSE),
(7,'BEANS25','Fixed',25,250,100,2,@seed_now-INTERVAL 1 DAY,@seed_now+INTERVAL 60 DAY,TRUE),
(8,'COFFEE5','Percentage',5,0,100,5,@seed_now-INTERVAL 1 DAY,@seed_now+INTERVAL 60 DAY,TRUE),
(9,'BIGORDER','Fixed',50,500,50,1,@seed_now-INTERVAL 1 DAY,@seed_now+INTERVAL 60 DAY,TRUE),
(10,'WEEKEND10','Percentage',10,100,100,2,@seed_now-INTERVAL 1 DAY,@seed_now+INTERVAL 60 DAY,TRUE);

-- Procurement and opening balances precede the historical sales. Stock changes
-- enter through the same transaction routines used by the application.
SET timestamp = UNIX_TIMESTAMP(@seed_first - INTERVAL 1 DAY);
DELIMITER $$
CREATE PROCEDURE seed_opening_balances()
BEGIN
    DECLARE n INT DEFAULT 1;
    DECLARE amount DECIMAL(12,3);
    WHILE n<=25 DO
        SET amount=IF((SELECT unit FROM inventory_items WHERE inventory_item_id=n)='piece',30,1000);
        CALL create_reorder(1,n,amount);
        IF n<=15 THEN CALL receive_supplier_order(1,n);
        ELSEIF n<=20 THEN CALL cancel_supplier_order(1,n);
        END IF;
        SET n=n+1;
    END WHILE;
    SET n=1;
    WHILE n<40 DO
        SET amount=IF((SELECT unit FROM inventory_items WHERE inventory_item_id=n)='piece',500,100000);
        CALL adjust_stock(1,n,amount,'Demo opening stock');
        UPDATE stock SET reorder_threshold=IF(amount=500,30,5000) WHERE inventory_item_id=n;
        SET n=n+1;
    END WHILE;
END$$
CREATE PROCEDURE seed_demo_order(IN n INT)
BEGIN
    DECLARE customer BIGINT UNSIGNED;
    DECLARE cart BIGINT UNSIGNED;
    DECLARE line BIGINT UNSIGNED;
    DECLARE variant BIGINT UNSIGNED;
    DECLARE seed_product BIGINT UNSIGNED;
    DECLARE version_no BIGINT UNSIGNED;
    DECLARE total_due DECIMAL(10,2);
    DECLARE promo VARCHAR(40) DEFAULT NULL;
    DECLARE token CHAR(36);
    DECLARE new_order BIGINT UNSIGNED;
    SET customer=MOD(n-1,15)+3;
    SET seed_product=MOD(n-1,63)+1;
    SET variant=seed_product*10+IF(seed_product>56,1,MOD(n-1,3)+1);
    SELECT cart_id INTO cart FROM carts WHERE customer_id=customer;
    INSERT INTO cart_items(cart_id,variant_id,quantity) VALUES(cart,variant,IF(MOD(n,7)=0,2,1));
    SET line=LAST_INSERT_ID();
    INSERT INTO cart_item_options(cart_item_id,option_id)
    SELECT line,group_id*10+IF(MOD(n,4)=0,2,1) FROM option_groups WHERE product_id=seed_product;
    SELECT version INTO version_no FROM carts WHERE cart_id=cart;
    SELECT ci.quantity*(v.price+COALESCE((SELECT SUM(po.price_delta) FROM cart_item_options co
           JOIN product_options po USING(option_id) WHERE co.cart_item_id=ci.cart_item_id),0))
           INTO total_due FROM cart_items ci JOIN product_variants v USING(variant_id) WHERE ci.cart_item_id=line;
    IF n=1 THEN SET promo='EXHAUSTED',total_due=total_due-10;
    ELSEIF n BETWEEN 2 AND 16 THEN SET promo='WELCOME10',total_due=total_due-10;
    END IF;
    SET total_due=total_due+(SELECT z.fee FROM addresses a JOIN delivery_zones z USING(zone_id) WHERE a.address_id=customer);
    SET token=CONCAT('fe000000-0000-4000-8000-',LPAD(n,12,'0'));
    CALL checkout(customer,version_no,customer,promo,token,total_due,TRUE);
    SELECT order_id INTO new_order FROM orders WHERE checkout_token=token;
    -- Older orders are delivered; recent orders show each customer-facing status.
    IF n=150 THEN CALL cancel_order(customer,new_order);
    ELSEIF n<>146 THEN
        CALL update_order_status(1,new_order,'Preparing');
        IF n<>147 THEN CALL update_order_status(1,new_order,'Ready'); END IF;
        IF n NOT IN (147,148) THEN CALL update_order_status(1,new_order,'Out for Delivery'); END IF;
        IF n NOT IN (147,148,149) THEN CALL update_order_status(1,new_order,'Delivered'); END IF;
    END IF;
END$$
DELIMITER ;
CALL seed_opening_balances();
DROP PROCEDURE seed_opening_balances;

-- The native session clock is set before each CALL so creation, movement,
-- payment, redemption and fulfillment times share the same historical date.
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 0 MONTH + INTERVAL 0 DAY); CALL seed_demo_order(1);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 0 MONTH + INTERVAL 1 DAY); CALL seed_demo_order(2);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 0 MONTH + INTERVAL 2 DAY); CALL seed_demo_order(3);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 0 MONTH + INTERVAL 3 DAY); CALL seed_demo_order(4);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 0 MONTH + INTERVAL 4 DAY); CALL seed_demo_order(5);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 0 MONTH + INTERVAL 5 DAY); CALL seed_demo_order(6);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 0 MONTH + INTERVAL 6 DAY); CALL seed_demo_order(7);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 0 MONTH + INTERVAL 7 DAY); CALL seed_demo_order(8);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 0 MONTH + INTERVAL 8 DAY); CALL seed_demo_order(9);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 0 MONTH + INTERVAL 9 DAY); CALL seed_demo_order(10);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 0 MONTH + INTERVAL 10 DAY); CALL seed_demo_order(11);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 0 MONTH + INTERVAL 11 DAY); CALL seed_demo_order(12);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 0 MONTH + INTERVAL 12 DAY); CALL seed_demo_order(13);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 0 MONTH + INTERVAL 13 DAY); CALL seed_demo_order(14);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 0 MONTH + INTERVAL 14 DAY); CALL seed_demo_order(15);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 0 MONTH + INTERVAL 15 DAY); CALL seed_demo_order(16);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 0 MONTH + INTERVAL 16 DAY); CALL seed_demo_order(17);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 0 MONTH + INTERVAL 17 DAY); CALL seed_demo_order(18);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 0 MONTH + INTERVAL 18 DAY); CALL seed_demo_order(19);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 0 MONTH + INTERVAL 19 DAY); CALL seed_demo_order(20);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 0 MONTH + INTERVAL 20 DAY); CALL seed_demo_order(21);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 0 MONTH + INTERVAL 21 DAY); CALL seed_demo_order(22);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 0 MONTH + INTERVAL 22 DAY); CALL seed_demo_order(23);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 0 MONTH + INTERVAL 23 DAY); CALL seed_demo_order(24);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 0 MONTH + INTERVAL 24 DAY); CALL seed_demo_order(25);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 1 MONTH + INTERVAL 0 DAY); CALL seed_demo_order(26);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 1 MONTH + INTERVAL 1 DAY); CALL seed_demo_order(27);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 1 MONTH + INTERVAL 2 DAY); CALL seed_demo_order(28);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 1 MONTH + INTERVAL 3 DAY); CALL seed_demo_order(29);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 1 MONTH + INTERVAL 4 DAY); CALL seed_demo_order(30);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 1 MONTH + INTERVAL 5 DAY); CALL seed_demo_order(31);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 1 MONTH + INTERVAL 6 DAY); CALL seed_demo_order(32);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 1 MONTH + INTERVAL 7 DAY); CALL seed_demo_order(33);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 1 MONTH + INTERVAL 8 DAY); CALL seed_demo_order(34);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 1 MONTH + INTERVAL 9 DAY); CALL seed_demo_order(35);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 1 MONTH + INTERVAL 10 DAY); CALL seed_demo_order(36);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 1 MONTH + INTERVAL 11 DAY); CALL seed_demo_order(37);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 1 MONTH + INTERVAL 12 DAY); CALL seed_demo_order(38);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 1 MONTH + INTERVAL 13 DAY); CALL seed_demo_order(39);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 1 MONTH + INTERVAL 14 DAY); CALL seed_demo_order(40);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 1 MONTH + INTERVAL 15 DAY); CALL seed_demo_order(41);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 1 MONTH + INTERVAL 16 DAY); CALL seed_demo_order(42);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 1 MONTH + INTERVAL 17 DAY); CALL seed_demo_order(43);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 1 MONTH + INTERVAL 18 DAY); CALL seed_demo_order(44);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 1 MONTH + INTERVAL 19 DAY); CALL seed_demo_order(45);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 1 MONTH + INTERVAL 20 DAY); CALL seed_demo_order(46);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 1 MONTH + INTERVAL 21 DAY); CALL seed_demo_order(47);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 1 MONTH + INTERVAL 22 DAY); CALL seed_demo_order(48);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 1 MONTH + INTERVAL 23 DAY); CALL seed_demo_order(49);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 1 MONTH + INTERVAL 24 DAY); CALL seed_demo_order(50);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 2 MONTH + INTERVAL 0 DAY); CALL seed_demo_order(51);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 2 MONTH + INTERVAL 1 DAY); CALL seed_demo_order(52);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 2 MONTH + INTERVAL 2 DAY); CALL seed_demo_order(53);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 2 MONTH + INTERVAL 3 DAY); CALL seed_demo_order(54);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 2 MONTH + INTERVAL 4 DAY); CALL seed_demo_order(55);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 2 MONTH + INTERVAL 5 DAY); CALL seed_demo_order(56);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 2 MONTH + INTERVAL 6 DAY); CALL seed_demo_order(57);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 2 MONTH + INTERVAL 7 DAY); CALL seed_demo_order(58);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 2 MONTH + INTERVAL 8 DAY); CALL seed_demo_order(59);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 2 MONTH + INTERVAL 9 DAY); CALL seed_demo_order(60);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 2 MONTH + INTERVAL 10 DAY); CALL seed_demo_order(61);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 2 MONTH + INTERVAL 11 DAY); CALL seed_demo_order(62);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 2 MONTH + INTERVAL 12 DAY); CALL seed_demo_order(63);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 2 MONTH + INTERVAL 13 DAY); CALL seed_demo_order(64);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 2 MONTH + INTERVAL 14 DAY); CALL seed_demo_order(65);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 2 MONTH + INTERVAL 15 DAY); CALL seed_demo_order(66);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 2 MONTH + INTERVAL 16 DAY); CALL seed_demo_order(67);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 2 MONTH + INTERVAL 17 DAY); CALL seed_demo_order(68);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 2 MONTH + INTERVAL 18 DAY); CALL seed_demo_order(69);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 2 MONTH + INTERVAL 19 DAY); CALL seed_demo_order(70);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 2 MONTH + INTERVAL 20 DAY); CALL seed_demo_order(71);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 2 MONTH + INTERVAL 21 DAY); CALL seed_demo_order(72);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 2 MONTH + INTERVAL 22 DAY); CALL seed_demo_order(73);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 2 MONTH + INTERVAL 23 DAY); CALL seed_demo_order(74);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 2 MONTH + INTERVAL 24 DAY); CALL seed_demo_order(75);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 3 MONTH + INTERVAL 0 DAY); CALL seed_demo_order(76);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 3 MONTH + INTERVAL 1 DAY); CALL seed_demo_order(77);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 3 MONTH + INTERVAL 2 DAY); CALL seed_demo_order(78);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 3 MONTH + INTERVAL 3 DAY); CALL seed_demo_order(79);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 3 MONTH + INTERVAL 4 DAY); CALL seed_demo_order(80);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 3 MONTH + INTERVAL 5 DAY); CALL seed_demo_order(81);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 3 MONTH + INTERVAL 6 DAY); CALL seed_demo_order(82);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 3 MONTH + INTERVAL 7 DAY); CALL seed_demo_order(83);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 3 MONTH + INTERVAL 8 DAY); CALL seed_demo_order(84);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 3 MONTH + INTERVAL 9 DAY); CALL seed_demo_order(85);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 3 MONTH + INTERVAL 10 DAY); CALL seed_demo_order(86);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 3 MONTH + INTERVAL 11 DAY); CALL seed_demo_order(87);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 3 MONTH + INTERVAL 12 DAY); CALL seed_demo_order(88);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 3 MONTH + INTERVAL 13 DAY); CALL seed_demo_order(89);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 3 MONTH + INTERVAL 14 DAY); CALL seed_demo_order(90);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 3 MONTH + INTERVAL 15 DAY); CALL seed_demo_order(91);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 3 MONTH + INTERVAL 16 DAY); CALL seed_demo_order(92);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 3 MONTH + INTERVAL 17 DAY); CALL seed_demo_order(93);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 3 MONTH + INTERVAL 18 DAY); CALL seed_demo_order(94);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 3 MONTH + INTERVAL 19 DAY); CALL seed_demo_order(95);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 3 MONTH + INTERVAL 20 DAY); CALL seed_demo_order(96);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 3 MONTH + INTERVAL 21 DAY); CALL seed_demo_order(97);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 3 MONTH + INTERVAL 22 DAY); CALL seed_demo_order(98);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 3 MONTH + INTERVAL 23 DAY); CALL seed_demo_order(99);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 3 MONTH + INTERVAL 24 DAY); CALL seed_demo_order(100);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 4 MONTH + INTERVAL 0 DAY); CALL seed_demo_order(101);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 4 MONTH + INTERVAL 1 DAY); CALL seed_demo_order(102);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 4 MONTH + INTERVAL 2 DAY); CALL seed_demo_order(103);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 4 MONTH + INTERVAL 3 DAY); CALL seed_demo_order(104);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 4 MONTH + INTERVAL 4 DAY); CALL seed_demo_order(105);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 4 MONTH + INTERVAL 5 DAY); CALL seed_demo_order(106);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 4 MONTH + INTERVAL 6 DAY); CALL seed_demo_order(107);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 4 MONTH + INTERVAL 7 DAY); CALL seed_demo_order(108);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 4 MONTH + INTERVAL 8 DAY); CALL seed_demo_order(109);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 4 MONTH + INTERVAL 9 DAY); CALL seed_demo_order(110);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 4 MONTH + INTERVAL 10 DAY); CALL seed_demo_order(111);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 4 MONTH + INTERVAL 11 DAY); CALL seed_demo_order(112);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 4 MONTH + INTERVAL 12 DAY); CALL seed_demo_order(113);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 4 MONTH + INTERVAL 13 DAY); CALL seed_demo_order(114);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 4 MONTH + INTERVAL 14 DAY); CALL seed_demo_order(115);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 4 MONTH + INTERVAL 15 DAY); CALL seed_demo_order(116);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 4 MONTH + INTERVAL 16 DAY); CALL seed_demo_order(117);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 4 MONTH + INTERVAL 17 DAY); CALL seed_demo_order(118);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 4 MONTH + INTERVAL 18 DAY); CALL seed_demo_order(119);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 4 MONTH + INTERVAL 19 DAY); CALL seed_demo_order(120);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 4 MONTH + INTERVAL 20 DAY); CALL seed_demo_order(121);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 4 MONTH + INTERVAL 21 DAY); CALL seed_demo_order(122);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 4 MONTH + INTERVAL 22 DAY); CALL seed_demo_order(123);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 4 MONTH + INTERVAL 23 DAY); CALL seed_demo_order(124);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 4 MONTH + INTERVAL 24 DAY); CALL seed_demo_order(125);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 5 MONTH + INTERVAL (LEAST(0, DAYOFMONTH(@seed_day)-1)) DAY); CALL seed_demo_order(126);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 5 MONTH + INTERVAL (LEAST(1, DAYOFMONTH(@seed_day)-1)) DAY); CALL seed_demo_order(127);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 5 MONTH + INTERVAL (LEAST(2, DAYOFMONTH(@seed_day)-1)) DAY); CALL seed_demo_order(128);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 5 MONTH + INTERVAL (LEAST(3, DAYOFMONTH(@seed_day)-1)) DAY); CALL seed_demo_order(129);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 5 MONTH + INTERVAL (LEAST(4, DAYOFMONTH(@seed_day)-1)) DAY); CALL seed_demo_order(130);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 5 MONTH + INTERVAL (LEAST(5, DAYOFMONTH(@seed_day)-1)) DAY); CALL seed_demo_order(131);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 5 MONTH + INTERVAL (LEAST(6, DAYOFMONTH(@seed_day)-1)) DAY); CALL seed_demo_order(132);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 5 MONTH + INTERVAL (LEAST(7, DAYOFMONTH(@seed_day)-1)) DAY); CALL seed_demo_order(133);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 5 MONTH + INTERVAL (LEAST(8, DAYOFMONTH(@seed_day)-1)) DAY); CALL seed_demo_order(134);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 5 MONTH + INTERVAL (LEAST(9, DAYOFMONTH(@seed_day)-1)) DAY); CALL seed_demo_order(135);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 5 MONTH + INTERVAL (LEAST(10, DAYOFMONTH(@seed_day)-1)) DAY); CALL seed_demo_order(136);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 5 MONTH + INTERVAL (LEAST(11, DAYOFMONTH(@seed_day)-1)) DAY); CALL seed_demo_order(137);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 5 MONTH + INTERVAL (LEAST(12, DAYOFMONTH(@seed_day)-1)) DAY); CALL seed_demo_order(138);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 5 MONTH + INTERVAL (LEAST(13, DAYOFMONTH(@seed_day)-1)) DAY); CALL seed_demo_order(139);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 5 MONTH + INTERVAL (LEAST(14, DAYOFMONTH(@seed_day)-1)) DAY); CALL seed_demo_order(140);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 5 MONTH + INTERVAL (LEAST(15, DAYOFMONTH(@seed_day)-1)) DAY); CALL seed_demo_order(141);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 5 MONTH + INTERVAL (LEAST(16, DAYOFMONTH(@seed_day)-1)) DAY); CALL seed_demo_order(142);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 5 MONTH + INTERVAL (LEAST(17, DAYOFMONTH(@seed_day)-1)) DAY); CALL seed_demo_order(143);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 5 MONTH + INTERVAL (LEAST(18, DAYOFMONTH(@seed_day)-1)) DAY); CALL seed_demo_order(144);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 5 MONTH + INTERVAL (LEAST(19, DAYOFMONTH(@seed_day)-1)) DAY); CALL seed_demo_order(145);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 5 MONTH + INTERVAL (LEAST(20, DAYOFMONTH(@seed_day)-1)) DAY); CALL seed_demo_order(146);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 5 MONTH + INTERVAL (LEAST(21, DAYOFMONTH(@seed_day)-1)) DAY); CALL seed_demo_order(147);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 5 MONTH + INTERVAL (LEAST(22, DAYOFMONTH(@seed_day)-1)) DAY); CALL seed_demo_order(148);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 5 MONTH + INTERVAL (LEAST(23, DAYOFMONTH(@seed_day)-1)) DAY); CALL seed_demo_order(149);
SET timestamp = UNIX_TIMESTAMP(@seed_first + INTERVAL 5 MONTH + INTERVAL (LEAST(24, DAYOFMONTH(@seed_day)-1)) DAY); CALL seed_demo_order(150);
DROP PROCEDURE seed_demo_order;
SET timestamp = DEFAULT;

-- Leave low stock and pending procurement visible for demonstrations.
UPDATE stock SET reorder_threshold=quantity WHERE inventory_item_id IN (21,22,23,24,25,39);
SELECT 'Finjan seed loaded' AS seed_result;

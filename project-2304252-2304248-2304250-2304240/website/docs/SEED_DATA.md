# Phase 2 demonstration data

All seed identities, addresses and phone numbers are fictional. Phase 2 uses public demo passwords with a unique Argon2id salt per account. These are application login examples for the Phase 6 README. The local MySQL setup login path uses a separate private password.

| Role | Demo email | Demo password |
|---|---|---|
| Admin | `admin@finjan.example`, `manager@finjan.example` | `FinjanAdminDemo!2026` |
| Customer | `customer01@finjan.example` through `customer15@finjan.example` | `FinjanCustomerDemo!2026` |

## Demonstration scenarios

- `WELCOME10` is a fixed EGP 10 discount with a per-customer limit of one. Each demo customer has already used it once. `BREW15` applies a 15% discount to a qualifying subtotal of at least EGP 100. `COFFEE5` is also available.
- `EXHAUSTED` has reached its global limit. `EXPIRED20`, `COMINGSOON` and `INACTIVE` exercise date and activation rules.
- The large iced latte SKU `F-009-3` with oat milk and an extra shot uses 27 g of house espresso beans, 250 ml of oat milk, 150 g of ice, 30 ml of filtered water, and one cold cup, lid and straw. A 250 g bag of house blend SKU `F-033-1` uses the same espresso stock and a bean bag.
- The gooseneck kettle is out of stock. The travel mug and inventory IDs 21–25 have low-stock alerts; these latter ingredients have pending supplier orders.
- 150 orders are spaced over six calendar months ending in the month containing yesterday. Recent orders illustrate every public customer order status. Opening balances, procurement, purchases, refunds and cancellations use the transactional routines with historical session timestamps.

## Image asset inventory

The following paths are deterministic relative to `website/finjan/static`. Phase 4B supplied all 64 product WebPs and eight category WebPs. The nine approved Bayt Al-Bun photos were reused and 63 additional generated photos were exported from eight contact sheets, keeping the product and category files individually distinct. See the [catalogue contact sheet, products 001–032](phase4b/images-1.jpg), [products 033–064](phase4b/images-2.jpg), and visual verification in [UI_VERIFICATION.md](UI_VERIFICATION.md).

| Category | Arabic label | Path |
|---|---|---|
| Hot Coffee | قهوة ساخنة | `images/categories/hot-coffee.webp` |
| Iced Coffee | قهوة مثلجة | `images/categories/iced-coffee.webp` |
| Espresso | إسبريسو | `images/categories/espresso.webp` |
| Specialty Coffee | قهوة مختصة | `images/categories/specialty.webp` |
| Coffee Beans | حبوب القهوة | `images/categories/beans.webp` |
| Flavored Coffee | قهوة بالنكهات | `images/categories/flavored.webp` |
| Non-Coffee Drinks | مشروبات بدون قهوة | `images/categories/non-coffee.webp` |
| Coffee Equipment | أدوات تحضير القهوة | `images/categories/equipment.webp` |

| Product | Arabic label | Path |
|---|---|---|
| Caffè Latte | كافيه لاتيه | `images/products/001.webp` |
| Cappuccino | كابتشينو | `images/products/002.webp` |
| Flat White | فلات وايت | `images/products/003.webp` |
| Americano | أمريكانو | `images/products/004.webp` |
| Café au Lait | كافيه أو ليه | `images/products/005.webp` |
| Cortado | كورتادو | `images/products/006.webp` |
| Hot Decaf Latte | لاتيه ساخن منزوع الكافيين | `images/products/007.webp` |
| Black Filter Coffee | قهوة فلتر سوداء | `images/products/008.webp` |
| Iced Latte | لاتيه مثلج | `images/products/009.webp` |
| Iced Americano | أمريكانو مثلج | `images/products/010.webp` |
| Iced Flat White | فلات وايت مثلج | `images/products/011.webp` |
| Cold Brew | كولد برو | `images/products/012.webp` |
| Iced Cortado | كورتادو مثلج | `images/products/013.webp` |
| Iced Vanilla Latte | لاتيه فانيليا مثلج | `images/products/014.webp` |
| Iced Caramel Coffee | قهوة كراميل مثلجة | `images/products/015.webp` |
| Iced Decaf Coffee | قهوة مثلجة منزوعة الكافيين | `images/products/016.webp` |
| House Espresso | إسبريسو الدار | `images/products/017.webp` |
| Ethiopian Espresso | إسبريسو إثيوبي | `images/products/018.webp` |
| Colombian Espresso | إسبريسو كولومبي | `images/products/019.webp` |
| Brazilian Espresso | إسبريسو برازيلي | `images/products/020.webp` |
| Decaf Espresso | إسبريسو منزوع الكافيين | `images/products/021.webp` |
| Espresso Macchiato | إسبريسو ماكياتو | `images/products/022.webp` |
| Long Black | لونج بلاك | `images/products/023.webp` |
| Ristretto | ريستريتو | `images/products/024.webp` |
| Ethiopia V60 | في ستين إثيوبيا | `images/products/025.webp` |
| Colombia V60 | في ستين كولومبيا | `images/products/026.webp` |
| Kenya V60 | في ستين كينيا | `images/products/027.webp` |
| Rwanda V60 | في ستين رواندا | `images/products/028.webp` |
| Guatemala French Press | مكبس فرنسي غواتيمالا | `images/products/029.webp` |
| Brazil French Press | مكبس فرنسي البرازيل | `images/products/030.webp` |
| Colombia Cold Brew | كولد برو كولومبيا | `images/products/031.webp` |
| Kenya Iced Filter | فلتر كينيا مثلج | `images/products/032.webp` |
| House Blend Beans | حبوب خلطة الدار | `images/products/033.webp` |
| Ethiopia Whole Beans | حبوب إثيوبيا | `images/products/034.webp` |
| Colombia Whole Beans | حبوب كولومبيا | `images/products/035.webp` |
| Brazil Whole Beans | حبوب البرازيل | `images/products/036.webp` |
| Guatemala Whole Beans | حبوب غواتيمالا | `images/products/037.webp` |
| Kenya Whole Beans | حبوب كينيا | `images/products/038.webp` |
| Rwanda Whole Beans | حبوب رواندا | `images/products/039.webp` |
| Decaf Whole Beans | حبوب منزوعة الكافيين | `images/products/040.webp` |
| Vanilla Latte | لاتيه فانيليا | `images/products/041.webp` |
| Caramel Latte | لاتيه كراميل | `images/products/042.webp` |
| Hazelnut Latte | لاتيه بندق | `images/products/043.webp` |
| Hot Mocha | موكا ساخنة | `images/products/044.webp` |
| Cinnamon Latte | لاتيه قرفة | `images/products/045.webp` |
| Honey Latte | لاتيه عسل | `images/products/046.webp` |
| Iced Mocha | موكا مثلجة | `images/products/047.webp` |
| Iced Hazelnut Latte | لاتيه بندق مثلج | `images/products/048.webp` |
| Matcha Latte | لاتيه ماتشا | `images/products/049.webp` |
| Iced Matcha | ماتشا مثلجة | `images/products/050.webp` |
| Hibiscus Tea | شاي كركديه | `images/products/051.webp` |
| Iced Hibiscus | كركديه مثلج | `images/products/052.webp` |
| Mint Lemonade | ليمون بالنعناع | `images/products/053.webp` |
| Chai Latte | لاتيه ماسالا | `images/products/054.webp` |
| Hot Chocolate | شوكولاتة ساخنة | `images/products/055.webp` |
| Honey Lemon Tea | شاي ليمون وعسل | `images/products/056.webp` |
| V60 Dripper | قمع في ستين | `images/products/057.webp` |
| French Press | مكبس فرنسي | `images/products/058.webp` |
| Moka Pot | موكا بوت | `images/products/059.webp` |
| Manual Grinder | مطحنة يدوية | `images/products/060.webp` |
| Coffee Scale | ميزان قهوة | `images/products/061.webp` |
| Milk Pitcher | إبريق حليب | `images/products/062.webp` |
| Travel Mug | كوب سفر | `images/products/063.webp` |
| Gooseneck Kettle | غلاية عنق الإوزة | `images/products/064.webp` |

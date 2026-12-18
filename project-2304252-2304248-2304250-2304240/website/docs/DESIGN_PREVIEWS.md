# Phase 4A • Finjan preview verification

18 December 2026 · Branch `phase-1` · [Compare all five](http://127.0.0.1:8001/)

Each folder is a separate static entry point. Serve the **whole design-previews directory** for the shared styles, scripts, images and fonts. No Flask, authentication, service calls or MySQL credentials are needed to browse. Switch language at the top of any screen. The query parameter `?lang=ar` also opens Arabic directly.

| Direction | English | Arabic | Captures |
|---|---|---|---|
| 1. The Roastery · Warm editorial split and latte photograph | [Open](http://127.0.0.1:8001/preview-1/) | [افتح](http://127.0.0.1:8001/preview-1/?lang=ar) | [Desktop](previews/1-en-desktop.jpg) · [Mobile](previews/1-ar-mobile.jpg) |
| 2. Midnight Brew · Copper and black cold brew feature | [Open](http://127.0.0.1:8001/preview-2/) | [افتح](http://127.0.0.1:8001/preview-2/?lang=ar) | [Desktop](previews/2-en-desktop.jpg) · [Mobile](previews/2-ar-mobile.jpg) |
| 3. Daily Dose · Yellow mascot, chunky blue type and orange buttons | [Open](http://127.0.0.1:8001/preview-3/) | [افتح](http://127.0.0.1:8001/preview-3/?lang=ar) | [Desktop](previews/3-en-desktop.jpg) · [Mobile](previews/3-ar-mobile.jpg) |
| 4. Bayt Al-Bun · Animated balcony and seaside product shots | [Open](http://127.0.0.1:8001/preview-4/) | [افتح](http://127.0.0.1:8001/preview-4/?lang=ar) | [Desktop](previews/4-en-desktop.jpg) · [Mobile](previews/4-ar-mobile.jpg) · [Brew guide](previews/4-brew-ar.jpg) |
| 5. Cloud Coffee · Compact sage banner with a category sidebar | [Open](http://127.0.0.1:8001/preview-5/) | [افتح](http://127.0.0.1:8001/preview-5/?lang=ar) | [Desktop](previews/5-en-desktop.jpg) · [Mobile](previews/5-ar-mobile.jpg) |

## Bayt Al-Bun hero comparison, 19 December 2026

The illustrated hero remains the default at [Arabic](http://127.0.0.1:8001/preview-4/?lang=ar) and [English](http://127.0.0.1:8001/preview-4/?lang=en). Its saved baseline is `154b405`. Compare the photo version in [Arabic](http://127.0.0.1:8001/preview-4/?hero=photo&lang=ar) and [English](http://127.0.0.1:8001/preview-4/?hero=photo&lang=en). [Desktop capture](previews/4-photo-ar.jpg) · [Mobile capture](previews/4-photo-en.jpg).

The additional WebP, `images/hero4-photo.webp`, is an OpenAI-generated rendition of the original panorama exported with FFmpeg. It is a fictional view of the bay. Canvas adds moving reflections over the water while SVG animates gulls and steam. Use the scene button to stop or resume movement. Reflections also stop outside the viewport. The slider, menu and product images are shared.

Repeated the PowerShell checks below, plus `node --check design-previews/preview-4/bayt.js`. The browser suite passed 20 original flows plus four hero comparisons (390/1440 × Arabic/English) including changing canvas frames, pause, reduced motion, manual restart and language preservation. The one-off local `node instance/photo-check.cjs` found no horizontal overflow across the same nine widths and no axe violations at 1440. Unit and read-only native checks passed 14 tests in 2.41s on MySQL84 8.4.11. No reset or Flask changes.

## Bayt Al-Bun revision, 19 December 2026

The [Arabic brewing guide](http://127.0.0.1:8001/preview-4/?lang=ar#brew) has a native slider for one to four cups. The recipe updates on input and retains the value when switching languages. Arabic uses the same font families as the [Mizaj stylesheet](https://mizajcoffee.online/assets/css/mizaj.css?v=18), with local Lalezar 400 headings and Alexandria body text and controls. The illustrated panorama remains unchanged.

Repeated the commands below. The expanded `node tests/previews.cjs` passed all 20 runs, including keyboard controls, calculated amounts, language switching and Arabic font checks. Pytest returned 14 passed in 2.43s and both schemas retained 150 orders. One-off local Chrome checks with the same NODE_PATH ran `node instance/bay-check.cjs` across seven screens in both languages at nine widths with no horizontal spill or reported axe violations at 1440. `node instance/brew-drag.cjs` checked the sequence 1 → 2 → 3 → 4 → 2 → 1 at 390 and 1049 pixels in Arabic and English with all three quantities correct.

## Bayt Al-Bun revision, 18 December 2026

The user preferred Preview 4 and requested changes before Flask integration. The open balcony illustration replaces the green frame. Motion controls pause the illustrated gulls, water highlights and steam independently of the popular picks slideshow. Both start paused with reduced motion. Swipe or use the round arrow controls, browse the full preview menu below, and open [House Espresso](http://127.0.0.1:8001/preview-4/#product/17) to try the rounded choices and suggested products.

The [Mizaj reference](https://mizajcoffee.online/) informed navigation only. Try [Brew guide](http://127.0.0.1:8001/preview-4/#brew) for a V60 calculator, [Our story](http://127.0.0.1:8001/preview-4/#story), [FAQs](http://127.0.0.1:8001/preview-4/#faq) with delivery zones and [Contact](http://127.0.0.1:8001/preview-4/#contact) for local message preview. No external contact channel is configured. The story and recipe are original demo copy.

On the seeded database the first four available featured products each sold three units. The four remaining available products each sold two. No pair from this subset shared a paid order, so the suggestions are curated and do not claim purchase frequency. Checked with the same native login and read-only client as below using:

```sql
SELECT product_id,units_sold FROM v_best_sellers WHERE product_id IN (9,2,33,50,17,25,41,12) ORDER BY units_sold DESC;
WITH paired_items AS (SELECT DISTINCT l.order_id, v.product_id FROM order_items l JOIN product_variants v USING(variant_id) JOIN v_successful_sales s USING(order_id) WHERE v.product_id IN (9,2,33,50,17,25,41,12)) SELECT a.product_id,b.product_id,COUNT(*) FROM paired_items a JOIN paired_items b ON a.order_id=b.order_id AND a.product_id<b.product_id GROUP BY a.product_id,b.product_id;
```

Re-ran the PowerShell verification below. The expanded `node tests/previews.cjs` passed all 20 design, viewport and language runs, including slide controls, recommendations, all four new pages, a three-cup calculation and escaped message preview. The unit and native catalog selection passed 14 tests in 3.19s. Both schemas retained 150 orders. No resets or Flask edits.

Additional one-off Chrome checks from website with the same NODE_PATH used `node instance/bay-check.cjs` (seven screens × two languages × nine widths from 320 to 1440 including 1049×901, no document overflow, no axe-core WCAG 2.0/2.1 A/AA violations reported at 1440) and `node instance/bay-motion.cjs` (changing wave, steam and flight transforms, slide autoplay and scene pause confirmed in both languages). Reviewed the captures and updated only Preview 4 evidence after the title entrance. The inspection helpers are local only.

## What to try

Search in either language. Configure a large iced latte with oat milk and an extra shot (EGP 145). Add 250 g of House Blend Beans (EGP 190), choose Smouha and enter BREW15. The subtotal of EGP 335 less EGP 50.25 plus EGP 25 delivery comes to **EGP 309.75**. Switch from simulated decline to approval. Find the new demo order under Admin. Advance a status, reorder chai, receive it under Procurement, then check Inventory and the previous week's Sales.

The mock has nine products across all eight categories, all six zones and two promo examples (BREW15 and COFFEE5). Only cart lines persist in local storage per design. Language travels in the URL. Orders, stock operations and example sales are illustrative in-memory data. There are no accounts, addresses, real charges, live stock deductions or actual deliveries. Refresh resets dashboard changes. The server binds only to this computer and must be restarted after it stops.

## Verification

From the submission directory, the requested launch was `python -m http.server 8000 --bind 127.0.0.1 --directory website/design-previews`. Port 8000 was occupied by an existing Python server which returned “Page not found” for the preview URLs. Left that process untouched. Actual launch and checks follow.

```powershell
# Run in one PowerShell window from the submission folder
python -m http.server 8001 --bind 127.0.0.1 --directory website/design-previews

# In another, from the same folder
foreach ($path in '', 'preview-1/','preview-2/','preview-3/','preview-4/','preview-5/') {
    (Invoke-WebRequest "http://127.0.0.1:8001/$path").StatusCode
}
Set-Location website
node --check design-previews/store.js
node --check tests/previews.cjs
# This workstation has Chrome, Node and the global Playwright CLI with its Playwright module.
$env:NODE_PATH="$env:APPDATA\npm\node_modules\@playwright\cli\node_modules"
node tests/previews.cjs
& .\.venv\Scripts\python.exe -m pytest tests/application/test_unit.py tests/application/test_native.py::test_native_account_and_catalog -q
```

- Index and five direct routes returned HTTP 200. Both syntax checks succeeded.
- Chrome via Playwright checked English LTR and Arabic RTL at 390×844 and 1440×900. The first pass completed 20 flows. A concurrent rerun hit connection refusal and an image decode failure on simultaneous gallery loads. The committed smoke test visits one browser context at a time. **Final result: 20/20 flows passed, exit 0**, no failed loads, console errors or overflow in that run.
- Extra local check with `npm install --prefix instance --no-save --ignore-scripts --no-fund --no-audit --fetch-retries=0 axe-core@4.10.3` and `node instance/check-preview.cjs` (one-off inspection script in ignored local tooling). Chrome checked the index plus home, drink, cart, checkout and initial admin screens in both languages. No document overflow at 320, 768, 1024 and either 390 (English) or 1366 (Arabic) pixels. Axe returned zero violations on the 52 page/language combinations at the last width, using tags wcag2a, wcag2aa, wcag21a and wcag21aa. Reviewed desktop/mobile captures and representative inner screens visually. The design detector's cream palette warning is consistent with the approved warm, ivory and vanilla directions.
- Scope includes empty cart/search, cross-language queries, category selection, drink choices, bean weight and grind, cart quantity and reload, rejection of invalid promo, fee changes, exact discounted total, decline/retry, confirmation, admin views and actions, unavailable kettle, language key activation, keyboard radio navigation and item removal. It checks page width, decoded images, browser errors and local-only responses. The test refreshes the ten linked captures.
- Native regression returned **14 passed in 1.91s**. The catalog integration uses the restricted test runtime and read-only requests. Omitted write tests and rebuilds to preserve both schemas. No Phase 5 coverage or full assistive technology audit is claimed.

Read-only inspection used the saved setup login and verified the price list, zone names, fees and time ranges, promo rules and both order counts. Native MySQL84 8.4.11, 150 orders in each schema before and after, global trigger setting 0.

```powershell
Get-Service MySQL84
& 'D:\MySQL\MySQL Server 8.4\bin\mysql.exe' --login-path=finjan-setup --protocol=TCP --host=127.0.0.1 --port=3306 --default-character-set=utf8mb4 finjan -e "SELECT product_id, GROUP_CONCAT(price ORDER BY variant_id) FROM product_variants WHERE product_id IN (9,2,33,50,17,25,41,64,12) GROUP BY product_id; SELECT name_en,fee,min_minutes,max_minutes FROM delivery_zones; SELECT code,discount_value,minimum_amount FROM promo_codes WHERE code IN ('BREW15','COFFEE5'); SELECT (SELECT COUNT(*) FROM orders) AS dev_orders,(SELECT COUNT(*) FROM finjan_test.orders) AS test_orders,@@GLOBAL.log_bin_trust_function_creators;"
```

## Local asset sources

The 23 WebP files are original preview images generated with OpenAI image generation on 18–19 December 2026. The original three sheets contained photographic banners, illustrations and nine product stills. The original Alexandria print guided the panoramic cover. On 19 December three new triptychs replaced Preview 4’s illustrated products under `images/bayt/` with nine photorealistic 720×720 WebPs exported by FFmpeg. These are simulated café scenes. The cup favicon, interface line icons and animated SVG layers were authored for this project.

Local WOFF2 files came from the Fontsource npm packages. Each is distributed under SIL OFL 1.1 with the corresponding copyright and license text in [fonts](../design-previews/fonts/).

| Package | Version | Subset |
|---|---|---|
| @fontsource-variable/fraunces | 5.3.2 | Latin |
| @fontsource-variable/dm-sans | 5.3.1 | Latin |
| @fontsource-variable/alexandria | 5.3.1 | Arabic |
| @fontsource/aref-ruqaa | 5.3.1 | Arabic 700 |
| @fontsource/lalezar | 5.3.1 | Arabic 400 |

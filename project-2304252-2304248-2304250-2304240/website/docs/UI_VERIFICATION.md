# Bayt Al-Bun real website — Phase 4B verification

## Phase 5 regression

The Phase 5 gate repeated and expanded the real browser scenarios with price pagination, address editing and deletion, password relogin/logout, and accessibility checks on the full admin management and report forms. All six scenario runs passed with 478 screen and interaction checks, up from 430 in Phase 4B. Forty new captures from the actual isolated workflow are stored under `phase5/`. The original clean-demo Phase 4B captures remain available. See [Phase 5 verification and screenshots](PHASE5_VERIFICATION.md).

## Selection and review

The user explicitly selected Preview 4, Bayt Al-Bun (بيت البن), with the new realistic photographic hero on 19 December 2026.

- [Arabic storefront](http://127.0.0.1:5000/ar/) · [English storefront](http://127.0.0.1:5000/en/)
- [Arabic administration](http://127.0.0.1:5000/ar/admin/) · [English administration](http://127.0.0.1:5000/en/admin/). Use the public demo accounts in [SEED_DATA.md](SEED_DATA.md).
- Preserved design references: [photographic](http://127.0.0.1:8001/preview-4/?hero=photo&lang=ar) and [illustrated](http://127.0.0.1:8001/preview-4/?lang=ar).

The real website uses shared Jinja cards and fields, local CSS, local fonts and JavaScript for the photographic scene, carousel, calculator, contact-message preview and product-price presentation. The existing Flask routes, parameterized database access, authentication, authorization, stock validation, signed checkout and transaction procedures remain the authority for the customer and admin operations. Payment remains simulated. Featured and recommended items are curated and filtered for current availability. The FAQ queries active delivery zones. The contact preview is local and unsaved.

## Native environment and reproducible browser checks

The service was verified as MySQL84, MySQL 8.4.11, TCP 127.0.0.1:3306, using the native client at D:\MySQL\MySQL Server 8.4\bin\mysql.exe and private saved setup login path finjan-setup. Initial read-only query returned 150 orders in each schema and global trigger creation setting 0. After the interrupted session, MySQL84 was stopped and was restarted. The same read-only identity and counts were verified. No development schema reset or runtime grant changes were performed.

From the repository root, run the following only after verifying the disposable test schema and saved login ownership. The app server for review uses the development database and the test server on port 5001 verifies the restricted test database and account at startup. The browser test checks its explicit schema response header before performing writes.

```powershell
$website = '.\project-2304252-2304248-2304250-2304240\website'
& "$website\scripts\rebuild-db.ps1" -Database finjan_test -Reseed
& "$website\.venv\Scripts\python.exe" -m pytest "$website\tests\application" -q
& "$website\scripts\rebuild-db.ps1" -Database finjan_test -Reseed
Set-Location $website
& .\.venv\Scripts\python.exe scripts\compile-translations.py
node --check finjan/static/bayt.js
node --check tests/phase4b.cjs
# Start in a separate PowerShell window from website:
& .\.venv\Scripts\python.exe tests\phase4b_server.py
# In another window from website:
$env:NODE_PATH="$env:APPDATA\npm\node_modules\@playwright\cli\node_modules"
node tests/phase4b.cjs
# With the browser run finished, reseed only the test schema:
& .\scripts\rebuild-db.ps1 -Database finjan_test -Reseed
```

The Chrome browser suite uses the workstation's Playwright module and locally installed axe-core package under the ignored instance/node_modules directory. If absent, install axe-core locally using the same command from Phase 4A: npm install --prefix instance --no-save --ignore-scripts --no-fund --no-audit axe-core@4.10.3. The final review server is started separately from website with the command in BACKEND_SETUP.md. The preview server is independent.

## Coverage of the Phase 4B checks

- Native application regression suite, including independently reconciled checkout, rollback, refunds, role/ownership and report tests.
- Six Chrome scenarios at 1440×900, 768×900 and 390×844 in English LTR and Arabic RTL. Browsing, mixed-language search, price/category filters, availability, image decoding, page width, font families, sea motion, manual pause, carousel, reduced motion, accessible names and keyboard use, brew calculator, retained cup count on language switch and safe contact preview.
- Each browser scenario registers a disposable customer, logs in, edits the profile, saves a delivery address, customizes a large iced latte with oat milk and extra shot, changes cart quantities, checks persisted selections, adds 250 g house beans, quotes BREW15 for EGP 309.75, declines payment and retries with approval. Each checks the actual order history and cleared database cart. The mobile scenarios cancel placed orders; desktop and tablet scenarios fulfill through all allowed statuses. Password change logs the customer out.
- Each scenario signs in with the seeded test administrator, opens management screens for all nine tables, the recipe editor, stock movements, procurement, fulfillment and all six reports. Both desktop scenarios create a supplier, ingredient/equipment inventory record, category, product with image upload, variant, recipe, activation, option group/option, promotion and zone, then set a threshold, reorder, receive, adjust stock and cancel the next reorder. The native tests cover duplicate receipt idempotency, further validation and reconciliation.
- Automated axe-core WCAG 2.0/2.1 A/AA spot checks cover representative storefront, account, detailed product, cart, checkout, admin catalog, product management, inventory, report and brewing screens. These are automated checks in the listed widths, with manual screenshot inspection. Phase 5 still owns comprehensive concurrency, security, coverage and assistive technology review.

## Image and font provenance

All product and category images are original generated realistic café photographs, with a recurring Alexandria seaside setting, warm daylight, varied natural ceramics and textures. The nine product images for IDs 002, 009, 012, 017, 025, 033, 041, 050 and 064 are the approved 720-square Bayt Al-Bun photos from Phase 4A. An additional eight 3×3 contact sheets were generated with the image generation tool, one for each category, showing the eight relevant products plus a distinct group/category scene. Each used cell was exported with the grid boundary removed, to a roughly 410×410 WebP. We retained the approved nine higher-resolution photos and exported 55 remaining product photos and all eight category photos. The individual subjects and framing were inspected using these indexed contact sheets:

- [Hot coffee, iced coffee, espresso and specialty](phase4b/images-1.jpg)
- [Beans, flavored coffee, non-coffee and equipment](phase4b/images-2.jpg)

A read-only query through the actual development principal returned 72 seeded image paths. All existed on disk, decoded with Pillow and had distinct SHA-256 file hashes. The visual review compared each numbered crop with the corresponding item in SEED_DATA.md. Local uploads retain the existing validation and re-encoding route. The photographic hero is the approved generated asset, with an independent canvas and SVG animation layer using the scene coordinates. The placeholder is reserved for newly added products/categories without an image.

The local font files and their SIL OFL 1.1 licenses were copied from the approved preview. English uses Fraunces and DM Sans, and Arabic uses Lalezar 400 and Alexandria variable.

## Representative captures

The following captures come from the live Jinja website, including disposable native browser-test data where workflows required mutations.

| Screen | English | Arabic |
|---|---|---|
| Desktop home | [1440](phase4b/home-en-1440.jpg) | [1440](phase4b/home-ar-1440.jpg) |
| Tablet home | [768](phase4b/home-en-768.jpg) | [768](phase4b/home-ar-768.jpg) |
| Mobile home | [390](phase4b/home-en-390.jpg) | [390](phase4b/home-ar-390.jpg) |
| Searchable catalog | [Desktop](phase4b/menu-en-1440.jpg) | [Desktop](phase4b/menu-ar-1440.jpg) |
| Product customization and recommendations | [Desktop](phase4b/product-en-1440.jpg), [mobile](phase4b/product-en-390.jpg) | [Desktop](phase4b/product-ar-1440.jpg), [mobile](phase4b/product-ar-390.jpg) |
| Brewing calculator | [Tablet](phase4b/brew-en-768.jpg) | [Tablet](phase4b/brew-ar-768.jpg) |
| Database cart | [Mobile](phase4b/cart-en-390.jpg) | [Mobile](phase4b/cart-ar-390.jpg) |
| Signed checkout | [Desktop](phase4b/checkout-en-1440.jpg), [mobile](phase4b/checkout-en-390.jpg) | [Desktop](phase4b/checkout-ar-1440.jpg), [mobile](phase4b/checkout-ar-390.jpg) |
| Order confirmation/tracking | [Desktop](phase4b/order-en-1440.jpg), [seeded admin order](phase4b/order-admin-en-1440.jpg) | [Desktop](phase4b/order-ar-1440.jpg), [seeded admin order](phase4b/order-admin-ar-1440.jpg) |
| Admin catalog and real metrics | [Desktop](phase4b/admin-en-1440.jpg), [tablet](phase4b/admin-en-768.jpg), [mobile](phase4b/admin-en-390.jpg) | [Desktop](phase4b/admin-ar-1440.jpg), [tablet](phase4b/admin-ar-768.jpg), [mobile](phase4b/admin-ar-390.jpg) |
| Product editor | [Desktop](phase4b/manage-en-1440.jpg) | [Desktop](phase4b/manage-ar-1440.jpg) |
| Stock management | [Tablet](phase4b/inventory-en-768.jpg) | [Tablet](phase4b/inventory-ar-768.jpg) |
| Reports | [Desktop](phase4b/report-en-1440.jpg), [mobile](phase4b/report-en-390.jpg) | [Desktop](phase4b/report-ar-1440.jpg), [mobile](phase4b/report-ar-390.jpg) |
| Localized error | [Mobile](phase4b/error-en-390.jpg) | [Mobile](phase4b/error-ar-390.jpg) |

## Measured results

The first Phase 4B regression surfaced a permission error from a dashboard query against an ungranted view; the query was corrected to use the existing permitted stock table and threshold condition. The first browser workflow completed its underlying English desktop operations but reported accessibility contrast issues during the hero entrance and on an unclassed report button. The entrance audit now waits for the finite animation, the report button uses the primary style, and generic action contrast was corrected. Later visual checks also prompted the mobile menu, image sizing, grouped radio, scrollable recommendations and sign-up navigation refinements.

The next complete native run passed 33 tests in 13.44 seconds. All six subsequent Chrome scenarios passed 430 screen/interaction checks and the listed axe spot checks. Final refinements included the standalone localized error template and lazy evaluation of the authenticated user in templates. A new unit regression reproduced the earlier database outage handler failure with an existing session and verified localized HTTP 503 without exposing connection details.

**Application suite before the last visual refinements:** 34 passed in 13.21s, exit 0 (14 unit and 20 native integration cases). The final native rerun following the compact report filter and mixed-direction identifier refinements passed the same 34 tests in 12.92s.

**Final Chromium/Chrome browser suite:** exit 0, all six scenarios passed, with these measured counts:

| Locale | 1440×900 | 768×900 | 390×844 |
|---|---:|---:|---:|
| English | 95 | 61 | 59 |
| Arabic | 95 | 61 | 59 |
| Total | 190 | 122 | 118 |

Total 430 screen/interaction checks. The run reported clean axe spot checks for all six scenarios and verified local image decoding, layout width, no unexpected browser console errors, and the moving water, steam, birds, pause, carousel advancement and reduced-motion controls. The visible browser quote for the large iced latte with oat milk and extra shot plus 250 g house blend beans, Smouha and BREW15 was EGP 309.75 in both locales.

The final screenshot review prompted a compact responsive report-filter grid, English human-readable report-column names, EGP labels on money columns and isolated left-to-right order/record identifiers. A dedicated clean-demo capture pass used the already running development server for anonymous, read-only storefront and localized 404 pages, and the verified test server for seeded administration screens. The script was executed from the website folder using `node instance/phase4b-clean-captures.cjs` (local ignored inspection helper). No actual development customer/admin writes were performed by that helper.

The final clean capture pass reported six passes, one for each language and viewport, including all six reporting routes with human-readable headers, the compact daily sales filters and table, the seeded order identifier, and the localized 404 screen. The representative error and daily report screens returned zero axe spot-check violations. The refreshed storefront and administrator screenshots use the clean seed, and purchase/cart screenshots retain the actual disposable browser workflow.

The final native setup audit after reseeding only the test database returned:

| Schema | Orders | Products | Categories |
|---|---:|---:|---:|
| finjan | 150 | 64 | 8 |
| finjan_test | 150 | 64 | 8 |

The saved setup principal was finjan_setup@localhost, MySQL 8.4.11, global trigger setting 0. The review storefront in both languages and the two Preview 4 references returned HTTP 200. The test-only server was stopped after the tests. The real storefront on port 5000 and existing preview gallery on port 8001 remain available.

Python compilation, JavaScript syntax checks and pip check passed. A template catalog audit found translations for all 124 literal Jinja message keys. A Git candidate scan found no private .env values or excluded environment, upload and cache paths among 248 tracked/nonignored files before the handoff. Both SQL scripts and all static preview source files are unchanged.

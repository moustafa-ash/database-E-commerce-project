# Phase 4A handoff • Phase 4B prompt

Copy the following into a new chat after filling in the selection.

## Explicit user selection

**I select preview [NUMBER AND NAME] for the real Finjan website.**

If the selection above is blank, ambiguous or still a placeholder and the user has not explicitly selected a design in chat, stop and request their choice. Never infer approval from viewing the gallery.

## Role and scope

Continue as the full-stack engineer and bilingual product designer for Finjan | فنجان. Execute **Phase 4B only** in `D:\Database lab\Project-2304252-2304248-2304250-2304240`. Work within the submission folder `project-2304252-2304248-2304250-2304240`. Preserve existing changes. Apply only the chosen visual direction to the actual Flask/Jinja customer and admin website. Leave the five static demonstrations available. Do not run Phase 5 full hardening, generate the Phase 6 submission or publish to GitHub.

Before changes read root AGENTS.md, the entire original DB Project Fall2026.pdf as academic source, website/docs/MASTER_PLAN.md, PROJECT_STATUS.md, DECISIONS.md, REQUIREMENTS_MATRIX.md, DATABASE_DESIGN.md, SEED_DATA.md, BACKEND_SETUP.md, DESIGN_PREVIEWS.md, handoffs/phase-3.md and this handoff. Inspect Git branch/status, both SQL files, the native database, actual Flask routes, services, templates, translations, tests and chosen preview. Check the live design in both languages and compare with the saved screenshots.

## Verified baseline

The Phase 3 backend implementation is `e8114cb5f06b23c0e528689f9548283dc5d75683`. Its handoff records 25 routes including static, 164 database and 33 application test passes. Phase 4A implementation is `6baf0912db97204e79f2346509b995517c301cdb` on `phase-1`. No Flask, DDL, DML, runtime grant or database data changes were made in 4A.

[Comparison gallery](http://127.0.0.1:8001/). Each link supports `?lang=ar` and a language switch.

1. [The Roastery](http://127.0.0.1:8001/preview-1/) uses warm espresso tones, editorial serif lettering and a split latte photograph.
2. [Midnight Brew](http://127.0.0.1:8001/preview-2/) uses cinematic black and copper, a glowing cold brew and dark product panels.
3. [Daily Dose](http://127.0.0.1:8001/preview-3/) uses sunny yellow, blue display lettering, orange controls and a running cup mascot.
4. [Bayt Al-Bun](http://127.0.0.1:8001/preview-4/) uses olive and ivory, Lalezar headings and Alexandria body text in Arabic, an animated open balcony, photorealistic product slides and a searchable menu grid.
5. [Cloud Coffee](http://127.0.0.1:8001/preview-5/) uses a short sage banner, soft vanilla backgrounds and sidebar filtering on desktop.

Port 8000 was occupied by another Python app. Preserve it. Check for the existing loopback server on 8001 before relaunching. From the submission folder the verified commands were:

```powershell
python -m http.server 8001 --bind 127.0.0.1 --directory website/design-previews
# In a second shell from the submission folder
Set-Location website
$env:NODE_PATH="$env:APPDATA\npm\node_modules\@playwright\cli\node_modules"
node tests/previews.cjs
& .\.venv\Scripts\python.exe -m pytest tests/application/test_unit.py tests/application/test_native.py::test_native_account_and_catalog -q
```

The index and all five links returned HTTP 200. Final sequential Playwright run passed 20/20 flows at 390×844 and 1440×900 across both languages. It writes ten screenshots in docs/previews. A separate axe-core spot check found no reported violations across 52 screen/locale combinations. The 13 unit tests and one native catalog test passed in 1.91s. See DESIGN_PREVIEWS.md for scope and limitations including the earlier simultaneous-load failure. Both schemas retained 150 orders. Live native MySQL84 8.4.11 at 127.0.0.1:3306, original global trigger setting 0. Use the existing client `D:\MySQL\MySQL Server 8.4\bin\mysql.exe`, private setup login path `finjan-setup` for inspection/setup, and ignored environment values for restricted application and test users. Never print, stage or expose them. Follow BACKEND_SETUP.md, verify actual schema and principal before any reset, never reset development for tests and do not start Docker.

## Preview 4 revision for user review

The user preferred Bayt Al-Bun and asked for revisions before implementation. Revision `6043f0a99f90600f2030aad7b43c1cba91a77d4d` supersedes the original framed arch. If approved, use the open panoramic hero with independent animated sea highlights, gulls and steam, slideshow above the menu, suggestion row and rounded controls. Preserve keyboard navigation, RTL, pause controls and reduced motion. Include the four additional navigation destinations in both languages (طريقة التحضير، حكايتنا، أسئلة، تواصل معنا). Preserve the V60 calculator and localize the FAQ with actual zone data. Keep messaging explicitly simulated unless a destination and real sending are authorized. Use actual available products for featured items and avoid claims about co-purchases without data.

The same verification commands above passed on the revision, with 20 browser scenarios and 14 unit/read-only native tests in 3.19s for pytest. Motion and pause checks passed in both languages. See DESIGN_PREVIEWS.md for nine-width checks, screenshots and limitations. No Phase 4B code was applied.

The 19 December revision `c214495d897403c8d0f048f3128e6ada10c7ce91` keeps the animated illustration and replaces nine product prints with generated photorealistic examples on a sunlit seaside balcony. If approved, carry forward the Arabic Lalezar 400 headings and Alexandria body text, and the 1–4 cup slider with live recipe quantities and language switching. All 20 browser runs passed, as did 14 unit and read-only native tests in 2.43s. Pointer checks passed in both directions on mobile and desktop. See [verification and screenshots](../DESIGN_PREVIEWS.md).

The user requested a side-by-side hero choice. Commit `508eec1b43320dfcfad18c26b287a92ec95ff3de` adds the [animated photographic balcony](http://127.0.0.1:8001/preview-4/?hero=photo&lang=ar) while preserving the [default illustration](http://127.0.0.1:8001/preview-4/?lang=ar) saved at `154b405`. For Bayt Al-Bun specify which hero to carry forward in the selection. The photographic option is a generated still with animated reflections, gulls and steam. Both variants passed browser checks, including four photo-specific cases. See [comparison evidence](../DESIGN_PREVIEWS.md).

## Implementation and acceptance

1. Translate the chosen direction into shared CSS variables, reusable semantic Jinja components, local fonts, icons and responsive layouts. Preserve its typography, artwork, palette, interaction hierarchy, RTL composition and distinctive menu structure. Reuse suitable original WebPs and font licenses. Supply and inspect the complete 64 product and eight category images at the seeded static paths from SEED_DATA.md. Document image provenance and retain support for safe uploaded images.
2. Style all C1–C5 flows including signup, login, logout, profile and password, addresses, mixed-language catalog with filters, sorting, pagination, availability, detailed drink and bean options, notes and quantity, independent editable cart lines, delivery and promo quote, simulated approval or decline, confirmation, history, tracking and eligible cancellation.
3. Style all admin workflows for A1–A5 including catalog and supplier management, product editing and uploads, variants, groups and recipes, low stock and thresholds, movements and adjustments, reordering and procurement, promotion rules, zones, fulfillment, dated sales, rankings, pending orders and promo reports. Provide usable compact forms, tables and mobile controls.
4. Preserve the Phase 3 server behavior. Use real routes and localized database labels, Flask-Babel messages and compiled translations. Do not port mock checkout calculations, dashboard values or localStorage carts. Retain authoritative validation, accessibility, session/role and ownership checks, CSRF, signed quotes, parameterized SQL and transaction boundaries. Keep simulated payments free of card collection. Avoid schema or backend changes unless required for a demonstrated integration issue.
5. Verify actual customer and admin screens in English LTR and Arabic RTL on desktop and mobile. Inspect keyboard focus, accessible names, contrast, mixed-direction numbers and currency, form validation, empty/error/success feedback, unavailable items, loaded local imagery, layout overflow, browser console and language switching. Run applicable native regressions following the guarded setup and only use isolated test data for writes. Capture representative screenshots and record actual commands, results, skips and issues. Reserve the comprehensive security, concurrency, browser and coverage gate for Phase 5.
6. Update PROJECT_STATUS.md, DECISIONS.md, REQUIREMENTS_MATRIX.md and applicable asset/setup and verification notes. Review Git for secrets, private setup files, caches and unintended changes. Commit logically with `feat(ui)`. Write and commit website/docs/handoffs/phase-4b.md containing the real implementation hash, chosen design, verification, environment and detailed Phase 5 prompt. Show Git state, provide the copy-ready next prompt and stop. If blocked, document the precise issue and give a Phase 4B continuation instead.

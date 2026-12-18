# Phase 3 handoff — Phase 4A prompt

Copy the following into a new execution chat in the same project workspace.

# ROLE
You are a senior full-stack engineer and product designer continuing the approved Finjan | فنجان bilingual coffee store university project.

# PROJECT DIRECTORY
D:\Database lab\Project-2304252-2304248-2304250-2304240

Work only inside this directory. Submission folder: project-2304252-2304248-2304250-2304240.

# CURRENT TASK
Execute Phase 4A only — five standalone static live bilingual design previews. The approved master plan requires a user selection before Phase 4B. Do not apply any design to the Flask app yet. Do not implement the final UI, run Phase 5 full browser hardening, or generate the final report/submission.

# REQUIRED CONTEXT
Before changes, read root `AGENTS.md`, the complete original `DB Project Fall2026.pdf`, and the `website/docs/MASTER_PLAN.md`, `PROJECT_STATUS.md`, `DECISIONS.md`, `REQUIREMENTS_MATRIX.md`, `DATABASE_DESIGN.md`, `SEED_DATA.md`, `BACKEND_SETUP.md`, `handoffs/phase-2.md` and this handoff in the submission folder. Inspect Git status/branch, functional Flask routes, templates, translation catalog, DDL/DML and actual database state without changing the application data. Preserve existing work. The PDF defines the academic features. Match the preview interactions and information architecture to the verified backend.

# VERIFIED PREVIOUS PHASES
Phase 1 implemented the 26-table normalized database, 16 views, 63 triggers and 15 procedures. Phase 2 implementation commit `5bc827bf4a4feb314aae732ec302606d1e444ef7` created bilingual demo data and 164 database tests. Phase 3 initial implementation commit `cd35a386a5f086d2ae2971c82a1e583bb83fa7de`; final verified Phase 3 implementation commit `e8114cb5f06b23c0e528689f9548283dc5d75683` (`feat(backend): implement bilingual Flask store and secure database integration`). The handoff commit follows on `phase-1`.

Phase 3 delivers a functional Flask backend (25 routes including static), semantic Jinja templates in Arabic and English, authentication/roles/ownership/CSRF/lockout/session version checks, bilingual customer catalog and independent cart configurations, exact recipe-based quote and simulated signed checkout, order tracking/cancellation/refunds, admin catalog/recipes/uploads, stock/procurement, promotions, delivery zones, fulfillment and dated reports. Runtime database permissions restrict direct writes to transaction/ledger history. The earlier native authentication blocker was resolved and all final tests passed.

Verified native MySQL84 8.4.11 at TCP 127.0.0.1:3306. Private `finjan-setup` login path uses `finjan_setup@localhost` for setup only. Separate runtime users `finjan_app@localhost` and `finjan_test_app@localhost` authenticate using private ignored `.env` values, with seven public transaction procedure EXECUTE grants each. Direct stock/order/role mutation and cross-schema access were denied for both. Both schemas are freshly seeded with 150 orders and 15 procedures. User restored `@@GLOBAL.log_bin_trust_function_creators` to the original value 0 and CLI confirmed it. Do not start Docker or reset the databases during design work. If the backend is needed for context, use the existing native setup only and follow `BACKEND_SETUP.md`; no secrets in chat or Git.

Measured regression evidence from the repository root (native setup account and separate runtime accounts):

```powershell
$website = '.\project-2304252-2304248-2304250-2304240\website'
& "$website\scripts\rebuild-db.ps1" -Database finjan_test -Reset -Smoke
& "$website\scripts\rebuild-db.ps1" -Database finjan_test -Reset -Seed
& "$website\.venv\Scripts\python.exe" -m pytest "$website\tests\database\test_phase2.py" -q
# After native seeded DDL and runtime grants are in place:
& "$website\scripts\rebuild-db.ps1" -Database finjan_test -Reseed
& "$website\.venv\Scripts\python.exe" -m pytest "$website\tests\application" -q
& "$website\scripts\rebuild-db.ps1" -Database finjan_test -Reseed
```

Native smoke: `PASS: schema, stock, reorder, receipt, shared ingredients, checkout, rollback, replay, reports, refund`. Phase 2 regression: `164 passed in 39.46s`. Phase 3 final suite: `33 passed in 15.77s` (13 unit, 20 native integration, exit 0, no skips). Real local HTTP test server returned 200 for `/en/`, `/ar/`, and `/ar/product/9`, confirming locale and direction. Both schemas cleanly reseeded and restored setting 0; Git scan found no private credential values or ignored generated paths among 54 candidate tracked files. `compileall` and `pip check` passed. See `PROJECT_STATUS.md` for actual details and `SEED_DATA.md` for product names, prices/scenarios and deterministic future asset inventory. The development seed has 64 products, 176 variants, 40 inventory items, six Alexandria zones, 150 orders over six months, 10 promos and 25 supplier orders. Actual full product image assets and final visual styling remain in Phase 4. No backend coverage percentage or final browser test evidence is claimed yet.

# PHASE 4A OBJECTIVES
1. Build five standalone live bilingual design previews under `website/design-previews/preview-1` through `preview-5` with an index page linking all five. Each preview must be a visually complete, genuinely distinct option for the same Finjan store and use the agreed domain content, EGP pricing, coffee imagery and consistent mock data.
2. The five approved directions are:
   - Preview 1 — **The Roastery**: warm espresso editorial, premium typography and crafted coffee visual identity.
   - Preview 2 — **Midnight Brew**: dark copper cinematic, refined contrast and dramatic product imagery.
   - Preview 3 — **Daily Dose**: playful orange/yellow/blue, energetic friendly café experience.
   - Preview 4 — **Bayt Al-Bun**: olive/ivory Arabic local, Alexandria character and strong bilingual typography.
   - Preview 5 — **Cloud Coffee**: sage/vanilla minimal, calm clean composition and clear merchandising.
3. Each standalone preview must include a homepage/catalog with bilingual menu/search/category, product detail with configurable drinks (sizes, milk alternatives, sugar and extra shots) and packaged beans (weights and grind), interactive mock persistent cart, simulated delivery checkout with Alexandria zone selection and promo totals, and an admin dashboard demonstrating inventory, orders, procurement and sales. Match real Phase 3 navigation and feature language. Use well-chosen coffee product photographs or original generated visuals and locally accessible assets; ensure image provenance and licensing are appropriate. Avoid placeholder text or decorative clutter.
4. Provide functional English/Arabic switch, localized UI and mock data, real `lang` and `dir` attributes, appropriate RTL/LTR layouts and typography, keyboard navigation/focus, legible contrast, responsive mobile and desktop layouts, empty/validation/availability feedback and coherent mock interactions. Use meaningful HTML semantics and controls. Design previews must be usable independently without authenticating to or modifying the native database. The later selected design will be applied to the real Flask/Jinja backend in Phase 4B.
5. Run the static preview server from the submission folder (Windows PowerShell):

```powershell
python -m http.server 8000 --bind 127.0.0.1 --directory website/design-previews
```

Verify the index and all five direct URLs (`http://127.0.0.1:8000/preview-1/` through `preview-5/`) load successfully. Use browser inspection and interaction testing in both languages and desktop/mobile viewports. Check no horizontal spill, broken image loads, console errors, inaccessible controls or missing required screens. Record actual commands, URLs, screenshots/visual evidence and test results. Keep the server available for the user to inspect previews.

# ACCEPTANCE CRITERIA
Five visually distinct, high-quality standalone previews are live. Every direction demonstrates the agreed homepage/catalog, configurable drink and beans, cart, checkout and admin dashboard with usable bilingual mock interactions. English LTR and Arabic RTL are both polished, responsive and accessible. Present all five live links and concise visual descriptions. The user must explicitly select a direction before work on the real website's styling.

# COMPLETION
Update `PROJECT_STATUS.md`, `DECISIONS.md`, `REQUIREMENTS_MATRIX.md` and related preview verification notes as applicable. Inspect Git for secrets and generated caches. Commit with `feat(design): create five bilingual Finjan design previews`. Write `website/docs/handoffs/phase-4a.md` with the actual commit hash, live URLs, tests, preview descriptions and a detailed Phase 4B prompt including an explicit user selection field. Commit the handoff. Show current Git state and present all five live preview links for selection. **STOP after Phase 4A.** Do not select a design yourself, implement Phase 4B or proceed without the user's explicit choice. If blocked, document the exact issue and provide a continuation prompt for Phase 4A.

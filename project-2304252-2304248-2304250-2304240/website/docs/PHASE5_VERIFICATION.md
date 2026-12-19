# Phase 5 verification and hardening

The verification targets the installed MySQL84 8.4.11 server on TCP 127.0.0.1:3306 and the existing restricted runtime principals, with Phase 4B Bayt Al-Bun design selected by the user. Test mutations are confined to `finjan_test` and its isolated upload directory.

## Reproduction

Install the pinned test requirements and browser prerequisites in [BACKEND_SETUP.md](BACKEND_SETUP.md) and [UI_VERIFICATION.md](UI_VERIFICATION.md). The submission-root command is:

```powershell
& .\website\.venv\Scripts\python.exe website\scripts\verify.py
```

The gate uses `rebuild-db.ps1 -Database finjan_test -SmokeExisting` for the original smoke script and `-Reseed` between test groups. The standalone native SQL suite uses the setup login path and independent connections. The application tests use the restricted test principal. The browser server checks its own schema and principal and identifies itself via a test-only header. The single-command script checks schema names, fixture counts, runtime grants, development checksums and the original global setting. It also runs pip check, Ruff syntax/import/error lint and formatting checks, and Node syntax validation.

## Native and application evidence

The initial sandboxed localhost connection could not reach MySQL. Native access through the authorized command execution confirmed the `MySQL84` service running, actual setup principal `finjan_setup@localhost`, version 8.4.11, and global `log_bin_trust_function_creators=0`. The 26 tables, 16 views, 63 triggers and 15 procedures in each schema matched the names declared by `database_DDL.sql`. Both restricted runtime accounts authenticated to their respective schemas and had seven public procedure EXECUTE grants. The development seed initially had 150 orders.

| Check | Measured result |
|---|---|
| Original Phase 1 native smoke | PASS: schema, stock, reorder, receipt, shared ingredients, checkout, rollback, replay, reports, refund |
| Native Phase 2 regression | 164 passed in 40.01s |
| Application unit and restricted native integration suite | 58 passed in 36.43s |
| Backend statement coverage | 854 of 896 statements, 95.31% (required 85%) |
| pip check, Ruff lint and format, browser test syntax | All passed, 15 Python files formatted |

Coverage per Python module from pytest-cov:

| Module | Statements | Missed | Coverage |
|---|---:|---:|---:|
| `__init__.py` | 91 | 4 | 96% |
| `accounts.py` | 65 | 2 | 97% |
| `admin.py` | 248 | 11 | 96% |
| `db.py` | 59 | 2 | 97% |
| `repository.py` | 54 | 1 | 98% |
| `routes.py` | 198 | 13 | 93% |
| `services.py` | 118 | 8 | 93% |
| `validation.py` | 63 | 1 | 98% |

## Extended verification scope

- A1–A5: live admin CRUD and image validation, recipes, thresholds/adjustments, reorders, receipt/cancel, promotion eligibility and authenticated reports reconciled to native paid orders and dated facts.
- C1–C5: signup, role injection and duplicate registration, login throttling, localized profile XSS escaping, exact password length enforcement, password revocation, expired session, address ownership, mixed-language search, independent configured cart lines and rollback when invalid options are submitted. Checkout tests exercise invalid or expired signed quotes, cross-customer token reuse, price/fee/promotion changes, approval and decline, payment reconciliation, exact stock restoration and historical refund state.
- Real separate native connections exercise concurrency on last available ingredient, final promo usage, duplicate reorders and receipts. Separate Flask test clients concurrently submit the same signed quote, concurrently cancel the same order and concurrently receive a pending supplier order. The assertions cover a single order, matched paid total, one refund with per-item movement reconciliation and one receipt ledger entry.
- CSRF, security response headers, cookie flags, unauthorized routes, cross-schema and direct historical/runtime write denials, oversized requests, invalid inputs, malicious SVG/HTML/GIF image uploads, required form values, Unicode and special characters. The asset and translation test verifies all literal Jinja translation calls, literal backend error/flash messages, administrator form/table labels and 72 distinct decoded WebPs at actual seed paths.

The coverage measurement includes Flask request-level tests against native MySQL and unit tests, using pytest-cov's statement coverage. SQL integrity and transactions have their own native regression suite.

## Complete real browser evidence

The gate started the test-only Flask server and ran `node tests/phase4b.cjs` using local Chrome and Playwright. Every scenario performed a real purchase against the disposable schema, including the approved large iced latte with oat milk and extra shot, 250 g beans, EGP 335.00 subtotal, EGP 25.00 fee, EGP 50.25 BREW15 discount and EGP 309.75 total. Decline and retry, order tracking, account lifecycle and administration were verified. Desktop scenarios exercised all admin management writes; mobile scenarios exercised order cancellation and the compact admin menu. The script checks document language and direction, decoded images, no horizontal document overflow, no unexpected console/page errors, keyboard controls, motion and pause, reduced motion, accessible names and contrast through axe WCAG 2.0/2.1 A/AA audits. The assertions also traverse all six report types and all nine management forms in both languages and all sizes.

| Language | Viewport | Checks | axe reported violations |
|---|---|---:|---:|
| English | 1440 × 900 | 103 | 0 |
| Arabic | 1440 × 900 | 103 | 0 |
| English | 768 × 900 | 69 | 0 |
| Arabic | 768 × 900 | 69 | 0 |
| English | 390 × 844 | 67 | 0 |
| Arabic | 390 × 844 | 67 | 0 |
| Total | Six scenarios | 478 | 0 |

Forty JPEG captures from the actual test workflow are present under `phase5/`. Representative captures were additionally visually inspected for the approved hero, layout, account forms, reports, stock and checkout. The browser data is fictional and disposable, so later admin captures reflect products created by earlier desktop scenarios; the earlier Phase 4B clean-demo captures are retained in [UI_VERIFICATION.md](UI_VERIFICATION.md).

| Screen | English | Arabic |
|---|---|---|
| Home desktop | [English](phase5/home-en-1440.jpg) | [Arabic](phase5/home-ar-1440.jpg) |
| Home mobile | [English](phase5/home-en-390.jpg) | [Arabic](phase5/home-ar-390.jpg) |
| Product configuration | [English](phase5/product-en-1440.jpg) | [Arabic](phase5/product-ar-1440.jpg) |
| Account and address | [Profile](phase5/profile-en-1440.jpg) | [Addresses](phase5/addresses-ar-1440.jpg) |
| Mobile cart | [English](phase5/cart-en-390.jpg) | [Arabic](phase5/cart-ar-390.jpg) |
| Mobile checkout | [English](phase5/checkout-en-390.jpg) | [Arabic](phase5/checkout-ar-390.jpg) |
| Desktop order | [English](phase5/order-en-1440.jpg) | [Arabic](phase5/order-ar-1440.jpg) |
| Mobile admin | [English](phase5/admin-en-390.jpg) | [Arabic](phase5/admin-ar-390.jpg) |
| Tablet inventory | [English](phase5/inventory-en-768.jpg) | [Arabic](phase5/inventory-ar-768.jpg) |
| Promo usage report | [English](phase5/report-en-1440.jpg) | [Arabic](phase5/report-ar-1440.jpg) |

## Final gate, database state and local review

The submission-root `verify.py` command finished with `Phase 5 verification passed`, exit 0. There were no skipped or failed required cases. The final gate compared all 26 development table checksums to the initial values and verified an exact match, and verified the original global trigger setting and project setup identity. The test schema was reseeded and the isolated browser process stopped. Both restricted runtime principals still have seven public procedure grants. A subsequent native query returned:

| Schema | Orders | Products | Categories |
|---|---:|---:|---:|
| `finjan` | 150 | 64 | 8 |
| `finjan_test` | 150 | 64 | 8 |

`@@GLOBAL.log_bin_trust_function_creators=0`. The existing Phase 4B Flask process was restarted with the verified implementation and confirmed HTTP 200 with `lang="en" dir="ltr"` on `/en/` and `lang="ar" dir="rtl"` on `/ar/`. The preserved photographic and illustrated Preview 4 URLs also returned 200. The DDL, DML, templates, CSS, JavaScript assets and five saved preview sources have no Phase 5 modifications. The staged implementation scan found zero private `.env` value matches or excluded paths among 18 files. The Phase 5 implementation commit is `b240849088ec2ca80d698d543fc2ec7bd8dee536`.

Phase 5 verifies the already installed native schema and exercises its original smoke script with clean fixtures. The separate fresh DDL creation and full README reproduction, including authorized DBA steps when required, are Phase 6 acceptance work. Automated accessibility checks and sampled visual inspection provide evidence for the tested screens and viewports.

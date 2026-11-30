# Backend implementation report

## 2026-11-30 — Review and implementation in progress

Reviewed the repository README, planned app layout, existing settings, migrations,
catalog models/views/serializers/tests, accounts skeleton, and generated OpenAPI.
Existing functionality: public category/product list and product details, category
filtering, custom Django User, SQLite, Django admin, and eight catalog tests.
The pre-existing untracked root .gitignore is being preserved.

Scope: session authentication, registration/profile/password management, saved
authenticated carts, stock-aware orders/history/cancellation, catalog search and
translations, EN/ES/SL language selection, regenerated OpenAPI and frontend guide.
Keep the existing API list shapes and catalog URLs. Use Django/DRF conventions;
no payment provider, guest checkout, or separate inventory/payment framework.
All changes remain local and uncommitted. Verification results will be added here.


## Implementation checkpoint

Added account APIs with CSRF-protected session login/registration, safe profile
updates, password changes and expiring single-use password reset links. Added
database email uniqueness, cart quantity constraints, saved carts, atomic checkout
with conditional stock deductions, order snapshots and idempotent cancellation.
Added EN/ES/SL cookies/header negotiation, optional catalog translations, gettext
catalogs, catalog search/ordering, read-only order administration, and migrations.
Added account, CSRF, ownership, cart, rollback, order and translation regression tests.
Django system check passed; migrations generated. Full test execution is next.

GitHub checked through its REST API after browser/SSH access failed. Its default
branch latest revision is 21422bb; the local backend work is newer (7ef27a7).
Implementation follows the supplied local checkout without fetching or overwriting it.


## Local database migration

Preflight found no duplicate nonempty emails or negative product prices. Backed up
SQLite to `.local/db-before-framework-20261130-133553.sqlite3` (ignored local artifact), then applied all
new migrations successfully. Existing data preserved: 1 user,
6 products and 3 categories.


## Completed foundation — 2026-11-30

| Area | Completed behavior |
| --- | --- |
| Accounts | Register and log in with Django sessions; logout; safe profile read/edit; password hashing and validation; password change; one-hour, single-use reset tokens; generic reset responses; case-insensitive nonempty email uniqueness in serializers and database; graceful uniqueness-conflict handling. |
| Security boundaries | CSRF required for anonymous auth/language POSTs and authenticated writes; server-controlled privileges, ownership, prices and totals; users cannot read/edit another user's cart or orders. |
| Catalog | Existing list/detail URLs and array shapes retained; active products only; category filter; search over all language text; name/price/date ordering; product price database constraint. |
| Cart | Persistent per-user items; incremental add; absolute quantity update; remove/clear; quantities 1–999 with stock checks; current prices, EUR totals and availability flags. |
| Orders | Shipping address validation; atomic whole-cart checkout; current server prices and stock revalidation; stock deduction and cart clearing; historical product-name/price snapshots; private history/detail; cancellation with one-time stock restoration. |
| Languages | en/es/sl negotiation with LocaleMiddleware, Accept-Language and persistent language cookie; optional category/product translations and original-text fallback; Spanish and Slovenian PO/MO catalogs for custom messages. |
| Admin | Existing catalog administration includes translation fields; order browsing and snapshots are read-only to protect stock accounting. |
| Configuration | Session-only DRF authentication, private-by-default API permissions, environment-controlled local settings, frontend reset URL, console email and one-hour reset expiry. |
| Frontend handoff | Regenerated validated OpenAPI with separate request/response components and required CSRF header on every mutation; backend README includes endpoint table, fetch example, error semantics, language behavior, setup and verification instructions; linked from repository README. |

### Final verification

- `python manage.py test --verbosity 1`: **35 tests passed** (including the original eight catalog tests).
- Tests cover registration/login/logout, safe profile fields, email uniqueness,
  password changes/reset/expiration/reuse, weak passwords, real CSRF enforcement,
  cart ownership/quantities/totals, checkout rollback, sequential competing buyers,
  order snapshots/cancellation/ownership, catalog search, and language negotiation.
- `python manage.py check`: no issues.
- `python manage.py makemigrations --check --dry-run`: no missing model migrations.
- `python manage.py migrate --check`: all local migrations applied.
- `python manage.py spectacular --file openapi.yaml --validate --fail-on-warn`:
  successful, no warnings. Contract has **18 routes** and **14 mutating operations**;
  all mutations declare the CSRF header and safe user responses omit passwords.
- Read-only smoke checks against the migrated local database returned HTTP 200 for
  categories, products, CSRF bootstrap, language, live schema and Swagger docs.
- `git diff --check`: clean.
- GitHub README matched the original local README. The remote default tree contained
  README.md and benotov_file.md (the local checkout already included newer backend work).

### Scope and next work

The framework is ready for the classmates' frontend integration. Cart/checkout
requires login. There is no guest cart, payment collection, delivery/tax calculation,
email verification, or fulfillment workflow yet. Reset emails print to the server
console; the frontend must implement the reset-password screen and its own UI
translations. Actual product translations are editable content and were not invented
for existing products. Language selection is a browser cookie, not a user-profile
preference. Catalog and order lists are intentionally unpaginated for this small project.

SQLite is the tested database. Conditional stock updates and atomic rollback are
covered, but PostgreSQL and true simultaneous-writer load tests were not run.
SQLite may reject concurrent writes with database-lock errors; no background jobs,
extra service layers or payment/inventory framework were added. Public deployment
hardening and email delivery/rate limiting can be addressed when deployment is in scope.

All source changes are local and uncommitted. No commit, push, publish or deploy was
performed. The original untracked root .gitignore was left unchanged. The ignored
SQLite backup is listed above. Continue appending dated implementation and validation
entries here as the project grows.

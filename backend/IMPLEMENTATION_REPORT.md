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


## 2026-11-30 — Language switching verification and frontend example

Reviewed the complete language flow: LocaleMiddleware, language API, cookie settings,
compiled translations, and category/product/cart serialization. The API now takes
its valid language choices directly from Django's `LANGUAGES` setting to keep the
configuration and validation consistent. Added explicit GET/POST behavior to OpenAPI.
Added seven integration tests covering real CSRF-protected switches, all three
languages, cookie persistence and isolation, header negotiation, invalid input,
per-field translation fallback, translated errors, and authenticated cart contents.
Verification results are recorded below.

### Simple frontend example for the team

Use `en` for EN, `es` for ES, and **`sl` for SLO**. Serve this HTML on the same origin
as Django, or configure the frontend development server to proxy `/api/` to Django.
Opening an HTML file directly with `file://` will not work for these relative URLs.
This works for visitors and signed-in users.

The example reads the current language on load, saves a selection with a fresh CSRF
token, then reloads translated products. It also translates one frontend heading
to show where the frontend's own dictionary belongs.

```html
<select id="language" aria-label="Language" disabled>
  <option value="en">EN</option>
  <option value="es">ES</option>
  <option value="sl">SLO</option>
</select>
<h2 id="heading"></h2>
<ul id="products"></ul>
<p id="message" role="status"></p>

<script type="module">
const select = document.querySelector('#language');
const message = document.querySelector('#message');
const labels = { en: 'Products', es: 'Productos', sl: 'Izdelki' };

async function request(path, options = {}) {
  const response = await fetch('/api/' + path, {
    ...options, credentials: 'same-origin',
  });
  // CSRF errors may be HTML, so check the status before parsing JSON.
  if (!response.ok) throw new Error(`Request failed (${response.status}).`);
  return response.json();
}

async function refresh() {
  const { language } = await request('auth/language/');
  select.value = language;
  document.documentElement.lang = language;
  document.querySelector('#heading').textContent = labels[language];
  const products = await request('products/');
  document.querySelector('#products').replaceChildren(...products.map(product => {
    const item = document.createElement('li');
    item.textContent = `${product.name}: ${product.description}`;
    return item;
  }));
}

select.addEventListener('change', async () => {
  select.disabled = true;
  message.textContent = '';
  try {
    // Fetch a fresh token, including if login has rotated it since page load.
    const { csrfToken } = await request('auth/csrf/');
    await request('auth/language/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrfToken },
      body: JSON.stringify({ language: select.value }),
    });
    await refresh();
  } catch (error) {
    message.textContent = error.message;
  } finally {
    select.disabled = false;
  }
});

try {
  await refresh();
  select.disabled = false;
} catch (error) {
  message.textContent = error.message;
}
</script>
```

The browser stores/sends `django_language` automatically; no localStorage or
manual cookie handling is needed. The cookie lasts one year and overrides the
browser's `Accept-Language` header. Without a supported cookie/header, Django uses
English. Unsupported POST codes (including `SLO`) return 400; missing CSRF returns
403. API responses identify their language with `Content-Language`.

Enter product/category `name_en`, `name_es`, `name_sl` and corresponding
`description_*` translations in Django admin. The response still uses the same
`name` and `description` JSON fields. Each missing translation falls back to the
original stored field, so an untranslated product may look unchanged when switching.
Refetch categories and the cart too if they are visible. Historical order item
names remain in the checkout language. Translate frontend menus/buttons/errors in
frontend dictionaries; the backend does not generate those UI translations.


### Language follow-up verification

- `python manage.py test --verbosity 1`: **42 tests passed**, including seven new
  browser-flow language integration tests with real CSRF enforcement.
- `python manage.py check`: no issues.
- `python manage.py makemigrations --check --dry-run`: no model changes/migrations needed.
- OpenAPI regenerated and validated with `--validate --fail-on-warn`: no warnings.
- `git diff --check`: clean.
- The HTML/JavaScript example is a frontend handoff snippet; its API sequence is
  covered by the integration tests. It has not been run inside the classmates' frontend.
- No existing store data was changed. This follow-up remains local and uncommitted.


## 2026-11-30 — Visual database schema exports

Added `docs/database/schema.dbml` (six main store tables),
`docs/database/schema-full.dbml` (all 15 Django/application tables), and
`docs/database/schema.sql` (exact SQLite DDL with indexes and constraints).
All exports contain schema only: no user records, password hashes, sessions or
product data. The source database was opened read-only and was not modified.

Added `scripts/export_schema.py` to regenerate the exports with Python's standard
library after future migrations. Added `docs/database/README.md` with dbdiagram.io
instructions, a simple relationship diagram, and notes explaining the difference
between the visual DBML representation, exact SQLite constraints and Django ORM
CASCADE/PROTECT behavior. No schema has been uploaded or published.

Validation: the SQL export recreated the same schema objects, columns and foreign
keys in a fresh in-memory SQLite database, with zero rows in every table. The
focused and full DBML exports parsed successfully with the official @dbml/cli
validator. That temporary validation tool was fetched through npx; no package or
runtime dependency was added to the project. Its optional connector dependencies
emitted Node-version warnings, but both local diagram validations completed.
These follow-up changes remain local and uncommitted.


## 2026-12-03 — Slovenska navodila za Marka in Lizo

Dodana datoteka `NAVODILA_ZA_FRONTEND.md` v glavni mapi projekta in povezava iz
glavnega README. Vodič je namenjen začetnikoma: razloži HTML/CSS/JavaScript,
odpiranje projekta, zagon že pripravljenega backenda, pripravo okolja Windows,
zagon v Ubuntu/WSL ter izdelavo treh datotek za prvi prikaz izdelkov.

Primer uporablja `backend/apps/catalog/static/trgovina/` in obstoječi Django
razvojni strežnik na `http://localhost:8000/static/trgovina/index.html`, zato za
prvi prikaz ne potrebuje dodatnega strežnika ali nastavitev CORS. Vodič vsebuje
kopirljive primere, pričakovani rezultat, vrstni red nadaljnjega dela, predlog
delitve nalog, pomoč pri napakah ter povezavo na primer menjave jezika.

Spremembe so samo dokumentacija. Primeri frontenda so zapisani v vodiču; dejanska
stran še ni ustvarjena. Obstoječa koda, podatki in prejšnje lokalne spremembe so
ohranjeni. Ni bilo commita, pusha, objave ali namestitve v javno okolje.

Preverjeno: povezave med primeri HTML/CSS/JavaScript (imena datotek in ID-ji),
skladnja JavaScripta z `node --check`, obstoječa nastavitev za razvojno streženje
statičnih datotek in uspešen odziv `/api/products/` z zahtevanimi polji.
`git diff --check` je uspešen. Primer ni bil preizkušen v brskalniku na računalnikih
Marka in Lize; prvotna priprava njunega okolja je opisana kot korak skupaj z Benom.


## 2026-12-21 — Cycle 3: remaining backend issues and frontend connection

Branch `backend` was fast-forwarded to `main` (PR #65) before this work.

| Issue | Change |
| --- | --- |
| #41 Seznam poslovalnic – BACKEND | New `stores` app: `Store` model, admin, public `GET /api/stores/` (optional `city`) and `/api/stores/{id}/`. |
| #44 Ocena in mnenje – BACKEND | `Review` model (rating 1–5, comment, one per user and product, DB constraints); public `GET` and authenticated, CSRF-protected `POST /api/products/{id}/reviews/`; products expose `rating_average` and `review_count`; authors shown by first name only. |
| #46 Slike produktov – BACKEND | Product and category `image` accept a URL or a path served with the frontend (e.g. `/marko-slike/tek.jpg`). |
| #19 Menu, #21/#24 Opisi – BACKEND | Categories expose `slug` and `image` for the menu and category tiles; products can be filtered with `category_slug`; translated descriptions already present. |
| #29 Prijava, #31 Registracija/profil – BACKEND | Login accepts an email address; registration works with email + password only (username defaults to the email); profile has `phone`, `address`, `postal_code` (4 digits) and `city` for Liza's profile form. |
| #33 Pozabljeno geslo – BACKEND | Reset link now opens the existing frontend page `pages/pozabljeno-geslo.html?uid=…&token=…` (`PASSWORD_RESET_PATH`). |
| #27, #35, #37 Košarica, naročila, jezik – BACKEND | Already complete in cycle 2; verified again by the test suite. |
| Integration | Django serves `frontend/` at `/` in development (same origin, no CORS). Shared `frontend/js/esport-api.js`; new `pages/izdelki.html`; product detail, registration, login, forgotten password, profile and language selection now use the API. |
| Demo data | `python manage.py seed_demo [--users]`: 6 categories, 18 products (SL/EN/ES), 3 stores, demo customer and reviews. |

Deferred to cycle 4 (frontend, see board): cart page (#28), order history page (#36),
review form (#45), store list page (#42), individual product photos (#47).

### Verification

- `python manage.py test`: **54 tests passed** (42 from cycle 2 + 12 new); OpenAPI now has **21 routes** (was 18).
- `python manage.py check` and `makemigrations --check`: no issues.
- `spectacular --validate --fail-on-warn`: OpenAPI regenerated without warnings.
- Manual browser check on <http://localhost:8000/>: category list → product list and
  search → product detail with reviews; email login, profile load/save, logout;
  SL/EN switching re-fetches translated product names.


## Cycles 4 to 6: purchase, order tracking and demo

These cycles are finished in code and not yet merged to `main`. The tasks, their owners
and their state are in `docs/SCRUM.md`.

| Area | Change |
| --- | --- |
| Payment (cycle 4) | `Order` has `payment_method` and `payment_status`; new `Payment` model (migration `orders/0002_payment`). New route `POST /api/orders/{id}/pay/` with three test cards in `payment_gateway.py`. A declined card returns 402 and is stored; the customer can try again. Only the last four card digits are stored. |
| Order services (cycles 4 and 5) | `orders/services.py` holds `place_order`, `pay_order`, `advance_order` and `cancel_order`. Views, admin and `seed_demo` use the same functions. |
| Order tracking (cycle 5) | Statuses `processing`, `shipped` and `delivered`; `OrderStatusEvent` stores each step (migration `orders/0003_order_tracking` also fills the history of older orders). Admin actions move an order one step or cancel it with stock return and refund. |
| Frontend (cycles 4 and 5) | Cart page and cart dropdown, checkout, order page with card form and timeline, order list, review form, store list. Shared header and footer, three languages and three themes on all pages. |
| Catalog (cycle 5) | One SVG illustration per product and Spanish product descriptions in `seed_demo`. |
| Demo data (cycle 6) | `seed_demo --users` creates four orders for the demo customer when that customer has no orders and an empty cart. It creates the staff account `admin@esport.si` only when `DEBUG` is on. A second run keeps the stock that orders have changed. |
| Settings (cycle 6) | `DJANGO_DEBUG=false` requires `DJANGO_SECRET_KEY` and marks the session and CSRF cookies as `Secure`. |
| Product admin (cycle 6) | Stock is no longer editable in the product list, because saving the list could restore stock that was sold in the meantime. |
| Browser tests (cycles 4 and 5) | Playwright tests in `e2e/`, with `requirements-dev.txt`. `requirements.txt` is unchanged. |
| Documentation (cycle 6) | Updated READMEs, frontend guide and screenshots; new demo script `docs/PREDSTAVITEV.md`. |

### Verification

- `python manage.py test`: **76 tests passed** (54 from cycle 3 + 22 new).
- `python manage.py test e2e --pattern "e2e_*.py"`: **41 browser tests passed** in Chromium.
- `python manage.py check` and `makemigrations --check --dry-run`: no issues.
- `spectacular --validate --fail-on-warn`: no warnings. OpenAPI now has **22 routes** (was 21).
- The quick start from the root README was run in a clean copy with a new virtual environment.
  The demo script was then run in Chromium against that copy; every step showed the text it names.

### Known limits

- Payment is simulated. There is no real payment provider, shipping charge, tax or real email delivery.
- An unpaid card order keeps its stock until the customer or staff cancel it.
- Two simultaneous payments of one order are not tested. SQLite allows one writer at a time.
- Only Chromium is tested.
- In admin, model names, field names and order statuses are in English. The order actions
  and messages are translated.

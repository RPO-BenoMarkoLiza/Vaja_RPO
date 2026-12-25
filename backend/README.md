# RPO web store backend

Django + Django REST Framework, SQLite for local development, session/cookie
authentication, drf-spectacular OpenAPI. No additional runtime packages were added.
The existing pinned dependencies in `requirements.txt` are preserved.

## Run locally

```bash
cd Vaja_RPO/backend
source .venv/bin/activate          # Windows: .venv\Scripts\activate
# For a new environment: python -m venv .venv, activate, then:
# python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo --users # demo products, stores, accounts, reviews, orders
python manage.py createsuperuser   # only if you need your own admin account
python manage.py runserver
```

- **Web store (frontend + API on one origin): <http://localhost:8000/>**
- Admin: <http://localhost:8000/admin/>
- Interactive API: <http://localhost:8000/api/docs/>
- Live schema: <http://localhost:8000/api/schema/>
- Frontend contract: `openapi.yaml`
- Implementation history and verification: `IMPLEMENTATION_REPORT.md`
- [Database schema exports and diagram instructions](docs/database/README.md)

Use admin to manage categories, products, stock, prices and optional translations.
Price and active state can be edited in the product list. Stock is edited on the page
of one product, because saving the whole list could restore stock that was already sold.
Orders, payments and the order history are read-only in admin so manual edits cannot
silently bypass stock accounting. Staff change an order only with the admin actions below.

## Demo data

`python manage.py seed_demo` loads 6 categories, 18 products and 3 stores. With `--users`
it also creates two accounts, three reviews and four orders. You can run it again: it updates
the demo texts, prices and pictures, makes the demo products active again, and leaves
existing stock, passwords and orders as they are.

| Account | Login | Created |
| --- | --- | --- |
| Demo customer | `demo@esport.si` / `DemoEsport2026!` | always with `--users` |
| Staff (superuser) | `admin@esport.si` / `AdminEsport2026!` | only when `DEBUG` is on |

**Both passwords are public. Use these accounts only for demos on your own computer.**
A staff account made with `DEBUG` on stays in the database, with its known password, when
you turn `DEBUG` off later. Delete it or change its password before anyone else can reach
the server.

The four demo orders are created **only when the demo customer has no orders and an empty
cart**. Otherwise the command prints `Demo orders skipped: ...` and leaves them alone.
On an empty database they are:

| No. | Status | Payment |
| --- | --- | --- |
| 1 | delivered | cash on delivery, paid |
| 2 | cancelled | card, refunded |
| 3 | shipped | card, paid |
| 4 | placed | card, not paid yet |

To get them when you already have a database, stop the server and rename the database file.
Keep it as a backup. Git ignores the `.local/` folder. Choose a name that does not exist yet:

```bash
mkdir .local                      # first time only
mv db.sqlite3 .local/db-before-demo.sqlite3
python manage.py migrate
python manage.py seed_demo --users
python manage.py runserver
```

## Frontend integration

With `DEBUG=true` Django serves the `../frontend` folder itself at `/`
(`SERVE_FRONTEND`, `FRONTEND_DIR` settings), so the shop and `/api/` share one origin
and no Live Server is needed. The shared browser helper is `frontend/js/esport-api.js`
(`apiZahteva`, `trenutniUporabnik`). With a separate frontend dev
server, proxy `/api/` to Django and use relative URLs. No CORS package is necessary
for this arrangement. Do not mix `localhost` and `127.0.0.1` for cookie requests.
The API uses a `sessionid` cookie, not JWT or HTTP Basic authentication.

1. GET `/api/auth/csrf/` before the first state-changing request. This sets the
   `csrftoken` cookie and returns `{ "csrfToken": "..." }`.
2. Send JSON bodies and `X-CSRFToken` on POST, PATCH and DELETE requests, including
   anonymous login, registration, password reset and language selection.
3. Include cookies with `credentials: "same-origin"` (the fetch default).
4. Login/registration rotates the CSRF cookie. Read its current value for each
   request or fetch `/api/auth/csrf/` again after login; do not reuse the old token.

Example browser helper:

```javascript
await fetch('/api/auth/csrf/', { credentials: 'same-origin' });

async function api(path, method = 'GET', body) {
  const headers = { 'Content-Type': 'application/json' };
  if (!['GET', 'HEAD', 'OPTIONS'].includes(method)) {
    const cookie = document.cookie.split('; ')
      .find(value => value.startsWith('csrftoken='));
    headers['X-CSRFToken'] = cookie ? decodeURIComponent(cookie.split('=')[1]) : '';
  }
  const response = await fetch('/api/' + path, {
    method, headers, credentials: 'same-origin',
    ...(body === undefined ? {} : { body: JSON.stringify(body) }),
  });
  const data = response.status === 204 ? null : await response.json();
  if (!response.ok) throw { status: response.status, data };
  return data;
}

await api('auth/login/', 'POST', { username: 'alice', password: 'your-password' });
const products = await api('products/?search=ball&ordering=price');
// Use an actual product ID returned by the catalog:
await api('cart/items/', 'POST', { product_id: products[0].id, quantity: 2 });
const cart = await api('cart/');
```

All endpoints use trailing slashes. Do not rely on redirects for POST requests.

## Endpoints

| Method | Path under `/api/` | Purpose |
| --- | --- | --- |
| GET | `auth/csrf/` | Bootstrap CSRF cookie/token |
| POST | `auth/register/` | email, password; optional username (defaults to email), names, delivery fields; logs in; 201 |
| POST | `auth/login/` | email (or username) + password; returns safe user profile |
| POST | `auth/logout/` | End session; 204 |
| GET, PATCH | `auth/me/` | Read profile; edit email, names, phone, address, postal_code (4 digits), city |
| POST | `auth/password/change/` | old_password, new_password; keeps current session |
| POST | `auth/password/reset/` | email; same response for known/unknown accounts |
| POST | `auth/password/reset/confirm/` | uid, token, new_password |
| GET, POST | `auth/language/` | Read or select language using `{ "language": "sl" }` |
| GET | `categories/` | Public category array with slug and image |
| GET | `products/` | Public active products; category (id), category_slug, search, ordering; rating_average, review_count |
| GET | `products/{id}/` | Public active product details |
| GET, POST | `products/{id}/reviews/` | Public reviews; logged-in users add one review (rating 1–5, comment) |
| GET | `stores/`, `stores/{id}/` | Public store list (optional `city` filter) and details |
| GET, DELETE | `cart/` | Read cart or clear it (204) |
| POST | `cart/items/` | product_id, quantity; adds to existing quantity; 200 full cart |
| PATCH, DELETE | `cart/items/{id}/` | Set quantity or remove item (204) |
| GET, POST | `orders/` | Own history or checkout current cart (201); optional payment_method |
| GET | `orders/{id}/` | Own order details with items, payments and status history |
| POST | `orders/{id}/pay/` | card_number, expiry (`MM/YY`), cvc (3 digits); 200 order, or 402 when the card is declined |
| POST | `orders/{id}/cancel/` | Cancel own order before processing; empty body; 200 order |

The `id` in `cart/items/{id}/` is the cart item ID, not the product ID.
Catalog lists remain plain arrays to preserve the existing frontend contract.
Ordering accepts `name`, `price`, `created_at` and descending forms such as `-price`.
Search covers original and translated names/descriptions. `category` must be a
positive integer; an unknown category returns an empty list.

Cart, order, logout, profile and password-change endpoints require login. With
session authentication an anonymous request returns **403**, not 401. Attempts to
access someone else's cart item or order return **404**. Invalid input/stock errors
return **400**. A declined card returns **402** with `detail`. Validation bodies contain field errors or `detail`/`non_field_errors`.
CSRF middleware failures return Django's HTML **403** page; check status/content type
if implementing a general-purpose error renderer. Product writes use admin only.

## Cart and checkout rules

- Quantity is 1–999, bounded by current stock. Adding to a cart does not reserve stock.
- Cart responses include `items`, decimal-string `total`, and `currency: "EUR"`.
  Each item includes `line_total` and `is_available`. Prices are always server values.
- Inactive/out-of-stock items already in a cart stay visible for removal. The
  frontend should show availability and let the user fix the cart before checkout.
- POST `orders/` with `full_name`, `address`, `city`, `postal_code`, and `country`.
  These fields are required. `payment_method` is optional: `card` or `cash_on_delivery`
  (default). The entire cart is ordered using prices at checkout.
- Checkout validates stock again, creates order/item snapshots, deducts inventory,
  and clears the cart in one transaction. Failure leaves both stock and cart intact.
- Orders preserve product name, unit price and quantity when products change later.
- Cancellation restores stock once; retrying cancellation returns the same state.
- There is no shipping charge or tax calculation. Totals are the sum of the displayed
  product prices in EUR.

## Payment rules

Payment is simulated in `apps/orders/payment_gateway.py`. Nothing leaves the server and no
real card is accepted: any other number returns 400.

| Test card | Result |
| --- | --- |
| `4242 4242 4242 4242` | payment succeeds |
| `4000 0000 0000 0002` | declined |
| `4000 0000 0000 9995` | insufficient funds |

- `payment_status` is `pending`, `paid` or `refunded`. It is separate from `status`.
- A card order is placed first and paid afterwards at `orders/{id}/pay/`. The server takes
  the amount from the order total. Only a `placed` card order with a `pending` payment can be paid.
- Use any three digits as the CVC. An expiry month in the past returns 400.
- A declined card leaves the order open, so the customer can try again. Every attempt is
  stored in `payments` with its amount and the last four card digits. The full number and
  the CVC are not stored.
- Cancelling a paid order adds a `refunded` payment.
- An unpaid card order keeps its stock until the customer or staff cancel it.

## Order tracking and staff actions

An order moves one step at a time: `placed` → `processing` → `shipped` → `delivered`.
Each step is saved in `history` with its time. The API does not show who made the change;
admin does.

Staff open *Orders* in admin, select orders and run an action:

| Action | Rule |
| --- | --- |
| Mark as processing | the order is placed, and a card order is paid |
| Mark as shipped | the order is in processing |
| Mark as delivered | the order is shipped; a cash-on-delivery order becomes paid |
| Cancel and return the items to stock | the order is placed or in processing; a paid order is refunded |

One refused order shows an error and does not stop the others. The actions need the
`orders.change_order` permission. A customer can cancel only a `placed` order.

## Languages

API language codes are **en**, **es**, and **sl**. The UI may label `sl` as SLO.
`Accept-Language` selects the initial language; POST `auth/language/` persists a
`django_language` cookie that takes precedence over the header. Responses include
`Content-Language`. This browser preference also works before login; it is not a
cross-device account preference. English is the fallback language for API messages.

Admin has optional `name_en/es/sl` and `description_en/es/sl` fields on categories
and products. API `name` and `description` use the requested translation, falling
back to the existing original field. Existing text is never automatically translated.
Product ordering by name uses the original stored name. Order names retain the
language used at checkout. JSON keys/status codes remain stable for the frontend.
Frontend buttons, navigation and other UI text must be translated by the frontend.

Custom backend messages have standard `.po` sources and compiled `.mo` catalogs in
`locale/`. Django/DRF supply translations for their own built-in messages. After
editing translations, install GNU gettext and run `python manage.py compilemessages`.

## Password recovery and configuration

The console email backend prints reset links in the Django server terminal during
development. No external email is sent. Links target
`FRONTEND_URL/pages/pozabljeno-geslo.html?uid=...&token=...` (`PASSWORD_RESET_PATH`). That page
sends the token and the new password to the confirm endpoint. When you run the server on
another port, set `FRONTEND_URL` too, or the link points to port 8000. Links expire after one hour and become invalid after use. Resetting a password
invalidates old login sessions; changing a password preserves the current session.

Supported environment variables (export them in the shell; `.env` is not loaded):

| Variable | Local default |
| --- | --- |
| `DJANGO_DEBUG` | `true` |
| `DJANGO_SECRET_KEY` | development-only placeholder; **required** when `DJANGO_DEBUG` is not `true` |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1,[::1]` |
| `SERVE_FRONTEND` | same as `DJANGO_DEBUG` |
| `FRONTEND_DIR` | the `frontend` folder next to `backend` |
| `FRONTEND_URL` | `http://localhost:8000` |
| `PASSWORD_RESET_PATH` | `/pages/pozabljeno-geslo.html` |
| `DEFAULT_FROM_EMAIL` | `webstore@localhost` |

With `DJANGO_DEBUG=false`:

- Without `DJANGO_SECRET_KEY` every command stops with
  `ImproperlyConfigured: Set DJANGO_SECRET_KEY when DJANGO_DEBUG is not true.`
- The session and CSRF cookies are marked `Secure`, so the server needs HTTPS.
- Django does not serve the `frontend` folder unless `SERVE_FRONTEND=true`. `runserver` also
  stops serving the admin CSS and JavaScript, so a web server has to serve the static files.
- `seed_demo --users` creates no staff account and prints a warning. Use `createsuperuser`.

Keep SQLite for the school project. PostgreSQL row locking is used if configured
later; SQLite can reject concurrent writers with a database-lock error and is not
a high-traffic deployment target. A real deployment would additionally need real
email delivery, a real payment provider, HTTPS, and login/reset rate limits.

## Verification and contract updates

```bash
python manage.py check
python manage.py test                             # 76 backend tests
python manage.py makemigrations --check --dry-run
python manage.py spectacular --file openapi.yaml --validate --fail-on-warn
```

The browser tests in `e2e/` need Playwright and its Chromium:

```bash
python -m pip install -r requirements-dev.txt
python -m playwright install chromium
python manage.py test e2e --pattern "e2e_*.py"    # 41 browser tests
```

The files are named `e2e_*.py`, so `manage.py test` does not run them. Both suites use an
in-memory test database and do not touch `db.sqlite3`.

Regenerate `openapi.yaml` whenever API serializers or endpoints change and share the
file with the frontend team. Keep `IMPLEMENTATION_REPORT.md` updated with changes
and test results.

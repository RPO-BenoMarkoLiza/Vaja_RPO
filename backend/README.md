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
python manage.py seed_demo --users # demo categories, products, stores, reviews
python manage.py createsuperuser   # only if you need a new admin account
python manage.py runserver
```

- **Web store (frontend + API on one origin): <http://localhost:8000/>**
- Demo customer (local development only, created by `seed_demo --users`):
  `demo@esport.si` / `DemoEsport2026!`

- Admin: <http://localhost:8000/admin/>
- Interactive API: <http://localhost:8000/api/docs/>
- Live schema: <http://localhost:8000/api/schema/>
- Frontend contract: `openapi.yaml`
- Implementation history and verification: `IMPLEMENTATION_REPORT.md`
- [Database schema exports and diagram instructions](docs/database/README.md)

Use admin to manage categories, products, stock, prices and optional translations.
Orders and their item snapshots are read-only in admin so manual edits cannot
silently bypass stock accounting. Customers cancel through the API.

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
| GET, POST | `orders/` | Own history or checkout current cart (201) |
| GET | `orders/{id}/` | Own order details |
| POST | `orders/{id}/cancel/` | Cancel own order; empty body; 200 order |

The `id` in `cart/items/{id}/` is the cart item ID, not the product ID.
Catalog lists remain plain arrays to preserve the existing frontend contract.
Ordering accepts `name`, `price`, `created_at` and descending forms such as `-price`.
Search covers original and translated names/descriptions. `category` must be a
positive integer; an unknown category returns an empty list.

Cart, order, logout, profile and password-change endpoints require login. With
session authentication an anonymous request returns **403**, not 401. Attempts to
access someone else's cart item or order return **404**. Invalid input/stock errors
return **400**. Validation bodies contain field errors or `detail`/`non_field_errors`.
CSRF middleware failures return Django's HTML **403** page; check status/content type
if implementing a general-purpose error renderer. Product writes use admin only.

## Cart and checkout rules

- Quantity is 1–999, bounded by current stock. Adding to a cart does not reserve stock.
- Cart responses include `items`, decimal-string `total`, and `currency: "EUR"`.
  Each item includes `line_total` and `is_available`. Prices are always server values.
- Inactive/out-of-stock items already in a cart stay visible for removal. The
  frontend should show availability and let the user fix the cart before checkout.
- POST `orders/` with `full_name`, `address`, `city`, `postal_code`, and `country`.
  Every field is required. The entire cart is ordered using prices at checkout.
- Checkout validates stock again, creates order/item snapshots, deducts inventory,
  and clears the cart in one transaction. Failure leaves both stock and cart intact.
- Orders preserve product name, unit price and quantity when products change later.
- Cancellation restores stock once; retrying cancellation returns the same state.
- This school-project stage has only `placed` and `cancelled` order states. There
  is no payment collection, shipping charge, tax calculation, or fulfillment flow.
  Totals are the sum of the displayed product prices in EUR.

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
`FRONTEND_URL/pages/pozabljeno-geslo.html?uid=...&token=...` (`PASSWORD_RESET_PATH`); schoolmates need to implement that
frontend screen and submit its token plus the new password to the confirm endpoint.
Links expire after one hour and become invalid after use. Resetting a password
invalidates old login sessions; changing a password preserves the current session.

Supported environment variables (export them in the shell; `.env` is not loaded):

| Variable | Local default |
| --- | --- |
| `DJANGO_DEBUG` | `true` |
| `DJANGO_SECRET_KEY` | development-only placeholder |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1,[::1]` |
| `FRONTEND_URL` | `http://localhost:8000` |
| `DEFAULT_FROM_EMAIL` | `webstore@localhost` |

Keep SQLite for the school project. PostgreSQL row locking is used if configured
later; SQLite can reject concurrent writers with a database-lock error and is not
a high-traffic deployment target. A real deployment would additionally need real
email delivery, HTTPS/secure cookies, a secret key, and login/reset rate limits.

## Verification and contract updates

```bash
python manage.py check
python manage.py test
python manage.py makemigrations --check --dry-run
python manage.py spectacular --file openapi.yaml --validate --fail-on-warn
```

Regenerate `openapi.yaml` whenever API serializers or endpoints change and share the
file with the frontend team. Keep `IMPLEMENTATION_REPORT.md` updated with changes
and test results. No commits, pushes, publication, or deployment were performed.

# Finance Dashboard Backend

Django REST API for a finance dashboard: users and roles, financial records (transactions), role-based access control, and aggregated dashboard metrics.

---

## Core requirements (assignment mapping)

| Requirement | How this project satisfies it |
|-------------|-------------------------------|
| **1. User & role management** | Custom `users.User` with `role` (`viewer`, `analyst`, `admin`) and `is_active`. User CRUD at `/api/users` (admin). Roles enforced with DRF permission classes. |
| **2. Financial records** | `FinancialRecord` model + CRUD-style API at `/api/records`. Filtering by `date`, `category`, `type`; search on `category` and `notes`. |
| **3. Dashboard summary** | `GET /api/dashboard/summary` returns totals, category breakdown, recent rows, monthly trends. Logic lives in `dashboard/services/summary_service.py` (aggregations). |
| **4. Access control** | Custom permissions in `users/permissions/role_permissions.py`. **401** if not authenticated, **403** if authenticated but wrong role. |
| **5. Validation & errors** | DRF serializers validate `amount > 0`, `type` ∈ `income` / `expense`. Invalid input returns **400** with field errors. |
| **6. Persistence** | PostgreSQL in production (env-driven), SQLite for local/tests when `USE_SQLITE=True`. |

**Optional enhancements included:** JWT auth, pagination on record list, search, soft delete (`is_deleted`), OpenAPI/Swagger (`/api/docs/`), basic unit tests.

---

## Tech stack

- Django, Django REST Framework  
- PostgreSQL (production) or SQLite (local/tests)  
- JWT: `djangorestframework-simplejwt`  
- API docs: `drf-spectacular`  

---

## Base URL

Local default:

```text
http://127.0.0.1:8000
```

All API examples below use this base. In Postman, set environment variable `base_url` to the same value.

---

## How users are identified (JWT)

1. Call **`POST /api/auth/login`** with `username` and `password`.  
2. Response includes **`access`** (short-lived) and **`refresh`** tokens.  
3. For every protected request, send header:

```http
Authorization: Bearer <access_token>
```

The JWT payload identifies the authenticated user. DRF resolves `request.user` from that token. **No extra “user id” query parameter is required** for auth.

**Inactive users:** Django’s `is_active=False` blocks login; inactive users cannot obtain tokens.

**Superusers:** `is_superuser=True` is treated like **admin** for API permissions (full access), even if `role` on the row is not `admin`. For clarity, set `role` to `admin` for admin accounts.

---

## Dashboard totals: whose income and expenses?

**Important:** The dashboard summary is computed over **all non–soft-deleted financial records in the database** (a single global/org-wide rollup).

- There are **no query parameters** on `/api/dashboard/summary` to filter by user, date range, or category for the rolled-up totals.  
- The `created_by` field on each record stores who entered it; summaries still **sum every active record**, not “only my records.”  
- If you need **per-user** or **date-scoped** dashboards later, that would be a new feature (e.g. `?created_by=` or `?date_from=&date_to=` handled in the service layer).

Implementation reference: `dashboard/services/summary_service.py` uses `list_active_records()` (all `is_deleted=False` rows).

---

## Complete API reference (exact paths)

Prefix **`Content-Type: application/json`** on requests with a JSON body.

### Auth (no Bearer required)

| Method | URL | Description |
|--------|-----|-------------|
| `POST` | `http://127.0.0.1:8000/api/auth/login` | JWT login; body: `username`, `password` |
| `POST` | `http://127.0.0.1:8000/api/auth/refresh` | New access token; body: `refresh` |

### Users (Bearer required; **admin** only)

Router uses **no trailing slash** on the collection.

| Method | URL | Description |
|--------|-----|-------------|
| `GET` | `http://127.0.0.1:8000/api/users` | List users (paginated) |
| `POST` | `http://127.0.0.1:8000/api/users` | Create user |
| `GET` | `http://127.0.0.1:8000/api/users/{id}` | Retrieve user |
| `PUT` | `http://127.0.0.1:8000/api/users/{id}` | Full update |
| `PATCH` | `http://127.0.0.1:8000/api/users/{id}` | Partial update (if you use this client-side) |
| `DELETE` | `http://127.0.0.1:8000/api/users/{id}` | Delete user |

`POST /api/users` example body:

```json
{
  "username": "analyst1",
  "email": "analyst1@example.com",
  "password": "yourSecurePassword",
  "role": "analyst",
  "is_active": true
}
```

Valid `role` values: `viewer`, `analyst`, `admin`.

### Financial records (Bearer required)

Collection URL has **no trailing slash** (avoids POST redirect issues with `APPEND_SLASH`).

| Method | URL | Who |
|--------|-----|-----|
| `GET` | `http://127.0.0.1:8000/api/records` | **Analyst**, **Admin** |
| `POST` | `http://127.0.0.1:8000/api/records` | **Admin** only |
| `GET` | `http://127.0.0.1:8000/api/records/{id}` | **Analyst**, **Admin** |
| `PUT` | `http://127.0.0.1:8000/api/records/{id}` | **Admin** only |
| `PATCH` | `http://127.0.0.1:8000/api/records/{id}` | **Admin** only |
| `DELETE` | `http://127.0.0.1:8000/api/records/{id}` | **Admin** only (soft delete: sets `is_deleted=true`) |

**Query parameters (GET list only)**

| Parameter | Example | Meaning |
|-----------|---------|---------|
| `date` | `?date=2026-04-03` | Exact date |
| `category` | `?category=Salary` | Exact category string |
| `type` | `?type=income` | `income` or `expense` |
| `search` | `?search=rent` | Search in `category` and `notes` |
| `ordering` | `?ordering=-date` or `?ordering=amount` | Sort field; `-` prefix = descending |
| `page` | `?page=2` | Page number (pagination **page size 10**) |

**Create/update JSON body fields**

| Field | Required | Notes |
|-------|----------|--------|
| `amount` | Yes | Decimal string/number; must be **> 0** |
| `type` | Yes | `income` or `expense` |
| `category` | Yes | String |
| `date` | Yes | `YYYY-MM-DD` |
| `notes` | No | String |

`created_by` is set automatically on create to the authenticated user (read-only in responses).

### Dashboard (Bearer required)

| Method | URL | Who |
|--------|-----|-----|
| `GET` | `http://127.0.0.1:8000/api/dashboard/summary` | **Viewer**, **Analyst**, **Admin** |

**Note:** The path is **`/api/dashboard/summary`** (slash between `dashboard` and `summary`). A typo like `/api/dashboardsummary` or wrong include configuration would yield **404**; this repo uses `api/dashboard/` + `summary` in URLconf so the slash is correct.

**No query parameters** are supported on this endpoint in the current implementation.

### API documentation

| Method | URL |
|--------|-----|
| `GET` | `http://127.0.0.1:8000/api/schema/` |
| `GET` | `http://127.0.0.1:8000/api/docs/` |

---

## Roles: what each role can and cannot do

Roles are stored in `users.User.role`. Effective API behavior:

### Viewer (`role: "viewer"`)

| Action | Allowed? |
|--------|----------|
| `GET /api/dashboard/summary` | Yes |
| `GET /api/records`, `GET /api/records/{id}` | **No** (403) |
| `POST` / `PUT` / `PATCH` / `DELETE` on `/api/records` | **No** (403) |
| `GET/POST/... /api/users` | **No** (403) |
| `POST /api/auth/login`, `refresh` | Yes (no Bearer for login) |

### Analyst (`role: "analyst"`)

| Action | Allowed? |
|--------|----------|
| `GET /api/records`, `GET /api/records/{id}` | Yes |
| `GET /api/dashboard/summary` | Yes |
| `POST` / `PUT` / `PATCH` / `DELETE` on `/api/records` | **No** (403) |
| User management `/api/users` | **No** (403) |

### Admin (`role: "admin"`) or Django superuser

| Action | Allowed? |
|--------|----------|
| Full CRUD on `/api/records` (including soft delete on `DELETE`) | Yes |
| Full CRUD on `/api/users` | Yes |
| `GET /api/dashboard/summary` | Yes |

### HTTP status summary

| Situation | Status |
|-----------|--------|
| Missing/invalid `Authorization` | **401** `{"detail":"Authentication credentials were not provided."}` or token error |
| Logged in but role not allowed | **403** `{"detail":"You do not have permission to perform this action."}` |
| Serializer validation failure | **400** with field errors |
| Not found | **404** |

---

## Setup (local)

### 1) Install

```bash
pip install -r requirements.txt
```

### 2) Environment

Use project root `.env` or export variables. For PostgreSQL: `USE_SQLITE=False` and set `POSTGRES_*`. For SQLite: `USE_SQLITE=True`.

### 3) Migrate and superuser

```bash
python manage.py migrate
python manage.py createsuperuser
```

In Django admin (`/admin`) or via `POST /api/users` (after admin login), set each test user’s **`role`** to `viewer`, `analyst`, or `admin` as needed.

### 4) Run server

```bash
python manage.py runserver
```

### 5) Login issues (`401` / “No active account…”)

**`createsuperuser` says “That username is already taken”**  
The user already exists in the database. You cannot create a second account with the same username. Either:

- Log in with that user and use **`python manage.py changepassword admin`** to set a new password, or  
- Use Django admin (`/admin`) to change the password, or  
- Use a one-off shell command:

```bash
python manage.py shell -c "from django.contrib.auth import get_user_model; u=get_user_model().objects.get(username='admin'); u.set_password('YOUR_NEW_PASSWORD'); u.is_active=True; u.save()"
```

**JWT returns `401` with `"No active account found with the given credentials"`**  
SimpleJWT shows this when authentication fails. Common causes:

1. **Wrong password** for that username (the hash in the DB does not match what you type in Postman).  
2. **`is_active=False`** for that user (login is rejected).  
3. **Wrong username** (typo or different DB than you think).

The stored password is **only** the hash Django saved when the user was created or last `set_password` / `changepassword` ran — it is not “whatever you remember” unless that was actually saved.

### 6) Verify all backend APIs (automated smoke test)

Runs every main endpoint (auth, users CRUD, records CRUD, dashboard, role checks, validation) via DRF’s test client — **no Postman, no manual server required**:

```bash
python manage.py smoke_api
```

You should see **22** `[PASS]` lines and `All 22 checks passed.`  
Unit tests: `python manage.py test`

---

## Postman setup (quick)

1. Create an environment with `base_url` = `http://127.0.0.1:8000`, plus `access_token` and `refresh_token` (empty at first).  
2. For **protected** calls, add header: `Authorization: Bearer {{access_token}}`.  
3. For bodies, set **Body → raw → JSON** and header `Content-Type: application/json`.  
4. After each login, copy `access` and `refresh` from the response into your environment variables.

**URLs to copy exactly** (all routes are mounted under `/api/` via `config/api_urls.py`)

- **List / create records:** `{{base_url}}/api/records` (must be exactly this for list and **POST create** — not `/api/records/`).  
- **One record:** `{{base_url}}/api/records/{id}` — e.g. `GET` / `PUT` / `DELETE` `{{base_url}}/api/records/4`.  
- **List / create users (admin):** `{{base_url}}/api/users` — not `/api/users/`.  
- **One user:** `{{base_url}}/api/users/{id}` — e.g. `GET` `{{base_url}}/api/users/1`.  
- **Dashboard:** `{{base_url}}/api/dashboard/summary`.  
- **Auth:** `{{base_url}}/api/auth/login`, `{{base_url}}/api/auth/refresh`.

**Common mistakes**

- **Create a record:** use **`POST {{base_url}}/api/records`** with a JSON body. **`POST /api/records/4`** is wrong (that URL is for **detail** actions, not create) and will **404** or behave incorrectly.  
- **404 on `GET /api/users/1` or `GET /api/records/4`:** older configs could produce broken paths (e.g. `/api/records4`). This project uses `config/api_urls.py` so **`/api/records/4`** and **`/api/users/1`** include a **slash** before the id.  
- **404 on `POST /api/records/`** (trailing slash on the list URL): use **`/api/records`** with **no** trailing slash (`trailing_slash=False` on the router).  
- Dashboard **404** if you use `/api/dashboardsummary` — must be `/api/dashboard/summary`.  
- **403** with a valid token usually means the wrong **role** for that endpoint.  
- **401:** missing or invalid `Authorization: Bearer <access>`.

---

## Postman examples: all roles and all assignment operations

Below, **`Bearer admin`** means header `Authorization: Bearer <token from admin login>`. Same for analyst and viewer.

Assume you created three users (via Django admin or first admin session): `admin_user` (role `admin`), `analyst_user` (role `analyst`), `viewer_user` (role `viewer`). Replace ids like `3`, `5` with real ids from your database.

---

### Step 0 — One-time: prepare test users

**Option A — Django admin (`/admin`):** create users and set **Role** to `admin`, `analyst`, `viewer`.

**Option B — API:** log in as admin, then use **POST** `/api/users` (example in Admin section below) to create `analyst_user` and `viewer_user` with `"role": "analyst"` and `"role": "viewer"`.

---

### A. Authentication (no Bearer; any account)

#### A1. Login as **Admin**

| Field | Value |
|--------|--------|
| Method | `POST` |
| URL | `{{base_url}}/api/auth/login` |
| Headers | `Content-Type: application/json` |
| Body | see below |

**Request body**

```json
{
  "username": "admin_user",
  "password": "YourAdminPassword"
}
```

**Response `200 OK`** (example)

```json
{
  "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user": {
    "id": 1,
    "username": "admin_user",
    "email": "admin@example.com",
    "first_name": "",
    "last_name": "",
    "role": "admin",
    "is_active": true
  }
}
```

Save `access` as `access_token` for admin requests.

#### A2. Login as **Analyst**

Same URL and headers; **body**:

```json
{
  "username": "analyst_user",
  "password": "AnalystPassword"
}
```

**Response `200 OK`** — same shape; `user.role` is `"analyst"`. Use this `access` token only for analyst tests.

#### A3. Login as **Viewer**

**Body**:

```json
{
  "username": "viewer_user",
  "password": "ViewerPassword"
}
```

**Response `200 OK`** — `user.role` is `"viewer"`.

#### A4. Refresh access token

| Field | Value |
|--------|--------|
| Method | `POST` |
| URL | `{{base_url}}/api/auth/refresh` |
| Headers | `Content-Type: application/json` |
| Body | see below |

**Request body**

```json
{
  "refresh": "{{refresh_token}}"
}
```

**Response `200 OK`** (example)

```json
{
  "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

Update `access_token` with the new `access`.

---

### B. **Admin** — user management (assignment: create/manage users, roles, active flag)

Use **Bearer admin** on every call below.

#### B1. Create user (assign role and `is_active`)

| Field | Value |
|--------|--------|
| Method | `POST` |
| URL | `{{base_url}}/api/users` |
| Headers | `Authorization: Bearer {{access_token}}`, `Content-Type: application/json` |

**Request body**

```json
{
  "username": "new_analyst",
  "email": "new_analyst@example.com",
  "password": "SecurePass123",
  "first_name": "N",
  "last_name": "Analyst",
  "role": "analyst",
  "is_active": true
}
```

**Response `201 Created`** (example)

```json
{
  "id": 4,
  "username": "new_analyst",
  "email": "new_analyst@example.com",
  "first_name": "N",
  "last_name": "Analyst",
  "role": "analyst",
  "is_active": true
}
```

#### B2. List users (pagination)

| Field | Value |
|--------|--------|
| Method | `GET` |
| URL | `{{base_url}}/api/users?page=1` |
| Headers | `Authorization: Bearer {{access_token}}` |

**Response `200 OK`** (example — DRF page format)

```json
{
  "count": 4,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "username": "admin_user",
      "email": "admin@example.com",
      "first_name": "",
      "last_name": "",
      "role": "admin",
      "is_active": true
    }
  ]
}
```

#### B3. Get one user

| Method | `GET` |
| URL | `{{base_url}}/api/users/4` |
| Headers | `Authorization: Bearer {{access_token}}` |

**Response `200 OK`** — single user object (same fields as one element of `results`).

#### B4. Update user (full update — `PUT`)

| Method | `PUT` |
| URL | `{{base_url}}/api/users/4` |
| Headers | `Authorization: Bearer {{access_token}}`, `Content-Type: application/json` |

**Request body** (`PUT` uses `UserSerializer`: no `password` field — only profile + role + active flag)

```json
{
  "username": "new_analyst",
  "email": "new_analyst@example.com",
  "first_name": "N",
  "last_name": "Analyst",
  "role": "viewer",
  "is_active": false
}
```

**Response `200 OK`** — updated user object.

#### B5. Partial update (`PATCH`) — e.g. only reactivate

| Method | `PATCH` |
| URL | `{{base_url}}/api/users/4` |
| Headers | `Authorization: Bearer {{access_token}}`, `Content-Type: application/json` |

**Request body**

```json
{
  "is_active": true
}
```

**Response `200 OK`** — updated user.

#### B6. Delete user

| Method | `DELETE` |
| URL | `{{base_url}}/api/users/4` |
| Headers | `Authorization: Bearer {{access_token}}` |

**Response `204 No Content`** (no body) or **`200`** with body depending on DRF version/settings — success means user removed.

---

### C. **Admin** — financial records (full CRUD, filters, soft delete)

Use **Bearer admin**.

#### C1. Create record

| Method | `POST` |
| URL | `{{base_url}}/api/records` |
| Headers | `Authorization: Bearer {{access_token}}`, `Content-Type: application/json` |

**Request body**

```json
{
  "amount": "2500.00",
  "type": "income",
  "category": "Salary",
  "date": "2026-04-01",
  "notes": "Monthly salary"
}
```

**Response `201 Created`** (example)

```json
{
  "id": 5,
  "amount": "2500.00",
  "type": "income",
  "category": "Salary",
  "date": "2026-04-01",
  "notes": "Monthly salary",
  "created_by": 1,
  "created_by_username": "admin_user",
  "is_deleted": false,
  "created_at": "2026-04-03T12:00:00.000000Z",
  "updated_at": "2026-04-03T12:00:00.000000Z"
}
```

#### C2. Create expense (second row for dashboard demo)

**Body**

```json
{
  "amount": "800.00",
  "type": "expense",
  "category": "Rent",
  "date": "2026-04-01",
  "notes": "April rent"
}
```

**Response `201 Created`** — same shape, `type`: `"expense"`.

#### C3. List all records

| Method | `GET` |
| URL | `{{base_url}}/api/records` |
| Headers | `Authorization: Bearer {{access_token}}` |

**Response `200 OK`** — paginated list in `results` (same record shape as above).

#### C4. List with filters (assignment: date, category, type)

| URL example | Purpose |
|-------------|---------|
| `{{base_url}}/api/records?type=income` | Only income |
| `{{base_url}}/api/records?category=Salary` | Category equals Salary |
| `{{base_url}}/api/records?date=2026-04-01` | Exact date |
| `{{base_url}}/api/records?search=rent` | Search in category + notes |
| `{{base_url}}/api/records?ordering=-date&page=1` | Newest first, page 1 |

**Response `200 OK`** — paginated; `results` array of records.

#### C5. Get one record

| Method | `GET` |
| URL | `{{base_url}}/api/records/5` |
| Headers | `Authorization: Bearer {{access_token}}` |

**Response `200 OK`** — one record object.

#### C6. Update record (`PUT`)

| Method | `PUT` |
| URL | `{{base_url}}/api/records/5` |
| Headers | `Authorization: Bearer {{access_token}}`, `Content-Type: application/json` |

**Request body**

```json
{
  "amount": "2600.00",
  "type": "income",
  "category": "Salary",
  "date": "2026-04-01",
  "notes": "Updated salary"
}
```

**Response `200 OK`** — updated record.

#### C7. Delete record (soft delete)

| Method | `DELETE` |
| URL | `{{base_url}}/api/records/5` |
| Headers | `Authorization: Bearer {{access_token}}` |

**Response `204 No Content`** or **`200`** — record is hidden from lists (`is_deleted: true` in DB).

#### C8. Validation error (admin only triggers on write)

| Method | `POST` |
| URL | `{{base_url}}/api/records` |
| Body | invalid `amount` / `type` |

**Request body**

```json
{
  "amount": "-10",
  "type": "not_a_type",
  "category": "X",
  "date": "2026-04-01"
}
```

**Response `400 Bad Request`**

```json
{
  "amount": ["Amount must be greater than 0."],
  "type": ["Type must be either income or expense."]
}
```

---

### D. **Admin** — dashboard summary

| Method | `GET` |
| URL | `{{base_url}}/api/dashboard/summary` |
| Headers | `Authorization: Bearer {{access_token}}` |

**Response `200 OK`** (example)

```json
{
  "total_income": "2600.00",
  "total_expenses": "800.00",
  "net_balance": "1800.00",
  "category_totals": [
    {"category": "Rent", "type": "expense", "total": "800.00"},
    {"category": "Salary", "type": "income", "total": "2600.00"}
  ],
  "recent_transactions": [
    {
      "id": 6,
      "amount": "800.00",
      "type": "expense",
      "category": "Rent",
      "date": "2026-04-01",
      "notes": "April rent",
      "created_by__username": "admin_user"
    }
  ],
  "monthly_trends": [
    {"month": "2026-04-01T00:00:00Z", "type": "expense", "total": "800.00"},
    {"month": "2026-04-01T00:00:00Z", "type": "income", "total": "2600.00"}
  ]
}
```

---

### E. **Analyst** — allowed reads + dashboard; forbidden writes and users

Log in as **analyst_user** and set `access_token` to that token.

#### E1. List records — **allowed**

| Method | `GET` |
| URL | `{{base_url}}/api/records` |
| Headers | `Authorization: Bearer {{access_token}}` |

**Response `200 OK`** — same paginated shape as admin list.

#### E2. Get one record — **allowed**

| Method | `GET` |
| URL | `{{base_url}}/api/records/6` |

**Response `200 OK`** — single record.

#### E3. Filtered list — **allowed**

| Method | `GET` |
| URL | `{{base_url}}/api/records?type=expense&ordering=-amount` |

**Response `200 OK`** — filtered `results`.

#### E4. Create record — **forbidden**

| Method | `POST` |
| URL | `{{base_url}}/api/records` |
| Body | same as admin create |

**Response `403 Forbidden`**

```json
{
  "detail": "You do not have permission to perform this action."
}
```

#### E5. Update record — **forbidden**

| Method | `PUT` |
| URL | `{{base_url}}/api/records/6` |
| Body | valid JSON |

**Response `403 Forbidden`** — same `detail` as above.

#### E6. Delete record — **forbidden**

| Method | `DELETE` |
| URL | `{{base_url}}/api/records/6` |

**Response `403 Forbidden`** — same `detail`.

#### E7. List users — **forbidden**

| Method | `GET` |
| URL | `{{base_url}}/api/users` |

**Response `403 Forbidden`** — same `detail`.

#### E8. Dashboard summary — **allowed**

| Method | `GET` |
| URL | `{{base_url}}/api/dashboard/summary` |

**Response `200 OK`** — same JSON shape as admin dashboard (global totals).

---

### F. **Viewer** — dashboard only; everything else forbidden

Log in as **viewer_user** and set `access_token`.

#### F1. Dashboard summary — **allowed**

| Method | `GET` |
| URL | `{{base_url}}/api/dashboard/summary` |
| Headers | `Authorization: Bearer {{access_token}}` |

**Response `200 OK`** — same structure as admin/analyst dashboard.

#### F2. List records — **forbidden**

| Method | `GET` |
| URL | `{{base_url}}/api/records` |

**Response `403 Forbidden`**

```json
{
  "detail": "You do not have permission to perform this action."
}
```

#### F3. Get one record — **forbidden**

| Method | `GET` |
| URL | `{{base_url}}/api/records/6` |

**Response `403 Forbidden`** — same `detail`.

#### F4. Create / update / delete record — **forbidden**

Same **403** and `detail` for `POST`, `PUT`, `DELETE` on `/api/records` or `/api/records/{id}`.

#### F5. Any user management — **forbidden**

| Method | `GET` |
| URL | `{{base_url}}/api/users` |

**Response `403 Forbidden`** — same `detail`.

---

### G. **Unauthenticated** — no Bearer token

#### G1. Dashboard without token

| Method | `GET` |
| URL | `{{base_url}}/api/dashboard/summary` |
| Headers | *(omit `Authorization`)* |

**Response `401 Unauthorized`**

```json
{
  "detail": "Authentication credentials were not provided."
}
```

#### G2. Records without token

| Method | `GET` |
| URL | `{{base_url}}/api/records` |

**Response `401 Unauthorized`** — same `detail`.

---

### H. **Analyst / Viewer** — cannot call admin-only user APIs

With **analyst** or **viewer** token:

| Method | `POST` |
| URL | `{{base_url}}/api/users` |
| Body | create-user JSON |

**Response `403 Forbidden`**

```json
{
  "detail": "You do not have permission to perform this action."
}
```

---

### I. Optional: API docs in browser

| Method | `GET` |
| URL | `{{base_url}}/api/docs/` |

No Bearer required for Swagger UI (read-only schema in dev).

---

## Design decisions (short)

- **Service layer** for dashboard aggregation and soft-delete helper, to keep views thin.  
- **Soft delete** on records for safer audit trails; list/detail exclude `is_deleted=True`.  
- **Global dashboard** aggregates all active records; not scoped by logged-in user unless extended.  
- **URL layout:** `api/records` and `api/users` without a trailing slash on the prefix avoids POST + `APPEND_SLASH` issues; `api/dashboard/` uses a trailing slash so `summary` mounts at `/api/dashboard/summary`.

---

## Tests

```bash
python manage.py test
```

Use /admin to login to superuser
username: admin
password: admin@123


Covers login, role gates on records, dashboard aggregation, superuser compatibility.

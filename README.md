# FitZone Goa

Responsive Flask and Neon PostgreSQL lead generation website for FitZone. It is configured for local development and Vercel serverless deployment, with server-rendered pages, PostgreSQL membership plans, CSRF-protected free-trial enquiries, and UTM attribution.

## Stack and structure

- Python 3.11 / 3.12, Flask, Jinja2, Flask-WTF, `psycopg[binary]` (psycopg v3)
- HTML, CSS, JavaScript and Bootstrap 5
- Neon PostgreSQL database; Vercel hosts the Flask app and static assets

```text
app.py                   Flask app and Vercel entry point
config/database.py       Request-scoped Neon PostgreSQL connection (psycopg)
controllers/             Homepage and lead routes
services/lead_service.py Validation and lead preparation
dao/lead_dao.py          Parameterized PostgreSQL queries
templates/               Jinja pages and shared sections
public/                  Vercel CDN assets (CSS and JavaScript)
static/                  Original local asset source copies
sql/schema.sql           PostgreSQL schema and default membership plans
sql/migrate_utm_data.sql Additive UTM column migration for existing tables
vercel.json              Vercel function settings
neon.ts                  Neon CLI branch policy (PostgreSQL only)
```

Vercel's [Flask guide](https://vercel.com/docs/frameworks/backend/flask) recognizes `app.py` exporting a top-level Flask instance called `app`. The [Python runtime](https://vercel.com/docs/functions/runtimes/python) routes requests to that app, and static assets are served from `public/`. `vercel.json` sets function duration and excludes `static/` and `node_modules/` from the Python function bundle.

## Neon project setup & connection strings

1. **Install the Neon CLI** (optional if you copy the connection string from the Neon Console):

   ```powershell
   npm i -g neon@latest
   neon login
   ```

2. **Link your existing Neon project** (PostgreSQL service only):

   ```powershell
   neon init -y --org-id <your-org-id> --project-id <your-project-id> --branch production --services postgres
   ```

   This links `.neon` and pulls `DATABASE_URL` (pooled, `-pooler`) and `DATABASE_URL_UNPOOLED` (direct) into `.env.local`.

3. **Obtaining connection strings manually:**
   - In the [Neon Console](https://console.neon.tech), open your project → **Connect** (or run `neon connection-string --pooled` / `neon connection-string`).
   - Use the **pooled** connection string (`-pooler` hostname, `sslmode=require`) for `DATABASE_URL` in Flask and Vercel serverless functions.
   - Use the **direct (unpooled)** connection string (`DATABASE_URL_UNPOOLED`) when running schema migrations or `pg_dump` / `pg_restore`.

## Run locally on Windows

From PowerShell in the project directory:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Configure local environment variables

- If `neon init` (or `neon env pull`) created `.env.local`, `app.py` loads `.env.local` first and then `.env`.
- Add `SECRET_KEY` (a long random string) and any optional marketing variables from `.env.example` into `.env.local` (or copy `.env.example` to `.env` if not using `.env.local`):

```powershell
Copy-Item .env.example .env
```

Never commit `.env` or `.env.local` (both are listed in `.gitignore`).

### Initialize the PostgreSQL schema

Run `sql/schema.sql` against your Neon branch using the **direct (unpooled)** connection string (via `psql` or a one-off Python script with `psycopg`):

```powershell
psql "$env:DATABASE_URL_UNPOOLED" -f sql/schema.sql
```

`sql/schema.sql` creates `leads` and `membership_plans` if they do not exist and seeds the `Monthly`, `Quarterly`, and `Annual` plans idempotently.

> **Migrating existing MySQL data:** Before switching from a local MySQL database, back up your MySQL data first (`mysqldump -u root -p fitzone_db > fitzone_mysql_backup.sql`). Export `leads` to CSV/SQL and import them into the Neon `leads` table after running `sql/schema.sql`.

### Start the local server

```powershell
python app.py
```

Open `http://127.0.0.1:5000`.

## Database and lead handling

Each request opens a PostgreSQL connection via `psycopg.connect(DATABASE_URL, connect_timeout=5, sslmode="require")` and closes it at request teardown (`close_db`). No connection is held as a persistent global across serverless invocations.

The home page renders fallback membership cards if the database is temporarily unreachable. An enquiry is marked successful only after the parameterized `INSERT` into `leads` commits; connection and query errors are logged on the server and visitors receive a generic retry message without exposing credentials or internals. UTM `source`, `medium`, `campaign`, `term`, and `content` are captured from the URL and stored in `leads.source` and `leads.utm_data`.

## Configuration

| Variable | Purpose |
| --- | --- |
| `DATABASE_URL` | Pooled Neon PostgreSQL connection string (`?sslmode=require`). Required. |
| `SECRET_KEY` | Long random key for signed sessions and CSRF. Required on Vercel. |
| `DB_SSL_MODE` | Optional SSL mode override (defaults to `require`). |
| `COOKIE_SECURE` | Set `true` for HTTPS-only session cookies (enabled automatically on Vercel). |

Optional marketing and WhatsApp values are listed in `.env.example`:
- **Public Contact & Map:** `WHATSAPP_NUMBER` (digits only, country code included, e.g. `919876543210`), `GYM_PHONE_DISPLAY`, `WHATSAPP_MESSAGE`, `GYM_ADDRESS`, `GOOGLE_MAPS_EMBED_URL` (the `src` URL from Google Maps **Share → Embed a map**).
- **Meta WhatsApp Cloud API (Owner Notifications):** `WHATSAPP_ACCESS_TOKEN`, `WHATSAPP_PHONE_NUMBER_ID`, `WHATSAPP_NOTIFICATION_TO` (owner WhatsApp number with country code), `WHATSAPP_TEMPLATE_NAME` (an approved Meta template with 7 body variables: name, phone, email, goal, plan, timestamp, UTM/source), `WHATSAPP_TEMPLATE_LANGUAGE` (e.g. `en_US`), `WHATSAPP_API_VERSION` (e.g. `v22.0`).
- **Social & Analytics:** `INSTAGRAM_URL`, `FACEBOOK_URL`, `GA4_MEASUREMENT_ID`, and `META_PIXEL_ID`.

## Deploy on Vercel

1. **Push the project to GitHub.** Confirm `.env`, `.env.local`, and `node_modules/` are ignored before pushing; never stage secrets.
2. **Import to Vercel.** In Vercel choose **Add New → Project**, connect GitHub, and keep the project root at the repository root.
3. **Configure Environment Variables** in Vercel under **Project → Settings → Environment Variables** (for Production and Preview as needed):
   - `DATABASE_URL`: your **pooled** Neon PostgreSQL connection string (`postgresql://...pooler...?sslmode=require`).
   - `SECRET_KEY`: a long random production secret (do not use the `.env.example` placeholder).
   - `WHATSAPP_NUMBER`, `GYM_PHONE_DISPLAY`, `WHATSAPP_MESSAGE`, `GOOGLE_MAPS_EMBED_URL`, `GYM_ADDRESS`.
   - `WHATSAPP_ACCESS_TOKEN`, `WHATSAPP_PHONE_NUMBER_ID`, `WHATSAPP_NOTIFICATION_TO`, `WHATSAPP_TEMPLATE_NAME`, `WHATSAPP_TEMPLATE_LANGUAGE`, `WHATSAPP_API_VERSION` (if using automatic owner notifications).
   - `INSTAGRAM_URL`, `FACEBOOK_URL`, `GA4_MEASUREMENT_ID`, `META_PIXEL_ID` (optional).
4. **Deploy and verify.** Trigger a deployment (or push to the connected branch). Check the build and Function Runtime Logs in Vercel, visit the production URL, verify `/`, `/css/style.css`, and `/js/script.js` load, then submit a test enquiry via the form and confirm the row appears in your Neon `leads` table.

## Test and troubleshoot

Basic local checks:

```powershell
python -m compileall -q app.py config controllers services dao
python -c "from app import app; print(app.test_client().get('/').status_code)"
```

- **Connection / DNS / SSL error:** verify `DATABASE_URL` includes `?sslmode=require`, uses the `-pooler` endpoint for app traffic, and that the Neon compute is active.
- **No plans appear:** verify `sql/schema.sql` was applied to the target Neon branch and `membership_plans` has `is_active = TRUE` rows.
- **Form reports an error:** inspect Vercel Function Runtime Logs and verify `DATABASE_URL` and `leads` table schema.
- **CSRF error:** ensure browser cookies are enabled and `SECRET_KEY` is set and stable across deployments.
- **Assets 404 on Vercel:** confirm `public/css/style.css` and `public/js/script.js` are committed and the Vercel project root points to the repository root.

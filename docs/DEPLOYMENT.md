# Hosting, deployment and backup

PropManager is hosted entirely on Vercel: the Vite frontend is served as a static
site and the Flask API runs as a Python serverless function, both on the same
domain. PostgreSQL (Neon) is the only hosted database. SQLite remains the
local/test default because Vercel's filesystem is read-only.

## Architecture

```text
browser  ──>  https://<project>.vercel.app
                 ├── /                 static Vite build (dist/)
                 ├── /p/:id            rewritten to index.html (public pages)
                 └── /api/:path*       rewritten to /api/index
                                          └── Flask app (api/index.py -> backend.app)
                                                 └── Neon Postgres via DATABASE_URL
```

Because `/api/*` is same-origin, `HttpOnly` + `SameSite=Lax` session cookies
and CSRF tokens work without CORS configuration. `COOKIE_SECURE=true` is set in
production so cookies are only sent over HTTPS.

## Repository files used by Vercel

| File | Purpose |
| --- | --- |
| `vercel.json` | Build settings, `/api/*` and `/p/*` rewrites, security headers |
| `api/index.py` | Python function entrypoint; exports the Flask `app` |
| `api/requirements.txt` | Python dependencies installed by Vercel's Python builder |
| `.vercelignore` | Excludes local artifacts (venv, caches, SQLite, docs, node_modules) |

`api/index.py` prepends the repository root to `sys.path` and imports
`backend.app:app`, so the Flask application stays in one place for both local
and hosted runs.

## Vercel project settings

Import the repository with these settings (they can be set in the dashboard or
via the CLI; `vercel.json` declares the same build values):

- **Root directory:** repository root (leave unset)
- **Framework:** Other / no framework (do **not** select Flask — that would set
  the root directory to `backend/` and break the Vite build)
- **Install command:** `npm ci`
- **Build command:** `npm run build`
- **Output directory:** `dist`
- **Function region:** must match the Neon database region (see below).

`vercel.json` sets `"regions": ["sin1"]` because the hosted Neon database is in
`ap-southeast-1` (Singapore). Keeping the function and database in the same
region cuts each query round trip from ~230 ms to a few milliseconds — the
single biggest performance lever in this deployment. If you use a different
Neon region, change this value to the matching Vercel region (for example
`bom1` for Mumbai or `iad1` for US East).

Vercel detects `api/index.py`, installs `api/requirements.txt`, and emits a
Python function at `/api/index`. `vercel.json` rewrites all `/api/:path*`
requests to that function, so Flask routes are reachable at their normal paths.

## Environment variables

Set these in the Vercel project (Production, and Preview/Development as needed).
Secrets must not be committed or pasted into chat.

| Variable | Purpose |
| --- | --- |
| `DATABASE_URL` | Neon **pooled** Postgres connection string. Required in production; the app adds `sslmode=require` and creates the schema on first boot. |
| `COOKIE_SECURE` | `true` in production so session cookies are Secure. |
| `SEED_TOKEN` | Optional secret guarding the one-time hosted seed endpoint. See below. |
| `GEMINI_API_KEY` | Free-provider shortcut: sets the Gemini endpoint and model automatically. |
| `GROQ_API_KEY` | Free-provider shortcut: sets the Groq endpoint and model automatically. |
| `AI_API_URL` | Optional explicit OpenAI-compatible chat endpoint; overrides provider defaults. |
| `AI_API_KEY` | Optional explicit key, server-side only. Takes precedence over provider keys. Empty means the rule-based fallback is used. |
| `AI_MODEL` | Optional explicit model name. |
| `AI_TIMEOUT` | Optional request timeout in seconds, default `12`. |

See `docs/AI_SETUP.md` for step-by-step free-provider setup.

Local-only frontend variables live in `.env`: `VITE_API_PROXY_TARGET`
(default `http://127.0.0.1:5000`) and `VITE_DATA_MODE` (`api` or `demo`).

## Deploying

```sh
# link once, then deploy
vercel link
vercel deploy --prod --yes
```

With Deployment Protection enabled, use `vercel curl` (which adds the bypass
header) instead of plain `curl` to verify:

```sh
vercel curl /api/health
vercel curl /api/health/ready
vercel curl /api/auth/me          # 401 JSON when signed out
vercel curl /                     # Vite HTML
vercel curl /p/12                 # public property page HTML
```

Expected responses:

- `/api/health` → `{"status":"ok"}`
- `/api/health/ready` → `{"status":"ready"}` (confirms `DATABASE_URL` works)
- `/api/auth/me` when signed out → `{"error":"Sign in to continue."}`

To inspect runtime errors:

```sh
vercel logs
```

## Seeding hosted demo data

The local `seed-demo` CLI deliberately refuses to run when `COOKIE_SECURE=true`.
For a hosted database, set `SEED_TOKEN` and call the guarded endpoint once:

```sh
vercel curl /api/admin/seed-demo -- --silent -X POST -H "X-Seed-Token: $SEED_TOKEN"
```

This resets and recreates the named demo personas. Do not leave seeding open
without `SEED_TOKEN`; the route returns 403 when the token is missing or wrong.
For a real production database, prefer not to seed demo records at all.

## Performance notes

Vercel functions pay a cold-start cost per request, and each Postgres query is
a network round trip to Neon (~200 ms when regions differ). The app reduces
both costs:

- `connect()` caches the Postgres connection per warm function instance and
  reuses it instead of paying a new TLS handshake on every request.
- `init_db()` batches all schema DDL into one statement — one round trip —
  instead of ~43 separate statements on cold starts.
- Commission cycles are generated once per period, not on every ledger read.
- The frontend fires all independent reads in parallel and caches the loaded
  snapshot in `sessionStorage` for 60 s, so refresh and navigation are instant.

The largest remaining factor is network distance to Neon, which is why
`regions` is pinned to the database's region. Also use Neon's pooled
connection string and disable Neon scale-to-zero (or use a paid plan with a
warm compute) for consistently fast first loads.

## Backups and scheduled jobs

- SQLite `backup`/`restore` CLI commands are disabled in Postgres mode. Use
  Neon point-in-time recovery or scheduled `pg_dump` instead.
- Commission generation is idempotent. Run `POST /api/commissions/generate`
  from an authenticated broker/owner session, or schedule it with Vercel Cron
  or an external scheduler that calls a token-protected endpoint.
- Re-seeding is destructive (`--reset`); keep the `SEED_TOKEN` private.

## Local development

SQLite is used automatically when `DATABASE_URL` is unset, so no external
services are needed locally.

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements-dev.txt
npm install
COOKIE_SECURE=false .venv/bin/python -m flask --app backend.app run
npm run dev
COOKIE_SECURE=false .venv/bin/python -m flask --app backend.app seed-demo
```

Open the Vite URL (usually `http://localhost:5173`); `/api` is proxied to Flask
at `127.0.0.1:5000`. Run the checks with:

```sh
.venv/bin/python -m pytest -q
npm run build
```

# Hosting and backup

## Recommended stack

- **Frontend:** Vercel, Vite static build from the repository root.
- **API:** Flask behind Gunicorn on Render or Railway.
- **Database:** Neon Postgres via `DATABASE_URL`.

Neon hosts the database, not the Python app; the Flask API still needs a Python host. SQLite remains the local/test default.

## 1. Neon Postgres

1. Create a Neon project and database.
2. Copy the **pooled** connection string. It looks like `postgresql://user:pass@host/db`.
3. Set it as `DATABASE_URL` on the API host. Do not paste credentials into chat or commit them.
4. The app adds `sslmode=require` if the URL does not already specify it, and creates the schema on first boot through `init_db()`.
5. Neon's free tier autosuspends, so expect cold starts; use the pooled URL, not the direct one.

Migrating existing SQLite rows is not automatic. For a fresh hosted deployment there is nothing to migrate. For an existing SQLite database, use the staged plan in `docs/OPERATIONS.md`.

## 2. API on Render

`render.yaml` in the repository root defines:

- a Python web service running `gunicorn "backend.app:app" --bind 0.0.0.0:$PORT --workers 2 --timeout 120`
- a monthly cron job running `python -m flask --app backend.app generate-commissions`
- `COOKIE_SECURE=true`
- `DATABASE_URL` as a secret env var (fill it in the Render dashboard)

Steps:

1. Create a Render Blueprint from the repository.
2. Fill the `DATABASE_URL` secret with the Neon pooled URL.
3. Deploy. Check `/api/health/ready` returns `{"status":"ready"}`.

## 3. API on Railway

`railway.json` and `Procfile` are included. Create a Railway service from the repository, set `DATABASE_URL` and `COOKIE_SECURE=true`, and Railway will start Gunicorn using the configured command. Schedule commission generation with Railway Cron or an external scheduler.

## 4. Frontend on Vercel

`vercel.mjs` is the project config:

- framework: Vite
- build: `npm run build`
- output: `dist`
- `/api/:path*` rewritten to `API_ORIGIN`
- `/p/:path*` rewritten to `index.html` for public property pages
- security headers on all responses

Steps:

1. Import the repo into Vercel. Keep the **project root at the repository root**.
2. Set the project env var:
   ```text
   API_ORIGIN=https://your-render-or-railway-host
   ```
   Origin only — no trailing slash and no `/api` suffix.
3. Deploy and verify `https://<your-site>/api/health`.

## 5. Environment variables

| Variable | Where | Purpose |
| --- | --- | --- |
| `API_ORIGIN` | Vercel | Hosted API origin for the `/api/*` rewrite |
| `DATABASE_URL` | Render/Railway | Neon pooled Postgres connection string |
| `COOKIE_SECURE` | Render/Railway | Set to `true` in HTTPS deployments |
| `VITE_API_PROXY_TARGET` | local frontend | Optional local proxy override; defaults to `http://127.0.0.1:5000` |
| `VITE_DATA_MODE` | local frontend | `demo` uses browser-local sample data; default `api` uses Flask |
| `AI_API_URL` | API host | OpenAI-compatible chat endpoint; defaults to OpenAI |
| `AI_API_KEY` | API host | Secret key, server-side only. Leave empty for deterministic fallback |
| `AI_MODEL` | API host | Model name, default `gpt-4o-mini` |
| `AI_TIMEOUT` | API host | Request timeout in seconds, default `8` |

Never expose `AI_API_KEY` to the browser. The frontend calls `/api/assistant`, `/api/ai/suggest-ticket` and `/api/tickets/{id}/ai-summary`; the Flask server holds the key and enforces role checks. If the AI call fails or no key is configured, the app uses its built-in rule-based fallback so local development still works.

## Cookies and CORS

Keep `/api/*` as a Vercel rewrite. The browser then talks only to the Vercel domain, so `HttpOnly` + `SameSite=Lax` cookies and CSRF work without CORS configuration. If you call the API host directly from the browser instead, you need `SameSite=None; Secure` and explicit credentialed CORS.

## Backups and jobs

- SQLite `backup`/`restore` CLI commands are disabled in Postgres mode. Use Neon point-in-time recovery or scheduled `pg_dump`.
- Commission generation is idempotent; run it monthly through the Render cron or Railway Cron.
- Do not seed demo data in a production database. `seed-demo` refuses hosted databases unless `--force` is passed.

## Alternative: Vercel + PythonAnywhere + SQLite

For a low-effort demo, run Flask on PythonAnywhere with a persistent SQLite file and point Vercel's `API_ORIGIN` at it. This is fine for an OJT demo but not for multi-user production: one-writer file, no managed recovery, and PythonAnywhere free tier may restrict outbound connections to Neon.

## Local development

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements-dev.txt
npm install
COOKIE_SECURE=false .venv/bin/python -m flask --app backend.app run
npm run dev
```

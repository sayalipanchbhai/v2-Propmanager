# Public deployment

This branch deploys the clean, public PropManager site: no demo accounts, no seeded personas and no browser-local sample data.

## Vercel project

- **Repository:** `sayalipanchbhai/v2-Propmanager`
- **Branch:** `public-site`
- **Root directory:** repository root
- **Framework:** Other / unset (do not select Flask)
- **Install command:** `npm ci`
- **Build command:** `npm run build`
- **Output directory:** `dist`
- **Function region:** `sin1` (match the Neon database region)

`api/index.py` exports the Flask app for `/api/*`; `vercel.json` rewrites `/api/:path*` to it and `/p/:path*` to the SPA.

## Environment variables

| Variable | Purpose |
| --- | --- |
| `DATABASE_URL` | Neon **pooled** Postgres connection string. Required in production; schema is created on first boot. |
| `COOKIE_SECURE` | `true` in production. |

No `SEED_TOKEN` is used and no seed endpoint exists on this branch.

## First run

1. Create a fresh Neon database and set `DATABASE_URL` in the Vercel project.
2. Deploy the `public-site` branch.
3. Verify `GET /api/health` → `{"status":"ok"}` and `GET /api/health/ready` → `{"status":"ready"}`.
4. Register the first owner or renter through the sign-in page.
5. Provision broker accounts by inserting them with the Flask shell/CLI, since public sign-up intentionally offers only owner and renter.

## Local development

SQLite is used when `DATABASE_URL` is unset:

```sh
npm ci
COOKIE_SECURE=false .venv/bin/python -m flask --app backend.app run
npm run dev
```

## Notes

- The database starts empty by design — there is no demo data on this deployment.
- Commission entries are ledger obligations only; no money is collected.
- SQLite backup commands are disabled with Postgres; use Neon point-in-time recovery or `pg_dump`.

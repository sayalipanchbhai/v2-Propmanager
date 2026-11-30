# PropManager — v2 integrated build

PropManager is a broker-supported rental platform with a B2C discovery journey and a B2B brokerage workspace. This folder combines the **v2 visual redesign** (vanilla JS + Vite) with the full Flask backend and workflows built through Phase 5.

The app covers: role-aware accounts, searchable listings with a map, unit-level inventory, applications with timelines, a broker priority queue and board, in-app notifications, organizations/teams/invitations, per-organization commission terms, owner leads, vendor/technician operations, SLA flags, audit logging, advisory SLAs, feedback, documents, preventive maintenance, analytics, a plain-language policy page, a navigation assistant, and optional AI-backed triage suggestions and ticket briefs through an OpenAI-compatible endpoint (deterministic fallback when no key is configured).

> Demo only: commission entries are obligations, no money is collected, broker accounts are provisioned by the operator, and legal wording is not invented in the app.

## Project layout

```text
v2-Propmanager-main/
├── backend/          Flask API, SQLite/Postgres support, pytest suite
├── docs/             PRD, API, deployment, operations, legal and feature script
├── src/              v2 frontend (main.js, services, hooks, data, CSS)
│   ├── services/     apiClient.js + backendAdapter.js (maps backend JSON to v2 models)
│   ├── data/         demoData.js fallback for VITE_DATA_MODE=demo
│   └── styles.css    v2 visual system
├── index.html
├── vite.config.js    /api proxy to Flask (local only)
├── vercel.json       Vercel build, /api and /p rewrites, security headers
├── api/              Vercel Python function entrypoint + requirements
└── .env.example
```

## Tech stack

- **Frontend:** vanilla JavaScript ES modules, Vite 6, custom CSS design system, Leaflet + OpenStreetMap maps. No heavy framework in the final build.
- **Adapter:** `src/services/backendAdapter.js` maps API responses to the UI view models and maps UI actions back to endpoints.
- **Backend:** Flask 3 + Python 3.12 behind Gunicorn; raw SQL with a SQLite/Postgres compatibility layer.
- **Data:** SQLite locally and for tests; Postgres via `DATABASE_URL` and psycopg 3 for hosted Neon deployments.
- **Security:** Argon2id, server-side opaque sessions, SHA-256 token hashes, HttpOnly/SameSite/Secure cookies, CSRF, RBAC, login throttling, security headers.
- **Infrastructure:** Vercel-only (static Vite site + Flask serverless function), Neon Postgres, `vercel.json` and `api/index.py`.
- **Verification:** 40 pytest tests, Vite production build, live smoke checks for broker, owner and renter.

## Run locally

Requirements: Node.js and Python 3.10+.

From the repository root:

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements-dev.txt
npm install
```

Copy `.env.example` to `.env`. For local HTTP, set `COOKIE_SECURE=false`. For hosted Postgres (Neon), set `DATABASE_URL` instead; SQLite remains the local default.

Terminal 1 — API:

```sh
COOKIE_SECURE=false .venv/bin/python -m flask --app backend.app run
```

Terminal 2 — frontend:

```sh
npm run dev
```

Open the Vite URL (usually `http://localhost:5173`). `/api` is proxied to Flask at `127.0.0.1:5000`.

Seed realistic demo data:

```sh
COOKIE_SECURE=false .venv/bin/python -m flask --app backend.app seed-demo
# or --reset to recreate it
```

Named demo accounts with one-click logins on the sign-in page:

| Persona | Email | Password |
| --- | --- | --- |
| Broker — Asha Mehta | `asha.broker@propmanager.demo` | `BrokerDemo@2026` |
| Owner — Rohan Kapoor | `rohan.owner@propmanager.demo` | `OwnerDemo@2026` |
| Renter A — Meera Iyer | `meera.renter@propmanager.demo` | `RenterDemo@2026` |
| Renter B — Arjun Nair | `arjun.renter@propmanager.demo` | `RenterDemo@2026` |
| Renter C — Tara Deshmukh | `tara.renter@propmanager.demo` | `RenterDemo@2026` |

See `docs/DEMO_ACCOUNTS.md` for what each persona showcases.

## Frontend-to-backend adapter

The v2 UI expects collections such as `requests`, `properties`, `tenants`, `technicians`, `notifications` and `activity`. `src/services/backendAdapter.js` fetches the real API and maps each response into those view models:

- `requests` ← `/api/tickets` (timeline, SLA flags, assignee, vendor, cost, photos)
- `properties`, `units`, `tenants` ← `/api/properties`, `/api/properties/:id/units`, `/api/applications`
- `technicians` ← organization assignees + vendors
- `payments` ← `/api/commissions` (ledger only)
- `activity` ← `/api/orgs/:id/audit`
- `documents`, `preventive` ← organization endpoints
- mutations map to tickets, operations, properties, units, vendors, leads, enquiries, feedback and saved searches

Authentication uses real server sessions: `/api/auth/me`, `login`, `register`, `logout`. Cookies are `HttpOnly` + `SameSite`, CSRF tokens are sent on mutations, and roles come from the server — the old client-side role switch is disabled. Set `VITE_DATA_MODE=demo` only if you want the original browser-local demo data.

## Public pages

`/p/:id` renders a shareable public property page. `vercel.json` rewrites that path to the SPA.

## Production deployment

The app is deployed entirely on Vercel at `https://v2-propmanager-dwp7.vercel.app`:

- `/` — Vite static build.
- `/api/*` — Flask function (`api/index.py`), same-origin with the frontend.
- `/p/:id` — public property page (rewritten to the SPA).
- `DATABASE_URL` points to Neon Postgres; `COOKIE_SECURE=true` in production.

`docs/DEPLOYMENT.md` covers project settings, environment variables, seeding,
backups and verification. Redeploy with `vercel deploy --prod --yes`.

## Tests and build

```sh
.venv/bin/python -m pytest -q
npm run build
```

All 40 backend tests pass and the production build succeeds.

## Documentation

See `docs/PRD.md` for scope and phase status, `docs/API.md` for endpoints, `docs/FEATURE_SCRIPT.md` for the demo walkthrough, `docs/DEPLOYMENT.md` and `docs/OPERATIONS.md` for hosting/backups, `docs/LEGAL_APPROACH.md` for the internal legal posture, `docs/FIGMA_LOGO_PROMPT.md` for a ready-to-use brand/logo design prompt, and `docs/AI_SETUP.md` for connecting a free AI provider, `docs/DEMO_VIDEO_SCRIPT.md` for a two-minute teleprompter walkthrough, `docs/VIVA_PREP.md` for viva Q&A, and `ppt/PropManager_Viva_Deck.pptx` for the branded presentation (regenerate with `ppt/build_deck.py`).

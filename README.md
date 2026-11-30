# PropManager — public deployment

PropManager is a rental and property-care platform for renters, owners and brokers. This branch is the **public site**: no demo accounts, no seeded personas and no browser-local sample data. Visitors create a real account and start with an empty workspace.

The demo/viva build remains on `main` / `master`.

## Stack

- **Frontend:** Vite + vanilla JavaScript ES modules, custom CSS, Leaflet maps.
- **API:** Flask 3 on Vercel as a Python serverless function.
- **Database:** Neon Postgres via `DATABASE_URL`. SQLite is available for local development only.
- **Security:** Argon2id hashes, server-side opaque sessions, HttpOnly/Secure/SameSite cookies, CSRF double-submit tokens, RBAC in the API.

## Local development

```sh
npm install
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements-dev.txt
COOKIE_SECURE=false .venv/bin/python -m flask --app backend.app run
npm run dev
```

Open `http://localhost:5173`; `/api` is proxied to Flask. SQLite is used when `DATABASE_URL` is unset.

Sample data is preloaded so every screen has content. Sign in with any of these accounts (password `OwnerDemo@2026`, `BrokerDemo@2026` or `RenterDemo@2026` respectively): `rohan.owner@propmanager.demo`, `asha.broker@propmanager.demo`, `meera.renter@propmanager.demo`, `arjun.renter@propmanager.demo`, `tara.renter@propmanager.demo`. Owners get a private workspace automatically on new signup; broker accounts are provisioned by the operator. The sidebar workspace selector switches between organizations, and owners/brokers can add properties, technicians, preventive schedules and maintenance requests from the UI. `Portfolio insights` uses live analytics data.

## Hosted deployment

The public deployment uses a separate Vercel project and an empty Neon database. See `docs/DEPLOYMENT.md` for project settings, environment variables and verification.

## Tests and build

```sh
.venv/bin/python -m pytest -q
npm run build
```

## Documentation

`docs/API.md` — endpoints. `docs/PRD.md` — scope. `docs/OPERATIONS.md` — operations. `docs/DEPLOYMENT.md` — hosting. `docs/LEGAL_APPROACH.md` — internal legal posture. `docs/FIGMA_LOGO_PROMPT.md` — brand prompt, `docs/WIREFRAME_CURRENT.html` — visual wireframe of every major screen in the live app, and `ppt/PropManager_Starter_5.pptx` — a five-slide starter deck in the same design language (regenerate with `ppt/build_starter.py`).

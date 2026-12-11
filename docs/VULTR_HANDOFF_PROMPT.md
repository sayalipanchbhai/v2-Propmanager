# PropManager public build — Vultr engineering handoff

Copy the prompt below into the next coding session to continue work on the public build.

---

## Prompt

You are continuing **PropManager**, the clean public build of a rental and property-care application. Work in the local repository `v2-Propmanager-public`, on branch `public-site`, which tracks `origin/public-site` in the GitHub repository `sayalipanchbhai/v2-Propmanager`.

### Branch and Git rules

- Keep `public-site` separate from `main` and `master`. Do not merge those branches or force-push.
- Preserve the public branch’s clean UI and existing fixes. Do not restore demo-persona buttons or browser-local seed data.
- Before editing, check `git status --short --branch`, the current branch, and the remote.
- Do not claim a change is pushed unless `git status` is clean and the remote branch points to the commit.
- There is a sibling worktree `v2-Propmanager-main` on `master`. It contains Vultr deployment work and an uncommitted local-LLM edit to `src/services/backendAdapter.js`. Do not copy that partial edit blindly: it currently calls `request('/api/orgs')` even though the API client already prefixes `/api`, and it uses single-quoted strings around `${orgId}` so interpolation would not happen. No `backend/db.py` extraction or database-error logging change was found in the checked repositories. These changes are not part of the public branch and are not pushed.

### Product and architecture

- Frontend: Vite, vanilla JavaScript ES modules, custom CSS, Leaflet maps.
- Backend: Flask API in `backend/app.py`; local development defaults to SQLite.
- Hosted data: PostgreSQL through `DATABASE_URL` and psycopg.
- Authentication: Argon2id password hashes, opaque server-side session cookies, CSRF protection and API-level role checks.
- Public account roles are renter, owner and broker. Vendor entries are organization records, not login accounts. Technician access is represented by an organization membership role; do not add a global login role without checking the database constraints and authorization rules.
- `src/services/apiClient.js` sends same-origin requests under `/api`.
- `src/services/backendAdapter.js` loads API data into UI collections, maps properties/tickets/vendors, and invalidates its session-storage snapshot after writes.
- Property creation posts to `/api/properties`; request creation posts to `/api/tickets`; technician creation is currently a UI label for creating an organization vendor at `/api/orgs/{orgId}/vendors`.
- On reload, `loadAll()` rebuilds UI collections from `/api/properties`, `/api/tickets`, `/api/orgs`, `/api/orgs/{orgId}/vendors`, and related endpoints. When investigating missing data, verify the POST response and a fresh GET after mutation.

### Current hosting direction

The owner wants the public build hosted on the supplied Vultr Ubuntu instance (`108.61.251.176`) instead of Vercel/Neon. Domain, DNS, firewall, Docker installation, mounted-volume path, credentials and live migration are operator steps; none are completed merely by editing this repository.

- The current `public-site` branch still has Vercel/Neon language in `docs/DEPLOYMENT.md`; update it for Vultr.
- Docker Compose/Caddy/Nginx deployment configuration exists on sibling `master` at commit `4560542` (`vultr deployment`). Port/adapt only the required deployment files into `public-site`; do not merge the whole branch.
- Intended topology: Caddy handles public HTTPS; Nginx serves the Vite build and proxies `/api`; Flask/Gunicorn and PostgreSQL stay on a private Docker network. Do not publish ports 8000 or 5432.
- Use a domain with a DNS A record to `108.61.251.176` for browser-trusted TLS and `Secure` session cookies. Do not claim HTTPS is ready using only the raw IP.
- Use a private `deploy/vultr/.env`, excluded from Git. Never request or print passwords, connection strings, API keys or private SSH keys.
- Neon data is not copied automatically. Migration must be a separate, verified export/import before users switch over. Preserve the old database until verification.
- Earlier Vultr notes list Ubuntu `26.10` and `26.1`; check `/etc/os-release` on the server before choosing Docker installation instructions.

### Known verification state

On the inspected `public-site` checkout at `c2c86f4`:

- `python3 -m pytest -q`: **45 passed**.
- `npm run build`: **passed**.
- Backend tests cover create/read behavior for properties and tickets and vendor creation/assignment APIs. These tests use a local test database, not the live Vultr database.
- No live Vultr deployment, Neon migration, or end-to-end browser refresh against the hosted database has been verified.
- The sibling `master` worktree has an uncommitted adapter change and must not be described as pushed.

### Work requested next

1. Re-check both branches and current repo status before editing.
2. Reproduce the symptom safely with a disposable test database: create a property, request/ticket and vendor/technician entry; refetch them through the API; reload the frontend and confirm they render.
3. Inspect browser Network/Console errors and API logs if a record is missing. Avoid swallowing load errors silently; show a useful UI error without leaking secrets or tenant data.
4. Check organization ID selection after cache invalidation and verify API paths. Do not change the public branch based on the sibling worktree’s unfinished patch without reproducing the bug here.
5. Port the Vultr Compose files and update the public branch README, deployment guide and environment example. Preserve the clean public experience and keep secrets out of Git.
6. Update this handoff with exact completed checks, unresolved items and commit IDs. Run project checks after code changes. Push only to `origin/public-site` if explicitly requested for that change; never force-push.

### Important repo mismatch to correct

Some public-branch documentation may be stale: verify README claims about seeded demo data and demo accounts against the actual code before publishing. This public build should start with an empty database and should not expose internal logbook/autofill material or demo credentials.

---

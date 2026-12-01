# PropManager — Logbook support

**Candidate:** Aranya Datta  
**Organization:** Polaris School of Technology  
**Designations:** Product Development · Frontend Developer Associate · Data Analyst Associate · Open Source Software Engineer Associate  
**Project:** PropManager — rental and property-care platform  
**Period covered:** 5 October 2026 – 1 December 2026  
**Teammate:** Sayali — led the complete frontend revamp after 23 November 2026  

---

## Part 1 — Prompt for ChatGPT to fill logs from 5 October to 23 November 2026

Paste this into ChatGPT:

```text
You are writing a college OJT logbook in formal first-person style for Aranya Datta, Polaris School of Technology. Project: PropManager, a rental and property-care platform with three role-aware views for Renter, Owner and Broker. Designations: Product Development, Frontend Developer Associate, Data Analyst Associate, Open Source Software Engineer Associate.

Write daily/weekly logbook entries from 5 October 2026 to 23 November 2026. During this period the work was done with ChatGPT before moving to OpenCode. Keep the tone professional and factual, with entries like: date, task performed, tools used, what was learned, and outcome.

Cover this progression:
- Requirements gathering and problem definition: property maintenance is split across calls, messages and spreadsheets; one shared record is needed for renters, owners and brokers.
- PRD and scope: three roles, listings with unit inventory, applications with timelines, issue reporting, broker priority queue and board, commission ledger, organizations, analytics, policy page and navigation assistant.
- Low-fidelity wireframes: three role views in one application shell, documented as PropManager-Brokerage-Wireframe.svg/pdf.
- Frontend planning: Vite + vanilla JavaScript ES modules, custom CSS design system, Leaflet maps, backendAdapter.js mapping API JSON into UI view models.
- Backend planning: Flask 3, Python 3.12, raw SQL with SQLite locally and Postgres compatibility, Argon2id passwords, opaque server sessions, CSRF, RBAC.
- Demo persona planning: five named accounts — broker, owner and three renters — with one-click logins on the sign-in page.
- Seed data planning: eight stock-image listings across apartments, PG rooms and offices, units, rentals, applications, issues, notifications and two months of commission entries.
- Security and documentation: security headers, login throttling, plain-language policy page, API reference, operations and deployment notes.
- Testing: pytest suite and Vite production build.
- Final pre-OpenCode state: a working local demo with three role views, seeded demo data and documentation.

Generate clean logbook entries in chronological order. Do not mention OpenCode for dates before 24 November. Do not invent credentials, secrets or deployment URLs.
```

---

## Part 2 — Actual logs after shifting to OpenCode (24 November – 1 December 2026)

### 24 November 2026 — Handoff to OpenCode and project review
Shifted the remaining work to OpenCode. Reviewed the existing repository, backend tests, Vite build and deployment files. Confirmed the local demo was working and identified pending production issues: Vercel routing for `/api/*`, read-only filesystem constraints on Vercel and missing Postgres configuration for the hosted environment.

### 25 November 2026 — Vercel deployment fixes and API routing
Added `vercel.json` with static rewrites for `/api/:path*` and `/p/:path*`, Vite build settings and security headers. Added `api/index.py` as the Vercel Python function entrypoint exporting the Flask app. Fixed the "No Output Directory named dist" build error by correcting ignore rules. Deployed the demo site to Vercel and diagnosed runtime errors in the Flask function.

### 26 November 2026 — Postgres compatibility and hosted seeding
Fixed multiple SQLite-to-Postgres compatibility issues: DDL batching into one statement, Postgres row factory with integer indexing, sqlite-style `lastrowid` on the wrapped psycopg cursor, SQL placeholder translation that protects string literals, reserved-word alias fixes, and iterable cursor support. Added a token-protected hosted seeding endpoint to populate the Neon database with demo personas. Verified `/api/health` and `/api/health/ready`.

### 27 November 2026 — Performance tuning and regional co-location
Diagnosed slow API responses with timing logs. Found that the Vercel function was in Virginia while the Neon database was in Singapore. Added `psycopg_pool` connection pooling and pinned the Vercel function region to `sin1`. API response time dropped from roughly 2.5 seconds to about 0.2 seconds. Cached session-to-user lookups and parallelized frontend reads. Documented the performance decisions in deployment notes.

### 28 November 2026 — Viva and demo preparation
Prepared a two-minute teleprompter demo script, a full viva Q&A sheet covering architecture, CORS, CSRF, JWT, Supabase comparison, security and limitations, and a Figma prompt for the PropManager logo using the existing house mark and green/sage/amber palette. Generated an 11-slide branded viva presentation from the project's UI design language.

### 29 November 2026 — Clean public branch and separate deployment
Created a separate `public-site` branch without demo buttons, seeded personas and browser-local demo data. Registered a separate Vercel project `propmanager-live` and created a fresh Neon Postgres project in the Singapore region. Added `DATABASE_URL` as a hidden Vercel secret. Deployed the clean public version at `https://propmanager-live.vercel.app`, keeping the original demo deployment untouched.

### 30 November 2026 — Public-site hardening and sample data
Added realistic sample data to the public database so every section had content: properties, units, applications, tickets, notifications, organizations, leads, documents, preventive schedules, commission entries and analytics. Added vendors/technicians, fixed the workspace dropdown to show property details, enabled property creation for owners and brokers, and verified all role-based endpoints. Fixed strict ID comparison issues that prevented detail modals from opening. Added a five-slide starter presentation and a current-app HTML wireframe.

### 1 December 2026 — Final fixes and logbook preparation
Implemented a single-file action queue so property, technician and request submissions are processed one at a time. Added busy spinners on submit buttons and a minimum visible loading state. Fixed a validation bug that incorrectly required an address on the technician form. Fixed stale workspace ID handling so new technicians are created in the current user's active workspace and remain visible after refresh. Removed duplicate and test records from the live database. Prepared this logbook handoff.

---

## Key outcomes to mention in the viva

- Production hosting is Vercel-only: static Vite frontend plus Flask serverless function.
- Neon Postgres is used in production; SQLite remains the local default.
- Same-origin routing removes the need for CORS configuration.
- Security: Argon2id, opaque sessions, SHA-256 token hashes, HttpOnly/Secure/SameSite cookies, CSRF double-submit and API-level RBAC.
- Performance: regional co-location, connection pooling, batched DDL, session cache, optimistic UI updates and queued writes.
- Collaborator note: Sayali revamped the complete frontend after 23 November; Aranya handled backend, deployment, QA and documentation in OpenCode.

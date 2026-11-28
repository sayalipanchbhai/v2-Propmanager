# Handoff prompt for Sayali — 2-minute product pitch

Copy everything in the block below into ChatGPT and ask it to help you rehearse a 2-minute pitch. It already includes the full context, tech stack, market comparison and the exact angle we want.

```text
You are helping me rehearse a 2-minute investor/mentor pitch for PropManager. I am Sayali, co-founder. Ask me questions if needed, but first give me a tight 2-minute script in simple, confident language, with a 30-second hook, a 60-second product walkthrough, a 20-second market comparison, and a 10-second close. Do not overclaim. Treat this as a working demo, not a production payments or legal platform.

## What PropManager is

PropManager is not another property listing website. It is the operating layer for rentals after someone finds a home. It connects renters, property owners and brokers/managers in one role-aware workspace, and carries the whole relationship from application to unit assignment, issue resolution, commission ledger and portfolio analytics.

Our radical angle: most property portals stop at discovery and lead generation. We start where they stop — the actual coordination work between a landlord, a tenant and a broker. A listing is just the entry point; the product is the shared record of what happens next.

## Who it serves

- Renters: browse homes, apply, see decisions and timelines, report issues, follow status, view their own ledger entries.
- Owners: publish multiple property types with unit/room counts, review applications, accept or decline with reasons, see issues and owner-side ledger.
- Brokers/managers: one operations dashboard for applications, a ranked priority queue, vendor/technician assignment, visit scheduling, repair costs, commission ledger, organization teams, leads and audit history.

## What is actually built (demo truth)

- Real server-backed auth: Argon2id passwords, opaque server sessions, hashed tokens, CSRF, role checks, login throttling.
- Multi-unit listings: apartment, PG/hostel and office/commercial, with unit-level availability. Multiple renters can be accepted at the same property.
- Applications with status timelines and decline reasons visible to renters.
- Maintenance tickets with categories, importance, mandatory reason when skipped, similar-report and distinct-resident counts, advisory overdue/escalation flags, vendor assignment, scheduled visits, repair cost, photo metadata, feedback after resolution and audit history.
- Commission ledger: 10% per side by default, configurable per organization in basis points, recurring monthly, unique per rental/month/party, no money collected.
- B2B organizations: teams, roles, invitations, linked properties, leads, portfolio health and CSV exports.
- Discovery: map search with price pins, richer filters, saved searches, shortlists, verified listings, public shareable property pages, viewing enquiries that become CRM leads.
- Analytics: real role-scoped charts with a detailed table toggle.
- A plain-language navigation assistant that opens screens from natural-language requests.
- Plain-language policy page and internal legal posture note; no invented lease clauses or legal advice.
- Seeded demo: 5 realistic personas and 8 stock-image listings across Pune and Mumbai.

## Market comparison — how we are different from Magicbricks / NoBroker

Magicbricks is a discovery marketplace: huge inventory, SEO pages, maps, filters, leads and broker ads. It wins at finding a property. NoBroker tries to remove the broker entirely. MyGate owns the building gate: visitor entry, guards and society notices — but a visitor log is not a repair log.

We are none of those. We are the brokerage operating system: the shared workflow between discovery and move-out. Our USP is the ticket. In most apps a complaint is a chat message; in PropManager it is a first-class record with role-aware reporting, human triage, similar-report and distinct-resident counts, advisory SLA, assignment, visit scheduling, repair cost, status history, resident feedback and an audit trail — across an entire portfolio, not one society. AI only suggests; a human always decides. We also record the commercial relationship with a commission ledger and give brokers organization teams and portfolio analytics.

Positioning lines to use:
"Magicbricks helps you find a home. MyGate guards the gate. PropManager helps everyone look after it."
"MyGate secures the gate. PropManager closes the loop."
"We don't score your issue. We show the facts and let a human decide."

## Tech stack

- Frontend: vanilla JavaScript ES modules, Vite 6, custom CSS design system, Leaflet + OpenStreetMap for maps, no heavy frontend framework in the final build.
- Frontend-to-backend adapter: `backendAdapter.js` maps Flask API responses into the UI's view models and maps UI actions back to API calls.
- Backend: Flask 3 + Python 3.12, Gunicorn for production, raw SQL with a compatibility layer.
- Data: SQLite for local demo and tests; Postgres via `DATABASE_URL` and psycopg 3 for hosted Neon deployments. `?` placeholders, DDL and date functions are translated automatically.
- Security: Argon2id password hashes, server-checked opaque session tokens stored as SHA-256 hashes, HttpOnly + SameSite + Secure cookies, CSRF double-submit, RBAC, login throttling, security headers.
- Infrastructure: Vercel frontend with `/api/*` and `/p/*` rewrites, Render/Railway for the Flask API, Neon Postgres, GitHub Actions for pytest, `vercel.mjs`, `render.yaml`, `Procfile`, `railway.json`.
- Testing: 33 pytest backend tests, Vite production build, browser smoke checks for all three roles.

## Demo credentials to mention only if asked

Broker: asha.broker@propmanager.demo / BrokerDemo@2026. Owner: rohan.owner@propmanager.demo / OwnerDemo@2026. Renters: meera.renter@, arjun.renter@, tara.renter@propmanager.demo / RenterDemo@2026. One-click buttons are on the sign-in page.

## Tone and constraints

- Calm, precise, product-minded. No hype words like "revolutionary" unless clearly framed as our belief.
- Be explicit that payments, legal documents and automated scoring are intentionally out of scope.
- If I ask for a shorter version, compress to a 45-second hook + one sentence on differentiation.
- End with a clear ask: mentor feedback on scope, or a request to see the live demo.
```

## Why this framing works

It does not pretend we beat Magicbricks at search. It reframes the category: property portals are the front door, PropManager is the operating system behind it. That lets a small demo feel strategically larger than its eight listings.

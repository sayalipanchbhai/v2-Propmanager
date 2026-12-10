# Viva Preparation — PropManager

**Candidate:** Aranya Datta  
**Programme:** B.Tech CSE, 1st year — Polaris School of Technology  
**Context:** Four-week On-Job Training (OJT) final demo  
**Team:** Aranya and Sayali; separate demo videos  

> Keep answers to 2–4 sentences. If you do not know something, say so and give the next step — that scores better than guessing. Numbers to memorise are in the cheat sheet below.

---

## One-page cheat sheet (read 10 minutes before)

- **What it is:** Rental + property-care platform for renters, owners and brokers.
- **Core idea:** A repair is a shared conversation, not a ticket number.
- **Stack:** Vite + vanilla JS frontend, Flask API, PostgreSQL, Vultr Docker Compose.
- **Deployment:** Caddy HTTPS → Nginx static site and `/api` proxy → Flask/Gunicorn → private PostgreSQL container; one public origin keeps session cookies same-origin.
- **Security:** Argon2id passwords, opaque server sessions with SHA-256 token hashes, HttpOnly/Secure/SameSite cookies, CSRF double-submit, role checks in the API.
- **Tests:** **47 pytest tests**, plus `npm run build` and live endpoint checks.
- **Demo data:** **5 personas**, **4 linked properties / 18 units** in the org, **10%** commission obligations, no money collected.
- **Performance win:** Function was in Virginia, DB in Singapore (~230 ms/query); pinned `regions: ["sin1"]` → roughly **10× faster**.
- **Known issues:** Technician assignment is manual; Portfolio insights not functional; minor spelling error when opening a property.

---

## What is CORS?

CORS (**Cross-Origin Resource Sharing**) is a browser security mechanism. By default, JavaScript loaded from one origin (scheme + host + port) cannot read a response from another origin. The server opts in with headers such as `Access-Control-Allow-Origin`; requests with credentials or custom headers trigger a preflight `OPTIONS` request.

**In this project:** the frontend and `/api/*` use one public hostname. Nginx proxies API requests internally, so the browser sees one origin. Cookies flow with `credentials: 'same-origin'` and CSRF works without CORS configuration.

**One-line answer:** *"CORS is a browser-side protection, not a server-side one. I avoid cross-origin requests by serving the frontend and proxying the API under one HTTPS hostname."*

---

## Opening and project understanding

**1. Tell me about your project in one minute.**  
PropManager is a rental and property-care platform connecting renters, owners and brokers in one role-aware workspace. It uses a Vite frontend, Flask API and PostgreSQL, packaged for a Vultr deployment. The idea is that a repair is a shared conversation, not a ticket number — everyone sees the same record and the same next step.

**2. What problem does it solve?**  
Property maintenance is usually split across calls, messages and spreadsheets. Renters report issues, brokers coordinate them and owners want visibility, but nobody shares one source of truth. PropManager gives each role a tailored view of the same workflow.

**3. Why this title — PropManager?**  
It manages the full property relationship — listings, units, applications, issues and commissions — not just a single maintenance task.

**4. Who are the users?**  
Renters browse homes, apply, report issues and see their ledger. Owners manage listings, accept applications and view portfolio health. Brokers triage issues, manage teams and coordinate the work.

**5. What was your contribution?**  
*Team framing:* "We worked as a two-person team; Sayali and I shared design decisions and tested each other's work, and we each record a separate demo video. In mine I present the frontend, API and deployment I handled."  
*Individual framing:* "This is my individual submission. Sayali is a teammate in the batch, but the code, database, deployment and this walkthrough are my own work."

**6. What does OJT mean here?**  
On-Job Training — a four-week industry-style training where I built and deployed a working application instead of only studying theory. This is the final demo submission.

---

## Architecture and tech choices

**7. Draw the architecture.**  
Browser → Caddy HTTPS → Nginx static Vite site and same-origin `/api` proxy → Flask/Gunicorn → PostgreSQL on the private container network.

**8. Why use one Vultr host for frontend, API and database?**
The project is a small OJT deployment, and a single host keeps the app and database close while avoiding a separate Vercel/Neon setup. Caddy and Nginx keep the browser-facing site and API on one HTTPS origin. The tradeoff is that we must manage server updates, Postgres backups and monitoring ourselves.

**9. Why Postgres instead of SQLite for the hosted app?**
Postgres supports concurrent requests and structured relationships across users, properties, applications and issues. SQLite remains convenient for local development and tests; the Vultr deployment runs Postgres in a persistent container volume.

**10. Why Flask?**  
It is lightweight, lets me write explicit SQL and middleware, and serves the API through Gunicorn in the deployment container.

**11. Why vanilla JS and Vite instead of React?**  
The v2 requirement was a fast, custom visual redesign. Vanilla ES modules plus an adapter layer kept the bundle small and made the mapping from API JSON to UI view models explicit.

**12. What is the adapter for?**  
`backendAdapter.js` translates Flask responses into the shapes the UI expects — requests, properties, tenants, technicians — and maps UI actions back to API calls.

**13. What is Leaflet used for?**  
The map view on Browse Homes — OpenStreetMap tiles with price pins. It is lightweight compared with heavier map SDKs.

**14. What is a serverless function?**  
Code that runs on demand in a managed runtime, scaled by the platform, with no server you maintain. PropManager's current Vultr target is not serverless: Gunicorn keeps Flask workers running in a container and Caddy/Nginx route requests to them.

**15. What is a cold start?**  
The first request after an idle period has to load the runtime and app and open database connections. I reduced it by batching schema DDL, pooling connections and caching session lookups.

---

## APIs, authentication and security

**16. What is REST?**  
An API style using URLs for resources and HTTP verbs for actions — `GET /api/properties` reads, `POST /api/applications` creates, `PATCH /api/tickets/1` updates.

**17. Walk me through sign-in.**  
`GET /api/auth/csrf` sets a CSRF cookie. The login POST sends credentials plus `X-CSRF-Token`. The server verifies the password, creates an opaque session token, stores only its SHA-256 hash and sets an `HttpOnly`, `Secure`, `SameSite=Lax` cookie.

**18. Authentication vs authorization?**  
Authentication answers *who are you* — the session cookie. Authorization answers *what may you do* — role checks enforced in every Flask route, not just the UI.

**19. Why Argon2id?**  
It is a memory-hard password hash resistant to GPU attacks, and it includes a salt. Never store plain or fast hashes like MD5/SHA-1.

**20. Why hash the session token in the database?**  
If the database leaks, an attacker gets hashes, not usable session cookies. The raw token exists only in the browser cookie.

**21. What is CSRF and how do you stop it?**  
A malicious site submits a request using your cookies. We use a double-submit token: a readable `pm_csrf` cookie must match the `X-CSRF-Token` header on every mutation, compared with `hmac.compare_digest`.

**22. What do HttpOnly, Secure and SameSite do?**  
`HttpOnly` blocks JavaScript from reading the session cookie; `Secure` sends it only over HTTPS; `SameSite=Lax` limits cross-site sending. Together they reduce cookie theft and CSRF.

**23. How do you prevent SQL injection?**  
Every value goes through parameterized queries — `?` placeholders translated to `%s` for psycopg. User input is never concatenated into SQL strings.

**24. What happens on logout?**  
The session row is deleted, the in-memory cache entry is removed, the cookie is cleared and a fresh CSRF token is issued.

**25. Can a renter see another renter's issues?**  
No. Routes filter by the session user's id and role. True organization-level row isolation is a documented future limitation.

---

## Features

**26. How does accepting an application work?**  
The owner accepts, the server assigns an available unit, appends an event to the application timeline, and creates notifications for the renter and broker.

**27. How is the broker priority queue ranked?**  
Urgency, then number of similar open reports and distinct residents, then how long the issue has been open. These are decision support — the system never auto-approves, delays or makes the final decision.

**28. Why require a reason for Skipped?**  
So a skipped issue never quietly disappears; owners and renters can see why a human made that call.

**29. What are commissions here?**  
Monthly ledger obligations — 10% of rent for the renter and 10% for the owner. No money is collected or transferred, and amounts are not prorated.

**30. What does an organization add?**  
Linked properties, team members and roles, invitations, per-organization commission terms, owner leads, portfolio health and CSV exports — the B2B layer.

**31. How does a viewing request become a lead?**  
If the property belongs to an organization, the enquiry is written into that org's CRM as a Website lead and brokers are notified — not lost in an inbox.

**32. What does Analytics show?**  
Role-scoped KPIs and small charts for applications, issues, property mix and commissions by month, plus a detailed toggle with raw tables and definitions.

**33. What does the assistant do?**  
It is a rule-based navigation helper — "show urgent issues" opens that screen. No external AI model is used in this demo; the helper runs locally and deterministically.

**34. Are payments or legal clauses included?**  
No. The demo deliberately avoids collecting money and never invents legal wording; the policy page explains this in plain language.

---

## Deployment, performance and testing

**35. How is the database seeded on the hosted site?**  
A token-protected `/api/admin/seed-demo` endpoint guarded by `SEED_TOKEN`; local seeding uses a Flask CLI command that refuses hosted databases unless forced.

**36. What are health and ready endpoints?**  
`/api/health` says the app is up; `/api/health/ready` runs a database query so deployment checks confirm connectivity.

**37. What is the performance benefit of the Vultr setup?**
The API and Postgres run on the same Vultr instance, avoiding the cross-provider and cross-region database round trips in the earlier Vercel/Neon setup. We should benchmark the live deployment before claiming a measured speed improvement.

**38. Other optimizations?**  
`psycopg_pool` connection pooling, batched schema DDL, a session-to-user cache, skipping idempotent commission regeneration, parallel frontend requests and a 60-second per-persona snapshot cache.

**39. What is connection pooling?**  
Reusing a small set of open database connections instead of opening a new connection for every request. It limits connection overhead and works well with Postgres poolers.

**40. Why `prepare_threshold=None`?**  
It keeps the adapter compatible with transaction-mode poolers such as Neon/PgBouncer, which may reuse a connection across transactions. The Vultr Compose database is a direct private Postgres connection, so that compatibility setting is not required for its current topology.

**41. How do you test the app?**  
The repository has pytest coverage for API routes, authentication, security headers, SQL translation, commission generation and database behavior, plus a Vite production build. After deployment, verify health endpoints and sign in with renter, owner and broker accounts.

**42. How do you verify a production deploy?**  
Check `/`, `/p/:id`, `/api/health`, `/api/health/ready`, anonymous `/api/auth/me`, then sign in as each persona and load its dashboard. Check container logs if the API health check fails.

**43. How do you manage code?**  
Git tracks the project. On the Vultr host, pull the approved update and rebuild/restart the Compose services. Keep a database backup before deployment updates.

---

## Known issues and limitations

**44. Are technicians automatically assigned?**  
No. Today a broker can see available technicians and vendors and coordinate manually. Automated assignment based on trade, location and availability is future work — I did not want fake automation that removes the human decision.

**45. Does portfolio insights work?**  
Not yet. The portfolio and organization screens show health metrics and linked properties, but the insights view is incomplete. I would build it from the same analytics data with computed trends and plain-language observations.

**46. Is there any UI bug you know about?**  
Yes — a minor spelling error when opening a property detail. It is a cosmetic text issue, not a data or security problem, and I have documented it rather than hidden it.

**47. Why include known bugs in your submission?**  
Because hiding them is worse than acknowledging them. It shows I tested the app, can separate cosmetic from functional issues, and has a clear next step.

**48. What else is out of scope?**  
Payments, true organization-level row isolation, email/SMS notifications, database encryption-at-rest claims and external AI on real tenant data.

**49. What would you build next?**  
Organization isolation, payments, technician assignment, portfolio insights, email/SMS alerts and richer analytics.

---

## Supabase and alternatives

**50. Why self-host Postgres instead of Supabase or Neon?**
Managed services would reduce database maintenance, but the current deployment goal is to keep the OJT app and database on one Vultr instance. The tradeoff is clear: we control the stack, but we are responsible for updates, backups and recovery. Authentication remains in Flask so the session, CSRF and role checks stay visible in our code.

**51. Could you switch to Supabase?**  
Yes. The app uses PostgreSQL and psycopg, so the database adapter is compatible. We would configure a secure Supabase `DATABASE_URL`, migrate and verify the records, and keep Flask authentication rather than replacing it with Supabase Auth.

**52. Why build your own auth instead of Supabase Auth?**  
Control and learning. Opaque server sessions, SHA-256 token hashing, Argon2id, CSRF and per-route role checks are all visible in our code; an auth SDK would hide much of that.

**53. Why PostgreSQL over Firebase or MongoDB?**
We wanted relational tables, foreign keys and SQL transactions for applications, units, issues and commissions. Postgres fits that model naturally; a document store would have pushed more consistency logic into the app.

---

## Reflection

**54. Biggest challenge?**  
Making the SQLite-first development code work with hosted Postgres — placeholder translation, row indexing, DDL compatibility and connection reuse.

**55. What did you learn?**  
Full-stack integration, real authentication and CSRF, deploying the Flask app in containers, and measuring performance instead of guessing.

**56. What would you do differently?**  
I would start with the production database from day one, so SQL differences surface early, and I would keep a written known-issues log during development.

**57. Why should this be graded well?**  
It is a working, deployed application with real users, real security controls, tests and a measured performance fix — not just a prototype UI.

**58. Which part are you most proud of?**  
The three roles share one workflow without leaking data, and the whole thing runs on a free-tier-style stack that I deployed and verified myself.

---

## Final tips

- Do not read the cheat sheet during the viva — skim it right before you go in.
- For any "why" question: answer with the constraint, then the choice, then the result.
- If the panel asks about the AI model, keep it short: *"Not part of this demo — the assistant is a local rule-based helper."*
- If asked about the spelling error or portfolio insights, answer plainly and give the fix step. Owning a limitation is a strength.

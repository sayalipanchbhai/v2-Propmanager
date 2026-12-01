# PropManager — Git, deployment and logbook autofill data

**Candidate:** Aranya Datta · Polaris School of Technology  
**Designations:** Product Development · Frontend Developer Associate · Data Analyst Associate · Open Source Software Engineer Associate  
**Teammate:** Sayali Panchbhai — revamped the complete frontend after 23 November 2026  
**Period:** 5 October 2026 – 1 December 2026  

---

## Links

| Item | Link |
| --- | --- |
| Final V2 repository | https://github.com/sayalipanchbhai/v2-Propmanager |
| V2 branches | https://github.com/sayalipanchbhai/v2-Propmanager/branches |
| V2 commits | https://github.com/sayalipanchbhai/v2-Propmanager/commits |
| V2 pull requests | https://github.com/sayalipanchbhai/v2-Propmanager/pulls |
| Compare `main...public-site` | https://github.com/sayalipanchbhai/v2-Propmanager/compare/main...public-site |
| First iteration repository | https://github.com/HaxproLegend/Propmanager |
| First iteration commits | https://github.com/HaxproLegend/Propmanager/commits/main |

**Pull requests:** None. Work was pushed directly to branches. Both `main` and `master` were used on the V2 repo; `public-site` is the clean public deployment branch.

**Branch state:**
- `main` and `master` → commit `2f39914` — demo/viva build with one-click demo personas.
- `public-site` → commit `acb9c01` — clean public site with sample data.

---

## Vercel projects and deployments

| Project | Team | Project ID | Production URL |
| --- | --- | --- | --- |
| `v2-propmanager-dwp7` (demo/viva) | `datta4` | `prj_R8J9BkCel6q6UDHpoCG6pdY1ja8Q` | https://v2-propmanager-dwp7.vercel.app |
| `propmanager-live` (public) | `datta4` | `prj_4RZT3j0d7HR8hnmFUU5TDUxKYJG3` | https://propmanager-live.vercel.app |

**Build settings (both):** root directory unset, framework unset/Other, install `npm ci`, build `npm run build`, output `dist`, function region `sin1` (Singapore), Python function at `/api/index`.

**Database:** Neon project `propmanager-public`, region AWS Asia Pacific 1 (Singapore), database `neondb`. Connection string stored as hidden Vercel secret `DATABASE_URL`. No credentials are recorded here.

**Latest public deployment URLs observed:**
- https://propmanager-live-3mkl4mh4r-datta4.vercel.app
- https://propmanager-live-a8zu24cp5-datta4.vercel.app
- https://propmanager-live-pwzdrmhxc-datta4.vercel.app
- https://propmanager-live-g4c40ydi5-datta4.vercel.app
- https://propmanager-live-24w4ook6f-datta4.vercel.app

---

## First iteration repository — `HaxproLegend/Propmanager`

Created 7 November 2026. Default branch `main`. No pull requests.

| Date | Commit | Message |
| --- | --- | --- |
| 2026-11-08 | `0bc73cf` | Initial commit |
| 2026-11-10 | `4b0ade0` | Basic layout for now |
| 2026-11-11 | `bef22fb` | Day 1 Progress |
| 2026-11-19 | `b992a8d` | feat: add broker-led rental workflows and Flask auth |
| 2026-11-20 | `e89f988` | more tweaks and testing |
| 2026-11-22 | `94b0fad` | Agent host session checkpoint |
| 2026-11-22 | `b31cc70` | Agent host session baseline checkpoint |
| 2026-11-22 | `ff5ea6e` | Agent host session turn 1 start |
| 2026-11-22 | `c037ddb` | Agent host session turn 1 |
| 2026-11-22 | `a654740` | fix: update API proxy URL to use production endpoint |
| 2026-11-22 | `3f99f2a` | Create vercel.json |
| 2026-11-23 | `33f79b3` | organising the code and file tree |
| 2026-11-23 | `77c9fa2` | frontend tweaks |
| 2026-11-26 | `e7728e6` | Phase 1 and 2 |
| 2026-11-26 | `4e31b16` | Phase 3 |
| 2026-11-26 | `a54290f` | Phase 3 |

**Note:** this first iteration repo has local uncommitted modifications in `README.md` and `backend/app.py`. Do not claim they were pushed.

---

## V2 repository — `sayalipanchbhai/v2-Propmanager`

Created 27 November 2026. Default branch `main`. No pull requests.

### 27–28 November — integration and demo personas
- `5909f17` (2026-11-27) Initial commit — sayalipanchbhai
- `ad8dc11` (2026-11-27) Initial PropManager frontend — Sayali Panchbhai
- `6f4531c` (2026-11-27) Merge remote-tracking branch `origin/main` — Sayali Panchbhai
- `fbda415` (2026-11-27) Integrate v2 redesign with full PropManager backend and Phase 5 features
- `b077ef8` (2026-11-27) Merge Sayali v2 UI history into integrated build
- `df81713` (2026-11-28) Fix login routing and add Vercel/Render/Railway/Neon deployment configs
- `4767311` (2026-11-28) Add partner pitch handoff prompt and tech stack documentation
- `a9e81f3` (2026-11-28) Add optional AI assistant, triage suggestions and MyGate positioning
- `329b340` (2026-11-28) Add named demo personas with role-specific credentials and one-click logins

### 29 November — Vercel deployment, Postgres compatibility and performance
- `5e0bef5` Deploy Flask API as Vercel function and fix Postgres schema init
- `6d24837` Order Postgres DDL so foreign keys resolve during serverless init
- `ec696ff` Add token-protected hosted seed endpoint for Vercel Postgres
- `9b70d75` Expose sqlite-style `lastrowid` on Postgres cursor for hosted seeding
- `db5daa0` Return cursor wrapper from execute so `lastrowid` works on Postgres
- `9bf00e7` Report placeholder mismatches with SQL for hosted debugging
- `56b32e2` Ignore literals when counting SQL placeholders
- `db5c232` Protect string literals during Postgres SQL translation
- `4e0fec3` Escape percent signs for psycopg while protecting question marks in literals
- `26bd7a6` Make Postgres rows support integer indexing like sqlite3
- `cd51d95` Use a proper row factory callable for Postgres dict rows
- `4b41fb4` Handle DDL statements in Postgres row factory
- `63f10c2` Rename `similar` table alias to avoid Postgres reserved word
- `f521388` Make Postgres cursor iterable like sqlite3 cursor
- `ac798c2` Update docs for Vercel-only hosting and final test count
- `d5d5236` Batch Postgres DDL into one round trip to cut cold-start latency
- `499f943` Fix test for batched Postgres DDL execution
- `7015ee8` Reuse Postgres connection across warm serverless invocations
- `c3dcb92` Skip idempotent commission regeneration on every read
- `9dfbcab` Batch frontend data loads into two requests to cut page load time
- `b08b753` Debug batch inner request failures
- `4533862` Normalize relative paths in batch endpoint
- `059c75b` Parallelize frontend data loads instead of serial API calls
- `04b58a3` Add temporary timing diagnostic endpoint
- `05e2fce` Cache loaded snapshot in session storage for fast repeat loads
- `fe99b5c` Document performance optimizations and Neon region guidance
- `7b6044a` Enable psycopg connection pooling and fast-path demo logins
- `7bf889b` Add Figma logo prompt and cache demo accounts per persona
- `4859be3` Link Figma logo prompt from README
- `74a71a9` Cache session-to-user lookups to remove an auth query per request
- `0fad6b0` Temporary region diagnostic
- `6d78b73` Co-locate Vercel function in Singapore with Neon database
- `cf232d0` Document region co-location requirement
- `e20aa01` Add free AI provider shortcuts and setup guide

### 30 November — viva material and clean public branch
- `c928beb` Add two-minute teleprompter demo video script
- `716ba29` Add full viva Q&A sheet with CORS, Supabase and known issues
- `2f39914` Add branded 11-slide viva presentation with live UI screenshots — `main`/`master`
- `1a8426b` Add clean public site branch without demo accounts or seeded data
- `bf5a260` Make public workspace actions work end to end
- `cfaae21` Seed sample data, speed up UI writes, fix button alignment
- `32811e8` Correct sample sign-in credentials in README
- `72e5db3` Add five-slide starter deck and verify all workspace workflows
- `63abefe` Add current-app wireframe covering all major screens
- `be58d77` Fix workspace property dropdown and detail lookup
- `ee02126` Give add-property form defaults and clear validation feedback
- `a7c88fb` Fix add-form validation requiring address on technician form

### 1 December — final hardening
- `9cbe8f1` Queue writes and show busy spinners on submit buttons
- `1efc508` Keep busy spinner visible briefly while queued writes complete
- `7226a0c` Force writes into the current user's active workspace
- `acb9c01` Add logbook handoff prompt and OpenCode-period entries

---

## ChatGPT autofill prompt

Paste this into ChatGPT:

```text
Act as a college OJT logbook writer. Candidate: Aranya Datta, Polaris School of Technology. Designations: Product Development, Frontend Developer Associate, Data Analyst Associate, Open Source Software Engineer Associate. Project: PropManager — a rental and property-care platform with Renter, Owner and Broker role views. Teammate Sayali Panchbhai revamped the complete frontend after 23 November 2026.

Generate formal first-person logbook entries from 5 October 2026 to 1 December 2026. Use the facts below. For dates before 24 November, describe work done with ChatGPT: requirements, PRD, wireframes, frontend/backend planning, demo personas, seed data, security, documentation and testing. For 24 November onwards, describe work done in OpenCode using the exact commits and deployments listed below.

Repositories:
- First iteration: https://github.com/HaxproLegend/Propmanager created 7 Nov 2026, default branch main, no PRs. Commits: 0bc73cf Initial commit (8 Nov), 4b0ade0 Basic layout (10 Nov), bef22fb Day 1 Progress (11 Nov), b992a8d broker-led rental workflows and Flask auth (19 Nov), e89f988 tweaks and testing (20 Nov), 94b0fad/b31cc70/ff5ea6e/c037ddb agent-host checkpoints and proxy fix (22 Nov), 3f99f2a vercel.json (22 Nov), 33f79b3 organising file tree (23 Nov), 77c9fa2 frontend tweaks (23 Nov), e7728e6 Phase 1 and 2 (26 Nov), 4e31b16 Phase 3 (26 Nov), a54290f Phase 3 (26 Nov). Note: README.md and backend/app.py have local uncommitted changes — do not say they were pushed.
- Final V2: https://github.com/sayalipanchbhai/v2-Propmanager created 27 Nov 2026, default branch main, no PRs. main/master point to 2f39914; public-site at acb9c01. Branches pushed directly; no pull requests. Compare: https://github.com/sayalipanchbhai/v2-Propmanager/compare/main...public-site

Vercel:
- Demo/viva project v2-propmanager-dwp7, team datta4, URL https://v2-propmanager-dwp7.vercel.app
- Public project propmanager-live, team datta4, URL https://propmanager-live.vercel.app
- Build: npm ci, npm run build, output dist, Flask function at /api/index, region sin1.
- Neon project propmanager-public in Singapore, database neondb, DATABASE_URL stored as hidden Vercel secret. Never invent or print credentials.

OpenCode-period commits:
27 Nov: 5909f17, ad8dc11 (Sayali — initial frontend), 6f4531c (Sayali — merge), fbda415, b077ef8.
28 Nov: df81713, 4767311, a9e81f3, 329b340.
29 Nov: the 36 deployment/Postgres/performance commits from 5e0bef5 through e20aa01 listed above, including DDL batching, Postgres row factory, lastrowid, placeholder fixes, hosted seed endpoint, session cache, connection pooling, Singapore region co-location and Figma logo prompt.
30 Nov: c928beb teleprompter, 716ba29 viva Q&A, 2f39914 viva deck, 1a8426b clean public branch, bf5a260 public actions, cfaae21 sample data, 32811e8 credentials correction, 72e5db3 starter deck, 63abefe wireframe, be58d77 dropdown fix, ee02126 property defaults, a7c88fb validation fix.
1 Dec: 9cbe8f1 action queue, 1efc508 spinner, 7226a0c active workspace fix, acb9c01 logbook handoff.

Write entries with: date, task performed, tools used, learning/outcome. Keep them concise and formal. Mention tests (45 pytest passing, Vite build succeeding) and live verification. Do not mention secrets. Do not claim pull requests were created. Do not claim the uncommitted first-iteration files were pushed.
```

# Demo accounts

Run `COOKIE_SECURE=false python -m flask --app backend.app seed-demo --reset` first. The sign-in page has one-click buttons for each account below.

| Persona | Email | Password | What to show |
| --- | --- | --- | --- |
| Broker / Manager — Asha Mehta | `asha.broker@propmanager.demo` | `BrokerDemo@2026` | Priority queue, applications, vendor assignment, SLA flags, commission ledger, organizations, analytics. |
| Owner — Rohan Kapoor | `rohan.owner@propmanager.demo` | `OwnerDemo@2026` | Portfolio overview, multiple property types with units, applications to accept/decline, owner-side ledger, issues. |
| Renter A — Meera Iyer | `meera.renter@propmanager.demo` | `RenterDemo@2026` | Renter dashboard, accepted rental, issue history, commission entries, pending second application. |
| Renter B — Arjun Nair | `arjun.renter@propmanager.demo` | `RenterDemo@2026` | Urgent Personal Safety issue and a declined application. |
| Renter C — Tara Deshmukh | `tara.renter@propmanager.demo` | `RenterDemo@2026` | Two active rentals, matching plumbing reports with Arjun, skipped issue with a reason. |

## Suggested showcase order

1. Click **Owner dashboard** — show portfolio overview, property types and pending application.
2. Click **Renter dashboard** — show accepted rental, issue history and ledger.
3. Click **Broker operations** — triage the urgent issue, assign a vendor, mark In Progress.
4. Back to **Owner dashboard** — show the updated issue and owner ledger entry.

Broker accounts are provisioned by the operator; public sign-up only offers Renter and Owner.

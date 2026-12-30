# Finora

Finora is a local-first personal ledger for recording income and expenses,
exploring monthly cash flow, and comparing actual spending with user-defined
category budgets. It is an original portfolio project, not a banking connection
or investment advice tool.

**Stack:** FastAPI, SQLite, React and Vite. Monetary values are stored as integer
paise (INR).

This release remains local-development-only; do not enter sensitive financial data or publish the API before deployment hardening and privacy review.

## Run locally

From the Finora directory in PowerShell, use an isolated Python environment:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
cd backend
..\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8002 --reload
```

In another terminal, run:

```powershell
cd frontend
npm ci
npm run dev
```

Frontend: http://127.0.0.1:5174. Swagger: http://127.0.0.1:8002/docs.
Use only synthetic entries while evaluating this local-only release.

## Features
- INR ledger with integer paise, date filtering, and transaction CRUD.
- Monthly cash-flow totals, daily charts and spending categories.
- User-configured monthly category budgets.
- CSV export; leading spreadsheet formula characters in text are escaped.
- A data-driven CSS 3D cash-flow visualization and responsive layout.

## Tests

```powershell
cd backend
..\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
..\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
cd ../frontend
npm run build
npm run lint
```

Finora uses SQLite with isolated account workspaces. Do not publish the API until HTTPS, production migrations, request limits, persistent storage and backups are implemented. Data files, secrets, dependencies and generated assets are ignored.
This is not bank-connected software, and budgets are user-set targets rather than
recommendations.

## Local accounts and workspace isolation

Register with a username, display name and password. Finora no longer exposes
the original single-user financial routes without a valid session. Passwords
use salted, versioned scrypt hashes. Opaque random session tokens are stored
only as digests on the server, expire after one hour, and are revoked by the
sign-out endpoint. Tokens remain in browser memory; refreshing requires another
login. A local SQLite admission window limits repeated login attempts by source
and username. These are development controls, not a complete production security
assessment.

All transaction CRUD, reports, budgets and CSV exports are scoped to the
authenticated account. The new tables do not automatically claim existing
Day 6 ledger rows. To move your own legacy records, first register the target
account, stop the API, back up the database, and run from the backend directory:

```powershell
..\..\PulseStack\.venv\Scripts\python.exe -m app.claim_legacy --username YOUR_USERNAME --confirm
```

Only run this command if all original records belong to that account. It transfers
records once in a transaction; conflicting budget targets cause a rollback.

The overview compares actual recorded current-month and previous-month totals.
The ledger supports literal note/category search, direction and category filters.
The dashboard's CSV export uses the authenticated API. No financial forecasts
or advice are generated.

Before public deployment, add HTTPS, production-grade rate limits, account
onboarding and recovery, database migrations/backups, privacy review and security
testing. Use synthetic data only while developing.

## Goals, historical trends and transaction templates

Savings goals store user-defined target amounts and optional dates. Manual
contributions and withdrawals maintain a separate tracking history. They
do not transfer money or alter financial-ledger totals. Withdrawals cannot
exceed the tracked amount, and deleting a goal also removes its tracking
history. The goal does not prove funds exist in a bank account.

Historical trends group recorded income and expenses across 3, 6 or 12
calendar months. Months with no records are clearly labeled and are not
treated as forecasts.

Transaction templates store frequently used ledger values without posting
transactions automatically. Choose a date and explicitly apply a template.
An application is atomic and idempotent for the same template and date.
Deleting a template preserves previously recorded transactions. Deleting
an applied ledger transaction permits a deliberate new application for that
date. All goals, contributions, trends and templates enforce account ownership.

All values remain integer paise. The app remains local-development-only:
no bank connection, automatic transfers, investments or personalized advice.

## Account settings and data portability

The Account & privacy panel updates your display name, changes your password and
revokes sessions on other devices. A password change revokes every existing session,
including this one; sign in again with the new password. The source/login attempt
limits protect password work but are not a substitute for infrastructure-level rate
limiting or abuse monitoring. Finora sends `Cache-Control: no-store` on API responses.

Download account JSON to export your transactions, budgets, savings goals, goal
entries, templates and template application references. The versioned export is
account-scoped and excludes credentials and session tokens. Amounts remain integer
minor units. It is a readable portability export, not an import feature or a full
database backup. Keep the downloaded JSON private.

### Local SQLite backup

Stop writing to the source database if you are performing a restore. To create a
consistent snapshot while the application is running, from the backend directory:

```powershell
..\..\PulseStack\.venv\Scripts\python.exe -m app.backup finora.sqlite3 "$HOME\finora-backup.sqlite3"
```

If using a Finora-specific virtual environment instead, use
`..\.venv\Scripts\python.exe`. Substitute your actual configured
`FINORA_DB_PATH`. Choose a new destination outside the repository; the tool never
overwrites an existing file and checks the snapshot's integrity. A database backup
contains sensitive personal records and authentication data; protect it with access
controls and encrypted storage. Test recovery using a **copy** in an isolated
environment with no real sessions, and never publish backups as project artifacts.

### Container rehearsal

With Docker Desktop running, from the project root:

```powershell
docker compose config --quiet
docker compose up --build -d
docker compose ps
Invoke-RestMethod http://127.0.0.1:8082/health
```

Visit http://127.0.0.1:8082. The container uses an independent database in a named
volume; `docker compose down` preserves it. Avoid `docker compose down -v` unless
deletion is intended. For separate browser and backend development origins set
`FINORA_FRONTEND_ORIGINS` to a comma-separated list of explicit HTTP(S) origins.
The supplied same-origin container needs no additional CORS origins. Do not expose
the backend outside the isolated compose network; the supplied reverse proxy is
responsible for overwriting forwarded client headers.

Review GitHub Actions for verified backend and frontend checks. Production still
requires HTTPS, a persistent storage/backup policy, a secure ingress proxy,
edge rate limiting, abuse monitoring and a recovery rehearsal. Use sample accounts
only for public demonstrations; don't enter genuine financial information into
an unreviewed public deployment.

## CSV import and demonstration workspace

Use Import transactions to download the template, fill in its exact columns
`date,direction,category,amount_inr,note`, choose a UTF-8 CSV and inspect every
validated row. Amounts are positive INR decimals with at most two fractional
digits; direction is income or expense. Existing ledger categories are required.
Imports are limited to 200 rows and 128 KiB. No records are written until you
confirm. Validation is repeated on the server, and all rows are written in one
transaction. An identical normalized batch is recorded once per account; edited
files and overlapping batches still require manual duplicate review.
Previously spreadsheet-escaped notes remain literal; the importer does not
silently strip leading apostrophes.

For a presentation, create a dedicated sample account, select an empty month,
and use Explore with sample data. All sample descriptions are clearly fictional.
An existing month is never overwritten or merged.

## Deployment acceptance checks

After Docker Compose starts on your laptop, run these from the repository root:

```powershell
docker compose up --build -d
docker compose ps
python -B scripts/smoke_check.py http://127.0.0.1:8082
```

Finora exposes separate liveness (`/health`) and database-readiness (`/ready`)
checks. The container readiness probe verifies that key account tables are
readable; it does not establish backup recoverability or write capacity.
The smoke check verifies the frontend shell and that anonymous account requests
are rejected without caching private API responses. It does not write any data.

When choosing an external host, use HTTPS and a persistent volume. Keep the API
container private. The local gateway has an IP-based auth attempt limit and
avoids logging API request URLs. On a hosted reverse proxy, configure trusted
client IP handling and TLS deliberately, test limits, monitor abuse with
sanitized metrics, and keep personalized data out of public demo accounts.
The provided compose configuration is loopback-only and no hosting costs,
domain purchases, or public deployment are attempted by the installer.

## Free hosted portfolio demo

The root Dockerfile.render packages the React build, the private loopback
FastAPI server and the same-origin Nginx gateway in one web service. The process
supervisor waits for API readiness before opening the gateway and shuts down
both child processes if one exits. The normal local Docker Compose setup is
unchanged. The browser displays a public-demo notice only in the hosted build.

**This is an ephemeral demonstration, not durable hosting.**
Render's free web services can sleep while idle; local SQLite data, accounts
and links may disappear on restarts/deploys. Use fictional data and unique demo
passwords, never genuine financial records, sensitive endpoint labels, secrets,
or passwords reused elsewhere. Create a new demo account and use Explore with sample data to populate an empty month. Export fictional records if you want to retain them locally.

1. Review and push the repository to GitHub.
2. Sign in to https://dashboard.render.com/ and choose New > Blueprint.
3. Connect this GitHub repository and its main branch. The root render.yaml
   explicitly selects a Docker web service on the Free plan with no disk or
   paid resources. Review the cost before creating it; stop if it is not free.
4. Deploy the Blueprint. Wait for the service to become Live and open its
   assigned HTTPS URL. No real financial information should be entered into the public service.
5. Warm the service by visiting its website after a cold start. From your
   repository root, run the smoke check against the actual assigned origin:
   `python -B scripts/smoke_check.py https://YOUR-SERVICE.onrender.com`.
6. Run the manual "Validate hosted demo container" workflow in GitHub Actions
   if you want a separate build-and-smoke rehearsal. It uses a disposable
   container and does not create any external service.

Auto-deploy is off to avoid resetting demo data on every push. When ready to
update, explicitly deploy the latest commit in Render. The provided gateway
uses shared-source admission limits; behind a platform proxy, several visitors
may share that quota. This is a conservative demo setting, not a production
multi-tenant rate-limiting design. Do not add a payment method or enable paid
resources if the goal is strictly free hosting; observe the workspace's shared
free instance-hour, bandwidth and build limits.

Official platform documentation:
- https://render.com/docs/free
- https://render.com/docs/docker
- https://render.com/docs/blueprint-spec

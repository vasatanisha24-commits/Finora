# Finora

**A full-stack personal finance workspace for recording, exploring and organizing fictional or local ledger data.**

Finora combines a responsive React dashboard, precise INR accounting, monthly insights and an account-isolated FastAPI/SQLite backend. The project is an original portfolio application, not bank-connected financial software.

## Features

- Authenticated workspaces with password changes, session revocation and account-isolated records.
- Income and expense transactions, category/date/search filters and stable paginated history.
- Monthly cash flow, spending categories, historical trends and a data-driven CSS 3D visualization.
- Category budgets, savings goals, contribution history and reusable transaction templates.
- CSV import with validation, preview and duplicate-batch prevention; CSV, JSON and printable monthly summaries.
- Explicit fictional sample months, a backup utility and a separate API liveness/readiness check.

## Architecture

```mermaid
flowchart LR
  Browser["React + Vite dashboard"] -->|HTTPS / same-origin API| Gateway["Nginx gateway"]
  Gateway -->|private loopback| API["FastAPI"]
  API --> Auth["Account + session services"]
  API --> Ledger["Ledger, reporting + goals"]
  Auth --> DB[("SQLite")]
  Ledger --> DB
```

The local Docker Compose stack uses two containers and a named data volume. The optional hosted demonstration uses one supervised Docker image with a private API and a public gateway. Amounts are represented in integer paise rather than floating-point arithmetic.

## Run locally

Requires Python 3.14, Node.js 22+ compatible with the project's Vite version, and npm. From the Finora repository in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements-dev.txt
cd backend
..\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8002 --reload
```

In a second terminal, from the repository:

```powershell
cd frontend
npm ci
npm run dev
```

Open http://127.0.0.1:5174. Create a local account; use the sample-month control to populate an empty fictional demo month. Local API documentation: http://127.0.0.1:8002/docs.

Alternatively, with Docker Desktop running, from the repository root:

```powershell
docker compose up --build -d
python -B scripts/smoke_check.py http://127.0.0.1:8082
```

## Free public demo

The included `render.yaml` and `Dockerfile.render` define a free Render web service. The repository is prepared for deployment; a live URL is not claimed until the deployment is verified. Free hosting can sleep and lose local SQLite data on restart, so only use fictional records and unique demonstration passwords. Do not enter real financial data.

Once the service is live, verify its actual HTTPS URL:

```powershell
$url = Read-Host "Finora live origin"
python -B scripts/smoke_check.py $url --wait 120
```

See the [deployment and portfolio checklist](docs/demo-checklist.md) and [development history](docs/development-history.md).

## Verification and limitations

```powershell
cd backend
..\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
cd ../frontend
npm run lint
npm run build
node --test src/money.test.js
```

The repository includes automated backend and frontend verification, a manual hosted-container build and read-only acceptance checks. A public demo is not production financial infrastructure: durable hosting, recovery rehearsal, abuse monitoring and independent security review are needed before real-world use.

<div align="center">

# Finora

### A clearer view of your money.

A full-stack personal finance workspace that turns recorded income, expenses, budgets and savings goals into an actionable, interactive dashboard.

[![Open Finora](https://img.shields.io/badge/LIVE_DEMO-Open_Finora-0E9F83?style=for-the-badge&logo=render&logoColor=white)](https://tanisha-finora-demo.onrender.com/)
[![Source](https://img.shields.io/badge/SOURCE-GitHub-24292F?style=for-the-badge&logo=github&logoColor=white)](https://github.com/vasatanisha24-commits/Finora)

![React](https://img.shields.io/badge/React-20232A?style=flat-square&logo=react&logoColor=61DAFB)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat-square&logo=docker&logoColor=white)
![Vite](https://img.shields.io/badge/Vite-646CFF?style=flat-square&logo=vite&logoColor=white)

[Experience the demo](#experience-finora) · [Features](#what-finora-does) · [Architecture](#system-architecture) · [Local setup](#run-locally) · [Testing](#quality-and-testing)

</div>

---

## Overview

Finora is designed around a simple question: **where is my money going, and how does my recorded spending compare to my plans?**

Rather than a static expense tracker, Finora combines a transaction ledger, account-scoped reporting, category budgets, savings tracking, reusable templates and data portability in one responsive interface. Dashboard metrics and the interactive CSS 3D cash-flow scene are derived from recorded transactions—not hard-coded sample statistics.

This is an original engineering portfolio project. It does not connect to banks, initiate transfers, forecast returns or provide financial advice.

## Experience Finora

**Live application:** [tanisha-finora-demo.onrender.com](https://tanisha-finora-demo.onrender.com/)

| Step | What to explore |
| :--- | :--- |
| **1. Create a workspace** | Make a fictitious account with a unique demo-only password. |
| **2. Load sample data** | Select an empty month and choose **Explore with sample data** to generate fictional ledger records. |
| **3. Explore insights** | Review cash flow, spending distribution, month-over-month comparison and historical trends. |
| **4. Organize a plan** | Set a category budget, create a savings goal, and record a sample contribution. |
| **5. Try data portability** | Preview a CSV import, download a monthly report, or review the account JSON export. |

> [!IMPORTANT]
> The free Render deployment is a public demonstration, not a production finance service. The first request after inactivity may take longer. Demo accounts and SQLite records may reset after a restart or redeploy. **Use fictional data and a unique demo password only.**

## What Finora does

| Module | Capabilities |
| :--- | :--- |
| **Financial dashboard** | Monthly income, expenses, net cash flow, category breakdowns, historical trends and a data-driven CSS 3D visualization. |
| **Transaction ledger** | Create, edit, delete and search records; filter by date, category and direction; browse paginated history. |
| **Budgets** | Define monthly category limits and compare actual recorded expenditure against them. |
| **Savings goals** | Track targets, contributions, withdrawals and progress without modifying transaction totals or transferring money. |
| **Transaction templates** | Reuse frequent entries and explicitly apply them to selected dates, with duplicate application protection. |
| **Import and reporting** | Validate and preview CSV batches before committing; export monthly CSV, printable reports and account JSON. |
| **Account & privacy** | Separate account workspaces, password changes, session revocation, account export and development login throttling. |
| **Operations** | SQLite backup utility, health and readiness probes, Docker Compose, CI checks and a hosted demo container. |

## System architecture

```mermaid
flowchart LR
    U["User / Browser"] --> F["React · Vite<br/>Dashboard and ledger"]
    F -->|"HTTPS / same-origin API"| G["Nginx<br/>Reverse proxy"]
    G --> A["FastAPI<br/>Validation + routing"]
    A --> S["Account + session<br/>authorization"]
    S --> L["Ledger + reports"]
    S --> B["Budgets + goals<br/>+ templates"]
    S --> I["CSV import<br/>+ exports"]
    L --> D[("SQLite<br/>Account-scoped data")]
    B --> D
    I --> D
    S --> D
```

The hosted container serves the compiled React frontend through Nginx and starts FastAPI on private loopback. Local Docker Compose separates the frontend and backend into two containers and uses a named SQLite data volume.

### From CSV to a validated ledger

```mermaid
flowchart LR
    A["Upload UTF-8 CSV"] --> B["Validate columns<br/>and all rows"]
    B --> C{"Valid?"}
    C -->|No| D["Return errors<br/>No writes"]
    C -->|Yes| E["Preview rows"]
    E --> F["Explicit confirmation"]
    F --> G["Server revalidates<br/>and fingerprints batch"]
    G --> H{"Already imported?"}
    H -->|Yes| I["Prevent repeat batch"]
    H -->|No| J["Atomic database write"]
    J --> K["Updated dashboard"]
```

### Engineering decisions

| Decision | Why it matters |
| :--- | :--- |
| **Integer paise** | INR amounts are persisted as integer minor units, avoiding binary floating-point rounding in financial totals. |
| **Account-scoped queries** | Financial records and reports are restricted to their authenticated owner. |
| **Transactional import** | CSV batches are validated again on the server; a failed import cannot leave half-written records. |
| **Opaque session tokens** | Server-side token digests, expiration and revocation support session control without storing raw tokens in the database. |
| **Separate readiness and liveness** | The application provides process-health and database-readability checks with distinct purposes. |
| **Same-origin gateway** | The public frontend and API share an origin; the hosted backend itself remains private. |

## Technology stack

| Layer | Technology |
| :--- | :--- |
| Frontend | React, Vite, JavaScript, responsive CSS |
| Visualization | Interactive dashboard charts and CSS 3D transforms |
| Backend | Python, FastAPI, Pydantic |
| Database | SQLite with SQL-based relational data access |
| Authentication | Salted scrypt password hashes, opaque expiring sessions |
| Infrastructure | Docker, Docker Compose, Nginx, Render |
| Verification | Python unittest, Node.js test runner, lint/build checks, GitHub Actions |

## Run locally

### Option A — Docker Compose

Requires Docker Desktop, Git and Python for the smoke-check script.

```powershell
git clone https://github.com/vasatanisha24-commits/Finora.git
cd Finora
docker compose up --build -d
python -B scripts/smoke_check.py http://127.0.0.1:8082
```

Visit **http://127.0.0.1:8082**. The local named volume preserves data across normal container shutdowns. Use `docker compose down` to stop the stack without deleting the volume.

### Option B — Native development (Windows)

Requires Python 3.14, Node.js compatible with this repository's Vite version and npm.

**Terminal 1 — backend**

```powershell
cd Finora
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements-dev.txt
cd backend
..\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8002 --reload
```

**Terminal 2 — frontend**, from the repository root:

```powershell
cd frontend
npm ci
npm run dev
```

| Resource | Local address |
| :--- | :--- |
| Dashboard | http://127.0.0.1:5174 |
| FastAPI Swagger UI | http://127.0.0.1:8002/docs |
| Liveness | http://127.0.0.1:8002/health |
| Readiness | http://127.0.0.1:8002/ready |

For configuration, historical migrations and backup instructions, see [development history](docs/development-history.md).

## API highlights

Financial routes require an authenticated session. These are representative routes; the local Swagger UI documents request and response schemas.

| Method | Route | Purpose |
| :--- | :--- | :--- |
| POST | `/api/account/register` | Create an account |
| POST | `/api/account/login` | Authenticate |
| GET | `/api/transactions/page` | Browse paginated transactions |
| POST | `/api/transactions/` | Add a transaction |
| GET | `/api/reports/{month}` | Monthly summary |
| GET | `/api/reports/{month}/trend` | Historical trend |
| PUT | `/api/budgets/{month}/{category}` | Set a budget |
| GET | `/api/goals/` | List savings goals |
| GET | `/api/templates/` | List templates |
| POST | `/api/import/preview` | Validate and preview an import |
| GET | `/api/export/{month}.csv` | Download a monthly CSV |
| GET | `/api/account/export` | Export account data |

Example CSV import (fictional data):

```csv
date,direction,category,amount_inr,note
2026-12-01,income,Salary,30000.00,Fictional monthly income
2026-12-02,expense,Food,450.50,Fictional groceries
```

Download the in-app template for valid category values; imports require the exact header, positive INR amounts with at most two decimal places, and explicit confirmation.

## Repository layout

```text
Finora/
├── backend/             FastAPI application, data access and backend tests
│   ├── app/
│   └── tests/
├── frontend/            React dashboard and component styles
│   └── src/
├── scripts/             Deployment verification utilities
├── docs/                Technical history and demo acceptance checklist
├── .github/workflows/   Continuous integration / hosted-image verification
├── Dockerfile.render    Single-service public demo image
├── render.yaml          Free demo deployment blueprint
└── README.md
```

## Quality and testing

From the repository root, with dependencies installed:

```powershell
cd backend
..\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
cd ../frontend
npm run lint
npm run build
node --test src/money.test.js
```

Test coverage includes account isolation, session revocation, schema validation, reports, pagination, templates, CSV import validation and duplicate-batch protection, backup integrity and money conversion. These are implemented checks, not a claim that every test passes on every revision.

Verify the deployed frontend shell and read-only API acceptance checks:

```powershell
python -B scripts/smoke_check.py https://tanisha-finora-demo.onrender.com --wait 120
```

## Deployment and limitations

- **Hosted demo:** [Render](https://tanisha-finora-demo.onrender.com/), configured with the repository's `render.yaml` and `Dockerfile.render`.
- **Persistence:** the local Compose volume is persistent; the free hosted instance's filesystem is not durable.
- **Updates:** the hosted blueprint disables automatic deploys; publish new application builds deliberately from Render.
- **Production boundary:** genuine financial records require durable storage, tested recovery, stronger abuse controls, an independent security review and a production privacy/security strategy.

Further reading: [Deployment & portfolio checklist](docs/demo-checklist.md) · [Technical development history](docs/development-history.md).

---

<div align="center">

**Built by [Tanisha Vasa](https://github.com/vasatanisha24-commits)**

Full-stack development · Data integrity · Personal finance engineering

[Live demo](https://tanisha-finora-demo.onrender.com/) · [Source repository](https://github.com/vasatanisha24-commits/Finora)

</div>

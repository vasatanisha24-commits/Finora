# Finora

Finora is a local-first personal ledger for recording income and expenses,
exploring monthly cash flow, and comparing actual spending with user-defined
category budgets. It is an original portfolio project, not a banking connection
or investment advice tool.

**Stack:** FastAPI, SQLite, React and Vite. Monetary values are stored as integer
paise (INR).

This initial release is single-user and intended for local development only.
Do not deploy it publicly or enter sensitive real financial information before
authentication, authorization, deployment hardening and backups are implemented.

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

Finora currently uses one SQLite database for one local workspace and has no
authentication. Do not publish the API until account isolation, HTTPS,
production migrations, request limits, persistent storage and backups are
implemented. Data files, secrets, dependencies and generated assets are ignored.
This is not bank-connected software, and budgets are user-set targets rather than
recommendations.

import os
from contextlib import asynccontextmanager
from .database import initialize
from .readiness import router as readiness_router
from .demo import router as demo_router
from .import_routes import router as import_routes_router
from .account_export import router as account_export_router
from .privacy import PrivacyHeaders
from .runtime import frontend_origins
from .templates import router as templates_router
from .goals import router as goals_router
from .account_routes import router as account_router
from .exports import router as exports_router
from .budgets import router as budgets_router
from .reports import router as reports_router
from .transactions import router as transactions_router
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


@asynccontextmanager
async def lifespan(app):
    initialize(app.state.database_path)
    yield


def create_app(database_path=None):
    app = FastAPI(title='Finora', version='0.1.0', description='Local personal ledger and budget analytics', lifespan=lifespan)
    app.state.database_path = database_path or os.getenv('FINORA_DB_PATH', 'finora.sqlite3')
    app.add_middleware(CORSMiddleware,
                       allow_origins=frontend_origins(),
                       allow_methods=['GET', 'POST', 'PUT', 'DELETE'], allow_headers=['Content-Type','Authorization'])
    app.add_middleware(PrivacyHeaders)
    @app.get('/health')
    def health():
        return {'service': 'finora', 'status': 'healthy'}
    app.include_router(transactions_router)
    app.include_router(reports_router)
    app.include_router(budgets_router)
    app.include_router(exports_router)
    app.include_router(account_router)
    app.include_router(goals_router)
    app.include_router(templates_router)
    app.include_router(account_export_router)
    app.include_router(import_routes_router)
    app.include_router(demo_router)
    app.include_router(readiness_router)
    return app


app = create_app()

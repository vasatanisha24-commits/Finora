"""A minimal readiness response with no filesystem paths or database errors."""
import sqlite3
from contextlib import closing
from fastapi import APIRouter,Request
from fastapi.responses import JSONResponse
from .database import connect

router=APIRouter()


@router.get('/ready',include_in_schema=False)
def readiness(request:Request):
    try:
        with closing(connect(request.app.state.database_path)) as db:
            for table in ('accounts','account_transactions','sessions','import_batches'):
                db.execute(f'SELECT 1 FROM {table} LIMIT 1').fetchone()
    except (OSError,sqlite3.Error):
        return JSONResponse({'status':'not_ready'},status_code=503,headers={'Cache-Control':'no-store'})
    return JSONResponse({'status':'ready'},headers={'Cache-Control':'no-store'})

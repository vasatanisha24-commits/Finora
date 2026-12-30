from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel,Field
from .csv_import import parse_csv,digest_rows,ImportErrorDetail
from .database import get_db
from .sessions import get_current_user

router=APIRouter(prefix='/api/import',tags=['Import'])


class CsvPayload(BaseModel):
    text:str=Field(min_length=1,max_length=131072)


def validated(payload):
    try:return parse_csv(payload.text)
    except ImportErrorDetail as exc:raise HTTPException(422,str(exc)) from None


@router.post('/preview')
def preview_import(payload:CsvPayload,user=Depends(get_current_user)):
    rows=validated(payload)
    income=sum(row.amount_minor for row in rows if row.direction=='income')
    expense=sum(row.amount_minor for row in rows if row.direction=='expense')
    return {'count':len(rows),'income_minor':income,'expense_minor':expense,
            'digest':digest_rows(rows),'rows':[row.model_dump(mode='json') for row in rows]}

class ConfirmCsv(CsvPayload):
    digest:str=Field(pattern=r'^[0-9a-f]{64}$')


@router.post('/commit')
def commit_import(payload:ConfirmCsv,db=Depends(get_db),user=Depends(get_current_user)):
    import time
    rows=validated(payload)
    digest=digest_rows(rows)
    if digest!=payload.digest:raise HTTPException(409,'CSV changed; preview again')
    owner=user['id']
    with db:
        db.execute('BEGIN IMMEDIATE')
        existing=db.execute('SELECT imported_count FROM import_batches WHERE owner_id=? AND digest=?',(owner,digest)).fetchone()
        if existing:return {'imported_count':existing['imported_count'],'already_imported':True}
        db.executemany('INSERT INTO account_transactions(owner_id,direction,amount_minor,category,occurred_on,note) VALUES (?,?,?,?,?,?)',
                       [(owner,row.direction,row.amount_minor,row.category,row.occurred_on.isoformat(),row.note) for row in rows])
        db.execute('INSERT INTO import_batches(owner_id,digest,imported_count,imported_at) VALUES (?,?,?,?)',(owner,digest,len(rows),int(time.time())))
    return {'imported_count':len(rows),'already_imported':False}

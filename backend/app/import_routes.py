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

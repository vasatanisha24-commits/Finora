import csv
import io
from fastapi import APIRouter,Depends
from fastapi.responses import Response
from .database import get_db
from .reports import month_bounds
from .sessions import get_current_user

router=APIRouter(prefix='/api/export',tags=['Export'])


def safe_cell(value):
    text=str(value)
    if text.lstrip().startswith(('=','+','-','@')) or text.startswith(('\t','\r','\n')):
        return "'"+text
    return text


@router.get('/{month}.csv')
def csv_report(month:str,db=Depends(get_db),user=Depends(get_current_user)):
    start,end=month_bounds(month)
    stream=io.StringIO(newline='')
    writer=csv.writer(stream)
    writer.writerow(['date','direction','category','amount_inr','note'])
    for row in db.execute('SELECT * FROM account_transactions WHERE owner_id=? AND occurred_on BETWEEN ? AND ? ORDER BY occurred_on,id',(user['id'],start,end)):
        amount=row['amount_minor']
        writer.writerow([row['occurred_on'],row['direction'],safe_cell(row['category']),f'{amount//100}.{amount%100:02d}',safe_cell(row['note'])])
    return Response(stream.getvalue(),media_type='text/csv; charset=utf-8',
                    headers={'Content-Disposition':f'attachment; filename="finora-{month}.csv"','Cache-Control':'no-store'})

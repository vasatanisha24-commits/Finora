import re
from calendar import monthrange
from datetime import date
from fastapi import APIRouter,Depends,HTTPException,Query
from .database import get_db
from .sessions import get_current_user

router=APIRouter(prefix='/api/reports',tags=['Reports'])


def month_bounds(month):
    if not re.fullmatch(r'[0-9]{4}-[0-9]{2}',month):raise HTTPException(422,'Month must be YYYY-MM')
    try:
        year,number=map(int,month.split('-'))
        return date(year,number,1).isoformat(),date(year,number,monthrange(year,number)[1]).isoformat()
    except ValueError:
        raise HTTPException(422,'Invalid calendar month')


def totals_for(db,owner_id,start,end):
    totals=dict(db.execute('SELECT direction,SUM(amount_minor) FROM account_transactions WHERE owner_id=? AND occurred_on BETWEEN ? AND ? GROUP BY direction',(owner_id,start,end)))
    income,expense=totals.get('income',0),totals.get('expense',0)
    return {'income_minor':income,'expense_minor':expense,'net_minor':income-expense}


@router.get('/{month}')
def month_report(month:str,db=Depends(get_db),user=Depends(get_current_user)):
    start,end=month_bounds(month)
    args=(user['id'],start,end)
    expenses=[dict(row) for row in db.execute("SELECT category,SUM(amount_minor) AS amount_minor FROM account_transactions WHERE owner_id=? AND direction='expense' AND occurred_on BETWEEN ? AND ? GROUP BY category ORDER BY amount_minor DESC,category",args)]
    daily=[dict(row) for row in db.execute("""
        SELECT occurred_on,
           SUM(CASE WHEN direction='income' THEN amount_minor ELSE 0 END) AS income_minor,
           SUM(CASE WHEN direction='expense' THEN amount_minor ELSE 0 END) AS expense_minor
        FROM account_transactions WHERE owner_id=? AND occurred_on BETWEEN ? AND ?
        GROUP BY occurred_on ORDER BY occurred_on
    """,args)]
    return {'month':month,'start':start,'end':end,**totals_for(db,*args),'categories':expenses,'daily':daily}

@router.get('/{month}/comparison')
def compare_month(month:str,db=Depends(get_db),user=Depends(get_current_user)):
    from datetime import timedelta
    start,end=month_bounds(month)
    first=date.fromisoformat(start)
    try:
        previous=(first-timedelta(days=1)).isoformat()[:7]
    except OverflowError:
        raise HTTPException(422,'Month has no supported previous period')
    previous_start,previous_end=month_bounds(previous)
    current=totals_for(db,user['id'],start,end)
    prior=totals_for(db,user['id'],previous_start,previous_end)
    return {'current_month':month,'previous_month':previous,'current':current,'previous':prior,
            'delta':{key:current[key]-prior[key] for key in current}}

@router.get('/{month}/trend')
def month_trend(month:str,months:int=Query(6,ge=2,le=12),db=Depends(get_db),user=Depends(get_current_user)):
    start,end=month_bounds(month)
    current=date.fromisoformat(start)
    index=current.year*12+current.month-1
    labels=[]
    for offset in range(months-1,-1,-1):
        year,number=divmod(index-offset,12)
        if year<1:raise HTTPException(422,'Trend window predates supported calendar')
        labels.append(f'{year:04d}-{number+1:02d}')
    range_start=month_bounds(labels[0])[0]
    records={row['month']:dict(row) for row in db.execute("""
       SELECT substr(occurred_on,1,7) AS month,
       SUM(CASE WHEN direction='income' THEN amount_minor ELSE 0 END) AS income_minor,
       SUM(CASE WHEN direction='expense' THEN amount_minor ELSE 0 END) AS expense_minor,
       COUNT(*) AS transaction_count
       FROM account_transactions WHERE owner_id=? AND occurred_on BETWEEN ? AND ?
       GROUP BY substr(occurred_on,1,7)
    """,(user['id'],range_start,end))}
    rows=[]
    for label in labels:
        row=records.get(label,{'month':label,'income_minor':0,'expense_minor':0,'transaction_count':0})
        rows.append(row|{'net_minor':row['income_minor']-row['expense_minor']})
    return {'end_month':month,'months':rows}

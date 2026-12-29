import re
from calendar import monthrange
from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from .database import get_db

router = APIRouter(prefix='/api/reports', tags=['Reports'])


def month_bounds(month):
    if not re.fullmatch(r'[0-9]{4}-[0-9]{2}', month):
        raise HTTPException(422, 'Month must be YYYY-MM')
    try:
        year, number = map(int, month.split('-'))
        return date(year, number, 1).isoformat(), date(year, number, monthrange(year, number)[1]).isoformat()
    except ValueError:
        raise HTTPException(422, 'Invalid calendar month')


@router.get('/{month}')
def month_report(month: str, db=Depends(get_db)):
    start, end = month_bounds(month)
    totals = dict(db.execute("SELECT direction,SUM(amount_minor) FROM transactions WHERE occurred_on BETWEEN ? AND ? GROUP BY direction", (start,end)))
    expenses = [dict(row) for row in db.execute(
        "SELECT category,SUM(amount_minor) AS amount_minor FROM transactions WHERE direction='expense' AND occurred_on BETWEEN ? AND ? GROUP BY category ORDER BY amount_minor DESC, category", (start,end))]
    daily = [dict(row) for row in db.execute(
        """SELECT occurred_on,
           SUM(CASE WHEN direction='income' THEN amount_minor ELSE 0 END) AS income_minor,
           SUM(CASE WHEN direction='expense' THEN amount_minor ELSE 0 END) AS expense_minor
           FROM transactions WHERE occurred_on BETWEEN ? AND ? GROUP BY occurred_on ORDER BY occurred_on""", (start,end))]
    income, expense = totals.get('income', 0), totals.get('expense', 0)
    return {'month':month,'start':start,'end':end,'income_minor':income,'expense_minor':expense,
            'net_minor':income-expense,'categories':expenses,'daily':daily}

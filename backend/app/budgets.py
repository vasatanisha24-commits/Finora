from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from .database import get_db
from .reports import month_bounds
from .schemas import EXPENSE_CATEGORIES

router = APIRouter(prefix='/api/budgets', tags=['Budgets'])


class BudgetInput(BaseModel):
    amount_minor: int = Field(strict=True, ge=1, le=100_000_000_000)


@router.get('/{month}')
def list_budgets(month: str, db=Depends(get_db)):
    start, end = month_bounds(month)
    return [dict(row) for row in db.execute("""
        SELECT b.category,b.amount_minor,COALESCE(t.spent,0) AS spent_minor
        FROM budgets b LEFT JOIN (
            SELECT category,SUM(amount_minor) AS spent FROM transactions
            WHERE direction='expense' AND occurred_on BETWEEN ? AND ? GROUP BY category
        ) t ON t.category=b.category WHERE b.month=? ORDER BY b.category
    """,(start,end,month))]


@router.put('/{month}/{category}')
def set_budget(month: str, category: str, data: BudgetInput, db=Depends(get_db)):
    month_bounds(month)
    if category not in EXPENSE_CATEGORIES:
        raise HTTPException(422,'Unknown expense category')
    with db:
        db.execute("INSERT INTO budgets(month,category,amount_minor) VALUES (?,?,?) ON CONFLICT(month,category) DO UPDATE SET amount_minor=excluded.amount_minor",
                   (month,category,data.amount_minor))
    return {'category':category,'amount_minor':data.amount_minor}


@router.delete('/{month}/{category}', status_code=204)
def delete_budget(month: str, category: str, db=Depends(get_db)):
    month_bounds(month)
    with db:
        if db.execute('DELETE FROM budgets WHERE month=? AND category=?',(month,category)).rowcount != 1:
            raise HTTPException(404,'Budget not found')

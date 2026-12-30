from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel,Field
from .database import get_db
from .reports import month_bounds
from .schemas import EXPENSE_CATEGORIES
from .sessions import get_current_user

router=APIRouter(prefix='/api/budgets',tags=['Budgets'])


class BudgetInput(BaseModel):
    amount_minor:int=Field(strict=True,ge=1,le=100_000_000_000)


@router.get('/{month}')
def list_budgets(month:str,db=Depends(get_db),user=Depends(get_current_user)):
    start,end=month_bounds(month)
    return [dict(row) for row in db.execute("""
        SELECT b.category,b.amount_minor,COALESCE(t.spent,0) AS spent_minor
        FROM account_budgets b LEFT JOIN (
            SELECT category,SUM(amount_minor) AS spent FROM account_transactions
            WHERE owner_id=? AND direction='expense' AND occurred_on BETWEEN ? AND ? GROUP BY category
        ) t ON t.category=b.category WHERE b.owner_id=? AND b.month=? ORDER BY b.category
    """,(user['id'],start,end,user['id'],month))]


@router.put('/{month}/{category}')
def set_budget(month:str,category:str,data:BudgetInput,db=Depends(get_db),user=Depends(get_current_user)):
    month_bounds(month)
    if category not in EXPENSE_CATEGORIES:raise HTTPException(422,'Unknown expense category')
    with db:
        db.execute('INSERT INTO account_budgets(owner_id,month,category,amount_minor) VALUES (?,?,?,?) ON CONFLICT(owner_id,month,category) DO UPDATE SET amount_minor=excluded.amount_minor',
                   (user['id'],month,category,data.amount_minor))
    return {'category':category,'amount_minor':data.amount_minor}


@router.delete('/{month}/{category}',status_code=204)
def delete_budget(month:str,category:str,db=Depends(get_db),user=Depends(get_current_user)):
    month_bounds(month)
    with db:
        if db.execute('DELETE FROM account_budgets WHERE owner_id=? AND month=? AND category=?',(user['id'],month,category)).rowcount!=1:
            raise HTTPException(404,'Budget not found')

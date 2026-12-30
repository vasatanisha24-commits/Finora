"""Versioned export of the authenticated ledger, not an authentication backup."""
from datetime import datetime,timezone
from fastapi import APIRouter,Depends
from fastapi.responses import JSONResponse
from .database import get_db
from .sessions import get_current_user

router=APIRouter(prefix='/api/account',tags=['Account'])


@router.get('/export')
def export_account(user=Depends(get_current_user),db=Depends(get_db)):
    owner=user['id']
    def rows(sql):return [dict(row) for row in db.execute(sql,(owner,))]
    with db:
        db.execute('BEGIN')
        payload={
            'schema_version':1,'exported_at':datetime.now(timezone.utc).isoformat(),
            'account':user,
            'transactions':rows('SELECT id,direction,amount_minor,category,occurred_on,note FROM account_transactions WHERE owner_id=? ORDER BY id'),
            'budgets':rows('SELECT month,category,amount_minor FROM account_budgets WHERE owner_id=? ORDER BY month,category'),
            'goals':rows('SELECT id,name,target_minor,due_on FROM savings_goals WHERE owner_id=? ORDER BY id'),
            'goal_entries':rows('SELECT e.id,e.goal_id,e.direction,e.amount_minor,e.recorded_on,e.note FROM goal_entries e JOIN savings_goals g ON e.goal_id=g.id WHERE g.owner_id=? ORDER BY e.id'),
            'templates':rows('SELECT id,name,direction,amount_minor,category,note FROM transaction_templates WHERE owner_id=? ORDER BY id'),
            'template_applications':rows('SELECT a.template_id,a.occurred_on,a.transaction_id FROM template_applications a JOIN transaction_templates t ON t.id=a.template_id JOIN account_transactions x ON x.id=a.transaction_id WHERE t.owner_id=? AND x.owner_id=t.owner_id ORDER BY a.template_id,a.occurred_on'),
        }
    return JSONResponse(payload,headers={'Content-Disposition':'attachment; filename="finora-account.json"','Cache-Control':'no-store'})

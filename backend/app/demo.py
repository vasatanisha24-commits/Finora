"""Opt-in fictional month; never replaces or merges a nonempty month."""
from fastapi import APIRouter,Depends,HTTPException
from .database import get_db
from .sessions import get_current_user
from .reports import month_bounds

router=APIRouter(prefix='/api/demo',tags=['Demo'])

SAMPLE=(
    (1,'income',4800000,'Salary','Sample monthly salary'),
    (3,'expense',1250000,'Housing','Sample rent'),
    (5,'expense',185400,'Food','Sample groceries'),
    (7,'expense',90000,'Transport','Sample commute'),
    (10,'expense',154000,'Utilities','Sample utility bills'),
    (13,'income',750000,'Freelance','Sample client project'),
    (15,'expense',120000,'Education','Sample course'),
    (18,'expense',220500,'Food','Sample grocery trip'),
    (21,'expense',115000,'Health','Sample pharmacy'),
    (23,'expense',98000,'Shopping','Sample household items'),
    (25,'expense',145000,'Entertainment','Sample cinema and dining'),
    (27,'income',400000,'Freelance','Sample design project'),
)
BUDGETS=(('Housing',1300000),('Food',450000),('Transport',190000),('Utilities',180000),('Entertainment',180000))


@router.post('/{month}')
def seed_month(month:str,db=Depends(get_db),user=Depends(get_current_user)):
    start,end=month_bounds(month)
    owner=user['id']
    with db:
        db.execute('BEGIN IMMEDIATE')
        if (db.execute('SELECT 1 FROM account_transactions WHERE owner_id=? AND occurred_on BETWEEN ? AND ? LIMIT 1',(owner,start,end)).fetchone()
            or db.execute('SELECT 1 FROM account_budgets WHERE owner_id=? AND month=? LIMIT 1',(owner,month)).fetchone()):
            raise HTTPException(409,'Sample data is available only for an empty month')
        db.executemany('INSERT INTO account_transactions(owner_id,direction,amount_minor,category,occurred_on,note) VALUES (?,?,?,?,?,?)',
                       [(owner,direction,amount,category,f'{month}-{day:02d}',note) for day,direction,amount,category,note in SAMPLE])
        db.executemany('INSERT INTO account_budgets(owner_id,month,category,amount_minor) VALUES (?,?,?,?)',
                       [(owner,month,category,amount) for category,amount in BUDGETS])
    return {'month':month,'transactions':len(SAMPLE),'budgets':len(BUDGETS),'fictional':True}

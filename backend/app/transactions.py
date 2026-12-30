from datetime import date
from typing import Literal
from fastapi import APIRouter,Depends,HTTPException,Query
from .database import get_db
from .schemas import TransactionInput,TransactionOutput,CATEGORIES
from .sessions import get_current_user

router=APIRouter(prefix='/api/transactions',tags=['Transactions'])


def parameters(data):
    return (data.direction,data.amount_minor,data.category,data.occurred_on.isoformat(),data.note)


def transaction_filter(owner_id,start,end,q,direction,category):
    if start and end and start>end:raise HTTPException(400,'Invalid date range')
    query,values='SELECT id,direction,amount_minor,category,occurred_on,note FROM account_transactions WHERE owner_id=?',[owner_id]
    if start:
        query+=' AND occurred_on >= ?';values.append(start.isoformat())
    if end:
        query+=' AND occurred_on <= ?';values.append(end.isoformat())
    if q and q.strip():
        query+=' AND (instr(lower(note),lower(?))>0 OR instr(lower(category),lower(?))>0)'
        values.extend([q.strip(),q.strip()])
    if direction:
        query+=' AND direction=?';values.append(direction)
    if category:
        if category not in CATEGORIES:raise HTTPException(422,'Unknown category')
        query+=' AND category=?';values.append(category)
    return query,values


@router.get('/',response_model=list[TransactionOutput])
def list_transactions(start:date|None=None,end:date|None=None,
                      limit:int=Query(100,ge=1,le=500),q:str|None=Query(None,max_length=80),
                      direction:Literal['income','expense']|None=None,category:str|None=None,db=Depends(get_db),user=Depends(get_current_user)):
    query,values=transaction_filter(user['id'],start,end,q,direction,category)
    values.append(limit)
    return [dict(row) for row in db.execute(query+' ORDER BY occurred_on DESC,id DESC LIMIT ?',values)]


@router.get('/page')
def transaction_page(start:date|None=None,end:date|None=None,
                     limit:int=Query(50,ge=1,le=100),q:str|None=Query(None,max_length=80),
                     direction:Literal['income','expense']|None=None,category:str|None=None,
                     before_date:date|None=None,before_id:int|None=Query(None,ge=1),
                     db=Depends(get_db),user=Depends(get_current_user)):
    if (before_date is None)!=(before_id is None):
        raise HTTPException(422,'Both cursor fields are required')
    query,values=transaction_filter(user['id'],start,end,q,direction,category)
    if before_date is not None:
        query+=' AND (occurred_on < ? OR (occurred_on = ? AND id < ?))'
        values.extend([before_date.isoformat(),before_date.isoformat(),before_id])
    values.append(limit+1)
    fetched=[dict(row) for row in db.execute(query+' ORDER BY occurred_on DESC,id DESC LIMIT ?',values)]
    rows=fetched[:limit]
    next_cursor={'before_date':rows[-1]['occurred_on'],'before_id':rows[-1]['id']} if len(fetched)>limit else None
    return {'rows':rows,'next_cursor':next_cursor}


def owned_row(db,owner_id,transaction_id):
    row=db.execute('SELECT id,direction,amount_minor,category,occurred_on,note FROM account_transactions WHERE id=? AND owner_id=?',(transaction_id,owner_id)).fetchone()
    if row is None:raise HTTPException(404,'Transaction not found')
    return dict(row)


@router.post('/',response_model=TransactionOutput,status_code=201)
def create_transaction(data:TransactionInput,db=Depends(get_db),user=Depends(get_current_user)):
    with db:
        cursor=db.execute('INSERT INTO account_transactions(owner_id,direction,amount_minor,category,occurred_on,note) VALUES (?,?,?,?,?,?)',(user['id'],*parameters(data)))
    return owned_row(db,user['id'],cursor.lastrowid)


@router.put('/{transaction_id}',response_model=TransactionOutput)
def update_transaction(transaction_id:int,data:TransactionInput,db=Depends(get_db),user=Depends(get_current_user)):
    with db:
        cursor=db.execute('UPDATE account_transactions SET direction=?,amount_minor=?,category=?,occurred_on=?,note=? WHERE id=? AND owner_id=?',(*parameters(data),transaction_id,user['id']))
        if cursor.rowcount!=1:raise HTTPException(404,'Transaction not found')
    return owned_row(db,user['id'],transaction_id)


@router.delete('/{transaction_id}',status_code=204)
def delete_transaction(transaction_id:int,db=Depends(get_db),user=Depends(get_current_user)):
    with db:
        if db.execute('DELETE FROM account_transactions WHERE id=? AND owner_id=?',(transaction_id,user['id'])).rowcount!=1:
            raise HTTPException(404,'Transaction not found')

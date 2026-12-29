from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query
from .database import get_db
from .schemas import TransactionInput, TransactionOutput

router = APIRouter(prefix='/api/transactions', tags=['Transactions'])


def parameters(data):
    return (data.direction, data.amount_minor, data.category, data.occurred_on.isoformat(), data.note)


@router.get('/', response_model=list[TransactionOutput])
def list_transactions(start: date | None = None, end: date | None = None,
                      limit: int = Query(100, ge=1, le=500), db=Depends(get_db)):
    if start and end and start > end:
        raise HTTPException(400, 'Invalid date range')
    query, values = 'SELECT * FROM transactions WHERE 1=1', []
    if start:
        query += ' AND occurred_on >= ?'
        values.append(start.isoformat())
    if end:
        query += ' AND occurred_on <= ?'
        values.append(end.isoformat())
    values.append(limit)
    return [dict(row) for row in db.execute(query + ' ORDER BY occurred_on DESC, id DESC LIMIT ?', values)]


@router.post('/', response_model=TransactionOutput, status_code=201)
def create_transaction(data: TransactionInput, db=Depends(get_db)):
    with db:
        cursor = db.execute('INSERT INTO transactions(direction,amount_minor,category,occurred_on,note) VALUES (?,?,?,?,?)', parameters(data))
    return dict(db.execute('SELECT * FROM transactions WHERE id=?', (cursor.lastrowid,)).fetchone())


@router.put('/{transaction_id}', response_model=TransactionOutput)
def update_transaction(transaction_id: int, data: TransactionInput, db=Depends(get_db)):
    with db:
        cursor = db.execute('UPDATE transactions SET direction=?,amount_minor=?,category=?,occurred_on=?,note=? WHERE id=?',
                            (*parameters(data), transaction_id))
        if cursor.rowcount != 1:
            raise HTTPException(404, 'Transaction not found')
    return dict(db.execute('SELECT * FROM transactions WHERE id=?', (transaction_id,)).fetchone())


@router.delete('/{transaction_id}', status_code=204)
def delete_transaction(transaction_id: int, db=Depends(get_db)):
    with db:
        if db.execute('DELETE FROM transactions WHERE id=?', (transaction_id,)).rowcount != 1:
            raise HTTPException(404, 'Transaction not found')

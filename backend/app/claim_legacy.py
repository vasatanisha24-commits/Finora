"""Explicit one-time local transfer of original unowned ledger data."""
import argparse
import os
from contextlib import closing
from .database import connect,initialize


def claim(db,username):
    with db:
        db.execute('BEGIN IMMEDIATE')
        owner=db.execute('SELECT id FROM accounts WHERE username=? AND is_active=1',(username.strip().lower(),)).fetchone()
        if owner is None:raise ValueError('Active account not found')
        owner_id=owner['id']
        if db.execute('SELECT 1 FROM budgets b JOIN account_budgets a ON a.month=b.month AND a.category=b.category WHERE a.owner_id=? LIMIT 1',(owner_id,)).fetchone():
            raise ValueError('Existing account budgets conflict with legacy targets; no records transferred')
        transactions=db.execute('INSERT INTO account_transactions(owner_id,direction,amount_minor,category,occurred_on,note) SELECT ?,direction,amount_minor,category,occurred_on,note FROM transactions',(owner_id,)).rowcount
        budgets=db.execute('INSERT INTO account_budgets(owner_id,month,category,amount_minor) SELECT ?,month,category,amount_minor FROM budgets',(owner_id,)).rowcount
        db.execute('DELETE FROM transactions')
        db.execute('DELETE FROM budgets')
    return transactions,budgets


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--username',required=True)
    p.add_argument('--confirm',action='store_true')
    args=p.parse_args()
    if not args.confirm:p.error('Explicit --confirm required; back up your database first.')
    path=os.getenv('FINORA_DB_PATH','finora.sqlite3')
    initialize(path)
    with closing(connect(path)) as db:
        transactions,budgets=claim(db,args.username)
        print(f'Transferred {transactions} transactions and {budgets} budgets.')


if __name__=='__main__':
    main()

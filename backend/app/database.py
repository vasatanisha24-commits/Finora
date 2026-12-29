import sqlite3
from contextlib import closing
from fastapi import Request


def connect(path):
    db = sqlite3.connect(path, timeout=5, check_same_thread=False)
    db.row_factory = sqlite3.Row
    db.execute('PRAGMA foreign_keys = ON')
    return db


def initialize(path):
    with closing(connect(path)) as db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS transactions(
                id INTEGER PRIMARY KEY,
                direction TEXT NOT NULL CHECK(direction IN ('income','expense')),
                amount_minor INTEGER NOT NULL CHECK(amount_minor > 0),
                category TEXT NOT NULL,
                occurred_on TEXT NOT NULL,
                note TEXT NOT NULL DEFAULT ''
            );
            CREATE INDEX IF NOT EXISTS idx_transactions_date ON transactions(occurred_on, id);
            CREATE TABLE IF NOT EXISTS budgets(
                month TEXT NOT NULL,
                category TEXT NOT NULL,
                amount_minor INTEGER NOT NULL CHECK(amount_minor > 0),
                PRIMARY KEY(month, category)
            );
        """)
        db.commit()


def get_db(request: Request):
    with closing(connect(request.app.state.database_path)) as db:
        yield db

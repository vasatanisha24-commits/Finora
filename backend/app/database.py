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
            CREATE TABLE IF NOT EXISTS accounts(
                id INTEGER PRIMARY KEY,
                username TEXT UNIQUE COLLATE NOCASE NOT NULL,
                display_name TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                is_active INTEGER NOT NULL DEFAULT 1 CHECK(is_active IN (0,1)),
                created_at INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS sessions(
                token_hash TEXT PRIMARY KEY,
                owner_id INTEGER NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
                expires_at INTEGER NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_sessions_expiry ON sessions(expires_at);
            CREATE INDEX IF NOT EXISTS idx_sessions_owner ON sessions(owner_id);
            CREATE TABLE IF NOT EXISTS account_transactions(
                id INTEGER PRIMARY KEY,
                owner_id INTEGER NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
                direction TEXT NOT NULL CHECK(direction IN ('income','expense')),
                amount_minor INTEGER NOT NULL CHECK(amount_minor > 0),
                category TEXT NOT NULL,
                occurred_on TEXT NOT NULL,
                note TEXT NOT NULL DEFAULT ''
            );
            CREATE INDEX IF NOT EXISTS idx_account_transactions_date ON account_transactions(owner_id,occurred_on,id);
            CREATE TABLE IF NOT EXISTS account_budgets(
                owner_id INTEGER NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
                month TEXT NOT NULL,
                category TEXT NOT NULL,
                amount_minor INTEGER NOT NULL CHECK(amount_minor > 0),
                PRIMARY KEY(owner_id,month,category)
            );
            CREATE TABLE IF NOT EXISTS login_attempts(
                attempt_key TEXT PRIMARY KEY,
                attempts INTEGER NOT NULL,
                started_at INTEGER NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_attempts_start ON login_attempts(started_at);
            CREATE TABLE IF NOT EXISTS savings_goals(
                id INTEGER PRIMARY KEY,
                owner_id INTEGER NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
                name TEXT NOT NULL,
                target_minor INTEGER NOT NULL CHECK(target_minor > 0),
                due_on TEXT
            );
            CREATE INDEX IF NOT EXISTS idx_goals_owner ON savings_goals(owner_id,id);
            CREATE TABLE IF NOT EXISTS goal_entries(
                id INTEGER PRIMARY KEY,
                goal_id INTEGER NOT NULL REFERENCES savings_goals(id) ON DELETE CASCADE,
                direction TEXT NOT NULL CHECK(direction IN ('add','withdraw')),
                amount_minor INTEGER NOT NULL CHECK(amount_minor > 0),
                recorded_on TEXT NOT NULL,
                note TEXT NOT NULL DEFAULT ''
            );
            CREATE INDEX IF NOT EXISTS idx_goal_entries ON goal_entries(goal_id,recorded_on,id);
            CREATE TABLE IF NOT EXISTS transaction_templates(
                id INTEGER PRIMARY KEY,
                owner_id INTEGER NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
                name TEXT NOT NULL,
                direction TEXT NOT NULL CHECK(direction IN ('income','expense')),
                amount_minor INTEGER NOT NULL CHECK(amount_minor > 0),
                category TEXT NOT NULL,
                note TEXT NOT NULL DEFAULT ''
            );
            CREATE INDEX IF NOT EXISTS idx_templates_owner ON transaction_templates(owner_id,id);
            CREATE TABLE IF NOT EXISTS template_applications(
                template_id INTEGER NOT NULL REFERENCES transaction_templates(id) ON DELETE CASCADE,
                occurred_on TEXT NOT NULL,
                transaction_id INTEGER NOT NULL UNIQUE REFERENCES account_transactions(id) ON DELETE CASCADE,
                PRIMARY KEY(template_id,occurred_on)
            );
            CREATE TABLE IF NOT EXISTS import_batches(
                owner_id INTEGER NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
                digest TEXT NOT NULL,
                imported_count INTEGER NOT NULL CHECK(imported_count>0),
                imported_at INTEGER NOT NULL,
                PRIMARY KEY(owner_id,digest)
            );
        """)
        db.commit()


def get_db(request: Request):
    with closing(connect(request.app.state.database_path)) as db:
        yield db

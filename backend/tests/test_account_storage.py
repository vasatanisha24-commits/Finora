from contextlib import closing
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest import TestCase
import sqlite3
from app.database import connect,initialize


class AccountStorageTests(TestCase):
    def test_account_tables_and_legacy_preservation(self):
        with TemporaryDirectory() as tmp:
            path=Path(tmp)/'test.sqlite3'
            initialize(path)
            with closing(connect(path)) as db:
                db.execute("INSERT INTO transactions(direction,amount_minor,category,occurred_on) VALUES ('expense',100,'Food','2026-01-01')")
                db.commit()
            initialize(path)
            with closing(connect(path)) as db:
                self.assertEqual(db.execute('SELECT COUNT(*) FROM transactions').fetchone()[0],1)
                self.assertEqual(db.execute('SELECT COUNT(*) FROM account_transactions').fetchone()[0],0)
                with self.assertRaises(sqlite3.IntegrityError):
                    db.execute("INSERT INTO account_transactions(owner_id,direction,amount_minor,category,occurred_on) VALUES (999,'expense',100,'Food','2026-01-01')")

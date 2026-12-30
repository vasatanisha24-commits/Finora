from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from app.database import connect,initialize
from app.claim_legacy import claim


class LegacyTests(TestCase):
    def test_conflict_rolls_back_then_claim_is_idempotent(self):
        with TemporaryDirectory() as tmp:
            path=Path(tmp)/'test.sqlite3';initialize(path)
            with closing(connect(path)) as db:
                db.execute("INSERT INTO accounts(username,display_name,password_hash,created_at) VALUES ('demo','Demo','unused',0)")
                db.execute("INSERT INTO transactions(direction,amount_minor,category,occurred_on) VALUES ('expense',100,'Food','2026-01-01')")
                db.execute("INSERT INTO budgets(month,category,amount_minor) VALUES ('2026-01','Food',500)")
                owner=db.execute('SELECT id FROM accounts').fetchone()[0]
                db.execute("INSERT INTO account_budgets(owner_id,month,category,amount_minor) VALUES (?,'2026-01','Food',900)",(owner,));db.commit()
                with self.assertRaises(ValueError):claim(db,'demo')
                self.assertEqual(db.execute('SELECT COUNT(*) FROM transactions').fetchone()[0],1)
                db.execute('DELETE FROM account_budgets');db.commit()
                self.assertEqual(claim(db,'demo'),(1,1))
                self.assertEqual(claim(db,'demo'),(0,0))
                self.assertEqual(db.execute('SELECT amount_minor FROM account_transactions WHERE owner_id=?',(owner,)).fetchone()[0],100)

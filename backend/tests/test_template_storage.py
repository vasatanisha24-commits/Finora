from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from app.database import initialize,connect


class TemplateStorageTests(TestCase):
    def test_deleting_template_preserves_recorded_transactions(self):
        with TemporaryDirectory() as tmp:
            path=Path(tmp)/'test.sqlite3';initialize(path)
            with closing(connect(path)) as db:
                owner=db.execute("INSERT INTO accounts(username,display_name,password_hash,created_at) VALUES ('demo','Demo','unused',0)").lastrowid
                template=db.execute("INSERT INTO transaction_templates(owner_id,name,direction,amount_minor,category) VALUES (?,'Rent','expense',100,'Housing')",(owner,)).lastrowid
                tx=db.execute("INSERT INTO account_transactions(owner_id,direction,amount_minor,category,occurred_on) VALUES (?,'expense',100,'Housing','2026-01-01')",(owner,)).lastrowid
                db.execute("INSERT INTO template_applications(template_id,occurred_on,transaction_id) VALUES (?,'2026-01-01',?)",(template,tx));db.commit()
                db.execute('DELETE FROM transaction_templates WHERE id=?',(template,));db.commit()
                self.assertEqual(db.execute('SELECT COUNT(*) FROM template_applications').fetchone()[0],0)
                self.assertEqual(db.execute('SELECT COUNT(*) FROM account_transactions').fetchone()[0],1)

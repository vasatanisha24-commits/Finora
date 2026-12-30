from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from app.database import initialize,connect


class GoalStorageTests(TestCase):
    def test_goal_cascade_and_idempotent_schema(self):
        with TemporaryDirectory() as tmp:
            path=Path(tmp)/'test.sqlite3';initialize(path);initialize(path)
            with closing(connect(path)) as db:
                db.execute("INSERT INTO accounts(username,display_name,password_hash,created_at) VALUES ('goal','Goal','unused',0)")
                owner=db.execute('SELECT id FROM accounts').fetchone()[0]
                goal=db.execute("INSERT INTO savings_goals(owner_id,name,target_minor) VALUES (?,'Project',1000)",(owner,)).lastrowid
                db.execute("INSERT INTO goal_entries(goal_id,direction,amount_minor,recorded_on) VALUES (?,'add',100,'2026-01-01')",(goal,))
                db.commit()
                db.execute('DELETE FROM savings_goals WHERE id=?',(goal,));db.commit()
                self.assertEqual(db.execute('SELECT COUNT(*) FROM goal_entries').fetchone()[0],0)

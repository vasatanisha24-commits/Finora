from contextlib import closing
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest import TestCase
from app.database import connect,initialize
from app.sessions import issue_session,session_owner,revoke_session,SESSION_SECONDS


class SessionTests(TestCase):
    def test_digest_only_expiry_revocation_and_disabled_owner(self):
        with TemporaryDirectory() as tmp:
            path=Path(tmp)/'test.sqlite3';initialize(path)
            with closing(connect(path)) as db:
                db.execute("INSERT INTO accounts(username,display_name,password_hash,created_at) VALUES ('a','A','unused',0)")
                db.commit()
                user=db.execute("SELECT id FROM accounts WHERE username='a'").fetchone()[0]
                token=issue_session(db,user,now=100)
                self.assertNotEqual(db.execute('SELECT token_hash FROM sessions').fetchone()[0],token)
                self.assertEqual(session_owner(db,token,now=101)['id'],user)
                self.assertIsNone(session_owner(db,token,now=100+SESSION_SECONDS))
                self.assertIsNone(session_owner(db,'invalid',now=101))
                revoke_session(db,token,user)
                self.assertIsNone(session_owner(db,token,now=101))
                token=issue_session(db,user,now=100)
                db.execute('UPDATE accounts SET is_active=0 WHERE id=?',(user,));db.commit()
                self.assertIsNone(session_owner(db,token,now=101))

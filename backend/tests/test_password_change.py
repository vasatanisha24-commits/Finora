from unittest import TestCase
from tempfile import TemporaryDirectory
from pathlib import Path
from contextlib import closing
from fastapi.testclient import TestClient
from app.main import create_app
from app.database import connect
from app.sessions import issue_session
from auth_test_helpers import auth_headers


class PasswordChangeTests(TestCase):
    def test_revoke_all_and_prevent_stale_login(self):
        with TemporaryDirectory() as d,TestClient(create_app(Path(d)/'a.db')) as client:
            path=Path(d)/'a.db';a=auth_headers(client,'alpha');b=auth_headers(client,'beta')
            old={'username':'alpha','password':'a-test-password-123'}
            second=client.post('/api/account/login',json=old).json()['access_token']
            with closing(connect(path)) as db:
                row=db.execute("SELECT id,password_hash FROM accounts WHERE username='alpha'").fetchone()
            r=client.post('/api/account/password',headers=a,json={'current_password':'wrong','new_password':'another-test-password'})
            self.assertEqual(r.status_code,400)
            r=client.post('/api/account/password',headers=a,json={'current_password':old['password'],'new_password':'another-test-password'})
            self.assertEqual(r.status_code,204,r.text)
            for headers in (a,{'Authorization':'Bearer '+second}):
                self.assertEqual(client.get('/api/account/me',headers=headers).status_code,401)
            self.assertEqual(client.get('/api/account/me',headers=b).status_code,200)
            self.assertEqual(client.post('/api/account/login',json=old).status_code,401)
            self.assertEqual(client.post('/api/account/login',json={**old,'password':'another-test-password'}).status_code,200)
            with closing(connect(path)) as db:
                self.assertIsNone(issue_session(db,row['id'],verified_hash=row['password_hash']))

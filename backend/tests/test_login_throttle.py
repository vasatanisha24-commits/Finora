from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from fastapi.testclient import TestClient
from app.database import initialize,connect
from app.login_throttle import reserve_attempt,LIMIT,WINDOW
from app.main import create_app


class LoginThrottleTests(TestCase):
    def test_window_and_separate_sources(self):
        with TemporaryDirectory() as tmp:
            path=Path(tmp)/'test.sqlite3';initialize(path)
            with closing(connect(path)) as db:
                for _ in range(LIMIT):
                    self.assertTrue(reserve_attempt(db,'user','source',now=100))
                self.assertFalse(reserve_attempt(db,'user','source',now=101))
                self.assertTrue(reserve_attempt(db,'user','other',now=101))
                self.assertTrue(reserve_attempt(db,'user','source',now=100+WINDOW))

    def test_login_endpoint_honors_throttle(self):
        with TemporaryDirectory() as tmp,TestClient(create_app(Path(tmp)/'test.sqlite3')) as client:
            with patch('app.account_routes.reserve_attempt',return_value=False):
                r=client.post('/api/account/login',json={'username':'blocked','password':'wrong'})
                self.assertEqual(r.status_code,429)

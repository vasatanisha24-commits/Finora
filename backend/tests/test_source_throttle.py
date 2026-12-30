from unittest import TestCase
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path
from contextlib import closing
from fastapi.testclient import TestClient
from app.database import initialize,connect
from app.login_throttle import reserve_source,WINDOW
from app.main import create_app


class SourceThrottleTests(TestCase):
    def test_scopes_sources_and_expiry(self):
        with TemporaryDirectory() as d:
            path=Path(d)/'a.db';initialize(path)
            with closing(connect(path)) as db:
                self.assertTrue(reserve_source(db,'register','a',1,now=100))
                self.assertFalse(reserve_source(db,'register','a',1,now=101))
                self.assertTrue(reserve_source(db,'login','a',1,now=101))
                self.assertTrue(reserve_source(db,'register','b',1,now=101))
                self.assertTrue(reserve_source(db,'register','a',1,now=100+WINDOW))

    def test_rejected_before_password_work(self):
        with TemporaryDirectory() as d,TestClient(create_app(Path(d)/'a.db')) as client:
            with patch('app.account_routes.reserve_source',return_value=False),patch('app.account_routes.hash_password') as hashing:
                r=client.post('/api/account/register',json={'username':'demo','display_name':'Demo','password':'valid-password-123'})
                self.assertEqual(r.status_code,429);hashing.assert_not_called()
                self.assertEqual(client.post('/api/account/login',json={'username':'demo','password':'wrong'}).status_code,429)

from unittest import TestCase
from tempfile import TemporaryDirectory
from pathlib import Path
from fastapi.testclient import TestClient
from app.main import create_app
from auth_test_helpers import auth_headers


class SessionControlTests(TestCase):
    def test_revoke_other_devices_only(self):
        with TemporaryDirectory() as d,TestClient(create_app(Path(d)/'a.db')) as client:
            a=auth_headers(client,'alpha');b=auth_headers(client,'beta')
            second=client.post('/api/account/login',json={'username':'alpha','password':'a-test-password-123'}).json()['access_token']
            self.assertEqual(client.get('/api/account/sessions',headers=a).json(),{'active_sessions':2})
            r=client.post('/api/account/sessions/revoke-others',headers=a)
            self.assertEqual(r.json(),{'revoked':1})
            self.assertEqual(client.get('/api/account/me',headers=a).status_code,200)
            self.assertEqual(client.get('/api/account/me',headers=b).status_code,200)
            self.assertEqual(client.get('/api/account/me',headers={'Authorization':'Bearer '+second}).status_code,401)
            self.assertEqual(client.get('/api/account/sessions',headers=a).json(),{'active_sessions':1})

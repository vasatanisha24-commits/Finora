from unittest import TestCase
from tempfile import TemporaryDirectory
from pathlib import Path
from fastapi.testclient import TestClient
from app.main import create_app

class PrivacyTests(TestCase):
    def test_private_errors_and_health(self):
        with TemporaryDirectory() as d,TestClient(create_app(Path(d)/'a.db')) as client:
            r=client.get('/api/account/me')
            self.assertEqual(r.status_code,401)
            self.assertEqual(r.headers['cache-control'],'no-store')
            self.assertEqual(r.headers['x-content-type-options'],'nosniff')
            self.assertEqual(client.get('/health').headers['referrer-policy'],'no-referrer')

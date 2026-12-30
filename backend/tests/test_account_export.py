from unittest import TestCase
from tempfile import TemporaryDirectory
from pathlib import Path
from fastapi.testclient import TestClient
from app.main import create_app
from auth_test_helpers import auth_headers


class AccountExportTests(TestCase):
    def test_export_is_private_and_versioned(self):
        with TemporaryDirectory() as d,TestClient(create_app(Path(d)/'a.db')) as client:
            a=auth_headers(client,'alpha');b=auth_headers(client,'beta')
            for headers,name in ((a,'alpha-data'),(b,'beta-data')):
                r=client.post('/api/transactions/',headers=headers,json={'direction':'expense','amount_minor':115,'category':'Food','occurred_on':'2026-12-29','note':name})
                self.assertEqual(r.status_code,201,r.text)
            self.assertEqual(client.get('/api/account/export').status_code,401)
            response=client.get('/api/account/export',headers=a);data=response.json()
            self.assertEqual(response.status_code,200)
            self.assertEqual(data['schema_version'],1)
            self.assertEqual(len(data['transactions']),1)
            self.assertEqual(data['transactions'][0]['note'],'alpha-data')
            self.assertNotIn('beta-data',response.text)
            self.assertNotIn('password_hash',response.text)
            self.assertNotIn('token_hash',response.text)
            self.assertEqual(response.headers['cache-control'],'no-store')
            self.assertIn('attachment',response.headers['content-disposition'])

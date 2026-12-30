from unittest import TestCase
from pathlib import Path
from tempfile import TemporaryDirectory
from fastapi.testclient import TestClient
from app.main import create_app
from auth_test_helpers import auth_headers


class DemoTests(TestCase):
    def test_sample_month_is_explicit_isolated_and_non_overwriting(self):
        with TemporaryDirectory() as d,TestClient(create_app(Path(d)/'t.db')) as client:
            a=auth_headers(client,'alpha');b=auth_headers(client,'beta')
            self.assertEqual(client.post('/api/demo/2026-02').status_code,401)
            response=client.post('/api/demo/2026-02',headers=a)
            self.assertEqual(response.status_code,200,response.text)
            self.assertTrue(response.json()['fictional'])
            rows=client.get('/api/transactions/',headers=a).json()
            self.assertEqual(len(rows),response.json()['transactions'])
            self.assertTrue(all(row['note'].startswith('Sample ') for row in rows))
            self.assertEqual(client.post('/api/demo/2026-02',headers=a).status_code,409)
            self.assertEqual(client.get('/api/transactions/',headers=b).json(),[])
            self.assertEqual(client.post('/api/demo/2026-13',headers=b).status_code,422)

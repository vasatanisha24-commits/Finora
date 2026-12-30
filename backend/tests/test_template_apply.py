from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from fastapi.testclient import TestClient
from app.main import create_app
from auth_test_helpers import auth_headers


class TemplateApplicationTests(TestCase):
    def test_explicit_application_is_idempotent_per_date_and_owner_scoped(self):
        with TemporaryDirectory() as tmp,TestClient(create_app(Path(tmp)/'test.sqlite3')) as client:
            a,b=auth_headers(client,'apply-a'),auth_headers(client,'apply-b')
            template=client.post('/api/templates/',headers=a,json={'name':'Rent','direction':'expense','amount_minor':1234,'category':'Housing'}).json()
            path=f"/api/templates/{template['id']}/apply"
            body={'occurred_on':'2026-12-01'}
            self.assertEqual(client.post(path,headers=b,json=body).status_code,404)
            first=client.post(path,headers=a,json=body).json()
            second=client.post(path,headers=a,json=body).json()
            self.assertTrue(first['created']);self.assertFalse(second['created'])
            self.assertEqual(first['transaction_id'],second['transaction_id'])
            self.assertEqual(len(client.get('/api/transactions/',headers=a).json()),1)
            self.assertEqual(client.get('/api/transactions/',headers=b).json(),[])
            client.post(path,headers=a,json={'occurred_on':'2026-12-02'})
            self.assertEqual(len(client.get('/api/transactions/',headers=a).json()),2)

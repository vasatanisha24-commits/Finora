from auth_test_helpers import authorize
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest import TestCase
from fastapi.testclient import TestClient
from app.main import create_app


class TransactionTests(TestCase):
    def test_crud_and_validation(self):
        with TemporaryDirectory() as tmp, TestClient(create_app(Path(tmp) / 'test.sqlite3')) as client:
            authorize(client)
            payload = dict(direction='expense', amount_minor=1250, category='Food', occurred_on='2026-01-01', note='Tea')
            response = client.post('/api/transactions/', json=payload)
            self.assertEqual(response.status_code, 201, response.text)
            entry = response.json()
            self.assertEqual(entry['amount_minor'], 1250)
            path = f"/api/transactions/{entry['id']}"
            self.assertEqual(client.put(path, json=payload | {'amount_minor': 1800}).json()['amount_minor'], 1800)
            self.assertEqual(len(client.get('/api/transactions/?start=2026-01-01&end=2026-01-31').json()), 1)
            self.assertEqual(client.get('/api/transactions/?start=2026-02-01').json(), [])
            self.assertEqual(client.post('/api/transactions/', json=payload | {'amount_minor': 1.5}).status_code, 422)
            self.assertEqual(client.delete(path).status_code, 204)
            self.assertEqual(client.delete(path).status_code, 404)

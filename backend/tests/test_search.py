from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from fastapi.testclient import TestClient
from app.main import create_app
from auth_test_helpers import authorize


class SearchTests(TestCase):
    def test_search_and_filters_literal_substring(self):
        with TemporaryDirectory() as tmp,TestClient(create_app(Path(tmp)/'test.sqlite3')) as client:
            authorize(client)
            for direction,category,note in [('expense','Food','50% discount'),('expense','Transport','bus'),('income','Salary','payment')]:
                client.post('/api/transactions/',json=dict(direction=direction,amount_minor=100,category=category,occurred_on='2026-01-01',note=note))
            result=client.get('/api/transactions/',params={'q':'%','direction':'expense'}).json()
            self.assertEqual([r['note'] for r in result],['50% discount'])
            self.assertEqual(len(client.get('/api/transactions/',params={'direction':'expense','category':'Transport'}).json()),1)
            self.assertEqual(client.get('/api/transactions/',params={'direction':'invalid'}).status_code,422)

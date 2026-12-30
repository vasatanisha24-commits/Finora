from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from fastapi.testclient import TestClient
from app.main import create_app
from auth_test_helpers import auth_headers


class GoalEntryTests(TestCase):
    def test_progress_withdrawal_and_isolation(self):
        with TemporaryDirectory() as tmp,TestClient(create_app(Path(tmp)/'test.sqlite3')) as client:
            a,b=auth_headers(client,'entry-a'),auth_headers(client,'entry-b')
            goal=client.post('/api/goals/',headers=a,json={'name':'Demo','target_minor':10000}).json()
            path=f"/api/goals/{goal['id']}/entries"
            data={'direction':'add','amount_minor':4000,'recorded_on':'2026-12-01'}
            self.assertEqual(client.post(path,headers=b,json=data).status_code,404)
            self.assertEqual(client.get(path,headers=b).status_code,404)
            self.assertEqual(client.post(path,headers=a,json=data).json()['tracked_minor'],4000)
            self.assertEqual(client.post(path,headers=a,json=data|{'direction':'withdraw','amount_minor':5000}).status_code,409)
            self.assertEqual(client.post(path,headers=a,json=data|{'direction':'withdraw','amount_minor':1000}).json()['tracked_minor'],3000)
            self.assertEqual(client.get('/api/goals/',headers=a).json()[0]['tracked_minor'],3000)
            self.assertEqual(len(client.get(path,headers=a).json()),2)
            # Progress is manually recorded, not a financial-ledger transaction.
            self.assertEqual(client.get('/api/transactions/',headers=a).json(),[])

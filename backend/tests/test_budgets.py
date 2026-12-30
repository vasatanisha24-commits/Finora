from auth_test_helpers import authorize
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest import TestCase
from fastapi.testclient import TestClient
from app.main import create_app


class BudgetTests(TestCase):
    def test_budget_persists_and_reports_actual_spending(self):
        with TemporaryDirectory() as tmp, TestClient(create_app(Path(tmp) / 'test.sqlite3')) as client:
            authorize(client)
            path = '/api/budgets/2026-01/Food'
            self.assertEqual(client.put(path,json={'amount_minor':5000}).status_code,200)
            client.post('/api/transactions/',json=dict(direction='expense',amount_minor=6000,category='Food',occurred_on='2026-01-01'))
            self.assertEqual(client.get('/api/budgets/2026-01').json(),[{'category':'Food','amount_minor':5000,'spent_minor':6000}])
            self.assertEqual(client.get('/api/budgets/2026-02').json(),[])
            self.assertEqual(client.put(path,json={'amount_minor':12000}).status_code,200)
            self.assertEqual(client.put('/api/budgets/2026-01/Salary',json={'amount_minor':123}).status_code,422)
            self.assertEqual(client.delete(path).status_code,204)

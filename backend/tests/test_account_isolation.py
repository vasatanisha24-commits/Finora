from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from fastapi.testclient import TestClient
from app.main import create_app
from auth_test_helpers import auth_headers


class AccountIsolationTests(TestCase):
    def test_all_financial_routes_are_isolated(self):
        with TemporaryDirectory() as tmp,TestClient(create_app(Path(tmp)/'test.sqlite3')) as client:
            a,b=auth_headers(client,'first-user'),auth_headers(client,'second-user')
            data=dict(direction='expense',amount_minor=1250,category='Food',occurred_on='2026-01-01',note='Private A')
            for path in ('/api/transactions/','/api/reports/2026-01','/api/budgets/2026-01','/api/export/2026-01.csv'):
                self.assertEqual(client.get(path).status_code,401,path)
            row=client.post('/api/transactions/',headers=a,json=data).json()
            client.post('/api/transactions/',headers=b,json=data|{'amount_minor':999,'note':'Private B'})
            self.assertEqual([r['note'] for r in client.get('/api/transactions/',headers=a).json()],['Private A'])
            self.assertEqual(client.put(f"/api/transactions/{row['id']}",headers=b,json=data).status_code,404)
            self.assertEqual(client.delete(f"/api/transactions/{row['id']}",headers=b).status_code,404)
            self.assertEqual(client.get('/api/reports/2026-01',headers=a).json()['expense_minor'],1250)
            path='/api/budgets/2026-01/Food'
            client.put(path,headers=a,json={'amount_minor':2000})
            client.put(path,headers=b,json={'amount_minor':3000})
            self.assertEqual(client.get('/api/budgets/2026-01',headers=a).json(),[
                {'category':'Food','amount_minor':2000,'spent_minor':1250}])
            exported=client.get('/api/export/2026-01.csv',headers=b).text
            self.assertIn('Private B',exported);self.assertNotIn('Private A',exported)

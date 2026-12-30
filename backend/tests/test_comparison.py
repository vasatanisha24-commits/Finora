from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from fastapi.testclient import TestClient
from app.main import create_app
from auth_test_helpers import authorize


class ComparisonTests(TestCase):
    def test_january_compares_previous_year(self):
        with TemporaryDirectory() as tmp,TestClient(create_app(Path(tmp)/'test.sqlite3')) as client:
            authorize(client)
            for date,amount in [('2025-12-31',100),('2026-01-01',300)]:
                client.post('/api/transactions/',json=dict(direction='expense',amount_minor=amount,category='Food',occurred_on=date))
            result=client.get('/api/reports/2026-01/comparison').json()
            self.assertEqual(result['previous_month'],'2025-12')
            self.assertEqual(result['delta']['expense_minor'],200)
            self.assertEqual(result['delta']['net_minor'],-200)

from auth_test_helpers import authorize
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest import TestCase
from fastapi.testclient import TestClient
from app.main import create_app


class ReportTests(TestCase):
    def test_monthly_totals_and_calendar(self):
        with TemporaryDirectory() as tmp, TestClient(create_app(Path(tmp) / 'test.sqlite3')) as client:
            authorize(client)
            for direction, amount, category, day in [('income',10000,'Salary','2024-02-01'),
                ('expense',1500,'Food','2024-02-29'), ('expense',999,'Transport','2024-03-01')]:
                self.assertEqual(client.post('/api/transactions/', json=dict(direction=direction,amount_minor=amount,category=category,occurred_on=day)).status_code,201)
            report = client.get('/api/reports/2024-02').json()
            self.assertEqual((report['income_minor'],report['expense_minor'],report['net_minor']), (10000,1500,8500))
            self.assertEqual(report['end'],'2024-02-29')
            self.assertEqual(report['categories'],[{'category':'Food','amount_minor':1500}])
            self.assertEqual(client.get('/api/reports/2024-13').status_code,422)
            self.assertEqual(client.get('/api/reports/2024-04').json()['net_minor'],0)

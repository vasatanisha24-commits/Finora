from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from fastapi.testclient import TestClient
from app.main import create_app
from auth_test_helpers import auth_headers


class TrendTests(TestCase):
    def test_calendar_window_empty_month_and_account_scope(self):
        with TemporaryDirectory() as tmp,TestClient(create_app(Path(tmp)/'test.sqlite3')) as client:
            a,b=auth_headers(client,'trend-a'),auth_headers(client,'trend-b')
            for header,day,amount in [(a,'2025-12-01',100),(a,'2026-02-01',300),(b,'2026-01-01',900)]:
                client.post('/api/transactions/',headers=header,json={'direction':'expense','category':'Food','amount_minor':amount,'occurred_on':day})
            response=client.get('/api/reports/2026-02/trend?months=3',headers=a)
            self.assertEqual(response.status_code,200,response.text)
            rows=response.json()['months']
            self.assertEqual([r['month'] for r in rows],['2025-12','2026-01','2026-02'])
            self.assertEqual([r['expense_minor'] for r in rows],[100,0,300])
            self.assertEqual(rows[1]['transaction_count'],0)
            self.assertEqual(client.get('/api/reports/2026-02/trend?months=13',headers=a).status_code,422)

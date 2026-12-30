from auth_test_helpers import authorize
import csv
import io
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest import TestCase
from fastapi.testclient import TestClient
from app.main import create_app


class ExportTests(TestCase):
    def test_csv_month_and_formula_protection(self):
        with TemporaryDirectory() as tmp, TestClient(create_app(Path(tmp) / 'test.sqlite3')) as client:
            authorize(client)
            for day, note in [('2026-01-01','=1+1'),('2026-02-01','Other month')]:
                client.post('/api/transactions/',json=dict(direction='expense',amount_minor=1234,category='Food',occurred_on=day,note=note))
            res = client.get('/api/export/2026-01.csv')
            self.assertEqual(res.status_code,200)
            rows = list(csv.reader(io.StringIO(res.text)))
            self.assertEqual(len(rows),2)
            self.assertEqual(rows[1],['2026-01-01','expense','Food','12.34',"'=1+1"])

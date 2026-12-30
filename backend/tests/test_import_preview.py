from unittest import TestCase
from pathlib import Path
from tempfile import TemporaryDirectory
from fastapi.testclient import TestClient
from app.main import create_app
from auth_test_helpers import auth_headers

CSV='date,direction,category,amount_inr,note\n2026-12-01,expense,Food,12.34,lunch\n'


class ImportPreviewTests(TestCase):
    def test_preview_requires_session_and_does_not_write(self):
        with TemporaryDirectory() as d,TestClient(create_app(Path(d)/'t.db')) as client:
            self.assertEqual(client.post('/api/import/preview',json={'text':CSV}).status_code,401)
            headers=auth_headers(client,'importer')
            preview=client.post('/api/import/preview',headers=headers,json={'text':CSV})
            self.assertEqual(preview.status_code,200,preview.text)
            self.assertEqual(preview.json()['expense_minor'],1234)
            self.assertEqual(preview.json()['count'],1)
            self.assertEqual(client.get('/api/transactions/',headers=headers).json(),[])
            self.assertEqual(client.post('/api/import/preview',headers=headers,json={'text':CSV.replace('12.34','oops')}).status_code,422)

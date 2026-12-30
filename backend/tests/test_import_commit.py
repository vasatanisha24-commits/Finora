from unittest import TestCase
from pathlib import Path
from tempfile import TemporaryDirectory
from fastapi.testclient import TestClient
from app.main import create_app
from auth_test_helpers import auth_headers
from test_import_preview import CSV


class ImportCommitTests(TestCase):
    def test_exact_batch_idempotency_and_isolation(self):
        with TemporaryDirectory() as d,TestClient(create_app(Path(d)/'t.db')) as client:
            a=auth_headers(client,'alpha');b=auth_headers(client,'beta')
            digest=client.post('/api/import/preview',headers=a,json={'text':CSV}).json()['digest']
            body={'text':CSV,'digest':digest}
            self.assertEqual(client.post('/api/import/commit',headers=a,json={**body,'digest':'0'*64}).status_code,409)
            self.assertEqual(client.get('/api/transactions/',headers=a).json(),[])
            self.assertEqual(client.post('/api/import/commit',headers=a,json=body).json(),{'imported_count':1,'already_imported':False})
            self.assertEqual(client.post('/api/import/commit',headers=a,json=body).json(),{'imported_count':1,'already_imported':True})
            self.assertEqual(len(client.get('/api/transactions/',headers=a).json()),1)
            self.assertEqual(client.get('/api/transactions/',headers=b).json(),[])
            self.assertEqual(client.post('/api/import/commit',headers=b,json=body).json(),{'imported_count':1,'already_imported':False})

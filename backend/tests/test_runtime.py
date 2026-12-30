from unittest import TestCase
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path
from fastapi.testclient import TestClient
from app.runtime import frontend_origins
from app.main import create_app


class RuntimeTests(TestCase):
    def test_explicit_origins(self):
        self.assertEqual(frontend_origins('https://finora.example, https://finora.example'),['https://finora.example'])
        self.assertEqual(frontend_origins(''),[])
        for invalid in ('*','https://example.com/path','https://user@example.com','ftp://example.com','https://example.com:99999'):
            with self.assertRaises(ValueError):frontend_origins(invalid)

    def test_cors(self):
        with patch.dict('os.environ',{'FINORA_FRONTEND_ORIGINS':'https://finora.example'}),TemporaryDirectory() as d,TestClient(create_app(Path(d)/'a.db')) as client:
            self.assertEqual(client.get('/health',headers={'Origin':'https://finora.example'}).headers['access-control-allow-origin'],'https://finora.example')
            self.assertNotIn('access-control-allow-origin',client.get('/health',headers={'Origin':'https://other.example'}).headers)

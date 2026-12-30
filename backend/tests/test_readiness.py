from unittest import TestCase
from unittest.mock import patch
from pathlib import Path
from tempfile import TemporaryDirectory
import sqlite3
from fastapi.testclient import TestClient
from app.main import create_app


class ReadinessTests(TestCase):
    def test_readiness_and_unavailable_database(self):
        with TemporaryDirectory() as d,TestClient(create_app(Path(d)/'t.db')) as client:
            self.assertEqual(client.get('/ready').json(),{'status':'ready'})
            with patch('app.readiness.connect',side_effect=sqlite3.OperationalError('private path')):
                r=client.get('/ready')
                self.assertEqual(r.status_code,503)
                self.assertEqual(r.json(),{'status':'not_ready'})
                self.assertNotIn('private path',r.text)
                self.assertEqual(client.get('/health').status_code,200)

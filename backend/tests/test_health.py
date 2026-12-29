from unittest import TestCase
from fastapi.testclient import TestClient
from app.main import create_app


class HealthTests(TestCase):
    def test_health(self):
        # Use a temporary DB once persistence is installed.
        from tempfile import TemporaryDirectory
        from pathlib import Path
        with TemporaryDirectory() as temp, TestClient(create_app(Path(temp) / 'test.sqlite3')) as client:
            self.assertEqual(client.get('/health').json(), {'service': 'finora', 'status': 'healthy'})

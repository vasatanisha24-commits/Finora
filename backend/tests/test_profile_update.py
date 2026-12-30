from unittest import TestCase
from tempfile import TemporaryDirectory
from pathlib import Path
from fastapi.testclient import TestClient
from app.main import create_app
from auth_test_helpers import auth_headers


class ProfileUpdateTests(TestCase):
    def test_update_current_account(self):
        with TemporaryDirectory() as d,TestClient(create_app(Path(d)/'a.db')) as client:
            a=auth_headers(client,'alpha');b=auth_headers(client,'beta')
            self.assertEqual(client.put('/api/account/profile',json={'display_name':'changed'}).status_code,401)
            self.assertEqual(client.put('/api/account/profile',headers=a,json={'display_name':'  '}).status_code,422)
            r=client.put('/api/account/profile',headers=a,json={'display_name':' Updated ','id':2})
            self.assertEqual(r.status_code,200,r.text);self.assertEqual(r.json()['display_name'],'Updated')
            self.assertEqual(client.get('/api/account/me',headers=b).json()['display_name'],'Test')
            self.assertEqual(client.get('/api/account/me',headers=a).json()['display_name'],'Updated')

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from fastapi.testclient import TestClient
from app.main import create_app


class AccountApiTests(TestCase):
    def test_account_profile_authentication_and_logout(self):
        with TemporaryDirectory() as tmp,TestClient(create_app(Path(tmp)/'test.sqlite3')) as client:
            user={'username':'demo-user','display_name':'Demo','password':'test-password-1234'}
            register=client.post('/api/account/register',json=user)
            self.assertEqual(register.status_code,201,register.text)
            self.assertNotIn('password_hash',register.json())
            self.assertEqual(client.post('/api/account/register',json=user).status_code,409)
            self.assertEqual(client.get('/api/account/me').status_code,401)
            self.assertEqual(client.post('/api/account/login',json={'username':user['username'],'password':'incorrect'}).status_code,401)
            login=client.post('/api/account/login',json=user)
            self.assertEqual(login.status_code,200,login.text)
            headers={'Authorization':'Bearer '+login.json()['access_token']}
            self.assertEqual(client.get('/api/account/me',headers=headers).json()['username'],'demo-user')
            self.assertEqual(client.post('/api/account/logout',headers=headers).status_code,204)
            self.assertEqual(client.get('/api/account/me',headers=headers).status_code,401)

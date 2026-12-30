from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from fastapi.testclient import TestClient
from app.main import create_app
from auth_test_helpers import auth_headers


class TemplateTests(TestCase):
    def test_template_crud_owner_scope_and_no_automatic_transactions(self):
        with TemporaryDirectory() as tmp,TestClient(create_app(Path(tmp)/'test.sqlite3')) as client:
            a,b=auth_headers(client,'template-a'),auth_headers(client,'template-b')
            data={'name':'Rent','direction':'expense','amount_minor':500000,'category':'Housing'}
            response=client.post('/api/templates/',headers=a,json=data)
            self.assertEqual(response.status_code,201,response.text)
            path='/api/templates/'+str(response.json()['id'])
            self.assertEqual(client.get('/api/templates/',headers=b).json(),[])
            self.assertEqual(client.put(path,headers=b,json=data).status_code,404)
            self.assertEqual(client.delete(path,headers=b).status_code,404)
            self.assertEqual(client.get('/api/transactions/',headers=a).json(),[])
            self.assertEqual(client.put(path,headers=a,json=data|{'amount_minor':600000}).json()['amount_minor'],600000)
            self.assertEqual(client.delete(path,headers=a).status_code,204)

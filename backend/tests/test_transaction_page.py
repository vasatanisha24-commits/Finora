from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from fastapi.testclient import TestClient
from app.main import create_app
from auth_test_helpers import auth_headers


class TransactionPageTests(TestCase):
    def test_same_date_keyset_filters_and_owner_scope(self):
        with TemporaryDirectory() as d,TestClient(create_app(Path(d)/'t.db')) as client:
            a=auth_headers(client,'alpha');b=auth_headers(client,'beta')
            payload={'direction':'expense','amount_minor':1234,'category':'Food','occurred_on':'2026-12-02','note':'sample'}
            ids=[]
            for n in range(5):
                r=client.post('/api/transactions/',headers=a,json=payload)
                self.assertEqual(r.status_code,201,r.text);ids.append(r.json()['id'])
            client.post('/api/transactions/',headers=b,json=payload)
            client.post('/api/transactions/',headers=a,json={**payload,'category':'Housing','note':'other'})
            path='/api/transactions/page'
            params={'limit':2,'start':'2026-12-01','end':'2026-12-31','category':'Food','q':'sample'}
            got=[]
            while True:
                r=client.get(path,headers=a,params=params)
                self.assertEqual(r.status_code,200,r.text);page=r.json()
                got.extend(row['id'] for row in page['rows'])
                if not page['next_cursor']:break
                params.update(page['next_cursor'])
                self.assertLessEqual(len(got),5)
            self.assertEqual(got,ids[::-1])
            self.assertEqual(len(client.get(path,headers=b).json()['rows']),1)
            self.assertEqual(client.get(path,headers=a,params={'before_id':1}).status_code,422)
            self.assertEqual(client.get(path,headers=a,params={'limit':101}).status_code,422)
            self.assertEqual(client.get(path).status_code,401)

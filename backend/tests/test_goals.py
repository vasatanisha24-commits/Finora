from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from fastapi.testclient import TestClient
from app.main import create_app
from auth_test_helpers import auth_headers


class GoalTests(TestCase):
    def test_crud_and_isolation(self):
        with TemporaryDirectory() as tmp,TestClient(create_app(Path(tmp)/'test.sqlite3')) as client:
            a,b=auth_headers(client,'goal-a'),auth_headers(client,'goal-b')
            data={'name':'Laptop','target_minor':100000,'due_on':'2026-12-31'}
            self.assertEqual(client.get('/api/goals/').status_code,401)
            r=client.post('/api/goals/',headers=a,json=data)
            self.assertEqual(r.status_code,201,r.text)
            goal=r.json();path='/api/goals/'+str(goal['id'])
            self.assertEqual(client.get('/api/goals/',headers=b).json(),[])
            self.assertEqual(client.put(path,headers=b,json=data).status_code,404)
            self.assertEqual(client.delete(path,headers=b).status_code,404)
            self.assertEqual(client.put(path,headers=a,json=data|{'target_minor':200000}).json()['target_minor'],200000)
            self.assertEqual(client.post('/api/goals/',headers=a,json=data|{'target_minor':1.5}).status_code,422)
            self.assertEqual(client.delete(path,headers=a).status_code,204)

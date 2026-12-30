def auth_headers(client,username='test-user'):
    data={'username':username,'display_name':'Test','password':'a-test-password-123'}
    registration=client.post('/api/account/register',json=data)
    assert registration.status_code==201,registration.text
    login=client.post('/api/account/login',json=data)
    assert login.status_code==200,login.text
    return {'Authorization':'Bearer '+login.json()['access_token']}


def authorize(client):
    client.headers.update(auth_headers(client))

def test_register_login_and_pending_restriction(client,admin_headers):
    r=client.post('/api/auth/register',json={'username':'newstaff','password':'StaffPassword123'})
    assert r.status_code==201 and r.json()['status']=='pending'
    assert client.post('/api/auth/login',json={'username':'newstaff','password':'StaffPassword123'}).status_code==403
    assert client.get('/api/food').status_code==401
    users=client.get('/api/users/pending',headers=admin_headers).json()
    uid=next(u['id'] for u in users if u['username']=='newstaff')
    assert client.put(f'/api/users/{uid}/approve',headers=admin_headers).status_code==200
    login=client.post('/api/auth/login',json={'username':'newstaff','password':'StaffPassword123'})
    assert login.status_code==200
    assert client.get('/api/auth/me',headers={'Authorization':'Bearer '+login.json()['access_token']}).json()['role']=='staff'

def test_duplicate_and_invalid_credentials(client):
    body={'username':'dupuser','password':'LongPassword123'}
    assert client.post('/api/auth/register',json=body).status_code==201
    assert client.post('/api/auth/register',json=body).status_code==409
    assert client.post('/api/auth/login',json={'username':'unknown','password':'WrongPassword123'}).status_code==401
    assert client.post('/api/auth/register',json={'username':'bad','password':'short'}).status_code==422

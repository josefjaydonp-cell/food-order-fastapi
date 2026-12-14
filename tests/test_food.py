def test_food_requires_login_and_staff_cannot_manage(client,admin_headers):
    assert client.get('/api/food').status_code==401
    created=client.post('/api/food',headers=admin_headers,json={'name':'Test Noodles','description':'A test dish','price':99,'category':'Noodles','image':'','available':True})
    assert created.status_code==201
    assert client.post('/api/auth/register',json={'username':'staffer','password':'StaffPassword123'}).status_code==201
    client.put('/api/users/2/approve',headers=admin_headers)
    login=client.post('/api/auth/login',json={'username':'staffer','password':'StaffPassword123'}).json()
    headers={'Authorization':'Bearer '+login['access_token']}
    assert any(f['name']=='Test Noodles' for f in client.get('/api/food',headers=headers).json())
    assert client.post('/api/food',headers=headers,json={'name':'Forbidden Dish','price':1}).status_code==403

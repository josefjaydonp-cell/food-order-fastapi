def test_admin_only_and_order_status_safeguards(client,admin_headers):
    assert client.get('/api/admin/dashboard',headers=admin_headers).status_code==200
    assert client.get('/api/users').status_code==401
    client.post('/api/auth/register',json={'username':'staffadmin','password':'StaffPassword123'})
    client.put('/api/users/2/approve',headers=admin_headers)
    staff=client.post('/api/auth/login',json={'username':'staffadmin','password':'StaffPassword123'}).json()['access_token']
    assert client.get('/api/admin/dashboard',headers={'Authorization':'Bearer '+staff}).status_code==403
    item=client.post('/api/food',headers=admin_headers,json={'name':'Status Test Dish','description':'','price':12,'category':'Test','image':'','available':True}).json()
    order=client.post('/api/orders',headers={'Authorization':'Bearer '+staff},json={'items':[{'food_id':item['id'],'quantity':1}]}).json()
    assert client.put(f"/api/orders/{order['id']}/status",headers=admin_headers,json={'status':'Completed'}).status_code==200
    assert client.put(f"/api/orders/{order['id']}/status",headers=admin_headers,json={'status':'Preparing'}).status_code==409
    assert client.delete(f"/api/orders/{order['id']}",headers=admin_headers).status_code==409

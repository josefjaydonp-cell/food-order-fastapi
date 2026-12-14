def test_backend_pricing_history_and_staff_isolation(client,admin_headers):
    created=client.post('/api/food',headers=admin_headers,json={'name':'Order Dish','description':'','price':22,'category':'Test','image':'','available':True}).json()
    client.post('/api/auth/register',json={'username':'buyerone','password':'BuyerPassword123'})
    client.put('/api/users/2/approve',headers=admin_headers)
    buyer=client.post('/api/auth/login',json={'username':'buyerone','password':'BuyerPassword123'}).json()['access_token']
    bh={'Authorization':'Bearer '+buyer}
    order=client.post('/api/orders',headers=bh,json={'items':[{'food_id':created['id'],'quantity':3}]})
    assert order.status_code==201 and order.json()['total_amount']==66
    assert client.get('/api/orders',headers=bh).json()[0]['items'][0]['quantity']==3
    client.post('/api/auth/register',json={'username':'buyertwo','password':'BuyerPassword123'})
    client.put('/api/users/3/approve',headers=admin_headers)
    second=client.post('/api/auth/login',json={'username':'buyertwo','password':'BuyerPassword123'}).json()['access_token']
    assert client.get('/api/orders',headers={'Authorization':'Bearer '+second}).json()==[]
    assert client.post('/api/orders',headers=bh,json={'items':[{'food_id':99999,'quantity':1}]}).status_code==400

import json

def test_register_success(client):
    payload = {
        "name": "Test User",
        "email": "test@example.com",
        "password": "Password123",
        "phone": "9999999999"
    }
    response = client.post('/api/auth/register', 
                           data=json.dumps(payload),
                           content_type='application/json')
    
    assert response.status_code == 201
    data = response.get_json()
    assert data['success'] is True
    assert 'access_token' in data['data']

def test_login_success(client):
    # First Register
    client.post('/api/auth/register', 
                data=json.dumps({"name": "Login User", "email": "login@example.com", "password": "Password123"}),
                content_type='application/json')
    
    # Then Login
    payload = {
        "email": "login@example.com",
        "password": "Password123"
    }
    response = client.post('/api/auth/login', 
                           data=json.dumps(payload),
                           content_type='application/json')
    
    assert response.status_code == 200
    data = response.get_json()
    assert data['success'] is True
    assert 'access_token' in data['data']

def test_login_fail(client):
    payload = {
        "email": "wrong@example.com",
        "password": "wrong"
    }
    response = client.post('/api/auth/login', 
                           data=json.dumps(payload),
                           content_type='application/json')
    
    assert response.status_code == 401

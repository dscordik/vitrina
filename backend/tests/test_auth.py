def test_register_success(client):
    response = client.post("/api/auth/register", json={
        "email": "new@example.com",
        "password": "Test12345678",
        "first_name": "New"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "new@example.com"
    assert "id" in data

def test_register_duplicate_email(client, test_user):
    response = client.post("/api/auth/register", json={
        "email": "test@example.com",
        "password": "Test12345678"
    })
    assert response.status_code == 409

def test_register_invalid_email(client):
    response = client.post("/api/auth/register", json={
        "email": "invalid-email",
        "password": "Test12345678"
    })
    assert response.status_code == 422

def test_register_short_password(client):
    response = client.post("/api/auth/register", json={
        "email": "short@example.com",
        "password": "123"
    })
    assert response.status_code == 422

def test_login_success(client, test_user):
    response = client.post("/api/auth/login", json={
        "email": "test@example.com",
        "password": "Test12345678"
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

def test_login_wrong_password(client, test_user):
    response = client.post("/api/auth/login", json={
        "email": "test@example.com",
        "password": "WrongPassword123"
    })
    assert response.status_code == 401
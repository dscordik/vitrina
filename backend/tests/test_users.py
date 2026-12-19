def test_get_me_unauthorized(client):
    response = client.get("/api/users/me")
    assert response.status_code == 401

def test_get_me_authorized(client, auth_headers):
    response = client.get("/api/users/me", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "test@example.com"
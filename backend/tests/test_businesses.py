def test_create_business_success(client, auth_headers):
    response = client.post("/api/businesses", json={
        "name": "Test Business",
        "slug": "test-business"
    }, headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["slug"] == "test-business"


def test_create_business_invalid_slug(client, auth_headers):
    response = client.post("/api/businesses", json={
        "name": "Bad Slug",
        "slug": "Bad Slug!"
    }, headers=auth_headers)
    assert response.status_code == 422


def test_create_business_reserved_slug(client, auth_headers):
    response = client.post("/api/businesses", json={
        "name": "Admin",
        "slug": "admin"
    }, headers=auth_headers)
    assert response.status_code == 422


def test_create_business_duplicate_slug(client, auth_headers):
    client.post("/api/businesses", json={"name": "B1", "slug": "unique-slug"}, headers=auth_headers)
    response = client.post("/api/businesses", json={"name": "B2", "slug": "unique-slug"}, headers=auth_headers)
    assert response.status_code == 409


def test_get_businesses(client, auth_headers):
    create_res = client.post("/api/businesses", json={"name": "B1", "slug": "b1-test"}, headers=auth_headers)
    assert create_res.status_code == 200, f"POST failed: {create_res.json()}"
    response = client.get("/api/businesses", headers=auth_headers)
    assert response.status_code == 200
    assert len(response.json()) >= 1


def test_get_business_by_id(client, auth_headers):
    create_res = client.post("/api/businesses", json={"name": "B1", "slug": "b1-id"}, headers=auth_headers)
    business_id = create_res.json()["id"]

    response = client.get(f"/api/businesses/{business_id}", headers=auth_headers)
    assert response.status_code == 200


def test_update_business(client, auth_headers):
    create_res = client.post("/api/businesses", json={"name": "Old Name", "slug": "upd-biz"}, headers=auth_headers)
    business_id = create_res.json()["id"]

    response = client.patch(f"/api/businesses/{business_id}", json={"name": "New Name"}, headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["name"] == "New Name"


def test_delete_business(client, auth_headers):
    create_res = client.post("/api/businesses", json={"name": "To Delete", "slug": "del-biz"}, headers=auth_headers)
    business_id = create_res.json()["id"]

    response = client.delete(f"/api/businesses/{business_id}", headers=auth_headers)
    assert response.status_code == 204


def test_business_limit(client, auth_headers):
    # Создаём 5 бизнесов (если лимит 5)
    for i in range(5):
        client.post("/api/businesses", json={"name": f"B{i}", "slug": f"limit-biz-{i}"}, headers=auth_headers)

    # 6-й должен упасть
    response = client.post("/api/businesses", json={"name": "B6", "slug": "limit-biz-6"}, headers=auth_headers)
    assert response.status_code == 403
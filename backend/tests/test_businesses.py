from app.config import settings


def test_create_business(client, auth):
    headers = auth('a@test.dev')
    response = client.post('/api/businesses', json={'name': '  Барбершоп  ', 'slug': 'barbershop'}, headers=headers)
    assert response.status_code == 201
    body = response.json()
    assert body['name'] == 'Барбершоп'
    assert body['slug'] == 'barbershop'


def test_slug_is_normalized_to_lowercase(client, auth):
    headers = auth('a@test.dev')
    response = client.post('/api/businesses', json={'name': 'X', 'slug': '  BarberShop '}, headers=headers)
    assert response.status_code == 201
    assert response.json()['slug'] == 'barbershop'


def test_taken_slug_is_409_even_for_another_user(client, auth, make_business):
    make_business(auth('a@test.dev'), slug='barbershop')
    response = client.post(
        '/api/businesses', json={'name': 'Другой', 'slug': 'BARBERSHOP'}, headers=auth('b@test.dev')
    )
    assert response.status_code == 409


def test_reserved_and_invalid_slugs_are_422(client, auth):
    headers = auth('a@test.dev')
    for slug in ['admin', 'ab', 'bar--ber', 'барбер', '-bad']:
        response = client.post('/api/businesses', json={'name': 'X', 'slug': slug}, headers=headers)
        assert response.status_code == 422, slug


def test_empty_name_is_422(client, auth):
    response = client.post('/api/businesses', json={'name': '   ', 'slug': 'valid-slug'}, headers=auth('a@test.dev'))
    assert response.status_code == 422


def test_list_returns_only_my_businesses_newest_first(client, auth, make_business):
    a = auth('a@test.dev')
    b = auth('b@test.dev')
    make_business(a, 'Первый', 'first-one')
    make_business(a, 'Второй', 'second-one')
    make_business(b, 'Чужой', 'foreign-one')
    items = client.get('/api/businesses', headers=a).json()
    assert [item['slug'] for item in items] == ['second-one', 'first-one']


def test_rename_business_keeps_slug(client, auth, make_business):
    headers = auth('a@test.dev')
    business = make_business(headers, 'Старое', 'my-shop')
    response = client.patch(f"/api/businesses/{business['id']}", json={'name': 'Новое'}, headers=headers)
    assert response.status_code == 200
    assert response.json()['name'] == 'Новое'
    assert response.json()['slug'] == 'my-shop'


def test_rename_to_empty_is_422(client, auth, make_business):
    headers = auth('a@test.dev')
    business = make_business(headers)
    response = client.patch(f"/api/businesses/{business['id']}", json={'name': ' '}, headers=headers)
    assert response.status_code == 422


def test_delete_business(client, auth, make_business):
    headers = auth('a@test.dev')
    business = make_business(headers)
    assert client.delete(f"/api/businesses/{business['id']}", headers=headers).status_code == 204
    assert client.get(f"/api/businesses/{business['id']}", headers=headers).status_code == 404


def test_slug_is_free_again_after_delete(client, auth, make_business):
    headers = auth('a@test.dev')
    business = make_business(headers, slug='barbershop')
    client.delete(f"/api/businesses/{business['id']}", headers=headers)
    make_business(auth('b@test.dev'), slug='barbershop')


def test_business_limit(client, auth, make_business, monkeypatch):
    monkeypatch.setattr(settings, 'MAX_BUSINESSES_PER_USER', 2)
    headers = auth('a@test.dev')
    make_business(headers, 'Один', 'one-shop')
    make_business(headers, 'Два', 'two-shop')
    response = client.post('/api/businesses', json={'name': 'Три', 'slug': 'three-shop'}, headers=headers)
    assert response.status_code == 403
import pytest


def test_foreign_business_is_404_for_every_operation(client, auth, make_business):
    owner = auth('owner@test.dev')
    stranger = auth('stranger@test.dev')
    business = make_business(owner)
    url = f"/api/businesses/{business['id']}"
    assert client.get(url, headers=stranger).status_code == 404
    assert client.patch(url, json={'name': 'Взлом'}, headers=stranger).status_code == 404
    assert client.delete(url, headers=stranger).status_code == 404
    # владельцу ничего не сломалось
    assert client.get(url, headers=owner).json()['name'] == business['name']


def test_stranger_does_not_see_foreign_business_in_list(client, auth, make_business):
    make_business(auth('owner@test.dev'))
    assert client.get('/api/businesses', headers=auth('stranger@test.dev')).json() == []


def test_missing_and_foreign_business_are_indistinguishable(client, auth, make_business):
    owner = auth('owner@test.dev')
    stranger = auth('stranger@test.dev')
    business = make_business(owner)
    foreign = client.get(f"/api/businesses/{business['id']}", headers=stranger)
    missing = client.get('/api/businesses/99999', headers=stranger)
    assert foreign.status_code == missing.status_code == 404
    assert foreign.json() == missing.json()


@pytest.mark.parametrize('method,url', [
    ('get', '/api/me'),
    ('get', '/api/businesses'),
    ('post', '/api/businesses'),
    ('get', '/api/businesses/1'),
    ('patch', '/api/businesses/1'),
    ('delete', '/api/businesses/1'),
])
def test_endpoints_require_authorization(client, method, url):
    response = getattr(client, method)(url)
    assert response.status_code == 401
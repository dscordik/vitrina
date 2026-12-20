def register(client, email='a@test.dev', password='password123', **extra):
    return client.post('/api/auth/register', json={'email': email, 'password': password, **extra})


def test_register_returns_user_without_password(client):
    response = register(client, first_name='Анна')
    assert response.status_code == 201
    body = response.json()
    assert body['email'] == 'a@test.dev'
    assert body['first_name'] == 'Анна'
    assert 'password' not in body and 'hashed_password' not in body


def test_register_duplicate_email_is_409(client):
    assert register(client).status_code == 201
    assert register(client).status_code == 409


def test_register_email_is_case_insensitive(client):
    assert register(client, email='A@Test.dev').status_code == 201
    assert register(client, email='a@test.dev').status_code == 409


def test_register_short_password_is_422(client):
    assert register(client, password='short').status_code == 422


def test_register_password_over_72_bytes_is_422(client):
    assert register(client, password='я' * 40).status_code == 422  # 80 байт


def test_login_returns_token(client):
    register(client)
    response = client.post('/api/auth/login', json={'email': 'a@test.dev', 'password': 'password123'})
    assert response.status_code == 200
    assert response.json()['token_type'] == 'bearer'
    assert response.json()['access_token']


def test_login_wrong_password_and_unknown_email_look_the_same(client):
    register(client)
    wrong_password = client.post('/api/auth/login', json={'email': 'a@test.dev', 'password': 'nope-nope'})
    unknown_email = client.post('/api/auth/login', json={'email': 'x@test.dev', 'password': 'password123'})
    assert wrong_password.status_code == 401
    assert unknown_email.status_code == 401
    assert wrong_password.json() == unknown_email.json()


def test_me_requires_token(client):
    assert client.get('/api/me').status_code == 401


def test_me_rejects_garbage_token(client):
    response = client.get('/api/me', headers={'Authorization': 'Bearer not-a-token'})
    assert response.status_code == 401


def test_me_returns_current_user(client, auth):
    headers = auth('a@test.dev', first_name='Анна')
    response = client.get('/api/me', headers=headers)
    assert response.status_code == 200
    assert response.json()['email'] == 'a@test.dev'


def test_token_of_deleted_user_is_rejected(client, auth, db_session):
    from app.models import User
    headers = auth('a@test.dev')
    db_session.query(User).delete()
    db_session.commit()
    assert client.get('/api/me', headers=headers).status_code == 401
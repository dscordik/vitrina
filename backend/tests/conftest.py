import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base
from app.deps import get_db

test_engine = create_engine(
    'sqlite://',
    connect_args={'check_same_thread': False},
    poolclass=StaticPool,
)
TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


@pytest.fixture
def db_session():
    Base.metadata.create_all(bind=test_engine)
    session = TestSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=test_engine)


@pytest.fixture
def client(db_session):
    def override_get_db():
        yield db_session
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def auth(client):
    """auth('a@test.dev') регистрирует пользователя, входит и возвращает заголовки с токеном."""
    def _auth(email: str, password: str = 'password123', first_name: str | None = None) -> dict:
        response = client.post(
            '/api/auth/register',
            json={'email': email, 'password': password, 'first_name': first_name},
        )
        assert response.status_code == 201, response.text
        response = client.post('/api/auth/login', json={'email': email, 'password': password})
        assert response.status_code == 200, response.text
        return {'Authorization': f"Bearer {response.json()['access_token']}"}
    return _auth


@pytest.fixture
def make_business(client):
    """make_business(headers, 'Название', 'slug') создаёт бизнес и возвращает его JSON."""
    def _make(headers: dict, name: str = 'Барбершоп', slug: str = 'barbershop') -> dict:
        response = client.post('/api/businesses', json={'name': name, 'slug': slug}, headers=headers)
        assert response.status_code == 201, response.text
        return response.json()
    return _make
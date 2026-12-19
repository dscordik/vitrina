import pytest
from app.config import settings
from app.deps import get_db
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.main import app
from app.models import User
from app.security import hash_password, create_access_token

# URL тестовой базы (используем ту же, что и в dev, но с откатом транзакций)
SQLALCHEMY_DATABASE_URL = settings.DATABASE_URL.replace('postgresql://', 'postgresql+psycopg2://')
engine = create_engine(SQLALCHEMY_DATABASE_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="session", autouse=True)
def setup_database():
    """Создаём таблицы перед всеми тестами и удаляем после."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def db():
    """Фикстура сессии БД с откатом транзакции после каждого теста."""
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)

    yield session

    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture(scope="function")
def client(db):
    """Тестовый клиент с подменой зависимости get_db."""

    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db

    # raise_server_exceptions=False важен, чтобы тесты не падали на 401/409
    with TestClient(app, raise_server_exceptions=False) as c:
        yield c

    app.dependency_overrides.clear()


@pytest.fixture
def test_user(db):
    """Создаёт тестового пользователя."""
    user = User(
        email="test@example.com",
        hashed_password=hash_password("Test12345678"),
        first_name="Test"
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@pytest.fixture
def auth_headers(test_user):
    """Возвращает заголовки с валидным токеном."""
    token = create_access_token(test_user.id)
    return {"Authorization": f"Bearer {token}"}
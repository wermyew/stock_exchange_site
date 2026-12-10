import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from app.auth import get_current_user
from app.db import Base, get_db
from app.models.users import Users


# эталонная акция
@pytest.fixture
def stock_payload():
    return {
        "ticker": "TEST",
        "name": "ТЕСТ",
        "price": 100.0,
        "volume": 50,
    }


@pytest.fixture
def app(monkeypatch):
    from app import seed
    # вызываем пустую функцию вместо init_db, чтобы не лезть в реальную базу
    monkeypatch.setattr(seed, 'init_db', lambda: None)
    from app.main import app as application

    return application


# тестовая база данных
@pytest.fixture
def db_session(tmp_path): # tmp_path - временная папка, которую Pytest создает для каждого теста
    # sqlite для тестов
    engine = create_engine(
        f"sqlite:///{tmp_path}/test.db"
    )

    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)

    try:
        yield SessionLocal() # отдаём сессию тестам
    finally:
        engine.dispose() # после теста удаляет временную базу


@pytest.fixture
def client(app, db_session):
    def override_get_db():
        return db_session

    previous_overrides = app.dependency_overrides.copy() # сохраняем текущие подмены до того, как фикстура начала свою работу
    app.dependency_overrides[get_db] = override_get_db # когда кто-то попросит реальную PostgreSQL, верни тестовую

    try:
        with TestClient(app) as client:
            yield client
    finally:
        app.dependency_overrides.clear() # после теста очищаем подмены
        app.dependency_overrides.update(previous_overrides) # восстанавливаем прежнюю версию


@pytest.fixture
def admin_client(client, app):
    admin = Users(id=1, username="admin", password="12345", role="admin")
    app.dependency_overrides[get_current_user] = lambda: admin

    return client


@pytest.fixture
def trader_client(client, app):
    trader = Users(id=2, username='trader', password='12345', role='trader')
    app.dependency_overrides[get_current_user] = lambda: trader

    return client
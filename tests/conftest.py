import pytest
from fastapi.testclient import TestClient
from sqlalchemy.pool import StaticPool
from sqlmodel import SQLModel, create_engine, Session
from src.cleaning_robot.main import app
from src.cleaning_robot.database import db as db_module
from src.cleaning_robot.database.db import get_session as original_get_session


@pytest.fixture(scope="session")
def test_engine():
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)
    yield engine
    SQLModel.metadata.drop_all(engine)


@pytest.fixture
def test_session(test_engine):
    with Session(test_engine) as session:
        yield session


@pytest.fixture(autouse=True)
def override_db_dependencies(monkeypatch, test_engine, test_session):
    def _get_session_override():
        yield test_session

    monkeypatch.setattr(db_module, "engine", test_engine, raising=False)
    monkeypatch.setattr(db_module, "get_session", _get_session_override, raising=False)
    app.dependency_overrides[original_get_session] = _get_session_override
    yield
    app.dependency_overrides.clear()


@pytest.fixture
def client():
    return TestClient(app)

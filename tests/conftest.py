"""Tests run against a real PostgreSQL started by pgserver in a temporary folder."""
import pgserver
import pytest
from fastapi.testclient import TestClient

from app.db import connect
from app.main import app


@pytest.fixture(scope="session")
def database_url(tmp_path_factory):
    server = pgserver.get_server(tmp_path_factory.mktemp("pgdata"))
    yield server.get_uri()
    server.cleanup()


@pytest.fixture
def client(database_url, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", database_url)
    with connect() as db:
        db.execute("DROP SCHEMA public CASCADE")
        db.execute("CREATE SCHEMA public")
    with TestClient(app) as test_client:
        yield test_client

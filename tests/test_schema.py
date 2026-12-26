from fastapi.testclient import TestClient

from app.db import connect
from app.main import app


def test_tables_can_live_in_their_own_schema(client, monkeypatch):
    monkeypatch.setenv("DB_SCHEMA", "subscriptions_app")
    with TestClient(app) as scoped:
        assert scoped.post("/api/categories", json={"name": "Scoped"}).status_code == 201
    with connect() as db:
        names = db.execute("SELECT name FROM subscriptions_app.categories").fetchall()
        assert {"name": "Scoped"} in names
        db.execute("DROP SCHEMA subscriptions_app CASCADE")

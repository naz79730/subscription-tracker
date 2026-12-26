"""Database access: one short-lived PostgreSQL connection per request."""
import os
from pathlib import Path

import psycopg
from psycopg.rows import dict_row

SQL_DIR = Path(__file__).resolve().parent.parent / "sql"


def connect():
    url = os.environ.get("DATABASE_URL")
    if not url:
        raise RuntimeError("DATABASE_URL is not set")
    return psycopg.connect(url, row_factory=dict_row)


def get_db():
    """FastAPI dependency. Commits on success, rolls back on error."""
    with connect() as connection:
        yield connection


def init_db():
    """Run every sql/*.sql file in name order. The scripts can be run many times."""
    with connect() as connection:
        for script in sorted(SQL_DIR.glob("*.sql")):
            connection.execute(script.read_text())

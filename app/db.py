"""Database access: one short-lived PostgreSQL connection per request."""
import os
from pathlib import Path

import psycopg
from psycopg import sql
from psycopg.rows import dict_row

SQL_DIR = Path(__file__).resolve().parent.parent / "sql"


def connect():
    url = os.environ.get("DATABASE_URL")
    if not url:
        raise RuntimeError("DATABASE_URL is not set")
    connection = psycopg.connect(url, row_factory=dict_row)
    # Optional: keep our tables in their own schema when the database is shared
    schema = os.environ.get("DB_SCHEMA")
    if schema:
        connection.execute(sql.SQL("SET search_path TO {}").format(sql.Identifier(schema)))
    return connection


def get_db():
    """FastAPI dependency. Commits on success, rolls back on error."""
    with connect() as connection:
        yield connection


def init_db():
    """Run every sql/*.sql file in name order. The scripts can be run many times."""
    with connect() as connection:
        schema = os.environ.get("DB_SCHEMA")
        if schema:
            connection.execute(sql.SQL("CREATE SCHEMA IF NOT EXISTS {}").format(sql.Identifier(schema)))
        for script in sorted(SQL_DIR.glob("*.sql")):
            connection.execute(script.read_text())

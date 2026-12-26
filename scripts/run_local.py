"""Start a local PostgreSQL (pgserver, no installation needed) and the application."""
import os
import sys
from pathlib import Path

import pgserver
import uvicorn

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

server = pgserver.get_server(ROOT / ".pgdata")
os.environ["DATABASE_URL"] = server.get_uri()
uvicorn.run("app.main:app", port=int(os.environ.get("PORT", 8000)))

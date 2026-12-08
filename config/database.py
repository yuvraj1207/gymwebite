import os

import psycopg
from flask import current_app, g


def get_db():
    if "db" not in g:
        database_url = os.getenv("DATABASE_URL", "").strip()
        if not database_url:
            raise RuntimeError("DATABASE_URL environment variable is not set")
        sslmode = os.getenv("DB_SSL_MODE", "require").strip() or "require"
        g.db = psycopg.connect(database_url, connect_timeout=5, sslmode=sslmode)
    return g.db


def close_db(_error=None):
    db = g.pop("db", None)
    if db is not None:
        try:
            if not db.closed:
                db.close()
        except Exception:
            current_app.logger.exception("Failed to close PostgreSQL connection")

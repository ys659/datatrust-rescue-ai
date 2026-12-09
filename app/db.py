"""Database connection helpers (Neon serverless PostgreSQL via SQLAlchemy).

SQLAlchemy is imported lazily so the rest of the app (and the unit tests for
URL handling) work even when no database is configured.
"""

from __future__ import annotations

import os

_engine = None


def normalize_database_url(url: str) -> str:
    """Return a SQLAlchemy URL that names the psycopg (v3) driver.

    Neon and Render hand out ``postgres://`` or ``postgresql://`` URLs, but
    SQLAlchemy needs the driver spelled out.
    """
    url = url.strip()
    for prefix in ("postgres://", "postgresql://"):
        if url.startswith(prefix):
            return "postgresql+psycopg://" + url[len(prefix) :]
    return url


def get_database_url() -> str | None:
    """Read DATABASE_URL from the environment, or None if it is not set."""
    raw = os.environ.get("DATABASE_URL", "").strip()
    return normalize_database_url(raw) if raw else None


def get_engine():
    """Create (once) and return the shared engine, or None if unconfigured."""
    global _engine
    url = get_database_url()
    if url is None:
        return None
    if _engine is None:
        from sqlalchemy import create_engine

        _engine = create_engine(
            url,
            pool_pre_ping=True,
            pool_size=2,
            max_overflow=2,
            pool_recycle=300,
            connect_args={"connect_timeout": 10},
        )
    return _engine


def ping() -> tuple[bool, str]:
    """Run ``SELECT 1``. Returns (ok, detail) and never leaks connection details."""
    engine = get_engine()
    if engine is None:
        return False, "DATABASE_URL is not set"
    from sqlalchemy import text

    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except Exception as exc:  # report the error class only, never the message
        return False, type(exc).__name__
    return True, "ok"

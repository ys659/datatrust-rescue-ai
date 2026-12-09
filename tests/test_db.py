from app import db


def test_normalize_postgres_scheme():
    assert db.normalize_database_url("postgres://u:p@host/db") == "postgresql+psycopg://u:p@host/db"


def test_normalize_postgresql_scheme_keeps_query_string():
    url = "postgresql://u:p@host/db?sslmode=require"
    assert db.normalize_database_url(url) == "postgresql+psycopg://u:p@host/db?sslmode=require"


def test_normalize_leaves_explicit_driver_alone():
    url = "postgresql+psycopg://u:p@host/db"
    assert db.normalize_database_url(url) == url


def test_get_database_url_unset(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    assert db.get_database_url() is None


def test_ping_without_database_url(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setattr(db, "_engine", None)
    ok, detail = db.ping()
    assert ok is False
    assert "DATABASE_URL" in detail

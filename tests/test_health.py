from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_returns_ok():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_index_placeholder_page():
    response = client.get("/")
    assert response.status_code == 200
    assert "DataTrust Rescue AI" in response.text


def test_security_headers_present():
    response = client.get("/health")
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["x-frame-options"] == "DENY"
    assert "referrer-policy" in response.headers


def test_api_docs_disabled_by_default():
    assert client.get("/docs").status_code == 404


def test_health_db_reports_503_when_database_not_configured(monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    response = client.get("/health/db")
    assert response.status_code == 503
    assert response.json()["status"] == "error"

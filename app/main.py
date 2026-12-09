"""FastAPI application entry point."""

from __future__ import annotations

import os
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates

from app import __version__, db

BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

# API docs are off in production; set ENABLE_DOCS=1 locally to use /docs.
_docs = os.environ.get("ENABLE_DOCS") == "1"

app = FastAPI(
    title="DataTrust Rescue AI",
    version=__version__,
    docs_url="/docs" if _docs else None,
    redoc_url=None,
    openapi_url="/openapi.json" if _docs else None,
)


@app.middleware("http")
async def security_headers(request: Request, call_next):
    """Baseline security headers. CSP and HSTS are added in the Week 6 hardening pass."""
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    return response


@app.get("/health")
def health() -> dict[str, str]:
    """Liveness check. Deliberately does not touch the database."""
    return {"status": "ok"}


@app.get("/health/db")
def health_db() -> JSONResponse:
    """Readiness check for the Neon connection."""
    ok, detail = db.ping()
    return JSONResponse(
        {"status": "ok" if ok else "error", "detail": detail},
        status_code=200 if ok else 503,
    )


@app.get("/", response_class=HTMLResponse)
def index(request: Request) -> HTMLResponse:
    """Placeholder landing page for the Week 1 live skeleton."""
    return templates.TemplateResponse(request, "index.html", {"version": __version__})

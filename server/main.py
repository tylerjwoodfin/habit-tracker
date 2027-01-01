"""The habit tracker API and the built site. Sign-in is the proxy's job."""

from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from fastapi import FastAPI
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from . import sources, streaks

ZONE = ZoneInfo(os.environ.get("TIMEZONE", "America/Los_Angeles"))
STATIC = Path(os.environ.get("STATIC_ROOT", Path(__file__).parent.parent / "web" / "dist"))

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
app.add_middleware(GZipMiddleware, minimum_size=1000)


@app.get("/healthz")
def healthz() -> dict:
    """The process is up. Says nothing about the sources."""
    return {"ok": True}


@app.get("/api/history")
def get_history() -> JSONResponse:
    """Every tracked day, worked out fresh so late logging counts."""
    today = datetime.now(ZONE).date()
    headers = {"Cache-Control": "no-store"}
    try:
        found = sources.load(today)
    except sources.SourceError as exc:
        return JSONResponse({"error": str(exc)}, status_code=503, headers=headers)
    return JSONResponse(streaks.history(found, today), headers=headers)


if STATIC.is_dir():
    app.mount("/", StaticFiles(directory=STATIC, html=True), name="site")

"""The habit tracker API and the built site. Sign-in is the proxy's job."""

from __future__ import annotations

import os
from collections.abc import Callable
from datetime import date, datetime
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


def _extra(name: str, read: Callable[[], dict]) -> dict:
    try:
        return read()
    except Exception as exc:
        print(f"{name} failed: {type(exc).__name__}", flush=True)
        return {"error": f"Couldn't read your {name}."}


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
    body = streaks.history(found, today)
    # Extras: when one cannot be read, the calendar still loads.
    body["steps"] = _extra("steps", lambda: streaks.step_average(sources.read_steps(today), today))
    body["goals"] = _extra("goals", lambda: {"markdown": sources.read_goals()})
    return JSONResponse(body, headers=headers)


@app.get("/api/days/{day}")
def get_day(day: date) -> JSONResponse:
    """Sleep, steps and food for one day, loaded when its square is tapped."""
    headers = {"Cache-Control": "no-store"}
    try:
        found = sources.read_day(day, datetime.now(ZONE).date())
    except Exception as exc:
        print(f"day failed: {type(exc).__name__}", flush=True)
        return JSONResponse(
            {"error": "Couldn't read this day."}, status_code=503, headers=headers
        )
    return JSONResponse(found, headers=headers)


if STATIC.is_dir():
    app.mount("/", StaticFiles(directory=STATIC, html=True), name="site")

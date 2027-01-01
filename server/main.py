"""The habit tracker API and the built site. Sign-in is the proxy's job."""

from __future__ import annotations

import os
from collections.abc import Callable
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from fastapi import FastAPI, Header
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator

from . import goals, sources, streaks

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
    body["goals"] = _extra("goals", lambda: {"markdown": goals.read(), "year": goals.year()})
    body["exerciseUrl"] = os.environ.get("EXERCISE_URL") or None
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


class Event(BaseModel):
    """A social event to add to the goals note."""

    day: date
    name: str = Field(max_length=120)

    @field_validator("name")
    @classmethod
    def one_line(cls, name: str) -> str:
        """One line only, so a name cannot add headings or entries to the note."""
        name = " ".join(name.split())
        if not name or not name.isprintable():
            raise ValueError("a name is needed")
        return name


@app.post("/api/events", status_code=201)
def add_event(event: Event, sec_fetch_site: str | None = Header(None)) -> JSONResponse:
    """Save an event. Only this site's own pages may ask."""
    if sec_fetch_site not in (None, "same-origin"):
        return JSONResponse({"error": "Not allowed."}, status_code=403)
    wrong_year = goals.year() not in (None, event.day.year)
    if wrong_year or event.day > datetime.now(ZONE).date():
        return JSONResponse({"error": "That day isn't in this year's goals."}, status_code=422)
    try:
        goals.add_event(event.day, event.name)
    except Exception as exc:
        print(f"event not saved: {type(exc).__name__}", flush=True)
        return JSONResponse({"error": "Couldn't save the event."}, status_code=503)
    return JSONResponse({"saved": event.name}, status_code=201)


if STATIC.is_dir():
    app.mount("/", StaticFiles(directory=STATIC, html=True), name="site")

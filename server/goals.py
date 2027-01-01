"""The goals note: read it, and add social events to the end of it."""

from __future__ import annotations

import os
import re
import tempfile
import threading
from datetime import date
from pathlib import Path

from .sources import is_demo

SECTION = "Social Event Log"
DEMO = """# {year} goals

## Year of the Garden
Made-up goals for the demo.

1. Grow **three** kinds of tomato
2. Read 12 books
4. Learn to juggle
"""
_LOCK = threading.Lock()
_HEADING = re.compile(r"#{1,6}\s")
_SECTION = re.compile(rf"#{{1,6}}\s+{SECTION}\s*", re.IGNORECASE)


def _path() -> Path | None:
    path = os.environ.get("GOALS_FILE")
    return Path(path) if path else None


def year() -> int | None:
    """The year in the note's file name. Events from other years do not belong in it."""
    path = _path()
    found = re.search(r"\b(20\d\d)\b", path.name) if path else None
    return int(found.group(1)) if found else None


def read() -> str | None:
    """The note as Markdown, or None when no file is set."""
    if is_demo():
        return DEMO.format(year=date.today().year)
    path = _path()
    return path.read_text(encoding="utf-8") if path else None


def with_event(note: str, day: date, name: str) -> str:
    """``note`` with one event added to the log. Every other line is unchanged."""
    entry = f"- {day.isoformat()}: {name}"
    lines = note.rstrip().splitlines()
    start = next((i for i, line in enumerate(lines) if _SECTION.fullmatch(line)), None)
    if start is None:
        lines += ["", f"## {SECTION}", entry] if lines else [f"## {SECTION}", entry]
        return "\n".join(lines) + "\n"
    after = range(start + 1, len(lines))
    end = next((i for i in after if _HEADING.match(lines[i])), len(lines))
    while not lines[end - 1].strip():
        end -= 1
    lines.insert(end, entry)
    return "\n".join(lines) + "\n"


def _replace(path: Path, text: str) -> None:
    """Swap the file in one step, so a crash or a sync never sees half of it."""
    # Syncthing ignores names that start with .syncthing. and end with .tmp
    handle, temp = tempfile.mkstemp(prefix=".syncthing.", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as stream:
            stream.write(text)
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(temp, path.stat().st_mode & 0o777)
        os.replace(temp, path)
    except BaseException:
        Path(temp).unlink(missing_ok=True)
        raise


def add_event(day: date, name: str) -> None:
    """Save one event to the note. The demo saves nothing."""
    if is_demo():
        return
    path = _path()
    if path is None:
        raise FileNotFoundError("GOALS_FILE is not set")
    with _LOCK:
        _replace(path, with_event(path.read_text(encoding="utf-8"), day, name))

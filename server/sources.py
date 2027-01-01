"""Read-only access to the three sources, or made-up data for the demo."""

from __future__ import annotations

import json
import os
import random
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

from .streaks import Sources


class SourceError(RuntimeError):
    """A source could not be read. The message is safe to show."""


DEMO_GOALS = """# 2030 goals

## Year of the Garden
Made-up goals for the demo.

1. Grow **three** kinds of tomato
2. Read 12 books
4. Learn to juggle
"""

DEMO_FOODS = ["oatmeal", "apple", "burrito", "tofu stir fry", "popcorn", "lentil soup", "toast"]


def _is_demo() -> bool:
    return os.environ.get("DEMO") == "1"


@lru_cache(maxsize=1)
def _mongo():
    from pymongo import MongoClient  # lazy: the demo runs without MongoDB

    uri = os.environ.get("MONGO_URI", "mongodb://localhost:27017/")
    return MongoClient(uri, serverSelectionTimeoutMS=4000, tz_aware=True)


def read_sleep() -> dict[str, float]:
    """Hours asleep by the morning the night ended."""
    rows = _mongo()["sleep"]["nights"].find({}, {"hours": 1})
    return {row["_id"]: float(row["hours"]) for row in rows}


def read_food() -> dict[str, int]:
    """Entries per day. Days with nothing logged are left out."""
    rows = _mongo()["foodlog"]["days"].find({"entry_count": {"$gt": 0}}, {"entry_count": 1})
    return {row["_id"]: int(row["entry_count"]) for row in rows}


def read_workouts(folder: Path) -> set[str]:
    """Workout dates from the largest OpenGym profile in its data folder."""
    files = sorted(folder.glob("state-*.json"), key=lambda path: path.stat().st_size)
    if not files:
        raise FileNotFoundError("no OpenGym profile")
    state = json.loads(files[-1].read_text(encoding="utf-8"))
    return {w["d"] for w in state.get("workouts") or [] if w.get("d")}


def read_steps(today: date) -> dict[str, int]:
    """Daily step totals for the last two weeks."""
    if _is_demo():
        rng = random.Random(today.toordinal())
        return {(today - timedelta(days=i)).isoformat(): rng.randint(2500, 9000) for i in range(9)}
    start = (today - timedelta(days=14)).isoformat()
    rows = _mongo()["steps"]["days"].find({"_id": {"$gte": start}}, {"steps": 1})
    return {row["_id"]: int(row["steps"]) for row in rows}


def read_day(day: date, today: date) -> dict:
    """One day's facts: the night that starts that evening, steps, and food."""
    iso = day.isoformat()
    morning = (day + timedelta(days=1)).isoformat()
    if _is_demo():
        found = demo(today)
        rng = random.Random(day.toordinal())
        count = found.food.get(iso, 0)
        food = [
            {"food": name, "calories": rng.randrange(80, 700, 10)}
            for name in rng.sample(DEMO_FOODS, count)
        ]
        steps = rng.randint(2500, 9000) if day < today else None
        return {"sleep": found.sleep.get(morning), "steps": steps, "food": food}
    mongo = _mongo()
    night = mongo["sleep"]["nights"].find_one({"_id": morning}) or {}
    walked = mongo["steps"]["days"].find_one({"_id": iso}) or {}
    logged = mongo["foodlog"]["days"].find_one({"_id": iso}) or {}
    food = [
        {"food": str(entry["food"]), "calories": int(entry["calories"])}
        for entry in logged.get("entries") or []
    ]
    return {"sleep": night.get("hours"), "steps": walked.get("steps"), "food": food}


def read_goals() -> str | None:
    """The goals note as Markdown, or None when no file is set."""
    if _is_demo():
        return DEMO_GOALS
    path = os.environ.get("GOALS_FILE")
    return Path(path).read_text(encoding="utf-8") if path else None


def demo(today: date) -> Sources:
    """Made-up data that looks the same on every load of a given day."""
    rng = random.Random(today.toordinal())
    sleep, workouts, food = {}, set(), {}
    for back in range(150):
        iso = (today - timedelta(days=back)).isoformat()
        sleep[iso] = round(rng.uniform(5.6, 8.9), 2)
        if back % 3 == 0 and not 24 <= back <= 33:
            workouts.add(iso)
        if back < 9 or rng.random() < 0.9:
            food[iso] = rng.randint(1, 6)
    return Sources(sleep, workouts, food)


def load(today: date) -> Sources:
    """All three sources. Any failure is an error, never a silent miss."""
    if _is_demo():
        return demo(today)
    folder = Path(os.environ.get("OPENGYM_DATA", "/opengym"))
    readers = {
        "sleep": read_sleep,
        "exercise": lambda: read_workouts(folder),
        "food": read_food,
    }
    found = {}
    for name, read in readers.items():
        try:
            found[name] = read()
        except Exception as exc:
            print(f"{name} source failed: {type(exc).__name__}", flush=True)
            raise SourceError(f"Couldn't read your {name} data.") from exc
    return Sources(found["sleep"], found["exercise"], found["food"])

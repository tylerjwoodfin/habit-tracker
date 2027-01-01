"""The good standing rules. Pure functions: no I/O and no clock."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

SLEEP_HOURS = 7.0
SLEEP_NIGHTS = 3
EXERCISE_DAYS = 5
STEP_DAYS = 7


@dataclass(frozen=True)
class Sources:
    """What the three integrations know, keyed by ISO date."""

    sleep: dict[str, float]  # the morning a night ended -> hours asleep
    workouts: set[str]
    food: dict[str, int]  # day -> number of entries


def _back(day: date, count: int) -> list[str]:
    """``day`` and the days before it, newest first."""
    return [(day - timedelta(days=i)).isoformat() for i in range(count)]


def evaluate(day: date, sources: Sources) -> dict:
    """The three checks for one day, with the facts behind each."""
    nights = [
        {"date": night, "hours": sources.sleep.get(night)}
        for night in _back(day, SLEEP_NIGHTS)
    ]
    sleep_ok = any((night["hours"] or 0) > SLEEP_HOURS for night in nights)
    iso = day.isoformat()
    last_workout = max((d for d in sources.workouts if d <= iso), default=None)
    exercise_ok = last_workout is not None and last_workout in _back(day, EXERCISE_DAYS)
    entries = sources.food.get(iso, 0)
    return {
        "good": sleep_ok and exercise_ok and entries > 0,
        "sleep": {"ok": sleep_ok, "nights": nights},
        "exercise": {"ok": exercise_ok, "last": last_workout},
        "food": {"ok": entries > 0, "entries": entries},
    }


def first_day(sources: Sources, today: date) -> date:
    """The first day every source has data for, so earlier days are not misses."""
    starts = [min(s) for s in (sources.sleep, sources.workouts, sources.food) if s]
    if len(starts) < 3:
        return today
    return min(date.fromisoformat(max(starts)), today)


def streaks(days: dict[str, dict], today: date) -> dict:
    """Current and best runs. Today only counts once it is good: it is not over."""
    best = run = 0
    best_end = None
    for iso in sorted(days):
        if days[iso]["good"]:
            run += 1
            if run > best:
                best, best_end = run, iso
        elif iso != today.isoformat():
            run = 0
    return {"current": run, "max": best, "maxEnd": best_end}


def step_average(steps: dict[str, int], today: date) -> dict:
    """Mean steps over the 7 full days before today. Days with no total are left out."""
    week = _back(today - timedelta(days=1), STEP_DAYS)
    known = [steps[day] for day in week if day in steps]
    mean = round(sum(known) / len(known)) if known else None
    return {"average": mean, "days": len(known)}


def history(sources: Sources, today: date) -> dict:
    """Every day from the first tracked one through today, plus the streaks."""
    start = first_day(sources, today)
    days = {}
    for offset in range((today - start).days + 1):
        day = start + timedelta(days=offset)
        days[day.isoformat()] = evaluate(day, sources)
    return {
        "today": today.isoformat(),
        "since": start.isoformat(),
        "streak": streaks(days, today),
        "days": days,
    }

# Habit Tracker

A month of green squares for staying in good standing, with a current and max streak underneath. Tap a day to see which checks it met. Swipe, tap the arrows, or use the arrow keys to change months.

## Good standing

A day is green when all three are true:

| Check | Rule |
|-------|------|
| Sleep | More than 7 hours asleep on at least one of the last 3 nights, counting the night that ended that morning |
| Exercise | A workout that day or in the 4 days before it |
| Food log | At least one entry that day |

- Today does not break the streak until it is over.
- Days are worked out from the sources on every load, so logging something late can turn a past day green.
- The calendar starts on the first day all three sources have data.
- If a source cannot be read, the page says so. It does not count as a missed day.

The rules are in `server/streaks.py`.

## Sources

Everything is read, and nothing is written. No personal data belongs in this repo.

| Source | Where |
|--------|-------|
| Sleep | MongoDB `sleep.nights`: `{_id: "YYYY-MM-DD", hours}`, dated by the morning the night ended |
| Food | MongoDB `foodlog.days`: `{_id: "YYYY-MM-DD", entry_count}` |
| Exercise | [openGym](https://github.com/DuarteSantos8/openGym) `state-*.json` profile |

## Settings

| Variable | Default |
|----------|---------|
| `MONGO_URI` | `mongodb://localhost:27017/` |
| `OPENGYM_DATA` | `/opengym`, the openGym data folder |
| `TIMEZONE` | `America/Los_Angeles`, which decides when a day ends |
| `DEMO` | Set to `1` for made-up data and no sources |

**There is no sign-in in this app.** Run it behind an authenticating proxy and do not publish its port.

## Development

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
DEMO=1 .venv/bin/uvicorn server.main:app --port 8000
cd web && npm install && npm run dev
```

Tests:

```bash
.venv/bin/python -m pytest
cd web && npm test && npm run build
```

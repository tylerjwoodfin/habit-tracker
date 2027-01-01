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

## A day's details

Tapping a day also shows the sleep for the night that **starts** that evening, its step total, and the food logged with calories. The sleep check looks at the nights before the day, so the two can differ.

**+ Social Event** asks for a name and adds `- YYYY-MM-DD: name` to a `## Social Event Log` section at the end of the goals note. It shows only for days in the year named in the note's file name.

## Under the calendar

- **Steps:** the mean of the 7 full days before today. Days with no total are left out, and the page says how many it used.
- **Goals:** a Markdown note, read on every load. Its first `#` heading is the title of the collapsible section. Headings, lists, paragraphs, bold and strikethrough are shown, and list numbers stay as written.

Neither affects good standing. If one cannot be read, the calendar still loads.

## Sources

The sources are only read. The goals note is the one file the app writes, and only to add social events. No personal data belongs in this repo.

| Source | Where |
|--------|-------|
| Sleep | MongoDB `sleep.nights`: `{_id: "YYYY-MM-DD", hours}`, dated by the morning the night ended |
| Food | MongoDB `foodlog.days`: `{_id: "YYYY-MM-DD", entry_count}` |
| Steps | MongoDB `steps.days`: `{_id: "YYYY-MM-DD", steps}` |
| Goals | The file named in `GOALS_FILE` |
| Exercise | [openGym](https://github.com/DuarteSantos8/openGym) `state-*.json` profile |

## Settings

| Variable | Default |
|----------|---------|
| `MONGO_URI` | `mongodb://localhost:27017/` |
| `OPENGYM_DATA` | `/opengym`, the openGym data folder |
| `GOALS_FILE` | Unset, which hides the goals. The app needs to write to its folder |
| `EXERCISE_URL` | Unset. When set, tapping Exercise in a day opens it |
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

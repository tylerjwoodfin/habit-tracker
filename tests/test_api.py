"""The API and the source readers. All data here is made up."""

import json

from fastapi.testclient import TestClient

from server import sources
from server.main import app

client = TestClient(app)


def test_demo_history(monkeypatch):
    monkeypatch.setenv("DEMO", "1")
    response = client.get("/api/history")
    body = response.json()
    assert response.status_code == 200
    assert response.headers["cache-control"] == "no-store"
    assert body["today"] in body["days"]


def test_unreadable_source_is_an_error_not_a_missed_day(monkeypatch):
    def down():
        raise ConnectionError("mongodb://somewhere")

    monkeypatch.delenv("DEMO", raising=False)
    monkeypatch.setattr(sources, "read_sleep", down)
    response = client.get("/api/history")
    assert response.status_code == 503
    assert response.json() == {"error": "Couldn't read your sleep data."}


def test_workouts_come_from_the_largest_profile(tmp_path):
    (tmp_path / "state-a.json").write_text('{"workouts": []}')
    big = {"workouts": [{"d": "2030-05-01"}, {"d": "2030-05-01"}, {"name": "undated"}]}
    (tmp_path / "state-b.json").write_text(json.dumps(big))
    assert sources.read_workouts(tmp_path) == {"2030-05-01"}


def test_goals_are_read_fresh_and_optional(monkeypatch, tmp_path):
    monkeypatch.delenv("DEMO", raising=False)
    monkeypatch.delenv("GOALS_FILE", raising=False)
    assert sources.read_goals() is None
    note = tmp_path / "my goals.md"
    monkeypatch.setenv("GOALS_FILE", str(note))
    for text in ("# One", "# Two"):
        note.write_text(text)
        assert sources.read_goals() == text


def test_unreadable_extras_do_not_hide_the_calendar(monkeypatch):
    def down(*_):
        raise OSError("/some/private/path")

    monkeypatch.setenv("DEMO", "1")
    monkeypatch.setattr(sources, "read_steps", down)
    monkeypatch.setattr(sources, "read_goals", down)
    body = client.get("/api/history").json()
    assert body["days"]
    assert body["steps"] == {"error": "Couldn't read your steps."}
    assert body["goals"] == {"error": "Couldn't read your goals."}


class FakeMongo(dict):
    """database -> collection -> {id: document}"""

    def __getitem__(self, name):
        found = self.get(name, {})
        return FakeMongo(found) if not hasattr(found, "find_one") else found

    def find_one(self, query):
        return self.get(query["_id"])


def test_day_uses_the_night_that_starts_that_evening(monkeypatch):
    monkeypatch.delenv("DEMO", raising=False)
    mongo = FakeMongo(
        sleep={"nights": {"2030-05-31": {"hours": 5.0}, "2030-06-01": {"hours": 8.0}}},
        steps={"days": {"2030-05-31": {"steps": 4321}}},
        foodlog={"days": {"2030-05-31": {"entries": [{"food": "toast", "calories": 90}]}}},
    )
    monkeypatch.setattr(sources, "_mongo", lambda: mongo)
    assert client.get("/api/days/2030-05-31").json() == {
        "sleep": 8.0,
        "steps": 4321,
        "food": [{"food": "toast", "calories": 90}],
    }
    assert client.get("/api/days/2030-07-01").json() == {"sleep": None, "steps": None, "food": []}


def test_day_rejects_bad_dates_and_hides_error_details(monkeypatch):
    def down(*_):
        raise ConnectionError("mongodb://somewhere")

    assert client.get("/api/days/nonsense").status_code == 422
    monkeypatch.setattr(sources, "read_day", down)
    response = client.get("/api/days/2030-05-31")
    assert response.status_code == 503
    assert response.json() == {"error": "Couldn't read this day."}

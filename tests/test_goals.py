"""Adding social events to the goals note. All text here is made up."""

from datetime import date, datetime, timedelta

import pytest
from fastapi.testclient import TestClient

from server import goals
from server.main import ZONE, app

client = TestClient(app)
TODAY = datetime.now(ZONE).date()
DAY = date(2030, 5, 20)
NOTE = "# 2030 goals\n\n## Theme\n1. One\n3. Three, with no newline at the end"


@pytest.fixture(name="note")
def note_file(monkeypatch, tmp_path):
    monkeypatch.delenv("DEMO", raising=False)
    path = tmp_path / f"{TODAY.year} goals.md"
    path.write_text(NOTE)
    monkeypatch.setenv("GOALS_FILE", str(path))
    return path


def post(name, day=TODAY, **headers):
    return client.post("/api/events", json={"day": str(day), "name": name}, headers=headers)


def test_first_event_adds_the_section_at_the_end():
    added = "\n\n## Social Event Log\n- 2030-05-20: Board games\n"
    assert goals.with_event(NOTE, DAY, "Board games") == NOTE + added


def test_later_events_join_the_same_section():
    once = goals.with_event(NOTE, DAY, "One")
    assert goals.with_event(once, DAY, "Two") == once + "- 2030-05-20: Two\n"


def test_sections_after_the_log_stay_after_it():
    note = "# G\n\n## social event log\n- a\n\n## Notes\nkeep\n"
    expected = "# G\n\n## social event log\n- a\n- 2030-05-20: b\n\n## Notes\nkeep\n"
    assert goals.with_event(note, DAY, "b") == expected
    empty = "## Social Event Log\n\n## Notes\n"
    assert goals.with_event(empty, DAY, "b").startswith("## Social Event Log\n- 2030-05-20: b\n\n##")


def test_saving_keeps_the_file_mode_and_leaves_no_temp_file(note):
    note.chmod(0o664)
    assert post("  Trivia \n## night ").status_code == 201
    assert note.read_text() == f"{NOTE}\n\n## Social Event Log\n- {TODAY}: Trivia ## night\n"
    assert note.stat().st_mode & 0o777 == 0o664
    assert list(note.parent.iterdir()) == [note]


def test_bad_requests_change_nothing(note):
    assert post("   ").status_code == 422
    assert post("x" * 121).status_code == 422
    assert post("Tomorrow", TODAY + timedelta(days=1)).status_code == 422
    assert post("Last year", TODAY.replace(year=TODAY.year - 1, day=1)).status_code == 422
    assert post("Elsewhere", **{"Sec-Fetch-Site": "cross-site"}).status_code == 403
    assert client.post("/api/events", content=f'{{"day":"{TODAY}","name":"x"}}').status_code == 422
    assert note.read_text() == NOTE


def test_failed_save_keeps_the_note(note, monkeypatch):
    def full(*_):
        raise OSError("disk full")

    monkeypatch.setattr(goals.os, "replace", full)
    response = post("Trivia")
    assert response.status_code == 503
    assert response.json() == {"error": "Couldn't save the event."}
    assert note.read_text() == NOTE
    assert list(note.parent.iterdir()) == [note]

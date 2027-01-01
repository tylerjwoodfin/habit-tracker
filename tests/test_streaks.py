"""The good standing rules. All data here is made up."""

from datetime import date, timedelta

from server.streaks import Sources, evaluate, history, step_average

TODAY = date(2030, 5, 20)


def iso(back: int) -> str:
    return (TODAY - timedelta(days=back)).isoformat()


def perfect(days: int) -> Sources:
    span = [iso(i) for i in range(days)]
    return Sources({d: 8.0 for d in span}, set(span), {d: 2 for d in span})


def test_sleep_looks_at_three_nights_and_needs_more_than_seven():
    assert evaluate(TODAY, Sources({iso(2): 7.1}, set(), {}))["sleep"]["ok"]
    assert not evaluate(TODAY, Sources({iso(3): 9.0}, set(), {}))["sleep"]["ok"]
    assert not evaluate(TODAY, Sources({iso(0): 7.0}, set(), {}))["sleep"]["ok"]


def test_missing_night_is_reported_as_unknown():
    nights = evaluate(TODAY, Sources({iso(1): 6.0}, set(), {}))["sleep"]["nights"]
    assert [night["hours"] for night in nights] == [None, 6.0, None]


def test_exercise_counts_today_and_four_days_back():
    assert evaluate(TODAY, Sources({}, {iso(4)}, {}))["exercise"]["ok"]
    late = evaluate(TODAY, Sources({}, {iso(5)}, {}))["exercise"]
    assert late == {"ok": False, "last": iso(5)}


def test_later_workout_does_not_count_for_an_earlier_day():
    day = TODAY - timedelta(days=3)
    assert evaluate(day, Sources({}, {iso(0)}, {}))["exercise"] == {"ok": False, "last": None}


def test_food_is_that_day_only_and_all_three_are_needed():
    sources = perfect(10)
    assert evaluate(TODAY, sources)["good"]
    del sources.food[iso(0)]
    assert not evaluate(TODAY, sources)["food"]["ok"]
    assert not evaluate(TODAY, sources)["good"]


def test_unfinished_today_keeps_the_streak():
    sources = perfect(6)
    del sources.food[iso(0)]
    assert history(sources, TODAY)["streak"] == {"current": 5, "max": 5, "maxEnd": iso(1)}


def test_missed_yesterday_ends_the_streak():
    sources = perfect(10)
    del sources.food[iso(1)]
    assert history(sources, TODAY)["streak"] == {"current": 1, "max": 8, "maxEnd": iso(2)}


def test_history_starts_when_every_source_has_data():
    sources = perfect(10)
    del sources.food[iso(9)]
    found = history(sources, TODAY)
    assert found["since"] == iso(8)
    assert len(found["days"]) == 9


def test_no_data_is_an_empty_today():
    found = history(Sources({}, set(), {}), TODAY)
    assert found["since"] == iso(0)
    assert found["streak"]["current"] == 0


def test_step_average_is_the_seven_full_days_before_today():
    steps = {iso(i): 1000 * i for i in range(1, 8)} | {iso(0): 99999, iso(8): 99999}
    assert step_average(steps, TODAY) == {"average": 4000, "days": 7}


def test_missing_step_days_are_left_out_not_counted_as_zero():
    assert step_average({iso(1): 3000, iso(5): 5000}, TODAY) == {"average": 4000, "days": 2}
    assert step_average({iso(20): 3000}, TODAY) == {"average": None, "days": 0}

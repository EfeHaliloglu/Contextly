from datetime import UTC, datetime, timedelta

import pytest

from app.services import srs

NOW = datetime(2026, 12, 11, 9, 0, tzinfo=UTC)


def run(answers: list[bool], ease: float = srs.START_EASE) -> list[srs.Schedule]:
    """Apply review answers in order, each on the day the word was due."""
    out: list[srs.Schedule] = []
    interval, reps, lapses, now = 1, 0, 0, NOW
    for correct in answers:
        s = srs.review(
            ease=ease, interval_days=interval, reps=reps, lapses=lapses, correct=correct, now=now
        )
        out.append(s)
        ease, interval, reps, lapses, now = s.ease, s.interval_days, s.reps, s.lapses, s.due_at
    return out


def test_right_answers_follow_1_3_8_20() -> None:
    schedules = run([True, True, True])
    assert [s.interval_days for s in schedules] == [3, 8, 20]
    assert schedules[0].due_at == NOW + timedelta(days=3)
    assert all(s.ease == srs.START_EASE for s in schedules)
    assert [s.reps for s in schedules] == [1, 2, 3]


def test_a_new_entry_with_no_interval_counts_as_one_day() -> None:
    s = srs.review(ease=2.5, interval_days=0, reps=0, lapses=0, correct=True, now=NOW)
    assert s.interval_days == 3


def test_wrong_answer_resets_to_one_day_and_lowers_ease() -> None:
    s = run([True, True, False])[-1]
    assert s.interval_days == 1
    assert s.ease == pytest.approx(2.3)
    assert s.lapses == 1
    assert s.due_at - timedelta(days=1) == NOW + timedelta(days=3 + 8)


def test_ease_never_drops_below_1_3() -> None:
    s = run([False] * 10)[-1]
    assert s.ease == srs.MIN_EASE
    assert s.lapses == 10


def test_lower_ease_grows_slower() -> None:
    assert [s.interval_days for s in run([True, True, True], ease=1.3)] == [2, 3, 4]


def test_status() -> None:
    later = NOW + timedelta(days=2)
    assert srs.status(interval_days=3, due_at=NOW, now=NOW) == "due"
    assert srs.status(interval_days=3, due_at=later, now=NOW) == "learning"
    assert srs.status(interval_days=30, due_at=later, now=NOW) == "learning"
    assert srs.status(interval_days=31, due_at=later, now=NOW) == "learned"
    assert srs.status(interval_days=50, due_at=NOW, now=NOW) == "due"


def test_mastery_is_between_0_and_1() -> None:
    assert srs.mastery(0) == 0
    assert srs.mastery(15) == 0.5
    assert srs.mastery(90) == 1

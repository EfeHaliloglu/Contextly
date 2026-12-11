"""Simple SM-2 spaced repetition (Milestones.md M8.1, roadmap rules).

- A new word comes back after 1 day; ease starts at 2.5.
- Right in review: interval = previous interval x ease, rounded up (1 -> 3 -> 8 -> 20 days).
- Wrong in review: interval back to 1 day, ease - 0.2 (never below 1.3), one more lapse.
- A word whose interval is over 30 days counts as learned (it stays in the Lexicon).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Literal

START_EASE = 2.5
MIN_EASE = 1.3
EASE_PENALTY = 0.2
FIRST_INTERVAL_DAYS = 1
LEARNED_AFTER_DAYS = 30

Status = Literal["due", "learning", "learned"]


@dataclass(frozen=True)
class Schedule:
    ease: float
    interval_days: int
    reps: int
    lapses: int
    due_at: datetime


def review(
    *, ease: float, interval_days: int, reps: int, lapses: int, correct: bool, now: datetime
) -> Schedule:
    """The next schedule after one review answer."""
    if correct:
        previous = max(interval_days, FIRST_INTERVAL_DAYS)
        # round() first so float noise (3 * 2.5 = 7.500000001) cannot add a day
        interval = math.ceil(round(previous * ease, 6))
        return Schedule(ease, interval, reps + 1, lapses, now + timedelta(days=interval))
    new_ease = max(MIN_EASE, round(ease - EASE_PENALTY, 2))
    return Schedule(
        new_ease,
        FIRST_INTERVAL_DAYS,
        reps + 1,
        lapses + 1,
        now + timedelta(days=FIRST_INTERVAL_DAYS),
    )


def status(*, interval_days: int, due_at: datetime, now: datetime) -> Status:
    """Due beats everything: a learned word that is due still needs its review."""
    if due_at <= now:
        return "due"
    if interval_days > LEARNED_AFTER_DAYS:
        return "learned"
    return "learning"


def mastery(interval_days: int) -> float:
    """0..1, for display (the Constellation's brightness)."""
    return min(1.0, max(0, interval_days) / LEARNED_AFTER_DAYS)

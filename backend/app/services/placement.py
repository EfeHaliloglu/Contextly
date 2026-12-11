"""Adaptive placement: a 10-question staircase that finds a learner's level (A1-C1).

It starts at A2. A right answer moves the next question one level up, a wrong answer one
level down. The result is the highest level at which the learner got at least half of the
questions right, *and* at least half right at every lower level that was asked. So a lucky
guess high up cannot lift a learner who missed the easier questions. With no level passed,
the result is one level below the lowest level asked.

Questions come from published tests. When a level has no question left, the nearest level
that has one is used; the walk always records the level of the question really asked.
"""

import random
from collections.abc import Collection, Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Question, Test
from app.models.enums import Level

QUESTIONS = 10
START = Level.A2
LEVELS = list(Level)
_rng = random.SystemRandom()


def step(level: Level, correct: bool) -> Level:
    """Where the walk goes after an answer at `level`."""
    rank = level.rank + (1 if correct else -1)
    return LEVELS[min(max(rank, 0), len(LEVELS) - 1)]


def estimate(history: Sequence[tuple[Level, bool]]) -> Level:
    """The level for a finished (or cut short) walk. `history` is (level asked, correct)."""
    if not history:
        return START
    asked: dict[Level, list[int]] = {}
    for level, correct in history:
        right_total = asked.setdefault(level, [0, 0])
        right_total[0] += int(correct)
        right_total[1] += 1
    passed: Level | None = None
    for level in LEVELS:  # from A1 up; stop at the first level that was not passed
        if level not in asked:
            continue
        right, total = asked[level]
        if right * 2 < total:
            break
        passed = level
    if passed is None:
        lowest = min(asked, key=lambda lv: lv.rank)
        return LEVELS[max(lowest.rank - 1, 0)]
    return passed


def nearest_levels(target: Level) -> list[Level]:
    """Levels by distance from `target`; on a tie the lower level comes first."""
    return sorted(LEVELS, key=lambda lv: (abs(lv.rank - target.rank), lv.rank))


async def pick_question(
    db: AsyncSession, target: Level, exclude: Collection[int]
) -> Question | None:
    """A random unused question at `target`, or at the nearest level that still has one."""
    rows = await db.execute(
        select(Question, Test.level)
        .join(Test, Test.id == Question.test_id)
        .where(Test.is_published.is_(True), Question.retired_at.is_(None))
        .options(selectinload(Question.options), selectinload(Question.words))
    )
    by_level: dict[Level, list[Question]] = {}
    for question, level in rows:
        if question.id not in exclude:
            by_level.setdefault(level, []).append(question)
    for level in nearest_levels(target):
        if by_level.get(level):
            return _rng.choice(by_level[level])
    return None


async def levels_of(db: AsyncSession, question_ids: Sequence[int]) -> dict[int, Level]:
    rows = await db.execute(
        select(Question.id, Test.level)
        .join(Test, Test.id == Question.test_id)
        .where(Question.id.in_(question_ids))
    )
    return {qid: level for qid, level in rows}

"""Learning stats for the Hub: streak, 12-week activity, accuracy by skill, what to do next.

Nothing is stored for this: it is all counted from attempt_answers, in the learner's time
zone (the browser sends its IANA name; an unknown name falls back to UTC).
"""

from collections.abc import Sequence
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from sqlalchemy import Date, cast, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Attempt, AttemptAnswer, NotebookEntry, Question, User
from app.models.enums import AttemptKind, Level, QuestionKind
from app.schemas.me import DayOut, SkillOut, StatsOut
from app.schemas.quiz import TestSummaryOut
from app.services import quiz

HEATMAP_DAYS = 84
STREAK_LOOKBACK_DAYS = 400


def zone(name: str | None) -> ZoneInfo:
    try:
        return ZoneInfo(name or "UTC")
    except (ZoneInfoNotFoundError, ValueError):
        return ZoneInfo("UTC")


def streaks(active: set[date], today: date) -> tuple[int, int]:
    """(current, best). The current streak is still alive if today has no answers yet."""
    current = 0
    day = today if today in active else today - timedelta(days=1)
    while day in active:
        current += 1
        day -= timedelta(days=1)
    best = run = 0
    previous: date | None = None
    for d in sorted(active):
        run = run + 1 if previous and d - previous == timedelta(days=1) else 1
        best = max(best, run)
        previous = d
    return current, best


def weakest(skills: Sequence[SkillOut]) -> QuestionKind | None:
    """The skill with the lowest accuracy (ties: fewer answers first, then by name)."""
    tried = [s for s in skills if s.answered]
    if not tried:
        return None
    return min(tried, key=lambda s: (s.correct / s.answered, s.answered, s.kind.value)).kind


def suggest(
    tests: Sequence[TestSummaryOut], level: Level | None, kind: QuestionKind | None
) -> TestSummaryOut | None:
    """Next test: near the learner's level, with the weakest skill, not yet done well."""
    if not tests:
        return None
    rank = (level or Level.A2).rank

    def score(t: TestSummaryOut) -> tuple[float, int, float, str]:
        done = t.best_score / t.best_total if t.best_score is not None and t.best_total else -1.0
        return (
            abs(t.level.rank - rank) + (0.5 if t.level.rank > rank else 0),  # a bit above is ok
            0 if kind is None or kind in t.kinds else 1,
            done,  # never taken (-1) first, then the lowest best score
            t.title,
        )

    return min(tests, key=score)


async def stats(db: AsyncSession, user: User, now: datetime, tz: str | None) -> StatsOut:
    zi = zone(tz)
    today = now.astimezone(zi).date()
    local_day = cast(func.timezone(zi.key, AttemptAnswer.answered_at), Date)
    since = now - timedelta(days=STREAK_LOOKBACK_DAYS)
    per_day = dict(
        (
            await db.execute(
                select(local_day, func.count())
                .join(Attempt, Attempt.id == AttemptAnswer.attempt_id)
                .where(Attempt.user_id == user.id, AttemptAnswer.answered_at >= since)
                .group_by(local_day)
            )
        ).all()
    )
    current, best = streaks(set(per_day), today)
    first = today - timedelta(days=HEATMAP_DAYS - 1)
    heatmap = [
        DayOut(date=d, count=per_day.get(d, 0))
        for d in (first + timedelta(days=i) for i in range(HEATMAP_DAYS))
    ]

    # Accuracy by skill. Placement is left out: it asks above and below the level on purpose.
    rows = await db.execute(
        select(
            Question.kind,
            func.count(),
            func.count().filter(AttemptAnswer.is_correct.is_(True)),
        )
        .join(Question, Question.id == AttemptAnswer.question_id)
        .join(Attempt, Attempt.id == AttemptAnswer.attempt_id)
        .where(Attempt.user_id == user.id, Attempt.kind != AttemptKind.PLACEMENT)
        .group_by(Question.kind)
    )
    counts = {kind: (n, ok) for kind, n, ok in rows}
    skills = [
        SkillOut(kind=k, answered=counts.get(k, (0, 0))[0], correct=counts.get(k, (0, 0))[1])
        for k in QuestionKind
    ]
    kind = weakest(skills)

    due = await db.scalar(
        select(func.count())
        .select_from(NotebookEntry)
        .where(NotebookEntry.user_id == user.id, NotebookEntry.due_at <= now)
    )
    tests = [t for t in await quiz.list_tests(db, user) if t.in_progress_attempt_id is None]
    return StatsOut(
        level=user.level,
        daily_goal=user.daily_goal,
        today=per_day.get(today, 0),
        streak=current,
        best_streak=best,
        heatmap=heatmap,
        skills=skills,
        due_words=due or 0,
        weakest_kind=kind,
        next_test=suggest(tests, user.level, kind),
    )

"""The Lexicon: the learner's words and their review schedule (simple SM-2, see srs.py)."""

import uuid
from collections import defaultdict
from collections.abc import Iterable
from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AppError
from app.models import NotebookEntry, Question, Test, Word
from app.models.content import question_words
from app.models.enums import NotebookSource
from app.schemas.lexicon import CountsOut, EntryOut, LexiconOut
from app.schemas.quiz import ReviewedWordOut, WordCardOut
from app.services import srs
from app.services.srs import FIRST_INTERVAL_DAYS

NOT_IN_LEXICON = AppError(404, "not_in_lexicon", "This word is not in your Lexicon.")


async def _tests_of(db: AsyncSession, word_ids: list[int]) -> dict[int, list[Test]]:
    """The published tests that teach each word."""
    if not word_ids:
        return {}
    rows = await db.execute(
        select(question_words.c.word_id, Test)
        .join(Question, Question.id == question_words.c.question_id)
        .join(Test, Test.id == Question.test_id)
        .where(question_words.c.word_id.in_(word_ids), Test.is_published.is_(True))
        .distinct()
        .order_by(Test.level, Test.title)
    )
    out: dict[int, list[Test]] = defaultdict(list)
    for word_id, test in rows:
        out[word_id].append(test)
    return out


def _entry_out(entry: NotebookEntry, word: Word, tests: list[Test], now: datetime) -> EntryOut:
    card = WordCardOut.model_validate(word)
    card.in_lexicon = True
    return EntryOut(
        word=card,
        source=entry.source,
        status=srs.status(interval_days=entry.interval_days, due_at=entry.due_at, now=now),
        mastery=srs.mastery(entry.interval_days),
        ease=entry.ease,
        interval_days=entry.interval_days,
        reps=entry.reps,
        lapses=entry.lapses,
        due_at=entry.due_at,
        added_at=entry.added_at,
        last_reviewed_at=entry.last_reviewed_at,
        tests=[t.slug for t in tests],
    )


async def list_entries(
    db: AsyncSession, user_id: uuid.UUID, now: datetime, *, due_only: bool = False
) -> LexiconOut:
    pairs = [
        (e, w)
        for e, w in await db.execute(
            select(NotebookEntry, Word)
            .join(Word, Word.id == NotebookEntry.word_id)
            .where(NotebookEntry.user_id == user_id)
            .order_by(Word.headword)
        )
    ]
    tests = await _tests_of(db, [w.id for _, w in pairs])
    entries = [_entry_out(e, w, tests.get(w.id, []), now) for e, w in pairs]
    counts = CountsOut(
        total=len(entries),
        due=sum(e.status == "due" for e in entries),
        learning=sum(e.status == "learning" for e in entries),
        learned=sum(e.status == "learned" for e in entries),
    )
    upcoming = [e.due_at for e in entries if e.status != "due"]
    titles = {t.slug: t.title for ts in tests.values() for t in ts}
    return LexiconOut(
        entries=[e for e in entries if e.status == "due"] if due_only else entries,
        counts=counts,
        next_due_at=min(upcoming) if upcoming else None,
        tests=titles,
    )


async def add_word(
    db: AsyncSession, user_id: uuid.UUID, word_id: int, now: datetime
) -> tuple[EntryOut, bool]:
    """Add a word by hand (due tomorrow). Returns (entry, created); adding twice changes nothing."""
    word = await db.get(Word, word_id)
    if word is None:
        raise AppError(404, "word_not_found", "We couldn't find that word.")
    result = await db.execute(
        insert(NotebookEntry)
        .values(
            user_id=user_id,
            word_id=word_id,
            source=NotebookSource.MANUAL,
            due_at=now + timedelta(days=FIRST_INTERVAL_DAYS),
        )
        .on_conflict_do_nothing(index_elements=[NotebookEntry.user_id, NotebookEntry.word_id])
        .returning(NotebookEntry.word_id)
    )
    created = result.scalar_one_or_none() is not None
    await db.commit()
    entry = await db.get(NotebookEntry, (user_id, word_id), populate_existing=True)
    assert entry is not None
    tests = await _tests_of(db, [word_id])
    return _entry_out(entry, word, tests.get(word_id, []), now), created


async def remove_word(db: AsyncSession, user_id: uuid.UUID, word_id: int) -> None:
    entry = await db.get(NotebookEntry, (user_id, word_id))
    if entry is None:
        raise NOT_IN_LEXICON
    await db.delete(entry)
    await db.commit()


async def apply_review(
    db: AsyncSession,
    user_id: uuid.UUID,
    word_ids: Iterable[int],
    *,
    correct: bool,
    now: datetime,
) -> None:
    """One review answer for the Lexicon words of a question.

    A due word moves on its schedule. A word that is not due yet (it filled up a short
    review) only moves when the answer was wrong: then it comes back tomorrow.
    """
    ids = sorted(set(word_ids))
    if not ids:
        return
    entries = await db.scalars(
        select(NotebookEntry)
        .where(NotebookEntry.user_id == user_id, NotebookEntry.word_id.in_(ids))
        .with_for_update()
    )
    for entry in entries:
        if entry.due_at > now and correct:
            continue
        nxt = srs.review(
            ease=entry.ease,
            interval_days=entry.interval_days,
            reps=entry.reps,
            lapses=entry.lapses,
            correct=correct,
            now=now,
        )
        entry.ease = nxt.ease
        entry.interval_days = nxt.interval_days
        entry.reps = nxt.reps
        entry.lapses = nxt.lapses
        entry.due_at = nxt.due_at
        entry.last_reviewed_at = now


async def reviewed_words(
    db: AsyncSession, user_id: uuid.UUID, answers: dict[int, bool], words_of: dict[int, list[Word]]
) -> list[ReviewedWordOut]:
    """For a review summary: each Lexicon word met in the review and when it comes back."""
    correct_by_word: dict[int, bool] = {}
    for question_id, is_correct in answers.items():
        for w in words_of.get(question_id, []):
            correct_by_word[w.id] = correct_by_word.get(w.id, True) and is_correct
    if not correct_by_word:
        return []
    entries = {
        e.word_id: e
        for e in await db.scalars(
            select(NotebookEntry).where(
                NotebookEntry.user_id == user_id,
                NotebookEntry.word_id.in_(list(correct_by_word)),
            )
        )
    }
    headword = {w.id: w.headword for ws in words_of.values() for w in ws}
    return [
        ReviewedWordOut(
            word_id=wid,
            headword=headword[wid],
            is_correct=ok,
            interval_days=entries[wid].interval_days,
            due_at=entries[wid].due_at,
        )
        for wid, ok in correct_by_word.items()
        if wid in entries
    ]

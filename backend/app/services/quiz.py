"""Test engine: list tests, run attempts, give feedback, finish and fill the Lexicon.

The answer key never leaves the server before the learner answers: questions are sent
through `question_out`, which only knows option ids and texts.
"""

import math
import random
import uuid
from collections.abc import Iterable, Sequence
from datetime import date, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.errors import AppError
from app.models import (
    Attempt,
    AttemptAnswer,
    NotebookEntry,
    Question,
    QuestionOption,
    Test,
    User,
    Word,
)
from app.models.content import question_words
from app.models.enums import AttemptKind, AttemptStatus, Level, NotebookSource, QuestionKind
from app.schemas.quiz import (
    AnsweredOut,
    AnswerIn,
    AttemptOut,
    AttemptTestOut,
    FeedbackOut,
    LensSpanOut,
    LineOut,
    OptionOut,
    OtherOptionOut,
    PlacementOut,
    PlacementStepOut,
    ProgressOut,
    QuestionOut,
    SolvedOut,
    SummaryOut,
    SummaryQuestionOut,
    TestSummaryOut,
    WordCardOut,
)
from app.services import lens, lexicon, mix, placement

SECONDS_PER_QUESTION = 25
FIRST_REVIEW_AFTER = timedelta(days=1)
DEMO_LEVELS = (Level.A2, Level.B1)
REVIEW_MIN = 5
REVIEW_MAX = 10
_rng = random.SystemRandom()

NOT_FOUND_TEST = AppError(404, "test_not_found", "We couldn't find that test.")
NOT_FOUND_ATTEMPT = AppError(404, "attempt_not_found", "We couldn't find that test session.")


# --------------------------------------------------------------------------- helpers


def _active(questions: Iterable[Question]) -> list[Question]:
    return [q for q in questions if q.retired_at is None]


def _minutes(count: int) -> int:
    return max(1, math.ceil(count * SECONDS_PER_QUESTION / 60))


def _attempt_test(test: Test | None) -> AttemptTestOut | None:
    if test is None:
        return None
    return AttemptTestOut(slug=test.slug, title=test.title, level=test.level)


def question_out(question: Question, option_ids: Sequence[int] | None = None) -> QuestionOut:
    """The question without any hint of the answer. Options in the given order."""
    by_id = {o.id: o for o in question.options}
    order = list(option_ids) if option_ids is not None else list(by_id)
    return QuestionOut(
        id=question.id,
        kind=question.kind,
        scene=question.scene,
        context=[LineOut(**line) for line in question.context],
        prompt=question.prompt,
        options=[OptionOut(id=i, text=by_id[i].text) for i in order],
    )


def shuffled_option_ids(question: Question) -> list[int]:
    ids = [o.id for o in question.options]
    _rng.shuffle(ids)
    return ids


async def _lexicon_ids(
    db: AsyncSession, user_id: uuid.UUID | None, word_ids: list[int]
) -> set[int]:
    if user_id is None or not word_ids:
        return set()
    rows = await db.scalars(
        select(NotebookEntry.word_id).where(
            NotebookEntry.user_id == user_id, NotebookEntry.word_id.in_(word_ids)
        )
    )
    return set(rows)


def word_card(word: Word, in_lexicon: bool) -> WordCardOut:
    card = WordCardOut.model_validate(word)
    card.in_lexicon = in_lexicon
    return card


def build_feedback(
    question: Question,
    chosen: QuestionOption,
    in_lexicon: set[int],
    progress: ProgressOut | None = None,
) -> FeedbackOut:
    correct = next(o for o in question.options if o.is_correct)
    context = [lens.solve(line["line"], correct.text) for line in question.context]
    prompt = lens.solve(question.prompt, correct.text) if question.prompt else None
    spans = lens.find_spans(context, prompt, [(w.id, w.headword) for w in question.words])
    return FeedbackOut(
        question_id=question.id,
        is_correct=chosen.is_correct,
        chosen_option_id=chosen.id,
        correct_option_id=correct.id,
        correct_text=correct.text,
        chosen_why_wrong=None if chosen.is_correct else chosen.why_wrong,
        explanation=question.explanation,
        others=[
            OtherOptionOut(option_id=o.id, text=o.text, why_wrong=o.why_wrong or "")
            for o in question.options
            if not o.is_correct and o.id != chosen.id
        ],
        words=[word_card(w, w.id in in_lexicon) for w in question.words],
        solved=SolvedOut(context=context, prompt=prompt),
        lens=[LensSpanOut(**span.__dict__) for span in spans],
        progress=progress,
    )


async def _load_questions(db: AsyncSession, ids: Sequence[int]) -> dict[int, Question]:
    rows = await db.scalars(
        select(Question)
        .where(Question.id.in_(ids))
        .options(selectinload(Question.options), selectinload(Question.words))
    )
    return {q.id: q for q in rows}


# --------------------------------------------------------------------------- tests


async def list_tests(
    db: AsyncSession,
    user: User,
    *,
    level: Level | None = None,
    kind: QuestionKind | None = None,
    lang: str = "en",
) -> list[TestSummaryOut]:
    query = (
        select(Test)
        .where(Test.is_published.is_(True), Test.lang_code == lang)
        .options(selectinload(Test.questions))
        .order_by(Test.level, Test.title)
    )
    if level is not None:
        query = query.where(Test.level == level)
    tests = list(await db.scalars(query))
    if kind is not None:
        tests = [t for t in tests if any(q.kind == kind for q in _active(t.questions))]

    attempts = (
        await db.execute(
            select(Attempt.test_id, Attempt.id, Attempt.status, Attempt.score, Attempt.total)
            .where(Attempt.user_id == user.id, Attempt.kind == AttemptKind.NORMAL)
            .order_by(Attempt.started_at)
        )
    ).all()
    best: dict[int, tuple[int, int]] = {}
    open_attempt: dict[int, uuid.UUID] = {}
    for test_id, attempt_id, status, score, total in attempts:
        if test_id is None:
            continue
        if status == AttemptStatus.IN_PROGRESS:
            open_attempt[test_id] = attempt_id
        elif score is not None and (test_id not in best or score > best[test_id][0]):
            best[test_id] = (score, total)

    out = []
    for t in tests:
        questions = _active(t.questions)
        b = best.get(t.id)
        out.append(
            TestSummaryOut(
                slug=t.slug,
                title=t.title,
                theme=t.theme,
                level=t.level,
                description=t.description,
                question_count=len(questions),
                minutes=_minutes(len(questions)),
                kinds=sorted({q.kind for q in questions}),
                best_score=b[0] if b else None,
                best_total=b[1] if b else None,
                in_progress_attempt_id=open_attempt.get(t.id),
            )
        )
    return out


async def get_test(db: AsyncSession, user: User, slug: str) -> TestSummaryOut:
    for summary in await list_tests(db, user):
        if summary.slug == slug:
            return summary
    raise NOT_FOUND_TEST


# --------------------------------------------------------------------------- attempts


async def _attempt_out(db: AsyncSession, attempt: Attempt) -> AttemptOut:
    questions = await _load_questions(db, attempt.question_ids)
    answers = list(
        await db.scalars(select(AttemptAnswer).where(AttemptAnswer.attempt_id == attempt.id))
    )
    correct_ids = {
        qid: next(o.id for o in q.options if o.is_correct) for qid, q in questions.items()
    }
    test = await db.get(Test, attempt.test_id) if attempt.test_id else None
    return AttemptOut(
        id=attempt.id,
        kind=attempt.kind,
        status=attempt.status,
        test=_attempt_test(test),
        level=attempt.level,
        question_kind=attempt.question_kind,
        started_at=attempt.started_at,
        total=attempt.total,
        questions=[
            question_out(questions[qid], attempt.option_order[str(qid)])
            for qid in attempt.question_ids
        ],
        # Only answered questions reveal their correct option.
        answers=[
            AnsweredOut(
                question_id=a.question_id,
                option_id=a.option_id,
                is_correct=a.is_correct,
                correct_option_id=correct_ids[a.question_id],
            )
            for a in answers
        ],
    )


async def create_attempt(
    db: AsyncSession,
    user: User,
    questions: Sequence[Question],
    *,
    kind: AttemptKind,
    test: Test | None = None,
    total: int | None = None,
    level: Level | None = None,
    question_kind: QuestionKind | None = None,
) -> Attempt:
    attempt = Attempt(
        user_id=user.id,
        test_id=test.id if test else None,
        kind=kind,
        level=level,
        question_kind=question_kind,
        question_ids=[q.id for q in questions],
        option_order={str(q.id): shuffled_option_ids(q) for q in questions},
        total=total or len(questions),
    )
    db.add(attempt)
    await db.flush()
    await db.refresh(attempt)
    return attempt


async def start_attempt(db: AsyncSession, user: User, slug: str) -> tuple[AttemptOut, bool]:
    """Start a test, or return the unfinished attempt for it. Returns (attempt, created)."""
    test = await db.scalar(
        select(Test)
        .where(Test.slug == slug, Test.is_published.is_(True))
        .options(selectinload(Test.questions).selectinload(Question.options))
    )
    if test is None:
        raise NOT_FOUND_TEST

    existing = await db.scalar(
        select(Attempt).where(
            Attempt.user_id == user.id,
            Attempt.test_id == test.id,
            Attempt.kind == AttemptKind.NORMAL,
            Attempt.status == AttemptStatus.IN_PROGRESS,
        )
    )
    if existing is not None:
        return await _attempt_out(db, existing), False

    attempt = await create_attempt(
        db, user, _active(test.questions), kind=AttemptKind.NORMAL, test=test
    )
    await db.commit()
    return await _attempt_out(db, attempt), True


NOTHING_DUE = AppError(409, "nothing_due", "Nothing to review right now. Your words are resting.")


async def start_review(db: AsyncSession, user: User, now: datetime) -> tuple[AttemptOut, bool]:
    """A review built from the Lexicon: one question per due word (oldest first), 5-10 questions.

    With fewer than five due words, the words due soonest fill the review up. Returns the
    unfinished review instead, if there is one. Returns (attempt, created).
    """
    existing = await db.scalar(
        select(Attempt).where(
            Attempt.user_id == user.id,
            Attempt.kind == AttemptKind.REVIEW,
            Attempt.status == AttemptStatus.IN_PROGRESS,
        )
    )
    if existing is not None:
        return await _attempt_out(db, existing), False

    entries = list(
        await db.scalars(
            select(NotebookEntry)
            .where(NotebookEntry.user_id == user.id)
            .order_by(NotebookEntry.due_at, NotebookEntry.word_id)
        )
    )
    due = [e for e in entries if e.due_at <= now]
    if not due:
        raise NOTHING_DUE
    targets = due[:REVIEW_MAX]
    if len(targets) < REVIEW_MIN:
        targets += [e for e in entries if e.due_at > now][: REVIEW_MIN - len(targets)]

    rows = await db.execute(
        select(question_words.c.word_id, Question)
        .join(Question, Question.id == question_words.c.question_id)
        .join(Test, Test.id == Question.test_id)
        .where(
            question_words.c.word_id.in_([e.word_id for e in targets]),
            Question.retired_at.is_(None),
            Test.is_published.is_(True),
        )
        .options(selectinload(Question.options))
    )
    by_word: dict[int, list[Question]] = {}
    for word_id, question in rows:
        by_word.setdefault(word_id, []).append(question)

    chosen: list[Question] = []
    for entry in targets:
        options = [q for q in by_word.get(entry.word_id, []) if q not in chosen]
        if options:
            chosen.append(_rng.choice(options))
    if not chosen:
        raise NOTHING_DUE

    attempt = await create_attempt(db, user, chosen, kind=AttemptKind.REVIEW)
    await db.commit()
    return await _attempt_out(db, attempt), True


NO_QUESTIONS = AppError(409, "no_questions", "There are no questions to ask yet.")


async def start_placement(db: AsyncSession, user: User) -> tuple[AttemptOut, bool]:
    """Start the placement test (first question at A2), or return the unfinished one."""
    existing = await db.scalar(
        select(Attempt).where(
            Attempt.user_id == user.id,
            Attempt.kind == AttemptKind.PLACEMENT,
            Attempt.status == AttemptStatus.IN_PROGRESS,
        )
    )
    if existing is not None:
        return await _attempt_out(db, existing), False
    first = await placement.pick_question(db, placement.START, ())
    if first is None:
        raise NO_QUESTIONS
    attempt = await create_attempt(
        db, user, [first], kind=AttemptKind.PLACEMENT, total=placement.QUESTIONS
    )
    await db.commit()
    return await _attempt_out(db, attempt), True


async def start_mix(
    db: AsyncSession, user: User, level: Level | None, kind: QuestionKind | None = None
) -> tuple[AttemptOut, bool]:
    """Start a mix of 8 questions, or resume the open one with the same choice.

    `level` None means every level; `kind` None means every question type. Each choice
    keeps its own unfinished mix. Returns (attempt, created).
    """
    existing = await db.scalar(
        select(Attempt)
        .where(
            Attempt.user_id == user.id,
            Attempt.kind == AttemptKind.MIX,
            Attempt.status == AttemptStatus.IN_PROGRESS,
            Attempt.level.is_not_distinct_from(level),
            Attempt.question_kind.is_not_distinct_from(kind),
        )
        .order_by(Attempt.started_at.desc())
        .limit(1)
    )
    if existing is not None:
        return await _attempt_out(db, existing), False

    query = (
        select(Question, Test.level)
        .join(Test, Test.id == Question.test_id)
        .where(Test.is_published.is_(True), Question.retired_at.is_(None))
        .options(selectinload(Question.options))
    )
    if level is not None:
        query = query.where(Test.level == level)
    if kind is not None:
        query = query.where(Question.kind == kind)
    pool = [(question, lv) for question, lv in await db.execute(query)]
    if not pool:
        raise NO_QUESTIONS

    seen = dict(
        (
            await db.execute(
                select(AttemptAnswer.question_id, func.max(AttemptAnswer.answered_at))
                .join(Attempt, Attempt.id == AttemptAnswer.attempt_id)
                .where(Attempt.user_id == user.id)
                .group_by(AttemptAnswer.question_id)
            )
        ).all()
    )

    # Spread over the levels; at one level over the kinds, or over the tests for one kind.
    def group(p: tuple[Question, Level]) -> object:
        if level is None:
            return p[1]
        return p[0].test_id if kind is not None else mix.kind_group(p[0].kind)

    chosen = mix.pick(pool, group=group, last_seen=lambda p: seen.get(p[0].id))
    attempt = await create_attempt(
        db, user, [q for q, _ in chosen], kind=AttemptKind.MIX, level=level, question_kind=kind
    )
    await db.commit()
    return await _attempt_out(db, attempt), True


async def _placement_next(
    db: AsyncSession, attempt: Attempt, question: Question, correct: bool, answered: int
) -> Question | None:
    """Add the next placement question to the attempt; None when the walk is over."""
    if answered >= attempt.total:
        return None
    level = (await placement.levels_of(db, [question.id]))[question.id]
    nxt = await placement.pick_question(
        db, placement.step(level, correct), set(attempt.question_ids)
    )
    if nxt is None:  # the bank ran out: the walk ends here
        attempt.total = answered
        return None
    attempt.question_ids = [*attempt.question_ids, nxt.id]
    attempt.option_order = {**attempt.option_order, str(nxt.id): shuffled_option_ids(nxt)}
    return nxt


async def _placement_result(
    db: AsyncSession, attempt: Attempt, answers: dict[int, AttemptAnswer]
) -> PlacementOut:
    levels = await placement.levels_of(db, attempt.question_ids)
    steps = [
        (levels[qid], answers[qid].is_correct) for qid in attempt.question_ids if qid in answers
    ]
    return PlacementOut(
        level=placement.estimate(steps),
        steps=[PlacementStepOut(level=lv, is_correct=ok) for lv, ok in steps],
    )


async def _owned_attempt(
    db: AsyncSession, user: User, attempt_id: uuid.UUID, *, lock: bool = False
) -> Attempt:
    query = select(Attempt).where(Attempt.id == attempt_id, Attempt.user_id == user.id)
    if lock:
        query = query.with_for_update()
    attempt = await db.scalar(query)
    if attempt is None:
        raise NOT_FOUND_ATTEMPT
    return attempt


async def get_attempt(db: AsyncSession, user: User, attempt_id: uuid.UUID) -> AttemptOut:
    return await _attempt_out(db, await _owned_attempt(db, user, attempt_id))


async def answer(
    db: AsyncSession, user: User, attempt_id: uuid.UUID, body: AnswerIn, now: datetime
) -> FeedbackOut:
    attempt = await _owned_attempt(db, user, attempt_id, lock=True)
    if attempt.status != AttemptStatus.IN_PROGRESS:
        raise AppError(409, "attempt_finished", "This test is already finished.")
    if body.question_id not in attempt.question_ids:
        raise AppError(422, "question_not_in_attempt", "This question is not part of this test.")
    if body.option_id not in attempt.option_order[str(body.question_id)]:
        raise AppError(422, "invalid_option", "That answer is not one of the options.")

    already = await db.scalar(
        select(AttemptAnswer.id).where(
            AttemptAnswer.attempt_id == attempt.id,
            AttemptAnswer.question_id == body.question_id,
        )
    )
    if already is not None:
        raise AppError(409, "already_answered", "You already answered this question.")

    question = (await _load_questions(db, [body.question_id]))[body.question_id]
    chosen = next(o for o in question.options if o.id == body.option_id)
    db.add(
        AttemptAnswer(
            attempt_id=attempt.id,
            question_id=question.id,
            option_id=chosen.id,
            is_correct=chosen.is_correct,
            time_ms=body.time_ms,
        )
    )
    try:
        await db.flush()
    except IntegrityError as exc:  # a parallel request won the race
        await db.rollback()
        raise AppError(409, "already_answered", "You already answered this question.") from exc

    answered, correct = (
        await db.execute(
            select(
                func.count(),
                func.count().filter(AttemptAnswer.is_correct.is_(True)),
            ).where(AttemptAnswer.attempt_id == attempt.id)
        )
    ).one()
    word_ids = [w.id for w in question.words]
    if attempt.kind == AttemptKind.REVIEW:  # the schedule moves with every review answer
        # A word taught by two questions of this review moves once: on its first answer.
        seen = set(
            await db.scalars(
                select(question_words.c.word_id)
                .join(AttemptAnswer, AttemptAnswer.question_id == question_words.c.question_id)
                .where(
                    AttemptAnswer.attempt_id == attempt.id,
                    AttemptAnswer.question_id != question.id,
                )
            )
        )
        fresh = [w for w in word_ids if w not in seen]
        await lexicon.apply_review(db, user.id, fresh, correct=chosen.is_correct, now=now)
    nxt = None
    if attempt.kind == AttemptKind.PLACEMENT:
        nxt = await _placement_next(db, attempt, question, chosen.is_correct, answered)
    in_lexicon = await _lexicon_ids(db, user.id, word_ids)
    await db.commit()
    feedback = build_feedback(
        question,
        chosen,
        in_lexicon,
        ProgressOut(answered=answered, correct=correct, total=attempt.total),
    )
    if nxt is not None:
        feedback.next_question = question_out(nxt, attempt.option_order[str(nxt.id)])
    return feedback


async def add_to_lexicon(
    db: AsyncSession,
    user_id: uuid.UUID,
    word_ids: Iterable[int],
    now: datetime,
    source: NotebookSource,
) -> None:
    """Add words (due tomorrow). A word already there is brought forward, never pushed back."""
    rows = [
        {
            "user_id": user_id,
            "word_id": wid,
            "source": source,
            "due_at": now + FIRST_REVIEW_AFTER,
        }
        for wid in sorted(set(word_ids))
    ]
    if not rows:
        return
    stmt = insert(NotebookEntry).values(rows)
    stmt = stmt.on_conflict_do_update(
        index_elements=[NotebookEntry.user_id, NotebookEntry.word_id],
        set_={"due_at": func.least(NotebookEntry.due_at, stmt.excluded.due_at)},
    )
    await db.execute(stmt)


async def finish(db: AsyncSession, user: User, attempt_id: uuid.UUID, now: datetime) -> SummaryOut:
    """Finish the attempt and return its summary. Calling it again returns the same summary."""
    attempt = await _owned_attempt(db, user, attempt_id, lock=True)
    answers = {
        a.question_id: a
        for a in await db.scalars(
            select(AttemptAnswer).where(AttemptAnswer.attempt_id == attempt.id)
        )
    }
    missing = max(
        len([qid for qid in attempt.question_ids if qid not in answers]),
        attempt.total - len(answers),
    )
    if missing and attempt.status == AttemptStatus.IN_PROGRESS:
        raise AppError(
            409,
            "unanswered_questions",
            f"Answer all questions first ({missing} left).",
        )

    questions = await _load_questions(db, attempt.question_ids)
    wrong_words = {
        w.id: w for qid, a in answers.items() if not a.is_correct for w in questions[qid].words
    }

    best_before = None
    if attempt.test_id is not None:
        best_before = await db.scalar(
            select(func.max(Attempt.score)).where(
                Attempt.user_id == user.id,
                Attempt.test_id == attempt.test_id,
                Attempt.kind == AttemptKind.NORMAL,
                Attempt.status == AttemptStatus.FINISHED,
                Attempt.id != attempt.id,
            )
        )

    result = None
    if attempt.kind == AttemptKind.PLACEMENT:
        result = await _placement_result(db, attempt, answers)
        # Placement questions go above and below the learner's level on purpose:
        # its mistakes say where the level is, not which words to learn.
        wrong_words = {}

    if attempt.status == AttemptStatus.IN_PROGRESS:
        attempt.score = sum(a.is_correct for a in answers.values())
        attempt.status = AttemptStatus.FINISHED
        attempt.finished_at = now
        # Reviews schedule words as they are answered; a placement adds none (see above).
        if attempt.kind in (AttemptKind.NORMAL, AttemptKind.MIX):
            await add_to_lexicon(db, user.id, wrong_words, now, NotebookSource.MISTAKE)
        if result is not None:
            user.level = result.level
        await db.commit()

    test = await db.get(Test, attempt.test_id) if attempt.test_id else None
    reviewed = []
    if attempt.kind == AttemptKind.REVIEW:
        reviewed = await lexicon.reviewed_words(
            db,
            user.id,
            {qid: a.is_correct for qid, a in answers.items()},
            {qid: list(q.words) for qid, q in questions.items()},
        )
        wrong_words = {}  # a review adds nothing: the words are already in the Lexicon
    in_lexicon = await _lexicon_ids(db, user.id, list(wrong_words))
    text_of = {o.id: o.text for q in questions.values() for o in q.options}
    correct_of = {q.id: next(o.text for o in q.options if o.is_correct) for q in questions.values()}
    assert attempt.finished_at is not None and attempt.score is not None
    return SummaryOut(
        attempt_id=attempt.id,
        kind=attempt.kind,
        test=_attempt_test(test),
        level=attempt.level,
        question_kind=attempt.question_kind,
        score=attempt.score,
        total=attempt.total,
        best_before=best_before,
        questions=[
            SummaryQuestionOut(
                question_id=qid,
                kind=questions[qid].kind,
                is_correct=answers[qid].is_correct,
                chosen_text=text_of[answers[qid].option_id],
                correct_text=correct_of[qid],
            )
            for qid in attempt.question_ids
        ],
        added_words=[word_card(w, w.id in in_lexicon) for w in wrong_words.values()],
        reviewed=reviewed,
        placement=result,
        finished_at=attempt.finished_at,
    )


async def summary(db: AsyncSession, user: User, attempt_id: uuid.UUID) -> SummaryOut:
    """The summary of a finished attempt (the results page reads this)."""
    attempt = await _owned_attempt(db, user, attempt_id)
    if attempt.status != AttemptStatus.FINISHED:
        raise AppError(409, "attempt_not_finished", "This test is not finished yet.")
    assert attempt.finished_at is not None
    return await finish(db, user, attempt_id, attempt.finished_at)


# --------------------------------------------------------------------------- words and demo


async def word_of_the_day(db: AsyncSession, today: date, lang: str = "en") -> WordCardOut:
    words = list(
        await db.scalars(
            select(Word)
            .where(Word.lang_code == lang, Word.origin_note.is_not(None))
            .order_by(Word.id)
        )
    ) or list(await db.scalars(select(Word).where(Word.lang_code == lang).order_by(Word.id)))
    if not words:
        raise AppError(404, "no_words", "There are no words yet.")
    return word_card(words[today.toordinal() % len(words)], False)


async def get_word(db: AsyncSession, user: User, word_id: int) -> WordCardOut:
    word = await db.get(Word, word_id)
    if word is None:
        raise AppError(404, "word_not_found", "We couldn't find that word.")
    return word_card(word, bool(await _lexicon_ids(db, user.id, [word.id])))


async def _demo_pool(db: AsyncSession) -> list[Question]:
    """The first question of each published A2/B1 test: public, so its answer may be too."""
    rows = await db.scalars(
        select(Question)
        .join(Test)
        .where(
            Test.is_published.is_(True),
            Test.level.in_(DEMO_LEVELS),
            Question.retired_at.is_(None),
            Question.position == 0,
        )
        .options(selectinload(Question.options), selectinload(Question.words))
        .order_by(Question.id)
    )
    return list(rows)


async def demo_question(db: AsyncSession) -> tuple[QuestionOut, Level]:
    pool = await _demo_pool(db)
    if not pool:
        raise AppError(404, "no_demo", "There is no demo question yet.")
    question = _rng.choice(pool)
    test = await db.get(Test, question.test_id)
    assert test is not None
    return question_out(question, shuffled_option_ids(question)), test.level


async def demo_answer(db: AsyncSession, question_id: int, option_id: int) -> FeedbackOut:
    question = next((q for q in await _demo_pool(db) if q.id == question_id), None)
    if question is None:
        raise AppError(404, "demo_not_found", "That demo question is not available.")
    chosen = next((o for o in question.options if o.id == option_id), None)
    if chosen is None:
        raise AppError(422, "invalid_option", "That answer is not one of the options.")
    return build_feedback(question, chosen, set())

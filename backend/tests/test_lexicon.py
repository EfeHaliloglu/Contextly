"""Lexicon API and reviews (M8 gate: a missed word comes back in /review a day later)."""

from datetime import UTC, datetime, timedelta
from typing import Any

import time_machine
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.config import Settings
from app.core.cookies import CSRF_COOKIE
from app.main import create_app
from app.models import NotebookEntry, Question
from tests.conftest import make_client, register
from tests.test_quiz import B1, answer, code, start

DAY0 = datetime(2026, 12, 11, 9, 0, tzinfo=UTC)


async def _correct_option(db: AsyncSession, question: dict[str, Any]) -> int:
    q = await db.scalar(
        select(Question)
        .where(Question.id == question["id"])
        .options(selectinload(Question.options))
    )
    assert q is not None
    right = next(o.id for o in q.options if o.is_correct)
    return next(i for i, o in enumerate(question["options"]) if o["id"] == right)


async def _wrong_option(db: AsyncSession, question: dict[str, Any]) -> int:
    return (await _correct_option(db, question) + 1) % len(question["options"])


async def _next_day(clock: Any, client: AsyncClient) -> None:
    """A day later the access token has expired: refresh like the app does."""
    clock.shift(timedelta(days=1, minutes=1))
    refreshed = await client.post("/api/v1/auth/refresh")
    assert refreshed.status_code == 200, refreshed.text
    client.headers["x-csrf-token"] = client.cookies[CSRF_COOKIE]


async def _miss_first_question(client: AsyncClient, db: AsyncSession) -> set[int]:
    """Finish B1 with only the first answer wrong. Returns the missed words."""
    attempt = await start(client, B1)
    missed: set[int] = set()
    for i, q in enumerate(attempt["questions"]):
        option = await (_wrong_option if i == 0 else _correct_option)(db, q)
        feedback = (await answer(client, attempt, i, option)).json()
        if i == 0:
            missed = {w["id"] for w in feedback["words"]}
    summary = (await client.post(f"/api/v1/attempts/{attempt['id']}/finish")).json()
    assert {w["id"] for w in summary["added_words"]} == missed
    return missed


async def test_a_missed_word_comes_back_in_review_a_day_later(bank: AsyncSession) -> None:
    # Sign up inside the travelled clock, so the session is valid at that time.
    with time_machine.travel(DAY0, tick=False) as clock:
        async with make_client() as learner:
            await register(learner, "review@example.com")
            missed = await _miss_first_question(learner, bank)
            assert missed

            lex = (await learner.get("/api/v1/notebook")).json()
            assert lex["counts"] == {
                "total": len(missed),
                "due": 0,
                "learning": len(missed),
                "learned": 0,
            }
            assert {e["word"]["id"] for e in lex["entries"]} == missed
            assert all(e["source"] == "mistake" and e["tests"] == [B1] for e in lex["entries"])
            assert B1 in lex["tests"]
            assert (await learner.get("/api/v1/notebook?due=true")).json()["entries"] == []

            early = await learner.post("/api/v1/review")
            assert early.status_code == 409 and code(early) == "nothing_due"

            await _next_day(clock, learner)
            due = (await learner.get("/api/v1/notebook?due=true")).json()
            assert {e["word"]["id"] for e in due["entries"]} == missed

            response = await learner.post("/api/v1/review")
            assert response.status_code == 201, response.text
            review = response.json()
            assert review["kind"] == "review" and review["test"] is None
            assert 1 <= len(review["questions"]) <= 10
            again = await learner.post("/api/v1/review")
            assert again.status_code == 200 and again.json()["id"] == review["id"]

            # Right answers move the words on: 1 -> 3 days.
            for i, q in enumerate(review["questions"]):
                await answer(learner, review, i, await _correct_option(bank, q))
            summary = (await learner.post(f"/api/v1/attempts/{review['id']}/finish")).json()
            assert summary["kind"] == "review" and summary["added_words"] == []
            reviewed = {r["word_id"]: r for r in summary["reviewed"]}
            assert missed <= set(reviewed)
            assert all(
                reviewed[w]["interval_days"] == 3 and reviewed[w]["is_correct"] for w in missed
            )

            after = (await learner.get("/api/v1/notebook")).json()
            assert after["counts"]["due"] == 0
            assert after["next_due_at"] is not None


async def test_a_wrong_review_answer_resets_the_word(bank: AsyncSession) -> None:
    with time_machine.travel(DAY0, tick=False) as clock:
        async with make_client() as learner:
            await register(learner, "reset@example.com")
            missed = await _miss_first_question(learner, bank)
            await _next_day(clock, learner)
            review = (await learner.post("/api/v1/review")).json()
            for i, q in enumerate(review["questions"]):
                await answer(learner, review, i, await _wrong_option(bank, q))

            entries = {e.word_id: e for e in await bank.scalars(select(NotebookEntry))}
            for wid in missed:
                e = entries[wid]
                await bank.refresh(e)
                assert e.interval_days == 1 and e.lapses == 1 and e.reps == 1
                assert abs(e.ease - 2.3) < 1e-9
                assert e.due_at == DAY0 + timedelta(days=2, minutes=1)


async def test_add_and_remove_words_by_hand(learner: AsyncClient, bank: AsyncSession) -> None:
    word_id = (await learner.get("/api/v1/words/today")).json()["id"]
    added = await learner.post("/api/v1/notebook", json={"word_id": word_id})
    assert added.status_code == 201, added.text
    entry = added.json()
    assert entry["source"] == "manual" and entry["status"] == "learning"
    assert entry["word"]["in_lexicon"] is True

    twice = await learner.post("/api/v1/notebook", json={"word_id": word_id})
    assert twice.status_code == 200
    assert (await learner.get("/api/v1/notebook")).json()["counts"]["total"] == 1

    missing = await learner.post("/api/v1/notebook", json={"word_id": 999999})
    assert missing.status_code == 404

    removed = await learner.delete(f"/api/v1/notebook/{word_id}")
    assert removed.status_code == 204
    gone = await learner.delete(f"/api/v1/notebook/{word_id}")
    assert gone.status_code == 404 and code(gone) == "not_in_lexicon"


async def test_lexicon_needs_login(bank: AsyncSession, client: AsyncClient) -> None:
    assert (await client.get("/api/v1/notebook")).status_code == 401
    assert (await client.post("/api/v1/review")).status_code in (401, 403)


async def test_the_test_clock_moves_only_one_learners_schedule(bank: AsyncSession) -> None:
    async with make_client() as a, make_client() as b:
        await register(a, "clock-a@example.com")
        await register(b, "clock-b@example.com")
        missed_a = await _miss_first_question(a, bank)
        await _miss_first_question(b, bank)

        moved = await a.post("/api/v1/_test/clock", json={"days": 1})
        assert moved.status_code == 200 and moved.json() == {"days": 1}
        due_a = (await a.get("/api/v1/notebook?due=true")).json()["entries"]
        assert {e["word"]["id"] for e in due_a} == missed_a
        assert (await b.get("/api/v1/notebook?due=true")).json()["entries"] == []


async def test_the_test_clock_exists_only_in_tests(bank: AsyncSession) -> None:

    app = create_app(Settings(app_env="production"))
    async with make_client(app) as learner:
        await register(learner, "clock-prod@example.com")
        response = await learner.post("/api/v1/_test/clock", json={"days": 1})
        assert response.status_code == 404

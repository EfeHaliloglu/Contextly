"""Adaptive placement: the staircase rules, and a whole placement through the API."""

from typing import Any

from httpx import AsyncClient
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import NotebookEntry
from app.models.enums import Level
from app.services import placement
from tests.test_lexicon import _correct_option, _wrong_option
from tests.test_quiz import FORBIDDEN_KEYS, _keys, code

A1, A2, B1, B2, C1 = list(Level)


def test_each_answer_moves_one_level() -> None:
    assert placement.step(A2, True) == B1
    assert placement.step(A2, False) == A1
    assert placement.step(C1, True) == C1
    assert placement.step(A1, False) == A1


def test_the_estimate_needs_every_level_below_it() -> None:
    assert placement.estimate([]) == A2
    # Steady climb to the top: C1.
    climb = [(A2, True), (B1, True), (B2, True)] + [(C1, True)] * 7
    assert placement.estimate(climb) == C1
    # Always wrong: one level below the lowest level asked.
    assert placement.estimate([(A2, False)] + [(A1, False)] * 9) == A1
    assert placement.estimate([(A2, False)] * 10) == A1  # a bank without A1 questions
    # Bouncing between B1 (right) and B2 (wrong): B1.
    bounce = [(A2, True), (B1, True)] + [(B2, False), (B1, True)] * 4
    assert placement.estimate(bounce) == B1
    # Missing the easy questions, then two lucky ones higher up: still low.
    lucky = [(A2, False)] * 7 + [(A2, True), (B1, False), (B1, True)]
    assert placement.estimate(lucky) == A1
    # One careless slip early does not pull a strong learner down.
    slip = [(A2, False), (A1, True), (A2, True), (B1, True), (B2, True)]
    slip += [(C1, False), (B2, True), (C1, False), (B2, True), (C1, False)]
    assert placement.estimate(slip) == B2


def test_nearest_levels_prefer_the_lower_one_on_a_tie() -> None:
    assert placement.nearest_levels(B2) == [B2, B1, C1, A2, A1]
    assert placement.nearest_levels(A1)[:2] == [A1, A2]


async def _take(learner: AsyncClient, bank: AsyncSession, right: bool) -> dict[str, Any]:
    started = await learner.post("/api/v1/placement")
    assert started.status_code == 201, started.text
    attempt = started.json()
    assert attempt["kind"] == "placement" and attempt["total"] == 10
    assert len(attempt["questions"]) == 1
    again = await learner.post("/api/v1/placement")
    assert again.status_code == 200 and again.json()["id"] == attempt["id"]

    question = attempt["questions"][0]
    for i in range(10):
        pick = await (_correct_option if right else _wrong_option)(bank, question)
        response = await learner.post(
            f"/api/v1/attempts/{attempt['id']}/answers",
            json={"question_id": question["id"], "option_id": question["options"][pick]["id"]},
        )
        assert response.status_code == 200, response.text
        feedback = response.json()
        assert feedback["progress"] == {
            "answered": i + 1,
            "correct": (i + 1) if right else 0,
            "total": 10,
        }
        nxt = feedback["next_question"]
        if i == 9:
            assert nxt is None
            break
        assert nxt is not None and not (_keys(nxt) & FORBIDDEN_KEYS)
        question = nxt

    early = await learner.post(f"/api/v1/attempts/{attempt['id']}/finish")
    assert early.status_code == 200, early.text
    summary: dict[str, Any] = early.json()
    return summary


async def test_a_strong_learner_climbs(learner: AsyncClient, bank: AsyncSession) -> None:
    summary = await _take(learner, bank, right=True)
    result = summary["placement"]
    # Always right: A2, B1, B2, then C1 until the end.
    assert [s["level"] for s in result["steps"]] == ["A2", "B1", "B2"] + ["C1"] * 7
    assert all(s["is_correct"] for s in result["steps"])
    assert result["level"] == "C1"
    assert summary["added_words"] == []
    assert (await learner.get("/api/v1/me")).json()["level"] == "C1"
    # Placement mistakes never fill the Lexicon.
    assert await bank.scalar(select(func.count()).select_from(NotebookEntry)) == 0


async def test_a_beginner_stays_low(learner: AsyncClient, bank: AsyncSession) -> None:
    summary = await _take(learner, bank, right=False)
    assert [s["level"] for s in summary["placement"]["steps"]] == ["A2"] + ["A1"] * 9
    assert summary["placement"]["level"] == "A1"
    assert summary["score"] == 0
    assert await bank.scalar(select(func.count()).select_from(NotebookEntry)) == 0


async def test_placement_cannot_finish_early(learner: AsyncClient, bank: AsyncSession) -> None:
    attempt = (await learner.post("/api/v1/placement")).json()
    q = attempt["questions"][0]
    await learner.post(
        f"/api/v1/attempts/{attempt['id']}/answers",
        json={"question_id": q["id"], "option_id": q["options"][0]["id"]},
    )
    early = await learner.post(f"/api/v1/attempts/{attempt['id']}/finish")
    assert early.status_code == 409 and code(early) == "unanswered_questions"
    resumed = (await learner.get(f"/api/v1/attempts/{attempt['id']}")).json()
    assert len(resumed["questions"]) == 2 and len(resumed["answers"]) == 1

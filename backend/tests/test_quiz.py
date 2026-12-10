"""Test engine API: a whole test solved through the API, and no answer leaks before answering."""

import json
from datetime import UTC, datetime, timedelta
from typing import Any

import pytest
import time_machine
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.content.checker import check_bank
from app.content.importer import import_bank
from app.core.cookies import CSRF_COOKIE
from app.core.paths import CONTENT_DIR
from app.models import NotebookEntry, Question
from app.services import lens
from tests.conftest import make_client

B1 = "b1-series-night"
A2 = "a2-coffee-break"


async def _register(client: AsyncClient, email: str) -> None:
    response = await client.post(
        "/api/v1/auth/register",
        json={"display_name": "Learner", "email": email, "password": "long enough pass"},
    )
    assert response.status_code == 201, response.text
    client.headers["x-csrf-token"] = client.cookies[CSRF_COOKIE]


@pytest.fixture
async def bank(db: AsyncSession) -> AsyncSession:
    await import_bank(db, check_bank(CONTENT_DIR))
    await db.commit()
    return db


@pytest.fixture
async def learner(bank: AsyncSession) -> Any:
    async with make_client() as c:
        await _register(c, "learner@example.com")
        yield c


@pytest.fixture
async def secrets(bank: AsyncSession) -> dict[int, dict[str, Any]]:
    """What must stay hidden, per question id."""
    rows = await bank.scalars(select(Question).options(selectinload(Question.options)))
    return {
        q.id: {
            "correct": next(o.id for o in q.options if o.is_correct),
            "texts": [q.explanation] + [o.why_wrong for o in q.options if o.why_wrong],
        }
        for q in rows
    }


async def start(client: AsyncClient, slug: str = B1) -> dict[str, Any]:
    response = await client.post(f"/api/v1/tests/{slug}/attempts")
    assert response.status_code in (200, 201), response.text
    body: dict[str, Any] = response.json()
    return body


async def answer(client: AsyncClient, attempt: dict[str, Any], i: int, option: int = 0) -> Any:
    q = attempt["questions"][i]
    return await client.post(
        f"/api/v1/attempts/{attempt['id']}/answers",
        json={"question_id": q["id"], "option_id": q["options"][option]["id"], "time_ms": 4200},
    )


def code(response: Any) -> str:
    return str(response.json()["error"]["code"])


# --------------------------------------------------------------------------- listing


async def test_list_tests_with_filters(learner: AsyncClient) -> None:
    tests = (await learner.get("/api/v1/tests")).json()
    assert [t["slug"] for t in tests] == [A2, B1]
    b1 = tests[1]
    assert b1["question_count"] == 8
    assert b1["minutes"] == 4
    assert set(b1["kinds"]) == {"daily", "scene", "grammar", "vocab", "idiom"}
    assert b1["best_score"] is None and b1["in_progress_attempt_id"] is None

    assert [t["slug"] for t in (await learner.get("/api/v1/tests?level=A2")).json()] == [A2]
    assert len((await learner.get("/api/v1/tests?kind=vocab")).json()) == 2
    assert (await learner.get("/api/v1/tests?kind=error_hunt")).json() == []
    assert (await learner.get("/api/v1/tests/nope")).status_code == 404


async def test_tests_need_login(bank: AsyncSession, client: AsyncClient) -> None:
    response = await client.get("/api/v1/tests")
    assert response.status_code == 401
    assert code(response) == "not_authenticated"


# --------------------------------------------------------------------------- a whole test


async def test_solve_a_whole_test_through_the_api(learner: AsyncClient, bank: AsyncSession) -> None:
    attempt = await start(learner)
    assert len(attempt["questions"]) == 8
    assert all(len(q["options"]) == 5 for q in attempt["questions"])

    early = await learner.get(f"/api/v1/attempts/{attempt['id']}/summary")
    assert early.status_code == 409 and code(early) == "attempt_not_finished"

    in_progress = (await learner.get(f"/api/v1/tests/{B1}")).json()
    assert in_progress["in_progress_attempt_id"] == attempt["id"]

    feedback = []
    for i in range(8):
        response = await answer(learner, attempt, i, option=i % 5)
        assert response.status_code == 200, response.text
        feedback.append(response.json())
    assert feedback[-1]["progress"] == {
        "answered": 8,
        "correct": sum(f["is_correct"] for f in feedback),
        "total": 8,
    }

    summary = (await learner.post(f"/api/v1/attempts/{attempt['id']}/finish")).json()
    finished_at = datetime.fromisoformat(summary["finished_at"])
    score = sum(f["is_correct"] for f in feedback)
    assert summary["score"] == score and summary["total"] == 8
    assert [q["is_correct"] for q in summary["questions"]] == [f["is_correct"] for f in feedback]

    wrong_word_ids = {w["id"] for f in feedback if not f["is_correct"] for w in f["words"]}
    assert {w["id"] for w in summary["added_words"]} == wrong_word_ids
    assert all(w["in_lexicon"] for w in summary["added_words"])
    entries = list(await bank.scalars(select(NotebookEntry)))
    assert {e.word_id for e in entries} == wrong_word_ids
    assert all(e.due_at == finished_at + timedelta(days=1) for e in entries)  # due tomorrow

    listed = (await learner.get(f"/api/v1/tests/{B1}")).json()
    assert listed["best_score"] == score and listed["in_progress_attempt_id"] is None

    again = await learner.post(f"/api/v1/attempts/{attempt['id']}/finish")
    assert again.status_code == 200 and again.json()["score"] == score

    read = await learner.get(f"/api/v1/attempts/{attempt['id']}/summary")
    assert read.status_code == 200 and read.json() == summary  # the results page reads this


async def test_feedback_for_wrong_and_right_answers(
    learner: AsyncClient, secrets: dict[int, dict[str, Any]]
) -> None:
    attempt = await start(learner)
    q0 = attempt["questions"][0]
    correct = secrets[q0["id"]]["correct"]
    wrong = next(o["id"] for o in q0["options"] if o["id"] != correct)

    response = await learner.post(
        f"/api/v1/attempts/{attempt['id']}/answers",
        json={"question_id": q0["id"], "option_id": wrong},
    )
    body = response.json()
    assert body["is_correct"] is False
    assert body["correct_option_id"] == correct
    assert body["chosen_why_wrong"]
    assert body["explanation"]
    assert len(body["others"]) == 3  # 5 options - the answer - your choice
    assert body["words"] and body["words"][0]["definition"]

    q1 = attempt["questions"][1]
    right = await learner.post(
        f"/api/v1/attempts/{attempt['id']}/answers",
        json={"question_id": q1["id"], "option_id": secrets[q1["id"]]["correct"]},
    )
    assert right.json()["is_correct"] is True
    assert right.json()["chosen_why_wrong"] is None
    assert len(right.json()["others"]) == 4


async def test_context_lens_marks_the_taught_words(learner: AsyncClient) -> None:
    attempt = await start(learner)
    feedback = (await answer(learner, attempt, 0)).json()  # "I'll ___ early tonight."
    solved = feedback["solved"]["context"]
    assert "turn in" in solved[1]
    marked = {solved[s["index"]][s["start"] : s["end"]] for s in feedback["lens"]}
    assert marked == {"turn in", "exhausted"}


def test_lens_matches_flexible_forms() -> None:
    spans = lens.find_spans(
        ["I'm asking you to give me a chance.", "We're running out of fuel."],
        None,
        [(1, "give someone a chance"), (2, "run out of")],
    )
    texts = [
        ["I'm asking you to give me a chance.", "We're running out of fuel."][s.index][
            s.start : s.end
        ]
        for s in spans
    ]
    assert texts == ["give me a chance", "running out of"]


# --------------------------------------------------------------------------- rules


async def test_answer_rules(learner: AsyncClient) -> None:
    attempt = await start(learner)
    url = f"/api/v1/attempts/{attempt['id']}"
    assert (await answer(learner, attempt, 0)).status_code == 200

    second = await answer(learner, attempt, 0, option=1)
    assert second.status_code == 409 and code(second) == "already_answered"

    q1, q2 = attempt["questions"][1], attempt["questions"][2]
    foreign = await learner.post(
        f"{url}/answers", json={"question_id": q1["id"], "option_id": q2["options"][0]["id"]}
    )
    assert foreign.status_code == 422 and code(foreign) == "invalid_option"

    unknown = await learner.post(f"{url}/answers", json={"question_id": 999999, "option_id": 1})
    assert unknown.status_code == 422 and code(unknown) == "question_not_in_attempt"

    early = await learner.post(f"{url}/finish")
    assert early.status_code == 409 and code(early) == "unanswered_questions"

    for i in range(1, 8):
        await answer(learner, attempt, i)
    assert (await learner.post(f"{url}/finish")).status_code == 200
    late = await answer(learner, attempt, 0, option=2)
    assert late.status_code == 409 and code(late) == "attempt_finished"


async def test_starting_twice_resumes_with_the_same_order(learner: AsyncClient) -> None:
    first = await start(learner)
    await answer(learner, first, 0)
    again = await learner.post(f"/api/v1/tests/{B1}/attempts")
    assert again.status_code == 200
    assert again.json()["id"] == first["id"]

    resumed = (await learner.get(f"/api/v1/attempts/{first['id']}")).json()
    order = [[o["id"] for o in q["options"]] for q in resumed["questions"]]
    assert order == [[o["id"] for o in q["options"]] for q in first["questions"]]
    assert [a["question_id"] for a in resumed["answers"]] == [first["questions"][0]["id"]]


async def test_options_are_shuffled_per_attempt(bank: AsyncSession) -> None:
    orders = set()
    for n in range(6):
        async with make_client() as c:
            await _register(c, f"shuffle{n}@example.com")
            attempt = await start(c)
            orders.add(tuple(tuple(o["id"] for o in q["options"]) for q in attempt["questions"]))
    assert len(orders) > 1


async def test_someone_elses_attempt_is_not_found(learner: AsyncClient, bank: AsyncSession) -> None:
    attempt = await start(learner)
    async with make_client() as other:
        await _register(other, "other@example.com")
        assert (await other.get(f"/api/v1/attempts/{attempt['id']}")).status_code == 404
        assert (await answer(other, attempt, 0)).status_code == 404


# --------------------------------------------------------------------------- leak test


FORBIDDEN_KEYS = {"is_correct", "correct", "explanation", "why_wrong", "correct_option_id"}


def _keys(value: Any) -> set[str]:
    if isinstance(value, dict):
        return set(value) | {k for v in value.values() for k in _keys(v)}
    if isinstance(value, list):
        return {k for v in value for k in _keys(v)}
    return set()


def assert_no_leak(body: dict[str, Any], secrets: dict[int, dict[str, Any]], hidden: set[int]):
    """Nothing about the `hidden` (unanswered) questions' answers may appear."""
    for q in body["questions"]:
        assert not (_keys(q) & FORBIDDEN_KEYS), q
    dumped = json.dumps(body)
    for qid in hidden:
        for text in secrets[qid]["texts"]:
            assert json.dumps(text)[1:-1] not in dumped, f"leaked: {text}"
        assert all(a["question_id"] != qid for a in body.get("answers", []))


async def test_no_answer_leaks_before_answering(
    learner: AsyncClient, secrets: dict[int, dict[str, Any]]
) -> None:
    started = await start(learner)
    all_ids = {q["id"] for q in started["questions"]}
    assert started["answers"] == []
    assert_no_leak(started, secrets, all_ids)

    await answer(learner, started, 0)
    await answer(learner, started, 1)
    resumed = (await learner.get(f"/api/v1/attempts/{started['id']}")).json()
    answered = {q["id"] for q in started["questions"][:2]}
    assert_no_leak(resumed, secrets, all_ids - answered)
    assert {a["question_id"] for a in resumed["answers"]} == answered


async def test_demo_question_does_not_leak(
    bank: AsyncSession, client: AsyncClient, secrets: dict[int, dict[str, Any]]
) -> None:
    body = (await client.get("/api/v1/demo/question")).json()
    question = body["question"]
    assert not (_keys(question) & FORBIDDEN_KEYS)
    dumped = json.dumps(body)
    assert all(json.dumps(t)[1:-1] not in dumped for t in secrets[question["id"]]["texts"])


# --------------------------------------------------------------------------- demo and words


async def test_demo_answer_works_without_an_account(
    bank: AsyncSession, client: AsyncClient
) -> None:
    question = (await client.get("/api/v1/demo/question")).json()["question"]
    response = await client.post(
        "/api/v1/demo/answer",
        json={"question_id": question["id"], "option_id": question["options"][0]["id"]},
    )
    assert response.status_code == 200, response.text
    assert response.json()["explanation"]

    not_demo = await client.post("/api/v1/demo/answer", json={"question_id": 0, "option_id": 0})
    assert not_demo.status_code == 404


async def test_word_of_the_day_is_public_and_changes_daily(
    bank: AsyncSession, client: AsyncClient
) -> None:
    day = datetime(2026, 12, 11, 8, 0, tzinfo=UTC)
    with time_machine.travel(day, tick=False) as traveller:
        first = (await client.get("/api/v1/words/today")).json()
        assert first["origin_note"]
        assert (await client.get("/api/v1/words/today")).json()["id"] == first["id"]
        traveller.shift(timedelta(days=1))
        assert (await client.get("/api/v1/words/today")).json()["id"] != first["id"]


async def test_word_card_knows_if_it_is_in_the_lexicon(learner: AsyncClient) -> None:
    attempt = await start(learner)
    for i in range(8):
        await answer(learner, attempt, i)
    summary = (await learner.post(f"/api/v1/attempts/{attempt['id']}/finish")).json()
    if summary["added_words"]:
        word = summary["added_words"][0]
        card = (await learner.get(f"/api/v1/words/{word['id']}")).json()
        assert card["in_lexicon"] is True
    assert (await learner.get("/api/v1/words/999999")).status_code == 404

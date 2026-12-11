"""Mix mode: 8 random questions from every test, at one level or all, new each time."""

from collections import Counter
from datetime import UTC, datetime, timedelta
from typing import Any

from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import NotebookEntry, Question, Test
from app.models.enums import Level, QuestionKind
from app.services import mix
from tests.conftest import make_client
from tests.test_quiz import B1, answer, code

# --------------------------------------------------------------------------- picking


def test_a_pick_is_spread_over_the_groups() -> None:
    pool = [(g, i) for g in "abcde" for i in range(20)]
    for _ in range(50):  # the pick is random: try it many times
        chosen = mix.pick(pool, group=lambda c: c[0], last_seen=lambda c: None)
        per_group = Counter(g for g, _ in chosen)
        assert len(chosen) == 8 and len(set(chosen)) == 8
        assert set(per_group) == set("abcde") and max(per_group.values()) == 2


def test_never_seen_questions_come_first_then_the_oldest() -> None:
    """Even when that breaks the spread: freshness wins over the groups."""
    day = datetime(2026, 12, 1, tzinfo=UTC)
    seen = {i: day + timedelta(days=i) for i in range(10)}  # 0 is the oldest
    pool = list(range(16))  # 10..15 were never answered
    chosen = mix.pick(pool, group=lambda c: c % 2, last_seen=seen.get)
    assert set(chosen) == {10, 11, 12, 13, 14, 15, 0, 1}


def test_a_small_pool_gives_what_it_has() -> None:
    assert sorted(mix.pick([1, 2, 3], group=lambda c: c, last_seen=lambda c: None)) == [1, 2, 3]
    assert mix.pick([], group=lambda c: c, last_seen=lambda c: None) == []


def test_an_error_hunt_counts_as_grammar() -> None:
    assert mix.kind_group(QuestionKind.ERROR_HUNT) == QuestionKind.GRAMMAR
    assert mix.kind_group(QuestionKind.IDIOM) == QuestionKind.IDIOM


# --------------------------------------------------------------------------- API


async def start_mix(client: AsyncClient, level: str | None = None) -> tuple[int, dict[str, Any]]:
    response = await client.post("/api/v1/mix", params={"level": level} if level else None)
    assert response.status_code in (200, 201), response.text
    return response.status_code, response.json()


async def levels_and_kinds(bank: AsyncSession, attempt: dict[str, Any]) -> list[tuple[Level, str]]:
    ids = [q["id"] for q in attempt["questions"]]
    rows = await bank.execute(
        select(Question.id, Test.level, Question.kind)
        .join(Test, Test.id == Question.test_id)
        .where(Question.id.in_(ids))
    )
    by_id = {qid: (level, mix.kind_group(kind).value) for qid, level, kind in rows}
    return [by_id[i] for i in ids]


async def solve(client: AsyncClient, attempt: dict[str, Any]) -> dict[str, Any]:
    for i in range(len(attempt["questions"])):
        assert (await answer(client, attempt, i, option=i % 5)).status_code == 200
    summary: dict[str, Any] = (await client.post(f"/api/v1/attempts/{attempt['id']}/finish")).json()
    return summary


async def test_a_one_level_mix(learner: AsyncClient, bank: AsyncSession) -> None:
    status, attempt = await start_mix(learner, "B2")
    assert status == 201
    assert attempt["kind"] == "mix" and attempt["level"] == "B2" and attempt["test"] is None
    assert attempt["total"] == 8 and len(attempt["questions"]) == 8
    asked = await levels_and_kinds(bank, attempt)
    assert {level for level, _ in asked} == {Level.B2}
    # Spread over the kinds: every kind at least once in eight questions.
    assert {kind for _, kind in asked} == {"scene", "daily", "grammar", "vocab", "idiom"}


async def test_an_all_level_mix(learner: AsyncClient, bank: AsyncSession) -> None:
    _, attempt = await start_mix(learner)
    assert attempt["kind"] == "mix" and attempt["level"] is None
    per_level = Counter(level for level, _ in await levels_and_kinds(bank, attempt))
    assert set(per_level) == set(Level) and max(per_level.values()) == 2


async def test_each_level_choice_resumes_its_own_mix(learner: AsyncClient) -> None:
    _, first = await start_mix(learner, "A1")
    await answer(learner, first, 0)
    status, again = await start_mix(learner, "A1")
    assert status == 200 and again["id"] == first["id"]
    assert [q["id"] for q in again["questions"]] == [q["id"] for q in first["questions"]]
    assert len(again["answers"]) == 1

    status, other = await start_mix(learner, "C1")
    assert status == 201 and other["id"] != first["id"]
    status, every = await start_mix(learner)
    assert status == 201 and every["id"] not in (first["id"], other["id"])


async def test_mix_after_mix_brings_new_questions(learner: AsyncClient, bank: AsyncSession) -> None:
    seen: set[int] = set()
    for _ in range(12):  # 12 x 8 = 96 of the 100 A2 questions: no repeats yet
        status, attempt = await start_mix(learner, "A2")
        assert status == 201
        ids = {q["id"] for q in attempt["questions"]}
        assert not ids & seen
        seen |= ids
        summary = await solve(learner, attempt)
        assert summary["kind"] == "mix" and summary["level"] == "A2" and summary["total"] == 8

    # The bank is nearly used up: the 4 left come first, then the oldest answered.
    _, attempt = await start_mix(learner, "A2")
    assert len({q["id"] for q in attempt["questions"]} - seen) == 4


async def test_a_mix_fills_the_lexicon_but_not_test_scores(
    learner: AsyncClient, bank: AsyncSession
) -> None:
    _, attempt = await start_mix(learner, "B1")
    summary = await solve(learner, attempt)
    wrong = {w["id"] for w in summary["added_words"]}
    assert summary["score"] < 8 and wrong  # option i % 5 cannot be right every time
    assert {e.word_id for e in await bank.scalars(select(NotebookEntry))} == wrong
    assert summary["best_before"] is None
    listed = (await learner.get(f"/api/v1/tests/{B1}")).json()
    assert listed["best_score"] is None and listed["in_progress_attempt_id"] is None

    read = await learner.get(f"/api/v1/attempts/{attempt['id']}/summary")
    assert read.status_code == 200 and read.json() == summary


async def test_mix_rules(learner: AsyncClient, bank: AsyncSession) -> None:
    bad = await learner.post("/api/v1/mix", params={"level": "C2"})
    assert bad.status_code == 422

    async with make_client() as anonymous:
        response = await anonymous.post("/api/v1/mix")
        assert response.status_code in (401, 403), response.text  # no session, no CSRF token


async def test_an_empty_bank_has_nothing_to_mix(db: AsyncSession) -> None:
    from tests.conftest import register

    async with make_client() as client:
        await register(client, "empty@example.com")
        response = await client.post("/api/v1/mix")
        assert response.status_code == 409 and code(response) == "no_questions"


# --------------------------------------------------------------------------- one question type


async def start_kind_mix(
    client: AsyncClient, kind: str, level: str | None = None
) -> tuple[int, dict[str, Any]]:
    params = {"kind": kind} | ({"level": level} if level else {})
    response = await client.post("/api/v1/mix", params=params)
    assert response.status_code in (200, 201), response.text
    return response.status_code, response.json()


async def test_a_one_type_mix_at_one_level(learner: AsyncClient, bank: AsyncSession) -> None:
    _, attempt = await start_kind_mix(learner, "grammar", "B2")
    assert attempt["question_kind"] == "grammar" and attempt["level"] == "B2"
    assert len(attempt["questions"]) == 8
    assert {q["kind"] for q in attempt["questions"]} == {"grammar"}
    tests = await bank.scalars(
        select(Question.test_id).where(Question.id.in_([q["id"] for q in attempt["questions"]]))
    )
    assert len(set(tests)) == 8  # spread over the tests
    asked = await levels_and_kinds(bank, attempt)
    assert {level for level, _ in asked} == {Level.B2}


async def test_a_one_type_mix_over_every_level(learner: AsyncClient, bank: AsyncSession) -> None:
    _, attempt = await start_kind_mix(learner, "idiom")
    assert attempt["question_kind"] == "idiom" and attempt["level"] is None
    assert {q["kind"] for q in attempt["questions"]} == {"idiom"}
    per_level = Counter(level for level, _ in await levels_and_kinds(bank, attempt))
    assert set(per_level) == set(Level)


async def test_error_hunts_only_from_b1_up(learner: AsyncClient) -> None:
    none = await learner.post("/api/v1/mix", params={"kind": "error_hunt", "level": "A1"})
    assert none.status_code == 409 and code(none) == "no_questions"
    _, attempt = await start_kind_mix(learner, "error_hunt", "B1")
    assert {q["kind"] for q in attempt["questions"]} == {"error_hunt"}
    assert attempt["total"] == len(attempt["questions"]) <= 8  # a small pool gives what it has


async def test_each_type_choice_resumes_its_own_mix(learner: AsyncClient) -> None:
    _, any_kind = await start_mix(learner, "A2")
    _, vocab = await start_kind_mix(learner, "vocab", "A2")
    status, again = await start_kind_mix(learner, "vocab", "A2")
    assert vocab["id"] != any_kind["id"] and status == 200 and again["id"] == vocab["id"]
    summary = await solve(learner, vocab)
    assert summary["question_kind"] == "vocab" and summary["level"] == "A2"

    bad = await learner.post("/api/v1/mix", params={"kind": "poem"})
    assert bad.status_code == 422

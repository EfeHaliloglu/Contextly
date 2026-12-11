"""/me: profile, password, devices, account deletion (M9 gate: nothing is left) and stats."""

from datetime import UTC, datetime, timedelta
from typing import Any

import time_machine
from httpx import AsyncClient
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.cookies import CSRF_COOKIE
from app.models import User
from app.models.enums import Level, QuestionKind
from app.schemas.me import SkillOut
from app.schemas.quiz import TestSummaryOut
from app.services import stats
from tests.conftest import make_client, register
from tests.test_lexicon import _correct_option, _wrong_option
from tests.test_quiz import B1, answer, code, start

PASSWORD = "long enough pass"  # what conftest.register uses


async def _login(client: AsyncClient, email: str, password: str = PASSWORD) -> None:
    response = await client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200, response.text
    client.headers["x-csrf-token"] = client.cookies[CSRF_COOKIE]


async def _finish(client: AsyncClient, bank: AsyncSession, slug: str, wrong: set[int]) -> None:
    attempt = await start(client, slug)
    for i, q in enumerate(attempt["questions"]):
        option = await (_wrong_option if i in wrong else _correct_option)(bank, q)
        assert (await answer(client, attempt, i, option)).status_code == 200
    assert (await client.post(f"/api/v1/attempts/{attempt['id']}/finish")).status_code == 200


# --------------------------------------------------------------------------- profile


async def test_read_and_update_the_profile(learner: AsyncClient) -> None:
    me = (await learner.get("/api/v1/me")).json()
    assert me["level"] is None and me["daily_goal"] == 10 and me["theme"] == "system"

    changed = await learner.patch(
        "/api/v1/me",
        json={"display_name": "  Ada  ", "daily_goal": 20, "theme": "dark", "level": "A2"},
    )
    assert changed.status_code == 200, changed.text
    body = changed.json()
    assert (body["display_name"], body["daily_goal"], body["theme"], body["level"]) == (
        "Ada",
        20,
        "dark",
        "A2",
    )
    assert (await learner.patch("/api/v1/me", json={"motion": "reduced"})).json()["theme"] == "dark"

    for bad in ({"daily_goal": 4}, {"daily_goal": 101}, {"level": "C2"}, {"email": "x@y.z"}):
        response = await learner.patch("/api/v1/me", json=bad)
        assert response.status_code == 422, bad


# --------------------------------------------------------------------------- devices and password


async def test_sessions_list_and_end_one(learner: AsyncClient) -> None:
    async with make_client() as phone:
        await _login(phone, "learner@example.com")
        mine = (await learner.get("/api/v1/me/sessions")).json()
        assert len(mine) == 2
        assert [s["current"] for s in mine] == [True, False]

        other = mine[1]["id"]
        assert (await learner.delete(f"/api/v1/me/sessions/{other}")).status_code == 204
        assert len((await learner.get("/api/v1/me/sessions")).json()) == 1
        assert (await phone.post("/api/v1/auth/refresh")).status_code == 401
        again = await learner.delete(f"/api/v1/me/sessions/{other}")
        assert again.status_code == 404 and code(again) == "session_not_found"


async def test_changing_the_password_logs_out_other_devices(learner: AsyncClient) -> None:
    async with make_client() as phone:
        await _login(phone, "learner@example.com")

        wrong = await learner.put(
            "/api/v1/me/password",
            json={"current_password": "not my password", "new_password": "a brand new secret"},
        )
        assert wrong.status_code == 403 and code(wrong) == "wrong_password"
        short = await learner.put(
            "/api/v1/me/password", json={"current_password": PASSWORD, "new_password": "short"}
        )
        assert short.status_code == 422

        ok = await learner.put(
            "/api/v1/me/password",
            json={"current_password": PASSWORD, "new_password": "a brand new secret"},
        )
        assert ok.status_code == 204, ok.text
        assert (await phone.post("/api/v1/auth/refresh")).status_code == 401  # logged out
        assert (await learner.post("/api/v1/auth/refresh")).status_code == 200  # still in

    async with make_client() as laptop:
        old = await laptop.post(
            "/api/v1/auth/login", json={"email": "learner@example.com", "password": PASSWORD}
        )
        assert old.status_code == 401
        await _login(laptop, "learner@example.com", "a brand new secret")


# --------------------------------------------------------------------------- deleting the account


async def test_deleting_the_account_leaves_nothing(bank: AsyncSession) -> None:
    async with make_client() as client:
        await register(client, "gone@example.com")
        await _finish(client, bank, B1, wrong={0, 1})
        await client.post("/api/v1/placement")
        await client.patch("/api/v1/me", json={"daily_goal": 15})
        user_id = await bank.scalar(select(User.id).where(User.email == "gone@example.com"))
        assert user_id is not None

        wrong = await client.request("DELETE", "/api/v1/me", json={"password": "nope nope"})
        assert wrong.status_code == 403
        deleted = await client.request("DELETE", "/api/v1/me", json={"password": PASSWORD})
        assert deleted.status_code == 204, deleted.text
        assert (await client.get("/api/v1/me")).status_code == 401

    # Every table that can hold this learner's data, checked by name.
    counts = {
        table: await bank.scalar(text(query), {"uid": user_id})
        for table, query in {
            "users": "SELECT count(*) FROM users WHERE id = :uid",
            "refresh_tokens": "SELECT count(*) FROM refresh_tokens WHERE user_id = :uid",
            "attempts": "SELECT count(*) FROM attempts WHERE user_id = :uid",
            "notebook_entries": "SELECT count(*) FROM notebook_entries WHERE user_id = :uid",
            "attempt_answers": "SELECT count(*) FROM attempt_answers a "
            "LEFT JOIN attempts t ON t.id = a.attempt_id WHERE t.id IS NULL",
        }.items()
    }
    assert counts == dict.fromkeys(counts, 0)
    # And no table was forgotten: every user_id column is in the list above.
    tables = set(
        await bank.scalars(
            text(
                "SELECT table_name FROM information_schema.columns "
                "WHERE column_name = 'user_id' AND table_schema = current_schema()"
            )
        )
    )
    assert tables <= set(counts)


# --------------------------------------------------------------------------- stats


def test_streaks() -> None:
    d = datetime(2026, 12, 11).date()
    day = timedelta(days=1)
    assert stats.streaks(set(), d) == (0, 0)
    assert stats.streaks({d, d - day, d - 2 * day}, d) == (3, 3)
    assert stats.streaks({d - day, d - 2 * day}, d) == (2, 2)  # today not done yet: still alive
    assert stats.streaks({d - 2 * day, d - 5 * day, d - 6 * day, d - 7 * day}, d) == (0, 3)


def test_weakest_skill_and_suggestion() -> None:
    skills = [
        SkillOut(kind=QuestionKind.GRAMMAR, answered=4, correct=1),
        SkillOut(kind=QuestionKind.DAILY, answered=4, correct=3),
        SkillOut(kind=QuestionKind.IDIOM, answered=0, correct=0),
    ]
    assert stats.weakest(skills) == QuestionKind.GRAMMAR
    assert stats.weakest(skills[2:]) is None

    def test(slug: str, level: Level, kinds: list[QuestionKind], best: int | None) -> Any:
        return TestSummaryOut(
            slug=slug,
            title=slug,
            theme="t",
            level=level,
            description=None,
            question_count=8,
            minutes=4,
            kinds=kinds,
            best_score=best,
            best_total=8 if best is not None else None,
            in_progress_attempt_id=None,
        )

    tests = [
        test("a2-done", Level.A2, [QuestionKind.GRAMMAR], 8),
        test("a2-new", Level.A2, [QuestionKind.GRAMMAR], None),
        test("a2-daily", Level.A2, [QuestionKind.DAILY], None),
        test("c1", Level.C1, [QuestionKind.GRAMMAR], None),
    ]
    picked = stats.suggest(tests, Level.A2, QuestionKind.GRAMMAR)
    assert picked is not None and picked.slug == "a2-new"
    assert stats.suggest([], Level.A2, None) is None


async def test_stats_count_days_in_the_learners_time_zone(bank: AsyncSession) -> None:
    # 23:30 UTC on Dec 10 is already Dec 11 in Istanbul (UTC+3).
    late = datetime(2026, 12, 10, 23, 30, tzinfo=UTC)
    with time_machine.travel(late, tick=False):
        async with make_client() as client:
            await register(client, "tz@example.com")
            await _finish(client, bank, B1, wrong={0})
            await bank.execute(text("UPDATE attempt_answers SET answered_at = :t"), {"t": late})
            await bank.commit()

            utc = (await client.get("/api/v1/me/stats")).json()
            ist = (await client.get("/api/v1/me/stats?tz=Europe/Istanbul")).json()
            bad = (await client.get("/api/v1/me/stats?tz=Mars/Olympus")).json()

    assert utc["heatmap"][-1] == {"date": "2026-12-10", "count": 8}
    assert ist["heatmap"][-1] == {"date": "2026-12-11", "count": 8}
    assert len(utc["heatmap"]) == 84 and utc["heatmap"][0]["date"] == "2026-09-18"
    assert bad["heatmap"] == utc["heatmap"]
    assert utc["today"] == 8 and utc["streak"] == 1 and utc["best_streak"] == 1


async def test_stats_for_the_hub(bank: AsyncSession) -> None:
    day0 = datetime(2026, 12, 11, 10, 0, tzinfo=UTC)
    with time_machine.travel(day0, tick=False) as clock:
        async with make_client() as client:
            await register(client, "hub@example.com")
            empty = (await client.get("/api/v1/me/stats")).json()
            assert (empty["today"], empty["streak"], empty["due_words"]) == (0, 0, 0)
            assert empty["weakest_kind"] is None
            assert empty["next_test"]["slug"] == "a2-city-life"  # no level: first A2 by title

            await _finish(client, bank, B1, wrong={0, 1, 2})
            after = (await client.get("/api/v1/me/stats")).json()
            assert after["today"] == 8 and after["streak"] == 1
            assert sum(s["answered"] for s in after["skills"]) == 8
            assert sum(s["correct"] for s in after["skills"]) == 5
            assert after["weakest_kind"] is not None
            assert after["next_test"]["slug"] == "a2-city-life"  # B1 is done; A2 is nearer

            clock.shift(timedelta(days=1, minutes=1))
            await client.post("/api/v1/auth/refresh")
            client.headers["x-csrf-token"] = client.cookies[CSRF_COOKIE]
            next_day = (await client.get("/api/v1/me/stats")).json()
            assert next_day["today"] == 0 and next_day["streak"] == 1  # still alive
            assert next_day["due_words"] > 0  # the missed words are due now

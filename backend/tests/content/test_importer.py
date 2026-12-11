"""Importing is repeatable, keeps ids stable and refuses silent edits."""

from pathlib import Path
from typing import Any

import pytest
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.content.checker import check_bank
from app.content.importer import ImportBlockedError, import_bank
from app.core.paths import CONTENT_DIR
from app.models import Question, QuestionOption, Test, Word, question_words
from tests.content.helpers import broken, make_bank, q, sample_test


async def counts(db: AsyncSession) -> dict[str, int]:
    out = {}
    for name, model in (
        ("tests", Test),
        ("questions", Question),
        ("options", QuestionOption),
        ("words", Word),
    ):
        out[name] = await db.scalar(select(func.count()).select_from(model)) or 0
    out["links"] = await db.scalar(select(func.count()).select_from(question_words)) or 0
    return out


async def run_import(db: AsyncSession, root: Path) -> Any:
    result = check_bank(root)
    assert not result.errors, result.errors
    report = await import_bank(db, result)
    await db.commit()
    return report


async def test_import_twice_creates_no_duplicates(db: AsyncSession) -> None:
    first = await run_import(db, CONTENT_DIR)
    after_first = await counts(db)
    second = await run_import(db, CONTENT_DIR)

    bank = check_bank(CONTENT_DIR)
    n_tests, n_questions = len(bank.bank.tests), bank.stats.questions
    n_words = sum(len(w.words) for w in bank.bank.words.values())
    assert after_first["tests"] == n_tests >= 20
    assert after_first["questions"] == n_questions >= 160
    assert after_first["options"] == 5 * n_questions
    assert after_first["words"] == n_words >= 240
    assert await counts(db) == after_first
    assert first.created["tests"] == n_tests
    assert second.created == {}
    assert second.updated == {}
    assert second.unchanged["tests"] == n_tests


async def test_changed_content_needs_a_version_bump(db: AsyncSession, tmp_path: Path) -> None:
    await run_import(db, make_bank(tmp_path / "v1", sample_test()))
    edited = broken(lambda d: q(d).update(explanation='"Turn in" means "go to bed". B is sleepy.'))

    with pytest.raises(ImportBlockedError, match="version"):
        await import_bank(db, check_bank(make_bank(tmp_path / "v1-edit", edited)))
    await db.rollback()

    edited["version"] += 1
    report = await run_import(db, make_bank(tmp_path / "v2", edited))
    assert report.updated["tests"] == 1
    assert report.updated["questions"] == 1  # only q1 changed


async def test_moving_the_correct_option_keeps_ids(db: AsyncSession, tmp_path: Path) -> None:
    await run_import(db, make_bank(tmp_path / "v1", sample_test()))
    before = {
        o.position: o.id
        for o in (
            await db.scalars(select(QuestionOption).join(Question).where(Question.key == "q1"))
        )
    }

    def swap(d: dict[str, Any]) -> None:
        d["version"] += 1
        opts = q(d)["options"]
        opts[0], opts[3] = opts[3], opts[0]

    await run_import(db, make_bank(tmp_path / "v2", broken(swap)))
    db.expire_all()
    rows = (
        await db.scalars(
            select(QuestionOption)
            .join(Question)
            .where(Question.key == "q1", Question.test.has(Test.slug == "b1-series-night"))
            .order_by(QuestionOption.position)
        )
    ).all()
    assert {r.position: r.id for r in rows} == before
    assert [r.is_correct for r in rows] == [False, False, False, True, False]
    assert rows[3].text == "turn in"


async def test_removed_question_is_retired_not_deleted(db: AsyncSession, tmp_path: Path) -> None:
    await run_import(db, make_bank(tmp_path / "v1", sample_test()))

    def drop_last(d: dict[str, Any]) -> None:
        d["version"] += 1
        d["questions"] = d["questions"][:-1]

    report = await run_import(db, make_bank(tmp_path / "v2", broken(drop_last)))
    assert report.retired_questions == 1
    test = await db.scalar(
        select(Test).options(selectinload(Test.questions)).where(Test.slug == "b1-series-night")
    )
    assert test is not None
    retired = [x.key for x in test.questions if x.retired_at is not None]
    assert retired == ["q8"]


async def test_import_refuses_a_bank_with_errors(db: AsyncSession, tmp_path: Path) -> None:
    bad = broken(lambda d: q(d)["options"].append({"text": "turn by", "why_wrong": "No."}))
    with pytest.raises(ImportBlockedError, match="error"):
        await import_bank(db, check_bank(make_bank(tmp_path, bad)))


async def test_database_allows_only_one_correct_option(db: AsyncSession) -> None:
    await run_import(db, CONTENT_DIR)
    option = await db.scalar(
        select(QuestionOption).where(QuestionOption.is_correct.is_(False)).limit(1)
    )
    assert option is not None
    option.is_correct = True
    with pytest.raises(IntegrityError, match="uq_question_options_one_correct"):
        await db.flush()
    await db.rollback()

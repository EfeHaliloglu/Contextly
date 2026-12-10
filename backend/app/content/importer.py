"""`contextly content import`: load checked content into Postgres. Safe to run again.

- Words are upserted by (lang, slug).
- Tests are matched by slug. A file whose content changed must raise `version`;
  otherwise the import stops, so nobody edits live questions by accident.
- Questions are matched by `key` inside a test and options by their position, so ids
  (and therefore users' past answers) survive edits. Questions removed from a file are
  retired, not deleted.
- Everything runs in one transaction: either the whole bank goes in or nothing does.
"""

import hashlib
import json
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.content.checker import CheckResult
from app.content.schema import QuestionIn, TestFile, WordIn
from app.models import Language, Question, QuestionOption, Test, Word

LANGUAGE_NAMES = {"en": "English", "de": "German", "es": "Spanish", "fr": "French"}


class ImportBlockedError(Exception):
    """The bank cannot be imported as it is (failed check or version not bumped)."""


@dataclass
class ImportReport:
    created: dict[str, int] = field(default_factory=dict)
    updated: dict[str, int] = field(default_factory=dict)
    unchanged: dict[str, int] = field(default_factory=dict)
    retired_questions: int = 0

    def bump(self, bucket: str, kind: str) -> None:
        counter: dict[str, int] = getattr(self, bucket)
        counter[kind] = counter.get(kind, 0) + 1

    def __str__(self) -> str:
        def fmt(d: dict[str, int]) -> str:
            return ", ".join(f"{v} {k}" for k, v in sorted(d.items())) or "nothing"

        return (
            f"created: {fmt(self.created)}\n"
            f"updated: {fmt(self.updated)}\n"
            f"unchanged: {fmt(self.unchanged)}\n"
            f"retired questions: {self.retired_questions}"
        )


def content_hash(test: TestFile) -> str:
    payload = json.dumps(test.model_dump(mode="json"), sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _assign(obj: object, values: Mapping[str, object]) -> bool:
    """Set attributes; return True when anything changed."""
    changed = False
    for name, value in values.items():
        if getattr(obj, name) != value:
            setattr(obj, name, value)
            changed = True
    return changed


async def _ensure_language(session: AsyncSession, code: str) -> None:
    if await session.get(Language, code) is None:
        session.add(Language(code=code, name=LANGUAGE_NAMES.get(code, code)))
        await session.flush()


def _word_values(w: WordIn) -> dict[str, object]:
    return {
        "headword": w.headword,
        "pos": w.pos,
        "ipa": w.ipa,
        "definition": w.definition,
        "example": w.example,
        "level": w.level,
        "origin_note": w.origin_note,
        "translations": w.translations,
    }


async def _import_words(
    session: AsyncSession, lang: str, words: list[WordIn], report: ImportReport
) -> dict[str, Word]:
    existing = {
        w.slug: w for w in (await session.scalars(select(Word).where(Word.lang_code == lang))).all()
    }
    for w in words:
        row = existing.get(w.slug)
        if row is None:
            row = Word(lang_code=lang, slug=w.slug, **_word_values(w))
            session.add(row)
            existing[w.slug] = row
            report.bump("created", "words")
        elif _assign(row, _word_values(w)):
            report.bump("updated", "words")
        else:
            report.bump("unchanged", "words")
    await session.flush()
    return existing


def _question_values(q: QuestionIn, position: int) -> dict[str, object]:
    return {
        "position": position,
        "kind": q.kind,
        "scene": q.scene,
        "context": [line.model_dump(exclude_none=True) for line in q.context],
        "prompt": q.prompt,
        "explanation": q.explanation,
        "grammar_tag": q.grammar_tag,
        "retired_at": None,
    }


async def _sync_options(session: AsyncSession, question: Question, q: QuestionIn) -> None:
    by_pos = {o.position: o for o in question.options}
    # Phase 1: clear the old correct option first, so the "one correct per question"
    # unique index never sees two correct options mid-update.
    for pos, o in enumerate(q.options):
        row = by_pos.get(pos)
        if row is not None and row.is_correct and not o.correct:
            row.is_correct, row.why_wrong = False, o.why_wrong
    await session.flush()
    for pos, o in enumerate(q.options):
        values = {"text": o.text, "is_correct": o.correct, "why_wrong": o.why_wrong}
        row = by_pos.get(pos)
        if row is None:
            session.add(QuestionOption(question_id=question.id, position=pos, **values))
        else:
            _assign(row, values)
    await session.flush()


async def _import_test(
    session: AsyncSession,
    test: TestFile,
    words: dict[str, Word],
    report: ImportReport,
    now: datetime,
) -> None:
    digest = content_hash(test)
    row = await session.scalar(
        select(Test)
        .where(Test.slug == test.slug)
        .options(
            selectinload(Test.questions).selectinload(Question.options),
            selectinload(Test.questions).selectinload(Question.words),
        )
    )
    if row is not None and row.content_hash == digest:
        report.bump("unchanged", "tests")
        return
    if row is not None and test.version <= row.version:
        raise ImportBlockedError(
            f"{test.slug}: content changed but version is still {test.version} "
            f"(database has {row.version}); raise `version` in the file"
        )

    values = {
        "lang_code": test.lang,
        "level": test.level,
        "title": test.title,
        "theme": test.theme,
        "description": test.description,
        "is_published": test.published,
        "version": test.version,
        "content_hash": digest,
    }
    if row is None:
        row = Test(slug=test.slug, **values, updated_at=now)
        session.add(row)
        await session.flush()
        await session.refresh(row, ["questions"])
        report.bump("created", "tests")
    else:
        _assign(row, values)
        row.updated_at = now
        report.bump("updated", "tests")

    by_key = {q.key: q for q in row.questions}
    file_keys = {q.key for q in test.questions}
    for position, q in enumerate(test.questions):
        question = by_key.get(q.key)
        if question is None:
            question = Question(test_id=row.id, key=q.key, **_question_values(q, position))
            session.add(question)
            await session.flush()
            await session.refresh(question, ["options", "words"])
            report.bump("created", "questions")
        else:
            changed = _assign(question, _question_values(q, position))
            report.bump("updated" if changed else "unchanged", "questions")
        await _sync_options(session, question, q)
        question.words = [words[slug] for slug in q.words]

    for key, question in by_key.items():
        if key not in file_keys and question.retired_at is None:
            question.retired_at = now
            report.retired_questions += 1
    await session.flush()


async def import_bank(session: AsyncSession, result: CheckResult) -> ImportReport:
    """Import a checked bank. Caller owns the transaction (commit / rollback)."""
    if result.errors:
        raise ImportBlockedError(f"content check has {len(result.errors)} error(s); fix them first")
    report = ImportReport()
    now = datetime.now(UTC)
    bank = result.bank

    words_by_lang: dict[str, dict[str, Word]] = {}
    for lang, wf in sorted(bank.words.items()):
        await _ensure_language(session, lang)
        words_by_lang[lang] = await _import_words(session, lang, wf.words, report)

    for path in sorted(bank.tests, key=Path.as_posix):
        test = bank.tests[path]
        await _import_test(session, test, words_by_lang[test.lang], report, now)
    return report

"""Teaching content: languages, tests, questions, options and dictionary words.

Rows here are written only by `contextly content import` from the YAML files.
"""

from datetime import datetime
from typing import Any

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    SmallInteger,
    String,
    Table,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, created_at_column, str_enum
from app.models.enums import Level, PartOfSpeech, QuestionKind


class Language(Base):
    __tablename__ = "languages"

    code: Mapped[str] = mapped_column(String(8), primary_key=True)
    name: Mapped[str] = mapped_column(String(60))


class Test(Base):
    __tablename__ = "tests"
    __test__ = False  # not a pytest test class

    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(80), unique=True)
    lang_code: Mapped[str] = mapped_column(ForeignKey("languages.code"))
    level: Mapped[Level] = mapped_column(str_enum(Level, "level"), index=True)
    title: Mapped[str] = mapped_column(String(80))
    theme: Mapped[str] = mapped_column(String(60))
    description: Mapped[str | None] = mapped_column(String(240))
    is_published: Mapped[bool] = mapped_column(Boolean, default=True, server_default=text("true"))
    version: Mapped[int] = mapped_column(Integer)
    content_hash: Mapped[str] = mapped_column(String(64))
    created_at: Mapped[datetime] = created_at_column()
    updated_at: Mapped[datetime] = created_at_column()

    questions: Mapped[list["Question"]] = relationship(
        back_populates="test", order_by="Question.position"
    )


question_words = Table(
    "question_words",
    Base.metadata,
    Column("question_id", ForeignKey("questions.id", ondelete="CASCADE"), primary_key=True),
    Column("word_id", ForeignKey("words.id", ondelete="CASCADE"), primary_key=True),
)


class Question(Base):
    __tablename__ = "questions"
    __table_args__ = (UniqueConstraint("test_id", "key", name="uq_questions_test_key"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    test_id: Mapped[int] = mapped_column(ForeignKey("tests.id", ondelete="CASCADE"), index=True)
    key: Mapped[str] = mapped_column(String(32))  # stable id inside the YAML file
    position: Mapped[int] = mapped_column(SmallInteger)
    kind: Mapped[QuestionKind] = mapped_column(str_enum(QuestionKind, "question_kind"))
    scene: Mapped[str | None] = mapped_column(String(240))
    context: Mapped[list[dict[str, Any]]] = mapped_column(JSONB, default=list)
    prompt: Mapped[str | None] = mapped_column(String(240))
    explanation: Mapped[str] = mapped_column(String(240))
    grammar_tag: Mapped[str | None] = mapped_column(String(60))
    # Removed from the YAML but kept so past answers stay meaningful.
    retired_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    test: Mapped[Test] = relationship(back_populates="questions")
    options: Mapped[list["QuestionOption"]] = relationship(
        back_populates="question", order_by="QuestionOption.position"
    )
    words: Mapped[list["Word"]] = relationship(secondary=question_words)


class QuestionOption(Base):
    __tablename__ = "question_options"
    __table_args__ = (
        UniqueConstraint("question_id", "position", name="uq_question_options_position"),
        CheckConstraint("position BETWEEN 0 AND 4", name="position_range"),
        CheckConstraint("is_correct OR why_wrong IS NOT NULL", name="wrong_needs_reason"),
        # Exactly one correct option per question: at most one here, at least one in the checker.
        Index(
            "uq_question_options_one_correct",
            "question_id",
            unique=True,
            postgresql_where=text("is_correct"),
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    question_id: Mapped[int] = mapped_column(ForeignKey("questions.id", ondelete="CASCADE"))
    position: Mapped[int] = mapped_column(SmallInteger)  # order in the YAML file (0-4)
    text: Mapped[str] = mapped_column(String(120))
    is_correct: Mapped[bool] = mapped_column(Boolean)
    why_wrong: Mapped[str | None] = mapped_column(String(140))

    question: Mapped[Question] = relationship(back_populates="options")


class Word(Base):
    __tablename__ = "words"
    __table_args__ = (UniqueConstraint("lang_code", "slug", name="uq_words_lang_slug"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    lang_code: Mapped[str] = mapped_column(ForeignKey("languages.code"))
    slug: Mapped[str] = mapped_column(String(80))
    headword: Mapped[str] = mapped_column(String(80))
    pos: Mapped[PartOfSpeech] = mapped_column(str_enum(PartOfSpeech, "part_of_speech"))
    ipa: Mapped[str] = mapped_column(String(80))
    definition: Mapped[str] = mapped_column(String(200))
    example: Mapped[str] = mapped_column(String(200))
    level: Mapped[Level] = mapped_column(str_enum(Level, "level"))
    origin_note: Mapped[str | None] = mapped_column(String(280))
    # Optional native-language hints for later, e.g. {"tr": "yatmak"}.
    translations: Mapped[dict[str, str] | None] = mapped_column(JSONB)

"""What users do: attempts, answers and their Lexicon (notebook) with SRS state."""

import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    SmallInteger,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, created_at_column, str_enum
from app.models.enums import AttemptKind, AttemptStatus, Level, NotebookSource, QuestionKind


class Attempt(Base):
    """One run through a test, a placement test, a review session or a mix."""

    __tablename__ = "attempts"
    __table_args__ = (
        CheckConstraint("kind <> 'normal' OR test_id IS NOT NULL", name="normal_has_test"),
        CheckConstraint("kind = 'mix' OR level IS NULL", name="only_mix_has_level"),
        CheckConstraint("kind = 'mix' OR question_kind IS NULL", name="only_mix_has_question_kind"),
        Index("ix_attempts_user_started", "user_id", "started_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True, default=uuid.uuid4, server_default=text("gen_random_uuid()")
    )
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    test_id: Mapped[int | None] = mapped_column(ForeignKey("tests.id", ondelete="SET NULL"))
    kind: Mapped[AttemptKind] = mapped_column(str_enum(AttemptKind, "attempt_kind"))
    # A mix draws from this level; None means every level. Other kinds leave it empty.
    level: Mapped[Level | None] = mapped_column(str_enum(Level, "level"))
    # A mix of one question type only; None means every type.
    question_kind: Mapped[QuestionKind | None] = mapped_column(
        str_enum(QuestionKind, "question_kind")
    )
    status: Mapped[AttemptStatus] = mapped_column(
        str_enum(AttemptStatus, "attempt_status"),
        default=AttemptStatus.IN_PROGRESS,
        server_default=AttemptStatus.IN_PROGRESS.value,
    )
    # Ordered question ids, and the shuffled option ids per question ({"12": [44, 41, ...]}).
    question_ids: Mapped[list[int]] = mapped_column(JSONB)
    option_order: Mapped[dict[str, Any]] = mapped_column(JSONB)
    score: Mapped[int | None] = mapped_column(SmallInteger)
    total: Mapped[int] = mapped_column(SmallInteger)
    started_at: Mapped[datetime] = created_at_column()
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class AttemptAnswer(Base):
    __tablename__ = "attempt_answers"
    __table_args__ = (
        UniqueConstraint("attempt_id", "question_id", name="uq_attempt_answers_once"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    attempt_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("attempts.id", ondelete="CASCADE"), index=True
    )
    question_id: Mapped[int] = mapped_column(ForeignKey("questions.id", ondelete="CASCADE"))
    option_id: Mapped[int] = mapped_column(ForeignKey("question_options.id", ondelete="CASCADE"))
    is_correct: Mapped[bool] = mapped_column(Boolean)
    time_ms: Mapped[int | None] = mapped_column(Integer)
    answered_at: Mapped[datetime] = created_at_column()


class NotebookEntry(Base):
    """A word in a user's Lexicon, with simple SM-2 scheduling."""

    __tablename__ = "notebook_entries"
    __table_args__ = (
        CheckConstraint("ease >= 1.3", name="ease_floor"),
        Index("ix_notebook_entries_user_due", "user_id", "due_at"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    word_id: Mapped[int] = mapped_column(
        ForeignKey("words.id", ondelete="CASCADE"), primary_key=True
    )
    source: Mapped[NotebookSource] = mapped_column(str_enum(NotebookSource, "notebook_source"))
    ease: Mapped[float] = mapped_column(Float, default=2.5, server_default="2.5")
    interval_days: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    due_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    reps: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    lapses: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    added_at: Mapped[datetime] = created_at_column()
    last_reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

"""Accounts and refresh-token chains."""

import uuid
from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    String,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, created_at_column, str_enum
from app.models.enums import Level, MotionPref, Theme


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("email = lower(email)", name="email_lowercase"),
        CheckConstraint("daily_goal BETWEEN 5 AND 100", name="daily_goal_range"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True, default=uuid.uuid4, server_default=text("gen_random_uuid()")
    )
    email: Mapped[str] = mapped_column(String(320), unique=True)
    display_name: Mapped[str] = mapped_column(String(60))
    password_hash: Mapped[str] = mapped_column(String(255))
    level: Mapped[Level | None] = mapped_column(str_enum(Level, "level"))
    daily_goal: Mapped[int] = mapped_column(Integer, default=10, server_default="10")
    theme: Mapped[Theme] = mapped_column(
        str_enum(Theme, "theme"), default=Theme.SYSTEM, server_default=Theme.SYSTEM.value
    )
    motion: Mapped[MotionPref] = mapped_column(
        str_enum(MotionPref, "motion"),
        default=MotionPref.SYSTEM,
        server_default=MotionPref.SYSTEM.value,
    )
    sound_enabled: Mapped[bool] = mapped_column(
        Boolean, default=False, server_default=text("false")
    )
    native_lang: Mapped[str | None] = mapped_column(String(8))
    created_at: Mapped[datetime] = created_at_column()


class RefreshToken(Base):
    """One row per issued refresh token. Tokens of one login share a family_id."""

    __tablename__ = "refresh_tokens"

    jti: Mapped[uuid.UUID] = mapped_column(primary_key=True)
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    family_id: Mapped[uuid.UUID] = mapped_column(index=True)
    token_hash: Mapped[str] = mapped_column(String(64))  # SHA-256 hex
    issued_at: Mapped[datetime] = created_at_column()
    absolute_expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    used_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    user_agent: Mapped[str | None] = mapped_column(String(255))

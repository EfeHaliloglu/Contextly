"""Profile, password, sessions, account deletion and learning stats (/me)."""

import uuid
from datetime import date, datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from app.models.enums import Level, MotionPref, QuestionKind, Theme
from app.schemas.auth import PASSWORD_MAX, Password
from app.schemas.quiz import TestSummaryOut

DisplayName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=60)]
AnyPassword = Annotated[str, Field(min_length=1, max_length=PASSWORD_MAX)]


class ProfileIn(BaseModel):
    """Only the fields that are sent change."""

    model_config = ConfigDict(extra="forbid")

    display_name: DisplayName | None = None
    daily_goal: Annotated[int, Field(ge=5, le=100)] | None = None
    level: Level | None = None
    theme: Theme | None = None
    motion: MotionPref | None = None
    sound_enabled: bool | None = None


class PasswordIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    current_password: AnyPassword
    new_password: Password


class DeleteAccountIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    password: AnyPassword


class DeviceSessionOut(BaseModel):
    id: uuid.UUID
    started_at: datetime
    last_active_at: datetime
    expires_at: datetime
    user_agent: str | None
    current: bool


class DayOut(BaseModel):
    date: date
    count: int


class SkillOut(BaseModel):
    kind: QuestionKind
    answered: int
    correct: int


class StatsOut(BaseModel):
    level: Level | None
    daily_goal: int
    today: int
    streak: int
    best_streak: int
    heatmap: list[DayOut]  # the last 84 days, oldest first, in the learner's time zone
    skills: list[SkillOut]
    due_words: int
    weakest_kind: QuestionKind | None
    next_test: TestSummaryOut | None

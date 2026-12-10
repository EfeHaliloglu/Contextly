"""Request and response bodies for /auth and the user summary."""

import uuid
from datetime import datetime
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, EmailStr, Field, StringConstraints

from app.models.enums import Level, MotionPref, Theme

PASSWORD_MIN, PASSWORD_MAX = 10, 128


def _lower(value: str) -> str:
    return value.strip().lower()


Email = Annotated[EmailStr, AfterValidator(_lower)]
Password = Annotated[str, Field(min_length=PASSWORD_MIN, max_length=PASSWORD_MAX)]


class RegisterIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    display_name: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=60)
    ]
    email: Email
    password: Password


class LoginIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: Email
    # No length rules here: a wrong password just fails like any other.
    password: Annotated[str, Field(min_length=1, max_length=PASSWORD_MAX)]


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: str
    display_name: str
    level: Level | None
    daily_goal: int
    theme: Theme
    motion: MotionPref
    sound_enabled: bool


class SessionOut(BaseModel):
    user: UserOut
    access_expires_at: datetime
    # Seconds left on the access token. The browser times its refresh with this,
    # so a wrong clock on the device cannot cause early or endless refreshes.
    access_expires_in: int
    session_expires_at: datetime | None = None

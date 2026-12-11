"""FastAPI dependencies shared by routers."""

import uuid
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.core.cookies import ACCESS_COOKIE
from app.core.errors import AppError
from app.core.security import InvalidTokenError, decode_token
from app.db.session import get_session
from app.models import User
from app.services.rate_limit import LoginLimiter

DB = Annotated[AsyncSession, Depends(get_session)]


def get_app_settings(request: Request) -> Settings:
    settings: Settings = request.app.state.settings
    return settings


def get_limiter(request: Request) -> LoginLimiter:
    limiter: LoginLimiter = request.app.state.login_limiter
    return limiter


def utcnow() -> datetime:
    return datetime.now(UTC)


AppSettings = Annotated[Settings, Depends(get_app_settings)]
Limiter = Annotated[LoginLimiter, Depends(get_limiter)]


@dataclass(frozen=True)
class Auth:
    user: User
    access_expires_at: datetime
    family_id: uuid.UUID | None = None  # the session (refresh chain) of this device


async def require_auth(request: Request, db: DB, settings: AppSettings) -> Auth:
    token = request.cookies.get(ACCESS_COOKIE)
    if not token:
        raise AppError(401, "not_authenticated", "Please log in.")
    try:
        claims = decode_token(settings, token, "access")
    except InvalidTokenError as exc:
        if exc.expired:
            raise AppError(401, "access_expired", "Your access has expired.") from exc
        raise AppError(401, "not_authenticated", "Please log in.") from exc
    user = await db.get(User, uuid.UUID(claims["sub"]))
    if user is None:
        raise AppError(401, "not_authenticated", "Please log in.", clear_auth=True)
    family = claims.get("fam")
    return Auth(
        user=user,
        access_expires_at=datetime.fromtimestamp(claims["exp"], UTC),
        family_id=uuid.UUID(family) if family else None,
    )


CurrentAuth = Annotated[Auth, Depends(require_auth)]


def study_now(request: Request, auth: CurrentAuth) -> datetime:
    """Now, for the Lexicon schedule (adding words, reviews).

    Only with APP_ENV=test can a user's study clock run ahead (POST /_test/clock), so the
    browser tests can check that a word comes back the next day. Auth always uses real time.
    """
    offsets: dict[uuid.UUID, timedelta] = request.app.state.study_offsets
    return utcnow() + offsets.get(auth.user.id, timedelta())


StudyNow = Annotated[datetime, Depends(study_now)]


def client_ip(request: Request) -> str:
    return request.client.host if request.client else "unknown"


def user_agent(request: Request) -> str | None:
    return request.headers.get("user-agent")

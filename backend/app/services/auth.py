"""Accounts and sessions. HTTP-free: routers turn the results into cookies.

A *session* is a chain (family) of refresh tokens that starts at login and ends at
`absolute_expires_at` (login + REFRESH_TOKEN_DAYS); refreshing never extends it.
Each refresh token can be used once. Using one twice means it was copied, so the
whole chain is revoked and the user must log in again.
"""

import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta

from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.core.errors import AppError
from app.core.security import (
    InvalidTokenError,
    IssuedToken,
    burn_password_check,
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    hash_token,
    verify_password,
)
from app.models import RefreshToken, User
from app.services.rate_limit import LoginLimiter

INVALID_CREDENTIALS = AppError(401, "invalid_credentials", "Email or password is incorrect.")
SESSION_EXPIRED = "Your session has expired. Please log in again."


@dataclass(frozen=True)
class SessionTokens:
    user: User
    access: IssuedToken
    refresh: IssuedToken
    session_expires_at: datetime
    issued_at: datetime


def _session_error(code: str = "session_expired", message: str = SESSION_EXPIRED) -> AppError:
    return AppError(401, code, message, clear_auth=True)


async def _issue(
    db: AsyncSession,
    settings: Settings,
    user: User,
    now: datetime,
    *,
    user_agent: str | None,
    family_id: uuid.UUID | None = None,
    absolute_expires_at: datetime | None = None,
) -> SessionTokens:
    family_id = family_id or uuid.uuid4()
    absolute = absolute_expires_at or now + timedelta(days=settings.refresh_token_days)
    refresh = create_refresh_token(settings, user.id, family_id, absolute, now)
    db.add(
        RefreshToken(
            jti=refresh.jti,
            user_id=user.id,
            family_id=family_id,
            token_hash=hash_token(refresh.token),
            issued_at=now,
            absolute_expires_at=absolute,
            user_agent=(user_agent or "")[:255] or None,
        )
    )
    access = create_access_token(settings, user.id, now, family_id)
    return SessionTokens(user, access, refresh, absolute, now)


async def register(
    db: AsyncSession,
    settings: Settings,
    *,
    display_name: str,
    email: str,
    password: str,
    user_agent: str | None,
    now: datetime,
) -> SessionTokens:
    user = User(display_name=display_name, email=email, password_hash=hash_password(password))
    db.add(user)
    try:
        await db.flush()
    except IntegrityError as exc:
        await db.rollback()
        raise AppError(
            409, "email_taken", "An account with this email already exists. Try logging in."
        ) from exc
    tokens = await _issue(db, settings, user, now, user_agent=user_agent)
    await db.commit()
    return tokens


async def login(
    db: AsyncSession,
    settings: Settings,
    limiter: LoginLimiter,
    *,
    email: str,
    password: str,
    ip: str,
    user_agent: str | None,
    now: datetime,
) -> SessionTokens:
    wait = limiter.retry_after(ip, email)
    if wait:
        raise AppError(
            429,
            "too_many_attempts",
            "Too many tries. Please wait a few minutes and try again.",
            headers={"Retry-After": str(wait)},
        )

    user = await db.scalar(select(User).where(User.email == email))
    if user is None:
        burn_password_check(password)  # same work as a real check: no timing hint
        limiter.record_failure(ip, email)
        raise INVALID_CREDENTIALS
    valid, new_hash = verify_password(password, user.password_hash)
    if not valid:
        limiter.record_failure(ip, email)
        raise INVALID_CREDENTIALS

    limiter.reset(ip, email)
    if new_hash:
        user.password_hash = new_hash
    tokens = await _issue(db, settings, user, now, user_agent=user_agent)
    await db.commit()
    return tokens


async def _revoke_family(db: AsyncSession, family_id: uuid.UUID, now: datetime) -> None:
    await db.execute(
        update(RefreshToken)
        .where(RefreshToken.family_id == family_id, RefreshToken.revoked_at.is_(None))
        .values(revoked_at=now)
    )


async def refresh(
    db: AsyncSession,
    settings: Settings,
    *,
    token: str | None,
    user_agent: str | None,
    now: datetime,
) -> SessionTokens:
    if not token:
        raise _session_error("not_authenticated", "Please log in.")
    try:
        claims = decode_token(settings, token, "refresh")
    except InvalidTokenError as exc:
        raise _session_error() if exc.expired else _session_error("invalid_session") from exc

    row = await db.scalar(
        select(RefreshToken).where(RefreshToken.jti == uuid.UUID(claims["jti"])).with_for_update()
    )
    if row is None or row.token_hash != hash_token(token):
        raise _session_error("invalid_session")
    if row.revoked_at is not None:
        raise _session_error()
    if row.used_at is not None:
        # This token was already exchanged: someone else may hold a copy.
        await _revoke_family(db, row.family_id, now)
        await db.commit()
        raise _session_error(
            "session_revoked", "For your safety we logged you out. Please log in again."
        )
    if row.absolute_expires_at <= now:
        raise _session_error()

    user = await db.get(User, row.user_id)
    if user is None:
        raise _session_error("invalid_session")
    row.used_at = now
    tokens = await _issue(
        db,
        settings,
        user,
        now,
        user_agent=user_agent,
        family_id=row.family_id,
        absolute_expires_at=row.absolute_expires_at,
    )
    await db.commit()
    return tokens


async def logout(db: AsyncSession, settings: Settings, *, token: str | None, now: datetime) -> None:
    """End this device's session. An unknown or broken token is simply ignored."""
    if not token:
        return
    try:
        claims = decode_token(settings, token, "refresh", verify_exp=False)
    except InvalidTokenError:
        return
    family = claims.get("fam")
    if family:
        await _revoke_family(db, uuid.UUID(family), now)
        await db.commit()


async def logout_all(db: AsyncSession, user_id: uuid.UUID, now: datetime) -> None:
    await db.execute(
        update(RefreshToken)
        .where(RefreshToken.user_id == user_id, RefreshToken.revoked_at.is_(None))
        .values(revoked_at=now)
    )
    await db.commit()

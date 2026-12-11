"""The learner's own account: profile, password, sessions (devices) and deletion."""

import uuid
from datetime import datetime

from sqlalchemy import delete, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AppError
from app.core.security import hash_password, verify_password
from app.models import RefreshToken, User
from app.schemas.me import DeviceSessionOut, ProfileIn
from app.services.rate_limit import LoginLimiter

WRONG_PASSWORD = AppError(403, "wrong_password", "That password is not right.")
TOO_MANY = AppError(
    429, "too_many_attempts", "Too many tries. Please wait a few minutes and try again."
)


async def update_profile(db: AsyncSession, user: User, body: ProfileIn) -> User:
    for field, value in body.model_dump(exclude_unset=True).items():
        if value is not None:
            setattr(user, field, value)
    await db.commit()
    await db.refresh(user)
    return user


def _check_password(user: User, password: str, limiter: LoginLimiter, ip: str) -> None:
    """Confirm a sensitive action. Wrong tries count like failed logins."""
    if limiter.retry_after(ip, user.email):
        raise TOO_MANY
    valid, _ = verify_password(password, user.password_hash)
    if not valid:
        limiter.record_failure(ip, user.email)
        raise WRONG_PASSWORD
    limiter.reset(ip, user.email)


async def change_password(
    db: AsyncSession,
    user: User,
    *,
    current: str,
    new: str,
    keep_family: uuid.UUID | None,
    limiter: LoginLimiter,
    ip: str,
    now: datetime,
) -> None:
    """Change the password and log out every other device (this one stays in)."""
    _check_password(user, current, limiter, ip)
    user.password_hash = hash_password(new)
    query = update(RefreshToken).where(
        RefreshToken.user_id == user.id, RefreshToken.revoked_at.is_(None)
    )
    if keep_family is not None:
        query = query.where(RefreshToken.family_id != keep_family)
    await db.execute(query.values(revoked_at=now))
    await db.commit()


async def delete_account(
    db: AsyncSession, user: User, *, password: str, limiter: LoginLimiter, ip: str
) -> None:
    """Delete the user. Every table that holds their data cascades from users."""
    _check_password(user, password, limiter, ip)
    await db.execute(delete(User).where(User.id == user.id))
    await db.commit()


async def list_sessions(
    db: AsyncSession, user_id: uuid.UUID, current: uuid.UUID | None, now: datetime
) -> list[DeviceSessionOut]:
    """Open sessions: one per refresh chain that is neither revoked nor past its end."""
    rows = await db.execute(
        select(
            RefreshToken.family_id,
            func.min(RefreshToken.issued_at),
            func.max(RefreshToken.issued_at),
            func.max(RefreshToken.absolute_expires_at),
            func.bool_or(RefreshToken.revoked_at.is_not(None)),
        )
        .where(RefreshToken.user_id == user_id)
        .group_by(RefreshToken.family_id)
    )
    open_ = [
        (fam, started, last, expires)
        for fam, started, last, expires, revoked in rows
        if not revoked and expires > now
    ]
    agents = dict(
        (
            await db.execute(
                select(RefreshToken.family_id, RefreshToken.user_agent)
                .where(RefreshToken.family_id.in_([f for f, *_ in open_]))
                .order_by(RefreshToken.issued_at)
            )
        ).all()
    )  # later rows win: the newest user agent of each chain
    out = [
        DeviceSessionOut(
            id=fam,
            started_at=started,
            last_active_at=last,
            expires_at=expires,
            user_agent=agents.get(fam),
            current=fam == current,
        )
        for fam, started, last, expires in open_
    ]
    return sorted(out, key=lambda s: (not s.current, -s.last_active_at.timestamp()))


async def end_session(
    db: AsyncSession, user_id: uuid.UUID, family_id: uuid.UUID, now: datetime
) -> None:
    result = await db.execute(
        update(RefreshToken)
        .where(
            RefreshToken.user_id == user_id,
            RefreshToken.family_id == family_id,
            RefreshToken.revoked_at.is_(None),
        )
        .values(revoked_at=now)
    )
    if not result.rowcount:  # type: ignore[attr-defined]
        raise AppError(404, "session_not_found", "That session is already closed.")
    await db.commit()

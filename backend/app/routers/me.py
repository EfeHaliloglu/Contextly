"""/me: the learner's profile, password, devices, account deletion and stats."""

import uuid

from fastapi import APIRouter, Request, Response, status

from app.core.cookies import clear_auth_cookies
from app.deps import DB, AppSettings, CurrentAuth, Limiter, StudyNow, client_ip, utcnow
from app.schemas.auth import UserOut
from app.schemas.me import (
    DeleteAccountIn,
    DeviceSessionOut,
    PasswordIn,
    ProfileIn,
    StatsOut,
)
from app.services import account, stats

router = APIRouter(prefix="/me", tags=["me"])


@router.get("", response_model=UserOut)
async def me(auth: CurrentAuth) -> UserOut:
    return UserOut.model_validate(auth.user)


@router.patch("", response_model=UserOut)
async def update_me(body: ProfileIn, db: DB, auth: CurrentAuth) -> UserOut:
    return UserOut.model_validate(await account.update_profile(db, auth.user, body))


@router.put("/password", status_code=status.HTTP_204_NO_CONTENT)
async def change_password(
    body: PasswordIn, request: Request, db: DB, auth: CurrentAuth, limiter: Limiter
) -> None:
    await account.change_password(
        db,
        auth.user,
        current=body.current_password,
        new=body.new_password,
        keep_family=auth.family_id,
        limiter=limiter,
        ip=client_ip(request),
        now=utcnow(),
    )


@router.delete("", status_code=status.HTTP_204_NO_CONTENT)
async def delete_me(
    body: DeleteAccountIn,
    request: Request,
    response: Response,
    db: DB,
    settings: AppSettings,
    auth: CurrentAuth,
    limiter: Limiter,
) -> None:
    await account.delete_account(
        db, auth.user, password=body.password, limiter=limiter, ip=client_ip(request)
    )
    clear_auth_cookies(settings, response)


@router.get("/sessions", response_model=list[DeviceSessionOut])
async def sessions(db: DB, auth: CurrentAuth) -> list[DeviceSessionOut]:
    return await account.list_sessions(db, auth.user.id, auth.family_id, utcnow())


@router.delete("/sessions/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
async def end_session(
    session_id: uuid.UUID, response: Response, db: DB, settings: AppSettings, auth: CurrentAuth
) -> None:
    await account.end_session(db, auth.user.id, session_id, utcnow())
    if session_id == auth.family_id:
        clear_auth_cookies(settings, response)


@router.get("/stats", response_model=StatsOut)
async def my_stats(db: DB, auth: CurrentAuth, now: StudyNow, tz: str | None = None) -> StatsOut:
    return await stats.stats(db, auth.user, now, tz)

"""/auth: register, login, refresh, logout, logout-all, session."""

from datetime import datetime

from fastapi import APIRouter, Request, Response, status

from app.core.cookies import (
    REFRESH_COOKIE,
    clear_auth_cookies,
    set_access_cookie,
    set_session_cookies,
)
from app.deps import DB, AppSettings, CurrentAuth, Limiter, client_ip, user_agent, utcnow
from app.schemas.auth import LoginIn, RegisterIn, SessionOut, UserOut
from app.services import auth as auth_service
from app.services.auth import SessionTokens

router = APIRouter(prefix="/auth", tags=["auth"])


def _seconds_left(expires_at: datetime, now: datetime) -> int:
    return max(0, int((expires_at - now).total_seconds()))


def _start_session(settings: AppSettings, response: Response, tokens: SessionTokens) -> SessionOut:
    now = tokens.issued_at
    set_access_cookie(settings, response, tokens.access.token, tokens.access.expires_at, now)
    set_session_cookies(settings, response, tokens.refresh.token, tokens.session_expires_at, now)
    return SessionOut(
        user=UserOut.model_validate(tokens.user),
        access_expires_at=tokens.access.expires_at,
        access_expires_in=_seconds_left(tokens.access.expires_at, now),
        session_expires_at=tokens.session_expires_at,
    )


@router.post("/register", response_model=SessionOut, status_code=status.HTTP_201_CREATED)
async def register(
    body: RegisterIn, request: Request, response: Response, db: DB, settings: AppSettings
) -> SessionOut:
    tokens = await auth_service.register(
        db,
        settings,
        display_name=body.display_name,
        email=body.email,
        password=body.password,
        user_agent=user_agent(request),
        now=utcnow(),
    )
    return _start_session(settings, response, tokens)


@router.post("/login", response_model=SessionOut)
async def login(
    body: LoginIn,
    request: Request,
    response: Response,
    db: DB,
    settings: AppSettings,
    limiter: Limiter,
) -> SessionOut:
    tokens = await auth_service.login(
        db,
        settings,
        limiter,
        email=body.email,
        password=body.password,
        ip=client_ip(request),
        user_agent=user_agent(request),
        now=utcnow(),
    )
    return _start_session(settings, response, tokens)


@router.post("/refresh", response_model=SessionOut)
async def refresh(
    request: Request, response: Response, db: DB, settings: AppSettings
) -> SessionOut:
    tokens = await auth_service.refresh(
        db,
        settings,
        token=request.cookies.get(REFRESH_COOKIE),
        user_agent=user_agent(request),
        now=utcnow(),
    )
    return _start_session(settings, response, tokens)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    request: Request, response: Response, db: DB, settings: AppSettings, _: CurrentAuth
) -> None:
    await auth_service.logout(db, settings, token=request.cookies.get(REFRESH_COOKIE), now=utcnow())
    clear_auth_cookies(settings, response)


@router.post("/logout-all", status_code=status.HTTP_204_NO_CONTENT)
async def logout_all(response: Response, db: DB, settings: AppSettings, auth: CurrentAuth) -> None:
    await auth_service.logout_all(db, auth.user.id, utcnow())
    clear_auth_cookies(settings, response)


@router.get("/session", response_model=SessionOut)
async def session(auth: CurrentAuth) -> SessionOut:
    return SessionOut(
        user=UserOut.model_validate(auth.user),
        access_expires_at=auth.access_expires_at,
        access_expires_in=_seconds_left(auth.access_expires_at, utcnow()),
    )

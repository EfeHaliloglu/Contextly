"""Auth cookies. Both JWTs are HttpOnly; only the CSRF value is readable by JavaScript."""

import secrets
from datetime import datetime

from starlette.responses import Response

from app.core.config import Settings

ACCESS_COOKIE = "ctx_access"
REFRESH_COOKIE = "ctx_refresh"
CSRF_COOKIE = "ctx_csrf"
CSRF_HEADER = "x-csrf-token"

ACCESS_PATH = "/api"
REFRESH_PATH = "/api/v1/auth"
CSRF_PATH = "/"


def new_csrf_token() -> str:
    return secrets.token_urlsafe(32)


def _seconds_until(moment: datetime, now: datetime) -> int:
    return max(0, int((moment - now).total_seconds()))


def set_access_cookie(
    settings: Settings, response: Response, token: str, expires_at: datetime, now: datetime
) -> None:
    response.set_cookie(
        ACCESS_COOKIE,
        token,
        max_age=_seconds_until(expires_at, now),
        path=ACCESS_PATH,
        secure=settings.cookie_secure,
        httponly=True,
        samesite="lax",
    )


def set_session_cookies(
    settings: Settings, response: Response, refresh_token: str, expires_at: datetime, now: datetime
) -> None:
    """Refresh token + a fresh CSRF value; both live until the session's absolute end."""
    secure = settings.cookie_secure
    max_age = _seconds_until(expires_at, now)
    response.set_cookie(
        REFRESH_COOKIE,
        refresh_token,
        max_age=max_age,
        path=REFRESH_PATH,
        secure=secure,
        httponly=True,
        samesite="strict",
    )
    response.set_cookie(
        CSRF_COOKIE,
        new_csrf_token(),
        max_age=max_age,
        path=CSRF_PATH,
        secure=secure,
        httponly=False,
        samesite="strict",
    )


def clear_auth_cookies(settings: Settings, response: Response) -> None:
    secure = settings.cookie_secure
    for name, path, httponly in (
        (ACCESS_COOKIE, ACCESS_PATH, True),
        (REFRESH_COOKIE, REFRESH_PATH, True),
        (CSRF_COOKIE, CSRF_PATH, False),
    ):
        response.delete_cookie(name, path=path, secure=secure, httponly=httponly, samesite="lax")

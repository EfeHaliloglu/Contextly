"""Auth: cookies, login limits, token expiry, rotation, theft detection, logout, CSRF."""

from datetime import UTC, datetime, timedelta
from typing import Any

import pytest
import time_machine
from httpx import AsyncClient, Response
from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.cookies import ACCESS_COOKIE, CSRF_COOKIE, REFRESH_COOKIE
from app.core.middleware import inline_script_hashes
from app.models import User
from tests.conftest import make_client

START = datetime(2026, 12, 1, 9, 0, tzinfo=UTC)
PASSWORD = "correct horse battery"
EMAIL = "ana@example.com"


@pytest.fixture
async def api(db: AsyncSession) -> Any:
    """A fresh browser on empty tables."""
    async with make_client() as c:
        yield c


async def signup(client: AsyncClient, email: str = EMAIL) -> Response:
    response = await client.post(
        "/api/v1/auth/register",
        json={"display_name": "Ana", "email": email, "password": PASSWORD},
    )
    assert response.status_code == 201, response.text
    return response


async def login(client: AsyncClient, email: str = EMAIL, password: str = PASSWORD) -> Response:
    return await client.post("/api/v1/auth/login", json={"email": email, "password": password})


def jar(client: AsyncClient) -> dict[str, str]:
    return {c.name: c.value for c in client.cookies.jar}


async def post_with(
    client: AsyncClient, path: str, cookies: dict[str, str], *, csrf: bool = True
) -> Response:
    """Send exactly these cookies (the client's jar drops expired ones on its own)."""
    headers = {"cookie": "; ".join(f"{k}={v}" for k, v in cookies.items())}
    if csrf and CSRF_COOKIE in cookies:
        headers["x-csrf-token"] = cookies[CSRF_COOKIE]
    return await client.post(path, headers=headers)


async def get_session(client: AsyncClient, access: str) -> Response:
    return await client.get("/api/v1/auth/session", headers={"cookie": f"{ACCESS_COOKIE}={access}"})


def error_code(response: Response) -> str:
    code: str = response.json()["error"]["code"]
    return code


# --------------------------------------------------------------------------- register / login


async def test_register_sets_three_cookies_with_safe_flags(api: AsyncClient) -> None:
    response = await signup(api)
    body = response.json()
    assert body["user"]["email"] == EMAIL
    assert body["user"]["theme"] == "system"
    assert "password_hash" not in body["user"]

    cookies = {h.split("=", 1)[0]: h.lower() for h in response.headers.get_list("set-cookie")}
    assert set(cookies) == {ACCESS_COOKIE, REFRESH_COOKIE, CSRF_COOKIE}
    assert "httponly" in cookies[ACCESS_COOKIE] and "path=/api" in cookies[ACCESS_COOKIE]
    assert "samesite=lax" in cookies[ACCESS_COOKIE]
    assert "httponly" in cookies[REFRESH_COOKIE] and "samesite=strict" in cookies[REFRESH_COOKIE]
    assert "path=/api/v1/auth" in cookies[REFRESH_COOKIE]
    assert "httponly" not in cookies[CSRF_COOKIE]  # the app must read it
    assert "max-age=604800" in cookies[REFRESH_COOKIE]  # 7 days
    assert body["access_expires_in"] == 600  # the browser times its refresh with this


async def test_secure_flag_follows_settings(db: AsyncSession) -> None:
    from app.core.config import get_settings
    from app.main import create_app

    app = create_app(get_settings().model_copy(update={"cookie_secure": True}))
    async with make_client(app) as c:
        response = await signup(c)
    assert all("secure" in h.lower() for h in response.headers.get_list("set-cookie"))
    assert "strict-transport-security" in response.headers


async def test_duplicate_email_is_rejected_case_insensitively(api: AsyncClient) -> None:
    await signup(api, "Ana@Example.com")
    response = await api.post(
        "/api/v1/auth/register",
        json={"display_name": "Other", "email": "ana@example.com", "password": PASSWORD},
    )
    assert response.status_code == 409
    assert error_code(response) == "email_taken"


async def test_short_password_gets_a_clear_error(api: AsyncClient) -> None:
    response = await api.post(
        "/api/v1/auth/register",
        json={"display_name": "Ana", "email": EMAIL, "password": "short"},
    )
    assert response.status_code == 422
    body = response.json()["error"]
    assert body["code"] == "validation_error"
    assert body["message"].startswith("password:")


async def test_wrong_password_and_unknown_email_look_the_same(api: AsyncClient) -> None:
    await signup(api)
    wrong = await login(api, password="not the password")
    unknown = await login(api, email="nobody@example.com")
    assert wrong.status_code == unknown.status_code == 401
    assert wrong.json() == unknown.json()
    assert wrong.json()["error"]["message"] == "Email or password is incorrect."


async def test_login_is_limited_after_five_failures(api: AsyncClient) -> None:
    await signup(api)
    with time_machine.travel(START, tick=False) as traveller:
        for _ in range(5):
            assert (await login(api, password="wrong password")).status_code == 401
        blocked = await login(api)  # even the right password waits
        assert blocked.status_code == 429
        assert error_code(blocked) == "too_many_attempts"
        assert int(blocked.headers["retry-after"]) > 0

        traveller.shift(timedelta(minutes=15, seconds=1))
        assert (await login(api)).status_code == 200


async def test_successful_login_resets_the_counter(api: AsyncClient) -> None:
    await signup(api)
    for _ in range(4):
        await login(api, password="wrong password")
    assert (await login(api)).status_code == 200
    for _ in range(4):
        assert (await login(api, password="wrong password")).status_code == 401


# --------------------------------------------------------------------------- expiry and rotation


async def test_access_token_is_rejected_after_ten_minutes(api: AsyncClient) -> None:
    with time_machine.travel(START, tick=False) as traveller:
        await signup(api)
        first = jar(api)
        assert (await get_session(api, first[ACCESS_COOKIE])).status_code == 200

        traveller.shift(timedelta(minutes=9))
        later = await get_session(api, first[ACCESS_COOKIE])
        assert later.status_code == 200
        assert later.json()["access_expires_in"] == 60

        traveller.shift(timedelta(minutes=2))  # 11 minutes after login
        expired = await get_session(api, first[ACCESS_COOKIE])
        assert expired.status_code == 401
        assert error_code(expired) == "access_expired"

        refreshed = await post_with(api, "/api/v1/auth/refresh", first)
        assert refreshed.status_code == 200
        assert (await get_session(api, jar(api)[ACCESS_COOKIE])).status_code == 200


async def test_refresh_is_rejected_after_seven_days_and_never_slides(api: AsyncClient) -> None:
    with time_machine.travel(START, tick=False) as traveller:
        session_end = (await signup(api)).json()["session_expires_at"]

        for day in (3, 6):
            traveller.move_to(START + timedelta(days=day))
            response = await post_with(api, "/api/v1/auth/refresh", jar(api))
            assert response.status_code == 200
            assert response.json()["session_expires_at"] == session_end  # not extended

        cookies = jar(api)
        traveller.move_to(START + timedelta(days=7, minutes=1))
        response = await post_with(api, "/api/v1/auth/refresh", cookies)
        assert response.status_code == 401
        assert error_code(response) == "session_expired"
        cleared = " ".join(response.headers.get_list("set-cookie")).lower()
        assert f"{REFRESH_COOKIE}=" in cleared and "max-age=0" in cleared


async def test_reusing_a_refresh_token_revokes_the_whole_chain(api: AsyncClient) -> None:
    await signup(api)
    old = jar(api)
    assert (await post_with(api, "/api/v1/auth/refresh", old)).status_code == 200
    new = jar(api)
    assert new[REFRESH_COOKIE] != old[REFRESH_COOKIE]

    stolen = await post_with(api, "/api/v1/auth/refresh", old)  # replayed copy
    assert stolen.status_code == 401
    assert error_code(stolen) == "session_revoked"

    legit = await post_with(api, "/api/v1/auth/refresh", new)  # the real user is out too
    assert legit.status_code == 401


async def test_forged_refresh_token_is_rejected(api: AsyncClient) -> None:
    await signup(api)
    cookies = jar(api) | {REFRESH_COOKIE: "not-a-real-token"}
    response = await post_with(api, "/api/v1/auth/refresh", cookies)
    assert response.status_code == 401
    assert error_code(response) == "invalid_session"


# --------------------------------------------------------------------------- logout


async def test_logout_ends_this_session(api: AsyncClient) -> None:
    await signup(api)
    before = jar(api)
    response = await post_with(api, "/api/v1/auth/logout", before)
    assert response.status_code == 204
    assert (await post_with(api, "/api/v1/auth/refresh", before)).status_code == 401


async def test_logout_all_ends_every_device(api: AsyncClient) -> None:
    await signup(api)
    async with make_client() as phone:
        assert (await login(phone)).status_code == 200
        phone_cookies = jar(phone)
    laptop = jar(api)

    assert (await post_with(api, "/api/v1/auth/logout-all", laptop)).status_code == 204
    assert (await post_with(api, "/api/v1/auth/refresh", phone_cookies)).status_code == 401


async def test_deleted_user_cannot_use_their_token(api: AsyncClient, db: AsyncSession) -> None:
    await signup(api)
    access = jar(api)[ACCESS_COOKIE]
    await db.execute(delete(User))
    await db.commit()
    assert (await get_session(api, access)).status_code == 401


# --------------------------------------------------------------------------- CSRF and headers


async def test_unsafe_request_without_csrf_header_is_refused(api: AsyncClient) -> None:
    await signup(api)
    response = await post_with(api, "/api/v1/auth/refresh", jar(api), csrf=False)
    assert response.status_code == 403
    assert error_code(response) == "csrf_failed"


async def test_wrong_csrf_value_is_refused(api: AsyncClient) -> None:
    await signup(api)
    cookies = jar(api)
    response = await api.post(
        "/api/v1/auth/refresh",
        headers={
            "cookie": "; ".join(f"{k}={v}" for k, v in cookies.items()),
            "x-csrf-token": "guess",
        },
    )
    assert response.status_code == 403


@pytest.mark.parametrize("origin", ["https://evil.example", None])
async def test_foreign_or_missing_origin_is_refused(db: AsyncSession, origin: str | None) -> None:
    async with make_client() as c:
        if origin is None:
            del c.headers["origin"]
        else:
            c.headers["origin"] = origin
        response = await login(c)
    assert response.status_code == 403
    assert error_code(response) == "origin_rejected"


async def test_security_headers_on_api_responses(client: AsyncClient) -> None:
    response = await client.get("/api/v1/health")
    csp = response.headers["content-security-policy"]
    assert "default-src 'self'" in csp
    assert "frame-ancestors 'none'" in csp
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["referrer-policy"] == "same-origin"
    assert response.headers["cache-control"] == "no-store"


async def test_unknown_api_route_uses_the_error_shape(client: AsyncClient) -> None:
    response = await client.get("/api/v1/does-not-exist")
    assert response.status_code == 404
    assert response.json() == {"error": {"code": "not_found", "message": "We couldn't find that."}}


def test_csp_allows_only_the_shell_inline_script() -> None:
    html = '<script src="/app.js"></script><script>start()</script>'
    hashes = inline_script_hashes(html)
    assert len(hashes) == 1
    assert hashes[0].startswith("'sha256-")

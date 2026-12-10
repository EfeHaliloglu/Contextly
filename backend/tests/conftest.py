"""Shared fixtures. Tests run against TEST_DATABASE_URL when it is set."""

import os
from collections.abc import AsyncIterator

import pytest
from httpx import ASGITransport, AsyncClient

from app.core.config import Settings, get_settings

_base = Settings()  # type: ignore[call-arg]
if _base.test_database_url:
    os.environ["DATABASE_URL"] = _base.test_database_url
os.environ["APP_ENV"] = "test"
get_settings.cache_clear()

from sqlalchemy import make_url  # noqa: E402
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, create_async_engine  # noqa: E402

from app.main import create_app  # noqa: E402
from tests.db import reset_schema, session_for, truncate_all  # noqa: E402

ORIGIN = "http://localhost:5173"


def make_client(app: object | None = None) -> AsyncClient:
    """A browser-like client: sends our Origin and keeps cookies."""
    return AsyncClient(
        transport=ASGITransport(app=app or create_app()),  # type: ignore[arg-type]
        base_url="http://testserver",
        headers={"origin": ORIGIN},
    )


@pytest.fixture
async def client() -> AsyncIterator[AsyncClient]:
    async with make_client() as c:
        yield c


@pytest.fixture(scope="session")
async def engine() -> AsyncIterator[AsyncEngine]:
    """Session-wide engine on a schema freshly built by the Alembic migrations."""
    url = make_url(get_settings().database_url)
    # The schema is dropped and rebuilt: never let that happen to a real database.
    if not (url.database or "").endswith("_test"):
        pytest.fail(f"refusing to reset {url.database!r}: set TEST_DATABASE_URL to a *_test DB")
    eng = create_async_engine(url)
    await reset_schema(eng)
    yield eng
    await eng.dispose()


@pytest.fixture
async def db(engine: AsyncEngine) -> AsyncIterator[AsyncSession]:
    """A session on empty tables."""
    await truncate_all(engine)
    async for session in session_for(engine):
        yield session

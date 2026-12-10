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

from app.main import create_app  # noqa: E402


@pytest.fixture
async def client() -> AsyncIterator[AsyncClient]:
    app = create_app()
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://testserver") as c:
        yield c

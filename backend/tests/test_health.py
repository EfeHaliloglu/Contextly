from pathlib import Path

from httpx import ASGITransport, AsyncClient

from app.core.config import get_settings
from app.main import create_app
from app.routers import health


async def test_health_reports_database_ok(client: AsyncClient) -> None:
    response = await client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}


async def test_health_returns_503_when_database_is_down(client: AsyncClient, monkeypatch) -> None:
    async def _down() -> bool:
        return False

    monkeypatch.setattr(health, "_ping_database", _down)
    response = await client.get("/api/v1/health")
    assert response.status_code == 503
    assert response.json()["database"] == "unreachable"


async def test_docs_hidden_outside_development() -> None:
    settings = get_settings().model_copy(
        update={"app_env": "production", "frontend_dist": Path("/nonexistent")}
    )
    app = create_app(settings)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://t") as c:
        assert (await c.get("/docs")).status_code == 404
        assert (await c.get("/openapi.json")).status_code == 404


def test_short_secret_is_rejected() -> None:
    import pytest
    from pydantic import ValidationError

    from app.core.config import Settings

    with pytest.raises(ValidationError):
        Settings(
            database_url="postgresql+asyncpg://x/y",
            jwt_access_secret="short",
            jwt_refresh_secret="x" * 64,
        )

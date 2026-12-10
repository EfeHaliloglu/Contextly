"""FastAPI application: JSON API under /api/v1 and the built SPA at the root."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

from app.core.config import Settings, get_settings
from app.db.session import get_engine
from app.routers import health

API_PREFIX = "/api/v1"
SPA_SHELL = "200.html"  # adapter-static fallback page


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    yield
    await get_engine().dispose()


def _mount_frontend(app: FastAPI, dist: Path) -> None:
    """Serve the static SvelteKit build; unknown paths fall back to the SPA shell."""
    shell = dist / SPA_SHELL
    dist_root = dist.resolve()

    @app.get("/{path:path}", include_in_schema=False)
    async def spa(path: str) -> FileResponse:
        if path.startswith("api/"):
            raise HTTPException(status_code=404)
        candidate = (dist / path).resolve()
        if path and candidate.is_file() and candidate.is_relative_to(dist_root):
            return FileResponse(candidate)
        return FileResponse(shell)


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    docs = settings.is_development
    app = FastAPI(
        title="Contextly API",
        version="0.1.0",
        lifespan=lifespan,
        docs_url="/docs" if docs else None,
        redoc_url=None,
        openapi_url="/openapi.json" if docs else None,
    )
    app.include_router(health.router, prefix=API_PREFIX)

    if (settings.frontend_dist / SPA_SHELL).is_file():
        _mount_frontend(app, settings.frontend_dist)
    return app


app = create_app()

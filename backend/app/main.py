"""FastAPI application: JSON API under /api/v1 and the built SPA at the root."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

from app.core.config import Settings, get_settings
from app.core.errors import install_error_handlers
from app.core.middleware import (
    CSRFMiddleware,
    SecurityHeadersMiddleware,
    build_csp,
    inline_script_hashes,
)
from app.db.session import get_engine
from app.routers import attempts, auth, demo, health, tests, words
from app.services.rate_limit import LoginLimiter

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
    app.state.settings = settings
    app.state.login_limiter = LoginLimiter()
    install_error_handlers(app)

    app.include_router(health.router, prefix=API_PREFIX)
    for module in (auth, tests, attempts, words, demo):
        app.include_router(module.router, prefix=API_PREFIX)
    # Keep this after every API router: unknown /api paths get a JSON 404.

    @app.api_route(
        "/api/{path:path}",
        methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
        include_in_schema=False,
    )
    async def api_not_found(path: str) -> None:
        raise HTTPException(status_code=404)

    script_hashes: list[str] = []
    shell = settings.frontend_dist / SPA_SHELL
    if shell.is_file():
        script_hashes = inline_script_hashes(shell.read_text("utf-8"))
        _mount_frontend(app, settings.frontend_dist)

    # Added last = runs first: security headers wrap every response, CSRF errors included.
    app.add_middleware(CSRFMiddleware, allowed_origins=settings.allowed_origins)
    app.add_middleware(
        SecurityHeadersMiddleware, csp=build_csp(script_hashes), hsts=settings.cookie_secure
    )
    return app


app = create_app()

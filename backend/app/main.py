"""FastAPI application: JSON API under /api/v1 and the built SPA at the root."""

import mimetypes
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
    StaticGZipMiddleware,
    build_csp,
    inline_script_hashes,
)
from app.db.session import get_engine
from app.routers import (
    attempts,
    auth,
    demo,
    health,
    me,
    mix,
    notebook,
    placement,
    testing,
    tests,
    words,
)
from app.services.rate_limit import LoginLimiter

# Not in every OS mime table; browsers want the right type for the PWA manifest.
mimetypes.add_type("application/manifest+json", ".webmanifest")

API_PREFIX = "/api/v1"
SPA_SHELL = "200.html"  # adapter-static fallback page


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    yield
    await get_engine().dispose()


IMMUTABLE = "public, max-age=31536000, immutable"  # hashed file names under _app/immutable
REVALIDATE = "no-cache"  # HTML and other files: always check for a new build


def _mount_frontend(app: FastAPI, dist: Path) -> None:
    """Serve the static SvelteKit build.

    A file if it exists; a prerendered page (index.html, about.html, about/index.html)
    if there is one; otherwise the SPA shell, which renders the route in the browser.
    """
    shell = dist / SPA_SHELL
    dist_root = dist.resolve()

    def _inside(candidate: Path) -> bool:
        return candidate.is_file() and candidate.is_relative_to(dist_root)

    @app.get("/{path:path}", include_in_schema=False)
    async def spa(path: str) -> FileResponse:
        clean = path.strip("/")
        options = [clean] if clean else []
        options += [f"{clean}.html", f"{clean}/index.html"] if clean else ["index.html"]
        for option in options:
            candidate = (dist / option).resolve()
            if _inside(candidate):
                cache = IMMUTABLE if clean.startswith("_app/immutable/") else REVALIDATE
                return FileResponse(candidate, headers={"Cache-Control": cache})
        return FileResponse(shell, headers={"Cache-Control": REVALIDATE})


def _page_script_hashes(dist: Path) -> list[str]:
    """CSP hashes for the inline scripts of every HTML page (shell and prerendered pages)."""
    hashes: set[str] = set()
    for page in sorted(dist.rglob("*.html")):
        hashes.update(inline_script_hashes(page.read_text("utf-8")))
    return sorted(hashes)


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
    app.state.study_offsets = {}
    install_error_handlers(app)

    app.include_router(health.router, prefix=API_PREFIX)
    for module in (auth, me, tests, attempts, placement, mix, words, demo, notebook):
        app.include_router(module.router, prefix=API_PREFIX)
    if settings.app_env == "test":
        app.include_router(testing.router, prefix=API_PREFIX)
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
        script_hashes = _page_script_hashes(settings.frontend_dist)
        _mount_frontend(app, settings.frontend_dist)

    # Added last = runs first: security headers wrap every response, CSRF errors included.
    app.add_middleware(StaticGZipMiddleware)
    app.add_middleware(CSRFMiddleware, allowed_origins=settings.allowed_origins)
    app.add_middleware(
        SecurityHeadersMiddleware, csp=build_csp(script_hashes), hsts=settings.cookie_secure
    )
    return app


app = create_app()

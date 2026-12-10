"""Serve the built SPA and the API on one origin for the browser tests.

- database: <your database>_e2e (created if missing, migrated, content imported)
- origin: http://127.0.0.1:8100 (E2E_PORT to change)
- frontend: frontend/build (build it first; Playwright's webServer does)

Run with the backend environment: uv run --project backend python scripts/e2e_server.py
"""

from __future__ import annotations

import asyncio
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / "backend"
PORT = int(os.environ.get("E2E_PORT", "8100"))

sys.path.insert(0, str(BACKEND))

from sqlalchemy.engine import make_url  # noqa: E402

from app.core.config import Settings  # noqa: E402


async def ensure_database(url: str) -> None:
    import asyncpg  # type: ignore[import-untyped]

    target = make_url(url)
    admin = target.set(drivername="postgresql", database="postgres")
    conn = await asyncpg.connect(admin.render_as_string(hide_password=False))
    try:
        exists = await conn.fetchval(
            "SELECT 1 FROM pg_database WHERE datname = $1", target.database
        )
        if not exists:
            await conn.execute(f'CREATE DATABASE "{target.database}"')
    finally:
        await conn.close()


def main() -> None:
    base = make_url(Settings().database_url)
    name = base.database or "contextly"
    e2e_url = base.set(database=name if name.endswith("_e2e") else f"{name}_e2e")
    url = e2e_url.render_as_string(hide_password=False)
    asyncio.run(ensure_database(url))

    origin = f"http://127.0.0.1:{PORT}"
    env = {
        **os.environ,
        "DATABASE_URL": url,
        "APP_ENV": "test",
        "APP_ORIGIN": origin,
        "COOKIE_SECURE": "false",
        "FRONTEND_DIST": str(ROOT / "frontend" / "build"),
    }
    python = sys.executable
    # Fixed commands with our own interpreter: no untrusted input.
    for args in (["alembic", "upgrade", "head"], ["app.cli", "content", "import"]):
        subprocess.run([python, "-m", *args], cwd=BACKEND, env=env, check=True)  # noqa: S603
    print(f"e2e server on {origin}", flush=True)

    # In this process, so stopping it stops the server too (no orphan on Windows).
    import uvicorn

    os.environ.update(env)
    os.chdir(BACKEND)
    uvicorn.run("app.main:app", host="127.0.0.1", port=PORT, log_level="warning")


if __name__ == "__main__":
    main()

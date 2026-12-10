"""Start the whole app for development: database, API (:8000) and UI (:5173).

Open http://localhost:5173 — Vite proxies /api to the API, so the browser sees one origin.
Usage: python scripts/dev.py   (or `make dev`, or `./scripts/dev.ps1 dev`)
"""

import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BACKEND, FRONTEND = ROOT / "backend", ROOT / "frontend"


def _start_database() -> None:
    if shutil.which("docker"):
        subprocess.run(["docker", "compose", "up", "-d", "--wait", "db"], cwd=ROOT, check=True)
    else:
        subprocess.run([sys.executable, str(ROOT / "scripts" / "local_postgres.py"), "start"],
                       check=True)


def _migrate_and_import() -> None:
    subprocess.run(["uv", "run", "alembic", "upgrade", "head"], cwd=BACKEND, check=True)
    # Safe to repeat: unchanged tests are skipped.
    subprocess.run(["uv", "run", "contextly", "content", "import"], cwd=BACKEND, check=True)


def main() -> None:
    if not (ROOT / ".env").exists():
        subprocess.run([sys.executable, str(ROOT / "scripts" / "generate_secrets.py")], check=True)
    _start_database()
    _migrate_and_import()

    pnpm = shutil.which("pnpm") or "pnpm"
    procs = [
        subprocess.Popen(
            ["uv", "run", "uvicorn", "app.main:app", "--reload", "--port", "8000"], cwd=BACKEND
        ),
        subprocess.Popen([pnpm, "exec", "vite", "dev", "--port", "5173"], cwd=FRONTEND),
    ]
    print("\nContextly is starting: http://localhost:5173  (Ctrl+C to stop)\n")
    try:
        while all(p.poll() is None for p in procs):
            time.sleep(0.5)
    except KeyboardInterrupt:
        pass
    finally:
        for p in procs:
            _stop_tree(p)


def _stop_tree(proc: subprocess.Popen[bytes]) -> None:
    """Stop a process and its children (uvicorn --reload spawns a worker)."""
    if proc.poll() is not None:
        return
    if sys.platform == "win32":
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(proc.pid)], capture_output=True)
    else:
        proc.terminate()
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()


if __name__ == "__main__":
    main()

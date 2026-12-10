"""Portable Postgres 16 for machines without Docker (Windows).

Downloads the official EnterpriseDB binaries into `.local/pgsql`, keeps data in
`.local/pgdata` and listens on localhost:5432 with the same user, password and
databases as docker-compose.yml. Nothing is installed system-wide.

Usage: python scripts/local_postgres.py start | stop | status
"""

import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / ".local"
PG_HOME = LOCAL / "pgsql"
PG_DATA = LOCAL / "pgdata"
PG_LOG = LOCAL / "postgres.log"
PG_VERSION = "16.13-1"
PG_URL = f"https://get.enterprisedb.com/postgresql/postgresql-{PG_VERSION}-windows-x64-binaries.zip"
USER = PASSWORD = "contextly"
PORT = "5432"
DATABASES = ("contextly", "contextly_test")


def _bin(name: str) -> str:
    suffix = ".exe" if sys.platform == "win32" else ""
    return str(PG_HOME / "bin" / f"{name}{suffix}")


def _run(*args: str, check: bool = True, env: dict[str, str] | None = None) -> int:
    return subprocess.run(args, check=check, env=env).returncode


def ensure_binaries() -> None:
    if Path(_bin("pg_ctl")).exists():
        return
    if sys.platform != "win32":
        sys.exit("Portable binaries are for Windows. Use `docker compose up -d db` instead.")
    LOCAL.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        archive = Path(tmp) / "pgsql.zip"
        print(f"Downloading Postgres {PG_VERSION} binaries (~300 MB)...")
        urllib.request.urlretrieve(PG_URL, archive)  # noqa: S310 - fixed https URL
        with zipfile.ZipFile(archive) as zf:
            zf.extractall(LOCAL)


def ensure_cluster() -> None:
    if (PG_DATA / "PG_VERSION").exists():
        return
    with tempfile.NamedTemporaryFile("w", delete=False, suffix=".txt") as pw:
        pw.write(PASSWORD)
    try:
        _run(
            _bin("initdb"), "-D", str(PG_DATA), "-U", USER, "--pwfile", pw.name,
            "--auth=scram-sha-256", "--encoding=UTF8", "--locale=C",
        )
    finally:
        Path(pw.name).unlink(missing_ok=True)


def is_running() -> bool:
    return _run(_bin("pg_ctl"), "status", "-D", str(PG_DATA), check=False) == 0


def ensure_databases() -> None:
    import os

    env = {**os.environ, "PGPASSWORD": PASSWORD}
    for db in DATABASES:
        exists = subprocess.run(
            [_bin("psql"), "-h", "localhost", "-p", PORT, "-U", USER, "-d", "postgres",
             "-tAc", f"SELECT 1 FROM pg_database WHERE datname = '{db}'"],
            check=True, env=env, capture_output=True, text=True,
        ).stdout.strip()
        if not exists:
            _run(_bin("createdb"), "-h", "localhost", "-p", PORT, "-U", USER, db, env=env)
            print(f"database {db} created")


def start() -> None:
    ensure_binaries()
    ensure_cluster()
    if not is_running():
        # Detach the server from this console so callers' pipes are not held open.
        flags = 0
        if sys.platform == "win32":
            flags = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP
        subprocess.run(
            [_bin("pg_ctl"), "start", "-w", "-D", str(PG_DATA), "-l", str(PG_LOG),
             "-o", f"-p {PORT} -c listen_addresses=localhost"],
            check=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL, creationflags=flags,
        )
    ensure_databases()
    print(f"Postgres is running on localhost:{PORT}")


def stop() -> None:
    if Path(_bin("pg_ctl")).exists() and is_running():
        _run(_bin("pg_ctl"), "stop", "-w", "-D", str(PG_DATA), "-m", "fast")
    print("Postgres stopped")


def main() -> None:
    command = sys.argv[1] if len(sys.argv) > 1 else "status"
    if command == "start":
        start()
    elif command == "stop":
        stop()
    elif command == "status":
        running = Path(_bin("pg_ctl")).exists() and is_running()
        print("running" if running else "stopped")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()

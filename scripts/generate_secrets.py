"""Create `.env` from `.env.example` and fill empty JWT secrets.

Never overwrites a secret that already has a value.
Usage: python scripts/generate_secrets.py
"""

import secrets
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENV, EXAMPLE = ROOT / ".env", ROOT / ".env.example"
KEYS = ("JWT_ACCESS_SECRET", "JWT_REFRESH_SECRET")


def main() -> None:
    if not ENV.exists():
        shutil.copy(EXAMPLE, ENV)
        print(".env created from .env.example")

    lines = ENV.read_text(encoding="utf-8").splitlines()
    for key in KEYS:
        current = next((line for line in lines if line.startswith(f"{key}=")), f"{key}=")
        if current.split("=", 1)[1].strip():
            continue  # never overwrite an existing secret
        lines = [line for line in lines if not line.startswith(f"{key}=")]
        lines.append(f"{key}={secrets.token_urlsafe(64)}")
        print(f"{key} generated")

    ENV.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

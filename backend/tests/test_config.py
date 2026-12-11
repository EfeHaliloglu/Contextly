"""Database URLs from hosting services work as they are pasted."""

import pytest

from app.core.config import async_database_url


@pytest.mark.parametrize(
    ("given", "expected"),
    [
        (
            # Neon's "copy" button
            "postgresql://u:p@ep-x.eu-central-1.aws.neon.tech/neondb"
            "?sslmode=require&channel_binding=require",
            "postgresql+asyncpg://u:p@ep-x.eu-central-1.aws.neon.tech/neondb?ssl=require",
        ),
        ("postgres://u:p@host:5432/db", "postgresql+asyncpg://u:p@host:5432/db"),
        (
            "postgresql+asyncpg://u:p@localhost:5432/contextly",
            "postgresql+asyncpg://u:p@localhost:5432/contextly",
        ),
        ("postgresql+asyncpg://u:p@h/db?ssl=require", "postgresql+asyncpg://u:p@h/db?ssl=require"),
    ],
)
def test_async_database_url(given: str, expected: str) -> None:
    assert async_database_url(given) == expected

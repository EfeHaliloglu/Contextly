"""Application settings, read from the repository-level `.env` file."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.core.paths import REPO_ROOT

MIN_SECRET_BYTES = 32


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=REPO_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: Literal["development", "test", "production"] = "development"
    app_origin: str = "http://localhost:5173"

    database_url: str = Field(min_length=1)
    test_database_url: str | None = None

    jwt_access_secret: str
    jwt_refresh_secret: str
    jwt_algorithm: Literal["HS256", "HS384", "HS512"] = "HS256"
    jwt_issuer: str = "contextly"
    jwt_audience: str = "contextly-web"
    access_token_minutes: int = Field(default=10, ge=1, le=60)
    refresh_token_days: int = Field(default=7, ge=1, le=30)
    cookie_secure: bool = False

    frontend_dist: Path = REPO_ROOT / "frontend" / "build"

    @field_validator("jwt_access_secret", "jwt_refresh_secret")
    @classmethod
    def _secret_long_enough(cls, value: str) -> str:
        if len(value.encode("utf-8")) < MIN_SECRET_BYTES:
            raise ValueError(
                f"must be at least {MIN_SECRET_BYTES} bytes; "
                "run `python scripts/generate_secrets.py`"
            )
        return value

    @property
    def allowed_origins(self) -> list[str]:
        """APP_ORIGIN may list several origins, separated by commas."""
        return [o.strip().rstrip("/") for o in self.app_origin.split(",") if o.strip()]

    @property
    def is_development(self) -> bool:
        return self.app_env == "development"


@lru_cache
def get_settings() -> Settings:
    return Settings()

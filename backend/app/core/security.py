"""Passwords (Argon2id) and JWTs. Access and refresh tokens use different keys."""

import hashlib
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta
from functools import lru_cache
from typing import Any, Literal

import jwt
from pwdlib import PasswordHash

from app.core.config import Settings

TokenType = Literal["access", "refresh"]


@lru_cache
def _hasher() -> PasswordHash:
    return PasswordHash.recommended()


@lru_cache
def _dummy_hash() -> str:
    # Verified when the email is unknown, so the response time does not reveal it.
    return _hasher().hash("contextly-dummy-password")


def hash_password(password: str) -> str:
    return _hasher().hash(password)


def verify_password(password: str, password_hash: str) -> tuple[bool, str | None]:
    """Return (valid, new_hash). new_hash is set when the stored hash should be upgraded."""
    return _hasher().verify_and_update(password, password_hash)


def burn_password_check(password: str) -> None:
    _hasher().verify(password, _dummy_hash())


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class IssuedToken:
    token: str
    jti: uuid.UUID
    expires_at: datetime


class InvalidTokenError(Exception):
    def __init__(self, expired: bool = False) -> None:
        super().__init__("expired" if expired else "invalid")
        self.expired = expired


def _secret(settings: Settings, kind: TokenType) -> str:
    return settings.jwt_access_secret if kind == "access" else settings.jwt_refresh_secret


def create_access_token(
    settings: Settings, user_id: uuid.UUID, now: datetime, family_id: uuid.UUID | None = None
) -> IssuedToken:
    jti = uuid.uuid4()
    expires_at = now + timedelta(minutes=settings.access_token_minutes)
    claims: dict[str, Any] = {
        "sub": str(user_id),
        "jti": str(jti),
        "type": "access",
        "iat": now,
        "exp": expires_at,
        "iss": settings.jwt_issuer,
        "aud": settings.jwt_audience,
    }
    if family_id is not None:  # which session (device) this access belongs to
        claims["fam"] = str(family_id)
    token = jwt.encode(claims, _secret(settings, "access"), algorithm=settings.jwt_algorithm)
    return IssuedToken(token, jti, expires_at)


def create_refresh_token(
    settings: Settings,
    user_id: uuid.UUID,
    family_id: uuid.UUID,
    expires_at: datetime,
    now: datetime,
) -> IssuedToken:
    jti = uuid.uuid4()
    claims = {
        "sub": str(user_id),
        "jti": str(jti),
        "fam": str(family_id),
        "type": "refresh",
        "iat": now,
        "exp": expires_at,
        "iss": settings.jwt_issuer,
        "aud": settings.jwt_audience,
    }
    token = jwt.encode(claims, _secret(settings, "refresh"), algorithm=settings.jwt_algorithm)
    return IssuedToken(token, jti, expires_at)


def decode_token(
    settings: Settings, token: str, kind: TokenType, *, verify_exp: bool = True
) -> dict[str, Any]:
    """Check signature, issuer, audience, expiry and token type."""
    try:
        claims: dict[str, Any] = jwt.decode(
            token,
            _secret(settings, kind),
            algorithms=[settings.jwt_algorithm],
            audience=settings.jwt_audience,
            issuer=settings.jwt_issuer,
            options={
                "require": ["sub", "jti", "exp", "iat", "type", "iss", "aud"],
                "verify_exp": verify_exp,
            },
        )
    except jwt.ExpiredSignatureError as exc:
        raise InvalidTokenError(expired=True) from exc
    except jwt.PyJWTError as exc:
        raise InvalidTokenError() from exc
    if claims.get("type") != kind:
        raise InvalidTokenError()
    return claims

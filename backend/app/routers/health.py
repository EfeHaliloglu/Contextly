"""Liveness and database health."""

import asyncio

from fastapi import APIRouter, Response, status
from pydantic import BaseModel
from sqlalchemy import text

from app.db.session import get_engine

router = APIRouter(tags=["health"])

DB_TIMEOUT_SECONDS = 5.0


class HealthOut(BaseModel):
    status: str
    database: str


async def _ping_database() -> bool:
    try:
        async with asyncio.timeout(DB_TIMEOUT_SECONDS):
            async with get_engine().connect() as conn:
                await conn.execute(text("SELECT 1"))
    except Exception:
        return False
    return True


@router.get("/health", response_model=HealthOut)
async def health(response: Response) -> HealthOut:
    if await _ping_database():
        return HealthOut(status="ok", database="ok")
    response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return HealthOut(status="degraded", database="unreachable")

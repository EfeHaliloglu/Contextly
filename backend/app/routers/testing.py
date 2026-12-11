"""Test-only: move the signed-in user's study clock forward (mounted only with APP_ENV=test)."""

from datetime import timedelta

from fastapi import APIRouter, Request
from pydantic import BaseModel, ConfigDict, Field

from app.deps import CurrentAuth

router = APIRouter(prefix="/_test", tags=["testing"], include_in_schema=False)


class ClockIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    days: int = Field(ge=0, le=365)


class ClockOut(BaseModel):
    days: int


@router.post("/clock", response_model=ClockOut)
async def set_clock(body: ClockIn, request: Request, auth: CurrentAuth) -> ClockOut:
    request.app.state.study_offsets[auth.user.id] = timedelta(days=body.days)
    return ClockOut(days=body.days)

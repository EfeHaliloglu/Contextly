"""/mix: 8 random questions from every test, at one level or across all levels."""

from fastapi import APIRouter, Response, status

from app.deps import DB, CurrentAuth
from app.models.enums import Level
from app.schemas.quiz import AttemptOut
from app.services import quiz

router = APIRouter(tags=["mix"])


@router.post(
    "/mix",
    response_model=AttemptOut,
    status_code=status.HTTP_201_CREATED,
    responses={200: {"description": "An unfinished mix at this level exists; it is returned."}},
)
async def start_mix(
    response: Response, db: DB, auth: CurrentAuth, level: Level | None = None
) -> AttemptOut:
    """A new mix each time; leave out `level` to mix every level."""
    attempt, created = await quiz.start_mix(db, auth.user, level)
    if not created:
        response.status_code = status.HTTP_200_OK
    return attempt

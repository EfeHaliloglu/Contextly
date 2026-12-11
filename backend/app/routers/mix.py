"""/mix: 8 random questions from every test, at one level or all, of one type or all."""

from fastapi import APIRouter, Response, status

from app.deps import DB, CurrentAuth
from app.models.enums import Level, QuestionKind
from app.schemas.quiz import AttemptOut
from app.services import quiz

router = APIRouter(tags=["mix"])


@router.post(
    "/mix",
    response_model=AttemptOut,
    status_code=status.HTTP_201_CREATED,
    responses={200: {"description": "An unfinished mix with this choice exists; it is returned."}},
)
async def start_mix(
    response: Response,
    db: DB,
    auth: CurrentAuth,
    level: Level | None = None,
    kind: QuestionKind | None = None,
) -> AttemptOut:
    """A new mix each time. Leave out `level` for every level, `kind` for every type."""
    attempt, created = await quiz.start_mix(db, auth.user, level, kind)
    if not created:
        response.status_code = status.HTTP_200_OK
    return attempt

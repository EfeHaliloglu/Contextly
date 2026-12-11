"""/placement: the adaptive level test (10 questions, A1-C1)."""

from fastapi import APIRouter, Response, status

from app.deps import DB, CurrentAuth
from app.schemas.quiz import AttemptOut
from app.services import quiz

router = APIRouter(tags=["placement"])


@router.post(
    "/placement",
    response_model=AttemptOut,
    status_code=status.HTTP_201_CREATED,
    responses={200: {"description": "An unfinished placement test exists; it is returned."}},
)
async def start_placement(response: Response, db: DB, auth: CurrentAuth) -> AttemptOut:
    attempt, created = await quiz.start_placement(db, auth.user)
    if not created:
        response.status_code = status.HTTP_200_OK
    return attempt

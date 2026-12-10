"""/tests: browse tests and start an attempt."""

from fastapi import APIRouter, Response, status

from app.deps import DB, CurrentAuth
from app.models.enums import Level, QuestionKind
from app.schemas.quiz import AttemptOut, TestSummaryOut
from app.services import quiz

router = APIRouter(prefix="/tests", tags=["tests"])


@router.get("", response_model=list[TestSummaryOut])
async def list_tests(
    db: DB, auth: CurrentAuth, level: Level | None = None, kind: QuestionKind | None = None
) -> list[TestSummaryOut]:
    return await quiz.list_tests(db, auth.user, level=level, kind=kind)


@router.get("/{slug}", response_model=TestSummaryOut)
async def get_test(slug: str, db: DB, auth: CurrentAuth) -> TestSummaryOut:
    return await quiz.get_test(db, auth.user, slug)


@router.post(
    "/{slug}/attempts",
    response_model=AttemptOut,
    status_code=status.HTTP_201_CREATED,
    responses={200: {"description": "An unfinished attempt already exists; it is returned."}},
)
async def start_attempt(slug: str, response: Response, db: DB, auth: CurrentAuth) -> AttemptOut:
    attempt, created = await quiz.start_attempt(db, auth.user, slug)
    if not created:
        response.status_code = status.HTTP_200_OK
    return attempt

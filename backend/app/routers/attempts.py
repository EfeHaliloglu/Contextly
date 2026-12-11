"""/attempts: resume, answer one question at a time, finish."""

import uuid

from fastapi import APIRouter

from app.deps import DB, CurrentAuth, StudyNow
from app.schemas.quiz import AnswerIn, AttemptOut, FeedbackOut, SummaryOut
from app.services import quiz

router = APIRouter(prefix="/attempts", tags=["attempts"])


@router.get("/{attempt_id}", response_model=AttemptOut)
async def get_attempt(attempt_id: uuid.UUID, db: DB, auth: CurrentAuth) -> AttemptOut:
    return await quiz.get_attempt(db, auth.user, attempt_id)


@router.post("/{attempt_id}/answers", response_model=FeedbackOut)
async def answer(
    attempt_id: uuid.UUID, body: AnswerIn, db: DB, auth: CurrentAuth, now: StudyNow
) -> FeedbackOut:
    return await quiz.answer(db, auth.user, attempt_id, body, now)


@router.get("/{attempt_id}/summary", response_model=SummaryOut)
async def summary(attempt_id: uuid.UUID, db: DB, auth: CurrentAuth) -> SummaryOut:
    return await quiz.summary(db, auth.user, attempt_id)


@router.post("/{attempt_id}/finish", response_model=SummaryOut)
async def finish(attempt_id: uuid.UUID, db: DB, auth: CurrentAuth, now: StudyNow) -> SummaryOut:
    return await quiz.finish(db, auth.user, attempt_id, now)

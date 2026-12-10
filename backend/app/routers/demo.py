"""/demo: one real question for the landing page, no account needed."""

from fastapi import APIRouter

from app.deps import DB
from app.schemas.quiz import DemoAnswerIn, DemoQuestionOut, FeedbackOut
from app.services import quiz

router = APIRouter(prefix="/demo", tags=["demo"])


@router.get("/question", response_model=DemoQuestionOut)
async def demo_question(db: DB) -> DemoQuestionOut:
    question, level = await quiz.demo_question(db)
    return DemoQuestionOut(question=question, level=level)


@router.post("/answer", response_model=FeedbackOut)
async def demo_answer(body: DemoAnswerIn, db: DB) -> FeedbackOut:
    return await quiz.demo_answer(db, body.question_id, body.option_id)

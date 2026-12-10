"""/words: word of the day (public) and word cards."""

from fastapi import APIRouter

from app.deps import DB, CurrentAuth, utcnow
from app.schemas.quiz import WordCardOut
from app.services import quiz

router = APIRouter(prefix="/words", tags=["words"])


@router.get("/today", response_model=WordCardOut)
async def word_of_the_day(db: DB) -> WordCardOut:
    return await quiz.word_of_the_day(db, utcnow().date())


@router.get("/{word_id}", response_model=WordCardOut)
async def get_word(word_id: int, db: DB, auth: CurrentAuth) -> WordCardOut:
    return await quiz.get_word(db, auth.user, word_id)

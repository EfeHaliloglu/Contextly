"""/notebook (the Lexicon) and /review (a review test built from it)."""

from fastapi import APIRouter, Response, status

from app.deps import DB, CurrentAuth, StudyNow
from app.schemas.lexicon import AddWordIn, EntryOut, LexiconOut
from app.schemas.quiz import AttemptOut
from app.services import lexicon, quiz

router = APIRouter(tags=["lexicon"])


@router.get("/notebook", response_model=LexiconOut)
async def list_lexicon(db: DB, auth: CurrentAuth, now: StudyNow, due: bool = False) -> LexiconOut:
    return await lexicon.list_entries(db, auth.user.id, now, due_only=due)


@router.post(
    "/notebook",
    response_model=EntryOut,
    status_code=status.HTTP_201_CREATED,
    responses={200: {"description": "The word was already in the Lexicon."}},
)
async def add_word(
    body: AddWordIn, response: Response, db: DB, auth: CurrentAuth, now: StudyNow
) -> EntryOut:
    entry, created = await lexicon.add_word(db, auth.user.id, body.word_id, now)
    if not created:
        response.status_code = status.HTTP_200_OK
    return entry


@router.delete("/notebook/{word_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_word(word_id: int, db: DB, auth: CurrentAuth) -> None:
    await lexicon.remove_word(db, auth.user.id, word_id)


@router.post(
    "/review",
    response_model=AttemptOut,
    status_code=status.HTTP_201_CREATED,
    responses={200: {"description": "An unfinished review already exists; it is returned."}},
)
async def start_review(response: Response, db: DB, auth: CurrentAuth, now: StudyNow) -> AttemptOut:
    attempt, created = await quiz.start_review(db, auth.user, now)
    if not created:
        response.status_code = status.HTTP_200_OK
    return attempt

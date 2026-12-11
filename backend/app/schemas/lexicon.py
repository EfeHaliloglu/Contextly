"""Lexicon (notebook) and review shapes."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict

from app.models.enums import NotebookSource
from app.schemas.quiz import WordCardOut

Status = Literal["due", "learning", "learned"]


class EntryOut(BaseModel):
    word: WordCardOut
    source: NotebookSource
    status: Status
    mastery: float
    ease: float
    interval_days: int
    reps: int
    lapses: int
    due_at: datetime
    added_at: datetime
    last_reviewed_at: datetime | None
    # Slugs of the tests that teach this word (the Constellation links words by test).
    tests: list[str]


class CountsOut(BaseModel):
    total: int
    due: int
    learning: int
    learned: int


class LexiconOut(BaseModel):
    entries: list[EntryOut]
    counts: CountsOut
    next_due_at: datetime | None
    tests: dict[str, str]  # slug -> title


class AddWordIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    word_id: int

"""Bodies for tests, attempts, answers, words and the demo question.

Anything that reveals an answer (which option is correct, explanations, why-wrong notes)
appears only in FeedbackOut, AnsweredOut and SummaryOut, i.e. after the learner answered.
"""

import uuid
from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import AttemptKind, AttemptStatus, Level, PartOfSpeech, QuestionKind


class TestSummaryOut(BaseModel):
    __test__ = False

    slug: str
    title: str
    theme: str
    level: Level
    description: str | None
    question_count: int
    minutes: int
    kinds: list[QuestionKind]
    best_score: int | None
    best_total: int | None
    in_progress_attempt_id: uuid.UUID | None


class LineOut(BaseModel):
    speaker: str | None = None
    line: str


class OptionOut(BaseModel):
    id: int
    text: str


class QuestionOut(BaseModel):
    """A question as shown before answering: no hint about the right option."""

    id: int
    kind: QuestionKind
    scene: str | None
    context: list[LineOut]
    prompt: str | None
    options: list[OptionOut]


class AnsweredOut(BaseModel):
    question_id: int
    option_id: int
    is_correct: bool
    correct_option_id: int


class AttemptTestOut(BaseModel):
    slug: str
    title: str
    level: Level


class AttemptOut(BaseModel):
    id: uuid.UUID
    kind: AttemptKind
    status: AttemptStatus
    test: AttemptTestOut | None
    level: Level | None = None  # a mix: the level it draws from (None: every level)
    question_kind: QuestionKind | None = None  # a mix of one question type (None: every type)
    started_at: datetime
    # Placement adds its questions one at a time, so `questions` can be shorter than this.
    total: int
    questions: list[QuestionOut]
    answers: list[AnsweredOut]


class AnswerIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    question_id: int
    option_id: int
    time_ms: Annotated[int, Field(ge=0, le=60 * 60 * 1000)] | None = None


class WordCardOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    slug: str
    headword: str
    pos: PartOfSpeech
    ipa: str
    definition: str
    example: str
    level: Level
    origin_note: str | None
    in_lexicon: bool = False


class OtherOptionOut(BaseModel):
    option_id: int
    text: str
    why_wrong: str


class LensSpanOut(BaseModel):
    segment: Literal["context", "prompt"]
    index: int
    start: int
    end: int
    word_id: int


class SolvedOut(BaseModel):
    context: list[str]
    prompt: str | None


class ProgressOut(BaseModel):
    answered: int
    correct: int
    total: int


class FeedbackOut(BaseModel):
    """Shown after an answer, in this order: verdict, why your choice, why the answer."""

    question_id: int
    is_correct: bool
    chosen_option_id: int
    correct_option_id: int
    correct_text: str
    chosen_why_wrong: str | None
    explanation: str
    others: list[OtherOptionOut]
    words: list[WordCardOut]
    solved: SolvedOut
    lens: list[LensSpanOut]
    progress: ProgressOut | None = None
    # Placement only: the question chosen by this answer (None after the last one).
    next_question: QuestionOut | None = None


class SummaryQuestionOut(BaseModel):
    question_id: int
    kind: QuestionKind
    is_correct: bool
    chosen_text: str
    correct_text: str


class ReviewedWordOut(BaseModel):
    """A Lexicon word after a review: when it comes back."""

    word_id: int
    headword: str
    is_correct: bool
    interval_days: int
    due_at: datetime


class PlacementStepOut(BaseModel):
    level: Level
    is_correct: bool


class PlacementOut(BaseModel):
    level: Level
    steps: list[PlacementStepOut]


class SummaryOut(BaseModel):
    attempt_id: uuid.UUID
    kind: AttemptKind
    test: AttemptTestOut | None
    level: Level | None = None  # a mix: the level it drew from (None: every level)
    question_kind: QuestionKind | None = None  # a mix of one question type (None: every type)
    score: int
    total: int
    best_before: int | None
    questions: list[SummaryQuestionOut]
    added_words: list[WordCardOut]
    reviewed: list[ReviewedWordOut] = []
    placement: PlacementOut | None = None
    finished_at: datetime


class DemoQuestionOut(BaseModel):
    question: QuestionOut
    level: Level


class DemoAnswerIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    question_id: int
    option_id: int

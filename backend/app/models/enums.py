"""Enumerations shared by models, content schema and API schemas."""

from enum import StrEnum


class Level(StrEnum):
    A1 = "A1"
    A2 = "A2"
    B1 = "B1"
    B2 = "B2"
    C1 = "C1"

    @property
    def rank(self) -> int:
        return list(Level).index(self)


class QuestionKind(StrEnum):
    SCENE = "scene"  # film / series scene, blank in a line
    DAILY = "daily"  # everyday dialogue, last line has a blank
    GRAMMAR = "grammar"  # one sentence, fill the gap
    VOCAB = "vocab"  # meaning of a word from context
    IDIOM = "idiom"  # idioms and phrasal verbs
    ERROR_HUNT = "error_hunt"  # pick the wrong part of a sentence (B1+)


class PartOfSpeech(StrEnum):
    NOUN = "noun"
    VERB = "verb"
    ADJECTIVE = "adjective"
    ADVERB = "adverb"
    PHRASAL_VERB = "phrasal verb"
    IDIOM = "idiom"
    PHRASE = "phrase"
    PREPOSITION = "preposition"
    CONJUNCTION = "conjunction"
    PRONOUN = "pronoun"
    DETERMINER = "determiner"
    EXCLAMATION = "exclamation"


class Theme(StrEnum):
    SYSTEM = "system"
    DARK = "dark"
    LIGHT = "light"


class MotionPref(StrEnum):
    SYSTEM = "system"
    REDUCED = "reduced"
    FULL = "full"


class AttemptKind(StrEnum):
    NORMAL = "normal"
    PLACEMENT = "placement"
    REVIEW = "review"
    MIX = "mix"  # 8 random questions from every test, at one level or all of them


class AttemptStatus(StrEnum):
    IN_PROGRESS = "in_progress"
    FINISHED = "finished"


class NotebookSource(StrEnum):
    MISTAKE = "mistake"
    MANUAL = "manual"

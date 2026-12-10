"""Plain-English rules for feedback text (Milestones.md §2).

Feedback (explanations, why-wrong notes, word definitions) must stay easy to read:
- P1 readability: Flesch-Kincaid grade, quoted target phrases ignored
- P2 sentence length: each sentence <= 20 words; average over a question's feedback <= 14
- P3 rare words: every word outside quotes is common (wordfreq Zipf) or allow-listed
- P4 jargon: grammar terms only with a plain gloss in brackets right after them
- P5 explanation has at most 3 sentences (character limits live in the schema)
- P6 tone (warning): no "obviously", "simply", "just", exclamation marks...
"""

import re
from collections.abc import Iterable
from dataclasses import dataclass
from functools import lru_cache

import textstat
from wordfreq import tokenize, zipf_frequency  # type: ignore[attr-defined]

from app.models.enums import Level

MAX_SENTENCE_WORDS = 20
MAX_AVG_SENTENCE_WORDS = 14
MAX_EXPLANATION_SENTENCES = 3
TONE_WORDS = ("obviously", "simply", "just", "clearly", "of course", "everyone knows")

_QUOTED = re.compile(r"\"[^\"]*\"|“[^”]*”")
_PARENS = re.compile(r"\([^)]*\)")
_SENTENCE_END = re.compile(r"(?<=[.?!])\s+(?=[\"“A-Z0-9])")


@dataclass(frozen=True)
class Finding:
    code: str
    message: str
    warning: bool = False


@dataclass(frozen=True)
class Limits:
    max_grade: float
    min_zipf: float


def limits_for(level: Level) -> Limits:
    """A1-A2 tests get simpler feedback than B1+."""
    if level.rank <= Level.A2.rank:
        return Limits(max_grade=5.0, min_zipf=4.0)
    return Limits(max_grade=7.0, min_zipf=3.5)


def strip_quotes(text: str, placeholder: str = "it") -> str:
    """Quoted target phrases are the thing being taught; they are exempt from level checks."""
    return _QUOTED.sub(placeholder, text)


def sentences(text: str) -> list[str]:
    parts = [p.strip() for p in _SENTENCE_END.split(text.strip())]
    return [p for p in parts if p]


def word_count(text: str) -> int:
    return len(re.findall(r"[A-Za-z0-9']+", text))


def check_sentence_length(text: str, *, check_average: bool = False) -> list[Finding]:
    """Every sentence <= 20 words; optionally the average over the text <= 14."""
    found: list[Finding] = []
    sents = sentences(text)
    for sent in sents:
        n = word_count(sent)
        if n > MAX_SENTENCE_WORDS:
            found.append(
                Finding("P2", f"sentence has {n} words (max {MAX_SENTENCE_WORDS}): {sent!r}")
            )
    if check_average and sents:
        avg = sum(word_count(s) for s in sents) / len(sents)
        if avg > MAX_AVG_SENTENCE_WORDS:
            found.append(
                Finding("P2", f"average sentence is {avg:.1f} words (max {MAX_AVG_SENTENCE_WORDS})")
            )
    return found


def check_readability(text: str, limits: Limits) -> list[Finding]:
    plain = strip_quotes(text)
    if word_count(plain) < 8:  # too short for a meaningful grade
        return []
    grade = float(textstat.flesch_kincaid_grade(plain))
    if grade > limits.max_grade:
        return [
            Finding(
                "P1",
                f"reading grade {grade:.1f} is too high (max {limits.max_grade:g}); "
                "use shorter words and sentences",
            )
        ]
    return []


def check_rare_words(text: str, limits: Limits, allowed: frozenset[str]) -> list[Finding]:
    rare: list[str] = []
    for token in tokenize(strip_quotes(text, placeholder=" "), "en"):
        if len(token) <= 1 or token.isdigit() or token in allowed:
            continue
        if zipf_frequency(token, "en") < limits.min_zipf and token not in rare:
            rare.append(token)
    if not rare:
        return []
    return [
        Finding(
            "P3",
            f"uncommon word(s) {', '.join(rare)}: use a simpler word, put the target phrase in "
            '"quotes", or add it to allowed_terms.txt',
        )
    ]


def _blank(match: re.Match[str]) -> str:
    return " " * len(match.group())


def _blank_inside_brackets(match: re.Match[str]) -> str:
    return "(" + " " * (len(match.group()) - 2) + ")"


def check_jargon(text: str, jargon: Iterable[str]) -> list[Finding]:
    """A grammar term is fine only when a bracketed gloss follows it.

    Quoted text (the taught phrase) and text inside brackets (the gloss itself) are
    blanked out first, keeping positions, so only "bare" terms remain visible.
    """
    masked = _PARENS.sub(_blank_inside_brackets, _QUOTED.sub(_blank, text))
    found: list[Finding] = []
    for term in jargon:
        if re.search(rf"\b{re.escape(term)}\b(?!\s*\()", masked, re.IGNORECASE):
            found.append(
                Finding(
                    "P4",
                    f'grammar term "{term}" needs a plain gloss in brackets right after it, '
                    'like "past perfect (had + past participle)"',
                )
            )
    return found


def check_tone(text: str) -> list[Finding]:
    lowered = strip_quotes(text, placeholder=" ").lower()
    found: list[Finding] = []
    hits = [w for w in TONE_WORDS if re.search(rf"\b{re.escape(w)}\b", lowered)]
    if hits:
        found.append(
            Finding("P6", f"avoid {', '.join(hits)}: it can make learners feel bad", warning=True)
        )
    if "!" in lowered:
        found.append(Finding("P6", "avoid exclamation marks in feedback", warning=True))
    return found


@lru_cache(maxsize=8)
def _frozen(items: tuple[str, ...]) -> frozenset[str]:
    return frozenset(i.lower() for i in items)


def check_feedback(
    *,
    explanation: str,
    why_wrongs: list[str],
    level: Level,
    allowed: tuple[str, ...],
    jargon: tuple[str, ...],
) -> list[Finding]:
    """All plain-English checks for one question's feedback."""
    limits = limits_for(level)
    # Grammar terms are governed by P4 (gloss required), not by the rare-word rule.
    jargon_words = tuple(word for term in jargon for word in term.split())
    allowed_set = _frozen(allowed + jargon_words)
    found: list[Finding] = []

    n = len(sentences(explanation))
    if n > MAX_EXPLANATION_SENTENCES:
        found.append(
            Finding("P5", f"explanation has {n} sentences (max {MAX_EXPLANATION_SENTENCES})")
        )

    # Average sentence length and reading grade are judged on the whole feedback of
    # the question; a single short text gives unstable numbers.
    combined = " ".join([explanation, *why_wrongs])
    found += check_readability(combined, limits)
    found += [
        f for f in check_sentence_length(combined, check_average=True) if "average" in f.message
    ]
    for text in [explanation, *why_wrongs]:
        # One hard text must not hide behind several easy ones.
        found += check_readability(text, limits)
        found += check_sentence_length(text)
        found += check_rare_words(text, limits, allowed_set)
        found += check_jargon(text, jargon)
        found += check_tone(text)
    return _dedupe(found)


def check_definition(text: str, level: Level, allowed: tuple[str, ...]) -> list[Finding]:
    found = check_sentence_length(text)
    found += check_rare_words(text, limits_for(level), _frozen(allowed))
    return _dedupe(found)


def _dedupe(found: list[Finding]) -> list[Finding]:
    seen: set[tuple[str, str]] = set()
    out: list[Finding] = []
    for f in found:
        if (f.code, f.message) not in seen:
            seen.add((f.code, f.message))
            out.append(f)
    return out

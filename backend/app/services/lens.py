"""Context Lens: where the taught words appear in a question, after it is answered.

The blank is filled with the correct option first ("solved" text). Offsets refer to
that solved text, which is returned with the feedback so the client never has to
rebuild it. Matching is forgiving: "give someone a chance" finds "give me a chance",
"run out of" finds "running out of".
"""

import re
from dataclasses import dataclass

BLANK = "___"
_PLACEHOLDERS = {"someone", "something", "somebody", "sb", "sth"}


@dataclass(frozen=True)
class Span:
    segment: str  # "context" or "prompt"
    index: int  # line index for context, 0 for prompt
    start: int
    end: int
    word_id: int


def solve(text: str, answer: str) -> str:
    return text.replace(BLANK, answer)


def _pattern(headword: str) -> re.Pattern[str]:
    parts = []
    for word in headword.split():
        if word.lower() in _PLACEHOLDERS:
            parts.append(r"[\w']+")
        elif len(word) >= 3:
            # simple regular endings: "runs", "running", "turned", "goes"
            parts.append(re.escape(word) + r"\w{0,4}")
        else:
            parts.append(re.escape(word))
    return re.compile(r"\b" + r"\s+".join(parts) + r"\b", re.IGNORECASE)


def find_spans(context: list[str], prompt: str | None, words: list[tuple[int, str]]) -> list[Span]:
    """`context`/`prompt` must already be solved. `words` are (word_id, headword)."""
    segments: list[tuple[str, int, str]] = [("context", i, line) for i, line in enumerate(context)]
    if prompt:
        segments.append(("prompt", 0, prompt))

    spans: list[Span] = []
    for word_id, headword in words:
        pattern = _pattern(headword)
        for segment, index, text in segments:
            for match in pattern.finditer(text):
                spans.append(Span(segment, index, match.start(), match.end(), word_id))
    spans.sort(key=lambda s: (s.segment != "context", s.index, s.start))
    return _drop_overlaps(spans)


def _drop_overlaps(spans: list[Span]) -> list[Span]:
    out: list[Span] = []
    for span in spans:
        prev = out[-1] if out else None
        same_line = prev is not None and (prev.segment, prev.index) == (span.segment, span.index)
        if same_line and prev is not None and span.start < prev.end:
            continue
        out.append(span)
    return out

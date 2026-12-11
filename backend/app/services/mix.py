"""Mix: 8 random questions from every published test, at one level or across all of them.

Every mix is a new set. Questions the learner has never answered come first, then the ones
answered longest ago, so mix after mix walks through the whole bank before a question comes
back. The picks are spread out: over the levels in an all-level mix, over the question
kinds in a one-level mix. The order is shuffled at the end, so the mix really is mixed.
"""

import random
from collections.abc import Callable, Hashable, Sequence
from datetime import datetime

from app.models.enums import QuestionKind

QUESTIONS = 8
_rng = random.SystemRandom()


def kind_group(kind: QuestionKind) -> QuestionKind:
    """An error hunt is a grammar question in another shape: spread them as one group."""
    return QuestionKind.GRAMMAR if kind == QuestionKind.ERROR_HUNT else kind


def pick[T](
    candidates: Sequence[T],
    group: Callable[[T], Hashable],
    last_seen: Callable[[T], datetime | None],
    n: int = QUESTIONS,
    rng: random.Random = _rng,
) -> list[T]:
    """Up to `n` candidates, spread over the groups, in a random order.

    Questions never answered come first (in random order). Only when they run out do
    answered ones fill the mix, the longest ago first.
    """
    fresh = [c for c in candidates if last_seen(c) is None]
    rng.shuffle(fresh)
    keyed = [(seen, rng.random(), c) for c in candidates if (seen := last_seen(c)) is not None]
    old = [c for *_, c in sorted(keyed, key=lambda k: k[:2])]
    chosen = _spread(fresh, group, n)
    chosen += _spread(old, group, n - len(chosen))
    rng.shuffle(chosen)
    return chosen


def _spread[T](ordered: Sequence[T], group: Callable[[T], Hashable], n: int) -> list[T]:
    """The first `n` of `ordered`, taken round by round: one from every group per round.

    Inside a round the group whose next item comes earlier in `ordered` goes first.
    """
    queues: dict[Hashable, list[tuple[int, T]]] = {}
    for position, item in reversed(list(enumerate(ordered))):
        queues.setdefault(group(item), []).append((position, item))  # earliest at the end
    chosen: list[T] = []
    while len(chosen) < n and any(queues.values()):
        for queue in sorted((q for q in queues.values() if q), key=lambda q: q[-1][0]):
            if len(chosen) == n:
                break
            chosen.append(queue.pop()[1])
    return chosen

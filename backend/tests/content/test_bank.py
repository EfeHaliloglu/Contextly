"""The real question bank meets the M10 gate (Milestones.md): size, mix and plain English."""

from collections import Counter

from app.content.checker import check_bank
from app.core.paths import CONTENT_DIR
from app.models.enums import Level
from app.services import placement

# A1 and A2 have 12 tests and 100 questions; B1 to C1 have 4 more tests of 10.
TESTS_PER_LEVEL = {Level.A1: 12, Level.A2: 12, Level.B1: 16, Level.B2: 16, Level.C1: 16}
QUESTIONS_PER_LEVEL = {Level.A1: 100, Level.A2: 100, Level.B1: 140, Level.B2: 140, Level.C1: 140}
# Short tests have 8 questions; long tests have 10, two of each kind.
MIX = {
    8: {"scene": 2, "daily": 2, "grammar": 2, "vocab": 1, "idiom": 1},
    10: {"scene": 2, "daily": 2, "grammar": 2, "vocab": 2, "idiom": 2},
}


def test_the_bank_is_clean() -> None:
    result = check_bank(CONTENT_DIR)
    assert [str(i) for i in result.issues] == []


def test_every_level_has_the_planned_number_of_tests_and_questions() -> None:
    bank = check_bank(CONTENT_DIR).bank
    per_level = Counter(t.level for t in bank.tests.values())
    assert per_level == TESTS_PER_LEVEL
    questions = Counter()
    for t in bank.tests.values():
        assert len(t.questions) in MIX, t.slug
        questions[t.level] += len(t.questions)
    assert questions == QUESTIONS_PER_LEVEL


def test_every_test_has_the_planned_mix_of_kinds() -> None:
    for test in check_bank(CONTENT_DIR).bank.tests.values():
        kinds = Counter(q.kind.value for q in test.questions)
        # From B1 up, one grammar question may be an error hunt instead.
        hunts = kinds.pop("error_hunt", 0)
        assert hunts <= 1, test.slug
        kinds["grammar"] += hunts
        assert kinds == MIX[len(test.questions)], test.slug


def test_the_placement_pool_has_enough_questions_at_every_level() -> None:
    stats = check_bank(CONTENT_DIR).stats
    assert all(stats.levels[level.value] >= 6 for level in Level)
    assert placement.QUESTIONS == 10


def test_the_word_list_is_big_enough_and_fully_used() -> None:
    bank = check_bank(CONTENT_DIR).bank
    words = bank.words["en"].words
    assert len(words) >= 240
    linked = {slug for t in bank.tests.values() for q in t.questions for slug in q.words}
    # Every word is taught by a question, except the ones kept for "word of the day".
    unused = {w.slug for w in words} - linked
    assert len(unused) <= 10, sorted(unused)

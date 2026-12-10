"""The checker accepts the real content and rejects each kind of broken question."""

from pathlib import Path
from typing import Any

import pytest
from typer.testing import CliRunner

from app.cli import cli
from app.content import plain_english
from app.content.checker import check_bank
from app.core.paths import CONTENT_DIR
from app.models.enums import Level
from tests.content.helpers import broken, make_bank, q, sample_test


def codes(root: Path) -> set[str]:
    return {i.code for i in check_bank(root).errors}


def test_real_content_passes() -> None:
    result = check_bank(CONTENT_DIR)
    assert result.errors == [], "\n".join(map(str, result.errors))
    assert result.stats.questions >= 16


def test_sample_bank_passes(tmp_path: Path) -> None:
    assert codes(make_bank(tmp_path, sample_test())) == set()


def _six_options(d: dict[str, Any]) -> None:
    q(d)["options"].append({"text": "turn by", "why_wrong": "This is not a phrase."})


def _two_correct(d: dict[str, Any]) -> None:
    q(d)["options"][1] = {"text": "turn up", "correct": True}


def _duplicate(d: dict[str, Any]) -> None:
    q(d)["options"][1]["text"] = "Turn  IN"


def _unbalanced(d: dict[str, Any]) -> None:
    q(d)["options"][1]["text"] = "turn up at the very end of the night"


def _banned(d: dict[str, Any]) -> None:
    q(d)["options"][1]["text"] = "Neither"


def _missing_why(d: dict[str, Any]) -> None:
    del q(d)["options"][1]["why_wrong"]


def _too_few(d: dict[str, Any]) -> None:
    d["questions"] = d["questions"][:4]


def _unknown_word(d: dict[str, Any]) -> None:
    q(d)["words"] = ["not-a-word"]


def _no_blank(d: dict[str, Any]) -> None:
    q(d)["context"][1]["line"] = "I'm exhausted. I think I'll sleep early tonight."


def _long_sentence(d: dict[str, Any]) -> None:
    q(d)["explanation"] = (
        "B says that after such a long and tiring day at work and at home B would "
        "really like to go to bed now."
    )


def _rare_words(d: dict[str, Any]) -> None:
    q(d)["explanation"] = "This idiomatic locution denotes retiring. B is tired."


def _bare_jargon(d: dict[str, Any]) -> None:
    q(d, "q6")["explanation"] = "After this phrase we need a gerund. Use the right form."


def _hard_grade(d: dict[str, Any]) -> None:
    q(d)["explanation"] = (
        "Consequently, the conversational expression communicates characteristically "
        "habitual nighttime preparation."
    )


@pytest.mark.parametrize(
    ("mutate", "code"),
    [
        (_six_options, "R1"),
        (_two_correct, "R1"),
        (_duplicate, "R2"),
        (_unbalanced, "R3"),
        (_banned, "R5"),
        (_missing_why, "R6"),
        (_too_few, "R7"),
        (_unknown_word, "R7"),
        (_no_blank, "K1"),
        (_long_sentence, "P2"),
        (_rare_words, "P3"),
        (_bare_jargon, "P4"),
        (_hard_grade, "P1"),
    ],
)
def test_broken_question_is_rejected(tmp_path: Path, mutate: Any, code: str) -> None:
    assert code in codes(make_bank(tmp_path, broken(mutate)))


def test_schema_error_is_reported_not_raised(tmp_path: Path) -> None:
    data = broken(lambda d: q(d).update(explanation="x" * 300))
    result = check_bank(make_bank(tmp_path, data))
    assert any(i.code == "S1" and "explanation" in i.where for i in result.errors)


def test_bank_wide_length_hint_is_rejected(tmp_path: Path) -> None:
    """If the correct option is often the only longest one, learners can guess."""

    def make_correct_longest(d: dict[str, Any]) -> None:
        for item in d["questions"]:
            for opt in item["options"]:
                if opt.get("correct"):
                    opt["text"] = opt["text"] + "s" * 1
        # make every correct option strictly the longest without breaking R3
        for item in d["questions"]:
            longest = max(len(o["text"]) for o in item["options"] if not o.get("correct"))
            for opt in item["options"]:
                if opt.get("correct") and len(opt["text"]) <= longest:
                    opt["text"] = opt["text"].ljust(longest + 1, "x")

    result = check_bank(make_bank(tmp_path, broken(make_correct_longest)))
    assert any(i.code == "R4" and "longest" in i.message for i in result.errors)


def test_tone_words_are_warnings_only(tmp_path: Path) -> None:
    data = broken(lambda d: q(d).update(explanation='"Turn in" simply means "go to bed".'))
    result = check_bank(make_bank(tmp_path, data))
    assert not result.errors
    assert any(i.code == "P6" for i in result.warnings)


def test_quoted_phrase_and_glossed_term_are_allowed() -> None:
    found = plain_english.check_feedback(
        explanation='We use the past perfect (had + past participle) in "If I had known".',
        why_wrongs=[],
        level=Level.B1,
        allowed=(),
        jargon=("past perfect", "past participle"),
    )
    assert found == []


def test_cli_exits_non_zero_for_six_options(tmp_path: Path) -> None:
    root = make_bank(tmp_path, broken(_six_options))
    outcome = CliRunner().invoke(cli, ["content", "check", "--dir", str(root)])
    assert outcome.exit_code == 1
    assert "R1" in outcome.output


def test_cli_passes_on_real_content() -> None:
    outcome = CliRunner().invoke(cli, ["content", "check"])
    assert outcome.exit_code == 0, outcome.output
    assert "content OK" in outcome.output

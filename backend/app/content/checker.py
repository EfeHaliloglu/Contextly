"""`contextly content check`: validate every content file before it can reach the database.

Rule codes
  S1  file cannot be read or does not match the schema
  R1  exactly 5 options and exactly 1 correct
  R2  options are different (ignoring case and spaces)
  R3  option length balance: longest <= 1.5x shortest (chars), word counts differ by <= 1
  R4  bank balance: correct option is the only longest/shortest in <= 25% of questions
  R5  banned options ("All of the above", "None of these", ...)
  R6  every wrong option has why_wrong; the correct one has none
  R7  5-10 questions per test; every question links >= 1 known word; unique keys and slugs
  K1  question shape fits its kind (one ___ blank, prompt present, error-hunt parts exist)
  W1  words.yaml problems (duplicates, missing file)
  P1-P6  plain-English feedback rules (see plain_english.py)
"""

import re
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml
from pydantic import ValidationError

from app.content import plain_english
from app.content.schema import QuestionIn, TestFile, WordsFile
from app.models.enums import Level, QuestionKind

OPTION_COUNT = 5
MIN_QUESTIONS, MAX_QUESTIONS = 5, 10
LENGTH_RATIO_MAX = 1.5
WORD_COUNT_DIFF_MAX = 1
BANK_EXTREME_SHARE_MAX = 0.25
BLANK = "___"
BANNED_OPTIONS = (
    "all of the above",
    "none of the above",
    "all of these",
    "none of these",
    "both",
    "neither",
)
BLANK_KINDS = {QuestionKind.SCENE, QuestionKind.DAILY, QuestionKind.GRAMMAR, QuestionKind.IDIOM}
ERROR_HUNT_MIN_LEVEL = Level.B1


@dataclass(frozen=True)
class Issue:
    path: str
    where: str
    code: str
    message: str
    warning: bool = False

    def __str__(self) -> str:
        kind = "warning" if self.warning else "error"
        where = f" [{self.where}]" if self.where else ""
        return f"{self.path}{where} {self.code} {kind}: {self.message}"


@dataclass
class BankStats:
    questions: int = 0
    correct_longest: int = 0
    correct_shortest: int = 0
    kinds: Counter[str] = field(default_factory=Counter)
    levels: Counter[str] = field(default_factory=Counter)


@dataclass
class Bank:
    """Everything parsed from one content directory."""

    root: Path
    tests: dict[Path, TestFile] = field(default_factory=dict)
    words: dict[str, WordsFile] = field(default_factory=dict)  # lang -> file
    allowed_terms: dict[str, tuple[str, ...]] = field(default_factory=dict)
    jargon: dict[str, tuple[str, ...]] = field(default_factory=dict)


@dataclass
class CheckResult:
    bank: Bank
    issues: list[Issue]
    stats: BankStats

    @property
    def errors(self) -> list[Issue]:
        return [i for i in self.issues if not i.warning]

    @property
    def warnings(self) -> list[Issue]:
        return [i for i in self.issues if i.warning]


# --------------------------------------------------------------------------- loading


def _read_list(path: Path) -> tuple[str, ...]:
    if not path.exists():
        return ()
    lines = (line.split("#", 1)[0].strip() for line in path.read_text("utf-8").splitlines())
    return tuple(line.lower() for line in lines if line)


def _rel(path: Path, root: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


def _schema_issues(path: str, err: ValidationError) -> list[Issue]:
    out = []
    for e in err.errors():
        loc = ".".join(str(p) for p in e["loc"])
        out.append(Issue(path, loc, "S1", e["msg"]))
    return out


def load_bank(root: Path) -> tuple[Bank, list[Issue]]:
    bank = Bank(root=root)
    issues: list[Issue] = []
    for lang_dir in sorted(p for p in root.iterdir() if p.is_dir()):
        lang = lang_dir.name
        bank.allowed_terms[lang] = _read_list(lang_dir / "allowed_terms.txt")
        bank.jargon[lang] = _read_list(lang_dir / "jargon.txt")
        for path in sorted(lang_dir.rglob("*.yaml")):
            rel = _rel(path, root)
            try:
                raw: Any = yaml.safe_load(path.read_text("utf-8"))
            except yaml.YAMLError as exc:
                issues.append(Issue(rel, "", "S1", f"invalid YAML: {exc}"))
                continue
            try:
                if path.name == "words.yaml":
                    bank.words[lang] = WordsFile.model_validate(raw)
                else:
                    bank.tests[path] = TestFile.model_validate(raw)
            except ValidationError as exc:
                issues += _schema_issues(rel, exc)
    return bank, issues


# --------------------------------------------------------------------------- option rules


def _norm(text: str) -> str:
    return " ".join(text.split()).casefold()


def _words(text: str) -> int:
    return len(text.split())


def check_options(q: QuestionIn) -> list[tuple[str, str]]:
    """Per-question option rules. Returns (code, message) pairs."""
    out: list[tuple[str, str]] = []
    opts = q.options
    correct = [o for o in opts if o.correct]
    if len(opts) != OPTION_COUNT:
        out.append(("R1", f"has {len(opts)} options; needs exactly {OPTION_COUNT}"))
    if len(correct) != 1:
        out.append(("R1", f"has {len(correct)} correct options; needs exactly 1"))

    normalized = [_norm(o.text) for o in opts]
    dupes = sorted({t for t in normalized if normalized.count(t) > 1})
    if dupes:
        out.append(("R2", f"options repeat: {', '.join(dupes)}"))

    if opts:
        lengths = [len(o.text) for o in opts]
        if min(lengths) and max(lengths) / min(lengths) > LENGTH_RATIO_MAX:
            out.append(
                (
                    "R3",
                    f"longest option ({max(lengths)} chars) is more than {LENGTH_RATIO_MAX}x "
                    f"the shortest ({min(lengths)} chars)",
                )
            )
        counts = [_words(o.text) for o in opts]
        if max(counts) - min(counts) > WORD_COUNT_DIFF_MAX:
            out.append(("R3", f"option word counts differ too much ({min(counts)}-{max(counts)})"))

    for o in opts:
        if _norm(o.text).strip(" .") in BANNED_OPTIONS:
            out.append(("R5", f'banned option "{o.text}"'))
        if not o.correct and not o.why_wrong:
            out.append(("R6", f'wrong option "{o.text}" needs why_wrong'))
        if o.correct and o.why_wrong:
            out.append(("R6", f'correct option "{o.text}" must not have why_wrong'))
    return out


def check_shape(q: QuestionIn, level: Level) -> list[tuple[str, str]]:
    """The question looks like its kind."""
    out: list[tuple[str, str]] = []
    texts = [line.line for line in q.context] + ([q.prompt] if q.prompt else [])
    blanks = sum(t.count(BLANK) for t in texts)
    if q.kind in BLANK_KINDS and blanks != 1:
        out.append(
            ("K1", f"{q.kind.value} question needs exactly one {BLANK} blank (has {blanks})")
        )
    if q.kind not in BLANK_KINDS and blanks:
        out.append(("K1", f"{q.kind.value} question must not contain a {BLANK} blank"))
    if q.kind is QuestionKind.SCENE and not q.scene:
        out.append(("K1", "scene question needs a scene description"))
    if q.kind is QuestionKind.DAILY and len(q.context) < 2:
        out.append(("K1", "daily question needs a dialogue of at least two lines"))
    if q.kind is QuestionKind.VOCAB and not q.prompt:
        out.append(("K1", "vocab question needs a prompt, e.g. What does 'X' mean here?"))
    if q.kind is QuestionKind.ERROR_HUNT:
        if level.rank < ERROR_HUNT_MIN_LEVEL.rank:
            out.append(("K1", "error_hunt questions are for B1 and above"))
        sentence = " ".join(texts)
        for o in q.options:
            if o.text not in sentence:
                out.append(("K1", f'error_hunt option "{o.text}" is not part of the sentence'))
    if not q.context and not q.prompt:
        out.append(("K1", "question needs context lines or a prompt"))
    return out


def extreme_position(q: QuestionIn) -> tuple[bool, bool]:
    """Is the correct option the only longest / only shortest one?"""
    lengths = [len(o.text) for o in q.options]
    correct = [len(o.text) for o in q.options if o.correct]
    if len(correct) != 1 or not lengths:
        return False, False
    c = correct[0]
    only_longest = c == max(lengths) and lengths.count(c) == 1
    only_shortest = c == min(lengths) and lengths.count(c) == 1
    return only_longest, only_shortest


# --------------------------------------------------------------------------- whole bank


def check_bank(root: Path) -> CheckResult:
    bank, issues = load_bank(root)
    stats = BankStats()

    if not bank.tests and not bank.words and not issues:
        issues.append(Issue(_rel(root, root), "", "W1", "no content found"))

    word_slugs: dict[str, set[str]] = {}
    for lang, wf in bank.words.items():
        rel = f"{lang}/words.yaml"
        counts = Counter(w.slug for w in wf.words)
        for slug, n in counts.items():
            if n > 1:
                issues.append(Issue(rel, slug, "W1", f"word slug appears {n} times"))
        word_slugs[lang] = set(counts)
        for w in wf.words:
            for f in plain_english.check_definition(
                w.definition, w.level, bank.allowed_terms.get(lang, ())
            ):
                issues.append(Issue(rel, f"{w.slug}.definition", f.code, f.message, f.warning))

    seen_slugs: dict[str, str] = {}
    for path, test in bank.tests.items():
        rel = _rel(path, root)
        if test.slug in seen_slugs:
            issues.append(
                Issue(rel, "", "R7", f"slug {test.slug} also used in {seen_slugs[test.slug]}")
            )
        seen_slugs[test.slug] = rel
        if test.lang != path.relative_to(root).parts[0]:
            issues.append(Issue(rel, "", "S1", f"lang {test.lang} does not match its folder"))
        if test.lang not in bank.words:
            issues.append(Issue(rel, "", "W1", f"no {test.lang}/words.yaml for this test"))

        n = len(test.questions)
        if not MIN_QUESTIONS <= n <= MAX_QUESTIONS:
            issues.append(
                Issue(rel, "", "R7", f"has {n} questions; needs {MIN_QUESTIONS}-{MAX_QUESTIONS}")
            )
        keys = Counter(q.key for q in test.questions)
        for key, count in keys.items():
            if count > 1:
                issues.append(Issue(rel, key, "R7", f"question key used {count} times"))

        known = word_slugs.get(test.lang, set())
        for q in test.questions:
            where = q.key
            for code, msg in check_options(q) + check_shape(q, test.level):
                issues.append(Issue(rel, where, code, msg))
            if not q.words:
                issues.append(Issue(rel, where, "R7", "question must link at least one word"))
            for slug in q.words:
                if slug not in known:
                    issues.append(Issue(rel, where, "R7", f"unknown word '{slug}' (words.yaml)"))
            for f in plain_english.check_feedback(
                explanation=q.explanation,
                why_wrongs=[o.why_wrong for o in q.options if o.why_wrong],
                level=test.level,
                allowed=bank.allowed_terms.get(test.lang, ()),
                jargon=bank.jargon.get(test.lang, ()),
            ):
                issues.append(Issue(rel, where, f.code, f.message, f.warning))

            longest, shortest = extreme_position(q)
            stats.questions += 1
            stats.correct_longest += longest
            stats.correct_shortest += shortest
            stats.kinds[q.kind.value] += 1
            stats.levels[test.level.value] += 1

    if stats.questions:
        for label, count in (
            ("longest", stats.correct_longest),
            ("shortest", stats.correct_shortest),
        ):
            share = count / stats.questions
            if share > BANK_EXTREME_SHARE_MAX:
                issues.append(
                    Issue(
                        "bank",
                        "",
                        "R4",
                        f"correct option is the only {label} one in {share:.0%} of questions "
                        f"(max {BANK_EXTREME_SHARE_MAX:.0%}); learners could guess by length",
                    )
                )

    issues.sort(key=lambda i: (i.path, _natural(i.where), i.code))
    return CheckResult(bank=bank, issues=issues, stats=stats)


def _natural(text: str) -> list[Any]:
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", text)]


def format_report(result: CheckResult) -> str:
    s = result.stats
    lines = [str(i) for i in result.issues]
    if s.questions:
        lines += [
            "",
            f"Bank: {len(result.bank.tests)} tests, {s.questions} questions, "
            f"{sum(len(w.words) for w in result.bank.words.values())} words",
            f"  correct option only-longest:  {s.correct_longest / s.questions:6.1%} "
            f"(max {BANK_EXTREME_SHARE_MAX:.0%}, random ~20%)",
            f"  correct option only-shortest: {s.correct_shortest / s.questions:6.1%} "
            f"(max {BANK_EXTREME_SHARE_MAX:.0%}, random ~20%)",
            "  levels: " + ", ".join(f"{k} {v}" for k, v in sorted(s.levels.items())),
            "  kinds:  " + ", ".join(f"{k} {v}" for k, v in sorted(s.kinds.items())),
        ]
    lines.append(
        f"\n{len(result.errors)} error(s), {len(result.warnings)} warning(s)"
        + (" - content OK" if not result.errors else "")
    )
    return "\n".join(lines)

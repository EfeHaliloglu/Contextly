"""Build throwaway content banks from the real sample files, then break them on purpose."""

import copy
import shutil
from collections.abc import Callable
from pathlib import Path
from typing import Any

import yaml

from app.core.paths import CONTENT_DIR

SAMPLE = CONTENT_DIR / "en" / "b1" / "series-night.yaml"

Mutator = Callable[[dict[str, Any]], None]


def sample_test() -> dict[str, Any]:
    data: dict[str, Any] = yaml.safe_load(SAMPLE.read_text("utf-8"))
    return copy.deepcopy(data)


def make_bank(root: Path, *tests: dict[str, Any]) -> Path:
    """content/en with the real words + term lists and the given test dicts."""
    lang = root / "en"
    (lang / "b1").mkdir(parents=True)
    for name in ("words.yaml", "allowed_terms.txt", "jargon.txt"):
        shutil.copy(CONTENT_DIR / "en" / name, lang / name)
    for i, test in enumerate(tests):
        (lang / "b1" / f"t{i}.yaml").write_text(
            yaml.safe_dump(test, allow_unicode=True, sort_keys=False), "utf-8"
        )
    return root


def broken(mutate: Mutator) -> dict[str, Any]:
    data = sample_test()
    mutate(data)
    return data


def q(data: dict[str, Any], key: str = "q1") -> dict[str, Any]:
    return next(item for item in data["questions"] if item["key"] == key)

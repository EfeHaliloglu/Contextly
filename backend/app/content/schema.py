"""Shape of the YAML content files (content/<lang>/<level>/<test>.yaml and words.yaml).

Type and length limits live here. Teaching rules (5 options, one correct, balance,
plain English) live in the checker so each failure gets a clear rule code.
"""

from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from app.models.enums import Level, PartOfSpeech, QuestionKind

Slug = Annotated[str, StringConstraints(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$", max_length=80)]
Key = Annotated[str, StringConstraints(pattern=r"^[a-z0-9-]+$", max_length=32)]
Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]

EXPLANATION_MAX = 240
WHY_WRONG_MAX = 140


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Line(_Strict):
    speaker: Annotated[str, StringConstraints(max_length=24)] | None = None
    line: Annotated[Text, StringConstraints(max_length=200)]


class OptionIn(_Strict):
    text: Annotated[Text, StringConstraints(max_length=120)]
    correct: bool = False
    why_wrong: Annotated[Text, StringConstraints(max_length=WHY_WRONG_MAX)] | None = None


class QuestionIn(_Strict):
    key: Key
    kind: QuestionKind
    scene: Annotated[Text, StringConstraints(max_length=240)] | None = None
    context: list[Line] = Field(default_factory=list)
    prompt: Annotated[Text, StringConstraints(max_length=240)] | None = None
    options: list[OptionIn]
    explanation: Annotated[Text, StringConstraints(max_length=EXPLANATION_MAX)]
    grammar_tag: Annotated[str, StringConstraints(max_length=60)] | None = None
    words: list[Slug] = Field(default_factory=list)


class TestFile(_Strict):
    __test__ = False  # not a pytest test class

    slug: Slug
    lang: Annotated[str, StringConstraints(pattern=r"^[a-z]{2}$")]
    level: Level
    version: Annotated[int, Field(ge=1)]
    title: Annotated[Text, StringConstraints(max_length=80)]
    theme: Annotated[Text, StringConstraints(max_length=60)]
    description: Annotated[Text, StringConstraints(max_length=240)] | None = None
    published: bool = True
    questions: list[QuestionIn]


class WordIn(_Strict):
    slug: Slug
    headword: Annotated[Text, StringConstraints(max_length=80)]
    pos: PartOfSpeech
    ipa: Annotated[Text, StringConstraints(pattern=r"^/.+/$", max_length=80)]
    definition: Annotated[Text, StringConstraints(max_length=200)]
    example: Annotated[Text, StringConstraints(max_length=200)]
    level: Level
    origin_note: Annotated[Text, StringConstraints(max_length=280)] | None = None
    translations: dict[str, str] | None = None


class WordsFile(_Strict):
    lang: Annotated[str, StringConstraints(pattern=r"^[a-z]{2}$")]
    words: list[WordIn]

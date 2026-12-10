"""Build the small IPA font used for pronunciations (/ˈwɜːd/).

Charis (SIL, OFL) covers every IPA symbol; the Fontsource builds of other fonts miss
ˈ, ː and θ. The full font is ~1 MB, so we keep only Latin + IPA ranges (~40 KB).

Usage: uv run --project backend python scripts/subset_ipa_font.py <Charis-Regular.ttf>
"""

import sys
from pathlib import Path

from fontTools import subset

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "frontend" / "static" / "fonts" / "charis-ipa.woff2"
UNICODES = (
    "U+0020-007E,U+00A0-00FF,U+0100-017F,U+0250-02FF,U+0300-036F,"
    "U+03B2,U+03B8,U+03C7,U+1D00-1DBF,U+2016,U+203F,U+2197,U+2198"
)


def main() -> None:
    source = Path(sys.argv[1])
    options = subset.Options()
    options.flavor = "woff2"
    options.layout_features = ["kern", "mark", "mkmk", "ccmp", "locl"]
    options.hinting = False
    options.desubroutinize = True
    options.name_IDs = ["*"]
    options.notdef_outline = True
    font = subset.load_font(str(source), options)
    subsetter = subset.Subsetter(options)
    subsetter.populate(unicodes=subset.parse_unicodes(UNICODES))
    subsetter.subset(font)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    subset.save_font(font, str(OUT), options)
    print(f"{OUT.relative_to(ROOT)}: {OUT.stat().st_size / 1024:.1f} KB")


if __name__ == "__main__":
    main()

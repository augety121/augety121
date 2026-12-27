"""Rebuild the portable title and label outlines. Requires fonttools only for this step."""

import argparse
import json
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

import build_profile_assets as art


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manrope", type=Path)
    parser.add_argument("noto_sans_sc", type=Path)
    parser.add_argument("dm_serif_text", type=Path)
    args = parser.parse_args()
    fonts = (TTFont(args.manrope), TTFont(args.noto_sans_sc))
    display = TTFont(args.dm_serif_text)
    weights = {"regular": (540, 440), "medium": (680, 530), "bold": (750, 670)}
    glyphs = {role: {} for role in weights}
    sets = {
        role: [f.getGlyphSet(location={"wght": w}) for f, w in zip(fonts, pair)]
        for role, pair in weights.items()
    }

    glyphs["display"] = {}
    display_set = display.getGlyphSet()

    def outline(role, char):
        known = glyphs[role]
        if char not in known:
            index = 0 if ord(char) < 128 else 1
            font = display if role == "display" else fonts[index]
            glyphset = display_set if role == "display" else sets[role][index]
            glyph = glyphset[font.getBestCmap()[ord(char)]]
            factor = 1000 / font["head"].unitsPerEm
            pen = SVGPathPen(glyphset, ntos=lambda value: str(round(value)))
            glyph.draw(TransformPen(pen, (factor, 0, 0, -factor, 0, 0)))
            known[char] = [round(glyph.width * factor), pen.getCommands()]
        return known[char]

    # Collect the actual text used by the responsive layouts, including numeric labels.
    art.glyph = outline
    list(art.assets())
    import update_profile_data as stats

    for lang in ("zh", "en"):
        for mobile in (False, True):
            stats.render_stats({}, lang, mobile)
            stats.render_stats({"updated": "0123456789-:, UTC+"}, lang, mobile)
    for role in ("regular", "bold"):
        for char in "0123456789 ,.-":
            outline(role, char)
    payload = json.dumps(glyphs, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    (art.ART / "lettering.json").write_text(payload + "\n", encoding="utf-8", newline="\n")
    print("Updated", sum(map(len, glyphs.values())), "glyphs.")


if __name__ == "__main__":
    main()

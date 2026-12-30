#!/usr/bin/env python3
"""Draw the figures strip of the organisation profile.

The letters are stored as outlines in glyphs.json, so the strip looks the same
everywhere and needs no font. Run by the profile-stats workflow.
"""

import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"
FONTS = json.loads((HERE / "glyphs.json").read_text(encoding="utf-8"))

NIGHT, YELLOW, SOFT = "#0F1A3D", "#FFD23F", "#C3CBE4"


def text(font, value, x, y, size, fill):
    """Return the outlines of value, its baseline starting at (x, y)."""
    scale = size / FONTS[font]["em"]
    cursor, shapes = 0, []
    for letter in value:
        width, path = FONTS[font]["glyphs"][letter]
        if path:
            shapes.append(f'<path transform="translate({cursor} 0)" d="{path}"/>')
        cursor += width
    return f'<g fill="{fill}" transform="translate({x} {y}) scale({scale:.5f} {-scale:.5f})">{"".join(shapes)}</g>'


def strip(stats, columns, width, cell, figure, label, radius, pad):
    rows = -(-len(stats) // columns)
    height = rows * cell
    step = (width - pad) / columns
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img">',
        f"<title>{', '.join(' '.join(s) for s in stats)}</title>",
        f'<rect width="{width}" height="{height}" rx="{radius}" fill="{NIGHT}"/>',
    ]
    middle = (figure * 0.7 + label * 1.7) / 2
    for i, (value, name) in enumerate(stats):
        x = pad + (i % columns) * step
        top = (i // columns) * cell + cell / 2 - middle
        out.append(text("figure", value, round(x), round(top + figure * 0.7), figure, YELLOW))
        out.append(text("label", name, round(x), round(top + 2 * middle), label, SOFT))
    out.append("</svg>\n")
    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repos", required=True)
    parser.add_argument("--loc", required=True)
    args = parser.parse_args()
    stats = [
        ("100,000+", "players"),
        ("110+", "years played together"),
        (args.repos, "repositories"),
        (args.loc, "lines of code"),
    ]
    (ASSETS / "stats.svg").write_text(strip(stats, 4, 1200, 190, 44, 23, 28, 72), encoding="utf-8")
    (ASSETS / "stats-mobile.svg").write_text(strip(stats, 2, 720, 190, 54, 28, 36, 52), encoding="utf-8")


if __name__ == "__main__":
    main()

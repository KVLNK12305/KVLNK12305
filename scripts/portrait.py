#!/usr/bin/env python3
"""Repaint ascii.svg as a manga panel, in place: ink on newsprint, a heavy
panel border and a caption plate naming the protagonist.

The portrait itself comes from make_portrait.py (and embed_portrait_font.py);
its character grid, font and row-by-row reveal are left untouched. Ink on
paper keeps the ramp's original polarity, dense characters dark, in both of
GitHub's themes.

    python3 scripts/portrait.py [ascii.svg]

Idempotent: a repainted file is left alone.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ink import INK, PAPER, RED, JP, FONT_SLOT, embed_fonts, esc  # noqa: E402

MARK = "<!--ink-panel-->"
NAME = "KUSHAL KURAPATI"


def main():
    target = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(HERE),
                                                                "ascii.svg")
    with open(target, encoding="utf-8") as f:
        svg = f.read()
    if MARK in svg:
        print(f"{target}: already repainted")
        return
    m = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg)
    w, h = float(m.group(1)), float(m.group(2))

    ink_rule = re.compile(r"\.a\{fill:#[0-9a-fA-F]{6}\}"
                          r"@media\(prefers-color-scheme:dark\)\{\.a\{fill:#[0-9a-fA-F]{6}\}\}")
    if not ink_rule.search(svg):
        sys.exit(f"{target}: ink rule not found; was it made by make_portrait.py?")
    css = (f".a{{fill:{INK}}}.d{{font-family:Ink,'Arial Black',sans-serif;font-weight:900}}"
           + FONT_SLOT)
    svg = ink_rule.sub(lambda _: css, svg, count=1)

    # grow the canvas downward for the caption plate
    cap = 120
    H = h + cap
    svg = svg.replace(f'height="{m.group(2)}" viewBox="0 0 {m.group(1)} {m.group(2)}"',
                      f'height="{H:.0f}" viewBox="0 0 {m.group(1)} {H:.0f}"', 1)
    under = (f'{MARK}<rect x="6" y="6" width="{w - 12:.0f}" height="{H - 12:.0f}" '
             f'fill="{PAPER}"/>')
    svg = svg.replace("</style>", "</style>" + under, 1)

    plate = (f'<rect x="6" y="{h:.0f}" width="{w - 12:.0f}" height="{cap - 6}" fill="{INK}"/>'
             f'<rect x="6" y="{h:.0f}" width="22" height="{cap - 6}" fill="{RED}"/>'
             f'<text x="52" y="{h + 54:.0f}" class="d" font-size="44" fill="{PAPER}">'
             f'{esc(JP["ch1"])}</text>'
             f'<text x="52" y="{h + 96:.0f}" class="d" font-size="34" fill="{PAPER}" '
             f'letter-spacing="2">{esc(NAME)}</text>'
             f'<rect x="6" y="6" width="{w - 12:.0f}" height="{H - 12:.0f}" '
             f'stroke="{INK}" stroke-width="12" fill="none"/>')
    svg = svg[:svg.rindex("</svg>")] + plate + "</svg>"
    svg = embed_fonts(svg)
    with open(target, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"{target}: repainted")


if __name__ == "__main__":
    main()

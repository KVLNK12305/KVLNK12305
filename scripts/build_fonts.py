#!/usr/bin/env python3
"""Subset the display face into scripts/fonts/. Run locally after changing
ink.JP; CI only reads the committed output.

    pip install fonttools brotli
    python3 scripts/build_fonts.py [NotoSansCJK-Black.ttc]

Writes:
  ink-latin.woff2     printable ASCII from Noto Sans JP Black
  ink-metrics.json    its advance widths in em, for layout
  ink-jp.json         one base64 woff2 per character of ink.JP, plus "*" with
                      all of them; each SVG inlines whichever is smaller
"""
import base64
import io
import json
import os
import sys

from fontTools import subset
from fontTools.ttLib import TTCollection

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ink  # noqa: E402

OUT = os.path.join(HERE, "fonts")
NOTO = "/usr/share/fonts/noto-cjk/NotoSansCJK-Black.ttc"


def load(path):
    coll = TTCollection(path)
    return next(f for f in coll.fonts if "JP" in f["name"].getDebugName(4))


def subset_bytes(font, chars):
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["kern", "palt"]
    opts.name_IDs = [0, 1, 2, 3, 4, 5, 6, 13, 14]     # keep copyright + licence
    sub = subset.Subsetter(opts)
    sub.populate(text=chars)
    sub.subset(font)
    font.flavor = "woff2"
    buf = io.BytesIO()
    font.save(buf)
    return buf.getvalue()


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else NOTO
    ascii_chars = "".join(chr(c) for c in range(0x20, 0x7F))

    f = load(path)
    upm, cmap, hmtx = f["head"].unitsPerEm, f.getBestCmap(), f["hmtx"]
    widths = {ch: round(hmtx[cmap[ord(ch)]][0] / upm, 4)
              for ch in ascii_chars if ord(ch) in cmap}
    with open(os.path.join(OUT, "ink-metrics.json"), "w", encoding="utf-8") as fh:
        json.dump(widths, fh, indent=0, sort_keys=True)
    data = subset_bytes(f, ascii_chars)
    with open(os.path.join(OUT, "ink-latin.woff2"), "wb") as fh:
        fh.write(data)
    print(f"ink-latin.woff2: {len(data)} bytes")

    chars = sorted(set("".join(ink.JP.values())))
    glyphs = {ch: base64.b64encode(subset_bytes(load(path), ch)).decode("ascii")
              for ch in chars}
    glyphs["*"] = base64.b64encode(subset_bytes(load(path), "".join(chars))).decode("ascii")
    with open(os.path.join(OUT, "ink-jp.json"), "w", encoding="utf-8") as fh:
        json.dump(glyphs, fh, ensure_ascii=False, indent=0, sort_keys=True)
    print(f"ink-jp.json: {len(chars)} glyphs, bundle {len(glyphs['*'])} b64 bytes")


if __name__ == "__main__":
    main()

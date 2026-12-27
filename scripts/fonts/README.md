# Embedded typefaces

Subset to the characters the graphics draw and inlined into each SVG as base64
`@font-face`, because an SVG loaded through `<img>` cannot fetch fonts. Each file
carries only the faces it uses, and only the Japanese glyphs it draws.

| file | face | covers |
|---|---|---|
| `jbmono-400.woff2`, `jbmono-600.woff2` | [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono) | basic latin, for data |
| `ink-latin.woff2` | [Noto Sans CJK JP](https://github.com/notofonts/noto-cjk) Black | printable ASCII, for display type |
| `ink-metrics.json` | | its advance widths, for layout |
| `ink-jp.json` | Noto Sans CJK JP Black | every character in `ink.JP`, one woff2 each, plus a bundle |

`ink-*` is rebuilt by `scripts/build_fonts.py` (needs `fonttools` and `brotli`;
run it after changing `ink.JP`). The ASCII portrait's ramp face is inlined by
`scripts/embed_portrait_font.py`. CI never subsets.

Both faces are licensed under the SIL Open Font License 1.1 (see `OFL.txt`).
Subsetting and redistribution in this form are permitted; names are unchanged.

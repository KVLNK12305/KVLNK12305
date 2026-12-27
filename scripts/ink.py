"""Shared visual language: a street-racing manga. Newsprint paper, black ink,
screentone, speed lines, one red accent, metal for the cups.

Every graphic carries its own paper, so the page reads the same in GitHub's
light and dark themes. Faces are inlined as base64 woff2, because an SVG loaded
through <img> cannot fetch fonts: JetBrains Mono for data, Noto Sans JP Black
for display (latin and Japanese). Looping motion is CSS, so
prefers-reduced-motion stops it; one-shot reveals are SMIL.

Every Japanese string lives in JP. scripts/build_fonts.py subsets the display
face to exactly those characters; run it again after changing JP.
"""
import base64
import functools
import json
import math
import os
import random
import re

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(HERE, "fonts")

PAPER = "#f6f1e7"
INK = "#121016"
RED = "#e4262f"
GREY = "#8a8478"
SOFT = "#d9d2c3"
METAL = {
    "bronze": ("#f0b27a", "#b8692e", "#6e3a12"),
    "silver": ("#ffffff", "#b9bec7", "#5d636d"),
    "gold": ("#fff1a8", "#f2b705", "#8a5a00"),
    "platinum": ("#ffffff", "#bfe6ee", "#4d8696"),
}

JP = dict(
    # chapters
    ch1="主人公", ch2="マシン", ch3="チューニング", ch4="シーズン", ch5="次回予告",
    # title card
    ep="第三六五話", sub="フレームワークの下へ", name="クシャル", sfx1="ギャアアッ",
    sfx2="ドンッ", sfx3="ブオオン",
    # license
    lic="開発者免許証", pass_="合格",
    # quote
    quote="師匠", hush="シーン",
    # telemetry
    circuit="年間サーキット", season="選手権", cabinet="トロフィー",
    # machines
    tune="音響", ghost="幽霊", akira="明", trace="追跡", cloud="雲", time="時間",
    # parts
    p1="機関", p2="車台", p3="制御", p4="外装",
)

MONO = "JBMono,ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
DISP = "Ink,'Hiragino Kaku Gothic ProN','Yu Gothic','Arial Black',sans-serif"


# ---------------------------------------------------------------- fonts

@functools.lru_cache(maxsize=None)
def _b64(filename):
    with open(os.path.join(FONT_DIR, filename), "rb") as f:
        return base64.b64encode(f.read()).decode("ascii")


def _face(family, filename, weight, urange=""):
    ur = f"unicode-range:{urange};" if urange else ""
    return (f"@font-face{{font-family:{family};font-style:normal;"
            f"font-weight:{weight};font-display:block;{ur}"
            f"src:url(data:font/woff2;base64,{_b64(filename)}) format('woff2')}}")


@functools.lru_cache(maxsize=None)
def _jp_glyphs():
    with open(os.path.join(FONT_DIR, "ink-jp.json"), encoding="utf-8") as f:
        return json.load(f)


@functools.lru_cache(maxsize=None)
def _widths():
    with open(os.path.join(FONT_DIR, "ink-metrics.json"), encoding="utf-8") as f:
        return json.load(f)


def disp_width(s, size):
    """Advance width of display text: latin from metrics, CJK at 1 em."""
    w = _widths()
    return sum((1.0 if ord(ch) >= 0x3000 else w.get(ch, 0.6)) for ch in str(s)) * size


def mono_width(s, size):
    return len(str(s)) * size * 0.6


def missing_jp_glyphs():
    return sorted(set("".join(JP.values())) - set(_jp_glyphs()) - {"*"})


FONT_SLOT = "/*@fonts@*/"


def embed_fonts(svg):
    """Inline only the faces, and only the Japanese glyphs, a file draws."""
    out = []
    def uses(cls):
        return re.search(rf'class="(?:[^"]* )?{cls}(?: [^"]*)?"', svg) is not None

    if uses("m"):
        out += [_face("JBMono", "jbmono-400.woff2", 400),
                _face("JBMono", "jbmono-600.woff2", 600)]
    if uses("d"):
        out.append(_face("Ink", "ink-latin.woff2", 900, "U+0020-007E"))
        g = _jp_glyphs()
        chars = sorted({ch for ch in svg if ord(ch) >= 0x3000 and ch in g})
        if chars and sum(len(g[c]) for c in chars) > len(g["*"]):
            out.append(f"@font-face{{font-family:Ink;font-weight:900;font-display:block;"
                       f"src:url(data:font/woff2;base64,{g['*']}) format('woff2')}}")
        else:
            out += [f"@font-face{{font-family:Ink;font-weight:900;font-display:block;"
                    f"unicode-range:U+{ord(c):04X};"
                    f"src:url(data:font/woff2;base64,{g[c]}) format('woff2')}}"
                    for c in chars]
    return svg.replace(FONT_SLOT, "".join(out), 1)


# ---------------------------------------------------------------- document

BASE_CSS = (
    f".m{{font-family:{MONO}}}.d{{font-family:{DISP};font-weight:900}}"
    ".o{paint-order:stroke;stroke-linejoin:round}"
    "@keyframes pop{0%{opacity:0;transform:scale(.6)}70%{transform:scale(1.08)}"
    "100%{opacity:1;transform:scale(1)}}"
    ".pop{transform-box:fill-box;transform-origin:center;animation:pop .5s "
    "cubic-bezier(.3,1.4,.5,1) both}"
    "@keyframes rise{from{opacity:0;transform:translateY(8px)}to{opacity:1}}"
    ".rise{animation:rise .55s ease-out both}"
    "@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}"
    "@keyframes shake{0%,100%{transform:translate(0,0)}25%{transform:translate(-1px,1px)}"
    "75%{transform:translate(1px,-1px)}}"
    "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
)


def doc(w, h, css="", title=None):
    t = f"<title>{esc(title)}</title>" if title else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" fill="none">{t}'
            f"<style>{FONT_SLOT}{BASE_CSS}{css}</style>{defs()}")


def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;").replace('"', "&quot;"))


def text(x, y, s, size, cls="m", fill=INK, anchor=None, extra=""):
    a = f' text-anchor="{anchor}"' if anchor else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" class="{cls}" font-size="{size}" '
            f'fill="{fill}"{a}{extra}>{esc(s)}</text>')


def outlined(x, y, s, size, fill=INK, stroke=PAPER, sw=None, anchor=None, extra=""):
    """Manga lettering: heavy display face with a paper keyline."""
    sw = sw or max(2.0, size / 9)
    return text(x, y, s, size, "d o", fill, anchor,
                f' stroke="{stroke}" stroke-width="{sw:.1f}"{extra}')


def defs():
    """Screentones, metals and the halftone gradient, shared by every file."""
    metals = "".join(
        f'<linearGradient id="mt-{k}" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{a}"/><stop offset=".5" stop-color="{b}"/>'
        f'<stop offset="1" stop-color="{c}"/></linearGradient>'
        for k, (a, b, c) in METAL.items())
    return (
        "<defs>"
        '<pattern id="tone" width="5" height="5" patternUnits="userSpaceOnUse" '
        'patternTransform="rotate(45)"><circle cx="2.5" cy="2.5" r="1" '
        f'fill="{INK}"/></pattern>'
        '<pattern id="tone2" width="4" height="4" patternUnits="userSpaceOnUse" '
        'patternTransform="rotate(45)"><circle cx="2" cy="2" r="1.35" '
        f'fill="{INK}"/></pattern>'
        '<pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" '
        f'patternTransform="rotate(-35)"><path d="M0 0V6" stroke="{INK}" '
        'stroke-width="1.2"/></pattern>'
        '<pattern id="rtone" width="5" height="5" patternUnits="userSpaceOnUse" '
        'patternTransform="rotate(45)"><circle cx="2.5" cy="2.5" r="1.1" '
        f'fill="{RED}"/></pattern>'
        '<pattern id="chk" width="12" height="12" patternUnits="userSpaceOnUse">'
        f'<rect width="6" height="6" fill="{INK}"/><rect x="6" y="6" width="6" '
        f'height="6" fill="{INK}"/></pattern>'
        f'{metals}</defs>')


def page(w, h, inset=3):
    """The paper the whole graphic sits on, with a heavy panel border."""
    return (f'<rect x="{inset / 2}" y="{inset / 2}" width="{w - inset}" '
            f'height="{h - inset}" rx="4" fill="{PAPER}" stroke="{INK}" '
            f'stroke-width="{inset}"/>')


def panel(x, y, w, h, fill=PAPER, sw=2.5, extra=""):
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
            f'fill="{fill}" stroke="{INK}" stroke-width="{sw}"{extra}/>')


def rng(seed):
    return random.Random(seed)


def focus_lines(cx, cy, w, h, n=120, inner=0.35, seed=3, cls=""):
    """Concentration lines: ink wedges converging on (cx, cy), leaving a
    clear oval in the middle."""
    r = rng(seed)
    out = []
    R = math.hypot(max(cx, w - cx), max(cy, h - cy)) + 20
    for i in range(n):
        a = (i + r.uniform(-.4, .4)) / n * 2 * math.pi
        da = r.uniform(.004, .014)
        r0 = R * r.uniform(inner, inner + .3)
        p0 = (cx + r0 * math.cos(a), cy + r0 * math.sin(a) * .62)
        p1 = (cx + R * math.cos(a - da), cy + R * math.sin(a - da))
        p2 = (cx + R * math.cos(a + da), cy + R * math.sin(a + da))
        out.append(f"M{p0[0]:.1f} {p0[1]:.1f}L{p1[0]:.1f} {p1[1]:.1f}"
                   f"L{p2[0]:.1f} {p2[1]:.1f}Z")
    c = f' class="{cls}"' if cls else ""
    return f'<path{c} d="{"".join(out)}" fill="{INK}"/>'


def speed_lines(x0, x1, y0, y1, n=40, seed=7, cls=""):
    r = rng(seed)
    segs = []
    for _ in range(n):
        y = r.uniform(y0, y1)
        a = r.uniform(x0, x1 - 60)
        b = min(x1, a + r.uniform(60, 260))
        t = r.uniform(.6, 2.2)
        segs.append(f"M{a:.0f} {y - t / 2:.1f}H{b:.0f}l-12 {t:.1f}H{a:.0f}Z")
    c = f' class="{cls}"' if cls else ""
    return f'<path{c} d="{"".join(segs)}" fill="{INK}"/>'


def cloud(cx, cy, r, seed=1, fill=PAPER):
    """A scalloped manga smoke puff."""
    rr = rng(seed)
    n = 9
    pts = []
    for i in range(n):
        a = i / n * 2 * math.pi
        k = rr.uniform(.8, 1.1)
        pts.append((cx + r * k * math.cos(a), cy + r * .7 * k * math.sin(a)))
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for i in range(n):
        x1, y1 = pts[(i + 1) % n]
        d += f"A{r * .42:.1f} {r * .42:.1f} 0 0 1 {x1:.1f} {y1:.1f}"
    return f'<path d="{d}Z" fill="{fill}" stroke="{INK}" stroke-width="2"/>'


def stamp(x, y, label, col=RED, size=13, rot=-8):
    """Rubber stamp: double rule box, slightly rotated."""
    w = disp_width(label, size) + 22
    h = size + 14
    return (f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot})" opacity=".92">'
            f'<rect x="{-w / 2:.1f}" y="{-h / 2:.1f}" width="{w:.1f}" height="{h}" rx="3" '
            f'stroke="{col}" stroke-width="2.4"/>'
            f'<rect x="{-w / 2 + 3:.1f}" y="{-h / 2 + 3:.1f}" width="{w - 6:.1f}" '
            f'height="{h - 6}" rx="2" stroke="{col}" stroke-width="1"/>'
            + text(0, size * .36, label, size, "d", col, "middle",
                   ' letter-spacing="1"') + "</g>")


# ---------------------------------------------------------------- logos

@functools.lru_cache(maxsize=None)
def _icons():
    with open(os.path.join(HERE, "icons.json"), encoding="utf-8") as f:
        return json.load(f)


LANG_ICON = {"python": "python", "javascript": "javascript", "typescript": "typescript",
             "dart": "dart", "rust": "rust", "go": "go", "c": "c", "c++": "cplusplus",
             "shell": "shell", "dockerfile": "docker", "qml": "qt", "astro": "astro",
             "lua": "lua", "powershell": "powershell", "css": "css", "html": "html5",
             "tex": "latex", "svelte": "svelte", "kotlin": "kotlin", "swift": "swift",
             "cmake": "cmake", "jupyter notebook": "jupyter"}

STAR = "M12 1.8l3.1 6.4 7 1-5.05 4.9 1.2 6.95L12 17.75 5.75 21.05l1.2-6.95L1.9 9.2l7-1z"


def icon(key, x, y, size, fill=INK, extra=""):
    d = STAR if key == "star" else _icons().get(key)
    if not d:
        return ""
    return (f'<path transform="translate({x:.1f} {y:.1f}) scale({size / 24:.4f})" '
            f'd="{d}" fill="{fill}"{extra}/>')


def has_icon(key):
    return key == "star" or key in _icons()

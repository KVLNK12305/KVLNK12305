"""Every panel of the profile, drawn in ink. profile.py supplies the data."""
import math
from datetime import date

import lfa
import trophies

from ink import (INK, PAPER, RED, GREY, SOFT, JP, doc, text, outlined, page, panel,
                 focus_lines, cloud, stamp, icon, has_icon, LANG_ICON,
                 disp_width, mono_width, rng)

W = 890
MON = ["jan", "feb", "mar", "apr", "may", "jun",
       "jul", "aug", "sep", "oct", "nov", "dec"]

# ---------------------------------------------------------------- the bio
# A template: change these and the permit redraws itself.
BIO = dict(
    name="KUSHAL KURAPATI",
    handle="KVLNK12305",
    team="INIT CLUB RESEARCH",
    home="AMRITA VISHWA VIDYAPEETHAM",
    discipline="DEFENSIVE SECURITY / CLOUD FORENSICS / PROTOCOLS",
    machine=[("Rust", "rust"), ("Go", "go"), ("Python", "python")],
    mission="REVERSE-ENGINEERING A BLUETOOTH PROTOCOL",
    tagline="BELOW THE FRAMEWORK: BYTES, PROCESSES, MEMORY",
)

QUOTE = ("Trust the framework, you may.", "Read the bytes, you must.")


def pretty(iso):
    d = date.fromisoformat(iso)
    return f"{MON[d.month - 1].upper()} {d.day}"


def fit(s, maxw, size, floor=9):
    while size > floor and disp_width(s, size) > maxw:
        size -= 0.5
    return size


def wrap(s, n):
    lines, cur = [], ""
    for word in s.split():
        if cur and len(cur) + 1 + len(word) > n:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    if cur:
        lines.append(cur)
    return lines


def jp_tag(x, y, s, size=12, fill=INK, fg=PAPER):
    """Black label with paper kanji; returns (svg, width)."""
    w = len(s) * size + 12
    return (f'<rect x="{x:.1f}" y="{y - size - 3:.1f}" width="{w}" height="{size + 9}" '
            f'fill="{fill}"/>' + text(x + 6, y + 2, s, size, "d", fg)), w


# ================================================================ hero

INTRO = ("YO.", "I'M KUSHAL.")
SASS = ["I READ PACKETS FOR FUN AND LOGS FOR SPORT.",
        "IF IT SPEAKS A PROTOCOL, I MAKE IT TALK.",
        "IF IT HIDES IN A PROCESS TREE, I FIND IT."]


def hero(s, g):
    """The opening splash: a sassy intro on the left, the garage's quote
    shouted over the car on the right, the live ticket on the road."""
    H = 400
    ROAD = 350
    cur, best = s["current"]["length"], s["longest"]["length"]
    css = ("@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-1.5px)}}"
           ".bob{animation:bob .28s ease-in-out infinite}"
           "@keyframes pl{0%{transform:translate(0,0) scale(.5);opacity:1}"
           "100%{transform:translate(-110px,-40px) scale(1.8);opacity:0}}"
           ".pl{transform-box:fill-box;transform-origin:center;"
           "animation:pl 1.6s ease-out infinite}"
           "@keyframes pr{0%{transform:translate(0,0) scale(.5);opacity:1}"
           "100%{transform:translate(70px,-46px) scale(1.8);opacity:0}}"
           ".pr{transform-box:fill-box;transform-origin:center;"
           "animation:pr 1.6s ease-out infinite}"
           "@keyframes fl{0%,100%{opacity:1}50%{opacity:.82}}"
           ".fl{animation:fl .18s steps(2) infinite}"
           "@keyframes dash{to{stroke-dashoffset:-60}}"
           ".lane{animation:dash .2s linear infinite}")
    p = [doc(W, H, css, title=f"Yo, I'm {BIO['name'].title()}. {QUOTE[0]} {QUOTE[1]} "
             f"{s['total']} contributions this season, streak {cur}.")]
    p.append(page(W, H))
    p.append(f'<clipPath id="pg"><rect x="3" y="3" width="{W - 6}" height="{H - 6}" rx="3"/></clipPath>')
    p.append('<g clip-path="url(#pg)">')
    p.append(f'<g class="fl">{focus_lines(690, 250, W, H, n=180, inner=.2, seed=4)}</g>')
    # road
    p.append(f'<rect x="0" y="{ROAD}" width="{W}" height="{H - ROAD}" fill="{INK}"/>')
    p.append(f'<path class="lane" d="M0 {ROAD + 26}H{W}" stroke="{PAPER}" stroke-width="3" '
             f'stroke-dasharray="34 26"/>')
    p.append(f'<path d="M0 {ROAD + 1.5}H{W}" stroke="{PAPER}" stroke-width="1.5"/>')

    # the car, smoking both rear tyres
    cx, base = 694, ROAD + 16
    body, an = lfa.draw(width=300)
    smoke = []
    for key, cls in (("rear_tyre_l", "pl"), ("rear_tyre", "pr")):
        tx, ty = an[key]
        smoke += [f'<g class="{cls}" style="animation-delay:{-i * .3:.2f}s">'
                  f'{cloud(cx + tx, base + ty - 6, 14 + (i % 3) * 4, seed=i + (2 if cls == "pl" else 9))}</g>'
                  for i in range(5)]
    p.append("".join(smoke))
    p.append(f'<g transform="translate({cx} {base})"><g class="bob">{body}</g></g>')

    # the quote, shouted from the garage: a burst balloon with a tail to the car
    bx, by, bw, bh = 520, 22, 352, 128
    r = rng(21)
    pts = []
    n = 34
    for i in range(n):
        a = 2 * math.pi * i / n
        rr = 1.0 if i % 2 == 0 else r.uniform(.86, .9)
        pts.append((bx + bw / 2 + bw / 2 * rr * math.cos(a),
                    by + bh / 2 + bh / 2 * rr * math.sin(a)))
    burst_d = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z"
    tail = f"M{bx + bw * .44:.0f} {by + bh - 10}L{cx - 22} {base - 196}L{bx + bw * .6:.0f} {by + bh - 8}Z"
    p.append(f'<g class="pop" style="animation-delay:.25s">'
             f'<path d="{burst_d}" fill="{INK}" transform="translate(5 5)"/>'
             f'<path d="{tail}" fill="{PAPER}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>'
             f'<path d="{burst_d}" fill="{PAPER}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>'
             f'<path d="M{bx + bw * .45:.0f} {by + bh - 12}L{bx + bw * .59:.0f} {by + bh - 10}" '
             f'stroke="{PAPER}" stroke-width="6"/>'
             + text(bx + bw / 2, by + 56, QUOTE[0], fit(QUOTE[0], bw - 70, 23), "d", INK, "middle")
             + text(bx + bw / 2, by + 88, QUOTE[1], fit(QUOTE[1], bw - 70, 27), "d", RED, "middle")
             + text(bx + bw / 2, by + 106, "THE OLD MECHANIC, BACK OF THE GARAGE", 7.5, "m", GREY,
                    "middle", ' font-weight="600" letter-spacing="1.4"')
             + "</g>")
    p.append(f'<g class="pop" style="animation-delay:.6s">'
             f'<g transform="translate(474 268) rotate(-10)">'
             + outlined(0, 0, JP["sfx3"], 22, RED, PAPER, 5) + "</g></g>")

    # the intro, on its own paper so the lines never cross it
    p.append(f'<path d="M0 0H492L436 {ROAD}H0Z" fill="{PAPER}"/>')
    p.append(f'<path d="M492 0L436 {ROAD}" stroke="{INK}" stroke-width="3"/>')
    t, tw = jp_tag(30, 44, JP["ep"], 13)
    p.append(t + text(30 + tw + 10, 44, "EPISODE 365 // SEASON " + (g["today"] or "")[:4],
                      11, "m", INK, extra=' font-weight="600" letter-spacing="1.5"'))
    p.append(f'<g class="pop" style="animation-delay:.05s"><g transform="translate(28 128) skewX(-10)">'
             + text(6, 6, INTRO[0], 92, "d", INK)
             + outlined(0, 0, INTRO[0], 92, RED, INK, 4) + "</g></g>")
    sz = fit(INTRO[1], 400, 54)
    p.append(f'<g transform="translate(28 188) skewX(-10)">'
             + text(4, 4, INTRO[1], sz, "d", RED)
             + outlined(0, 0, INTRO[1], sz, INK, PAPER, 4) + "</g>")
    for i, line in enumerate(SASS):
        y = 224 + i * 25
        p.append(f'<rect x="30" y="{y - 15}" width="5" height="19" fill="{RED if i == 0 else INK}"/>')
        p.append(text(44, y, line, fit(line, 380, 15.5), "d", INK))
    p.append(text(32, 316, BIO["tagline"], 9.5, "m", INK,
                  extra=' font-weight="600" letter-spacing="1.1"'))
    p.append("</g>")

    # the live ticket
    tk = (f"SEASON {s['total']:,} LAPS  /  STREAK {cur}  /  RECORD {best}  /  "
          f"CLASS {g['cls']}")
    tw = mono_width(tk, 11) + 36
    p.append(f'<g transform="translate(24 {ROAD + 12}) rotate(-1.5)">'
             f'<rect width="{tw:.0f}" height="26" fill="{PAPER}" stroke="{INK}" stroke-width="2"/>'
             f'<rect width="10" height="26" fill="{RED}"/>'
             + text(22, 17.5, tk, 11, "m", INK, extra=' font-weight="600"') + "</g>")
    p.append("</svg>")
    return "".join(p)


# ================================================================ license

def license_card(s, g):
    Wc, H = 620, 372
    p = [doc(Wc, H, title=f"Developer driving permit: {BIO['name'].title()}, "
             f"class {g['cls']}, {BIO['team'].title()}")]
    p.append(page(Wc, H))
    p.append(f'<rect x="3" y="3" width="{Wc - 6}" height="50" fill="{INK}"/>')
    p.append(text(22, 36, JP["lic"], 22, "d", PAPER))
    p.append(text(Wc - 22, 25, "DEV DRIVING PERMIT", 11, "m", PAPER, "end",
                  ' font-weight="600" letter-spacing="2"'))
    p.append(text(Wc - 22, 41, f"NO. {BIO['handle']}", 10, "m", SOFT, "end",
                  ' letter-spacing="2"'))

    # photo slot: the protagonist's name in katakana, on screentone
    p.append(panel(22, 72, 132, 178, "url(#tone)"))
    for i, ch in enumerate(JP["name"]):
        p.append(outlined(88, 116 + i * 38, ch, 34, INK, PAPER, 5, "middle"))

    rows = [
        ("NAME", BIO["name"]),
        ("TEAM", BIO["team"]),
        ("HOME TRACK", BIO["home"]),
        ("DISCIPLINE", BIO["discipline"]),
        ("CURRENT JOB", BIO["mission"]),
    ]
    x0, maxw = 176, Wc - 176 - 24
    y = 84
    for k, v in rows:
        p.append(text(x0, y, k, 8.5, "m", GREY, extra=' letter-spacing="1.6" font-weight="600"'))
        p.append(text(x0, y + 19, v, fit(v, maxw, 16), "d", INK))
        p.append(f'<path d="M{x0} {y + 27}H{Wc - 24}" stroke="{SOFT}"/>')
        y += 40
    # machine: logos
    p.append(text(x0, y, "MACHINE", 8.5, "m", GREY, extra=' letter-spacing="1.6" font-weight="600"'))
    mx = x0
    for name, key in BIO["machine"]:
        p.append(icon(key, mx, y + 6, 16))
        p.append(text(mx + 21, y + 19, name.upper(), 14, "d", INK))
        mx += 21 + disp_width(name.upper(), 14) + 18
    # class box
    p.append(panel(22, 262, 132, 54, RED))
    p.append(text(36, 284, "CLASS", 10, "m", PAPER, extra=' font-weight="600" letter-spacing="2"'))
    p.append(text(36, 307, "LICENSE", 8, "m", PAPER, extra=' letter-spacing="2"'))
    p.append(outlined(138, 307, g["cls"], 40, PAPER, INK, 4, "end"))

    # barcode: one bar per week, width by that week's contributions
    weekly = s["weekly"] or [0]
    peak = max(weekly) or 1
    bx, by = 176, 324
    bars = []
    for v in weekly:
        bw = 1 + round(2.5 * v / peak)
        bars.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="30" fill="{INK}"/>')
        bx += bw + 1.5
    p.append("".join(bars))
    issued = pretty(g["today"]) + " " + g["today"][:4] if g["today"] else "-"
    p.append(text(bx + 10, by + 8, f"ISSUED {issued}", 9, "m", INK,
                  extra=' font-weight="600" letter-spacing="1.2"'))
    p.append(text(bx + 10, by + 20, "VALID WHILE CURIOUS", 9, "m", GREY,
                  extra=' letter-spacing="1.2"'))
    p.append(text(bx + 10, by + 32, "BARS = THE SEASON, WEEK BY WEEK", 7.5, "m", GREY,
                  extra=' letter-spacing="1"'))

    # hanko
    p.append(f'<g class="pop" style="animation-delay:.5s" opacity=".85">'
             f'<g transform="translate(136 236) rotate(-14)">'
             f'<circle r="34" stroke="{RED}" stroke-width="3"/>'
             f'<circle r="29" stroke="{RED}" stroke-width="1"/>'
             + text(0, 9, JP["pass_"], 25, "d", RED, "middle") + "</g></g>")
    p.append("</svg>")
    return "".join(p)


# ================================================================ circuit

CIRCUIT = [(0.06, 0.70), (0.05, 0.36), (0.14, 0.12), (0.33, 0.08), (0.44, 0.30),
           (0.55, 0.16), (0.74, 0.07), (0.93, 0.17), (0.95, 0.46), (0.80, 0.58),
           (0.63, 0.50), (0.55, 0.72), (0.70, 0.88), (0.46, 0.95), (0.22, 0.91)]


def _track(x0, y0, w, h):
    """The circuit as cubic beziers (closed Catmull-Rom) plus a dense polyline
    with cumulative arc length, for placing days along it."""
    P = [(x0 + u * w, y0 + v * h) for u, v in CIRCUIT]
    n = len(P)
    d = f"M{P[0][0]:.1f} {P[0][1]:.1f}"
    pts = []
    for i in range(n):
        p0, p1, p2, p3 = P[i - 1], P[i], P[(i + 1) % n], P[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += (f"C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} "
              f"{p2[0]:.1f} {p2[1]:.1f}")
        for k in range(40):
            t = k / 40
            a, b, c, e = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
            pts.append((a * p1[0] + b * c1[0] + c * c2[0] + e * p2[0],
                        a * p1[1] + b * c1[1] + c * c2[1] + e * p2[1]))
    pts.append(pts[0])
    cum = [0.0]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        cum.append(cum[-1] + math.hypot(bx - ax, by - ay))
    return d + "Z", pts, cum


def _at(pts, cum, s):
    """Point and unit tangent at arc length s."""
    L = cum[-1]
    s = max(0.0, min(s, L))
    lo, hi = 0, len(cum) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if cum[mid] <= s:
            lo = mid
        else:
            hi = mid
    seg = (cum[hi] - cum[lo]) or 1
    t = (s - cum[lo]) / seg
    (ax, ay), (bx, by) = pts[lo], pts[hi]
    tx, ty = (bx - ax) / seg, (by - ay) / seg
    return (ax + (bx - ax) * t, ay + (by - ay) * t), (tx, ty)


def circuit(s, g):
    H = 350
    days = g["days"]
    n = len(days) or 1
    tx0, ty0, tw, th = 30, 64, 560, 250
    d, pts, cum = _track(tx0, ty0, tw, th)
    L = cum[-1]
    css = (f"@keyframes lap{{to{{offset-distance:100%}}}}"
           f".kart{{offset-path:path('{d}');offset-rotate:auto;"
           f"animation:lap 16s linear infinite}}")
    p = [doc(W, H, css, title=f"The year as a race circuit: {s['total']} contributions "
             f"over {n} days")]
    p.append(page(W, H))
    t, tw_ = jp_tag(24, 36, JP["circuit"], 13)
    p.append(t + f'<g transform="translate({24 + tw_ + 12} 37) skewX(-10)">'
             + text(0, 0, "SEASON CIRCUIT", 19, "d", INK) + "</g>")
    p.append(text(600, 34, f"ONE STRETCH OF TARMAC PER DAY  /  {n} DAYS", 9, "m", GREY, "end",
                  ' font-weight="600" letter-spacing="1.4"'))

    # kerb, asphalt, then the racing line painted day by day
    p.append(f'<path d="{d}" stroke="{INK}" stroke-width="26" stroke-linejoin="round"/>')
    p.append(f'<path d="{d}" stroke="{PAPER}" stroke-width="22" stroke-dasharray="9 9" '
             f'stroke-linejoin="round"/>')
    p.append(f'<path d="{d}" stroke="{INK}" stroke-width="18" stroke-linejoin="round"/>')

    def level(v):
        for i, cut in enumerate((0, 2, 5, 9)):
            if v <= cut:
                return i
        return 4

    shades = ["#3a3640", "#7a3438", "#b2343b", RED, "#ff8a6b"]
    widths = [5, 7, 8, 9, 11]
    segs = {i: [] for i in range(5)}
    step = L / n
    for i, day in enumerate(days):
        a, _ = _at(pts, cum, i * step + .4)
        b, _ = _at(pts, cum, (i + 1) * step - .4)
        m, _ = _at(pts, cum, (i + .5) * step)
        segs[level(day["contributionCount"])].append(
            f"M{a[0]:.1f} {a[1]:.1f}Q{m[0]:.1f} {m[1]:.1f} {b[0]:.1f} {b[1]:.1f}")
    for lv in range(5):
        if segs[lv]:
            p.append(f'<path d="{"".join(segs[lv])}" stroke="{shades[lv]}" '
                     f'stroke-width="{widths[lv]}" stroke-linecap="butt"/>')

    # month boards, outside the track
    cxm, cym = tx0 + tw / 2, ty0 + th / 2
    last_m = None
    for i, day in enumerate(days):
        mth = int(day["date"][5:7])
        if mth != last_m and day["date"][8:10] <= "07":
            (x, y), (txx, tyy) = _at(pts, cum, i * step)
            nx, ny = -tyy, txx
            if (x - cxm) * nx + (y - cym) * ny < 0:
                nx, ny = -nx, -ny
            lx, ly = x + nx * 24, y + ny * 24
            p.append(f'<path d="M{x + nx * 13:.1f} {y + ny * 13:.1f}L{x + nx * 18:.1f} '
                     f'{y + ny * 18:.1f}" stroke="{INK}" stroke-width="2"/>')
            p.append(text(lx, ly + 3.5, MON[mth - 1].upper(), 9, "m", INK, "middle",
                          ' font-weight="600"'))
        last_m = mth

    # start / finish, and today
    (sx, sy), (stx, sty) = _at(pts, cum, 0)
    ang = math.degrees(math.atan2(sty, stx))
    p.append(f'<g transform="translate({sx:.1f} {sy:.1f}) rotate({ang:.1f})">'
             f'<rect x="-4" y="-13" width="8" height="26" fill="url(#chk)" stroke="{INK}"/></g>')
    p.append(f'<g transform="translate({sx + 50:.1f} {sy + 2:.1f})">'
             f'<rect x="-30" y="-12" width="60" height="18" fill="{RED}"/>'
             + text(0, 1.5, "TODAY", 10, "d", PAPER, "middle") + "</g>")

    # sectors: the four quarters, the best painted red
    q = n // 4 or 1
    sectors = [sum(d_["contributionCount"] for d_ in days[k * q:(k + 1) * q if k < 3 else n])
               for k in range(4)]
    best_k = max(range(4), key=lambda k: sectors[k])
    for k in range(4):
        (x, y), (txx, tyy) = _at(pts, cum, (k + .5) * q * step)
        nx, ny = -tyy, txx
        if (x - cxm) * nx + (y - cym) * ny > 0:
            nx, ny = -nx, -ny
        bx_, by_ = x + nx * 30, y + ny * 30
        fill = RED if k == best_k else INK
        p.append(f'<rect x="{bx_ - 15:.1f}" y="{by_ - 9:.1f}" width="30" height="16" '
                 f'fill="{fill}"/>' + text(bx_, by_ + 3, f"S{k + 1}", 10, "d", PAPER, "middle"))

    # the kart going round
    p.append(f'<g class="kart"><rect x="-9" y="-5" width="18" height="10" rx="3" fill="{RED}" '
             f'stroke="{PAPER}" stroke-width="1.5"/><rect x="1" y="-3.5" width="4" height="7" '
             f'fill="{INK}"/></g>')

    # side column
    cx = 626
    p.append(f'<path d="M{cx - 14} 20V{H - 20}" stroke="{INK}" stroke-width="2"/>')
    p.append(text(cx, 62, "TOTAL LAPS", 9, "m", GREY, extra=' font-weight="600" letter-spacing="1.6"'))
    p.append(f'<g transform="translate({cx} 108) skewX(-10)">'
             + text(4, 4, f"{s['total']:,}", 50, "d", RED)
             + outlined(0, 0, f"{s['total']:,}", 50, INK, PAPER, 3) + "</g>")
    p.append(text(cx, 136, "SECTORS", 9, "m", GREY, extra=' font-weight="600" letter-spacing="1.6"'))
    top = max(sectors) or 1
    for k, v in enumerate(sectors):
        y = 152 + k * 26
        p.append(text(cx, y + 9, f"S{k + 1}", 12, "d", RED if k == best_k else INK))
        bw = 150 * v / top
        p.append(f'<rect x="{cx + 30}" y="{y}" width="150" height="11" fill="url(#tone)" '
                 f'stroke="{INK}"/><rect x="{cx + 30}" y="{y}" width="{bw:.1f}" height="11" '
                 f'fill="{RED if k == best_k else INK}"/>')
        p.append(text(W - 22, y + 10, f"{v}", 11, "m", INK, "end", ' font-weight="600"'))
    p.append(text(cx, 268, "LAP RECORD", 9, "m", GREY, extra=' font-weight="600" letter-spacing="1.6"'))
    lg = s["longest"]
    rec = (f"{lg['length']} DAYS  {pretty(lg['start'])} - {pretty(lg['end'])}"
           if lg["length"] else "-")
    p.append(text(cx, 288, rec, 15, "d", INK))
    # legend
    lx = cx
    p.append(text(lx, 322, "QUIET", 8, "m", GREY, extra=' letter-spacing="1.2"'))
    for i, col in enumerate(shades):
        p.append(f'<rect x="{lx + 38 + i * 20}" y="313" width="16" height="11" fill="{col}" '
                 f'stroke="{INK}"/>')
    p.append(text(lx + 38 + 5 * 20 + 6, 322, "FLAT OUT", 8, "m", RED,
                  extra=' letter-spacing="1.2" font-weight="600"'))
    p.append("</svg>")
    return "".join(p)


# ================================================================ season

POS_FILL = {1: "url(#mt-gold)", 2: "url(#mt-silver)", 3: "url(#mt-bronze)"}


def season(s, g):
    H = 262
    rounds = g["rounds"]
    p = [doc(W, H, title=f"Championship: {g['points']} points, {g['wins']} wins, "
             f"{g['podiums']} podiums")]
    p.append(page(W, H))
    t, tw = jp_tag(24, 36, JP["season"], 13)
    p.append(t + f'<g transform="translate({24 + tw + 12} 37) skewX(-10)">'
             + text(0, 0, "THE CHAMPIONSHIP", 19, "d", INK) + "</g>")
    p.append(text(W - 24, 34, f"EACH MONTH A ROUND  /  FINISH VS. SEASON AVG "
                  f"({g['avg']:.0f}/MO)", 9, "m", GREY, "end",
                  ' font-weight="600" letter-spacing="1.2"'))
    n = len(rounds) or 1
    gap = 6
    cw = (W - 48 - gap * (n - 1)) / n
    for i, r in enumerate(rounds):
        x = 24 + i * (cw + gap)
        y = 52
        p.append(f'<g class="rise" style="animation-delay:{.05 * i:.2f}s">')
        p.append(panel(x, y, cw, 136, PAPER, 2))
        p.append(f'<rect x="{x}" y="{y}" width="{cw:.1f}" height="20" fill="{INK}"/>')
        p.append(text(x + 6, y + 14, f"R{i + 1:02d}", 9, "m", PAPER, extra=' font-weight="600"'))
        p.append(text(x + cw - 6, y + 14.5, r["month"].upper(), 10, "d", PAPER, "end"))
        if r["pos"] is None:
            p.append(f'<rect x="{x + 5}" y="{y + 28}" width="{cw - 10:.1f}" height="46" '
                     f'fill="url(#hatch)" stroke="{INK}" stroke-width="1.5"/>')
            p.append(outlined(x + cw / 2, y + 60, "DNF", 20, INK, PAPER, 4, "middle"))
        else:
            fill = POS_FILL.get(r["pos"], PAPER)
            p.append(f'<rect x="{x + 5}" y="{y + 28}" width="{cw - 10:.1f}" height="46" '
                     f'fill="{fill}" stroke="{INK}" stroke-width="1.5"/>')
            p.append(text(x + cw / 2, y + 63, f"P{r['pos']}", 28, "d",
                          RED if r["pos"] == 1 else INK, "middle"))
        p.append(text(x + cw / 2, y + 96, f"{r['count']}", 15, "d", INK, "middle"))
        p.append(text(x + cw / 2, y + 108, "CTRB", 7.5, "m", GREY, "middle",
                      ' letter-spacing="1.2"'))
        p.append(text(x + cw / 2, y + 127, f"+{r['pts']}", 11, "m",
                      RED if r["pts"] >= 15 else INK, "middle", ' font-weight="600"'))
        if r["fastest"]:
            p.append(f'<circle cx="{x + cw - 8:.1f}" cy="{y + 30}" r="9" fill="{RED}" '
                     f'stroke="{PAPER}" stroke-width="1.5"/>'
                     + text(x + cw - 8, y + 33, "FL", 7.5, "d", PAPER, "middle"))
        p.append("</g>")

    # standings bar
    y = 202
    p.append(f'<rect x="24" y="{y}" width="{W - 48}" height="42" fill="{INK}"/>')
    p.append(f'<g transform="translate(40 {y + 31}) skewX(-10)">'
             + text(0, 0, f"{g['points']}", 26, "d", RED) + "</g>")
    p.append(text(44 + disp_width(str(g["points"]), 26) + 10, y + 27, "PTS", 11, "m", PAPER,
                  extra=' font-weight="600" letter-spacing="1.5"'))
    best = max(rounds, key=lambda r: r["count"]) if rounds else None
    stats = [("WINS", g["wins"]), ("PODIUMS", g["podiums"]), ("DNF", g["dnfs"]),
             ("BEST ROUND", best["month"].upper() if best else "-")]
    x = 220
    for k, v in stats:
        p.append(text(x, y + 17, k, 8.5, "m", SOFT, extra=' letter-spacing="1.5"'))
        p.append(text(x, y + 35, str(v), 15, "d", PAPER))
        x += 118
    p.append(text(W - 36, y + 27, "FL = FASTEST LAP, +1", 8.5, "m", SOFT, "end",
                  ' letter-spacing="1.2"'))
    p.append("</svg>")
    return "".join(p)


# ================================================================ cabinet

def roman(n):
    out = ""
    for v, r in [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"),
                 (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]:
        while n >= v:
            out, n = out + r, n - v
    return out


def burst(cx, cy, r0, r1, n=28, seed=1):
    """Thin rays behind a top-tier trophy."""
    rr = rng(seed)
    out = []
    for k in range(n):
        a = 2 * math.pi * k / n + rr.uniform(-.05, .05)
        w = rr.uniform(.012, .03)
        x0, y0 = cx + r0 * math.cos(a), cy + r0 * math.sin(a)
        xa, ya = cx + r1 * math.cos(a - w), cy + r1 * math.sin(a - w)
        xb, yb = cx + r1 * math.cos(a + w), cy + r1 * math.sin(a + w)
        out.append(f"M{x0:.1f} {y0:.1f}L{xa:.1f} {ya:.1f}L{xb:.1f} {yb:.1f}Z")
    return f'<path d="{"".join(out)}" fill="{INK}"/>'


def cabinet(s, g):
    H = 440
    p = [doc(W, H, title=f"Trophy cabinet; license class {g['cls']}")]
    p.append(page(W, H))
    t, tw = jp_tag(24, 36, JP["cabinet"], 13)
    p.append(t + f'<g transform="translate({24 + tw + 12} 37) skewX(-10)">'
             + text(0, 0, "TROPHY CABINET", 19, "d", INK) + "</g>")

    # license class, top right
    nxt = g["next_cls"]
    lx = W - 300
    p.append(text(lx, 30, "LICENSE CLASS", 8.5, "m", GREY, extra=' letter-spacing="1.6" font-weight="600"'))
    p.append(f'<rect x="{W - 76}" y="14" width="52" height="40" fill="{RED}" stroke="{INK}" '
             f'stroke-width="2"/>' + outlined(W - 50, 46, g["cls"], 34, PAPER, INK, 3, "middle"))
    if nxt:
        prev = next(v for c, v in [("D", 0), ("C", 5), ("B", 9), ("A", 13), ("S", 18)]
                    if c == g["cls"])
        frac = (g["score"] - prev) / (nxt[1] - prev)
        p.append(f'<rect x="{lx}" y="38" width="190" height="10" fill="url(#tone)" '
                 f'stroke="{INK}"/><rect x="{lx}" y="38" width="{190 * frac:.1f}" height="10" '
                 f'fill="{INK}"/>')
        p.append(text(lx, 62, f"{g['score']} / {nxt[1]} CUP PTS TO {nxt[0]}-CLASS", 8.5, "m",
                      INK, extra=' font-weight="600" letter-spacing="1.1"'))
    else:
        p.append(text(lx, 48, "TOP CLASS. NOTHING LEFT BUT RECORDS.", 9, "m", INK,
                      extra=' font-weight="600"'))

    cups = g["cups"]
    n = len(cups)
    cw = (W - 48) / n
    shelf = 282
    year = roman(date.today().year)
    p.append(trophies.defs())
    # the case: dark back wall with a lit niche per trophy
    p.append(f'<rect x="20" y="78" width="{W - 40}" height="{shelf - 78}" fill="{INK}"/>')
    for i, c in enumerate(cups):
        cx = 24 + cw * (i + .5)
        nx = cx - cw / 2 + 6
        p.append(f'<path d="M{nx:.1f} {shelf}V{104}Q{cx:.1f} {80} {nx + cw - 12:.1f} {104}'
                 f'V{shelf}Z" fill="{PAPER}" stroke="{PAPER}" stroke-width="1"/>')
        p.append(f'<path d="M{nx:.1f} {shelf}V{104}Q{cx:.1f} {80} {nx + cw - 12:.1f} {104}'
                 f'V{shelf}Z" fill="url(#tone)" opacity=".35"/>')
        if c["tier"] >= 3:
            p.append(f'<clipPath id="nc{i}"><path d="M{nx:.1f} {shelf}V{104}Q{cx:.1f} {80} '
                     f'{nx + cw - 12:.1f} {104}V{shelf}Z"/></clipPath>')
            p.append(f'<g clip-path="url(#nc{i})" opacity=".5">'
                     f'{burst(cx, shelf - 110, 40, 190, 34, seed=i + 5)}</g>')
        p.append(f'<ellipse cx="{cx:.1f}" cy="{shelf - 1}" rx="{cw * .38:.1f}" ry="7" '
                 f'fill="{INK}" opacity=".22"/>')
    p.append(f'<rect x="20" y="{shelf}" width="{W - 40}" height="10" fill="{INK}"/>')
    p.append(f'<path d="M22 {shelf + 2.5}H{W - 22}" stroke="{PAPER}" stroke-width="1"/>')
    p.append(f'<rect x="20" y="{shelf + 10}" width="{W - 40}" height="8" fill="url(#hatch)"/>')
    for i, c in enumerate(cups):
        cx = 24 + cw * (i + .5)
        p.append(f'<g class="rise" style="animation-delay:{.1 + i * .08:.2f}s">')
        art, top = trophies.draw(c["name"], c["metal"], year)
        p.append(f'<g transform="translate({cx:.1f} {shelf})">{art}</g>')
        if c["metal"] is None:
            p.append(text(cx, shelf + top / 2 - 4, "?", 26, "d", GREY, "middle"))
        if c["tier"] >= 3:
            p.append(f'<g style="animation:blink 1.8s infinite">'
                     f'{trophies.sparkle(cx + 26, shelf + top + 18, 1.1)}'
                     f'{trophies.sparkle(cx - 30, shelf + top + 52, .7)}</g>')
        p.append(text(cx, shelf + 42, c["name"], 14, "d", INK, "middle"))
        p.append(text(cx, shelf + 56, c["what"].upper(), 7.5, "m", GREY, "middle",
                      ' letter-spacing="1"'))
        p.append(text(cx, shelf + 80, f"{c['value']:,}", 20, "d",
                      RED if c["tier"] >= 3 else INK, "middle"))
        tier = (c["metal"] or "unranked").upper()
        p.append(text(cx, shelf + 96, tier, 9, "m", INK, "middle",
                      ' font-weight="600" letter-spacing="1.6"'))
        pips = "".join(
            f'<rect x="{cx - 26 + k * 14:.1f}" y="{shelf + 103}" width="10" height="5" '
            f'fill="{INK if k < c["tier"] else "none"}" stroke="{INK}"/>' for k in range(4))
        p.append(pips)
        if c["next"]:
            gap_ = c["next"] - c["value"]
            p.append(text(cx, shelf + 124, f"{gap_:,} TO {c['next_metal'].upper()}", 8, "m",
                          RED if gap_ <= max(2, c["next"] * .05) else GREY, "middle",
                          ' letter-spacing="1" font-weight="600"'))
        else:
            p.append(text(cx, shelf + 124, "MAXED", 8, "m", RED, "middle",
                          ' letter-spacing="1" font-weight="600"'))
        p.append("</g>")
    p.append("</svg>")
    return "".join(p)


# ================================================================ projects

# Every public, non-fork repo becomes a card, straight from the GitHub API.
# HIDE drops repos that are not projects; ABOUT fills in or corrects a
# description when the repo's own is missing or doesn't say what it does
# (written from each repo's README). Fix one on GitHub and delete it here.
HIDE = {"KVLNK12305", "EeffoC"}
ABOUT = {
    "Akira": "Gateway for non-human identities in machine-to-machine payment traffic: "
             "encrypted credential lifecycle, Rust-based attestation, and real-time "
             "anomaly detection that quarantines a credential when it drifts.",
    "Everust": "Flight recorder for Rust services. Keeps a rolling in-memory buffer of runtime "
               "events, snapshots it on an executor stall or lock contention, and replays it "
               "in a visual post-mortem workbench.",
    "GhostShell": "Silent defensive daemon for Linux hosts. Watches sockets, process lineage "
                  "and auth logs, kills what crosses the line, and exports encrypted threat logs.",
    "K.A.I.R.O": "A brutalist life OS built on a 168-hour week: a time ledger, the cost of "
                 "delay, deep-work telemetry and expenses logged in the background. "
                 "Flutter, Isar, Riverpod.",
    "Kiseki-ko": "My portfolio, live on Vercel.",
    "SwapCache": "Adaptive cache that switches between LRU and LFU eviction from live "
                 "hit-rate analysis, with write-through memory.",
    "F1_Case_Study": "The evolution of Formula 1 in data: safety systems, hidden aero tricks, "
                     "driver aggression, team spending and tyre strategy, in one notebook.",
}
EXTRA_LANGS = {"F1_Case_Study": ["Jupyter Notebook", "Python"]}
CARD_W, CARD_H = 440, 250


def slug(name):
    return "".join(c if c.isalnum() else "-" for c in name.lower()).strip("-")


def projects(s):
    """The repos to show, most starred first, then most recently pushed."""
    out = []
    for r in s.get("repos", []):
        if r["name"] in HIDE:
            continue
        r = dict(r)
        r["about"] = ABOUT.get(r["name"]) or r.get("desc") or ""
        r["langs"] = r.get("langs") or EXTRA_LANGS.get(r["name"], [])
        out.append(r)
    out.sort(key=lambda r: r["name"])
    out.sort(key=lambda r: r["pushed"], reverse=True)
    out.sort(key=lambda r: -r["stars"])          # stable: stars, then recency
    return out


def chip(x, y, label, key, size=10.5, h=24, fill=PAPER):
    iw = size + 6 if has_icon(key) else 0
    w = 10 + iw + mono_width(label.upper(), size) + 10
    s = (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h}" fill="{fill}" '
         f'stroke="{INK}" stroke-width="1.8"/>'
         f'<rect x="{x + 2:.1f}" y="{y + h:.1f}" width="{w:.1f}" height="3" fill="{INK}"/>')
    if iw:
        s += icon(key, x + 9, y + (h - size - 2) / 2, size + 2)
    s += text(x + 10 + iw, y + h / 2 + size * .36, label.upper(), size, "m", INK,
              extra=' font-weight="600"')
    return s, w + 2


def lang_key(name):
    return LANG_ICON.get(name.lower(), "")


def project_card(rank, r, today):
    """One repo in its own panel: name bar, live stars and forks, what it
    does, its stack as logos, and when it last moved."""
    Wc, H = CARD_W, CARD_H
    name = r["name"].replace("_", " ")
    pushed = r["pushed"][:10]
    age = (date.fromisoformat(today) - date.fromisoformat(pushed)).days if today else 0
    status = "ACTIVE" if age <= 30 else "PARKED"
    p = [doc(Wc, H, title=f"{name}: {r['about']} {r['stars']} stars.")]
    p.append(page(Wc, H, 3))
    # tone in the corner, for the panel feel
    p.append(f'<path d="M{Wc - 150} {H - 3}L{Wc - 3} {H - 120}V{H - 3}Z" fill="url(#tone)" '
             'opacity=".45"/>')
    # name bar
    p.append(f'<rect x="3" y="3" width="{Wc - 6}" height="52" fill="{INK}"/>')
    p.append(f'<rect x="14" y="14" width="40" height="30" fill="{RED}"/>'
             + text(34, 27, "NO.", 7.5, "m", PAPER, "middle", ' font-weight="600" letter-spacing="1"')
             + text(34, 40.5, f"{rank:02d}", 13, "d", PAPER, "middle"))
    # stars and forks, live
    st = f"{r['stars']}"
    fk = f"{r['forks']}"
    sw_ = disp_width(st, 15) + 30
    fw_ = disp_width(fk, 15) + 30
    sx = Wc - 14 - sw_
    fx = sx - 6 - fw_
    p.append(f'<rect x="{sx:.0f}" y="15" width="{sw_:.0f}" height="28" fill="{PAPER}"/>'
             + icon("star", sx + 6, 21, 16, RED) + text(sx + sw_ - 7, 35, st, 15, "d", INK, "end"))
    p.append(f'<rect x="{fx:.0f}" y="15" width="{fw_:.0f}" height="28" fill="none" '
             f'stroke="{PAPER}" stroke-width="1.5"/>'
             + f'<path transform="translate({fx + 7:.0f} 21) scale(.66)" d="M5 3a2 2 0 1 0 0 4a2 2 0 1 0 0-4M19 3a2 2 0 1 0 0 4a2 2 0 1 0 0-4M12 17a2 2 0 1 0 0 4a2 2 0 1 0 0-4M5 7v2a3 3 0 0 0 3 3h8a3 3 0 0 0 3-3V7M12 12v5" '
               f'stroke="{PAPER}" stroke-width="2.2" fill="none"/>'
             + text(fx + fw_ - 7, 35, fk, 15, "d", PAPER, "end"))
    nmax = fx - 66 - 10
    p.append(text(64, 38, name.upper(), fit(name.upper(), nmax, 22, 12), "d", PAPER))
    # what it does
    lines = wrap(r["about"], 64)[:5]
    for i, ln in enumerate(lines):
        p.append(text(18, 80 + i * 16, ln, 10.5, "m", INK))
    # stack, as logos
    y = 168
    p.append(text(18, y - 6, "STACK", 7.5, "m", GREY, extra=' font-weight="600" letter-spacing="1.6"'))
    x = 18
    for ln in r["langs"][:4]:
        label = "JUPYTER" if ln == "Jupyter Notebook" else ln
        c, w = chip(x, y, label, lang_key(ln), 9.5, 22)
        if x + w > Wc - 18:
            break
        p.append(c)
        x += w + 7
    # footer: when it last moved, live demo, status
    fy = H - 44
    p.append(f'<path d="M14 {fy}H{Wc - 14}" stroke="{INK}" stroke-width="1.5" stroke-dasharray="3 3"/>')
    p.append(text(18, fy + 24, f"LAST PUSH {(pretty(pushed) + " " + pushed[:4]).upper()}", 9, "m", INK,
                  extra=' font-weight="600" letter-spacing="1.2"'))
    if r.get("home"):
        dom = r["home"].split("//")[-1].strip("/")
        lx = 18 + mono_width(f"LAST PUSH {(pretty(pushed) + " " + pushed[:4]).upper()}", 9) + 12 * 1.2 + 16
        c, w = chip(lx, fy + 9, "LIVE " + dom.split(".")[0][:18], "vercel" if "vercel" in dom else "",
                    8.5, 20)
        if lx + w < Wc - 120:
            p.append(c)
    p.append(stamp(Wc - 64, fy + 20, status, RED if status == "ACTIVE" else GREY, 12, -6))
    p.append("</svg>")
    return "".join(p)


def projects_markdown(s):
    """The README block for the cards: two to a row, each linked to its repo."""
    rows = []
    ps = projects(s)
    for i in range(0, len(ps), 2):
        cells = []
        for r in ps[i:i + 2]:
            alt = f"{r['name']}: {r['about']}".replace('"', "'")
            cells.append(f'    <td width="50%" valign="top"><a href="https://github.com/'
                         f'{s.get("login", "KVLNK12305")}/{r["name"]}"><img src="./projects/'
                         f'{slug(r["name"])}.svg" width="100%" alt="{alt}"/></a></td>')
        rows.append("  <tr>\n" + "\n".join(cells) + "\n  </tr>")
    return '<table border="0" width="100%">\n' + "\n".join(rows) + "\n</table>"


# ================================================================ link buttons

LINKS = [
    ("linkedin", "LinkedIn", "linkedin"),
    ("leetcode", "LeetCode", "leetcode"),
    ("email", "Email", "gmail"),
]


def link_button(label, key):
    w = 26 + 22 + mono_width(label.upper(), 11) + 1.4 * len(label) + 16
    H = 44
    p = [doc(int(w) + 6, H + 4, title=label)]
    p.append(f'<rect x="5" y="5" width="{w:.0f}" height="{H - 4}" fill="{INK}"/>'
             f'<rect x="1.5" y="1.5" width="{w:.0f}" height="{H - 4}" fill="{PAPER}" '
             f'stroke="{INK}" stroke-width="2.6"/>')
    p.append(f'<rect x="1.5" y="1.5" width="40" height="{H - 4}" fill="{INK}"/>')
    p.append(icon(key, 11.5, 11.5, 20, PAPER))
    p.append(text(52, 27.5, label.upper(), 11, "m", INK,
                  extra=' font-weight="600" letter-spacing="1.4"'))
    p.append("</svg>")
    return "".join(p)


# ================================================================ parts

PARTS = [
    ("ENGINE", JP["p1"], "systems & security",
     [("Rust", "rust"), ("C", "c"), ("C++", "cplusplus"), ("Linux", "linux"), ("gdb", "gdb")]),
    ("CHASSIS", JP["p2"], "cloud & forensics",
     [("Go", "go"), ("Python", "python"), ("AWS", "aws"), ("Azure", "azure"),
      ("Docker", "docker")]),
    ("ECU", JP["p3"], "protocols & tooling",
     [("Bluetooth RFCOMM", "bluetooth"), ("Wireshark", "wireshark"), ("Textual", "textual")]),
    ("BODYWORK", JP["p4"], "web & mobile",
     [("TypeScript", "typescript"), ("Bun", "bun"), ("React", "react"), ("Dart", "dart"),
      ("Flutter", "flutter")]),
]


def parts():
    RH = 60
    H = 64 + len(PARTS) * RH + 8
    p = [doc(W, H, title="Tuning sheet: " + "; ".join(
        f"{d}: {', '.join(n for n, _ in c)}" for _, _, d, c in PARTS))]
    p.append(page(W, H))
    p.append(text(24, 34, "TUNING SHEET", 18, "d", INK))
    p.append(text(W - 24, 32, "PARTS FITTED TO EVERY MACHINE IN THE GARAGE", 9, "m", GREY,
                  "end", ' font-weight="600" letter-spacing="1.3"'))
    p.append(f'<path d="M24 46H{W - 24}" stroke="{INK}" stroke-width="2"/>')
    for i, (part, jp, desc, chips) in enumerate(PARTS):
        y = 62 + i * RH
        if i:
            p.append(f'<path d="M24 {y - 7}H{W - 24}" stroke="{SOFT}" stroke-dasharray="3 3"/>')
        t, tw = jp_tag(24, y + 19, jp, 14)
        p.append(t)
        p.append(f'<g transform="translate({24 + tw + 10} {y + 20}) skewX(-10)">'
                 + text(0, 0, part, 18, "d", INK) + "</g>")
        p.append(text(24 + tw + 12, y + 37, desc.upper(), 8.5, "m", GREY,
                      extra=' letter-spacing="1.3"'))
        x = 246
        for k, (label, key) in enumerate(chips):
            c, w = chip(x, y + 4, label, key, 11, 30)
            p.append(f'<g class="rise" style="animation-delay:{.08 * (i * 5 + k):.2f}s">{c}</g>')
            x += w + 9
    p.append("</svg>")
    return "".join(p)


def dyno(s):
    """Languages by bytes, as a dyno power curve: one bar per language."""
    langs = s["by_size"][:6]
    total = sum(v for _, v in s["by_size"]) or 1
    H = 70 + len(langs) * 30
    p = [doc(W, H, title="Languages by bytes: " + ", ".join(
        f"{n} {v / total * 100:.0f}%" for n, v in langs))]
    p.append(page(W, H))
    p.append(text(24, 34, "DYNO RUN", 18, "d", INK))
    p.append(text(W - 24, 32, "LANGUAGES BY BYTES ACROSS PUBLIC REPOS", 9, "m", GREY, "end",
                  ' font-weight="600" letter-spacing="1.3"'))
    p.append(f'<path d="M24 46H{W - 24}" stroke="{INK}" stroke-width="2"/>')
    top = max((v for _, v in langs), default=1) or 1
    bx, bw = 210, W - 210 - 90
    for i, (name, v) in enumerate(langs):
        y = 62 + i * 30
        key = LANG_ICON.get(name.lower(), "")
        p.append(icon(key, 24, y, 18))
        p.append(text(52, y + 14, name.upper(), 14, "d", INK))
        frac = v / top
        p.append(f'<rect x="{bx}" y="{y + 2}" width="{bw}" height="16" fill="url(#tone)" '
                 f'stroke="{INK}" stroke-width="1.5"/>')
        p.append(f'<rect x="{bx}" y="{y + 2}" width="{bw * frac:.1f}" height="16" '
                 f'fill="{RED if i == 0 else INK}" class="grow" '
                 f'style="animation-delay:{.1 * i:.1f}s"/>')
        p.append(text(W - 24, y + 15, f"{v / total * 100:.0f}%", 16, "d",
                      RED if i == 0 else INK, "end"))
    p[0] = p[0].replace("</style>", "@keyframes grow{from{transform:scaleX(0)}}"
                        ".grow{transform-box:fill-box;transform-origin:left;"
                        "animation:grow .9s cubic-bezier(.2,.8,.2,1) both}</style>", 1)
    p.append("</svg>")
    return "".join(p)


# ================================================================ chapters, teaser

CHAPTERS = {
    "1": ("THE PROTAGONIST", JP["ch1"], "WHO IS BEHIND THE WHEEL"),
    "2": ("THE MACHINES", JP["ch2"], "EVERY PUBLIC BUILD, LIVE FROM GITHUB"),
    "3": ("TUNING", JP["ch3"], "WHAT THE BUILDS RUN ON"),
    "4": ("THE SEASON", JP["ch4"], "LIVE FROM THE GITHUB API, DAILY"),
}


def chapter(n):
    title_, jp, sub = CHAPTERS[n]
    H = 58
    p = [doc(W, H, title=f"Chapter {n}: {title_.title()}")]
    p.append(f'<rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" fill="{PAPER}" '
             f'stroke="{INK}" stroke-width="3"/>')
    p.append(f'<path d="M1.5 1.5H150L134 56.5H1.5Z" fill="{INK}"/>')
    p.append(text(20, 25, "CHAPTER", 9, "m", SOFT, extra=' letter-spacing="2.5" font-weight="600"'))
    p.append(f'<g transform="translate(20 48) skewX(-10)">'
             + text(0, 0, f"0{n}", 24, "d", RED) + "</g>")
    p.append(f'<g transform="translate(160 40) skewX(-10)">'
             + text(3, 3, title_, 26, "d", RED) + outlined(0, 0, title_, 26, INK, PAPER, 3)
             + "</g>")
    end = 160 + disp_width(title_, 26) + 22
    t, tw = jp_tag(end, 36, jp, 13)
    p.append(t)
    sub_w = mono_width(sub, 9.5) + 1.3 * len(sub)
    strip = W - 18 - sub_w - 16 - (end + tw + 16)
    if strip > 20:
        p.append(f'<rect x="{end + tw + 16:.0f}" y="16" width="{strip:.0f}" '
                 f'height="26" fill="url(#tone)"/>')
    p.append(text(W - 18, 34, sub, 9.5, "m", INK, "end", ' font-weight="600" letter-spacing="1.3"'))
    p.append("</svg>")
    return "".join(p)


def teaser(s, g):
    H = 150
    cur = s["current"]["length"]
    if cur:
        line = f"DAY {cur + 1} OF THE STREAK. THE RECORD IS {s['longest']['length']}."
        hook = "WILL THE STREAK HOLD?"
    else:
        line = "THE STREAK IS DOWN. THE GARAGE LIGHTS ARE STILL ON."
        hook = "A COMEBACK, NEXT TIME."
    p = [doc(W, H, title=f"Next episode: {hook.capitalize()}")]
    p.append(page(W, H))
    p.append(focus_lines(W / 2, H / 2, W, H, n=110, inner=.5, seed=8))
    p.append(f'<rect x="150" y="26" width="{W - 300}" height="{H - 52}" fill="{PAPER}" '
             f'stroke="{INK}" stroke-width="3"/>')
    p.append(outlined(W / 2, 64, JP["ch5"], 28, INK, PAPER, 4, "middle"))
    p.append(text(W / 2, 92, hook, 20, "d", RED, "middle"))
    p.append(text(W / 2, 112, line, 10, "m", INK, "middle",
                  ' font-weight="600" letter-spacing="1.3"'))
    cap = "REDRAWN EVERY MORNING BY A GITHUB ACTION"
    cw_ = mono_width(cap, 8) + 1.2 * len(cap) + 14
    p.append(f'<rect x="{W - 12 - cw_:.0f}" y="{H - 24}" width="{cw_:.0f}" height="15" fill="{INK}"/>')
    p.append(text(W - 19, H - 13, cap, 8, "m", PAPER, "end", ' letter-spacing="1.2"'))
    p.append("</svg>")
    return "".join(p)


def everything(s, g):
    files = {
        "hero.svg": hero(s, g),
        "license.svg": license_card(s, g),
        "circuit.svg": circuit(s, g),
        "season.svg": season(s, g),
        "cabinet.svg": cabinet(s, g),
        "parts.svg": parts(),
        "dyno.svg": dyno(s),
        "next.svg": teaser(s, g),
    }
    for n in CHAPTERS:
        files[f"ch-{n}.svg"] = chapter(n)
    today = g.get("today") or ""
    for rank, r in enumerate(projects(s), 1):
        files[f"projects/{slug(r['name'])}.svg"] = project_card(rank, r, today)
    for key, label, logo in LINKS:
        files[f"links/{key}.svg"] = link_button(label, logo)
    return files

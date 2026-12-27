"""Six podium trophies, one per cup, drawn like a stencil illustration:
polished metal under hard ink shadows and sharp white cuts.

Most of them are turned on a lathe: a profile of (y, radius) pairs is spun
into a silhouette, and the shading bands follow the radius down the piece,
so the reflections bend over the bowls and necks the way chrome does.
Every trophy stands with its base at y=0 and rises into negative y.

    draw(kind, metal, year)  ->  svg <g> string
    metal None draws the locked slot: a dashed ghost of the same shape.
"""
import math
from bisect import bisect_left

from ink import INK, PAPER, GREY, RED, METAL, text

E = 0.17          # how round a horizontal circle looks from just above
WHITE = "#ffffff"


def defs():
    """Horizontal chrome ramps and the engraving patterns."""
    out = ["<defs>"]
    for k, (hi, mid, lo) in METAL.items():
        out.append(
            f'<linearGradient id="ch-{k}" x1="0" y1="0" x2="1" y2="0">'
            f'<stop offset="0" stop-color="{lo}"/><stop offset=".14" stop-color="{mid}"/>'
            f'<stop offset=".3" stop-color="{hi}"/><stop offset=".5" stop-color="{mid}"/>'
            f'<stop offset=".78" stop-color="{lo}"/><stop offset="1" stop-color="{mid}"/>'
            "</linearGradient>")
        out.append(
            f'<radialGradient id="gl-{k}" cx=".36" cy=".32" r=".75">'
            f'<stop offset="0" stop-color="{hi}"/><stop offset=".45" stop-color="{mid}"/>'
            f'<stop offset="1" stop-color="{lo}"/></radialGradient>')
    out.append(
        # fish-scale mesh, like a grille insert
        '<pattern id="scale" width="7" height="4.6" patternUnits="userSpaceOnUse">'
        f'<path d="M0 4.6Q3.5 0 7 4.6M-3.5 2.3Q0 -2.3 3.5 2.3M3.5 2.3Q7 -2.3 10.5 2.3" '
        f'stroke="{INK}" stroke-width=".9" fill="none"/></pattern>'
        # knurling
        '<pattern id="knurl" width="4" height="4" patternUnits="userSpaceOnUse">'
        f'<path d="M0 0L4 4M4 0L0 4" stroke="{INK}" stroke-width=".7"/></pattern>'
        # fine engine-turned lines
        '<pattern id="turn" width="3" height="3" patternUnits="userSpaceOnUse" '
        f'patternTransform="rotate(-24)"><path d="M0 0V3" stroke="{INK}" '
        'stroke-width=".6"/></pattern>'
        "</defs>")
    return "".join(out)


# ------------------------------------------------------------------ geometry

def smooth(pts, n=6):
    """Catmull-Rom through (y, r) control points."""
    if len(pts) < 3:
        return list(pts)
    p = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1], p[i], p[i + 1], p[i + 2]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(
                .5 * (2 * b[j] + (-a[j] + c[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t2
                      + (-a[j] + 3 * b[j] - 3 * c[j] + d[j]) * t3) for j in (0, 1)))
    out.append(pts[-1])
    return out


def profile(*parts):
    """Join smoothed parts; the joins stay sharp, like a turned shoulder."""
    out = []
    for part in parts:
        pts = smooth(part) if len(part) > 2 else list(part)
        if out and abs(out[-1][0] - pts[0][0]) < 1e-6 and abs(out[-1][1] - pts[0][1]) < 1e-6:
            pts = pts[1:]
        out += pts
    return out


def radius_at(prof, y):
    ys = [p[0] for p in prof]
    i = bisect_left(ys, y)
    if i <= 0:
        return prof[0][1]
    if i >= len(prof):
        return prof[-1][1]
    (y0, r0), (y1, r1) = prof[i - 1], prof[i]
    return r0 if y1 == y0 else r0 + (r1 - r0) * (y - y0) / (y1 - y0)


def poly(pts):
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z"


def band(prof, f0, f1, ya=None, yb=None):
    """The strip between fractions f0 and f1 of the radius, as a path."""
    seg = [(y, r) for y, r in prof if (ya is None or y >= ya) and (yb is None or y <= yb)]
    if ya is not None:
        seg.insert(0, (ya, radius_at(prof, ya)))
    if yb is not None:
        seg.append((yb, radius_at(prof, yb)))
    left = [(r * f0, y) for y, r in seg]
    right = [(r * f1, y) for y, r in reversed(seg)]
    return poly(left + right)


def silhouette(prof, ya=None, yb=None):
    return band(prof, -1, 1, ya, yb)


# -------------------------------------------------------------- the lathe

def lathe(prof, metal, ghost=False, mouth=False, rings=(), engrave=(), flutes=(),
          dark=False):
    """A turned piece. rings: y values with a lip; engrave: (ya, yb, pattern);
    flutes: (ya, yb, n) gadroons running down the piece."""
    out = []
    sil = silhouette(prof)
    if ghost:
        out.append(f'<path d="{sil}" stroke="{GREY}" stroke-width="1.6" '
                   'stroke-dasharray="4 3" fill="none"/>')
        if mouth:
            y0, r0 = prof[0]
            out.append(f'<ellipse cx="0" cy="{y0:.1f}" rx="{r0:.1f}" ry="{r0 * E:.1f}" '
                       f'stroke="{GREY}" stroke-width="1.6" stroke-dasharray="4 3"/>')
        return "".join(out)

    fill = INK if dark else f"url(#ch-{metal})"
    out.append(f'<path d="{sil}" fill="{fill}"/>')

    for ya, yb, pat in engrave:
        out.append(f'<path d="{silhouette(prof, ya, yb)}" fill="url(#{pat})" opacity=".85"/>')
    for ya, yb, n in flutes:
        ys = [ya + (yb - ya) * k / 14 for k in range(15)]
        for k in range(1, n):
            th = -math.pi / 2 + math.pi * k / n
            pts = [(radius_at(prof, y) * math.sin(th), y) for y in ys]
            out.append('<path d="M' + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
                       + f'" stroke="{INK}" stroke-width=".9" fill="none"/>')

    if dark:
        # ebony: only cut highlights
        out.append(f'<path d="{band(prof, -.78, -.66)}" fill="{WHITE}" opacity=".9"/>')
        out.append(f'<path d="{band(prof, .52, .58)}" fill="{GREY}"/>')
    else:
        # core shadow, reflected light, dark rim; white cuts on the lit side
        out.append(f'<path d="{band(prof, .26, .64)}" fill="{INK}"/>')
        out.append(f'<path d="{band(prof, .82, 1)}" fill="{INK}"/>')
        out.append(f'<path d="{band(prof, -.66, -.48)}" fill="{WHITE}"/>')
        out.append(f'<path d="{band(prof, -.36, -.3)}" fill="{WHITE}" opacity=".85"/>')
        out.append(f'<path d="{band(prof, .7, .74)}" fill="{WHITE}" opacity=".55"/>')

    for y in rings:
        r = radius_at(prof, y)
        out.append(f'<path d="M{-r:.1f} {y:.1f}A{r:.1f} {r * E:.1f} 0 0 0 {r:.1f} {y:.1f}" '
                   f'stroke="{INK}" stroke-width="1.4" fill="none"/>')
        out.append(f'<path d="M{-r * .9:.1f} {y + 1.8:.1f}A{r:.1f} {r * E:.1f} 0 0 0 '
                   f'{-r * .2:.1f} {y + r * E + 1.6:.1f}" stroke="{WHITE}" '
                   'stroke-width="1" fill="none"/>')

    if mouth:
        y0, r0 = prof[0]
        ry = r0 * E
        out.append(f'<ellipse cx="0" cy="{y0:.1f}" rx="{r0:.1f}" ry="{ry:.1f}" '
                   f'fill="{fill}" stroke="{INK}" stroke-width="2"/>')
        out.append(f'<ellipse cx="0" cy="{y0 + ry * .25:.1f}" rx="{r0 * .84:.1f}" '
                   f'ry="{ry * .7:.1f}" fill="{INK}"/>')
        out.append(f'<path d="M{-r0 * .7:.1f} {y0 - ry * .55:.1f}A{r0:.1f} {ry:.1f} 0 0 1 '
                   f'{r0 * .1:.1f} {y0 - ry * .98:.1f}" stroke="{WHITE}" stroke-width="1.3" '
                   'fill="none"/>')

    out.append(f'<path d="{sil}" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>')
    return "".join(out)


def tube(d, w, metal, ghost=False):
    """A polished rod along a path: ink jacket, metal body, a hard highlight."""
    if ghost:
        return (f'<path d="{d}" stroke="{GREY}" stroke-width="1.6" stroke-dasharray="4 3" '
                'fill="none"/>')
    return (f'<path d="{d}" stroke="{INK}" stroke-width="{w + 3:.1f}" fill="none" '
            'stroke-linecap="round"/>'
            f'<path d="{d}" stroke="url(#ch-{metal})" stroke-width="{w:.1f}" fill="none" '
            'stroke-linecap="round"/>'
            f'<path d="{d}" stroke="{INK}" stroke-width="{w * .3:.1f}" fill="none" '
            f'stroke-linecap="round" transform="translate({w * .2:.1f} {w * .2:.1f})"/>'
            f'<path d="{d}" stroke="{WHITE}" stroke-width="{max(1, w * .18):.1f}" fill="none" '
            f'stroke-linecap="round" transform="translate({-w * .22:.1f} {-w * .22:.1f})"/>')


def plinth(w, h, label, ghost=False, metal=None):
    """Ebony block with a chrome edge and an engraved plate."""
    x = -w / 2
    if ghost:
        return (f'<rect x="{x:.1f}" y="{-h}" width="{w}" height="{h}" stroke="{GREY}" '
                'stroke-width="1.6" stroke-dasharray="4 3"/>')
    t = h * .26                       # depth of the top face
    out = [
        # top face, in perspective
        f'<path d="M{x:.1f} {-h:.1f}L{x + t:.1f} {-h - t:.1f}H{-x - t:.1f}L{-x:.1f} {-h:.1f}Z" '
        f'fill="{GREY}" stroke="{INK}" stroke-width="2"/>',
        f'<path d="M{x + t + 3:.1f} {-h - t + 1.2:.1f}H{-x - t - 10:.1f}" stroke="{WHITE}" '
        'stroke-width="1"/>',
        # front
        f'<rect x="{x:.1f}" y="{-h}" width="{w}" height="{h}" fill="{INK}" stroke="{INK}" '
        'stroke-width="2"/>',
        f'<path d="M{x + 2:.1f} {-h + 2.5:.1f}H{-x - 2:.1f}" stroke="url(#ch-{metal})" '
        'stroke-width="2"/>',
        f'<path d="M{x + 3:.1f} {-h + 6:.1f}V{-4}" stroke="{WHITE}" stroke-width="1.2"/>',
        f'<path d="M{x + 7:.1f} {-h + 6:.1f}V{-4}" stroke="{WHITE}" stroke-width=".6" '
        'opacity=".6"/>',
    ]
    pw, ph = min(w - 20, 44), h * .46
    py = -h * .5 - ph / 2 + 1.5
    out.append(f'<rect x="{-pw / 2:.1f}" y="{py:.1f}" width="{pw:.1f}" height="{ph:.1f}" '
               f'fill="url(#ch-{metal})" stroke="{PAPER}" stroke-width=".8"/>')
    out.append(f'<rect x="{-pw / 2 + 2:.1f}" y="{py + 2:.1f}" width="{pw - 4:.1f}" '
               f'height="{ph - 4:.1f}" stroke="{INK}" stroke-width=".6"/>')
    out.append(text(0, py + ph / 2 + 2.6, label, 6.2, "m", INK, "middle",
                    ' font-weight="600" letter-spacing=".5"'))
    for sx in (-1, 1):        # rivets
        out.append(f'<circle cx="{sx * (pw / 2 + 4):.1f}" cy="{py + ph / 2:.1f}" r="1.3" '
                   f'fill="{GREY}"/>')
    return "".join(out)


def sparkle(x, y, s=1.0):
    return (f'<path transform="translate({x:.1f} {y:.1f}) scale({s})" '
            'd="M0 -9L1.6 -1.6 9 0 1.6 1.6 0 9 -1.6 1.6 -9 0 -1.6 -1.6Z" '
            f'fill="{WHITE}" stroke="{INK}" stroke-width="1"/>')


# --------------------------------------------------------------- the six

PLINTH_H = 26


def chalice(metal, ghost):
    """ODOMETER: the grand prix cup. Wide lidded bowl, swept handles."""
    b = -PLINTH_H
    prof = profile(
        [(b - 112, 30), (b - 108, 31.5), (b - 104, 30)],                       # lip
        [(b - 104, 30), (b - 90, 29), (b - 72, 25), (b - 60, 17), (b - 54, 9)],  # bowl
        [(b - 54, 9), (b - 52, 4.2), (b - 46, 3.6)],                           # neck
        [(b - 46, 3.6), (b - 43, 7.5), (b - 40, 3.6)],                         # knop
        [(b - 40, 3.6), (b - 22, 3.2), (b - 12, 6), (b - 6, 14), (b - 3, 22)],  # stem, foot
        [(b - 3, 22), (b, 22)])
    lid = profile(
        [(b - 134, 0), (b - 133, 2.6), (b - 130, 3)],                          # finial tip
        [(b - 130, 3), (b - 126, 5.5), (b - 122, 3)],                          # finial ball
        [(b - 122, 3), (b - 118, 9), (b - 114.5, 22), (b - 113, 27)])          # dome
    out = []
    handles = [
        f"M{s * 27} {b - 98}C{s * 52} {b - 104} {s * 56} {b - 74} {s * 40} {b - 66}"
        f"C{s * 32} {b - 62} {s * 22} {b - 64} {s * 16} {b - 58}" for s in (-1, 1)]
    for d in handles:
        out.append(tube(d, 5, metal, ghost))
    out.append(lathe(prof, metal, ghost, mouth=False, rings=(b - 104, b - 86, b - 3),
                     engrave=() if ghost else ((b - 100, b - 88, "knurl"),),
                     flutes=() if ghost else ((b - 76, b - 56, 9),)))
    out.append(lathe(lid, metal, ghost, rings=(b - 122,)))
    return "".join(out), b - 134


def helix(metal, ghost):
    """ENDURANCE: a ribbon wound round a spindle. Every lap is a day kept."""
    b = -PLINTH_H
    base = profile([(b - 22, 4), (b - 16, 12), (b - 8, 18), (b, 19)])
    rod = profile([(b - 140, 0), (b - 139, 2.5), (b - 22, 2.5)])
    top = profile([(b - 152, 0), (b - 150, 4), (b - 145, 6), (b - 140, 4), (b - 138, 0.1)])
    out = [lathe(base, metal, ghost, rings=(b - 8,))]
    if ghost:
        out.append(lathe(rod, metal, True))
        out.append(f'<path d="M-20 {b - 30}L20 {b - 60}L-20 {b - 90}L20 {b - 120}" '
                   f'stroke="{GREY}" stroke-width="1.6" stroke-dasharray="4 3"/>')
        return "".join(out), b - 152
    turns, n, y0, y1 = 2.6, 90, b - 26, b - 136
    ribbon = 11
    segs = []
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        a0, a1 = t0 * turns * 2 * math.pi, t1 * turns * 2 * math.pi
        R0 = 24 - 12 * t0
        R1 = 24 - 12 * t1
        x0, x1 = R0 * math.sin(a0), R1 * math.sin(a1)
        yy0, yy1 = y0 + (y1 - y0) * t0, y0 + (y1 - y0) * t1
        z = math.cos((a0 + a1) / 2)
        lit = math.cos((a0 + a1) / 2 - .6)
        w0 = ribbon * (1 - .35 * t0)
        w1 = ribbon * (1 - .35 * t1)
        q = poly([(x0, yy0 - w0 / 2), (x1, yy1 - w1 / 2), (x1, yy1 + w1 / 2), (x0, yy0 + w0 / 2)])
        if z < 0:
            fill = INK
        elif lit > .8:
            fill = WHITE
        elif lit > -.4:
            fill = f"url(#ch-{metal})"
        else:
            fill = INK
        segs.append((z, q, fill, (x0, yy0 - w0 / 2, x1, yy1 - w1 / 2),
                     (x0, yy0 + w0 / 2, x1, yy1 + w1 / 2)))
    back = [s for s in segs if s[0] < 0]
    front = [s for s in segs if s[0] >= 0]
    for z, q, fill, e1, e2 in back:
        out.append(f'<path d="{q}" fill="{INK}" stroke="{INK}" stroke-width=".8"/>')
        out.append(f'<path d="M{e1[0]:.1f} {e1[1]:.1f}L{e1[2]:.1f} {e1[3]:.1f}" '
                   f'stroke="{GREY}" stroke-width=".8"/>')
    out.append(lathe(rod, metal))
    for z, q, fill, e1, e2 in front:
        out.append(f'<path d="{q}" fill="{fill}" stroke="{fill}" stroke-width=".6"/>')
    for z, q, fill, e1, e2 in front:
        for e in (e1, e2):
            out.append(f'<path d="M{e[0]:.1f} {e[1]:.1f}L{e[2]:.1f} {e[3]:.1f}" '
                       f'stroke="{INK}" stroke-width="1.8" stroke-linecap="round"/>')
    out.append(lathe(top, metal, rings=()))
    return "".join(out), b - 152


def laurel(metal, ghost):
    """ATTENDANCE: a wreath held up on a slim column, a star at its heart."""
    b = -PLINTH_H
    col = profile(
        [(b - 76, 6), (b - 72, 3.2), (b - 30, 3.6)],
        [(b - 30, 3.6), (b - 26, 8), (b - 22, 3.6)],
        [(b - 22, 3.6), (b - 12, 7), (b - 4, 17), (b, 18)])
    cy, R = b - 112, 34
    out = [lathe(col, metal, ghost, rings=(b - 4,))]
    if ghost:
        out.append(f'<circle cx="0" cy="{cy}" r="{R}" stroke="{GREY}" stroke-width="1.6" '
                   'stroke-dasharray="4 3"/>')
        return "".join(out), cy - R - 8
    # medallion
    disc = R - 11
    out.append(f'<circle cx="0" cy="{cy}" r="{disc + 2}" fill="{INK}"/>')
    out.append(f'<circle cx="0" cy="{cy}" r="{disc}" fill="url(#gl-{metal})" '
               f'stroke="{INK}" stroke-width="1.6"/>')
    out.append(f'<circle cx="0" cy="{cy}" r="{disc - 4}" fill="url(#turn)" stroke="{INK}" '
               'stroke-width=".8"/>')
    star = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        rr = (disc - 6) if k % 2 == 0 else (disc - 6) * .42
        star.append((rr * math.cos(a), cy + rr * math.sin(a)))
    out.append(f'<path d="{poly(star)}" fill="url(#ch-{metal})" stroke="{INK}" '
               'stroke-width="1.4" stroke-linejoin="round"/>')
    out.append(f'<path d="{poly([star[0], star[1], (0, cy), star[9]])}" fill="{WHITE}"/>')
    out.append(f'<path d="{poly([star[4], star[5], star[6], (0, cy)])}" fill="{INK}"/>')
    out.append(f'<path d="{poly([star[2], star[3], star[4], (0, cy)])}" fill="{INK}" opacity=".55"/>')
    # two branches of leaves, open at the top
    for side in (-1, 1):
        stem = []
        for k in range(12):
            phi = math.radians(18 + k * 12)          # from the knot up round the side
            stem.append((side * R * math.sin(phi), cy + R * math.cos(phi)))
        # stem line
        out.append('<path d="M' + "L".join(f"{x:.1f} {y:.1f}" for x, y in stem)
                   + f'" stroke="{INK}" stroke-width="2.4" fill="none" stroke-linecap="round"/>')
        for k, (x, y) in enumerate(stem[1:], 1):
            px, py = stem[k - 1]
            ang = math.degrees(math.atan2(y - py, x - px))
            for o in (1, -1):
                L = 15 - k * .55
                rot = ang + o * 38 * side
                leaf = (f'M0 0C{L * .3:.1f} {-L * .32:.1f} {L * .75:.1f} {-L * .3:.1f} {L:.1f} 0'
                        f'C{L * .75:.1f} {L * .3:.1f} {L * .3:.1f} {L * .32:.1f} 0 0Z')
                half = f'M0 0C{L * .3:.1f} {L * .32:.1f} {L * .75:.1f} {L * .3:.1f} {L:.1f} 0Z'
                g = f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot:.1f})">'
                out.append(g + f'<path d="{leaf}" fill="url(#ch-{metal})" stroke="{INK}" '
                           f'stroke-width="1.3"/><path d="{half}" fill="{INK}"/>'
                           f'<path d="M1 0H{L * .85:.1f}" stroke="{WHITE}" stroke-width=".7"/></g>')
        # tip berry
        tx, ty = stem[-1]
        out.append(f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="3" fill="url(#gl-{metal})" '
                   f'stroke="{INK}" stroke-width="1.2"/>')
    # ribbon knot where the branches meet the column
    ky = cy + R
    out.append(f'<path d="M-3 {ky - 2}L-16 {ky + 16}L-9 {ky + 13}L-6 {ky + 20}L1 {ky + 2}Z'
               f'M3 {ky - 2}L16 {ky + 16}L9 {ky + 13}L6 {ky + 20}L-1 {ky + 2}Z" '
               f'fill="{RED}" stroke="{INK}" stroke-width="1.4" stroke-linejoin="round"/>')
    out.append(f'<rect x="-5" y="{ky - 5}" width="10" height="8" rx="2" fill="{RED}" '
               f'stroke="{INK}" stroke-width="1.4"/>')
    return "".join(out), cy - R - 8


def blade(metal, ghost):
    """TOP SPEED: a swept fin, faceted like a wing endplate, slotted for speed."""
    b = -PLINTH_H
    foot = profile([(b - 16, 10), (b - 10, 16), (b - 4, 21), (b, 21)])
    out = [lathe(foot, metal, ghost, rings=(b - 4,))]
    # outline of the fin: leading edge sweeps back, trailing edge curls
    P = [(-14, b - 14), (-30, b - 60), (-30, b - 110), (-12, b - 150), (2, b - 160),
         (8, b - 150), (2, b - 120), (16, b - 80), (34, b - 46), (14, b - 14)]
    fin = (f"M{P[0][0]} {P[0][1]}C-26 {b - 34} -34 {b - 80} -30 {b - 110}"
           f"C-26 {b - 132} -16 {b - 148} 2 {b - 160}"
           f"C10 {b - 156} 8 {b - 144} 2 {b - 124}"
           f"C0 {b - 104} 10 {b - 84} 34 {b - 46}"
           f"C26 {b - 30} 20 {b - 20} 14 {b - 14}Z")
    if ghost:
        out.append(f'<path d="{fin}" stroke="{GREY}" stroke-width="1.6" stroke-dasharray="4 3"/>')
        return "".join(out), b - 160
    out.append(f'<path d="{fin}" fill="url(#ch-{metal})"/>')
    # the spine facet down the middle: in shadow
    out.append(f'<path d="M-6 {b - 14}C-12 {b - 50} -14 {b - 96} -8 {b - 128}'
               f'C-4 {b - 146} 0 {b - 154} 2 {b - 160}C8 {b - 150} 6 {b - 140} 2 {b - 124}'
               f'C0 {b - 104} 10 {b - 84} 34 {b - 46}C26 {b - 30} 20 {b - 20} 14 {b - 14}Z" '
               f'fill="{INK}"/>')
    # reflected light along the trailing edge
    out.append(f'<path d="M4 {b - 118}C6 {b - 98} 14 {b - 80} 28 {b - 52}" stroke="url(#ch-{metal})" '
               'stroke-width="3" fill="none"/>')
    # white cut on the leading edge
    out.append(f'<path d="M-24 {b - 40}C-30 {b - 80} -28 {b - 110} -20 {b - 128}" '
               f'stroke="{WHITE}" stroke-width="3" fill="none" stroke-linecap="round"/>')
    out.append(f'<path d="M-17 {b - 30}C-22 {b - 70} -20 {b - 104} -12 {b - 130}" '
               f'stroke="{WHITE}" stroke-width="1" fill="none" opacity=".8"/>')
    # speed slots through the fin
    for k in range(5):
        y = b - 44 - k * 15
        w = 15 - k * 1.6
        x = -18 + k * 2.2
        out.append(f'<path d="M{x:.1f} {y}l{w:.1f} -6l2 3l-{w:.1f} 6Z" fill="{PAPER}" '
                   f'stroke="{INK}" stroke-width="1"/>')
    # engraved tip
    out.append(f'<path d="M-14 {b - 136}C-8 {b - 148} -3 {b - 154} 2 {b - 160}" stroke="{INK}" '
               'stroke-width="1"/>')
    out.append(f'<path d="{fin}" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>')
    # collar where fin meets foot
    out.append(f'<ellipse cx="0" cy="{b - 15}" rx="16" ry="3.4" fill="{INK}"/>')
    out.append(f'<path d="M-13 {b - 16}A16 3.4 0 0 0 -2 {b - 12}" stroke="{WHITE}" '
               'stroke-width="1"/>')
    return "".join(out), b - 160


def amphora(metal, ghost):
    """PODIUMS: a tall amphora on the 2-1-3 steps."""
    sh = 24                          # step block height
    b = -PLINTH_H - sh
    prof = profile(
        [(b - 128, 15), (b - 125, 16.5), (b - 122, 13)],                     # lip
        [(b - 122, 13), (b - 112, 9), (b - 100, 9)],                         # neck
        [(b - 100, 9), (b - 92, 20), (b - 74, 27), (b - 54, 24), (b - 38, 12), (b - 30, 5)],
        [(b - 30, 5), (b - 20, 4.2)],
        [(b - 20, 4.2), (b - 10, 9), (b - 3, 15), (b, 15)])
    out = []
    # the 2-1-3 podium under it
    steps = [(-36, 14, "2"), (-12, sh, "1"), (12, 9, "3")]
    for x, h, lab in steps:
        y = -PLINTH_H - h
        if ghost:
            out.append(f'<rect x="{x}" y="{y}" width="24" height="{h}" stroke="{GREY}" '
                       'stroke-width="1.6" stroke-dasharray="4 3"/>')
            continue
        out.append(f'<path d="M{x} {y}l4 -4h24l-4 4z" fill="{GREY}" stroke="{INK}" '
                   'stroke-width="1.4"/>')
        out.append(f'<rect x="{x}" y="{y}" width="24" height="{h}" fill="{INK}" '
                   f'stroke="{INK}" stroke-width="1.4"/>')
        out.append(f'<path d="M{x + 2} {y + 2}V{-PLINTH_H - 2}" stroke="{WHITE}" stroke-width=".8"/>')
        out.append(text(x + 12, y + min(h - 2, 11), lab, 9 if h > 10 else 7, "d", f"url(#ch-{metal})",
                        "middle"))
    handles = [f"M{s * 9} {b - 108}C{s * 30} {b - 112} {s * 34} {b - 92} {s * 24} {b - 82}"
               for s in (-1, 1)]
    for d in handles:
        out.append(tube(d, 3.6, metal, ghost))
    out.append(lathe(prof, metal, ghost, mouth=True, rings=(b - 100, b - 30, b - 3),
                     engrave=() if ghost else ((b - 84, b - 62, "scale"),),
                     flutes=() if ghost else ((b - 58, b - 34, 11),)))
    return "".join(out), b - 132


def globe(metal, ghost):
    """POLYGLOT: a world held in a crescent, one satellite per language."""
    b = -PLINTH_H
    stand = profile([(b - 34, 2.6), (b - 16, 3), (b - 10, 9), (b - 4, 17), (b, 18)])
    cy, R = b - 88, 34
    out = [lathe(stand, metal, ghost, rings=(b - 4,))]
    if ghost:
        out.append(f'<circle cx="0" cy="{cy}" r="{R}" stroke="{GREY}" stroke-width="1.6" '
                   'stroke-dasharray="4 3"/>')
        return "".join(out), cy - R - 10
    # crescent cradle, behind
    cr = R + 8
    out.append(tube(f"M{-cr * .72:.1f} {cy + cr * .7:.1f}A{cr} {cr} 0 0 0 {cr * .72:.1f} "
                    f"{cy + cr * .7:.1f}", 3.4, metal))
    out.append(tube(f"M0 {b - 34}V{cy + cr}", 3.4, metal))
    # orbit, back half
    tilt = -18
    orb = f'transform="rotate({tilt} 0 {cy})"'
    out.append(f'<path {orb} d="M{-R - 16} {cy}A{R + 16} {(R + 16) * .26:.1f} 0 0 1 {R + 16} {cy}" '
               f'stroke="{INK}" stroke-width="2.4" fill="none"/>')
    # the sphere
    out.append(f'<circle cx="0" cy="{cy}" r="{R}" fill="url(#gl-{metal})"/>')
    cid = f"gb{metal}"
    out.append(f'<clipPath id="{cid}"><circle cx="0" cy="{cy}" r="{R}"/></clipPath>')
    grid = []
    for k in range(1, 6):                          # meridians
        rx = R * math.cos(k * math.pi / 6)
        grid.append(f'<ellipse cx="0" cy="{cy}" rx="{rx:.1f}" ry="{R}"/>')
    for k in (-2, -1, 0, 1, 2):                    # parallels
        y = cy + R * math.sin(k * math.pi / 6)
        rr = R * math.cos(k * math.pi / 6)
        grid.append(f'<ellipse cx="0" cy="{y:.1f}" rx="{rr:.1f}" ry="{rr * E:.1f}"/>')
    out.append(f'<g clip-path="url(#{cid})" stroke="{INK}" stroke-width=".9">{"".join(grid)}'
               # terminator: the stencil shadow
               f'<path d="M{R * .15:.1f} {cy - R - 2}A{R} {R} 0 0 1 {R * .15:.1f} {cy + R + 2}'
               f'A{R * .62:.1f} {R} 0 0 0 {R * .15:.1f} {cy - R - 2}Z" fill="{INK}" stroke="none"/>'
               f'<path d="M{-R * .7:.1f} {cy - R * .55:.1f}A{R * .9:.1f} {R * .9:.1f} 0 0 1 '
               f'{-R * .1:.1f} {cy - R * .86:.1f}" stroke="{WHITE}" stroke-width="3.2" fill="none" '
               'stroke-linecap="round"/>'
               f'<path d="M{-R * .84:.1f} {cy - R * .2:.1f}A{R * .9:.1f} {R * .9:.1f} 0 0 1 '
               f'{-R * .76:.1f} {cy - R * .44:.1f}" stroke="{WHITE}" stroke-width="2" fill="none" '
               'stroke-linecap="round"/></g>')
    out.append(f'<circle cx="0" cy="{cy}" r="{R}" stroke="{INK}" stroke-width="2.2"/>')
    # orbit, front half, with satellites
    out.append(f'<path {orb} d="M{-R - 16} {cy}A{R + 16} {(R + 16) * .26:.1f} 0 0 0 {R + 16} {cy}" '
               f'stroke="{INK}" stroke-width="4.4" fill="none"/>'
               f'<path {orb} d="M{-R - 16} {cy}A{R + 16} {(R + 16) * .26:.1f} 0 0 0 {R + 16} {cy}" '
               f'stroke="url(#ch-{metal})" stroke-width="2" fill="none"/>')
    for k, a in enumerate((200, 240, 300)):
        th = math.radians(a)
        x, y = (R + 16) * math.cos(th), (R + 16) * .26 * -math.sin(th)
        ang = math.radians(tilt)
        X, Y = x * math.cos(ang) - y * math.sin(ang), x * math.sin(ang) + y * math.cos(ang)
        out.append(f'<circle cx="{X:.1f}" cy="{cy + Y:.1f}" r="{3.6 - k * .5:.1f}" '
                   f'fill="url(#gl-{metal})" stroke="{INK}" stroke-width="1.2"/>')
    return "".join(out), cy - R - 10


KINDS = {
    "ODOMETER": chalice,
    "ENDURANCE": helix,
    "ATTENDANCE": laurel,
    "TOP SPEED": blade,
    "PODIUMS": amphora,
    "POLYGLOT": globe,
}


def draw(kind, metal, label):
    """One trophy on its plinth. Returns (svg, top_y)."""
    ghost = metal is None
    m = metal or "silver"
    body, top = KINDS[kind](m, ghost)
    pl = plinth(62, PLINTH_H, label, ghost, m)
    return pl + body, top

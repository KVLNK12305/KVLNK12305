"""A V10 supercar from dead behind, in the spirit of the Lexus LFA, drawn in
stencil ink: lit paper hips, a black lower body, mesh tail-light pods, a
streaked rear screen, the stacked triple exhaust and a big wing on posts.
Badges are left off.

Everything is drawn once for the right half (x >= 0) and mirrored, so the car
is exactly symmetric. Units: half-width ~154, ground at y=0, up is negative.

    svg, anchors = draw(width=330)
"""
from ink import INK, PAPER, RED

HALF = 156          # widest point, with the mirrors of the wing endplates
TOP = -200          # top of the wing endplates

DEFS = (
    "<defs>"
    '<pattern id="lf-mesh" width="7" height="5" patternUnits="userSpaceOnUse">'
    f'<rect width="7" height="5" fill="{INK}"/>'
    f'<path d="M0 4.2Q3.5 .6 7 4.2M-3.5 1.7Q0 -1.9 3.5 1.7M3.5 1.7Q7 -1.9 10.5 1.7" '
    f'stroke="{PAPER}" stroke-width=".8" fill="none"/></pattern>'
    '<pattern id="lf-net" width="5" height="5" patternUnits="userSpaceOnUse" '
    'patternTransform="rotate(45)">'
    f'<rect width="5" height="5" fill="{INK}"/>'
    f'<path d="M0 0V5M0 0H5" stroke="{PAPER}" stroke-width=".55"/></pattern>'
    "</defs>")


def _fill(d, fill, extra=""):
    return f'<path d="{d}" fill="{fill}"{extra}/>'


def _ink(d, w=2.4, col=INK, extra=""):
    return (f'<path d="{d}" stroke="{col}" stroke-width="{w}" fill="none" '
            f'stroke-linecap="round" stroke-linejoin="round"{extra}/>')


def _half():
    """The right half of the car, back to front."""
    o = []
    # --- tyre, peeking out under the hip
    o.append(_fill("M108 -50H146Q151 -50 151 -44V-5Q151 0 146 0H108Q104 0 104 -5V-44Q104 -50 108 -50Z",
                   INK))
    for x in (114, 122, 130, 138):                         # circumferential grooves
        o.append(_ink(f"M{x} -17V-3", 1.1, PAPER))
    o.append(_ink("M106 -19H149", .8, PAPER, ' opacity=".6"'))

    # --- greenhouse: rear screen, then the swept C-pillar
    o.append(_fill("M0 -170H46C60 -170 68 -163 76 -150L100 -122H0Z", INK))
    # screen streaks, raking from bottom left
    for x0, w in ((-6, 3), (2, 1.2), (16, 5), (24, 1.4), (40, 2.5), (52, 1)):
        o.append(_fill(f"M{x0} -124L{x0 + 26} -166L{x0 + 26 + w} -166L{x0 + w} -124Z", PAPER,
                       ' clip-path="url(#lf-glass)"'))
    o.append(_fill("M48 -170C62 -170 70 -163 78 -150L104 -120H88L68 -149C62 -158 58 -163 50 -165Z",
                   PAPER))
    o.append(_ink("M50 -165C58 -163 62 -158 68 -149L88 -120", 1.4))
    o.append(_ink("M0 -170H46C60 -170 68 -163 76 -150L100 -122", 3))
    o.append(_ink("M0 -167H44", 1, PAPER))                 # roof drip highlight
    # engine-bay vent behind the screen
    o.append(_fill("M8 -128H70L66 -122H8Z", "url(#lf-net)"))

    # --- the body: deck and hips, lit paper
    body = ("M0 -120H58C96 -120 126 -116 141 -102C152 -92 155 -72 153 -52"
            "C152 -40 150 -31 146 -25L122 -20H0Z")
    o.append(_fill(body, PAPER))
    # black flank down the outer edge of the hip: the stencil shadow
    o.append(_fill("M141 -102C152 -92 155 -72 153 -52C152 -40 150 -31 146 -25L138 -24"
                   "C143 -40 145 -60 143 -78C141 -90 137 -97 131 -104Z", INK))
    # sweeping white cut over the hip
    o.append(_ink("M84 -116C112 -114 130 -108 138 -98", 2.2, PAPER))
    # duck-tail lip of the deck
    o.append(_fill("M0 -121H58C88 -121 110 -119 124 -114L120 -110C104 -114 86 -116 58 -116H0Z",
                   INK))
    o.append(_ink("M0 -117.5H56C84 -117.5 104 -116 118 -112", .9, PAPER))

    # --- tail-light pod: the big mesh slash at each corner
    pod = ("M86 -110L139 -104C147 -96 150 -86 149 -72L136 -58"
           "C124 -66 108 -80 98 -94C93 -100 89 -105 86 -110Z")
    o.append(_fill(pod, "url(#lf-mesh)"))
    o.append(_ink(pod, 2.2))
    # lamp strip with LED teeth
    o.append(_fill("M89 -108L139 -102L136 -96L96 -100Z", RED))
    for x in (100, 110, 120, 130):
        o.append(_fill(f"M{x} -100.6L{x + 3} -101.5L{x + 2.4} -97.5L{x - .4} -97Z", INK))
    o.append(_ink("M92 -106.5L136 -101.3", .8, PAPER))
    # reflector inside the pod
    o.append(_fill("M120 -84L136 -86L134 -76L122 -74Z", PAPER, f' stroke="{INK}" stroke-width="1.2"'))
    o.append(_ink("M98 -94C108 -80 124 -66 136 -58", 1, PAPER))

    # --- centre panel: trunk shut line and the plate recess
    o.append(_ink("M0 -104H70C78 -104 82 -100 84 -94L86 -64", 1.4))
    o.append(_fill("M0 -92H38Q42 -92 42 -88V-66Q42 -62 38 -62H0Z", INK))
    o.append(_fill("M0 -89H35Q38 -89 38 -86V-68Q38 -65 35 -65H0Z", PAPER))
    o.append(_ink("M0 -66.5H36", .8))
    o.append(f'<circle cx="24" cy="-84" r="1.6" fill="{INK}"/>')

    # --- lower bumper: black, with a mesh intake and a keyline
    low = ("M0 -60H84C100 -60 112 -58 124 -52C134 -47 142 -42 146 -36"
           "L146 -25L122 -20H0Z")
    o.append(_fill(low, INK))
    o.append(_ink("M0 -58H84C100 -58 112 -56 123 -50C132 -46 139 -41 143 -36", 1.1, PAPER))
    grille = "M34 -52H90C102 -52 112 -48 120 -42L114 -31H34Z"
    o.append(_fill(grille, "url(#lf-mesh)"))
    o.append(_ink(grille, 1.2, PAPER))
    o.append(_fill("M70 -48H96L94 -42H70Z", PAPER, f' stroke="{INK}" stroke-width="1"'))   # fog lamp
    o.append(_ink("M96 -38L110 -36", 1, PAPER))

    # --- diffuser: blades that run to the road
    o.append(_fill("M0 -22H124L118 -10H0Z", INK))
    for x, lean in ((22, 0), (44, 1), (66, 2), (88, 3), (108, 4)):
        o.append(_fill(f"M{x} -21L{x + 3} -21L{x + 3 + lean} -5L{x + lean} -5Z", PAPER,
                       f' stroke="{INK}" stroke-width=".8"'))
    o.append(_ink("M0 -11H116", .8, PAPER, ' opacity=".7"'))

    # body outline over everything
    o.append(_ink("M58 -120C96 -120 126 -116 141 -102C152 -92 155 -72 153 -52"
                  "C152 -40 150 -31 146 -25L122 -20", 3))

    # --- the wing: posts, blade, endplate
    o.append(_fill("M36 -124H44L46 -186H38Z", INK))
    o.append(_ink("M39.5 -128L41 -182", .8, PAPER))
    o.append(_fill("M0 -194H118L126 -184L122 -179H0Z", INK))
    o.append(_ink("M0 -191H116", 1.2, PAPER))
    o.append(_ink("M0 -181.5H118", .7, PAPER, ' opacity=".7"'))
    o.append(_fill("M116 -200L131 -198L133 -172L120 -170Z", INK))
    o.append(_ink("M118.5 -197L120.5 -173", .9, PAPER))
    return "".join(o)


def _centre():
    """What sits on the axis: the stacked triple exhaust."""
    o = []
    o.append(_fill("M-30 -60C-30 -66 -20 -70 0 -70C20 -70 30 -66 30 -60L30 -24H-30Z", INK))
    o.append(_ink("M-27 -60C-27 -65 -18 -67.5 0 -67.5C18 -67.5 27 -65 27 -60", 1, PAPER))
    for cx, cy, r in ((0, -53, 9.5), (-13, -34, 8.5), (13, -34, 8.5)):
        o.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{PAPER}" stroke="{INK}" '
                 'stroke-width="1.6"/>')
        o.append(f'<circle cx="{cx}" cy="{cy}" r="{r * .72:.1f}" fill="{INK}"/>')
        o.append(f'<path d="M{cx - r * .55:.1f} {cy - r * .2:.1f}A{r * .6:.1f} {r * .6:.1f} 0 0 1 '
                 f'{cx + r * .1:.1f} {cy - r * .58:.1f}" stroke="{PAPER}" stroke-width="1.2" '
                 'fill="none"/>')
    # third brake light on the wing
    o.append(_fill("M-14 -190H14V-187H-14Z", RED))
    return "".join(o)


def _silhouette_half():
    """The outer shapes only, for the paper halo that lifts the car off the road."""
    return "".join(f'<path d="{d}"/>' for d in (
        "M108 -50H146Q151 -50 151 -44V-5Q151 0 146 0H108Q104 0 104 -5V-44Q104 -50 108 -50Z",
        "M0 -170H46C60 -170 68 -163 76 -150L104 -120H0Z",
        "M0 -120H58C96 -120 126 -116 141 -102C152 -92 155 -72 153 -52"
        "C152 -40 150 -31 146 -25L122 -20H0Z",
        "M0 -22H124L118 -5H0Z",
        "M36 -124H44L46 -186H38Z",
        "M0 -194H118L126 -184L122 -179H0Z",
        "M116 -200L131 -198L133 -172L120 -170Z"))


def draw(width=330):
    """The car scaled to `width` px across, ground contact at (0, 0).
    Returns (svg, anchors)."""
    k = width / (2 * HALF)
    half = _half()
    sil = _silhouette_half()
    glass = ('<clipPath id="lf-glass"><path d="M-46 -170H46C60 -170 68 -163 76 -150L100 -122'
             'H-100L-76 -150C-68 -163 -60 -170 -46 -170Z"/></clipPath>')
    svg = (DEFS + glass + f'<g transform="scale({k:.4f})">'
           f'<g fill="{PAPER}" stroke="{PAPER}" stroke-width="8" stroke-linejoin="round">'
           f'{sil}<g transform="scale(-1 1)">{sil}</g></g>'
           f'<path d="M-180 -1H180V12H-180Z" fill="{INK}"/>'
           f'<g>{half}</g><g transform="scale(-1 1)">{half}</g>{_centre()}</g>')
    anchors = {
        "rear_tyre": (128 * k, -8 * k),
        "rear_tyre_l": (-128 * k, -8 * k),
        "top": TOP * k,
    }
    return svg, anchors

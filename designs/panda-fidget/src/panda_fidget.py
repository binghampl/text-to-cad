"""Peekaboo panda pass-through fidget.

Two printed parts:
  * panda    flat-backed, prints back-down. White base 0..BODY_T, black features in a top band
             BODY_T..BODY_T+BLACK_T, so one filament swap at Z = BODY_T.
  * token    green, 34 mm double-sided disc (bamboo leaves up, heart outline on the plate side).

The token sits in the belly window and has two resting spots: popped out the front (flush with
the back) or popped out the back (flush with the front). Push the sticking-out face and it clicks
through to the other side. Three flex beams around the window each carry a small bump that rides in
two V-grooves on the token. The grooves are gentle on the inside and steep on the outside, so the
token switches sides easily but takes a firm push to come all the way out (that is also how it goes in).

The token is 34 mm across, above the 31.75 mm small-parts cylinder, so it is not a choking-size piece.

Check: cad model dfm "$ID" --process printing --technology fdm --material pla
"""
import math

import build123d as bd
from cad import model

# ---- tuning (mm) ----------------------------------------------------------------------
TOKEN_D = model.param("token_diameter", 34.0, min=32, max=40, unit="mm")
TOKEN_T = model.param("token_thickness", 15.0, min=12, max=20, unit="mm")
CLEARANCE = model.param("window_clearance", 0.25, min=0.1, max=0.6, unit="mm")
DETENT = model.param("detent_interference", 0.25, min=0.05, max=0.6, unit="mm")
BEAM_T = model.param("flex_beam", 1.2, min=0.8, max=2.4, unit="mm")
BODY_T = model.param("white_thickness", 9.0, min=7, max=12, unit="mm")
BLACK_T = model.param("black_band", 1.2, min=0.6, max=2.0, unit="mm")
RELIEF = model.param("leaf_relief", 1.0, min=0.4, max=1.6, unit="mm")

SLOT_W = 1.0           # slot behind each flex beam
SLOT_SPAN = 100.0      # degrees per beam; 3 beams, 20 deg solid bridges between
GROOVE_DEPTH = 0.6
GROOVE_PITCH = 6.0     # distance between the two token grooves = token travel
GROOVE_IN = 0.9        # axial run of the gentle (switching) flank
GROOVE_OUT = 0.35      # axial run of the steep (removal) flank
LEAD_IN = 1.2          # axial run of the token end chamfers
WHITE = "#f4f4f0"
BLACK = "#1c1c1c"
GREEN = "#3fae49"

R_TOKEN = TOKEN_D / 2
R_BORE = R_TOKEN + CLEARANCE
R_TIP = R_TOKEN - DETENT                 # bump tip radius
R_SLOT_IN = R_BORE + BEAM_T
R_SLOT_OUT = R_SLOT_IN + SLOT_W
R_KEEP_OUT = R_SLOT_OUT + 0.8            # black features stay outside this


def _at(shape, x, y, deg=0.0):
    return bd.Pos(x, y) * bd.Rot(0, 0, deg) * shape


def _ring_sector(r_in, r_out, a0, a1, rounded=True):
    """Annular sector (2D face) from angle a0 to a1 in degrees, optionally with round ends."""
    steps = 48
    outer = [(r_out * math.cos(math.radians(a0 + (a1 - a0) * i / steps)),
              r_out * math.sin(math.radians(a0 + (a1 - a0) * i / steps))) for i in range(steps + 1)]
    inner = [(r_in * math.cos(math.radians(a1 - (a1 - a0) * i / steps)),
              r_in * math.sin(math.radians(a1 - (a1 - a0) * i / steps))) for i in range(steps + 1)]
    face = bd.Polygon(*(outer + inner), align=None)
    if rounded:
        rm, w = (r_in + r_out) / 2, (r_out - r_in) / 2
        for a in (a0, a1):
            face = face + _at(bd.Circle(w), rm * math.cos(math.radians(a)), rm * math.sin(math.radians(a)))
    return face


# ---- panda ------------------------------------------------------------------------------
HEAD_Y, HEAD_R = 34.0, 19.0
EAR_X, EAR_Y, EAR_R = 14.5, 49.5, 7.5
BODY_RX, BODY_RY = 30.0, 25.0
FOOT_X, FOOT_Y = 17.0, -23.0
ARM_X, ARM_Y, ARM_TILT = 25.5, 3.0, 18.0
BEAM_CENTERS = (90.0, 210.0, 330.0)


def _outline():
    s = bd.Ellipse(BODY_RX, BODY_RY) + _at(bd.Circle(HEAD_R), 0, HEAD_Y)
    for sx in (-1, 1):
        s = s + _at(bd.Circle(EAR_R), sx * EAR_X, EAR_Y)
        s = s + _at(bd.Ellipse(10, 6.5), sx * FOOT_X, FOOT_Y, sx * 12)
        s = s + _at(bd.Ellipse(7, 14), sx * ARM_X, ARM_Y, sx * ARM_TILT)
    return s


def _black_features():
    s = None
    parts = []
    for sx in (-1, 1):
        parts.append(_at(bd.Circle(EAR_R), sx * EAR_X, EAR_Y))
        parts.append(_at(bd.Ellipse(10, 6.5), sx * FOOT_X, FOOT_Y, sx * 12))
        parts.append(_at(bd.Ellipse(7, 14), sx * ARM_X, ARM_Y, sx * ARM_TILT))
        # tilted teardrop eye patch with a white eye (hole) and a black pupil leaving a highlight
        patch = _at(bd.Ellipse(5.2, 7.2), sx * 8.3, 35.0, sx * 35)
        patch = patch - _at(bd.Circle(2.9), sx * 7.6, 35.8)
        parts.append(patch)
        parts.append(_at(bd.Circle(2.0), sx * 7.6 - sx * 0.5, 35.8 - 0.87))
        # mouth: one smile curve per side
        smile = (_at(bd.Circle(2.4), sx * 2.2, 25.6) - _at(bd.Circle(1.2), sx * 2.2, 25.6))
        smile = smile & _at(bd.Rectangle(6, 3), sx * 2.2, 25.6 - 1.5)
        parts.append(smile)
    # rounded nose
    nose = bd.Polygon((-3.6, 29.6), (3.6, 29.6), (0, 26.2), align=None)
    nose = bd.offset(nose, 0.9)
    parts.append(nose)
    parts.append(_at(bd.Rectangle(1.2, 2.2), 0, 26.1))
    for p in parts:
        s = p if s is None else s + p
    s = s & _outline()
    s = s - bd.Circle(R_KEEP_OUT)
    return s


@model
def panda():
    base = bd.extrude(_outline(), BODY_T)
    base = base.chamfer(0.4, None, base.edges().filter_by(bd.Plane.XY).group_by(bd.Axis.Z)[0])
    base = base - bd.Cylinder(R_BORE, BODY_T, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    # lead-in chamfers on both ends of the window
    for z, up in ((0, True), (BODY_T, False)):
        cone = bd.Cone(R_BORE + 0.6, R_BORE, 0.6) if up else bd.Cone(R_BORE, R_BORE + 0.6, 0.6)
        base = base - bd.Pos(0, 0, z + (0.3 if up else -0.3)) * cone
    # three flex beams
    for c in BEAM_CENTERS:
        slot = _ring_sector(R_SLOT_IN, R_SLOT_OUT, c - SLOT_SPAN / 2, c + SLOT_SPAN / 2)
        base = base - bd.extrude(slot, BODY_T)
    # detent bumps: a 45-degree ridge at mid-height, on the middle 26 degrees of each beam
    zc, h = BODY_T / 2, R_BORE - R_TIP
    ridge_profile = bd.Polygon((R_BORE + 0.05, zc - h - 0.05), (R_TIP, zc), (R_BORE + 0.05, zc + h + 0.05),
                               align=None)
    ridge = bd.revolve(bd.Plane.XZ * ridge_profile, bd.Axis.Z)
    for c in BEAM_CENTERS:
        wedge = bd.extrude(_ring_sector(R_TIP - 1, R_BORE + 0.5, c - 13, c + 13, rounded=False), BODY_T)
        base = base + (ridge & wedge)
    base.label = "panda_white"
    base.color = WHITE

    sketch = _black_features()
    black = None
    for f in sketch.faces():
        solid = bd.Pos(0, 0, BODY_T) * bd.extrude(f, BLACK_T)
        black = solid if black is None else black + solid
    black = black.clean()
    black.label = "panda_black"
    black.color = BLACK

    assert abs(base.bounding_box().max.Z - BODY_T) < 1e-6
    panda_c = bd.Compound(children=[base, black])
    panda_c.label = "panda"
    return panda_c


# ---- token ------------------------------------------------------------------------------
def _leaf(length, width):
    """Bamboo leaf along +Y, base at the origin: round shoulder, long pointed tip."""
    n = 40
    right = []
    for i in range(n + 1):
        t = i / n
        half = (width / 2) * (math.sin(math.pi * t ** 0.7)) ** 0.8
        if t > 0.5:
            half = max(half, 0.45)  # blunt tip, prints as a small round
        right.append((half, length * t))
    left = [(-x, y) for x, y in reversed(right[1:-1])]
    return bd.Polygon(*(right + left), align=None)


@model
def token():
    r, t, g = R_TOKEN, TOKEN_T, GROOVE_PITCH / 2
    d = GROOVE_DEPTH
    # half profile in XZ (x = radius), from bottom to top, grooves at z = +-g around the middle
    zm = t / 2
    pts = [(0, 0), (r - 0.9, 0), (r, LEAD_IN)]
    for zg, inner_up in ((zm - g, True), (zm + g, False)):
        below = GROOVE_OUT if inner_up else GROOVE_IN
        above = GROOVE_IN if inner_up else GROOVE_OUT
        pts += [(r, zg - below), (r - d, zg), (r, zg + above)]
    pts += [(r, t - LEAD_IN), (r - 0.9, t), (0, t)]
    body = bd.revolve(bd.Plane.XZ * bd.Polygon(*pts, align=None), bd.Axis.Z)

    # top: bamboo stalk with two nodes and three leaves, raised
    stalk_angle = -15.0
    sprig = None
    for y0, y1 in ((-12.0, -4.4), (-3.6, 4.0), (4.8, 10.0)):
        seg = bd.Pos(0, (y0 + y1) / 2) * bd.Rectangle(3.4, y1 - y0)
        sprig = seg if sprig is None else sprig + seg
    for y in (-4.4, 4.8):  # node collars: each segment flares a little at its top
        sprig = sprig + bd.Pos(0, y - 0.5) * bd.Rectangle(4.4, 1.0)
    for ang, ln, wd, (bx, by) in ((-55, 11.0, 4.2, (1.4, 3.6)), (-100, 9.5, 3.8, (1.4, 3.2)),
                                  (60, 10.5, 4.0, (-1.4, -5.4))):
        sprig = sprig + _at(_leaf(ln, wd), bx, by, ang)
    sprig = bd.Rot(0, 0, stalk_angle) * sprig
    sprig = sprig & bd.Circle(r - 2.0)
    body = body + bd.Pos(0, 0, t) * bd.extrude(sprig, RELIEF)

    # bottom (plate side): heart outline groove
    def heart(w, cy=0.0):
        k = w / 32.0
        pts = [(k * 16 * math.sin(a) ** 3,
                cy + k * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a) + 1.5))
               for a in (2 * math.pi * i / 120 for i in range(120))]
        face = bd.make_face(bd.Polyline(*pts, close=True))
        # round the top dip and the bottom tip so no knife-thin sliver is left beside the groove
        face = bd.offset(bd.offset(face, 0.8), -0.8)
        return bd.offset(bd.offset(face, -0.5), 0.5)
    w_out, w_in = 22.0, 22.0 - 2 * 1.3 * 1.15
    # inner copy scaled about the heart's middle (y ~ +1.2 mm at this size)
    groove = heart(w_out) - heart(w_in, cy=1.2 * (1 - w_in / w_out))
    body = body - bd.extrude(groove, 0.8)

    body.label = "token"
    body.color = GREEN
    return body


@model
def fidget_preview():
    """Both parts placed together, token popped out the front."""
    p = panda().shape
    zc = BODY_T / 2
    tk = bd.Pos(0, 0, zc - (TOKEN_T / 2 - GROOVE_PITCH / 2)) * token().shape
    tk.label = "token"
    return bd.Compound(children=[p, tk])


if __name__ == "__main__":
    panda()
    token()
    fidget_preview()

"""Rough filament estimate from geometry: 2 walls (0.84 mm), 5 top / 4 bottom shells at 0.2 mm, 15% infill."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import build123d as bd
import panda_fidget as pf

PLA = 1.24e-3  # g per mm^3
WALL, TOP, BOT, INFILL = 0.84, 1.0, 0.8, 0.15


def estimate(solid, name):
    vol = solid.volume
    bb = solid.bounding_box()
    # side area / 1 = perimeter wall area; flat area from a mid-height section
    side = sum(f.area for f in solid.faces() if abs(f.normal_at().Z) < 0.3)
    flat = sum(f.area for f in solid.faces() if f.normal_at().Z < -0.9)  # down-facing area ~ footprint
    shell = side * WALL + flat * (TOP + BOT)
    shell = min(shell, vol)
    grams = (shell + (vol - shell) * INFILL) * PLA
    print(f"{name}: solid {vol:,.0f} mm^3 ({vol * PLA:.1f} g if solid), estimated print {grams:.1f} g, "
          f"height {bb.max.Z - bb.min.Z:.1f} mm")
    return grams


p = pf.panda().shape
white = [c for c in p.children if c.label == "panda_white"][0]
black = [c for c in p.children if c.label == "panda_black"][0]
estimate(white, "panda white")
print(f"panda black: {black.volume:,.0f} mm^3 = {black.volume * PLA:.1f} g (thin band, printed solid)")
estimate(pf.token().shape, "token")

"""Fit check: token vs panda window at both resting spots, mid-travel, and a planted fault."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import build123d as bd
import panda_fidget as pf

white = [c for c in pf.panda().shape.children if c.label == "panda_white"][0]
tok = pf.token().shape
zc, g = pf.BODY_T / 2, pf.GROOVE_PITCH / 2


def overlap(dz):
    placed = bd.Pos(0, 0, dz) * tok
    common = white & placed
    return sum(s.volume for s in common.solids()) if common else 0.0


front = zc - (pf.TOKEN_T / 2 - g)       # popped out the front
back = zc - (pf.TOKEN_T / 2 + g)        # popped out the back
mid = (front + back) / 2                # between the grooves: bumps on the land
print(f"front rest dz={front:+.2f}: overlap {overlap(front):.3f} mm^3")
print(f"back rest  dz={back:+.2f}: overlap {overlap(back):.3f} mm^3")
print(f"mid travel dz={mid:+.2f}: overlap {overlap(mid):.3f} mm^3 (expected > 0: the bumps are pushed out)")
print(f"planted fault, rest +1.0 mm off groove: {overlap(front + 1.0):.3f} mm^3 (expected > 0)")

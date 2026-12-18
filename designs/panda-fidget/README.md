# Peekaboo panda pass-through fidget

A flat-backed panda with a round belly window. A green token sits in the window and clicks
through to the other side when you push it: bamboo leaves on one face, a heart on the other.

## Parts

| Part | Size | Colors | Prints | Supports |
|---|---|---|---|---|
| Panda | 67 x 87 x 10.2 mm | White 0-9.0 mm, black 9.0-10.2 mm | Back down | None |
| Token | 34 mm x 15 mm (+1 mm leaf relief) | Green | Heart side down | None |

- **One filament swap** on the panda, at Z 9.0 mm (white to black). The token is single color.
- Token is **34 mm**, not 28: a 28 mm disc fits the 31.75 mm small-parts test cylinder, so it
  would count as a choking-size piece for under-3s. 34 mm does not fit. The panda grew to
  about 67 x 87 mm to keep solid walls around the bigger window.

## How the click works

The token has two V-grooves 6 mm apart. Three flex beams around the window (the curved slots)
each carry a small bump. Resting spots: token sticks out 6 mm in front (flush at the back), or
sticks out 6 mm at the back (flush in front). Push the sticking-out face and it clicks across.
The grooves are gentle on the inside and steep on the outside, so switching is easy but taking
the token out takes a firm push. That same firm push is how it goes in the first time.

## Tuning (top of `src/panda_fidget.py`)

| Param | Default | If... |
|---|---|---|
| `detent_interference` | 0.25 mm | Too stiff: 0.15. Too loose / falls out: 0.35 |
| `window_clearance` | 0.25 mm | Token scrapes: 0.35 |
| `flex_beam` | 1.2 mm | Beams feel fragile: 1.4 (stiffer click) |

## Build on the Mac (Claude Code, plugin from the fork as installed)

```bash
cd ~/path/to/text-to-cad && git fetch origin design/panda-fidget && git checkout design/panda-fidget
cd designs/panda-fidget
cad run src/panda_fidget.py
cad run checks/fit_check.py      # both rest spots: overlap 0; mid travel and planted fault: > 0
cad model export <panda id> exports/panda_white_black.3mf --tolerance 0.02
cad model export <token id> exports/token_green.3mf --tolerance 0.02
```

Ready-made 3MFs are also in the project files under `panda-fidget/exports/`.

## Bambu Studio

1. Open `panda_white_black.3mf`; when asked, load it as **one object with multiple parts**.
   Set `panda_white` to PLA Basic Jade White and `panda_black` to PLA Basic Black.
   The black parts start at Z 9.0, so the slicer makes one swap there.
2. Add `token_green.3mf` on its own plate (PLA Basic Green, e.g. Bambu Green or Grass Green).
   Keeping it off the panda plate avoids a green swap on every layer up to 9 mm.
   Tip: 4 walls and 25% infill make the token feel nicer in the hand (a bit heavier).
3. Both: 0.20 mm layers, textured PEI plate, no supports, brim off.

## Estimates (geometry-based; Bambu Studio's slice is the real number)

| | Filament | Time (H2S) | Swaps | Swap waste |
|---|---|---|---|---|
| Panda | ~15 g white + ~2.4 g black | ~45 min | 1 (white to black) | ~1.5-2.5 g (flush + prime tower) |
| Token | ~5 g green (~8 g at 4 walls / 25%) | ~20 min | 0 | 0 |
| Total | ~23-26 g | ~65 min | 1 | ~2 g |

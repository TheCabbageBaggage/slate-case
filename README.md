# SLATE case v2.0 – LILYGO T5 4.7" E-Paper S3 (touch, H716) + LiPo 505573

Wall-mount case for the SLATE Home Assistant panel. Fully parametric FreeCAD script (`case.py`),
designed from scratch (not a remix).

## Versions

| Version | Depth | State |
|---|---|---|
| v1.0 (git tag) | 22.6 mm | printed: glass, board and battery fit; too thick, buttons not pressable, USB-C too deep |
| **v2.0** (git tag) | **17.2 mm** | battery beside the tall parts, spring-tab buttons, USB-C at the outer wall, acta.lab logo |
| **v2.1** (git tag) | 17.2 mm | + acta.lab lockup on the front, wide right bezel (vertical, 56 mm, 0.5 mm deep) |

## What changed in v2.0

- **Thinner (22.6 → 17.2 mm):** in v1 the battery sat under the 6 mm tall parts. Now it sits on the left
  under the low SMD zone (≤ 2.2 mm); JST, USB-C, ESP32 module and Grove sockets are beside it.
- **Buttons:** three spring tabs (1 mm thick, hinge on the right) in the top wall, each with a nub inside
  (0.3 mm from the switch) and a raised pad outside. No loose plungers.
- **USB-C:** only 1.2 mm wall in front of the port plus a 16 x 10 mm recess for the plug body.
- **Logo:** acta.lab lockup (icon + wordmark, 88 mm wide, 0.6 mm deep) engraved into the back cover,
  geometry taken 1:1 from the CI file `~/acta-ci/brand/acta-lab-lockup-hell.svg` (copy in `assets/`).
- Keyholes moved into the end walls (124.6 mm apart), magnets rearranged, wall plate widened.

## Parts (out/)

| File | Print orientation | Notes |
|---|---|---|
| `front_shell.stl` | front face down (rotated) | 138.6 x 72.4 x 17.2 mm, window 103 x 58 mm |
| `back_plate.stl` | logo face down | 2.4 mm, battery ribs, 4 PCB posts, magnet pockets, keyholes, logo |
| `wall_plate.stl` | wall side down | 136 x 50 mm, 2 screws 50 mm apart, 2 mushroom pins, 4 magnet pockets |
| `band_test.stl` | as is | back 9 mm of the shell: test buttons, USB-C and microSD first (~30 min) |
| `slate_case.step`, `slate_case.FCStd` | – | for further editing |

## Three ways to mount

1. **Magnets** – glue 4 disc magnets 10 x 2 mm into the back cover (optionally 4 into the wall plate –
   mind the polarity) and stick it to a metal surface or the wall plate.
2. **Screws in the wall** – keyholes for screws with shank ≤ 4.4 mm and head ≤ 8 mm, 124.6 mm apart,
   horizontal. Leave the head ~2.5 mm proud.
3. **Printed wall plate** – screw `wall_plate` to the wall, hang the case on its pins and slide down 6 mm.

## Hardware

- 4 x M3 heat-set inserts (Ø 4.0 hole, 7 mm deep – change `INSERT_D` for your inserts)
- 4 x M3 x 8 countersunk screws
- 4 (–8) x disc magnets 10 x 2 mm, superglue
- LiPo 505573 (73 x 55 x 5 mm) – **check JST polarity** (red = BAT+); route the leads along the
  right side of the battery to the JST

## Print

PLA/PETG, 0.2 mm layers, 3 walls, 20 % infill, no supports. Two-colour logo: back cover is printed
logo face down – change filament after 0.6 mm (petrol `#285d66` or ink `#071012` per acta CI).

## Board data

LilyGO PCB drawing (`ref/EPD47-S3.dxf`: PCB 118.1 x 63.1 mm, footprints of USB-C, JST, buttons, ESP32,
Grove, microSD), confirmed by the v1 print: glass 120 x 67 mm, glass front → PCB back 6 mm, fit 0.6 mm.

## Rebuild

    freecad.cmd -c "import os; os.chdir('$HOME/src/slate-case'); __file__='case.py'; exec(open('case.py').read())"

`check.py` (interference test against the tall parts + battery) must print `ALL CLEAR`.

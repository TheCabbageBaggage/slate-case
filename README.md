# SLATE case – LILYGO T5 4.7" E-Paper S3 (touch, H716) + LiPo 505573

Wall-mount case for the SLATE Home Assistant panel. Fully parametric FreeCAD script (`case.py`),
designed from scratch (not a remix).

## Parts (out/)

| File | Print orientation | Notes |
|---|---|---|
| `front_shell.stl` | front face down (already rotated) | 140.6 x 72.4 x 22.6 mm, window 103 x 58 mm, USB-C on the right, 3 button holes + microSD slot on top |
| `back_plate.stl` | outer face down | 2 keyholes (100 mm spacing), 4 magnet pockets 10 x 2 mm, battery cradle, 4 posts pressing the PCB against the bezel |
| `wall_plate.stl` | wall side down | screw it to the wall (2 x 4 mm screws, 50 mm apart), the case hangs on its 2 printed mushroom pins; 4 magnet pockets line up with the case |
| `button_plunger.stl` | flange down, print 3 | push-through plungers for RST / IO0 / IO21 |
| `fit_test.stl` | as is | front 4.6 mm of the shell only – print first (~20 min) and check the glass fits |
| `slate_case.step`, `slate_case.FCStd` | – | for further editing |

## Three ways to mount

1. **Magnets** – glue 4 disc magnets 10 x 2 mm into the back plate (and, optionally, 4 into the wall plate –
   mind the polarity) and stick it to a fridge/metal surface or the wall plate.
2. **Screws in the wall** – the keyholes take any screw with a shank ≤ 4.6 mm and a head ≤ 9.2 mm
   (e.g. 3.5–4 mm wood screw in a 6 mm plug), 100 mm apart, horizontal. Leave the head ~2 mm proud.
3. **Printed wall plate** – screw `wall_plate` to the wall, hang the case on its pins (slide down 8 mm).
   Pins + magnets together hold it and keep it flush.

## Hardware

- 4 x M3 heat-set inserts (Ø 4.0 hole, 8 mm deep – change `INSERT_D` for your inserts)
- 4 x M3 x 10 countersunk screws
- 4 (–8) x disc magnets 10 x 2 mm, superglue
- LiPo 505573 (73 x 55 x 5 mm, 2500 mAh) – **check JST polarity** (red must be BAT+ on the board)

## Print

PLA/PETG, 0.2 mm layers, 3 walls, 20 % infill. No supports needed for the back plate and wall plate.
The front shell needs supports only for the USB-C counterbore (or leave them out, it bridges 14 mm).

## Before the big print – verify

Dimensions come from LilyGO's PCB drawing (`EPD47-S3.dxf`: PCB 118.1 x 63.1 mm), the LilyGO wiki
(board unit 121 x 67 x 12 mm) and a published caliper measurement of the touch version (glass 120 x 67 mm,
visible area 101 x 56, glass front → PCB back 6 mm). Measure your board and adjust in `case.py`:

| Parameter | Default | Measure |
|---|---|---|
| `GLASS_W`, `GLASS_H` | 120.0, 67.0 | outer size of the touch glass |
| `STACK` | 6.0 | front of glass → back of PCB |
| `FIT` | 0.6 | total play per axis |
| `PCB_DX`, `PCB_DY` | 0.95, 2.25 | PCB offset from the glass left / top edge (seen from the front) |

## Rebuild

    freecad.cmd -c "import os; os.chdir('$HOME/src/slate-case'); __file__='case.py'; exec(open('case.py').read())"

`check.py` runs an interference test of a dummy board + battery against the case (expects `ALL CLEAR`).

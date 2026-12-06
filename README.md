# SLATE case

A slim, wall-mountable 3D-printed case for the **LILYGO T5 4.7" E-Paper S3 (touch version, H716)**
with a 2500 mAh LiPo inside – the enclosure of the [SLATE](https://github.com/TheCabbageBaggage/slate)
Home Assistant e-paper panel.

Fully parametric: one FreeCAD Python script generates every part, checks it for collisions with the
board and battery, and exports print-ready STL plus STEP.

![Front](docs/front.png)

| Back cover | Exploded view |
|---|---|
| ![Back](docs/back.png) | ![Exploded](docs/exploded.png) |

## Features

- **17.2 mm deep** with the battery inside (138.6 x 72.4 mm). The battery sits beside the tall parts
  (JST, USB-C, ESP32 module, Grove sockets), not under them.
- **Three ways to mount:** glue-in magnets, keyholes for two screws in the wall, or the printed wall
  plate with mushroom pins (pins + magnets together).
- **Buttons usable through the case:** spring tabs in the top wall press RST, IO0 and IO21.
- **USB-C reachable:** 1.2 mm wall at the port plus a recess for the plug body. microSD slot open.
- **acta.lab branding:** the lockup is engraved on the front bezel and the back cover. The geometry comes
  directly from the CI file, nothing is re-typeset. Swap filament at the engraving depth to get a
  two-colour logo.

![Top edge: three button tabs and microSD slot](docs/top-edge.png)

## Parts

All files are in [`out/`](out/), already in print orientation.

| File | Orientation | Size | Contents |
|---|---|---|---|
| `front_shell.stl` | front face down | 138.6 x 72.4 x 17.2 mm | glass pocket, window 103 x 58 mm, button tabs, USB-C, microSD, front logo, M3 inserts, keyhole channels |
| `back_plate.stl` | logo face down | 135.9 x 69.7 x 2.4 mm (+ ribs) | battery ribs, 4 posts holding the PCB, 4 magnet pockets, 2 keyholes, back logo |
| `wall_plate.stl` | wall side down | 136 x 50 x 3.5 mm | 2 countersunk holes (50 mm apart), 2 mushroom pins, 4 magnet pockets, centre mark |
| `band_test.stl` | as is | back 9 mm of the shell | quick test of buttons, USB-C and microSD (~30 min) |
| `slate_case.step` / `.FCStd` | – | – | for editing in any CAD |

## Bill of materials

| Qty | Part |
|---|---|
| 1 | LILYGO T5 4.7" E-Paper S3, **touch version (H716)** |
| 1 | LiPo 1S **505573** (73 x 55 x 5 mm, 2500 mAh) with JST-PH 2.0 plug |
| 4 | M3 heat-set inserts (hole Ø 4.0 x 7 mm) |
| 4 | M3 x 8 countersunk screws |
| 4–8 | disc magnets 10 x 2 mm (4 in the case, optional 4 in the wall plate) |
| 2 | wall screws 3.5–4 mm with plugs (wall plate or keyholes) |

> **Check the battery polarity.** Many third-party LiPos have red on the pin that is BAT− on the
> LILYGO board. Red must go to **BAT+**. Swap the crimp pins in the plug if needed. A reversed cell
> reads 0 V and will not charge.

## Printing

- PLA or PETG, 0.2 mm layers, 3 walls, 15–20 % infill, **no supports**.
- Print `band_test.stl` first if you change printer or material. It checks the button tabs and port
  positions in about 30 minutes.
- **Two-colour logo:** change filament after 0.5 mm (front shell) or 0.6 mm (back cover). acta CI colours:
  petrol `#285d66` or ink `#071012` on a light shell (paper `#f7f6f2`).

## Assembly

1. Press the four M3 inserts into the shell (soldering iron, ~220 °C for PLA).
2. Glue the magnets into the back cover. Check polarity against the wall plate if you use both.
3. Put the board into the shell, glass first. It drops into the pocket.
4. Plug in the battery (polarity!), lay it into the ribs on the back cover and route the leads along
   its right side to the JST.
5. Close with four M3 x 8 screws. The posts on the cover press the PCB against the bezel.

## Mounting

| Option | How |
|---|---|
| Magnets | stick it to any steel surface or to the wall plate |
| Screws | two screws, **124.6 mm apart**, horizontal; shank ≤ 4.4 mm, head ≤ 8 mm, leave ~2.5 mm proud; hang and slide down 6 mm |
| Wall plate | screw `wall_plate` to the wall (centre mark up), hang the case on the pins, slide down 6 mm; the magnets pull it flush |

## Customising

Everything is driven by the parameter block at the top of [`case.py`](case.py), for example:

| Parameter | Default | Meaning |
|---|---|---|
| `GLASS_W`, `GLASS_H`, `FIT` | 120, 67, 0.6 | touch glass size and play |
| `STACK` | 6.0 | glass front → PCB back |
| `BAT_L/W/T`, `BAT_X0/Y0` | 73/55/5, −56.5/−33.3 | battery size and position |
| `MAG_D`, `MAG_T`, `MAG_POS` | 10, 2, 4 positions | magnets |
| `KEY_X`, `KEY_TRAVEL`, `KEY_SHANK`, `KEY_HEAD` | 62.3, 6, 4.4, 8 | keyholes |
| `INSERT_D`, `INSERT_DEPTH` | 4.0, 7 | heat-set inserts |
| `BTN_GAP` | 0.3 | button nub → switch at rest |
| `LOGO_W`, `FRONT_LOGO_L` | 88, 56 | logo sizes (CI minimum 30 mm) |

### Build

Requires FreeCAD ≥ 1.0 (tested with 1.1.4).

```bash
freecad.cmd -c "import os; os.chdir('$PWD'); __file__='case.py'; exec(open('case.py').read())"
```

This writes all files into `out/` and prints the dimensions and a validity flag for each part.

### Verify

```bash
freecad.cmd -c "import os; os.chdir('$PWD'); __file__='case.py'; RUN_BUILD=False; \
  exec(open('case.py').read()); exec(open('check_edges.py').read()); exec(open('check.py').read())"
```

`check.py` intersects the case with models of the glass, PCB, battery and every tall component taken
from LILYGO's PCB drawing. It must end with `ALL CLEAR`. `check_edges.py` reports the wall left around
countersinks, inserts, keyholes and magnets.

## Versions

| Tag | Depth | Notes |
|---|---|---|
| `v1.0` | 22.6 mm | first print: glass, board and battery fit; too thick, buttons not pressable, USB-C too deep |
| `v2.0` | 17.2 mm | battery beside the tall parts, spring-tab buttons, USB-C at the wall, logo on the back |
| `v2.1` | 17.2 mm | acta.lab lockup also on the front bezel – **current** |

## Repository layout

```
case.py           parametric model (all parts, export)
check.py          interference test against board + battery
check_edges.py    edge-distance report for holes
assets/           acta.lab lockup SVG (copy of the CI master)
out/              generated STL / STEP / FCStd
docs/             renders used in this README
ref/              board reference data (LILYGO PCB drawing, STEP, schematic, official shells)
tools/            DXF inspection helpers
```

## Sources and licences

- Board geometry: LILYGO [LilyGo-EPD47](https://github.com/Xinyuan-LilyGO/LilyGo-EPD47/tree/esp32s3)
  (`shell/EPD47-S3.dxf`, STEP shells, V2.4 schematic; GPL-3.0). The copies in `ref/` keep their
  original licence.
- Touch-glass measurements cross-checked with
  [magro/enclosure_lilygo_t5-4-7-inch-e-paper-v2-3](https://codeberg.org/magro/enclosure_lilygo_t5-4-7-inch-e-paper-v2-3)
  and confirmed by the v1 print.
- The acta.lab logo is a trademark of acta.lab. It is included for this device only and is not covered
  by any licence of this repository.

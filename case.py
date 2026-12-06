"""SLATE case for the LILYGO T5 4.7" E-Paper S3, touch version (H716, V2.3/V2.4) + 2500 mAh LiPo 505573.

Parametric FreeCAD (Part workbench) script. Run headless:
    freecad.cmd -c "exec(open('case.py').read())"
Outputs (in ./out): front_shell, back_plate, wall_plate, button_plunger (x3), fit_test  as STL + one STEP + FCStd.

Coordinates (assembled): X right, Y up (as seen from the front), Z towards the viewer.
Z = 0 is the wall side (outer back face), Z = DEPTH is the front face.

Board data sources (see README.md): LilyGO shell/EPD47-S3.dxf (PCB outline + footprints),
LilyGO wiki (121 x 67 x 12 mm), codeberg magro/enclosure... measured touch-glass 120 x 67, window 101 x 56.
VERIFY GLASS_W / GLASS_H / STACK with a caliper before the big print; print fit_test.stl first.
"""
import math
import os

import FreeCAD as App
import Part
import MeshPart

V = App.Vector
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd(), "out")

# ---------------------------------------------------------------- parameters (mm)
GLASS_W, GLASS_H = 120.0, 67.0   # touch glass (front of the board unit)
FIT = 0.6                        # total clearance per axis for the glass pocket
STACK = 6.0                      # front of glass -> back of PCB
PCB_W, PCB_H = 118.1, 63.1       # from DXF KeepOut layer
PCB_DX, PCB_DY = 0.95, 2.25      # PCB top-left offset inside the glass (from front)
COMP_H = 6.0                     # tallest part on the PCB back (JST, USB)
LIP = 1.6                        # front bezel thickness
WALL = 2.4                       # long side walls
END = 10.0                       # short end walls (hold the M3 inserts + countersinks)
R_OUT = 5.0                      # outer corner radius
BAT_L, BAT_W, BAT_T = 73.0, 55.0, 5.0   # LiPo 505573
BACK_T = 2.6                     # back plate thickness
REBATE = 1.2                     # back plate sits this far inside the shell outline
WIN_W, WIN_H = 103.0, 58.0       # visible window (active area 101 x 56 + 1 mm)
WIN_L, WIN_T = 3.0, 3.0          # window offset from glass left / top edge

MAG_D, MAG_T = 10.0, 2.0         # disc magnets 10 x 2 mm, glued into the back
MAG_POS = [(-34, 18), (-34, -18), (14, 18), (14, -18)]  # kept >15 mm away from the ESP32 antenna (lower right)

KEY_X, KEY_HANG_Y, KEY_TRAVEL = 50.0, 16.0, 8.0  # keyholes at +-50 mm (100 mm screw spacing)
KEY_SHANK, KEY_HEAD = 4.6, 9.2   # max screw shank / head diameter the keyhole takes
KEY_SKIN, KEY_CH, KEY_CAP = 1.6, 3.0, 1.4

INSERT_D, INSERT_DEPTH = 4.0, 8.0  # M3 heat-set insert hole (use 4.2 for some inserts)
SCREW_D, SCREW_HEAD = 3.4, 6.4     # M3 countersunk

# ---------------------------------------------------------------- derived
CAV_W, CAV_H = GLASS_W + FIT, GLASS_H + FIT
OUT_W, OUT_H = CAV_W + 2 * END, CAV_H + 2 * WALL
PCB_Z = None  # set below
DEPTH = BACK_T + BAT_T + 0.4 + 1.0 + COMP_H + STACK + LIP   # 22.6 with defaults
PCB_Z = DEPTH - LIP - STACK                                  # back face of the PCB
GL = -GLASS_W / 2   # glass left edge X
GT = GLASS_H / 2    # glass top edge Y


def pcb_xy(px, py_from_top):
    """PCB coordinates (from front: X from left edge, Y down from top edge) -> case XY."""
    return GL + PCB_DX + px, GT - PCB_DY - py_from_top


def rbox(w, h, z0, z1, r=0.0, cx=0.0, cy=0.0):
    b = Part.makeBox(w, h, z1 - z0, V(cx - w / 2, cy - h / 2, z0))
    if r > 0:
        r = min(r, w / 2 - 0.01, h / 2 - 0.01)
        es = [e for e in b.Edges if abs(e.Vertexes[0].Point.z - e.Vertexes[1].Point.z) > 1e-6]
        b = b.makeFillet(r, es)
    return b


def cyl(d, z0, z1, x, y):
    return Part.makeCylinder(d / 2, z1 - z0, V(x, y, z0))


def slot(w, x, y0, y1, z0, z1):
    """Vertical stadium slot of width w from y0 to y1 (centres)."""
    s = Part.makeBox(w, abs(y1 - y0), z1 - z0, V(x - w / 2, min(y0, y1), z0))
    return s.fuse(cyl(w, z0, z1, x, y0)).fuse(cyl(w, z0, z1, x, y1))


def fuse_all(shapes):
    s = shapes[0]
    for o in shapes[1:]:
        s = s.fuse(o)
    return s.removeSplitter()


INS_POS = [(sx * (CAV_W / 2 + END / 2), sy * (CAV_H / 2 - 5.0)) for sx in (-1, 1) for sy in (-1, 1)]

# ---------------------------------------------------------------- front shell
def front_shell():
    s = rbox(OUT_W, OUT_H, 0, DEPTH, R_OUT)
    cuts = [rbox(CAV_W, CAV_H, BACK_T - 0.01, DEPTH - LIP, 1.0)]
    # window with a 0.8 mm bevel step
    wcx = GL + WIN_L + WIN_W / 2
    wcy = GT - WIN_T - WIN_H / 2
    cuts.append(rbox(WIN_W, WIN_H, DEPTH - LIP - 0.01, DEPTH + 1, 1.5, wcx, wcy))
    cuts.append(rbox(WIN_W + 1.6, WIN_H + 1.6, DEPTH - 0.8, DEPTH + 1, 2.3, wcx, wcy))
    # rebate for the back plate
    cuts.append(rbox(OUT_W - 2 * REBATE, OUT_H - 2 * REBATE, -1, BACK_T, R_OUT - REBATE))
    # M3 insert holes
    cuts += [cyl(INSERT_D, BACK_T - 0.01, BACK_T + INSERT_DEPTH, x, y) for x, y in INS_POS]
    # USB-C (right end): opening + counterbore for the plug overmold, 2 mm wall left
    ux, uy = pcb_xy(PCB_W, 23.75)
    uz = PCB_Z - 1.6
    cuts.append(Part.makeBox(END + 2, 12.4, 7.0, V(CAV_W / 2 - 1, uy - 6.2, uz - 3.5)))
    cuts.append(Part.makeBox(END, 14.0, 8.6, V(CAV_W / 2 + 2.0, uy - 7.0, uz - 4.3)))
    # side buttons (top edge): RST, IO0, IO21 -> holes for the printed plungers
    bz = PCB_Z - 1.2
    for px in (87.25, 77.95, 69.6):
        bx, _ = pcb_xy(px, 0)
        cuts.append(Part.makeCylinder(1.7, WALL + 2, V(bx, CAV_H / 2 - 1, bz), V(0, 1, 0)))
    # microSD slot (top edge)
    tx0, _ = pcb_xy(49.7, 0)
    tx1, _ = pcb_xy(64.6, 0)
    cuts.append(Part.makeBox(tx1 - tx0 + 1.0, WALL + 2, 3.4, V(tx0 - 0.5, CAV_H / 2 - 1, PCB_Z - 2.6)))
    for c in cuts:
        s = s.cut(c)
    return s.removeSplitter()


# ---------------------------------------------------------------- back plate
def back_plate():
    pw, ph = OUT_W - 2 * REBATE - 0.3, OUT_H - 2 * REBATE - 0.3   # 0.15 mm gap all round
    adds = [rbox(pw, ph, 0, BACK_T, R_OUT - REBATE)]
    # keyhole bosses (inside)
    kb_y0 = KEY_HANG_Y - KEY_TRAVEL - KEY_HEAD / 2 - 2.4
    kb_y1 = KEY_HANG_Y + KEY_HEAD / 2 + 2.4
    ktop = KEY_SKIN + KEY_CH + KEY_CAP
    for sx in (-1, 1):
        adds.append(rbox(KEY_HEAD + 4.8, kb_y1 - kb_y0, 0, ktop, 2.0, sx * KEY_X, (kb_y0 + kb_y1) / 2))
    # battery cradle ribs (gap on the right side for the leads to the JST)
    bw, bh, rib = BAT_L + 1.5, BAT_W + 1.5, 1.2
    zr0, zr1 = BACK_T - 0.01, BACK_T + 3.0
    adds.append(rbox(bw + 2 * rib, rib, zr0, zr1, 0, 0, bh / 2 + rib / 2))
    adds.append(rbox(bw + 2 * rib, rib, zr0, zr1, 0, 0, -bh / 2 - rib / 2))
    adds.append(rbox(rib, bh, zr0, zr1, 0, -bw / 2 - rib / 2, 0))
    for yy in (bh / 4 + 7, -bh / 4 - 7):
        adds.append(rbox(rib, bh / 2 - 14, zr0, zr1, 0, bw / 2 + rib / 2, yy))
    # posts pressing the PCB against the front bezel (only at the board edges, clear of parts)
    for px, py in ((1.75, 13.25), (1.75, 49.25), (116.5, 9.0), (116.5, 41.0)):
        x, y = pcb_xy(px, py)
        adds.append(rbox(2.5, 8.0, BACK_T - 0.01, PCB_Z, 0.5, x, y))
    s = fuse_all(adds)
    cuts = []
    # countersunk M3 screw holes into the shell inserts
    for x, y in INS_POS:
        cuts.append(cyl(SCREW_D, -1, BACK_T + 1, x, y))
        cuts.append(Part.makeCone(SCREW_HEAD / 2, SCREW_D / 2, (SCREW_HEAD - SCREW_D) / 2, V(x, y, -0.001)))
    # keyholes
    for sx in (-1, 1):
        x = sx * KEY_X
        ye, yh = KEY_HANG_Y - KEY_TRAVEL, KEY_HANG_Y
        cuts.append(cyl(KEY_HEAD, -1, KEY_SKIN + KEY_CH, x, ye))                 # entry
        cuts.append(slot(KEY_SHANK, x, ye, yh, -1, KEY_SKIN + 0.01))             # shank slot
        cuts.append(slot(KEY_HEAD, x, ye, yh, KEY_SKIN, KEY_SKIN + KEY_CH))      # head channel
    # magnet pockets from outside, 0.6 mm skin left inside
    for x, y in MAG_POS:
        cuts.append(cyl(MAG_D + 0.3, -1, MAG_T + 0.2, x, y))
    for c in cuts:
        s = s.cut(c)
    return s.removeSplitter()


# ---------------------------------------------------------------- wall plate with keyhole pins + magnets
WP_T = 4.0


def wall_plate():
    s = rbox(116, 50, 0, WP_T, 6.0)
    for sx in (-1, 1):
        x, y = sx * KEY_X, KEY_HANG_Y
        sh = KEY_SKIN + 0.3                     # shank length (case skin + play)
        cone_h = (8.4 - 4.2) / 2
        pin = cyl(4.2, WP_T - 0.01, WP_T + sh, x, y)
        pin = pin.fuse(Part.makeCone(2.1, 4.2, cone_h, V(x, y, WP_T + sh)))
        pin = pin.fuse(cyl(8.4, WP_T + sh + cone_h - 0.01, WP_T + sh + cone_h + 0.4, x, y))
        s = s.fuse(pin)
    for x, y in MAG_POS:                       # same XY as the case magnets when it hangs
        s = s.cut(cyl(MAG_D + 0.3, WP_T - MAG_T - 0.2, WP_T + 1, x, y))
    for x in (-25, 25):                        # countersunk holes for 4 mm wood/plug screws
        s = s.cut(cyl(4.5, -1, WP_T + 1, x, 0))
        s = s.cut(Part.makeCone(2.25, 4.5, 2.25, V(x, 0, WP_T - 2.25 + 0.001)))
    # small level notches top centre
    s = s.cut(Part.makeBox(1.0, 3.0, 1.0, V(-0.5, 22, WP_T - 0.6)))
    return s.removeSplitter()


# ---------------------------------------------------------------- button plunger (print flange down)
def plunger():
    gap = (CAV_H / 2) - (GT - PCB_DY - 0.9)   # inner wall -> button actuator tip
    fl = 1.0
    s = Part.makeBox(6.0, 3.0, fl, V(-3.0, -2.0, 0))                 # flange (Z 0..1)
    s = s.fuse(cyl(3.0, fl - 0.01, fl + WALL + 1.0, 0, 0))            # shaft through wall, 1 mm proud
    s = s.fuse(cyl(2.2, -(gap - fl - 0.4), 0.01, 0, 0))              # nub towards the switch
    return s.removeSplitter()


# ---------------------------------------------------------------- build + export
def export(shape, name, rot=None):
    sh = shape.copy()
    if rot is not None:
        sh.rotate(V(0, 0, 0), V(1, 0, 0), rot)
    bb = sh.BoundBox
    sh.translate(V(-bb.Center.x, -bb.Center.y, -bb.ZMin))
    mesh = MeshPart.meshFromShape(Shape=sh, LinearDeflection=0.03, AngularDeflection=0.2, Relative=False)
    p = os.path.join(OUT, name + ".stl")
    mesh.write(p)
    print(f"{name:16s} {bb.XLength:6.1f} x {bb.YLength:5.1f} x {bb.ZLength:5.1f} mm  vol {shape.Volume / 1000:6.1f} cm3  valid={shape.isValid()}")


def build():
    os.makedirs(OUT, exist_ok=True)
    fs, bp, wp, pl = front_shell(), back_plate(), wall_plate(), plunger()
    fit = fs.common(rbox(OUT_W + 2, OUT_H + 2, DEPTH - LIP - 3.0, DEPTH + 1))
    export(fs, "front_shell", rot=180)     # print front face down
    export(bp, "back_plate")               # print outer face down
    export(wp, "wall_plate")               # print wall side down
    export(pl, "button_plunger")
    export(fit, "fit_test", rot=180)
    doc = App.newDocument("slate_case")
    for n, sh in (("front_shell", fs), ("back_plate", bp), ("wall_plate", wp), ("plunger", pl)):
        o = doc.addObject("Part::Feature", n)
        o.Shape = sh
    doc.wall_plate.Placement.Base = V(0, 0, -WP_T - 15)    # exploded view
    doc.back_plate.Placement.Base = V(0, 0, -8)
    doc.plunger.Placement.Base = V(0, 60, 0)
    doc.recompute()
    doc.saveAs(os.path.join(OUT, "slate_case.FCStd"))
    Part.export([doc.front_shell, doc.back_plate, doc.wall_plate], os.path.join(OUT, "slate_case.step"))
    print(f"DEPTH {DEPTH:.1f}  outer {OUT_W:.1f} x {OUT_H:.1f}  PCB_Z {PCB_Z:.1f}")


build()

"""SLATE case v2.0 for the LILYGO T5 4.7" E-Paper S3, touch version (H716) + LiPo 505573.

Parametric FreeCAD (Part workbench) script. Run headless:
    freecad.cmd -c "import os; os.chdir('<dir>'); __file__='case.py'; exec(open('case.py').read())"
Set RUN_BUILD = False before exec() to only load the definitions (check.py / check_edges.py).
Outputs (./out): front_shell, back_plate, wall_plate, band_test (STL) + slate_case.step + slate_case.FCStd

Coordinates (assembled): X right, Y up (seen from the front), Z towards the viewer.
Z = 0 is the outer back face (wall side), Z = DEPTH the front face.
Component positions come from LilyGO shell/EPD47-S3.dxf, transformed to case coordinates
(PCB left edge x = -59.05, top edge y = 31.25); see README.md.

v2.0 vs v1.0 (v1 printed: glass, board and battery fit; case too thick, buttons and USB not usable)
- battery sits beside the tall parts (JST, USB-C, ESP32 module, Grove sockets) instead of below them,
  only over the low SMD zone: depth 22.6 -> 17.2 mm
- buttons: flexure tabs in the top wall with inner nubs (no loose plungers)
- USB-C: 1.2 mm wall at the port + 16 x 10 mm recess for the plug body
- keyholes moved into the end walls, magnets rearranged
- acta.lab lockup (icon + wordmark, paths from the acta CI master SVG) engraved into the back cover
"""
import os
import re

import FreeCAD as App
import Part
import MeshPart

VERSION = "2.1"
V = App.Vector
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
OUT = os.path.join(HERE, "out")
LOGO_SVG = os.path.join(HERE, "assets", "acta-lab-lockup-hell.svg")   # copy of the acta CI master file

# ---------------------------------------------------------------- parameters (mm)
GLASS_W, GLASS_H = 120.0, 67.0   # touch glass (confirmed by the v1 print)
FIT = 0.6                        # total clearance per axis for the glass pocket (confirmed)
STACK = 6.0                      # front of glass -> back of PCB (confirmed)
PCB_W, PCB_H = 118.1, 63.1       # DXF KeepOut layer
PCB_DX, PCB_DY = 0.95, 2.25      # PCB top-left offset inside the glass (seen from the front)
LIP = 1.2                        # front bezel
WALL = 2.4                       # long side walls
END = 9.0                        # end walls (M3 inserts, keyhole channels)
R_OUT = 4.0                      # outer corner radius
BACK_T = 2.4                     # back cover
REBATE = 1.2

BAT_L, BAT_W, BAT_T = 73.0, 55.0, 5.0     # LiPo 505573
BAT_X0, BAT_Y0 = -56.5, -33.3            # battery lower-left corner; leads exit on the right towards the JST
LOW_H = 2.2                              # max height of the parts under the battery (SMD, microSD socket, FPC)
BAT_GAP = 0.4                            # battery top -> those parts

WIN_W, WIN_H = 103.0, 58.0
WIN_L, WIN_T = 3.0, 3.0

MAG_D, MAG_T = 10.0, 2.0
MAG_POS = [(-45, 19), (-45, -19), (5, 19), (5, -19)]   # >25 mm from the ESP32 module (x >= 31)

KEY_X, KEY_HANG_Y, KEY_TRAVEL = 62.3, -12.0, 6.0      # keyholes in the end walls, 124.6 mm apart
KEY_SHANK, KEY_HEAD, KEY_CH = 4.4, 8.0, 3.0

INSERT_D, INSERT_DEPTH = 4.0, 7.0
INS_X, INS_Y = 64.3, 28.8
SCREW_D, SCREW_HEAD = 3.4, 6.4

# side buttons RST / IO0 / IO21 (TS-019B footprints): x centres, actuator edge y
BTN_X = (10.55, 18.9, 28.2)
BTN_TIP_Y = 31.25                # actuators end at the PCB edge (footprint pads end at 30.35)
BTN_GAP = 0.3                    # nub tip -> actuator at rest; tab travel ~0.8 mm
BTN_DZ = 1.1                     # actuator centre below the PCB back face

USB_Y, USB_DZ = 7.5, 1.75        # USB-C centre y, centre below the PCB back face

LOGO_ENGRAVE = True              # False = no acta.lab logo (required for remixes, see README)
LOGO_W = 88.0                    # width of the engraved lockup (back cover)
LOGO_DEPTH = 0.6
FRONT_LOGO_L = 56.0              # length of the vertical lockup on the wide right bezel (CI minimum 30 mm)
FRONT_LOGO_DEPTH = 0.5           # lip is 1.2 mm over the glass -> 0.7 mm remains

# ---------------------------------------------------------------- derived
CAV_W, CAV_H = GLASS_W + FIT, GLASS_H + FIT
OUT_W, OUT_H = CAV_W + 2 * END, CAV_H + 2 * WALL
PCB_Z = BACK_T + BAT_T + BAT_GAP + LOW_H           # back face of the PCB
DEPTH = PCB_Z + STACK + LIP
GL, GT = -GLASS_W / 2, GLASS_H / 2
PCB_X0, PCB_Y1 = GL + PCB_DX, GT - PCB_DY          # PCB left / top edge
USB_Z = PCB_Z - USB_DZ
KEY_ENTRY_Y = KEY_HANG_Y - KEY_TRAVEL

# tall parts on the PCB back (x0, x1, y0, y1, height) - from the DXF, for the interference check
TALL = {
    "USB-C": (52.6, 60.15, 2.65, 12.35, 3.5),
    "JST battery": (20.3, 28.6, -0.75, 8.55, 6.0),
    "ESP32 module": (31.0, 50.7, -30.15, -4.35, 3.3),
    "Grove 1": (-31.4, -22.5, 25.0, 30.3, 6.0),
    "Grove 2": (-20.7, -11.7, 25.0, 30.3, 6.0),
    "buttons": (8.2, 30.6, 27.65, 30.35, 2.2),
}


def rbox(w, h, z0, z1, r=0.0, cx=0.0, cy=0.0):
    b = Part.makeBox(w, h, z1 - z0, V(cx - w / 2, cy - h / 2, z0))
    if r > 0:
        r = min(r, w / 2 - 0.01, h / 2 - 0.01)
        es = [e for e in b.Edges if abs(e.Vertexes[0].Point.z - e.Vertexes[1].Point.z) > 1e-6]
        b = b.makeFillet(r, es)
    return b


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl(d, z0, z1, x, y):
    return Part.makeCylinder(d / 2, z1 - z0, V(x, y, z0))


def slot(w, x, y0, y1, z0, z1):
    s = box(x - w / 2, x + w / 2, min(y0, y1), max(y0, y1), z0, z1)
    return s.fuse(cyl(w, z0, z1, x, y0)).fuse(cyl(w, z0, z1, x, y1))


def fuse_all(shapes):
    s = shapes[0]
    for o in shapes[1:]:
        s = s.fuse(o)
    return s.removeSplitter()


INS_POS = [(sx * INS_X, sy * INS_Y) for sx in (-1, 1) for sy in (-1, 1)]


# ---------------------------------------------------------------- front shell
def front_shell():
    s = rbox(OUT_W, OUT_H, 0, DEPTH, R_OUT)
    cuts = [rbox(CAV_W, CAV_H, BACK_T - 0.01, DEPTH - LIP, 0.8)]
    wcx, wcy = GL + WIN_L + WIN_W / 2, GT - WIN_T - WIN_H / 2
    cuts.append(rbox(WIN_W, WIN_H, DEPTH - LIP - 0.01, DEPTH + 1, 1.5, wcx, wcy))
    cuts.append(rbox(WIN_W + 1.2, WIN_H + 1.2, DEPTH - 0.6, DEPTH + 1, 2.1, wcx, wcy))   # 0.6 mm step
    cuts.append(rbox(OUT_W - 2 * REBATE, OUT_H - 2 * REBATE, -1, BACK_T, R_OUT - REBATE))
    cuts += [cyl(INSERT_D, BACK_T - 0.01, BACK_T + INSERT_DEPTH, x, y) for x, y in INS_POS]
    # keyhole head channels behind the back cover (inside the end walls)
    for sx in (-1, 1):
        cuts.append(slot(KEY_HEAD + 0.4, sx * KEY_X, KEY_ENTRY_Y, KEY_HANG_Y, BACK_T - 0.01, BACK_T + KEY_CH))
    # USB-C: 12.4 x 7 opening through a 1.2 mm wall + 16 x 10 recess for the plug body
    xw = CAV_W / 2 + 1.2
    cuts.append(box(CAV_W / 2 - 1, xw + 0.01, USB_Y - 6.2, USB_Y + 6.2, USB_Z - 3.5, USB_Z + 3.5))
    rec = rbox(2 * OUT_W, 16.0, USB_Z - 5.0, USB_Z + 5.0, 2.0, 0, USB_Y)
    cuts.append(rec.common(box(xw, OUT_W, -50, 50, -50, 50)))
    # microSD slot (top wall)
    cuts.append(box(-9.8, 6.0, CAV_H / 2 - 1, OUT_H, PCB_Z - 2.6, PCB_Z + 0.8))
    # cantilever button tabs in the top wall: 1.0 mm thick, hinge on the +X side, free end at the button
    bz = PCB_Z - BTN_DZ
    y_in, y_out = CAV_H / 2, CAV_H / 2 + WALL
    th, sl, tl, hz = 1.0, 0.5, 5.0, 2.2          # thickness, slot, length beyond the button, half height
    for bx in BTN_X:
        x0, x1 = bx - 1.3, bx + tl                   # x0 = free end
        cuts.append(box(x0 - sl, x1, y_in - 1, y_out + 1, bz + hz, bz + hz + sl))      # upper slot
        cuts.append(box(x0 - sl, x1, y_in - 1, y_out + 1, bz - hz - sl, bz - hz))      # lower slot
        cuts.append(box(x0 - sl, x0, y_in - 1, y_out + 1, bz - hz - sl, bz + hz + sl))  # free-end slot
        cuts.append(box(x0, x1, y_in + th, y_out + 1, bz - hz, bz + hz))                # thin to 1.0 from outside
    for c in cuts:
        s = s.cut(c)
    for bx in BTN_X:   # nubs on the tab inner faces + raised pads outside to find/press them
        s = s.fuse(box(bx - 1.0, bx + 1.0, BTN_TIP_Y + BTN_GAP, y_in + 0.01, bz - 1.0, bz + 1.0))
        s = s.fuse(box(bx - 1.3, bx + 1.3, y_in + th - 0.01, y_out - 0.2, bz - 1.5, bz + 1.5))
    # acta.lab lockup on the wide right bezel, vertical, centred between window step and outer edge
    fx = (GL + WIN_L + WIN_W + 0.6 + OUT_W / 2) / 2
    for t in (logo_shapes(fx, 0.0, FRONT_LOGO_L, DEPTH - FRONT_LOGO_DEPTH, DEPTH + 0.01, view="front_up")
              if LOGO_ENGRAVE else []):
        s = s.cut(t)
    return s.removeSplitter()


# ---------------------------------------------------------------- acta.lab logo (paths from the CI file)
def svg_path_wires(d, tx, ty, xf):
    toks = re.findall(r"[MLHVQZmlhvqz]|-?\d*\.?\d+(?:[eE]-?\d+)?", d)
    i, cmd = 0, None
    cur = start = (0.0, 0.0)
    wires, edges = [], []

    def P(p):
        return xf(p[0] + tx, p[1] + ty)

    def seg(a, b):
        if (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 > 1e-12:
            edges.append(Part.LineSegment(P(a), P(b)).toShape())

    def close():
        nonlocal edges
        if edges:
            seg(cur, start)
            wires.append(Part.Wire(Part.__sortEdges__(edges)))
        edges = []

    while i < len(toks):
        t = toks[i]
        if re.match(r"[A-Za-z]", t):
            cmd = t
            i += 1
            if cmd in "Zz":
                close()
                cur = start
                continue
        rel, c = cmd.islower(), cmd.upper()
        if c == "M":
            p = (float(toks[i]), float(toks[i + 1])); i += 2
            if rel:
                p = (cur[0] + p[0], cur[1] + p[1])
            close()
            cur = start = p
            cmd = "l" if rel else "L"
        elif c == "L":
            p = (float(toks[i]), float(toks[i + 1])); i += 2
            if rel:
                p = (cur[0] + p[0], cur[1] + p[1])
            seg(cur, p); cur = p
        elif c == "H":
            x = float(toks[i]); i += 1
            p = (cur[0] + x if rel else x, cur[1])
            seg(cur, p); cur = p
        elif c == "V":
            y = float(toks[i]); i += 1
            p = (cur[0], cur[1] + y if rel else y)
            seg(cur, p); cur = p
        elif c == "Q":
            c1 = (float(toks[i]), float(toks[i + 1])); p = (float(toks[i + 2]), float(toks[i + 3])); i += 4
            if rel:
                c1 = (cur[0] + c1[0], cur[1] + c1[1]); p = (cur[0] + p[0], cur[1] + p[1])
            if (cur[0] - p[0]) ** 2 + (cur[1] - p[1]) ** 2 > 1e-12:
                bz = Part.BezierCurve()
                bz.setPoles([P(cur), P(c1), P(p)])
                edges.append(bz.toShape())
            cur = p
    close()
    return wires


def logo_shapes(cx, cy, width, z0, z1, view="back"):
    """Engraving tool solids for the acta.lab lockup.

    view="back":     horizontal, mirrored in X so it reads correctly when looking at the back (-Z side).
    view="front_up": seen from the front (+Z), rotated 90 deg CCW, reading bottom -> top (book-spine style).
    """
    svg = open(LOGO_SVG).read()
    vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', svg).group(1).split()]
    u0, u1, v0, v1 = 24.0, vb[2] - 24.0, 24.0, vb[3] - 24.0   # content box (24 px margin in the CI file)
    s = width / (u1 - u0)
    uc, vc = (u0 + u1) / 2, (v0 + v1) / 2

    def xf(u, v):
        dx, dy = (u - uc) * s, -(v - vc) * s      # unmirrored, as seen from the front
        if view == "back":
            return V(cx - dx, cy + dy, z0)
        return V(cx - dy, cy + dx, z0)            # rotate +90 deg

    h = z1 - z0
    # icon: rounded square pocket, white "a" and the dot stay raised
    ic = xf(24 + 46, 24 + 46)
    sq = rbox(92 * s, 92 * s, z0, z1, 20.2 * s, ic.x, ic.y)
    a_d = re.search(r'translate\(21\.20,62\.70\)"><path fill="#ffffff" d="([^"]+)"', svg).group(1)
    a_face = Part.makeFace(svg_path_wires(a_d, 24 + 21.2, 24 + 62.7, xf), "Part::FaceMakerBullseye")
    dot = re.search(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="([\d.]+)"', svg)
    dc = xf(24 + float(dot.group(1)), 24 + float(dot.group(2)))
    icon = sq.cut(a_face.translated(V(0, 0, -0.5)).extrude(V(0, 0, h + 1)))
    icon = icon.cut(cyl(2 * float(dot.group(3)) * s, z0 - 0.5, z1 + 0.5, dc.x, dc.y))
    # wordmark "acta" + ".lab"
    m = re.search(r'translate\(140\.10,97\.50\)">(.*?)</g>', svg, re.S).group(1)
    words = []
    for d in re.findall(r' d="([^"]+)"', m):
        f = Part.makeFace(svg_path_wires(d, 140.1, 97.5, xf), "Part::FaceMakerBullseye")
        words.append(f.extrude(V(0, 0, h)))
    return [icon] + words


# ---------------------------------------------------------------- back cover
def back_plate():
    pw, ph = OUT_W - 2 * REBATE - 0.3, OUT_H - 2 * REBATE - 0.3
    adds = [rbox(pw, ph, 0, BACK_T, R_OUT - REBATE)]
    zr0, zr1 = BACK_T - 0.01, BACK_T + 2.5
    bx1, by1 = BAT_X0 + BAT_L + 0.4, BAT_Y0 + BAT_W + 0.4
    adds.append(box(BAT_X0 - 0.4, bx1, by1, by1 + 1.2, zr0, zr1))     # top rib
    adds.append(box(bx1, bx1 + 1.2, BAT_Y0 + 1, -2.0, zr0, zr1))      # right ribs, gap for the leads
    adds.append(box(bx1, bx1 + 1.2, 10.0, by1, zr0, zr1))
    # posts pressing the PCB against the bezel (board edges without parts)
    for x, y in ((-58.6, 27.0), (-58.6, -27.0), (57.45, 22.25), (57.45, -27.0)):
        adds.append(rbox(2.5, 6.0, zr0, PCB_Z, 0.5, x, y))
    s = fuse_all(adds)
    cuts = []
    for x, y in INS_POS:
        cuts.append(cyl(SCREW_D, -1, BACK_T + 1, x, y))
        cuts.append(Part.makeCone(SCREW_HEAD / 2, SCREW_D / 2, (SCREW_HEAD - SCREW_D) / 2, V(x, y, -0.001)))
    for sx in (-1, 1):
        x = sx * KEY_X
        cuts.append(cyl(KEY_HEAD + 0.4, -1, BACK_T + 1, x, KEY_ENTRY_Y))
        cuts.append(slot(KEY_SHANK, x, KEY_ENTRY_Y, KEY_HANG_Y, -1, BACK_T + 1))
    for x, y in MAG_POS:
        cuts.append(cyl(MAG_D + 0.3, -1, MAG_T + 0.05, x, y))
    if LOGO_ENGRAVE:
        cuts += logo_shapes(0.0, 0.0, LOGO_W, -0.01, LOGO_DEPTH)
    for c in cuts:
        s = s.cut(c)
    return s.removeSplitter()


# ---------------------------------------------------------------- wall plate with keyhole pins + magnets
WP_T = 3.5


def wall_plate():
    s = rbox(136.0, 50.0, 0, WP_T, 6.0)
    sh = BACK_T + 0.3
    cone_h = (KEY_HEAD - 4.2) / 2
    for sx in (-1, 1):
        x, y = sx * KEY_X, KEY_HANG_Y
        pin = cyl(4.2, WP_T - 0.01, WP_T + sh, x, y)
        pin = pin.fuse(Part.makeCone(2.1, KEY_HEAD / 2, cone_h, V(x, y, WP_T + sh)))
        pin = pin.fuse(cyl(KEY_HEAD, WP_T + sh + cone_h - 0.01, WP_T + sh + cone_h + 0.4, x, y))
        s = s.fuse(pin)
    for x, y in MAG_POS:
        s = s.cut(cyl(MAG_D + 0.3, WP_T - MAG_T - 0.05, WP_T + 1, x, y))
    for x in (-25, 25):
        s = s.cut(cyl(4.5, -1, WP_T + 1, x, 0))
        s = s.cut(Part.makeCone(2.25, 4.5, 2.25, V(x, 0, WP_T - 2.25 + 0.001)))
    s = s.cut(box(-0.5, 0.5, 21.0, 25.1, WP_T - 0.6, WP_T + 1))   # centre mark (top)
    return s.removeSplitter()


# ---------------------------------------------------------------- build + export
def export(shape, name, rot=None):
    sh = shape.copy()
    if rot is not None:
        sh.rotate(V(0, 0, 0), V(1, 0, 0), rot)
    bb = sh.BoundBox
    sh.translate(V(-bb.Center.x, -bb.Center.y, -bb.ZMin))
    mesh = MeshPart.meshFromShape(Shape=sh, LinearDeflection=0.02, AngularDeflection=0.15, Relative=False)
    mesh.write(os.path.join(OUT, name + ".stl"))
    print(f"{name:12s} {bb.XLength:6.1f} x {bb.YLength:5.1f} x {bb.ZLength:5.1f} mm  vol {shape.Volume / 1000:5.1f} cm3  valid={shape.isValid()}")


def build():
    os.makedirs(OUT, exist_ok=True)
    fs, bp, wp = front_shell(), back_plate(), wall_plate()
    band = fs.common(box(-OUT_W, OUT_W, -OUT_H, OUT_H, BACK_T, PCB_Z + 1.5))
    export(fs, "front_shell", rot=180)    # front face down
    export(bp, "back_plate")              # logo face down
    export(wp, "wall_plate")              # wall side down
    export(band, "band_test")             # buttons + USB + microSD band, ~25 min
    doc = App.newDocument("slate_case")
    for n, sh in (("front_shell", fs), ("back_plate", bp), ("wall_plate", wp)):
        doc.addObject("Part::Feature", n).Shape = sh
    doc.back_plate.Placement.Base = V(0, 0, -10)
    doc.wall_plate.Placement.Base = V(0, 0, -25)
    doc.recompute()
    doc.saveAs(os.path.join(OUT, "slate_case.FCStd"))
    Part.export([doc.front_shell, doc.back_plate, doc.wall_plate], os.path.join(OUT, "slate_case.step"))
    print(f"v{VERSION}  DEPTH {DEPTH:.1f}  outer {OUT_W:.1f} x {OUT_H:.1f}  PCB_Z {PCB_Z:.1f}")


if globals().get("RUN_BUILD", True):
    build()

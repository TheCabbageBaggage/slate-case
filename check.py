"""Interference check: dummy board unit + battery against the case parts (run after case.py in the same namespace)."""
import Part
from FreeCAD import Vector as V

fs, bp, wp = front_shell(), back_plate(), wall_plate()
gz0 = DEPTH - LIP - STACK + 1.0      # glass/display/PCB stack (PCB 1 mm thick, back face at PCB_Z)
glass = Part.makeBox(GLASS_W, GLASS_H, DEPTH - LIP - (PCB_Z + 1.0), V(-GLASS_W / 2, -GLASS_H / 2, PCB_Z + 1.0))
pcb = Part.makeBox(PCB_W, PCB_H, 1.0, V(GL + PCB_DX, GT - PCB_DY - PCB_H, PCB_Z))


def part(px, py, w, h, hgt, name):
    x, y = pcb_xy(px, py)
    return name, Part.makeBox(w, h, hgt, V(x, y - h, PCB_Z - hgt))


comps = [
    part(111.7, 18.9, 7.5, 9.7, 3.3, "USB-C"),
    part(79.3, 22.7, 8.3, 9.3, 6.0, "JST"),
    part(90.1, 35.6, 19.7, 25.8, 3.2, "ESP32 module"),
    part(49.7, 0.6, 14.9, 15.2, 1.9, "microSD"),
    part(67.0, 0.9, 23.0, 2.7, 3.5, "buttons"),
]
bat = Part.makeBox(BAT_L, BAT_W, BAT_T, V(-BAT_L / 2, -BAT_W / 2, BACK_T))
bodies = [("glass+display", glass), ("PCB", pcb), ("battery", bat)] + comps
ok = True
for cname, case in (("front_shell", fs), ("back_plate", bp)):
    for bname, b in bodies:
        v = case.common(b).Volume
        if v > 0.01:
            ok = False
            print(f"COLLISION {cname} x {bname}: {v:.2f} mm3")
# clearances that matter
print("battery top -> lowest part on PCB:", round(PCB_Z - 6.0 - (BACK_T + BAT_T), 2), "mm")
print("glass pocket clearance per side:", FIT / 2, "mm")
print("ALL CLEAR" if ok else "COLLISIONS FOUND")

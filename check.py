"""Interference + clearance checks for case.py v2 (exec after case.py with RUN_BUILD=False)."""
fs, bp = front_shell(), back_plate()
bodies = {
    "glass/display": box(-GLASS_W / 2, GLASS_W / 2, -GLASS_H / 2, GLASS_H / 2, PCB_Z + 1.0, DEPTH - LIP),
    "PCB": box(PCB_X0, PCB_X0 + PCB_W, PCB_Y1 - PCB_H, PCB_Y1, PCB_Z, PCB_Z + 1.0),
    "battery": box(BAT_X0, BAT_X0 + BAT_L, BAT_Y0, BAT_Y0 + BAT_W, BACK_T, BACK_T + BAT_T),
}
for n, (x0, x1, y0, y1, h) in TALL.items():
    bodies[n] = box(x0, x1, y0, y1, PCB_Z - h, PCB_Z)
low = box(PCB_X0, PCB_X0 + PCB_W, PCB_Y1 - PCB_H, PCB_Y1, PCB_Z - LOW_H, PCB_Z)
ok = True
for cname, case in (("front_shell", fs), ("back_plate", bp)):
    for bname, b in bodies.items():
        v = case.common(b).Volume
        if v > 0.01:
            ok = False
            print(f"COLLISION {cname} x {bname}: {v:.2f} mm3")
for n in list(TALL):
    v = bodies["battery"].common(bodies[n]).Volume
    if v > 0.01:
        ok = False
        print(f"COLLISION battery x {n}: {v:.2f} mm3")
if bodies["battery"].common(low).Volume > 0.01:
    ok = False
    print("COLLISION battery x low parts layer")
print("battery top -> low parts:", round(PCB_Z - LOW_H - (BACK_T + BAT_T), 2), "mm")
bz = PCB_Z - BTN_DZ
print("button nub y", BTN_TIP_Y + BTN_GAP, "..", CAV_H / 2, " z", round(bz - 1, 2), "..", round(bz + 1, 2), " PCB_Z", PCB_Z)
print("USB centre z", round(USB_Z, 2), " port face x 60.15, wall outer x", round(CAV_W / 2 + 1.2, 2))
print("ALL CLEAR" if ok else "COLLISIONS FOUND")

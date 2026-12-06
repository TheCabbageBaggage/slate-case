"""Edge-distance checks for holes (run after case.py definitions)."""
pw2 = (OUT_W - 2 * REBATE - 0.3) / 2
ph2 = (OUT_H - 2 * REBATE - 0.3) / 2
rc = R_OUT - REBATE
for x, y in INS_POS:
    cx, cy = pw2 - rc, ph2 - rc
    dx, dy = max(abs(x) - cx, 0), max(abs(y) - cy, 0)
    edge = min(pw2 - abs(x), ph2 - abs(y)) if (dx == 0 or dy == 0) else rc - (dx * dx + dy * dy) ** 0.5
    print("screw", round(x, 1), round(y, 1), "edge margin to countersink", round(edge - SCREW_HEAD / 2, 2), "mm")
    print("insert wall to cavity", round(abs(x) - CAV_W / 2 - INSERT_D / 2, 2), "outer", round(OUT_W / 2 - abs(x) - INSERT_D / 2, 2))

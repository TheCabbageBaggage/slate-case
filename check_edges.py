"""Edge-distance checks for holes (exec after case.py with RUN_BUILD=False)."""
pw2 = (OUT_W - 2 * REBATE - 0.3) / 2
ph2 = (OUT_H - 2 * REBATE - 0.3) / 2
rc = R_OUT - REBATE


def margin(x, y, r):
    cx, cy = pw2 - rc, ph2 - rc
    dx, dy = max(abs(x) - cx, 0), max(abs(y) - cy, 0)
    edge = min(pw2 - abs(x), ph2 - abs(y)) if (dx == 0 or dy == 0) else rc - (dx * dx + dy * dy) ** 0.5
    return round(edge - r, 2)


x, y = INS_POS[0]
print("countersink edge margin", margin(x, y, SCREW_HEAD / 2),
      " insert wall: cavity", round(abs(x) - CAV_W / 2 - INSERT_D / 2, 2), " outer", round(OUT_W / 2 - abs(x) - INSERT_D / 2, 2))
print("keyhole entry edge margin", margin(KEY_X, KEY_ENTRY_Y, (KEY_HEAD + 0.4) / 2))
print("keyhole channel outer skin", round(OUT_W / 2 - KEY_X - (KEY_HEAD + 0.4) / 2, 2),
      " channel -> insert", round(INS_Y - INSERT_D / 2 - (abs(KEY_ENTRY_Y) + (KEY_HEAD + 0.4) / 2), 2))
for x, y in MAG_POS:
    print("magnet", x, y, "edge margin", margin(x, y, (MAG_D + 0.3) / 2))

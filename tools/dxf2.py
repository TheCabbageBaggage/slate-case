import ezdxf, math
from ezdxf import bbox
doc = ezdxf.readfile("ref/EPD47-S3.dxf")
msp = doc.modelspace()
# KeepOut = board outline incl. holes
for e in msp:
    if e.dxf.layer != "KeepOutLayer":
        continue
    if e.dxftype() == "LWPOLYLINE":
        pts = list(e.get_points("xyb"))
        b = bbox.extents([e])
        print("PL", len(pts), "closed", e.closed, "bbox", round(b.extmin.x, 2), round(b.extmin.y, 2), round(b.size.x, 2), round(b.size.y, 2),
              "bulges", sum(1 for p in pts if abs(p[2]) > 1e-6))
    else:
        print(e.dxftype())
# INSERT blocks on layer 0: list names and positions (component footprints?)
from collections import Counter
print(Counter(i.dxf.name for i in msp.query("INSERT")).most_common(12))
# Text labels positions for connectors
for t in msp.query("TEXT"):
    s = t.dxf.text
    if s in ("BAT-", "BAT+", "VBUS", "STR_IO0", "SENSOP_VN", "REST", "SCL") or s.startswith(("J", "USB", "S", "K", "SW", "TF", "SD")):
        print("TXT", s, round(t.dxf.insert.x, 2), round(t.dxf.insert.y, 2))

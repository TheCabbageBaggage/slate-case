import ezdxf, sys
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
doc = ezdxf.readfile("ref/EPD47-S3.dxf")
msp = doc.modelspace()
from collections import Counter
print(Counter(e.dxftype() for e in msp).most_common())
print("layers", [l.dxf.name for l in doc.layers])
# outline bbox per layer
from ezdxf import bbox
for lay in sorted({e.dxf.layer for e in msp}):
    ents = [e for e in msp if e.dxf.layer == lay]
    b = bbox.extents(ents)
    if b.has_data:
        print(lay, len(ents), "x", round(b.extmin.x, 2), round(b.extmax.x, 2), "y", round(b.extmin.y, 2), round(b.extmax.y, 2), "size", round(b.size.x, 2), round(b.size.y, 2))
fig = plt.figure(figsize=(10, 16), dpi=120)
ax = fig.add_axes([0, 0, 1, 1])
Frontend(RenderContext(doc), MatplotlibBackend(ax)).draw_layout(msp)
fig.savefig("ref/dxf.png")

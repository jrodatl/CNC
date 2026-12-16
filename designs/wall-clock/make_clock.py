"""Generate the 12-inch wall clock design as DXF + SVG (for Aspire) and a preview PNG.

Run:  python3 make_clock.py
All dimensions are in inches. Centre of the clock is at (6, 6) so the design
sits on a 12 x 12 in material sheet with its origin at the bottom-left corner.
"""
import math
from pathlib import Path

import ezdxf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextPath
from matplotlib.transforms import Affine2D

OUT = Path(__file__).parent
CX = CY = 6.0                 # centre of the clock

DIAMETER = 12.0               # finished clock size
BORDER_R = 5.60               # decorative V-groove ring
HOUR_TICK_R = 5.15            # centre of hour tick marks
MINUTE_DOT_R = 5.15           # minute dots sit on the same ring
NUMERAL_R = 3.95              # centre of the numerals
NUMERAL_H = 0.75              # numeral cap height
CENTER_HOLE_D = 0.3125        # 5/16" hole for the clock movement shaft

FONT = FontProperties(family="DejaVu Sans", weight="bold")

layers = {  # name: (DXF colour, SVG colour)
    "1_VCARVE_NUMERALS_TICKS": (1, "#c0392b"),
    "2_BORDER_GROOVE": (5, "#2471a3"),
    "3_CENTER_HOLE": (3, "#1e8449"),
    "4_CUTOUT": (7, "#000000"),
}
shapes = {name: [] for name in layers}   # each item: list of (x, y), closed


def circle(cx, cy, r, n=180):
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def rect_at(angle_deg, r, length, width):
    """Rectangle pointing toward the centre, centred at radius r."""
    a = math.radians(angle_deg)
    ux, uy = math.cos(a), math.sin(a)      # radial
    vx, vy = -uy, ux                        # tangential
    pts = []
    for dl, dw in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        pts.append((CX + ux * (r + dl * length / 2) + vx * dw * width / 2,
                    CY + uy * (r + dl * length / 2) + vy * dw * width / 2))
    return pts


# --- numerals -------------------------------------------------------------
for hour in range(1, 13):
    angle = 90 - hour * 30                 # 12 at top, clockwise
    tp = TextPath((0, 0), str(hour), size=1.0, prop=FONT)
    ref = TextPath((0, 0), "0", size=1.0, prop=FONT).get_extents()
    scale = NUMERAL_H / ref.height
    ext = tp.get_extents()
    tx = CX + NUMERAL_R * math.cos(math.radians(angle))
    ty = CY + NUMERAL_R * math.sin(math.radians(angle))
    tf = (Affine2D()
          .translate(-(ext.x0 + ext.width / 2), -(ref.y0 + ref.height / 2))
          .scale(scale)
          .translate(tx, ty))
    for poly in tp.transformed(tf).to_polygons(closed_only=True):
        pts = [tuple(p) for p in poly]
        if len(pts) > 1 and pts[0] == pts[-1]:
            pts = pts[:-1]
        if len(pts) >= 3:
            shapes["1_VCARVE_NUMERALS_TICKS"].append(pts)

# --- hour ticks and minute dots -------------------------------------------
for m in range(60):
    angle = 90 - m * 6
    if m % 15 == 0:                        # 12, 3, 6, 9: bold ticks
        shapes["1_VCARVE_NUMERALS_TICKS"].append(rect_at(angle, HOUR_TICK_R, 0.45, 0.16))
    elif m % 5 == 0:                       # other hours
        shapes["1_VCARVE_NUMERALS_TICKS"].append(rect_at(angle, HOUR_TICK_R, 0.35, 0.10))
    else:                                  # minute dots
        a = math.radians(angle)
        shapes["1_VCARVE_NUMERALS_TICKS"].append(
            circle(CX + MINUTE_DOT_R * math.cos(a), CY + MINUTE_DOT_R * math.sin(a), 0.035, 24))

shapes["2_BORDER_GROOVE"].append(circle(CX, CY, BORDER_R, 360))
shapes["3_CENTER_HOLE"].append(circle(CX, CY, CENTER_HOLE_D / 2, 72))
shapes["4_CUTOUT"].append(circle(CX, CY, DIAMETER / 2, 360))

# --- DXF ------------------------------------------------------------------
doc = ezdxf.new("R2010", setup=True)
doc.units = ezdxf.units.IN
doc.header["$INSUNITS"] = 1
msp = doc.modelspace()
for name, (aci, _) in layers.items():
    doc.layers.add(name, color=aci)
    for pts in shapes[name]:
        msp.add_lwpolyline(pts, close=True, dxfattribs={"layer": name})
doc.saveas(OUT / "wall_clock_12in.dxf")

# --- SVG (inches, y flipped so it matches the DXF) ------------------------
lines = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{DIAMETER}in" height="{DIAMETER}in" '
         f'viewBox="0 0 {DIAMETER} {DIAMETER}">']
for name, (_, col) in layers.items():
    lines.append(f'  <g id="{name}" fill="none" stroke="{col}" stroke-width="0.01">')
    for pts in shapes[name]:
        d = "M" + " L".join(f"{x:.4f},{DIAMETER - y:.4f}" for x, y in pts) + " Z"
        lines.append(f'    <path d="{d}"/>')
    lines.append("  </g>")
lines.append("</svg>")
(OUT / "wall_clock_12in.svg").write_text("\n".join(lines))

# --- preview --------------------------------------------------------------
fig, ax = plt.subplots(figsize=(7, 7), dpi=150)
ax.set_aspect("equal")
ax.axis("off")
wood = "#e8c690"
ax.add_patch(plt.Circle((CX, CY), DIAMETER / 2, color=wood))
from matplotlib.path import Path as MPath
from matplotlib.patches import PathPatch
verts, codes = [], []
for pts in shapes["1_VCARVE_NUMERALS_TICKS"]:
    verts += pts + [pts[0]]
    codes += [MPath.MOVETO] + [MPath.LINETO] * (len(pts) - 1) + [MPath.CLOSEPOLY]
ax.add_patch(PathPatch(MPath(verts, codes), facecolor="#5a3a1a", edgecolor="none"))
ax.add_patch(plt.Circle((CX, CY), BORDER_R, fill=False, color="#5a3a1a", lw=2.2))
ax.add_patch(plt.Circle((CX, CY), DIAMETER / 2, fill=False, color="#3b2a14", lw=1.5))
ax.add_patch(plt.Circle((CX, CY), CENTER_HOLE_D / 2, color="white"))
# example hands, for the look only (not cut)
for ang, ln, w in ((90 - 10 * 30 - 10 * 0.5, 2.6, 5), (90 - 10 * 6, 3.7, 3)):
    a = math.radians(ang)
    ax.plot([CX, CX + ln * math.cos(a)], [CY, CY + ln * math.sin(a)], color="#111", lw=w, solid_capstyle="round", alpha=0.85)
ax.set_xlim(-0.2, 12.2)
ax.set_ylim(-0.2, 12.2)
ax.set_title('12" Wall Clock - preview (hands shown for looks only)', fontsize=10)
fig.savefig(OUT / "wall_clock_preview.png", bbox_inches="tight")
print("Wrote DXF, SVG and preview to", OUT)

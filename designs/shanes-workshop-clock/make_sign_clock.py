"""Shane's Workshop 18-inch saw-blade sign clock: DXF + SVG for Aspire, plus a preview PNG.

Run:  python3 make_sign_clock.py
All dimensions in inches. The clock centre is at (9, 9) so the design sits on an
18 x 18 in sheet with the origin at the bottom-left corner.
"""
import math
from pathlib import Path

import ezdxf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import PathPatch
from matplotlib.path import Path as MPath
from matplotlib.textpath import TextPath
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, MultiPolygon
from shapely.ops import unary_union

OUT = Path(__file__).parent
SIZE = 18.0
C = SIZE / 2                       # centre (9, 9)

# ---- layout (radii from centre) ------------------------------------------
TIP_R = 9.0                        # saw tooth tips = finished diameter 18"
GULLET_R = 8.30                    # bottom of the teeth
TEETH = 40
SLOT_OUTER_R, SLOT_INNER_R = 8.05, 7.05   # saw-blade expansion slots
RING_R = 6.55                      # groove separating numbers from lettering
NUM_R, NUM_H = 7.25, 0.85          # 12 / 3 / 6 / 9
TEXT_R, TEXT_H = 5.45, 1.15        # SHANE'S (top) and WORKSHOP (bottom)
CENTER_HOLE_D = 0.3125             # 5/16" clock movement shaft

FONT = FontProperties(family="DejaVu Serif", weight="bold")


# ---- helpers -------------------------------------------------------------
def polar(r, deg):
    a = math.radians(deg)
    return (r * math.cos(a), r * math.sin(a))


def glyph(text, height):
    """Text outline as a shapely geometry, cap height = height, centred on (0,0)."""
    tp = TextPath((0, 0), text, size=1.0, prop=FONT)
    ref = TextPath((0, 0), "H", size=1.0, prop=FONT).get_extents()
    g = Polygon()
    for ring in tp.to_polygons(closed_only=True):
        if len(ring) >= 3:
            g = g.symmetric_difference(Polygon(ring).buffer(0))
    s = height / ref.height
    g = affinity.scale(g, s, s, origin=(0, 0))
    ext = tp.get_extents()
    return affinity.translate(g, -(ext.x0 + ext.width / 2) * s, -(ref.y0 + ref.height / 2) * s)


def arc_text(text, radius, height, top=True, gap=0.32):
    """Lay text along an arc. Top text reads clockwise, bottom text reads upright."""
    parts, widths = [], []
    for ch in text:
        g = glyph(ch, height)
        w = (g.bounds[2] - g.bounds[0]) if not g.is_empty else 0.3 * height
        parts.append(g)
        widths.append(w + gap * height)
    total = sum(widths)
    out = []
    pos = -total / 2
    for g, w in zip(parts, widths):
        centre = pos + w / 2
        pos += w
        ang = centre / radius                       # radians along the arc
        if top:
            theta = 90 - math.degrees(ang)          # left -> right = decreasing angle
            rot = theta - 90
        else:
            theta = 270 + math.degrees(ang)         # left -> right = increasing angle
            rot = theta - 270
        g = affinity.rotate(g, rot, origin=(0, 0))
        x, y = polar(radius, theta)
        out.append(affinity.translate(g, x, y))
    return unary_union(out)


def saw_blade():
    """Outer outline shaped like a carbide-tipped table saw blade."""
    pitch = 360 / TEETH
    pts = []
    for i in range(TEETH):
        a = i * pitch
        # back of tooth rises gently from the gullet to the tip
        for t in [0.0, 0.25, 0.5, 0.75, 1.0]:
            r = GULLET_R + 0.12 + (TIP_R - GULLET_R - 0.12) * (t ** 0.8)
            pts.append(polar(r, a + 1.2 + t * 5.6))
        pts.append(polar(TIP_R, a + 7.3))                 # flat carbide tip
        pts.append(polar(TIP_R - 0.06, a + 7.55))         # slight hook on the face
        pts.append(polar(GULLET_R + 0.12, a + 7.9))       # steep tooth face
    blade = Polygon(pts)
    gullets = [Point(polar(GULLET_R + 0.12, i * pitch + 8.6)).buffer(0.19, 32) for i in range(TEETH)]
    blade = blade.union(Point(0, 0).buffer(GULLET_R + 0.05, 256)).difference(unary_union(gullets))
    # round every inside corner so a 1/4" bit can follow it
    return blade.buffer(0.13, 32).buffer(-0.13, 32)


def laser_cutter():
    """Laser cutting scene: gantry rail, laser head, beam, metal plate with a cut line, sparks.
    The clock shaft hole (0, 0) goes through the solid laser head body."""
    rail = unary_union([
        Polygon([(-3.3, 1.85), (3.3, 1.85), (3.3, 2.2), (-3.3, 2.2)]),
        Polygon([(-3.55, 1.7), (-3.2, 1.7), (-3.2, 2.35), (-3.55, 2.35)]),      # rail end blocks
        Polygon([(3.2, 1.7), (3.55, 1.7), (3.55, 2.35), (3.2, 2.35)]),
    ])
    carriage = Polygon([(-0.85, 1.55), (0.85, 1.55), (0.85, 1.9), (-0.85, 1.9)])
    head = Polygon([(-1.1, -0.5), (1.1, -0.5), (1.1, 1.6), (-1.1, 1.6)]).buffer(0.12, 16).buffer(-0.12, 16)
    nozzle = Polygon([(-0.65, -0.45), (0.65, -0.45), (0.2, -1.25), (0.1, -1.5), (-0.1, -1.5), (-0.2, -1.25)])
    hit = (0.0, -2.55)                                                        # where the beam hits the plate
    beam = LineString([(0, -1.45), hit]).buffer(0.06, 8)
    glow = Point(hit).buffer(0.16, 32)
    # plate drawn in perspective: top face, front edge and right edge
    plate_top = Polygon([(-3.2, -3.0), (2.4, -3.0), (3.2, -2.2), (-2.4, -2.2)])
    plate_front = Polygon([(-3.2, -3.0), (2.4, -3.0), (2.4, -3.35), (-3.2, -3.35)])
    plate_side = Polygon([(2.4, -3.0), (3.2, -2.2), (3.2, -2.55), (2.4, -3.35)])
    sparks = []
    for ang, ln in ((100, 1.35), (122, 1.7), (145, 1.4), (165, 1.0), (78, 1.35), (55, 1.7), (33, 1.4), (15, 1.0)):
        a = math.radians(ang)
        s0 = (hit[0] + 0.3 * math.cos(a), hit[1] + 0.3 * math.sin(a))
        s1 = (hit[0] + (0.3 + ln) * math.cos(a), hit[1] + (0.3 + ln) * math.sin(a))
        px, py = -math.sin(a) * 0.1, math.cos(a) * 0.1                    # tapered spark streak
        sparks.append(Polygon([(s0[0] + px, s0[1] + py), (s1[0], s1[1]), (s0[0] - px, s0[1] - py)]))
    for ang, d in ((112, 2.0), (68, 2.0), (135, 2.25), (45, 2.25), (158, 1.6), (22, 1.6)):           # flying sparks (dots)
        sparks.append(Point(polar(d, ang)[0] + hit[0], polar(d, ang)[1] + hit[1]).buffer(0.1, 16))
    # sparks must not run into the beam/nozzle
    sparks = unary_union(sparks).difference(unary_union([LineString([(0, -0.4), (0, -2.2)]).buffer(0.25),
                                                          nozzle.buffer(0.18), head.buffer(0.18)]))
    # drop any tiny leftover slivers that would be too small to carve
    sparks = unary_union([g for g in getattr(sparks, 'geoms', [sparks]) if g.area > 0.02])
    scene = unary_union([rail, carriage, head, nozzle, beam, glow, plate_top, plate_front, plate_side, sparks])
    kerf = LineString([(-2.2, -2.75), (-1.6, -2.5), (-1.0, -2.75), (-0.45, -2.5), hit])
    details = unary_union([
        kerf.buffer(0.05, 8),                                                 # the cut already made
        Point(hit).buffer(0.16, 32).exterior.buffer(0.04),                   # glow ring
        LineString([(-3.2, -3.0), (2.4, -3.0), (3.2, -2.2)]).buffer(0.03),   # plate edges
        LineString([(-0.85, 1.55), (0.85, 1.55)]).buffer(0.035),             # head / carriage
        LineString([(-0.85, 1.85), (0.85, 1.85)]).buffer(0.035),             # carriage / rail
        LineString([(-3.2, 1.85), (-3.2, 2.2)]).buffer(0.03),
        LineString([(3.2, 1.85), (3.2, 2.2)]).buffer(0.03),
        LineString([(-1.1, -0.45), (1.1, -0.45)]).buffer(0.035),             # head / nozzle
        *[LineString([(-0.7, y), (0.7, y)]).buffer(0.035) for y in (0.75, 1.0, 1.25)],  # cooling vents
    ])
    return scene.difference(details)


def to_rings(geom):
    """All closed outlines (outer edges and holes) of a shapely geometry."""
    polys = [geom] if isinstance(geom, Polygon) else list(getattr(geom, "geoms", []))
    rings = []
    for p in polys:
        if p.is_empty:
            continue
        rings.append(list(p.exterior.coords)[:-1])
        rings += [list(i.coords)[:-1] for i in p.interiors]
    return rings


# ---- build the design ----------------------------------------------------
lettering = unary_union([arc_text("SHANE'S", TEXT_R, TEXT_H, top=True),
                         arc_text("WORKSHOP", TEXT_R, TEXT_H, top=False)])
numbers = unary_union([affinity.translate(glyph(t, NUM_H), *polar(NUM_R, ang))
                       for t, ang in (("12", 90), ("3", 0), ("6", 270), ("9", 180))])
slots = unary_union([
    unary_union([LineString([polar(SLOT_INNER_R, a), polar(SLOT_OUTER_R, a)]).buffer(0.045, 16),
                 Point(polar(SLOT_INNER_R, a)).buffer(0.11, 32)])
    for a in (45, 135, 225, 315)])
plane = laser_cutter()

layers = {  # name: (geometry, DXF colour, SVG colour)
    "1_VCARVE_LETTERING": (lettering, 1, "#c0392b"),
    "2_VCARVE_NUMBERS": (numbers, 6, "#8e44ad"),
    "3_VCARVE_LASER": (plane, 30, "#d35400"),
    "4_VCARVE_BLADE_SLOTS": (slots, 4, "#16a085"),
    "5_RING_GROOVE": (Point(0, 0).buffer(RING_R, 360).exterior, 5, "#2471a3"),
    "6_CENTER_HOLE": (Point(0, 0).buffer(CENTER_HOLE_D / 2, 72), 3, "#1e8449"),
    "7_CUTOUT_SAW_BLADE": (saw_blade(), 7, "#000000"),
}


def rings_for(geom):
    if geom.geom_type == "LinearRing" or geom.geom_type == "LineString":
        return [list(geom.coords)[:-1]]
    return to_rings(geom)


shifted = {name: [[(x + C, y + C) for x, y in r] for r in rings_for(g)] for name, (g, _, _) in layers.items()}

# clearance checks (fail loudly if anything touches)
assert lettering.distance(numbers) > 0.25, "lettering too close to numbers"
assert lettering.distance(plane) > 0.25, "lettering too close to laser scene"
assert Point(0, 0).within(plane.buffer(-0.25)), "shaft hole not inside the laser head"
assert numbers.distance(Point(0, 0).buffer(RING_R).exterior) > 0.12, "numbers touch ring"
assert lettering.distance(Point(0, 0).buffer(RING_R).exterior) > 0.12, "lettering touches ring"
assert slots.distance(numbers) > 0.2
assert plane.distance(Point(0, 0).buffer(RING_R).exterior) > 0.4, "laser scene touches ring"

# ---- DXF -----------------------------------------------------------------
doc = ezdxf.new("R2010", setup=True)
doc.units = ezdxf.units.IN
doc.header["$INSUNITS"] = 1
msp = doc.modelspace()
for name, (_, aci, _) in layers.items():
    doc.layers.add(name, color=aci)
    for pts in shifted[name]:
        msp.add_lwpolyline(pts, close=True, dxfattribs={"layer": name})
doc.saveas(OUT / "shanes_workshop_clock_18in.dxf")

# ---- SVG -----------------------------------------------------------------
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{SIZE}in" height="{SIZE}in" viewBox="0 0 {SIZE} {SIZE}">']
for name, (_, _, col) in layers.items():
    svg.append(f'  <g id="{name}" fill="none" stroke="{col}" stroke-width="0.01">')
    for pts in shifted[name]:
        svg.append('    <path d="M' + " L".join(f"{x:.4f},{SIZE - y:.4f}" for x, y in pts) + ' Z"/>')
    svg.append("  </g>")
svg.append("</svg>")
(OUT / "shanes_workshop_clock_18in.svg").write_text("\n".join(svg))


# ---- preview -------------------------------------------------------------
def patch(geom, **kw):
    verts, codes = [], []
    for r in to_rings(geom):
        r = [(x + C, y + C) for x, y in r]
        verts += r + [r[0]]
        codes += [MPath.MOVETO] + [MPath.LINETO] * (len(r) - 1) + [MPath.CLOSEPOLY]
    return PathPatch(MPath(verts, codes), **kw)


fig, ax = plt.subplots(figsize=(8, 8), dpi=150)
ax.set_aspect("equal")
ax.axis("off")
dark = "#4a2f14"
ax.add_patch(patch(saw_blade(), facecolor="#e3bf86", edgecolor="#3b2a14", lw=1.2))
for g in (lettering, numbers, plane, slots):
    ax.add_patch(patch(g, facecolor=dark, edgecolor="none"))
ax.add_patch(plt.Circle((C, C), RING_R, fill=False, color=dark, lw=2.5))
ax.add_patch(plt.Circle((C, C), CENTER_HOLE_D / 2, color="white"))
for ang, ln, w in ((90 - 10 * 30 - 5, 4.0, 6), (90 - 10 * 6, 5.6, 3.5)):   # sample hands only
    x, y = polar(ln, ang)
    ax.plot([C, C + x], [C, C + y], color="#111", lw=w, solid_capstyle="round", alpha=0.8)
ax.add_patch(plt.Circle((C, C), 0.18, color="#111"))
ax.set_xlim(-0.3, SIZE + 0.3)
ax.set_ylim(-0.3, SIZE + 0.3)
ax.set_title("Shane's Workshop 18\" saw-blade clock - preview (hands shown for looks only)", fontsize=10)
fig.savefig(OUT / "shanes_workshop_clock_preview.png", bbox_inches="tight")
print("done")

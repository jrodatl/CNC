# Shane's Workshop — 18" Saw-Blade Sign Clock (Aspire Guide)

![Preview](shanes_workshop_clock_preview.png)

**What you are making:** an 18-inch-wide clock whose outer edge is cut like a carbide-tipped
table saw blade (40 teeth). **SHANE'S** arcs across the top, **WORKSHOP** across the bottom,
and a laser-cutting scene sits in the middle (laser head on a gantry rail, beam cutting a metal
plate, sparks flying), with the clock motor going through the laser head. The numbers
**12, 3, 6 and 9** sit in the outer band, plus four "expansion slots" like a real saw blade.

**Machine time:** about 60–90 minutes on the CAMaster SR-44.

---

## 1. What to have ready

| Item | Details |
|---|---|
| Wood | One piece at least **19" × 19"**, 3/4" plywood or glued-up pine (a little bigger than 18" so it can be held down). Birch plywood gives the crispest letters. |
| Bits | **90° V-bit** (1/2" or larger), **1/8" end mill**, **1/4" end mill** (2-flute, downcut or compression gives the cleanest saw teeth). |
| Clock motor | A **HIGH-TORQUE** quartz movement made for **thick dials (up to 3/4")**. High-torque matters: the hands for an 18" clock are long and a regular motor can't turn them. Search "high torque clock movement 3/4 dial". |
| Hands | Minute hand about **7"**, hour hand about **5"**. Black looks best against the dark carving. |
| Other | Sandpaper (120 and 220), clear sealer, dark paint for the carved areas, finish of your choice. |

## 2. Files in this folder

| File | What it is |
|---|---|
| `shanes_workshop_clock_18in.dxf` | **Use this one in Aspire.** The finished design, in inches, sorted into layers. |
| `shanes_workshop_clock_18in.svg` | Same design as an SVG, if you'd rather. |
| `shanes_workshop_clock_preview.png` | Picture of the finished clock. |
| `make_sign_clock.py` | The script that drew it (only needed if you want me to change it). |

Layers in the file (they match the toolpaths below):

1. `1_VCARVE_LETTERING` — SHANE'S / WORKSHOP
2. `2_VCARVE_NUMBERS` — 12, 3, 6, 9
3. `3_VCARVE_LASER` — the laser-cutting scene
4. `4_VCARVE_BLADE_SLOTS` — the four saw-blade slots
5. `5_RING_GROOVE` — the ring between the numbers and the lettering
6. `6_CENTER_HOLE` — 5/16" hole for the clock motor
7. `7_CUTOUT_SAW_BLADE` — the saw-tooth outer edge

---

## 3. Set up the job in Aspire

1. Open Aspire → **Create a new file**.
2. **Job Setup:**
   - **Job Type:** Single Sided
   - **Width (X):** `18` **Height (Y):** `18`
   - **Thickness (Z):** measure your board and type the real number (3/4" plywood is often `0.70`–`0.72`)
   - **Units:** Inches
   - **Z Zero:** top of material
   - **XY Datum:** bottom-left corner
3. Click **OK**.

## 4. Bring in the design

1. **File → Import → Import Vectors…** → pick `shanes_workshop_clock_18in.dxf` → **Open**.
2. The clock should exactly fill the 18" × 18" square. If not: `Ctrl+A`, open the align /
   position tool, and set the center to X = 9, Y = 9.
3. Check the **Layers** panel (bottom-right) shows the 7 layers.

> To select one layer's shapes: right-click the layer name → **Select All Vectors on Layer**.
> To select several layers at once, hold **Shift** while doing this for each one.

---

## 5. Make the toolpaths

### Toolpath 1 — All the carving (lettering, numbers, laser scene, slots)
1. Select everything on layers **1, 2, 3 and 4** (hold Shift).
2. Click **VCarve / Engrave**.
3. Settings:
   - **Start Depth:** `0`
   - **Flat Depth:** **check it** and enter `0.15`
     *(The laser head and plate have wide areas. Without a flat depth the V-bit would try to dig almost an inch deep.)*
   - **Tool:** click **Select** → **90° V-bit**
   - **Use Flat Area Clearance Tool:** **check it** → **Select** → **1/4" End Mill**
4. Name it `1 Carving` and click **Calculate**.
   Aspire makes **two** toolpaths from this: a 1/4" end mill one that clears the flat bottoms,
   and a V-bit one that sharpens the edges.

### Toolpath 2 — Ring groove
1. Select the circle on layer `5_RING_GROOVE`.
2. **2D Profile Toolpath** → **Cut Depth** `0.1` → **Tool** 90° V-bit → **Machine Vectors: On**.
3. Name it `2 Ring` → **Calculate**.

### Toolpath 3 — Center hole
1. Select the small circle on layer `6_CENTER_HOLE`.
2. **2D Profile Toolpath** → **Cut Depth** = board thickness **+ 0.02** → **Tool** 1/8" End Mill →
   **Machine Vectors: Inside**.
3. Name it `3 Center hole` → **Calculate**.

### Toolpath 4 — Saw-blade cutout
1. Select the toothed outline on layer `7_CUTOUT_SAW_BLADE`.
2. **2D Profile Toolpath**:
   - **Cut Depth:** board thickness **+ 0.02**
   - **Tool:** 1/4" End Mill
   - **Machine Vectors:** **Outside**
   - **Tabs:** check **Add tabs** → **Edit Tabs** → Constant Number `8`, Length `0.375`,
     Thickness `0.125`, check **Create 3D tabs** → **Add Tabs** → **Close**
3. Name it `4 Cutout` → **Calculate**.

The tooth notches were drawn wide enough for a 1/4" bit, so the teeth will come out sharp.

### Bit speeds & feeds (enter these when you pick each bit)

Safe starting values for a CAMaster SR-44 in plywood or pine:

| Bit | Spindle speed | Feed rate | Plunge rate | Pass depth | Stepover |
|---|---|---|---|---|---|
| 90° V-bit | 16,000 RPM | 120 in/min | 40 in/min | 0.2" | 0.012" |
| 1/8" end mill | 18,000 RPM | 80 in/min | 25 in/min | 0.125" | 40% |
| 1/4" end mill | 18,000 RPM | 200 in/min | 50 in/min | 0.25" | 40% |

---

## 6. Check it before cutting

1. Toolpaths panel → **Preview All Toolpaths**.
2. You should see the lettering, numbers, laser scene and slots carved in, the ring, the center hole,
   and the saw-blade shape cut out with 8 small tabs.
3. **File → Save As** → `shanes_workshop_clock.crv3d`.

## 7. Save the files for the machine

Click **Save Toolpaths** (floppy-disk icon). Choose the **CAMaster** post processor ending in
**(inch)** — the same one you normally use. Save these **four** files, in this order:

| File name | Toolpaths in it | Bit |
|---|---|---|
| `shane_1_clear.tap` | the flat-area clearance part of `1 Carving` | 1/4" end mill |
| `shane_2_vbit.tap` | the V-bit part of `1 Carving` **and** `2 Ring` | 90° V-bit |
| `shane_3_hole.tap` | `3 Center hole` | 1/8" end mill |
| `shane_4_cutout.tap` | `4 Cutout` | 1/4" end mill |

(To save just some toolpaths, check only those boxes in the toolpath list before saving.)

## 8. Run it on the SR-44

1. Screw or clamp the board down **outside** the 18" circle (keep screws at least 1/2" away from the teeth).
2. Set **X/Y zero** at the board's bottom-left corner.
3. **1/4" end mill** → set Z zero on top of the wood → run `shane_1_clear.tap`.
4. **V-bit** → set Z zero again → run `shane_2_vbit.tap`.
5. **1/8" end mill** → set Z zero again → run `shane_3_hole.tap`.
6. **1/4" end mill** → set Z zero again → run `shane_4_cutout.tap`.
7. Eye and hearing protection on, and stay with the machine while it runs.

## 9. Finishing

1. Cut the 8 tabs with a utility knife or flush-cut saw; sand the teeth lightly (keep the points crisp).
2. **Paint-fill for a sharp look:** spray clear sealer over the face, paint all the carved
   areas dark (brown or black — getting paint on the face is fine), let it dry, then sand the
   face with 220 grit. The paint stays only in the carving, like the preview.
3. Optional: paint just the saw teeth tips silver to look like carbide, and the laser beam and
   sparks bright orange or red so they glow.
4. Apply your finish (spray lacquer or poly).
5. From the back, push the motor through the center hole, add the washer and nut on the front,
   press on the hands all pointing at 12, add a AA battery, and set the time.

---

Want any changes — a different picture in the center,
hour dots between the numbers, a different font, or a different size? Just ask.

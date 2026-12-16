# 12" Wall Clock — Aspire Step-by-Step Guide

![Preview](wall_clock_preview.png)

**What you are making:** a 12-inch round wall clock cut from 3/4" plywood or pine on your
CAMaster SR-44. The numbers, hour marks, minute dots and a border ring are V-carved into the
face; a small center hole holds the clock motor; the circle is then cut out.

**Time on the machine:** about 25–35 minutes.

---

## 1. What to buy / have ready

| Item | Details |
|---|---|
| Wood | One piece at least **13" × 13"**, 3/4" plywood or pine (a little bigger than the clock so it can be held down). Birch plywood gives the cleanest letters. |
| Bits | **90° V-bit** (1/2" or larger), **1/8" end mill**, **1/4" end mill** (2-flute, upcut or compression). |
| Clock motor | A quartz clock movement **made for thick dials — up to 3/4"** (search "clock movement 3/4 inch dial thickness"). A regular movement is too short for 3/4" wood. Hands about **4"–5"** long. |
| Other | Sandpaper (120 and 220), finish of your choice, a little paint for the numbers (optional). |

## 2. Files in this folder

| File | What it is |
|---|---|
| `wall_clock_12in.dxf` | **Use this one in Aspire.** The finished design, in inches, already sorted into layers. |
| `wall_clock_12in.svg` | Same design, in case you'd rather import an SVG. |
| `wall_clock_preview.png` | Picture of how the finished clock will look. |
| `make_clock.py` | The script that drew the design (only needed if you want me to change it). |

The design is organized into 4 layers, which match the 4 toolpaths below:

1. `1_VCARVE_NUMERALS_TICKS` — numbers, hour marks, minute dots
2. `2_BORDER_GROOVE` — the decorative ring
3. `3_CENTER_HOLE` — 5/16" hole for the clock motor
4. `4_CUTOUT` — the outside circle

---

## 3. Set up the job in Aspire

1. Open Aspire and click **Create a new file**.
2. Fill in the **Job Setup** box:
   - **Job Type:** Single Sided
   - **Width (X):** `12` **Height (Y):** `12`
   - **Thickness (Z):** measure your board with a caliper and type that number (3/4" plywood is often really `0.70`–`0.72`).
   - **Units:** Inches
   - **Z Zero:** top of material (the upper button in the picture)
   - **XY Datum:** bottom-left corner
3. Click **OK**.

## 4. Bring in the design

1. Top menu: **File → Import → Import Vectors…**
2. Pick `wall_clock_12in.dxf` and click **Open**.
3. The clock should fill the 12" × 12" square exactly. If it doesn't, press `Ctrl+A` to select
   everything, open **Set Selected Objects Size and Position** (the align tool), and type
   X = 6, Y = 6 at the center anchor.
4. Open the **Layers** panel (bottom-right of the screen) — you should see the four layers listed above.

> **Tip:** To select just one layer's shapes, right-click the layer name and choose
> **Select All Vectors on Layer**.

---

## 5. Make the toolpaths

Open the **Toolpaths** panel on the right side. Make them in this order.

### Toolpath 1 — Numbers & hour marks (V-carve)
1. Select everything on layer `1_VCARVE_NUMERALS_TICKS`.
2. Click the **VCarve / Engrave** button.
3. Settings:
   - **Start Depth:** `0`
   - **Flat Depth:** leave **unchecked**
   - **Tool:** click **Select** → choose **90° V-bit**
4. Name it `1 Numbers V-carve` and click **Calculate**.

### Toolpath 2 — Border ring
1. Select the circle on layer `2_BORDER_GROOVE`.
2. Click **2D Profile Toolpath**.
3. Settings:
   - **Cut Depth:** `0.1`
   - **Tool:** 90° V-bit
   - **Machine Vectors:** **On** (the middle choice)
4. Name it `2 Border groove` and click **Calculate**.

### Toolpath 3 — Center hole
1. Select the small circle on layer `3_CENTER_HOLE`.
2. Click **2D Profile Toolpath**.
3. Settings:
   - **Cut Depth:** your board thickness **plus 0.02** (e.g. `0.74` for a 0.72" board)
   - **Tool:** **1/8" End Mill**
   - **Machine Vectors:** **Inside**
4. Name it `3 Center hole` and click **Calculate**.

### Toolpath 4 — Cut out the circle
1. Select the big circle on layer `4_CUTOUT`.
2. Click **2D Profile Toolpath**.
3. Settings:
   - **Cut Depth:** board thickness **plus 0.02**
   - **Tool:** **1/4" End Mill**
   - **Machine Vectors:** **Outside**
   - **Tabs:** check **Add tabs to toolpath** → click **Edit Tabs** → Constant Number = `6`,
     Length `0.375`, Thickness `0.125`, check **Create 3D tabs** → **Add Tabs** → **Close**
4. Name it `4 Cutout` and click **Calculate**.

### Bit speeds & feeds (enter these when you pick each bit)

When the bit list opens, select the bit and change these numbers before clicking **OK**.
These are safe starting values for a CAMaster SR-44 in plywood or pine:

| Bit | Spindle speed | Feed rate | Plunge rate | Pass depth | Stepover |
|---|---|---|---|---|---|
| 90° V-bit | 16,000 RPM | 120 in/min | 40 in/min | 0.2" | 0.012" |
| 1/8" end mill | 18,000 RPM | 80 in/min | 25 in/min | 0.125" | 40% |
| 1/4" end mill | 18,000 RPM | 200 in/min | 50 in/min | 0.25" | 40% |

If the edges look burned, raise the feed rate a little; if the machine sounds strained or
the cut looks rough, lower it.

---

## 6. Check it before cutting

1. In the Toolpaths panel, click **Preview All Toolpaths**.
2. Look at the 3D view: you should see carved numbers, the ring, the hole, and the circle cut
   out with 6 small tabs still holding it.
3. Save the Aspire project: **File → Save As** → `wall_clock_12in.crv3d`.

## 7. Save the files for the machine

1. In the Toolpaths panel click **Save Toolpaths** (floppy-disk icon).
2. **Post Processor:** choose the **CAMaster** entry ending in **(inch)** — this is the format
   the WinCNC controller on your SR-44 reads. (If you're unsure which one, it's the same one
   you've used for past jobs.)
3. Because the job uses **three different bits**, save the files in groups:
   - `clock_1_vbit.tap` — toolpaths 1 and 2 together (same bit)
   - `clock_2_eighth.tap` — toolpath 3
   - `clock_3_quarter.tap` — toolpath 4
4. Copy the three files to the computer that runs the machine.

## 8. Run it on the SR-44

1. Screw or clamp the board down outside the 12" circle (keep screws at least 1/2" away from it).
2. Set **X/Y zero** at the board's bottom-left corner.
3. Put in the **V-bit**, set **Z zero** on top of the wood, and run `clock_1_vbit.tap`.
4. Change to the **1/8" end mill**, set **Z zero** on top of the wood again, run `clock_2_eighth.tap`.
5. Change to the **1/4" end mill**, set **Z zero** again, run `clock_3_quarter.tap`.
6. Wear eye and hearing protection, and stay at the machine while it runs.

## 9. Finishing

1. Cut the 6 tabs with a utility knife or flush-cut saw and sand the edge smooth.
2. **Optional paint-fill for crisp numbers:** spray a coat of clear sealer, paint the carved
   numbers/marks (it's OK to get paint on the face), let it dry, then sand the face with 220
   grit — the paint stays only in the carved areas.
3. Apply your finish (spray lacquer, poly, or oil).
4. Push the clock motor through the center hole from the back, add the washer and nut on the
   front, press on the hands (all pointing at 12), put in a AA battery, and set the time.

---

Want a different look — Roman numerals, your business logo in the center, a different size,
or a hardwood version? Just ask and the files will be updated.

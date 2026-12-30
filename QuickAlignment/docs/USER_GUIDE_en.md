# QuickAlignment — User Guide

ANTARES beamline (SOLEIL) · finding samples on the plate, keeping them on the beam when rotating, and choosing the
rotation for a Brillouin-zone point

## Contents

1. [What QuickAlignment does](#what-quickalignment-does)
2. [Starting the program](#starting-the-program)
3. [Coordinates and motors](#coordinates-and-motors)
4. [Samples tab: drawing the plate](#samples-tab-drawing-the-plate)
5. [Stage & Optics tab: going to a sample](#stage--optics-tab-going-to-a-sample)
6. [Rotate sample tab: turning without losing the sample](#rotate-sample-tab-turning-without-losing-the-sample)
7. [Correct SN: putting the point back on the analyzer focus](#correct-sn-putting-the-point-back-on-the-analyzer-focus)
8. [Quick sample rotation: a sample found without any preparation](#quick-sample-rotation-a-sample-found-without-any-preparation)
9. [How precise it is: tests at the beamline](#how-precise-it-is-tests-at-the-beamline)
10. [Finding the angles for a Brillouin-zone point](#finding-the-angles-for-a-brillouin-zone-point)
11. [Sessions, plate and configuration](#sessions-plate-and-configuration)
12. [A typical beamtime](#a-typical-beamtime)
13. [Messages and what to do](#messages-and-what-to-do)

---

## What QuickAlignment does

On ANTARES the beam spot is at the micrometre scale or below, while the
sample plate is 18 × 15.5 mm. QuickAlignment turns the plate and sample geometry into **motor positions**:

- where each sample or device is at the start orientation (ST, SZ, SN at SRn = 120°, SRz = 0°);
- the ST / SN / SZ and the optic position that put a sample on the beam, in the analyzer focus;
- after a rotation (SRn, SRz), the positions that bring the same point back onto the beam, with the optic position
  that keeps it in focus;
- for a sample found on the beam without any preparation (no photo), the same after a rotation, from the optic
  position alone (*Quick sample rotation* tab);
- for a 2-D hexagonal crystal (graphene, WSe2, …), the SRn / SRz that bring Γ, K or M to the slit centre, and what to
  do when the stage cannot reach them.

The program never moves a motor. It computes numbers; you enter them on the beamline control system.

**The example of this guide.** All pictures follow one real case: a **gating plate** with the substrate **SampleA**
(Si, H = 0.525 mm) and its device **D1**, measured with the **capillary** in October 2026 (with the configuration of
that beamtime, 2026-10-24 23:55). The substrate is marked on a phone photo of the plate, D1 on a microscope photo; D1
is brought onto the beam at the start orientation, its position is corrected once found, and the plate is then
turned to SRn = 92°, SRz = −24°, where D1 was found again on the beamline at the predicted position. The *Quick
sample rotation* tab is shown on the graphene sample **Cav** of the 2026-11-14 calibration report.

## Starting the program

Install once: `pip install PyQt5 numpy matplotlib`. Then double-click **`QuickAlignment.py`** (Windows:
`QuickAlignment.pyw`, no console window), or run `python QuickAlignment/QuickAlignment.py [session.json]`.

At every start the program asks which **sample plate** is mounted and which **focusing optic** is used:

![Plate and optic at start-up](images/guide/setup_dialog.png)

- **Standard Ta plate**: 18 × 15.5 mm back plate with an 11 mm wide raised part, 5.0 mm high.
- **Gating plate**: the same, with a contact block (3 gold pads, 4 screws); samples go only on the 11 × 10.5 mm above
  the block.
- **Custom plate**: the back plate with your own block (length, width, centre y and height from the back face; the height must be at least 4.5 mm: lower, the sample holder would touch the OSA).
- **Optic**: *zone plate + OSA* (95 eV only) or *capillary* (30–180 eV). The newest configuration made by the
  beamline staff for that optic is loaded (shown in the toolbar).

## Coordinates and motors

| name | meaning | range |
|---|---|---|
| x, y | position on the plate (mm), front view with the tab up, origin = centre of the back plate | – |
| H | sample height above the plate surface (mm) | – |
| ST | along the analyzer focal plane; ST < 0 moves the sample upper-left (top view) | −9 … 9 mm |
| SN | perpendicular to the analyzer focal plane; SN = 65 is the transfer position | −12 … 65 mm; below SN_f a collision can come first (see *Anti-collision*) |
| SZ | vertical | 35 … 45 mm |
| SRn | azimuth about the sample normal; SRn = 120°: plate vertical, tab up | usable 60 … 180° |
| SRz | rotation about the vertical; SRz = 0: plate parallel to the analyzer focal plane | usable −25 … +10° |
| PIX, PIY | piezo stage, 0 … 300 µm, centre 150 µm | – |

At the start orientation a plate point (x, y) comes onto the beam at **ST = ST0 − x, SZ = SZ0 − y**, and a sample of
height H is in the analyzer focus at **SN = SN_f + H** (ST0, SZ0, SN_f come from the configuration). The motor fields
refuse values outside the travel ranges.

**Plate tilted in the holder.** The plate can sit tilted in its holder (*Plate tilt along u / v* in
*Configuration…*, in degrees; u, v are the plate's x, y): the plate surface rises towards the analyzer by
sin(tilt) per mm along +x / +y, and the tilt turns with SRn and the piezo like the plate. The tilt is a property of
the sample stage, not of the optic: the newest tilt measured is used with every configuration, capillary and zone
plate, older ones too (*Configuration…* says which configuration it comes from). Measured on 2026-11-27: −0.26° along
x and +1.60° along y; a sample 3 mm higher on the plate (+y) is
then in focus at an SN 0.084 mm larger than one at the centre. QuickAlignment takes this into account everywhere:
the SN of a height H is computed at the sample's x, y (start positions, *Set SN by eye*, the SN hint of Stage &
Optics), the positions after a rotation follow the tilted plate, and the Brillouin-zone tools start from the tilted
plate normal. 0 means the plate sits flat. The tilt belongs to one mounting of the plate: after the plate is taken
out and put back, the staff measure it again.

## Samples tab: drawing the plate

![Samples tab](images/guide/samples_tab.png)

The picture shows the plate of the example after *From photo…* (next section): the substrate SampleA with its device
D1 (selected, blue marker). The red cross is the plate centre (x = y = 0); the grey frame is the
sample area (gating plate: 11 × 10.5 mm above the contact block).

- **Draw a sample**: drag on an empty part of the plate. **Move** it by dragging it, **resize** it by dragging an edge
  or corner (mouse positions are rounded to 0.1 mm). Or press *Add sample* and type the values.
- **Table**: name, x, y, length L, width W and height H can be typed exactly (typed values are not rounded).
  *Default H* is the height of new samples (0.525 mm: a standard Si wafer). *Type* says *sample*, or *substrate (n)*
  with the number of its devices.
- **Devices on a substrate**: select the substrate, press *Add device*, choose the two reference edges (*X ref*
  left/right, *Y ref* bottom/top) and the distances dx, dy to the device centre, or drag the blue marker. The table
  and the line under it also give the device position x, y on the plate. Devices move with their substrate. A
  substrate with devices is listed by its devices only in the target lists (e.g. *SampleA/D1*).
- **Device from photo…**: adds devices to the selected substrate from a microscope photo, without finding the samples
  again. As in [tab 2](#tab-2-devices-from-a-second-photo), the same direction drawn on both (e.g. along an edge of the
  substrate) sets the orientation, then point pairs on the corners of the substrate as drawn and the devices
  already on it (clicks snap to them) set the scale and the position by least squares, without distorting the photo
  (or match on a plate photo used earlier while the program runs); the devices clicked are added, those already there
  are not changed.
- **Status**: `ok`, or what is wrong (not on the sample area at all, overlapping, device outside its substrate). Red
  items on the drawing have a problem. A substrate larger than the riser that hangs past its edge, as a wafer often
  does, is no problem: `ok; extends past the sample area edge`, not red.
- Wheel = zoom, middle drag = pan, right click = whole plate, Del = delete the selection (*Delete selected*). The
  line at the bottom gives the plate coordinates under the mouse.

### Samples from a photo

Instead of drawing, the samples can be found on a photo of the plate (sample side; a phone photo or UHV chamber
viewport photo is fine). Press **From photo…**. The program first asks how the photo(s) were taken and opens the
matching window:

![How were the plate photo(s) taken?](images/guide/photo_question.png)

1. **Top view**: a single photo taken from straight above; the auto riser corner finder or four (or two neighbouring)
   riser corners register it (steps below). If the photo does not show the whole riser, see
   [Top view showing only part of the riser](#top-view-showing-only-part-of-the-riser).
2. **At an angle (3D)**: a single oblique photo (taken in the UHV chamber or with a phone); the four riser corners plus
   at least two other plate corners (≥ 1.5 mm below the riser top) fit a 7-DOF zoom-invariant physical camera
   with live height-parallax correction; see [Photo at an angle](#photo-at-an-angle).
3. **Two chamber photos (measure H)**: a near-front Photo 1 and a twisted oblique Photo 2 (taken at any viewport zoom,
   without needing the top tab) measure **unknown sample heights H** (e.g. after cleaving) via an epipolar height ruler
   and two-view triangulation; see
   [Two chamber photos: measuring an unknown sample height H](#two-chamber-photos-measuring-an-unknown-sample-height-h).

<div class="demo-row">
<div class="demo-media">

![Animated walkthrough: drawing a sample box on the mapped plate photo](images/guide/anim/02_photo_samples.gif)

</div>
<div class="demo-notes">

**Walkthrough — Plate photo to sample box**

1. With the 4 riser corners placed, the photo is mapped onto the **Plate model** (right).
2. Drag a box over each sample on the right view (`SampleA`).
3. Rename the sample in the table, check its height **H (mm)**, then click **Add to plate** (or open **Tab 2** for devices).

</div>
</div>

1. *Open photo…* (or a photo used earlier while the program runs, or kept with the session opened, with its points,
   from *recent photos…*: see [Sessions, plate and configuration](#sessions-plate-and-configuration)). The right
   view shows the plate model with the four corners of the sample area numbered **1–4**; the one to click next is
   **red**. Click that point on the photo, then the next red one (1 top left, 2 top right on the tab side, 3 bottom
   right, 4 bottom left; gating plate: 3 and 4 are where the sample area meets the contact block). Wheel = zoom (zoom
   in as far as needed to place the point), middle drag = pan, right click = whole photo; drag the markers afterwards
   to refine. *Undo last point* (Ctrl+Z) removes the last one, *Clear all points* starts again.
2. The photo is mapped onto the plate model (right view, blue outlines). Check that the outlines lie on the plate.
   The cursor shows plate coordinates (x, y in mm) in the right view and on the photo.
3. **Draw a box on each sample** in the right view (*Draw box on plate model*, on by default): drag from one corner of
   the sample to the opposite one, on the photo now lying under the plate model (*photo opacity* fades it). Boxes are
   rounded to 0.05 mm. A click selects a box (Ctrl + click: several); **Delete selected** (or Del) removes it,
   **Merge selected** joins boxes drawn on the pieces of one sample, *Remove all boxes* starts again. In the example
   one box is drawn on the substrate (green); its name is typed in the table (S1 → SampleA); the *Devices* column
   counts the devices marked in tab 2.
4. Check the boxes against the photo once more: every box in the list is added.
5. Enter the **height H** (it cannot be seen from above; default: *Default H*), per sample in the table or with *Set H
   of all*.
6. Optionally locate the devices on a second photo (tab 2, below), then press **Add to plate**. *Remove the samples
   already on the plate* replaces the present ones.

The boxes are in plate coordinates; they can then be moved, resized and given devices like drawn samples. The accuracy is set by the corner clicks (about 0.1–0.3 mm); *Fine tunings by ZPS/CPS* in the
Stage & Optics tab corrects the rest. Everything runs on the computer, nothing is sent anywhere.

**Placing the corners well.** The corners are those of the **raised part** (riser top = sample area), not of the
wider back plate below it. A worn or rounded corner is placed where the two straight edges, extended, meet. Check in
the right view that the blue outline follows the riser edges and the back plate all round: if one corner is off, the
whole plate is distorted.

#### Corners found from a box around the riser

For a top view, after *Open photo…* a window opens to find the four corners for you:

<div class="demo-row">
<div class="demo-media">

![Animated walkthrough: finding the four riser corners from a box](images/guide/anim/01_find_riser.gif)

</div>
<div class="demo-notes">

**Walkthrough — Auto-find the 4 riser corners**

1. **Drag on the photo** like a dial to turn the plate upright along the dashed grid lines (hold `Shift` for 15° steps).
2. Click **Draw box** and drag a red rectangle closely around the 4 riser edges.
3. Release to detect the **green corners 1–4**, check them visually, and click **Use these corners**.

</div>
</div>

1. **Turn the photo until the plate is upright** (tab up, its edges along the dashed lines): **drag on the photo**, as
   one turns a dial; hold Shift for 15° steps. The angle can also be typed at the top.
2. Press **Draw box**, then **drag a box close around the riser** (the sample area): each side a few pixels outside
   its edge. The edge is looked
   for just inside the box line, as the strongest edge that runs straight along the whole side, so paint, samples
   and wires do not mislead it. The plate outline outside the box and the edges of a sample further inside are left
   out.
3. On release the corners are found (a fraction of a pixel on the photos tested) and drawn in green, numbered in the
   click order; a drag turns the photo again, and the button now reads **Redraw box**. Check the corners against the
   riser edges (wheel = zoom).
   - **Use these corners**: the window closes, and the corners are placed on the photo, where the plate model is
     mapped as with clicked corners. Drag a corner there to correct it, or press **Discard found corners** to click
     the four corners by hand. *Find corners from a box…* opens the window again.
   - **Redraw box** (then drag a new box), or turn the photo again: the box and the corners found are removed.
   - **Cancel**: the window closes without corners; click them as described in step 1 below.

If no riser is found in the box, the window says so: check that the plate is upright and draw the box again, closer to
the riser.

**A substrate (e.g. a wafer) lying over a riser edge** hides that edge where it covers it. Covering **less than half**
of a side, it does not matter: the edge still runs straight along most of the side. Covering **more than half**, the
program cannot tell the riser edge from the substrate edge, and does not notice it: it may take the substrate edge for
the riser edge when that lies within about 0.5 mm of it (hanging just past it, or just inside the riser), or find a
wrong line when the substrate hangs well past it. Check that side: drag the corners in the photo window, or press
*Cancel* and click the corners by hand. When a whole side is hidden, its two corners cannot be seen at all: use the
two corners of the opposite side and the two side edges instead ([below](#top-view-showing-only-part-of-the-riser)).

Two more examples, on phone photos of other plates: a gating plate taken slightly tilted (the speckled riser surface
and silver paint do not mislead the edges), and a standard plate mounted in the chamber, seen from the front with an
out-of-focus foreground:

![Gating plate, tilted phone photo: the four corners found](images/guide/photo_find_riser_tilted.png)

![Standard plate mounted in the chamber: the four corners found](images/guide/photo_find_riser_mounted.png)

**A riser not all on the photo** is found the same way: draw the box past the photo border where the riser goes off
it. Each side is looked for on its part on the photo only, and the program decides by itself what it has:
- **every side of the box partly on the photo** (a corner cut off): the four corners, a corner off the photo being
  where its two edges meet. The more of it is cut, the shorter its edges on the photo, the less precise it is: check
  it;
- **one side of the box all off the photo**: only two corners are on it. They are found with the two side edges
  (points **a**, **b**), and the photo window takes them in its two-corner mode
  ([below](#top-view-showing-only-part-of-the-riser)) without asking;
- two sides or more all off the photo: fewer than two corners, refused.

![A riser cut by the photo border: two corners and the side edges found](images/guide/photo_find_riser_cut.png)

#### Top view showing only part of the riser

When the photo is taken from straight above but does not show the whole riser (a close-up, a microscope at low
magnification), press **Riser not all on the photo?…** and click, on the drawing of the riser, the **two neighbouring
corners** that are on the photo (the two ends of one edge; opposite corners are refused). Back in the window, click
them on the photo in the order **1, 2**: while you place point 2 a dashed line follows the cursor from point 1, so it
can be laid along the edge first.

![Top view with two riser corners](images/guide/photo_two_corners.png)

The two **side edges** that start at these corners are then drawn on the photo (orange, dashed), each with a point
**a**, **b**, placed where the two corners predict the edge; the blue outline shows the whole riser. If the outline or
a side edge does not follow the riser on the photo, drag **a** or **b** onto the real edge (anywhere along it: only
its distance across the edge counts) or drag the corners. The photo is turned, scaled and shifted (never distorted)
so that the corners and the edge points agree as well as possible (least squares); the instruction line gives how well
they agree (µm rms, *Large: check the points* above 50 µm). A point you dragged stays where you put it; the others
follow the corners. **Back to 4 corners** returns to the usual four corners.

This only works for a photo really taken from above (a camera on a stand or the microscope): a tilt of a few degrees
is not corrected and moves the positions by up to about 0.1 mm at the far end of the riser.

#### Photo at an angle

Four corners map the plane of the riser top exactly from any angle, but on an oblique photo things at other heights (a
thick sample, the back plate) appear shifted by parallax (about h · tan θ, e.g. 0.4 mm for a 0.5 mm sample
at 40°). Choose **At an angle (3D)** for a single oblique photo taken either through a **UHV chamber viewport** or with
a **phone**:

1. Click the four riser corners **1–4** on the photo as usual.
2. Mark **at least two other plate corners at least 1.5 mm below the riser top**, each **first on the photo, then on
   the plate model** (right view). The known corners are the small **grey circles** (their names and heights are in the
   tooltips): back plate corners, **riser base inner corners**, **neck-to-plate junctions**, chamfer ends, and tab
   corners. In the UHV chamber, where the wobble stick hides the top tab, use the back plate, riser base, and neck
   junctions instead. On the gating plate, the contact block corners sit only 0.2 mm above the riser and do not count
   towards the 1.5 mm height baseline. Pairs are numbered **5, 6, …** (magenta) on both views. *Undo last point* removes
   the model point of the last pair, then its photo point; *Clear corner pairs* removes them all (the riser corners
   stay).
3. With two or more valid off-riser pairs, QuickAlignment fits a **7-DOF zoom-invariant physical pinhole camera**
   (works at arbitrary viewport zoom without EXIF metadata, and avoids the non-physical distortion of unconstrained DLT).
   The blue back-plate outline is drawn at both its top face (`1.1 mm`, solid) and bottom face (`0 mm`, dashed), and the
   instruction bar reports the fit residual (px rms), camera tilt angle, and height-parallax sensitivity (mm per 1 mm
   of H).
4. **Draw sample boxes and enter H**: drawing a box around a sample's visible top surface in the right view
   automatically removes viewing parallax at its height **H**. Editing **H** in the table (or pressing *Set H of all*)
   **immediately updates x, y, L, W** in the table, moves the green box to the true plate position (leaving a faint
   dashed outline where it appeared at H = 0), draws the **3D sample prism** on the left photo (top surface solid,
   base footprint dashed, vertical edges), and rectifies Step 2's device-matching crop at `w = top + H`.

![Photo at an angle (3D camera with live height parallax and 3D sample prism)](images/guide/photo_angle.png)

A single oblique photo still needs **H** to be entered (one view cannot measure height; an error ΔH shifts x, y by
about ΔH · tan θ). When H is unknown — for example after cleaving a crystal in UHV — use two chamber photos instead
([below](#two-chamber-photos-measuring-an-unknown-sample-height-h)).

#### Two chamber photos: measuring an unknown sample height H

When a sample's height **H** is unknown (e.g. a freshly cleaved crystal in UHV) and the wobble stick grips the plate
tab, take **two photos through the viewport** at two wobble-stick angles (the camera zoom may be changed freely between
the two shots):

- **Photo 1 (near-front view)**: roughly facing the plate (small tilt), used to outline the samples clearly.
- **Photo 2 (twisted oblique view)**: rotate the wobble stick by roughly **25°–45°** so tall samples shift noticeably
  relative to the riser.

Choose **Two chamber photos (measure H)** from *From photo…*:

<div class="demo-row">
<div class="demo-media">

![Animated walkthrough: triangulating unknown sample height H from two chamber photos](images/guide/anim/07_dual_photo_height.gif)

</div>
<div class="demo-notes">

**Walkthrough — Measure unknown H from two chamber photos**

1. **Tab 1 (Photo 1, near-front):** register the plate corners and draw a box on the cleaved crystal (`Cleaved1`).
2. **Tab 2 (Photo 2, oblique):** register the oblique photo; a pink graduated **epipolar height ruler** (`0–4 mm`) appears across the sample.
3. Click the sample's **top surface centre** along the pink ruler to triangulate **H** (`1.858 mm`) and verify the green 3D prism.

</div>
</div>

1. **Step 1 — Photo 1 (near-front) → samples**: open Photo 1 and register the four riser corners (with *Find corners
   from a box…* or by clicking). If Photo 1 itself is tilted by more than ~10°, tick **Photo 1 is also tilted (enable
   3D pairs)** and pair ≥ 2 visible non-tab corners (back plate, riser base, or neck junctions) so full 3D two-view
   triangulation is used. Draw a box on each sample in the right view.

![Two chamber photos — Step 1: near-front Photo 1 registered with non-tab corners and a box drawn on the cleaved crystal](images/guide/photo_dual_step1.png)

2. **Step 2 — Photo 2 (oblique) → measure H**: switch to tab 2, open Photo 2, click the four riser corners **1–4**, and
   pair **≥ 2 non-tab plate corners** (≥ 1.5 mm below the riser top, e.g. back plate and riser base).
   Once Photo 2's 7-DOF camera is calibrated, **Measure H: click sample top on Photo 2** turns on automatically and a
   pink **graduated epipolar height ruler** (`0, 1, 2, 3, 4 mm`, with 0.5 mm ticks) is drawn across the selected sample
   on Photo 2.
3. **Click the sample's cleaved top surface centre** along (or close to) its epipolar ruler on Photo 2. QuickAlignment
   triangulates the height **H** jointly with Photo 1, removes parallax from `(x, y, L, W)`, records `2-view (X.X px)`
   in the **H source** column, and overlays the **green 3D sample prism** on both photos so you can verify by eye that
   its top face and base match the crystal. Repeat for any other samples via the *Sample* drop-down (or click again to
   refine; *Clear measured H* reverts to manual H).

![Two chamber photos — Step 2: oblique Photo 2 with pink epipolar height ruler, clicked top surface, 3D sample prism, and triangulated H = 1.858 mm](images/guide/photo_dual_step2.png)

4. **Step 3 — Devices (microscope photo)** *(optional)*: switch to tab 3 to locate devices on a substrate; the plate
   crop is rectified at the triangulated height **H**. Press **Add to plate** when done.

#### Tab 2: devices from a second photo

The plate photo shows where a substrate is, but usually not its devices; a closer photo (microscope, camera) shows the
devices but often not the substrate edges, and it is often not turned the same way as the plate photo. The two photos
are matched in two steps: the same direction drawn on both sets the orientation, then points marked on both set the
scale and the position:

<div class="demo-row">
<div class="demo-media">

![Animated walkthrough: matching a microscope photo to locate device D1](images/guide/anim/03_photo_devices.gif)

</div>
<div class="demo-notes">

**Walkthrough — Locate devices on a microscope photo**

1. **Step 1 (direction):** click two points **A → B** along the same straight feature on both the plate photo (left) and microscope photo (right).
2. **Step 2 (point pairs):** click at least **2 matching features** on left then right; the orange substrate outline snaps onto the microscope photo.
3. **Step 3 (mark devices):** select **Step 3 mark devices** and click each device (`D1`) to add its exact plate coordinates.

</div>
</div>

1. Choose the **substrate** (or select its box in tab 1). The left view shows the plate photo around it, already in
   plate coordinates. **Open device photo…** (right view).
2. *Step 1 draw the same direction on both*: on each photo, click two points **A**, **B** along a straight feature seen
   on both (a substrate edge, a long pattern line, or the axis through two features), first on the left, then on the
   device photo. **Only the direction counts**: A and B need not be the same places on the two photos (an edge longer
   than the device photo is fine), but A → B should point the same way on both (pointing the other way still works:
   the photo is then turned by 180° more). Take the points far apart: the farther, the more precise the angle. The
   direction lines (dashed, magenta) give the angle of the device photo on the plate; drag their points to adjust, a
   third click on one side draws the line again there. When both are drawn, Step 2 is selected.
3. *Step 2 mark the same point on both*: click a feature on the left that you also see on the device photo (a paint
   dot, a pattern corner, a scratch), then the same feature on the right; numbered markers, draggable. At least 2 pairs
   are needed. The device photo is only **turned (by the direction), scaled and shifted**, never distorted: the scale and
   the shift are those for which the total mismatch of all the pairs is the smallest (least squares). The plate photo
   has a low resolution, so every click there is a little off: more pairs average these errors out, instead of bending
   the photo as a fit through every point would. The line above the views gives the angle, the scale (µm per pixel),
   the mismatch of the points (µm rms) and the point that is the farthest off: a large mismatch shows a wrong point.
   With 3 pairs or more, it also warns when the points alone would turn the photo by more than 2° from the direction
   (the direction lines probably do not follow the same feature on both). The substrate outline (orange) is drawn on the device photo as a
   check.
4. *Step 3 mark devices*: click on each device in the device photo (or on the left). The table gives its plate
   position, its substrate and dx, dy from the left / bottom substrate edges; rename the devices there, delete wrong
   ones. Devices have no height: they are on the surface of their substrate.
5. Another device photo (for another substrate, or another part) can be opened: the devices already marked keep their
   positions, the direction and the points start again. *Undo last point* (Ctrl+Z) removes the last point clicked (a
   point of a direction line when there are no pairs); *Clear all points* removes the direction lines and the pairs. *Add to plate* adds each device
   to the sample it lies on (devices on no sample are left out).

In the example the device photo is a microscope picture of the centre of SampleA.
Two features are seen on both photos: the silver paint dot above the centre (a black blob under the microscope) and
the round hole of the electrode pattern (the purple disc). The direction is drawn along the channel axis, from the
dot (A) to the hole (B), and the same two features are the point pairs **1** and **2**. D1 is then clicked on the flake of the
channel between them: x = 1.712, y = 3.090 mm. With only two pairs the mismatch is always 0 µm; a third pair, when
one is visible, checks the match and averages the clicking errors.

The accuracy is that of the plate photo (corner clicks, 0.1–0.3 mm) plus the point matching.

#### Set SN by eye (H not known, rough)

The height H of a sample is often not known or not measured. Below the table, *Set SN by eye*: drive the sample top
surface onto the **camera reference line** (the analyzer focal plane) at SRn = 120°, SRz = 0°, choose the sample, type
the **SN read there** and press **Set SN by eye**. H is computed from this SN and SN_f of the configuration (by eye:
about ±0.05 mm); the line below lists the samples set. *Bring target onto the beam* then keeps this SN for the targets
of that sample (exact at SRn = 120°, SRz = 0°), and the start positions mark it *(by eye)*. Typing H by hand in the
table drops it. This is rough: once the sample is found in focus, *Fine tunings by ZPS/CPS* (Stage & Optics tab)
corrects H precisely.

**Which SN is used.** When H is known exactly (e.g. a wafer of known thickness), the SN follows from it and need not
be set by eye: for the sample chosen, the line under the SN field says in red *If H = … mm of S1 is exact, its SN is
… mm (from H and SN_f; used for the start positions). If H is not exact, correct it with Set SN by eye.* (SN = SN_f +
plate top − 5.0 + H.) The start positions use **the SN from H** (marked *(from H)*, or *(exact H)* once H is confirmed
exact in Stage & Optics: the line then turns green) **unless an SN was set by eye**: then that SN is used (marked *(by
eye)*, the line green: *the SN set by eye … is used*).

When all samples are drawn, press **Samples placed → Stage**. If a sample has an SN set by eye, or an SN is typed in
the field but not set, you are asked first whether this is the SN at which the top surface is on the reference line;
*No* (set values) or *Cancel* (typed value) keeps you on the tab to correct it.

## Stage & Optics tab: going to a sample

<div class="demo-row">
<div class="demo-media">

![Animated walkthrough: Stage & Optics — Bring target onto the beam, plate photo overlay, and Fine tunings](images/guide/anim/04_stage_bring_and_fine_tune.gif)

</div>
<div class="demo-notes">

**Walkthrough — Go to a sample & fine-tune**

1. Pick the **Target** (`SampleA/D1`) and click **Bring target onto the beam** to get its start ST / SZ / SN and optic focus.
2. Optionally tick **Plate photo on the riser** (bottom right) to overlay your real plate photo on the sample-plane view.
3. Once the sample is found on the beam and focused, enter the measured stage & optic positions and click **Fine tunings by ZPS/CPS** to correct the drawing and height.

</div>
</div>

The green box lists, for every sample and device, the **ST / SZ / SN at the start orientation** (SRn = 120°,
SRz = 0°, PIX = PIY = 150 µm) that put its centre on the beam in the analyzer focus. In the example D1 is listed at
ST = −2.662, SZ = 37.540, SN = 0.000 (*plate centre* is the centre of the back plate, for reference).

1. Enter the current motor positions (absolute values, as on the control system). PIX, PIY are the piezo stage (the
   start positions above are for the piezo centred).
2. Choose a **Target** and press **Bring target onto the beam**: ST and SZ are computed for the entered SN, SRn,
   SRz, with the **piezo centred** (PIX = PIY = 150 µm, even if the fields still hold a scan position from the last
   sample) and **SN kept**, as the stage is usually run. The text below says how far the target then is from the
   analyzer focus along the beam (red above 50 µm: the spectra would be distorted) and the ΔSN that would remove it.
   Only if you judge it too far, press **Correct SN** (box *Analyzer focus (SN)* under the stage): SN, ST, SZ that put
   the target on the analyzer focus (see
   [Correct SN](#correct-sn-putting-the-point-back-on-the-analyzer-focus)). If a motor would leave its range, or
   the plate would touch the optic or the analyzer, nothing is changed and you are told why.
   **Centre the piezo** (next to *Bring target onto the beam*): when the sample shows up in a PIX / PIY scan away
   from 150 / 150 µm, enter that PIX, PIY (and the optic position in focus there) and press it: the ST / SZ that show
   it with the piezo centred at the same SRn, SRz (SN kept) and the refocused optic are put in the fields, as in the
   last step of the Rotate sample tab. In the picture, D1 is
   brought onto the beam at SRn = 120°, SRz = 0°: with SN = 0 kept it is on the analyzer focus.
3. **Focusing optic**: *Type* is the optic in use (zone plate + OSA, or capillary); enter the optic position; press
   **Update schematic & optics**. The schematic shows the beam, the analyzer focus, the optic and the position
   **needed** for focus on the illuminated surface (in the picture the capillary is at 60.04, 59.6926 is needed).
4. **Fine tunings by ZPS/CPS** (how it works: the focal distance of the optic is fixed, so the ZPS / CPS of the
   focus corrects the sample height and brings the sample back onto the analyzer focus): once a sample is found on
   the beam and focused by hand, choose the *Target* the beam is on, enter the stage positions and the optic position
   (ZPS / CPS) where it is in focus and press it. With the configuration's optics reference, the optic position tells
   where along the beam the sample surface is. Then:
   - **Position and H corrected.** At SRz 0 the focus gives where the *Target* really is, independent of the
     rotation axes: Δx and ΔH of its sample and Δy of the plate (see
     [below](#fine-tunings-by-zpscps-at-srz-0-correcting-the-drawing); ΔH to about ±0.014 mm with the zone plate,
     ±0.07 mm with the capillary); you are asked first, and nothing is offered when it is already right (below
     0.001 mm in x, y and 0.002 mm in H). After an SRz turn, H only: if the optic position is
     more than 0.05 mm off the prediction, the program looks for one ΔH that explains the ST, SZ and optic errors
     together (an H error moves ST and the focus together after an SRz turn); if one does (all errors left
     ≤ 0.03 mm) it asks to correct H, otherwise H stays and the result line names the likely causes (plate position →
     this button at SRz 0; SRz axis or SN_f → the beamline staff).
   - **Back onto the analyzer focus.** SN (ST compensating, so the point stays on the beam; SZ kept) brings the
     surface onto the analyzer focal plane, and the optic goes back to the configuration's exact position for the
     analyzer focus. The line under the motors gives the new ST, SZ, SN, ΔSN, ΔST and optic position, and where the
     point is on the plate. Not moved if a motor would leave its range or the plate would touch something (then
     nothing is corrected either).
   - **Target's sample H** (above the button) shows and sets the height of the *Target*'s sample (the same H as in
     the Samples tab; typing it drops an SN set by eye). The line under it says where H comes from: *from the SN set
     by eye* (orange), *the default height of new samples* (red: probably never entered, a common case noticed only
     at the fine tuning) or *exact* (green). **H is exact: do not correct it** (off by default): tick it when the
     height is known precisely, e.g. a Si wafer of known thickness mounted to within 0.02 mm. The fine tuning then
     keeps H and corrects only the photo error: the *Target* is taken where the beam meets its surface at that height
     (Δx of its sample, Δy of the plate), and SN brings that surface onto the analyzer focus. The optic focus is only
     compared with H (shown in the window, flagged above 3 σ); after an SRz turn there is no height check.
   - **Which height wins.** Trust: a known exact H > the ZPS / CPS focus > the SN set by eye. An H is taken as exact
     only once you have confirmed it: ticking *H is exact* (or pressing the button with it ticked) for an H that
     comes from the SN set by eye, is the default or was not confirmed yet asks *Is the sample height exact?* —
     *Yes, H = … is exact*, *Enter the known H…*, or *Cancel* (the box is then unticked and nothing changes). A
     height typed in the H field while *H is exact* is ticked is the known one. The exact H replaces the SN set by
     eye; that SN is then only a check: the result line compares it with the SN that the exact H puts on the
     analyzer focus (more than 0.1 mm apart: check SN_f of the configuration or the mounting). Without *H is exact*
     the focus corrects H as before; if H is still the default or from the SN set by eye, the confirmation window
     reminds you that you can answer *No*, enter the known H, tick *H is exact* and press the button again.
   - **Undo fine tuning** takes back the last fine tuning (or the switch from the SN set by eye to an exact H): the
     sample position and height, the plate offset, the SN set by eye and the stage and optic fields return to what
     they were before it. Pressed again it takes back the
     one before, down to the state before the first fine tuning (e.g. the result of *Set SN by eye*).

   ![Fine tunings by ZPS/CPS: the H of the Target's sample, H is exact, Undo fine tuning](images/guide/fine_tuning_controls.png)

**The schematic** (redrawn only with *Update schematic & optics*):

- *Top view* (beam going up): the plate with its samples (orange) seen from above, the beam (red line, × = beam spot
  on the surface), the analyzer nose (blue) with its acceptance cone (light orange) and its focus (blue +), the
  analyzer focal plane (dashed purple), the optic with its focus (○) and its position. Parts the plate would touch
  are red.
- *Sample plane, front view*: the plate as seen along the beam, turned by SRn; the axes give the ST, SZ that bring
  a point onto the beam at SRz = 0. × = beam spot, blue + = analyzer focus projected on the surface, purple ○ = SRn
  axis. Moving the mouse over it shows (under the views) those ST, SZ, the plate position x, y and the sample there.
- *Plate photo on the riser* (tick box under the views, off by default; grey when there is no registered **near-top-view**
  plate photo for this plate): lays the near-top-view plate photo registered last (top view, or near-front view with
  tilt ≤ 15°; oblique-only 3D photos are excluded to avoid distorted overlays) on the riser of the sample
  plane view, resampled onto the rotated sample plane so it turns cleanly with **SRn**. The samples are then only
  outlined, so the photo shows where each sample and device drawn is on the real plate.

  ![Sample plane with the plate photo on the riser](images/guide/stage_photo_riser.png)

### Fine tunings by ZPS/CPS at SRz 0: correcting the drawing

The photo (or the drawing) is good to 0.1–0.3 mm, so a device is usually found a little away from its listed
position. Once it is really **on the beam and in focus** at SRz = 0°, choose it as *Target*, enter the stage positions
and the optic position (ZPS / CPS) and press **Fine tunings by ZPS/CPS**. The optic's focal distance is fixed, so the
optic position tells where the surface is along the beam: the window asks for confirmation and gives the error of
the drawing (Δx, Δy on the plate, ΔH in height), then *Yes* applies it in two parts (and the stage is then moved
back onto the analyzer focus, see step 4 above):

- **Δy (SZ)** is taken as the **plate** sitting at another height in the sample holder (it does not always go in at the
  same height): the whole plate moves, so the SZ of **every** sample changes by the same amount. The start positions
  show the *plate offset*; above 2.5 mm you are warned to check that the right sample was found. Choosing another
  plate resets it.
- **Δx and ΔH** correct only this sample (with all its devices); the other samples stay. With *H is exact* ticked,
  ΔH is not applied (the window says *H … kept*): only Δx and Δy, from where the beam meets the surface at the known
  height.

All predictions then use the corrected positions (saved with the session); the list of start positions is updated.

![The confirmation window of Fine tunings by ZPS/CPS for D1](images/guide/fine_tuning.png)

In the example D1 is found at ST = −2.4601, SZ = 37.8095, SN = 0 (SRn = 120°, SRz = 0°): it was drawn 0.20 mm too
far right, and the plate is 0.27 mm off in y (it was drawn 0.27 mm too high). H of SampleA is still the default
0.525 mm, so the window ends with the reminder to enter the known thickness if there is one. A Δx or ΔH above 0.3 mm, or the same ST shift for every sample, suggests that the
configuration is outdated: tell the beamline staff. Do it at SRz = 0°: there the focus gives x, y and H without the
rotation axes; after an SRz turn the button corrects H only (when one ΔH explains the errors), because x, y errors
cannot be told apart from rotation-axis errors there. (This replaces the former *Found here* button, which assumed the
sample to be exactly on the analyzer focus instead of reading the focus from the optic.)

### Anti-collision

The top view
draws the analyzer nose (MBS A1, 35 mm from the focus), the zone plate and OSA (thin plates; the OSA stays where it is
when the zone plate refocuses) or the capillary at scale, in red when the plate touches them. *Bring target onto the
beam*, *Correct SN* and the Rotate tab refuse a position where the plate would touch something. Lowering SN brings the
surface towards the optic and the analyzer: SN is limited from below only. ST and SZ are free for a plate parallel to
the focal plane, and limited when SRz tilts it or when something stands out (gating plate screws). The dimensions are
estimates kept in the configuration (the **working distances** of the OSA, zone plate or capillary front from the
focus); only beamline staff change them, in the configuration file (RealSampleCalibration). Keep a safe distance and
watch the camera.

## Rotate sample tab: turning without losing the sample

<div class="demo-row">
<div class="demo-media">

![Animated walkthrough: rotating SampleA/D1 to SRn 92, SRz -24 with Correct SN](images/guide/anim/05_rotate_sample.gif)

</div>
<div class="demo-notes">

**Walkthrough — Rotate without losing the sample**

1. Click **From Stage tab** to copy the current stage and optic positions.
2. Enter the **wanted angles** (`SRn = 92°`, `SRz = −24°`) and click **Compute new position**.
3. Check the analyzer-focus warning (red above `50 µm`) and tick **Correct SN** to bring the point back onto the analyzer focus.
4. Click **Send to Stage & Optics tab** to inspect the rotated plate and updated motors.

</div>
</div>

1. **Current position**: the positions with the point of interest on the beam and in focus, and the optic position
   (*From Stage tab* copies them).
2. **Wanted angles**: the new SRn and SRz (for a Brillouin-zone point, ask the agent: see
   [below](#finding-the-angles-for-a-brillouin-zone-point)).
3. **Compute new position**: ST and SZ with the piezo centred and **SN kept**, and the optic position that refocuses
   (the table gives *now*, *new* and the change Δ). The point followed is the plate point under the beam at the
   current position (*Point:* line: what lies there and its plate x, y). The text says how far the point then is from the analyzer focus, *downstream* (further along the
   beam) or *upstream*, and how far it is now according to the model (red above 50 µm: the spectra would be
   distorted). SRn alone keeps the surface plane; SRz does not.
4. Only if the point is too far from the focus, tick **Correct SN** to see SN, ST, SZ and the optic position that
   put the point **on the analyzer focus** (every new computation starts unticked; see the next section). If a
   motor range does not allow it, the closest reachable position is given with its distance from the focus.
5. **Send to Stage & Optics tab** takes the shown solution (ticked: the corrected one), refused if it is out of range
   or the plate would touch something.
6. **Sample seen off the piezo centre at the new position?** If, at the new position, the sample is found on a
   PIX / PIY map but not at the piezo centre (150 µm), enter the **PIX and PIY where it is seen** and the optic
   position in focus there, and press **Centre the piezo: correct ST / SZ / SN and the optic**. The table gives the
   ST / SZ (SN kept) and the optic position that show it with the piezo centred (the rotations do not change), and
   how far the sample moves along the beam; *Send corrected position to Stage & Optics tab* takes them.
7. **Large SRz: sample off the analyzer focus? Pull it back by the optic position** (step 5 in the tab, folded away
   at the bottom; it unfolds by itself after a computation beyond SRz ±15°). Beyond ±15° step 3 also reminds in
   orange that the **copper braid can pull the sample stage**: on 2026-11-29 it displaced the stage by ~0.1 mm,
   mostly along the beam, from SRz −25° on (once from −15°), kept while SRz stayed large and mostly released back at
   SRz 0. The SN reading then no longer tells whether the sample is on the analyzer focus, but the optic does (fixed
   working distance). Enter the position where the sample is **on the beam and in focus** (*From Stage tab*, or
   *From steps 3 / 4* and then the optic position really in focus) and press **Put it on the analyzer focus: correct
   ST / SN and the optic**. ST and SN move together so that the sample slides along the beam onto the analyzer focus
   (SZ, SRn, SRz, PIX, PIY unchanged); the optic goes to its analyzer-focus position, where the sample should then
   be in focus. This is a **relative move** from the optic position, so it holds even with a displaced stage or an
   unknown sample height (only the optics reference of the configuration enters). If the motor readings and the
   sample height put the sample more than 30 µm elsewhere along the beam than the optic says, the result says so in
   orange (displaced stage, or H off). *Send to Stage & Optics tab* takes the result.

**Example.** D1 is on the beam at SRn = 120°, SRz = 0° (ST = −2.4601, SZ = 37.8095, SN = 0, capillary 59.6926);
wanted: SRn = 92°, SRz = −24°. With SN kept, ST = −6.0561, SZ = 38.9760 and the capillary at 61.7277 put D1 back on
the beam, but 2035 µm downstream of the analyzer focus (red: the spectra would be distorted). With *Correct SN*:
ST = −4.6171, SZ = 38.9760, SN = −1.4390, the capillary unchanged: D1 on the analyzer focus. Ticked, *Send to Stage
& Optics tab*:

![D1 found again after the rotation](images/guide/rotate_found.png)

The Stage tab now shows D1 **found again** at the new angles: in the sample plane view the plate is turned by
SRn = 92° (28° from the start orientation) and the beam spot (×) is on D1, on the analyzer focus (+); the top view
shows the plate turned by SRz = −24°. *Bring target onto the beam* / *Correct SN* there give the same positions.

**Checked on the beamline**: at SRn = 92°, SRz = −24° with SN kept at 0, D1 was found at ST = −6.0479,
SZ = 38.9880, capillary 61.74, within 8 µm, 12 µm and 0.01 of the SN-kept prediction above: the sample is not lost
by the rotation, and the optic position for focus is given with it.

## Correct SN: putting the point back on the analyzer focus

![SN kept and Correct SN after the same rotation](images/guide/correct_sn.png)

The analyzer collects electrons from one fixed point in space, the **analyzer focus** (blue +; the analyzer focal
plane is the "SN = 0" line of the camera). The measured point has to be on the beam **and** at that point.

- **ST and SZ** move the plate across the beam: they bring the point onto the beam line. Where along the beam the
  point then is depends on **SN**, which moves the plate along its normal (at 45° to the beam).
- **SRn** turns the plate about its own normal: the surface stays in its plane, the point stays on the analyzer
  focus once ST, SZ follow it.
- **SRz** turns the plate about a vertical axis that does not pass through the surface (in the present configuration
  it lies about 2.6 mm behind the riser top). With ST, SZ following and **SN kept**, the point stays on the beam but
  slides **along** it, away from the analyzer focus. The optic is refocused onto the point, so the beam spot stays
  small; but the electrons now come from a point off the analyzer focus: energy and angle scales are distorted and
  the intensity drops. Above 50 µm the program writes it in red.
- **Correct SN** moves SN, with ST compensating (SN is not along the beam), so that the point is back **on** the
  analyzer focus. The optic then goes back to where it focuses on the analyzer focus.

In the example (left: SN kept, right: Correct SN, both at SRn = 92°, SRz = −24°) the beam spot on D1 is 2.0 mm
downstream of the analyzer focus with SN kept; SN = −1.439 with ST = −4.617 puts it back, the capillary at 59.6926
as before the turn.

SN is kept by default because the stage is run that way (the surface stays on the camera line, the optic is
refocused), and because *Correct SN* is absolute: it relies on the configuration's SN_f and rotation axes. Use it
when the distance is red, and watch the camera: a lower SN brings the surface towards the optic and the
analyzer (a move into a collision is refused). In the Stage tab, *Correct SN* is a button in its own box (for the chosen target at the entered angles); in the Rotate
tab, a tick box.

## Quick sample rotation: a sample found without any preparation

<div class="demo-row">
<div class="demo-media">

![Animated walkthrough: Quick sample rotation without pre-setup](images/guide/anim/06_quick_rotation.gif)

</div>
<div class="demo-notes">

**Walkthrough — Quick sample rotation (Cav example)**

1. Enter the **current motors** and **optic position (ZPS / CPS)** where the sample is in focus.
2. Type the **wanted angles** (`SRz = −26.9°`) and click **Locate the sample and compute the new position**.
3. If the distance from analyzer focus is red (`> 50 µm`), tick **Correct SN**.
4. If the sample appears off-centre in a piezo scan, enter **PIX / PIY** in step 4 and click **Centre the piezo**.

</div>
</div>

For a sample found on the beam **without any preparation**: no photo, no samples drawn in the Samples tab. Only the
stage positions and the optic position (ZPS / CPS) at which the sample is in focus are entered.

**How it works.** The working distance of the zone plate / capillary does not change, so the optic position in focus
tells where along the beam the sample surface is. With the optics reference and the stage model of the
**configuration in use** this gives where the sample is on the plate (x, y) and its height H, and the rotation is
computed about that point. The tab uses nothing from the other tabs (no samples, no *Fine tunings by ZPS/CPS* correction) and
changes nothing there. The line under the explanation gives the configuration and plate in use and the optics
reference.

1. **Current position**: ST, SZ, SN, SRn, SRz, PIX, PIY with the sample on the beam and in focus, and the optic
   position.
2. **Wanted angles**, then **Locate the sample and compute the new position**.
3. The result: where the sample is on the plate (x, y, H, estimated from the optic focus); the new ST / SZ with
   **SN kept** and the optic position that refocuses; how far the sample is then from the analyzer focus (red above
   50 µm); and, with **Correct SN** ticked, SN, ST, SZ and the optic that put it on the analyzer focus. A position
   out of range or where the plate would touch something is written in red.
4. **Sample seen off the piezo centre**, as in the Rotate sample tab (no *Send* button: the tab stays on its own).

**Save the sample found as a sample configuration.** Once the sample is found (step 1 filled in: on the beam, in
focus), **Save as sample configuration…** (under step 1) asks for its name and saves a sample configuration (a session
file, as *Save*) with this sample on the plate, at the plate position x, y and height H that the optic position in
focus gives (the same estimate as step 3), and the motor positions of step 1. When the plate already has samples, it
asks whether to add the new one to them or to make a configuration of this sample only. The new session is then the
one in use: the window goes to **Stage && Optics** with the sample chosen as target, so *Rotate sample*, *Fine tunings
by ZPS/CPS* and the anti-collision readouts work on it as on a prepared plate (as the Beamtime Assistant of ANTARES-srv
does after *Read the motors now*). Its x, y and H are the estimate of this tab: correct them with *Found here* once the
sample is centred.

Beyond SRz ±15° the result also reminds that the copper braid can pull the stage (see the Rotate sample tab, step 7).
Here the sample is located by the optic anyway: enter the position where it is found in focus and its optic position
in step 1, the same angles in step 2, and tick *Correct SN* to put it back on the analyzer focus.

**Example: Cav, 2026-11-14** (configuration 2026-11-14 17:37:43 capillary, gating plate). The graphene sample Cav was
found at SRn = 120°, SRz = 0° at ST = −4.30, SZ = 36.35, SN = −0.05, capillary CPS 61.38; it had to be turned to
SRz = −26.9° to bring the K point to the slit centre. From the CPS alone the tab places Cav at plate x = 2.779,
y = 4.666 mm, H = 0.840 mm. With SN kept the sample would be 2.7 mm downstream of the analyzer focus (red), with the
capillary refocused at 64.21; with *Correct SN*: ST = −5.3615, SZ = 36.35, SN = −1.9613, capillary 61.51 (back at the
analyzer focus). In step 4, a sample seen at PIX = 127 µm (23 µm off) gives ST −5.3924 with the piezo centred.

**How good it is.** It is an estimate: an error δ of the optics reference moves the point by δ along the beam. For
Cav, whose height was known better from its SN on the camera line (H = 0.748), the full prediction (Stage & Optics /
Rotate tabs) was ST = −5.238, SN = −2.002, and Cav was found there within 27 µm (next section); the quick estimate
is 0.12 mm from it, still well inside one 300 × 300 µm SPEM map. Check the sample on the camera / spectrum at the
new position, and use step 4 to centre it.

## How precise it is: tests at the beamline

Measured with the configurations of the calibrations of November 2026 (beamline reports). Positions are read to ±0.02 mm; deviations were measured on SPEM maps
(300 × 300 µm, 10 µm steps).

| test | rotation | stage moved by | prediction error | focus |
|---|---|---|---|---|
| device D1 (gating plate), 2026-11-14 | SRn 120 → 150, SRz 0 → −10, SN corrected | 0.15 mm ST, 0.09 mm SZ, 0.15 mm SN | **22 µm** | capillary unchanged (61.51), same spectra |
| sample Cav (graphene), 2026-11-14 | SRz 0 → −26.9, SN corrected | 0.94 mm ST, 1.95 mm SN | **27 µm** | capillary unchanged (61.38), same spectra |
| calibration check points, 2026-11-14 | SRn 100, SRn 100 / SRz −5 (predicted before measuring) | – | ≤ **34 µm** | CPS 61.764 predicted, 61.76 found |
| Cav with the zone plate, 2026-11-15 | SRn 140 / SRz −15, SN kept | – | – | ZPS 54.30 predicted, **54.33** found |
| SampleA / D1 (this guide), 2026-10-24 | SRn 120 → 92, SRz 0 → −24, SN kept | 3.6 mm ST, 1.2 mm SZ | **8 µm / 12 µm** (ST / SZ) | capillary 61.73 predicted, 61.74 found |

So, once the first sample is found and corrected (*Fine tunings by ZPS/CPS*), a rotation keeps it **within 50 µm** — on the same
SPEM map — and the optic position (or the SN correction) keeps it **in focus**, even for SRz turns of 25° where the
point would otherwise slide 2–3 mm along the beam. On the photo alone the first sample is found within 0.1–0.3 mm
(D1 on 2026-11-14: 0.10 mm in x and y on a blurred photo). The predictions are only as good as the configuration:
if *Fine tunings by ZPS/CPS* moves a sample by more than 0.3 mm, or several samples by the same amount, tell the beamline staff.

## Finding the angles for a Brillouin-zone point

For 2-D hexagonal crystals, the question *"how much do I turn SRn and SRz so that K is at the centre of the slit,
the slit runs along Γ–K and the deflector stays near 0?"* is answered by the **agent** (tools `align_bz_angles` and
`align_bz_point_to`; there is no window for it in the program). Give it, read on the contour of a map in ARPES viewer
(θ = deflector angle, contour x; φ = angle along the slit, contour y): the SRn / SRz and photon energy of the map,
the angles of **Γ** and of **one K or M point**, the in-plane lattice constant a, the wanted point and slit direction,
and the photon energy of the new measurement. If the angles were read from a raw (uncalibrated) ANTARES **`L4Ang0d8`**
map rather than an `[angle]`-calibrated map in ARPES viewer, also tell the agent the pass energy (and `center_ke` in
Fixed mode) so it removes the `Ek/Ep` angular compression before solving for SRn / SRz. Then enter the SRn / SRz it
gives under *Wanted angles*.

The point is *reachable* when, with the deflector at 0, it is within |θ| ≤ 5° and |φ| ≤ 5° of the slit centre, the
slit within 2° of the wanted line, with SRn 60 … 180° and SRz −25 … +10° (SRz ≤ 0 preferred: the beam is then closer
to the surface normal and the spot smaller).

### When it cannot be reached

The manipulator has **no tilt axis**. A consequence: with a point at the slit centre and the deflector at 0, the
slit always runs along the line from Γ to that point (Γ–K for K). A slit *across* it (K–M, M–K) needs the deflector
at the emission angle of the point (15–20° at 95 eV), which the analyzer cannot do well. The **radial alternative**:
K at the centre with the slit along Γ–K; the deflector direction then runs along K–M, so a short **deflector map**
(|θ| ≤ 5°) gives the K–M cut through K with little distortion.

When the emission angle is too large for the SRz range, a higher photon energy may make the point reachable:

- ANTARES: 30–180 eV with the **capillary**; the **zone plate works at 95 eV only**. Changing the photon energy with
  the zone plate means changing to the capillary (realignment, capillary configuration).
- If SRn is the limit, the sample has to be **turned on the plate** when remounting it.
- If nothing works, the sample has to be remounted, or another, equivalent point chosen.

| example (E_F, work function 4.5 eV) | emission angle of K at 30 / 95 / 180 eV | K, slit along Γ–K |
|---|---|---|
| WSe2, a = 3.282 Å, Γ–K = 1.28 Å⁻¹ | 29.6° / 15.2° / 10.8° | reachable at 95 eV with SRz ≈ −15° |
| graphene, a = 2.46 Å, Γ–K = 1.70 Å⁻¹ | 41.2° / 20.4° / 14.5° | 95 eV: SRz ≈ −20°; 30 eV: not reachable (needs ≥ ~61 eV) |

The signs between the stage and the ARPES viewer contour have been checked once (deflector sign, 2026-09); on the
first use of a new kind of measurement, check that the point appears where the agent says it will.

## Sessions, plate and configuration

- **New / Open… / Save** (toolbar): a session holds the plate, the samples and devices (with their corrections) and
  the motor positions, in one JSON file. The first *Save* asks for the file name. Files are written safely: if
  saving fails (disk full, no permission), the previous file stays intact and a message tells you why.
- **Photos kept with the session.** Every save (also *Save as sample configuration…*) keeps the plate photos used in
  this run, with the corners and points clicked on them, and the device photos in a folder next to the session file:
  `<file name>_photos` (for `flake.json`, `flake_photos`). *Open…* (or opening the file at start-up) puts them back in
  the *recent photos…* lists of the photo windows, even after the program was closed: more samples or devices can be
  added from them without looking for the photo files or clicking the corners again, and the plate photo can be laid
  on the riser in Stage & Optics. The status bar says how many photos came back. The session file lists the photos
  by their place in that folder, so **move or copy the file and its folder together** (another folder, another
  computer): they are still found. A photo changed or missing since is left out (the status bar says which). The plate
  photo resampled on the riser is also kept **inside** the session file: it is still shown on the riser when the
  folder is gone. The Beamtime Assistant (ANTARES-srv) reads the same photos when it opens the session. A folder saved
  by QuickAlignment is kept **two weeks** after its last save, then deleted when a session in the same folder is saved
  or opened; save the session again to keep it longer (folders saved by the Beamtime Assistant are not deleted).
- **Change plate…**: another plate; the samples are kept and misplaced ones are flagged.
- **Configuration…**: read-only view of the configuration in use (stage constants, the plate tilt and optics
  reference), made by the beamline staff. An older configuration can be chosen for this session. Under *Motor limits* the min / max of
  ST, SZ, SN, SRn and SRz can be changed by hand (*Defaults* restores the built-in ones); *Apply limits* uses them for
  the input fields, the out-of-range and the anti-collision checks, and saves them in `configs/motor_limits.json`
  for the next starts.

![Configuration window](images/guide/configuration_dialog.png)

## A typical beamtime

1. Start QuickAlignment, confirm plate and optic.
2. Mark the samples on your mounting photo (*From photo…*), locate the devices on a microscope photo (tab 2), or draw
   them; or open the session prepared before the beamtime. Press *Samples placed → Stage*. (No time for this? Find
   the sample on the beam and use the *Quick sample rotation* tab.)
3. Go to the first sample or device with the listed ST / SZ / SN (SRn = 120°, SRz = 0°); find it with the beam
   (camera, photoemission map).
4. *Fine tunings by ZPS/CPS*: correct its position. The others now come out right too.
5. Measure a map at SRn = 120°, SRz = 0°; read Γ and one K / M point in ARPES viewer.
6. Ask the agent for the BZ point angles → *Wanted angles* → *Compute new position* (tick *Correct SN* if the point is
   more than 50 µm from the analyzer focus) → *Send to Stage & Optics tab*. If the sample is then seen off the
   piezo centre on a map, step 6 of the Rotate tab centres it.
7. Save the session.

## Messages and what to do

| message | meaning / what to do |
|---|---|
| *Out of range: ST = … (range …)* | the point cannot be reached at these angles; choose other angles or use the corrected solution; if the stage really travels further, set the limits in *Configuration… → Motor limits* |
| *Collision: the plate would touch …* | at that position the plate (or a sample, a screw) would hit the optic or the analyzer; nothing is changed: choose another position, or move the optic back |
| *… in the analyzer acceptance cone: it would shadow the electrons* | the optic stands in the path of the electrons to the analyzer; move it out |
| *… µm from the analyzer focus* (red) | after an SRz turn the point left the focal plane: tick *Correct SN* |
| *Correct the plate / sample position and height?* (*… position?* with *H is exact*) | *Fine tunings by ZPS/CPS*: check the positions and the device; *Yes* moves the plate by Δy (all samples) and the sample by Δx, ΔH |
| *Fine tunings by ZPS/CPS* moves a sample by > 0.3 mm | the drawing was off, or the configuration is outdated (motors re-homed): ask the staff |
| *The beam misses the plate* | ST / SZ do not put the beam on the plate |
| *Check the input: Γ–K on the map is …* | lattice constant, point or photon energy does not match the map |
| *An unexpected error occurred* | the program keeps running; check the last result, save the session and send the details to the staff |

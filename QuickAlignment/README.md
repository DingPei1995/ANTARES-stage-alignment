# QuickAlignment — technical reference

Find samples on the ANTARES sample plate and compute the stage / optic positions that bring them onto the beam,
also after rotating SRn / SRz. User guide: [Interactive HTML (animated GIFs)](https://dingpei1995.github.io/ANTARES-stage-alignment/QuickAlignment/docs/QuickAlignment_user_guide_en.html) · [PDF](docs/pdf/QuickAlignment_user_guide_en.pdf)
(source `docs/USER_GUIDE_en.md`). Photo-alignment walkthrough (three photo methods & beamline tips):
[PDF](docs/pdf/QuickAlignment_photo_alignment_walkthrough_en.pdf).

Code: `src/quickalignment/` (shared with the calibrations): `core/` (plate geometry, stage model, anti-collision,
configurations, sessions), `alignment/` (photo, rotation, Brillouin-zone targets), `ui/` (windows). Agent / MCP
access to the same functions: [`../Agent/README.md`](../Agent/README.md) (tools `align_*`).

## Run

```bash
pip install -r requirements.txt     # PyQt5 (or PySide6), numpy, matplotlib
```

Double-click **`QuickAlignment.py`** in this folder (Windows: `QuickAlignment.pyw` starts without a console window),
or run `python QuickAlignment/QuickAlignment.py [session.json]` from the repository root.
At start-up the program asks which sample plate is mounted (standard Ta plate, gating plate or custom
plate; *Change plate…* in the toolbar switches later) and which focusing optic is used (zone plate + OSA or
capillary), then loads the most recently written configuration for that optic from `configs/` (see below). New / Open / Save store the experiment (plate, samples, devices, motor positions)
in one JSON file; the first *Save* asks for the file name. Every save (also *Save as sample configuration…*)
keeps the plate (sample) photos used in this run, with the points clicked on them, and the device photos in a
subfolder next to the file, `<file name>_photos/`; opening the file again, even after the program was closed, puts
them back in the *recent photos…* lists, so samples or devices can be added from them without looking for the photos
or clicking the corners again. The session file lists the photos by relative path (with a sha256 and their
registration), so the file and its folder can be moved or copied together, and it keeps the plate photo resampled on
the riser inside it (shown even when the folder is gone). The agent API (`save_session` / `load_session`, used by
ANTARES-srv's Beamtime Assistant) writes and reads the same. A folder saved by QuickAlignment's windows is deleted two
weeks after its last save (when a session in the same folder is saved or opened); other folders are never deleted.
Format: `src/quickalignment/core/session.py` (`SessionPhoto`, `RiserPhoto`).

![Plate and optic at start-up](docs/images/guide/setup_dialog.png)

### Configuration files (`configs/`)

- `calibration_YYYY-MM-DD_HHMMSS_<optic>.json`: written by beamline staff with RealSampleCalibration, one file
  per calibration.
- QuickAlignment only reads them: it asks nothing and writes no configuration.
- At start-up the newest of these files (by its time stamp) made with the chosen optic is loaded. If there is
  none for that optic, the stage constants of the newest file are used and the optic position is left
  uncalibrated.

### Samples tab

Positions here are **plate coordinates** (mm on the plate, origin = centre of the back plate, x right,
y up, front view (sample side) with the tab up), not motor positions; the plate dimensions are drawn.

- drag on empty plate → draw a sample; drag a sample → move; drag its edge/corner → resize
- type exact values in the table (x, y, L, W, H); red = outside the sample area or overlapping
- **substrate + devices**: select a sample, press *Add device*; in the device table choose the two
  reference edges (left/right, bottom/top) and the distances dx, dy from them to the device centre,
  or drag the blue marker. Devices follow their substrate when it is moved.
- gating plate: only the 11 × 10.5 mm area above the contact block takes samples
- mouse drawing / moving / resizing is rounded to 0.1 mm; typed values are not rounded.
  *Default H*: height given to new samples, by default a Si wafer substrate (0.525 mm, standard 100 mm wafer).
- *Status* column: `ok`, or what is wrong with the placement (outside the sample area / substrate, overlapping).
- wheel = zoom, middle drag = pan, right click = whole plate again
- **From photo…** (`src/quickalignment/alignment/photo.py`): samples found on a photo of the
  plate (sample side). It first asks whether the photo is a top view or taken at an angle (`ask_top_view` in
  `ui/plate_editor.py`) and opens the window for that case. Top view: the four sample area corners are numbered in
  the plate model (next one in red) and clicked in that order on the photo; a homography maps the photo onto the plate
  model (cursor read-out in plate mm). After *Open photo…* the corners can be found instead
  (`ui/riser_finder.py`, `alignment/riser_edges.py`): the user turns the photo upright and drags a box hugging the
  riser; on each side the strongest edge straight along its whole length (median gradient) in a band just inside the
  box line, refined to a fraction of a pixel, and the corners from the intersections; placed on the photo to be
  checked, dragged or discarded. A top view that does not show the whole riser (*Riser not all on the photo?*):
  two neighbouring corners, then a point on each of the two side edges starting at them (placed by the program,
  dragged onto the real edges by the user); rotation + scale + shift fitted by least squares
  (`two_corner_transform`). The samples are boxes the user draws on the plate model over the mapped photo (rounded to 0.05 mm), then
  deletes / merges; finding them by colour (`detect_samples`, CIELAB ΔE) is left to the agent (`align_detect_samples`).
  H is entered by the user (not visible from above). Photos used while the program runs are kept with their points
  (*recent photos…*, `ui/photo_cache.py`). Tab 2 (`src/quickalignment/ui/device_match.py`): devices located on a second photo
  (microscope) matched to a crop of the plate photo around a substrate in two steps: the same direction drawn on both
  (two points along a substrate edge on each; only the direction counts) sets the in-plane orientation, then ≥ 2
  point pairs marked on both set the scale and the shift by least squares
  (`line_transform` in `alignment/photo.py`: rotation + scale + shift only, the photo is never distorted, more pairs
  average the clicking errors; residual per pair shown); devices have no height and are added to the sample they
  lie on. Photo at an angle: the four sample-area corners, then at least two plate corners at other heights (back
  plate, tab, chamfer, contact block: `reference_points_3d`), each clicked on the photo and then picked on the plate
  model, give a camera model (`camera_matrix` in `alignment/photo.py`) that corrects the perspective at every height. Only numpy + Qt, everything local.
- **Device from photo…**: devices added to a substrate already on the plate from a device photo, matched (same direction,
  then point pairs) on the substrate edges / corners and the devices already on it (or on a plate photo registered earlier in the run);
  `DeviceFromPhotoDialog` in `ui/device_match.py`.
- **Samples placed → Stage**: asks whether all samples are marked on the plate; *Yes* opens the Stage & Optics tab
  with a list of the ST / SZ / SN that put each sample on the analyzer focus at the initial rotation
  (SRn = 120, SRz = 0, PIX = PIY = 150 µm). A substrate carrying devices is listed by its devices only (also in
  the target lists).
- **Fine tunings by ZPS/CPS at SRz 0: correct its sample** (replaces the former *Found here*): once a device is
  found on the beam and in focus, enter its stage and optic (ZPS / CPS) positions in the Stage tab, choose it as
  Target and press the button. The optic's fixed focal distance tells where the surface is: its sample (with all its
  devices) is moved on the plate to where it really is (Δx, ΔH; Δy as the plate offset in the holder: an error of the
  drawing); the other samples and the configuration stay. The list is recomputed and the sample keeps the corrected
  position from then on (saved with the session). *Target's sample H* sets its height; *H is exact* (off by default,
  for a wafer of known thickness) keeps H and corrects x / y only (where the beam meets the surface at that height,
  `core.stage.beam_at_height`). Trust: known exact H > ZPS / CPS focus > SN set by eye: an H from the SN set by eye
  or left at the default is confirmed (or the known one entered) before it is taken as exact; the SN set by eye is
  then kept as a check of SN_f / the mounting. *Undo fine tuning* takes back the last one (step by step, down to the SN set by eye).

![Samples tab](docs/images/guide/samples_tab.png)

### Stage & Optics tab

Positions here are **absolute motor values** (ST, SZ, SN, …, optic).

- enter the stage positions and press **Update schematic & optics** (the schematic is only redrawn on this button)
- *Bring target onto the beam*: computes ST/SZ that put a sample/device on the beam with **SN kept** as entered
  (how the stage is run), keeping SRn, SRz, with the piezo centred (PIX = PIY = 150 µm), and says how far it then is
  from the analyzer focus along the beam (red above 50 µm) and the ΔSN that would remove it. Only if that is too
  far, *Correct SN* (own box under the stage) computes SN/ST/SZ that put it on the analyzer focus. *Centre the piezo*:
  a sample seen in a PIX / PIY scan off 150 / 150 µm gives the ST / SZ (SN kept, same angles) and optic with the
  piezo centred (`rotation.recentre_piezo`, as step 4 of the rotation tabs).
- **photon energy** (field under the optic position, default 95 eV): the configurations, and the fixed focal
  distance of the optic, hold at the photon energy they were measured at (95 eV for every file written before it
  was recorded: `OpticsCalibration.photon_energy`). At another energy every optic position shown is shifted
  (`core/photon_energy.py`, `configs/optics_vs_hv.json`): zone plate focal length ∝ hv (needs the focal length at
  95 eV, `focal_length_mm`, until then only measured points), capillary achromatic; measured points (optic in focus at
  hv minus the prediction at 95 eV, on a target already fine-tuned at 95 eV) take precedence, interpolated between
  them, extrapolated with the model's slope. The OSA has to follow the zone plate; it is not computed.
- **focusing optic** (zone plate + OSA or capillary, only along the beam): its absolute position is read
  from the configuration and can be typed in. The result gives the **absolute optic position** for focus
  on the illuminated surface. *Fine tunings by ZPS/CPS* (the optic's focal distance is fixed, so its position in
  focus corrects the sample height and brings the sample back onto the analyzer focus): with a sample found on the
  beam and in focus at the entered stage and optic (ZPS / CPS) positions, the configuration's optics reference gives
  where the surface is along the beam; SN (ST compensating, SZ kept) brings it onto the analyzer focal plane and the
  optic goes back to the configuration's position for the analyzer focus. At SRz 0 (|SRz| below `HEIGHT_CHECK_SRZ`) the
  focus gives where the Target really is (`core.stage.found_offset` with `y` = the optic focus): Δx and ΔH of its
  sample and Δy of the plate (plate offset), applied after a confirmation (`ui/stage_panel.py: correct_found_at_srz0`;
  nothing is offered below `FOUND_POSITION_MIN` in x, y and `HEIGHT_FOCUS_MIN` in H). *Set SN by eye*
  (Samples tab) is the rough height by eye (SN on the camera line), confirmed at *Samples placed → Stage*. Without
  it the start SN follows from H (SN = SN_f + plate top − 5.0 + H, marked *from H* / *exact H*; a red line next to
  *Set SN by eye* gives that SN and says to set the SN by eye if H is not exact); with it, the SN set by eye (*by eye*).
  After an SRz turn (|SRz| ≥ 0.01°), if the optic is more than 0.05 mm off its prediction for the Target, one height
  change ΔH is fitted to the ST, SZ and optic errors together (`core.stage.fit_height`, weights from
  `realsample.fit.measurement_sigmas`); if it leaves all three within 0.03 mm the user is asked to correct H of the
  target's sample (`ui/stage_panel.py: check_found_height`; `HEIGHT_CHECK_OPTIC`, `HEIGHT_EXPLAIN_TOL` in
  `core/stage.py`). Every correction button:
  [`docs/correction_buttons_en.md`](../docs/correction_buttons_en.md).
- schematic: top view (plate orientation, analyzer and its focal plane, beam, optic with its position and the
  position needed for focus) and the sample plane in front view (SRn rotation; beam spot, analyzer focus and
  SRn axis with a legend in the same colours; axes in absolute ST / SZ). *Plate photo on the riser* (under the
  schematic, off by default, grey when there is none) lays the plate photo registered last for this plate (in this
  run, or kept with the session opened) on the riser: the whole riser, or the part of it the photo shows, resampled
  with the corners clicked on it, the samples outlined on it, to see where each sample and device drawn is on the
  photo

![Sample plane with the plate photo on the riser](docs/images/guide/stage_photo_riser.png)

![Stage & Optics tab](docs/images/guide/stage_tab.png)

### Rotate sample tab

Gives the stage positions that keep a sample point on the beam when the sample is turned.

1. **Current position**: ST, SN, SZ, SRn, SRz, PIX, PIY with the point of interest on the beam and in focus, and
   the zone plate / capillary position (*From Stage tab* copies them).
2. **Wanted angles**: the new SRn and SRz.
3. **New position**: *Compute new position* gives ST and SZ for these angles with the piezo centred
   (PIX = PIY = 150 µm) and SN unchanged (default), and the optic position that refocuses. Below, it says how far
   the point then is from the analyzer focus (model; red above 50 µm, where the data would be distorted: SRn alone
   keeps the surface plane, SRz does not). Ticking *Correct SN* shows the SN, ST, SZ and optic position that put the
   point on the analyzer focus (absolute: relies on ST0 / SZ0 / SN_f and the rotation axes of the configuration);
   every new computation starts unticked (SN kept).
   If a motor range does not allow it, the closest reachable position is given with its distance from the focus.
   *Send to Stage & Optics tab* takes the shown solution (refused if it is out of range).
4. **Sample seen off the piezo centre** (`ui/piezo_box.py`, `rotation.recentre_piezo`): the PIX / PIY at which the
   sample is seen at the new position, and the optic position in focus there, give the ST / SZ (SN kept) and the
   optic that show it with the piezo centred (rotations unchanged); also the ST / SZ / SN that keep it exactly where
   it was found. *Send corrected position to Stage & Optics tab*.

### Quick sample rotation tab (without pre-setup)

`ui/quick_rotation_panel.py`. For a sample found on the beam with nothing prepared (no photo, no samples drawn):
from the stage positions and the optic position (ZPS / CPS) in focus, the optics reference and the stage model of
the configuration in use give the plate point at the optic focus (`stage.focus_point`: x, y and height H); the new
position after the rotation is computed about it (`rotation.relocate(..., point=...)`), SN kept and SN corrected, with
the out-of-range and anti-collision checks, and the piezo step 4 (without *Send*). The tab reads only the
configuration and the plate mounted: no samples, no *Fine tunings by ZPS/CPS* plate offset, and changes nothing in the other tabs.
It is an estimate: an error δ of the optics reference moves the point by δ along the beam (Cav, 2026-11-14: 0.12 mm
from the full prediction, which was found within 27 µm). *Save as sample configuration…* (main window
`save_found_sample`): the sample found as a sample of the plate at that point (optionally added to the samples already
drawn), saved as a session and then used, so Stage & Optics and Rotate sample work on it (as ANTARES-srv's Beamtime
Assistant does after *Read the motors now*).

![Quick sample rotation tab](docs/images/guide/quick_rotation_tab.png)

**Angles for a BZ point** (agent only: `align_bz_angles`, `align_bz_point_to`; no window in the program; 2-D
hexagonal crystals such as graphene, WSe2): which SRn / SRz bring Γ, K (or only K / only K′) or M to the slit centre
with the deflector at 0 and the slit along a high-symmetry line (Γ–K, K–M, Γ–M, M–K). Given to the agent, from a map in ARPES viewer
(θ = deflector, contour x; φ = angle along the slit, contour y): SRn / SRz and photon energy of the map, the angles
of Γ and of one K or M point, the lattice constant (presets), the wanted point and line, the photon energy of the
new measurement and E − E_F of the point (work function 4.5 eV). The sample may be mounted tilted: the Γ angles take
care of it.

- Accepted when, with the deflector at 0, the point is within |θ| ≤ 5° and |φ| ≤ 5° of the slit centre, the slit
  within 2° of the line, with SRn 60 … 180° and SRz −25 … +10° (`src/quickalignment/alignment/bz_target.py`). All equivalent points and both
  SRz senses are listed; SRz ≤ 0 is preferred (beam closer to the surface normal: 45° + SRz), then the smallest turn.
- No tilt axis: with the point at the slit centre and the deflector at 0 the slit always runs along Γ–point
  (Γ–K for K). A slit across it (K–M, M–K) needs the deflector at about the emission angle of the point; the radial
  geometry, where the deflector runs along K–M, with a short deflector map (|θ| ≤ 5°) is the alternative.
- Not reachable: the photon energies (30 … 180 eV, capillary only; the zone plate works at 95 eV only) at which it
  is, or that the sample has to be remounted (turned on the plate by a given angle when SRn is the limit).
- A check of the input: Γ–K (or Γ–M) on the map against the lattice constant, and the tilt of the sample.
- **ANTARES `L4Ang0d8` angular compression**: if the angles were read from a raw (uncalibrated) `L4Ang0d8` map in
  acceleration mode ($E_k / E_p < 1$), pass `lens_mode='L4Ang0d8'` and `pass_energy` (plus `center_ke` for Fixed mode),
  or read angles from the `[angle]`-calibrated map in ARPES viewer (v1.5.1+) so angular compression is removed before
  solving for SRn / SRz.
- The SRn / SRz it gives go into *Wanted angles* of the Rotate sample tab.

The sign conventions between the stage and the ARPES viewer contour (`AnalyzerGeometry`) are to be checked on the
first real use: after turning, the point should appear where the agent says it will.

Motor travel ranges (`MOTOR_SPECS` in `src/quickalignment/core/motors.py`): ST −9 … 9, SN −12 … 65, SZ 35 … 45 mm.
The motor fields do not accept values outside them; *Bring target onto the beam*, *Correct SN* and the Rotate tab warn when a
position would be out of range (e.g. at SRn = 120 a point more than 5 mm above or below the plate centre needs
SZ outside 35 … 45). SN = SN_f (≈ 0) puts the plate surface in the analyzer focal plane; below it a collision with the
optic can come before the SN travel limit (−12), given by the anti-collision check; the analyzer front, 35 mm away, is
beyond the travel.

![Rotate sample tab](docs/images/guide/rotate_tab.png)

### Anti-collision (`src/quickalignment/core/collision.py`)

The plate (back plate, tab, riser, contact block, screws, samples, as boxes sampled on their faces every 0.25 mm)
is checked against simple solids:

- **analyzer (MBS A1)**: from the lens drawing (Detail A): front face 35 mm from the sample centre (the focus), Ø52
  nose 15 mm long, Ø150 body, all metal at least 9.1 mm from the 45° line through the sample centre. Modelled as
  that 45° envelope: a truncated cone on the analyzer axis, front 35 mm from the focus, outer radius 22.13 mm
  (Ø44.3) at the front, widening at 45° to the Ø150 body (length 52.87 mm); on the safe side by up to 11 mm across
  the axis around the end of the nose;
- **zone plate + OSA**: thin plates across the beam. Zone plate (10 × 10 mm, 0.5 mm thick, placeholder size): working
  distance = focal length, proportional to the photon energy (f = D Δr / λ); the ZPS energy coefficient of the
  beamline, −0.256 mm/eV (ZPS 1:1 with the lens), gives f = 0.256 E: 24.32 mm at 95 eV. OSA: the copper shield just in front of the plate, estimated on the design view at 100 eV (no scale; the
  plate and the zone plate distance as references give 1.3 … 5.4 mm): 3.5 mm before the focus where it crosses the
  beam, at the OSA working position (S 80, X 0.5, Z 26.63). Its top view, from a photo of the shield in use, is a bent sheet (`points`: a polyline, 0.2 mm thick, 20 mm
  tall) of four pieces, from the sample side: (1) the shortest, 1 mm, parallel to the plate surface about 1.7 mm in
  front of it; (2) parallel to the zone plate, across the beam (the aperture), the beam through its middle, 2.3 mm
  long; (3) bent upstream on the analyzer side, 20° off the beam axis, so that it stays out of
  the analyzer acceptance cone (30° from the beam axis seen from the focus), 4.4 mm; (4) bent again, 15°, 2.7 mm
  (lengths estimated). The zone plate moves with its motor (ZP_ZS); the **OSA is not moved when the
  zone plate refocuses** (OSA_S stays at ≈ 80.00 in the SampleC / S2 metadata while ZP_ZS changes): it is placed
  before the focus at the configuration's optics reference (≈ the analyzer focus);
- **capillary** (Sigray achromatic ellipsoidal X-ray mirror lens, 30 nm Pt; vendor data: source-to-sample 1.5 m,
  semi-minor axis 4.3 mm, mirror length 14 mm, working distance 7.4 mm, entrance / exit aperture Ø2.01 / Ø1.18 mm;
  `CAPILLARY_SPEC` in `core/collision.py`; 7.2 mm before 2026-12-10): working distance 7.4 mm. Shape from the design
  top and side views, sizes from the chamber top view (scale from the plate, ±10 %), from the focus: a round nose
  3.7 mm wide (front at 7.4 mm, 0.7 mm long), the head chamfered on both sides from 5.4 mm wide at 8.1 mm to 10 mm at
  11.6 mm, the body (10 mm wide, 8 mm tall) to 18.5 mm and a ring 6.8 mm wide. The post and base plate about 20 mm below the beam are not modelled. The
  capillary is one assembly (`group`): one working distance, its front, and all its parts move together.

The optic solids must also stay out of the **analyzer acceptance cone** (±15° about the analyzer axis, i.e. within 30°
of the beam axis seen from the focus): it is drawn in the top view, and the Stage & Optics tab warns when a solid
reaches into it (it would shadow the electrons).

The working distance of every optic solid is kept by beamline staff in the configuration (RealSampleCalibration);
QuickAlignment only reads it.

Each solid is grown by a margin (0.1 mm) and the sampling allowance (0.18 mm). The Stage & Optics tab draws the
solids in the top view at scale (red when touched); `StagePanel.describe_limits` (collision-free range of ST, SN and
SZ, one motor moved) is no longer shown under the motors. *Bring target onto the beam*, *Correct SN* and *Send to Stage & Optics tab* refuse a position
where the plate would touch something, with the optic where it is now or refocused.

Geometry: at 45° incidence a front face of (half) width a at distance d before the focus clears a flat surface in
focus only if a < d (less the margins); lowering SN by ΔSN brings the surface √2 ΔSN closer along the beam and slides
the beam crossing along the plate, so SN is limited from below only, at about ΔSN = (d − a)/√2 if the plate reaches
the contact point (a√2 + ΔSN from the spot). For a flat plate parallel to the focal plane ST and SZ slide the surface in
its own plane: they are limited only when SRz tilts the plate (SRz > 0 brings it closer to the optic) or when
something stands out (gating plate screws). This agrees with experience (ST, SZ nearly free).

A configuration file can give its own solids (missing parts keep the defaults of its optic):

```json
"collision": {"margin": 0.1,
              "analyzer": {"name": "analyzer (MBS A1)", "distance": 35, "tip_radius": 22.13, "half_angle": 45, "length": 52.87},
              "optics": [{"name": "OSA", "distance": 3.5, "points": [[0.71, -1.86], [0, -1.15], [0, 1.15], [4.13, 2.65], [6.74, 3.35]],
                          "thickness": 0.2, "height": 20, "moves": false},
                         {"name": "zone plate", "distance": 24.32, "tip_radius": 5, "length": 0.5, "square": true}]}
```

Not modelled: the sample holder below the plate, the cryostat and shields, the OSA / zone plate mounts beside the
beam, and the zone plate against the OSA when it refocuses.

The SRn axis position on the plate comes from the configuration (`configs/calibration_2026-10-24_170000_zone_plate.json`:
standard plate, zone plate data SampleC 2025-10-01/02, 2.38 mm from the axis). The SRz axis is not calibrated yet for
the standard plate.

Capillary: `configs/calibration_2026-10-24_235500_capillary.json` (gating plate), a joint
fit of two devices on Si (H = 0.525 mm), each measured at two rotations with SN kept at ≈ 0 and the capillary refocused:
SampleA (x 1.51, y 2.82 mm from the photos) at
SRn 120 / SRz −12 (CPS 60.30) and SRn 92 / SRz −24 (CPS 61.74); SampleB (another gating plate, no photo: its position is
fitted) at SRn 120 / SRz −24 (CPS 58.75) and SRn 142 / SRz −24 (CPS 58.48). 12 equations for 9 unknowns, rms 22 µm.
SRz axis 2.59 ± 0.39 mm behind the standard riser top and −0.23 ± 0.23 mm along ST; SRn axis (−0.26, −0.05);
ST0 −0.950, SZ0 40.630; capillary CPS 59.69 on the analyzer focus. ST0 and SN_f cannot be told apart by these data
(no measurement on the analyzer focus): SN_f = −0.525 is taken so that the measured surfaces (SN ≈ 0) were in the
analyzer focal plane. The first configuration from SampleA alone (`…_234000_capillary.json`, ST0 fixed at 0) is
1.3 mm off in ST for SampleB. ST0 agrees with experience (plate centre at ST ≈ −1 without rotation). SZ0 and the
CPS reference probably depend on the capillary alignment (pitch): all four measurements were made after the same
alignment. After realigning the capillary, run RealSampleCalibration with *optics only* (one set at SRn 120 / SRz 0;
SN_f and the axes are kept).

### Configuration window (toolbar *Configuration…*)

Read-only: the configuration in use (time stamp, optic, comment), its constants and optics reference. An
older configuration can be selected for the session. There is no calibration in QuickAlignment: the
configuration comes from RealSampleCalibration (constants fitted and checked within 0.05 mm), and what remains for a sample – mostly the error of drawing it on the plate – is corrected with
*Fine tunings by ZPS/CPS* in the Stage & Optics tab. A configuration error of 0.05 mm, absorbed that way, leaves a few
10 µm at other rotations (tested). If *Fine tunings by ZPS/CPS* has to move a sample by more than 0.3 mm, the program
suggests checking whether the configuration is outdated (motors re-homed): then beamline staff run
RealSampleCalibration.

![Configuration window](docs/images/guide/configuration_dialog.png)

The optic (zone plate + OSA or capillary) is modelled only as a focus point that moves along the beam with
the optic motor. ST, SZ and SRn do not change the surface plane, so they need no optic move; SN, SRz and
the sample height do (moving the surface 1 mm along SN moves the beam spot √2 mm along the beam).

### Sample plates

Both plates share the same back plate (18 × 15.5 × 1.1 mm Ta with tab), which defines the common reference frame.

- **Standard** (SOLEIL drawing "Plaquette avec rehausse"): 11 mm wide raised part, height 5.0 mm (from the back face).
- **Gating** (drawing "Assemblage V7"): same raised part; sample area = upper 10.5 mm of it;
  below it a 6 mm contact block (3 gold pads, 4 screws, top ≈ 5.2 mm, screw heads ≈ 6.0 mm), reaching 1 mm below the plate.
- **Custom** (*Custom plate* in the plate dialog): the standard back plate without its raised part, carrying a
  block centred left–right; enter its length (x), width (y), centre y and height (measured from the back face of
  the plate, like the 5.0 mm of the standard plate; **at least 4.5 mm**: the sample holder has a part standing out
  below the plate that a lower block would bring towards the OSA / capillary; 3.5 and 4.0 mm touch the OSA in the
  anti-collision check, 4.5 mm is free).
  Samples go on the block; the block is saved with the session.
  SN keeps referring to the standard plate: the block top is in focus at `SN = SN_f + (h − 5.0)`, a sample on it at
  `SN = SN_f + (h − 5.0) + H`.

### Geometry conventions (confirmed)

![Geometry](docs/images/geometry_draft_v2.png)

- Top view: beam along +y; the analyzer focal plane runs upper-left → lower-right at 45°; the analyzer sits
  lower-left of the sample.
- **SN** ⟂ analyzer focal plane; SN = SN_f (≈0, calibrated; e.g. −0.1 after maintenance) puts the top of the
  standard plate (height 5.0 mm from the back face) in the analyzer focal plane, whatever plate is mounted; SN = 65 is
  the transfer position. A sample of height H is in focus at `SN = SN_f + H` (custom plate: `SN_f + (h − 5.0) + H`).
  In practice the sample surface is moved onto the line drawn on the camera image ("SN = 0" line, = analyzer
  focal plane), so the SN read there differs from sample to sample; the Stage & Optics result shows which surface
  height H is on that plane at the entered positions.
- **ST** ∥ analyzer focal plane; ST=ST0 (≈0, adjustable) is the plate centre; ST<0 moves the sample upper-left.
- **SZ** vertical; SZ=SZ0 (≈40, adjustable) is the centre; SZ=35 moves the stage 5 mm down.
- **SRn** azimuth about the sample normal; SRn=120 → plate vertical, tab up; increasing SRn = CCW seen from the analyzer.
  Internal angle θ = SRn − 120 (CCW positive). The SRn axis is offset from the plate centre (adjustable a_t, a_z).
- **SRz** about Z; SRz=0 → plate ∥ analyzer focal plane; SRz<0 = CCW seen from above.
  Axis: the centre line of the plate surface at SRn=120, plus a calibration offset.
- Stack (bottom → top): ST/SN/SZ → SRz → SRn → PIX/PIY → plate.
- **PIX/PIY** piezo stage riding on top of all the above (sample frame), 0–300 µm, centre 150/150.
  Seen from the analyzer: PIX 0→300 = left→right, PIY 0→300 = up→down (against +SZ; checked at the
  beamline 2026-11-14: a feature seen at a larger PIY needs a larger SZ). PIX checked 2026-11-15: a feature seen at a
  larger PIX needs a smaller ST, as in the model.
- **Plate tilt in the holder** (`StageConfig.plate_tilt_u / plate_tilt_v`, deg; shown in *Configuration…*): the plate
  surface rises towards the analyzer by sin(tilt) per mm along +x (u) / +y (v), about the plate centre on the standard
  riser top, and turns with SRn and the piezo. `core/stage.py` applies it in `plate_to_lab` / `lab_to_plate`,
  `reference_motors`, `surface_normal`, `height_from_sn` / `sn_from_height` (which then need the sample's x, y) and
  `plate_normal` (the starting normal of `alignment/bz_target.py`); `stage_frame` and `reference_to_plate` (drawings)
  leave it out. It is a property of the sample stage, not of the optic: `CalibrationStore.records()` reads every
  configuration (capillary and zone plate, older ones too) with the tilt of the newest file that records one
  (`core/calibration.py`, `with_stage_tilt`; `CalibrationRecord.tilt_from` names it). Measured 2026-11-27:
  −0.263° / +1.595°.
  A plate offset (the plate seated higher in the holder, *Fine tunings* / *found here*) moves the plate along the
  holder's v, which the tilt turns away from the plate's v: `apply_found_offset` splits a found shift accordingly
  (with H kept, the target stays on the beam at its height: `beam_in_plate`).

Plate frame (x, y), mm: front view (sample side) with the tab up, origin = centre of the 18 × 15.5 mm back
plate, x right, y up. At the reference orientation (SRn = 120, SRz = 0) a plate point comes onto the beam at
`ST = ST0 − x`, `SZ = SZ0 − y`, `SN = SN_f + H`. (with a plate tilt, SN and, below sin(tilt) × height, ST / SZ
follow the tilted plate: `StageModel.reference_motors`).

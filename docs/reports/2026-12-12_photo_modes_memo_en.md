# Memo: plate photos not taken as planned: part of the riser only, or at an angle (2026-12-12)

Chinese version: [`2026-12-12_photo_modes_memo_zh.md`](2026-12-12_photo_modes_memo_zh.md).

## Question

The sample configuration is built from a photo of the plate with the four riser (sample-area) corners clicked on it.
Two cases were not covered:

1. a photo from straight above that shows **only part of the riser** (two corners);
2. a photo taken **at an angle**, from any distance.

How large are the errors, what must one photo give, and is it worth asking for several photos?

## Error model

Monte Carlo with a pinhole camera (`src/photo_modes_2026-12-12/simulate.py`, results in
`src/photo_modes_2026-12-12/results.md`, 250 photos per line):

- the standard plate, with the riser top at 5.0 mm and the back plate at 1.1 mm above the back face;
- a phone camera (focal length 3000 px), at the distance that gives 20 px/mm (about 15 cm) or 100 px/mm (about
  3 cm, or a telephoto lens), tilted by θ;
- clicks with Gaussian noise σ = 1.5 px (sharp corners) or 4 px (blurred ones);
- targets on a grid over the sample area, at a height h above the riser top. Errors are RMS / 95th percentile,
  in µm. Lens distortion is not included.

## Results

**One photo at any angle** (table A). Four corners map the riser-top plane exactly from any angle. The tilt alone costs
little: at 100 px/mm and σ 1.5 px the error is 20 µm at 0° and 33 µm at 60°. The large error is **parallax**: a point
h above the riser is shifted by about h·tan θ, and four corners cannot correct it (h = 0.5 mm at 40°: 445 µm). With
a camera model and a known H, the error falls back to the clicking level (24 µm). **The resolution sets the floor**:
at 20 px/mm it is 0.1–0.3 mm whatever is done. The microscope photo has 453 px/mm.

**Photo at an angle: what one photo must give** (table B, 100 px/mm, h = 0.5 mm known):

| tilt | 4 corners only | + focal length (EXIF) | + focal length from the corners | + 2 plate corners | + 4 | + 6 |
|---|---|---|---|---|---|---|
| 20° | 208 | 23 | 22 | 22 | 20 | 19 |
| 40° | 445 | 37 | 26 | 25 | 24 | 21 |
| 60° | 916 | 62 | 42 | 34 | 34 | 29 |

- The minimum is the four riser corners **plus one of**:
  - two plate corners at another height (back plate, tab, chamfer, contact block), so 6 points;
  - the focal length (EXIF);
  - from about 10° of tilt, the focal length estimated from the corners themselves.
- Beyond two extra corners the gain is 10–20 %.
- One photo cannot measure the sample height H: an error ΔH moves the positions by about ΔH·tan θ (84 µm per 0.1 mm
  at 40°).

**Top view with two riser corners** (table C; the top half of the sample area is on the photo):

| camera | residual tilt | 2 corners | 2 corners + side edges | h = 0.5 not corrected |
|---|---|---|---|---|
| phone 100 px/mm | 0° | 24 | 18 | 100 |
| phone 100 px/mm | 5° | 122 | 88 | 182 |
| microscope 453 px/mm, L = 50 mm | 0° | 11 | 8 | 59 |
| microscope 453 px/mm, L = 50 mm | 2° | 30 | 23 | 73 |

- Two corners give rotation + scale + shift. A top view loses nothing compared with four corners.
- A residual tilt is not corrected: a hand-held phone a few degrees off gives about 0.1 mm.
- The side edges, fitted as lines, reduce the error by about a quarter and give a residual to check against.
  A corner clicked 0.3 mm off is about halved (tests).
- With a microscope (no tilt), the magnification of a plane h higher (about 1 + h/L) becomes the main error.

**Several photos** (table D) measure unknown heights by triangulation. Two photos, 35° apart, give about 15 µm in x, y
and 17 µm in height. They are not needed when H is entered, and the owner judged them too much work for the users:
not implemented.

## What the program does now

- **Load from photo** first asks whether the photo is a top view or taken at an angle, and opens the window for that
  case.
- **Top view**: the four riser corners as before. *Riser not all on the photo?* picks two neighbouring corners:
  1. they are clicked in order, with a dashed line along the edge while placing the second;
  2. the two side edges are then drawn on the photo, each with a point (a, b), which the user drags onto the real
     edge if needed;
  3. a least-squares similarity is fitted (`two_corner_transform`), and the residual is shown.
- **At an angle**: the four riser corners, then at least two plate corners at other heights.
  - Each is clicked on the photo, then picked on the plate model. Only the known corners can be picked: grey circles,
    `reference_points_3d`.
  - A camera model (`camera_matrix`) then corrects the perspective at every height; the rms and the worst pair are
    shown.
- User guide (en / zh / fr): *Samples from a photo*, *Top view showing only part of the riser*, *Photo at an angle*.

## Open points

- Not yet tried on real photos of either kind (ISSUES_OPEN #19).
- Lens distortion is not modelled: keep the plate in the middle of the frame, or use the phone's telephoto lens.
- Possible additions:
  - use the EXIF focal length, or the focal length from the corners, as a check of the camera model;
  - a scale correction 1 + h/L for the microscope (#6).

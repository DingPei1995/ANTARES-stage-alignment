# Memo: riser corners from its edges found on the photo, without AI: feasibility (2026-12-12)

Chinese version: [`2026-12-12_riser_edges_memo_zh.md`](2026-12-12_riser_edges_memo_zh.md).

## Question

Can the program find the riser corners itself? The user would only click near an edge of the riser. The program would:

1. find the edge on the photo;
2. fit it with a straight line (least squares);
3. take the intersections of neighbouring edges as the riser corners for the registration.

Everything would be local, with no AI.

## Prototype

`src/riser_edges_2026-12-12/edge_fit.py` (numpy only, like the program); the evaluation is in `evaluate.py`, with the
results in `results.md` and the figures in `figures/`. For each edge:

1. **Profiles across the guide**, every 3 px along it. The guide is the line between two rough corners, or the line
   grown from a click (see below).
2. **On each profile, the step** (the largest grey-level gradient across the line, after a Gaussian blur σ = 1.5 px),
   placed to a fraction of a pixel by a parabola through the peak. Only steps of the same sign are kept (light → dark,
   or the reverse).
3. **A straight line through these points.** RANSAC rejects the points on paint, wires and samples over the edge; a
   total-least-squares fit of the rest (the sum of the squared distances is the smallest) gives the line. A second
   pass uses a narrow band (±4 px) around the first line.
4. **The corners** are the intersections of neighbouring lines. A two-corner photo uses the top edge and its two side
   edges.

Two ways to give the guides:

- **Rough corners**: four clicks, each within about 15–20 px of a corner.
- **One click per edge**, anywhere on it:
  1. the direction is found by trying directions every 2° and keeping the one whose steps lie best on a line;
  2. the line then grows at both ends while the new profiles find the same step on it;
  3. it stops after three pieces in a row without the step, or at the photo border;
  4. the four lines give rough corners, and each edge is refined between its two corners only. Past a corner, a
     neighbouring edge nearly in line would pull it.

About 0.5 s for the four edges of a photo.

## Results

| test | edge fit rms | corners | repeatability |
|---|---|---|---|
| synthetic photo, corners known, blur ≤ 2 px, noise 5 | – | **0.03–0.06 px** RMS from the truth | – |
| synthetic, blur 4 px, noise 10 / blur 6 px, noise 20 | – | 0.8 px / 3.7 px | – |
| gating plate photo of the tests (oblique) | 0.36–0.67 px | 0.3–2.5 px from the hand-clicked corners | rough ±15 px: 100 %; one click per edge: 90 % |
| owner: plate mounted in the chamber (front, oblique) | 0.29–0.72 px | – | rough ±20 px: 97 % |
| owner: gating plate tilted | 0.44–0.65 px | – | 83 % |
| owner: gating plate from above, as two corners | – | – | 87 % |
| owner: standard plates in a plastic box | 0.19–0.55 px | – | 87 % / 50 % |

"Repeatability" means the share of random rough guides that end within 2 px of the same corners. It does **not**
check that those are the right edges: that was checked by eye on the figures.

![Gating plate, tilted: the four corners found (green), the rough guide (red); right, the corners enlarged](src/riser_edges_2026-12-12/figures/gating_tilted.png)

## What fails: which of several parallel edges

On a real plate an edge of the riser often has a second edge close to it and parallel:

- **the back plate**: it is wider than the riser and darker or lighter;
- **the side face of the riser**: it is visible on an oblique photo;
- **the plate outline** against the background.

The strongest step is then not always the riser edge:

- **Standard plate in the box, bottom left** (the first figure): below the riser front face (grey level 59) is a
  strip of the back plate (38–40), then the background (120). The riser → back plate step is −3 per px; the
  back plate → background step is +12 per px, 4 times stronger and of the opposite sign. The fit took the outer
  outline, **about 18 px too low**. The back plate shows on this side of a standard plate even from straight above,
  so this is mainly the low contrast between riser and back plate, not the viewing angle.

![Box, bottom left: the strongest step (green, wrong: the outline of the back plate)](src/riser_edges_2026-12-12/figures/box_bottom_left.png)

Taking instead the first clear step walking out from the inside of the riser (at least 20 % of the strongest) puts
the edge where it belongs (rms 0.64 px):

![Box, bottom left: the first step from the inside (green, right)](src/riser_edges_2026-12-12/figures/box_bottom_left_innermost.png)

  The same rule applied everywhere breaks other photos. On the mounted plate it moves a corner by 27 px, onto paint
  near the edge; on the tilted gating plate an edge is no longer found. **No single automatic rule chooses right on
  every photo.**
- **Plate mounted in the chamber** (seen from the front, oblique): the side of the plate is visible next to
  the riser front face, with nearly the same brightness. The contrast is only 10–15 grey levels, and near the bottom
  about none: the bright out-of-focus foreground lights the face. Few edge points there (5 per 40 px, then 2), so
  the bottom-left corner is mostly the extrapolated left line. The top edge took the outline against the background,
  not the front-face edge, about 5 px off. **Both come from the oblique view**: from above, the outside of the edge is
  background or back plate, not a side face of similar brightness.

## Photo at an angle: the edges at other heights help

On an oblique photo the parallel edges are not noise. The plate geometry is known: riser top at 5.0 mm, back plate top
at 1.1 mm, its underside at 0, the riser foot, the chamfers. Each is a 3-D segment that the camera model projects on
the photo. They can therefore be used:

- **to tell the parallel edges apart**: each model edge is looked for only near its own projection;
- **to fix the perspective**: edges at another height give the 3-D information that the photo-at-an-angle mode now
  takes from plate corners.

Two prototypes (`model_fit.py`):

1. **Automatic: all model edges at once.**
   1. A rough camera is made from the clicks of the photo-at-an-angle mode (4 riser corners + 4 plate corners).
   2. Every model edge is projected; its step is looked for within ±6 px, then ±3 px, and the nearest step to the
      prediction is taken.
   3. The camera (11 parameters) is fitted to all the edge points, each to its own projected edge (Gauss-Newton).
      This is repeated four times.

   On the gating photo of the tests: fit rms 1.18 px, riser corners 1.6–6.5 px from the 2-D edge fit. Some model
   edges were matched to the wrong step: edges hidden behind the riser (visibility is not modelled), and the riser
   foot. On the box photo the rough plate corners read by eye were not reliable, and the fit went wrong. The
   automatic matching needs a visibility model and a good start.
2. **Line pairs chosen by the user (the owner's proposal).** The user picks an edge on the plate model, then clicks
   near it on the photo; the program grows the line from the click.
   - The pairing is then the user's, as for the plate-corner pairs.
   - A line is fitted to tens of points along the edge, so it is more precise than a clicked corner.
   - The corners need not be on the photo.
   - Each pair gives the condition "both ends of the model edge project onto the line" (linear in the camera:
     `camera_from_lines`).
   - **Minimum**: a line in a plane parallel to the riser top adds only **one** new condition on the camera once that
     plane is known. So the 4 riser-top edges need **at least 3 edges at another height**, not all parallel (e.g.
     the back plate top edge and its two sides): **7 lines** (against 6 points).
   - The direction of an edge at another height is predicted from the riser-top lines, and the search is limited to
     ±10° around it.

   Result on the gating photo (`line_pairs.py`, `line_pairs_results.txt`):
   - First click right (within 2° and 2 px of the edge where the hand-clicked camera puts it): riser edges 20–30
     of 30; back plate left side 30/30; back plate top 6/30 and right side 1/30. On this photo those two are short,
     partly hidden or of low contrast.
   - With every first click taken as it is, the camera from the 7 lines succeeded 7 times out of 30, with riser
     corners 3–35 px off. **One wrong line spoils the whole camera.**
   - The program must therefore draw the line found right after each click (the user clicks again if it is wrong),
     check the residual of each line, and leave out a pair that does not agree. Simulated clicks cannot reproduce
     this correction, so this result is the worst case.

## Follow-ups: colour of the region instead of the strongest step

Two prototypes judge, as the eye does, **where the riser colour ends** instead of where the grey level jumps most.
Both are kept as work in progress.

- **One edge at a time** (`region_fit.py`): on each profile the colour just inside is the riser's, and the edge is the
  first place where the colour stays unlike it. The profiles are averaged along the edge (±15 px) so the specks fade,
  and the search goes coarse (σ 4 px) then fine.
  - It puts the bottom edge of the box plate (bottom left) on the riser / back plate boundary.
  - On the gating photos and the mounted plate it goes 10–70 px off: samples, paint and the speckled surface spoil
    the riser colour taken next to the edge.
- **A box dragged around the riser** (`box_fit.py`, the owner's proposal):
  1. colour models of the inside of the box (a ring 8–25 % in from its sides, where the riser surface is) and of a
     ring just outside it;
  2. the pixels go to the nearer model; the riser is the region containing the box centre;
  3. its outline is fitted by four lines, then refined on the sharp image.

  ![The region found from a box (green): test photo, gating plate tilted, box plate bottom left](src/riser_edges_2026-12-12/figures/box_regions.png)

  Clean on the box plate (even colour, different from the back plate). On the gating photos the light changes the
  riser colour more than the riser differs from the back plate and the tab. Only the speckled upper half is found on
  the tilted plate, and the region runs into the tab, back plate and contact block on the photo of the tests.

**Why the eye does better**:
- it tells the plate surface from samples and paint;
- it judges a boundary along the whole straight edge, not profile by profile;
- it expects four edges forming a rectangle of known proportions.

On these photos riser and surroundings are the same metal: what separates them is the line of light and shade along
the edge, and the shape. A box is a good start for the user (quick, no corners to click, any rotation), but it is best
used as a **prior**:
- look for straight edges along the whole length near each side of the box;
- keep the four that form a quadrilateral of the riser's proportions inside the box;
- use the colour of the region only to break ties between parallel edges;
- show the result, which the user can drag.

## Box drawn on the plate turned upright: works

The owner's procedure (`box_prior.py`, `evaluate_box.py`, `evaluate_box_results.txt`):

1. **The user turns the photo so that the plate is upright** (tab up, its edges along x and y).
2. **The user drags a box hugging the riser.**
3. **The program, on each side of the box**, scores straight lines in a band from 3 px outside to 25 px inside the
   box line, within ±5° of it. The score is the **median along the whole length** of the gradient across the line, so
   a real edge is straight over its full length, while paint, samples and specks cover only parts of it. Lines within
   6 px of a better one count as the same edge.
4. **It keeps the strongest edge per side and refines it** to a fraction of a pixel. No proportions are used.

The band does what no rule found before: the edges that won wrongly lie outside it. The plate outline lies outside the
box, and the edge of a large sample tens of px inside. Simulated user: turn ±2° off, each side of the box 3–12 px
outside the riser, 8 boxes per photo:

| photo | all 4 corners within 2 px of the corners judged by eye | median deviation |
|---|---|---|
| plate mounted in the chamber | **100 %** | 0.1–0.2 px |
| gating plate, tilted | **100 %** | 0.1–0.4 px |
| box, middle plate | **100 %** | 0.0–0.2 px |
| box, bottom-left plate (was 18–20 px off) | 0 % (88 % within 5 px) | 0.1–4.6 px |
| gating plate photo of the tests (was 30–120 px off) | **100 %** | 0.2–0.5 px |

On the bottom-left box plate the outline found is right by eye. The 4.6 px at its top-left corner is mostly the error
of the reference corner there.

![Test photo: the box (red) and the corners found (green); right, the corners enlarged](src/riser_edges_2026-12-12/figures/band_test_photo.png)

**The box must hug the riser.** With each side 5–30 px outside, a riser edge can lie beyond the 25 px band and the
result is right only 0–25 % of the time.

Other rules tested for comparison:
- **the clear edge nearest the box line:** 0–12 % right; shadows and the back plate just outside the riser are
  nearer;
- **the strongest edge in a wide band** (35 % of the box inside): the sample edges win on the test photo.

## Conclusion

**Feasible: the box drawn on the plate turned upright is the recommended way.** Implemented on 12-12 in the photo
window: after *Open photo…* of a top view (`ui/riser_finder.py`, `alignment/riser_edges.py`). There the angle search is
±8° (a hand-held top view has a few degrees of perspective), and the band holds for the end of each edge nearest the
box line.
- The user turns the plate upright, drags a box hugging the riser, and checks the outline found.
- The program finds each riser edge as the strongest straight edge in a band along the box line, then the corners, to
  a fraction of a pixel (median 0.1–0.5 px on four of the five plates tested), in about 0.1 s.
- The box tells the program where the riser is, which neither a rule on the steps nor the colour of the region could
  do. The program draws the outline, and the user can drag a corner.

The findings below led to it.

### Earlier findings

**Feasible, with the user saying which edge.** Where the wanted step is the clear one, the corners come out to a
fraction of a pixel:
- 0.2–0.7 px line rms;
- synthetic photo 0.03–0.06 px at blur ≤ 2 px;
- in about 0.5 s;
- paint, wires and samples over the edge are rejected.

What does not work is **choosing automatically among several parallel edges**:
- the back plate next to the riser;
- the side faces and the plate outline on oblique photos.

No single rule (strongest, innermost, nearest) is right on every photo. The choice therefore has to come from the user,
and the program shows what it found:

1. **Top view (four or two corners)**: rough corners or one click per edge; the program fits each edge, draws the
   line and its points, gives its rms and number of points, and warns when they are few or scattered. The step
   nearest the click is taken: click on the wanted edge, zoomed in.
2. **Photo at an angle**: pairs "model edge chosen → click near it on the photo".
   - At least the 4 riser-top edges and 3 edges at another height.
   - Their directions are predicted from the first lines.
   - Each found line is shown at once.
   - Pairs whose residual is large are left out.
   - The plate-corner pairs of the present mode remain and can be mixed in: a corner gives 2 conditions, a line 1–2.
3. The manual corners stay as they are; the edges are a helper.

## Open points

- Decide whether to put it in the program, in which modes, and with which rule for parallel edges: the edge nearest
  the click, or the user choosing among the candidates shown (ISSUES_OPEN #20).
- For the line pairs:
  - robust fit: leave out a pair that does not agree;
  - mixed point + line DLT;
  - a visibility model if the automatic matching of all edges is wanted.
- More photos: microscope photos (sharp, high contrast) and badly lit phone photos.
- Not tested yet: lens distortion (a slightly curved edge on a phone photo near the frame border).

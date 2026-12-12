# Open issues (as of 2026-12-12)

Chinese version: [`ISSUES_OPEN_zh.md`](ISSUES_OPEN_zh.md)

Collected from all reports and memos in `docs/reports/`; an issue that appears in several files is merged into one
entry. File abbreviations as in [`ISSUES_RESOLVED_en.md`](ISSUES_RESOLVED_en.md). When an issue is solved, move it
to ISSUES_RESOLVED with the date and the evidence.

Priority: **high** = affects the results of the next beamtime; **medium** = affects precision or needs a dedicated
measurement; **low** = long-term plan or documentation.

## Sample stage

### 1. Mechanical displacement of the stage at large SRz (SN drift) — high
- Sources: R11-29 §5, §6, §8.1; seen earlier as R11-15 §7, M11-20 §4, §7.1 (focus 0.14–0.27 mm off at SRz −25 with SN moved).
- State: on 11-29, the first time the stage went to SRz −25, it was pulled off by about 0.1 mm (dSN ≈ −0.10, dST ≈ +0.04, dSZ ≈ 0), stayed off at SRz −20 / −25, and was mostly gone back at SRz 0 (−29 µm left in u). D2 showed the same once at SRz −15, smaller. A single motor reading error does not explain it. Suspect: the copper braid pulling on the stage at large angles.
- The program already warns: beyond SRz ±15° QuickAlignment shows an orange warning and offers "put it on the analyzer focus from the focusing-optic position" (user guide).
- To do (R11-29 §6):
  1. on D1, a loop SRz 0 → −10 → −20 → −25 → −30 → −20 → −10 → 0: at which angle the offset appears and at which it goes away;
  2. watch the copper braid near SRz −25; loosen or re-route it and repeat the loop;
  3. at a large angle, without turning back, measure D1 then D2: the same offset means a translation, different offsets a twist;
  4. return to SRz 0 from −30 and from +5, to separate an SRz backlash from an SN offset.
- Until then: after every excursion beyond SRz −20, go back to a known point and check it.

### 2. No reliable data beyond SRz −20, nor at SRz > 0 — medium
- Sources: R11-14 §6, R11-15 §7, configuration 215418 ("SRz < −15 points not good, not used"), R11-29 §8.2.
- State: the present SRz axis uses data down to SRz −20 (11-29); SRz > 0 was never measured; both are extrapolated. To be measured once #1 is understood.

### 3. Test that separates a height (H) error from an SRz-axis error — medium
- Source: T11-20.
- State: SRz series with SN kept and with SN moved were done on 11-27 and 11-29 (ISSUES_RESOLVED #12), but the SRz series on **two points of different height** (H differing by ≥ 0.3 mm) was not, so the height-check rule of *Fine tunings by ZPS/CPS* after an SRz turn is not validated yet.
- To decide: keep `HEIGHT_CHECK_OPTIC` (0.05 mm) and `HEIGHT_EXPLAIN_TOL` (0.03 mm) in `core/stage.py` or not.

### 4. SN_f (analyzer focal plane, camera reference line): 11-20 value about 0.25 mm off, to be measured again — high
- Sources: M11-20 §7.3 (0.23 mm from the SN_f of the 11-14 capillary), R11-14 §10 (measure again on a sample of known thickness), configurations 122044 / 215418, R11-29 §8.4.
- State: not measured again after the new mounting of 11-27 nor after re-inserting the plate on 11-29. On 11-27, D2 at SN −0.052 was 0.044 mm off the analyzer focal plane. 12-03: the reference height behind it is in doubt (#17); SN_f set by eye on S4 (H 0.525 exact): −0.7954, see #17.
- History of SN_f in the configurations (SN putting the standard riser top, w = 5.0, on the analyzer focal plane):

  | Configurations | SN_f | vs 12-03 | Where it came from |
  |---|---|---|---|
  | 11-14 17:22 capillary | −0.8233 | −0.028 | first full calibration on a device on Si (0.5 mm) |
  | 11-14 17:37, 11-15 capillary / zone plate | −0.7983 | −0.003 | same, refined |
  | 11-20 → 11-27 … 11-29, 12-01 19:23 capillary | **−1.0517** | **−0.256** | 11-20: Cav H 0.748 → 1.0 moved SN_f by −0.253 (M11-20); kept since, with the H 1.0 of 20261127 / 1129 / 1201 |
  | 12-01 18:13 zone plate | −0.9574 | −0.162 | fitted on 20261201 S1/D1 with H 1.0 and the ZPS working distance of 11-29 kept (+0.094) |
  | 12-03 12:07 zone plate / capillary | **−0.7954** | — | S4 (Si 0.525 mm, nothing under it, H exact) on the reference line at SN −0.3, by eye (±0.05) |

- Reading: the 12-03 value agrees with 11-14 / 11-15 (Si ~0.5 mm) to 0.003 mm, while every value since 11-20 rests on an
  H of 1.0 (Cav, then the Si substrates of 20261127 / 1129 / 1201) and is about 0.25 mm off. The 0.23 mm left aside in
  M11-20 §7.3 is most likely this. For a given sample, the SN on the analyzer focus is about 0.26 larger than with the
  11-20 … 12-01 configurations. Open: Cav's H 1.0 is noted as measured in M11-20; why it does not fit is not known.
- To do (SN_f must be measured again; the 12-03 value is by eye):
  1. on a sample of known thickness with nothing under it (e.g. S4, H 0.525), find the analyzer focus by the
     photoemission signal (SN scan, sharpest / strongest spectrum), not by eye; compare with SN −0.300 at D1;
  2. if possible a second point of another known height (bare riser top, H 0) to check that SN − H is constant;
  3. then refit the zone plate and capillary configurations with that SN_f (same S4 sets) and check Cav's H.

### 5. Plate tilt after re-inserting: only one component seen — medium
- Sources: R11-29 §3, §8.3; configuration 215418 ("the tilt belongs to this mounting, re-check after re-inserting the plate").
- State: the D2 − D1 focus difference is 0.025 above the 11-27 tilt prediction (~0.2° along D1–D2, ~2σ); not refitted. A third point off the D1–D2 line is needed.

## Samples and photos

### 6. Device coordinates 0.1–0.2 mm off (blurred low-magnification plate photo) — high
- Sources: P11-29, R11-29 §3, §8.5; R11-14 §8, §10 (then 0.10–0.14 mm off); configuration 122044 (D1 0.17 mm off).
- State: D1 off by −0.184 / +0.125 mm, D2 by −0.006 / +0.032 mm; the D1–D2 distance is 0.105 mm shorter than in the file, so at least 0.1 mm comes from the device coordinates themselves.
- To decide (P11-29):
  - try "camera fixed, two photos with different focus" first, or "fit point pairs on large structures (turntable ring, straight substrate edges)", or both;
  - add a circle / line-fit point-pair function to the program?
  - measure the working distance L of the microscope to estimate the perspective term?
- Meanwhile: after finding a device in SPEM, write its position back; the beam-measured position is used from then on.
- 2026-12-12 (M12-12): the plate window has a top-view mode with two riser corners whose side edges are fitted as lines
  (a step towards the line-fit pairs above, for the plate photo only); for a microscope photo the magnification of a
  plane h higher (1 + h/L) is the main error there: still to measure L.

### 19. Plate photo modes of 12-12 not yet tried on real photos — medium
- Source: M12-12.
- State: the top view with two riser corners (side edges a, b) and the photo at an angle (4 riser corners + at least
  2 plate corners picked on the model, camera model) are tested on synthetic photos and the gating plate photo of the
  tests only. Expected (simulation, 100 px/mm, σ 1.5 px): two corners 18–24 µm from straight above, about 0.1 mm with
  a few degrees of tilt; at an angle 25 µm at 40° with H known.
- To do: one phone photo of each kind of a plate with known positions (or with devices found by the beam), compare;
  check the lens distortion of the phone at the plate's place in the frame.

### 20. Riser corners from its edges found on the photo: put it in the program? — medium
- Source: E12-12.
- State: a prototype (numpy, about 0.5 s) fits each riser edge to a fraction of a pixel (line rms 0.2–0.7 px) from
  rough corners or one click per edge. It cannot choose by itself among parallel edges close together (back plate next
  to the riser, side faces and outline on oblique photos): the strongest step was 18 px off on a standard plate. For a
  photo at an angle, line pairs (an edge chosen on the model, then a click near it) need at least the 4 riser-top edges
  and 3 edges at another height; one wrong line spoils the camera.
- To decide: in which modes; the rule for parallel edges (nearest the click, or the user choosing among candidates);
  for the line pairs, show each line found at once and leave out pairs that do not agree.
- Follow-up (E12-12): the colour of the region (one edge at a time, or a box dragged around the riser) does not
  separate riser and surroundings on the gating photos (same metal, light gradient); the box is better used as a prior
  for the edge search with the rectangle shape. Prototypes region_fit.py, box_fit.py (work in progress).
- Box drawn on the plate turned upright (box_prior.py): the strongest straight edge (median along its length) in a
  band 3 px outside to 25 px inside each side of a box hugging the riser: 4 of 5 test plates right to 0.1-0.5 px,
  the fifth within 5 px. Recommended; the box must hug the riser (each side within about 20 px).

### 7. Thickness of the 11-17 test sample — low
- Source: R11-17 §5.2 (test T9).
- State: given as 0.1 mm, the focus readings correspond to about 0.30–0.32 mm; no later record.

## Capillary and optics geometry model

### 8. Cap Rz sign and the Rz / Rx pivot position — high
- Sources: R11-17 §4 (tests T3, T4), C11-29 §5.2, §6, configuration 185958 ("Cap Rz sign still provisional").
- State: in the code `CAP_RZ_SIGN = -1` (provisional), `pivot_to_focus = 0` (unknown). The test plan is written (C11-29 §5.2: reference point, CPS walk, Rz scan, Rx scan, back to the reference); the reference point is the measurement after the Wolter adjustment of 11-29 evening.

### 9. Outdated reference values in the OpticsGeometry model — medium
- Source: C11-29 §6.
- State: `OpticsGeometry/optics_geometry.json` still has the capillary reference of 11-14 (CPX 57.14, ZPZ 3.2395, Rz −0.408, Rx 3.9056, CPS 61.5075, spot −0.80 / −0.19 from the ZP) and the ZP reference of 11-15 (ZPS 53.7502). Present values: capillary at CPX 56.562 / ZPZ 3.329, CPS 60.894 at the analyzer focus, spot on the ZP spot (configuration 185958); ZP analyzer focus at ZPS 53.893 (configuration 215418).

### 10. Rotation axes not checked with the capillary — medium
- Sources: configurations 161927 / 185958 ("one point only"), R11-15 §7.
- State: the SRn / SRz axes and the tilt of the capillary configuration are kept from ZP 13:47:47. Whether the two beams are parallel (test T6, or step 5 of C11-29 §5.2, a ZPS walk) is not measured either.
- 12-03, first rotated point with the capillary (configuration 2026-12-03 12:07:14 capillary, axes kept from the zone
  plate): S4/D1 at SRn 150, SRz −10, 95 eV, found at ST −1.9196, SZ 41.326, SN −0.55, PIX 180, PIY 80, CPS 60.5;
  predicted ST −1.9091, SZ 41.2539, CPS 60.5008: off by ST −0.011, SZ +0.072, CPS −0.001. ST and the focus agree (the
  SRz axis across the beam is fine); SZ is 0.07 off, above the 0.05 "found" tolerance and not explained by a height
  error. Not fitted (optics mode would only shift SZ0). Possible: the SRn axis position (about 0.14 mm along u would
  give it at SRn +30), or the reading. Next: SRn 150 / SRz 0 and SRn 90 / SRz 0 on D1 to separate SRn from SRz.

### 11. Wolter RZ at the end of its travel — medium
- Sources: C11-29 §7, configuration 185958.
- State: at RZ −23500 the intensity was still rising. CPX may need to go up, e.g. at CPX 56.8, D1 predicted at ST −4.174 / SZ 36.521 (PIX, PIY 150), CPS ≈ 60.93 (interpolated from two measurements).

### 12. Does the capillary come back after parking? — medium
- Sources: R11-17 §6.1, §7 (test T1).
- State: Cap Tx / Cap Ts are suspected to have no absolute encoder, so a park / return may lose steps. The 11-29 spot offset (−0.817 / −0.087) and the 11-17 test set both differ from the 11-14/15 value; the causes are not separated. Test T1 not done.

### 13. Calibration of the upstream optics (OSA, pinhole, Wolter, slits, monochromator, M1, source) — low
- Source: R11-17 §8 (steps 2–8).
- State: only step 0 (sample stage) and part of step 1 (focusing optics) are done. The unit and conversion of M1A (homing note +2303, files −567 / −582) to be confirmed with the beamline.

## Program and documentation

### 14. The agent tool `align_found_here` cannot take ZPS / CPS — low
- Source: M11-20 §7.6.
- State (checked in the code): `motors` has only st, sn, sz, srn, srz, pix, piy; the agent cannot do *Fine tunings by ZPS/CPS* yet.

### 15. ZPS default of CadCollision — low
- Source: M11-20 §7.4.
- State: CadCollision had its own ZPS 53.7502; it should be the value at the analyzer focus (now 53.893). The CAD code is not in this repository, so it cannot be checked here.

### 16. The 11-27 report is not in the repository — low
- Source: R11-29 cites `2026-11-27_srn_srz_axes_report.pdf`.
- State: the file is not in the repository; the 11-27 results are only in the `comment` of the configurations (122044, 185529, 205542, 212030, 215418). If the PDF exists, put it in `docs/reports/` (with the language suffix, `_en.pdf`).

## Reference height, SN_f and optic working distances

### 17. Height of the 20261201 reference sample: 1.0 taken as exact, the data give 0.61 — high
- Sources: configuration 2026-12-03 12:07:14 zone plate (first 10:06:17, now removed; S4/D1, standard plate, Si wafer 0.525 mm with nothing under it,
  H exact); configurations 2026-12-01 18:13:15 zone plate / 19:23:14 capillary and the 11-27 / 11-29 ones (reference
  D1 of `20261129.json` / `20261201.json`, gating plate, H 1.0).
- State: with the 12-01 configuration, S4/D1 (found at ST −1.1031, SZ 41.718, SN −0.301, PIY 90, ZPS 53.54) was off by
  ST +0.345, SZ −0.098, ZPS −0.580; ZPS and ST both point to the same 0.39 mm height difference. The 12-03
  configuration (optics mode, one set; ST0 +0.345, SZ0 −0.098, ZPS at the analyzer focus 53.8927 → 53.3124, SN_f and the
  axes kept) predicts the three 12-01 sets on 20261201 S1/D1 to ST +0.02 … +0.06, ZPS +0.03 if that sample's H is
  0.61, and off by ST −0.34, ZPS +0.58 if it is 1.0 (fit of H: 0.615). The H of `20261201.json` S1 was set to 0.61 on
  2026-12-03 (taken from this fit, not measured): it looks like a 0.525 mm wafer on about 0.09 mm of glue / insulator.
- Not separated yet: a ZPS reference that moved between 12-01 and 12-03 (the ZP was parked for the capillary), or a
  different seat of the gating and standard plates along w (`PLATE_SEAT_V` covers v only), would look the same. The split
  between SN_f and the ZPS reference is not measured either: the 12-03 configuration keeps SN_f, which gives the analyzer
  focus of S4 at SN −0.462 (−0.432 without the plate tilt), while it was set by eye at −0.3 (see #4).
- SN_f set 2026-12-03 (configurations 2026-12-03 12:07:14 zone plate / capillary, which replace 10:06:17 zone plate
  and 11:36:32 capillary, both removed from `configs/`): with H 0.525 exact the S4 top surface is on the camera
  reference line at SN −0.3 (by eye, about ±0.05), so SN_f = −0.7954 (at D1, with the plate tilt; −0.8059 at the S4
  centre) instead of −0.9574. The same two sets refitted with it: zone plate ST0 −0.6107, SZ0 40.7898, ZPS at the
  analyzer focus 53.5414; capillary ST0 −0.5428, SZ0 40.8698, CPS at the analyzer focus 60.5029. The predictions at
  S4 do not change (same data); the 12-01 sets on 20261201 S1/D1 are still met with H 0.61 (fit 0.615).
- Affected: every configuration since 11-27 rests on H 1.0 for this reference (the 12-01 capillary one too); the H of
  `20261129.json` (not in the repository) is probably wrong the same way; issue #15 quotes the old 53.893.
- To do:
  1. measure the 20261201 sample (riser top to sample surface, micrometer) or ask what is under it;
  2. on the gating plate, the ZPS difference between that sample and the bare riser top next to it, ÷ 1.41 = its H,
     whatever the configuration;
  3. on the standard plate, the bare riser top next to S4 should focus about 0.74 higher in ZPS than S4 (1.41 × 0.525);
  4. the 12-03 configuration has one set: check an SRn (e.g. 140) and an SRz (e.g. −20) test point;
  5. find the analyzer focus of S4 by the photoemission signal (not by eye) to confirm SN_f −0.7954 (set by eye; history and plan in #4);
  6. capillary: recomputed 2026-12-03 (configuration 2026-12-03 10:19:43 capillary: the 11-29 18:59:58 set refitted
     with H 0.61 and the 12-03 mechanics, then translated to the 12-01 capillary position as 12-01 19:23:14 was;
     ST0 −0.5999, SZ0 41.0684, CPS at the analyzer focus 60.4438 instead of −0.8936 / 41.0575 / 60.8617). Measured the
     same day on S4/D1 (ST −1.1042, SZ 41.828, SN −0.302, PIX 220, PIY 120, CPS 60.5): off by ST +0.219, SZ −0.199,
     CPS −0.166 (ST / SZ partly the other plate mounting). New configuration 2026-12-03 11:36:32 capillary (now 12:07:14) from that set
     (ST0 −0.3809, SZ0 40.8698, CPS at the analyzer focus 60.2738 with the old SN_f; mechanics of the 12-03 zone plate one). The
     capillary spot is +0.068 in ST0 and +0.080 in SZ0 from the zone plate spot (same mounting); axes not checked
     with the capillary. The computed 10:19:43 configuration was removed from `configs/` (replaced by 11:36:32).

### 18. Working distances of the zone plate and the capillary, and their difference — medium
- Sources: all zone plate / capillary configurations since 11-14; C11-29 (memo 2026-11-29_capillary); #4, #17.
- What is recorded: the optic position with its focus on the analyzer focus ("ZPS / CPS at the analyzer focus", from
  each configuration). It is tied to the SN_f of its configuration (a different SN_f moves it), so only values with
  the same SN_f compare directly; their difference CPS − ZPS does not depend on SN_f or on the reference height. The
  capillary focus moves 1:1 with CPX (C11-29), so the difference is also given at CPX 57.14.
  Physical working distances: zone plate f = 0.256 mm/eV × E = 24.32 mm at 95 eV (beamline coefficient,
  `optics/geometry.py`); capillary: 7.4 mm from the exit end of the mirror (vendor data, 2026-12-10: Sigray
  achromatic ellipsoidal X-ray mirror lens, source-to-sample 1.5 m, semi-minor axis 4.3 mm, mirror 14 mm, entrance /
  exit aperture Ø2.01 / Ø1.18 mm, 30 nm Pt; `CAPILLARY_SPEC` in `core/collision.py`, `capillary.spec` in
  `OpticsGeometry/optics_geometry.json`; the collision model used 7.2 mm before). The ellipse agrees with the
  apertures within 3 % (Ø1.21 at 7.4 mm, Ø2.04 at 21.4 mm): the beam leaves as a hollow cone 2.7° … 4.7° from the axis.
  The Rz / Rx pivot (`CapillaryReference.pivot_to_focus`) is still not measured (#8).

  | Date (configurations) | SN_f | CPX | ZPS at the analyzer focus | CPS at the analyzer focus | CPS − ZPS | CPS − ZPS at CPX 57.14 |
  |---|---|---|---|---|---|---|
  | 11-14 / 11-15 (capillary 17:37, zone plate 15:13) | −0.7983 | 57.14 | 53.9158 | 61.5324 | 7.617 | 7.617 |
  | 11-29 (zone plate 13:47, capillary 16:19) | −1.0517 | 57.14 | 53.8927 | 61.4323 | 7.540 | 7.540 |
  | 11-29 (zone plate 13:47, capillary 18:59) | −1.0517 | 56.562 | 53.8927 | 60.8937 | 7.001 | 7.579 |
  | 12-01 (zone plate 18:13; capillary 19:23 computed, SN_f −1.0517) | −0.9574 | 56.53 | 53.8927 | 60.858 | (6.965, mixed SN_f) | — |
  | 12-03 (zone plate / capillary 12:07, both measured on S4) | −0.7954 | 56.53 | 53.5414 | 60.5029 | 6.962 | 7.572 |

- Reading:
  - The difference at CPX 57.14 is 7.54 … 7.62 on all days (spread 0.08), within the capillary focus reading
    (±0.1): the capillary working distance relative to the zone plate has not changed since 11-14. 12-03 agrees with
    the 12-01 translation rule (6.969 predicted, 6.962 measured).
  - The zone plate value was never measured on its own after 11-27: 53.8927 was carried over (11-27 → 12-01, the ZP
    taken as moved only across the beam on 12-01).
  - Open: 11-15 and 12-03 have nearly the same SN_f (−0.798 / −0.795), yet both optics sit lower at the analyzer focus
    on 12-03: ZPS −0.374, CPS −0.42 (at CPX 57.14). A common shift of both optics points to the reference (the 12-03
    SN_f by eye, or the stage / plate mounting along the beam) rather than to the optics themselves; not separated.
- Capillary against photon energy, 12-03: same point (S4/D1, SRn 150, SRz −10, stage not moved) in focus at CPS 60.5
  at 95 eV and CPS 60.48 at 70 eV: −0.02, within the reading (±0.1). Agrees with the achromatic model of
  `configs/optics_vs_hv.json` (no shift); not added as a point there.
- To do: when SN_f is measured again (#4), refit both optics on the same point and the same day, and add a row here;
  if the ZP is moved along the beam or the photon energy changes, note it in the configuration.

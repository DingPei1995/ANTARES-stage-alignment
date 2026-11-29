# Memo: Cav + zone-plate calibration re-check (2026-11-20)

Chinese version: `2026-11-20_cav_zp_memo_zh.md`.

Data: the raw SPEM data of 2026-11-15 (`CavData/*.nxs`, 40 scans), read with ARPES viewer.
Sample: Cav (graphene), gating plate, zone plate + OSA, hv 95 eV.
New configurations (final, ZP working distance taken as ZPS 53.717):
- gating plate (Cav): `configs/calibration_2026-11-20_142936_zone_plate.json`
- standard plate: `configs/calibration_2026-11-20_142937_zone_plate.json`

The earlier `calibration_2026-11-20_141536_zone_plate.json` of the same day is superseded: it kept the working distance of 11-15 (53.7502), which put the point 0.033 mm upstream of the origin.
Analysis scripts and figures: `docs/reports/src/cav_2026-11-20/`.

## 1. In one sentence

- The relation between the ZPS and the sample stage is **confirmed**. All data with SN kept are explained by one set of parameters within ±0.016 mm (ZPS) and ±5 µm (edge position), with a single correction: the point at the anchor is actually in focus at **ZPS 53.717**, not 53.75.
- **No error was found** in the SN motor reading or travel. At SRz 0, SN moves over −1.86 … +1.15 mm all come out right within 0.011 mm.
- The only contradiction is the two sets "SRz −25 with SN moved": the focus is 0.20 / 0.27 mm lower than predicted (ZPS), while PIX across the beam is only 2 / 9 µm off. This is a deviation **purely along the beam**. Neither an SN reading error, a marking error nor an SRz angle error can explain it (see section 4); the cause is not known yet.
- The program was changed accordingly (section 6): *Correct H* is renamed *Set SN by eye* (rough), *Move found sample…* becomes *Fine tunings by ZPS/CPS*, which corrects the sample position and height from the focusing optic position and replaces *Found here*; CadCollision now reads the newest ZP configuration.

## 2. Method

1. Only the fine scans with ZPS steps of 0.01 / 0.02 (PIX × ZPS) are used, and scans without a clear edge are left out. Left out: the coarse scans 10-33-19, 12-00-24, 12-49-27; 15-00-22 (edge not clear); 14-21-48 (only 4 rows).
2. Points that were not measured (time stamp NaN) are removed. The file fills them with a constant; keeping them would reverse the direction of the edge.
3. In each ZPS row the steepest edge is found (largest gradient, refined with a parabola); edge position to about 0.5 µm. The row with the sharpest edge = the focus. Two scans at the same motor values are processed together.
4. The 2D maps tell which edge each line scan crossed:
   - **A**: right edge of the vertical bar in the middle of the device, PIY 40, falling edge. SRz 0 anchor line scans (11-00-33, 11-03-42).
   - **B**: left edge of the same bar, PIY 10–40, rising edge. The 4 slides at SRz 0, and the SRz −5 / −10 / −15 / −20 series.
   - **C**: left edge of the "head" at the top of the bar, PIY 170–180. The two SRz −25 sets.
5. The model gives the absolute position of the edge on the plate (u, v) from ST / SZ / SN / PIX / PIY. From it, the position along the beam of the point where the beam meets the surface is computed, converted to ZPS and compared with the measured focus. The surface position does not depend on PIX, so the ZPS comparison does not depend on whether the point was centred exactly.

The motor values recorded in the files differ slightly from the notes: the SZ of the last SRz −25 set is 36.546, not 36.54. The PIY contradiction therefore shrinks from 14 µm to 8 µm.

## 3. Findings

### 3.1 SRz 0: the relation holds, the focus reference is 0.033 mm off

| data | move along the beam (mm) | measured focus ZPS | anchor focus derived from it |
|---|---|---|---|
| slide SN −1.859 | −2.556 | 51.172 | 53.728 |
| slide SN +0.480 | +0.752 | 54.461 | 53.709 |
| slide SN +0.798 | +1.202 | 54.921 | 53.719 |
| slide SN +1.151 | +1.701 | 55.412 | 53.711 |

- Mean of the 4 slides **53.717 ± 0.008**. The anchor line scans themselves give 53.69–53.72; another area (10-38-38, SRz 0) gives 53.72.
- ZPS and the displacement along the beam are **1:1**. The "ratio 1.015 / 0.95–0.97" of the 11-15 report was a zero-point error from taking the anchor focus as 53.75.
- Across the beam: the left edge of the bar measured in the 4 slides is at u = 2.877 / 2.864 / 2.866 / 2.868, consistent within ±5 µm. The bar is 35 µm wide (edge A to edge B), as on the map.
- So at SRz 0, ST, the SN travel and ZPS are consistent.

### 3.2 SRz −5 … −20 (SN kept): the SRz axis

This series did not put the tracked point exactly at PIX 138 / PIY 142, but the line scans measured the PIX of edge B precisely. The position of edge B on the plate is fixed by the SRz 0 slides and does not depend on the axis. These data therefore give both directions at once: across the beam (edge PIX) and along it (focus).

SRz axis fitted from these SN-kept data only:
- **offset_t −0.188 ± 0.031, offset_n 2.361 ± 0.023**, chi² 9.0, 6 degrees of freedom.
- Residuals: focus ≤ 0.016 mm, edge position ≤ 5 µm.
- Independent check SRn 140 / SRz −15 (not in the fit): predicted PIX 139 (measured 138), ZPS 54.34 (notes 54.33).

Rejected: the axis of the previous round, fitted on the two "SN moved" SRz −25 sets (offset_t +0.330 / offset_n 2.668). It puts the focus of SRz −5 … −20 off by +0.06 … +0.20 mm and the edge positions by 16–24 µm.

### 3.3 The only contradiction: SRz −25 with SN moved

| | measured point PIX / PIY | predicted PIX / PIY | measured focus (edge analysis / notes) | predicted ZPS |
|---|---|---|---|---|
| first set (SN −1.856) | 110 / 150 | 112 / 152 | 53.21 / 53.17 | 53.41 |
| last set (SN −1.581) | 161 / 158 | 152 / 150 | 53.55 / 53.61 | 53.82 |

In both sets the measured focus is closer to the ZP (smaller ZPS), by 0.20–0.27 mm, while across the beam they are only a few µm off.

Figure (under this heading): top, the focus ZPS "measured − model"; bottom, the lateral difference of the same edge between SRz −5 … −20 and the SRz 0 slides. Green = the SRz axis from the SN-kept data only (final configuration), red = the axis fitted on the two SN-moved sets (rejected), grey = the 11-17 configuration. The overall offset of about +0.35 of the grey curve only comes from its H of 0.748 (the coordinate difference to H 1.0); what matters is how it changes with SRz.

## 4. About "the SN motor reading / travel is wrong"

The data **do not support** this:

1. **The SRz 0 slides show that the SN travel is right.** Over −1.86 … +1.15 mm (including −1.86 mm, as large as in the two SRz −25 sets), the focus error is ≤ 0.011 mm and the edge position ≤ 10 µm.
2. **An SN error would also show across the beam.** SN moves along n = (1, 1)/√2, half across the beam and half along it. A deviation of 0.2–0.27 mm along the beam needs SN to be about 0.3–0.4 mm off, which would move the point ≥ 0.2 mm across the beam, i.e. PIX off by more than 200 µm. The measured difference is 2–9 µm.
3. **ST and SN are both below SRz.** Turning SRz does not change their directions in the lab. Even if ST / SN were mounted on SRz, a slide of 1.5–1.8 mm at SRz −25 would give about 0.7 mm across the beam, which is not seen either.

Other explanations that can be excluded:
- **Marking error** (position of D1 on the photo, reading the point on the map): a photo marking error only shifts the whole plate frame and affects all sets the same way; it cannot produce a deviation in two sets only. Reading the point on the map is ±4–10 µm, i.e. < 0.01 mm in ZPS. Making up 0.2 mm would need the SRz axis moved by about 0.5 mm, and the edge positions would then be off by more than 100 µm.
- **SRz angle error**: 0.2 mm needs about 2°, which would give about 200 µm across the beam.
- **ZPS scale**: the slides show 1:1, down to 51.17.
- **H**: H = 1.0 is measured. The surface tilt of about 1° gives only about 2 µm between edge C and edge B (v difference 0.13 mm).

What remains:
- a problem that only appears at SRz −25 (there are no SN-kept data at SRz −25 to test it);
- ST and SN errors at SRz −25 at the same time whose lateral components cancel exactly (unlikely);
- a systematic bias of the focus judgement in the SRz −25 scans (edge analysis and notes agree, so unlikely).

**Two measurements at the next beamtime that separate them:**
1. SRz −25, SN kept, measure the focus;
2. SRz −10, SN moved by about 1.5 mm (ST compensating), measure the focus and the point position.

If 1 is right and 2 is wrong, the problem is "moving SN at SRz ≠ 0"; if 1 is already wrong, the problem is SRz −25 itself.

## 5. New configuration (final)

Premises fixed (user, 2026-11-20):
- H of Cav = 1.0 mm, measured from the top of the riser to the sample surface.
- ZP working distance taken as ZPS 53.717: at the anchor (ST −3.4982 / SZ 36.538 / SN −0.05173 / PIX 138 / PIY 142), the tracked point is in focus at ZPS 53.717 and exactly at the lab origin (analyzer focus).
- The 11-14 capillary configuration is not used for now. First fix the rotation axes with the ZP data, then run another capillary test (beam spot position and CPS only).

About the 0.033: changing H by ±0.033 only changes SN_f; the ZPS predictions of all Cav sets change by ≤ 0.003 mm (checked with the program). So the difference between 53.75 and 53.717 can only come from the focus judgement itself, not from the height. With 53.717 the residuals of the 4 slides are +0.011 / −0.008 / +0.002 / −0.006; with 53.75 they would all be −0.02 … −0.04.

### 5.1 Gating plate (Cav): `calibration_2026-11-20_142936_zone_plate.json`

| parameter | 11-15 | 11-17 | **11-20** | 11-20 − 11-15 | 11-20 − 11-17 |
|---|---|---|---|---|---|
| ST0 | −0.8127 | −0.6773 | **−0.6482** | +0.1645 | +0.0291 |
| SZ0 | 41.2059 | 41.1430 | **41.0940** | −0.1119 | −0.0490 |
| SN_f | −0.7983 | −0.7983 | **−1.0517** | −0.2534 | −0.2534 |
| SRn axis u | −0.0321 | 0.1033 | **0.1325** | +0.1646 | +0.0292 |
| SRn axis v | −0.0566 | −0.1195 | **−0.1682** | −0.1116 | −0.0487 |
| SRz offset_t | −0.1450 | −0.0096 | **−0.1878** | −0.0428 | −0.1782 |
| SRz offset_n | 2.7750 | 2.7750 | **2.3610** | −0.4140 | −0.4140 |
| ZPS at the lab origin (focus) | 53.7502 | 53.7502 | **53.717** | −0.033 | −0.033 |
| tracked point on the plate (u / v) | 2.698 / 4.660 | 2.833 / 4.597 | **2.862 / 4.548** | +0.164 / −0.112 | +0.029 / −0.049 |
| H of the tracked point | 0.748 | 0.748 | **1.000** | +0.252 | +0.252 |

Physical changes, independent of the frame:
- **SRn axis relative to the tracked point: unchanged** (u −2.730 / v −4.716). The numerical changes of ST0, SZ0 and the SRn axis all come from the position of the tracked point on the photo.
- **SRz axis relative to the tracked point: across the beam 0.489 → 0.229 mm, 0.26 mm closer**; along the beam 4.49 → 4.52 mm (+0.03). This is a real change of a mechanical parameter, from the edge positions and foci of the SRz −5 … −20 line scans.
- **SN_f −0.253 mm**: from H 0.748 → 1.0.
- **Working distance −0.033**: ZPS 53.717 focuses on the origin (was 53.7502).

Checks:
- anchor, 4 slides, SRz −5 … −20: ZPS ≤ 0.016 mm, edge position ≤ 5 µm.
- SRn 140 / SRz −15, not in the fit: PIX 139 (measured 138), ZPS 54.34 (measured 54.33).

### 5.2 Standard plate: `calibration_2026-11-20_142937_zone_plate.json`

Same method as on 11-19: ZP working distance unchanged (now ZPS 53.717 = origin), SN_f unchanged, SRn / SRz axes fixed in the lab and converted to the standard-plate frame (the program checked that the axes of the two plates are at the same place in the lab).
Data: device S1/D1 of 11-19 (plate x 1.396 / y 5.549), found at SRn 120 / SRz 0 at ST −2.146, SZ 35.568, SN −0.05, PIX 84, PIY 138, in focus at ZPS 53.82, i.e. 0.103 mm downstream of the origin.

| parameter | 11-19 | **11-20** | change |
|---|---|---|---|
| ST0 | −0.7666 | **−0.7432** | +0.0234 |
| SZ0 | 41.1290 | **41.1290** | 0 |
| SN_f | −0.7983 | **−1.0517** | −0.2534 |
| SRn axis u | 0.0140 | **0.0375** | +0.0235 |
| SRn axis v | −0.1335 | **−0.1332** | +0.0003 |
| SRz offset_t | −0.0989 | **−0.2828** | −0.1839 |
| SRz offset_n | 2.7750 | **2.3610** | −0.4140 |
| ZPS at the origin | 53.7502 | **53.717** | −0.033 |
| device H | 0.6989 | **0.9289** | +0.2300 |

- ST0 +0.023 and SRn axis u +0.023: the device in focus is 0.103 mm downstream of the origin (was 0.070 mm). The extra 0.033 along the beam becomes 0.023 along ST at SRn 120 / SRz 0.
- Device H 0.699 → 0.929: from the new SN_f.
- gating − standard: ST0 +0.095, SZ0 −0.035 (on 11-19, from 11-17: +0.089 / +0.014). The seating height difference of the two plates is still within the photo and seating errors; PLATE_SEAT_V stays 0.

At the next start QuickAlignment loads the newest ZP configuration: **142937 of the standard plate**. The seat difference of the two configurations is 0 and the rotation axes are the same in the lab; changing the plate only changes ST0 / SZ0 by the seating offset (about 0.1 mm).

## 6. Program changes (same day, decided by the user)

Reason: today's analysis shows that "the focal length of the focusing optic is fixed, so the ZPS / CPS in focus gives the position of the sample surface along the beam" is much more precise than judging the camera reference line by eye (about ±0.05 mm): about ±0.02 mm for the ZP, i.e. about ±0.014 mm in H. The names and functions of two buttons were changed accordingly.

| button (tab) | before | now |
|---|---|---|
| **Set SN by eye** (Samples tab, was *Correct H*) | H from the SN set by eye, and that SN locked | same function, marked as rough (±0.05 mm). On *Samples placed → Stage* it first asks whether the SN where the sample top reaches the reference line is this value (also for a value typed in the SN box but not set) |
| **Fine tunings by ZPS/CPS** (Stage & Optics tab, was *Move found sample to analyzer focal plane*) | pulled the found sample back along the beam to the analyzer focal plane; checked H only after an SRz turn; at SRz 0 computed H but did not save it | one line under the button: the focal length of the focusing optic is exact, so it can correct the sample position and height and pull it back to the analyzer focus at once. **SRz 0**: from the focus, corrects Δx (this sample), Δy (seating offset of the holder, SZ of all samples), ΔH (this sample). **After an SRz turn**: corrects H only if one ΔH explains the ST, SZ and ZPS errors together. Then SN (ST compensating, SZ unchanged) pulls the surface back to the focal plane, and ZPS / CPS return to the exact value of the configuration |
| *Found here* (Stage & Optics tab) | assumed the sample exactly at the analyzer focus, corrected Δx, Δy, ΔH | **removed**: the SRz 0 correction of *Fine tunings* is the same, with the focus read from the focusing optic instead of assumed. The agent tool `align_found_here` is kept (for not focused, and for converting from an old configuration; the program has neither) |

Other:
- `core.stage.found_offset` has a new parameter `y` (position of the focus along the beam; y = 0 is the old Found here).
- The three user guides, the correction-button memos (`docs/correction_buttons_*.md`), alignment_procedure, README, STAFF_GUIDE, the agent text and `API.md` were updated. Tests: 258 passed (new: SN confirmation, position and H correction at SRz 0, refusal without change, etc.).
- **CadCollision** now reads the newest ZP configuration by default (as QuickAlignment; currently 142937 of the standard plate), so its rotation axes follow every new configuration. The code that loads `CAD/src` as `quickalignment.cadmodel` had been lost, so CadCollision did not start; it is restored, 22 CAD tests pass and the window opens normally.

## 7. Not solved yet

1. **SRz −25 with SN moved**: focus 0.20 / 0.27 mm off (section 4). Also the PIY of the last set is 158, predicted 150 (8 µm). The two measurements of section 4 are needed to separate the causes.
2. **Anchor focus**: the notes say 53.75, the slides give 53.717 ± 0.008. The two anchor line scans are still getting sharper at the ends of their range (53.70 / 53.78), so they cannot decide. At the next ZP beamtime a fine scan at the anchor over 53.6–53.9 would confirm it.
3. **SN_f differs by 0.23 mm from the 11-14 capillary (Si 0.5 mm)**: left aside by the user's decision. Once the ZP has fixed the rotation axes, another capillary test (spot position + CPS).
4. **The ZPS default of CadCollision is still 53.7502** (its own optics model); with the new working distance the analyzer focus corresponds to 53.717. A difference of 0.033 mm, very small for the collision check; to be decided.
5. **User-guide screenshots and PDF guides not regenerated**: the Qt offscreen mode of the screenshot script crashes on this computer as soon as a dialog opens (the program itself runs normally). The link to the new screenshot `fine_tuning.png` was removed from the guides; the old screenshots still show the old buttons.
6. **The agent tool `align_found_here` cannot take ZPS / CPS yet**: for the agent to do *Fine tunings* too, it needs a focusing-optic position parameter.

The current state of these points is in `ISSUES_OPEN_en.md` / `ISSUES_RESOLVED_en.md`.

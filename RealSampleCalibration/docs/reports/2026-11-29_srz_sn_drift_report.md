# Plate re-inserted: SRz axis from two devices, and an SN drift at large SRz (zone plate, 2026-11-29)

Sample: `20261129.json` (gating plate, two Si substrates S1 / S2, H = 1.0 mm; devices D1 on S1 and D2 on S2, new definitions; S3 … S7 rough gold-line positions, not used today). Zone plate + OSA, 95 eV, SRn 120 throughout.
New configuration: `configs/calibration_2026-11-29_134747_zone_plate.json` (newest zone-plate file, loaded at start).
Scripts, data and figures: `RealSampleCalibration/docs/reports/src/srz_2026-11-29/` (`fit_srz_d1d2.py`, `drift_fit.py`, `save_srz_config.py`, `report_figs.py`).
Related: `2026-11-27_srn_srz_axes_report.pdf` (previous mounting), `2026-11-29_photo_registration_memo_zh.md` (device positions from the plate photo).

## 1. Summary

- **Plate re-inserted.** D1 and D2 were found 0.23 mm and 0.04 mm from their file positions. The difference between the two (the D1–D2 distance is 0.105 mm shorter than in the file) cannot come from re-inserting a rigid plate, so it is mostly the device coordinates themselves (taken from a blurred low-magnification photo). No common shift of the plate along the surface normal: the ZPS at SRz 0 agrees with the model within ±0.013 for both devices.
- **Plate tilt**: the D2 − D1 focus difference is 0.025 mm larger than the 11-27 tilt predicts, about 0.2° along the D1–D2 direction, close to the reading error. With two points only this one component is seen; the tilt was not refitted.
- **SRz axis**: from D1 (SRz 0 … −20, SN moved to the analyzer focus) and D2 (SRz 0 … −10, SN kept), each device with its own position and ZPS zero: **offset_t −0.2825 ± 0.027, offset_n +2.2529 ± 0.025 mm** (11-27: −0.3027 / +2.2240, within 1σ). chi2 12.0 / 16, positions within 10 µm, ZPS within 0.008. With SN moved to the focus the ZPS stays at 53.86–53.87 down to SRz −20.
- **SN drift**: the first time the stage went to SRz −25, the point moved off by about 0.1 mm, mostly along the beam. It **stayed off** at SRz −20 and −25, for both SN values tried, and was **mostly gone after going back to SRz 0**. Expressed as a stage offset (true − read): **dSN ≈ −0.10 mm, dST ≈ +0.04 mm, dSZ ≈ 0**. A single wrong SRz reading does not fit; a pure SN offset fits only roughly (0.03–0.05 left in the ZPS). Most likely a one-off mechanical displacement of the stage at large |SRz|, released at small |SRz|; the copper braid is the suspect. D2 at SRz −15 showed the same, smaller.
- The points taken while the stage was displaced are not used in the configuration.

## 2. What was measured and how

- All points at SRn 120. Positions: the device centred in an SPEM map (ST, SZ plus the piezo PIX, PIY); focus: ZPS at best focus (± 0.01).
- **SN kept** (−0.053): the ZPS follows the point along the beam. **SN moved**: SN and ST are moved together so that the model puts the point back on the analyzer focus; the ZPS should then stay constant.
- SZ lower limit set to 33 (`configs/motor_limits.json`) on the user's request.
- Each device is compared only with its own SRz 0 measurement (and the fit gives each device its own free position and ZPS zero), so the device coordinates in the file do not enter the SRz result.

![Figure 1. (a) The plate photo of 2026-11-17 registered on the riser corners, with D1 / D2 (red) and the gold-line points S3 … S7 (yellow) at their file positions; the ST / SZ printed there are the first predictions of the day (SN −0.053, 11-27 configuration). (b) Front view of the plate: the devices at their file positions (open circles) and where the beam found them (dots); arrows magnified ×10.](src/srz_2026-11-29/figs/fig1_plate.png)

## 3. The plate after re-inserting (SRz 0)

| | file u / v (mm) | found u / v (mm) | found − file (µm) | ST | SZ | SN | PIX | PIY | ZPS |
|---|---|---|---|---|---|---|---|---|---|
| D1 | 3.187 / 4.534 | 2.996 / 4.656 | −191 / +122 | −3.9018 | 36.629 | −0.053 | 215 | 253 | 53.715 |
| D2 | −2.663 / 1.152 | −2.673 / 1.186 | −10 / +34 | 1.8505 | 40.080 | −0.053 | 64 | 230 | 53.840 |

- The two devices were calibrated separately, so their file errors are independent. A plate inserted with an offset would move both by the same amount (plus a small rotation). Here they differ by 0.18 mm in u and 0.09 mm in v, and their distance is 0.105 mm shorter than in the file, which a rigid plate cannot do. At least 0.1 mm is therefore an error of the device coordinates. A common shift in SZ (the user's first guess for an insertion error) is at most +0.03 … +0.13 mm and cannot be separated from the device errors with two points.
- The ST0 / SZ0 of the configuration come from the 11-27 definition of D2, so an absolute shift of the plate since 11-27 cannot be measured today anyway.
- Along the normal: the ZPS of D1 is 0.013 below and that of D2 0.013 above the model, so the plate does not sit higher or lower than before (within ~10 µm).
- Tilt: measured ZPS D2 − D1 = 0.125, the 11-27 tilt predicts 0.100 at the found positions. The extra 0.025 over 6.65 mm is ~0.2° along the D1–D2 direction (reading error of the difference ± 0.014, so about 2σ). A third point off the D1–D2 line is needed for the full tilt.

## 4. SRz axis (D1 and D2)

### 4.1 Data (SRn 120)

| point | SRz | SN | ST | SZ | PIX | PIY | ZPS | used |
|---|---|---|---|---|---|---|---|---|
| D2 | −5 | −0.053 (kept) | 1.6633 | 39.996 | 154 | 148 | 53.568 | yes |
| D2 | −10 | −0.053 (kept) | 1.5208 | 39.996 | 155 | 150 | 53.34 | yes |
| D2 | −15 | −0.053 (kept) | 1.3365 | 39.998 | 184 | 158 | 53.04 | no: shape odd (user), off (section 5) |
| D1 | −5 | −0.237 (moved) | −4.2318 | 36.503 | 165 | 123 | 53.87 | yes |
| D1 | −10 | −0.562 (moved) | −4.481 | 36.503 | 156 | 124 | 53.86 | yes |
| D1 | −15 | −0.908 (moved) | −4.7061 | 36.503 | 154 | 124 | 53.86 | yes |
| D1 | −20 | −1.271 (moved) | −4.8964 | 36.504 | 148 | 122 | 53.87 | yes |
| D1 | −25 | −1.649 (moved) | −5.0566 | 36.504 | 192 | 120 | 53.75 | no: SN / SRz reading suspected (section 5) |

The SRz 0 points are in section 3. The D1 SRz series was planned with SN moved because with SN kept the ZPS would have to go up to 56.7 at SRz −30.

### 4.2 Fit

- Free: the SRz axis (offset_t, offset_n) and, for each device, u, v and a ZPS zero (8 parameters, 24 data). Kept from 11-27: ST0, SZ0, SN_f, SRn axis, plate tilt, optics reference.
- Result: **offset_t −0.2825 ± 0.027, offset_n +2.2529 ± 0.025 mm**, chi2 12.0 / 16. With the 11-27 axis (device positions still free) the same points are within 11 µm and 0.012: the axis has not changed beyond the errors.
- D1 and D2 lie on opposite sides of the SRz axis across the beam (u ≈ +3 and −2.7), so their ST moves in opposite directions as SRz turns; together they fix both offsets well.
- With SN moved to the analyzer focus, D1 reads ZPS 53.86–53.87 at SRz −5 … −20 (model 53.88): the focus stays constant, as on 11-27.

## 5. SN drift at large SRz

### 5.1 Observations

![Figure 2. Every D1 / D2 point of the day in measurement order, against the new model (each device at its fitted position and ZPS zero). Top: position residual along u (dots) and v (squares), band ± 10 µm. Bottom: ZPS residual, band ± 0.01. Blue: used in the SRz fit. Red: off. Green: back at SRz 0 after the tests. *: SN moved to the analyzer focus.](src/srz_2026-11-29/figs/fig2_sequence.png)

- D1 was fine down to SRz −20. At the first SRz −25 it was off by −40 µm in u and −0.11 in the ZPS. The user suspected that either the SRz or the SN reading was wrong at SRz < −20.
- To separate the two, the SRz and SN values were swapped between −20 and −25 (tests A and B), and SRz −20 was repeated with its original SN:

| test (D1) | SRz | SN | ST | SZ | PIX | PIY | ZPS | du (µm) | dZPS |
|---|---|---|---|---|---|---|---|---|---|
| A | −20 | −1.649 | −4.5183 | 36.531 | 206 | 150 | 53.19 | −53 | −0.138 |
| B | −25 | −1.270 | −5.4375 | 36.532 | 192 | 144 | 54.30 | −38 | −0.098 |
| SRz −20 again | −20 | −1.27 | −4.8980 | 36.531 | 208 | 148 | 53.75 | −54 | −0.114 |
| back to SRz 0 | 0 | −0.050 | −3.9004 | 36.531 | 246 | 146 | 53.69 | −29 | −0.023 |

- All three tests are off in the same way, including SRz −20 with the SN that was fine before. So the offset does not depend on the SRz or SN value of the point: it appeared once (at the first SRz −25) and stayed. Back at SRz 0 most of it was gone: along the beam −2 µm instead of ~−100 µm, but −29 µm in u is left.
- D2 at SRz −15 (SN −0.053, earlier in the day) showed the same signature, smaller. D1 at −5 … −20, measured after it, was fine again. Whether SRz passed near 0 between the two series was not noted.

### 5.2 How large: stage offset (true − read) that puts each point back

| point | dST (µm) | dSN (µm) | dSZ (µm) | along the beam / across (µm) | SN only: dSN, ZPS left | SRz only: dSRz, ZPS left |
|---|---|---|---|---|---|---|
| D2 SRz −15 | +34 | −74 | +8 | −76 / −28 | −53 µm, −0.033 | −0.02°, −0.091 |
| D1 SRz −25 | +43 | −95 | −5 | −98 / −37 | −71 µm, −0.043 | +0.66°, −0.071 |
| test A (−20) | +48 | −116 | −2 | −116 / −48 | −88 µm, −0.047 | +0.80°, −0.087 |
| test B (−25) | +35 | −85 | −9 | −85 / −36 | −66 µm, −0.035 | +0.62°, −0.060 |
| SRz −20 again | +30 | −99 | −4 | −91 / −49 | −82 µm, −0.029 | +0.77°, −0.065 |
| back to SRz 0 | −13 | −16 | −6 | −2 / −20 | −25 µm, +0.012 | +0.25°, −0.002 |

- A free translation of the stage (dST, dSN, dSZ: three unknowns for u, v, ZPS) puts every point back exactly. While displaced (the four D1 points after the first −25) it is **dST +30 … +48, dSN −85 … −116, dSZ −9 … −2 µm; mean +39 / −99 / ≈ 0 µm, 106 µm in total**, about 0.1 mm along the beam and 0.04 mm across it.
- **SN alone** (dSN −66 … −88 µm) leaves 0.03–0.05 in the ZPS (3–5σ) and +10 … +16 µm in u: close, but not enough. **SRz alone** (+0.6 … +0.8°) leaves 0.06–0.09 in the ZPS: does not fit.
- Back at SRz 0 the offset left (−29 µm in u, −0.023 in the ZPS) fits either a 25 µm SN offset or a 0.25° SRz offset; one point cannot tell them apart.

![Figure 3. (a) The stage stack. ST, SN and SZ are at the bottom and their directions stay fixed in the lab; the SRz stage sits on them, so the SRz axis moves with SN. A translation of any stage below SRz (or of the SRz stage on them) moves everything above it rigidly. (b) Top view at SRn 120, lab frame (beam along +y, analyzer focus at the origin): the fitted stage offset of each off point, drawn ×20; dashed: the pure −SN direction.](src/srz_2026-11-29/figs/fig3_drift_top.png)

### 5.3 Does the position of the SRz axis matter?

- The stack is, bottom to top: ST / SN / SZ → SRz → SRn → piezo → plate. The SRz axis rides on the translation stages, so it moves with SN and ST.
- A drift that is a **translation** (the SN slide pulled, or the SRz stage pulled on its mount) moves every point on the plate by the same vector. Its signature therefore does not depend on where the SRz axis is, and it does not depend on which device is looked at.
- A drift that is a small **rotation** (a twist of the stage) would move points by an amount that grows with their distance from the axis. D1 and D2 measured at the same angle without turning back would then be off by different amounts.
- The fitted SRz axis is not affected: no displaced point is in the fit, and the fitted points show no sign of a drift (all within 10 µm).

![Figure 4. Position residual against ZPS residual of the off points. The lines are the directions a single error would give at SRz −25: SN reading off (orange), SRz reading off (blue), the stage moved purely along the beam (purple). The off points lie between "SN" and "along the beam", not on any single line. Grey: the points used in the SRz fit.](src/srz_2026-11-29/figs/fig4_signature.png)

### 5.4 Interpretation

- A **one-off mechanical displacement** of about 0.1 mm, mostly along the beam (mainly −SN with some +ST), caught when the stage turned to SRz −25 (and once at −15 on D2), held while the stage stayed at large |SRz|, and mostly released when it went back to SRz 0.
- Suspect (user): the **copper braid** pulls on the stage at large |SRz|. A pull in a direction that is not exactly along SN would give exactly this mix of SN and ST. The model does not rule out other mechanical causes (backlash, a slipping clamp).
- Not a reading error of a single motor: SRz alone does not fit, and SN alone leaves 3–5σ in the ZPS; the offset also does not follow the SN or SRz value of the point.
- 0.1 mm along the beam is twice the 50 µm the analyzer focus tolerates: spectra taken after such a drift would be distorted.

## 6. How to check the drift

1. **Loop on one point.** D1 at SRn 120: SRz 0 → −10 → −20 → −25 → −30 → −20 → −10 → 0, setting ST / SN / SZ to the model values at each step and reading only PIX and ZPS. This shows at which angle the offset appears and at which it goes away (hysteresis).
2. **Watch and move the braid.** Look at the copper braid near SRz −25; loosen or re-route it and repeat the loop. If the offset disappears or shrinks, the braid is confirmed.
3. **Translation or rotation.** At a large angle, after the offset has appeared, measure D1 and then D2 without turning SRz back. The same offset on both means a translation; different offsets mean a twist.
4. **Separate SN from SRz in the residual at SRz 0.** Repeat the return to SRz 0 from both directions (from −30 and from +5): an SRz backlash changes sign with the direction, an SN offset does not.

## 7. Configuration and files

- `configs/calibration_2026-11-29_134747_zone_plate.json`: SRz axis from section 4; everything else from 2026-11-27 21:54:18. The fit (with all residuals, including the points not used) is in its `check` record.
- `configs/motor_limits.json`: SZ 33 … 45 (other motors at their defaults).
- Plate photo registered: `20261117_120106.JPG`, corners (2085, 272), (7035, 272), (7050, 5040), (2100, 5085); annotated copy `20261129_points_on_photo.png`.
- `memo_to_pdf.py` now also renders figures (`![caption](path)`), used for this PDF.

## 8. Open points

1. **SN drift**: run the checks of section 6; until then, return to a known point after every excursion beyond SRz −20 and check it.
2. **SRz below −20**: not measured without the drift yet.
3. **Plate tilt**: only the D1–D2 component (~0.2°, about 2σ) is seen; a third point off that line is needed.
4. **SN_f** (analyzer focal plane on the camera line): still the 11-20 value.
5. **Device coordinates**: 0.1–0.2 mm off, from the blurred plate photo; see the photo memo (`2026-11-29_photo_registration_memo_zh.md`).

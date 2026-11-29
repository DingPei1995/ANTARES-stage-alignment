# Memo: capillary spot alignment and blur (2026-11-29, tests pending)

Chinese version: `2026-11-29_capillary_memo_zh.md`.

Gating plate, sample file `20261129.json` (H 1.0), D1 on S1. All measurements at SRn 120 / SRz 0.
Report of the same day: `2026-11-29_srz_sn_drift_report_en.pdf` (SRz axis, SN drift at large angles).

## 1. Current state

| item | value |
|---|---|
| ZP configuration | `calibration_2026-11-29_134747_zone_plate.json` (SRz axis from D1 + D2) |
| capillary configuration | `calibration_2026-11-29_161927_capillary.json`: optics mode, mechanics kept from the ZP configuration above. It records the capillary **before the translation**: ST0 -1.7635, SZ0 41.0685, CPS 61.432 at the analyzer focus |
| capillary motors: at first (spot off) | CPX 57.14, ZPZ 3.2423, Cap Rx 3.951, Cap Rz -0.364 |
| capillary motors: now (spot on the ZP spot) | CPX 56.562, ZPZ 3.3290, Rx and Rz not moved |
| ZP motors | ZPX 0.4683, ZPZ 23.511, not moved since 11-15 (confirmed by the user) |
| SZ travel | `configs/motor_limits.json`: 33 … 45 |

**Decided (2026-11-29 evening):** the translated position is kept; the configuration is updated to `calibration_2026-11-29_185958_capillary.json` (see section 7). The 16:19:27 version is the configuration at CPX 57.14 / ZPZ 3.2423, kept as an old version.

## 2. Measurements (D1)

| state | ST | SZ | SN | PIX | PIY | focus |
|---|---|---|---|---|---|---|
| ZP | -3.9018 | 36.629 | -0.053 | 215 | 253 | ZPS 53.715 |
| capillary predicted (from the 11-14/15 offset) | -4.7018 | 36.442 | -0.053 | 215 | 253 | CPS ≈ 61.47 |
| capillary, CPX 57.14 / ZPZ 3.2423 | -4.6494 | 36.378 | -0.051 | 150 | 86 | CPS 61.27 |
| predicted for the aligned spot (CPX 56.562 / ZPZ 3.3295) | -3.8323 | 36.529 | -0.051 | 150 | 150 | CPS 60.692 |
| capillary, CPX 56.562 / ZPZ 3.3290 | -3.8315 | 36.547 | -0.052 | 140 | 176 | CPS 60.69, map **blurry** |

(The ST after the translation was first typed as -3.3815 and later corrected to -3.8315.)

## 3. Conclusions so far

- **Offset of the two spots before the translation:** the capillary spot relative to the ZP spot is -0.817 in ST0 and -0.087 in SZ0. With parallel beams, the capillary beam is 0.578 mm towards the analyzer (-x) and 0.087 mm lower than the ZP beam. The prediction from the 11-14/15 offset is 13 µm off in ST and 0.10 mm off in SZ.
- **Working distance:** the CPS at the analyzer focus of the new configuration is 61.432. The old 11-15 capillary configuration, converted to the same frame, gives 61.532: -0.100.
- **The translation did what was predicted:** after it the two spots coincide within 10 µm (converted to PIX, PIY 150: ST -3.8415 vs -3.8323, SZ 36.521 vs 36.529), and CPS 60.69 is exactly the predicted value. So CPX along x and ZPZ along z are both 1:1, in the directions of the model.
- **Not solved:** after the translation the map of D1 is very blurry, as if out of focus. But the best CPS is 60.69 both in the PIX and in the PIY scans.

## 4. Possible causes of the blur (not confirmed yet)

The same best CPS in both directions only shows that there is **no strong astigmatism**, which rules out a large tilt of the capillary relative to the beam. It does not rule out:

1. **Off-centre illumination (most likely).** The upstream optics did not move; only CPX (-0.578) and ZPZ (+0.087) moved. The old CPX/ZPZ were the position where the capillary was aligned on the incoming beam. After the translation the beam may illuminate only part of the capillary aperture: the focal spot gets a tail or halo and the flux drops, but the best focus stays about where it was.
   - This also explains the original 0.58 mm offset: the ZP is a lens, its focus follows the ZP, and it focuses sharply even off the beam centre. The capillary must be centred on the beam. So most likely the ZP was off to one side of the beam and the capillary at its centre.
2. **The angles (Rx, Rz) are not at their optimum after the translation.**
3. **A larger focal spot overall.** If the upstream exit slit or the source got larger, the spot grows equally in both directions and the best CPS does not change. Only in this case do the upstream optics need adjusting.

**Relation to the upstream optics:** adjusting the upstream optics changes the illumination of both optics at once; it cannot remove their relative offset directly. If the two spots must coincide, the reasonable way is to leave the capillary at its best position and move the ZP (ZPX, ZPZ), or to keep the offset and let the program convert with the two configurations.

## 5. Test plan

The sample stage does not move: SRn 120, SRz 0, SN -0.052, ST and SZ on D1. Only the optics motors move, so the copper-braid problem does not come in.

### 5.1 Quick checks first
1. **Compare the flux:** focus at CPX 56.562 / ZPZ 3.329 and at CPX 57.14 / ZPZ 3.2423, compare I0 or the count rate.
2. **Compare the sharpness:** go back to CPX 57.14 / ZPZ 3.2423 and take a map of D1.
   - Sharp at the old position: the problem is where the capillary sits in the beam.
   - Blurry there too: check the upstream optics, the source, or the capillary itself.
3. **Flux-only scans:** CPX from 57.3 to 56.4 in steps of 0.1; ZPZ from 3.20 to 3.36 in steps of 0.02.
   - A peak: the incoming beam is narrower than this range; the peak is the centred position.
   - Flat: the beam is wide enough, the position is not the cause.

### 5.2 Cap Rz / Rx test (decide after the quick checks)
At every point record: the PIX/PIY of the D1 centre, the best CPS, the flux, the 20–80 % width of one edge, and the readings of Rz, Rx, CPX, ZPZ. Approach every angle from the same direction, and find the best CPS again after every angle change.

0. **Reference point:** record everything at the present angles.
1. **CPS walk:** same angles, CPS at CPS₀ − 0.3, CPS₀, CPS₀ + 0.2; record the D1 centre. Positive CPS moves towards the sample: mind the collisions.
   - Beam parallel to the CPS travel: the centre does not move.
   - Beam tilted: the centre moves linearly. Horizontal tilt about ΔPIX / (1000·√2·ΔCPS) rad, vertical tilt about ΔPIY / (1000·ΔCPS) rad. The signs come from the model; at the beamline just record the raw data.
2. **Rz scan:** Rz at −0.464, −0.414, −0.364, −0.314, −0.264.
   - At each point first look at the flux (rocking curve).
   - Take maps at −0.464, −0.364, −0.264: the lateral shift of the centre in focus gives the distance L from the pivot to the focus: shift = L × rotation. Horizontally the shift is about ΔPIX / (1000·√2) mm.
   - One CPS walk at each end: the difference of the two tilts is how much these 0.2 units really turned: about 3.5 mrad if the unit is degrees, only 0.2 mrad if it is mrad. The sign of the difference gives the Rz direction. This does not depend on where the pivot is.
3. **Rx scan:** Rx at 3.851, 3.901, 3.951, 4.001, 4.051, as in step 2, looking at PIY. Confirms "tip up = positive".
4. **Back to the reference:** measure the reference point again: reproducibility and backlash.
5. **Optional:** switch back to the ZP and do a ZPS walk (±0.3) on D1: the tilt of the ZP beam, to tell whether the two beams are parallel.

### 5.3 How to decide
| observation | conclusion |
|---|---|
| flux maximum at the present angles, map sharp | angles fine; check the illumination or the source |
| flux maximum elsewhere, map sharper there | the angles need re-optimising after the translation; write the new angles into the configuration |
| turning the angle does not move the centre in focus, only the CPS-walk slope changes | the pivot is near the focus (L ≈ 0), the model assumption holds |
| turning the angle moves the centre clearly | L from the shift, into the optics geometry model |
| difference of the CPS-walk slopes at both ends matches the rotation | unit confirmed, and the direction from the sign of the difference |

## 6. What to update together
- **Optics geometry model** (`src/quickalignment/optics/geometry.py`, `OpticsGeometry/optics_geometry.json`):
  - `CAP_RZ_SIGN` is provisional ("tip towards the analyzer = negative") and **needs confirming**;
  - `pivot_to_focus` is 0 (unknown);
  - the capillary reference is still that of 11-14: CPX 57.14, ZPZ 3.2395, Rz -0.408, Rx 3.9056, CPS 61.5075.
- **QuickAlignment capillary configuration:** see section 1 ("decided").
- **Tool:** the optics mode of the program (rsc, `mode='optics'`, mechanics kept from ZP 13:47:47) updates ST0, SZ0 and the CPS reference from one point.

## 7. After adjusting the upstream Wolter mirror (2026-11-29 evening)

The capillary did not move (CPX 56.562, ZPZ 3.329, Rx 3.951 / Rz -0.364 not changed, not re-read this time); only the Rz of the upstream Wolter mirror was adjusted. The photon-emission intensity and the resolution both improved clearly; it looks as if the light was moved onto the capillary, which supports hypothesis 1 of section 4 (off-centre illumination).

| Wolter mirror | value |
|---|---|
| M3Z | 34400 |
| M4Z | 35850 |
| RZ | -23500 (at the end of its travel, intensity still rising) |

**D1 measurement (SRn 120 / SRz 0):** ST -3.8298, SZ 36.518, SN -0.052, PIX 156, PIY 148, CPS 60.73. Before the Wolter change: ST -3.8315 / SZ 36.547 / PIX 140 / PIY 176 / CPS 60.69. Converted to PIX, PIY 150, the two positions differ by less than 10 µm and the CPS by 0.04 (within the reading error of 0.1). So the Wolter changed the illumination, not the position of the focal spot.

**New configuration `calibration_2026-11-29_185958_capillary.json`** (optics mode, one point, mechanics kept from ZP 13:47:47):
- ST0 -0.9389, SZ0 41.1465. Against the ZP configuration (-0.9464 / 41.1557): +7.5 µm / -9.2 µm; the two spots coincide within 10 µm.
- CPS at the analyzer focus 60.894. The 16:19:27 version had 61.432: -0.539, consistent with the CPX change of -0.578.
- One point only, so the SRn and SRz axes are not checked with the capillary.

**Next:**
- Since RZ is at its limit, CPX may need to go up. For example at CPX 56.8 (ZPZ unchanged), D1 is predicted at ST -4.174 / SZ 36.521 (PIX, PIY 150), SN -0.052, CPS ≈ 60.93, interpolated from the two measurements at CPX 57.14 and 56.562. Per +0.1 of CPX, ST changes by -0.141 and CPS by +0.100.
- Cap Rx / Rz checks: as in section 5.2, with the measurement above as the reference point.

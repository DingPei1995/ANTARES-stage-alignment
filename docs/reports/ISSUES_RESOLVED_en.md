# Resolved issues (as of 2026-12-12)

Chinese version: [`ISSUES_RESOLVED_zh.md`](ISSUES_RESOLVED_zh.md)

Collected from all reports and memos in `docs/reports/`. Each entry gives the file where the problem first appeared,
how it was solved, and its present state. Open issues are in [`ISSUES_OPEN_en.md`](ISSUES_OPEN_en.md). When an
issue is solved, move it from there to here, with the date and the evidence.

File abbreviations:
- **R11-14**: `2026-11-14_capillary_real_sample_calibration_en.pdf`
- **R11-15**: `2026-11-15_zone_plate_calibration_srz_axis_en.pdf`
- **R11-17**: `2026-11-17_zp_capillary_geometry_en.pdf`
- **M11-20**: `2026-11-20_cav_zp_memo_en.md` (Chinese: `_zh.md`)
- **T11-20**: `2026-11-20_retest_zps_vs_srz_todo_en.md`
- **R11-29**: `2026-11-29_srz_sn_drift_report_en.md`
- **C11-29**: `2026-11-29_capillary_memo_en.md` (Chinese: `_zh.md`)
- **P11-29**: `2026-11-29_photo_registration_memo_en.md` (Chinese: `_zh.md`)
- **M12-12**: `2026-12-12_photo_modes_memo_en.md` (Chinese: `_zh.md`)
- **E12-12**: `2026-12-12_riser_edges_memo_en.md` (Chinese: `_zh.md`)
- The configurations are described in the `comment` field of `configs/calibration_*.json`; there is no separate report
  for them (the 11-27 report file is not in the repository, see ISSUES_OPEN).

## Stage mechanics (rotation axes, SN, ZPS)

| # | issue | source | how it was solved | solved |
|---|---|---|---|---|
| 1 | The 2026-10-24 configuration put the sample 0.97 mm off in ST and 0.39 mm in SZ, with the capillary 2.2 CPS out of focus | R11-14 §1 | full recalibration on a real sample, 5 sets within ≤ 0.016 mm | 11-14 |
| 2 | SN_f had never been measured (October used an assumed −0.525) | R11-14 §6 | first measurement: the sample surface is at the analyzer focus at SN −0.30 | 11-14 (later re-check: ISSUES_OPEN #4) |
| 3 | The calibration fitted the "SN kept" sets as if they were at the analyzer focus (the SRz −10 set was 0.6 mm from it, wrong fit) | R11-14 §3, §7 | new parameter `sn_kept`: such sets enter the fit as ST, SZ, CPS equations | 11-14 |
| 4 | The Si substrate of the calibration was taken as 0.525 mm, it is 0.500 mm | R11-14 §8 | refitted; only SN_f and SRz offset_n change, by 0.025 mm | 11-14 |
| 5 | The PIY direction was reversed in the model | R11-14 §8 | confirmed at the beamline, `StageModel._piezo` fixed | 11-14 |
| 6 | The PIX direction had not been checked | R11-14 §8, §10 | confirmed at the beamline: as in the model, no code change | 11-15 (R11-15 §3) |
| 7 | The SRz axis was 0.97 mm off across the beam (the capillary CPS cannot resolve that direction) | R11-15 §5 | SRz axis redetermined from ZP foci; refined on 11-20, 11-27 and 11-29; 11-29 result offset_t −0.2825 ± 0.027, offset_n +2.2529 ± 0.025, within 1σ of 11-27 | from 11-15, final 11-29 |
| 8 | The ratio of ZPS to the focus displacement looked like 1.015 / 0.95–0.97 | R11-15 §4 | a zero-point error from taking the anchor focus as 53.75; corrected it is 1:1 | 11-20 (M11-20 §3.1) |
| 9 | Anchor focus: notes 53.75, slides give 53.717 ± 0.008 | M11-20 §7.2 | the 11-20 configuration uses 53.717; on 11-27 a new optics reference (D2 in focus at ZPS 53.83, analyzer focus at 53.893) replaced the old anchor | 11-27 (superseded) |
| 10 | The SRn axis rested on one SRn rotation (no redundancy); "the piezo turns with SRn" not checked | R11-15 §7 | on 11-27, D2 at SRn 75 / 120 / 150 / 165, joint fit rms 5.8 µm; ZPS constant over the whole SRn range | 11-27 (configurations 185529, 215418) |
| 11 | ARPES showed a surface-normal tilt of about 1° | R11-15 §7 | the model has a tilt of the plate in the holder (tilt_u −0.263°, tilt_v +1.595°), fitted on the foci of gold-line points | 11-27 (configuration 122044; re-check after re-inserting: ISSUES_OPEN #5) |
| 12 | "Moving SN at SRz ≠ 0 goes wrong": on 11-15 / 11-20, at SRz −25 with SN moved by ~1.5 mm, the focus was 0.14–0.27 mm off | R11-15 §7, M11-20 §4, §7.1 | the tests proposed in M11-20 §4 were done: on 11-27 SN moved on S7 at SRz −10 / −15, ZPS constant; on 11-29 SN moved on D1 at SRz −5 … −20, ZPS 53.86–53.87 throughout. So **moving SN itself is fine**. The SRz −25 deviation turned out to be a mechanical displacement of the stage (ISSUES_OPEN #1) | 11-27 / 11-29 |
| 13 | The calibration could only keep the mechanics of the newest configuration of the same optic | R11-15 §2, §9 | `rsc_start(configuration=...)` takes the mechanics from any configuration | 11-15 |
| 14 | The fit did not weight the different reading errors | R11-15 §9 | weighted fit (positions ±0.02, capillary ±0.10, ZP ±0.02), reports chi²/dof and the least determined combination | 11-15 |

## Program and documentation

| # | issue | source | how it was solved | solved |
|---|---|---|---|---|
| 15 | The manual-annotation window started by the MCP server hung on Windows and never appeared | R11-14 §7 | the window starts detached from the server's stdin / stdout | 11-14 |
| 16 | The names and functions of *Correct H*, *Move found sample…*, *Found here* did not match their real precision | M11-20 §6 | now *Set SN by eye* (rough) and *Fine tunings by ZPS/CPS*; the *Found here* button removed | 11-20; "H is exact", Undo etc. added on 11-21 |
| 17 | User-guide screenshots and PDF guides not regenerated (old screenshots showed the old buttons) | M11-20 §7.5 | screenshots (`fine_tuning.png`, `fine_tuning_controls.png`, …) and the three PDFs updated | 11-20 / 11-27 |
| 18 | The code loading `quickalignment.cadmodel` was lost, CadCollision did not start | M11-20 §6 | restored (note: the CAD code is not in this repository now) | 11-20 |
| 19 | The focus positions of the optics only held at 95 eV | R11-17 §8 step 6 | the program supports other photon energies (`configs/optics_vs_hv.json`, agent tools `align_photon_energy`, `align_add_optic_hv_point`) | 11-22 |
| 25 | Riser corners from its edges found on the photo: could the program find them, and which of several parallel edges (back plate, plate outline, sample edges) is the riser's? | E12-12 (was ISSUES_OPEN #20) | the user turns the top-view photo upright and drags a box hugging the riser; on each side the strongest edge straight along its whole length (median gradient) in a band just inside the box line, refined; the band leaves out the other parallel edges. 4 of 5 test plates to 0.1–0.5 px, the fifth within 5 px. In the photo window after *Open photo…* (`ui/riser_finder.py`, `alignment/riser_edges.py`); the corners can be dragged or discarded | 12-12 |

## Capillary and optics

| # | issue | source | how it was solved | solved |
|---|---|---|---|---|
| 20 | The capillary spot relative to the ZP spot did not agree: configuration −0.80 / −0.19 mm, 11-17 test set −0.20 / 0.00 mm | R11-17 §5.1, §6 | on 11-29 both spots measured directly on the same device D1 (test T8): offset −0.817 / −0.087. Then the capillary was moved onto the ZP beam (CPX −0.578, ZPZ +0.087): the two spots coincide within 10 µm | 11-29 (C11-29 §3, §7) |
| 21 | Scale and direction of CPX, ZPZ not confirmed (tests T2 / T5) | R11-17 §4, §7 | the translation did what was predicted: CPX along x and ZPZ along z are 1:1, directions as in the model | 11-29 (C11-29 §3) |
| 22 | After the capillary translation the map of D1 was blurry | C11-29 §3, §4 | after adjusting the upstream Wolter mirror (M3Z 34400, M4Z 35850, RZ −23500) flux and resolution improved clearly, spot position unchanged (< 10 µm): supports "off-centre illumination" | 11-29 evening (C11-29 §7; RZ at its travel limit: ISSUES_OPEN #11) |
| 23 | Which capillary configuration to use, before or after the translation | C11-29 §1 | the translated position is kept, new configuration `calibration_2026-11-29_185958_capillary.json`; 161927 kept as history | 11-29 evening |
| 24 | The 11-14 capillary data disagree with the new 11-15 axes (CPS change at SRz −10: model +0.43, read +0.60) | R11-15 §7 | not pursued: the 11-29 capillary configurations keep the ZP mechanics and use optics mode only for ST0 / SZ0 / CPS; the 11-14 CPS readings were not precise enough anyway (±0.1–0.2) | 11-29 (superseded; checking the axes with the capillary: ISSUES_OPEN #10) |

## Recommendations no longer needed

- R11-14 §10 "restart the QuickAlignment MCP server to use the new calibration code": a one-off action, done long ago.
- R11-14 §10 "mark devices on a microscope photo rather than on the plate photo alone": the program has
  `align_register_device_photo` (orientation and least-squares fit improved on 11-20). The registration error itself
  remains, see ISSUES_OPEN #6.

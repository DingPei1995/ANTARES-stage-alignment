# Reports and memos

All reports and memos of the project are in this folder, named `YYYY-MM-DD_<topic>[_memo][_zh].<md|pdf>`.

- [`ISSUES_OPEN.md`](ISSUES_OPEN.md): problems not solved yet (merged from all reports and memos, with priority).
- [`ISSUES_RESOLVED.md`](ISSUES_RESOLVED.md): problems solved, with how and when.

| date | file | what |
|---|---|---|
| 2026-11-14 | [`2026-11-14_capillary_real_sample_calibration.pdf`](2026-11-14_capillary_real_sample_calibration.pdf) | capillary calibration on a real sample, device and Cav tests |
| 2026-11-15 | [`2026-11-15_zone_plate_calibration_srz_axis.pdf`](2026-11-15_zone_plate_calibration_srz_axis.pdf) | zone-plate calibration, SRz-axis correction |
| 2026-11-17 | [`2026-11-17_zp_capillary_geometry.pdf`](2026-11-17_zp_capillary_geometry.pdf) | 3-D model of the ZP and capillary, capillary spot discrepancy, test plan |
| 2026-11-20 | [`2026-11-20_cav_zp_memo.md`](2026-11-20_cav_zp_memo.md) ([pdf](2026-11-20_cav_zp_memo.pdf)) | memo (zh): Cav + ZP calibration re-check, new buttons |
| 2026-11-20 | [`2026-11-20_retest_zps_vs_srz_todo.md`](2026-11-20_retest_zps_vs_srz_todo.md) | to do: ZPS vs SRz, H error vs SRz-axis error |
| 2026-11-29 | [`2026-11-29_srz_sn_drift_report.md`](2026-11-29_srz_sn_drift_report.md) ([pdf](2026-11-29_srz_sn_drift_report.pdf)) | SRz axis from D1 + D2, SN drift at large SRz |
| 2026-11-29 | [`2026-11-29_capillary_memo_zh.md`](2026-11-29_capillary_memo_zh.md) | memo (zh): capillary spot alignment, blur, Wolter, test plan |
| 2026-11-29 | [`2026-11-29_photo_registration_memo_zh.md`](2026-11-29_photo_registration_memo_zh.md) | memo (zh): device positions from the plate photo |

Sources (scripts, data, figures): [`src/`](src/). The scripts of 11-14 / 11-15 are directly in `src/` (see
[`src/README.md`](src/README.md)); later ones in a dated subfolder: `src/geometry_2026-11-17/`, `src/cav_2026-11-20/`,
`src/srz_2026-11-29/`. Markdown memos are turned into PDF with `src/memo_to_pdf.py <memo.md>`.

Guides are not here: QuickAlignment user guide in `QuickAlignment/docs/`, RealSampleCalibration staff guide and
protocol in `RealSampleCalibration/docs/`, alignment procedure, rotation formula and correction buttons in `docs/`.

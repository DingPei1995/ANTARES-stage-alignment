# Reports and memos

All reports and memos of the project are in this folder, named `YYYY-MM-DD_<topic>[_memo]_<lang>.<md|pdf>`, where
`<lang>` is the language: `en` (English) or `zh` (Chinese). Every Chinese document has an English version with the
same name and `_en`.

- Open issues (merged from all reports and memos, with priority): [`ISSUES_OPEN_en.md`](ISSUES_OPEN_en.md) ·
  [中文](ISSUES_OPEN_zh.md)
- Resolved issues, with how and when: [`ISSUES_RESOLVED_en.md`](ISSUES_RESOLVED_en.md) · [中文](ISSUES_RESOLVED_zh.md)

| date | English | Chinese | what |
|---|---|---|---|
| 2026-11-14 | [pdf](2026-11-14_capillary_real_sample_calibration_en.pdf) | – | capillary calibration on a real sample, device and Cav tests |
| 2026-11-15 | [pdf](2026-11-15_zone_plate_calibration_srz_axis_en.pdf) | – | zone-plate calibration, SRz-axis correction |
| 2026-11-17 | [pdf](2026-11-17_zp_capillary_geometry_en.pdf) | – | 3-D model of the ZP and capillary, capillary spot discrepancy, test plan |
| 2026-11-20 | [md](2026-11-20_cav_zp_memo_en.md) · [pdf](2026-11-20_cav_zp_memo_en.pdf) | [md](2026-11-20_cav_zp_memo_zh.md) · [pdf](2026-11-20_cav_zp_memo_zh.pdf) | memo: Cav + ZP calibration re-check, new buttons |
| 2026-11-20 | [md](2026-11-20_retest_zps_vs_srz_todo_en.md) | – | to do: ZPS vs SRz, H error vs SRz-axis error |
| 2026-11-29 | [md](2026-11-29_srz_sn_drift_report_en.md) · [pdf](2026-11-29_srz_sn_drift_report_en.pdf) | – | SRz axis from D1 + D2, SN drift at large SRz |
| 2026-11-29 | [md](2026-11-29_capillary_memo_en.md) | [md](2026-11-29_capillary_memo_zh.md) | memo: capillary spot alignment, blur, Wolter, test plan |
| 2026-11-29 | [md](2026-11-29_photo_registration_memo_en.md) | [md](2026-11-29_photo_registration_memo_zh.md) | memo: device positions from the plate photo |
| 2026-12-12 | [md](2026-12-12_photo_modes_memo_en.md) · [pdf](2026-12-12_photo_modes_memo_en.pdf) | [md](2026-12-12_photo_modes_memo_zh.md) · [pdf](2026-12-12_photo_modes_memo_zh.pdf) | memo: plate photo with two riser corners only, or at an angle: errors, what one photo must give |
| 2026-12-12 | [md](2026-12-12_riser_edges_memo_en.md) · [pdf](2026-12-12_riser_edges_memo_en.pdf) | [md](2026-12-12_riser_edges_memo_zh.md) · [pdf](2026-12-12_riser_edges_memo_zh.pdf) | memo: riser corners from its edges found on the photo (no AI): feasibility, parallel edges, line pairs |

Sources (scripts, data, figures): [`src/`](src/). The scripts of 11-14 / 11-15 are directly in `src/` (see
[`src/README.md`](src/README.md)); later ones in a dated subfolder: `src/geometry_2026-11-17/`, `src/cav_2026-11-20/`,
`src/srz_2026-11-29/`, `src/photo_modes_2026-12-12/`, `src/riser_edges_2026-12-12/`. Markdown memos are turned into PDF with `python docs/reports/src/memo_to_pdf.py <memo.md>`.

Guides are not here: QuickAlignment user guide in `QuickAlignment/docs/`, RealSampleCalibration staff guide and
protocol in `RealSampleCalibration/docs/`, alignment procedure, rotation formula and correction buttons in `docs/`.

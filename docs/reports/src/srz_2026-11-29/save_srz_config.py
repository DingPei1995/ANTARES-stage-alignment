"""Save the 2026-11-29 configuration: SRz axis from fit_srz_d1d2.py (D1 + D2, SRz 0..-20), the rest from 11-27 21:54:18."""
import json
import sys
from dataclasses import replace
from pathlib import Path

ROOT = Path(r"D:\Codes\ANTARES-stage-alignment-main")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from quickalignment.core.calibration import CalibrationRecord, CalibrationStore  # noqa: E402

fit = json.load(open(HERE / "fit_srz_d1d2.json"))
x = dict(zip(fit["names"], fit["x"]))
e = dict(zip(fit["names"], fit["err"]))
store = CalibrationStore()
base = next(r for r in store.records() if r.path.name == "calibration_2026-11-27_215418_zone_plate.json")
cfg = replace(base.config, srz_offset_t=round(x["srz_offset_t"], 4), srz_offset_n=round(x["srz_offset_n"], 4))
r = fit["resid"]
comment = (
    "Gating plate + zone plate + OSA, 2026-11-29 (plate re-inserted), sample file 20261129.json (H 1.0; D1 / D2 are new "
    "device definitions, calibrated separately). From 2026-11-27 21:54:18 (ST0, SZ0, SN_f, SRn axis, plate tilt, optics "
    f"reference kept). NEW: SRz axis offset_t {x['srz_offset_t']:+.4f} +- {e['srz_offset_t']:.4f}, offset_n "
    f"{x['srz_offset_n']:+.4f} +- {e['srz_offset_n']:.4f} mm (11-27: -0.3027 / +2.2240, change within 1 sigma), fitted "
    "at SRn 120 on D1 (SRz 0 SN -0.053; SRz -5 / -10 / -15 / -20 with SN moved to the analyzer focus, ZPS 53.87 / "
    "53.86 / 53.86 / 53.87) and D2 (SRz 0 / -5 / -10, SN -0.053 kept, ZPS 53.84 / 53.568 / 53.34), each device with "
    f"its own free plate position and ZPS zero. chi2 {fit['chi2']:.1f} / {fit['dof']}, positions within 10 um, ZPS "
    "within 0.008. Devices found at D1 (2.996, 4.656), D2 (-2.673, 1.186) in this model (file: D1 3.187 / 4.534, D2 "
    "-2.663 / 1.152; device coordinates from the blurred low-magnification plate photo). Not used (user): D2 SRz -15 "
    f"(shape odd; du {r['D2 SRz -15'][0]:+.0f} um, dZPS {r['D2 SRz -15'][2]:+.3f}) and D1 SRz -25 (SN or SRz reading "
    f"suspected; du {r['D1 SRz -25'][0]:+.0f} um, dZPS {r['D1 SRz -25'][2]:+.3f}): same signature, mostly along the "
    "beam, not explained by a single SN or SRz reading error. Plate tilt after re-inserting: the D2 - D1 ZPS difference "
    "is ~0.025 above the 11-27 tilt prediction (~0.2 deg along D1-D2, near the noise); not refitted. Open: SN_f "
    "(still 11-20), tilt component across D1-D2, SRz < -20.")
check = dict(base.check)
check.update({"type": "SRz axis 2026-11-29 from D1 + D2 (SRz 0..-20), plate re-inserted",
              "srz_fit_2026_11_29": fit, "previous": [base.label] + list(base.check.get("previous", []))})
record = CalibrationRecord(comment=comment, config=cfg, optics=base.optics, collision=base.collision, check=check)
print(store.save(record).path)

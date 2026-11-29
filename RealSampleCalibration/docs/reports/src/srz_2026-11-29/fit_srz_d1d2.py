"""2026-11-29 (gating plate re-inserted, zone plate, sample file 20261129.json, H 1.0): SRz axis from devices D1 and
D2 at SRn 120. Each device has its own free plate position (u, v) and its own ZPS zero: the two devices were
calibrated separately, so their file coordinates are not used (only where the beam found them). ST0, SZ0, SRn axis,
SN_f and the plate tilt are kept from 2026-11-27 21:54:18 (all points at SRn 120: ST0 / SZ0 are degenerate with the
device positions).
Data used: D1 SRz 0 (SN -0.053) and SRz -5 / -10 / -15 / -20 with SN moved to the analyzer focus; D2 SRz 0 / -5 / -10
with SN -0.053 kept. Not used (user): D2 SRz -15 (shape odd), D1 SRz -25 (SRz or SN reading suspected).
"""
import json
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

ROOT = Path(r"D:\Codes\ANTARES-stage-alignment-main")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from quickalignment.core.calibration import CalibrationStore  # noqa: E402
from quickalignment.core.geometry import PLATES  # noqa: E402
from quickalignment.core.stage import MotorPositions as M, StageModel  # noqa: E402

BASE = "calibration_2026-11-27_215418_zone_plate.json"
rec = {r.path.name: r for r in CalibrationStore().records()}[BASE]
cfg0, cal = rec.config_for("gating"), rec.optics
plate = PLATES["gating"]
W = plate.total_thickness + 1.0
SIG_P, SIG_Z = 0.005, 0.01

PTS = {  # name: (device, motors, ZPS, used)
    "D1 SRz 0": ("D1", M(st=-3.9018, sz=36.629, sn=-0.053, srn=120, srz=0, pix=215, piy=253), 53.715, True),
    "D1 SRz -5": ("D1", M(st=-4.2318, sz=36.503, sn=-0.237, srn=120, srz=-5, pix=165, piy=123), 53.87, True),
    "D1 SRz -10": ("D1", M(st=-4.481, sz=36.503, sn=-0.562, srn=120, srz=-10, pix=156, piy=124), 53.86, True),
    "D1 SRz -15": ("D1", M(st=-4.7061, sz=36.503, sn=-0.908, srn=120, srz=-15, pix=154, piy=124), 53.86, True),
    "D1 SRz -20": ("D1", M(st=-4.8964, sz=36.504, sn=-1.271, srn=120, srz=-20, pix=148, piy=122), 53.87, True),
    "D1 SRz -25": ("D1", M(st=-5.0566, sz=36.504, sn=-1.649, srn=120, srz=-25, pix=192, piy=120), 53.75, False),
    "D2 SRz 0": ("D2", M(st=1.8505, sz=40.08, sn=-0.053, srn=120, srz=0, pix=64, piy=230), 53.84, True),
    "D2 SRz -5": ("D2", M(st=1.6633, sz=39.996, sn=-0.053, srn=120, srz=-5, pix=154, piy=148), 53.568, True),
    "D2 SRz -10": ("D2", M(st=1.5208, sz=39.996, sn=-0.053, srn=120, srz=-10, pix=155, piy=150), 53.34, True),
    "D2 SRz -15": ("D2", M(st=1.3365, sz=39.998, sn=-0.053, srn=120, srz=-15, pix=184, piy=158), 53.04, False),
}
DEV = ["D1", "D2"]
AXIS = ["srz_offset_t", "srz_offset_n"]
# x = [srz_offset_t, srz_offset_n, D1 u, D1 v, D1 zps0, D2 u, D2 v, D2 zps0]


def model(x):
    return StageModel(replace(cfg0, srz_offset_t=float(x[0]), srz_offset_n=float(x[1])), plate)


def residuals_all(x):
    mo = model(x)
    out = {}
    for k, (d, m, z, _) in PTS.items():
        i = 2 + 3 * DEV.index(d)
        u, v, _ = mo.lab_to_plate(m, mo.beam_hit(m, W))
        dz = z - cal.position_for_focus(mo, mo.beam_position(m, u, v, W)) - x[i + 2]
        out[k] = (u - x[i], v - x[i + 1], dz)
    return out


def res(x):
    r = residuals_all(x)
    return np.array([c for k, (du, dv, dz) in r.items() if PTS[k][3]
                     for c in (du / SIG_P, dv / SIG_P, dz / SIG_Z)])


def fit():
    x0 = np.array([cfg0.srz_offset_t, cfg0.srz_offset_n, 3.003, 4.659, -0.013, -2.669, 1.184, 0.013])
    s = least_squares(res, x0)
    chi2, dof = float(s.fun @ s.fun), len(s.fun) - len(s.x)
    cov = np.linalg.inv(s.jac.T @ s.jac)
    err = np.sqrt(np.diag(cov)) * max(1.0, np.sqrt(chi2 / dof))
    return x0, s.x, err, chi2, dof


if __name__ == "__main__":
    x0, x, err, chi2, dof = fit()
    names = AXIS + ["D1 u", "D1 v", "D1 zps0", "D2 u", "D2 v", "D2 zps0"]
    print(f"chi2 {chi2:.1f} / {dof}")
    for k, a, b, e in zip(names, x0, x, err):
        print(f"  {k:13s} {a:+.4f} -> {b:+.4f} +- {e:.4f}")
    for label, xx in (("old axis (11-27), device anchors fitted", None), ("new fit", x)):
        if xx is None:  # old axis: fit only the device anchors
            def res_old(p):
                return res(np.r_[x0[:2], p])
            p = least_squares(res_old, x0[2:]).x
            xx = np.r_[x0[:2], p]
        print(label + ":")
        for k, (du, dv, dz) in residuals_all(xx).items():
            flag = "" if PTS[k][3] else "  (not used)"
            print(f"  {k:12s} du {1000 * du:+6.1f} um  dv {1000 * dv:+6.1f} um  dZPS {dz:+.3f}{flag}")
    mo = model(x)
    zaf = cal.position_for_focus(mo, 0.0)
    json.dump({"names": names, "x0": [float(v) for v in x0], "x": [float(v) for v in x],
               "err": [float(v) for v in err], "chi2": chi2, "dof": dof, "zps_analyzer_focus_ref": float(zaf),
               "resid": {k: [1000 * float(du), 1000 * float(dv), float(dz)]
                         for k, (du, dv, dz) in residuals_all(x).items()}},
              open(HERE / "fit_srz_d1d2.json", "w"), indent=1)

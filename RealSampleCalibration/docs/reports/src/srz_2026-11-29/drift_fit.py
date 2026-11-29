"""2026-11-29: the off points (D2 SRz -15, D1 SRz -25 and the cross tests) as a one-off stage drift.
Model: config 2026-11-29 13:47:47 (SRz axis from D1 + D2, SRz 0..-20); each device at the position and ZPS zero of
fit_srz_d1d2.py. For every off point, find the motor offsets (true - read) that bring it back:
- (dST, dSN, dSZ): a free lab translation (3 unknowns, 3 data: u, v, ZPS -> exact);
- dSN only, and dSRz only: least squares, with the residual left.
Stack: ST/SN/SZ -> SRz -> SRn -> piezo -> plate, so a drift of the SN slide is a pure lab translation along n,
whatever the SRz axis position.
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

rec = {r.path.name: r for r in CalibrationStore().records()}["calibration_2026-11-29_134747_zone_plate.json"]
cfg, cal = rec.config_for("gating"), rec.optics
plate = PLATES["gating"]
W = plate.total_thickness + 1.0
mo = StageModel(cfg, plate)
fit = json.load(open(HERE / "fit_srz_d1d2.json"))
x = dict(zip(fit["names"], fit["x"]))
DEV = {"D1": (x["D1 u"], x["D1 v"], x["D1 zps0"]), "D2": (x["D2 u"], x["D2 v"], x["D2 zps0"])}
SIG_P, SIG_Z = 0.005, 0.01

PTS = {  # in the order measured
    "D2 SRz -15 (SN -0.053)": ("D2", M(st=1.3365, sz=39.998, sn=-0.053, srn=120, srz=-15, pix=184, piy=158), 53.04),
    "D1 SRz -20 (SN -1.271, before -25)": ("D1", M(st=-4.8964, sz=36.504, sn=-1.271, srn=120, srz=-20, pix=148,
                                                    piy=122), 53.87),
    "D1 SRz -25 (SN -1.649)": ("D1", M(st=-5.0566, sz=36.504, sn=-1.649, srn=120, srz=-25, pix=192, piy=120), 53.75),
    "test A: SRz -20, SN -1.649": ("D1", M(st=-4.5183, sz=36.531, sn=-1.649, srn=120, srz=-20, pix=206, piy=150),
                                   53.19),
    "test B: SRz -25, SN -1.270": ("D1", M(st=-5.4375, sz=36.532, sn=-1.270, srn=120, srz=-25, pix=192, piy=144),
                                   54.30),
    "repeat SRz -20, SN -1.27": ("D1", M(st=-4.8980, sz=36.531, sn=-1.27, srn=120, srz=-20, pix=208, piy=148), 53.75),
    "reset: back to SRz 0, SN -0.050": ("D1", M(st=-3.9004, sz=36.531, sn=-0.050, srn=120, srz=0, pix=246, piy=146),
                                        53.69),
}


def resid(dev, m, z, d):
    """Residuals (u, v in mm, ZPS) with motor offsets d = dict(st=, sn=, sz=, srz=) added to the reading."""
    mm = replace(m, **{k: getattr(m, k) + v for k, v in d.items()})
    u0, v0, z0 = DEV[dev]
    u, v, _ = mo.lab_to_plate(mm, mo.beam_hit(mm, W))
    return np.array([u - u0, v - v0, z - cal.position_for_focus(mo, mo.beam_position(mm, u, v, W)) - z0])


def scaled(r):
    return r / np.array([SIG_P, SIG_P, SIG_Z])


out = {}
for k, (dev, m, z) in PTS.items():
    r0 = resid(dev, m, z, {})
    t = least_squares(lambda p: scaled(resid(dev, m, z, dict(st=p[0], sn=p[1], sz=p[2]))), [0, 0, 0]).x
    s = least_squares(lambda p: scaled(resid(dev, m, z, dict(sn=p[0]))), [0.0])
    a = least_squares(lambda p: scaled(resid(dev, m, z, dict(srz=p[0]))), [0.0])
    rs, ra = resid(dev, m, z, dict(sn=s.x[0])), resid(dev, m, z, dict(srz=a.x[0]))
    # lab drift vector of the free translation: t along ST, n along SN; beam = lab y = (n - t) / sqrt2
    along, across = (t[1] - t[0]) / np.sqrt(2), (t[0] + t[1]) / np.sqrt(2)
    print(f"{k}")
    print(f"  residual now: du {1000 * r0[0]:+6.1f} um  dv {1000 * r0[1]:+6.1f} um  dZPS {r0[2]:+.3f}")
    print(f"  free translation: dST {1000 * t[0]:+6.1f}  dSN {1000 * t[1]:+6.1f}  dSZ {1000 * t[2]:+6.1f} um"
          f"  (along beam {1000 * along:+6.1f}, across {1000 * across:+6.1f} um)")
    print(f"  SN only:  dSN {1000 * s.x[0]:+6.1f} um -> left du {1000 * rs[0]:+6.1f} um dv {1000 * rs[1]:+6.1f} um"
          f" dZPS {rs[2]:+.3f}")
    print(f"  SRz only: dSRz {a.x[0]:+.3f} deg -> left du {1000 * ra[0]:+6.1f} um dv {1000 * ra[1]:+6.1f} um"
          f" dZPS {ra[2]:+.3f}")
    out[k] = {"resid": [1000 * r0[0], 1000 * r0[1], float(r0[2])], "translation_um": [1000 * v for v in t],
              "along_across_um": [1000 * along, 1000 * across], "sn_only_um": 1000 * s.x[0],
              "sn_only_left": [1000 * rs[0], 1000 * rs[1], float(rs[2])], "srz_only_deg": float(a.x[0]),
              "srz_only_left": [1000 * ra[0], 1000 * ra[1], float(ra[2])]}
json.dump(out, open(HERE / "drift_fit.json", "w"), indent=1)

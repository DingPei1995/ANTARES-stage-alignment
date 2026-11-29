"""Figures for the 2026-11-29 report (plate re-inserted, SRz axis from D1 + D2, SN drift at large SRz).
fig1_plate.png      (a) plate photo with D1 / D2 and the gold-line points; (b) front view: file vs beam-found positions
fig2_sequence.png   every D1 / D2 point in measurement order: position and ZPS residual against the 13:47:47 model
fig3_drift_top.png  (a) stage stack (SRz rides on ST / SN / SZ); (b) top view: fitted drift vectors, beam, ST / SN axes
fig4_signature.png  du vs dZPS of the off points with the directions a pure SN, SRz or along-beam error would give
Needs fit_srz_d1d2.json and drift_fit.json (run fit_srz_d1d2.py and drift_fit.py first)."""
import json
import sys
from dataclasses import replace
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle  # noqa: E402

ROOT = Path(r"D:\Codes\ANTARES-stage-alignment-main")
HERE = Path(__file__).resolve().parent
OUT = HERE / "figs"
OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(ROOT / "src"))
from quickalignment.core.calibration import CalibrationStore  # noqa: E402
from quickalignment.core.geometry import PLATES  # noqa: E402
from quickalignment.core.stage import N_HAT, T_HAT, MotorPositions as M, StageModel  # noqa: E402

rec = {r.path.name: r for r in CalibrationStore().records()}["calibration_2026-11-29_134747_zone_plate.json"]
cfg, cal = rec.config_for("gating"), rec.optics
plate = PLATES["gating"]
W = plate.total_thickness + 1.0
mo = StageModel(cfg, plate)
fit = json.load(open(HERE / "fit_srz_d1d2.json"))
drift = json.load(open(HERE / "drift_fit.json"))
X = dict(zip(fit["names"], fit["x"]))
plt.rcParams.update({"font.size": 9, "axes.linewidth": 0.8})
BLUE, ORANGE, GREY, RED, GREEN, PURPLE = "#1a5fb4", "#c64600", "#666666", "#a51d2d", "#26a269", "#7a00a0"


def arrow(ax, p, q, color, lw=1.4, ms=11, **kw):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=ms, color=color, lw=lw, **kw))


# ------------------------------------------------------------------ fig 1: plate
layout = json.load(open(ROOT / "20261129.json", encoding="utf-8"))["layout"]["samples"]
FILE = {"D1": (3.187, 4.534), "D2": (-2.663, 1.152)}
FOUND = {"D1": (X["D1 u"], X["D1 v"]), "D2": (X["D2 u"], X["D2 v"])}
fig, (ax, bx) = plt.subplots(1, 2, figsize=(10.4, 5.0), gridspec_kw={"width_ratios": [1.05, 1]})
img = plt.imread(ROOT / "20261129_points_on_photo.png")
ax.imshow(img)
ax.set_axis_off()
ax.set_title("(a) plate photo 20261117_120106.JPG, registered (453 px/mm)", fontsize=9)
bx.add_patch(Rectangle((-5.5, -2.75), 11, 10.5, fc="#eeeeee", ec=GREY, lw=0.8))
for s in layout:
    big = s["length"] > 1
    bx.add_patch(Rectangle((s["u"] - s["length"] / 2, s["v"] - s["width"] / 2), s["length"], s["width"],
                           fc="#c9d7e8" if big else "#e8d38a", ec=BLUE if big else "#8a6500", lw=0.8))
    bx.text(s["u"] + (s["length"] / 2 - 0.15 if big else 0.3), s["v"] + (s["width"] / 2 - 0.2 if big else 0),
            s["name"], ha="right" if big else "left", va="top" if big else "center",
            color=BLUE if big else "#8a6500", fontsize=7.5)
K = 10.0
for d in ("D1", "D2"):
    f, g = np.array(FILE[d]), np.array(FOUND[d])
    bx.plot(*f, "o", mfc="none", mec=ORANGE, ms=7)
    bx.plot(*g, "o", color=RED, ms=4)
    if np.linalg.norm(g - f) > 0.02:
        arrow(bx, tuple(f), tuple(f + K * (g - f)), RED, lw=1.0, ms=8)
    du, dv = 1000 * (g - f)
    bx.text(f[0] + 0.25, f[1] - 0.55, f"{d}: found − file\n{du:+.0f} / {dv:+.0f} µm".replace("-", "−"),
            fontsize=7.5, color=RED)
bx.set_xlim(-6, 6); bx.set_ylim(-3.3, 8.3); bx.set_aspect("equal")
bx.set_xlabel("plate u (mm), +u right"); bx.set_ylabel("plate v (mm), +v up (tab)")
bx.set_title(f"(b) devices: file (open) vs found by the beam (dot); arrows ×{K:.0f}", fontsize=9)
fig.tight_layout()
fig.savefig(OUT / "fig1_plate.png", dpi=200)
plt.close(fig)

# ------------------------------------------------------------------ fig 2: measurement sequence
r = fit["resid"]
d = drift
SEQ = [  # label, (du um, dv um, dZPS), status
    ("D1 SRz 0", r["D1 SRz 0"], "fit"), ("D2 SRz 0", r["D2 SRz 0"], "fit"),
    ("D2 −5", r["D2 SRz -5"], "fit"), ("D2 −10", r["D2 SRz -10"], "fit"),
    ("D2 −15", r["D2 SRz -15"], "off"),
    ("D1 −5*", r["D1 SRz -5"], "fit"), ("D1 −10*", r["D1 SRz -10"], "fit"), ("D1 −15*", r["D1 SRz -15"], "fit"),
    ("D1 −20*", r["D1 SRz -20"], "fit"), ("D1 −25*", r["D1 SRz -25"], "off"),
    ("A: −20, SN −1.649", d["test A: SRz -20, SN -1.649"]["resid"], "off"),
    ("B: −25, SN −1.270", d["test B: SRz -25, SN -1.270"]["resid"], "off"),
    ("−20 again*", d["repeat SRz -20, SN -1.27"]["resid"], "off"),
    ("back to SRz 0", d["reset: back to SRz 0, SN -0.050"]["resid"], "reset"),
]
COL = {"fit": BLUE, "off": RED, "reset": GREEN}
fig, (ax, bx) = plt.subplots(2, 1, figsize=(10.2, 6.2), sharex=True)
x = np.arange(len(SEQ))
for i, (lab, v, st) in enumerate(SEQ):
    ax.plot(i, v[0], "o", color=COL[st], ms=6)
    ax.plot(i, v[1], "s", mfc="none", mec=COL[st], ms=5)
    bx.bar(i, v[2], color=COL[st], width=0.6)
for a in (ax, bx):
    a.axvspan(8.5, 12.5, color="#f6e3e3", zorder=0)
    a.axvline(4.5, color=GREY, lw=0.6, ls=":")
ax.axhspan(-10, 10, color="#e7eef7", zorder=0)
ax.axhline(0, color="k", lw=0.5)
bx.axhspan(-0.01, 0.01, color="#e7eef7", zorder=0)
bx.axhline(0, color="k", lw=0.5)
ax.plot([], [], "o", color=GREY, label="along u (across the beam)")
ax.plot([], [], "s", mfc="none", mec=GREY, label="along v (vertical)")
ax.legend(fontsize=7.5, frameon=False, loc="lower left")
ax.text(10.5, 8, "after the first SRz −25:\nall off the same way", ha="center", fontsize=8, color=RED, va="bottom")
ax.text(2.0, -48, "D2, SN −0.053 kept", ha="center", fontsize=7.5, color=GREY)
ax.text(7.0, -48, "D1, SN moved to the focus (*)", ha="center", fontsize=7.5, color=GREY)
ax.set_ylabel("position residual (µm)")
ax.set_ylim(-62, 22)
ax.set_title("Every point in measurement order, against the 13:47:47 model (blue: used in the SRz fit; red: off; "
             "green: back at SRz 0)", fontsize=9)
bx.set_ylabel("ZPS residual (mm)")
bx.set_xticks(x, [s[0] for s in SEQ], rotation=35, ha="right", fontsize=7.5)
fig.tight_layout()
fig.savefig(OUT / "fig2_sequence.png", dpi=200)
plt.close(fig)

# ------------------------------------------------------------------ fig 3: stack + drift top view
fig, (ax, bx) = plt.subplots(1, 2, figsize=(10.4, 4.9), gridspec_kw={"width_ratios": [0.8, 1.2]})
layers = [("ST / SN / SZ translation stages\n(directions fixed in the lab)", "#d0d0d0"),
          ("SRz rotary stage (vertical axis)", "#c9d7e8"), ("SRn rotary stage", "#c9e8d3"),
          ("piezo PIX / PIY", "#efe2c4"), ("sample plate", "#f2c9c9")]
for i, (txt, c) in enumerate(layers):
    ax.add_patch(FancyBboxPatch((0.1, 0.25 + i * 0.95), 4.2, 0.75, boxstyle="round,pad=0.03", fc=c, ec=GREY))
    ax.text(2.2, 0.62 + i * 0.95, txt, ha="center", va="center", fontsize=8)
ax.plot([2.2, 2.2], [1.2, 5.0], color=BLUE, ls="-.", lw=1)
ax.text(2.28, 5.05, "SRz axis", color=BLUE, fontsize=7.5)
ax.annotate("a translation of a lower stage\nmoves everything above it,\nthe SRz axis included",
            (4.3, 0.62), (4.5, 2.3), fontsize=7.5, color=RED, arrowprops=dict(arrowstyle="->", color=RED, lw=0.8))
ax.annotate("copper braid\n(suspected pull\nat large |SRz|)", (0.1, 1.55), (-2.4, 2.6), fontsize=7.5, color="#8a6500",
            ha="left", arrowprops=dict(arrowstyle="->", color="#8a6500", lw=0.8))
ax.set_xlim(-2.5, 6.8); ax.set_ylim(0, 5.5); ax.set_axis_off()
ax.set_title("(a) stage stack, bottom to top", fontsize=9)

SC = 20.0  # mm per mm of drift in the drawing (drift in um -> drawn x SC)
arrow(bx, (0, -3.2), (0, 3.0), PURPLE, lw=1.2)
bx.text(0.1, 2.75, "beam (+y)", color=PURPLE, fontsize=8)
bx.plot(0, 0, "*", color="k", ms=9)
bx.text(0.12, 0.12, "analyzer focus", fontsize=7.5)
o = np.array([2.4, -1.6])
for v, lab in ((T_HAT, "+ST"), (N_HAT, "+SN")):
    arrow(bx, tuple(o), tuple(o + 1.0 * v[:2]), GREY, lw=1.0)
    bx.text(*(o + 1.15 * v[:2]), lab, color=GREY, fontsize=8)
SHOW = [("D2 SRz −15", "D2 SRz -15 (SN -0.053)", "#e8a0a0"), ("D1 SRz −25", "D1 SRz -25 (SN -1.649)", RED),
        ("test A", "test A: SRz -20, SN -1.649", RED), ("test B", "test B: SRz -25, SN -1.270", RED),
        ("−20 again", "repeat SRz -20, SN -1.27", RED), ("back to SRz 0", "reset: back to SRz 0, SN -0.050", GREEN)]
tips = []
for lab, key, col in SHOW:
    st, sn, _ = drift[key]["translation_um"]
    p = SC * (st * T_HAT[:2] + sn * N_HAT[:2]) / 1000
    arrow(bx, (0, 0), tuple(p), col, lw=1.3, ms=9)
    tips.append((lab, p, col))
# labels in a column left of the arrows, each joined to its arrow tip by a thin line
order = sorted(tips[:-1], key=lambda t: t[1][1])
for j, (lab, p, col) in enumerate(order):
    yl = -2.9 + 0.38 * j
    bx.annotate(lab, tuple(p), (-2.9, yl), fontsize=7, color=col, va="center",
                arrowprops=dict(arrowstyle="-", color=col, lw=0.5, alpha=0.7))
lab, p, col = tips[-1]
bx.annotate(lab, tuple(p), (-2.9, 0.5), fontsize=7, color=col, va="center",
            arrowprops=dict(arrowstyle="-", color=col, lw=0.5, alpha=0.7))
mean = np.mean([drift[k]["translation_um"][:2] for _, k, c in SHOW[1:5]], axis=0)
q = SC * (mean[0] * T_HAT[:2] + mean[1] * N_HAT[:2]) / 1000
sn_line = SC * (mean[1] * N_HAT[:2]) / 1000
bx.plot([0, sn_line[0]], [0, sn_line[1]], color=GREY, ls="--", lw=0.9)
bx.annotate("pure −SN direction\n(towards the analyzer)", tuple(sn_line), (-1.2, -0.75), fontsize=7, color=GREY,
            ha="right", arrowprops=dict(arrowstyle="-", color=GREY, lw=0.5))
bx.text(0.3, -2.75, f"after −25 (mean): dST {mean[0]:+.0f} µm, dSN {mean[1]:+.0f} µm, dSZ ≈ 0\n"
        f"(drawn ×{SC:.0f}; = {abs(np.hypot(*q)) / SC * 1000:.0f} µm, mostly along the beam)".replace("+-", "−")
        .replace("-", "−"), fontsize=7.5, color=RED)
bx.set_aspect("equal"); bx.set_xlim(-3.4, 4.0); bx.set_ylim(-3.3, 3.2)
bx.set_xlabel("lab x (mm)"); bx.set_ylabel("lab y (mm), along the beam")
bx.set_title("(b) top view: stage offset (true − read) that puts each point back", fontsize=9)
fig.tight_layout()
fig.savefig(OUT / "fig3_drift_top.png", dpi=200, bbox_inches="tight")
plt.close(fig)

# ------------------------------------------------------------------ fig 4: signature du vs dZPS
def sens(m, z, dev):
    """du (um) and dZPS per +10 um of SN (true - read), per +0.1 deg of SRz, per +10 um along the beam."""
    u0 = {"D1": (X["D1 u"], X["D1 zps0"]), "D2": (X["D2 u"], X["D2 zps0"])}[dev]

    def res(mm):
        u, v, _ = mo.lab_to_plate(mm, mo.beam_hit(mm, W))
        return np.array([1000 * (u - u0[0]), z - cal.position_for_focus(mo, mo.beam_position(mm, u, v, W)) - u0[1]])
    b = res(m)
    y = np.array([1.0, -1.0, 0.0]) / np.sqrt(2) * 0.010  # 10 um along +y in ST / SN: y = (n - t)/sqrt2
    return (res(replace(m, sn=m.sn + 0.010)) - b, res(replace(m, srz=m.srz + 0.1)) - b,
            res(replace(m, st=m.st - 0.010 / np.sqrt(2), sn=m.sn + 0.010 / np.sqrt(2))) - b)


m25 = M(st=-5.0566, sz=36.504, sn=-1.649, srn=120, srz=-25, pix=192, piy=120)
s_sn, s_srz, s_y = sens(m25, 53.75, "D1")
fig, ax = plt.subplots(figsize=(6.6, 4.9))
for v, lab, col in ((s_sn, "SN reading off", ORANGE), (s_srz, "SRz reading off", BLUE),
                    (s_y, "stage moved along the beam", PURPLE)):
    k = 100.0  # long line through the origin, clipped by the axes
    ax.plot([-k * v[1], k * v[1]], [-k * v[0], k * v[0]], color=col, lw=1.1, label=lab)
print("sensitivities at D1 SRz -25: per +10 um SN", s_sn, "per +0.1 deg SRz", s_srz, "per +10 um along y", s_y)
pts = [("D2 −15", "D2 SRz -15 (SN -0.053)"), ("D1 −25", "D1 SRz -25 (SN -1.649)"),
       ("A", "test A: SRz -20, SN -1.649"), ("B", "test B: SRz -25, SN -1.270"), ("−20 again", "repeat SRz -20, SN -1.27"),
       ("back at 0", "reset: back to SRz 0, SN -0.050")]
for lab, key in pts:
    du, dv, dz = drift[key]["resid"]
    col = GREEN if "back" in lab else RED
    ax.plot(dz, du, "o", color=col, ms=6)
    ax.annotate(lab, (dz, du), (dz + 0.004, du + 2), fontsize=7.5, color=col)
for k, v in r.items():
    if "-25" not in k and "D2 SRz -15" not in k:
        ax.plot(v[2], v[0], ".", color=GREY, ms=5)
ax.plot([], [], ".", color=GREY, label="points used in the SRz fit")
ax.axhline(0, color="k", lw=0.5); ax.axvline(0, color="k", lw=0.5)
ax.set_xlim(-0.16, 0.03); ax.set_ylim(-65, 25)
ax.set_xlabel("ZPS residual (mm)"); ax.set_ylabel("position residual along u (µm)")
ax.set_title("Signature of the off points (lines: what a single error would give, at SRz −25)", fontsize=9)
ax.legend(fontsize=7.5, frameon=False, loc="upper left")
fig.tight_layout()
fig.savefig(OUT / "fig4_signature.png", dpi=200)
plt.close(fig)
print("written", sorted(p.name for p in OUT.glob("*.png")))

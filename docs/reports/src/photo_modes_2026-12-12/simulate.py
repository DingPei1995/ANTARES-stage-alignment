"""Error of the plate-photo registration for the memo of 2026-12-12 (photo modes): Monte Carlo with a pinhole camera.

The standard plate (riser top 5.0 mm, back plate 1.1 mm); a phone camera (focal length 3000 px, 4000 x 3000 px) at the
distance that gives `s` px/mm at the plate centre, tilted by theta from the vertical, random azimuth. Clicked points
get Gaussian noise sigma (px; device / target points half of it, they are sharper features). Targets: a 7 x 7 grid
over the sample area, at height h above the riser top. No lens distortion. Errors in plate mm, given in µm (RMS and
95th percentile).

Tables:
  A  one photo, any angle: 4 riser corners (homography), with h not corrected, and the camera model (8 points)
  B  photo at an angle, how much a single photo must give: 4 corners + focal length (EXIF), + focal length from the
     corners themselves, + 2 / 4 / 6 plate corners at other heights (camera model)
  C  top view that shows two riser corners only: rotation + scale + shift from the corners, with the side edges, and
     with h not corrected; phone and microscope
  D  several photos (heights unknown, triangulation)

Usage:  python docs/reports/src/photo_modes_2026-12-12/simulate.py [--fast]
Writes results.md next to this script.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]  # docs/reports/src/<topic>/ -> repository root
sys.path.insert(0, str(ROOT / "src"))

from quickalignment.core.geometry import STANDARD_PLATE as PL  # noqa: E402
from quickalignment.alignment.photo import (  # noqa: E402
    apply_homography, camera_matrix, homography, pair_transform, plane_homography, project, reference_points_3d,
    side_edges, two_corner_transform,
)

FAST = "--fast" in sys.argv
N = 60 if FAST else 250
rng = np.random.default_rng(0)
TOP = PL.total_thickness
REF = reference_points_3d(PL)
X3 = np.array([p for _, p in REF])  # 4 riser corners, then plate corners at other heights
GRID = np.array([(u, v) for u in np.linspace(-4.5, 4.5, 7) for v in np.linspace(-6.5, 6.5, 7)])


def camera(theta, az, s, f=3000.0):
    """3 x 4 camera matrix looking at the plate centre from tilt theta (deg), azimuth az (deg), s px/mm."""
    d = f / s
    t, a = np.radians(theta), np.radians(az)
    centre = np.array([0.0, 0.0, TOP])
    c = centre + d * np.array([np.sin(t) * np.cos(a), np.sin(t) * np.sin(a), np.cos(t)])
    z = (centre - c) / d
    up = np.array([0.0, 1.0, 0.0]) if abs(z[1]) < 0.9 else np.array([1.0, 0.0, 0.0])
    x = np.cross(up, z)
    x /= np.linalg.norm(x)
    rot = np.vstack([x, np.cross(z, x), z])
    k = np.array([[f, 0, 2000], [0, f, 1500], [0, 0, 1.0]])
    return k @ np.c_[rot, -rot @ c], k


def stats(errors) -> str:
    e = np.concatenate(errors)
    e = e[np.isfinite(e)] * 1000
    return f"{np.sqrt((e ** 2).mean()):.0f} / {np.percentile(e, 95):.0f}"


def noisy(p, pts, sigma):
    return project(p, pts) + rng.normal(0, sigma, (len(pts), 2))


def targets(p, h, sigma):
    return noisy(p, np.c_[GRID, np.full(len(GRID), TOP + h)], sigma / 2)


def pose_from_corners(h_plate, k):
    """Camera matrix from the riser-top homography and known intrinsics k (plate frame, w above the back face)."""
    m = np.linalg.inv(k) @ h_plate
    lam = 2 / (np.linalg.norm(m[:, 0]) + np.linalg.norm(m[:, 1]))
    if m[2, 2] * lam < 0:
        lam = -lam
    r1, r2, t = m[:, 0] * lam, m[:, 1] * lam, m[:, 2] * lam
    u, _, vt = np.linalg.svd(np.c_[r1, r2, np.cross(r1, r2)])
    p = k @ np.c_[u @ vt, t]
    p[:, 3] -= TOP * p[:, 2]
    return p


def focal_from_corners(h_plate, pp=(2000.0, 1500.0)):
    """Focal length from the riser-top homography alone (square pixels, principal point at the photo centre)."""
    g = np.array([[1, 0, -pp[0]], [0, 1, -pp[1]], [0, 0, 1.0]]) @ h_plate
    h1, h2 = g[:, 0], g[:, 1]
    a = np.array([[h1[0] * h2[0] + h1[1] * h2[1]], [h1[0] ** 2 + h1[1] ** 2 - h2[0] ** 2 - h2[1] ** 2]])
    b = -np.array([h1[2] * h2[2], h1[2] ** 2 - h2[2] ** 2])
    x = np.linalg.lstsq(a, b, rcond=None)[0][0]
    return np.sqrt(1 / x) if x > 0 else np.nan


def single(mode, theta, s, sigma, h=0.5):
    """One photo: error of the targets at height h (known) for one registration mode."""
    out = []
    for _ in range(N):
        p, k = camera(theta, rng.uniform(0, 360), s)
        xt = targets(p, h, sigma)
        if mode in ("H", "H0", "K", "f"):
            hp = homography(X3[:4, :2], noisy(p, X3[:4], sigma))
            if mode in ("H", "H0"):
                xt = xt if mode == "H" else targets(p, 0.0, sigma)
                est = apply_homography(np.linalg.inv(hp), xt)
                out.append(np.linalg.norm(est - GRID, axis=1))
                continue
            kk = k.copy()
            f = k[0, 0] * (1 + rng.normal(0, 0.02)) if mode == "K" else focal_from_corners(hp)
            if not np.isfinite(f):
                out.append(np.full(len(GRID), np.nan))
                continue
            kk[0, 0] = kk[1, 1] = f
            pe = pose_from_corners(hp, kk)
        else:
            n = int(mode)
            pe = camera_matrix(X3[:n], noisy(p, X3[:n], sigma))[0]
        est = apply_homography(np.linalg.inv(plane_homography(pe, TOP + h)), xt)
        out.append(np.linalg.norm(est - GRID, axis=1))
    return stats(out)


def two_corners(theta, s, sigma, h=0.0, edges=False, f=3000.0):
    """Top view, only the top half of the sample area on the photo: corners 0, 1 and (optionally) a point on each side
    edge (20 points fitted along it); targets in that half."""
    rect = PL.riser_bounds()
    corners = np.array([X3[0, :2], X3[1, :2]])
    sides = side_edges(rect, (0, 1))
    grid = np.array([(u, v) for u in np.linspace(-5, 5, 6) for v in np.linspace(0.5, 7.25, 5)])
    out = []
    for _ in range(N):
        p, _ = camera(theta, rng.uniform(0, 360), s, f)
        xc = noisy(p, np.c_[corners, [TOP, TOP]], sigma)
        xt = noisy(p, np.c_[grid, np.full(len(grid), TOP + h)], sigma / 2)
        if edges:  # one edge point per side: the mean of 20 clicks along it (the user drags it onto the edge)
            pts = []
            for e in sides:
                along = np.asarray(e.corner) + np.outer(np.linspace(1, 7, 20), e.direction)
                pts.append(noisy(p, np.c_[along, np.full(20, TOP)], sigma).mean(axis=0))
            t = two_corner_transform(xc, corners, pts, sides)[0]
        else:
            t = pair_transform(xc, corners)[0]
        out.append(np.linalg.norm(apply_homography(t, xt) - grid, axis=1))
    return stats(out)


def triangulate(ps, xs):
    a = []
    for p, (x, y) in zip(ps, xs):
        a += [x * p[2] - p[0], y * p[2] - p[1]]
    v = np.linalg.svd(np.array(a))[2][-1]
    return v[:3] / v[3]


def several(n_views, theta, s, sigma):
    """Several photos (one about vertical + the others at theta, azimuths spread), heights unknown (0..1 mm)."""
    exy, ez = [], []
    for _ in range(max(N // 4, 20)):
        az0 = rng.uniform(0, 360)
        tgt = np.c_[GRID, TOP + rng.uniform(0, 1, len(GRID))]
        ps, xs = [], []
        for k in range(n_views):
            p, _ = camera(0 if (n_views > 2 and k == 0) else theta, az0 + 360 * k / n_views, s)
            ps.append(camera_matrix(X3[:8], noisy(p, X3[:8], sigma))[0])
            xs.append(noisy(p, tgt, sigma / 2))
        est = np.array([triangulate(ps, [x[i] for x in xs]) for i in range(len(tgt))])
        exy.append(np.linalg.norm(est[:, :2] - tgt[:, :2], axis=1))
        ez.append(np.abs(est[:, 2] - tgt[:, 2]))
    return stats(exy), stats(ez)


def main() -> int:
    lines = ["# Results (RMS / 95 %, µm)", "", f"N = {N} photos per line (seed 0).", ""]

    def table(title, head, rows):
        lines.extend([f"## {title}", "", "| " + " | ".join(head) + " |", "|" + "---|" * len(head)])
        lines.extend("| " + " | ".join(map(str, r)) + " |" for r in rows)
        lines.append("")
        print("\n".join(lines[-len(rows) - 4:]))

    rows = []
    for s in (20, 100):
        for theta in (0, 20, 40, 60):
            for sigma in (1.5, 4.0):
                rows.append([s, theta, sigma, single("H0", theta, s, sigma), single("H", theta, s, sigma),
                             single("8", theta, s, sigma)])
    table("A. One photo, any angle", ["px/mm", "tilt (°)", "σ (px)", "4 corners, h = 0", "4 corners, h = 0.5 not "
          "corrected", "camera model (8 points), h = 0.5 corrected"], rows)

    rows = []
    for sigma in (1.5, 4.0):
        for theta in (10, 20, 40, 60):
            rows.append([theta, sigma] + [single(m, theta, 100, sigma) for m in ("H", "K", "f", "6", "8", "10")])
    table("B. Photo at an angle, 100 px/mm, h = 0.5 mm known", ["tilt (°)", "σ (px)", "4 corners only",
          "+ focal length (EXIF, 2 %)", "+ focal length from the corners", "+ 2 plate corners", "+ 4", "+ 6"], rows)

    rows = []
    for name, s, f, sigma in (("phone", 20, 3000.0, 1.5), ("phone", 100, 3000.0, 1.5),
                              ("microscope L = 50 mm", 453, 453 * 50.0, 3.0)):
        for theta in ((0, 2, 5, 10) if name == "phone" else (0, 1, 2)):
            rows.append([name, s, theta, sigma, two_corners(theta, s, sigma, f=f),
                         two_corners(theta, s, sigma, h=0.5, f=f), two_corners(theta, s, sigma, edges=True, f=f)])
    table("C. Top view with two riser corners (top half of the sample area on the photo)",
          ["camera", "px/mm", "residual tilt (°)", "σ (px)", "2 corners", "2 corners, h = 0.5 not corrected",
           "2 corners + side edges"], rows)

    rows = []
    for n_views in (2, 3, 4):
        for theta in (20, 35, 50):
            xy, z = several(n_views, theta, 100, 1.5)
            rows.append([n_views, theta, xy, z])
    table("D. Several photos, 100 px/mm, σ 1.5 px, heights unknown (0–1 mm)",
          ["photos", "tilt (°)", "x, y", "height"], rows)

    (Path(__file__).resolve().parent / "results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())

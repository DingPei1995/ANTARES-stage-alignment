"""Prototype: riser corners from a box the user drags around it, judged as one does by eye.

Result (2026-12-12, evaluate_box.py): with the plate turned upright and a box hugging the riser (each side 3-12 px
outside), the strongest edge per side in a band from 3 px outside to 25 px inside the box (corners_from_box(...,
clear=1.0, inner=25, outer=3)) is right on 4 of 5 test plates to 0.1-0.5 px, the fifth within 5 px. The "nearest
clear edge" choice (pick_nearest with clear < 1) is kept for comparison: 0-12 % right.

0. Before drawing the box the user turns the photo so that the plate is upright (tab up, its edges about along x
   and y), so the box can hug the riser; here: a box turned by the same angle on the original photo (class Box).
1. Candidate edges. For each side of the box, straight lines near it (from 10 px outside to 35 % of the box size
   inside, within ±5° of the side) are scored by the MEDIAN, along their whole length, of the grey-level gradient
   across them (signed: the same light -> dark sense along the edge). A real edge is straight over its whole length;
   paint, samples and specks cover only parts of it and do not raise the median. Per side the best few DIFFERENT
   edges are kept: lines within 6 px of a better one in the middle are the same edge (a blurred strong edge would
   otherwise fill all the places with copies of itself).
2. The choice. Per side, among the clear edges (at least a quarter of the side's strongest), the one nearest the
   line of the box: the user draws the box hugging the riser, so the box line says which of several parallel edges
   (riser, back plate, plate outline) is meant. No proportions are used.
3. Each of the four lines is refined to a fraction of a pixel within ±3 px (edge_fit.refine_edge, the step nearest
   the line).
"""

from __future__ import annotations

import numpy as np

from edge_fit import Image, intersect, refine_edge, sample

SIDES = ("top", "right", "bottom", "left")


class Box:
    """The box the user draws on the photo after turning it so that the riser edges are about along x and y: here
    the same box on the original photo, turned by `angle` (radians) about its centre."""

    def __init__(self, cx, cy, w, h, angle=0.0):
        self.c = np.array([cx, cy], float)
        self.w, self.h, self.angle = float(w), float(h), float(angle)
        self.e1 = np.array([np.cos(angle), np.sin(angle)])  # along the box's x
        self.e2 = np.array([-np.sin(angle), np.cos(angle)])  # along the box's y (down on screen)

    @classmethod
    def from_corners(cls, x0, y0, x1, y1, angle=0.0):
        return cls((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, angle)

    def to_box(self, pts):
        d = np.asarray(pts, float) - self.c
        return np.c_[d @ self.e1, d @ self.e2]

    def corners(self):
        return np.array([self.c + sx * self.w / 2 * self.e1 + sy * self.h / 2 * self.e2
                         for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])


def side_candidates(img: Image, box: Box, side: int, keep: int = 6, angle: float = 5.0, inner: float = 0.35,
                    outer: float = 10.0, d_angle: float = 0.5, d_off: float = 1.0, same: float = 6.0):
    """Candidate lines (point, direction, score) near one side of the box (0 top, 1 right, 2 bottom, 3 left): from
    `outer` px outside to `inner` inside (px if > 1, else a fraction of the box size), within ±angle of the side."""
    if side in (0, 2):
        along_dir, perp, length, depth = box.e1, box.e2, box.w, box.h
        base = box.c + (-1 if side == 0 else 1) * box.h / 2 * box.e2
        inward = 1.0 if side == 0 else -1.0
    else:
        along_dir, perp, length, depth = box.e2, box.e1, box.h, box.w
        base = box.c + (1 if side == 1 else -1) * box.w / 2 * box.e1
        inward = -1.0 if side == 1 else 1.0
    offs = np.arange(-outer, (inner if inner > 1 else inner * depth) + 1e-9, d_off) * inward
    t = np.linspace(-0.4 * length, 0.4 * length, 80)
    found = []
    th0 = np.arctan2(along_dir[1], along_dir[0])
    for a in th0 + np.radians(np.arange(-angle, angle + 1e-9, d_angle)):
        u = np.array([np.cos(a), np.sin(a)])
        n = np.array([-u[1], u[0]])
        px = base[0] + offs[:, None] * perp[0] + t[None, :] * u[0]
        py = base[1] + offs[:, None] * perp[1] + t[None, :] * u[1]
        g = sample(img.gx, px, py) * n[0] + sample(img.gy, px, py) * n[1]
        med = np.median(g, axis=1)
        for k in range(len(offs)):
            found.append((abs(med[k]), offs[k], a, np.array([px[k, 40], py[k, 40]]), u))
    found.sort(key=lambda f: -f[0])
    kept = []
    for f in found:
        if all(abs(f[1] - g[1]) > same for g in kept):  # lines this close in the middle are one edge: keep its best
            kept.append(f)
        if len(kept) == keep:
            break
    return [(p, u, s) for s, _, _, p, u in kept]


def _cross(a, b) -> float:
    return float(a[0] * b[1] - a[1] * b[0])


def _convex(q) -> bool:
    cross = [_cross(q[(i + 1) % 4] - q[i], q[(i + 2) % 4] - q[(i + 1) % 4]) for i in range(4)]
    return all(c > 0 for c in cross) or all(c < 0 for c in cross)


def pick_nearest(cands, box: Box, clear: float = 0.25):
    """Per side, among the clear edges (median gradient at least `clear` of the side's strongest), the one nearest the
    side of the box the user drew: the box line says which of several parallel edges is the riser's."""
    lines = []
    for side, cs in enumerate(cands):
        best = max(c[2] for c in cs)
        ok = [c for c in cs if c[2] >= clear * best]
        k = 1 if side in (0, 2) else 0
        edge = (-box.h / 2, box.w / 2, box.h / 2, -box.w / 2)[side]
        p, u, _ = min(ok, key=lambda c: abs(box.to_box([c[0]])[0][k] - edge))
        lines.append((p, u))
    q = np.array([intersect(lines[i - 1], lines[i]) for i in range(4)])  # corners: left/top, top/right, ...
    if not _convex(q):
        raise ValueError("the edges found do not make a quadrilateral")
    return q, lines


def corners_from_box(rgb: np.ndarray, box, refine: bool = True, img: Image | None = None, clear: float = 1.0,
                     inner: float = 0.35, outer: float = 10.0):
    """Box around the riser, drawn after turning the photo upright (a Box, or (x0, y0, x1, y1) on a photo already
    upright) -> corners (clockwise on screen from the top left) and the four lines."""
    if not isinstance(box, Box):
        box = Box.from_corners(*box)
    img = img or Image(rgb)
    cands = [side_candidates(img, box, s, inner=inner, outer=outer) for s in range(4)]
    q, lines = pick_nearest(cands, box, clear=clear)  # clear = 1: the strongest edge per side
    if refine:
        inside = q.mean(axis=0)
        new = []
        for i in range(4):
            a, b = q[i], q[(i + 1) % 4]
            try:
                c, u, *_ = refine_edge(img, a, b, passes=1, half=3.0, inside=inside, near=0.3)
                new.append((c, u))
            except ValueError:
                new.append(lines[i])
        q = np.array([intersect(new[i - 1], new[i]) for i in range(4)])
    return q, lines

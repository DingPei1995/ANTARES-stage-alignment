"""Riser corners found from its edges on a plate photo taken from above (no AI; numpy only).

The user turns the photo so that the plate is upright (tab up, its edges about along x and y) and drags a box hugging
the riser (the sample area). On each side of the box:

1. straight lines in a band from `OUTSIDE` px outside to `INSIDE` px inside the box line (at the end of the line
   nearest the box line: a line turned against the side may lie deeper in the middle), within ±`ANGLE`° of it, are
   scored by the MEDIAN, along their whole length, of the grey-level gradient across them (the same light / dark sense
   all along). A real edge is straight over its whole length; paint, samples and specks cover only parts of it and do
   not raise the median. The band leaves out the parallel edges that would otherwise win: the plate outline outside
   the box, the edges of a large sample further inside;
2. the strongest line is kept and refined to a fraction of a pixel (the step on profiles across it, ±3 px, robust
   straight-line fit);
3. neighbouring lines are intersected: the four corners, in the plate's click order (top left on the tab side,
   top right, bottom right, bottom left).

Tested on six photos (docs/reports/2026-12-12_riser_edges_memo_en.md): with each side of the box 3–12 px outside the
riser, the corners of 4 of 5 plates within 0.1–0.5 px of those judged right by eye, the fifth within 5 px. The box
must hug the riser: a riser edge more than `INSIDE` px inside the box line is not looked for.

Photos larger than `MAX_SIDE` px are reduced first, so the band keeps the size it was tested with.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

INSIDE = 25.0  # px (of the photo as analysed), how far inside the box line the edge is looked for
OUTSIDE = 3.0  # px outside the box line
ANGLE = 8.0  # degrees either way from the box line (turn error + perspective of a hand-held top view)
MAX_SIDE = 2400  # px, longer photos are reduced by an integer factor first
SAME_EDGE = 6.0  # px: lines this close to a better one (in the middle) are the same edge


# -- image -----------------------------------------------------------------------------------------------------------
def _blur(a: np.ndarray, sigma: float) -> np.ndarray:
    r = max(1, int(3 * sigma))
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    k /= k.sum()
    a = np.pad(a, r, mode="edge")
    a = np.apply_along_axis(lambda m: np.convolve(m, k, "valid"), 0, a)
    return np.apply_along_axis(lambda m: np.convolve(m, k, "valid"), 1, a)


def _sample(a: np.ndarray, x, y) -> np.ndarray:
    """Bilinear interpolation (pixel centres at integer coordinates)."""
    x = np.clip(np.asarray(x, float), 0, a.shape[1] - 1.001)
    y = np.clip(np.asarray(y, float), 0, a.shape[0] - 1.001)
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - x0, y - y0
    return (a[y0, x0] * (1 - fx) * (1 - fy) + a[y0, x0 + 1] * fx * (1 - fy)
            + a[y0 + 1, x0] * (1 - fx) * fy + a[y0 + 1, x0 + 1] * fx * fy)


class GreyImage:
    """Grey levels (lightly blurred) and their gradient."""

    def __init__(self, rgb: np.ndarray, sigma: float = 1.5):
        g = rgb[..., :3].astype(float) @ np.array([0.299, 0.587, 0.114]) if rgb.ndim == 3 else rgb.astype(float)
        self.g = _blur(g, sigma)
        self.gy, self.gx = np.gradient(self.g)

    def step_across(self, p, n, half: float, step: float = 0.5):
        """Offset along n of the step nearest p among those at least 0.3 of the strongest within ±half; None if
        flat or at the end of the profile."""
        s = np.arange(-half, half + step, step)
        d = np.gradient(_sample(self.g, p[0] + s * n[0], p[1] + s * n[1]), step)
        a = np.abs(d)
        i = int(np.argmax(a))
        peaks = [j for j in range(1, len(d) - 1) if a[j] >= a[j - 1] and a[j] >= a[j + 1] and a[j] >= 0.3 * a[i]]
        if not peaks:
            return None
        i = min(peaks, key=lambda j: abs(s[j]))
        y0, y1, y2 = a[i - 1:i + 2]
        den = y0 - 2 * y1 + y2
        return s[i] + (0.5 * (y0 - y2) / den if den else 0.0) * step


# -- lines -----------------------------------------------------------------------------------------------------------
def _fit_line(pts: np.ndarray):
    c = pts.mean(axis=0)
    _, _, vt = np.linalg.svd(pts - c)
    return c, vt[0]


def _robust_line(pts: np.ndarray, tol: float = 1.0, iters: int = 200):
    rng = np.random.default_rng(0)
    best = None
    for _ in range(iters):
        i, j = rng.choice(len(pts), 2, replace=False)
        d = pts[j] - pts[i]
        if np.hypot(*d) < 1e-9:
            continue
        n = np.array([-d[1], d[0]]) / np.hypot(*d)
        inl = np.abs((pts - pts[i]) @ n) < tol
        if best is None or inl.sum() > best.sum():
            best = inl
    return _fit_line(pts[best])


def _intersect(l1, l2) -> np.ndarray:
    (c1, u1), (c2, u2) = l1, l2
    t = np.linalg.solve(np.array([u1, -u2]).T, c2 - c1)
    return c1 + t[0] * u1


# -- the box -----------------------------------------------------------------------------------------------------------
@dataclass
class Box:
    """The box the user drew on the photo turned upright, given on the original photo: centre (px), width and height
    (px, along the turned photo's x and y) and the angle (radians) of its x axis on the original photo."""

    cx: float
    cy: float
    w: float
    h: float
    angle: float = 0.0

    @property
    def c(self) -> np.ndarray:
        return np.array([self.cx, self.cy])

    @property
    def e1(self) -> np.ndarray:
        return np.array([np.cos(self.angle), np.sin(self.angle)])

    @property
    def e2(self) -> np.ndarray:
        return np.array([-np.sin(self.angle), np.cos(self.angle)])

    def corners(self) -> np.ndarray:
        """Top left, top right, bottom right, bottom left (of the turned photo), on the original photo."""
        return np.array([self.c + sx * self.w / 2 * self.e1 + sy * self.h / 2 * self.e2
                         for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])

    def scaled(self, f: float) -> "Box":
        return Box(self.cx * f, self.cy * f, self.w * f, self.h * f, self.angle)


def _side_line(img: GreyImage, box: Box, side: int):
    """The strongest straight edge near one side of the box (0 top, 1 right, 2 bottom, 3 left): (point, direction)."""
    if side in (0, 2):
        along, perp, length = box.e1, box.e2, box.w
        base = box.c + (-1 if side == 0 else 1) * box.h / 2 * box.e2
        inward = 1.0 if side == 0 else -1.0
    else:
        along, perp, length = box.e2, box.e1, box.h
        base = box.c + (1 if side == 1 else -1) * box.w / 2 * box.e1
        inward = -1.0 if side == 1 else 1.0
    t = np.linspace(-0.4 * length, 0.4 * length, 80)
    th0 = np.arctan2(along[1], along[0])
    best = None
    for da in np.radians(np.arange(-ANGLE, ANGLE + 1e-9, 0.5)):
        a = th0 + da
        u = np.array([np.cos(a), np.sin(a)])
        n = np.array([-u[1], u[0]])
        # the band holds for the end of the line nearest the box line: a line turned against the side can lie deeper
        # in the middle, by what its turn explains (half the side length x tan), not a line parallel to the side
        deeper = 0.5 * length * abs(np.tan(da))
        offs = np.arange(-OUTSIDE + deeper, INSIDE + deeper + 1e-9, 1.0) * inward
        px = base[0] + offs[:, None] * perp[0] + t[None, :] * u[0]
        py = base[1] + offs[:, None] * perp[1] + t[None, :] * u[1]
        g = _sample(img.gx, px, py) * n[0] + _sample(img.gy, px, py) * n[1]
        score = np.abs(np.median(g, axis=1))
        k = int(np.argmax(score))
        if best is None or score[k] > best[0]:
            best = (score[k], np.array([px[k, 40], py[k, 40]]), u)
    if best is None or best[0] <= 0:
        raise ValueError("no straight edge found along a side of the box")
    return best[1], best[2]


def _refine(img: GreyImage, a, b, inside, half: float = 3.0, spacing: float = 2.0):
    """The line through the steps found on profiles across a -> b (ends left out), robust fit; None if too few."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.hypot(*(b - a))
    u = (b - a) / L
    n = np.array([-u[1], u[0]])
    if (np.asarray(inside) - a) @ n < 0:
        n = -n
    pts = []
    for t in np.arange(0.1 * L, 0.9 * L, spacing):
        p = a + t * u
        off = img.step_across(p, n, half)
        if off is not None:
            pts.append(p + off * n)
    if len(pts) < 8:
        return None
    return _robust_line(np.array(pts))


def riser_corners(rgb: np.ndarray, box: Box) -> np.ndarray:
    """The four riser corners (px of the photo) from a box drawn around it on the photo turned upright, in the
    plate's click order: top left (tab side), top right, bottom right, bottom left. ValueError if no edges are
    found."""
    rows, cols = rgb.shape[:2]
    f = max(1, int(np.ceil(max(rows, cols) / MAX_SIDE)))
    small = rgb[::f, ::f] if f > 1 else rgb
    img = GreyImage(small)
    b = box.scaled(1.0 / f)
    lines = [_side_line(img, b, side) for side in range(4)]
    q = np.array([_intersect(lines[i - 1], lines[i]) for i in range(4)])
    inside = q.mean(axis=0)
    refined = []
    for i in range(4):
        line = _refine(img, q[i], q[(i + 1) % 4], inside)
        refined.append(line if line is not None else lines[i])
    q = np.array([_intersect(refined[i - 1], refined[i]) for i in range(4)])
    # the corners must lie near the box (a wrong edge would put them far away)
    local = np.c_[(q - b.c) @ b.e1, (q - b.c) @ b.e2]
    slack = 2 * OUTSIDE + 5 + 0.5 * max(b.w, b.h) * np.tan(np.radians(ANGLE))
    if np.any(np.abs(local[:, 0]) > b.w / 2 + slack) or np.any(np.abs(local[:, 1]) > b.h / 2 + slack):
        raise ValueError("the edges found do not form the riser inside the box")
    return q * f  # pixel i of the reduced photo is pixel f * i of the photo

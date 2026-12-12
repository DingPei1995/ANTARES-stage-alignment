"""Prototype: riser corners from its edges found on the plate photo (no AI, numpy only).

For each edge of the riser the user gives a rough guide (a click near the edge, or the rough corners); the program
1. takes intensity profiles across the guide line, every few pixels along it;
2. finds on each profile the strongest step (gradient across the line, sub-pixel by a parabola through the peak);
3. fits a straight line to these edge points: RANSAC (robust against paint, wires, samples over the edge), then a
   total-least-squares fit of the inliers (the sum of the squared distances is the smallest);
4. intersects neighbouring lines: the four corners of the riser.

A click near an edge (anywhere along it): the edge direction comes from the local gradient (structure tensor), then
the line grows at both ends while the new profiles find the same step on it, until the edge ends (a corner).
"""

from __future__ import annotations

import numpy as np


# -- image -----------------------------------------------------------------------------------------------------------
def gray(rgb: np.ndarray) -> np.ndarray:
    return rgb[..., :3].astype(float) @ np.array([0.299, 0.587, 0.114])


def blur(a: np.ndarray, sigma: float) -> np.ndarray:
    r = max(1, int(3 * sigma))
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    k /= k.sum()
    a = np.apply_along_axis(lambda m: np.convolve(np.pad(m, r, mode="edge"), k, "valid"), 0, a)
    return np.apply_along_axis(lambda m: np.convolve(np.pad(m, r, mode="edge"), k, "valid"), 1, a)


def sample(a: np.ndarray, x, y) -> np.ndarray:
    """Bilinear interpolation of a at (x, y) (pixel centres at integers)."""
    x, y = np.clip(x, 0, a.shape[1] - 1.001), np.clip(y, 0, a.shape[0] - 1.001)
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - x0, y - y0
    return (a[y0, x0] * (1 - fx) * (1 - fy) + a[y0, x0 + 1] * fx * (1 - fy)
            + a[y0 + 1, x0] * (1 - fx) * fy + a[y0 + 1, x0 + 1] * fx * fy)


class Image:
    def __init__(self, rgb: np.ndarray, sigma: float = 1.5):
        self.g = blur(gray(rgb), sigma)
        self.gy, self.gx = np.gradient(self.g)

    def edge_across(self, p, n, half: float, step: float = 0.5, inner: float | None = None,
                    near: float | None = None):
        """Position (offset along n from p) of the strongest step within ±half, its strength and sign; None if flat.
        `inner` (0..1): n points into the riser; take instead the innermost step at least `inner` times as strong as
        the strongest (on an oblique photo the side face of the riser gives a second edge outside the front face)."""
        s = np.arange(-half, half + step, step)
        prof = sample(self.g, p[0] + s * n[0], p[1] + s * n[1])
        d = np.gradient(prof, step)
        i = int(np.argmax(np.abs(d)))
        if near is not None:  # the step nearest the guide among those at least `near` times the strongest
            a = np.abs(d)
            peaks = [j for j in range(1, len(d) - 1) if a[j] >= a[j - 1] and a[j] >= a[j + 1] and a[j] >= near * a[i]]
            if peaks:
                i = min(peaks, key=lambda j: abs(s[j]))
        elif inner is not None:
            a = np.abs(d)
            peaks = [j for j in range(1, len(d) - 1) if a[j] >= a[j - 1] and a[j] >= a[j + 1] and a[j] >= inner * a[i]]
            if peaks:
                i = max(peaks)
        if i == 0 or i == len(d) - 1:
            return None
        a, b, c = np.abs(d[i - 1:i + 2])
        off = 0.5 * (a - c) / (a - 2 * b + c) if (a - 2 * b + c) != 0 else 0.0
        return s[i] + off * step, abs(d[i]), np.sign(d[i])


# -- lines -----------------------------------------------------------------------------------------------------------
def fit_line(pts: np.ndarray):
    """Total least squares: (point on the line, unit direction), rms distance."""
    c = pts.mean(axis=0)
    _, sv, vt = np.linalg.svd(pts - c)
    return c, vt[0], sv[-1] / np.sqrt(len(pts))


def ransac_line(pts: np.ndarray, tol: float = 1.5, iters: int = 300, seed: int = 0):
    rng = np.random.default_rng(seed)
    best = None
    for _ in range(iters):
        i, j = rng.choice(len(pts), 2, replace=False)
        d = pts[j] - pts[i]
        if np.hypot(*d) < 1e-6:
            continue
        n = np.array([-d[1], d[0]]) / np.hypot(*d)
        inl = np.abs((pts - pts[i]) @ n) < tol
        if best is None or inl.sum() > best.sum():
            best = inl
    c, u, _ = fit_line(pts[best])
    n = np.array([-u[1], u[0]])
    inl = np.abs((pts - c) @ n) < tol  # refit once with the inliers of the fitted line
    c, u, rms = fit_line(pts[inl])
    return c, u, rms, inl


def intersect(l1, l2):
    (c1, u1), (c2, u2) = l1, l2
    a = np.array([u1, -u2]).T
    t = np.linalg.solve(a, c2 - c1)
    return c1 + t[0] * u1


# -- edges from guides -----------------------------------------------------------------------------------------------
def edge_points(img: Image, p0, p1, half: float = 12.0, spacing: float = 3.0, margin: float = 0.08, inside=None,
                inner: float | None = None, near: float | None = None):
    """Edge points across the guide segment p0 -> p1 (ends left out: corners, other edges). `inside`: a point inside
    the riser (with `inner`: the innermost strong step, see Image.edge_across)."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    L = np.hypot(*(p1 - p0))
    u = (p1 - p0) / L
    n = np.array([-u[1], u[0]])
    if inside is not None and (np.asarray(inside) - p0) @ n < 0:
        n = -n
    out, signs = [], []
    for t in np.arange(margin * L, (1 - margin) * L, spacing):
        p = p0 + t * u
        e = img.edge_across(p, n, half, inner=inner if inside is not None else None, near=near)
        if e is not None:
            out.append(p + e[0] * n)
            signs.append(e[2])
    out, signs = np.array(out), np.array(signs)
    keep = signs == np.sign(signs.sum()) if len(signs) else signs.astype(bool)  # the step of the edge, not others
    return out[keep]


def refine_edge(img: Image, p0, p1, passes: int = 2, half: float = 20.0, inside=None, inner: float | None = None,
                near: float | None = None):
    """Line along the edge near the guide p0 -> p1: profiles across it, RANSAC + total least squares; a second pass
    with a narrower band around the first line. Returns (c, u, rms px, number of inliers, edge points)."""
    for k in range(passes):
        pts = edge_points(img, p0, p1, half=half if k == 0 else 4.0, inside=inside, inner=inner, near=near)
        if len(pts) < 5:
            raise ValueError("no edge found near the guide")
        c, u, rms, inl = ransac_line(pts)
        t0, t1 = (np.asarray(p0) - c) @ u, (np.asarray(p1) - c) @ u
        p0, p1 = c + t0 * u, c + t1 * u
    return c, u, rms, int(inl.sum()), pts[inl]


def corners_from_rough(img: Image, rough, **kw):
    """Four rough corners (clicked approximately, in order) -> refined corners from the four fitted edges."""
    rough = np.asarray(rough, float)
    lines, info = [], []
    for i in range(4):
        c, u, rms, n, _ = refine_edge(img, rough[i], rough[(i + 1) % 4], inside=rough.mean(axis=0), **kw)
        lines.append((c, u))
        info.append((rms, n))
    return np.array([intersect(lines[(i - 1) % 4], lines[i]) for i in range(4)]), info


def direction_at(img: Image, p, r: int = 10):
    """Edge direction near p: the eigenvector of the structure tensor with the smallest eigenvalue."""
    x, y = int(round(p[0])), int(round(p[1]))
    gx, gy = img.gx[y - r:y + r + 1, x - r:x + r + 1], img.gy[y - r:y + r + 1, x - r:x + r + 1]
    t = np.array([[np.sum(gx * gx), np.sum(gx * gy)], [np.sum(gx * gy), np.sum(gy * gy)]])
    w, v = np.linalg.eigh(t)
    return v[:, 0]  # along the edge


def _profiles(img: Image, c, u, t0, t1, half, spacing=3.0):
    """Edge points across the line (c, u) between t0 and t1 along it (band ±half)."""
    n = np.array([-u[1], u[0]])
    pts = []
    for t in np.arange(t0, t1, spacing if t1 > t0 else -spacing):
        e = img.edge_across(c + t * u, n, half)
        if e is not None:
            pts.append((c + t * u + e[0] * n, e[2]))
    return pts


def snap_line(img: Image, click, length: float = 30.0, half: float = 10.0, tol: float = 1.0, angles: int = 90,
              around=None, max_angle: float = 10.0):
    """The straight edge through the neighbourhood of a click: for each trial direction (every 180 / angles degrees),
    profiles across a guide of ±length through the click find the strongest step; the direction whose steps lie best
    on one line (most inliers, strongest) wins. Returns (point, direction, sign of the step, inlier points)."""
    p = np.asarray(click, float)
    best = None
    if around is None:
        trial = np.linspace(0, np.pi, angles, endpoint=False)
    else:  # the edge direction is predicted (model edge chosen by the user): only near it
        th0 = np.arctan2(around[1], around[0])
        trial = th0 + np.radians(np.arange(-max_angle, max_angle + 1e-9, 1.0))
    for th in trial:
        u = np.array([np.cos(th), np.sin(th)])
        n = np.array([-u[1], u[0]])
        found = []
        for t in np.arange(-length, length + 1e-9, 3.0):
            e = img.edge_across(p + t * u, n, half)
            if e is not None:
                found.append((p + t * u + e[0] * n, e[1], e[2]))
        if len(found) < 6:
            continue
        for sign in (1.0, -1.0):
            q = np.array([f[0] for f in found if f[2] == sign])
            w = np.array([f[1] for f in found if f[2] == sign])
            if len(q) < 6:
                continue
            c, uu, _ = fit_line(q)
            nn = np.array([-uu[1], uu[0]])
            inl = np.abs((q - c) @ nn) < tol
            if inl.sum() < 6:
                continue
            c, uu, _ = fit_line(q[inl])
            score = w[inl].sum() * inl.sum() / len(np.arange(-length, length + 1e-9, 3.0))
            if best is None or score > best[0]:
                best = (score, c, uu, sign, q[inl])
    if best is None:
        raise ValueError("no straight edge near the click")
    _, c, u, sign, q = best
    return c, u, sign, q


def grow_edge(img: Image, click, start: float = 20.0, grow: float = 0.3, band: float = 4.0, tol: float = 1.5,
              min_inliers: float = 0.5, half: float = 10.0, max_misses: int = 3, around=None):
    """From a click near an edge: snap onto it (local gradient direction), then extend the line at each end. A new
    piece where at least `min_inliers` of the profiles find the same step within `tol` of the line is added and the
    line refitted; pieces where they do not (paint, a wire, a sample over the edge, or past the corner) are skipped,
    and the growth stops after `max_misses` of them in a row, or at the photo border. Only the line counts: the
    corners come from intersecting neighbouring edges. Returns the edge points kept."""
    c, u, sign, pts = snap_line(img, click, length=start, half=half, around=around)
    pts = list(pts)
    ends = [-start, start]
    h, w = img.g.shape
    for k, direction in ((1, 1.0), (0, -1.0)):
        misses, reach = 0, ends[k]
        while misses < max_misses:
            step = max(12.0, grow * (ends[1] - ends[0]))
            t0, t1 = reach, reach + direction * step
            q_end = c + t1 * u
            if not (3 < q_end[0] < w - 4 and 3 < q_end[1] < h - 4):
                break
            nrm = np.array([-u[1], u[0]])
            new = _profiles(img, c, u, t0, t1, band)
            good = [q for q, s in new if s == sign and abs((q - c) @ nrm) < tol]
            reach = t1
            if len(good) < min_inliers * len(np.arange(t0, t1, 3.0 * direction)):
                misses += 1
                continue
            misses = 0
            pts += good
            ends[k] = t1
            c2, u2, _ = fit_line(np.array(pts))
            u2 = u2 if u2 @ u > 0 else -u2
            ends = [(c + t * u - c2) @ u2 for t in ends]
            reach = (c + reach * u - c2) @ u2
            c, u = c2, u2
    return np.array(pts)


def corners_from_clicks(img: Image, clicks, **kw):
    """One click near each edge of the riser (in order: top, right, bottom, left, i.e. the edge from corner 1 to 2,
    2 to 3 …): each edge line grown from its click, the corners from intersecting them, then each edge refined between
    its two corners only (corners_from_rough: past a corner, a neighbouring edge nearly in line would pull it)."""
    lines = []
    for click in clicks:
        c, u, _, _, _ = line_from_click(img, click, **kw)
        lines.append((c, u))
    rough = np.array([intersect(lines[(i - 1) % 4], lines[i]) for i in range(4)])
    return corners_from_rough(img, rough)


def line_from_click(img: Image, click, **kw):
    pts = grow_edge(img, click, **kw)
    if len(pts) < 5:
        raise ValueError("edge too short")
    c, u, rms, inl = ransac_line(pts)
    return c, u, rms, int(inl.sum()), pts

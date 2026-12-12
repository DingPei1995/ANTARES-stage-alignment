"""Prototype (work in progress, NOT reliable yet): the user drags a box around the riser; the riser is found as a
region, then its edges as lines.

State (2026-12-12, figures/box_regions.png): the region is clean on a riser of even colour that differs from the back
plate (standard plate in the box, bottom left), but not on the gating photos: the light changes the riser colour more
than the riser differs from the back plate and the tab (only the speckled upper half found on the tilted plate; the
region runs into the tab, back plate and contact block on the photo of the tests). Colour alone does not separate
riser and surroundings there; the box is better used as a prior for the edge search and the rectangle shape.

1. Colour models (k-means, a few colours each, RGB after a light blur): "riser" from the inner part of the box (the
   box shrunk by a quarter: riser surface, samples, paint, specks all belong to it), "surroundings" from a ring just
   outside the box (back plate, side faces, background, contact block).
2. Every pixel in the box is given to the nearer model (colour distance to the nearest centre of each); the label map
   is smoothed (majority in a small window); the riser is the connected region of "riser" pixels that contains the
   box centre, with its holes filled.
3. Its outline is cut into the four sides of a quadrilateral: points of the outline are fitted by four lines
   (RANSAC, one after the other, each removing its inliers), ordered around the centre, and intersected.
4. Each side is refined on the sharp image within ±4 px of the region's line, taking the step nearest it (the region
   says which edge; the gradient places it to a fraction of a pixel).

The box should hug the riser: what lies just outside it is taken as "not riser". A box around the whole plate would
put the back plate inside, and it could be taken for riser.
"""

from __future__ import annotations

import numpy as np

from edge_fit import Image, blur, edge_points, fit_line, intersect, ransac_line


def kmeans(x: np.ndarray, k: int, iters: int = 20, seed: int = 0) -> np.ndarray:
    rng = np.random.default_rng(seed)
    c = x[rng.choice(len(x), k, replace=False)]
    for _ in range(iters):
        lab = np.argmin(((x[:, None, :] - c[None]) ** 2).sum(-1), axis=1)
        c = np.array([x[lab == j].mean(axis=0) if np.any(lab == j) else c[j] for j in range(k)])
    return c


def _fill_holes(mask: np.ndarray) -> np.ndarray:
    """Holes = background parts not connected to the border."""
    outside = ~mask
    seen = np.zeros_like(mask)
    stack = [(y, x) for y in range(mask.shape[0]) for x in (0, mask.shape[1] - 1) if outside[y, x]]
    stack += [(y, x) for x in range(mask.shape[1]) for y in (0, mask.shape[0] - 1) if outside[y, x]]
    for y, x in stack:
        seen[y, x] = True
    while stack:
        y, x = stack.pop()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            yy, xx = y + dy, x + dx
            if 0 <= yy < mask.shape[0] and 0 <= xx < mask.shape[1] and outside[yy, xx] and not seen[yy, xx]:
                seen[yy, xx] = True
                stack.append((yy, xx))
    return mask | (outside & ~seen)


def _component(mask: np.ndarray, seed) -> np.ndarray:
    out = np.zeros_like(mask)
    y0, x0 = seed
    if not mask[y0, x0]:
        ys, xs = np.nonzero(mask)
        i = np.argmin((ys - y0) ** 2 + (xs - x0) ** 2)
        y0, x0 = ys[i], xs[i]
    stack = [(y0, x0)]
    out[y0, x0] = True
    while stack:
        y, x = stack.pop()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            yy, xx = y + dy, x + dx
            if 0 <= yy < mask.shape[0] and 0 <= xx < mask.shape[1] and mask[yy, xx] and not out[yy, xx]:
                out[yy, xx] = True
                stack.append((yy, xx))
    return out


def riser_region(rgb: np.ndarray, box, ring: int = 25, k: int = 4, smooth: int = 3):
    """Boolean mask of the riser in the crop of the box (with its offset (x0, y0))."""
    x0, y0, x1, y1 = (int(round(v)) for v in box)
    h, w = rgb.shape[:2]
    X0, Y0, X1, Y1 = max(0, x0 - ring), max(0, y0 - ring), min(w, x1 + ring), min(h, y1 + ring)
    crop = np.stack([blur(rgb[Y0:Y1, X0:X1, c].astype(float), 1.5) for c in range(3)], -1)
    yy, xx = np.mgrid[Y0:Y1, X0:X1]
    inside = (xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1)
    # the riser surface: a ring inside the box, 8 % to 25 % in from its sides (samples sit mostly in the middle)
    def shrunk(f):
        qx, qy = f * (x1 - x0), f * (y1 - y0)
        return (xx >= x0 + qx) & (xx < x1 - qx) & (yy >= y0 + qy) & (yy < y1 - qy)
    core = shrunk(0.08) & ~shrunk(0.25)
    fg = kmeans(crop[core][:: max(1, core.sum() // 4000)], k)
    bg = kmeans(crop[~inside][:: max(1, (~inside).sum() // 4000)], k)
    flat = crop.reshape(-1, 3)
    dfg = np.min(((flat[:, None] - fg[None]) ** 2).sum(-1), axis=1)
    dbg = np.min(((flat[:, None] - bg[None]) ** 2).sum(-1), axis=1)
    lab = (dfg < dbg).reshape(crop.shape[:2]) & inside
    # majority in a (2 smooth + 1)² window
    lab = blur(lab.astype(float), smooth) > 0.5
    mask = _fill_holes(_component(lab, ((y0 + y1) // 2 - Y0, (x0 + x1) // 2 - X0)))
    return mask, (X0, Y0)


def outline_points(mask: np.ndarray, offset) -> np.ndarray:
    m = mask
    edge = m & ~(np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1))
    ys, xs = np.nonzero(edge)
    return np.c_[xs + offset[0], ys + offset[1]].astype(float)


def quad_from_outline(pts: np.ndarray, box, tol: float = 2.0):
    """Four lines through the outline points: each point goes to the side of the box it faces (seen from the box
    centre, between the diagonals), one RANSAC line per side; neighbouring lines intersected."""
    x0, y0, x1, y1 = box
    centre = np.array([(x0 + x1) / 2, (y0 + y1) / 2])
    d = (pts - centre) / np.array([(x1 - x0) / 2, (y1 - y0) / 2])  # the box becomes a square
    side = np.where(np.abs(d[:, 0]) > np.abs(d[:, 1]), np.where(d[:, 0] > 0, 1, 3), np.where(d[:, 1] > 0, 2, 0))
    lines = []
    for k in range(4):  # top, right, bottom, left (image y down)
        q = pts[side == k]
        if len(q) < 10:
            raise ValueError("the region has no four straight sides")
        c, u, _, inl = ransac_line(q, tol=tol, iters=500)
        lines.append((c, u, q[inl]))
    corners = np.array([intersect(lines[i - 1][:2], lines[i][:2]) for i in range(4)])
    return corners, lines


def corners_from_box(rgb: np.ndarray, box, refine: bool = True):
    """Box (x0, y0, x1, y1) around the riser -> its four corners (clockwise on screen, from the side nearest the top
    left) and per side (rms px, points)."""
    mask, off = riser_region(rgb, box)
    corners, lines = quad_from_outline(outline_points(mask, off), box)
    info = [(None, len(l[2])) for l in lines]
    if refine:
        img = Image(rgb)
        inside = corners.mean(axis=0)
        new_lines, info = [], []
        for i in range(4):
            a, b = corners[i], corners[(i + 1) % 4]
            pts = edge_points(img, a, b, half=4.0, inside=inside, near=0.2)
            if len(pts) < 8:
                raise ValueError("no edge near a side of the region")
            c, u, rms, inl = ransac_line(pts, tol=1.0)
            new_lines.append((c, u))
            info.append((rms, int(inl.sum())))
        corners = np.array([intersect(new_lines[i - 1], new_lines[i]) for i in range(4)])
    start = int(np.argmin(corners.sum(axis=1)))  # the corner nearest the top left of the screen first
    return np.roll(corners, -start, axis=0), info

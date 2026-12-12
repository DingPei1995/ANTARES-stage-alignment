"""Prototype (work in progress, NOT reliable yet): riser edges by region (where the riser colour ends), coarse to fine,
as one judges by eye.

State (2026-12-12, figures/region_*.png): it puts the bottom edge of the standard plate in the box (bottom left) on
the riser / back plate boundary, where the strongest step took the back plate outline (18 px off); but on the gating
plate photos and the plate mounted in the chamber it goes 10-70 px off and does not repeat from rough guides ±20 px:
the riser colour taken on each profile is spoiled by the samples, silver paint and the speckled surface. Next idea:
score whole candidate lines (colour inside vs outside strips over the full edge length), nearest the click, with the
four edges forming the riser rectangle.

edge_fit.py takes on each profile the strongest grey-level step: next to a riser of low contrast with the back plate,
the outline of the plate (back plate / background, several times stronger) wins. Here instead:
1. the colour of the riser is taken just inside each edge, on each profile (median of its inner fifth; `local=False`:
   one median colour of the whole riser, which a large sample on it spoils);
2. on each profile, walking from inside outwards, the edge is the first place where the colour stays unlike the
   riser's (its distance to the riser colour above the inside level + max(4 noise, 10)), placed where it crosses half
   way to the level just beyond (sub-pixel): where the riser colour ends, whatever is outside (back plate, side face,
   background) and however strong the steps further out;
   The profiles are averaged along the edge over ±15 px first: the edge is straight, the texture of the surface
   (specks, scratches) is not, so it fades while the edge stays sharp across;
3. first on a strongly blurred image (sigma 4 px: "seen from further away") in a wide band, then on the sharp image
   (sigma 1) in a narrow band around the coarse line; RANSAC + total least squares as before.
"""

from __future__ import annotations

import numpy as np

from edge_fit import blur, fit_line, intersect, ransac_line, sample


class ColourImage:
    def __init__(self, rgb: np.ndarray, sigma: float):
        self.c = np.stack([blur(rgb[..., k].astype(float), sigma) for k in range(3)], -1)

    def colour(self, x, y):
        return np.stack([sample(self.c[..., k], x, y) for k in range(3)], -1)


def riser_colour(img: ColourImage, corners):
    """Median colour of the riser: a ring of patches inside it (a quarter of the way from each corner to the
    centre, and the centre), robust against samples and paint on it."""
    corners = np.asarray(corners, float)
    centre = corners.mean(axis=0)
    pts = [centre] + [c + 0.3 * (centre - c) for c in corners] + \
          [(corners[i] + corners[(i + 1) % 4]) / 2 * 0.75 + 0.25 * centre for i in range(4)]
    cols = []
    for x, y in pts:
        xs, ys = np.meshgrid(np.arange(-4, 5) + x, np.arange(-4, 5) + y)
        cols.append(img.colour(xs.ravel(), ys.ravel()))
    return np.median(np.concatenate(cols), axis=0)


def region_edge_points(img: ColourImage, ref, p0, p1, inside, half: float, spacing: float = 3.0,
                       margin: float = 0.08, step: float = 0.5, min_jump: float = 10.0, along: float = 15.0):
    """On profiles across p0 -> p1 (n pointing into the riser): from the inside outwards, where the colour stops
    being the riser's."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    L = np.hypot(*(p1 - p0))
    u = (p1 - p0) / L
    n = np.array([-u[1], u[0]])
    if (np.asarray(inside) - p0) @ n < 0:
        n = -n
    s = np.arange(2.5 * half, -half - step, -step)  # from deep inside (+) to outside (-)
    out = []
    for t in np.arange(margin * L, (1 - margin) * L, spacing):
        q = p0 + t * u
        # averaged along the edge (±along px): the edge is straight, texture and specks are not
        offs = np.arange(-along, along + 1e-9, 1.5)
        cols = np.mean([img.colour(q[0] + o * u[0] + s * n[0], q[1] + o * u[1] + s * n[1]) for o in offs], axis=0)
        n_in = int(np.searchsorted(-s, -1.5 * half))  # the riser colour from 1.5 to 2.5 bands inside the guide
        local_ref = np.median(cols[:n_in], axis=0) if ref is None else ref  # the riser just inside this edge
        d = np.linalg.norm(cols - local_ref, axis=-1)
        head = d[:n_in]  # the inside part of the profile: the riser
        inside_level = np.median(head)
        noise = 1.4826 * np.median(np.abs(head - inside_level))
        jump = inside_level + max(4 * noise, min_jump)
        above = d > jump
        # the first place where the colour stays unlike the riser's (3 samples in a row), walking outwards from the
        # reference part
        k = next((j for j in range(n_in, len(d) - 3) if above[j] and above[j + 1] and above[j + 2]), None)
        if k is None:
            continue
        local = np.median(d[k + 2:k + 8]) if k + 8 <= len(d) else d[k]  # the level just beyond the edge
        thr = 0.5 * (inside_level + local)
        j = k
        while j > 1 and d[j - 1] > thr:  # back to where it crosses half way
            j -= 1
        f = (thr - d[j - 1]) / (d[j] - d[j - 1]) if d[j] != d[j - 1] else 0.0
        k = j
        out.append(q + (s[k - 1] + f * (s[k] - s[k - 1])) * n)
    return np.array(out).reshape(-1, 2)


def corners_by_region(rgb, rough, coarse: float = 4.0, fine: float = 1.0, half: float = 25.0, local: bool = True):
    """Rough corners (in order) -> corners from the four edges found by region, coarse then fine.
    Returns (corners, [(rms px, points)] per edge)."""
    rough = np.asarray(rough, float)
    inside = rough.mean(axis=0)
    info = []
    guide = rough
    for sigma, band in ((coarse, half), (fine, 5.0)):
        img = ColourImage(rgb, sigma)
        ref = None if local else riser_colour(img, guide)
        lines, info = [], []
        for i in range(4):
            pts = region_edge_points(img, ref, guide[i], guide[(i + 1) % 4], inside, band)
            if len(pts) < 5:
                raise ValueError("no colour edge near the guide")
            c, u, rms, inl = ransac_line(pts, tol=2.0 if sigma == coarse else 1.0)
            lines.append((c, u))
            info.append((rms, int(inl.sum())))
        guide = np.array([intersect(lines[(i - 1) % 4], lines[i]) for i in range(4)])
    return guide, info

"""Prototype: a photo at an angle registered by ALL the plate edges at their heights (no AI, numpy only).

The plate geometry is known: the riser top at w = total_thickness, the back plate top face at base_thickness, its
underside at 0. Every straight edge of these faces is a 3-D segment. Starting from a rough camera (the clicks of the
photo-at-an-angle mode: 4 riser corners + plate corners at another height, camera_matrix), each model edge is
projected on the photo and its step is looked for only near its projection (the step nearest the prediction); the
camera (11 parameters) is then fitted to all the edge points, each to the projection of its own model edge
(Gauss-Newton), and the search is done again around the new projections. Parallel edges close to each other (riser /
back plate / outline) are told apart by the model, not by their strength.
"""

from __future__ import annotations

import numpy as np

from edge_fit import Image, fit_line


def plate_edges(plate):
    """3-D segments (u, v, w) of the visible plate edges: riser top outline, riser foot, back plate top outline and
    underside outline (chamfers included; the tab left out)."""
    top, base = plate.total_thickness, plate.base_thickness
    r0, s0, r1, s1 = plate.riser_bounds()
    w, h, cw, ch = plate.width / 2, plate.height / 2, plate.chamfer_width, plate.chamfer_height
    rect = [(r0, s1), (r1, s1), (r1, s0), (r0, s0)]
    out = [("riser top", (a, b, top)) for a, b in zip(rect, rect[1:] + rect[:1])]
    out += [("riser foot", (a, b, base)) for a, b in zip(rect, rect[1:] + rect[:1]) if abs(a[0] - b[0]) < 1e-9]
    body = [(-w, h), (w, h), (w, -h + ch), (w - cw, -h), (-w + cw, -h), (-w, -h + ch)]
    for name, z in (("back plate top", base), ("back plate underside", 0.0)):
        out += [(name, (a, b, z)) for a, b in zip(body, body[1:] + body[:1])]
    return [(n, (np.array([*a, z]), np.array([*b, z]))) for n, (a, b, z) in out]


def project(p, xyz):
    x = p @ np.r_[xyz, 1.0]
    return x[:2] / x[2]


def line_of(p, seg):
    """Homogeneous image line (a, b, c), a² + b² = 1, of a projected segment."""
    a, b = (np.r_[project(p, s), 1.0] for s in seg)
    l = np.cross(a, b)
    return l / np.hypot(l[0], l[1])


def search(img: Image, p, seg, band: float = 5.0, spacing: float = 3.0, margin: float = 0.12, near_frac=0.25):
    """Edge points near the projection of a model segment: on each profile across it, the step nearest the
    prediction among those at least near_frac of the strongest within the band."""
    a, b = project(p, seg[0]), project(p, seg[1])
    L = np.hypot(*(b - a))
    if L < 15:
        return np.empty((0, 2))
    u = (b - a) / L
    n = np.array([-u[1], u[0]])
    h, w = img.g.shape
    pts = []
    for t in np.arange(margin * L, (1 - margin) * L, spacing):
        q = a + t * u
        if not (band + 2 < q[0] < w - band - 3 and band + 2 < q[1] < h - band - 3):
            continue
        e = img.edge_across(q, n, band, near=near_frac)
        if e is not None and abs(e[0]) < band - 0.5:
            pts.append(q + e[0] * n)
    return np.array(pts).reshape(-1, 2)


def fit_camera(p0, assoc, iters: int = 15):
    """Gauss-Newton on the 12 entries of P (scale fixed by normalising): distances of the edge points to the
    projections of their model segments."""
    q = p0.ravel() / np.linalg.norm(p0)

    def residuals(qv):
        p = qv.reshape(3, 4)
        r = []
        for seg, pts in assoc:
            l = line_of(p, seg)
            r.append(np.c_[pts, np.ones(len(pts))] @ l)
        return np.concatenate(r)

    for _ in range(iters):
        r = residuals(q)
        jac = np.column_stack([(residuals(q + e) - r) / 1e-7 for e in np.eye(12) * 1e-7 * np.abs(q).max()])
        jac /= 1e-7 * np.abs(q).max() / 1e-7
        step = np.linalg.lstsq(jac, -r, rcond=None)[0]
        q = q + step
        q /= np.linalg.norm(q)
        if np.abs(step).max() < 1e-10:
            break
    return q.reshape(3, 4), float(np.sqrt(np.mean(residuals(q) ** 2)))


def register(img: Image, plate, p0, rounds: int = 4, band: float = 6.0, min_points: int = 8):
    """Search all model edges around their projections, fit the camera to them, repeat with a narrower band.
    Returns (P, rms px, {edge name: number of points})."""
    p = p0
    edges = plate_edges(plate)
    for k in range(rounds):
        assoc, used = [], {}
        for name, seg in edges:
            pts = search(img, p, seg, band=band if k == 0 else 3.0)
            if len(pts) >= min_points:
                c, u, _ = fit_line(pts)  # drop points far off a straight line (paint, wires)
                d = np.abs((pts - c) @ np.array([-u[1], u[0]]))
                pts = pts[d < max(1.5, 2.5 * np.median(d))]
                if len(pts) >= min_points:
                    assoc.append((seg, pts))
                    used[f"{name} {len(used)}"] = len(pts)
        p, rms = fit_camera(p, assoc)
    return p, rms, used


def camera_from_lines(pairs):
    """Camera from line pairs [(3-D segment (X1, X2), image line (a, b, c))]: each endpoint must project onto the
    line, l . P X = 0, linear in the 12 entries of P (DLT for lines); >= 6 pairs, not all at one height."""
    xs = np.array([x for (x1, x2), _ in pairs for x in (x1, x2)], float)
    cx, sx = xs.mean(axis=0), np.sqrt(((xs - xs.mean(axis=0)) ** 2).sum(axis=1)).mean() / np.sqrt(3)
    t3 = np.diag([1 / sx] * 3 + [1.0])
    t3[:3, 3] = -cx / sx
    # image normalisation from the points of the lines nearest the centre of the 3-D points' rough extent: use the
    # feet of the perpendiculars from the mean of the line offsets (enough to bring pixels to order 1)
    feet = np.array([-l[2] * l[:2] / (l[0] ** 2 + l[1] ** 2) for _, l in pairs])
    cp, sp = feet.mean(axis=0), max(np.sqrt(((feet - feet.mean(axis=0)) ** 2).sum(axis=1)).mean(), 1.0)
    t2 = np.diag([1 / sp, 1 / sp, 1.0])
    t2[:2, 2] = -cp / sp
    rows = []
    for (x1, x2), l in pairs:
        ln = np.linalg.inv(t2).T @ l  # the line in normalised image coordinates
        for x in (x1, x2):
            rows.append(np.kron(ln, t3 @ np.r_[x, 1.0]))  # l^T P X = sum_ij l_i P_ij X_j
    _, sv, vt = np.linalg.svd(np.array(rows))
    if sv[-2] < 1e-9 * sv[0]:
        raise ValueError("the edges do not determine the camera")
    p = np.linalg.inv(t2) @ vt[-1].reshape(3, 4) @ t3
    return p / np.linalg.norm(p[2, :3])


def line_pair(img, seg, click, around=None):
    """A model edge chosen by the user and a click near it on the photo: the straight edge grown from the click
    (direction searched near `around` when it is predicted), as a homogeneous line, with its points."""
    from edge_fit import line_from_click
    c, u, rms, n, pts = line_from_click(img, click, around=around)
    nrm = np.array([-u[1], u[0]])
    return (seg, np.r_[nrm, -nrm @ c]), pts, rms


def riser_homography(lines):
    """Plate (u, v) on the riser top -> photo, from the four riser-top lines (in rect order: top, right, bottom,
    left): their intersections are the corners."""
    from quickalignment.alignment.photo import homography
    pts = []
    for i in range(4):
        x = np.cross(lines[(i - 1) % 4], lines[i])
        pts.append(x[:2] / x[2])
    return np.array(pts)


def predicted_direction(h_plate, seg):
    """Direction on the photo of a model edge, from the riser-top homography (its height ignored: the direction
    changes little)."""
    from quickalignment.alignment.photo import apply_homography
    a, b = apply_homography(h_plate, [seg[0][:2], seg[1][:2]])
    d = b - a
    return d / np.hypot(*d)

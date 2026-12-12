import numpy as np
import pytest

from quickalignment.core.geometry import GATING_PLATE, STANDARD_PLATE
from quickalignment.alignment.photo import (
    apply_homography, check_corners, corner_points, detect_samples, homography, label_regions, plate_view_bounds,
    rect_corners, rectify, rgb_to_lab,
)

SAMPLES = [  # (u0, v0, u1, v1), RGB
    ((-4.0, 2.0, -1.0, 4.0), (60, 70, 110)),
    ((0.5, -1.0, 2.5, 1.5), (120, 118, 125)),
    ((3.0, -6.0, 5.5, -3.0), (150, 110, 60)),  # touches the right edge of the sample area
]

# plate -> photo: tilted, rotated, perspective (camera not exactly above)
PHOTO_CORNERS = [(410.0, 160.0), (980.0, 215.0), (930.0, 1010.0), (350.0, 940.0)]


def synthetic_photo(plate=STANDARD_PLATE, samples=SAMPLES, size=(1200, 1300), seed=1):
    plate_pts = [p for _, p in corner_points(plate)]
    h = homography(plate_pts, PHOTO_CORNERS)
    rows, cols = size
    yy, xx = np.mgrid[0:rows, 0:cols]
    uv = apply_homography(np.linalg.inv(h), np.c_[xx.ravel() + 0.5, yy.ravel() + 0.5])
    u, v = uv[:, 0].reshape(rows, cols), uv[:, 1].reshape(rows, cols)
    img = np.empty((rows, cols, 3), float)
    img[:] = (35, 35, 40)
    on_plate = (abs(u) <= plate.width / 2) & (abs(v) <= plate.height / 2)
    img[on_plate] = (150, 150, 150)
    a0, b0, a1, b1 = plate.riser_bounds()
    img[(u >= a0) & (u <= a1) & (v >= b0) & (v <= b1)] = (192, 190, 186)
    for (s0, t0, s1, t1), color in samples:
        img[(u >= s0) & (u <= s1) & (v >= t0) & (v <= t1)] = color
    img += np.random.default_rng(seed).normal(0, 4, img.shape)
    return np.clip(img, 0, 255).astype(np.uint8), h


def test_homography_round_trip():
    src = [(0, 0), (10, 0), (10, 5), (0, 5), (3, 2)]
    h_true = np.array([[1.2, 0.1, 30], [-0.2, 0.9, 50], [1e-3, -2e-3, 1]])
    dst = apply_homography(h_true, src)
    h = homography(src, dst)
    assert np.allclose(apply_homography(h, src), dst, atol=1e-6)
    with pytest.raises(ValueError):
        homography([(0, 0), (1, 1), (2, 2), (3, 3)], [(0, 0), (1, 1), (2, 2), (3, 3)])


def test_detects_samples_on_perspective_photo():
    img, h = synthetic_photo()
    rect = rectify(img, h, plate_view_bounds(STANDARD_PLATE))
    result = detect_samples(rect, STANDARD_PLATE.riser_bounds())
    assert len(result.detections) == len(SAMPLES)
    for (box, _), d in zip(SAMPLES, result.detections):
        assert np.allclose((d.u0, d.v0, d.u1, d.v1), box, atol=0.1), (d, box)
    # bare plate colour found despite the samples
    assert np.linalg.norm(result.background - rgb_to_lab(np.array([192, 190, 186], np.uint8))) < 3


def test_gating_plate_and_given_background():
    samples = [((-2.0, 0.0, 1.0, 3.0), (90, 140, 90))]
    img, h = synthetic_photo(GATING_PLATE, samples)
    rect = rectify(img, h, plate_view_bounds(GATING_PLATE))
    bg = rgb_to_lab(np.array([192, 190, 186], np.uint8))
    result = detect_samples(rect, GATING_PLATE.riser_bounds(), background=bg)
    assert len(result.detections) == 1
    assert np.allclose((result.detections[0].u0, result.detections[0].v0, result.detections[0].u1,
                        result.detections[0].v1), samples[0][0], atol=0.1)


def test_dust_and_threshold():
    samples = SAMPLES[:1] + [((2.0, 2.0, 2.2, 2.2), (40, 40, 40))]  # 0.04 mm^2 speck
    img, h = synthetic_photo(samples=samples)
    rect = rectify(img, h, plate_view_bounds(STANDARD_PLATE))
    assert len(detect_samples(rect, STANDARD_PLATE.riser_bounds()).detections) == 1
    assert len(detect_samples(rect, STANDARD_PLATE.riser_bounds(), min_area=0.01, smooth=0).detections) == 2
    assert detect_samples(rect, STANDARD_PLATE.riser_bounds(), threshold=200).detections == []


REF = [p for _, p in corner_points(STANDARD_PLATE)]


def test_corner_order_checked():
    check_corners(REF, PHOTO_CORNERS)
    with pytest.raises(ValueError):
        check_corners(REF, [PHOTO_CORNERS[i] for i in (1, 0, 2, 3)])  # crossed
    with pytest.raises(ValueError):
        check_corners(REF, PHOTO_CORNERS[::-1])  # mirrored / wrong sense


def test_label_regions():
    m = np.zeros((5, 6), bool)
    m[0, 0] = m[1, 1] = True  # diagonal neighbours: one region
    m[3:5, 3:6] = True
    regions = sorted(label_regions(m), key=len)
    assert [len(r) for r in regions] == [2, 6]


def test_pair_transform():
    from quickalignment.alignment.photo import pair_transform

    # device photo: scaled 80 px/mm, rotated 30°, shifted, image y down
    c, s = np.cos(np.radians(30)), np.sin(np.radians(30))
    t_true = np.array([[c, -s, 1.0], [s, c, 2.0], [0, 0, 1]]) @ np.diag([1 / 80, -1 / 80, 1])
    photo = np.array([(100.0, 120.0), (900.0, 200.0), (300.0, 700.0), (820.0, 640.0), (500.0, 400.0)])
    plate = apply_homography(t_true, photo)
    for n in (2, 3, 4, 5):
        t, rms = pair_transform(photo[:n], plate[:n])
        assert np.allclose(apply_homography(t, photo), plate, atol=1e-6)
        assert rms < 1e-6
    # a misplaced point shows in the residual
    bad = plate.copy()
    bad[4] += 0.05
    assert pair_transform(photo, bad)[1] > 0.005
    with pytest.raises(ValueError):
        pair_transform(photo[:1], plate[:1])
    with pytest.raises(ValueError):
        pair_transform([(0, 0), (0, 0)], plate[:2])


def test_line_transform():
    from quickalignment.alignment.photo import line_transform

    # device photo: 80 px/mm, turned 30°, shifted, image y down; the direction sets the rotation, the points the rest
    c, s = np.cos(np.radians(30)), np.sin(np.radians(30))
    t_true = np.array([[c, -s, 1.0], [s, c, 2.0], [0, 0, 1]]) @ np.diag([1 / 80, -1 / 80, 1])
    photo = np.array([(100.0, 120.0), (900.0, 200.0), (300.0, 700.0), (820.0, 640.0), (500.0, 400.0)])
    plate = apply_homography(t_true, photo)
    line_px, line_mm = [(50.0, 50.0), (950.0, 80.0)], apply_homography(t_true, [(50.0, 50.0), (950.0, 80.0)])
    for n in (2, 3, 5):
        m = line_transform(line_px, line_mm, photo[:n], plate[:n])
        assert np.allclose(m.t, t_true) and m.rms < 1e-9
        assert m.angle == pytest.approx(30.0) and m.mm_per_px == pytest.approx(1 / 80)
        assert m.angle_check == pytest.approx(0.0, abs=1e-6)
    # pointing the other way, between other places on the same direction: same result
    assert np.allclose(line_transform([(725.0, 72.5), (275.0, 57.5)], line_mm, photo, plate).t, t_true)
    # clicking errors are averaged, never turned into a distortion: still a similarity, error below the worst click
    rng = np.random.default_rng(1)
    noisy = plate + rng.normal(0, 0.03, plate.shape)
    m = line_transform(line_px, line_mm, photo, noisy)
    a = m.t[:2, :2]
    assert np.allclose(m.t[2], [0, 0, 1]) and np.allclose(a @ a.T, np.eye(2) * abs(np.linalg.det(a)))
    assert m.angle == pytest.approx(30.0)
    assert np.abs(apply_homography(m.t, photo) - plate).max() < np.abs(noisy - plate).max()
    assert m.rms == pytest.approx(np.sqrt((m.residuals ** 2).mean()))
    # a line drawn on another feature shows: the points want another angle
    tilted = apply_homography(t_true, [(50.0, 50.0), (950.0, 200.0)])
    assert abs(line_transform(line_px, tilted, photo, plate).angle_check) > 5
    with pytest.raises(ValueError):
        line_transform(line_px, line_mm, photo[:1], plate[:1])
    with pytest.raises(ValueError):
        line_transform([(0, 0), (0, 0)], line_mm, photo, plate)
    with pytest.raises(ValueError):
        line_transform(line_px, line_mm, [(1, 1), (1, 1)], plate[:2])


# -- top view with two corners of the sample area only --------------------------------------------------------------

def _similarity(angle_deg=15.0, px_per_mm=40.0, shift=(500.0, 420.0)):
    """Plate mm -> photo px of a photo from straight above (not mirrored: image y down, plate v up)."""
    a = px_per_mm * np.exp(1j * np.radians(angle_deg))
    return np.array([[a.real, a.imag, shift[0]], [a.imag, -a.real, shift[1]], [0, 0, 1.0]])


def test_adjacent_pair_and_side_edges():
    from quickalignment.alignment.photo import adjacent_pair, side_edges
    assert adjacent_pair(0, 1) == (0, 1) and adjacent_pair(1, 0) == (0, 1) and adjacent_pair(0, 3) == (3, 0)
    with pytest.raises(ValueError):
        adjacent_pair(0, 2)  # opposite corners
    rect = STANDARD_PLATE.riser_bounds()
    u0, v0, u1, v1 = rect
    left, right = side_edges(rect, (0, 1))  # top edge clicked: the side edges go down from its ends
    assert left.corner == (u0, v1) and left.direction == (0.0, -1.0) and left.length == pytest.approx(v1 - v0)
    assert right.corner == (u1, v1) and right.direction == (0.0, -1.0)
    a, b = side_edges(rect, (1, 2))  # right edge clicked: the side edges go left
    assert a.corner == (u1, v1) and a.direction == (-1.0, 0.0) and b.corner == (u1, v0)
    assert a.length == pytest.approx(u1 - u0)


def test_two_corner_transform_recovers_a_top_view():
    from quickalignment.alignment.photo import edge_handle, side_edges, two_corner_transform
    rect = STANDARD_PLATE.riser_bounds()
    h = _similarity()
    corners = [p for _, p in rect_corners(rect)][:2]
    px = apply_homography(h, corners)
    t, rms, res = two_corner_transform(px, corners)
    assert rms < 1e-9 and len(res) == 2
    assert np.allclose(t / t[2, 2], np.linalg.inv(h) / np.linalg.inv(h)[2, 2])
    # the side-edge points: on the edges, inside the photo; with them the fit is the same and agrees exactly
    edges = side_edges(rect, (0, 1))
    handles = [edge_handle(h, e, (900, 1000)) for e in edges]
    assert all(p is not None and 0 < p[0] < 1000 and 0 < p[1] < 900 for p in handles)
    t2, rms2, res2 = two_corner_transform(px, corners, handles, edges)
    assert rms2 < 1e-9 and len(res2) == 4 and np.allclose(t2, t)
    # a point anywhere along an edge gives the same condition
    q = apply_homography(h, [(edges[0].corner[0], edges[0].corner[1] - 2.0)])
    assert two_corner_transform(px, corners, [q[0], handles[1]], edges)[1] < 1e-9


def test_two_corner_edges_reduce_the_error_of_a_badly_clicked_corner():
    from quickalignment.alignment.photo import side_edges, two_corner_transform
    rect = STANDARD_PLATE.riser_bounds()
    h = _similarity()
    corners = [p for _, p in rect_corners(rect)][:2]
    px = apply_homography(h, corners)
    px[1] += (0.0, 12.0)  # second corner clicked 0.3 mm off, across the edge: the photo turns by ~1.6°
    edges = side_edges(rect, (0, 1))
    far = [apply_homography(h, [np.add(e.corner, 12.0 * np.asarray(e.direction))])[0] for e in edges]
    test_pt = [(0.0, -6.0)]  # near the far end of the sample area
    truth = apply_homography(h, test_pt)
    err_2 = np.linalg.norm(apply_homography(np.linalg.inv(two_corner_transform(px, corners)[0]), test_pt) - truth)
    t, rms, res = two_corner_transform(px, corners, far, edges)
    err_e = np.linalg.norm(apply_homography(np.linalg.inv(t), test_pt) - truth)
    assert err_e < 0.6 * err_2 and rms > 0.02  # better, and the residual shows the bad click


def test_edge_handle_off_the_photo():
    from quickalignment.alignment.photo import edge_handle, side_edges
    rect = STANDARD_PLATE.riser_bounds()
    left = side_edges(rect, (0, 1))[0]  # goes down from the top left corner
    top = rect[3]
    h = _similarity(angle_deg=0.0, shift=(500.0, 100.0 + 40.0 * top))  # top edge at row 100, 40 px/mm
    x, y = edge_handle(h, left, (300, 1000))  # the photo ends at row 300: 4.9 mm of the edge on it
    assert x == pytest.approx(500.0 + 40.0 * rect[0]) and 200.0 < y < 300.0
    assert edge_handle(h, left, (1000, 1000))[1] == pytest.approx(100.0 + 0.75 * 40.0 * (rect[3] - rect[1]))
    h_low = _similarity(angle_deg=0.0, shift=(500.0, 297.0 + 40.0 * top))  # corner at the bottom border
    assert edge_handle(h_low, left, (300, 1000)) is None

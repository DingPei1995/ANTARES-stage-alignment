import os
from pathlib import Path

import numpy as np
import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
qt = pytest.importorskip("quickalignment.ui._qt")
from quickalignment.core.geometry import GATING_PLATE, STANDARD_PLATE, Sample, SampleLayout  # noqa: E402
from quickalignment.ui.photo_dialog import PhotoImportDialog  # noqa: E402
from quickalignment.ui.photo_widgets import STEP_COLORS  # noqa: E402
from quickalignment.ui.plate_editor import PlateEditor  # noqa: E402

from quickalignment.alignment.photo import apply_homography, detect_samples, rgb_to_lab  # noqa: E402
from test_photo import PHOTO_CORNERS, SAMPLES, synthetic_photo  # noqa: E402

QtCore, QtWidgets = qt.QtCore, qt.QtWidgets
Qt = QtCore.Qt

# photo of a gating plate with the SampleA substrate (cropped, downscaled), and its sample area corners
REAL_PHOTO = Path(__file__).parent / "data" / "gating_plate_photo.jpg"
REAL_CORNERS = [(207.5, 212.0), (543.5, 298.0), (466.5, 624.0), (128.0, 542.0)]


@pytest.fixture
def app():
    return QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


def registered(plate=STANDARD_PLATE, height=0.5, existing=None, boxes=True):
    """The dialog with the synthetic photo registered and, by default, a box drawn on each of its samples."""
    img, _ = synthetic_photo()
    dlg = PhotoImportDialog(plate, height, existing=existing)
    dlg.set_photo(img)
    dlg.set_corners(PHOTO_CORNERS)
    assert dlg.rectified is not None
    if boxes:
        for rect, _ in SAMPLES:
            dlg.reg.plateDragged.emit(*rect)  # drawn in the right view (draw box is on by default)
    return dlg


def test_no_colour_detection_in_window(app):
    """Finding samples by colour is left to the assistant (align_detect_samples): the window only draws boxes."""
    dlg = registered(boxes=False)
    assert dlg.detections == [] and not dlg.add_btn.isEnabled()
    assert not hasattr(dlg, "mode") and not hasattr(dlg, "threshold")
    assert dlg.draw_btn.isChecked() and dlg.reg.plate_view.drag_enabled
    assert dlg.draw_btn.text() == "Draw box on plate model (right side)"
    assert [dlg.tabs.tabText(i).split()[:2] for i in range(2)] == [["Step", "1"], ["Step", "2"]]
    assert [dlg.tabs.tabBar().tabTextColor(i).name() for i in range(2)] == list(STEP_COLORS[:2])


def test_dialog_returns_drawn_samples(app):
    dlg = registered(height=0.3, existing=["S1"])
    assert len(dlg.detections) == 3 and dlg.add_btn.isEnabled()
    # delete one (not a sample), change the height of another
    dlg._select_row(1)
    dlg.delete_selected()
    dlg.table.item(0, 5).setText("0.7")
    samples = dlg.samples()
    assert [s.name for s in samples] == ["S2", "S4"]  # S1 is taken on the plate
    assert samples[0].height == pytest.approx(0.7) and samples[1].height == pytest.approx(0.3)
    (u0, v0, u1, v1), _ = SAMPLES[0]
    assert samples[0].u == pytest.approx((u0 + u1) / 2, abs=0.05)
    assert samples[0].length == pytest.approx(u1 - u0, abs=0.05)
    # a new registration (points dragged) keeps the edits of the rows
    dlg.set_corners(PHOTO_CORNERS)
    assert dlg.table.item(0, 5).text() == "0.700"


def test_bad_corner_order_reported(app):
    img, _ = synthetic_photo()
    dlg = PhotoImportDialog(STANDARD_PLATE, 0.5)
    dlg.set_photo(img)
    dlg.set_corners(PHOTO_CORNERS[::-1])
    assert dlg.rectified is None and dlg.detections == []
    assert "order" in dlg.instruction.text()


def test_merge_selected(app):
    dlg = registered()
    dlg.table.clearSelection()  # the last box drawn is selected
    dlg.table.setSelectionMode(QtWidgets.QAbstractItemView.MultiSelection)
    dlg.table.selectRow(0)
    dlg.table.selectRow(1)
    dlg.merge_selected()
    assert len(dlg.detections) == 2
    d = next(x for x in dlg.detections if x.u0 < -3.9)
    assert dlg.samples()[dlg.detections.index(d)].name == "S1"
    assert (d.u0, d.v1) == pytest.approx((-4.0, 4.0), abs=0.05) and (d.u1, d.v0) == pytest.approx((2.5, -1.0), abs=0.05)


def test_real_photo_by_sample_colour(app):
    """Colour detection (kept for the assistant) on the photo registered in the window."""
    dlg = PhotoImportDialog(GATING_PLATE, 0.525)
    assert dlg.load_photo(str(REAL_PHOTO))
    dlg.set_corners(REAL_CORNERS)
    bounds = GATING_PLATE.riser_bounds()
    # differing from the bare plate also takes the silver paint: the substrate is merged with it
    big = max(detect_samples(dlg.rectified, bounds, 12.0).detections, key=lambda d: d.area)
    assert big.u0 < -5
    # picked on the black substrate: only the substrates are found
    r = dlg.rectified
    m = r.mask_of((3.5, 6.0, 3.8, 6.3)) & r.valid
    picked = np.median(rgb_to_lab(r.pixels[m]), axis=0)
    big = max(detect_samples(r, bounds, 20.0, sample_colors=[picked]).detections, key=lambda d: d.area)
    assert (big.u0, big.v0, big.u1, big.v1) == pytest.approx((-1.85, -0.95, 5.5, 6.75), abs=0.25)
    # the device found on the beam (fit of the capillary configuration) is on it
    assert big.u0 < 1.51 < big.u1 and big.v0 < 2.82 < big.v1


def test_editor_import(app):
    ed = PlateEditor(SampleLayout(samples=[Sample("S1", u=-3, v=3)]))
    ed.import_samples([Sample("S1", u=2, v=2), Sample("A", u=2, v=-3)])
    assert [s.name for s in ed.layout_model.samples] == ["S1", "S2", "A"]
    assert ed.table.rowCount() == 3
    ed.import_samples([Sample("B", u=0, v=0)], replace=True)
    assert [s.name for s in ed.layout_model.samples] == ["B"]


def test_reference_points_numbered_in_plate_view(app):
    img, _ = synthetic_photo()
    dlg = PhotoImportDialog(STANDARD_PLATE, 0.5)
    dlg.set_photo(img)
    states = lambda: [m.pen().color().name() for m in dlg.reg.ref_markers]  # noqa: E731
    assert states()[0] == "#e00000" and states()[1] == "#808080"  # point 1 next (red)
    assert "point 1" in dlg.instruction.text()
    for x, y in PHOTO_CORNERS[:2]:
        dlg.reg._on_photo_click(x, y)
    assert states()[:3] == ["#00b4ff", "#00b4ff", "#e00000"]
    assert "point 3" in dlg.instruction.text()
    for x, y in PHOTO_CORNERS[2:]:
        dlg.reg._on_photo_click(x, y)
    assert dlg.rectified is not None
    assert dlg.instruction.text().startswith("Step 1") and "draw a box" in dlg.instruction.text()
    # a box drawn on the plate model; a click on the registered photo selects it
    (u0, v0, u1, v1), _ = SAMPLES[0]
    dlg.reg.plateDragged.emit(u0, v0, u1, v1)
    dlg.table.clearSelection()
    (x, y), = apply_homography(dlg.reg.h, [((u0 + u1) / 2, (v0 + v1) / 2)])
    dlg.reg._on_photo_click(x, y)
    assert dlg._selected_rows() == [0]
    # cursor read-out in plate coordinates
    dlg.reg._show_cursor(-2.5, 3.0)
    assert "x =  -2.500" in dlg.reg.cursor_label.text() and "in S1" in dlg.reg.cursor_label.text()


def test_draw_delete_and_remove_all(app):
    dlg = registered()
    assert len(dlg.detections) == 3
    # delete a wrong box (selected by clicking on it)
    dlg.select_at(1.5, 0.0)
    assert dlg._selected_rows() == [1]
    dlg.delete_selected()
    assert len(dlg.detections) == 2
    # draw tool off: a drag does not draw
    dlg.draw_btn.setChecked(False)
    assert not dlg.reg.plate_view.drag_enabled
    dlg.draw_btn.setChecked(True)
    dlg.reg.plateDragged.emit(-5.0, -7.0, -3.02, -5.48)
    drawn = dlg.detections[-1]
    assert drawn.rect == pytest.approx((-5.0, -7.0, -3.0, -5.5))
    assert dlg.table.columnCount() == 7 and dlg.table.horizontalHeaderItem(0).text() == "Name"
    names = [s.name for s in dlg.samples()]
    assert len(names) == len(set(names)) == 3
    dlg.undo_edits()
    assert dlg.detections == []


def test_zoom_kept_when_view_resizes(app):
    img, _ = synthetic_photo()
    dlg = PhotoImportDialog(STANDARD_PLATE, 0.5)
    dlg.show()
    dlg.set_photo(img)
    view = dlg.reg.photo_view
    app.processEvents()
    fit = view.transform().m11()
    for _ in range(8):
        view.wheelEvent(_Wheel(120))
        app.processEvents()
    view.resize(view.width() - 20, view.height() - 20)  # e.g. scroll bars appearing
    app.processEvents()
    assert view.transform().m11() > 3 * fit
    dlg.close()


class _Wheel:
    def __init__(self, dy):
        self.dy = dy

    def angleDelta(self):
        return QtCore.QPoint(0, self.dy)


def test_devices_from_second_photo_by_point_pairs(app):
    dlg = registered()
    panel = dlg.devices_panel
    assert [n for n, _ in panel.substrates] == ["S1", "S2", "S3"]
    (u0, v0, u1, v1), _ = SAMPLES[0]
    panel.select_substrate("S1")
    assert panel.crop_item.pixmap().width() > 0
    # device photo: 200 px/mm, turned by 25°, not showing the substrate edges
    c, s_ = np.cos(np.radians(25)), np.sin(np.radians(25))
    t_true = np.array([[c, -s_, -2.5], [s_, c, 3.0], [0, 0, 1]]) @ np.diag([1 / 200, -1 / 200, 1])
    panel.set_photo(np.full((500, 700, 3), 90, np.uint8))
    dlg.tabs.setCurrentIndex(1)
    assert "point A of the direction line on the left" in dlg.instruction.text() and dlg.instruction.text().startswith("Step 1")
    assert panel.line_radio.text().startswith("Step 1") and panel.pair_radio.text().startswith("Step 2")
    assert panel.device_radio.text().startswith("Step 3")
    # Step 1: the same direction on both (left: plate photo crop, scene = (u, -v); right: device photo)
    line = [(-3.8, 2.0), (-1.2, 2.3)]
    for u, v in line:
        panel._on_left_click(u, -v)
    assert "same direction on the device photo" in dlg.instruction.text()
    for x, y in apply_homography(np.linalg.inv(t_true), [(-3.3, 2.06), (-1.8, 2.06 + 1.5 * 0.3 / 2.6)]):  # other places, same direction
        panel._on_right_click(x, y)
    assert panel.step() == 2 and "point 1 on the left" in dlg.instruction.text()
    assert dlg.instruction.text().startswith("Step 2")
    # Step 2: pairs by clicking, left then right
    plate_pts = [(-3.5, 2.5), (-1.5, 3.6), (-2.0, 2.2)]
    photo_pts = apply_homography(np.linalg.inv(t_true), plate_pts)
    for (u, v), (x, y) in zip(plate_pts[:2], photo_pts[:2]):
        panel._on_left_click(u, -v)
        assert "same point" in dlg.instruction.text()
        panel._on_right_click(x, y)
    assert panel.t is not None and "no distortion" in panel.match_label.text()
    panel._on_left_click(*np.array(plate_pts[2]) * [1, -1])
    panel._on_right_click(*photo_pts[2])
    assert "3 point pairs" in panel.match_label.text() and panel.rms < 1e-6
    # devices clicked on the device photo get plate coordinates
    panel.device_radio.setChecked(True)
    assert dlg.instruction.text().startswith("Step 3") and STEP_COLORS[2] in dlg.instruction.styleSheet()
    target = (u0 + 0.8, v0 + 0.6)
    (x, y), = apply_homography(np.linalg.inv(t_true), [target])
    panel._on_right_click(x, y)
    assert len(panel.devices) == 1
    assert (panel.devices[0].u, panel.devices[0].v) == pytest.approx(target, abs=1e-6)
    assert panel.table.item(0, 1).text() == "S1" and dlg.table.item(0, 6).text() == "1"
    # dragging a point moves the devices of this photo with the matching
    panel.right_pts[0].setPos(panel.right_pts[0].pos() + QtCore.QPointF(10, 0))
    assert panel.devices[0].u != pytest.approx(target[0], abs=1e-6)
    panel.right_pts[0].setPos(panel.right_pts[0].pos() - QtCore.QPointF(10, 0))
    # a new device photo keeps the devices already placed
    panel.set_photo(np.zeros((100, 100, 3), np.uint8))
    assert panel.t is None and panel.devices[0].px is None
    assert panel.devices[0].u == pytest.approx(target[0], abs=1e-6)
    # added with the samples, relative to their substrate; no height
    sample = dlg.samples()[0]
    assert sample.name == "S1" and [d.name for d in sample.devices] == ["D1"]
    dev = sample.devices[0]
    assert dev.position(sample) == pytest.approx(target, abs=1e-3)
    assert not hasattr(dev, "height")


def test_plate_editor_zoom_kept(app):
    ed = PlateEditor()
    ed.show()
    app.processEvents()
    fit = ed.view.transform().m11()
    for _ in range(6):
        ed.view.wheelEvent(_Wheel(120))
    ed.view.resize(ed.view.width() - 20, ed.view.height())
    app.processEvents()
    assert ed.view.transform().m11() > 2 * fit
    ed.close()


# -- top view that does not show the whole riser: two corners + side edges ------------------------------------------

def _top_view_photo(plate=STANDARD_PLATE, rows=500, cols=900):
    """A photo from straight above (turned 10°, 40 px/mm) of which only the top part of the riser is on the image:
    grey riser on a dark plate. Returns the image and plate mm -> photo px."""
    from test_photo import _similarity
    u0, v0, u1, v1 = plate.riser_bounds()
    h = _similarity(angle_deg=10.0, px_per_mm=40.0, shift=(450.0, 60.0 + 40.0 * v1))
    yy, xx = np.mgrid[0:rows, 0:cols]
    uv = apply_homography(np.linalg.inv(h), np.c_[xx.ravel() + 0.5, yy.ravel() + 0.5])
    inside = (uv[:, 0] > u0) & (uv[:, 0] < u1) & (uv[:, 1] > v0) & (uv[:, 1] < v1)
    img = np.where(inside, 170, 40).reshape(rows, cols).astype(np.uint8)
    return np.repeat(img[:, :, None], 3, axis=2), h


def test_load_from_photo_asks_whether_top_view(app, monkeypatch):
    """Load from photo asks first; the window opens for a top view or for a photo at an angle."""
    from quickalignment.ui import plate_editor
    opened = []

    def run(dialog):
        opened.append(dialog)
        return 0

    monkeypatch.setattr(PhotoImportDialog, "exec", run, raising=False)
    monkeypatch.setattr(PhotoImportDialog, "exec_", run, raising=False)
    editor = PlateEditor()
    for answer in (True, False, None):
        monkeypatch.setattr(plate_editor, "ask_top_view", lambda parent=None, a=answer: a)
        editor.samples_from_photo()
    assert [d.top_view for d in opened] == [True, False]  # cancelled: no window
    top, angle = opened
    assert not top.reg.use_3d and len(top.reg.ref_points) == 4 and top.reg.two_corners is None
    assert top.partial_btn.isVisibleTo(top) and not top.four_btn.isVisibleTo(top)
    assert not top.clear_pairs_btn.isVisibleTo(top) and "Top view" in top.mode_label.text()
    top.set_two_corners((1, 0))
    assert top.reg.two_corners == (0, 1) and len(top.reg.ref_points) == 2
    assert top.four_btn.isVisibleTo(top) and "top left + top right" in top.partial_btn.text()
    top.set_two_corners(None)
    assert len(top.reg.ref_points) == 4
    assert angle.reg.use_3d and not angle.partial_btn.isVisibleTo(angle) and "at an angle" in angle.mode_label.text()
    with pytest.raises(ValueError):
        angle.set_two_corners((0, 1))


def test_ask_top_view_buttons(app, monkeypatch):
    from quickalignment.ui.plate_editor import ask_top_view
    for label, expected in (("Top view", True), ("At an angle", False), (None, None)):
        def run(box, label=label):
            for b in box.buttons():
                if (b.text() == label) or (label is None and box.buttonRole(b) == QtWidgets.QMessageBox.RejectRole):
                    b.click()
            return 0
        monkeypatch.setattr(QtWidgets.QMessageBox, "exec", run, raising=False)
        monkeypatch.setattr(QtWidgets.QMessageBox, "exec_", run, raising=False)
        assert ask_top_view() is expected

def test_two_corner_chooser(app):
    from quickalignment.ui.photo_widgets import TwoCornerChooser
    ok = QtWidgets.QDialogButtonBox.Ok
    c = TwoCornerChooser(STANDARD_PLATE.riser_bounds())
    assert c.pair is None and not c.buttons.button(ok).isEnabled()
    c.toggle(0)
    c.toggle(2)  # opposite corners
    assert c.pair is None and not c.buttons.button(ok).isEnabled() and "opposite" in c.note.text()
    c.toggle(3)  # a third click replaces the oldest: 2 + 3 (bottom edge)
    assert c.pair == (2, 3) and c.buttons.button(ok).isEnabled()
    c.toggle(3)
    assert c.pair is None
    c.resize(320, 380)
    c.canvas.resize(300, 340)
    pts = c.canvas._corner_px()
    for k in (3, 0):  # clicks on the drawing (left edge)
        ev = qt.QtGui.QMouseEvent(QtCore.QEvent.MouseButtonPress, pts[k], Qt.LeftButton, Qt.LeftButton,
                                  Qt.NoModifier)
        c.canvas.mousePressEvent(ev)
    assert c.pair == (3, 0)
    c.canvas.grab()  # paints without error


def test_two_corner_registration(app, tmp_path):
    from quickalignment.ui.photo_cache import PLATE, photo_cache
    img, h = _top_view_photo()
    dlg = PhotoImportDialog(STANDARD_PLATE, 0.5)
    path = str(tmp_path / "partial.png")
    qt.QtGui.QImage(img.data, img.shape[1], img.shape[0], 3 * img.shape[1],
                    qt.QtGui.QImage.Format_RGB888).save(path)
    assert dlg.load_photo(path)
    dlg.set_two_corners((0, 1))
    reg = dlg.reg
    corners = apply_homography(h, [p for _, p in reg.ref_points])
    reg._add_corner(*corners[0])
    reg._registration_changed()
    assert reg.h is None and reg.edge_items == [] and "point 2" in dlg.instruction.text()
    reg._add_corner(*corners[1])
    reg._registration_changed()
    assert reg.h is not None and reg.rectified is not None
    assert np.allclose(reg.h / reg.h[2, 2], h / h[2, 2], atol=1e-6)
    # the side-edge points are placed on the edges, on the photo; everything agrees
    edges = reg.side_edges()
    assert len(reg.edge_items) == 2 and all(it is not None for it in reg.edge_items)
    for (x, y), e in zip(reg.edge_positions(), edges):
        u, v = reg.photo_to_plate(x, y)
        assert abs((u - e.corner[0]) * e.normal[0] + (v - e.corner[1]) * e.normal[1]) < 1e-6
        assert 0 < x < img.shape[1] and 0 < y < img.shape[0]
    assert reg.fit_rms < 1e-6 and "agree within 0 µm" in dlg.instruction.text()
    # a corner moved: the edge points not dragged follow it
    first = reg.edge_positions()
    reg.corners[1].setPos(corners[1][0] + 3, corners[1][1])
    assert reg.edge_positions() != first and reg.fit_rms < 1e-6
    reg.corners[1].setPos(*corners[1])
    # the user drags edge point a off its edge (20 px across): it stays there and the fit shows it
    xa, ya = reg.edge_positions()[0]
    reg.edge_items[0].setPos(xa - 20, ya)
    assert reg.edge_items[0].moved and reg.fit_rms > 0.05 and "Large" in dlg.instruction.text()
    reg.corners[0].setPos(corners[0][0] + 1, corners[0][1])
    assert reg.edge_positions()[0] == (xa - 20, ya)  # a dragged point is kept
    reg.edge_items[0].setPos(xa, ya)
    reg.corners[0].setPos(*corners[0])
    assert reg.fit_rms < 1e-6
    # boxes drawn on the plate model work as with four corners
    dlg.reg.plateDragged.emit(-2.0, 3.0, 1.0, 6.0)
    assert len(dlg.detections) == 1
    # kept with its points for the run: they come back in the two-corner mode
    h_done = reg.h.copy()
    dlg.done(0)
    c = next(p for p in photo_cache().of_kind(PLATE, STANDARD_PLATE.key) if p.two_corners == (0, 1))
    assert len(c.corners) == 4
    dlg2 = PhotoImportDialog(STANDARD_PLATE, 0.5)
    assert dlg2.load_recent(c)
    assert dlg2.reg.two_corners == (0, 1) and np.allclose(dlg2.reg.h, h_done)
    assert all(it.moved for it in dlg2.reg.edge_items)
    # undo the last corner: the edge points go too
    assert dlg2.reg.undo_corner() and dlg2.reg.edge_items == [] and dlg2.reg.h is None
    dlg2.set_two_corners(None)
    assert len(dlg2.reg.ref_points) == 4 and not dlg2.four_btn.isVisibleTo(dlg2)


# -- top view: the corners found from a box drawn around the riser (riser_finder.py) --------------------------------

def _mouse_drag(app, view, points, modifiers=None):
    """Press at points[0], move through the others, release at the last (viewport pixels)."""
    QtGui = qt.QtGui
    mod = modifiers if modifiers is not None else Qt.NoModifier
    vp = view.viewport()

    def send(kind, p, buttons):
        app.sendEvent(vp, QtGui.QMouseEvent(kind, QtCore.QPointF(*p), Qt.LeftButton, buttons, mod))

    send(QtCore.QEvent.MouseButtonPress, points[0], Qt.LeftButton)
    for p in points[1:]:
        send(QtCore.QEvent.MouseMove, p, Qt.LeftButton)
    send(QtCore.QEvent.MouseButtonRelease, points[-1], Qt.NoButton)


def _vp(view, scene_point):
    p = view.mapFromScene(scene_point)
    return (p.x(), p.y())


def test_riser_finder_turn_and_box(app):
    """A drag on the photo turns it (Shift: 15° steps); "Draw box" makes the next drag a box around the riser; the
    corners found are drawn; "Redraw box", "Use these corners", "Cancel"."""
    from quickalignment.ui.riser_finder import RiserFinderDialog
    from test_riser_edges import REAL_RISER
    rgb = np.asarray(__import__("PIL.Image", fromlist=["Image"]).open(REAL_PHOTO).convert("RGB"))
    f = RiserFinderDialog(rgb)
    f.resize(1000, 900)
    f.show()
    app.processEvents()
    assert not hasattr(f, "handle") and not hasattr(f, "redraw_btn") and not hasattr(f, "manual_btn")
    assert f.box_btn.text() == "Draw box" and not f.box_btn.isChecked() and not f.use_btn.isEnabled()
    # a drag a quarter of the way round the centre: the photo turns by 90° (no box)
    c = f.item.mapToScene(f.item.transformOriginPoint())
    r = 150.0

    def at(deg):
        return _vp(f.view, QtCore.QPointF(c.x() + r * np.cos(np.radians(deg)), c.y() + r * np.sin(np.radians(deg))))

    _mouse_drag(app, f.view, [at(a) for a in np.linspace(-90, 0, 10)])
    assert f.angle() == pytest.approx(90.0, abs=1.0) and f._box_item is None
    _mouse_drag(app, f.view, [at(-90), at(-70)], Qt.ShiftModifier)  # about +20°: in 15° steps
    assert f.angle() % 15 == pytest.approx(0.0, abs=1e-6) and f.angle() != pytest.approx(90.0, abs=1.0)
    f.spin.setValue(170.0)  # typed
    assert f.angle() == pytest.approx(170.0) and f.item.rotation() == pytest.approx(170.0)
    f.set_angle(190.0)  # brought into -180 .. 180
    assert f.angle() == pytest.approx(-170.0)
    # upright: the riser's top edge along x
    top = np.degrees(np.arctan2(*(REAL_RISER[1] - REAL_RISER[0])[::-1]))
    f.set_angle(-top)
    scene = [f.item.mapToScene(QtCore.QPointF(x, y)) for x, y in REAL_RISER]
    x0, y0 = min(p.x() for p in scene) - 6, min(p.y() for p in scene) - 6
    x1, y1 = max(p.x() for p in scene) + 6, max(p.y() for p in scene) + 6
    assert np.degrees(f.box_from_scene(x0, y0, x1, y1).angle) == pytest.approx(top, abs=0.05)  # set to 0.1°
    # Draw box: the drag draws a box, the corners are found and drawn, the drag turns the photo again
    f.box_btn.click()
    assert f.box_btn.isChecked() and f.view.drag_enabled
    _mouse_drag(app, f.view, [_vp(f.view, QtCore.QPointF(x0, y0)), _vp(f.view, QtCore.QPointF(x1, y1))])
    angle = f.angle()
    assert f._box_item is not None and f.corners is not None and len(f._marks) == 4
    assert np.linalg.norm(f.corners - REAL_RISER, axis=1).max() < 2.5  # the box went through screen pixels
    assert not f.box_btn.isChecked() and f.box_btn.text() == "Redraw box" and f.use_btn.isEnabled()
    assert f.result() != QtWidgets.QDialog.Accepted and "Use these corners" in f.status.text()
    # Redraw box: box and corners removed, the next drag draws a box
    f.box_btn.click()
    assert f.box_btn.isChecked() and f.corners is None and f._box_item is None and not f.use_btn.isEnabled()
    assert f.box_btn.text() == "Draw box" and f.angle() == angle
    _mouse_drag(app, f.view, [_vp(f.view, QtCore.QPointF(x0, y0)), _vp(f.view, QtCore.QPointF(x1, y1))])
    assert f.corners is not None
    f.set_angle(f.angle() + 1.0)  # turning again also removes the box
    assert f.corners is None and not f.use_btn.isEnabled() and f.box_btn.text() == "Draw box"
    f.set_angle(-top)
    f.box_btn.click()
    f.view.dragged.emit(x0, y0, x1, y1)
    f.use_btn.click()  # confirmed
    assert f.result() == QtWidgets.QDialog.Accepted and np.linalg.norm(f.corners - REAL_RISER, axis=1).max() < 2.0
    # a box with no riser: said, nothing to confirm
    g = RiserFinderDialog(np.full((200, 200, 3), 100, np.uint8))
    g.box_btn.click()
    g.view.dragged.emit(20.0, 20.0, 180.0, 180.0)
    assert g.corners is None and not g.use_btn.isEnabled() and "No riser found" in g.status.text()
    g.box_btn.click()
    g.view.dragged.emit(20.0, 20.0, 25.0, 25.0)
    assert "too small" in g.status.text()
    g.cancel_btn.click()
    assert g.result() == QtWidgets.QDialog.Rejected


def test_open_photo_finds_corners_then_correct_or_discard(app, monkeypatch):
    """Top view: after Open photo the finder opens; the corners found are placed (draggable); Discard -> by hand."""
    from test_riser_edges import REAL_RISER
    dlg = PhotoImportDialog(GATING_PLATE, 0.5)
    assert dlg.find_btn.isVisibleTo(dlg) and not dlg.discard_btn.isVisibleTo(dlg)
    opened = []

    def run(finder):
        opened.append(finder)
        finder.corners = REAL_RISER.copy()  # as found
        return True

    monkeypatch.setattr(dlg, "run_finder", run)
    monkeypatch.setattr(QtWidgets.QFileDialog, "getOpenFileName", lambda *a, **k: (str(REAL_PHOTO), ""))
    dlg.open_photo()
    assert len(opened) == 1 and dlg.auto_corners and dlg.reg.h is not None
    assert np.allclose(dlg.reg.corner_positions(), REAL_RISER)
    assert dlg.discard_btn.isVisibleTo(dlg) and "found from the riser edges" in dlg.instruction.text()
    # the user drags a corner: still the found corners, corrected
    dlg.reg.corners[0].setPos(REAL_RISER[0][0] + 2, REAL_RISER[0][1])
    assert dlg.auto_corners and dlg.reg.h is not None
    # discard: back to clicking by hand
    dlg.discard_btn.click()
    assert not dlg.auto_corners and dlg.reg.corners == [] and not dlg.discard_btn.isVisibleTo(dlg)
    assert "Click on the photo the point 1" in dlg.instruction.text()
    # closed without corners ("Click corners by hand"): nothing placed
    monkeypatch.setattr(dlg, "run_finder", lambda finder: False)
    assert not dlg.find_riser() and dlg.reg.corners == []
    # found again, then undo a corner: hand-clicked from then on
    monkeypatch.setattr(dlg, "run_finder", run)
    assert dlg.find_riser() and dlg.auto_corners
    dlg.reg.undo_corner()
    assert not dlg.auto_corners and not dlg.discard_btn.isVisibleTo(dlg)
    # a photo at an angle: no finder
    angle = PhotoImportDialog(GATING_PLATE, 0.5, top_view=False)
    assert not angle.find_btn.isVisibleTo(angle)
    monkeypatch.setattr(angle, "run_finder", run)
    assert angle.load_photo(str(REAL_PHOTO)) and not angle.find_riser()

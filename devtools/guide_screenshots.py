"""Take the screenshots of the user and staff guides (``QuickAlignment/docs/images/guide/`` and
``RealSampleCalibration/docs/images/guide/``, the ``ic_*`` ones).

Drives QuickAlignment and RealSampleCalibration off-screen. The user guide follows
one real example: the gating plate photo of the tests (substrate SampleA, device
D1 on the microscope photo), found, then turned to SRn 92 / SRz -24 as on the
beamtime, with the newest capillary configuration of ``configs/``;
RealSampleCalibration works on a temporary copy of the configurations, so nothing
is written to ``configs/``.

Nothing here is part of the program; run it by hand after a change of the
interface, then rebuild the PDFs (``devtools/build_guides.py``).

Usage:  python devtools/guide_screenshots.py
"""

from __future__ import annotations

import os
import json
import shutil
import sys
import tempfile
from io import BytesIO
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "src"))

import numpy as np  # noqa: E402
import matplotlib  # noqa: E402
from matplotlib.transforms import Bbox  # noqa: E402

# the schematic as drawn by the program on the beamline computers (Windows: 72 dpi figure text scale)
matplotlib.rcParams["figure.dpi"] = 90

from quickalignment.core.calibration import STAGE_TILT, CalibrationStore  # noqa: E402
from quickalignment.core.geometry import STANDARD_PLATE, SampleLayout  # noqa: E402
from quickalignment.core.session import Session  # noqa: E402
from quickalignment.core.stage import MotorPositions, StageModel  # noqa: E402
from quickalignment.ui._qt import QtCore, QtGui, QtWidgets  # noqa: E402

USER_OUT = HERE / "QuickAlignment" / "docs" / "images" / "guide"
STAFF_OUT = HERE / "RealSampleCalibration" / "docs" / "images" / "guide"
Qt = QtCore.Qt
BEAMTIME_CONFIG = "calibration_2026-10-24_235500_capillary.json"  # the user guide example (SampleA / D1, 2026-10-24)
CAV_CONFIG = "calibration_2026-11-14_173743_capillary.json"  # the Cav rotation test of the 2026-11-14 report


def settle(app, n: int = 5) -> None:
    for _ in range(n):
        app.processEvents()


def out_dir(name: str) -> Path:
    """RealSampleCalibration shots (ic_*) go with the staff guide, the others with the user guide."""
    return STAFF_OUT if name.startswith("ic_") else USER_OUT


def save(widget, name: str, app) -> None:
    settle(app)
    widget.grab().save(str(out_dir(name) / f"{name}.png"))
    print("wrote", name)


def hide_tmp_folder(win) -> None:
    """The screenshots run on a temporary copy of configs/: show the real folder name."""
    for label in win.findChildren(QtWidgets.QLabel):
        if str(win.store.folder) in label.text():
            label.setText(label.text().replace(str(win.store.folder), "QuickAlignment/configs"))


def top_view(stage, half: float = 6.0) -> QtGui.QImage:
    """The top view of the Stage tab schematic (left axes of its figure), zoomed on the analyzer focus (origin of
    the view, +/- `half` mm), with the analyzer focus and the beam spot named."""
    ax = stage.figure.axes[0]
    ax.set_xlim(-half, half)
    ax.set_ylim(-half * 0.75, half * 1.25)
    hit = stage.last_result.hit
    ax.annotate("analyzer focus", (0, 0), (-1.0, -2.2), color="#1f77b4", fontsize=9, ha="right",
                arrowprops=dict(arrowstyle="-", color="#1f77b4", lw=0.8))
    ax.annotate("beam spot on D1", (hit[0], hit[1]), (2.0, hit[1] + 2.5), color="#d62728", fontsize=9,
                arrowprops=dict(arrowstyle="-", color="#d62728", lw=0.8))
    for text in ax.texts:
        text.set_clip_on(True)
    fig = stage.figure
    fig.canvas.draw()
    box = Bbox.union([ax.bbox, ax.title.get_window_extent(fig.canvas.get_renderer())])
    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=2.2 * fig.dpi, bbox_inches=box.transformed(fig.dpi_scale_trans.inverted()),
                pad_inches=0.05)
    img = QtGui.QImage.fromData(buf.getvalue())
    stage.update_view()  # back to the normal view
    return img


def correct_sn_figure(kept: QtGui.QImage, corrected: QtGui.QImage) -> None:
    """Side by side: the top view with SN kept and with SN corrected, after the same rotation."""
    gap, head = 50, 70
    w, h = kept.width() + corrected.width() + gap, max(kept.height(), corrected.height()) + head
    out = QtGui.QImage(w, h, QtGui.QImage.Format_RGB32)
    out.fill(QtGui.QColor("white"))
    p = QtGui.QPainter(out)
    font = p.font()
    font.setPixelSize(36)
    font.setBold(True)
    p.setFont(font)
    for x, img, text, colour in ((0, kept, "SN kept: 2.0 mm from the analyzer focus", "#b00000"),
                                 (kept.width() + gap, corrected, "Correct SN: on the analyzer focus", "#207020")):
        p.setPen(QtGui.QColor(colour))
        p.drawText(QtCore.QRectF(x, 0, img.width(), head), Qt.AlignCenter, text)
        p.drawImage(x, head, img)
    p.end()
    out.save(str(USER_OUT / "correct_sn.png"))
    print("wrote correct_sn")


def grab_question(app, name: str):
    """QMessageBox.question replacement: shows the question, saves its screenshot as `name` and answers Yes."""
    def question(parent, title, text, buttons=None, default=None):
        box = QtWidgets.QMessageBox(QtWidgets.QMessageBox.Question, title, text,
                                    QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No, parent)
        box.show()
        save(box, name, app)
        box.close()
        return QtWidgets.QMessageBox.Yes
    return question


def refuse_warning(parent, title, text, *args, **kwargs):
    """A warning box would wait for a click: stop instead (the example must stay reachable)."""
    raise RuntimeError(f"{title}: {text}")


def quickalignment_shots(app, store: CalibrationStore) -> None:
    """One example all along: the gating plate of the tests (SampleA, device D1; capillary), samples from the
    photo, start positions, D1 found, then turned to SRn 92 / SRz -24 as on the beamtime (2026-10-24)."""
    from quickalignment.ui.main_window import MainWindow
    from quickalignment.core.geometry import GATING_PLATE
    from quickalignment.ui.photo_dialog import NAME, PhotoImportDialog
    from quickalignment.ui.plate_choice import PlateChoiceDialog

    QtWidgets.QMessageBox.warning = staticmethod(refuse_warning)
    dlg = PlateChoiceDialog("gating", optic="capillary")
    dlg.show()
    save(dlg, "setup_dialog", app)
    dlg.close()

    win = MainWindow(Session(SampleLayout(plate=GATING_PLATE, samples=[])), store=store, optic="capillary")
    win._on_record(record(store, BEAMTIME_CONFIG))  # the configuration of the beamtime of the example
    win.resize(1450, 860)
    win.show()
    editor = win.editor

    # samples from a photo: the gating plate photo of the tests, a box drawn on the substrate (draw box on the
    # plate model; colour detection is left to the assistant)
    sys.path.insert(0, str(HERE / "tests"))
    from test_photo_dialog import REAL_CORNERS, REAL_PHOTO

    photo = PhotoImportDialog(GATING_PLATE, 0.525)
    photo.resize(1400, 900)
    photo.show()
    photo.load_photo(str(REAL_PHOTO))
    photo.file_label.setText(REAL_PHOTO.name)
    photo.set_corners(REAL_CORNERS)
    photo.add_box(-1.85, -0.95, 5.5, 6.75)
    photo.table.item(0, NAME).setText("SampleA")
    photo.table.clearSelection()
    settle(app)
    photo.reg.photo_view.fit()
    photo.reg.plate_view.fit()
    photo.reg._show_cursor(1.71, 3.09)
    save(photo, "photo_dialog", app)

    # tab 2, devices from a second photo: the microscope photo of the substrate centre. Direction (orientation):
    # the channel axis, from the silver paint dot above the centre to the centre circle; matched points: the same two
    # features (black blob and round purple pad under the microscope); device D1 clicked on the flake of the channel
    # between them
    panel = photo.devices_panel
    photo.tabs.setCurrentIndex(1)
    panel.select_substrate("SampleA")
    device_photo = HERE / "tests" / "data" / "gating_device_photo.jpg"
    panel.load_photo(str(device_photo))
    panel.file_label.setText(device_photo.name)
    panel.set_lines([(1.51, 3.66), (1.73, 2.49)], [(235.5, 103.9), (279.1, 328.1)])
    panel.set_pairs([(1.51, 3.66), (1.73, 2.49)], [(235.5, 103.9), (279.1, 328.1)])
    panel.device_radio.setChecked(True)
    panel._on_right_click(275.0, 213.0)
    panel.devices[0].name = "D1"
    panel._fill_table()
    photo._on_devices_changed()
    settle(app)
    panel.right_view.fit()
    r7g = panel.devices[0]
    panel._show_cursor(r7g.u, r7g.v)
    save(photo, "photo_devices", app)
    editor.import_samples(photo.samples())
    photo.close()

    editor._select_rows(editor.dev_table, [0])
    editor._on_dev_table_selection()
    save(win, "samples_tab", app)

    # samples placed -> start positions in the Stage & Optics tab; D1 brought onto the beam at SRn 120, SRz 0
    win.resize(1450, 1000)
    win.go_to_stage()
    st = win.stage
    target = "SampleA/D1"
    st.target_combo.setCurrentText(target)
    st.motors.set_value(MotorPositions(st=0.0, sn=0.0, sz=40.0, srn=120, srz=0))
    st.bring_target_on_beam()
    m = st.motors.value()
    st.optic_pos.setValue(round(st.last_result.required_optic_position + 0.35, 2))
    st.update_view()
    save(win, "stage_tab", app)

    # D1 found a little off the listed position (the photo is good to 0.1-0.3 mm), on the beam and in focus:
    # Fine tunings by ZPS/CPS. The found position is where the beamtime configuration puts D1 (the device position it
    # was fitted with)
    W = GATING_PLATE.total_thickness + 0.525
    f_st, f_sz, f_sn = st.model().reference_motors(1.51, 2.82, W)
    st.motors.set_value(MotorPositions(st=round(f_st, 4), sn=round(f_sn, 4), sz=round(f_sz, 4), srn=120, srz=0))
    st.update_view()
    st.optic_pos.setValue(st.last_result.required_optic_position)
    st.update_view()
    question = QtWidgets.QMessageBox.question
    QtWidgets.QMessageBox.question = grab_question(app, "fine_tuning")
    st.bring_found_to_focal_plane()
    QtWidgets.QMessageBox.question = question
    st.update_view()
    # the focusing-optic box after it: H of the Target's sample, "H is exact" (off), Undo fine tuning enabled
    save(st.undo_fine_btn.parentWidget(), "fine_tuning_controls", app)

    # Rotate sample tab: to SRn 92, SRz -24 (the second rotation of the beamtime)
    win.resize(1450, 1000)
    win.tabs.setCurrentWidget(win.rotation)
    rp = win.rotation
    rp.copy_from_stage()
    rp.new_srn.setValue(92.0)
    rp.new_srz.setValue(-24.0)
    rp.compute()
    rp.correct_sn.setChecked(True)
    save(win, "rotate_tab", app)

    # the SN-kept solution (2.0 mm from the analyzer focus) and the corrected one sent to the Stage tab: D1 on
    # the beam again (the beamtime found it at ST -6.048, SZ 38.988 with SN kept); the corrected one is shown
    win.resize(1450, 1000)
    rp.correct_sn.setChecked(False)
    rp.send_to_stage()
    kept = top_view(st)
    rp.correct_sn.setChecked(True)
    rp.send_to_stage()
    st.target_combo.setCurrentText(target)
    st.bring_target_to_focus()
    win.tabs.setCurrentWidget(st)
    save(win, "rotate_found", app)
    correct_sn_figure(kept, top_view(st))

    quick_rotation_shots(app, store)

    win.open_calibration()
    win.cal_dialog.store = store
    hide_tmp_folder(win.cal_dialog)
    save(win.cal_dialog, "configuration_dialog", app)
    win.cal_dialog.close()
    win.close()


def record(store: CalibrationStore, name: str):
    """The configuration saved in the file `name` of configs/."""
    return next(r for r in store.records() if r.path.name == name)


def quick_rotation_shots(app, store: CalibrationStore) -> None:
    """Quick sample rotation tab, on the test of the 2026-11-14 capillary report (section 9): sample Cav on the
    gating plate found at SRn 120 / SRz 0 (ST -4.30, SZ 36.35, SN -0.05, CPS 61.38), turned to SRz -26.9 with SN
    corrected; on the SPEM map after the turn it was seen 23 um off in PIX (step 4)."""
    from quickalignment.ui.main_window import MainWindow
    from quickalignment.core.geometry import GATING_PLATE

    win = MainWindow(Session(SampleLayout(plate=GATING_PLATE, samples=[])), store=store, optic="capillary")
    win._on_record(record(store, CAV_CONFIG))
    win.resize(1450, 1400)
    win.show()
    q = win.quick_rotation
    win.tabs.setCurrentWidget(q)
    q.measured.set_value(MotorPositions(st=-4.30, sn=-0.05, sz=36.35, srn=120, srz=0))
    q.measured_optic.setValue(61.38)
    q.new_srn.setValue(120.0)
    q.new_srz.setValue(-26.9)
    q.compute()
    q.correct_sn.setChecked(True)
    q.piezo.pix.setValue(150.0 - 23.0)
    q.piezo.compute()
    save(win, "quick_rotation_tab", app)
    win.close()


def calibration_shots(app, store: CalibrationStore) -> None:
    from quickalignment.ui.real_sample_window import (
        T_FOUND, T_OPTIC, T_ST, T_SZ, RealSampleCalibrationWindow, ModeDialog,
    )
    from quickalignment.realsample.fit import on_beam

    dlg = ModeDialog(store)
    dlg.show()
    save(dlg, "ic_mode", app)
    dlg.close()

    base = store.latest("capillary")
    truth_cfg = base.config.__class__(**{**base.config.__dict__, "st0": base.config.st0 + 0.04,
                                         "sz0": base.config.sz0 - 0.03})
    truth = StageModel(truth_cfg, STANDARD_PLATE)
    uvw, focus = (1.2, -0.8, STANDARD_PLATE.total_thickness + 0.6), 60.1
    rng = np.random.default_rng(1)

    win = RealSampleCalibrationWindow(store, "full")
    win.resize(1500, 1000)
    win.show()
    win.ref_x.setValue(uvw[0])
    win.ref_y.setValue(uvw[1])
    win.ref_h.setValue(0.6)
    win.optic_type.setCurrentIndex(win.optic_type.findText("capillary", Qt.MatchFixedString))
    hide_tmp_folder(win)
    for row in range(win.table.rowCount()):
        srn, srz = float(win.table.item(row, 2).text()), float(win.table.item(row, 3).text())
        mm = truth.motors_for_target(*uvw, srn=srn, srz=srz)
        noise = rng.normal(0, 0.004, 3)
        for col, value, e in ((4, mm.st, noise[0]), (5, mm.sz, noise[1]), (6, mm.sn, noise[2])):
            win.table.item(row, col).setText(f"{value + e:.4f}")
        st_, sz_, optic = on_beam(truth, uvw, srn, srz, mm.sn, mm.pix, mm.piy, focus)
        win.table.item(row, 7).setText(f"{optic + rng.normal(0, 0.003):.4f}")
    win.compute()
    save(win, "ic_window", app)

    # first round of test points: some found, some entered
    for row in range(win.test_table.rowCount()):
        t = win.tests[row]
        st_, sz_, optic = on_beam(truth, uvw, t.srn, t.srz, t.sn, t.pix, t.piy, focus)
        if row % 2 == 0:
            win.test_table.item(row, T_FOUND).setCheckState(Qt.Checked)
        else:
            for col, value in ((T_ST, st_ + 0.012), (T_SZ, sz_ - 0.008), (T_OPTIC, optic)):
                win.test_table.item(row, col).setText(f"{value:.4f}")
    win.tabs.setCurrentIndex(1)
    save(win, "ic_tests", app)

    win.show_feature()
    win.feature_dialog.resize(1100, 700)
    save(win.feature_dialog, "ic_feature", app)
    win.feature_dialog.close()
    win.close()

    win = RealSampleCalibrationWindow(store, "optics")
    win.resize(1500, 1000)
    win.show()
    win.ref_x.setValue(uvw[0])
    win.ref_y.setValue(uvw[1])
    win.ref_h.setValue(0.6)
    win.optic_type.setCurrentIndex(win.optic_type.findText("capillary", Qt.MatchFixedString))
    hide_tmp_folder(win)
    save(win, "ic_optics", app)
    win.close()


def photo_mode_shots(app) -> None:
    """Samples from a photo: the question asked first, a top view showing two riser corners only (synthetic photo
    of the tests), and a photo at an angle (the gating plate photo: riser corners, then plate corners paired)."""
    from quickalignment.core.geometry import GATING_PLATE
    from quickalignment.alignment.photo import apply_homography, reference_points_3d
    from quickalignment.ui.photo_dialog import PhotoImportDialog
    from quickalignment.ui.plate_editor import top_view_question

    sys.path.insert(0, str(HERE / "tests"))
    from test_photo_dialog import REAL_CORNERS, REAL_PHOTO, _top_view_photo
    from PIL import Image as PILImage

    def read_rgb(path):
        return PILImage.open(path).convert("RGB")

    box, _, _ = top_view_question()
    box.show()
    save(box, "photo_question", app)
    box.close()

    # the corners found from a box around the riser: the gating photo turned upright, the box and the outline found
    from quickalignment.ui.riser_finder import RiserFinderDialog
    from test_riser_edges import REAL_RISER
    finder = RiserFinderDialog(np.asarray(read_rgb(REAL_PHOTO)))
    finder.resize(1100, 820)
    finder.show()
    top = np.degrees(np.arctan2(*(REAL_RISER[1] - REAL_RISER[0])[::-1]))
    finder.set_angle(-top)
    scene = np.array([[finder.item.mapToScene(QtCore.QPointF(x, y)).x(), finder.item.mapToScene(QtCore.QPointF(x, y)).y()]
                      for x, y in REAL_RISER])
    (x0, y0), (x1, y1) = scene.min(axis=0) - 8, scene.max(axis=0) + 8
    finder.accept = lambda: None  # keep the window open for the picture
    finder.view.dragged.emit(x0, y0, x1, y1)
    settle(app)
    finder.view.fit()
    save(finder, "photo_find_riser", app)
    finder.close()

    img, h = _top_view_photo()
    two = PhotoImportDialog(STANDARD_PLATE, 0.525)
    two.resize(1400, 760)
    two.show()
    two.set_photo(img)
    two.file_label.setText("top view, top part of the riser only")
    two.set_two_corners((0, 1))
    two.set_corners(apply_homography(h, [p for _, p in two.reg.ref_points]))
    settle(app)
    two.reg.photo_view.fit()
    two.reg.plate_view.fit()
    save(two, "photo_two_corners", app)
    two.close()

    angle = PhotoImportDialog(GATING_PLATE, 0.525, top_view=False)
    angle.resize(1400, 760)
    angle.show()
    angle.load_photo(str(REAL_PHOTO))
    angle.file_label.setText(REAL_PHOTO.name)
    angle.set_corners(REAL_CORNERS)
    others = [xyz for _, xyz in reference_points_3d(GATING_PLATE)[4:8]]
    angle.reg.set_pairs(list(zip(others, [(92, 203), (617, 333), (330, 68), (455, 80)])))
    settle(app)
    angle.reg.photo_view.fit()
    angle.reg.plate_view.fit()
    save(angle, "photo_angle", app)
    angle.close()


def main() -> int:
    USER_OUT.mkdir(parents=True, exist_ok=True)
    STAFF_OUT.mkdir(parents=True, exist_ok=True)
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication(sys.argv)
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp) / "configs"
        shutil.copytree(HERE / "configs", folder)
        for old in (HERE / "tests" / "data" / "old_configs").glob("calibration_*.json"):
            shutil.copy(old, folder)          # the example's configurations, retired from configs/
        # the examples are beamtimes of 2026-10-24 ... 11-15, before the plate tilt was measured (2026-11-27): the
        # configurations that record a tilt are left out, so the windows show the numbers the guides quote
        for path in folder.glob("calibration_*.json"):
            if any(k in (json.loads(path.read_text(encoding="utf-8")).get("stage_config") or {}) for k in STAGE_TILT):
                path.unlink()
        store = CalibrationStore(folder)
        quickalignment_shots(app, store)
        photo_mode_shots(app)
        calibration_shots(app, store)
    return 0


if __name__ == "__main__":
    sys.exit(main())

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
qt = pytest.importorskip("quickalignment.ui._qt")
from dataclasses import replace  # noqa: E402

from quickalignment.core.geometry import Device, Sample, SampleLayout  # noqa: E402
from quickalignment.core.session import Session  # noqa: E402
from quickalignment.core.stage import MotorPositions  # noqa: E402
from quickalignment.ui.main_window import MainWindow  # noqa: E402

QtCore, QtGui, QtWidgets = qt.QtCore, qt.QtGui, qt.QtWidgets

Qt = QtCore.Qt


@pytest.fixture
def window(monkeypatch, tmp_path):
    import quickalignment.ui.main_window as app_module
    from quickalignment.core.calibration import CalibrationStore
    from quickalignment.core.geometry import STANDARD_PLATE

    monkeypatch.setattr(app_module, "ask_plate", lambda *a, **k: STANDARD_PLATE)
    monkeypatch.setattr(app_module, "ask_setup", lambda *a, **k: (STANDARD_PLATE, "zone plate + OSA"))
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    win = MainWindow(store=CalibrationStore(tmp_path / "configs"))
    win.show()
    app.processEvents()
    yield win
    win.close()


def to_view(win, u, v):
    return win.editor.view.mapFromScene(QtCore.QPointF(u, -v))


def send(widget, kind, pos, button, buttons):
    # QGraphicsScene hit-tests with the screen position, so it must be consistent
    local = QtCore.QPointF(pos)
    screen = QtCore.QPointF(widget.mapToGlobal(pos))
    event = QtGui.QMouseEvent(kind, local, local, screen, button, buttons, Qt.NoModifier)
    QtWidgets.QApplication.sendEvent(widget, event)


def drag(widget, p0, p1):
    send(widget, QtCore.QEvent.MouseButtonPress, p0, Qt.LeftButton, Qt.LeftButton)
    for t in (0.25, 0.5, 0.75, 1.0):
        p = QtCore.QPoint(int(p0.x() + (p1.x() - p0.x()) * t), int(p0.y() + (p1.y() - p0.y()) * t))
        send(widget, QtCore.QEvent.MouseMove, p, Qt.NoButton, Qt.LeftButton)
    send(widget, QtCore.QEvent.MouseButtonRelease, p1, Qt.LeftButton, Qt.NoButton)


def test_draw_move_resize_and_edit(window):
    ed = window.editor
    vp = ed.view.viewport()
    drag(vp, to_view(window, -4, 4), to_view(window, -1, 2))
    assert len(ed.layout_model.samples) == 1
    s = ed.layout_model.samples[0]
    assert abs(s.length - 3) < 0.15 and abs(s.width - 2) < 0.15
    assert abs(s.u + 2.5) < 0.15 and abs(s.v - 3) < 0.15

    # move by dragging the middle
    drag(vp, to_view(window, s.u, s.v), to_view(window, s.u + 4, s.v - 5))
    assert abs(s.u - 1.5) < 0.15 and abs(s.v + 2) < 0.15
    assert abs(s.length - 3) < 0.15

    # resize from the right edge
    right = s.u + s.length / 2
    drag(vp, to_view(window, right, s.v), to_view(window, right + 1, s.v))
    assert abs(s.length - 4) < 0.15

    # table edit updates the model and the item
    ed.table.item(0, 6).setText("1.25")
    ed.table.item(0, 2).setText("0")
    assert s.height == 1.25 and s.u == 0
    assert ed.items[id(s)].pos().x() == 0
    assert ed.table.item(0, 7).text() == "ok"
    assert ed.default_height() == 0.525  # Si wafer substrate

    # second, overlapping sample is flagged
    ed.add_sample(Sample("X", u=0, v=s.v, length=1, width=1))
    assert "overlaps X" in ed.table.item(0, 7).text()

    ed.view.setFocus()
    ed.scene.clearSelection()
    ed.items[id(s)].setSelected(True)
    ed.delete_selected()
    assert [x.name for x in ed.layout_model.samples] == ["X"]


def test_replace_layout_with_selection(window, tmp_path):
    ed = window.editor
    ed.add_sample(Sample("A", u=-2, v=0, length=1, width=1))  # selected after add
    path = tmp_path / "layout.json"
    ed.layout_model.save(path)
    ed.set_layout(SampleLayout.load(path))
    assert [s.name for s in ed.layout_model.samples] == ["A"]
    window.new_session()
    assert ed.layout_model.samples == [] and ed.table.rowCount() == 0


def test_devices_follow_substrate_and_edges(window):
    ed = window.editor
    s = ed.add_sample(Sample("Sub", u=0, v=0, length=6, width=4, height=0.3))
    d = ed.add_device(s, Device("D1", "right", 1.0, "top", 0.5))
    assert d.position(s) == (2.0, 1.5)
    assert ed.table.item(0, 1).text() == "substrate (1)"
    # plate coordinates of the device centre
    assert ed.dev_table.item(0, 6).text() == "2.000" and ed.dev_table.item(0, 7).text() == "1.500"

    # moving the substrate in the table moves the device with it
    ed.table.item(0, 2).setText("1.0")
    assert d.position(s) == (3.0, 1.5)
    assert ed.device_items[id(d)].pos().x() == pytest.approx(3.0)

    # switching the reference edge keeps the device in place
    ed.dev_table.cellWidget(0, 2).setCurrentText("left")
    assert d.x_edge == "left" and d.dx == pytest.approx(5.0)
    assert d.position(s) == pytest.approx((3.0, 1.5))

    # typing a distance moves it
    ed.dev_table.item(0, 5).setText("1.0")
    assert d.position(s) == pytest.approx((3.0, 1.0))
    ed.dev_table.item(0, 3).setText("9")
    assert ed.dev_table.item(0, 8).text() == "outside substrate"

    # dragging the marker updates the distances
    vp = ed.view.viewport()
    ed.dev_table.item(0, 3).setText("2")
    u, v = d.position(s)
    drag(vp, to_view(window, u, v), to_view(window, u + 1, v - 0.5))
    assert d.dx == pytest.approx(3.0, abs=0.15) and d.dy == pytest.approx(1.5, abs=0.15)
    assert s.u == 1.0  # the substrate did not move

    # the two delete buttons: "devices" leaves a selected substrate, "samples" leaves a selected device
    ed.scene.clearSelection()
    ed.items[id(s)].setSelected(True)
    ed.delete_selected_devices()
    assert s in ed.layout_model.samples and ed.dev_table.rowCount() == 1
    ed.scene.clearSelection()
    ed.device_items[id(d)].setSelected(True)
    ed.delete_selected_samples()
    assert s in ed.layout_model.samples and ed.dev_table.rowCount() == 1
    # deleting the substrate removes its devices
    ed.scene.clearSelection()
    ed.items[id(s)].setSelected(True)
    ed.delete_selected_samples()
    assert ed.dev_table.rowCount() == 0 and not ed.device_items


def test_stage_panel_bring_to_focus_and_optics(window, monkeypatch):
    ed, st = window.editor, window.stage
    s = ed.add_sample(Sample("Sub", u=2, v=-1, length=4, width=4, height=0.5))
    ed.add_device(s, Device("D1", "left", 1.0, "bottom", 1.0, 0.5, 0.5))
    st.refresh_targets()
    st.target_combo.setCurrentText("Sub/D1")
    st.motors.boxes["srz"].setValue(-5)
    st.bring_target_to_focus()
    res = st.last_result
    assert res.target == "Sub/D1"
    assert abs(res.hit[1]) < 1e-3 and abs(res.delta) < 1e-3
    assert "in focus on Sub/D1" in st.result_label.text()
    sn = st.motors.boxes["sn"].value()
    assert sn == pytest.approx(0.5, abs=0.2)  # SN = SN_f + H

    # optic position comes from the configuration; results are absolute positions
    st.optic_pos.setValue(3.0)
    st.update_view()
    assert st.last_result.required_optic_position == pytest.approx(0.0, abs=1e-3)
    assert "Optic position for focus on Sub/D1: " in st.result_label.text()
    assert "(entered: 3.0000)" in st.result_label.text()
    st.optic_pos.setValue(st.last_result.required_optic_position)
    st.motors.boxes["sn"].setValue(sn + 1.0)
    st.update_view()
    assert st.last_result.delta > 1.0
    assert st.last_result.required_optic_position == pytest.approx(st.last_result.hit[1], abs=1e-6)

    # measured optics reference: optic position follows with the chosen sign
    from dataclasses import replace

    from quickalignment.core.calibration import CalibrationRecord
    from quickalignment.core.stage import OpticsCalibration

    cal = OpticsCalibration(enabled=True, motors=st.motors.value(), surface_w=5.5, optic_position=10.0, optic_sign=-1)
    window._on_record(replace(CalibrationRecord(), optics=cal))
    assert st.optic_pos.value() == 10.0  # loaded from the configuration
    st.motors.boxes["sn"].setValue(sn)
    st.update_view()
    res = st.last_result
    assert res.delta < 0 and res.required_optic_position == pytest.approx(10.0 - res.delta, abs=1e-3)

    # the sample is found in focus 0.2 mm downstream of the analyzer focus (optic position from the configuration's
    # optics reference, sign -1): SN (ST compensating) brings it onto the analyzer focal plane, the optic follows
    model = st.model()
    found = st.motors.value()
    found_optic = cal.position_for_focus(model, 0.2)
    y = cal.focus_for_position(model, found_optic)
    assert y == pytest.approx(0.2)
    st.optic_pos.setValue(found_optic)
    warnings = []
    monkeypatch.setattr(QtWidgets.QMessageBox, "warning", lambda *a, **k: warnings.append(a[2]))
    result = st.bring_found_to_focal_plane()
    assert not warnings and result is not None
    new, optic = result
    # (the spin boxes hold 4 decimals)
    assert new.sn - found.sn == pytest.approx(-y / 2 ** 0.5, abs=1e-4)
    assert new.st - found.st == pytest.approx(y / 2 ** 0.5, abs=1e-4)
    assert (new.sz, new.srn, new.srz) == (found.sz, found.srn, found.srz)
    assert optic == pytest.approx(cal.position_for_focus(model, 0.0))
    assert st.optic_pos.value() == pytest.approx(optic, abs=1e-4)
    assert st.motors.value().sn == pytest.approx(new.sn, abs=1e-4)
    assert cal.focus_for_position(model, optic) == pytest.approx(0.0, abs=1e-9)
    assert "analyzer focal plane" in st.goto_label.text()


def test_close_asks_nothing_and_writes_no_configuration(window, monkeypatch):
    asked = []
    monkeypatch.setattr(QtWidgets.QMessageBox, "question", lambda *a, **k: asked.append(a) or QtWidgets.QMessageBox.Yes)
    window.close()
    assert not window.isVisible() and not asked
    assert not window.store.folder.exists() or not any(window.store.folder.iterdir())


def test_session_roundtrip(window, tmp_path):
    ed, st = window.editor, window.stage
    s = ed.add_sample(Sample("Sub", u=1, v=1, length=3, width=3))
    ed.add_device(s, Device("D9", "right", 0.5, "top", 0.7))
    st.motors.boxes["srn"].setValue(131)
    path = tmp_path / "session.json"
    window.session().save(path)
    window.new_session()
    assert ed.layout_model.samples == []
    window.set_session(Session.load(path))
    assert ed.layout_model.samples[0].devices[0].name == "D9"
    assert st.motors.value().srn == 131


def test_stage_panel_on_beam_keeps_sn_then_corrects(window):
    ed, st = window.editor, window.stage
    ed.add_sample(Sample("A", u=1.0, v=2.0, length=2, width=2, height=0.4))
    st.refresh_targets()
    st.target_combo.setCurrentText("A")
    st.motors.boxes["sn"].setValue(0.6)  # 0.2 mm behind the focal plane for this sample
    new = st.bring_target_on_beam()
    m = st.motors.value()
    assert m.sn == pytest.approx(0.6) and (m.st, m.sz) == pytest.approx((-1.2, 38.0), abs=1e-4)
    assert new is not None and st.last_result.target == "A"
    assert st.last_result.hit[1] == pytest.approx(0.2 * 2 ** 0.5, abs=1e-6)  # on the beam, downstream
    text = st.goto_label.text()
    assert "283 µm downstream" in text and "ΔSN = -0.2000" in text and "Correct SN?" in text
    assert not st.goto_label.isHidden()

    # close enough: no correction proposed
    st.motors.boxes["sn"].setValue(0.42)
    assert st.goto_label.isHidden()  # stale once a position is edited
    st.bring_target_on_beam()
    assert "no SN correction needed" in st.goto_label.text()

    # second step: SN, ST, SZ on the analyzer focus
    st.bring_target_to_focus()
    m = st.motors.value()
    assert (m.st, m.sz, m.sn) == pytest.approx((-1.0, 38.0, 0.4), abs=1e-4)
    assert "on the analyzer focus" in st.goto_label.text() and "ΔSN = -0.0200" in st.goto_label.text()


def test_stage_results_use_absolute_coordinates(window):
    ed, st = window.editor, window.stage
    ed.add_sample(Sample("A", u=1.0, v=2.0, length=2, width=2, height=0.4))
    st.refresh_targets()
    st.target_combo.setCurrentText("A")
    st.bring_target_to_focus()
    m = st.motors.value()
    # ST = ST0 - x, SZ = SZ0 - y, SN = SN_f + H
    assert (m.st, m.sz, m.sn) == pytest.approx((-1.0, 38.0, 0.4), abs=1e-4)
    assert "ST = -1.000, SZ = 38.000, SN = 0.400" in st.result_label.text()


def test_gating_plate(window):
    from quickalignment.core.geometry import GATING_PLATE

    window.set_session(Session(layout=SampleLayout(plate=GATING_PLATE)))
    ed, st = window.editor, window.stage
    assert "Gating" in window.plate_label.text()
    ok = ed.add_sample(Sample("ok", u=0, v=2, length=3, width=3))
    low = ed.add_sample(Sample("low", u=0, v=-4, length=2, width=2))
    assert ed.layout_model.warnings(ok) == []
    assert "outside sample area" in ed.layout_model.warnings(low)
    # beam on the contact block
    m = st.model().motors_for_target(-4.0, -7.0, GATING_PLATE.contact_block_top, srn=120, srz=0)
    st.motors.set_value(m)
    st.update_view()
    assert st.last_result.target == "contact block"


def test_change_plate_keeps_samples(window):
    from quickalignment.core.geometry import GATING_PLATE
    import quickalignment.ui.main_window as app_module

    window.editor.add_sample(Sample("A", u=0, v=-5, length=2, width=2))
    app_module.ask_plate = lambda *a, **k: GATING_PLATE
    window.change_plate()
    assert window.editor.layout_model.plate.key == "gating"
    assert [s.name for s in window.editor.layout_model.samples] == ["A"]
    assert window.editor.table.item(0, 7).text() == "outside sample area"


def test_configuration_dialog_is_read_only(window):
    from datetime import datetime

    from quickalignment.core.calibration import CalibrationRecord
    from quickalignment.core.stage import StageConfig

    st, dlg = window.stage, window.cal_dialog
    old = window.store.save(CalibrationRecord(comment="old", config=StageConfig(st0=0.1)), now=datetime(2026, 1, 1))
    new = window.store.save(CalibrationRecord(comment="new", config=StageConfig(st0=0.2)), now=datetime(2026, 2, 1))
    window.open_calibration()
    assert dlg.isVisible() and "RealSampleCalibration" in dlg.findChildren(QtWidgets.QLabel)[-2].text()
    # the constants cannot be edited in QuickAlignment: the only input fields are the motor limits
    limit_boxes = {b for pair in dlg.limit_boxes.values() for b in pair}
    assert set(dlg.findChildren(QtWidgets.QDoubleSpinBox)) == limit_boxes
    assert all(e.parent() in limit_boxes for e in dlg.findChildren(QtWidgets.QLineEdit))
    assert [r.comment for r in dlg._records] == ["new", "old"]
    dlg.history.setCurrentIndex(1)
    dlg.use_selected()  # an older configuration for this session
    assert st.record.path == old.path and st.config().st0 == 0.1
    assert old.created in window.cal_label.text() and "0.1000" in dlg.constants.text()
    assert len(window.store.records()) == 2 and new.path.exists()


def test_real_sample_calibration_window(tmp_path):
    from quickalignment.core.calibration import CalibrationStore
    from quickalignment.core.geometry import STANDARD_PLATE
    from quickalignment.realsample.fit import on_beam
    from quickalignment.core.stage import StageConfig, StageModel
    from quickalignment.ui.real_sample_window import T_FOUND, T_OPTIC, T_ST, T_SZ, RealSampleCalibrationWindow

    QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    store = CalibrationStore(tmp_path / "configs")
    win = RealSampleCalibrationWindow(store)
    assert win.table.rowCount() == 5 and win.test_table.rowCount() == 0
    assert not hasattr(win, "optic_dir") and not hasattr(win, "fit_mode") and not hasattr(win, "base_combo")

    # empty table: incomplete sets are reported, nothing to save
    win.compute()
    assert "Incomplete" in win.result_label.text() and not win.save_btn.isEnabled()

    truth = StageModel(StageConfig(st0=0.2, sz0=40.3, sn_f=-0.1, srn_axis_u=0.5, srz_offset_n=-0.3), STANDARD_PLATE)
    uvw, focus = (1.0, -0.5, 5.3), 4.2
    win.ref_x.setValue(1.0)
    win.ref_y.setValue(-0.5)
    win.ref_h.setValue(0.3)
    for row in range(5):
        srn, srz = float(win.table.item(row, 2).text()), float(win.table.item(row, 3).text())
        m = truth.motors_for_target(*uvw, srn=srn, srz=srz)
        for col, value in ((4, m.st), (5, m.sz), (6, m.sn)):
            win.table.item(row, col).setText(f"{value:.6f}")
    win.table.item(0, 7).setText("4.2")

    # only 2 sets ticked -> not enough data
    for row in range(2, 5):
        win.table.item(row, 0).setCheckState(Qt.Unchecked)
    win.compute()
    assert "Not enough data" in win.result_label.text()

    # sets 1-3, with a mistake in set 3: compute -> first round of test points
    win.table.item(2, 0).setCheckState(Qt.Checked)
    win.table.item(2, 4).setText(f"{float(win.table.item(2, 4).text()) + 0.3:.6f}")
    win.optic_type.setCurrentIndex(1)  # capillary
    win.compute()
    assert win.save_btn.isEnabled() and win.correct_btn.isEnabled()
    assert "Optic at analyzer focus" in win.result_label.text() and "newest configuration" in win.result_label.text()
    n = win.test_table.rowCount()
    assert n == 6 and all(t.round == 1 and not t.answered for t in win.tests)

    def answer_round():
        """Staff go to every open test point: Found, or the real ST, SZ, optic."""
        found = 0
        for row in range(win.test_table.rowCount()):
            t = win.tests[row]
            if t.answered:
                continue
            st, sz, optic = on_beam(truth, uvw, t.srn, t.srz, t.sn, t.pix, t.piy, focus)
            if max(abs(st - t.pred_st), abs(sz - t.pred_sz), abs(optic - t.pred_optic)) <= 0.05:
                win.test_table.item(row, T_FOUND).setCheckState(Qt.Checked)
                found += 1
            else:
                for col, value in ((T_ST, st), (T_SZ, sz), (T_OPTIC, optic)):
                    win.test_table.item(row, col).setText(f"{value:.6f}")
        return found

    # editing the angles of an open test point predicts it again
    old = win.tests[0].pred_st
    win.test_table.item(0, 2).setText("155")
    assert win.tests[0].srn == 155 and win.tests[0].pred_st != old

    assert answer_round() < n
    win.correct_btn.click()  # round 1 answers added to the fit, round 2 predicted
    assert win.result.tests and win.test_table.rowCount() == 2 * n
    assert "round 1:" in win.test_status.text()
    # answered rows of round 1 are read-only now
    assert not (win.test_table.item(0, T_ST).flags() & Qt.ItemIsEditable)
    assert "Residuals of the test points" in win.result_label.text()

    # the outlier set is unticked, staff iterate until all test points are found
    win.table.item(2, 0).setCheckState(Qt.Unchecked)
    for _ in range(3):
        answer_round()
        win.compute()
        if "All test points of round" in win.test_status.text():
            break
    assert "All test points of round" in win.test_status.text()
    # found = within 0.05 mm, only the measured test points are fitted
    assert win.result.config.st0 == pytest.approx(0.2, abs=0.01)
    assert win.result.config.srz_offset_n == pytest.approx(-0.3, abs=0.05)

    # front / side view of the entered feature, with the expected positions of the sets
    win.show_feature()
    assert win.feature_dialog.isVisible() and "Expected positions" in win.feature_dialog.info.text()
    assert len(win.feature_dialog.figure.axes) == 2
    win.ref_x.setValue(8.0)  # off the riser: flagged
    assert "outside the sample area" in win.feature_dialog.info.text()
    win.ref_x.setValue(1.0)
    win.feature_dialog.close()

    answer_round()  # the last round only checks: kept in the record
    win.save()
    rec = store.latest("capillary")
    assert rec.path.name.endswith("_capillary.json") and rec.optics.optic_type == "capillary"
    assert rec.optics.enabled and rec.optics.optic_sign == 1
    assert rec.config.srn_axis_u == pytest.approx(0.5, abs=0.05)
    assert rec.check["test_rounds"] >= 2 and len(rec.check["test_points"]) > rec.check["test_points_fitted"]
    assert "Saved" in win.result_label.text()
    assert not store.latest("zone plate + OSA").optics.enabled

    # the main program puts the optic in focus where the staff found it
    from quickalignment.realsample.fit import optic_focus_of
    assert optic_focus_of(rec, STANDARD_PLATE) == pytest.approx(focus, abs=0.01)
    win.close()


def test_main_window_loads_real_sample_calibration(monkeypatch, tmp_path):
    """A configuration written by RealSampleCalibration is the one QuickAlignment starts with, for its optic."""
    import quickalignment.ui.main_window as app_module
    from quickalignment.core.calibration import CalibrationStore
    from quickalignment.core.geometry import STANDARD_PLATE
    from quickalignment.realsample.fit import fit_real_sample_calibration, real_sample_record, protocol_sets
    from quickalignment.core.stage import StageConfig, StageModel

    truth = StageModel(StageConfig(st0=0.2, sz0=40.3, sn_f=-0.1, srn_axis_u=0.5, srz_offset_n=-0.3), STANDARD_PLATE)
    sets = protocol_sets()[:3]
    for s in sets:
        m = truth.motors_for_target(0.0, 0.0, 5.0, srn=s.srn, srz=s.srz)
        s.st, s.sz, s.sn, s.optic = m.st, m.sz, m.sn, 7.5
    res = fit_real_sample_calibration(sets, STANDARD_PLATE, (0.0, 0.0, 5.0))
    store = CalibrationStore(tmp_path / "configs")
    saved = store.save(real_sample_record(res, STANDARD_PLATE, (0.0, 0.0, 5.0), optic_type="capillary"))

    monkeypatch.setattr(app_module, "ask_setup", lambda *a, **k: (STANDARD_PLATE, "capillary"))
    QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    win = MainWindow(store=store, optic="capillary")
    st = win.stage
    assert st.record.path == saved.path and st.optic_type.currentText() == "capillary"
    assert st.optic_pos.value() == pytest.approx(7.5)
    assert st.config().sz0 == pytest.approx(40.3, abs=1e-6)
    win.close()


def test_rotation_tab(window):
    win = window
    win.editor.set_layout(win.editor.layout_model.__class__(samples=[Sample("WSe2", length=6, width=6, height=0.2)]))
    panel = win.rotation
    st = win.stage
    st.record = replace(st.record, config=replace(st.record.config, srn_axis_u=1.2, srn_axis_v=-1.0, srz_offset_n=10.0))
    # a point of the sample on the analyzer focus, piezo off centre
    panel.measured.set_value(st.model().motors_for_target(0.3, -0.2, 5.2, srn=120, srz=0, pix=100, piy=200))
    panel.measured_optic.setValue(-5.5)
    assert panel.optic_label.text() == "Zone plate position"

    # SRn only: the surface plane stays, the point stays on the analyzer focus
    panel.new_srn.setValue(150.0)
    panel.compute()
    r = panel.result
    assert r.target == "WSe2" and (r.new.pix, r.new.piy) == (150, 150)
    assert r.new.sn == pytest.approx(r.measured.sn) and r.focus_distance < 1e-6
    assert "no SN correction needed" in panel.focus_label.text()
    assert not panel.correct_sn.isChecked()

    # SRz with the axis ~10 mm behind the surface: with SN kept the point leaves the analyzer focus
    panel.new_srz.setValue(5.0)
    panel.compute()
    r = panel.result
    assert r.new.sn == pytest.approx(r.measured.sn) and r.focus_distance > 0.05
    assert "correct SN?" in panel.focus_label.text()
    assert f"ΔSN ≈ {-r.beam_offset / 2 ** 0.5:+.4f} mm" in panel.focus_label.text()
    assert abs(r.beam_offset) == pytest.approx(r.focus_distance)
    panel.send_to_stage()
    assert st.motors.value().st == pytest.approx(r.new.st, abs=1e-4) and st.motors.value().sn == pytest.approx(r.new.sn)
    assert st.optic_pos.value() == pytest.approx(r.optic_new, abs=1e-4)

    # corrected: SN, ST, SZ put the point on the analyzer focus, the optic focuses there (as when measured)
    panel.correct_sn.setChecked(True)
    c = panel.corrected
    assert c.focus_distance < 1e-6 and abs(c.new.sn - r.measured.sn) > 1e-3
    assert c.optic_new == pytest.approx(-5.5)
    assert "on the analyzer focus" in panel.corrected_label.text()
    panel.send_to_stage()
    assert st.motors.value().sn == pytest.approx(c.new.sn, abs=1e-4)
    panel.compute()  # a new computation starts again with SN kept
    assert not panel.correct_sn.isChecked() and panel.chosen() is panel.result

    # 4. found there with the piezo off centre: ST / SZ / SN and the optic that show it with the piezo centred
    r = panel.result
    box = panel.piezo
    assert box.pix.value() == 150 and box.optic.value() == pytest.approx(r.optic_new, abs=1e-4)
    box.pix.setValue(170.0)
    box.piy.setValue(140.0)
    box.compute()
    p = box.result
    assert (p.found.st, p.found.sz, p.found.srz) == (r.new.st, r.new.sz, r.new.srz) and p.found.pix == 170
    assert (p.new.pix, p.new.piy) == (150, 150) and p.new.sn == pytest.approx(r.new.sn)
    assert "found" in box.label.text()
    box.send()
    assert st.motors.value().st == pytest.approx(p.new.st, abs=1e-4) and st.motors.value().pix == 150
    assert st.optic_pos.value() == pytest.approx(p.optic_new, abs=1e-4)
    panel.compute()  # a new position: the piezo entries start again at the centre
    assert box.result is None and box.pix.value() == 150


def test_rotation_tab_braid_warning_and_pull_back(window):
    """Beyond SRz ±15 step 3 reminds of the copper braid and unfolds step 5, which pulls the sample found in focus
    back onto the analyzer focus by the optic position (ST / SN along the beam; SZ, angles, piezo unchanged)."""
    win, st = window, window.stage
    win.editor.set_layout(win.editor.layout_model.__class__(samples=[Sample("WSe2", length=6, width=6, height=0.2)]))
    panel = win.rotation
    box = panel.pull_back
    assert not box.header.isChecked() and box.body.isHidden()  # folded away: the steps above look as before
    assert box.header.text().startswith("5. ") and box.header.text().endswith("zone plate position")
    panel.measured.set_value(st.model().motors_for_target(0.3, -0.2, 5.2, srn=120, srz=0))
    # in focus on the analyzer focus, as the configuration's optics reference says
    panel.measured_optic.setValue(st.calibration().position_for_focus(st.model(), 0.0))
    panel.new_srz.setValue(-10.0)
    panel.compute()
    assert "copper braid" not in panel.focus_label.text() and box.body.isHidden()
    panel.new_srz.setValue(-20.0)
    panel.compute()
    assert "copper braid" in panel.focus_label.text() and "step 5" in panel.focus_label.text()
    assert box.header.isChecked() and not box.body.isHidden()

    r = panel.result
    box.copy_from_new()
    assert box.found.value().srz == -20.0 and box.optic.value() == pytest.approx(r.optic_new, abs=1e-4)
    box.optic.setValue(r.optic_new + 0.1)  # found in focus 0.1 mm off what the readings say
    box.compute()
    p = box.result
    assert abs(p.beam_offset) > 0.05 and "µm" in box.label.text() and "copper braid" in box.label.text()
    assert (p.new.sz, p.new.srz) == (p.found.sz, -20.0) and p.new.sn != pytest.approx(p.found.sn)
    box.send()
    assert st.motors.value().sn == pytest.approx(p.new.sn, abs=1e-4)
    assert st.optic_pos.value() == pytest.approx(p.optic_new, abs=1e-4)
    # in focus where the readings say: no warning about the readings
    box.copy_from_new()
    box.compute()
    assert "copper braid" not in box.label.text()


def test_quick_sample_rotation_tab(window):
    """Earlier steps skipped: a sample found on the beam in focus, nothing placed. The optic position (working
    distance kept) gives where it is on the plate and its height, the rotation is about it; other tabs untouched."""
    from quickalignment.core.stage import slide_to_sn
    win, panel, st = window, window.quick_rotation, window.stage
    tabs = [win.tabs.tabText(i) for i in range(win.tabs.count())]
    assert tabs[-2:] == ["Rotate sample", "Quick sample rotation (without pre-setup)"]
    assert "working distance" in panel.about.text() and "configuration in use" in panel.about.text()
    st.record = replace(st.record, config=replace(st.record.config, srn_axis_u=1.2, srn_axis_v=-1.0, srz_offset_n=3.0))
    # a sample elsewhere in the Samples tab and a "Found here" plate offset: not used here
    layout = win.editor.layout_model.__class__(samples=[Sample("Mine", u=-4, v=4, length=1, width=1, height=0.525)])
    layout.plate_offset_v = 0.4
    win.editor.set_layout(layout)
    model, cal = panel.model(), st.calibration()
    assert model.config.sz0 != pytest.approx(st.model().config.sz0)  # no plate offset in this tab
    point = (1.2, -2.5, model.plate.total_thickness + 0.31)
    m = model.motors_for_target(*point, srn=120, srz=0, pix=120, piy=170)
    m = slide_to_sn(m, m.sn + 0.15)  # SN not on the analyzer focus: the optic refocused
    panel.measured.set_value(m)
    panel.measured_optic.setValue(cal.position_for_focus(model, model.beam_position(m, *point)))
    panel.new_srn.setValue(140.0)
    panel.compute()
    assert panel.located == pytest.approx(point, abs=1e-4)  # inputs rounded to 0.1 µm
    assert panel.result.uvw == pytest.approx(point, abs=1e-4)
    assert "x = 1.200 mm, y = -2.500 mm" in panel.locate_label.text() and "H = 0.310 mm" in panel.locate_label.text()
    expected = model.motors_for_target(*point, srn=140.0, srz=0)
    c = panel.corrected
    assert [c.new.st, c.new.sz, c.new.sn] == pytest.approx([expected.st, expected.sz, expected.sn], abs=1e-3)
    assert panel.result.new.sn == pytest.approx(m.sn, abs=1e-4)  # SN kept by default
    s = win.editor.layout_model.samples[0]
    assert (s.u, s.v, s.height) == (-4, 4, 0.525) and win.editor.layout_model.plate_offset_v == 0.4  # untouched
    # 4. found at the new position with the piezo off centre: corrected, nothing sent to the Stage tab
    box, r, before = panel.piezo, panel.result, st.motors.value()
    assert box.send_button.isHidden()
    box.pix.setValue(135.0)
    box.piy.setValue(225.0)
    box.compute()
    p = box.result
    assert (p.found.st, p.found.sz, p.found.pix, p.found.piy) == (r.new.st, r.new.sz, 135, 225)
    assert (p.new.pix, p.new.piy) == (150, 150) and p.new.sn == pytest.approx(r.new.sn)
    assert box.send_button.isHidden() and st.motors.value() == before
    # an optic position far off: not on the plate, reported, no result
    panel.measured_optic.setValue(panel.measured_optic.value() + 500.0)
    panel.compute()
    assert panel.located is None and panel.result is None and "check the positions" in panel.locate_label.text()

def test_quick_rotation_saves_the_sample_found(window, monkeypatch, tmp_path):
    """Quick sample rotation, Save as sample configuration…: the sample found (on the beam, in focus) becomes a
    sample of the plate at the point the optic focus gives, in a session saved to a file and then used (as
    ANTARES-srv's Beamtime Assistant does after Read the motors now)."""
    from quickalignment.core.session import Session
    win, panel, st = window, window.quick_rotation, window.stage
    model, cal = panel.model(), st.calibration()
    point = (1.2, -2.5, model.plate.total_thickness + 0.31)
    m = model.motors_for_target(*point, srn=120, srz=0)
    panel.measured.set_value(m)
    panel.measured_optic.setValue(cal.position_for_focus(model, model.beam_position(m, *point)))
    path = tmp_path / "found.json"
    monkeypatch.setattr(win, "ask_found_sample", lambda default: ("Flake A", False))
    monkeypatch.setattr(win, "ask_save_path", lambda default: str(path))
    assert panel.save_btn.text() == "Save as sample configuration…"
    panel.save_btn.click()
    saved = Session.load(str(path))
    s, = saved.layout.samples
    assert s.name == "Flake A" and (s.u, s.v, s.height) == pytest.approx((1.2, -2.5, 0.31), abs=1e-4)
    assert saved.motors.st == pytest.approx(m.st, abs=1e-4)
    # it is the session in use, Stage & Optics on it
    assert [x.name for x in win.editor.layout_model.samples] == ["Flake A"] and win._path == str(path)
    assert win.tabs.currentWidget() is st and st.target_combo.currentText() == "Flake A"
    assert "Flake A" in win.statusBar().currentMessage()
    # again, added to the samples already there (the same name made unique)
    monkeypatch.setattr(win, "ask_found_sample", lambda default: ("Flake A", True))
    monkeypatch.setattr(win, "ask_save_path", lambda default: str(tmp_path / "two.json"))
    win.save_found_sample()
    assert [x.name for x in win.editor.layout_model.samples] == ["Flake A", "Flake A_1"]
    # not saved: cancelled, or the focus is not on the plate
    monkeypatch.setattr(win, "ask_found_sample", lambda default: None)
    assert win.save_found_sample() is None
    warned = []
    monkeypatch.setattr(QtWidgets.QMessageBox, "warning", lambda *a, **k: warned.append(a[2]))
    monkeypatch.setattr(win, "ask_found_sample", lambda default: ("B", False))
    panel.measured_optic.setValue(panel.measured_optic.value() + 500.0)
    assert win.save_found_sample() is None and "Not saved" in warned[0]
    assert len(win.editor.layout_model.samples) == 2


def test_custom_plate_dialog_and_focus(window, monkeypatch):
    from quickalignment.core.geometry import custom_plate
    from quickalignment.ui.plate_choice import PlateChoiceDialog
    import quickalignment.ui.main_window as app_module

    dlg = PlateChoiceDialog("standard")
    assert dlg.plate().key == "standard"
    dlg.custom_length.setValue(6.0)  # editing the block selects the custom plate
    dlg.custom_width.setValue(4.0)
    dlg.custom_height.setValue(8.2)
    dlg.custom_center_y.setValue(1.5)  # only left-right is centred
    plate = dlg.plate()
    assert plate.key == "custom" and plate.riser_bounds() == (-3.0, -0.5, 3.0, 3.5)
    dlg.custom_center_y.setValue(6.0)  # the block would stick out at the top
    assert "must fit" in dlg.custom_note.text()
    dlg.custom_center_y.setValue(1.5)
    assert PlateChoiceDialog(plate).plate() == plate  # reopens with the plate in use

    monkeypatch.setattr(app_module, "ask_plate", lambda *a, **k: custom_plate(6.0, 4.0, 8.2, 0.5))
    window.change_plate()
    window.editor.add_sample(Sample("A", u=0, v=0, length=2, width=2, height=0.3))
    st = window.stage
    st.record = replace(st.record, config=replace(st.record.config, sn_f=-0.1))
    st.refresh_targets()
    st.target_combo.setCurrentText("A")
    st.bring_target_to_focus()
    assert abs(st.motors.value().sn - 3.4) < 1e-6  # SN_f + (8.2 - 5.0) + 0.3
    assert "H = 0.300 mm above the plate top" in st.result_label.text()


def test_toolbar_has_no_save_as(window):
    texts = [w.text() for w in window.findChildren(QtWidgets.QToolButton)]
    assert "Save" in texts and "Save as…" not in texts


def test_samples_placed_goes_to_stage(window, monkeypatch):
    ed = window.editor
    ed.add_sample(Sample("A", u=1.0, v=2.0, length=2, width=2, height=0.4))
    monkeypatch.setattr(QtWidgets.QMessageBox, "question", lambda *a, **k: QtWidgets.QMessageBox.No)
    assert not ed.confirm_samples_placed()
    assert window.tabs.currentWidget() is ed and window.stage.start_box.isHidden()
    monkeypatch.setattr(QtWidgets.QMessageBox, "question", lambda *a, **k: QtWidgets.QMessageBox.Yes)
    assert ed.confirm_samples_placed()
    assert window.tabs.currentWidget() is window.stage and not window.stage.start_box.isHidden()
    # ST = ST0 - x, SZ = SZ0 - y, SN = SN_f + H
    assert "<td>A</td><td align=right>-1.000</td><td align=right>38.000</td><td align=right>0.400 (from H)</td>" \
        in window.stage.start_label.text()
    monkeypatch.setattr(QtWidgets.QMessageBox, "question", lambda *a, **k: QtWidgets.QMessageBox.Discard)


def test_optic_choice_loads_its_configuration(tmp_path, monkeypatch):
    from datetime import datetime

    from quickalignment.core.calibration import CalibrationRecord, CalibrationStore
    from quickalignment.core.stage import OpticsCalibration, StageConfig
    from quickalignment.ui.plate_choice import PlateChoiceDialog

    QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    store = CalibrationStore(tmp_path)
    assert store.latest("capillary").optics.optic_type == "capillary"  # nothing saved yet
    store.save(CalibrationRecord(comment="cap", optics=OpticsCalibration(optic_type="capillary", optic_position=3.0)),
               now=datetime(2026, 1, 1))
    store.save(CalibrationRecord(comment="zp", config=StageConfig(st0=0.2),
                                 optics=OpticsCalibration(optic_position=53.2)), now=datetime(2026, 2, 1))
    assert store.latest().comment == "zp"
    assert store.latest("capillary").comment == "cap"
    assert store.latest("zone plate + OSA").comment == "zp"
    store.save(CalibrationRecord(comment="zp2", config=StageConfig(st0=0.3)), now=datetime(2026, 3, 1))
    (tmp_path / "calibration_2026-01-01_000000_capillary.json").unlink()
    fallback = store.latest("capillary")  # no capillary file: stage constants of the newest, optic not calibrated
    assert fallback.config.st0 == 0.3 and fallback.optics.optic_type == "capillary"
    assert fallback.optics.optic_position == 0.0 and "not calibrated" in fallback.comment

    dlg = PlateChoiceDialog("standard", optic="capillary")
    assert dlg.optic() == "capillary"
    dlg.optic_group.button(0).setChecked(True)
    assert dlg.optic() == "zone plate + OSA"
    assert PlateChoiceDialog("standard").optic() is None

    monkeypatch.setattr(QtWidgets.QMessageBox, "question", lambda *a, **k: QtWidgets.QMessageBox.Discard)
    win = MainWindow(store=store, optic="capillary")
    assert win.stage.optic_type.currentText() == "capillary" and win.rotation.optic_label.text() == "Capillary position"
    win.close()


def test_motor_ranges(window, monkeypatch):
    from quickalignment.core.stage import MotorPositions
    from quickalignment.ui.stage_panel import out_of_range

    assert out_of_range(MotorPositions()) == []
    assert out_of_range(MotorPositions(st=10, sn=-13, sz=34)) == [
        "ST = 10.0000 (range -9 … 9)", "SN = -13.0000 (range -12 … 65)", "SZ = 34.0000 (range 35 … 45)"]

    # y = 6 needs SZ = SZ0 - 6 = 34 at SRn = 120: refused, positions unchanged
    ed, st = window.editor, window.stage
    ed.add_sample(Sample("high", u=0, v=6.0, length=1, width=1))
    st.refresh_targets()
    st.target_combo.setCurrentText("high")
    warned = []
    monkeypatch.setattr(QtWidgets.QMessageBox, "warning", lambda *a, **k: warned.append(a[2]))
    st.bring_target_to_focus()
    assert warned and "SZ = 34.0000" in warned[0] and st.motors.value().sz == 40.0

    # the corrected rotation solution is clamped to the ranges: closest reachable position
    panel = window.rotation
    st.record = replace(st.record, config=replace(st.record.config, srn_axis_v=1.0))
    panel.measured.set_value(st.model().motors_for_target(0.0, -4.8, 5.0, srn=120, srz=0))  # SZ = 44.8
    panel.new_srn.setValue(300.0)  # half a turn about v = 1: the point goes to v = 6.8, i.e. SZ = 33.2
    panel.new_srz.setValue(0.0)
    panel.compute()
    assert "Out of range: SZ = 33.2000" in panel.result_label.text()
    c = panel.corrected
    assert out_of_range(c.new) == [] and c.new.sz == 35.0 and c.focus_distance == pytest.approx(1.8)
    assert "closest reachable position: 1800 µm" in panel.corrected_label.text()
    warned.clear()
    panel.correct_sn.setChecked(False)
    panel.send_to_stage()  # SN kept is not reachable
    assert warned and "SZ = 33.2000" in warned[0]


def test_anti_collision_in_stage_and_rotate_tabs(window, monkeypatch):
    from quickalignment.core.collision import CollisionGeometry, SolidBody
    from quickalignment.core.stage import MotorPositions

    ed, st = window.editor, window.stage
    # a small OSA 1.5 mm before the focus (fixed) and a zone plate holder, from the configuration
    st.record = replace(st.record, collision=CollisionGeometry(optics=(
        SolidBody("OSA", 1.5, 0.5, 30.0, 4.0, moves=False), SolidBody("zone plate holder", 6.0, 1.5, 15.0, 20.0))))
    ed.add_sample(Sample("A", u=0.0, v=0.0, length=4, width=4, height=0.5))
    st.refresh_targets()
    st.target_combo.setCurrentText("A")
    st.motors.set_value(MotorPositions(sn=0.5))  # A on the analyzer focus, optic at its reference (zone plate)
    st.optic_pos.setValue(st.calibration().optic_position)
    st.update_view()
    text = st.describe_limits(st.motors.value())[0]
    assert "Anti-collision" in text and "SN " in text and "(OSA)" in text and "COLLISION" not in text
    assert any("OSA (fixed)" in t.get_text() for t in st.figure.axes[0].texts)  # drawn in the top view

    # SN far below the surface in focus: the plate is in the OSA
    st.motors.set_value(MotorPositions(sn=-0.5))
    st.update_view()
    assert "COLLISION now with OSA" in st.describe_limits(st.motors.value())[0]
    assert "COLLISION" in st.figure.axes[0].get_title()

    # a move into the OSA is refused, positions unchanged
    warned = []
    monkeypatch.setattr(QtWidgets.QMessageBox, "warning", lambda *a, **k: warned.append(a[2]))
    st.motors.set_value(MotorPositions(sn=0.5))
    assert st.move_collisions(MotorPositions(sn=-0.5)).startswith("OSA")
    st.motors.set_value(MotorPositions(sn=-0.5, st=0.0))
    assert st.bring_target_on_beam() is None and warned and "would touch OSA" in warned[0]
    assert st.motors.value().sn == -0.5

    # the Rotate tab warns and does not send a colliding position
    panel = window.rotation
    panel.measured.set_value(MotorPositions(sn=-0.5))
    panel.measured_optic.setValue(st.calibration().optic_position)
    panel.new_srn.setValue(130.0)
    panel.compute()
    assert "Collision: the plate would touch OSA" in panel.result_label.text()
    warned.clear()
    panel.send_to_stage()
    assert warned and "would touch OSA" in warned[0]


def test_working_distances_only_from_the_configuration(window):
    """The working distances of the optic solids (anti-collision) are not entered in QuickAlignment: they come from
    the configuration (beamline staff, RealSampleCalibration)."""
    st = window.stage
    assert not hasattr(st, "distance_boxes") and not hasattr(st, "limits_label")
    assert not [w for w in st.findChildren(QtWidgets.QLabel) if "working distance" in w.text()]
    st.optic_type.setCurrentText("capillary")  # another optic: its own (default) solids
    assert [b.distance for b in st.record.collision_geometry().optics] == pytest.approx([7.4, 8.1, 11.6, 18.5])


def test_found_device_corrects_its_sample(window, monkeypatch):
    ed, st = window.editor, window.stage
    sub = ed.add_sample(Sample("Sub", u=1.0, v=-1.0, length=4, width=4, height=0.5))
    ed.add_device(sub, Device("D1", "left", 1.0, "bottom", 1.0))
    d2 = ed.add_device(sub, Device("D2", "right", 1.0, "top", 1.0))
    other = ed.add_sample(Sample("B", u=-3.0, v=3.0, length=1, width=1, height=0.3))
    st.refresh_targets()
    # a substrate with devices is represented by its devices only
    assert st.target_labels() == ["Sub/D1", "Sub/D2", "B"]
    monkeypatch.setattr(QtWidgets.QMessageBox, "question", lambda *a, **k: QtWidgets.QMessageBox.Yes)
    ed.confirm_samples_placed()
    text = st.start_label.text()
    assert "<td>Sub/D1</td>" in text and "<td>Sub</td>" not in text

    # D1 really is 0.2 mm further right, 0.1 mm lower and 0.05 mm higher than drawn; found on the beam and in focus
    # on the analyzer focus (optic at the configuration's position for it): "Fine tunings by ZPS/CPS" at SRz 0 does
    # what "Found here" did
    assert sub.devices[0].position(sub) == (0.0, -2.0)
    found = st.model().motors_for_target(0.0 + 0.2, -2.0 - 0.1, 5.5 + 0.05, srn=120, srz=0)
    st.motors.set_value(found)
    st.optic_pos.setValue(st.calibration().position_for_focus(st.model(), 0.0))
    record = st.record
    st.target_combo.setCurrentText("Sub/D1")
    assert st.bring_found_to_focal_plane() is not None
    assert "Corrected by the ZPS focus" in st.goto_label.text()
    # x and H: only that sample (with its devices), the editor shows it; y: the whole plate sits 0.1 mm lower in the
    # holder (plate offset), the drawing stays; no configuration change
    assert (sub.u, sub.v, sub.height) == pytest.approx((1.2, -1.0, 0.55), abs=1e-4)
    assert d2.position(sub) == pytest.approx((2.2, 0.0), abs=1e-4)
    assert (other.u, other.v, other.height) == (-3.0, 3.0, 0.3)
    assert ed.layout_model.plate_offset_v == pytest.approx(-0.1, abs=1e-4)
    assert ed.items[id(sub)].pos().x() == pytest.approx(1.2, abs=1e-4)
    assert ed.table.item(0, 2).text() == "1.200"
    assert st.record is record and not window.store.folder.exists()
    # the corrected list now predicts the found position for D1
    st.target_combo.setCurrentText("Sub/D1")
    st.bring_target_to_focus()
    m = st.motors.value()
    assert (m.st, m.sz, m.sn) == pytest.approx((found.st, found.sz, found.sn), abs=1e-4)


def test_height_check_then_bring_to_beam_keeps_its_sn(window, monkeypatch):
    ed, st = window.editor, window.stage
    s = ed.add_sample(Sample("S1", u=1.0, v=1.0, length=2, width=2, height=0.525))
    ed.add_sample(Sample("S2", u=-3.0, v=1.0, length=2, width=2, height=0.525))
    sn_f = st.config().sn_f
    ed.check_combo.setCurrentText("S1")
    ed.check_sn.setValue(sn_f + 0.8)
    assert ed.apply_height_check() == pytest.approx(0.8 - 0.525)
    assert s.height == pytest.approx(0.8) and s.sn_checked == pytest.approx(sn_f + 0.8)
    assert "S1: SN" in ed.check_label.text()
    monkeypatch.setattr(QtWidgets.QMessageBox, "question", lambda *a, **k: QtWidgets.QMessageBox.Yes)
    ed.confirm_samples_placed()
    assert "(by eye)" in st.start_label.text()
    # the Set SN by eye button uses the typed SN (its clicked(bool) used to arrive as sn = False, i.e. SN 0)
    ed.check_sn.setValue(sn_f + 0.7)
    next(b for b in ed.findChildren(QtWidgets.QPushButton) if b.text() == "Set SN by eye").click()
    assert s.sn_checked == pytest.approx(sn_f + 0.7) and s.height == pytest.approx(0.7)
    ed.check_sn.setValue(sn_f + 0.8)
    ed.apply_height_check()
    # turned, with another SN in the field: the SN of the check is kept, no "Correct SN?" prompt
    m = st.motors.value()
    st.motors.set_value(MotorPositions(st=m.st, sn=sn_f + 2.0, sz=m.sz, srn=140.0, srz=-10.0, pix=m.pix, piy=m.piy))
    st.target_combo.setCurrentText("S1")
    new = st.bring_target_on_beam()
    assert new is not None and new.sn == pytest.approx(sn_f + 0.8)
    assert "height check" in st.goto_label.text() and "Correct SN?" not in st.goto_label.text()
    # typing H by hand drops the check
    row = ed.layout_model.samples.index(s)
    ed.table.item(row, 6).setText("0.600")
    assert s.sn_checked is None


def test_samples_placed_asks_to_confirm_the_sn_by_eye(window, monkeypatch):
    """"Samples placed → Stage" asks whether the SN by eye is the one with the top surface on the reference line: an
    SN typed but not set (Yes sets it, Cancel stays), then the SNs set (No stays). Nothing is asked without one."""
    ed = window.editor
    s = ed.add_sample(Sample("S1", u=1.0, v=1.0, length=2, width=2, height=0.525))
    sn_f = window.stage.config().sn_f
    replies = []
    asked = []

    def question(*a, **k):
        asked.append(a[2])
        return replies.pop(0)

    monkeypatch.setattr(QtWidgets.QMessageBox, "question", question)
    replies[:] = [QtWidgets.QMessageBox.Yes]
    assert ed.confirm_samples_placed() and len(asked) == 1  # no SN by eye: only "Samples placed?"
    # typed, not set: Cancel stays on the tab, Yes sets it
    ed.check_combo.setCurrentText("S1")
    ed.check_sn.setValue(sn_f + 0.8)
    asked.clear()
    replies[:] = [QtWidgets.QMessageBox.Yes, QtWidgets.QMessageBox.Cancel]
    assert not ed.confirm_samples_placed() and s.sn_checked is None
    assert "not set yet" in asked[1] and f"SN = {sn_f + 0.8:.3f}" in asked[1]
    replies[:] = [QtWidgets.QMessageBox.Yes, QtWidgets.QMessageBox.Yes]
    assert ed.confirm_samples_placed() and s.sn_checked == pytest.approx(sn_f + 0.8)
    # set: asked to confirm it; No stays
    asked.clear()
    replies[:] = [QtWidgets.QMessageBox.Yes, QtWidgets.QMessageBox.No]
    assert not ed.confirm_samples_placed()
    assert f"S1: SN = {sn_f + 0.8:.3f} mm (H = 0.800 mm)" in asked[1]
    replies[:] = [QtWidgets.QMessageBox.Yes, QtWidgets.QMessageBox.Yes]
    assert ed.confirm_samples_placed()
    # choosing another sample without typing does not count as typed
    ed.add_sample(Sample("S2", u=-3.0, v=1.0, length=2, width=2, height=0.525))
    ed.check_combo.setCurrentText("S2")
    asked.clear()
    replies[:] = [QtWidgets.QMessageBox.Yes, QtWidgets.QMessageBox.Yes]
    assert ed.confirm_samples_placed() and "not set yet" not in asked[1]


def test_real_sample_calibration_asks_what_was_recalibrated(tmp_path):
    """Start-up dialog: optics only by default (mechanics kept from the newest configuration of the optic),
    optics + motors when there is no configuration yet."""
    from quickalignment.core.calibration import CalibrationRecord, CalibrationStore
    from quickalignment.core.geometry import STANDARD_PLATE
    from quickalignment.realsample.fit import on_beam
    from quickalignment.core.stage import OpticsCalibration, StageConfig, StageModel
    from quickalignment.ui.real_sample_window import RealSampleCalibrationWindow, ModeDialog

    QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    store = CalibrationStore(tmp_path / "configs")
    empty = ModeDialog(store)
    assert empty.mode() == "full" and not empty.optics.isEnabled()

    mech = dict(sn_f=-0.5, srn_axis_u=-0.3, srn_axis_v=0.1, srz_offset_t=-0.2, srz_offset_n=2.6)
    store.save(CalibrationRecord(comment="before", config=StageConfig(st0=-1.0, sz0=40.6, **mech),
                                 optics=OpticsCalibration(optic_type="capillary")))
    dialog = ModeDialog(store)
    assert dialog.optics.isEnabled() and dialog.mode() == "optics"

    win = RealSampleCalibrationWindow(store, dialog.mode())
    assert win.table.rowCount() == 3 and "optics recalibration" in win.windowTitle()
    win.optic_type.setCurrentIndex(1)  # capillary
    assert "Mechanics kept" in win.previous_label.text() and "2.6000" in win.previous_label.text()
    truth = StageModel(StageConfig(st0=-0.8, sz0=40.9, **mech), STANDARD_PLATE)  # beam moved by the realignment
    win.ref_x.setValue(1.0)
    win.ref_h.setValue(0.5)
    for row in range(3):
        srn, srz = float(win.table.item(row, 2).text()), float(win.table.item(row, 3).text())
        st, sz, optic = on_beam(truth, (1.0, 0.0, 5.5), srn, srz, 0.0, 150, 150, 59.0)
        for col, value in ((4, st), (5, sz), (6, 0.0), (7, optic)):
            win.table.item(row, col).setText(f"{value:.6f}")
    win.compute()
    assert win.result.config.st0 == pytest.approx(-0.8, abs=1e-5) and win.result.config.sz0 == pytest.approx(40.9, abs=1e-5)
    assert win.result.config.srz_offset_n == 2.6 and win.result.optic_focus == pytest.approx(59.0, abs=1e-5)
    assert "Kept" in win.result_label.text() and "Residuals above" not in win.result_label.text()
    win.save()
    rec = store.latest("capillary")
    assert rec.check["mode"] == "optics" and rec.config.sn_f == -0.5 and rec.comment.startswith("optics recalibration")
    win.close()


def test_stage_schematic_cursor_readout(window):
    from matplotlib.backend_bases import MouseEvent

    layout = window.editor.layout_model
    layout.samples[:] = [Sample("S1", u=2.0, v=3.0, length=4.0, width=4.0)]
    stage = window.stage
    stage.update_view()
    ax, model, m, _ = stage._plane
    st, sz = model.reference_motors(2.0, 3.0, 0.0)[:2]  # S1 centre (SRn = ref)
    x, y = ax.transData.transform((st, sz))
    canvas = stage.canvas
    canvas.callbacks.process("motion_notify_event", MouseEvent("motion_notify_event", canvas, x, y))
    text = stage.cursor_label.text()
    assert f"ST = {st:.3f}" in text and f"SZ = {sz:.3f}" in text
    assert "x = 2.00, y = 3.00" in text and "on S1" in text
    canvas.callbacks.process("motion_notify_event", MouseEvent("motion_notify_event", canvas, 1, 1))
    assert stage.cursor_label.text() == "cursor: ST = –, SZ = –"


def test_motor_limits_set_in_the_configuration_window(window, tmp_path):
    from quickalignment.core.calibration import CalibrationStore
    from quickalignment.ui import stage_panel as sp

    dlg = window.cal_dialog
    try:
        dlg.refresh()
        assert dlg.limit_boxes["st"][0].value() == sp.DEFAULT_LIMITS["st"][0]
        lo, hi = dlg.limit_boxes["sn"]
        lo.setValue(-5.0)
        hi.setValue(20.0)
        dlg.limit_boxes["srz"][1].setValue(15.0)
        assert dlg.apply_limits()
        assert sp.current_limits()["sn"] == (-5.0, 20.0)
        assert sp.TRAVEL["sn"] == (-5.0, 20.0)
        box = window.stage.motors.boxes["sn"]
        assert (box.minimum(), box.maximum()) == (-5.0, 20.0)
        assert window.rotation.new_srz.maximum() == 15.0
        assert [t[:2] for t in sp.out_of_range(replace(window.stage.motors.value(), sn=30.0))] == ["SN"]
        # saved and used again at the next start
        assert CalibrationStore(tmp_path / "configs").motor_limits()["sn"] == (-5.0, 20.0)
        win2 = MainWindow(store=CalibrationStore(tmp_path / "configs"))
        assert win2.stage.motors.boxes["sn"].maximum() == 20.0
        win2.close()
        # min must be below max: refused, nothing changed
        hi.setValue(-10.0)
        qt_box = QtWidgets.QMessageBox
        orig, qt_box.warning = qt_box.warning, staticmethod(lambda *a, **k: None)
        try:
            assert not dlg.apply_limits()
        finally:
            qt_box.warning = orig
        assert sp.current_limits()["sn"] == (-5.0, 20.0)
        dlg.reset_limits()
        assert dlg.apply_limits()
        assert sp.current_limits() == sp.DEFAULT_LIMITS
    finally:
        sp.set_motor_limits(sp.DEFAULT_LIMITS)


def test_rounded_zero_is_shown_without_sign():
    from quickalignment.ui.stage_panel import unsigned_zero

    assert f"{unsigned_zero(-1e-16, 3):.3f}" == "0.000"
    assert f"{unsigned_zero(-4e-5, 4):+.4f}" == "+0.0000"
    assert f"{unsigned_zero(-0.2024, 3):.3f}" == "-0.202"


def test_sn_from_h_unless_set_by_eye(window, monkeypatch):
    """Next to Set SN by eye: the SN that H gives (red: right only if H is exact, else set it by eye). The start
    positions use that SN, or the SN set by eye once there is one; an H confirmed exact turns the note green."""
    ed, st = window.editor, window.stage
    s = ed.add_sample(Sample("S1", u=1.0, v=1.0, length=2, width=2, height=0.525))
    sn_h = st.config().sn_f - 5.0 + ed.layout_model.plate.total_thickness + 0.525
    ed.check_combo.setCurrentText("S1")
    assert f"its SN is <b>{sn_h:.3f} mm</b>" in ed.sn_hint.text() and "#c00000" in ed.sn_hint.styleSheet()
    assert "correct it with Set SN by eye" in ed.sn_hint.text()
    st.show_start_positions()
    assert f"{sn_h:.3f} (from H)" in st.start_label.text()
    # confirmed exact in Stage & Optics: green, "exact H"
    monkeypatch.setattr(st, "_known_height", lambda smp: smp.height)
    st.target_combo.setCurrentText("S1")
    st.height_exact.setChecked(True)
    assert "is exact" in ed.sn_hint.text() and "#207020" in ed.sn_hint.styleSheet()
    assert f"{sn_h:.3f} (exact H)" in st.start_label.text()
    # set by eye: that SN is used
    ed.check_sn.setValue(sn_h + 0.05)
    ed.apply_height_check()
    assert f"{sn_h + 0.05:.3f} mm, is used" in ed.sn_hint.text()
    assert f"{sn_h + 0.05:.3f} (by eye)" in st.start_label.text()


def test_bring_target_centres_the_piezo_and_centre_the_piezo_button(window, monkeypatch):
    """After a fine tuning at a piezo scan position, Bring target onto the beam for another device puts PIX / PIY
    back to the centre; "Centre the piezo" turns a sample seen at PIX / PIY off centre into ST / SZ with the piezo
    centred (same SRn / SRz, SN kept)."""
    ed, st = window.editor, window.stage
    ed.add_sample(Sample("S1", u=1.0, v=1.0, length=2, width=2, height=0.5))
    ed.add_sample(Sample("S2", u=-2.0, v=1.0, length=2, width=2, height=0.5))
    st.refresh_targets()
    st.motors.set_value(MotorPositions(st=0.0, sz=40.0, sn=0.5, srn=120.0, srz=-10.0, pix=138.0, piy=162.0))
    st.target_combo.setCurrentText("S2")
    m = st.bring_target_on_beam()
    assert (m.pix, m.piy) == (150.0, 150.0) and (m.srn, m.srz) == (120.0, -10.0)
    assert st.model().beam_position(m, -2.0, 1.0, st.model().plate.total_thickness + 0.5) is not None
    # S2 seen in a piezo scan at PIX 140, PIY 155: the piezo-centred ST / SZ show the same point
    model = st.model()
    seen = replace(m, pix=140.0, piy=155.0)
    st.motors.set_value(seen)
    p = st.centre_piezo()
    new = st.motors.value()
    assert (new.pix, new.piy, new.sn, new.srn, new.srz) == (150.0, 150.0, seen.sn, seen.srn, seen.srz)
    hit_seen = model.plate_to_lab(seen, 0.0, 0.0, 0.0) - model.plate_to_lab(new, 0.0, 0.0, 0.0)
    assert abs(hit_seen[0]) < 1e-4 and abs(hit_seen[2]) < 1e-4  # same plate point on the beam (only along it)
    assert st.optic_pos.value() == pytest.approx(p.optic_new, abs=1e-4) and "piezo centred" in st.goto_label.text()
    # already centred: nothing to do
    info = []
    monkeypatch.setattr(QtWidgets.QMessageBox, "information", lambda *a, **k: info.append(a[2]))
    assert st.centre_piezo() is None and info

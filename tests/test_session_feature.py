"""RealSampleCalibration takes its reference feature from a QuickAlignment session (no typing, no typo).

2026-12-01: D1 of the session below was typed as y = 4.068 instead of 4.608 in RealSampleCalibration, and its expected
positions came out 0.54 mm off in SZ from QuickAlignment's for the same configuration."""

import os
import shutil
from pathlib import Path

import pytest

from quickalignment.agent.api import AgentAPI
from quickalignment.agent.common import APIError
from quickalignment.core.calibration import CalibrationStore
from quickalignment.core.geometry import Sample, SampleLayout, custom_plate
from quickalignment.core.session import Session, plate_offset_note, session_features
from quickalignment.core.stage import StageModel

ROOT = Path(__file__).resolve().parents[1]
SESSION = ROOT / "tests" / "data" / "session_2026-12-01_gating_D1.json"


@pytest.fixture
def configs(tmp_path):
    folder = tmp_path / "configs"
    shutil.copytree(ROOT / "configs", folder)
    return folder


def test_features_of_a_session():
    layout = Session.load(SESSION).layout
    (f,) = session_features(layout)
    assert (f.label, f.plate) == ("S1/D1", "gating")
    assert (f.x, f.y, f.height) == pytest.approx((3.163, 4.608, 1.0))
    assert plate_offset_note(layout) == ""
    layout.plate_offset_v = 0.3
    assert "+0.300 mm" in plate_offset_note(layout)


def test_custom_plate_or_no_sample_is_refused():
    with pytest.raises(ValueError, match="custom plate"):
        session_features(SampleLayout(plate=custom_plate(8, 6, 6.2), samples=[Sample("S1")]))
    with pytest.raises(ValueError, match="no sample"):
        session_features(SampleLayout())


@pytest.fixture(scope="module")
def qapp():
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from quickalignment.ui._qt import QtWidgets
    return QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


def test_window_loads_the_feature_and_expects_it_where_quickalignment_does(qapp, configs, monkeypatch):
    from quickalignment.ui._qt import QtWidgets
    from quickalignment.ui.real_sample_window import FeatureViewDialog, RealSampleCalibrationWindow
    warnings = []
    monkeypatch.setattr(QtWidgets.QMessageBox, "warning", lambda *a, **k: warnings.append(a[2]))
    store = CalibrationStore(configs)
    win = RealSampleCalibrationWindow(store, "optics")
    assert win.load_feature_from_session(str(SESSION))  # one feature: no choice asked
    assert win.plate().key == "gating"
    assert (win.ref_x.value(), win.ref_y.value(), win.ref_h.value()) == pytest.approx((3.163, 4.608, 1.0))
    assert "S1/D1" in win.ref_source.text() and "changed by hand" not in win.ref_source.text()

    # the expected position of set 1 is QuickAlignment's start position of D1
    layout = Session.load(SESSION).layout
    record = store.latest(win.optic())
    u, v, h = layout.targets()[0][1:]
    qa = StageModel(record.config_for(layout.plate.key, layout.plate_offset_v), layout.plate).reference_motors(
        u, v, layout.plate.total_thickness + h)
    text = FeatureViewDialog(win).info.text()
    assert all(f"{x:.3f}" in text for x in qa)

    win.ref_y.setValue(4.068)  # a typo afterwards is flagged
    assert "changed by hand" in win.ref_source.text()
    assert not win.load_feature_from_session(str(SESSION), "S1/D9")  # unknown: nothing changed
    assert "S1/D9" in warnings[-1]
    assert win.ref_y.value() == pytest.approx(4.068)


def test_agent_start_from_a_session(configs):
    r = AgentAPI(configs).real_sample
    out = r.start("optics", "zone plate", session=str(SESSION), target="S1/D1")
    assert out["feature"] == pytest.approx({"x": 3.163, "y": 4.608, "H": 1.0})
    assert out["feature_from"] == f"S1/D1 in {SESSION.name}"
    assert r.start("optics", "zone plate", session=str(SESSION))["feature_from"].startswith("S1/D1")  # the only one
    with pytest.raises(APIError, match="either"):
        r.start("optics", "zone plate", "gating", session=str(SESSION))
    with pytest.raises(APIError, match="S1/D1"):
        r.start("optics", "zone plate", session=str(SESSION), target="S2")
    with pytest.raises(APIError, match="session"):
        r.start("optics", "zone plate", "gating", 1, 2, 0.5, target="S1/D1")
    with pytest.raises(APIError, match="feature_x"):
        r.start("optics", "zone plate", "gating")

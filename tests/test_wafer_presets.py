"""Wafer thickness drop-down next to the sample height boxes."""

import pytest

from quickalignment.ui._qt import QtWidgets
from quickalignment.ui.wafer_presets import CUSTOM, WAFER_PRESETS, WaferPresetCombo


@pytest.fixture(scope="module")
def app():
    return QtWidgets.QApplication.instance() or QtWidgets.QApplication([])


@pytest.fixture
def box(app):
    b = QtWidgets.QDoubleSpinBox()
    b.setRange(0.0, 20.0)
    b.setDecimals(3)
    b.setValue(0.525)
    return b


def test_combo_shows_preset_of_value(box):
    combo = WaferPresetCombo(box)
    assert combo.currentData() == pytest.approx(0.525)
    box.setValue(0.6)
    assert combo.currentText() == CUSTOM
    box.setValue(0.381)
    assert combo.currentData() == pytest.approx(0.381)


def test_picking_preset_sets_height(box):
    combo = WaferPresetCombo(box)
    for i, (_, thickness) in enumerate(WAFER_PRESETS, start=1):
        combo.activated.emit(i)
        assert box.value() == pytest.approx(thickness)
    combo.activated.emit(0)  # Custom: the value stays
    assert box.value() == pytest.approx(WAFER_PRESETS[-1][1])


def test_labels_use_standard_numbers(box):
    combo = WaferPresetCombo(box)
    texts = [combo.itemText(i) for i in range(combo.count())]
    assert "Si 100 mm (4\"): 525 µm" in texts and not any("," in t for t in texts)

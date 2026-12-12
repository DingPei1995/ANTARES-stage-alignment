"""Find the riser corners on a plate photo from a box drawn around it (alignment.riser_edges).

Opened after a top-view plate photo is opened (Samples from a photo):
1. the user turns the photo until the plate is upright (tab up, its edges along x and y): a slider (and the angle
   typed beside it);
2. the user drags a box hugging the riser (the sample area);
3. on release the program finds the four corners from the riser edges near the box sides and draws them; the user
   then presses "Use these corners" (the photo window places them, to be dragged or discarded there), or
   "Redraw box" (or simply drags another box), or turns the photo again.
"Click corners by hand" closes the window without corners.
"""

from __future__ import annotations

import numpy as np

from ._qt import QtCore, QtGui, QtWidgets
from .photo_widgets import ZoomView, array_to_qimage, step_style
from .plate_editor import cosmetic_pen
from ..alignment.riser_edges import Box, riser_corners

Qt = QtCore.Qt

COLOR_BOX = QtGui.QColor("#e00000")
COLOR_FOUND = QtGui.QColor("#18c418")


class RiserFinderDialog(QtWidgets.QDialog):
    def __init__(self, photo: np.ndarray, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Find the riser corners")
        self.resize(1100, 860)
        self.photo = photo
        self.corners: np.ndarray | None = None  # found: photo pixels, plate click order
        self.box: Box | None = None
        self._box_item = None
        self._found_item = None
        self._marks: list = []

        self.instruction = QtWidgets.QLabel()
        self.instruction.setWordWrap(True)
        self.instruction.setStyleSheet(step_style(1))

        self.scene = QtWidgets.QGraphicsScene(self)
        self.view = ZoomView(self.scene)
        self.view.drag_enabled = True
        self.view.viewport().setCursor(Qt.CrossCursor)
        self.view.dragged.connect(self._on_box)
        self.item = QtWidgets.QGraphicsPixmapItem(QtGui.QPixmap.fromImage(array_to_qimage(photo)))
        self.item.setTransformationMode(Qt.SmoothTransformation)
        h, w = photo.shape[:2]
        self.item.setTransformOriginPoint(w / 2, h / 2)
        self.scene.addItem(self.item)

        # turning: a slider (0.1° steps) and the angle typed beside it, kept together
        self.slider = QtWidgets.QSlider(Qt.Horizontal)
        self.slider.setRange(-1800, 1800)
        self.slider.setSingleStep(1)
        self.slider.setPageStep(50)
        self.slider.setMinimumWidth(360)
        self.slider.setToolTip("Drag to turn the photo until the plate is upright: tab up, its edges along the dashed "
                               "lines (arrow keys: 0.1°, Page Up / Down: 5°)")
        self.spin = QtWidgets.QDoubleSpinBox()
        self.spin.setRange(-180.0, 180.0)
        self.spin.setDecimals(1)
        self.spin.setSingleStep(0.5)
        self.spin.setSuffix(" °")
        self.spin.setToolTip("Turn of the photo (clockwise on screen); type it or use the slider")
        self.slider.valueChanged.connect(lambda v: self.set_angle(v / 10.0))
        self.spin.valueChanged.connect(self.set_angle)
        self._angle = 0.0
        self.redraw_btn = QtWidgets.QPushButton("Redraw box")
        self.redraw_btn.setToolTip("Remove the box and the corners found, and drag a new box")
        self.redraw_btn.clicked.connect(self.redraw)
        self.use_btn = QtWidgets.QPushButton("Use these corners")
        self.use_btn.setStyleSheet("font-weight: bold;")
        self.use_btn.setToolTip("Place the corners found on the photo (they can still be dragged there)")
        self.use_btn.clicked.connect(self.accept)
        self.manual_btn = QtWidgets.QPushButton("Click corners by hand")
        self.manual_btn.setToolTip("Close this window and click the four corners on the photo, as before")
        self.manual_btn.clicked.connect(self.reject)
        for b in (self.redraw_btn, self.use_btn, self.manual_btn):
            b.setAutoDefault(False)
        self.status = QtWidgets.QLabel()
        self.status.setWordWrap(True)

        row = QtWidgets.QHBoxLayout()
        row.addWidget(QtWidgets.QLabel("<b>1. Turn the photo upright:</b>"))
        row.addWidget(self.slider, 1)
        row.addWidget(self.spin)
        row.addSpacing(20)
        row.addWidget(QtWidgets.QLabel("<b>2. Drag a box around the riser</b>"))
        bottom = QtWidgets.QHBoxLayout()
        bottom.addWidget(self.status, 1)
        bottom.addWidget(self.redraw_btn)
        bottom.addWidget(self.use_btn)
        bottom.addWidget(self.manual_btn)
        box = QtWidgets.QVBoxLayout(self)
        box.addWidget(self.instruction)
        box.addLayout(row)
        box.addWidget(self.view, 1)
        box.addLayout(bottom)
        self._grid: list = []
        self._turn()

    # -- turning ---------------------------------------------------------------------------------------------------
    def angle(self) -> float:
        """Rotation of the photo on screen, degrees (clockwise)."""
        return self._angle

    def set_angle(self, degrees: float) -> None:
        """Turn the photo (degrees, clockwise on screen; brought into -180 .. 180, 0.1° steps)."""
        a = round(((float(degrees) + 180.0) % 360.0 - 180.0) * 10.0) / 10.0
        if a == self._angle and self.slider.value() == round(a * 10):
            return
        self._angle = a
        for w, v in ((self.slider, int(round(a * 10))), (self.spin, a)):
            w.blockSignals(True)
            w.setValue(v)
            w.blockSignals(False)
        self._turn()

    def _turn(self, *_) -> None:
        self.item.setRotation(self.angle())
        self.scene.setSceneRect(self.item.sceneBoundingRect())
        self._clear_box()
        self._draw_grid()
        self.view.fit()
        self._update_instruction()
        self._update_buttons()

    def _draw_grid(self) -> None:
        """Dashed lines along x and y over the photo, to judge when the plate is upright."""
        for it in self._grid:
            self.scene.removeItem(it)
        r = self.scene.sceneRect()
        pen = cosmetic_pen(QtGui.QColor(255, 255, 255, 140), 1, Qt.DashLine)
        self._grid = []
        for k in range(1, 8):
            x = r.left() + k * r.width() / 8
            y = r.top() + k * r.height() / 8
            self._grid.append(self.scene.addLine(x, r.top(), x, r.bottom(), pen))
            self._grid.append(self.scene.addLine(r.left(), y, r.right(), y, pen))
        for it in self._grid:
            it.setZValue(5)
            it.setAcceptedMouseButtons(Qt.NoButton)

    # -- the box ---------------------------------------------------------------------------------------------------
    def _clear_box(self) -> None:
        for it in [self._box_item, self._found_item] + self._marks:
            if it is not None:
                self.scene.removeItem(it)
        self._box_item = self._found_item = None
        self._marks = []
        self.box = self.corners = None

    def redraw(self) -> None:
        """Remove the box and the corners found: drag a new box."""
        self._clear_box()
        self.status.setText("Drag a new box close around the riser.")
        self.status.setStyleSheet("")
        self._update_buttons()

    def _update_buttons(self) -> None:
        self.use_btn.setEnabled(self.corners is not None)
        self.redraw_btn.setEnabled(self._box_item is not None)

    def box_from_scene(self, x0: float, y0: float, x1: float, y1: float) -> Box:
        """The box drawn on the turned photo (scene coordinates) as a Box on the original photo."""
        c = self.item.mapFromScene(QtCore.QPointF((x0 + x1) / 2, (y0 + y1) / 2))
        o = self.item.mapFromScene(QtCore.QPointF(0.0, 0.0))
        e = self.item.mapFromScene(QtCore.QPointF(1.0, 0.0))
        angle = float(np.arctan2(e.y() - o.y(), e.x() - o.x()))
        return Box(c.x(), c.y(), abs(x1 - x0), abs(y1 - y0), angle)

    def _on_box(self, x0: float, y0: float, x1: float, y1: float) -> None:
        self._clear_box()
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        self._box_item = self.scene.addRect(QtCore.QRectF(x0, y0, x1 - x0, y1 - y0), cosmetic_pen(COLOR_BOX, 2))
        self._box_item.setZValue(10)
        self.find(self.box_from_scene(x0, y0, x1, y1))

    def find(self, box: Box) -> bool:
        """Find the corners for a box and draw them (the user then confirms with "Use these corners"); not found:
        say why and wait for another box."""
        self.box = box
        if box.w < 20 or box.h < 20:
            self.status.setText("The box is too small: drag a box around the whole riser.")
            self.status.setStyleSheet("color: #c00000;")
            self._update_buttons()
            return False
        QtWidgets.QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            self.corners = riser_corners(self.photo, box)
        except ValueError as exc:
            self.corners = None
            self.status.setText(f"No riser found in this box: {exc}. Is the plate upright (tab up)? Draw the box again, "
                                "close around the riser (each side a few pixels outside its edge), or click the "
                                "corners by hand.")
            self.status.setStyleSheet("color: #c00000;")
            self._update_buttons()
            return False
        finally:
            QtWidgets.QApplication.restoreOverrideCursor()
        pts = [self.item.mapToScene(QtCore.QPointF(x, y)) for x, y in self.corners]
        self._found_item = self.scene.addPolygon(QtGui.QPolygonF(pts), cosmetic_pen(COLOR_FOUND, 2))
        self._found_item.setZValue(11)
        r = 6
        for k, p in enumerate(pts):  # the corners, numbered in the plate's click order
            mark = self.scene.addEllipse(-r, -r, 2 * r, 2 * r, cosmetic_pen(COLOR_FOUND, 2))
            mark.setFlag(QtWidgets.QGraphicsItem.ItemIgnoresTransformations)
            mark.setPos(p)
            label = QtWidgets.QGraphicsSimpleTextItem(str(k + 1), mark)
            label.setBrush(QtGui.QBrush(COLOR_FOUND))
            label.setPos(r + 1, -r - 14)
            mark.setZValue(12)
            self._marks.append(mark)
        self.status.setText("Corners found (green). Check them against the riser edges (wheel = zoom), then “Use "
                            "these corners”; or “Redraw box” / drag another box; or turn the photo again.")
        self.status.setStyleSheet("color: #18802a; font-weight: bold;")
        self._update_buttons()
        return True

    def _update_instruction(self) -> None:
        self.instruction.setText(
            "Find the corners of the riser (sample area) from its edges. 1. Turn the photo with the slider until the "
            "plate is upright: tab up, its edges along the dashed lines. 2. Drag a box close around the riser: each "
            "side a few pixels outside its edge (the edge is looked for just inside the box line). The corners found "
            "are drawn in green: check them, then “Use these corners” (they can still be dragged on the photo). "
            "Wheel = zoom, middle drag = pan, right click = whole photo.")

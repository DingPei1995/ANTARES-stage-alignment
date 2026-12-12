"""Find the riser corners on a plate photo from a box drawn around it (alignment.riser_edges).

Opened after a top-view plate photo is opened (Samples from a photo):
1. the user turns the photo until the plate is upright (tab up, its edges along x and y): 90° buttons and a fine
   angle;
2. the user drags a box hugging the riser (the sample area);
3. on release the program finds the four corners from the riser edges near the box sides; found, the window closes
   and the photo window places them (the user checks them, drags them, or discards them and clicks by hand).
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

        left = QtWidgets.QPushButton("Turn 90° left")
        left.clicked.connect(lambda: self.set_angle(self.angle() - 90))
        right = QtWidgets.QPushButton("Turn 90° right")
        right.clicked.connect(lambda: self.set_angle(self.angle() + 90))
        self.fine = QtWidgets.QDoubleSpinBox()
        self.fine.setRange(-45.0, 45.0)
        self.fine.setDecimals(1)
        self.fine.setSingleStep(0.5)
        self.fine.setSuffix(" °")
        self.fine.setToolTip("Fine turn: until the riser edges run along the dashed grid lines")
        self.fine.valueChanged.connect(self._turn)
        self._quarter = 0  # number of 90° turns (clockwise on screen)
        self.manual_btn = QtWidgets.QPushButton("Click corners by hand")
        self.manual_btn.setToolTip("Close this window and click the four corners on the photo, as before")
        self.manual_btn.clicked.connect(self.reject)
        self.status = QtWidgets.QLabel()
        self.status.setWordWrap(True)

        row = QtWidgets.QHBoxLayout()
        row.addWidget(QtWidgets.QLabel("<b>1. Turn the photo:</b>"))
        row.addWidget(left)
        row.addWidget(right)
        row.addWidget(QtWidgets.QLabel("fine"))
        row.addWidget(self.fine)
        row.addStretch(1)
        row.addWidget(self.manual_btn)
        box = QtWidgets.QVBoxLayout(self)
        box.addWidget(self.instruction)
        box.addLayout(row)
        box.addWidget(self.view, 1)
        box.addWidget(self.status)
        self._grid: list = []
        self._turn()

    # -- turning ---------------------------------------------------------------------------------------------------
    def angle(self) -> float:
        """Rotation of the photo on screen, degrees (clockwise)."""
        return 90.0 * self._quarter + self.fine.value()

    def set_angle(self, degrees: float) -> None:
        q = int(np.round(degrees / 90.0))
        self._quarter = q % 4
        self.fine.blockSignals(True)
        self.fine.setValue(float(np.clip(degrees - 90.0 * q, -45.0, 45.0)))
        self.fine.blockSignals(False)
        self._turn()

    def _turn(self, *_) -> None:
        self.item.setRotation(self.angle())
        self.scene.setSceneRect(self.item.sceneBoundingRect())
        self._clear_box()
        self._draw_grid()
        self.view.fit()
        self._update_instruction()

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
        for it in (self._box_item, self._found_item):
            if it is not None:
                self.scene.removeItem(it)
        self._box_item = self._found_item = None
        self.box = self.corners = None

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
        """Find the corners for a box; found: accept (the window closes), else say why and wait for another box."""
        self.box = box
        if box.w < 20 or box.h < 20:
            self.status.setText("The box is too small: drag a box around the whole riser.")
            self.status.setStyleSheet("color: #c00000;")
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
            return False
        finally:
            QtWidgets.QApplication.restoreOverrideCursor()
        poly = QtGui.QPolygonF([self.item.mapToScene(QtCore.QPointF(x, y)) for x, y in self.corners])
        self._found_item = self.scene.addPolygon(poly, cosmetic_pen(COLOR_FOUND, 2))
        self._found_item.setZValue(11)
        self.accept()
        return True

    def _update_instruction(self) -> None:
        self.instruction.setText(
            "Find the corners of the riser (sample area) from its edges. 1. Turn the photo until the plate is upright: "
            "tab up, its edges along the dashed lines. 2. Drag a box close around the riser: each side a few pixels "
            "outside its edge (the edge is looked for just inside the box line). On release the corners are found "
            "and placed on the photo, where you can check and drag them. Wheel = zoom, middle drag = pan, right "
            "click = whole photo.")

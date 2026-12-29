"""
compass_dial.py — a dial with north at the top (V5.13, F504).

Qt's own dial has its nought at the foot. Set to a wind from the west-north-west
its mark stood at the east-south-east, right under a rose whose longest petal
said west-north-west, and to point it at the west gave an east wind. This one
reads as the rose and the map do: its mark is on the side the wind comes from,
and an arrow runs from there across the middle, the way it blows.

Its value is degrees clockwise from north, 0 to 359; keys, wheel and signals are
``QDial``'s.
"""

from __future__ import annotations

import math

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPen, QPolygonF
from PyQt6.QtWidgets import QDial

_FACE, _RIM, _INK = "#22322a", "#78909c", "#b0bec5"
_WIND, _HELD = "#b3e5fc", "#ffffff"
#: Room round the circle for its letters.
_ROOM = 15


class CompassDial(QDial):
    """A bearing, turned by hand."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setRange(0, 359)
        self.setWrapping(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    # ── the hand ─────────────────────────────────────────────────────────────

    def _follow(self, event) -> None:
        at = event.position()
        deg = math.degrees(math.atan2(at.x() - self.width() / 2.0,
                                      self.height() / 2.0 - at.y()))
        self.setSliderPosition(round(deg) % 360)

    def mousePressEvent(self, event):                        # noqa: N802 (Qt)
        if event.button() != Qt.MouseButton.LeftButton:
            event.ignore()
            return
        self.setSliderDown(True)
        self._follow(event)

    def mouseMoveEvent(self, event):                         # noqa: N802 (Qt)
        if self.isSliderDown():
            self._follow(event)

    def mouseReleaseEvent(self, event):                      # noqa: N802 (Qt)
        if self.isSliderDown():
            self._follow(event)
            self.setSliderDown(False)                 # says sliderReleased

    # ── the picture ──────────────────────────────────────────────────────────

    def paintEvent(self, _event):                            # noqa: N802 (Qt)
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.translate(self.width() / 2.0, self.height() / 2.0)
        r = min(self.width(), self.height()) / 2.0 - _ROOM
        p.setPen(QPen(QColor(_HELD if self.hasFocus() else _RIM),
                      2.0 if self.hasFocus() else 1.2))
        p.setBrush(QColor(_FACE))
        p.drawEllipse(QPointF(0, 0), r, r)

        font = self.font()
        font.setPixelSize(12)
        p.setFont(font)
        p.setPen(QColor(_INK))
        for i, letter in enumerate("NESW"):
            way = math.radians(90.0 * i)
            x, y = (r + 8) * math.sin(way), -(r + 8) * math.cos(way)
            p.drawText(QRectF(x - 8, y - 8, 16, 16),
                       Qt.AlignmentFlag.AlignCenter, letter)
        for i in range(16):
            p.save()
            p.rotate(22.5 * i)
            p.drawLine(QPointF(0, -r), QPointF(0, -r + (5 if i % 4 == 0 else 3)))
            p.restore()

        # The wind: in at the mark, and across the middle the way it blows.
        p.rotate(float(self.value()))
        p.setPen(QPen(QColor(_WIND), 2.4, Qt.PenStyle.SolidLine,
                      Qt.PenCapStyle.RoundCap))
        p.setBrush(QColor(_WIND))
        p.drawLine(QPointF(0, -r), QPointF(0, r * 0.45))
        p.drawPolygon(QPolygonF([QPointF(0, r * 0.62), QPointF(-5, r * 0.3),
                                 QPointF(5, r * 0.3)]))
        p.drawEllipse(QPointF(0, -r), 4.5, 4.5)
        p.end()

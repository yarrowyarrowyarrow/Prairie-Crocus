"""
yard_sketch_view.py — the small drawing of the yard from above: what the
plants will cover, or what a hose reaches (F408, V5.03;
docs/plans/V5.03-the-design-tab-in-pictures.md).

Design principle P5 — see docs/DESIGN_PHILOSOPHY.md.

``yard_sketch`` says what is where; this draws it, in one of two ways:

* **cover**: the ground to be planted in the colour of bare earth, and the
  plants as wide as they grow in green over it. What is left brown is bare.
* **reach**: each plant by the hose it takes from the nearest spigot, blue
  within the short one, pale within the long one, grey past both, with both
  hoses' reach drawn round each spigot.

It is a sketch to read at a glance, not a map: no words on it but its key's.
"""

from __future__ import annotations

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QColor, QPainter, QPainterPath, QPen, QPixmap, QPolygonF,
)
from PyQt6.QtWidgets import QSizePolicy

from src import glyphs
from src import picture_style as ps
from src.pictures import Picture, show_with_page
from src.yard_sketch import Sketch, from_taps

#: What is drawn on the lot, by ``height_map``'s looks: fill and edge.
_AREAS = {
    "building": ("#93a396", "#c9d6cb"), "path": ("#6f7a68", ""),
    "lawn": ("#33523a", ""), "water": (ps.WATER, ""),
    "other": ("#5f6f60", ""), "canopy": ("", "#6fae74"),
}
_LINES = {"built": "#93a396", "hedge": "#4f8a55", "line": "#6f7a68"}
#: Grown plants on the lot, and their edge: a planting reads as plants.
_LEAF, _LEAF_EDGE = ps.LEAF, "#3a7440"
_NEAR, _MIDDLE_, _PAST = ps.WATER, "#9cc4ea", ps.FAR


def hose_inks() -> tuple:
    """The three colours of :meth:`YardSketch.show_reach`, for its key."""
    return _NEAR, _MIDDLE_, _PAST


class YardSketch(Picture):
    """See the module notes. The height follows the yard's own shape between
    ``least`` and ``most`` pixels."""

    PAD = 6

    def __init__(self, parent=None, *, least: int = 96, most: int = 190):
        super().__init__(parent)
        self._least, self._most = least, most
        self._at = Sketch()
        self._hoses: tuple = ()
        self._kept = None
        policy = self.sizePolicy()
        policy.setVerticalPolicy(QSizePolicy.Policy.Preferred)
        policy.setHeightForWidth(True)
        self.setSizePolicy(policy)
        self.setMinimumWidth(110)

    def show_cover(self, at: Sketch, words: str) -> None:
        self._show(at, (), words)

    def show_reach(self, at: Sketch, hoses: tuple, words: str) -> None:
        """``hoses``: the short and the long hose, in metres."""
        self._show(at, tuple(hoses), words)

    def _show(self, at: Sketch, hoses: tuple, words: str) -> None:
        self._at, self._hoses, self._kept = at, hoses, None
        self.say(words)
        self.setToolTip(words)
        show_with_page(self, not at.empty)
        self.updateGeometry()
        self.update()

    def heightForWidth(self, width: int) -> int:         # noqa: N802 (Qt)
        if self._at.empty:
            return 1
        shape = self._at.height_m / self._at.width_m
        return int(max(self._least, min(self._most, width * shape
                                        + 2 * self.PAD)))

    def sizeHint(self):                                  # noqa: N802 (Qt)
        from PyQt6.QtCore import QSize
        return QSize(200, self.heightForWidth(max(self.width(), 200)))

    # ── Drawing ──────────────────────────────────────────────────────────

    def paintEvent(self, _event):                        # noqa: N802 (Qt)
        if self._at.empty:
            return
        ratio = self.devicePixelRatioF()
        if self._kept is None or self._kept.size() != self.size() * ratio:
            # A park is two thousand discs: drawn once a size, not once a
            # paint (a scroll paints it again and again).
            pix = QPixmap(self.size() * ratio)
            pix.setDevicePixelRatio(ratio)
            pix.fill(Qt.GlobalColor.transparent)
            p = QPainter(pix)
            p.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            self._draw(p)
            p.end()
            self._kept = pix
        QPainter(self).drawPixmap(0, 0, self._kept)

    def _fit(self) -> tuple:
        """``(scale, left, top)``: metres to pixels, the lot in the middle."""
        a = self._at
        w, h = self.width() - 2 * self.PAD, self.height() - 2 * self.PAD
        k = min(w / a.width_m, h / a.height_m)
        return (k, (self.width() - a.width_m * k) / 2,
                (self.height() - a.height_m * k) / 2)

    def _draw(self, p: QPainter) -> None:
        a = self._at
        k, left, top = self._fit()

        def at(x, y) -> QPointF:
            return QPointF(left + x * k, top + y * k)

        def shape(*rings) -> QPainterPath:
            path = QPainterPath()
            path.setFillRule(Qt.FillRule.OddEvenFill)
            for ring in rings:
                path.addPolygon(QPolygonF([at(x, y) for x, y in ring]))
                path.closeSubpath()
            return path

        reach = bool(self._hoses)
        p.setPen(Qt.PenStyle.NoPen)
        if a.lot:
            p.fillPath(shape(a.lot), QColor("#2a3f2c"))
        for rings in a.ground:
            p.fillPath(shape(*rings),
                       QColor("#33482f" if reach else ps.BARE))
        areas = [x for x in a.areas if x[0] in _AREAS and x[0] != "canopy"]
        for look, ring in areas:
            if look != "building":
                p.fillPath(shape(ring), QColor(_AREAS[look][0]))
        for look, pts in a.lines:
            p.setPen(QPen(QColor(_LINES.get(look, _LINES["line"])),
                          2.4 if look == "hedge" else 1.2))
            p.drawPolyline(QPolygonF([at(x, y) for x, y in pts]))
        self._plants(p, at, k, reach)
        for look, ring in areas:
            if look == "building":
                p.setPen(QPen(QColor(_AREAS[look][1]), 1))
                p.setBrush(QColor(_AREAS[look][0]))
                p.drawPath(shape(ring))
        if a.lot:
            p.setPen(QPen(QColor(ps.HEAD), 1.2))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawPath(shape(a.lot))
        if reach:
            self._taps(p, at, k, shape(a.lot))

    def _plants(self, p, at, k: float, reach: bool) -> None:
        a = self._at
        # At a few pixels an edge is all there would be of a plant.
        def edge(r, colour):
            return (QPen(QColor(colour), 0.7) if r * k >= 2.2
                    else QPen(Qt.PenStyle.NoPen))
        if not reach:
            p.setBrush(QColor(_LEAF))
            for x, y, r in a.discs:
                p.setPen(edge(r, _LEAF_EDGE))
                c = max(0.8, r * k)
                p.drawEllipse(at(x, y), c, c)
            return
        short, long_ = self._hoses
        far = from_taps(a) or [1e9] * len(a.discs)
        # The hose reaches a plant's foot: a dot where it stands, one size
        # for all, so a wide tree does not hide the bed it shades.
        dot = max(1.3, min(3.2, 0.32 * k))
        p.setPen(Qt.PenStyle.NoPen)
        for (x, y, _r), d in sorted(zip(a.discs, far), key=lambda i: -i[1]):
            p.setBrush(QColor(_NEAR if d <= short else
                              _MIDDLE_ if d <= long_ else _PAST))
            p.drawEllipse(at(x, y), dot, dot)

    def _taps(self, p, at, k: float, lot: QPainterPath) -> None:
        p.save()
        if self._at.lot:                       # a hose's reach, in the yard
            p.setClipPath(lot)
        p.setBrush(Qt.BrushStyle.NoBrush)
        for r, ink in zip(self._hoses, (_NEAR, _MIDDLE_)):
            pen = QPen(QColor(ink), 1.4, Qt.PenStyle.CustomDashLine)
            pen.setDashPattern([4, 3])
            p.setPen(pen)
            for x, y in self._at.taps:
                p.drawEllipse(at(x, y), r * k, r * k)
        p.restore()
        for x, y in self._at.taps:
            c = at(x, y)
            p.setPen(QPen(QColor(ps.CARD), 1.5))
            p.setBrush(QColor(ps.INK))
            p.drawEllipse(c, 8, 8)
            glyphs.drop(p, QRectF(c.x() - 6, c.y() - 6.5, 12, 12), "#1f6fc4")

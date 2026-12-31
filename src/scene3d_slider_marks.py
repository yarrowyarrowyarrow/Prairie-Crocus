"""
scene3d_slider_marks.py — the line of marks under a 3D-preview slider, and its
words over the handle while it is dragged (V3.99, F315).

What the marks say is ``scene3d_marks`` (Qt-free, tested on its own); this
paints it. The slider stays a plain ``QSlider``: a dozen places in
``scene3d_window`` read and set ``_year``, ``_month`` and ``_hour``, so the
marks are a strip *beside* it in a small column (``marked``), placed from the
slider's own groove so a tick sits under the handle at its value whatever the
style draws.

The strip's words are at least 12 px (the window's stylesheet may make them
its own 13) in its secondary text colour, #90a4ae on the dark surface, about
6:1: the floors the smoke test reads off the real window. A daylight band (Time of day) is a quiet warm line, not a fill: it says
where the sun is up without a second slider's worth of colour.
"""

from __future__ import annotations

from PyQt6.QtCore import QPoint, QRectF, Qt
from PyQt6.QtGui import QColor, QFont, QFontMetricsF, QPainter, QPen
from PyQt6.QtWidgets import (
    QSlider, QStyle, QStyleOptionSlider, QToolTip, QVBoxLayout, QWidget,
)

from src import scene3d_marks

_TEXT = QColor("#90a4ae")
_TICK = QColor("#90a4ae")
_DAY = QColor("#e0b84a")
_NIGHT = QColor("#34495e")

#: Where the words begin, under the ticks, and the strip's height: a line of
#: words with its tails (at 20 the g of "grown" was cut, V5.22).
_WORDS_AT = 6
_STRIP_H = 23


class MarkStrip(QWidget):
    """Ticks (and words, where they fit) under ``slider``'s values."""

    def __init__(self, slider: QSlider, parent=None):
        super().__init__(parent)
        self._slider = slider
        self._marks: list = []          # [(value, text)], words kept in order
        self._band = None               # (lo, hi) in slider values, or None
        font = QFont(self.font())
        font.setPixelSize(12)
        self.setFont(font)
        self.setFixedHeight(_STRIP_H)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        slider.rangeChanged.connect(lambda *_: self.update())

    def set_marks(self, marks: list, band=None) -> None:
        self._marks = list(marks or [])
        self._band = band
        self.update()

    def marks(self) -> list:
        return list(self._marks)

    def band(self):
        return self._band

    # ── geometry ──────────────────────────────────────────────────────────
    def x_of(self, value: float) -> float:
        """The handle's centre at ``value``, in this strip's coordinates."""
        s = self._slider
        opt = QStyleOptionSlider()
        s.initStyleOption(opt)
        style = s.style()
        groove = style.subControlRect(QStyle.ComplexControl.CC_Slider, opt,
                                      QStyle.SubControl.SC_SliderGroove, s)
        handle = style.subControlRect(QStyle.ComplexControl.CC_Slider, opt,
                                      QStyle.SubControl.SC_SliderHandle, s)
        lo, hi = s.minimum(), s.maximum()
        # A StepSlider's marks are values (a year, a month) along a track of
        # positions (V4.11, F324/F325); a plain slider's are its own.
        if hasattr(s, "position_of"):
            value = s.position_of(value)
        frac = 0.0 if hi == lo else (float(value) - lo) / (hi - lo)
        frac = max(0.0, min(1.0, frac))
        room = max(0, groove.width() - handle.width())
        x = groove.left() + handle.width() / 2.0 + frac * room
        return float(s.mapTo(self.parentWidget(), QPoint(int(round(x)), 0)).x()
                     - self.x()) if self.parentWidget() else x

    def placed(self) -> list:
        """``[(x, text, left or None)]``: where each mark's tick and words go."""
        fm = QFontMetricsF(self.font())
        xs = [self.x_of(v) for v, _t in self._marks]
        widths = [fm.horizontalAdvance(t) for _v, t in self._marks]
        lefts = scene3d_marks.fit_labels(xs, widths, float(self.width()))
        return [(x, t, left) for x, (_v, t), left in zip(xs, self._marks, lefts)]

    # ── painting ──────────────────────────────────────────────────────────
    def paintEvent(self, _ev):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        if self._band is not None:
            lo, hi = self._band
            x0, x1 = self.x_of(self._slider.minimum()), self.x_of(
                self._slider.maximum())
            p.setPen(QPen(_NIGHT, 2))
            p.drawLine(int(x0), 1, int(x1), 1)
            if hi > lo:
                p.setPen(QPen(_DAY, 3))
                p.drawLine(int(self.x_of(lo)), 1, int(self.x_of(hi)), 1)
        fm = QFontMetricsF(self.font())
        for x, text, left in self.placed():
            p.setPen(QPen(_TICK, 1))
            p.drawLine(int(round(x)), 0, int(round(x)), 5)
            if left is None:
                continue
            p.setPen(_TEXT)
            p.drawText(QRectF(left, _WORDS_AT, fm.horizontalAdvance(text) + 1,
                              _STRIP_H - _WORDS_AT),
                       Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop,
                       text)
        p.end()


def marked(slider: QSlider, strip: MarkStrip) -> QWidget:
    """The slider with its strip under it, as one widget for a row."""
    box = QWidget()
    col = QVBoxLayout(box)
    col.setContentsMargins(0, 0, 0, 0)
    col.setSpacing(0)
    col.addWidget(slider)
    col.addWidget(strip)
    return box


class TimeMarks:
    """The marks of a window's Year, Time of year and Time of day sliders,
    and their words over the handle. ``place`` moves the daylight band when
    the yard or the month does; it is cheap to call on every slider tick."""

    def __init__(self, year: QSlider, month: QSlider, hour: QSlider):
        self.year, self.month, self.hour = (
            MarkStrip(year), MarkStrip(month), MarkStrip(hour))
        self.year.set_marks(scene3d_marks.year_marks())
        self.month.set_marks(scene3d_marks.season_marks())
        self._hour = hour
        self._key = None
        self.daylight = None
        year.setAccessibleDescription(scene3d_marks.describe("year"))
        month.setAccessibleDescription(scene3d_marks.describe("month"))
        follow_handle(year, lambda v: scene3d_marks.readout(
            "year", v, month.value()))
        follow_handle(month, lambda v: scene3d_marks.readout("month", v))
        follow_handle(hour, lambda v: scene3d_marks.readout(
            "hour", v, month.value(), self.daylight))

    def place(self, origin, month: int) -> None:
        """When the sun is up at ``origin`` (the scene's ``{"lat", "lng"}``)
        in ``month``: the band, its two clock times and noon."""
        o = origin or {}
        key = (o.get("lat"), o.get("lng"), int(month))
        if key == self._key:
            return
        self._key = key
        self.daylight = scene3d_marks.daylight(*key)
        self.hour.set_marks(scene3d_marks.day_marks(*key), self.daylight)
        self._hour.setAccessibleDescription(
            scene3d_marks.describe("hour", key[2], self.daylight))


def follow_handle(slider: QSlider, words) -> None:
    """While ``slider`` is dragged, say ``words(value)`` just over its handle
    (a tooltip, so it never covers the picture and leaves when you let go)."""

    def _say(*_):
        if not slider.isSliderDown():
            return
        opt = QStyleOptionSlider()
        slider.initStyleOption(opt)
        handle = slider.style().subControlRect(
            QStyle.ComplexControl.CC_Slider, opt,
            QStyle.SubControl.SC_SliderHandle, slider)
        at = slider.mapToGlobal(QPoint(handle.center().x(), handle.top() - 30))
        QToolTip.showText(at, words(slider.value()), slider)

    slider.sliderPressed.connect(_say)
    slider.valueChanged.connect(_say)
    slider.sliderReleased.connect(QToolTip.hideText)

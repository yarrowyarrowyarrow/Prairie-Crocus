"""
step_slider.py — a slider over a track of values (V4.11, F324 and F325).

``time_track`` says where the Year and Time of year sliders spend their
length: a tuple of values, one per position, a value repeated as often as it
is wide. This is the ``QSlider`` that walks it. ``value()`` and
``setValue()`` speak in the track's values (a year, a month), so the dozen
places that read and set the 3D window's ``_year`` and ``_month`` keep working
unchanged; the positions are the slider's own business.

``stepped`` is emitted only when the value changes, not on every position
inside one month's run, so dragging across July does not rebuild July's
scene six times. The arrow keys, Page Up and Page Down move a whole value at
a time, whatever its width.
"""

from __future__ import annotations

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import QSlider

from src.time_track import position_of


class StepSlider(QSlider):
    """A horizontal slider whose positions show ``track``'s values."""

    #: The value (a year, a month) changed.
    stepped = pyqtSignal(int)

    def __init__(self, track: tuple, value=None, parent=None):
        super().__init__(Qt.Orientation.Horizontal, parent)
        self._track = tuple(track)
        self._shown = None
        super().setRange(0, len(self._track) - 1)
        super().setValue(position_of(self._track,
                                     self._track[0] if value is None else value))
        self._shown = self.value()
        super().valueChanged.connect(self._moved)

    # ── the track ─────────────────────────────────────────────────────────
    def track(self) -> tuple:
        return self._track

    def set_track(self, track: tuple) -> None:
        """Lay a new track under the slider (the design changed what
        flowers), keeping the value shown. Quiet: the value is the same."""
        track = tuple(track)
        if not track or track == self._track:
            return
        keep = self.value()
        blocked = self.blockSignals(True)
        self._track = track
        super().setRange(0, len(track) - 1)
        super().setValue(position_of(track, keep))
        self.blockSignals(blocked)
        self._shown = self.value()
        self.update()

    def position_of(self, value) -> int:
        """The position that shows ``value`` (``MarkStrip`` places its ticks
        by it)."""
        return position_of(self._track, value)

    # ── the value, in the track's terms ───────────────────────────────────
    def value(self) -> int:                              # noqa: D102
        pos = max(0, min(len(self._track) - 1, super().value()))
        return int(self._track[pos])

    def setValue(self, value) -> None:                   # noqa: N802
        if value is None:
            return
        if self._shown is not None and int(value) == self.value():
            return
        super().setValue(position_of(self._track, int(value)))
        if self.signalsBlocked():          # set quietly: nothing to announce
            self._shown = self.value()

    def _moved(self, _pos: int) -> None:
        v = self.value()
        if v != self._shown:
            self._shown = v
            self.stepped.emit(v)

    # ── the keys move a value at a time ───────────────────────────────────
    def keyPressEvent(self, ev):                         # noqa: N802
        step = {Qt.Key.Key_Right: 1, Qt.Key.Key_Up: 1, Qt.Key.Key_PageUp: 1,
                Qt.Key.Key_Left: -1, Qt.Key.Key_Down: -1,
                Qt.Key.Key_PageDown: -1}.get(ev.key())
        if step is None:
            if ev.key() in (Qt.Key.Key_Home, Qt.Key.Key_End):
                v = self._track[0 if ev.key() == Qt.Key.Key_Home else -1]
                super().setValue(position_of(self._track, v))
                return
            super().keyPressEvent(ev)
            return
        self.step_by(step)

    def step_by(self, step: int) -> None:
        """To the next value along the track (``step`` 1) or back (-1)."""
        order = []
        for v in self._track:
            if not order or order[-1] != v:
                order.append(v)
        i = order.index(self.value())
        j = max(0, min(len(order) - 1, i + (1 if step > 0 else -1)))
        super().setValue(position_of(self._track, order[j]))

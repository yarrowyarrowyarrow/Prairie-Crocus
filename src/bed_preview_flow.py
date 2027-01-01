"""
bed_preview_flow.py — new beds on the map, and the line above it that asks
which to keep (F567, V5.29).

*Plan my yard*, asked for new beds, comes here before it plans. The beds are
drawn on the map (``html/map/15-bed-preview.js``) over whatever a person has it
showing, and a strip above it says what they come to: *Plant these*, *Other
beds*, *Smaller*, *Bigger*, and a tick for each bed, which a click on the bed
moves too. Nothing is in the design until *Plant these*, and then the beds and
their plants are one step to undo (``generation._render``). ✕ and Escape close
it and leave the map as it was.

**It follows the design.** What nobody had drawn, the beds could not go round:
draw the driveway with the beds showing, and once the edits pause they are laid
again beside it, the sizes, the set and what was left out as they were
(``follow_design.request_sync``, and :data:`DELAY_MS`). New and Open put it
away (``opened_design.put_away``).

A strip in the map's column, beside the map and never in it, as ``plan_bar`` is
and for its reason; put there the first time it is wanted.
"""

from __future__ import annotations

from typing import Callable

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtWidgets import (
    QCheckBox, QFrame, QHBoxLayout, QLabel, QPushButton, QSizePolicy,
    QVBoxLayout,
)

from src import bed_preview
from src.plan_bar import BUTTON

#: After the last edit, before the beds are laid again: as long as the 3D view
#: waits (``follow_design.DELAY_MS``).
DELAY_MS = 400

_MAIN = BUTTON + ("QPushButton { background: #2e7d32; font-weight: bold; }")
#: What the beds may lie on, for nobody has drawn it: (the words, where to draw
#: it). The first until a driveway is drawn.
_HINTS = (("Untick any that cover a driveway or a gate.",
           "Or draw it (Placement, Yard, Driveway) and the beds go round it."),
          ("Untick any that cover a gate.",
           "Or draw the way in (Placement, Yard, Path) and the beds go round "
           "it."))


class BedBar(QFrame):
    """The strip: what the beds come to, a tick for each, and four things to
    do with them."""

    plant = pyqtSignal()
    other = pyqtSignal()
    sized = pyqtSignal(bool)            #: whether bigger
    ticked = pyqtSignal(int, bool)
    closed = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("bedBar")
        self.setAccessibleName("New beds")
        self.setStyleSheet(
            "QFrame#bedBar { background: #1e2e1e; "
            "border-bottom: 1px solid #2e4a2e; }"
            "QLabel { color: #e8f5e9; font-size: 13px; }"
            "QCheckBox { color: #e8f5e9; font-size: 13px; }")
        col = QVBoxLayout(self)
        col.setContentsMargins(10, 4, 10, 4)
        col.setSpacing(2)
        top, row = QHBoxLayout(), QHBoxLayout()
        col.addLayout(top)
        col.addLayout(row)
        self.label = QLabel("")
        top.addWidget(self.label, 1)
        close = self.close_button = QPushButton("✕")
        close.setFlat(True)
        close.setFixedWidth(24)
        close.setAccessibleName("Close without planting")
        close.setToolTip("Close without planting. Nothing is kept.")
        close.setStyleSheet("QPushButton { color: #b0c4b0; border: none; "
                            "font-size: 13px; }"
                            "QPushButton:focus { border: 2px solid #ffe082; }")
        close.clicked.connect(self.closed)
        top.addWidget(close)
        self._ticks = QHBoxLayout()
        self.ticks: list = []
        row.addLayout(self._ticks)
        self.hint = QLabel("")
        # Beside the buttons where there is room, else on lines of its own
        # width: at 150% on a small laptop the map's column is some 590 px,
        # and the strip would have run off it, *Bigger* first.
        self.hint.setWordWrap(True)
        self.hint.setSizePolicy(QSizePolicy.Policy.Ignored,
                                QSizePolicy.Policy.Preferred)
        row.addWidget(self.hint, 1)
        self.buttons = {}
        for text, pressed, tip in (
                ("Plant these", self.plant.emit,
                 "Keep the ticked beds and plant them. One Undo takes it all "
                 "back."),
                ("Other beds", self.other.emit,
                 "Beds of another shape, about as big."),
                ("Smaller", lambda: self.sized.emit(False),
                 "Less bed, more lawn."),
                ("Bigger", lambda: self.sized.emit(True),
                 "More bed, less lawn.")):
            b = QPushButton(text)
            b.setStyleSheet(BUTTON if self.buttons else _MAIN)
            b.setToolTip(tip)
            b.clicked.connect(lambda _c=False, do=pressed: do())
            row.addWidget(b)
            self.buttons[text] = b
        self.hide()

    def say(self, preview, busy: bool = False) -> None:
        """What ``preview`` holds now; while it is planted (``busy``), nothing
        to press."""
        self.label.setText("Planting…" if busy else preview.words())
        while len(self.ticks) > len(preview.beds):
            gone = self.ticks.pop()
            self._ticks.removeWidget(gone)
            gone.deleteLater()
        while len(self.ticks) < len(preview.beds):
            i = len(self.ticks)
            box = QCheckBox(str(i + 1))
            box.setAccessibleName(f"Keep bed {i + 1}")
            box.clicked.connect(lambda on, n=i: self.ticked.emit(n, on))
            self._ticks.addWidget(box)
            self.ticks.append(box)
        for box, on in zip(self.ticks, preview.on):
            box.setChecked(on)
            box.setEnabled(not busy)
        words, tip = _HINTS[bool(preview.drive)]
        self.hint.setText(words)
        self.hint.setToolTip(tip)
        self.hint.setVisible(bool(preview.beds) and not busy)
        for text, can in (("Plant these", any(preview.on)),
                          ("Other beds", preview.can_differ()),
                          ("Smaller", preview.can(False)),
                          ("Bigger", preview.can(True))):
            self.buttons[text].setEnabled(can and not busy)
        self.close_button.setEnabled(not busy)

    def keyPressEvent(self, event):                        # noqa: N802
        if event.key() == Qt.Key.Key_Escape:
            if self.close_button.isEnabled():
                self.closed.emit()
            return
        super().keyPressEvent(event)


class Showing:
    """New beds on the map of ``main``, until they are planted or closed."""

    def __init__(self, main, preview, plant: Callable):
        self.main, self.preview, self._plant = main, preview, plant
        self.busy = False
        self.spots: list = []
        self.bar = bar = _bar(main)
        self._wired = [(bar.plant, self.plant), (bar.other, self.other),
                       (bar.sized, self.size), (bar.ticked, self.tick),
                       (bar.closed, self.close),
                       (main.map_widget.bridge.map_clicked, self.clicked)]
        for signal, slot in self._wired:
            signal.connect(slot)
        self._timer = QTimer(bar)
        self._timer.setSingleShot(True)
        self._timer.setInterval(DELAY_MS)
        self._timer.timeout.connect(self._again)
        plan = getattr(main, "plan_bar", None)
        self._over = plan if plan is not None and plan.isVisible() else None
        if self._over is not None:
            self._over.hide()           # one line above the map at a time
        self.draw(look=True)
        bar.show()
        bar.buttons["Plant these"].setFocus()

    def draw(self, look: bool = False) -> None:
        self.spots = self.preview.spots()
        self.bar.say(self.preview, self.busy)
        self.main.map_widget.run_js(bed_preview.show(
            self.spots, look=look, fade=bool(self.preview.replacing)))

    # ── What a person does ───────────────────────────────────────────────

    def plant(self) -> None:
        if not self.busy and any(self.preview.on):
            self.set_busy(True)
            self._plant(self.preview)

    def other(self) -> None:
        self.preview.other()
        self.draw(look=True)

    def size(self, bigger: bool) -> None:
        self.preview.size(bigger)
        self.draw(look=True)

    def tick(self, i: int, on: bool) -> None:
        self.preview.tick(i, on)
        self.draw()

    def clicked(self, lat: float, lng: float) -> None:
        i = bed_preview.spot_at(self.spots, lat, lng)
        if i is not None and not self.busy:
            self.tick(i, not self.preview.on[i])

    def close(self) -> None:
        """Off the map, and the last plan's line back above it."""
        self._timer.stop()
        for signal, slot in self._wired:
            try:
                signal.disconnect(slot)
            except (TypeError, RuntimeError):              # already gone
                pass
        self.main.map_widget.run_js(bed_preview.clear())
        self.bar.hide()
        if getattr(self.main, "_bed_preview", None) is self:
            self.main._bed_preview = None
        if self._over is not None:
            self._over.show()
            self._over.follow(getattr(self.main, "_project", None))

    # ── What happens round it ────────────────────────────────────────────

    def set_busy(self, busy: bool) -> None:
        """While the plan is made the beds stay, and nothing can be pressed."""
        self.busy = busy
        self.bar.say(self.preview, busy)

    def follow(self) -> None:
        if not self.busy:
            self._timer.start()

    def _again(self) -> None:
        """From a timer, so nothing may escape."""
        try:
            if self.busy or not self.preview.read(self.main._project):
                return
            if self.preview.beds:
                self.draw()
            else:
                self.close()            # the yard has no room for one now
        except Exception:                                  # noqa: BLE001
            self.close()


def _bar(main) -> BedBar:
    bar = getattr(main, "bed_bar", None)
    if bar is None:
        bar = main.bed_bar = BedBar(main)
        # Under the plan's own line, which never leaves the map's column. The
        # map does: with the 3D beside it, it is in a splitter.
        col = main.plan_bar.parentWidget().layout()
        col.insertWidget(col.indexOf(main.plan_bar) + 1, bar)
    return bar


# ── What the rest of the app calls ───────────────────────────────────────

def begin(main, preview, plant: Callable) -> None:
    """Show ``preview``'s beds; ``plant(preview)`` when they are to be kept.
    A tool in hand is put down: a click on a bed is for the bed."""
    put_away(main)
    main._cancel_draw()
    main._bed_preview = Showing(main, preview, plant)


def put_away(main) -> None:
    showing = getattr(main, "_bed_preview", None)
    if showing is not None:
        showing.close()


def set_busy(main, busy: bool) -> None:
    showing = getattr(main, "_bed_preview", None)
    if showing is not None:
        showing.set_busy(busy)


def request(main) -> None:
    """The design changed, or was undone."""
    showing = getattr(main, "_bed_preview", None)
    if showing is not None:
        showing.follow()

"""
src/live_refresh.py — a read-out that follows the design (V3.05).

Five pages opened on a button and an empty box: Analysis › Habitat, and Planning
› Effort, Wildlife, Harvest and Water. Each panel was already handed the placed
plants and structures on every edit, so the button only gated work the app
could do by itself, and its result did not follow the design: press it, add six
plants, and the page still described the old design without saying so. The
V3.05 surface audit counted them; ``analysis_panel.set_placed_plants`` had
already named the class ("the V2.42 stale-list bug") and moved three other
read-outs off their buttons one release at a time.

:class:`LiveRefresh` is the rule in one place. A tab widget's pages are paired
with the function that fills each; the current page is refilled when its panel
comes on screen, when the page becomes current, and when :meth:`LiveRefresh.poke`
says an input changed. A page nobody is looking at is not computed (some of
these warm photographs or walk the edge layer), and a burst of edits (a
community of eight placed at once) is one refill, not eight.

**A page that comes up unfilled is filled before it is drawn** (V5.04). It was
filled 150 ms after, by the edits' timer, so for a third of a second Through
the year said "Nothing in flower" of a yard with 141 plants, and then drew one
frame with its cards squashed (:func:`settle`). A page already filled since the
last edit is only looked over again behind the timer: not every input pokes.
"""

from __future__ import annotations

from typing import Callable

from PyQt6.QtCore import QCoreApplication, QEvent, QObject, Qt, QTimer
from PyQt6.QtWidgets import QTabWidget, QWidget

#: Long enough to fold a burst of edits into one refill, short enough that the
#: page has changed by the time the eye gets back to it.
DELAY_MS = 150

#: As deep as a page nests what can ask for more room (page, card, stack, a
#: month's part, its row of tiles), with some to spare; one with nothing to do
#: costs nothing.
_PASSES = 8


def settle(page: QWidget) -> None:
    """Show what was just put on ``page`` and give it its size, now. Qt does
    both by events of their own and may draw a frame between them: the
    Overview's first was every card at a third of its height. A row of
    photographs that finds its height from its width asks its card for more,
    and the card the page, a turn each: hence the passes."""
    for w in page.findChildren(QWidget):
        parent = w.parentWidget()
        if (parent is not None and parent.isVisible() and not w.isWindow()
                and w.isHidden() and not w.testAttribute(
                    Qt.WidgetAttribute.WA_WState_ExplicitShowHide)):
            w.show()
    for _ in range(_PASSES):
        QCoreApplication.sendPostedEvents(
            None, QEvent.Type.LayoutRequest.value)


class LiveRefresh(QObject):
    """Refill the page on screen when it shows or its inputs change."""

    def __init__(self, owner: QWidget, tabs: QTabWidget,
                 pages: dict, delay_ms: int = DELAY_MS):
        super().__init__(owner)
        self._owner = owner
        self._tabs = tabs
        self._pages: dict = dict(pages)     # page widget → fill function
        self._filled: set = set()           # pages filled since the last edit
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.setInterval(delay_ms)
        self._timer.timeout.connect(self._run)
        tabs.currentChanged.connect(self._on_current)
        owner.installEventFilter(self)

    def move_to(self, owner: QWidget, tabs: QTabWidget, pages: dict) -> None:
        """The pages now live in ``tabs``, shown with ``owner``: watch there
        (V3.08: ``src/side_panel_layout.py`` moves built pages between strips,
        and Planning's went into Design)."""
        self._tabs.currentChanged.disconnect(self._on_current)
        self._owner.removeEventFilter(self)
        # Belong to the panel now watched, or the one left behind deletes this
        # filter while the new one still uses it: under Python 3.14 that
        # corrupted memory and the next test crashed (V3.67).
        self.setParent(owner)
        self._owner, self._tabs, self._pages = owner, tabs, dict(pages)
        self._filled.clear()
        tabs.currentChanged.connect(self._on_current)
        owner.installEventFilter(self)

    def _on_current(self, _index: int) -> None:
        self._came_up()

    def poke(self) -> None:
        """An input changed: what every page says is of the design before it."""
        self._filled.clear()
        self._timer.start()

    def _came_up(self) -> None:
        """A page may now be on screen: filled before it is drawn, unless it
        has been since the last edit."""
        if self._tabs.currentWidget() in self._filled:
            self._timer.start()
        else:
            self.fill_now()

    def eventFilter(self, obj, event) -> bool:                 # noqa: N802
        # Qt can deliver one last event while the panel and this filter are
        # being torn down. Reading a deleted wrapper raises RuntimeError there,
        # and an exception out of a Qt virtual ends the process wherever
        # main.py's handler is not installed: a Windows test run on Python 3.14
        # died on it with no summary (V3.67). ``_run`` already guarded the same.
        try:
            if obj is self._owner and event.type() == QEvent.Type.Show:
                self._came_up()
        except RuntimeError:            # deleted with its panel
            pass
        except Exception:               # noqa: BLE001
            # Tried again from the timer, whose slot's errors are reported
            # (src/slot_errors.py); this one would leave a Qt virtual.
            self._timer.start()
        return False

    def fill_now(self) -> bool:
        """Fill the current page at once, if it is on screen. Returns whether
        anything was filled (tests, and callers that cannot wait)."""
        self._timer.stop()
        return self._run()

    def _run(self) -> bool:
        try:
            if not self._owner.isVisible():
                return False
            page = self._tabs.currentWidget()
            fill: Callable | None = self._pages.get(page)
        except RuntimeError:            # the panel was deleted while queued
            return False
        if fill is None:
            return False
        fill()
        settle(page)
        self._filled.add(page)
        return True

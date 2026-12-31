"""
scene3d_lights_flow.py — which of an insect's flowers are lit, in the 3D
window's Fly door (V5.27, F565; docs/plans/V5.27-which-flowers-are-lit.md).

Design principle P5 — see docs/DESIGN_PHILOSOPHY.md (make the invisible
ecology visible: which flowers here are this insect's, all of them, one of
each kind, or for the person to find).

    The owner: *"As an insect I would like the option to toggle between all
    appropriate flowers being illuminated, one of each kind, or none lit
    up."*

One button with a list of three, which says the one chosen. It is the light
alone that changes: what the insect drinks from is the viewer's own
(``rebuildBeacons`` in ``html/scene3d/06-fly.js``) and the same in all three.
The choice is kept between sessions, and the page is told it with its other
settings, before the first flight (``Scene3DWindow.say_settings``).
"""

from __future__ import annotations

from PyQt6.QtCore import QSettings, Qt
from PyQt6.QtGui import QAction, QActionGroup
from PyQt6.QtWidgets import QMenu, QToolButton

from src.scene3d_doors import TOOL_STYLE

#: Kept between sessions, beside the insects' own switch (F535).
KEY = "viewer3d/fly_lights"

#: ``(what the page is told, words)``, as the list offers them.
CHOICES = (("all", "All flowers lit"),
           ("one", "One of each kind lit"),
           ("none", "No flowers lit"))
_WORDS = dict(CHOICES)


def chosen() -> str:
    """What was chosen last, or all of them."""
    kept = str(QSettings().value(KEY, "all") or "all")
    return kept if kept in _WORDS else "all"


def button(win) -> QToolButton:
    """The Fly door's list, on what was chosen last."""
    btn = QToolButton()
    btn.setAccessibleName("Which flowers are lit")
    btn.setToolTip(
        "Of the flowers in bloom that it drinks from, and the plants its "
        "caterpillars eat: light them all, one of each kind, or none")
    btn.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
    btn.setMinimumHeight(28)
    btn.setStyleSheet(TOOL_STYLE)
    menu = QMenu(btn)
    group = QActionGroup(menu)
    group.setExclusive(True)
    for key, words in CHOICES:
        act = QAction(words, menu)
        act.setCheckable(True)
        act.setData(key)
        act.triggered.connect(lambda _c=False, k=key: choose(win, k))
        group.addAction(act)
        menu.addAction(act)
    btn.setMenu(menu)
    _show(btn, chosen())
    win._lights_btn = btn
    return btn


def _show(btn: QToolButton, key: str) -> None:
    btn.setText(f"💡 {_WORDS[key]}")
    for act in btn.menu().actions():
        act.setChecked(act.data() == key)


def choose(win, key: str) -> None:
    """One of the three was picked: the picture follows at once, and the
    flight has the keyboard back, which the list had taken."""
    QSettings().setValue(KEY, key)
    _show(win._lights_btn, key)
    win.doors.fit()                    # its words are longer, or shorter
    say(win)
    win.viewer.setFocus(Qt.FocusReason.OtherFocusReason)


def say(win) -> None:
    """Tell the page."""
    win.viewer.set_bee_lights(chosen())

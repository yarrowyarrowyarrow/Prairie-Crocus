"""
scene3d_doors.py — the 3D window's strip: three doors, the moment, and the
chosen door's own tools (V4.03, F327; planned in
docs/plans/V4.02-three-doors.md).

Design principle P13 (a native planting has to be loved to survive: the bee
is what excites people) and P5 (each way of seeing shows what it needs) — see
docs/DESIGN_PHILOSOPHY.md.

    The owner: *"The amount of buttons and toggles is overwhelming. One way
    this can be broken down is by isolating features to specific use cases.
    1. simply viewing (could be side by side with the main map edit mode)
    2. walking as a person (this can include the planting/removing plants,
    catching creatures, exploring the different relationships in the garden)
    3. flying as a bug (this can include selecting the species)"*

Until V4.03 the window had two short rows, and Advanced tools added three
more, sorted by kind of control (*Tour:*, *Wildlife:*, *Edit:*) rather than by
what a person was doing: 8 controls and no bee, or 22. Now **row 1 is the same
in every door**: 👁 Look, 🚶 Walk, 🐝 Fly, then the moment (the V3.44 lists,
``Scene3DToolBar``'s ``WHEN`` group), then ⚙. **Row 2 is the chosen door's own
tools.** The ⚙ opens a third row for the exact year, month and hour and the
Detail (the owner's YD14). The doors are one choice, and the window is the
same with Advanced tools on or off (YD12).

Presentation only, like ``scene3d_toolbar``: it holds no viewer and no
project, and says which door was chosen (:attr:`DoorStrip.door_chosen`). The
window's glue (``scene3d_doors_flow``) puts each door's tools in its row and
decides what a door means.
"""

from __future__ import annotations

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import (
    QButtonGroup, QHBoxLayout, QPushButton, QStackedWidget, QToolButton,
    QVBoxLayout, QWidget,
)

LOOK, WALK, FLY = "look", "walk", "fly"

#: ``(key, words, name, tooltip)`` in the strip's order.
DOORS = (
    (LOOK, "👁 Look", "Look",
     "Look at the yard: from the street, from the house or from above, the "
     "Flyover, and pictures to save"),
    (WALK, "🚶 Walk", "Walk",
     "Walk through the yard as a person: look closer at a plant, plant one "
     "or take one out, catch an insect, see who is here"),
    (FLY, "🐝 Fly", "Fly",
     "Fly as a bee, butterfly or moth, and find the flowers it drinks from"),
)

#: The Fly door's sign follows the creature chosen.
FLY_SIGN = {"bee": "🐝", "butterfly": "🦋", "moth": "🌙"}

#: The doors read as one choice: the chosen one lit, the others plain.
_DOOR_STYLE = (
    "QPushButton { padding: 4px 12px; font-weight: 600; }"
    "QPushButton:checked { background: #3d7a3d; color: #ffffff;"
    " border: 1px solid #a5d6a7; }")

#: The window's stylesheet styles QPushButton; a QToolButton has to be told.
TOOL_STYLE = (
    "QToolButton { background: #24352b; color: #c8e6c9;"
    " border: 1px solid #3a5a3a; border-radius: 4px; padding: 4px 8px; }"
    "QToolButton:hover { border-color: #66bb6a; }"
    "QToolButton:checked { background: #2e5a2e; color: #e8f5e9;"
    " border-color: #66bb6a; }"
    "QToolButton::menu-indicator { subcontrol-position: right center; }")


class DoorStrip(QWidget):
    """Row 1 (the doors, the moment, ⚙), the doors' rows, and the ⚙'s row.

    ``moment`` is the widget that shows the moment (the window's ``WHEN``
    toolbar); the strip only places it.
    """

    #: A door was clicked, chosen or already open: ``LOOK``, ``WALK`` or
    #: ``FLY``. Clicking the open door again is a choice too (the Fly door
    #: takes you back into the flight from its overview).
    door_chosen = pyqtSignal(str)

    def __init__(self, parent: QWidget | None = None, *,
                 moment: QWidget | None = None):
        super().__init__(parent)
        root = QVBoxLayout(self)
        root.setContentsMargins(8, 2, 8, 2)
        root.setSpacing(4)

        row1 = QHBoxLayout()
        row1.setSpacing(6)
        self.door_buttons: dict = {}
        self._group = QButtonGroup(self)
        self._group.setExclusive(True)
        for key, words, name, tip in DOORS:
            btn = QPushButton(words)
            btn.setCheckable(True)
            btn.setAccessibleName(name)
            btn.setToolTip(tip)
            btn.setMinimumHeight(28)
            btn.setStyleSheet(_DOOR_STYLE)
            btn.clicked.connect(lambda _c=False, k=key: self.door_chosen.emit(k))
            self._group.addButton(btn)
            self.door_buttons[key] = btn
            row1.addWidget(btn)
        self.door_buttons[LOOK].setChecked(True)
        if moment is not None:
            row1.addSpacing(10)
            row1.addWidget(moment)
        row1.addStretch(1)
        self.fine_btn = QToolButton()
        self.fine_btn.setText("⚙")
        self.fine_btn.setCheckable(True)
        self.fine_btn.setAccessibleName("Exact time and detail")
        self.fine_btn.setToolTip(
            "The exact year, month and hour, and how much detail to draw")
        self.fine_btn.setMinimumSize(28, 28)
        self.fine_btn.setStyleSheet(TOOL_STYLE)
        self.fine_btn.toggled.connect(self._on_fine)
        row1.addWidget(self.fine_btn)
        root.addLayout(row1)

        self._rows = QStackedWidget(self)
        self._pages: dict = {}
        for key, _words, name, _tip in DOORS:
            page = QWidget()
            page.setAccessibleName(f"{name} tools")
            lay = QHBoxLayout(page)
            lay.setContentsMargins(0, 0, 0, 0)
            lay.setSpacing(6)
            self._rows.addWidget(page)
            self._pages[key] = (page, lay)
        root.addWidget(self._rows)

        self.fine_row = QWidget(self)
        self.fine_row.setAccessibleName("Exact time and detail")
        fine = QHBoxLayout(self.fine_row)
        fine.setContentsMargins(0, 0, 0, 0)
        self.fine_row.setVisible(False)
        root.addWidget(self.fine_row)

    # ── what the glue fills in ──────────────────────────────────────────────

    def row(self, door: str) -> QHBoxLayout:
        """The layout of ``door``'s own row, for the glue to fill."""
        return self._pages[door][1]

    def fine_layout(self) -> QHBoxLayout:
        return self.fine_row.layout()

    def finish(self) -> None:
        """Each row's tools from the left, the rest of the row empty."""
        for _page, lay in self._pages.values():
            lay.addStretch(1)
        self.fine_layout().addStretch(0)

    # ── the door ────────────────────────────────────────────────────────────

    def door(self) -> str:
        return next(k for k, b in self.door_buttons.items() if b.isChecked())

    def show_door(self, door: str) -> None:
        """Light ``door`` and show its row. Says nothing: the glue calls this
        when it has entered the door."""
        self.door_buttons[door].setChecked(True)
        self._rows.setCurrentWidget(self._pages[door][0])

    def set_fly_kind(self, kind: str) -> None:
        """The Fly door's sign follows the creature: 🐝, 🦋 or 🌙."""
        self.door_buttons[FLY].setText(f"{FLY_SIGN.get(kind, '🐝')} Fly")

    def _on_fine(self, on: bool) -> None:
        self.fine_row.setVisible(bool(on))

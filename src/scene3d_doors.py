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
``Scene3DToolBar``'s ``WHEN`` group), 🌼 *In this garden* beside it (V4.06,
F321: what the garden holds belongs to the moment), then ⚙. **Row 2 is the chosen door's own
tools.** The ⚙ opens a third row for the exact year, month and hour and the
Detail (the owner's YD14). The doors are one choice, and the window is the
same with Advanced tools on or off (YD12).

**Narrow, it shortens itself (V4.04, beside the map).** Beside the map on a
laptop the 3D has about 456 px, where the strip needed 868: the doors keep
their signs (their names on hover and to a screen reader), the moment folds
into one button that says it and opens its three lists as menus, a door's
tools that do not fit go under », in order, and the ⚙ row stacks its
sliders. Wide again, it opens out. A tool shows when its owner shows it and
the row has room. **Each tool sits in a slot of its own, and the strip shows
and hides only the slot**: the tool's own visibility is its owner's (the
creature's photograph comes and goes, *Beside the map* goes while the view is
beside it), read with ``isVisibleTo(slot)``, and the strip fits the row again
on each of the owner's shows and hides. Hiding the tool itself, the strip
lost an owner's hide of a tool it had already folded (Qt sends nothing for
it), and *Beside the map* came back beside the map once there was room.

Presentation only, like ``scene3d_toolbar``: it holds no viewer and no
project, and says which door was chosen (:attr:`DoorStrip.door_chosen`). The
window's glue (``scene3d_doors_flow``) puts each door's tools in its row and
decides what a door means.
"""

from __future__ import annotations

from PyQt6.QtCore import QEvent, Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QAction, QActionGroup
from PyQt6.QtWidgets import (
    QAbstractButton, QButtonGroup, QGridLayout, QHBoxLayout, QMenu,
    QPushButton, QSizePolicy, QStackedWidget, QToolButton, QVBoxLayout,
    QWidget,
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

#: *In this garden* (V4.06, F321): row 1's, beside the moment it belongs to,
#: the same in every door (the owner's YD16). ``(words, name, tooltip)``.
GARDEN = ("🌼 In this garden", "In this garden",
          "What is in flower this month and who is out, in a list beside the "
          "picture: hover a name to light its plants, click it for its card")
#: Its sign, which it is wherever its words would crowd the moment: at a
#: laptop's 960 px the words would fold the moment's three lists into one
#: button (row 1 needed 994 px of the 948 it had).
GARDEN_SIGN = "🌼"

#: How a door's tool behaves when its row is short of room: ``MENU`` goes
#: under », ``KEEP`` always shows (the Fly door's list is the door), and
#: ``DROP`` is words or a picture beside the tools, left out until there is
#: room again.
MENU, KEEP, DROP = "menu", "keep", "drop"

#: The narrowest the strip goes: the doors' signs, the moment's button, ⧉, ✕
#: and ⚙ in a pane beside the map, with a door's first tools beside ».
NARROWEST = 360

#: The doors read as one choice: the chosen one lit, the others plain.
_DOOR_STYLE = (
    "QPushButton { padding: 4px 12px; font-weight: 600; }"
    "QPushButton:checked { background: #3d7a3d; color: #ffffff;"
    " border: 1px solid #a5d6a7; }")
#: Narrow, a door is its sign, with less round it.
_NARROW_DOOR_STYLE = _DOOR_STYLE.replace("4px 12px", "4px 8px")

#: The window's stylesheet styles QPushButton; a QToolButton has to be told.
TOOL_STYLE = (
    "QToolButton { background: #24352b; color: #c8e6c9;"
    " border: 1px solid #3a5a3a; border-radius: 4px; padding: 4px 8px; }"
    "QToolButton:hover { border-color: #66bb6a; }"
    "QToolButton:checked { background: #2e5a2e; color: #e8f5e9;"
    " border-color: #66bb6a; }"
    "QToolButton::menu-indicator { subcontrol-position: right center; }")
_MORE_STYLE = TOOL_STYLE + "QToolButton::menu-indicator { image: none; width: 0; }"


def _tool_button(text: str, name: str, tip: str) -> QToolButton:
    btn = QToolButton()
    btn.setText(text)
    btn.setAccessibleName(name)
    btn.setToolTip(tip)
    btn.setMinimumSize(28, 28)
    btn.setStyleSheet(TOOL_STYLE)
    return btn


class DoorStrip(QWidget):
    """Row 1 (the doors, the moment, ⚙), the doors' rows, and the ⚙'s row.

    ``moment`` is the widget that shows the moment (the window's ``WHEN``
    toolbar); the strip places it, and folds it into one button when narrow
    through its ``moment_words`` and ``moment_lists``.
    """

    #: A door was clicked, chosen or already open: ``LOOK``, ``WALK`` or
    #: ``FLY``. Clicking the open door again is a choice too (the Fly door
    #: takes you back into the flight from its overview).
    door_chosen = pyqtSignal(str)
    #: ⧉, beside the map: back to a window of its own (V4.04).
    window_asked = pyqtSignal()
    #: ✕, beside the map: close the 3D view (V4.04).
    close_asked = pyqtSignal()

    def __init__(self, parent: QWidget | None = None, *,
                 moment: QWidget | None = None):
        super().__init__(parent)
        # The strip takes the width it is given, down to NARROWEST, and fits
        # itself into it (resizeEvent), rather than holding its parent open.
        self.setSizePolicy(QSizePolicy.Policy.Ignored,
                           QSizePolicy.Policy.Preferred)
        self.setMinimumWidth(NARROWEST)
        self._moment = moment
        self._narrow = False
        self._full_door_widths: dict = {}
        root = QVBoxLayout(self)
        root.setContentsMargins(8, 2, 8, 2)
        root.setSpacing(4)

        self._row1 = row1 = QHBoxLayout()
        row1.setSpacing(6)
        self.door_buttons: dict = {}
        self._door_words: dict = {}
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
            self._door_words[key] = words
            row1.addWidget(btn)
        self.door_buttons[LOOK].setChecked(True)
        row1.addSpacing(10)
        if moment is not None:
            row1.addWidget(moment)
        self.moment_btn = _tool_button(
            "", "The moment shown",
            "How long after planting, the time of year and the time of day")
        self.moment_btn.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        self._moment_menu = QMenu(self.moment_btn)
        self._moment_menu.aboutToShow.connect(self._fill_moment_menu)
        self.moment_btn.setMenu(self._moment_menu)
        self.moment_btn.setVisible(False)
        row1.addWidget(self.moment_btn)
        if moment is not None and hasattr(moment, "shown"):
            moment.shown.connect(self._say_moment)
        self.garden_btn = _tool_button(*GARDEN)
        self.garden_btn.setCheckable(True)
        row1.addWidget(self.garden_btn)
        row1.addStretch(1)
        self.window_btn = _tool_button(
            "⧉", "Own window", "Put the 3D view back in a window of its own")
        self.window_btn.clicked.connect(self.window_asked.emit)
        self.close_btn = _tool_button("✕", "Close the 3D view",
                                      "Close the 3D view beside the map")
        self.close_btn.clicked.connect(self.close_asked.emit)
        for btn in (self.window_btn, self.close_btn):
            btn.setVisible(False)
            row1.addWidget(btn)
        self.fine_btn = _tool_button(
            "⚙", "Exact time, detail and insects",
            "The exact year, month and hour, how much detail to draw, and "
            "the insects on or off")
        self.fine_btn.setCheckable(True)
        self.fine_btn.toggled.connect(self._on_fine)
        row1.addWidget(self.fine_btn)
        root.addLayout(row1)

        self._rows = QStackedWidget(self)
        # A stacked widget is as wide as its widest page; this one is as wide
        # as the strip, and each row fits itself into that.
        self._rows.setSizePolicy(QSizePolicy.Policy.Ignored,
                                 QSizePolicy.Policy.Preferred)
        self._pages: dict = {}
        self._tools: dict = {}
        self._more: dict = {}
        for key, _words, name, _tip in DOORS:
            page = QWidget()
            page.setAccessibleName(f"{name} tools")
            lay = QHBoxLayout(page)
            lay.setContentsMargins(0, 0, 0, 0)
            lay.setSpacing(6)
            self._rows.addWidget(page)
            self._pages[key] = (page, lay)
            self._tools[key] = []
            more = _tool_button("»", f"More {name} tools",
                                "The rest of this door's tools")
            more.setStyleSheet(_MORE_STYLE)      # » says it: no arrow too
            more.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
            menu = QMenu(more)
            menu.aboutToShow.connect(lambda k=key: self._fill_more(k))
            more.setMenu(menu)
            more.setVisible(False)
            self._more[key] = more
        root.addWidget(self._rows)
        #: Each tool's slot: the strip shows and hides the slot, for room;
        #: the tool itself is shown or hidden only by its owner.
        self._slots: dict = {}

        self.fine_row = QWidget(self)
        self.fine_row.setAccessibleName(self.fine_btn.accessibleName())
        fine = QGridLayout(self.fine_row)
        fine.setContentsMargins(0, 0, 0, 0)
        fine.setHorizontalSpacing(6)
        self._fine_groups: list = []
        self.fine_row.setVisible(False)
        root.addWidget(self.fine_row)

    # ── what the glue fills in ──────────────────────────────────────────────

    def add(self, door: str, widget: QWidget, fold: str = MENU) -> None:
        """Put ``widget`` at the end of ``door``'s row. ``fold`` says what
        becomes of it when the row is short of room (``MENU``, ``KEEP`` or
        ``DROP``)."""
        _page, lay = self._pages[door]
        slot = QWidget()
        slot_lay = QHBoxLayout(slot)
        slot_lay.setContentsMargins(0, 0, 0, 0)
        slot_lay.setSpacing(0)
        slot_lay.addWidget(widget)
        lay.addWidget(slot)
        self._slots[widget] = slot
        self._tools[door].append((widget, fold))
        widget.installEventFilter(self)

    def add_fine(self, label: QWidget, control: QWidget,
                 value: QWidget | None = None, stretch: int = 1) -> None:
        """One of the ⚙ row's settings: its name, its control and what it
        reads, side by side when there is room and one to a line when not."""
        self._fine_groups.append((label, control, value, stretch))

    def finish(self) -> None:
        """Each row's tools from the left, » at its end, the rest empty."""
        for key, (_page, lay) in self._pages.items():
            lay.addStretch(1)
            lay.addWidget(self._more[key])
        self._arrange_fine()

    # ── the door ────────────────────────────────────────────────────────────

    def door(self) -> str:
        return next(k for k, b in self.door_buttons.items() if b.isChecked())

    def show_door(self, door: str) -> None:
        """Light ``door`` and show its row. Says nothing: the glue calls this
        when it has entered the door."""
        self.door_buttons[door].setChecked(True)
        self._rows.setCurrentWidget(self._pages[door][0])
        self._fit_row(door)

    def set_fly_kind(self, kind: str) -> None:
        """The Fly door's sign follows the creature: 🐝, 🦋 or 🌙."""
        words = f"{FLY_SIGN.get(kind, '🐝')} Fly"
        self._door_words[FLY] = words
        btn = self.door_buttons[FLY]
        btn.setText(words.split(" ")[0] if self._narrow else words)

    def set_docked(self, on: bool) -> None:
        """Beside the map, ⧉ and ✕ are row 1's; in a window, its title bar
        has the close (V4.04)."""
        self.window_btn.setVisible(bool(on))
        self.close_btn.setVisible(bool(on))
        self.fit()

    def is_narrow(self) -> bool:
        return self._narrow

    def _on_fine(self, on: bool) -> None:
        self.fine_row.setVisible(bool(on))

    # ── fitting the width it has ────────────────────────────────────────────

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.fit()

    def eventFilter(self, obj, event):
        """A tool's owner showed or hid it (only an owner does: the strip
        hides slots): fit its row again once the owner is done."""
        if obj in self._slots and event.type() in (QEvent.Type.ShowToParent,
                                                   QEvent.Type.HideToParent):
            QTimer.singleShot(0, self.fit)
        return False

    def _wants(self, widget) -> bool:
        """Whether ``widget``'s owner shows it, whatever room it has."""
        return widget.isVisibleTo(self._slots[widget])

    def has_room_for(self, widget) -> bool:
        """Whether the row shows ``widget``, once :meth:`fit` has measured it."""
        return not self._slots[widget].isHidden()

    def fit(self) -> None:
        """Row 1 full or narrow, the open door's row with what fits, the ⚙
        row side by side or stacked, all for the width the strip has now."""
        if not self.isVisible() and not self.width():
            return
        narrow = self.width() < self._full_width()
        if narrow != self._narrow:
            self._narrow = narrow
            for key, btn in self.door_buttons.items():
                words = self._door_words[key]
                btn.setText(words.split(" ")[0] if narrow else words)
                btn.setStyleSheet(_NARROW_DOOR_STYLE if narrow else _DOOR_STYLE)
            if self._moment is not None:
                self._moment.setVisible(not narrow)
                self.moment_btn.setVisible(narrow)
            self._arrange_fine()
        # 🌼 says its words where the row has room for them as well, and is
        # its sign otherwise (its name on hover and to a screen reader).
        sign, words = self._garden_widths()
        roomy = not narrow and self.width() >= self._full_width() + words - sign
        want = GARDEN[0] if roomy else GARDEN_SIGN
        if self.garden_btn.text() != want:
            self.garden_btn.setText(want)
        self._say_moment()
        self._fit_row(self.door())

    def whole_width(self) -> int:
        """How wide the strip is with every word of its first row, in this
        computer's letters: a window of its own opens at it. Two px over, for
        🌼, whose width is reckoned from its words until it shows its sign."""
        for child in self.findChildren(QWidget):    # its letters, not Qt's
            child.ensurePolished()
        return self._full_width() + 2

    def _full_width(self) -> int:
        """What row 1 needs with every word on it: the doors' names, the
        moment's three lists, and ⧉ and ✕ when they show."""
        if not self._full_door_widths or not self._narrow:
            self._full_door_widths = {k: b.sizeHint().width()
                                      for k, b in self.door_buttons.items()}
        row = self._row1
        spacing = row.spacing()
        parts = list(self._full_door_widths.values())
        if self._moment is not None:
            parts.append(self._moment.sizeHint().width())
        parts.append(self._garden_widths()[0])        # 🌼 as its sign
        for btn in (self.window_btn, self.close_btn):
            if not btn.isHidden():
                parts.append(btn.sizeHint().width())
        parts.append(self.fine_btn.sizeHint().width())
        return sum(parts) + spacing * len(parts) + 10 + self._margins()

    def _margins(self) -> int:
        """What the strip keeps free at its two ends. Both sums left it out
        until V5.20 (it is its layout's and not its own): at 16 px of widths
        a row was thought to have room, and its words were squeezed."""
        ends = self.layout().contentsMargins()
        return ends.left() + ends.right()

    def _garden_widths(self) -> tuple:
        """🌼's width as its sign and with its words, whichever it shows."""
        btn = self.garden_btn
        fm = btn.fontMetrics()
        extra = fm.horizontalAdvance(GARDEN[0]) - fm.horizontalAdvance(GARDEN_SIGN)
        now = btn.sizeHint().width()
        if btn.text() == GARDEN[0]:
            return now - extra, now
        return now, now + extra

    def _fit_row(self, door: str) -> None:
        """The tools their owners show, in order, as far as the row has room;
        then the words and pictures where there is still room; » when any tool
        is left out. Words that do not fit send no tool under »."""
        _page, lay = self._pages[door]
        more = self._more[door]
        items = [(w, f) for w, f in self._tools[door] if self._wants(w)]
        room = self.width() - self._margins()
        spacing = lay.spacing()
        widths = {w: w.sizeHint().width() for w, _f in items}
        need = sum(widths.values()) + spacing * max(0, len(items) - 1)
        if need <= room:
            shown = {w for w, _f in items}
        else:
            tools = [widths[w] for w, f in items if f != DROP]
            if sum(tools) + spacing * (len(tools) - 1) > room:
                room -= more.sizeHint().width() + spacing
            used, spilled, shown = 0, False, set()
            for w, fold in items:                  # the tools, in order
                if fold == DROP:
                    continue
                add = widths[w] + (spacing if used else 0)
                if fold == KEEP or (not spilled and used + add <= room):
                    used += add
                    shown.add(w)
                else:
                    spilled = True
            for w, fold in items:                  # then words and pictures
                add = widths[w] + spacing
                if fold == DROP and used + add <= room:
                    used += add
                    shown.add(w)
        # A slot whose tool its owner hides is hidden too: an empty slot
        # would still take its spacing in the row.
        for w, _f in self._tools[door]:
            self._slots[w].setVisible(w in shown)
        more.setVisible(any(f == MENU and w not in shown for w, f in items))

    def tools(self, door: str) -> list:
        """``door``'s row, in order: ``(widget, fold)`` for each tool."""
        return list(self._tools[door])

    def more_button(self, door: str) -> QToolButton:
        """The » at the end of ``door``'s row."""
        return self._more[door]

    def folded(self, door: str) -> list:
        """The tools of ``door`` that are under » now, in order."""
        return [w for w, f in self._tools[door]
                if f == MENU and self._wants(w) and self._slots[w].isHidden()]

    def _fill_more(self, door: str) -> None:
        """» lists the tools left out, each doing what its button does."""
        menu = self._more[door].menu()
        menu.clear()
        for w in self.folded(door):
            if isinstance(w, QToolButton) and w.menu() is not None:
                w.menu().setTitle(w.text())
                menu.addMenu(w.menu())
                continue
            if not isinstance(w, QAbstractButton):
                continue
            act = QAction(w.text(), menu)
            act.setToolTip(w.toolTip())
            act.setEnabled(w.isEnabled())
            act.setCheckable(w.isCheckable())
            act.setChecked(w.isChecked())
            act.triggered.connect(lambda _c=False, b=w: b.click())
            menu.addAction(act)

    # ── the moment, folded ──────────────────────────────────────────────────

    def _say_moment(self) -> None:
        """The folded moment says it, cut to the room row 1 leaves it; the
        whole of it is its tooltip, and its menus tick each part."""
        moment = self._moment
        if moment is None or not hasattr(moment, "moment_words"):
            return
        words = moment.moment_words()
        self.moment_btn.setToolTip(words)
        if not self._narrow:
            self.moment_btn.setText(words)
            return
        row = self._row1
        others = [b for b in self.door_buttons.values()]
        # Every button of the row: 🌼 was left out of this sum until V5.13, and
        # a long moment ("Twentieth summer · Summer · Afternoon") squeezed it
        # until its sign was three dots.
        others += [b for b in (self.garden_btn, self.window_btn,
                               self.close_btn, self.fine_btn)
                   if not b.isHidden()]
        taken = (sum(b.sizeHint().width() for b in others)
                 + row.spacing() * (len(others) + 1) + 10 + self._margins())
        # The button's own padding and its arrow, as its style draws them.
        frame = self.moment_btn.sizeHint().width() - \
            self.moment_btn.fontMetrics().horizontalAdvance(
                self.moment_btn.text())
        room = max(40, self.width() - taken - frame)
        self.moment_btn.setText(self.moment_btn.fontMetrics().elidedText(
            words, Qt.TextElideMode.ElideRight, room))

    def _fill_moment_menu(self) -> None:
        """When, Season and Time of day, each a menu of its stops with the one
        shown ticked, as the three lists offer them."""
        menu = self._moment_menu
        for old in menu.findChildren(QMenu):
            old.deleteLater()
        menu.clear()
        moment = self._moment
        if moment is None or not hasattr(moment, "moment_lists"):
            return
        plays = moment.plays() if hasattr(moment, "plays") else {}
        for key, name, rows in moment.moment_lists():
            sub = menu.addMenu(name)
            group = QActionGroup(sub)
            group.setExclusive(True)
            for value, words, chosen in rows:
                act = QAction(words, sub)
                act.setCheckable(True)
                act.setChecked(chosen)
                act.triggered.connect(
                    lambda _c=False, k=key, v=value: moment.set_time(**{k: v}))
                group.addAction(act)
                sub.addAction(act)
            if key in plays:            # ▶, under a line, as in the lists (V5.43)
                sub.addSeparator()
                act = sub.addAction(plays[key][0])
                act.triggered.connect(
                    lambda _c=False, k=key: moment.play_requested.emit(k))

    # ── the ⚙ row ───────────────────────────────────────────────────────────

    def _arrange_fine(self) -> None:
        """Side by side in one line, or one setting to a line when narrow."""
        grid = self.fine_row.layout()
        for label, control, value, _s in self._fine_groups:
            for w in (label, control, value):
                if w is not None:
                    grid.removeWidget(w)
        for col in range(grid.columnCount()):
            grid.setColumnStretch(col, 0)
        col = 0
        for row, (label, control, value, stretch) in enumerate(
                self._fine_groups):
            if self._narrow:
                grid.addWidget(label, row, 0)
                grid.addWidget(control, row, 1)
                grid.setColumnStretch(1, 1)
                if value is not None:
                    grid.addWidget(value, row, 2)
                continue
            grid.addWidget(label, 0, col)
            grid.addWidget(control, 0, col + 1)
            grid.setColumnStretch(col + 1, stretch)
            col += 2
            if value is not None:
                grid.addWidget(value, 0, col)
                col += 1

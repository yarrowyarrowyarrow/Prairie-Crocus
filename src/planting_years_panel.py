"""
src/planting_years_panel.py — Design › Over time's *Planted over the years*
(V4.37, F378).

Design principle P4 — see docs/DESIGN_PHILOSOPHY.md.

The card that asks the one question ``planting_years`` answers (over how many
years?) and shows the answer year by year: a bar for how many plants go in,
how many kinds, what they cost and where they stand, each from the design as
it is stored. Until V5.03 (F408) it opened on two paragraphs and a button; the
explanation is behind the card's ⓘ now. Under the years a person moves what
they have selected on the map to another year, because the split is a first
guess by rule and the work is theirs.

* **Split the planting** deals the design into the years chosen, one undo
  step; **All in one year** takes every year away.
* **Show on the map** selects a year's plants and beds on the map, where they
  light up as any selection does.
* **Move what is selected to year N** asks the map what is selected
  (``html/map/04d-years.js``), which answers through the call a drag makes;
  :func:`on_selection_staged` writes it, one undo step.

The 3D preview follows: with the Year slider on a planting year it draws only
what is in the ground by then (``planting_years.present``).

:class:`PlantingYears` is the widget; the functions taking ``main`` are the
flow, wired from ``side_panel_layout.over_time_page`` and
``selection_move.on_dragged`` (the window is at its line limit).
"""

from __future__ import annotations

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QSpinBox, QVBoxLayout

from src import picture_style as ps
from src import planting_years
from src.design_cards import (
    Card, Pair, action, clear, let_wheel_through, link, text,
)
from src.pictures import Meter

#: The heading of the section, on the Over time page.
HEADING = "Planted over the years"

_NONE_YET = "It is all planted in one year."
_NO_PLANTS = "Place plants, then spread the planting over several years."
#: Behind the ⓘ while the design is in one year.
_WHAT = ("Choose how many years the planting takes and see what goes in each "
         "one. It changes when each plant goes in, not the plants or where "
         "they stand.")


def _get_plant():
    from src.db.plants import get_plant
    return get_plant


def _store(main):
    from src.project_store import store_for
    return store_for(main)


def _after(main, words: str) -> None:
    """The design changed in when things go in: say so, and let every page
    and the 3D preview that follow the design catch up."""
    main._mark_modified()
    main._sync_planning_panel()
    section = getattr(main, "planting_years_section", None)
    if section is not None:
        section.refresh()
    main.statusBar().showMessage(words, 10000)


def split(main, years: int) -> int:
    """Deal the design's planting into ``years``; how many plants were given
    a year. One undo step."""
    plan = planting_years.split(main._project, years, get_plant=_get_plant())
    with main._persistence.checkpoint("plant it over the years"):
        count = planting_years.apply(main._project, _store(main), plan)
    _after(main, planting_years.said(plan, count))
    return count


def all_in_one_year(main) -> int:
    with main._persistence.checkpoint("plant it all in one year"):
        count = planting_years.clear(main._project, _store(main))
    _after(main, "It is all planted in one year again."
           if count else "It is all planted in one year already.")
    return count


def show_year(main, year: int) -> None:
    """Select what goes in in ``year`` on the map."""
    from src import map_js
    spots = planting_years.plant_spots(main._project, year)
    main.map_widget.run_js(map_js.select_stage(spots))
    n = len(spots["plants"])
    main.statusBar().showMessage(
        f"Year {year}'s {n:,} plant{'s' if n != 1 else ''} "
        f"{'are' if n != 1 else 'is'} selected on the map. Press Esc, or "
        "Clear on the map's yellow badge, to let go of them.", 8000)


def ask_move(main, year: int) -> None:
    """Ask the map to name what is selected, to go in in ``year``; the map
    answers through :func:`on_selection_staged`."""
    from src import map_js
    main.map_widget.run_js(map_js.stage_selection(year))


def on_selection_staged(main, payload: dict) -> int:
    """The map named what is selected and the year it should go in. One undo
    step; the status line says what moved."""
    year = int(payload.get("stage_year") or 1)
    with main._persistence.checkpoint("move to another year of planting"):
        count = planting_years.set_years(main._project, _store(main),
                                         payload, year)
    if not count:
        main.statusBar().showMessage(
            "Nothing is selected on the map. Click a plant or a bed, or "
            "hold Shift and drag a box round several, then move them to a "
            "year.", 9000)
        return 0
    _after(main, f"Moved {count:,} thing{'s' if count != 1 else ''} to year "
                 f"{year} of the planting. Ctrl+Z moves "
                 f"{'them' if count != 1 else 'it'} back.")
    # Still selected, the next box a person drew dragged the last bed across
    # the yard instead (V5.13).
    main.map_widget.clear_selection()
    return count


def card_words(row) -> tuple:
    """``(heading, what is under it, all of what goes in)`` for a year: the
    middle one names the two largest of each and counts the rest. Qt-free."""
    from src.sourcing import about_cost
    head = f"Year {row.year}: {row.plants:,} plant{'s' if row.plants != 1 else ''}"
    body = planting_years.row_words(row, places=2, built=2)
    if row.plants:
        head += f" of {row.kinds} kind{'s' if row.kinds != 1 else ''}"
        body = f"About {about_cost(*row.cost)}. {body}"
    return head, body, planting_years.row_words(row)


class PlantingYears(Card):
    """Design › Over time's *Planted over the years*."""

    def __init__(self, main, parent=None):
        super().__init__(HEADING, why=_WHAT, parent=parent)
        self._main = main
        self.status = self.add(text(_NONE_YET, "body"))

        self._cards = QVBoxLayout()
        self._cards.setSpacing(10)
        self.col.addLayout(self._cards)
        self.cards: list = []           # [(year, heading label, body, button)]
        self._shown_years = 0

        over = QLabel("&Over")
        self.years = _years(planting_years.MIN_YEARS, "Years to plant it over",
                            " years", 3)
        over.setBuddy(self.years)
        self.split_button = action("Split the planting")
        self.split_button.setToolTip(
            "Give every plant a year: what is built and every tree in year "
            "1, then place by place, the slowest to grow in first.")
        self.split_button.clicked.connect(
            lambda: split(self._main, self.years.value()))
        # The button goes under the years where the panel is too narrow for
        # both: in a wide font they were 10 px more than it had (V5.04).
        self._split_row = Pair(_line(over, self.years, None),
                               _line(self.split_button, None),
                               wide=280, shares=(2, 3))
        self.add(self._split_row)

        move = QLabel("Move what is selected on the map to &year")
        move.setWordWrap(True)
        self.move_year = _years(1, "Year to move the selection to", "", 1)
        move.setBuddy(self.move_year)
        self.move_button = action("Move")
        self.move_button.setToolTip(
            "Select plants, beds or things on the map first (click one, or "
            "hold Shift and drag a box), then move them to the year that "
            "suits the work.")
        self.move_button.clicked.connect(
            lambda: ask_move(self._main, self.move_year.value()))
        self._move_row = _line(move, self.move_year, self.move_button)
        self._move_row.layout().setStretch(0, 1)
        self.add(self._move_row)

        self.one_year_button = link("Put it all back in one year",
                                    "All in one year",
                                    "Take every year away: everything goes "
                                    "in at once, as before.")
        self.one_year_button.clicked.connect(
            lambda: all_in_one_year(self._main))
        self.col.addWidget(self.one_year_button, 0,
                           Qt.AlignmentFlag.AlignLeft)
        self.refresh()

    def rows(self) -> list:
        return planting_years.summary(self._main._project,
                                      get_plant=_get_plant())

    def refresh(self) -> None:
        """Draw the years from the design as it is stored now."""
        try:
            rows = self.rows()
        except Exception:                                  # noqa: BLE001
            rows = []
        while self._cards.count():
            old = self._cards.takeAt(0).widget()
            old.hide()
            old.deleteLater()
        self.cards = []
        staged = bool(rows)
        most = max([r.plants for r in rows] or [1]) or 1
        for row in rows:
            self._cards.addWidget(self._year(row, most))
        self.status.setText(
            f"The planting is split over {len(rows)} years." if staged
            else _NONE_YET if self._some() else _NO_PLANTS)
        self.why.set_words(planting_years.ABOUT if staged else _WHAT)
        self._split_row.setVisible(staged or self._some())
        self.split_button.setText("Split it again" if staged
                                  else "Split the planting")
        self._move_row.setVisible(staged)
        self.one_year_button.setVisible(staged)
        if staged:
            # A thing can be moved one year past the last, to add a year.
            self.move_year.setMaximum(min(planting_years.MAX_YEARS,
                                          len(rows) + 1))
            if len(rows) != self._shown_years:   # a design opened, or a split
                self.years.setValue(max(planting_years.MIN_YEARS, len(rows)))
        self._shown_years = len(rows)

    def _some(self) -> bool:
        return any((f.get("properties") or {}).get("element_type") == "plant"
                   for f in (self._main._project or {}).get("features") or [])

    def _year(self, row, most: int):
        """One year: how many plants as a bar, what goes in, the way to see
        it on the map."""
        box = clear()
        col = QVBoxLayout(box)
        col.setContentsMargins(0, 0, 0, 0)
        col.setSpacing(3)
        head_words, body_words, all_of_it = card_words(row)
        box.setAccessibleName(head_words)
        box.setToolTip(all_of_it)
        head, body = text(head_words, "strong"), text(body_words, "note")
        body.setAccessibleDescription(all_of_it)
        body.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse)
        size = Meter(colour=ps.LEAF)
        size.show_share(row.plants / most, head_words)
        button = link("Show on the map", f"Show year {row.year} on the map")
        button.clicked.connect(
            lambda _checked=False, y=row.year: show_year(self._main, y))
        top = QHBoxLayout()
        top.setSpacing(8)
        top.addWidget(head, 1)
        top.addWidget(button, 0, Qt.AlignmentFlag.AlignTop)
        col.addLayout(top)
        col.addWidget(size)
        col.addWidget(body)
        self.cards.append((row.year, head, body, button))
        return box


def _years(least: int, name: str, suffix: str, value: int) -> QSpinBox:
    box = QSpinBox()
    box.setRange(least, planting_years.MAX_YEARS)
    box.setValue(value)
    box.setSuffix(suffix)
    box.setAccessibleName(name)
    box.setMinimumHeight(26)
    let_wheel_through(box)
    return box


def _line(*widgets):
    """Widgets on a line of their own, clear behind; ``None`` stretches."""
    box = clear()
    row = QHBoxLayout(box)
    row.setContentsMargins(0, 0, 0, 0)
    row.setSpacing(8)
    for w in widgets:
        if w is None:
            row.addStretch(1)
            continue
        if isinstance(w, QLabel):
            w.setStyleSheet(f"QLabel {{ color: {ps.BODY}; background: "
                            "transparent; border: none; }")
        row.addWidget(w)
    return box

"""
src/planting_years_panel.py — Design › Over time's *Planted over the years*
(V4.37, F378).

Design principle P4 — see docs/DESIGN_PHILOSOPHY.md.

The page that asks the one question ``planting_years`` answers (over how many
years?) and shows the answer as a card for each year: what goes in, how many
plants of how many kinds, and what the plants cost, each from the design as it
is stored. Under the cards a person moves what they have selected on the map
to another year, because the split is a first guess by rule and the work is
theirs.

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
from PyQt6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QPushButton, QSpinBox, QVBoxLayout, QWidget,
)

from src import planting_years

#: The heading of the section, on the Over time page.
HEADING = "Planted over the years"

_INTRO = ("A yard this size is not planted in one season. Choose how many "
          "years the planting takes, and see what goes in each year.")
_NONE_YET = ("Everything goes in in one year. Nothing here changes the "
             "design's plants or where they stand: only when each goes in.")
_CARD = ("QFrame#year_card { border: 1px solid #3a5a3a; border-radius: 6px; "
         "background: rgba(90,140,70,0.10); } "
         "QFrame#year_card QLabel { background: transparent; border: none; }")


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
    _after(main, "Everything goes in in one year again."
           if count else "Everything already goes in in one year.")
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
    return count


def card_words(row) -> tuple:
    """``(heading, body)`` for a year's card. Qt-free."""
    from src.sourcing import format_cost
    lo, hi = row.cost
    head = f"Year {row.year}: {row.plants:,} plant{'s' if row.plants != 1 else ''}"
    if row.plants:
        head += f" of {row.kinds} kind{'s' if row.kinds != 1 else ''}"
        cost = format_cost(lo, hi) if round(lo) != round(hi) else f"${lo:,.0f}"
        head += f", about {cost}"
    return head, planting_years.row_words(row)


class PlantingYears(QWidget):
    """Design › Over time's *Planted over the years*."""

    def __init__(self, main, parent=None):
        super().__init__(parent)
        self._main = main
        self.setAccessibleName(HEADING)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(6, 6, 6, 10)
        lay.setSpacing(6)

        intro = QLabel(_INTRO)
        intro.setWordWrap(True)
        lay.addWidget(intro)

        row = QHBoxLayout()
        row.setSpacing(6)
        over = QLabel("Plant it &over")
        self.years = QSpinBox()
        self.years.setRange(planting_years.MIN_YEARS, planting_years.MAX_YEARS)
        self.years.setValue(3)
        self.years.setSuffix(" years")
        self.years.setAccessibleName("Years to plant it over")
        over.setBuddy(self.years)
        self.split_button = QPushButton("Split the planting")
        self.split_button.setToolTip(
            "Give every plant a year: what is built and every tree in year "
            "1, then place by place, the slowest to grow in first.")
        self.split_button.clicked.connect(
            lambda: split(self._main, self.years.value()))
        row.addWidget(over)
        row.addWidget(self.years)
        row.addWidget(self.split_button)
        row.addStretch()
        lay.addLayout(row)

        self.status = QLabel(_NONE_YET)
        self.status.setWordWrap(True)
        lay.addWidget(self.status)

        self._cards = QVBoxLayout()
        self._cards.setSpacing(6)
        lay.addLayout(self._cards)
        self.cards: list = []           # [(year, heading label, body, button)]
        self._shown_years = 0

        move = QHBoxLayout()
        move.setSpacing(6)
        self.move_label = QLabel("Move what is selected on the map to &year")
        self.move_label.setWordWrap(True)
        self.move_year = QSpinBox()
        self.move_year.setRange(1, planting_years.MAX_YEARS)
        self.move_year.setAccessibleName("Year to move the selection to")
        self.move_label.setBuddy(self.move_year)
        self.move_button = QPushButton("Move")
        self.move_button.setToolTip(
            "Select plants, beds or things on the map first (click one, or "
            "hold Shift and drag a box), then move them to the year that "
            "suits the work.")
        self.move_button.clicked.connect(
            lambda: ask_move(self._main, self.move_year.value()))
        move.addWidget(self.move_label, 1)
        move.addWidget(self.move_year)
        move.addWidget(self.move_button)
        self._move_row = QWidget()
        self._move_row.setLayout(move)
        move.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(self._move_row)

        self.one_year_button = QPushButton("All in one year")
        self.one_year_button.setToolTip(
            "Take every year away: everything goes in at once, as before.")
        self.one_year_button.clicked.connect(
            lambda: all_in_one_year(self._main))
        lay.addWidget(self.one_year_button, 0, Qt.AlignmentFlag.AlignLeft)

        self.about = QLabel(planting_years.ABOUT)
        self.about.setWordWrap(True)
        lay.addWidget(self.about)
        self.refresh()

    def rows(self) -> list:
        return planting_years.summary(self._main._project,
                                      get_plant=_get_plant())

    def refresh(self) -> None:
        """Draw the cards from the design as it is stored now."""
        try:
            rows = self.rows()
        except Exception:                                  # noqa: BLE001
            rows = []
        while self._cards.count():
            item = self._cards.takeAt(0)
            if item.widget() is not None:
                item.widget().deleteLater()
        self.cards = []
        staged = bool(rows)
        for row in rows:
            card = QFrame()
            card.setObjectName("year_card")
            card.setStyleSheet(_CARD)
            inner = QVBoxLayout(card)
            inner.setContentsMargins(8, 6, 8, 6)
            inner.setSpacing(4)
            head_words, body_words = card_words(row)
            head = QLabel(head_words)
            head.setStyleSheet("font-weight: bold;")
            head.setWordWrap(True)
            body = QLabel(body_words)
            body.setWordWrap(True)
            body.setTextInteractionFlags(
                Qt.TextInteractionFlag.TextSelectableByMouse)
            button = QPushButton(f"Show year {row.year} on the map")
            button.setAccessibleName(f"Show year {row.year} on the map")
            button.clicked.connect(
                lambda _checked=False, y=row.year: show_year(self._main, y))
            card.setAccessibleName(head_words)
            inner.addWidget(head)
            inner.addWidget(body)
            inner.addWidget(button, 0, Qt.AlignmentFlag.AlignLeft)
            self._cards.addWidget(card)
            self.cards.append((row.year, head, body, button))
        self.status.setText(
            f"The planting is split over {len(rows)} years." if staged
            else _NONE_YET)
        self._move_row.setVisible(staged)
        self.one_year_button.setVisible(staged)
        self.about.setVisible(staged)
        if staged:
            # A thing can be moved one year past the last, to add a year.
            self.move_year.setMaximum(min(planting_years.MAX_YEARS,
                                          len(rows) + 1))
            if len(rows) != self._shown_years:   # a design opened, or a split
                self.years.setValue(max(planting_years.MIN_YEARS, len(rows)))
        self._shown_years = len(rows)

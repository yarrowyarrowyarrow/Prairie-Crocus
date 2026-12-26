"""
hours_card.py — Design › Over time's *Hours of work* (F408, V5.03;
docs/plans/V5.03-the-design-tab-in-pictures.md).

Design principle P4 — see docs/DESIGN_PHILOSOPHY.md.

The question is *can I keep this up?*, and it was answered by a table of forty
rows that listed every bench. It is four bars now, a week of work in each
stretch of the planting's life, against a dashed line at the hours a person
has: the first bar crosses the line or it does not.

* **The figures are the care calendar's** (``maintenance_calendar``: its four
  bands and its ranges, as the PDF prints them), and a week is a week of May
  to September.
* **Too much is not the end of it**: the card says so and opens *Planted over
  the years*, which is what a person can do about it.
* **The table is a fold away** (*The numbers*): Year 1 by type, what looks
  after itself with no hours of its own left out, and each band's year.
"""

from __future__ import annotations

import html

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import QDoubleSpinBox, QHBoxLayout, QVBoxLayout

from src import picture_style as ps
from src import result_tables as rt
from src.design_cards import (
    Card, Fold, clear, let_wheel_through, link, text,
)
from src.pictures import RangeBars, Span

#: The section's name on the page.
HEADING = "Hours of work"
_ABOUT = ("Ranges, because the weather, the weeds and the gardener move them "
          "more than the plant list does. A year's work falls in the 22 weeks "
          "from May to September. What is built counts its yearly upkeep, not "
          "the building of it.")
_EMPTY = "Place plants to see the work they take."


def a_week(low: float, high: float) -> tuple:
    """A year's hours as hours a week of the season."""
    from src.maintenance_calendar import GROWING_WEEKS
    return low / GROWING_WEEKS, high / GROWING_WEEKS


def week_words(low: float, high: float) -> str:
    """*58–121 h*, to the hour from ten, to a tenth below it."""
    low, high = a_week(low, high)
    said = [f"{h:.0f}" if high >= 10 else f"{h:.1f}" for h in (low, high)]
    return (f"{said[0]} h" if said[0] == said[1] else f"{'–'.join(said)} h")


def spans(calendar) -> list:
    """The calendar's bands as bars."""
    out = []
    for band in calendar.bands:
        figure = week_words(band.hours_low, band.hours_high)
        out.append(Span(band.label, *a_week(band.hours_low, band.hours_high),
                        figure, f"{band.label}: {figure} a week, "
                                f"{band.hours_low:,.0f}–{band.hours_high:,.0f}"
                                " h a year"))
    return out


def verdict(calendar, avail: float) -> tuple:
    """``(status, its words, a sentence)``: whether the first year fits
    ``avail`` hours a week."""
    first = calendar.bands[0] if calendar.bands else None
    if first is None or not first.hours_high:
        return "good", "", ""
    top = a_week(first.hours_low, first.hours_high)[1]
    if top <= avail:
        return "good", "Year 1 fits your time", ""
    return ("look", "Year 1 may not fit",
            f"It may need up to {top:,.0f} h a week, more than you have.")


def falls_words(calendar) -> str:
    """How much of the work is gone once the planting has grown in."""
    bands = calendar.bands
    if len(bands) < 2 or not bands[0].hours_high:
        return ""
    drop = 1 - bands[-1].hours_high / bands[0].hours_high
    if drop <= 0:
        return ""
    return (f"About {drop * 100:.0f}% less from year {bands[-1].year_from}, "
            "as the plants grow in.")


def numbers_html(calendar, by_type: dict) -> str:
    """The table: Year 1 by type, what is built, and each band's year."""
    from src.member_colors import TYPE_COLORS

    def hours(low, high):
        return f"{low:,.0f}–{high:,.0f} h"
    order = ([t for t in TYPE_COLORS if t in by_type]
             + sorted(t for t in by_type if t not in TYPE_COLORS))
    rows = [rt.head("Year 1, by type", "Plants", "A year")]
    rows += [rt.row(rt.plural(t), rt.counted(by_type[t]),
                    hours(by_type[t]["low"], by_type[t]["high"]))
             for t in order]
    # A bench asks nothing of anybody, and twenty of them were twenty rows.
    built = [d for d in calendar.structure_detail
             if round(d["hours_total"]) >= 1]
    rows += [rt.row(html.escape(d["name"], quote=False)
                    + (f" × {d['qty']}" if d["qty"] > 1 else ""),
                    "", f"{d['hours_total']:,.0f} h") for d in built]
    rows.append(rt.head("When", "A week, May–Sep", "A year"))
    for band in calendar.bands:
        week = a_week(band.hours_low, band.hours_high)
        rows.append(rt.row(band.label, f"{week[0]:,.1f}–{week[1]:,.1f} h",
                           hours(band.hours_low, band.hours_high)))
    return rt.table(*rows)


class HoursCard(Card):
    """See the module notes."""

    #: *Plant it over several years* was pressed.
    split_asked = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(HEADING, why=_ABOUT, parent=parent)
        self._calendar = None
        self.empty = self.add(text(_EMPTY, "note"))
        self.inside = self.add(clear())
        col = QVBoxLayout(self.inside)
        col.setContentsMargins(0, 0, 0, 0)
        col.setSpacing(8)
        col.addWidget(text("A week, May to September", "note"))
        self.bars = RangeBars(colour=ps.HOURS)
        col.addWidget(self.bars)

        row = QHBoxLayout()
        row.setSpacing(8)
        label = text("&Your time", "body", wrap=False)
        self.avail = QDoubleSpinBox()
        self.avail.setRange(0, 100)
        self.avail.setValue(10)
        self.avail.setSingleStep(1)
        self.avail.setDecimals(0)
        self.avail.setSuffix(" h a week")
        self.avail.setAccessibleName("Your hours a week")
        self.avail.setMinimumHeight(26)
        let_wheel_through(self.avail)
        self.avail.valueChanged.connect(self._say)
        label.setBuddy(self.avail)
        row.addWidget(label)
        row.addWidget(self.avail)
        row.addStretch(1)
        col.addLayout(row)
        self.words = text("", "body")
        col.addWidget(self.words)
        self.split = link("Plant it over several years",
                          tip="Give each part of the design a year to go in")
        self.split.clicked.connect(self.split_asked)
        col.addWidget(self.split, 0, Qt.AlignmentFlag.AlignLeft)

        #: The table behind the bars.
        self.results = text("", "body")
        self.results.setTextFormat(Qt.TextFormat.RichText)
        self.numbers = Fold("The numbers", self.results)
        col.addWidget(self.numbers)
        self.show_nothing()

    def show_nothing(self) -> None:
        self._calendar = None
        self.results.setText("No plants or structures placed yet.")
        self.stands("", "")
        self.empty.show()
        self.inside.hide()

    def show_hours(self, calendar, by_type: dict) -> None:
        """The care calendar's bands, and the first year by plant type."""
        self._calendar = calendar
        self.results.setText(numbers_html(calendar, by_type))
        self.empty.hide()
        self.inside.show()
        self._say()

    def _say(self, *_args) -> None:
        """The bars against the person's own hours."""
        if self._calendar is None:
            return
        avail = self.avail.value()
        self.bars.show_rows(spans(self._calendar),
                            line=(avail, f"your {avail:.0f} h"))
        status, fits, more = verdict(self._calendar, avail)
        self.stands(status, fits)
        self.words.setText(" ".join(
            w for w in (more, falls_words(self._calendar)) if w))
        self.words.setVisible(bool(self.words.text()))
        self.split.setVisible(status == "look")

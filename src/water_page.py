"""
water_page.py — Design › Water in pictures (F408, V5.03;
docs/plans/V5.03-the-design-tab-in-pictures.md).

Design principle P5 — see docs/DESIGN_PHILOSOPHY.md.

It opened on two paragraphs in green boxes, five number boxes and three
tables. A person with a new bed asks how much, with what, and what the sky
gives, so the page is three cards:

* **A dry week**: the litres as one large number, how long that is at the
  tap, and what is left of it once the plants have grown in.
* **What a hose reaches**: the yard from above, each plant by the hose it
  takes from the nearest spigot.
* **Rain and the roof**: the summer's rain month by month, and where the
  roof's share of it goes. A house needs no plants to shed rain, so with a roof
  in the yard this card is there before the first one (V5.13, F475).

The five numbers a person can set, and the tables, are a fold away each.
**No balance of rain against need is drawn or said** (R38). The words and the
tables are ``water_words``', the figures ``water_budget``'s.
"""

from __future__ import annotations

from typing import Callable

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QDoubleSpinBox, QFormLayout, QHBoxLayout, QSpinBox, QVBoxLayout,
)

from src import glyphs
from src import picture_style as ps
from src import water_budget as wb
from src import water_words as ww
from src.design_cards import (
    Card, Fold, Page, Pair, clear, link, marked, nothing, text,
)
from src.pictures import Columns, Key, RangeBars, Shares, Span
from src.yard_sketch_view import YardSketch, hose_inks

_EMPTY = "Place plants to see the water they need."


class WaterPage(Page):
    """See the module notes."""

    #: One of the five numbers was changed.
    changed = pyqtSignal()
    #: The way to put something on the map was pressed: which of the page's
    #: inputs it answers (``yard_kinds.Kind.water``).
    place_asked = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__("Water", parent)
        #: Where the design is read from; the panel's layout sets it.
        self.project: Callable[[], dict] = dict
        self.empty = self.add(nothing(_EMPTY))
        self.week = self._build_week()
        self.tap = self._build_tap()
        self.pair = self.add(Pair(self.week, self.tap, wide=540))
        self.sky = self.add(self._build_sky())
        self.given = self.add(Fold("Your garden, roof and barrels",
                                   self._build_given()))
        body = clear()
        col = QVBoxLayout(body)
        col.setContentsMargins(0, 0, 0, 0)
        #: The rule and the reach in full, and the tables.
        self.answer, self.results = text("", "body"), text("", "body")
        for label in (self.answer, self.results):
            label.setTextFormat(Qt.TextFormat.RichText)
            col.addWidget(label)
        self.numbers = self.add(Fold("The numbers", body))
        self.col.addStretch(1)
        self.show_nothing()

    # ── The cards ────────────────────────────────────────────────────────

    def _build_week(self) -> Card:
        card = Card("A dry week", why=ww.WEEK)
        card.add(text("First summer, about", "note"))
        line = QHBoxLayout()
        line.setSpacing(6)
        self.litres = text("", "hero", wrap=False)
        line.addWidget(self.litres)
        line.addWidget(text("a week", "body", wrap=False), 0,
                       Qt.AlignmentFlag.AlignBottom)
        line.addStretch(1)
        card.col.addLayout(line)
        card.add(text(f"in any week without a good rain ({wb.GOOD_RAIN})",
                      "note"))
        self.years = card.add(RangeBars(colour=ps.WATER))
        self.minutes = card.add(marked(glyphs.tap, ""))
        card.col.addStretch(1)
        return card

    def _build_tap(self) -> Card:
        card = Card("What a hose reaches", why=ww.REACH)
        self.sketch = card.add(YardSketch(least=90, most=210))
        self.key = card.add(Key())
        self.reach = card.add(text("", "body"))
        self.place_tap = link("Place a spigot", tip="Placement › Yard › Water "
                                                    "› Spigot")
        self.place_tap.clicked.connect(
            lambda: self.place_asked.emit("spigots"))
        card.col.addWidget(self.place_tap, 0, Qt.AlignmentFlag.AlignLeft)
        card.col.addStretch(1)
        return card

    def _build_sky(self) -> Card:
        card = Card("Rain and the roof", why="…")
        self.months = card.add(Columns(colour=ps.WATER))
        self.rain = card.add(text("", "body"))
        self.fates = card.add(Shares())
        self.fates_key = card.add(Key())
        self.barrels = card.add(marked(glyphs.drop, ""))
        self.place_spout = link("Place the downspouts",
                                tip="Placement › Yard › Water › Downspout")
        self.place_spout.clicked.connect(
            lambda: self.place_asked.emit("downspouts"))
        card.col.addWidget(self.place_spout, 0, Qt.AlignmentFlag.AlignLeft)
        return card

    def _build_given(self):
        """The five numbers. They start from the design (the outline, its
        roofs, its barrels, ponds and swales) and can be set by hand."""
        from src.runoff import BARREL_L
        self.garden_m2 = self._box(QDoubleSpinBox(), 1, 50000, 200, " m²")
        self.roof_m2 = self._box(QDoubleSpinBox(), 0, 1000, 80, " m²")
        self.barrel_count = self._box(QSpinBox(), 0, 50, 2)
        self.swales = self._box(QSpinBox(), 0, 20, 0)
        self.ponds = self._box(QSpinBox(), 0, 10, 0)
        body = clear()
        form = QFormLayout(body)
        form.setContentsMargins(0, 0, 0, 0)
        for words, box in (
                ("Garden", self.garden_m2), ("Roof", self.roof_m2),
                (f"Rain barrels ({BARREL_L:.0f} L)", self.barrel_count),
                ("Swales", self.swales), ("Ponds", self.ponds)):
            label = text(words, "body", wrap=False)
            label.setBuddy(box)
            box.setAccessibleName(words)
            form.addRow(label, box)
        return body

    def _box(self, box, least, most, value, suffix: str = ""):
        box.setRange(least, most)
        box.setValue(value)
        box.setSuffix(suffix)
        box.setMinimumHeight(26)
        box.valueChanged.connect(lambda _v: self.changed.emit())
        return box

    # ── What it shows ────────────────────────────────────────────────────

    def show_nothing(self, *, site_config=None, roof_results=None,
                     roofs: list = (), spouts: int = 0) -> None:
        """Nothing planted: what the plants need is not said, and what the
        yard's own roofs shed still is."""
        self.answer.setText("")
        self.results.setText("No plants placed yet.")
        self._show_cards(False)
        if roofs or roof_results:
            self._show_sky(site_config, roof_results, roofs, spouts)
            self.sky.setVisible(True)

    def _show_cards(self, on: bool) -> None:
        self.empty.setVisible(not on)
        for part in (self.pair, self.sky, self.given, self.numbers):
            part.setVisible(on)

    def show_water(self, plants: list, *, site_config=None, reach=None,
                   roof_results=None, roofs: list = (),
                   spouts: int = 0) -> None:
        """The design's water: its plants as the panel is handed them, the
        site's own data, each plant's distance to a spigot
        (``wb.tap_reach``), the downspouts' water (``src/runoff.py``), how
        many ``spouts`` there are while that is still being worked out, and
        the yard's own ``roofs`` (``frontage.roofs_in``), which the box holds
        until a person types another."""
        demand = wb.demand_by_type(plants)
        rain, roof, given = self._show_sky(site_config, roof_results, roofs,
                                           spouts)
        self.answer.setText(ww.answer_html(plants, reach))
        self.results.setText(ww.numbers_html(demand, given, rain, roof))
        self._say_week(plants, demand)
        self._say_reach(reach or {})
        self._show_cards(True)

    def _show_sky(self, site_config, roof_results, roofs: list,
                  spouts: int) -> tuple:
        """The rain and the roof, by the boxes as they stand."""
        roof_m2 = self.roof_m2.value()
        given = ww.Given(self.garden_m2.value(), roof_m2,
                         self.barrel_count.value(), self.swales.value(),
                         self.ponds.value(),
                         len(roofs) if round(sum(roofs), 1) == roof_m2 else 0)
        rain = wb.rainfall(site_config)
        roof = wb.roof_water(roof_results or [], sum(rain[0][4:9]))
        self._say_sky(rain, roof, given)
        self.place_spout.setVisible(not (roof["downspouts"] or spouts))
        return rain, roof, given

    def _say_week(self, plants: list, demand: dict) -> None:
        first = wb.first_summer_weekly_litres(plants)
        later = ww.weekly(demand)[1]
        self.litres.setText(ww.litres_words(first))
        self.years.show_rows([
            Span(name, litres, litres, ww.litres_words(litres),
                 f"{name}: about {ww.litres_words(litres)} a week{more}")
            for name, litres, more in (
                ("First summer", first, ""),
                ("From year 3", later, ", only in a drought"))])
        self.minutes.words.setText(
            f"About {wb.tap_time(first)} at the tap.")

    def _say_reach(self, reach: dict) -> None:
        some = bool(reach.get("taps") and reach.get("metres"))
        for part in (self.sketch, self.key):
            part.setVisible(some)
        self.reach.setText(ww.reach_words(reach) if some else ww.NO_TAP)
        self.place_tap.setVisible(not some or bool(wb.hose_counts(reach)[2]))
        if some:
            from src.yard_sketch import sketch
            self.sketch.show_reach(sketch(self.project() or {}), wb.HOSE_M,
                                   wb.tap_words(reach, []))
            self.key.show_key(ww.reach_key(reach, hose_inks()))

    def _say_sky(self, rain: tuple, roof: dict, given: ww.Given) -> None:
        months, source = rain
        summer, mm = months[4:9], sum(months[4:9])
        self.sky.why.set_words(f"Rainfall: {source}. A roof sheds about 80% "
                               "of a summer's rain, an estimate.")
        self.months.setVisible(mm > 0)
        self.months.show_columns(
            [(name, v, f"{v:.0f}") for name, v in zip(ww.SUMMER, summer)],
            f"Rain, May to September: {mm:.0f} mm. " + ", ".join(
                f"{n} {v:.0f}" for n, v in zip(ww.SUMMER, summer)))
        fall = f"{mm:.0f} mm, May to September." if mm else f"{source}."
        roofed = ww.roof_line(roof, given, mm)
        self.rain.setText(f"{fall} {roofed}".strip())
        fates = [(w, n, c, f"{w}: {wb.round_litres(n)} L")
                 for w, n, c in ww.fates(roof)]
        self.fates.show_parts(fates, "Where the roof's water goes. "
                              + ". ".join(said for *_, said in fates))
        # What is not known is the empty part of the bar, a ring in the key.
        self.fates_key.show_key([(c if c != ps.WELL else False, said)
                                 for _w, _n, c, said in fates])
        self.fates.setVisible(bool(fates))
        self.barrels.words.setText(ww.barrel_line(given.barrels))
        self.barrels.setVisible(bool(given.barrels))

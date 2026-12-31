"""
yard_overview_page.py — Design › Overview, the six cards (OV-2, V3.27;
docs/homeowner/06-yard-overview.md §4, §6; drawn rather than written since
V5.03, F408, docs/plans/V5.03-the-design-tab-in-pictures.md).

Design principle P6 — see docs/DESIGN_PHILOSOPHY.md.

Draws :func:`src.yard_overview_items.overview`: a heading, then one card per
item with its title, its status in words (never a mark alone), a picture of
its figures and one thing to press:

* **flowers**: the months, each column made of its own flowers' colours; a
  press on one opens that month of *Through the year*;
* **food**: how many kinds, three of them in photographs, the nest;
* **native** and **cover**: how many of the kinds belong here, and the lot
  from above with its bare ground, side by side where there is room;
* **street**: the five signs of care, each drawn, the missing ones dashed;
* **cost**: bars from the low figure to the high.

An item's own sentences (``Item.lines``: the PDF prints them, the API returns
them) are the card's description to a screen reader, with nothing left out; the
two a sighted person may ask about are behind an ⓘ. A title with a ▸ opens the
page that explains it (MD-4). What the buttons do is
``src/yard_overview_flow.py``'s.
"""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from PyQt6.QtCore import QPointF, QRectF, QSize, Qt, pyqtSignal
from PyQt6.QtGui import QColor, QFontMetricsF, QPen
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QSizePolicy, QVBoxLayout

from src import glyphs
from src import picture_style as ps
from src.design_cards import (
    Card, Page, Pair, action, clear, link, marked, text,
)
from src.month_chart import MonthChart
from src.photo_tiles import (
    PhotoCredits, TileGrid, animal_rows, animal_tile,
)
from src.pictures import Dial, Key, Picture, RangeBars, Span, face
from src.qt_safety import put_away
from src.yard_sketch_view import YardSketch

#: The signs of care, in as few words as say them (``cues_to_care``).
SIGNS = {"mown_edge": "Mown strip", "crisp_border": "Clear edge",
         "height_graded": "Tall at the back", "visible_path": "A path",
         "showy_repeat": "A flower repeated"}


class Sign(Picture):
    """One sign of care: its drawing in a ring with a tick, or dashed."""

    ROUND = 44
    _LAID = (Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop
             | Qt.TextFlag.TextWordWrap)

    def __init__(self, key: str, there: bool, parent=None):
        super().__init__(parent)
        self._key, self._there = key, there
        self._words = SIGNS.get(key, "")
        self.setMinimumWidth(50)
        policy = self.sizePolicy()
        policy.setVerticalPolicy(QSizePolicy.Policy.Preferred)
        policy.setHeightForWidth(True)
        self.setSizePolicy(policy)
        self.say(f"{self._words}: {'in place' if there else 'not yet'}")
        self.setToolTip(self.accessibleName())

    def heightForWidth(self, width: int) -> int:         # noqa: N802 (Qt)
        """The ring, and its words on as many lines as they need."""
        words = QFontMetricsF(face(self, ps.SMALL)).boundingRect(
            QRectF(0, 0, width, 100), int(self._LAID), self._words)
        return round(self.ROUND + 8 + words.height())

    def sizeHint(self) -> QSize:                         # noqa: N802 (Qt)
        return QSize(80, self.heightForWidth(80))

    def paintEvent(self, _event):                        # noqa: N802 (Qt)
        p = self._painter()
        r = self.ROUND
        ring = QRectF((self.width() - r) / 2, 1, r, r)
        if self._there:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(ps.WELL))
        else:
            pen = QPen(QColor(ps.STATUS["look"]), 1.4,
                       Qt.PenStyle.CustomDashLine)
            pen.setDashPattern([3, 3])
            p.setPen(pen)
            p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawEllipse(ring)
        glyphs.care(p, ring.adjusted(9, 9, -9, -9), self._key,
                    ps.HEAD if self._there else ps.MUTED)
        if self._there:
            c = QPointF(ring.right() - 5, ring.top() + 6)
            p.setPen(QPen(QColor(ps.CARD), 2))
            p.setBrush(QColor(ps.LEAF))
            p.drawEllipse(c, 7.5, 7.5)
            p.setPen(QPen(QColor(ps.CARD), 1.8, Qt.PenStyle.SolidLine,
                          Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
            p.drawPolyline([c + QPointF(-3.2, 0.2), c + QPointF(-0.8, 2.8),
                            c + QPointF(3.4, -2.4)])
        p.setFont(face(self, ps.SMALL))
        p.setPen(QColor(ps.BODY if self._there else ps.STATUS["look"]))
        p.drawText(QRectF(0, r + 6, self.width(), 40), int(self._LAID),
                   self._words)


class OverviewPage(Page):
    """The Overview page. ``action_requested(target)`` when a card's button,
    title, link or month is pressed."""

    action_requested = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__("How your yard is doing", parent)
        self.setObjectName("overviewPage")
        self.body.setAccessibleName("Overview")
        self.cards: dict = {}
        self.buttons: dict = {}
        self.links: dict = {}
        self.animals: Optional[TileGrid] = None
        self.show_items("", [])

    def _clear(self):
        while self.col.count():
            item = self.col.takeAt(0)
            w = item.widget()
            if w is not None:
                put_away(w)
        self.cards, self.buttons, self.links = {}, {}, {}
        self.animals = None

    def show_items(self, heading: str, items: list) -> None:
        from src.yard_overview_items import TITLE
        keep = self.verticalScrollBar().value()
        self._clear()
        self.add(text(TITLE, "page"))
        if heading:
            self.add(text(heading, "note"))
        side = None
        for item in items:
            card = self._card(item)
            self.cards[item.key] = card
            if item.key == "native":
                side = card                   # it stands beside the next
            elif side is not None:
                self.add(Pair(side, card, wide=400))
                side = None
            else:
                self.add(card)
        if self.animals is not None:
            self.add(PhotoCredits(self.animals.tiles))
        self.col.addStretch()
        self.verticalScrollBar().setValue(keep)

    # ── A card ───────────────────────────────────────────────────────────

    def _card(self, item) -> Card:
        if item.key == "empty":
            card = Card()
            card.setAccessibleName(item.title)
        else:
            card = Card(item.title, status=item.status,
                        status_word=item.status_word,
                        why=item.figure.get("caveat", ""),
                        stacked=item.key in ("native", "cover"))
        card.setAccessibleDescription(" ".join(item.lines))
        self._way_in(card, item)
        draw = getattr(self, f"_draw_{item.key}", None)
        if draw is not None and item.figure:
            draw(card, item)
        else:
            for line in item.lines:
                card.add(text(line))
        self._foot(card, item)
        return card

    def _way_in(self, card: Card, item) -> None:
        """The title opens the page that explains the item: its *more*, or a
        good item's one action when that only shows a page."""
        words, target = item.more or ("", "")
        store = self.links
        if not target.startswith(("page:", "advanced:")):
            words, target, store = item.action, item.target, self.buttons
        if not target.startswith(("page:", "advanced:")) or not card.title:
            return
        words = words.replace(" ▸", "")
        # MD-4's links open an advanced page and say so.
        name = (f"{words}: more detail" if target.startswith("advanced:")
                else words)
        store[item.key] = self._wire(card.opens(name, words), target)

    def _wire(self, button, target: str):
        button.clicked.connect(lambda _c=False, t=target:
                               self.action_requested.emit(t))
        return button

    def _foot(self, card: Card, item) -> None:
        """What is left to press: something to do, or the 3D's door. Each on
        a line of its own: side by side, the longest pair was wider than the
        panel in CI's font."""
        if item.action and item.key not in self.buttons:
            self.buttons[item.key] = self._wire(
                action(item.action, item.status == "look"), item.target)
            card.row(self.buttons[item.key], None)
        if item.more and item.key not in self.links:
            words, target = item.more
            self.links[item.key] = self._wire(link(words), target)
            count = self._signs_said(item)
            card.row(*([count] if count else []), None, self.links[item.key])

    @staticmethod
    def _signs_said(item) -> Optional[QLabel]:
        cues = item.figure.get("cues") or []
        there = sum(1 for _k, on, _w in cues if on)
        return (text(f"{there} of {len(cues)} signs of care", "note")
                if cues else None)

    # ── What each draws ──────────────────────────────────────────────────

    def _draw_flowers(self, card: Card, item) -> None:
        months = item.figure["months"]
        with_flowers = [m.month for m in months if m.flowers] or [4, 10]
        first, last = min(4, with_flowers[0]), max(10, with_flowers[-1])
        chart = MonthChart(lower=False, plot=84)
        chart.show_months([m for m in months if first <= m.month <= last],
                          now=datetime.now().month)
        chart.picked.connect(
            lambda m: self.action_requested.emit(f"page:year:{m}"))
        card.add(chart)
        if item.status == "look":
            card.add(text(" ".join(item.lines)))

    def _draw_food(self, card: Card, item) -> None:
        fig = item.figure
        said = clear()
        col = QVBoxLayout(said)
        col.setContentsMargins(0, 0, 0, 0)
        col.setSpacing(0)
        col.addWidget(text(f"{fig['kinds']:,}", "hero", wrap=False))
        col.addWidget(text("kinds of wildlife recorded as eating these "
                           "plants", "note"))
        col.addStretch()
        rows = animal_rows(a["fauna_id"] for a in fig["animals"])
        grid = self.animals = TileGrid(least=74, most=3, lines=3)
        grid.show_tiles([animal_tile(dict(rows.get(a["fauna_id"]) or {},
                                          id=a["fauna_id"],
                                          taxon=a["taxon"]), a["name"])
                         for a in fig["animals"]])
        grid.pressed.connect(
            lambda key: self.action_requested.emit(f"page:year:{key}"))
        card.add(Pair(said, grid, wide=330, gap=12, shares=(3, 7))
                 if fig["animals"] else said)
        good = fig["nest"] in ("clears", "partway")
        card.add(marked(lambda p, r: glyphs.animal(
            p, r, "bird", ps.HEAD if good else ps.STATUS["look"]),
            item.lines[1]))

    def _draw_native(self, card: Card, item) -> None:
        fig = item.figure
        dial = Dial(size=124)
        dial.show_figure(fig["native"] / max(1, fig["kinds"]),
                         str(fig["native"]), f"of {fig['kinds']}",
                         item.lines[0])
        card.col.addStretch(1)
        card.row(None, dial, None)
        words = text(f"kinds {fig['where']}", "body")
        words.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        card.add(words)
        for some, what in ((fig["away"], "Not"),
                           (fig["lost"], "Not in the catalogue")):
            if some:
                more = len(some) - 3
                card.add(text(f"{what}: " + ", ".join(some[:3])
                              + (f" and {more} more" if more > 0 else ""),
                              "note"))
        if fig.get("rust"):
            card.add(text(fig["rust"], "note"))
        card.col.addStretch(2)

    def _draw_cover(self, card: Card, item) -> None:
        fig = item.figure
        plan = YardSketch(least=80, most=136)
        plan.show_cover(fig["sketch"], " ".join(item.lines))
        card.add(plan)
        key = Key()
        key.show_key([(ps.LEAF, "covered"), (ps.BARE, "bare")])
        card.add(key)
        words = fig["words"]
        card.add(text(f"{words[0].upper()}{words[1:]} covered, once grown"))
        card.add(text(f"{fig['covered_m2']:,.0f} of {fig['area_m2']:,.0f} m²",
                      "note"))
        card.col.addStretch()

    def _draw_street(self, card: Card, item) -> None:
        row = QHBoxLayout()
        row.setSpacing(0)
        for key, there, _words in item.figure["cues"]:
            row.addWidget(Sign(key, there), 1)
        card.col.addLayout(row)
        if item.figure.get("next"):
            card.add(text(item.figure["next"]))

    def _draw_cost(self, card: Card, item) -> None:
        from src.yard_overview_items import _dollars, _range
        fig = item.figure
        money = RangeBars()
        money.show_rows([Span(name, lo, hi, _dollars(lo, hi))
                         for name, lo, hi in fig["money"]])
        card.add(money)
        if fig["hours"]:                         # with nothing planted, none
            hours = RangeBars(colour=ps.HOURS)
            hours.show_rows([Span(name, lo, hi,
                                  f"{_range(lo, hi)} hours a year")
                             for name, lo, hi in fig["hours"]])
            card.add(hours)
        if fig["litres"]:
            card.add(marked(glyphs.drop, f"{fig['litres']} L a week in the "
                             f"first summer, when it is dry"))

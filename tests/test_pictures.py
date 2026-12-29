"""
tests/test_pictures.py — the kit the Design tab's pictures are made of (V5.03,
F408): the colours, the drawn things, the cards and the photographs.

The colours are measured here, not judged. The first build drew covered ground
in the leaf green and bare ground in a tan, and to somebody with protanopia the
two were one colour (2.7 apart, where 8 is the least that can be told): the
picture of what is still bare said nothing to them.
"""

import os
import sys
import time
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from src import picture_style as ps  # noqa: E402
from tests._support import qapp  # noqa: E402

try:
    from PyQt6.QtWidgets import QApplication  # noqa: F401 (is Qt here?)
    _HAVE_QT = True
except ImportError:                                        # pragma: no cover
    _HAVE_QT = False


# ── Seeing a colour as somebody else does ───────────────────────────────────

#: Machado, Oliveira and Fernandes (2009), the whole of each deficiency.
_AS = {
    "protan": ((0.152286, 1.052583, -0.204868), (0.114503, 0.786281, 0.099216),
               (-0.003882, -0.048116, 1.051998)),
    "deutan": ((0.367322, 0.860646, -0.227968), (0.280085, 0.672501, 0.047413),
               (-0.011820, 0.042940, 0.968881)),
    "tritan": ((1.255528, -0.076749, -0.178779),
               (-0.078411, 0.930809, 0.147602), (0.004733, 0.691367, 0.303900)),
}


def _linear(colour):
    parts = [int(colour.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
            for c in parts]


def _times(matrix, v):
    return [sum(a * b for a, b in zip(row, v)) for row in matrix]


def contrast(a, b):
    light = sorted((0.2126 * r + 0.7152 * g + 0.0722 * b_
                    for r, g, b_ in (_linear(a), _linear(b))), reverse=True)
    return (light[0] + 0.05) / (light[1] + 0.05)


def apart(a, b, kind=None):
    """How far apart two colours are (OKLab, a hundredfold), to somebody with
    ``kind`` of colour blindness."""
    def lab(colour):
        v = _linear(colour)
        if kind:
            v = [max(0.0, min(1.0, c)) for c in _times(_AS[kind], v)]
        lms = _times(((0.4122214708, 0.5363325363, 0.0514459929),
                      (0.2119034982, 0.6806995451, 0.1073969566),
                      (0.0883024619, 0.2817188376, 0.6299787005)), v)
        return _times(((0.2104542553, 0.7936177850, -0.0040720468),
                       (1.9779984951, -2.4285922050, 0.4505937099),
                       (0.0259040371, 0.7827717662, -0.8086757660)),
                      [abs(c) ** (1 / 3) for c in lms])
    return 100 * sum((x - y) ** 2 for x, y in zip(lab(a), lab(b))) ** 0.5


class Colours(unittest.TestCase):

    def test_words_can_be_read_on_every_card(self):
        for ink in (ps.INK, ps.BODY, ps.MUTED, ps.HEAD, ps.LINK,
                    *ps.STATUS.values()):
            for behind in (ps.CARD, ps.PANEL, ps.HOVER, ps.CHOSEN):
                self.assertGreaterEqual(contrast(ink, behind), 4.5,
                                        f"{ink} on {behind}")

    def test_a_mark_can_be_seen_on_its_card(self):
        for mark in (ps.FLOWER, ps.FRUIT, ps.HARVEST, ps.LEAF, ps.WATER,
                     ps.SNOW, ps.HOURS, ps.BARE, ps.FAR):
            self.assertGreaterEqual(contrast(mark, ps.CARD), 3.0, mark)

    def _told_apart(self, colours, least=8.0, plain=15.0):
        for i, a in enumerate(colours):
            for b in colours[i + 1:]:
                self.assertGreaterEqual(apart(a, b), plain, f"{a} and {b}")
                for kind in ("protan", "deutan"):
                    self.assertGreaterEqual(apart(a, b, kind), least,
                                            f"{a} and {b}, {kind}")

    def test_colours_drawn_together_are_told_apart_by_everybody(self):
        self._told_apart((ps.FLOWER, ps.FRUIT, ps.HARVEST))
        self._told_apart((ps.LEAF, ps.BARE))
        self._told_apart((ps.WATER, ps.SNOW, ps.LEAF))       # the year's rain

    def test_where_the_roofs_water_goes_is_told_apart(self):
        from src.water_words import FATE_INK
        drawn = {c for c in FATE_INK.values() if c != ps.WELL}
        self.assertEqual(len(drawn), len(FATE_INK) - 1,
                         "two ends of the water share a colour")
        self._told_apart(sorted(drawn))

    @unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
    def test_a_hoses_reach_is_told_apart(self):
        from src.yard_sketch_view import hose_inks
        self._told_apart(hose_inks())

    @unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
    def test_the_records_are_steps_of_one_green_and_none_is_hollow(self):
        """More records is lighter, a step you can see each time; no record
        yet is the empty bar, for unknown is not a low score (P9)."""
        from src.habitat_page import _RECORD_INK
        steps = [_RECORD_INK[k] for k in ("low", "medium", "high")]
        light = [contrast(c, "#000000") for c in steps]
        self.assertEqual(light, sorted(light))
        for a, b in zip(steps, steps[1:]):
            self.assertGreaterEqual(apart(a, b), 6.0)
        self.assertGreaterEqual(contrast(steps[0], ps.CARD), 3.0)
        self.assertEqual(_RECORD_INK["unknown"], ps.WELL)

    def test_a_mix_is_between_the_two(self):
        self.assertEqual(ps.mix("#ffffff", "#000000", 1.0), "#ffffff")
        self.assertEqual(ps.mix("#ffffff", "#000000", 0.0), "#000000")
        self.assertEqual(ps.mix("#ff0000", "#0000ff", 0.5), "#800080")


# ── The drawn things ────────────────────────────────────────────────────────

@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class Drawn(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()

    def _drawn(self, picture, width=400, height=None):
        """``picture`` at a width, painted once, which is when it learns what
        is under the pointer."""
        tall = height or max(picture.sizeHint().height(),
                             picture.minimumHeight(), 1)
        if picture.hasHeightForWidth():
            tall = picture.heightForWidth(width)
        picture.resize(width, tall)
        self.addCleanup(picture.deleteLater)
        return picture.grab().toImage()

    @staticmethod
    def _pixels(image, colour):
        from PyQt6.QtGui import QColor
        want = QColor(colour).rgb()
        return sum(image.pixel(x, y) == want for x in range(image.width())
                   for y in range(image.height()))

    def test_a_meter_is_as_full_as_its_share(self):
        from src.pictures import Meter
        for share, mark in ((0.25, None), (0.9, 0.7)):
            meter = Meter()
            meter.show_share(share, "a share", mark=mark)
            image = self._drawn(meter, 200)
            row = [image.pixelColor(x, 6).name() for x in range(200)]
            self.assertAlmostEqual(row.count(ps.LEAF) / 200, share, delta=.04)
            self.assertEqual(meter.accessibleName(), "a share")

    def test_a_share_that_is_a_range_is_solid_to_its_low_end(self):
        from src.pictures import Meter
        meter = Meter()
        meter.show_share(0.3, "30 to 60%", high=0.6)
        image = self._drawn(meter, 200)
        row = [image.pixelColor(x, 6).name() for x in range(200)]
        self.assertAlmostEqual(row.count(ps.LEAF) / 200, 0.3, delta=.04)
        pale = ps.mix(ps.LEAF, ps.CARD, .45)
        self.assertAlmostEqual(row.count(pale) / 200, 0.3, delta=.04)

    def test_bars_share_one_scale_and_say_themselves(self):
        from src.pictures import RangeBars, Span
        bars = RangeBars()
        bars.show_rows([Span("Year 1", 50, 100, "50–100 h"),
                        Span("Years 2–4", 25, 50, "25–50 h")])
        self.assertEqual(bars.accessibleName(),
                         "Year 1: 50–100 h. Years 2–4: 25–50 h")
        image = self._drawn(bars, 500)
        first, second = ([image.pixelColor(x, y).name()
                          for x in range(500)].count(ps.LEAF)
                         for y in (12, 37))
        self.assertGreater(first, 40)
        self.assertAlmostEqual(second / first, 0.5, delta=0.06)

    def test_a_narrow_panel_puts_the_bar_under_its_words(self):
        from src.pictures import RangeBars, Span
        bars = RangeBars()
        bars.show_rows([Span("One", 1, 2, "1–2")] * 3)
        self.assertEqual(bars.heightForWidth(bars.WIDE), 3 * bars.ROW)
        self.assertEqual(bars.heightForWidth(bars.WIDE - 1), 3 * bars.TALL)
        bars.show_rows([Span("One", 1, 2, "1–2")] * 3, line=(1.5, "yours"))
        self.assertGreater(bars.heightForWidth(bars.WIDE), 3 * bars.ROW)

    def test_the_line_to_compare_with_keeps_its_place_on_the_scale(self):
        """A line past every bar stretches the scale: it had been possible
        for *your 40 h* to stand where the bars ended."""
        from src.pictures import RangeBars, Span
        bars = RangeBars()
        bars.show_rows([Span("Year 1", 5, 10, "5–10 h")], line=(40, "yours"))
        self.assertEqual(bars._most, 40)

    def test_a_part_of_none_is_neither_drawn_nor_named(self):
        from src.pictures import Shares
        shares = Shares()
        shares.show_parts([("well recorded", 6, ps.LEAF),
                           ("barely recorded", 0, ps.FAR),
                           ("not known", 2, ps.WELL, "2 nobody has looked for")
                           ], "Six of eight")
        self.assertEqual([p[0] for p in shares.parts()],
                         ["well recorded", "not known"])
        image = self._drawn(shares, 200)
        self.assertEqual(self._pixels(image, ps.FAR), 0)
        from PyQt6.QtCore import QPoint
        self.assertEqual(shares.words_at(QPoint(20, 7)), "6 well recorded")
        self.assertEqual(shares.words_at(QPoint(190, 7)),
                         "2 nobody has looked for")

    def test_a_key_takes_the_lines_it_needs(self):
        from src.pictures import Key
        key = Key()
        key.show_key([(ps.LEAF, "covered"), (ps.BARE, "bare ground"),
                      (False, "not known yet")])
        self.assertEqual(key.accessibleName(),
                         "covered, bare ground, not known yet")
        self.assertEqual(key.heightForWidth(600), key.LINE)
        self.assertEqual(key.heightForWidth(120), 3 * key.LINE)
        key.show_key([])
        self.assertTrue(key.isHidden())

    def test_columns_stand_under_their_figures(self):
        from src.pictures import Columns
        rain = Columns(colour=ps.WATER)
        rain.show_columns([("May", 40, "40"), ("Jun", 80, "80")], "Rain")
        image = self._drawn(rain, 200)
        half = [sum(image.pixelColor(x, y).name() == ps.WATER
                    for y in range(image.height())) for x in (50, 150)]
        self.assertAlmostEqual(half[0] / half[1], 0.5, delta=0.06)

    def test_a_dial_and_steps_say_what_they_show(self):
        from src.pictures import Dial, Steps
        dial = Dial()
        dial.show_figure(0.9, "90", "of 100", "Habitat score: 90 out of 100")
        self._drawn(dial, dial.width())
        self.assertEqual(dial.accessibleName(), "Habitat score: 90 out of 100")
        steps = Steps()
        steps.show_step(2, "a fair likeness")
        image = self._drawn(steps, steps.width())
        self.assertGreater(self._pixels(image, ps.LEAF),
                           self._pixels(image, ps.WELL))
        self.assertEqual(steps.accessibleName(), "a fair likeness")

    def test_the_pointer_is_shown_words_and_never_markup(self):
        """A picture may name a plant as the design's writer named it, and Qt
        reads a tooltip that has a tag in it as markup (V4.32, V5.11)."""
        from src.pictures import Dial, Meter, Shares, Steps, plain
        from src.yard_sketch import Sketch
        from src.yard_sketch_view import YardSketch
        words = "<img src=x>Evans Cherry & 2 more"
        shown = plain(words)
        self.assertEqual(shown, "<p>&lt;img src=x&gt;Evans Cherry &amp; 2 more</p>")
        self.assertEqual(plain("Ash & Elm\nmore"), "Ash & Elm\nmore")
        for made, show in (
                (Dial(), lambda p: p.show_figure(0.5, "1", "of 2", words)),
                (Meter(), lambda p: p.show_share(0.5, words)),
                (Steps(), lambda p: p.show_step(1, words)),
                (Shares(), lambda p: p.show_parts([], words)),
                (YardSketch(), lambda p: p.show_cover(Sketch(), words))):
            with self.subTest(made=type(made).__name__):
                show(made)
                self.assertEqual(made.toolTip(), shown)
                self.assertEqual(made.accessibleName(), words)

    def test_a_picture_with_nothing_to_show_draws(self):
        from src.month_chart import MonthChart
        from src.pictures import Columns, Key, RangeBars, Shares
        for made in (Columns(), Key(), RangeBars(), Shares(), MonthChart()):
            self._drawn(made, 300, 100)


# ── The year's chart ────────────────────────────────────────────────────────

@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TheYearsChart(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()

    def _chart(self, **kw):
        from src.month_chart import MonthChart
        from src.season_picture import Month
        chart = MonthChart(**kw)
        self.addCleanup(chart.deleteLater)
        chart.show_months(
            [Month(m, (("white", 2), ("yellow", 1)) if m in (6, 7) else (),
                   3 if m in (6, 7) else 0, 1 if m == 8 else 0,
                   gap=m in (4, 5, 8, 9, 10)) for m in range(1, 13)], now=6)
        chart.resize(500, chart.height())
        chart.grab()
        return chart

    def test_a_press_an_arrow_and_home_open_a_month(self):
        from PyQt6.QtCore import QPoint, Qt
        from PyQt6.QtTest import QTest
        chart, asked = self._chart(), []
        chart.picked.connect(asked.append)
        for month in (1, 7, 12):
            at = chart._column(month - 1).center()
            QTest.mouseClick(chart, Qt.MouseButton.LeftButton,
                             pos=QPoint(int(at.x()), int(at.y())))
        QTest.keyClick(chart, Qt.Key.Key_Right)          # round the year's end
        QTest.keyClick(chart, Qt.Key.Key_Left)
        QTest.keyClick(chart, Qt.Key.Key_Home)
        QTest.keyClick(chart, Qt.Key.Key_End)
        self.assertEqual(asked, [1, 7, 12, 1, 12, 1, 12])

    def test_it_says_the_year_and_the_month_that_is_open(self):
        chart = self._chart()
        self.assertEqual(chart.accessibleName(),
                         "Kinds in flower each month: June 3, July 3.")
        self.assertEqual(chart.accessibleDescription(), "")
        chart.choose(6)
        self.assertEqual(chart.accessibleDescription(),
                         "June: 3 kinds in flower (1 yellow, 2 white).")
        from PyQt6.QtCore import QPoint
        may = chart._column(4).center()
        self.assertEqual(chart.words_at(QPoint(int(may.x()), int(may.y()))),
                         "May: nothing in flower.")

    def test_a_column_is_its_flowers_own_colours(self):
        from src.season_picture import SWATCHES
        chart = self._chart()
        image = chart.grab().toImage()
        x = int(chart._column(5).center().x())
        column = [image.pixelColor(x, y).name()
                  for y in range(chart.TOP + 96)]
        white, yellow = (column.count(SWATCHES[c]) for c in
                         ("white", "yellow"))
        self.assertGreater(yellow, 20)
        self.assertAlmostEqual(white / yellow, 2.0, delta=0.2)


# ── The cards ───────────────────────────────────────────────────────────────

@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class Cards(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()

    def _shown(self, widget, width, height=300):
        widget.resize(width, height)
        widget.show()
        self.addCleanup(widget.deleteLater)
        self._app.processEvents()
        return widget

    def test_an_ampersand_in_a_button_is_an_ampersand(self):
        """"Add a plant for Jul & Oct" had read "Jul _Oct": Qt takes one for
        a shortcut's mark."""
        from src.design_cards import action, link
        self.assertIn("Jul && Oct", link("Jul & Oct").text())
        self.assertEqual(action("Jul & Oct").text(), "Jul && Oct")
        self.assertEqual(link("Jul & Oct").accessibleName(), "Jul & Oct")

    def test_a_long_name_on_a_button_ends_in_dots(self):
        """V5.13: "Swap Desert Shooting Star" was cut off at both ends."""
        from src.design_cards import action
        words = "Swap Desert Shooting Star"
        button = self._shown(action(words, True), 150, 32)
        self.assertTrue(button.text().endswith("\u2026"), button.text())
        self.assertTrue(button.text().startswith("Swap Des"))
        self.assertLessEqual(button.fontMetrics().horizontalAdvance(
            button.text()), 150 - 28)
        self.assertEqual(button.toolTip(), words)
        self.assertEqual(button.accessibleName(), words)
        button.resize(button.sizeHint().width(), 32)
        self._app.processEvents()
        self.assertEqual((button.text(), button.toolTip()), (words, ""))

    def test_a_link_folds_where_the_panel_is_narrow(self):
        from src.design_cards import link
        made = self._shown(link("Take the cloth or cardboard off in spring"),
                           500, 30)
        self.assertNotIn("\n", made.text())
        self.assertLessEqual(made.minimumSizeHint().width(), 140)
        made.resize(170, 60)
        self._app.processEvents()
        self.assertEqual(made.text().count("\n"), 1)
        self.assertGreater(made.heightForWidth(170), made.heightForWidth(500))

    def test_a_status_is_a_word_and_never_a_window(self):
        from src.design_cards import Card, Status
        made = Status("look", "Worth a look")
        self.assertFalse(made.isVisible(), "a status alone opened a window")
        self.assertEqual(made.accessibleName(), "Worth a look")
        card = Card("Hours of work")
        self.assertIsNone(card.status)
        card.stands("look", "Year 1 may not fit")
        self.assertEqual(card.accessibleName(),
                         "Hours of work, Year 1 may not fit")
        self.assertFalse(card.status.isHidden())
        card.stands("", "")
        self.assertTrue(card.status.isHidden())
        self.assertEqual(card.accessibleName(), "Hours of work")

    def test_a_status_goes_under_the_title_where_there_is_no_room(self):
        from src.design_cards import Card, text
        card = Card("How much habitat this yard makes", status="good",
                    status_word="Looks good", why="Because")
        card.add(text("Words"))
        self._shown(card, 600)
        self.assertFalse(card._under)
        self.assertLess(card.minimumSizeHint().width(), 300)
        card.resize(280, 300)
        self._app.processEvents()
        self.assertTrue(card._under)
        self.assertGreater(card.status.mapTo(card, card.status.rect()
                                             .topLeft()).y(),
                           card.title.mapTo(card, card.title.rect()
                                            .bottomLeft()).y() - 4)
        card.resize(600, 300)
        self._app.processEvents()
        self.assertFalse(card._under)

    def test_a_pair_is_side_by_side_only_where_it_fits(self):
        from src.design_cards import Card, Page, Pair, text
        cards = [Card(n) for n in ("One", "Two")]
        for card in cards:
            card.add(text("Some words that wrap where they must."))
        page = Page("Two cards")
        pair = page.add(Pair(*cards, wide=420))
        page.col.addStretch(1)
        self._shown(page, 640)
        self.assertTrue(pair.across())
        self.assertAlmostEqual(cards[0].width(), cards[1].width(), delta=2)
        self.assertLess(pair.minimumSizeHint().width(), 300)
        page.resize(320, 400)
        for _ in range(3):
            self._app.processEvents()
        self.assertFalse(pair.across())
        self.assertGreater(cards[1].y(), cards[0].y())
        self.assertLessEqual(page.body.width(), page.viewport().width())

    def test_a_fold_a_strip_and_a_why_are_controls(self):
        from src.design_cards import Choice, Fold, Why, text
        fold = Fold("The numbers", text("Forty rows"))
        self._shown(fold, 300)
        self.assertFalse(fold.is_open())
        self.assertTrue(fold.body.isHidden())
        fold.button.click()
        self.assertTrue(fold.is_open())
        self.assertFalse(fold.body.isHidden())
        asked = []
        strip = self._shown(Choice([("10", "Year 10"), ("15", "Year 15")],
                                   "The stage"), 300)
        strip.chosen.connect(asked.append)
        strip.choose(1)
        self.assertEqual((strip.at(), asked), (1, []))
        strip.buttons[0].click()
        self.assertEqual((strip.at(), asked), (0, [0]))
        self.assertEqual(strip.buttons[1].accessibleName(), "Year 15")
        why = Why("the score", "Seven parts")
        self.assertEqual((why.width(), why.height()), (24, 24))
        self.assertEqual(why.accessibleName(), "About the score")
        self.assertEqual(why.accessibleDescription(), "Seven parts")
        why.set_words("")
        self.assertTrue(why.isHidden())

    def test_the_wheel_over_a_slider_scrolls_the_page(self):
        """A person scrolling past the year's slider turned the year."""
        from PyQt6.QtCore import QPoint, QPointF, Qt
        from PyQt6.QtGui import QWheelEvent
        from src.design_cards import slider
        made = self._shown(slider("Year", 0, 40), 300, 40)
        made.setValue(20)

        def roll():
            event = QWheelEvent(
                QPointF(20, 20), QPointF(made.mapToGlobal(QPoint(20, 20))),
                QPoint(0, 0), QPoint(0, -120), Qt.MouseButton.NoButton,
                Qt.KeyboardModifier.NoModifier,
                Qt.ScrollPhase.NoScrollPhase, False)
            self._app.sendEvent(made, event)
        made.clearFocus()
        roll()
        self.assertEqual(made.value(), 20)

    def test_a_page_goes_down_and_never_sideways(self):
        from PyQt6.QtCore import Qt
        from src.design_cards import Page
        page = Page("Water")
        self.addCleanup(page.deleteLater)
        self.assertEqual(page.horizontalScrollBarPolicy(),
                         Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.assertEqual(page.accessibleName(), "Water")


# ── The photographs ─────────────────────────────────────────────────────────

@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class ScrollBars(unittest.TestCase):
    """A stylesheet that says some of a scroll bar leaves the rest to the
    oldest Windows look: a dotted grey track with an arrow's box at each end,
    down the side of every page in the owner's screenshots."""

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()

    def test_the_track_is_plain_and_has_no_arrows(self):
        from PyQt6.QtCore import Qt
        from PyQt6.QtWidgets import QScrollArea, QWidget
        from src.ui_style import APP_STYLE
        area = QScrollArea()
        self.addCleanup(area.deleteLater)
        area.setStyleSheet(APP_STYLE)
        inside = QWidget()
        inside.setFixedSize(900, 900)
        area.setWidget(inside)
        area.resize(300, 300)
        area.show()
        self._app.processEvents()
        for way, bar in ((Qt.Orientation.Vertical, area.verticalScrollBar()),
                         (Qt.Orientation.Horizontal,
                          area.horizontalScrollBar())):
            with self.subTest(way=way.name):
                image = bar.grab().toImage()
                down = way == Qt.Orientation.Vertical
                long = image.height() if down else image.width()
                across = (image.width() if down else image.height()) // 2
                seen = [image.pixelColor(*((across, i) if down
                                           else (i, across))).name()
                        for i in range(long)]
                # At the start: the handle's margin, the handle, then track.
                self.assertEqual(set(seen[-long // 3:]), {"#1a2a1a"})
                self.assertIn("#5a8a5a", seen[:long // 3])
                self.assertEqual(seen[0], "#1a2a1a")
                self.assertLessEqual(len(set(seen)), 5, "a handle's soft "
                                     "ends and a plain track, no more")


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class Photographs(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()

    def _grid(self, n, width=340, **show):
        from src.photo_tiles import Tile, TileGrid
        grid = TileGrid()
        grid.resize(width, 400)
        grid.show_tiles([Tile(f"plant:{i}", f"Plant {i}") for i in range(n)],
                        **show)
        self.addCleanup(grid.deleteLater)
        return grid

    def test_two_rows_and_how_many_are_left(self):
        grid = self._grid(20, rows=2)
        n = grid.columns()
        self.assertEqual(len(grid.shown()), 2 * n - 1)
        more = grid.buttons()[-1]
        self.assertEqual(more.accessibleName(), f"Show {20 - 2 * n + 1} more")
        asked = []
        grid.pressed.connect(asked.append)
        grid.buttons()[0].click()
        self.assertEqual(asked, ["plant:0"])

    def test_what_must_be_seen_is_kept_when_the_rest_is_folded(self):
        grid = self._grid(20, rows=2, keep=2)
        self.assertEqual(grid.shown()[-2:], ["Plant 18", "Plant 19"])

    def test_the_same_list_again_keeps_what_was_opened(self):
        grid = self._grid(20, rows=2)
        grid.buttons()[-1].click()
        self.assertEqual(len(grid.shown()), 20)
        from src.photo_tiles import Tile
        same = [Tile(f"plant:{i}", f"Plant {i}", "a new note")
                for i in range(20)]
        grid.show_tiles(same, rows=2)
        self.assertEqual(len(grid.shown()), 20)
        grid.show_tiles(same[:12], rows=2)
        self.assertLess(len(grid.shown()), 12)

    def test_a_wider_panel_has_more_columns_and_every_tile_has_a_size(self):
        narrow, wide = self._grid(8, 260), self._grid(8, 700)
        self.assertEqual(narrow.columns(), 2)
        self.assertGreater(wide.columns(), 4)
        for grid in (narrow, wide):
            for button in grid.buttons():
                self.assertGreaterEqual(button.height(), 24)
                self.assertLessEqual(button.x() + button.width(),
                                     grid.width())
                self.assertTrue(button.accessibleName())

    def test_one_that_did_not_come_is_asked_for_again_later(self):
        """The connection dropped as a page opened, and its photographs
        stayed drawings until the app was started again."""
        from src.image_cache import fetches
        from src.photo_tiles import Photos
        store = Photos()
        self.addCleanup(store.deleteLater)
        asked, answer, landed = [], [None], []
        store.landed.connect(landed.append)

        def want():
            store.want("https://x/1.jpg")
            while fetches.busy():
                time.sleep(0.005)
            self._app.processEvents()
        with mock.patch("src.image_cache.resolve_image",
                        side_effect=lambda url, *_: asked.append(url)
                        or answer[0]):
            want()
            want()                        # painted again at once
            self.assertEqual((len(asked), landed), (1, []))
            store.AGAIN = 0.0
            store._asked.clear()
            want()                        # it fails, and the minute is over
            answer[0] = "1.jpg"
            want()
        self.assertEqual((len(asked), landed), (3, ["https://x/1.jpg"]))

    def test_every_photograph_shown_is_credited(self):
        from PyQt6.QtWidgets import QVBoxLayout, QWidget
        from src.photo_tiles import PhotoCredits, Tile
        tiles: list = []
        credits = PhotoCredits(lambda: tiles)
        self.addCleanup(credits.deleteLater)
        self.assertTrue(credits.isHidden())
        tiles.append(Tile("plant:1", "Aspen", url="https://x/1.jpg",
                          attribution="(c) A. Person, some rights reserved "
                                      "(CC BY)", licence="cc-by"))
        tiles.append(Tile("plant:2", "Willow"))
        # It is filled before its page has it, and shown with its page: on
        # its own it would be a window (V5.10).
        credits.fill()
        self.assertFalse(credits.isVisible())
        page = QWidget()
        self.addCleanup(page.deleteLater)
        QVBoxLayout(page).addWidget(credits)
        page.show()
        self.assertTrue(credits.isVisible())
        credits.open()
        self.assertIn("© A. Person, CC BY", credits.words.text())
        self.assertIn("Aspen", credits.words.text())
        self.assertNotIn("Willow", credits.words.text())
        del tiles[0]
        credits.fill()
        self.assertFalse(credits.isVisible())


if __name__ == "__main__":
    unittest.main()

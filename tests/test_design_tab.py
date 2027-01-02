"""
tests/test_design_tab.py — the Design tab's six pages in the real window (V5.03,
F408).

The owner, 26 December 2026, with a screenshot of each: "I feel this tab is
still not laying out the information beautifully and rather it is overwhelming,
especially with text." So each page is held here to the words it may show, to
the narrowest the panel goes, to a name for everything that can be pressed, and
to one sentence where there is nothing to draw.
"""

import os
import re
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from tests._support import (  # noqa: E402
    in_the_widest_font, qapp, temp_db, windows_opened, words_on,
)
_TMP = temp_db("design_tab.db")

try:
    import PyQt6.QtWebEngineWidgets  # noqa: F401
    from PyQt6.QtWidgets import QApplication  # noqa: F401 (is Qt here?)
    _HAVE_QT = True
except Exception:                                          # noqa: BLE001
    _HAVE_QT = False

#: The most words a page shows on arrival, its pictures' own words apart
#: (``words_on``). V5.02 showed 299, 208, 450, 272 and 307 for this yard.
WORDS = {"overview": 130, "year": 130, "habitat": 170, "over time": 150,
         "water": 130}
#: The panel at its narrowest (320 px) less a scroll bar and the page's edges.
NARROWEST = 306


@unittest.skipUnless(_HAVE_QT, "PyQt6 and PyQt6-WebEngine needed")
class _InTheWindow(unittest.TestCase):

    #: Which of the shipped examples is opened.
    EXAMPLE = None

    @classmethod
    def setUpClass(cls):
        if cls is _InTheWindow:
            raise unittest.SkipTest("what the classes below share")
        cls._app = qapp()
        in_the_widest_font(cls._app)
        from src import advanced_tools, onboarding, settings
        settings._CONFIG_PATH = os.path.join(_TMP, "config.json")
        cls._on = mock.patch.object(advanced_tools, "is_on",
                                    return_value=True)
        cls._on.start()
        from src.app import MainWindow
        with windows_opened(cls._app) as cls.at_start:
            cls.win = MainWindow()
        cls.win.resize(1366, 768)
        cls.win.show()
        cls.example, _missing = onboarding.build_example_project(
            example=onboarding.example_for(cls.EXAMPLE))
        cls._open(cls.example)

    @classmethod
    def tearDownClass(cls):
        if getattr(cls, "win", None) is None:
            return
        cls._on.stop()
        cls.win._modified = False
        cls.win.close()
        cls.win.deleteLater()

    @classmethod
    def _open(cls, project):
        """``project`` opened as File → Open would."""
        from src.project import save_project
        path = os.path.join(_TMP, "yard.perma.geojson")
        save_project(project, path)
        cls.win._modified = False
        cls.win._load_from_path(path)
        cls._app.processEvents()

    @property
    def pages(self):
        design, planning = self.win.analysis_panel, self.win.planning_panel
        return {"overview": self.win.overview_page, "year": design._food,
                "planted": self.win.on_this_design,
                "habitat": design._habitat_page,
                "over time": design._over_time_page,
                "water": planning._water_page}

    def _settle(self):
        """What was asked of Qt, done. A card added to a page on screen is
        shown by an event of its own, and four turns of the loop could all go
        to the messages of the map's Chromium: one run in three counted 0
        words on an Overview with its eight cards in place."""
        for _ in range(4):
            self._app.processEvents()
            self._app.sendPostedEvents()

    def _show(self, name):
        """The page, chosen and filled."""
        from src.keyboard_help import show_panel
        page = self.pages[name]
        show_panel(page)
        self._settle()
        if name == "overview":
            self.win._overview_live.fill_now()
        else:
            self.win.analysis_panel._live.fill_now()
            self.win.planning_panel._live.fill_now()
        self._settle()
        return page


@unittest.skipUnless(_HAVE_QT, "PyQt6 and PyQt6-WebEngine needed")
class TheSixPages(_InTheWindow):

    def test_a_page_says_little(self):
        for name, most in WORDS.items():
            with self.subTest(page=name):
                page = self._show(name)
                said = words_on(page.widget())
                self.assertLessEqual(said, most)
                self.assertGreater(said, 10, "the page did not fill")

    def test_a_page_fits_the_panel_at_its_narrowest(self):
        """A card that asked for 306 px of 296 cut its own edge off: the page
        has no sideways scroll bar to say so."""
        for name in WORDS:
            with self.subTest(page=name):
                page = self._show(name)
                self.assertLessEqual(
                    page.widget().minimumSizeHint().width(), NARROWEST)
                self.assertEqual(page.horizontalScrollBar().maximum(), 0)

    def test_a_page_is_right_before_it_is_first_drawn(self):
        """V5.04. The Overview drew one frame with its cards at a third of
        their height, and Through the year opened on what it says of an empty
        design. Every page is left saying one here, the yard is opened, and
        each is read as it comes up, with no turn of the event loop: that is
        its first frame.

        Where the downspouts' water runs is worked out beside the window and
        comes when it comes, so it is waited for (V5.21): once in a few hundred
        runs it came between the two readings of the Water page."""
        import time
        from PyQt6.QtWidgets import QWidget
        from src import runoff_flow
        from src.keyboard_help import show_panel

        def cards(page):
            return [(type(w).__name__, w.objectName(), w.geometry().getRect())
                    for w in page.widget().findChildren(QWidget)
                    if w.isVisibleTo(page.widget())]

        self.win._modified = False
        self.win._on_new()
        for name in WORDS:
            self._show(name)
        self._show("planted")
        self._open(self.example)
        by = time.monotonic() + 20
        while runoff_flow.following(self.win) and time.monotonic() < by:
            self._app.processEvents()
            time.sleep(0.01)
        self.assertEqual(len(self.win._runoff), 4, "the water never came")
        # What the edit's own timer says, a little after.
        for live in (self.win._overview_live, self.win.analysis_panel._live,
                     self.win.planning_panel._live):
            live.poke()
        for name in WORDS:
            with self.subTest(page=name):
                show_panel(self.pages[name])
                first = cards(self.pages[name])
                self._show(name)        # filled again, with every turn it wants
                self.assertEqual(first, cards(self.pages[name]))

    def test_no_page_opens_a_window_of_its_own_as_it_fills(self):
        """A widget told to show itself before it is on its page is a window.
        Fourteen opened and shut again as the app started, one of them 640 x
        480, and five at every edit, too quick for most to see (V5.10)."""
        from src.project_store import store_for
        self.assertEqual(self.at_start, [])
        with windows_opened(self._app) as seen:
            for name in self.pages:
                self._show(name)
                self.assertEqual(seen, [], name)
            # And again when a plant is added with the Overview open.
            self._show("overview")
            placed = self.win._placed_plants[0]
            self.addCleanup(self._open, self.example)
            store_for(self.win).add_plant(placed["plant_id"], "One more",
                                          placed["lat"], placed["lng"])
            self.win._overview_live.fill_now()
            self._settle()
        self.assertEqual(seen, [])

    def test_everything_that_can_be_pressed_has_a_name(self):
        from PyQt6.QtWidgets import (
            QAbstractButton, QAbstractSlider, QAbstractSpinBox, QComboBox,
            QLineEdit, QScrollBar)
        for name, page in self.pages.items():
            self._show(name)
            for control in page.findChildren(
                    (QAbstractButton, QAbstractSlider, QAbstractSpinBox,
                     QComboBox, QLineEdit)):
                if (isinstance(control, QScrollBar)
                        or not control.isVisibleTo(page)
                        or control.objectName().startswith("qt_")):
                    continue
                said = (control.accessibleName()
                        or getattr(control, "text", str)())
                self.assertTrue(said.strip(), f"{name}: {control!r}")
                self.assertGreaterEqual(control.height(), 24,
                                        f"{name}: {said}")

    def test_what_there_is_to_pick_comes_with_its_caution(self):
        """V5.09 (F425): the year's shelf of what to harvest offered parts to
        eat with no word about checking first."""
        from src.poison_words import CHECK_FIRST
        from src.year_cards import YearCards
        shelf = self._show("year").widget().findChild(YearCards).harvest
        self.assertEqual(shelf.why.toolTip(), CHECK_FIRST)
        self.assertIn("eating these", shelf.why.accessibleName())

    def test_a_picture_says_itself(self):
        from src.pictures import Picture
        for name, page in self.pages.items():
            self._show(name)
            for picture in page.findChildren(Picture):
                if (picture.isVisibleTo(page) and picture.width() > 30
                        and picture.height() > 10):
                    self.assertTrue(picture.accessibleName(),
                                    f"{name}: {picture!r}")

    def test_the_panel_can_be_made_wider_than_a_phone(self):
        """The owner's panel was 615 px and the pages stopped at 480, a band
        of nothing beside them."""
        self.assertEqual(self.win._side_tabs.minimumWidth(), 320)
        self.assertGreaterEqual(self.win._side_tabs.maximumWidth(), 720)

    def test_one_number_wherever_it_is_said(self):
        """The Overview, the year and Habitat's table: one count of the
        animals the design feeds."""
        from PyQt6.QtWidgets import QLabel
        said = re.compile(r"food for (\d[\d,]*) kinds")
        year = said.search(self._show("year")._summary_line.text()).group(1)
        table = said.search(self._show("habitat").table.text()).group(1)
        self._show("overview")
        card = self.win.overview_page.cards["food"]
        self.assertEqual(table, year)
        self.assertIn(year, [w.text() for w in card.findChildren(QLabel)])


@unittest.skipUnless(_HAVE_QT, "PyQt6 and PyQt6-WebEngine needed")
class AYardWithNothingInIt(_InTheWindow):

    def setUp(self):
        self.win._modified = False
        self.win._on_new()
        self._app.processEvents()

    def test_a_page_with_nothing_to_draw_says_one_thing(self):
        for name in ("year", "habitat", "over time", "water"):
            with self.subTest(page=name):
                page = self._show(name)
                self.assertLess(words_on(page.widget()), 60)

    def test_what_it_says_is_what_to_do(self):
        habitat, water = self._show("habitat"), self._show("water")
        for page in (habitat, water):
            self.assertFalse(page.empty.isHidden())
            self.assertIn("Place plants", page.empty.words.text())
        for page, cards in ((habitat, (habitat.score_card, habitat.web,
                                       habitat.pull, habitat.credits)),
                            (water, (water.week, water.tap, water.sky,
                                     water.numbers))):
            for card in cards:
                self.assertFalse(card.isVisibleTo(page), card)
        time = self.pages["over time"]
        self._show("over time")
        for card in (self.win.planning_panel._timeline_page,
                     self.win.planning_panel._maint_page):
            self.assertFalse(card.empty.isHidden())
            self.assertTrue(card.inside.isHidden())
        self.assertTrue(time.isVisibleTo(self.win))


@unittest.skipUnless(_HAVE_QT, "PyQt6 and PyQt6-WebEngine needed")
class ADesignFromElsewhere(_InTheWindow):
    """A file whose plants this catalogue has not got, with markup for names
    (V4.32: a design file is somebody else's words)."""

    ODD = "<img src=x>"

    @classmethod
    def _open(cls, project):
        for feature in project["features"]:
            props = feature["properties"]
            for key in ("common_name", "name", "label"):
                if props.get(key):
                    props[key] = cls.ODD + props[key]
        super()._open(project)

    def test_every_page_fills_and_its_words_are_words(self):
        from PyQt6.QtCore import Qt
        from PyQt6.QtWidgets import QLabel, QListWidget, QWidget
        from src.design_cards import Fold
        for name in WORDS:
            with self.subTest(page=name):
                page = self._show(name).widget()
                for fold in page.findChildren(Fold):
                    fold.open()
                self._settle()
                self.assertGreater(words_on(page), 10)
                for label in page.findChildren(QLabel):
                    said = label.text()
                    drawn = (label.textFormat() == Qt.TextFormat.RichText
                             or label.textFormat() == Qt.TextFormat.AutoText
                             and Qt.mightBeRichText(said))
                    self.assertFalse(drawn and self.ODD in said, said)
                    self.assertFalse(said.rstrip().endswith("Not:"), said)
                for widget in page.findChildren(QWidget):
                    self.assertNotIn(self.ODD, widget.toolTip())
                for view in page.findChildren(QListWidget):
                    for i in range(view.count()):
                        self.assertNotIn(self.ODD, view.item(i).toolTip())

    def test_each_kind_has_its_own_row_on_planted(self):
        """All of them are number 0 in the design (F430). Told by the window
        when the design is opened and when a count changes alone."""
        names = {p["common_name"] for p in self.win._placed_plants}
        self.assertGreater(len(names), 3)
        self.assertEqual({p["plant_id"] for p in self.win._placed_plants}, {0})
        panel = self.win.on_this_design
        rows = panel._plants_list
        for told in (lambda: None, self.win.plant_panel.placed_counts_changed.emit):
            told()
            self.assertEqual({rows.item(i).text().split("  ×")[0]
                              for i in range(rows.count())}, names)
            self.assertEqual(panel._plants_count_label.text(), (
                f"{len(self.win._placed_plants)} plants of {len(names)} kinds"))


@unittest.skipUnless(_HAVE_QT, "PyQt6 and PyQt6-WebEngine needed")
class OverTimeAndWater(_InTheWindow):
    """The pages a person turns and sets, on the small yard."""

    def test_the_slider_the_strip_and_the_picture_are_one_year(self):
        from src.conversion_plan import MILESTONES
        self._show("over time")
        card = self.win.planning_panel._timeline_page
        self.addCleanup(card.slider.setValue, 0)
        years = []
        card.shown.connect(years.append)
        self.addCleanup(card.shown.disconnect, years.append)
        card.slider.setValue(0)
        self.assertEqual(card.year.text(), "Planting day")
        self.assertEqual(card.size.text(), "Nursery size")
        for i, (year, _label) in enumerate(MILESTONES):
            card.stages.buttons[i].click()
            self.assertEqual(card.slider.value(), year)
            self.assertEqual(card.picture._year, year)
            self.assertEqual(card.jobs.currentIndex(), i)
        self.assertRegex(card.year.text(), r"^Year \d+$")
        self.assertRegex(card.size.text(), r"% of plants full size$")
        # The map is told once the slider has rested.
        self.assertTrue(card.timer.isActive())
        card.timer.timeout.emit()
        self.assertEqual(years[-1], MILESTONES[-1][0])

    def test_it_plays_to_the_end_and_stops(self):
        self._show("over time")
        card = self.win.planning_panel._timeline_page
        self.addCleanup(card.slider.setValue, 0)
        card.slider.setValue(card.slider.maximum() - 1)
        card.play.setChecked(True)
        self.assertTrue(card._ticker.isActive())
        card._tick()
        self.assertEqual(card.slider.value(), card.slider.maximum())
        self.assertFalse(card._ticker.isActive())
        # At the end, it begins again.
        card.play.setChecked(True)
        self.assertEqual(card.slider.value(), 0)
        card.stop()

    def test_the_other_side_of_the_house(self):
        self._show("over time")
        card = self.win.planning_panel._timeline_page
        self.assertFalse(card.turn.isHidden())
        before = card.picture.side().seen
        said = card.turn.accessibleName()
        card.turn.click()
        self.assertNotEqual(card.picture.side().seen, before)
        self.assertNotEqual(card.turn.accessibleName(), said)
        card.turn.click()
        self.assertEqual(card.picture.side().seen, before)

    def test_the_key_names_what_is_drawn(self):
        self._show("over time")
        card = self.win.planning_panel._timeline_page
        self.assertEqual([w for _c, w in card.key.entries()],
                         ["that year", "full grown", "already there"])

    def test_too_much_work_leads_to_the_years(self):
        self._show("over time")
        hours = self.win.planning_panel._maint_page
        self.addCleanup(hours.avail.setValue, 10)
        hours.avail.setValue(1)
        self.assertEqual(hours.status.accessibleName(), "Year 1 may not fit")
        self.assertFalse(hours.split.isHidden())
        with mock.patch.object(self.win.planting_years_section.years,
                               "setFocus") as asked:
            hours.split.click()
        asked.assert_called_once()
        hours.avail.setValue(100)
        self.assertEqual(hours.status.accessibleName(),
                         "Year 1 fits your time")
        self.assertTrue(hours.split.isHidden())

    def test_the_bars_are_the_care_calendars(self):
        from src.maintenance_calendar import (build_maintenance_calendar,
                                              ground_of)
        self._show("over time")
        hours = self.win.planning_panel._maint_page
        calendar = hours._calendar
        placed = self.win._placed_plants
        from src.db.plants import get_plant
        same = build_maintenance_calendar(
            placed, get_plant=get_plant,
            structures=self.win.planning_panel._structures,
            ground=ground_of(self.win._project))
        self.assertEqual([(b.hours_low, b.hours_high) for b in calendar.bands],
                         [(b.hours_low, b.hours_high) for b in same.bands])
        self.assertEqual([r.name for r in hours.bars.rows()],
                         [b.label for b in calendar.bands])

    def test_the_weeks_water_is_the_calendars(self):
        from src import water_budget as wb
        page = self._show("water")
        first = wb.first_summer_weekly_litres(
            self.win.planning_panel._placed_plants)
        self.assertEqual(page.litres.text(), f"{wb.round_litres(first)} L")
        self.assertIn(wb.tap_time(first), page.minutes.words.text())
        self.assertEqual(page.years.rows()[0].low, first)
        # The rain is the summer's, not the year's.
        self.assertEqual([n for n, _v, _f in page.months.columns()],
                         ["May", "Jun", "Jul", "Aug", "Sep"])

    def test_with_no_spigot_it_offers_one(self):
        page = self._show("water")
        with mock.patch("src.yard_overview_flow.run_action") as run:
            page.place_tap.click()
            page.place_spout.click()
        asked = [call.args[1] for call in run.call_args_list]
        self.assertEqual(asked, ["draw:spigot", "draw:downspout"])

    def test_the_boxes_start_from_the_design_and_can_be_set(self):
        page = self._show("water")
        before = page.results.text()
        value = page.garden_m2.value()
        self.addCleanup(page.garden_m2.setValue, value)
        page.garden_m2.setValue(value + 100)
        self.win.planning_panel._live.fill_now()
        self.assertTrue(page.results.text() != before,
                        "a box was changed and the tables were not")


@unittest.skipUnless(_HAVE_QT, "PyQt6 and PyQt6-WebEngine needed")
class PlantedAndHabitat(_InTheWindow):

    def test_a_row_is_a_kind_and_says_all_of_it_aloud(self):
        from src.planted_rows import ROW_ROLE
        page = self._show("planted")
        kinds = {p["plant_id"] for p in self.win._placed_plants}
        names = {p["common_name"] for p in self.win._placed_plants}
        view = page._plants_list
        self.assertEqual(view.count(), len(kinds))
        for i in range(view.count()):
            item = view.item(i)
            row = item.data(ROW_ROLE)
            self.assertTrue(item.text().startswith(row.name))
            # Drawn: a name, a count, the signs and the months. Few words:
            # nothing but the catalogue's name for it, and the number.
            self.assertIn(row.name, names)
            self.assertRegex(row.count, r"^×[\d,]+$")
            self.assertEqual(len(row.bloom), 12)

    def test_the_kinds_can_be_put_in_order(self):
        page = self._show("planted")
        view, box = page._plants_list, page._sort

        def names():
            return [view.item(i).text().split("\n")[0].split("  ×")[0]
                    for i in range(view.count())]
        self.addCleanup(box.setCurrentIndex, 0)
        first = names()
        box.setCurrentIndex(box.findData("name"))
        self.assertEqual(names(), sorted(first, key=str.lower))
        self.assertEqual(sorted(names()), sorted(first))

    def test_the_score_is_one_score(self):
        page = self._show("habitat")
        total = page.result.total
        self.assertIn(f"{total} of 100", page.dial.accessibleName())
        self.assertEqual(page.score_words(), f"{total} / 100")
        page.pull.combo.setCurrentIndex(1)
        self.addCleanup(page.pull.combo.setCurrentIndex, 0)
        self.assertRegex(page.pull.score.text(), rf"\b{total}\b")
        self.assertFalse(page.pull.answer.isHidden())

    def test_what_would_raise_it_can_be_pressed(self):
        page = self._show("habitat")
        asked = []
        rows = [page._raises.itemAt(i).widget()
                for i in range(page._raises.count())]
        self.assertEqual(len(rows), len(page.raises))
        self.assertTrue(rows)
        page.action_requested.connect(asked.append)
        self.addCleanup(page.action_requested.disconnect, asked.append)
        with mock.patch("src.yard_overview_flow.run_action"):
            for row, nudge in zip(rows, page.raises):
                self.assertIn(f"+{round(nudge['headroom'])}", row.text())
                if nudge["target"]:
                    row.click()
        self.assertEqual(asked, [n["target"] for n in page.raises
                                 if n["target"]])

    def test_a_photograph_opens_its_plant_or_its_animal(self):
        page = self._show("habitat")
        plants, animals = [], []
        page.plant_requested.connect(plants.append)
        page.animal_requested.connect(animals.append)
        self.addCleanup(page.plant_requested.disconnect, plants.append)
        self.addCleanup(page.animal_requested.disconnect, animals.append)
        with mock.patch.object(type(self.win), "_show_species_page",
                               create=True):
            page.working.pressed.emit("plant:12")
            page.eating.pressed.emit("animal:34")
        self.assertEqual((plants, animals), ([12], [34]))


if __name__ == "__main__":
    unittest.main()

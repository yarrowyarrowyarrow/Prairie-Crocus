"""
tests/test_live_pages.py — the pages that waited for a button fill themselves
(V3.05).

The V3.05 surface audit found five pages opening on a button over an empty box:
Analysis › Habitat (*Calculate Habitat Value*) and Planning › Effort, Wildlife,
Harvest and Water. Each panel already had the design, so the button only gated
work, and its result went stale with the next edit while the page went on
showing it as current. ``src/live_refresh.py`` fills the page on screen; Water's
inputs start from the design (``src/design_inputs.py``).
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from tests._support import qapp, temp_db  # noqa: E402
_TMP = temp_db("live_pages.db")

from src.design_inputs import boundary_area_m2, water_features  # noqa: E402

try:
    from PyQt6.QtWidgets import (QApplication, QLabel, QPushButton,
                                 QTabWidget, QWidget)
    _HAVE_QT = True
except ImportError:                                        # pragma: no cover
    _HAVE_QT = False


def _square(lat, lng, side_m):
    """A closed [lng, lat] ring ``side_m`` on a side."""
    import math
    dlat = side_m / 111320.0
    dlng = side_m / (111320.0 * math.cos(math.radians(lat)))
    return [[lng, lat], [lng + dlng, lat], [lng + dlng, lat + dlat],
            [lng, lat + dlat], [lng, lat]]


class TestWhatTheDesignKnows(unittest.TestCase):

    def test_the_boundary_area_is_read_off_the_project(self):
        project = {"features": [{
            "type": "Feature",
            "geometry": {"type": "Polygon",
                         "coordinates": [_square(53.5, -113.5, 10.0)]},
            "properties": {"element_type": "property_boundary"}}]}
        self.assertAlmostEqual(boundary_area_m2(project), 100.0, delta=1.0)

    def test_no_boundary_is_no_area(self):
        self.assertEqual(boundary_area_m2({"features": []}), 0.0)
        self.assertEqual(boundary_area_m2({}), 0.0)

    def test_water_structures_are_counted(self):
        placed = [{"id": "pond"}, {"id": "rain_barrel"}, {"id": "rain_barrel"},
                  {"id": "bee_hotel"}, {"id": "swale"}, {}]
        # The downspout and the spigot are counted too since V3.76.
        self.assertEqual(water_features(placed),
                         {"rain_barrels": 2, "ponds": 1, "swales": 1,
                          "downspouts": 0, "spigots": 0})


def _catalogue_plants(n=4):
    """Real rows, enriched the way app._sync_planning_panel enriches them."""
    from src.db.plants import get_all_plants, init_db
    init_db()
    out = []
    for p in get_all_plants():
        if p.get("plant_type") in ("shrub", "wildflower", "tree"):
            out.append({"plant_id": p["id"], "common_name": p["common_name"],
                        "plant_type": p.get("plant_type"),
                        "water_needs": p.get("water_needs", "medium"),
                        "native_to_alberta": True,
                        "lat": 53.5, "lng": -113.5})
        if len(out) >= n:
            break
    return out


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TestLiveRefresh(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()

    def _owner(self):
        from src.live_refresh import LiveRefresh
        owner = QWidget()
        tabs = QTabWidget(owner)
        a, b = QWidget(), QWidget()
        tabs.addTab(a, "A")
        tabs.addTab(b, "B")
        calls = []
        live = LiveRefresh(owner, tabs, {a: lambda: calls.append("a"),
                                         b: lambda: calls.append("b")})
        return owner, tabs, live, calls

    def test_the_page_on_screen_is_filled(self):
        owner, tabs, live, calls = self._owner()
        owner.show()
        live.poke()
        self.assertTrue(live.fill_now())
        self.assertEqual(calls[-1], "a")
        tabs.setCurrentIndex(1)
        live.fill_now()
        self.assertEqual(calls[-1], "b")

    def test_a_panel_nobody_can_see_is_not_computed(self):
        owner, tabs, live, calls = self._owner()
        live.poke()
        self.assertFalse(live.fill_now())
        self.assertEqual(calls, [])

    def _wait_for(self, calls, n):
        import time
        deadline = time.monotonic() + 2.0
        while time.monotonic() < deadline and len(calls) < n:
            self._app.processEvents()
        for _ in range(20):
            self._app.processEvents()

    def test_a_burst_of_edits_is_one_fill(self):
        owner, tabs, live, calls = self._owner()
        owner.show()
        del calls[:]                                # the fill of a page shown
        for _ in range(8):
            live.poke()
        self.assertEqual(calls, [])
        self._wait_for(calls, 1)
        self.assertEqual(calls, ["a"])

    def test_a_page_is_filled_before_it_is_drawn(self):
        """V5.04: it was filled 150 ms after it came up, and until then
        Through the year said "Nothing in flower" of a yard with 141 plants.
        No turn of the event loop here: nothing has been drawn yet."""
        owner, tabs, live, calls = self._owner()
        owner.show()
        self.assertEqual(calls, ["a"])
        tabs.setCurrentIndex(1)
        self.assertEqual(calls, ["a", "b"])

    def test_a_page_already_filled_is_looked_over_behind_the_timer(self):
        """It says what the design is, so going back to it costs nothing; it
        is still refilled, since not every input pokes."""
        owner, tabs, live, calls = self._owner()
        owner.show()
        tabs.setCurrentIndex(1)
        del calls[:]
        tabs.setCurrentIndex(0)
        self.assertEqual(calls, [])
        self._wait_for(calls, 1)
        self.assertEqual(calls, ["a"])

    def test_an_edit_makes_every_page_say_the_design_before_it(self):
        owner, tabs, live, calls = self._owner()
        owner.show()
        tabs.setCurrentIndex(1)
        live.poke()
        self._wait_for(calls, 3)
        del calls[:]
        tabs.setCurrentIndex(0)                     # not filled since the edit
        self.assertEqual(calls, ["a"])
        tabs.setCurrentIndex(1)                     # filled since
        self.assertEqual(calls, ["a"])

    def test_an_event_after_deletion_does_not_raise(self):
        """V3.67: on a Windows run (Python 3.14) Qt delivered an event to a
        LiveRefresh already deleted with its panel; the RuntimeError escaped
        ``eventFilter`` and PyQt6 ended the whole test process, so no failure
        in that run was ever printed."""
        from PyQt6 import sip
        from PyQt6.QtCore import QEvent
        owner, tabs, live, calls = self._owner()
        sip.delete(live)
        self.assertFalse(live.eventFilter(owner, QEvent(QEvent.Type.Show)))
        self.assertEqual(calls, [])


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TestThePagesFillThemselves(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()
        cls._plants = _catalogue_plants()

    def _buttons(self, panel):
        return [b.text() for b in panel.findChildren(QPushButton)]

    def test_no_calculate_buttons_are_left(self):
        from src.analysis_panel import AnalysisPanel
        from src.planning_panel import PlanningPanel
        words = " ".join(self._buttons(PlanningPanel())
                         + self._buttons(AnalysisPanel()))
        for gone in ("Calculate Habitat Value", "Calculate Establishment",
                     "Show Wildlife Forage", "Show Human Forage"):
            self.assertNotIn(gone, words)

    def test_the_habitat_score_follows_the_design(self):
        from src.analysis_panel import AnalysisPanel
        panel = AnalysisPanel()
        panel.resize(420, 700)
        panel.show()
        panel._tabs.setCurrentWidget(panel._habitat_page)
        panel.set_placed_plants(self._plants)
        panel._live.fill_now()
        page = panel._habitat_page
        self.assertRegex(page.score_words(), r"^\d+ / 100$")
        self.assertFalse(page.score_card.isHidden())
        panel.set_placed_plants([])
        panel._live.fill_now()
        self.assertEqual(page.score_words(), "—",
                         "an emptied design kept its old score")
        self.assertTrue(page.score_card.isHidden())
        self.assertFalse(page.empty.isHidden())
        panel.close()

    def test_every_planning_page_fills_on_screen(self):
        from src.planning_panel import PlanningPanel
        panel = PlanningPanel()
        panel.resize(420, 700)
        panel.show()
        panel.set_placed_plants(self._plants)
        for page, check in (
                (panel._maint_page, lambda: panel._maint_results.text()),
                (panel._water_page, lambda: panel._water_results.text()),
        ):
            panel._tabs.setCurrentWidget(page)
            panel._live.fill_now()
            self.assertTrue(check(), f"page {panel._tabs.tabText(panel._tabs.indexOf(page))} "
                                     "stayed empty")
        panel.close()

    def test_food_fills_on_screen(self):
        from src.analysis_panel import AnalysisPanel
        panel = AnalysisPanel()
        panel.resize(420, 700)
        panel.show()
        panel._tabs.setCurrentWidget(panel._food)
        panel.set_placed_plants(self._plants)
        self.assertTrue(panel._live.fill_now())
        # V3.55 cut the page by two thirds (the owner: "be more concise"):
        # the line is the Overview's count in its words, "Recorded as food
        # for N kinds of wildlife." The test kept the old wording until V3.65.
        self.assertIn("Recorded as food for", panel._food._summary_line.text())
        panel.close()

    def test_a_live_page_moved_to_another_strip_is_still_filled(self):
        """V3.08 moved Planning's pages into Design: the refill follows the
        strip they are in, and the one they left no longer drives it."""
        from PyQt6.QtWidgets import QLabel, QTabWidget, QWidget
        from src.live_refresh import LiveRefresh
        old_owner, new_owner = QWidget(), QWidget()
        old_tabs, new_tabs = QTabWidget(old_owner), QTabWidget(new_owner)
        page, other = QLabel("page"), QLabel("other")
        old_tabs.addTab(page, "Page")
        filled = []
        live = LiveRefresh(old_owner, old_tabs, {page: lambda: filled.append(1)})
        old_tabs.removeTab(0)
        new_tabs.addTab(other, "Other")
        new_tabs.addTab(page, "Page")
        live.move_to(new_owner, new_tabs, {page: lambda: filled.append(2)})
        new_owner.show()
        new_tabs.setCurrentWidget(page)
        self.assertEqual(filled, [2])               # as it came up (V5.04)
        self.assertTrue(live.fill_now())
        self.assertEqual(filled, [2, 2])
        new_tabs.setCurrentWidget(other)
        self.assertFalse(live.fill_now())
        old_tabs.addTab(QLabel("left behind"), "Old")    # fires currentChanged
        old_owner.show()
        self.assertFalse(live._timer.isActive(),
                         "the strip it left still pokes it")
        self.assertEqual(filled, [2, 2], "the strip it left still fills it")
        new_owner.close()
        old_owner.close()

    def test_the_panel_it_left_does_not_take_it_down(self):
        """V3.67: a moved LiveRefresh stayed the Qt child of the panel it
        left, so deleting that panel deleted the filter the new panel still
        used. Under Python 3.14 that corrupted memory and the next test in
        the run crashed inside the compiler, naming no test."""
        from PyQt6 import sip
        from PyQt6.QtWidgets import QLabel, QTabWidget, QWidget
        from src.live_refresh import LiveRefresh
        old_owner, new_owner = QWidget(), QWidget()
        old_tabs, new_tabs = QTabWidget(old_owner), QTabWidget(new_owner)
        page = QLabel("page")
        filled = []
        live = LiveRefresh(old_owner, old_tabs, {})
        new_tabs.addTab(page, "Page")
        live.move_to(new_owner, new_tabs, {page: lambda: filled.append(1)})
        self.assertIs(live.parent(), new_owner)
        sip.delete(old_owner)
        self.assertFalse(sip.isdeleted(live), "the panel it left deleted it")
        new_owner.show()
        self.assertEqual(filled, [1])
        self.assertTrue(live.fill_now())
        self.assertEqual(filled, [1, 1])
        new_owner.close()

    def test_every_type_in_the_design_has_its_row_in_the_hours(self):
        """Until V3.08 the table listed six fixed types, so wildflowers and
        grasses were in the subtotal with no row of their own: a worked example
        showed 17 hours of rows over a 55-hour subtotal."""
        import re
        from src.planning_panel import PlanningPanel
        panel = PlanningPanel()
        panel.set_placed_plants([
            {"plant_id": 1, "plant_type": "wildflower", "native_to_alberta": 1},
            {"plant_id": 2, "plant_type": "grass", "native_to_alberta": 1},
            {"plant_id": 3, "plant_type": "shrub", "native_to_alberta": 1},
            {"plant_id": 4, "plant_type": "rush", "native_to_alberta": 1}])
        panel._calc_maintenance()
        text = panel._maint_results.text()
        for row in ("Wildflowers", "Grasses", "Shrubs", "Rushes"):
            self.assertIn(f">{row}<", text)
        year1 = re.findall(r">(\d+)–(\d+) h<", text)
        self.assertTrue(year1, text)

    def test_the_hours_are_the_care_calendars(self):
        """V3.20, OV-6: this page's "Year 3+" used the year-10 multiplier and
        one figure; the PDF prints the calendar's four bands as ranges. Both
        now read the calendar, and a week is May to September, not 1/52."""
        from src.maintenance_calendar import (GROWING_WEEKS,
                                              build_maintenance_calendar)
        from src.planning_panel import PlanningPanel
        plants = [
            {"plant_id": 1, "plant_type": "wildflower", "native_to_alberta": 1},
            {"plant_id": 2, "plant_type": "shrub", "native_to_alberta": 1},
            {"plant_id": 3, "plant_type": "shrub", "native_to_alberta": 0}]
        panel = PlanningPanel()
        panel.set_placed_plants(plants)
        panel._calc_maintenance()
        text = panel._maint_results.text()
        cal = build_maintenance_calendar(plants, [])
        for band in cal.bands:
            self.assertIn(f">{band.label}<", text)
            self.assertIn(f">{band.hours_low:.0f}–{band.hours_high:.0f} h<",
                          text)
        y1 = cal.bands[0]
        self.assertIn(f"{y1.hours_low / GROWING_WEEKS:.1f}–"
                      f"{y1.hours_high / GROWING_WEEKS:.1f} h", text)
        self.assertNotIn("Year&nbsp;3+", text)
        self.assertNotIn("Year 3+", text)

    def test_the_planted_ground_is_worked_out_for_somebody_looking(self):
        """V4.90: a third of a second in a park of two thousand plants, and it
        was worked out after every edit, whatever page was on the screen."""
        from src.planning_panel import PlanningPanel
        panel = PlanningPanel()
        panel.resize(420, 700)
        panel.set_placed_plants(self._plants)
        asked = []

        def ground():
            asked.append(1)
            return {"area_m2": 40.0, "covered_m2": 30.0}
        panel.set_ground(ground)
        panel._live.fill_now()
        self.assertEqual(asked, [], "asked with nobody looking")
        panel.show()
        panel._tabs.setCurrentWidget(panel._maint_page)
        panel._live.fill_now()
        first = panel._maint_results.text()
        panel._live.fill_now()
        self.assertEqual(asked, [1], "asked again of the same design")
        panel.set_ground({"area_m2": 40.0, "covered_m2": 30.0})
        panel._live.fill_now()
        self.assertEqual(panel._maint_results.text(), first)
        panel.set_ground(lambda: {"area_m2": 400.0, "covered_m2": 300.0})
        panel._live.fill_now()
        self.assertNotEqual(panel._maint_results.text(), first,
                            "the next edit's ground was not asked for")
        panel.close()

    def test_a_lesson_nobody_reads_waits_to_be_read_again(self):
        """V4.90: its "your design" line was worked out twice after every edit,
        behind the other tabs."""
        from unittest import mock
        from src import lessons
        from src.learn_panel import LearnPanel
        panel = LearnPanel()
        panel.resize(420, 700)
        track = panel._lesson_track
        reads = []
        real = lessons.landscape

        def landscape(plants, **kw):
            reads.append(len(plants))
            return real(plants, **kw)
        # The first page that says something of the design.
        track._i = next(i for i, page in enumerate(track._steps)
                        if page["readout"])
        with mock.patch.object(lessons, "landscape", landscape):
            panel.set_placed_plants(self._plants)
            panel.set_structures([{"name": "Bee hotel"}])
            self.assertEqual(reads, [], "read with nobody looking")
            panel.show()
            panel._tabs.setCurrentIndex(1)
            self.assertEqual(reads, [len(self._plants)])
            panel.set_placed_plants(self._plants[:1])     # on the screen: at once
            self.assertEqual(reads[-1], 1)
            panel._tabs.setCurrentIndex(0)
            seen = len(reads)
            panel._tabs.setCurrentIndex(1)                # nothing has changed
            self.assertEqual(len(reads), seen)
        panel.close()

    def test_water_starts_from_the_design(self):
        from src.planning_panel import PlanningPanel
        panel = PlanningPanel()
        panel.set_structures([{"id": "pond"}, {"id": "rain_barrel"}])
        panel.set_site_area(88.0)
        self.assertEqual(panel._has_pond.value(), 1)
        self.assertEqual(panel._rain_barrels.value(), 1)
        self.assertEqual(panel._has_swale.value(), 0)
        self.assertAlmostEqual(panel._garden_area.value(), 88.0)
        # What a person types holds until the outline itself changes.
        panel._garden_area.setValue(60.0)
        panel.set_site_area(88.0)
        self.assertAlmostEqual(panel._garden_area.value(), 60.0)
        # No boundary: it does not read 0, and does not go on saying the size
        # of the last design's (V5.13; until then it kept that).
        panel.set_site_area(0.0)
        self.assertAlmostEqual(panel._garden_area.value(), 200.0)

    def test_the_journal_shows_what_was_loaded(self):
        """Its word count went in V5.28 (F566): nobody needs one."""
        from src.planning_panel import PlanningPanel
        panel = PlanningPanel()
        panel.set_notes("Soil felt like clay near the fence")
        self.assertEqual(panel._notes_edit.toPlainText(),
                         "Soil felt like clay near the fence")
        panel.set_notes("")
        self.assertEqual(panel._notes_edit.toPlainText(), "")


if __name__ == "__main__":
    unittest.main()

"""
tests/test_water_budget.py — Water: all rows, the pin's rainfall, the weekly
rule (V3.20, OV-7, R4, R38).
"""

import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

_TMP = tempfile.mkdtemp(prefix="sp_water_")
import src.db.plants as _plants_mod  # noqa: E402
_plants_mod._DATA_DIR = _TMP
_plants_mod._DB_PATH = os.path.join(_TMP, "water.db")

from tests._support import qapp  # noqa: E402
from src import water_budget as wb  # noqa: E402

try:
    from PyQt6.QtWidgets import QApplication  # noqa: F401 (is Qt here?)
    _HAVE_QT = True
except ImportError:                                        # pragma: no cover
    _HAVE_QT = False

PLANTS = [
    {"plant_type": "wildflower", "water_needs": "low", "native_to_alberta": 1},
    {"plant_type": "wildflower", "water_needs": "medium", "native_to_alberta": 1},
    {"plant_type": "grass", "water_needs": "low", "native_to_alberta": 1},
    {"plant_type": "shrub", "water_needs": "medium", "native_to_alberta": 0},
    {"plant_type": "tree", "water_needs": "medium", "native_to_alberta": 1},
]


class TheBudget(unittest.TestCase):

    def test_every_type_has_a_row_and_the_rows_are_the_total(self):
        rows = wb.demand_by_type(PLANTS)
        self.assertEqual(set(rows), {"wildflower", "grass", "shrub", "tree"})
        self.assertEqual(rows["wildflower"]["count"], 2)
        weekly = wb.first_summer_weekly_litres(PLANTS)
        self.assertAlmostEqual(sum(r["y1"] for r in rows.values())
                               / wb.GROWING_WEEKS, weekly)

    def test_the_rule_is_weekly_and_said_as_an_estimate(self):
        line = wb.weekly_rule(PLANTS)
        self.assertTrue(line.startswith("First summer: about "), line)
        self.assertIn("L a week in any week without a good rain", line)
        self.assertIn("From year 3: only in a drought.", line)
        self.assertNotIn("surplus", line)
        self.assertEqual(wb.weekly_rule([]), "")

    def test_rainfall_is_the_sites_when_fetched(self):
        """Else the region pack's station normals (V3.25, ED-6)."""
        from src import region
        pack = region.default()
        months, source = wb.rainfall({})
        normal = source
        self.assertEqual(months, tuple(pack.climate["monthly_precip_mm"]))
        self.assertEqual(source, f"{pack.climate['station']} normal, "
                                 f"{pack.climate['period']}")
        self.assertAlmostEqual(sum(months[4:9]), 322.8)
        site = {"rainfall": {"monthly_mm": [20.0] * 12,
                             "source": "ERA5-Land 1991–2020"}}
        months, source = wb.rainfall(site)
        self.assertEqual(months, (20.0,) * 12)
        self.assertIn("ERA5-Land", source)
        self.assertEqual(wb.rainfall({"rainfall": {"monthly_mm": [1, 2]}})[1],
                         normal)

    def test_a_pin_outside_the_provinces_borrows_no_rain(self):
        """R32: a Toronto pin had been given Edmonton's rainfall."""
        months, source = wb.rainfall({"latitude": 43.65, "longitude": -79.38})
        self.assertEqual(sum(months), 0)
        self.assertEqual(source, "no rainfall known for this pin")


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class ThePage(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()

    def _page(self, site_config=None):
        from src.planning_panel import PlanningPanel
        panel = PlanningPanel()
        self.addCleanup(panel.close)
        panel.set_placed_plants(PLANTS)
        if site_config is not None:
            panel.set_site_config(site_config)
        panel._calc_water()
        # The weekly rule leads the page since V3.55, above the table.
        return panel._water_answer.text() + panel._water_results.text()

    def test_wildflowers_and_grasses_have_rows(self):
        text = self._page()
        for row in (">Wildflowers<", ">Grasses<", ">Shrubs<", ">Trees<"):
            self.assertIn(row, text)

    def test_no_surplus_and_the_weekly_rule(self):
        text = self._page()
        self.assertNotIn("surplus", text.lower())
        self.assertNotIn("deficit", text.lower())
        self.assertIn(wb.weekly_rule(PLANTS), text)

    def test_the_sites_rainfall_changes_the_rain_line(self):
        edmonton = self._page()
        # The source has its own line since V3.55 (it ended in ")))").
        self.assertIn("323 mm May–Sep<br>", edmonton)
        self.assertIn("Edmonton City Centre A normal", edmonton)
        site = self._page({"rainfall": {"monthly_mm": [10.0] * 12,
                                        "source": "ERA5-Land"}})
        self.assertIn("50 mm May–Sep<br>", site)
        self.assertIn("this site's normals (ERA5-Land)", site)
        self.assertNotIn("City Centre A normal", site)


class TheRoofsWater(unittest.TestCase):
    """The Water page counting the roof's water (V3.86, F281): what the roof
    sends down the downspouts May–Sep, by where each downspout's water
    goes as ``src/runoff.py`` followed it."""

    def _r(self, ends, roof, caught_by="", barrels=0):
        from src import runoff
        return runoff.Runoff(key=f"{ends}{roof}", start=(0, 0), ends=ends,
                             roof_m2=roof, caught_by=caught_by,
                             barrels=barrels)

    def test_by_where_it_goes(self):
        from src import runoff as R
        got = wb.roof_water([self._r(R.LEAVES, 40.0),
                             self._r(R.CAUGHT, 40.0, "rain garden"),
                             self._r(R.FLAT, 20.0)], 300.0)
        self.assertEqual(got["roof_m2"], 100.0)
        self.assertAlmostEqual(got["litres"], 100 * 300 * R.ROOF_SHED)
        words = [w for w, _l in got["rows"]]
        # Caught first, not known last.
        self.assertEqual(words[0], "Into the rain garden")
        self.assertEqual(words[1], "Leaves the yard")
        self.assertTrue(words[2].startswith("Where it runs is not known"))
        self.assertAlmostEqual(sum(l for _w, l in got["rows"]),
                               got["litres"])

    def test_a_downspout_on_no_building_has_no_roof(self):
        from src import runoff as R
        got = wb.roof_water([self._r(R.LEAVES, None)], 300.0)
        self.assertEqual((got["unroofed"], got["litres"]), (1, 0.0))
        self.assertIn("no drawn building", wb.roof_words(got))

    def test_the_sentence_says_what_a_barrel_holds(self):
        from src import runoff as R
        got = wb.roof_water([self._r(R.LEAVES, 80.0, barrels=1)], 300.0)
        text = wb.roof_words(got)
        self.assertIn("19,200 L down its downspout", text)
        self.assertIn("80%", text)
        self.assertIn("200 L at a time, about the first 3 mm of a rain on "
                      "the roof they are on", text)
        self.assertEqual(wb.roof_words(wb.roof_water([], 300.0)), "")


@unittest.skipUnless(_HAVE_QT, "PyQt6 not installed in this env")
class TheRoofOnThePage(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls._app = qapp()

    def test_the_downspouts_roof_and_where_it_goes(self):
        from src import runoff as R
        from src.planning_panel import PlanningPanel
        panel = PlanningPanel()
        self.addCleanup(panel.close)
        panel.set_placed_plants(PLANTS)
        panel._calc_water()
        text = panel._water_results.text()
        self.assertIn("The roof's water, May–Sep", text)
        self.assertIn("Off a roof of 80 m² (the box above)", text)
        self.assertIn("held at a time", text)
        self.assertNotIn("roof-fed", text)
        panel.set_roof_water([R.Runoff(key="a", start=(0, 0), ends=R.LEAVES,
                                       roof_m2=81.0)])
        self.assertEqual(panel._roof_area.value(), 81.0)
        panel._calc_water()
        text = panel._water_results.text()
        self.assertIn("Leaves the yard", text)
        self.assertIn("from 81 m² of roof", text)
        self.assertNotIn("the box above", text)

    def test_it_starts_from_the_yards_own_roofs(self):
        """The scan had measured this house at 137 m² and the page said "A roof
        of 80 m² sheds about 21,790 L" (V5.13, F459)."""
        from src import runoff as R
        from src import water_words as ww
        from src.planning_panel import PlanningPanel
        panel = PlanningPanel()
        self.addCleanup(panel.close)
        panel.set_placed_plants(PLANTS)
        with mock.patch("src.frontage.roofs_in", return_value=[137.4, 39.2]):
            panel.set_water_from({})
        self.assertAlmostEqual(panel._roof_area.value(), 176.6)
        panel._calc_water()
        self.assertIn("Your 2 roofs, 177 m² together, shed about",
                      panel._water_page.rain.text())
        text = panel._water_results.text()
        self.assertIn("Off your 2 roofs, 177 m²", text)
        self.assertNotIn("the box above", text)
        # Typed over, it is nobody's in particular, and an edit leaves it.
        panel._roof_area.setValue(100.0)
        panel.set_roof_water([])
        panel._calc_water()
        self.assertIn("A roof of 100 m² sheds about",
                      panel._water_page.rain.text())
        # The downspouts say which roof is meant, and give it back.
        panel.set_roof_water([R.Runoff(key="a", start=(0, 0), ends=R.LEAVES,
                                       roof_m2=81.0)])
        self.assertEqual(panel._roof_area.value(), 81.0)
        panel.set_roof_water([])
        self.assertAlmostEqual(panel._roof_area.value(), 176.6)
        # Another design, with no house in it.
        with mock.patch("src.frontage.roofs_in", return_value=[]):
            panel.set_water_from({})
        self.assertEqual(panel._roof_area.value(), 80.0)
        self.assertEqual(ww.roof_line(
            {"downspouts": 0}, ww.Given(200.0, 137.4, roofs=1), 300.0),
            "Your roof, 137 m², sheds about 32,980 L of it.")

    def test_nobody_is_asked_for_downspouts_that_are_there(self):
        """V5.21, F533. Their water is followed beside the window, and until
        it came the page offered *Place the downspouts* to a yard with four."""
        from src.planning_panel import PlanningPanel
        spout = {"type": "Feature",
                 "geometry": {"type": "Point", "coordinates": [-113.5, 53.5]},
                 "properties": {"element_type": "structure",
                                "struct_id": "downspout",
                                "struct_def": {"id": "downspout"}}}
        for plants in (PLANTS, []):
            panel = PlanningPanel()
            self.addCleanup(panel.close)
            panel.set_placed_plants(plants)
            page = panel._water_page
            with mock.patch("src.frontage.roofs_in", return_value=[137.4]):
                panel.set_water_from({"features": []})
                panel._calc_water()
                self.assertFalse(page.place_spout.isHidden())
                panel.set_water_from({"features": [spout]})
                panel._calc_water()
                self.assertTrue(page.place_spout.isHidden())
                panel.set_water_from({})
                panel._calc_water()
                self.assertFalse(page.place_spout.isHidden())

    def test_a_roof_needs_no_plants_to_shed_rain(self):
        """With water found running to the wall, a person's next page was blank
        until something was planted (V5.13, F475)."""
        from src.planning_panel import PlanningPanel
        panel = PlanningPanel()
        self.addCleanup(panel.close)
        page = panel._water_page
        panel._calc_water()
        self.assertTrue(page.sky.isHidden())           # no roof, nothing to say
        with mock.patch("src.frontage.roofs_in", return_value=[137.4]):
            panel.set_water_from({})
        panel._calc_water()
        self.assertFalse(page.sky.isHidden() or page.empty.isHidden())
        self.assertIn("Your roof, 137 m², sheds about", page.rain.text())
        self.assertFalse(page.place_spout.isHidden())
        for part in (page.pair, page.given, page.numbers):
            self.assertTrue(part.isHidden())


if __name__ == "__main__":
    unittest.main()

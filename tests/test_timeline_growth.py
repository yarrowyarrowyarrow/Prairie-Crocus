"""
tests/test_timeline_growth.py — the map's growth timeline, moved out of the
map controller, with the growth sources' rings (V4.21, F29; a tree's since
V4.99, F407, by what the sources say of its height after twenty years).
"""

import os
import re
import sys
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from src import growth_sources as G  # noqa: E402
from src import timeline_growth as T  # noqa: E402
from src import map_js  # noqa: E402

FAKE = {"plants": {
    "Prunus virginiana": {"rate": "fast"},
    "Alnus viridis": {"rate": "slow"},
    "Monarda fistulosa": {"rate": "fast"},
    # Half its height in twenty years by the USDA, and less by the guides.
    "Betula papyrifera": {"rate": "fast", "height_20y_m": 10.0,
                          "height_mature_m": 20.0},
    # Nobody's figures but the USDA's.
    "Ulmus americana": {"rate": "fast", "height_20y_m": 10.0,
                        "height_mature_m": 25.0}}}

PLANTS = {
    1: {"scientific_name": "Prunus virginiana", "growth_rate": "moderate",
        "years_to_maturity": 12, "growth_curve": "steady",
        "plant_type": "shrub", "mature_height_meters": 5.0,
        "mature_canopy_m": 4.5},
    2: {"scientific_name": "Alnus viridis", "growth_rate": "fast",
        "years_to_maturity": 7, "growth_curve": "steady",
        "plant_type": "shrub", "mature_height_meters": 3.0,
        "mature_canopy_m": 3.0},
    3: {"scientific_name": "Ulmus americana", "growth_rate": "moderate",
        "years_to_maturity": 75, "growth_curve": "steady",
        "plant_type": "tree", "mature_height_meters": 25.0,
        "mature_canopy_m": 15.0},
    4: {"scientific_name": "Penstemon albidus", "growth_rate": "slow",
        "years_to_maturity": 3, "growth_curve": "steady",
        "plant_type": "herb"},
    5: {"scientific_name": "Betula papyrifera", "growth_rate": "moderate",
        "years_to_maturity": 80, "growth_curve": "steady",
        "plant_type": "tree", "mature_height_meters": 20.0,
        "mature_canopy_m": 7.5},
    6: {"scientific_name": "Monarda fistulosa", "growth_rate": "moderate",
        "years_to_maturity": 6, "growth_curve": "steady",
        "plant_type": "herb"},
}


def _at(year, ids=(1, 2, 3, 4, 5, 6)):
    return T.at_year(year, [{"plant_id": i} for i in ids], PLANTS.get)


class TheRings(unittest.TestCase):

    def setUp(self):
        p = mock.patch.object(G, "_data", return_value=FAKE)
        p.start()
        self.addCleanup(p.stop)

    def test_a_faster_source_draws_a_ring_outside(self):
        t = _at(3)
        self.assertGreater(t.other[1], t.factors[1], "the USDA: chokecherry "
                           "in 8 years, not 12")
        self.assertAlmostEqual(t.factors[6], 3 / 6)
        self.assertAlmostEqual(t.other[6], 3 / 4, msg="a flower in 4, not 6")

    def test_a_slower_source_draws_a_ring_inside(self):
        t = _at(5)
        self.assertLess(t.other[2], t.factors[2])

    def test_a_trees_ring_is_the_usdas_own_height_at_twenty(self):
        """The marker is the mean of what the sources say of the birch, and
        the ring what the USDA says alone (V4.99)."""
        from src.woody_growth import after_twenty, share
        birch = PLANTS[5]
        usda = after_twenty(birch, only="usda").expected
        self.assertGreater(usda, after_twenty(birch).expected + 1.0)
        t = _at(20)
        self.assertGreater(t.other[5], t.factors[5])
        self.assertAlmostEqual(t.other[5],
                               share(birch, 20, 20.0, 7.5, after=usda)[1])

    def test_agreement_and_no_source_draw_nothing(self):
        for year in (3, 5, 20):
            t = _at(year)
            self.assertNotIn(3, t.other, "the elm: only the USDA says")
            self.assertNotIn(4, t.other, "unknown is not a ring (P9)")

    def test_none_at_planting_or_once_both_are_grown(self):
        self.assertEqual(_at(0).other, {})
        self.assertEqual(_at(60, (1, 2, 4, 6)).other, {},
                         "both ends full grown")

    def test_the_summary_says_what_the_rings_are_and_the_range(self):
        s = _at(5).summary
        # Brown: the Canopy's are dashed as well, and green (V5.13).
        self.assertIn("Dashed brown rings: 3 plants", s)
        self.assertIn("if the USDA's growth rate holds", s)
        self.assertRegex(s, r"Between \d+ and \d+, by what the growth sources")

    def test_the_rings_reach_the_page(self):
        t = _at(3, (6,))
        js = map_js.set_timeline_year_by_plant_id(3, t.factors, t.presence,
                                                  t.spread, t.other)
        self.assertRegex(js, r'setTimelineYearByPlantId\(3, .*, \{"6": 0\.75')


class TheSizes(unittest.TestCase):

    def test_the_map_draws_the_width_the_3d_draws(self):
        """A marker is a plant's width. One rule for both pictures
        (``scene3d.growth_shares``), or the map and the 3D disagree about how
        far a crown reaches."""
        from src.scene3d import plant_3d_state
        for year in (1, 5, 12, 20):
            t = _at(year)
            for pid, plant in PLANTS.items():
                if not plant.get("mature_canopy_m"):
                    continue
                st = plant_3d_state(plant, 0, 0, year)
                self.assertAlmostEqual(
                    t.factors[pid] * plant["mature_canopy_m"]
                    * t.spread[pid] if plant["plant_type"] == "herb"
                    else t.factors[pid] * plant["mature_canopy_m"],
                    st["canopy_m"], places=2, msg=f"{pid} in year {year}")

    def test_canopy_shows_the_3d_s_full_grown_widths(self):
        """V5.13 (F516): the View row's Canopy drew half a plant's spacing,
        and a metre across for everything small."""
        from src.scene3d import plant_3d_state
        rows = [dict(p, id=i) for i, p in PLANTS.items()]
        with mock.patch("src.db.plants.get_all_plants", return_value=rows):
            wide = T.full_widths()
        self.assertEqual(set(wide), set(PLANTS))
        for pid, plant in PLANTS.items():
            grown = plant_3d_state(dict(plant, spread_habit=""), 0, 0, 0)
            self.assertAlmostEqual(wide[pid], grown["canopy_m"], places=2)
        self.assertEqual((wide[1], wide[3]), (4.5, 15.0))

    def test_grown_is_nine_tenths_of_its_height_for_a_tree(self):
        """Its last tenth takes as long as the rest, and the catalogue's years
        are to nine tenths: at its own years a shrub counts as grown."""
        self.assertIn("1/1 plants at maturity", _at(13, (1,)).summary)
        self.assertIn("0/1 plants at maturity", _at(6, (1,)).summary)


class AsItWas(unittest.TestCase):
    """The move out of the controller changed nothing a design without
    growth sources shows."""

    def setUp(self):
        p = mock.patch.object(G, "_data", return_value={})
        p.start()
        self.addCleanup(p.stop)

    def test_the_summary_without_sources(self):
        s = _at(4).summary
        self.assertTrue(s.startswith("Year 4 — Flowers and grasses fill in: "), s)
        self.assertIn("plants at maturity", s)
        self.assertRegex(s, r"Trees: ~\d+% of mature canopy")
        self.assertNotIn("Dashed", s)
        self.assertNotIn("Between", s)
        self.assertEqual(_at(0).summary,
                         "Planting day — all plants at initial size.")

    def test_a_missing_plant_reads_as_a_two_year_herb(self):
        t = T.at_year(1, [{"plant_id": 99}], {}.get)
        self.assertAlmostEqual(t.factors[99], 0.5)

    def test_the_controller_hands_it_all_over(self):
        with open(os.path.join(ROOT, "src", "controllers", "map_events.py"),
                  encoding="utf-8") as f:
            src = f.read()
        body = src[src.index("def _on_timeline_year_changed"):]
        body = body[:body.index("\n    def ", 10)]
        self.assertIn("at_year(year, self._main._placed_plants, get_plant)",
                      body)
        self.assertIn("t.other", body)
        self.assertFalse(re.search(r"growth_scale_factor", body))


class ThePage(unittest.TestCase):

    def test_the_map_draws_the_rings_and_clears_them(self):
        with open(os.path.join(ROOT, "html", "map", "04-tools.js"),
                  encoding="utf-8") as f:
            js = f.read()
        fn = js[js.index("function setTimelineYearByPlantId("):]
        fn = fn[:fn.index("\n    }\n")]
        self.assertIn("pidOther", fn)
        self.assertIn("_clearRings(bandGroup)", fn)
        self.assertLess(fn.index("_clearRings(bandGroup)"),
                        fn.index("if (year === 0)"),
                        "planting day clears the rings too")
        ring = js[js.index("function _ringRound"):]
        self.assertIn("interactive: false", ring[:400],
                      "a ring never takes the boundary's clicks")
        # V4.23: a ring follows its plant's drag, and lets go when cleared
        # (tests/test_move_selection.py drags one on the real map).
        clear = js[js.index("function _clearRings"):]
        clear = clear[:clear.index("\n    }\n")]
        self.assertIn("_unfollow()", clear)
        self.assertIn("group.clearLayers()", clear)


if __name__ == "__main__":
    unittest.main()

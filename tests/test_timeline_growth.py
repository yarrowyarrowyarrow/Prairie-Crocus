"""
tests/test_timeline_growth.py — the map's growth timeline, moved out of the
map controller, with the growth sources' rings (V4.21, F29).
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

FAKE = {"plants": {"Prunus virginiana": {"rate": "fast"},
                   "Alnus viridis": {"rate": "slow"},
                   "Quercus macrocarpa": {"rate": "slow"}}}

PLANTS = {
    1: {"scientific_name": "Prunus virginiana", "growth_rate": "moderate",
        "years_to_maturity": 6, "growth_curve": "steady",
        "plant_type": "shrub"},
    2: {"scientific_name": "Alnus viridis", "growth_rate": "fast",
        "years_to_maturity": 5, "growth_curve": "steady",
        "plant_type": "shrub"},
    3: {"scientific_name": "Quercus macrocarpa", "growth_rate": "slow",
        "years_to_maturity": 30, "growth_curve": "slow_start",
        "plant_type": "tree"},
    4: {"scientific_name": "Penstemon albidus", "growth_rate": "slow",
        "years_to_maturity": 3, "growth_curve": "steady",
        "plant_type": "herb"},
}


def _at(year, ids=(1, 2, 3, 4)):
    return T.at_year(year, [{"plant_id": i} for i in ids], PLANTS.get)


class TheRings(unittest.TestCase):

    def setUp(self):
        p = mock.patch.object(G, "_data", return_value=FAKE)
        p.start()
        self.addCleanup(p.stop)

    def test_a_faster_source_draws_a_ring_outside(self):
        t = _at(3)
        self.assertGreater(t.other[1], t.factors[1], "the USDA: chokecherry "
                           "in 4 years, not 6")
        self.assertAlmostEqual(t.other[1], 3 / 4)

    def test_a_slower_source_draws_a_ring_inside(self):
        t = _at(3)
        self.assertLess(t.other[2], t.factors[2])

    def test_agreement_and_no_source_draw_nothing(self):
        t = _at(3)
        self.assertNotIn(3, t.other, "the oak: both say slow")
        self.assertNotIn(4, t.other, "unknown is not a ring (P9)")

    def test_none_at_planting_or_once_both_are_grown(self):
        self.assertEqual(_at(0).other, {})
        self.assertEqual(_at(12).other, {}, "both ends full grown by 11")

    def test_the_summary_says_what_the_rings_are_and_the_range(self):
        s = _at(5).summary
        self.assertIn("Dashed rings: 2 plants", s)
        self.assertIn("if the USDA's growth rate holds", s)
        self.assertRegex(s, r"Between \d+ and \d+, by what the growth sources")

    def test_the_rings_reach_the_page(self):
        t = _at(3)
        js = map_js.set_timeline_year_by_plant_id(3, t.factors, t.presence,
                                                  t.spread, t.other)
        self.assertRegex(js, r'setTimelineYearByPlantId\(3, .*, \{"1": 0\.75')


class AsItWas(unittest.TestCase):
    """The move out of the controller changed nothing a design without
    growth sources shows."""

    def setUp(self):
        p = mock.patch.object(G, "_data", return_value={})
        p.start()
        self.addCleanup(p.stop)

    def test_the_summary_without_sources(self):
        s = _at(4).summary
        self.assertTrue(s.startswith("Year 4 — Forb–grass matrix: "), s)
        self.assertIn("plants at maturity", s)
        self.assertIn("Trees: ~", s)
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
        self.assertIn("_clearBandRings()", fn)
        self.assertLess(fn.index("_clearBandRings()"),
                        fn.index("if (year === 0)"),
                        "planting day clears the rings too")
        ring = js[js.index("function _drawBandRing"):]
        self.assertIn("interactive: false", ring[:400],
                      "a ring never takes the boundary's clicks")
        # V4.23: a ring follows its plant's drag, and lets go when cleared
        # (tests/test_move_selection.py drags one on the real map).
        clear = js[js.index("function _clearBandRings"):]
        clear = clear[:clear.index("\n    }\n")]
        self.assertIn("_unfollow()", clear)
        self.assertIn("bandGroup.clearLayers()", clear)


if __name__ == "__main__":
    unittest.main()

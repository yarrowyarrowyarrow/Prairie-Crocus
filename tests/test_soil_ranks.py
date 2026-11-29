"""
tests/test_soil_ranks.py — the site's soil pH ranks and never hides (F201,
V3.79; the owner on the V3.77 decisions page: "Never hide by pH; rank only").

Every plant's pH range is unsourced and the site's pH is an area estimate, so
until V3.79 two estimates hid 105 of 424 plants at pH 8.0 from the plant list,
and Plan My Yard never saw them. Now both put a plant that may not grow at the
site's pH after the ones that do. The plant list's chip is tested in
``tests/test_plant_picker.py``.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.site_fit import soil_first, soil_fits  # noqa: E402

ACID = {"id": 1, "common_name": "Acid", "soil_ph_min": 4.5,
        "soil_ph_max": 6.0}
WIDE = {"id": 2, "common_name": "Wide", "soil_ph_min": 5.5,
        "soil_ph_max": 8.0}
NONE = {"id": 3, "common_name": "No range"}


class TheRule(unittest.TestCase):

    def test_the_search_tolerance(self):
        self.assertTrue(soil_fits(ACID, 6.5))        # 6.0 + 0.5 reaches it
        self.assertFalse(soil_fits(ACID, 6.6))
        self.assertTrue(soil_fits(WIDE, 8.5))
        self.assertFalse(soil_fits(WIDE, 4.9))

    def test_no_range_or_no_ph_fits(self):
        self.assertTrue(soil_fits(NONE, 8.0))
        self.assertTrue(soil_fits(ACID, None))

    def test_it_orders_and_never_drops(self):
        rows = [ACID, WIDE, NONE]
        self.assertEqual([r["id"] for r in soil_first(rows, 8.0)], [2, 3, 1])
        self.assertEqual(soil_first(rows, None), rows)
        self.assertEqual(soil_first(rows, 5.0), rows)


class PlanMyYardRanksToo(unittest.TestCase):

    def test_the_ph_is_not_a_search_filter(self):
        from src import llm_design
        sc = {"soil_ph": 8.0, "hardiness_zone": 3}
        self.assertNotIn("soil_ph", llm_design._site_filters(sc))
        self.assertEqual(llm_design._soil_ph(sc), 8.0)
        self.assertIsNone(llm_design._soil_ph({}))

    def test_the_follow_up_steps_see_every_plant_misfits_last(self):
        from src import llm_design
        seen = {}

        def query(**filters):
            seen.update(filters)
            return [dict(ACID), dict(WIDE), dict(NONE)]
        scoped = llm_design._site_scoped_query(query, {}, ph=8.0)
        rows = scoped(plant_type="shrub")
        self.assertNotIn("soil_ph", seen)
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[-1]["id"], 1)


if __name__ == "__main__":
    unittest.main()

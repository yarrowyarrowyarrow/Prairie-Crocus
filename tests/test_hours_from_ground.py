"""
The hours are the bed's, not the plant count's (V3.80; the owner chose it,
docs/plans/V3.80-more-kinds-fewer-plants.md). Until V3.80 a wildflower cost
three hours in its first year whatever the ground, so 80 m² of beds read 680 to
1,400 hours and filling the gaps added hours.
"""

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from src import maintenance_calendar as mc  # noqa: E402

_ROWS = {
    1: {"plant_type": "wildflower", "mature_canopy_m": 0.6,
        "native_to_alberta": 1},
    2: {"plant_type": "shrub", "mature_canopy_m": 1.5,
        "native_to_alberta": 1},
    3: {"plant_type": "wildflower", "mature_canopy_m": 0.6,
        "native_to_alberta": 0},
}


def _get(pid):
    return dict(_ROWS.get(pid) or {})


def _placed(n, pid=1, native=True):
    return [{"plant_id": pid, "native": native} for _ in range(n)]


def _cal(placed, ground=None, structures=None):
    return mc.build_maintenance_calendar(placed, structures, get_plant=_get,
                                         ground=ground,
                                         fauna_edges=lambda ids: [])


def _mid(band):
    return (band.hours_low + band.hours_high) / 2.0


class HoursFromTheGround(unittest.TestCase):

    def test_filling_the_gaps_lowers_the_later_years(self):
        sparse = _cal(_placed(60), {"area_m2": 80.0, "covered_m2": 32.0})
        full = _cal(_placed(120), {"area_m2": 80.0, "covered_m2": 60.0})
        self.assertLess(_mid(full.bands[-1]), _mid(sparse.bands[-1]))
        self.assertLess(_mid(full.bands[1]), _mid(sparse.bands[1]))

    def test_the_first_year_counts_putting_the_plants_in(self):
        few = _cal(_placed(60), {"area_m2": 80.0, "covered_m2": 40.0})
        many = _cal(_placed(300), {"area_m2": 80.0, "covered_m2": 40.0})
        extra = (240 * mc.PLANTING_MINUTES_DEFAULT / 60.0)
        self.assertAlmostEqual(_mid(many.bands[0]) - _mid(few.bands[0]),
                               extra, delta=1.0)
        self.assertAlmostEqual(_mid(many.bands[-1]), _mid(few.bands[-1]),
                               delta=0.2)

    def test_an_established_native_bed_is_within_the_rules_of_thumb(self):
        """0.3 to 0.8 hours per m² a year for a maintained perennial bed, a
        native one cut back once in spring at the low end."""
        cal = _cal(_placed(150), {"area_m2": 80.0, "covered_m2": 56.0})
        per_m2 = _mid(cal.bands[-1]) / 80.0
        self.assertGreater(per_m2, 0.15)
        self.assertLess(per_m2, 0.8)
        first = _mid(cal.bands[0]) / 80.0
        self.assertGreater(first, 2 * per_m2)
        self.assertLess(first, 2.0)

    def test_cultivated_plants_keep_costing(self):
        ground = {"area_m2": 40.0, "covered_m2": 30.0}
        native = _cal(_placed(60), ground)
        cultivated = _cal(_placed(60, pid=3, native=False), ground)
        self.assertGreater(_mid(cultivated.bands[-1]), _mid(native.bands[-1]))

    def test_a_few_plants_in_a_big_outline_are_not_a_big_bed_to_weed(self):
        small = _cal(_placed(5), {"area_m2": 600.0, "covered_m2": 1.4})
        self.assertLess(_mid(small.bands[0]), 15)

    def test_no_ground_measured_takes_the_plants_own_spread(self):
        cal = _cal(_placed(40))
        self.assertGreater(cal.bands[0].hours_high, 0)
        self.assertLess(_mid(cal.bands[-1]), _mid(cal.bands[0]))

    def test_the_rows_by_type_add_up_to_the_first_year(self):
        placed = _placed(50) + _placed(4, pid=2)
        ground = {"area_m2": 60.0, "covered_m2": 25.0}
        rows = mc.year1_by_type(placed, get_plant=_get, ground=ground)
        band = _cal(placed, ground).bands[0]
        self.assertAlmostEqual(sum(r["low"] for r in rows.values()),
                               band.hours_low, delta=0.5)
        self.assertAlmostEqual(sum(r["high"] for r in rows.values()),
                               band.hours_high, delta=0.5)
        self.assertEqual(rows["shrub"]["count"], 4)

    def test_nothing_placed_costs_nothing(self):
        cal = _cal([], {"area_m2": 80.0, "covered_m2": 0.0})
        self.assertFalse(any(b.hours_high for b in cal.bands))


if __name__ == "__main__":
    unittest.main()

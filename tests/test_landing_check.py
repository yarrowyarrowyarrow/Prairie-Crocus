"""
tests/test_landing_check.py — where a placement landed, in words (F198, V3.05).

The V2.98 review placed four shrubs that came down half outside the yard, on
top of grasses and wildflowers, and nothing said so. src/landing_check.py says
so; it never refuses, so these tests check what it says, not what it allows.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src import landing_check as lc  # noqa: E402

LAT, LNG = 53.5, -113.5
M_LAT = 1 / 111320.0                       # one metre of latitude
M_LNG = 1 / (111320.0 * 0.5948)            # one metre of longitude at 53.5°


def at(east_m, north_m, pid=1, name="Saskatoon Berry"):
    return {"plant_id": pid, "common_name": name,
            "lat": LAT + north_m * M_LAT, "lng": LNG + east_m * M_LNG}


# A 10 m square yard, as [lat, lng].
YARD = [[LAT, LNG], [LAT, LNG + 10 * M_LNG], [LAT + 10 * M_LAT, LNG + 10 * M_LNG],
        [LAT + 10 * M_LAT, LNG], [LAT, LNG]]


def radius(pid):
    return {1: 0.75, 2: 0.15}.get(pid, 0.5)        # shrub, grass


class TestWhereItLanded(unittest.TestCase):

    def test_half_a_row_outside_the_yard(self):
        row = [at(8, 5), at(9.5, 5), at(11, 5), at(12.5, 5)]
        got = lc.check(row, [], [YARD], radius)
        self.assertEqual((got.placed, got.outside), (4, 2))
        self.assertEqual(lc.note(got), "2 of 4 landed outside the boundary.")

    def test_on_top_of_a_grass(self):
        grass = at(5, 5, pid=2, name="Blue Grama Grass")
        shrub = at(5.3, 5)                         # inside the shrub's 0.75 m
        got = lc.check([shrub], [grass], [YARD], radius)
        self.assertEqual(got.on_top, [("Saskatoon Berry", "Blue Grama Grass")])
        self.assertEqual(lc.note(got),
                         "It sits inside Blue Grama Grass's circle.")

    def test_clear_ground_says_nothing(self):
        got = lc.check([at(5, 5)], [at(1, 1, pid=2)], [YARD], radius)
        self.assertEqual(lc.note(got), "")

    def test_no_boundary_is_not_outside_one(self):
        got = lc.check([at(50, 50)], [], [], radius)
        self.assertEqual(got.outside, 0)
        self.assertFalse(got.has_boundary)
        self.assertEqual(lc.note(got), "")

    def test_both_at_once_in_one_sentence(self):
        grass = at(5, 5, pid=2, name="Blue Grama Grass")
        got = lc.check([at(5.2, 5), at(20, 5)], [grass], [YARD], radius)
        self.assertEqual(
            lc.note(got),
            "1 of 2 landed outside the boundary; 1 sits inside Blue Grama "
            "Grass's circle.")

    def test_the_boundary_is_read_off_the_project(self):
        project = {"features": [{
            "type": "Feature",
            "geometry": {"type": "Polygon",
                         "coordinates": [[[p[1], p[0]] for p in YARD]]},
            "properties": {"element_type": "property_boundary"}}]}
        rings = lc.boundary_rings(project)
        self.assertEqual(len(rings), 1)
        self.assertEqual(lc.check([at(20, 20)], [], rings, radius).outside, 1)


def _garden(east, north, r_m, n=32):
    """A rain garden, drawn as a circle ``r_m`` across from its middle."""
    import math
    from src import yard_kinds
    ring = []
    for i in range(n):
        t = i / n * math.tau
        p = at(east + r_m * math.cos(t), north + r_m * math.sin(t))
        ring.append([p["lng"], p["lat"]])
    ring.append(ring[0])
    return {"type": "Feature",
            "geometry": {"type": "Polygon", "coordinates": [ring]},
            "properties": yard_kinds.drawn_props("rain_garden")}


_ROWS = {
    10: {"common_name": "Prairie Smoke", "water_needs": "low,medium",
         "plant_type": "wildflower"},                     # a rim plant
    11: {"common_name": "Blue Grama Grass", "water_needs": "low",
         "plant_type": "grass"},                          # dry ground only
    12: {"common_name": "Swamp Milkweed", "water_needs": "medium,high",
         "plant_type": "wildflower"},                     # a floor plant
    13: {"common_name": "Wild Calla", "water_needs": "high",
         "plant_type": "aquatic"},                        # a pond's
}


class TestInARainGarden(unittest.TestCase):
    """A plant placed by hand where a rain garden would kill it (F281,
    V3.86): said with the rest of the bar's note, never refused."""

    def setUp(self):
        try:
            import shapely  # noqa: F401
        except ImportError:                                # pragma: no cover
            self.skipTest("shapely is not installed")
        # A 5 m rain garden: its rim is a metre wide, its floor 3 m across.
        self.features = [_garden(5, 5, 2.5)]

    def words(self, *plants):
        return lc.rain_garden_words(list(plants), self.features,
                                    get_plant=lambda pid: _ROWS.get(pid))

    def test_a_dry_ground_plant_in_the_floor_would_drown(self):
        self.assertEqual(
            self.words(at(5, 5, pid=10, name="Prairie Smoke")),
            "It landed in the rain garden's floor, where water stands after "
            "a storm, and Prairie Smoke is not recorded for wet ground: it "
            "would drown there. The rim suits it.")

    def test_no_rim_offered_to_a_plant_the_rim_does_not_suit(self):
        got = self.words(at(5, 5, pid=11, name="Blue Grama Grass"),
                         at(5.5, 5, pid=11, name="Blue Grama Grass"))
        self.assertIn("All 2 landed in the rain garden's floor", got)
        self.assertIn("Blue Grama Grass is not recorded for wet ground: "
                      "they would drown there.", got)
        self.assertNotIn("rim", got)

    def test_a_floor_plant_in_the_floor_and_a_rim_plant_on_the_rim(self):
        self.assertEqual(self.words(at(5, 5, pid=12),
                                    at(7.2, 5, pid=10)), "")

    def test_a_pond_plant_dries_out_anywhere_in_it(self):
        self.assertEqual(
            self.words(at(5, 5, pid=13, name="Wild Calla")),
            "Wild Calla needs standing water, and a rain garden is dry for "
            "weeks between storms: a pond suits it.")

    def test_outside_every_rain_garden_says_nothing(self):
        self.assertEqual(self.words(at(20, 20, pid=11)), "")

    def test_no_rain_garden_says_nothing(self):
        self.assertEqual(lc.rain_garden_words(
            [at(5, 5, pid=11)], [], get_plant=lambda pid: _ROWS.get(pid)), "")

    def test_some_of_a_row(self):
        got = self.words(at(5, 5, pid=11, name="Blue Grama Grass"),
                         at(15, 5, pid=11, name="Blue Grama Grass"),
                         at(16, 5, pid=11, name="Blue Grama Grass"))
        self.assertTrue(got.startswith("1 of 3 landed in the rain garden's "
                                       "floor"), got)


if __name__ == "__main__":
    unittest.main()

"""
tests/test_sun_spots.py: a yard's sun and shade spot by spot (F443, V5.13).

*Classify planting zones* had read the heights' 10 m grid, so a narrow lot was
ten spots with most of them under its house, and it was refused where no
heights were held. These hold what ``src/sun_spots.py`` says of itself.
"""

import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import temp_db  # noqa: E402
_TMP_DIR = temp_db()

from src import shade, sun_spots, zoning                        # noqa: E402
from src.projection import Projector                            # noqa: E402

LAT, LNG = 53.55, -113.49


def _ring(x0, y0, x1, y1):
    to = Projector(LAT, LNG).to_latlng
    pts = [to(x, y) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    return pts + [pts[0]]


def _house(x0, y0, x1, y1, height_m):
    return {"type": "Feature",
            "geometry": {"type": "Polygon", "coordinates": [
                [[p[1], p[0]] for p in _ring(x0, y0, x1, y1)]]},
            "properties": {"element_type": "canopy_footprint",
                           "caster_kind": "building", "kind": "building",
                           "shape_type": "Building footprint",
                           "building": "house", "height_m": height_m,
                           "canopy_radius_m": 8.0}}


#: 7.6 m wide and 40 m deep, a house 9 m tall across most of its width.
NARROW = _ring(0, 0, 7.6, 40)
HOUSE = _house(1.2, 12, 6.4, 28, 8.9)
YARD = {"type": "FeatureCollection", "features": [HOUSE], "properties": {}}


def _spots(project=YARD, boundary=NARROW, elev=None, config=None):
    with mock.patch.object(zoning, "site_elevation_grid",
                           lambda *a, **k: elev):
        return shade.classify_zone_tags(project, boundary, config or {})


class ANarrowLot(unittest.TestCase):

    def test_it_is_read_with_no_heights_at_all(self):
        rows = _spots()
        # 7.6 x 40 m less the house's 5.2 x 16, in squares of 1.5 m.
        self.assertGreater(len(rows), 75)
        self.assertLess(len(rows), 125)

    def test_no_spot_is_under_the_house_or_over_the_fence(self):
        back = Projector(LAT, LNG).to_xy
        for row in _spots():
            x, y = back(row["centroid_lat"], row["centroid_lng"])
            self.assertTrue(0 <= x <= 7.6 and 0 <= y <= 40, (x, y))
            self.assertFalse(1.2 < x < 6.4 and 12 < y < 28, (x, y))

    def test_the_north_side_is_in_shade_and_the_far_south_in_sun(self):
        back = Projector(LAT, LNG).to_xy
        at = {}
        for row in _spots():
            x, y = back(row["centroid_lat"], row["centroid_lng"])
            if 1.2 < x < 6.4:
                at[round(y, 1)] = row["shade_tag"]
        north = min(y for y in at if y > 28)
        self.assertEqual(at[north], "full_shade")
        self.assertEqual(at[min(at)], "full_sun")

    def test_the_spots_fill_the_outline_from_edge_to_edge(self):
        grid = sun_spots.ground(NARROW, {})
        self.assertTrue(grid["flat"])
        self.assertEqual((grid["rows"], grid["cols"]), (27, 5))
        lat, lng = zoning.cell_latlng(grid, 0, 0)
        x, y = Projector(LAT, LNG).to_xy(lat, lng)
        self.assertAlmostEqual(x, 7.6 / 5 / 2, delta=0.02)
        self.assertAlmostEqual(y, 40 - 40 / 27 / 2, delta=0.02)


class TheGroundUnderIt(unittest.TestCase):

    def test_heights_are_laid_onto_the_spots_where_they_are_held(self):
        lats = [p[0] for p in NARROW]
        lngs = [p[1] for p in NARROW]
        elev = {"rows": 2, "cols": 2, "grid": [[10.0, 10.0], [0.0, 0.0]],
                "bbox": {"north": max(lats), "south": min(lats),
                         "east": max(lngs), "west": min(lngs)}}
        grid = sun_spots.ground(NARROW, {}, elev)
        self.assertFalse(grid["flat"])
        column = [row[2] for row in grid["grid"]]
        self.assertEqual(column, sorted(column, reverse=True))
        self.assertGreater(column[0], 9.5)
        self.assertLess(column[-1], 0.5)

    def test_a_big_yard_has_larger_spots_and_not_more(self):
        grid = sun_spots.ground(_ring(0, 0, 300, 200), {})
        self.assertLessEqual(grid["rows"] * grid["cols"],
                             sun_spots.MOST_SPOTS * 1.05)

    def test_a_pin_alone_will_do_and_nothing_at_all_will_not(self):
        self.assertTrue(_spots(boundary=None, config={
            "latitude": LAT, "longitude": LNG}))
        self.assertIsNone(_spots(boundary=None))


if __name__ == "__main__":
    unittest.main()

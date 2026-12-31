"""
tests/test_zones_see_the_lot.py — Plan My Yard's zones see what stands on the
lot (F296, V4.38).

Until V4.38 the planner's zone context worked its shade out from the new,
empty plan, so the house and the trees already there shaded no cell: an 8 m
house on a 30 x 20 m lot gave 0 shaded cells, and the scored cells that seat
each drift read full sun beside its north wall. These hold the fix: what is
drawn casts the zones' shade and the scored cells' shade. And, since the house
is where its roofs' water gathers, these hold that on the fine heights water
where it gathers stays wet ground when shaded too: shade first had called 37
of the review lot's 68 wet cells shaded, and the plan's note stopped counting
them.

What it did to the plans was measured, not assumed (the V4.38 plan): across
five variants of four lots the late shade fit traded about as many plants as
before (82.6 to 81.6 on the house lot), because the drift members, the
communities and the fill place most of a plan without asking the shade.
"""

import math
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import temp_db  # noqa: E402

temp_db("zones_see_the_lot.db")

from src import llm_design, shade, terrain, zoning  # noqa: E402

LAT0, LNG0 = 53.5232, -113.5263
KX = 111320 * math.cos(math.radians(LAT0))
KY = 111320.0
SIZE, RES = 30.0, 1.0


def pt(east, north):
    return (LAT0 + north / KY, LNG0 + east / KX)


def level_fine_grid(height=670.0):
    """The lot's box, level, at ``RES``, marked fine as the City's are."""
    n = int(SIZE / RES) + 1
    sw, ne = pt(0, 0), pt(SIZE, SIZE)
    return {"grid": [[height] * n for _ in range(n)], "rows": n, "cols": n,
            "bbox": {"south": sw[0], "north": ne[0], "west": sw[1],
                     "east": ne[1]},
            "fine": True, "source": terrain.CONTOUR_GRID_SOURCE,
            "resolution_m": RES}


LOT = [list(pt(e, n)) for e, n in ((0, 0), (SIZE, 0), (SIZE, SIZE),
                                   (0, SIZE))]
SITE = {"latitude": pt(15, 15)[0], "longitude": pt(15, 15)[1]}


def house(x0=8.0, y0=1.0, x1=22.0, y1=8.0, height=8.0):
    ring = [[pt(e, n)[1], pt(e, n)[0]]
            for e, n in ((x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0))]
    return {"type": "Feature",
            "geometry": {"type": "Polygon", "coordinates": [ring]},
            "properties": {"element_type": "canopy_footprint",
                           "shape_type": "Building (OSM)", "label": "House",
                           "height_m": height, "cast_shade": True,
                           "canopy_radius_m": 6.0}}


def empty_plan():
    ring = [[p[1], p[0]] for p in LOT]
    return {"features": [{
        "type": "Feature",
        "geometry": {"type": "Polygon", "coordinates": [ring + [ring[0]]]},
        "properties": {"element_type": "property_boundary",
                       "boundary_id": "b1"}}]}


def zone_context(features):
    with mock.patch.object(zoning, "plan_elevation_grid",
                           return_value=level_fine_grid()):
        return llm_design._zone_context(LOT, SITE, empty_plan(), features)


def north_of_the_house(rc, elev):
    """A cell between 1 and 5 m north of the house's north wall, inside its
    width: in an 8 m house's shadow most of the day at 53.5 deg N."""
    lat, lng = zoning.cell_latlng(elev, *rc)
    east = (lng - LNG0) * KX
    north = (lat - LAT0) * KY
    return 10.0 <= east <= 20.0 and 9.0 <= north <= 13.0


class TheZonesSeeTheHouse(unittest.TestCase):

    def test_an_empty_lot_has_no_shaded_ground(self):
        _elev, zones, *_ = zone_context([])
        self.assertTrue(zones)
        self.assertNotIn(zoning.SHADED, set(zones.values()))

    def test_the_drawn_house_shades_the_ground_north_of_it(self):
        elev, zones, *_ = zone_context([house()])
        shaded = [rc for rc, z in zones.items() if z == zoning.SHADED]
        self.assertTrue(shaded, "the house shaded no cell (F296)")
        north = [rc for rc in shaded if north_of_the_house(rc, elev)]
        self.assertTrue(north, "no shaded cell north of the house")

    def test_nothing_south_of_the_house_is_shaded_by_it(self):
        elev, zones, *_ = zone_context([house(y0=12.0, y1=18.0)])
        for rc, z in zones.items():
            lat, _lng = zoning.cell_latlng(elev, *rc)
            if (lat - LAT0) * KY < 11.0:
                self.assertNotEqual(z, zoning.SHADED, rc)

    def test_the_scored_cells_read_the_houses_shade(self):
        # What seats each drift: its shade term saw full sun by the house.
        _e, _z, _p, cells = zone_context([house()])
        _e0, _z0, _p0, open_cells = zone_context([])
        self.assertTrue(cells and open_cells)
        self.assertEqual(max(e.shade_fraction for e in open_cells.values()),
                         0.0)
        self.assertGreaterEqual(
            max(e.shade_fraction for e in cells.values()), 0.4)

    def test_it_plans_for_the_long_run(self):
        # The design's trees and shrubs fully grown: no year is passed.
        seen = {}
        real = shade.shade_grid_for_design

        def spy(project, elev, *a, **k):
            seen.update(k)
            return real(project, elev, *a, **k)
        with mock.patch.object(shade, "shade_grid_for_design", spy):
            zone_context([house()])
        self.assertNotIn("plants_year", seen)


class WaterOutranksShadeOnTheFineHeights(unittest.TestCase):

    def setUp(self):
        self.elev = level_fine_grid()
        n = self.elev["rows"]
        self.full = [[1.0] * n for _ in range(n)]

    def test_a_wet_cell_in_shade_stays_wet(self):
        wet = {(3, 4), (3, 5)}
        zones = zoning.classify_zones(self.elev, self.full, wet=wet)
        self.assertEqual(zones[(3, 4)], zoning.WET)
        self.assertEqual(zones[(3, 5)], zoning.WET)
        self.assertEqual(zones[(10, 10)], zoning.SHADED)

    def test_the_plans_wet_count_is_the_grounds_with_or_without_a_house(self):
        wet = {(3, 4), (3, 5), (4, 4)}
        with_house = zoning.classify_zones(self.elev, self.full, wet=wet)
        without = zoning.classify_zones(self.elev, None, wet=wet)
        count = (lambda zs: sum(z == zoning.WET for z in zs.values()))
        self.assertEqual(count(with_house), count(without), 3)

    def test_on_the_coarse_model_a_shaded_low_cell_is_still_shaded(self):
        # The coarse model's "wet" is only the low quarter of its grid, which
        # a measured shade overrules, as before V4.38.
        coarse = dict(self.elev, fine=False)
        coarse.pop("fine")
        coarse["grid"] = [row[:] for row in coarse["grid"]]
        coarse["grid"][3][4] = 660.0                       # a hollow
        zones = zoning.classify_zones(coarse, self.full)
        self.assertEqual(zones[(3, 4)], zoning.SHADED)


if __name__ == "__main__":
    unittest.main()

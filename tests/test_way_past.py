"""
A plan for anywhere in the yard leaves the way past the house open (F472,
V5.13; ``src/exclusion.py``).

Found by the use test of December 2026. On a real lot 130 of a plan's 300
plants stood in the two metres between the house and the fence, the only way
to the back yard. A plan lays no path, and *anywhere in my yard* is the first
plan of everybody who has drawn no bed.
"""

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from tests._support import temp_db  # noqa: E402
_TMP_DIR = temp_db()

from src import exclusion, plan_notes, yard_overview  # noqa: E402
from src.geometry import point_in_ring  # noqa: E402
from src.projection import Projector  # noqa: E402

try:
    from shapely.geometry import Polygon
    _HAVE_SHAPELY = True
except ImportError:
    _HAVE_SHAPELY = False

LAT0, LNG0 = 53.50, -113.50
P = Projector(LAT0, LNG0)
SITE = {"latitude": LAT0, "longitude": LNG0, "soil_ph": 7.0}


def _ring(x0, y0, x1, y1):
    return [list(reversed(P.to_latlng(x, y))) for x, y in
            ((x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0))]


def _latlng(ring):
    return [(q[1], q[0]) for q in ring]


def _poly(et, *box, **props):
    return {"type": "Feature",
            "geometry": {"type": "Polygon", "coordinates": [_ring(*box)]},
            "properties": dict(props, element_type=et)}


def _built(*box, name="house"):
    return _poly("canopy_footprint", *box, kind="building",
                 caster_kind="building", height_m=6.0, canopy_radius_m=6.0,
                 **({"building": name} if name else {}))


def _drawn(shape_type, *box, **props):
    return _poly("custom_shape", *box, shape_type=shape_type, **props)


#: 15 x 30 m, a house across it with 1.2 m on its west side and 2.6 on its
#: east, 8 m before it and 10 behind.
LOT = _ring(0, 0, 15, 30)
HOUSE = _built(1.2, 8, 12.4, 20)


def _ways(*features, lot=LOT):
    """Each way as ``(x0, y0, x1, y1)`` to 5 cm, west first."""
    out = []
    for w in exclusion.ways_past(_latlng(lot), list(features)):
        xy = [P.to_xy(q[1], q[0]) for q in w["geometry"]["coordinates"][0]]
        box = (min(p[0] for p in xy), min(p[1] for p in xy),
               max(p[0] for p in xy), max(p[1] for p in xy))
        out.append(tuple(round(v * 20) / 20 for v in box))
    return sorted(out)


def _plan(*features, lot=LOT, **answers):
    from src.llm_design import generate_design_offline
    answers.setdefault("cover", 0.4)
    return generate_design_offline(
        site_config=SITE, boundary=_latlng(lot), match_site=False,
        existing_features=list(features), **answers)


def _in(plan, *box) -> int:
    ring = _ring(*box)
    return sum(point_in_ring(p["lat"], p["lng"], ring)
               for p in plan.placed_plants)


@unittest.skipUnless(_HAVE_SHAPELY, "needs shapely")
class TheWays(unittest.TestCase):

    def test_a_narrow_side_whole_and_the_wall_of_a_wider_one(self):
        west, east = _ways(HOUSE)
        self.assertEqual(west, (0.0, 8.0, 1.2, 20.0), "all of the 1.2 m")
        self.assertEqual(east, (12.4, 8.0, 13.3, 20.0), "0.9 of the 2.6 m")

    def test_not_where_there_is_room(self):
        self.assertEqual(_ways(_built(4, 8, 11, 20)), [], "4 m on each side")
        self.assertEqual(_ways(), [], "no building")
        self.assertEqual(exclusion.ways_past(None, [HOUSE]), [])
        self.assertEqual(exclusion.ways_past(_latlng(LOT), None), [])

    def test_not_where_a_path_is_drawn(self):
        """The person has said where they walk."""
        path = _drawn("Pathway", 12.6, 7, 13.5, 21)
        self.assertEqual(_ways(HOUSE, path), [(0.0, 8.0, 1.2, 20.0)])
        # One that only crosses the end of it does not say so.
        across = _drawn("Pathway", 12.4, 19, 15, 20)
        self.assertEqual(len(_ways(HOUSE, across)), 2)

    def test_a_corner_is_no_way(self):
        self.assertEqual(
            _ways(_built(1.2, 8, 9, 10.8)), [], "2.8 m beside a shed")

    def test_not_where_it_would_be_the_garden(self):
        lot = _ring(0, 0, 15, 15)
        self.assertEqual(
            _ways(_built(1.4, 1.4, 13.6, 13.6), lot=lot), [],
            "a yard that is only the strip round a house is planted there")

    def test_what_it_goes_past(self):
        def past(*features):
            return [w["properties"]["past"] for w in
                    exclusion.ways_past(_latlng(LOT), list(features))]
        garage = _built(1.2, 23, 8, 29, name="garage")
        self.assertEqual(past(HOUSE), [["the house"]] * 2)
        self.assertIn(["the garage"], past(HOUSE, garage))
        # A scan names none: the biggest of a house's size is the house.
        scanned = [_built(1.2, 8, 12.4, 20, name=""),
                   _built(1.2, 23, 8, 29, name="")]
        self.assertEqual({n for p in past(*scanned) for n in p},
                         {"the house", "a building"})
        self.assertEqual(past(_built(1.2, 8, 6, 12, name="")),
                         [["a building"]], "19 m² is no house")

    def test_with_beds_drawn_a_plan_goes_nowhere_else(self):
        bed = _drawn("Garden Bed", 1, 1, 6, 5)
        garden = _drawn("Custom", 8, 22, 11, 25, kind="rain_garden")
        for features, more in (([HOUSE], 2), ([HOUSE, bed], 0),
                               ([HOUSE, garden], 2)):
            self.assertEqual(
                len(exclusion.with_ways(_latlng(LOT), features)),
                len(features) + more)
        self.assertEqual(exclusion.with_ways(None, [HOUSE]), [HOUSE])
        self.assertEqual(exclusion.with_ways(None, None), [])


@unittest.skipUnless(_HAVE_SHAPELY, "needs shapely")
class ThePlan(unittest.TestCase):

    def test_nobody_stands_in_the_way(self):
        plan = _plan(HOUSE)
        self.assertGreater(len(plan.placed_plants), 60)
        self.assertEqual(_in(plan, 0, 8, 1.2, 20), 0, "the west side")
        self.assertEqual(_in(plan, 12.4, 8, 13.3, 20), 0, "along the wall")
        self.assertGreater(_in(plan, 13.3, 8, 15, 20), 3, "by the fence")
        notes = plan.as_dict()["properties"]["generation_notes"]
        self.assertEqual([n["names"] for n in notes
                          if n["code"] == "way_past"], [["the house"]])
        said = plan_notes.summary(plan.as_dict(), notes, where="yard",
                                  setting="front")["lines"][0]
        self.assertTrue(said.startswith(
            "In your yard outline, with room left to walk past the house and "
            "shorter plants along the street"), said)
        kinds = {(f.get("properties") or {}).get("element_type")
                 for f in plan.as_dict()["features"]}
        self.assertNotIn(exclusion.WAY, kinds, "a note to the planner")

    def test_a_bed_drawn_there_is_planted(self):
        """The person has said what they want in it."""
        bed = _drawn("Garden Bed", 0.1, 9, 1.1, 14)
        keep = exclusion.keepout_areas({"features": exclusion.with_ways(
            _latlng(LOT), exclusion.opened([HOUSE, bed],
                                           lambda f: f is bed))})
        self.assertTrue(exclusion.is_clear(*P.to_latlng(0.6, 12), keep, 0.25))
        self.assertFalse(exclusion.is_clear(*P.to_latlng(0.6, 18), keep))
        plan = _plan(HOUSE, bed)
        self.assertGreater(_in(plan, 0.1, 9, 1.1, 14), 5)
        self.assertEqual(_in(plan, 0, 0, 15, 30),
                         _in(plan, 0.1, 9, 1.1, 14), "and nothing beside it")

    def test_a_rain_garden_alone_leaves_no_way(self):
        garden = _drawn("Custom", 8, 22, 11, 25, kind="rain_garden")
        plan = _plan(HOUSE, garden, own_only=True)
        self.assertGreater(len(plan.placed_plants), 5)
        self.assertNotIn("way_past", {
            n["code"] for n in plan.as_dict()["properties"].get(
                "generation_notes") or []})

    def test_what_the_summary_says_of_several(self):
        line = plan_notes.summary(
            {"features": []},
            [{"code": "way_past", "names": ["the house", "the garage"]}],
            where="yard", setting="back")["lines"][0]
        self.assertEqual(line, "In your yard outline, with room left to walk "
                               "past the buildings.")


@unittest.skipUnless(_HAVE_SHAPELY, "needs shapely")
class TheFigures(unittest.TestCase):
    """The window says how much ground such a plan has, and the Overview
    measures one on the same."""

    def setUp(self):
        self.project = {"type": "FeatureCollection", "properties": {},
                        "features": [_poly("property_boundary", 0, 0, 15, 30),
                                     HOUSE]}
        self.open = 450 - 11.2 * 12
        self.ways = 1.2 * 12 + 0.9 * 12

    def test_before_a_plan_and_after(self):
        said = yard_overview.where_areas(self.project)
        self.assertAlmostEqual(said["yard_m2"], self.open - self.ways, delta=1)
        self.assertAlmostEqual(yard_overview.bed_area_m2(self.project),
                               self.open, delta=1, msg="nobody has asked")
        lat, lng = P.to_latlng(7, 3)
        self.project["features"].append(
            {"type": "Feature",
             "geometry": {"type": "Point", "coordinates": [lng, lat]},
             "properties": {"element_type": "plant", "plant_id": 1,
                            "plan_run": "one"}})
        yard_overview.keep_where(self.project, "one", "yard")
        self.assertAlmostEqual(yard_overview.bed_area_m2(self.project),
                               self.open - self.ways, delta=1)


if __name__ == "__main__":
    unittest.main()

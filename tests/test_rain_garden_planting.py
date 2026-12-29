"""
tests/test_rain_garden_planting.py — a rain garden planted, not kept out
(V3.83, F281).

The tester (V3.69): a placed rain garden was a keep-out, "so Plan My Yard
plants around a rain garden and never in it, which is the opposite of what one
is for". These hold the rule that plants one now: its floor with what the
catalogue records for wet ground that does not need standing water, its rim
with what takes dry and moist ground, laid out in drifts to the cover asked
for; the main pass kept out of it; the Overview's gap fill handed the same
rule; the steps after it refused a plant that would drown there.
"""

import math
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src import rain_garden_planting as rg  # noqa: E402
from src import yard_kinds as Y  # noqa: E402

try:
    import shapely  # noqa: F401
    _HAVE_SHAPELY = True
except ImportError:                                        # pragma: no cover
    _HAVE_SHAPELY = False

LAT0, LNG0 = 53.5207, -113.5304
KX = 111320 * math.cos(math.radians(LAT0))


def pt(east, north):
    return (LAT0 + north / 111320, LNG0 + east / KX)


def circle(east, north, r, n=32):
    ring = [[pt(east + r * math.cos(t), north + r * math.sin(t))[1],
             pt(east + r * math.cos(t), north + r * math.sin(t))[0]]
            for t in (i / n * math.tau for i in range(n))]
    return ring + [ring[0]]


def area(kind, ring, **options):
    props = Y.drawn_props(kind, **options)
    return {"type": "Feature",
            "geometry": {"type": "Polygon", "coordinates": [ring]},
            "properties": props}


def row(i, water, ptype="wildflower", width=0.6, **more):
    return dict({"id": i, "common_name": f"Plant {i}", "water_needs": water,
                 "plant_type": ptype, "mature_canopy_m": width}, **more)


class TheKind(unittest.TestCase):
    def test_a_rain_garden_is_planted_ground_with_its_own_rule(self):
        f = area("rain_garden", circle(0, 0, 1.5))
        self.assertTrue(Y.is_fill(f))
        self.assertFalse(Y.is_keep_out(f))
        self.assertEqual(Y.own_planting_of(f), Y.WET_AND_DRY)
        self.assertIn("Plan My Yard plants it", Y.BY_KEY["rain_garden"].about)

    def test_the_main_pass_keeps_out_and_does_not_fill_it(self):
        from src.exclusion import (fill_regions, is_clear, keepout_areas,
                                   own_planted)
        f = area("rain_garden", circle(0, 0, 1.5))
        bed = area("bed", circle(10, 0, 1.5))
        proj = {"features": [f, bed]}
        self.assertEqual(len(fill_regions(proj)), 1)       # the bed only
        self.assertEqual(len(own_planted(proj)), 1)
        self.assertFalse(is_clear(*pt(0, 0), keepout_areas(proj)))
        self.assertTrue(is_clear(*pt(10, 0), keepout_areas(proj)))

    def test_the_overview_counts_it_as_planted_ground(self):
        from src.yard_overview import where_areas
        f = area("rain_garden", circle(0, 0, 1.5))
        got = where_areas({"features": [f]})
        self.assertEqual((got["beds"], got["rain_gardens"]), (1, 1))
        bed = area("bed", circle(10, 0, 1.5))
        got = where_areas({"features": [f, bed]})
        self.assertEqual((got["beds"], got["rain_gardens"]), (2, 1))


class WhatGoesWhere(unittest.TestCase):
    def test_the_floor_takes_wet_ground_that_is_not_standing_water(self):
        self.assertEqual(rg.zone_of(row(1, "medium,high")), rg.FLOOR)
        self.assertEqual(rg.zone_of(row(2, "high,low,medium", "shrub")),
                         rg.FLOOR)
        self.assertIsNone(rg.zone_of(row(3, "high")))       # a pond's own
        self.assertIsNone(rg.zone_of(row(4, "medium,high", "aquatic")))

    def test_the_rim_takes_dry_and_moist(self):
        self.assertEqual(rg.zone_of(row(5, "low,medium")), rg.RIM)
        self.assertIsNone(rg.zone_of(row(6, "low")))        # would drown
        self.assertIsNone(rg.zone_of(row(7, "low,medium", "tree")))

    def test_never_a_rare_one_or_a_runner(self):
        self.assertFalse(rg.suits(row(8, "medium,high",
                                      availability_class="rare")))
        self.assertFalse(rg.suits(row(9, "medium,high",
                                      spread_habit="aggressive_rhizomatous")))
        self.assertTrue(rg.suits(row(10, "medium,high")))

    def test_no_zone_is_all_one_type(self):
        pool = [row(i, "medium,high", "sedge") for i in range(6)] + [
            row(10, "medium,high"), row(11, "medium,high", "herb"),
            row(12, "low,medium"), row(13, "low,medium", "grass")]
        kinds = rg.choose(pool, 12.0, 4.0)
        floor_types = [r["plant_type"] for r in kinds[rg.FLOOR]]
        self.assertLessEqual(floor_types.count("sedge"),
                             max(1, len(floor_types) // 2))
        self.assertTrue(kinds[rg.RIM])

    def test_nothing_wider_than_half_the_garden_and_shrubs_last(self):
        pool = [row(1, "medium,high", "shrub", 1.2),
                row(2, "medium,high", "shrub", 3.0),
                row(3, "medium,high", "wildflower", 0.6)]
        kinds = rg.choose(pool, 6.0, 3.0)
        ids = [r["id"] for r in kinds[rg.FLOOR]]
        self.assertNotIn(2, ids)
        self.assertEqual(ids[0], 3)


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class TheLayout(unittest.TestCase):
    POOL = [row(1, "medium,high", "wildflower", 0.75),
            row(2, "medium,high", "sedge", 0.6),
            row(3, "low,medium", "wildflower", 0.6),
            row(4, "low,medium", "groundcover", 0.75)]

    def test_a_floor_and_a_rim(self):
        ring = circle(0, 0, 1.6)
        _f, whole, floor, rim, width = rg.zones(ring)
        self.assertAlmostEqual(width, 3.2, delta=0.05)
        self.assertIsNotNone(rim)
        self.assertGreater(floor.area, 0.2 * whole.area)

    def test_a_small_one_is_all_floor(self):
        _f, whole, floor, rim, _w = rg.zones(circle(0, 0, 0.5))
        self.assertIsNone(rim)
        self.assertEqual(floor.area, whole.area)

    def test_each_plant_in_its_zone_and_the_cover_reached(self):
        ring = circle(0, 0, 1.6)
        kinds = rg.choose(self.POOL, 8.0, 3.2)
        for target in (0.4, 0.7):
            spots = rg.lay_out(ring, kinds, target)
            self.assertGreaterEqual(rg.cover_of(ring, spots), target - 0.02)
            for r, lat, lng, zone in spots:
                self.assertEqual(rg.zone_of(r), zone)
                self.assertEqual(rg.zone_at(ring, lat, lng), zone)

    def test_a_plant_already_there_keeps_its_place(self):
        ring = circle(0, 0, 1.6)
        kinds = rg.choose(self.POOL, 8.0, 3.2)
        here = pt(0, 0)
        spots = rg.lay_out(ring, kinds, 0.7, taken=[(here[0], here[1], 0.6)])
        for _r, lat, lng, _z in spots:
            d = math.hypot((lng - here[1]) * KX, (lat - here[0]) * 111320)
            self.assertGreater(d, 0.29)


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class PlanMyYardPlantsIt(unittest.TestCase):
    """A 15 x 12 m yard with a bed and a rain garden, planned offline."""

    @classmethod
    def setUpClass(cls):
        import src.db.plants as plants
        cls._saved = (plants._DATA_DIR, plants._DB_PATH)
        tmp = tempfile.mkdtemp(prefix="rain_garden_")
        plants._DATA_DIR, plants._DB_PATH = tmp, os.path.join(tmp, "t.db")
        plants.init_db()
        from src.llm_design import generate_design_offline
        cls.garden = area("rain_garden", circle(10, 8, 1.6))
        bed = area("bed", [[pt(1, 1)[1], pt(1, 1)[0]], [pt(8, 1)[1], pt(8, 1)[0]],
                           [pt(8, 4)[1], pt(8, 4)[0]], [pt(1, 4)[1], pt(1, 4)[0]],
                           [pt(1, 1)[1], pt(1, 1)[0]]])
        site = {"latitude": LAT0, "longitude": LNG0}
        boundary = [pt(0, 0), pt(15, 0), pt(15, 12), pt(0, 12)]
        cls.both = generate_design_offline(
            site_config=site, boundary=boundary,
            existing_features=[bed, cls.garden])
        cls.alone = generate_design_offline(
            site_config=site, boundary=boundary,
            existing_features=[cls.garden], own_only=True)

    @classmethod
    def tearDownClass(cls):
        import src.db.plants as plants
        plants._DATA_DIR, plants._DB_PATH = cls._saved

    def _inside(self, project):
        from src.db.plants import get_plant
        from src.geometry import point_in_polygon
        ring = self.garden["geometry"]["coordinates"][0]
        inside, outside = [], []
        for p in project.placed_plants:
            r = get_plant(p["plant_id"])
            (inside if point_in_polygon(p["lat"], p["lng"], [ring])
             else outside).append(r)
        return inside, outside

    def test_the_rain_garden_is_planted_with_what_suits_it(self):
        inside, _out = self._inside(self.both)
        self.assertGreaterEqual(len(inside), 8)
        for r in inside:
            self.assertIsNotNone(rg.zone_of(r), r["common_name"])
        zones = {rg.zone_of(r) for r in inside}
        self.assertEqual(zones, {rg.FLOOR, rg.RIM})

    def test_its_note_and_its_reasons(self):
        codes = [n["code"] for n in
                 self.both.as_dict()["properties"]["generation_notes"]]
        self.assertIn("rain_garden_planted", codes)
        whys = [f["properties"].get("why_here") or [] for f in
                self.both.as_dict()["features"]
                if f["properties"].get("element_type") == "plant"]
        self.assertTrue(any(rg.FLOOR_WHY in w for w in whys))
        self.assertTrue(any(rg.RIM_WHY in w for w in whys))

    def test_the_beds_asked_for_and_only_a_rain_garden(self):
        inside, outside = self._inside(self.alone)
        self.assertGreater(len(inside), 0)
        self.assertEqual(outside, [])

    def test_the_simple_words_know_the_codes(self):
        from src import plan_notes
        self.assertIn("rain_garden_planted", plan_notes.DID)
        self.assertIn("rain_garden_bare", plan_notes.COULD_NOT)


class TheStepsAfterRefuse(unittest.TestCase):
    def test_a_dry_plant_is_refused_in_a_rain_garden_only(self):
        f = area("rain_garden", circle(0, 0, 1.5))
        refuse = rg.refuser([f])
        dry = row(1, "low")
        self.assertTrue(refuse(*pt(0, 0), dry))
        self.assertFalse(refuse(*pt(5, 0), dry))
        self.assertFalse(refuse(*pt(0, 0), row(2, "medium,high")))

    def test_an_earlier_refusal_is_kept(self):
        refuse = rg.refuser([area("rain_garden", circle(0, 0, 1.5))],
                            lambda la, ln, r: r.get("id") == 9)
        self.assertTrue(refuse(*pt(5, 0), row(9, "low")))

    def test_with_no_rain_garden_nothing_changes(self):
        self.assertIsNone(rg.refuser([]))


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class TheGapFill(unittest.TestCase):
    def test_a_spot_in_a_rain_garden_gets_a_plant_that_suits_it(self):
        ring = circle(0, 0, 1.6)
        project = {"features": [area("rain_garden", ring)]}
        rows = {1: row(1, "low", "wildflower"),
                2: row(2, "medium,high", "sedge"),
                3: row(3, "low,medium", "grass")}
        inside_floor, inside_rim, out = pt(0, 0), pt(1.4, 0), pt(6, 0)

        def fill_rows(_p, _g, _place):
            return {rg.FLOOR: [rows[2]], rg.RIM: [rows[3]]}
        saved = rg.fill_rows
        rg.fill_rows = fill_rows
        try:
            got = rg.fill_records(project, [
                (1, *inside_floor), (1, *inside_rim), (1, *out)],
                rows.get, "edmonton")
        finally:
            rg.fill_rows = saved
        self.assertEqual([g[0] for g in got], [2, 3, 1])


if __name__ == "__main__":
    unittest.main()

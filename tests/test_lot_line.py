"""
A shrub's crown stays in its own yard (F446, V5.13; ``src/lot_line.py``).

Found by planning four Edmonton lots: two thirds of the big shrubs a plan put
at a bed's back stood with their crowns over the lot line, a chokecherry by two
metres. The geometry by itself, then whole plans on a lot with borders along
its fences, read back.
"""

import math
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from tests._support import temp_db  # noqa: E402
_TMP_DIR = temp_db()

from src import lot_line as LL  # noqa: E402

try:
    import shapely  # noqa: F401
    _HAVE_SHAPELY = True
except ImportError:
    _HAVE_SHAPELY = False

LAT0, LNG0 = 53.50, -113.50
KY = 111320.0
KX = 111320.0 * math.cos(math.radians(LAT0))


def _ll(east, north):
    return (LAT0 + north / KY, LNG0 + east / KX)


def _en(lat, lng):
    return ((lng - LNG0) * KX, (lat - LAT0) * KY)


def _lot(w=20, d=20):
    return [_ll(0, 0), _ll(w, 0), _ll(w, d), _ll(0, d)]


def _in(x0, y0, x1, y1):
    """A bed's own ground, as the planner asks for it."""
    def fits(lat, lng):
        e, n = _en(lat, lng)
        return x0 <= e <= x1 and y0 <= n <= y1
    return fits


CHERRY = {"id": 1, "plant_type": "shrub", "mature_canopy_m": 4.5,
          "spacing_meters": 3.0}
ROSE = {"id": 2, "plant_type": "shrub", "mature_canopy_m": 1.5,
        "spacing_meters": 1.0}
ASTER = {"id": 3, "plant_type": "wildflower", "mature_canopy_m": 0.6,
         "spacing_meters": 0.5}


class HowFarACrownReaches(unittest.TestCase):

    def test_half_its_grown_width(self):
        self.assertEqual(LL.reach_m(CHERRY), 2.25)
        self.assertEqual(LL.reach_m(ROSE), 0.75)

    def test_only_what_has_a_crown(self):
        self.assertEqual(LL.reach_m(ASTER), 0.0)
        self.assertEqual(LL.reach_m({}), 0.0)
        self.assertEqual(LL.reach_m(None), 0.0)

    def test_with_no_width_recorded_its_spacing_says(self):
        row = {"plant_type": "tree", "mature_canopy_m": None,
               "spacing_meters": 4.0}
        self.assertEqual(LL.reach_m(row), 3.0)


class AStemSteppedIn(unittest.TestCase):

    def setUp(self):
        self.line = LL.LotLine(_lot())

    def _off(self, row, spots, fits, **k):
        out = self.line.off(row, [_ll(*s) for s in spots], fits, **k)
        return [tuple(round(v, 2) for v in _en(*p)) for p in out]

    def test_a_deep_bed_holds_the_whole_crown(self):
        # A six metre bed along the south line.
        (e, n), = self._off(CHERRY, [(10, 0.6)], _in(0, 0, 20, 6))
        self.assertAlmostEqual(e, 10.0, places=1)
        self.assertAlmostEqual(n, 2.25, places=1)

    def test_in_a_shallow_bed_it_stands_in_the_middle(self):
        for deep in (1.0, 1.6, 3.0):
            (_e, n), = self._off(CHERRY, [(10, 0.4)], _in(0, 0, 20, deep))
            self.assertAlmostEqual(n, deep / 2, delta=0.11, msg=deep)

    def test_it_never_leaves_its_bed(self):
        fits = _in(0, 0.3, 20, 1.3)
        (e, n), = self._off(CHERRY, [(10, 0.5)], fits)
        self.assertTrue(fits(*_ll(e, n)))

    def test_far_enough_in_already_it_stays(self):
        self.assertEqual(self._off(CHERRY, [(10, 5)], _in(0, 0, 20, 8)),
                         [(10, 5)])
        self.assertEqual(self._off(ROSE, [(10, 0.9)], _in(0, 0, 20, 8)),
                         [(10, 0.9)])

    def test_nothing_without_a_crown_moves(self):
        self.assertEqual(self._off(ASTER, [(10, 0.2)], _in(0, 0, 20, 8)),
                         [(10, 0.2)])

    def test_in_a_corner_it_clears_both_lines(self):
        (e, n), = self._off(CHERRY, [(0.5, 0.7)], _in(0, 0, 8, 8))
        self.assertGreaterEqual(min(e, n), 2.1)

    def test_a_group_keeps_its_distance(self):
        out = self._off(ROSE, [(10, 0.3), (10.9, 0.2), (11.8, 0.3)],
                        _in(0, 0, 20, 4), apart_m=1.0)
        for i, a in enumerate(out):
            self.assertGreaterEqual(a[1], 0.7)
            for b in out[:i]:
                self.assertGreaterEqual(math.dist(a, b), LL.APART - 0.01)

    def test_beside_what_stands_already(self):
        # A shrub stands where it would have gone: a little along the line.
        out = self._off(CHERRY, [(10, 0.5)], _in(0, 0, 20, 6), apart_m=3.0,
                        standing=[_ll(10, 2.25)])
        self.assertGreaterEqual(math.dist(out[0], (10, 2.25)),
                                LL.APART * 3.0 - 0.01)
        self.assertGreaterEqual(out[0][1], 2.1)

    def test_with_no_room_at_all_it_stays(self):
        fits = _in(9.8, 0, 10.2, 6)               # a strip straight in
        self.assertEqual(
            self._off(CHERRY, [(10, 0.5)], fits, apart_m=3.0,
                      standing=[_ll(10, 2.25)]), [(10, 0.5)])

    def test_one_of_a_group_with_nowhere_to_go_is_left_out(self):
        # Shrubs stand every two metres where it would step in to (F471): the
        # second of a pair stayed with its stem on the fence.
        row = [_ll(e, 2.25) for e in range(2, 20, 2)]
        out = self._off(CHERRY, [(10, 6.5), (10, 0.3)], _in(0, 0, 20, 7),
                        apart_m=3.0, standing=row)
        self.assertEqual(out, [(10, 6.5)])
        # The group's first is weighed like the others, and its last is kept.
        out = self._off(CHERRY, [(10, 0.3), (10, 6.5)], _in(0, 0, 20, 7),
                        apart_m=3.0, standing=row)
        self.assertEqual(out, [(10, 6.5)])
        self.assertEqual(self._off(CHERRY, [(10, 0.3)], _in(0, 0, 20, 7),
                                   apart_m=3.0, standing=row), [(10, 0.3)])

    def test_with_less_than_half_its_crown_over_it_stays(self):
        row = [_ll(e, 2.25) for e in range(2, 20, 2)]
        out = self._off(CHERRY, [(10, 6.5), (10, 1.3)], _in(0, 0, 20, 7),
                        apart_m=3.0, standing=row)
        self.assertEqual(out, [(10, 6.5), (10, 1.3)])

    def test_a_bed_too_shallow_for_it_leaves_nothing_out(self):
        out = self._off(CHERRY, [(4, 0.4), (10, 0.4)], _in(0, 0, 20, 1.0),
                        apart_m=3.0, standing=[_ll(10, 0.6)])
        self.assertEqual(len(out), 2)

    def test_no_outline_no_line(self):
        for none in (None, [], [_ll(0, 0), _ll(1, 0)]):
            line = LL.LotLine(none)
            self.assertFalse(line)
            self.assertEqual(line.off(CHERRY, [_ll(1, 1)], lambda *_: True),
                             [_ll(1, 1)])
            self.assertTrue(line.holds(CHERRY, *_ll(1, 1)))


class WhichPlaceToAnchorAt(unittest.TestCase):

    def setUp(self):
        self.line = LL.LotLine(_lot())

    def test_the_widest_shrub_takes_the_deep_part_of_its_bed(self):
        def fits(lat, lng):                  # 1 m deep, then 5 m deep
            e, n = _en(lat, lng)
            return 0 <= n <= (1.0 if e < 12 else 5.0) and 0 <= e <= 20
        cells = [_ll(e, 0.5) for e in range(1, 20)]
        got = {round(_en(*c)[0]) for c in self.line.deepest(
            CHERRY, cells, fits)}
        self.assertTrue(got and min(got) >= 12, got)
        # A plant with no crown is not asked.
        self.assertEqual(self.line.deepest(ASTER, cells, fits), set(cells))

    def test_not_where_another_stands_already(self):
        # F471: a hazelnut was anchored behind a shrub it could not pass.
        cells = [_ll(e, 0.5) for e in range(1, 20)]
        fits = _in(0, 0, 20, 5)
        everywhere = self.line.deepest(CHERRY, cells, fits)
        self.assertIn(_ll(10, 0.5), everywhere)
        got = {round(_en(*c)[0]) for c in self.line.deepest(
            CHERRY, cells, fits, standing=[_ll(10, 2.25)], apart_m=3.0)}
        self.assertTrue(got)
        self.assertFalse(got & {8, 9, 10, 11, 12}, got)
        # Where every place is taken, the roomiest as it stands.
        row = [_ll(e, 2.25) for e in range(1, 20)]
        self.assertTrue(self.line.deepest(CHERRY, cells, fits, standing=row,
                                          apart_m=3.0))

    def test_the_review_takes_the_places_that_hold_it(self):
        spots = [_ll(10, n) for n in (0.2, 1.0, 2.0, 2.4, 6.0)]
        self.assertEqual(self.line.roomiest(CHERRY, spots), spots[3:])
        self.assertEqual(self.line.roomiest(ASTER, spots), spots)
        # None holds it: those with the most room.
        self.assertEqual(self.line.roomiest(CHERRY, spots[:2]), spots[1:2])

    def test_holds_is_near_enough(self):
        self.assertTrue(self.line.holds(CHERRY, *_ll(10, 2.1)))
        self.assertFalse(self.line.holds(CHERRY, *_ll(10, 1.5)))


def _area(x0, y0, x1, y1, props):
    pts = [_ll(x0, y0), _ll(x1, y0), _ll(x1, y1), _ll(x0, y1), _ll(x0, y0)]
    return {"type": "Feature", "properties": props,
            "geometry": {"type": "Polygon",
                         "coordinates": [[[ln, la] for la, ln in pts]]}}


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class PlansOnALotWithBorders(unittest.TestCase):
    """A 15 x 34 m lot with a house in it and a border along three of its
    fences, 3 m deep at the back and 2 m at the sides."""

    @classmethod
    def setUpClass(cls):
        import src.db.plants as plants
        from src import llm_design, yard_kinds
        plants.init_db()
        cls.plants = plants
        bed = yard_kinds.drawn_props("bed")
        feats = [_area(0, 31, 15, 34, dict(bed)),
                 _area(0, 18, 2, 31, dict(bed)),
                 _area(13, 18, 15, 31, dict(bed)),
                 _area(3, 6, 12, 16, {
                     "element_type": "canopy_footprint", "kind": "building",
                     "caster_kind": "building", "height_m": 6.0})]
        cls.lot = _lot(15, 34)
        site = {"latitude": LAT0, "longitude": LNG0}
        cls.plans = []
        for goals in ([], ["pollinator"], ["birds"]):
            for variant in (0, 1):
                cls.plans.append(llm_design.generate_design_offline(
                    site_config=site, boundary=cls.lot, goals=goals,
                    existing_features=feats, setting="back",
                    street_side="south", variant=variant))

    def _shrubs(self):
        line = LL.LotLine(self.lot)
        for plan in self.plans:
            for p in plan.placed_plants:
                row = self.plants.get_plant(p["plant_id"]) or {}
                reach = LL.reach_m(row)
                if reach >= 0.75:
                    yield row, reach, line.room(p["lat"], p["lng"])

    def test_the_crowns_are_kept_in(self):
        seen = list(self._shrubs())
        self.assertGreaterEqual(len(seen), 6, "the plans hold big shrubs")
        over = [(r["common_name"], round(reach - room, 2))
                for r, reach, room in seen if reach - room > 0.8]
        # A three metre border holds a 4.5 m chokecherry to 0.75 m over the
        # line and no better; everything narrower than its bed is inside.
        self.assertEqual(over, [])
        narrow = [(r["common_name"], round(reach - room, 2))
                  for r, reach, room in seen
                  if reach <= 1.5 and reach - room > LL.NEAR_M + 0.1]
        self.assertLessEqual(len(narrow), len(seen) // 10, narrow)

    def test_each_plan_still_plants_its_beds(self):
        for plan in self.plans:
            self.assertGreaterEqual(len(plan.placed_plants), 40)


if __name__ == "__main__":
    unittest.main()

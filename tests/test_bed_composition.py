"""
A plan laid out with intention (V3.88, F301; docs/plans/V3.88-plans-with-
intention.md): the grammar in ``src/bed_composition.py`` on drawn beds, the
fill growing drifts from their edges, the look-alike rule, and plans made
with it read back by the plan's own yardstick (``bed_composition.measure``).

The owner: "Currently the designs lack intention." The rules are the ones the
sources say a planted bed is read by: a front and a back, heights rising from
the front, each kind in drifts sized by what it is, and the gaps filled by the
drifts growing into them.
"""

import math
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from src import bed_composition as BC  # noqa: E402

try:
    import shapely  # noqa: F401
    _HAVE_SHAPELY = True
except ImportError:
    _HAVE_SHAPELY = False

LAT0, LNG0 = 53.50, -113.50
KY = 111320.0
KX = 111320.0 * math.cos(math.radians(LAT0))


def _ll(east, north):
    """``(lat, lng)`` ``east``, ``north`` metres from the corner."""
    return (LAT0 + north / KY, LNG0 + east / KX)


def _lot(w, d):
    return [_ll(0, 0), _ll(w, 0), _ll(w, d), _ll(0, d)]


def _ring(x0, y0, x1, y1):
    """A bed's ring as ``[lng, lat]``, as ``exclusion.fill_regions`` gives."""
    pts = [_ll(x0, y0), _ll(x1, y0), _ll(x1, y1), _ll(x0, y1), _ll(x0, y0)]
    return [[ln, la] for la, ln in pts]


def _row(i, ptype="wildflower", h=0.6, canopy=0.6, **kw):
    return dict({"id": i, "plant_type": ptype, "mature_height_meters": h,
                 "mature_canopy_m": canopy, "common_name": f"plant {i}",
                 "scientific_name": f"Genus{i} sp"}, **kw)


LOW, MID, TALL = _row(1, h=0.2), _row(2, h=0.6), _row(3, h=1.5)


class RolesAndDrifts(unittest.TestCase):

    def test_a_plant_does_what_its_height_says(self):
        self.assertEqual(BC.role_of(_row(1, "shrub", h=0.5)), "structure")
        self.assertEqual(BC.role_of(TALL), "structure")
        self.assertEqual(BC.role_of(MID), "theme")
        self.assertEqual(BC.role_of(LOW), "ground")
        # No height recorded is not low (P9).
        self.assertEqual(BC.role_of(_row(4, h=0)), "theme")

    def test_drifts_are_capped_by_role_and_split_evenly(self):
        self.assertEqual(BC.drift_sizes(12, MID), [6, 6])
        self.assertEqual(BC.drift_sizes(7, TALL), [3, 2, 2])
        self.assertEqual(BC.drift_sizes(13, LOW), [7, 6])
        self.assertEqual(BC.drift_sizes(1, MID), [1])
        self.assertEqual(sum(BC.drift_sizes(29, MID)), 29)


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class ABedIsSeenFromSomewhere(unittest.TestCase):
    """A 20 x 10 m front yard, the street on the south."""

    def setUp(self):
        self.comp = BC.Composer.for_plan(
            boundary=_lot(20, 10), setting="front", street_bearing=180.0,
            rows=[LOW, MID, TALL])

    def test_the_street_side_is_the_front(self):
        self.assertEqual(self.comp.kinds, ["border"])
        self.assertLess(self.comp.depth(*_ll(10, 1)), 0.2)
        self.assertGreater(self.comp.depth(*_ll(10, 9)), 0.8)
        self.assertIsNone(self.comp.depth(*_ll(60, 60)), "outside every bed")

    def test_a_drift_runs_along_the_bed(self):
        self.assertAlmostEqual(self.comp.bearing(*_ll(10, 5)), 90.0,
                               delta=10.0)
        b = self.comp.drift_bearing(MID, *_ll(10, 5), seed=3)
        self.assertLessEqual(abs(b - 90.0), BC.BEARING_JITTER_DEG + 10.0)
        self.assertIsNone(self.comp.drift_bearing(_row(9, "tree", h=12),
                                                  *_ll(10, 5)))

    def test_heights_rise_from_the_front(self):
        t = [self.comp.target(r) for r in (LOW, MID, TALL)]
        self.assertEqual(t, sorted(t))
        self.assertGreaterEqual(t[0], BC.FRONT_DEPTH)
        self.assertLessEqual(t[2], BC.BACK_DEPTH)
        front = _ll(10, 1)
        self.assertGreater(self.comp.fit(LOW, *front),
                           self.comp.fit(TALL, *front))
        for own in (_row(9, "tree", h=12), _row(8, "vine", h=3),
                    _row(7, "aquatic", h=1), _row(6, h=0)):
            self.assertIsNone(self.comp.target(own), own["plant_type"])

    def test_it_says_where_in_the_bed_a_plant_stands(self):
        self.assertEqual(self.comp.why(LOW, *_ll(10, 1)), BC.WHY["border"][0])
        self.assertEqual(self.comp.why(TALL, *_ll(10, 9)),
                         BC.WHY["border"][2])
        # Far from its depth it says nothing: never "low enough to see
        # over" of a 1.5 m plant that ended up at the front.
        self.assertIsNone(self.comp.why(TALL, *_ll(10, 1)))
        self.assertIsNone(self.comp.why(LOW, *_ll(10, 9)))

    def test_a_drift_is_a_band_a_drift_or_a_clump_by_its_role(self):
        from src import layout
        self.assertEqual(self.comp.layout_for(LOW, ""),
                         (layout.DRIFT, BC.ASPECT["ground"]))
        self.assertEqual(self.comp.layout_for(TALL, layout.ROW),
                         (layout.DRIFT, BC.ASPECT["structure"]))
        # A shrub's ring reached from a 3 m bed's back to its front: in a
        # composed plan shrubs are a drift along the bed too.
        shrub = _row(5, "shrub", h=2.0)
        self.assertEqual(self.comp.layout_for(shrub, layout.CIRCLE),
                         (layout.DRIFT, BC.ASPECT["structure"]))
        tree = _row(6, "tree", h=12.0)
        self.assertEqual(self.comp.layout_for(tree, layout.GRID),
                         (layout.GRID, None))

    def test_a_plant_never_stands_in_front_of_its_depth(self):
        front, back = _ll(10, 1), _ll(10, 9)
        self.assertTrue(self.comp.forward(TALL, *front))
        self.assertFalse(self.comp.forward(TALL, *back))
        # Behind its depth is the ground layer under taller plants.
        self.assertFalse(self.comp.forward(LOW, *back))
        self.assertFalse(self.comp.forward(LOW, *front))
        # Plants with rules of their own have no depth to stand in front of.
        self.assertFalse(self.comp.forward(_row(9, "tree", h=12), *front))

    def test_the_ground_layer_is_never_hidden_at_the_back(self):
        back, middle = _ll(10, 9.5), _ll(10, 5)
        self.assertTrue(self.comp.hidden(LOW, *back))
        self.assertFalse(self.comp.hidden(LOW, *middle),
                         "under taller plants nearer its depth")
        # A middle plant at the back still shows over its neighbours.
        self.assertFalse(self.comp.hidden(MID, *back))
        self.assertFalse(self.comp.hidden(TALL, *back))
        self.assertTrue(self.comp.misplaced(LOW, *back))
        self.assertTrue(self.comp.misplaced(TALL, *_ll(10, 1)))
        self.assertFalse(self.comp.misplaced(MID, *middle))
        self.assertFalse(self.comp.misplaced(_row(9, "tree", h=12), *back))

    def test_a_drift_grows_only_within_reach_of_its_depth(self):
        front, middle, back = _ll(10, 1), _ll(10, 5), _ll(10, 9.5)
        self.assertTrue(self.comp.astray(LOW, *back))
        self.assertFalse(self.comp.astray(LOW, *front))
        self.assertTrue(self.comp.astray(MID, *back))
        self.assertFalse(self.comp.astray(MID, *middle))
        self.assertTrue(self.comp.astray(TALL, *front))
        self.assertFalse(self.comp.astray(TALL, *back))
        self.assertFalse(self.comp.astray(_row(9, "tree", h=12), *front))

    def test_a_gap_leans_toward_its_depth_and_its_own_kind(self):
        lean = self.comp.leaning(TALL, [(*_ll(10.6, 9), 3)], 0.6)
        self.assertGreater(lean(*_ll(10, 9)), lean(*_ll(10, 1)))
        self.assertGreater(lean(*_ll(11, 9)), lean(*_ll(18, 9)))


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class IslandsAndEnclosedGround(unittest.TestCase):

    def test_an_island_bed_is_deepest_in_its_middle(self):
        comp = BC.Composer.for_plan(boundary=_lot(30, 30),
                                    fills=[_ring(12, 13, 18, 17)],
                                    rows=[LOW, TALL])
        self.assertEqual(comp.kinds, ["island"])
        self.assertGreater(comp.depth(*_ll(15, 15)), 0.8)
        self.assertLess(comp.depth(*_ll(12.3, 15)), 0.2)
        self.assertEqual(comp.why(TALL, *_ll(15, 15)), BC.WHY["island"][2])

    def test_ground_with_no_front_known_is_seen_from_the_sun(self):
        # Nothing says where it is seen from: the sun's side is its front,
        # so the tall plants stand on the north and shade no low ones.
        comp = BC.Composer.for_plan(boundary=_lot(20, 20), rows=[LOW, TALL])
        self.assertEqual(comp.kinds, ["border"])
        self.assertLess(comp.depth(*_ll(10, 0.5)), 0.1)
        self.assertGreater(comp.depth(*_ll(10, 19.5)), 0.9)
        self.assertEqual(BC.SUN_SIDE, 180.0)

    def test_ground_seen_from_nowhere_is_deepest_at_its_edges(self):
        # A lot with no side facing within 50 degrees of the sun's (a
        # triangle pointing south) has no front at all.
        tri = [_ll(10, 0), _ll(20, 17), _ll(0, 17)]
        comp = BC.Composer.for_plan(boundary=tri, rows=[LOW, TALL])
        self.assertEqual(comp.kinds, ["enclosed"])
        self.assertLess(comp.depth(*_ll(10, 8)), 0.3)
        self.assertGreater(comp.depth(*_ll(10, 16.6)), 0.8)

    def test_a_narrow_bed_along_a_fence_faces_away_from_it(self):
        # Its far edge is within reach of the fence too, but the fence is
        # behind the bed: before V3.88 shipped, a bed 1 m deep read inside
        # out, tall on both long edges and low in the middle.
        fence = {"type": "Feature", "geometry": {
            "type": "LineString", "coordinates": [
                [ln, la] for la, ln in (_ll(0, 20), _ll(15, 20))]},
            "properties": {"element_type": "hedgerow", "style": "fence",
                           "kind": "fence"}}
        for deep in (1.0, 1.4):
            comp = BC.Composer.for_plan(
                boundary=_lot(15, 20), fills=[_ring(2, 20 - deep, 13, 20)],
                features=[fence], rows=[LOW, MID, TALL])
            self.assertEqual(comp.kinds, ["border"])
            across = [comp.depth(*_ll(7.5, 20 - deep + deep * k / 6))
                      for k in range(1, 6)]
            self.assertEqual(across, sorted(across), deep)
            self.assertLess(across[0], 0.15, deep)
            self.assertGreater(across[-1], 0.85, deep)
            # Its ends step down to the front, as a border's do.
            self.assertLess(comp.depth(*_ll(2.2, 20 - deep / 2)),
                            comp.depth(*_ll(7.5, 20 - deep / 2)))

    def test_a_back_yard_is_seen_from_the_house(self):
        house = {"type": "Feature", "geometry": {
            "type": "Polygon", "coordinates": [[
                [ln, la] for la, ln in (_ll(4, 1), _ll(16, 1), _ll(16, 9),
                                        _ll(4, 9), _ll(4, 1))]]},
            "properties": {"shape_type": "Building", "kind": "building",
                           "element_type": "canopy_footprint", "caster_kind":
                           "building", "height_m": 6.0}}
        comp = BC.Composer.for_plan(boundary=_lot(20, 30),
                                    fills=[_ring(2, 11, 18, 28)],
                                    features=[house], setting="back",
                                    rows=[LOW, TALL])
        self.assertIsNotNone(comp)
        near_house, far_end = comp.depth(*_ll(10, 11.5)), comp.depth(
            *_ll(10, 27.5))
        self.assertLess(near_house, far_end)

    def test_an_outline_drawn_to_the_house_stops_at_the_front(self):
        """V3.89: a back yard outlined on its own, its edge half a metre
        from the house, read that edge as a lot line, a backdrop nearer than
        the house, and stood tall plants at the back door."""
        def house(x0, y0, x1, y1):
            return {"type": "Feature", "geometry": {
                "type": "Polygon", "coordinates": [_ring(x0, y0, x1, y1)]},
                "properties": {"shape_type": "Building", "kind": "building",
                               "element_type": "canopy_footprint",
                               "caster_kind": "building", "height_m": 6.0}}
        from src import yard_kinds
        behind = house(4, -9, 16, -0.5)
        # With a patio at the house's end, as most back yards have: in a
        # yard seen from the house alone the spots nearest it are the
        # shallowest whatever the lot line does, and scale to the front.
        patio = {"type": "Feature", "properties": yard_kinds.drawn_props(
            "patio"), "geometry": {"type": "Polygon", "coordinates": [
                _ring(16.5, 0.5, 19.5, 3.5)]}}
        comp = BC.Composer.for_plan(boundary=_lot(20, 15),
                                    features=[behind, patio],
                                    setting="back", rows=[LOW, TALL])
        self.assertLess(comp.depth(*_ll(10, 1.0)), 0.3)
        self.assertLess(comp.depth(*_ll(7, 0.5)), 0.3)
        # Past the house's end the side lot line is still a back.
        self.assertGreater(comp.depth(*_ll(1, 1.0)),
                           comp.depth(*_ll(10, 1.0)) + 0.3)
        # In a front yard the house behind the outline is a backdrop.
        front = BC.Composer.for_plan(boundary=_lot(20, 15),
                                     features=[behind, patio],
                                     setting="front", street_bearing=0.0,
                                     rows=[LOW, TALL])
        self.assertGreater(front.depth(*_ll(10, 1.0)), 0.7)
        # A house inside the outline leaves every lot line a back.
        from shapely.geometry import LineString
        from src.projection import Projector
        proj = Projector(*_ll(10, 15))
        lot = [proj.to_xy(*p) for p in _lot(20, 30)]
        backs, _f = BC._sources(proj, lot, [house(1, 1, 16, 9)], "back",
                                None, LineString)
        self.assertAlmostEqual(sum(b.length for b in backs[:4]), 100.0,
                               delta=0.1)

    def test_no_outline_no_composer(self):
        self.assertIsNone(BC.Composer.for_plan(boundary=[]))

    def test_the_yard_kinds_table_says_what_is_a_back_and_a_front(self):
        from src import yard_kinds
        line = {"type": "LineString", "coordinates": [[LNG0, LAT0],
                                                      [LNG0 + 1e-4, LAT0]]}
        fence = {"geometry": line, "properties": {
            "element_type": "hedgerow", "style": "fence", "kind": "fence"}}
        self.assertEqual(yard_kinds.bed_edge(fence), "back")
        path = {"geometry": {"type": "Polygon", "coordinates": [_ring(
            0, 0, 1, 4)]}, "properties": {"element_type": "custom_shape",
                                          "shape_type": "Pathway"}}
        self.assertEqual(yard_kinds.bed_edge(path), "front")
        bed = {"geometry": path["geometry"], "properties": {
            "element_type": "custom_shape", "shape_type": "Garden Bed"}}
        self.assertEqual(yard_kinds.bed_edge(bed), "")


class _Placed:
    """``project.placed_plants`` and ``as_dict`` for the fill's helpers."""

    def __init__(self, plants=()):
        self.placed_plants = [dict(p) for p in plants]

    def as_dict(self):
        return {"type": "FeatureCollection", "features": [
            {"type": "Feature",
             "geometry": {"type": "Point", "coordinates": [p["lng"], p["lat"]]},
             "properties": {"element_type": "plant",
                            "plant_id": p["plant_id"]}}
            for p in self.placed_plants]}


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class TheGapsAreFilledByTheDriftsGrowing(unittest.TestCase):

    def setUp(self):
        self.rows = {i: _row(i, h=0.5, canopy=c)
                     for i, c in ((1, 1.0), (2, 0.9), (3, 0.8), (4, 0.7),
                                  (5, 0.6), (6, 0.3))}
        self.rows[7] = _row(7, h=0.5, canopy=1.2)            # one plant only
        self.rows[8] = _row(8, "tree", h=10, canopy=6.0)
        self.rows[9] = _row(9, h=0.5, canopy=1.5, water_needs="high")
        plants = [{"plant_id": i, "lat": LAT0, "lng": LNG0}
                  for i in (1, 2, 3, 4, 5, 6, 8, 9) for _ in range(4)]
        plants.append({"plant_id": 7, "lat": LAT0, "lng": LNG0})
        self.project = _Placed(plants)
        self.comp = BC.Composer.for_plan(boundary=_lot(20, 10),
                                         street_bearing=180.0,
                                         rows=list(self.rows.values()))

    def test_the_widest_drifts_grow_first_a_few_at_a_time(self):
        get = self.rows.get
        first = self.comp.growing(self.project, get, 0.4)
        self.assertEqual([r["id"] for r in first], [1, 2, 3, 4])
        second = self.comp.growing(self.project, get, 0.4, step=1)
        self.assertEqual([r["id"] for r in second], [5])
        self.assertEqual(self.comp.growing(self.project, get, 0.4, step=2), [])
        only = self.comp.growing(self.project, get, 0.4, ("grass",))
        self.assertEqual(only, [], "only the fill's layers grow")

    def test_a_drift_grows_beside_its_own_plants(self):
        from src.open_ground import BUD_STEPS, OpenGround
        mid = _row(2, h=0.6, canopy=0.6)
        others = [_row(1, h=0.2), mid, _row(3, h=1.5)]
        comp = BC.Composer.for_plan(boundary=_lot(20, 10),
                                    street_bearing=180.0, rows=others)
        own = [_ll(10 + 0.6 * k, 5) for k in range(3)]
        project = _Placed({"plant_id": 2, "lat": la, "lng": ln}
                          for la, ln in own)
        ground = OpenGround(project, [list(p) for p in _lot(20, 10)],
                            spacing_of=lambda _pid: 0.6, composer=comp)
        spot = ground.grow_spot(mid)
        self.assertIsNotNone(spot)
        gap = min(math.hypot((spot[1] - ln) * KX, (spot[0] - la) * KY)
                  for la, ln in own)
        self.assertLessEqual(gap, 0.6 * max(BUD_STEPS) + 0.01)
        self.assertGreaterEqual(gap, 0.6 - 0.01)
        self.assertGreaterEqual(comp.fit(mid, *spot), BC.MISFIT)

    def test_a_kind_with_none_planted_starts_where_a_drift_has_room(self):
        # Started in whatever gap was open, 26 of the 27 kinds a fill
        # started stayed one plant.
        from src.open_ground import SEED_ROOM, OpenGround
        mid = _row(5, h=0.6, canopy=0.6)
        comp = BC.Composer.for_plan(boundary=_lot(20, 10),
                                    street_bearing=180.0,
                                    rows=[_row(1, h=0.2), mid,
                                          _row(3, h=1.5)])
        some = [_ll(4 + 0.6 * k, 5) for k in range(5)]
        ground = OpenGround(_Placed({"plant_id": 2, "lat": la, "lng": ln}
                                    for la, ln in some),
                            [list(p) for p in _lot(20, 10)],
                            spacing_of=lambda _pid: 0.6, composer=comp)
        spot = ground.grow_spot(mid)
        self.assertIsNotNone(spot)
        gap = min(math.hypot((spot[1] - ln) * KX, (spot[0] - la) * KY)
                  for la, ln in some)
        self.assertGreaterEqual(gap, SEED_ROOM * 0.6 - 0.01)
        self.assertFalse(comp.astray(mid, *spot))
        self.assertFalse(comp.misplaced(mid, *spot))
        # Ground planted a metre apart all over has no drift's room left.
        full = [_ll(0.5 + x, 0.5 + y) for x in range(20) for y in range(10)]
        crowded = OpenGround(_Placed({"plant_id": 2, "lat": la, "lng": ln}
                                     for la, ln in full),
                             [list(p) for p in _lot(20, 10)],
                             spacing_of=lambda _pid: 0.6, composer=comp)
        self.assertIsNone(crowded.grow_spot(mid))

    def test_wide_drifts_grow_first_then_wide_new_kinds_then_narrow(self):
        get = {**self.rows, 20: _row(20, h=0.5, canopy=0.8)}.get
        order = (self.comp.growing(self.project, get, 0.75, ("wildflower",),
                                   extra=[get(20)], floor=0.4)
                 + self.comp.growing(self.project, get, 0.75,
                                     ("wildflower",), step=1,
                                     extra=[get(20)], floor=0.4))
        self.assertEqual([r["id"] for r in order], [1, 2, 3, 20, 4, 5],
                         "the 30 cm kind is under the floor")

    def test_the_fill_asks_for_kinds_as_wide_as_the_plants_left_need(self):
        pool = [_row(21, h=0.5, canopy=0.8),
                _row(22, h=0.5, canopy=0.9,
                     spread_habit="aggressive_rhizomatous"),
                _row(23, h=0.5, canopy=0.45)]
        get = {**self.rows, **{r["id"]: r for r in pool}}.get
        # A tenth of 100 m2 to cover with 40 plants: 56 cm each, on average.
        need, wide, grow = self.comp.filling(self.project, pool, get, 0.10,
                                             100.0, 40, 0.4, ("wildflower",))
        self.assertAlmostEqual(need, 2 * math.sqrt(0.10 * 100 / 40 / math.pi),
                               places=6)
        ids = [r["id"] for r in wide]
        self.assertEqual(ids, [1, 2, 3, 4, 5, 7, 21],
                         "the design's own first, most numerous first")
        self.assertNotIn(22, ids, "an aggressive runner is never asked for")
        self.assertEqual([r["id"] for r in grow], [1, 2, 3, 4])
        # Short by little: the fill's own floor is wide enough.
        need, wide, _grow = self.comp.filling(self.project, pool, get, 0.001,
                                              100.0, 40, 0.4,
                                              ("wildflower",))
        self.assertEqual((need, wide), (0.4, []))

    def test_the_fills_last_plants_go_in_clumps(self):
        # Sent each to the most open gap, more than half of the fill's last
        # plants stood alone (79 of 138 on the probe yard's four plans).
        from src.open_ground import BUD_STEPS, RUN_ROOM, OpenGround
        mid = _row(2, h=0.6, canopy=0.6)
        comp = BC.Composer.for_plan(boundary=_lot(20, 10),
                                    street_bearing=180.0,
                                    rows=[_row(1, h=0.2), mid,
                                          _row(3, h=1.5)])

        def field(pitch):
            # Other kinds on a grid with no spot a whole spacing from them.
            n_x, n_y = int(20 / pitch), int(10 / pitch)
            return [{"plant_id": 9, "lat": la, "lng": ln}
                    for la, ln in (_ll(pitch / 2 + pitch * i,
                                       pitch / 2 + pitch * j)
                                   for i in range(n_x) for j in range(n_y))]

        def ground(plants):
            return OpenGround(_Placed(plants), [list(p) for p in _lot(20, 10)],
                              spacing_of=lambda _pid: 0.6, composer=comp)

        def plain(g):
            return g.spot_for(mid, ok=lambda la, ln: not comp.misplaced(
                mid, la, ln))

        last = _ll(12 * 0.84, 6 * 0.84)                 # between four

        def beside(g):
            spot = g.fill_spot(mid)
            self.assertIsNotNone(spot)
            gap = math.hypot((spot[1] - last[1]) * KX,
                             (spot[0] - last[0]) * KY)
            self.assertLessEqual(gap, 0.6 * max(BUD_STEPS) + 0.01)
            self.assertGreaterEqual(gap, 0.6 * min(BUD_STEPS) - 0.01)
            room = min(math.hypot((spot[1] - p["lng"]) * KX,
                                  (spot[0] - p["lat"]) * KY)
                       for p in g._project.placed_plants) / 0.6
            self.assertGreaterEqual(room, RUN_ROOM - 1e-6)
            self.assertFalse(comp.misplaced(mid, *spot))

        beside(ground(field(0.84) + [{"plant_id": 2, "lat": last[0],
                                      "lng": last[1]}]))
        # A new run starts beside a drift of its kind too: started in the
        # roomiest gap, a fifth to a half of these plants still stood alone.
        first = ground([{"plant_id": 2, "lat": last[0], "lng": last[1]}]
                       + field(0.84))
        self.assertNotEqual(first.fill_spot(mid), plain(first))
        beside(first)
        # None of its kind planted yet: the roomiest gap.
        none = ground(field(0.84))
        self.assertEqual(none.fill_spot(mid), plain(none))
        # Too tight beside the plant before it: the roomiest gap after all.
        tight = ground(field(0.6) + [{"plant_id": 2, "lat": last[0],
                                      "lng": last[1]}])
        self.assertEqual(tight.fill_spot(mid), plain(tight))

    def test_a_drift_seeded_at_the_wrong_depth_does_not_grow_there(self):
        # The fill had grown three crocuses a seeded community put along
        # the back of a yard into a band of 41 there.
        from src.open_ground import OpenGround
        low = _row(1, h=0.2, canopy=0.45)
        comp = BC.Composer.for_plan(boundary=_lot(20, 10),
                                    street_bearing=180.0,
                                    rows=[low, _row(2, h=0.6),
                                          _row(3, h=1.5)])
        seeded = [_ll(10 + 0.45 * k, 9.6) for k in range(3)]
        project = _Placed({"plant_id": 1, "lat": la, "lng": ln}
                          for la, ln in seeded)
        ground = OpenGround(project, [list(p) for p in _lot(20, 10)],
                            spacing_of=lambda _pid: 0.45, composer=comp)
        self.assertIsNone(ground.grow_spot(low))


class HeldBackGroundComesBack(unittest.TestCase):
    """``ScoredPositioner.reopen`` (V3.88): with no site data every cell near
    a drift's plants is held back for spread, and an open yard's back was
    taken before its tall drifts were anchored: they were left out."""

    def test_held_back_cells_come_back_where_free_and_anchors_stay(self):
        from src.llm_design import ScoredPositioner
        flat = [_ll(x, y) for x in range(0, 12, 2) for y in range(0, 12, 2)]

        def held_back(reopen):
            pos = ScoredPositioner(None, None, flat)
            anchor = pos.take_best(MID)
            pos.note_anchor(anchor, MID)
            pos.reserve_near([anchor], 5.0)
            back = reopen(pos, anchor) if reopen else 0
            out = []
            while True:
                cell = pos.take_best(MID)
                if cell is None:
                    return anchor, back, out
                out.append(cell)

        def gap(a, b):
            return math.hypot((a[1] - b[1]) * KX, (a[0] - b[0]) * KY)

        anchor, _, before = held_back(None)
        self.assertTrue(all(gap(c, anchor) >= 5.0 for c in before))
        _, back, after = held_back(lambda pos, a: pos.reopen(
            lambda c: gap(c, a) > 2.5, [a]))
        self.assertEqual(back, len(after) - len(before))
        self.assertGreater(back, 0)
        self.assertTrue(set(before) <= set(after))
        self.assertTrue(all(gap(c, anchor) > 2.5 for c in after),
                        "cells beside the drift stay held back")
        self.assertNotIn(anchor, after, "an anchor stays taken")


class _Store:
    """A project the street band's trade reads and moves plants in."""

    def __init__(self, plants):
        from src.project_store import ProjectStore
        self._store = ProjectStore()
        for i, (pid, la, ln) in enumerate(plants):
            self._store.add_plant(pid, f"plant {pid}", la, ln,
                                  feature_id=f"f{i}")

    def as_dict(self):
        return self._store.project

    def spot(self, fid):
        for f in self._store.project["features"]:
            if f["properties"].get("feature_id") == fid:
                ln, la = f["geometry"]["coordinates"][:2]
                return la, ln
        return None


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class TheStreetBandTradesOnlyToSpotsThatFit(unittest.TestCase):
    """A front yard's tall plants step back from the street (PY-7), but in a
    composed plan only to a spot not in front of their depth: the short
    plant's spot it took was often the front of a bed by the house path."""

    def setUp(self):
        from src import street_band
        self.band = street_band.Band(_lot(20, 10), "south")
        self.rows = {1: _row(1, h=1.5), 2: _row(2, h=0.3), 3: _row(3, h=0.3)}
        self.at = {"f0": _ll(10, 1), "f1": _ll(5, 9), "f2": _ll(15, 9)}

    def _grade(self, fits=None):
        from src import street_band
        store = _Store([(1, *self.at["f0"]), (2, *self.at["f1"]),
                        (3, *self.at["f2"])])
        n = street_band.grade(store, self.band, self.rows.get, fits=fits)
        return n, store

    def _near(self, got, want):
        self.assertAlmostEqual(got[0], want[0], places=6)
        self.assertAlmostEqual(got[1], want[1], places=6)

    def test_a_tall_plant_trades_with_the_first_short_one(self):
        n, store = self._grade()
        self.assertEqual(n, 1)
        self._near(store.spot("f0"), self.at["f1"])
        self._near(store.spot("f1"), self.at["f0"])

    def test_it_passes_a_spot_it_would_stand_in_front_of_its_depth_at(self):
        west = self.at["f1"]

        def fits(row, lat, lng):
            return not (abs(lat - west[0]) < 1e-9
                        and abs(lng - west[1]) < 1e-9)
        n, store = self._grade(fits)
        self.assertEqual(n, 1)
        self._near(store.spot("f0"), self.at["f2"])
        self._near(store.spot("f2"), self.at["f0"])
        self._near(store.spot("f1"), west)

    def test_with_nowhere_it_fits_it_stays(self):
        n, store = self._grade(lambda *_a: False)
        self.assertEqual(n, 0)
        self._near(store.spot("f0"), self.at["f0"])


class TallPlantsAreAFewOfMany(unittest.TestCase):
    """The sources put a planting's structure layer at 10-15% of its plants;
    a composed plan keeps its tall plants to a fifth (V3.88)."""

    def test_what_is_tall(self):
        self.assertTrue(BC.is_tall(TALL))
        self.assertFalse(BC.is_tall(MID))
        self.assertFalse(BC.is_tall(_row(5, "shrub", h=2.0)), "woody")
        self.assertFalse(BC.is_tall(_row(6, "tree", h=12.0)))
        self.assertFalse(BC.is_tall(_row(7, h=0)), "no height recorded")

    def test_tall_room_keeps_tall_plants_a_fifth(self):
        from src import plan_layers as PL
        room = PL.tall_room([MID] * 8 + [TALL])
        self.assertTrue(room(TALL))           # 2 of 10
        room.note(TALL)
        self.assertFalse(room(TALL))          # 3 of 11
        self.assertTrue(room(MID))
        self.assertTrue(PL.tall_room([TALL] * 5, None)(TALL), "no limit")

    def test_both_rooms_must_have_room(self):
        from src import plan_layers as PL
        grass = _row(8, "grass", h=1.2)
        room = PL.both(PL.grass_room([MID] * 4 + [grass]),
                       PL.tall_room([MID] * 5))
        self.assertFalse(room(grass), "a grass and tall, over both shares")
        self.assertTrue(room(MID))
        room.note(MID)
        self.assertTrue(room(TALL))

    def test_a_meadow_looks_past_the_top_of_the_ranking_for_low_kinds(self):
        from src import llm_design
        grass = _row(10, "grass", h=0.5)
        tall = [_row(11 + i, h=1.5) for i in range(3)]
        low = [_row(21 + i, h=0.5) for i in range(2)]
        made = llm_design._offline_plant_mix([grass] + tall, 40, 0.6,
                                             reserve=tuple(low))
        self.assertEqual([m for m, _w in made["members"]], [10, 21, 22])
        # Without low kinds anywhere it is made of what there is.
        made = llm_design._offline_plant_mix([grass] + tall, 40, 0.6)
        self.assertEqual([m for m, _w in made["members"]], [10, 11, 12])


class LookAlikes(unittest.TestCase):

    def test_only_a_wildflower_has_a_look(self):
        from src import plan_layers as PL
        aster = _row(1, flower_form="daisy", flower_color="#7b68ee")
        self.assertTrue(PL._look(aster))
        self.assertEqual(PL._look(_row(2, "shrub", flower_form="umbel",
                                       flower_color="#ffffff")), ())
        self.assertEqual(PL._look(_row(3, "grass", flower_form="spike")), ())
        self.assertEqual(PL._look(_row(4)), (), "no form recorded")

    def test_a_third_flower_alike_waits_behind_one_unlike_it(self):
        from src import plan_layers as PL
        alike = [_row(i, flower_form="daisy", flower_color="#f5c400",
                      bloom_period="June") for i in (1, 2, 3)]
        unlike = _row(4, flower_form="spike", flower_color="#7b68ee",
                      bloom_period="June")
        picked = [r["id"] for r in PL.pick(alike + [unlike], 3)]
        self.assertIn(4, picked)
        self.assertEqual(len(picked), 3)


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class TheYardstick(unittest.TestCase):

    def test_heights_at_their_depths_read_as_layered(self):
        rows = {1: LOW, 2: MID, 3: TALL}
        comp = BC.Composer.for_plan(boundary=_lot(20, 10),
                                    street_bearing=180.0,
                                    rows=list(rows.values()))

        def plant(pid, e, n):
            la, ln = _ll(e, n)
            return {"geometry": {"type": "Point", "coordinates": [ln, la]},
                    "properties": {"plant_id": pid}}
        layered = ([plant(1, 2 + 0.5 * k, 1) for k in range(4)]
                   + [plant(2, 2 + 0.6 * k, 5) for k in range(4)]
                   + [plant(3, 2 + 0.7 * k, 9) for k in range(3)])
        m = BC.measure(layered, comp, rows.get)
        self.assertGreater(m["layering"], 0.9)
        self.assertEqual(m["tall_front"], 0.0)
        self.assertEqual(m["alone"], 0.0)
        self.assertEqual(m["mass"], round(11 / 3, 2))
        backwards = [plant(3, 10, 1), plant(1, 10, 9), plant(2, 15, 5)]
        m = BC.measure(backwards, comp, rows.get)
        self.assertLess(m["layering"], 0)
        self.assertEqual(m["tall_front"], 1.0)
        self.assertEqual(m["alone"], 1.0)


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class PlansMadeWithIt(unittest.TestCase):
    """The review lot's front yard (``scripts/render_yard.py``), planned with
    the grammar and without it, and the probe's open yard with it."""

    @classmethod
    def setUpClass(cls):
        import src.db.plants as plants
        cls._saved = (plants._DATA_DIR, plants._DB_PATH)
        tmp = tempfile.mkdtemp(prefix="bed_comp_")
        plants._DATA_DIR, plants._DB_PATH = tmp, os.path.join(tmp, "t.db")
        plants.init_db()
        sys.path.insert(0, os.path.join(ROOT, "scripts"))
        import probe_plan_my_yard as probe
        import render_yard as lot
        from unittest import mock

        from src import llm_design
        from src.db.plants import get_plant
        from src.exclusion import fill_regions
        from src.onboarding import FIRST_RUN_GOALS
        cls.get_plant = staticmethod(get_plant)
        front = lot.SCANNED + lot.LINES + lot.FRONT + lot.BACK

        def plan(site, boundary, feats, setting="", street="", variant=0):
            site = dict(site, yard_setting=setting) if setting else site
            made = llm_design.generate_design_offline(
                site_config=site, boundary=boundary,
                goals=list(FIRST_RUN_GOALS), density="balanced", cover=0.70,
                existing_features=list(feats), setting=setting,
                street_side=street, variant=variant).as_dict()
            plants_ = [f for f in made["features"]
                       if (f.get("properties") or {}).get("plant_id")]
            bearing = BC.street_bearing_for(setting, street, {},
                                            {"features": feats})
            comp = BC.Composer.for_plan(
                boundary=[tuple(p) for p in boundary],
                fills=fill_regions({"features": feats}), features=feats,
                setting=setting, street_bearing=bearing,
                rows=[get_plant(f["properties"]["plant_id"]) or {}
                      for f in plants_])
            return made, plants_, BC.measure(plants_, comp, get_plant), comp

        cls.front = plan(lot.SITE, lot.BOUNDARY, front, "front", "south")
        second = plan(lot.SITE, lot.BOUNDARY, front, "front", "south", 1)
        with mock.patch.object(llm_design, "_composer_for",
                               return_value=None):
            cls.plain = plan(lot.SITE, lot.BOUNDARY, front, "front", "south")
            third = plan(lot.SITE, lot.BOUNDARY, front, "front", "south", 1)
        cls.two = ([cls.front[2], second[2]], [cls.plain[2], third[2]])
        cls.open = plan(probe.SITE, probe.BOUNDARY, [])
        cls.opens = [cls.open[2]] + [
            plan(probe.SITE, probe.BOUNDARY, [], variant=v)[2] for v in (1, 2)]

    @classmethod
    def tearDownClass(cls):
        import src.db.plants as plants
        plants._DATA_DIR, plants._DB_PATH = cls._saved

    def test_heights_rise_from_the_street(self):
        """Two plans with the grammar beside two without: a plan without it
        now and then comes out layered by luck (of four, -0.02 to 0.41 beside
        0.43 to 0.63 with it, V5.13). The open yard by three, *Try another*'s
        first two beside the first: of ten, 0.39 to 0.66 and 0.55 on the whole
        (V5.24; 0.44 to 0.66 and 0.54 before its plants' light was looked up)."""
        composed, plain = ({k: sum(m[k] for m in two) / 2 for k in
                            ("layering", "tall_front")} for two in self.two)
        self.assertGreater(composed["layering"], plain["layering"] + 0.15,
                           self.two)
        self.assertLessEqual(composed["tall_front"], plain["tall_front"])
        self.assertGreater(sum(m["layering"] for m in self.opens) / 3, 0.45,
                           self.opens)

    def test_kinds_are_massed_not_scattered(self):
        self.assertLessEqual(self.open[2]["alone"], 0.15, self.open[2])
        self.assertGreaterEqual(self.open[2]["mass"], 2.5, self.open[2])
        composed, plain = self.front[2], self.plain[2]
        self.assertLessEqual(composed["alone"], plain["alone"] + 0.05,
                             (composed, plain))

    def test_trees_and_shrubs_are_planted_as_before(self):
        def woody(made):
            out = set()
            for f in made[1]:
                row = self.get_plant(f["properties"]["plant_id"]) or {}
                if row.get("plant_type") in ("tree", "shrub"):
                    out.add(row.get("plant_type"))
            return out
        self.assertEqual(woody(self.front), woody(self.plain))

    def test_the_plan_says_it_is_graded_and_each_plant_where_it_stands(self):
        made = self.front[0]
        codes = {n.get("code") for n in
                 made["properties"].get("generation_notes") or []}
        self.assertIn("graded", codes)
        plain_codes = {n.get("code") for n in
                       self.plain[0]["properties"].get("generation_notes")
                       or []}
        self.assertNotIn("graded", plain_codes)
        words = {w for v in BC.WHY.values() for w in v}
        said = sum(1 for f in self.front[1]
                   if words & set(f["properties"].get("why_here") or []))
        # Said only where the plant's height and its spot agree (``why``); a
        # mixed stand, a community, a shade or rust trade and the fill's
        # knitting kinds say their own reasons instead. How many is chance:
        # 14% to 42% over 36 plain yards, the same before V5.05 left the
        # poisonous kinds out and after (26% on average), and in this plan 28%
        # before and 22% after.
        self.assertGreater(said, len(self.front[1]) // 8)
        from src import plan_notes
        s = plan_notes.summary(made, made["properties"]["generation_notes"],
                               setting="front", get_plant=self.get_plant)
        self.assertIn(plan_notes.FIRST_LINE["graded"], s["lines"][0])

    def test_a_mixed_stand_is_graded_low_to_tall(self):
        made, plants_, _m, comp = self.open
        stand = [f for f in plants_
                 if any("mixed stand" in w.lower() or "stand" in w.lower()
                        for w in f["properties"].get("why_here") or [])]
        if len(stand) < 6:
            self.skipTest("this plan has no mixed stand")
        h, d = [], []
        for f in stand:
            lng, lat = f["geometry"]["coordinates"][:2]
            dep = comp.depth(lat, lng)
            row = self.get_plant(f["properties"]["plant_id"]) or {}
            if dep is not None and BC.height_of(row) > 0:
                h.append(BC.height_of(row))
                d.append(dep)
        self.assertGreater(BC._spearman(h, d), 0.2)

    def test_tall_plants_are_a_fifth_of_a_plan(self):
        from src.plan_layers import TALL_SHARE
        for made in (self.front, self.open):
            rows = [self.get_plant(f["properties"]["plant_id"]) or {}
                    for f in made[1]]
            tall = sum(1 for r in rows if BC.is_tall(r))
            # The communities and the design review are not counted to it.
            self.assertLessEqual(tall, (TALL_SHARE + 0.05) * len(rows))
        plain = [self.get_plant(f["properties"]["plant_id"]) or {}
                 for f in self.plain[1]]
        self.assertGreater(sum(1 for r in plain if BC.is_tall(r)),
                           (TALL_SHARE + 0.05) * len(plain),
                           "the review lot's plan without the grammar")

    def test_seen_over_from_its_path_patio_and_lawn(self):
        """V3.89 (F304): the review lot's walkway, patios and lawn are where
        its beds are seen from, and no flower, grass or groundcover stands
        above the line from them (``sight_lines``)."""
        from src import sight_lines
        comp = self.front[3]
        self.assertEqual(sorted(comp.views.nouns), ["lawn", "path", "patio"])
        over = []
        for f in self.front[1]:
            row = self.get_plant(f["properties"]["plant_id"]) or {}
            if row.get("plant_type") in ("tree", "shrub", "vine", "aquatic"):
                continue
            lng, lat = f["geometry"]["coordinates"][:2]
            d = comp.views.distance(*comp._proj.to_xy(lat, lng))
            if BC.height_of(row) > sight_lines.tallest(d) + 1e-9:
                over.append((row.get("common_name"), round(d, 2)))
        self.assertEqual(over, [])

    def test_the_plan_stays_under_the_plant_ceiling_it_had(self):
        from src.llm_design import _MAX_GENERATED_PLANTS
        for made in (self.front, self.open):
            self.assertLessEqual(len(made[1]), _MAX_GENERATED_PLANTS)


if __name__ == "__main__":
    unittest.main()

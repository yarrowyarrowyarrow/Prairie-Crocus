"""
The ground under a tree already in the yard is planted (F463, V5.13;
``src/under_trees.py``).

Found by planning a front yard in the app: the bed drawn round the yard's own
tree came back with a bare circle of soil as wide as the tree's crown, the
first thing one saw of the new garden in the 3D preview. The ground and the
kinds by themselves, then the layout, then whole plans read back.
"""

import math
import os
import sys
import unittest
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from tests._support import temp_db  # noqa: E402
_TMP_DIR = temp_db()

from src import exclusion, plan_notes, under_trees as UT  # noqa: E402
from src.projection import Projector  # noqa: E402

try:
    import shapely  # noqa: F401
    _HAVE_SHAPELY = True
except ImportError:
    _HAVE_SHAPELY = False

LAT0, LNG0 = 53.50, -113.50
P = Projector(LAT0, LNG0)
SITE = {"latitude": LAT0, "longitude": LNG0, "soil_ph": 7.0}


def _ring(x0, y0, x1, y1):
    return [list(reversed(P.to_latlng(x, y))) for x, y in
            ((x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0))]


LOT = [(q[1], q[0]) for q in _ring(0, 0, 15, 10)]


def _area(shape_type, *box):
    return {"type": "Feature",
            "geometry": {"type": "Polygon", "coordinates": [_ring(*box)]},
            "properties": {"element_type": "custom_shape",
                           "shape_type": shape_type}}


def _bed(*box):
    return _area("Garden Bed", *box)


def _tree(x, y, r=2.0, height=6.0, foliage=""):
    lat, lng = P.to_latlng(x, y)
    props = {"element_type": "existing_tree", "canopy_radius_m": r,
             "size_m": 2 * r, "height_m": height}
    if foliage:
        props["tree_foliage"] = foliage
    return {"type": "Feature", "properties": props,
            "geometry": {"type": "Point", "coordinates": [lng, lat]}}


class TheTree(unittest.TestCase):
    """``exclusion``'s half: how much of a crown is kept clear."""

    def test_which_trees_are_planted_under(self):
        under = exclusion.planted_under
        self.assertTrue(under(_tree(0, 0)["properties"]))
        self.assertTrue(under(_tree(0, 0, foliage="deciduous")["properties"]))
        self.assertFalse(under(_tree(0, 0, foliage="evergreen")["properties"]))
        # Its branches are at the ground.
        self.assertFalse(under(_tree(0, 0, height=2.0)["properties"]))
        # Nobody has measured it: that does not make it a small one (P9).
        self.assertTrue(under({"element_type": "existing_tree"}))
        self.assertFalse(under({"element_type": "existing_building"}))

    def _kept_clear(self, tree, under):
        area = exclusion.keepout_areas({"features": [tree]}, under=under)
        return [r for r in (0.0, 0.5, 0.7, 1.0, 2.0, 3.9, 4.1)
                if not exclusion.is_clear(*P.to_latlng(r, 0), area)]

    def test_the_trunk_or_the_whole_crown(self):
        elm = _tree(0, 0, r=4.0, foliage="deciduous")
        spruce = _tree(0, 0, r=4.0, foliage="evergreen")
        crown = [0.0, 0.5, 0.7, 1.0, 2.0, 3.9]
        self.assertEqual(self._kept_clear(elm, False), crown)
        self.assertEqual(self._kept_clear(spruce, False), crown)
        self.assertEqual(self._kept_clear(spruce, True), crown)
        self.assertEqual(self._kept_clear(elm, True), [0.0, 0.5])

    def test_a_small_trunk_still_has_room(self):
        self.assertEqual(exclusion.trunk_radius_m(1.0), 0.6)
        self.assertAlmostEqual(exclusion.trunk_radius_m(8.0), 1.2)


@unittest.skipUnless(_HAVE_SHAPELY, "needs shapely")
class TheGround(unittest.TestCase):

    def test_none_without_a_leafy_tree(self):
        self.assertIsNone(UT.ground(LOT, []))
        self.assertIsNone(UT.ground(LOT, [_bed(1, 1, 7, 6)]))
        self.assertIsNone(UT.ground(LOT, [_tree(5, 5, foliage="evergreen")]))
        self.assertIsNone(UT.ground(None, [_tree(5, 5)]))

    def test_a_ring_round_the_trunk(self):
        g = UT.ground(LOT, [_tree(5, 5, r=2.0)])
        self.assertEqual(len(g.pieces), 1)
        self.assertAlmostEqual(g.crowns_m2, math.pi * 4, delta=0.1)
        self.assertAlmostEqual(g.area_m2, math.pi * (4 - 0.36), delta=0.2)
        self.assertAlmostEqual(g.open_m2, 150 - math.pi * 4, delta=0.3)

    def test_only_what_the_beds_hold(self):
        """A bed's edge that runs under a crown: the lawn beyond is not the
        plan's to plant."""
        g = UT.ground(LOT, [_bed(5, 2, 10, 8), _tree(5, 5, r=2.0)])
        self.assertAlmostEqual(g.area_m2, math.pi * (4 - 0.36) / 2, delta=0.2)
        self.assertAlmostEqual(g.crowns_m2, math.pi * 2, delta=0.1)

    def test_a_patio_under_a_tree_is_a_patio(self):
        whole = UT.ground(LOT, [_tree(5, 5, r=3.0)])
        paved = UT.ground(LOT, [_tree(5, 5, r=3.0), _area("Patio / Deck",
                                                              5, 2, 9, 8)])
        self.assertAlmostEqual(paved.area_m2, whole.area_m2 / 2, delta=0.3)

    def test_a_known_tree_and_an_unknown_one_are_apart(self):
        """The shade under a tree nobody has named is taken to be the deeper."""
        g = UT.ground(LOT, [_tree(4, 5, r=2.0),
                            _tree(10, 5, r=2.0, foliage="deciduous")])
        self.assertEqual(len(g.pieces), 2)
        self.assertEqual([len(p.crowns) for p in g.pieces], [1, 1])

    def test_a_scrap_is_left_to_the_tree(self):
        self.assertIsNone(UT.ground(LOT, [_bed(0.5, 0.5, 1.2, 1.2),
                                          _tree(1.5, 1.5, r=1.0)]))


WOOD = "partial_shade,full_shade"
SOME = "full_sun,partial_shade"


def _row(i, kind="wildflower", tall=0.4, sun=WOOD, water="low,medium", **more):
    return dict({"id": i, "common_name": f"Plant {i}", "plant_type": kind,
                 "mature_height_meters": tall, "sun_requirement": sun,
                 "water_needs": water, "spacing_meters": 0.4,
                 "mature_canopy_m": 0.45, "bloom_period": "June"}, **more)


class TheKinds(unittest.TestCase):

    def test_low_plants_that_take_the_shade(self):
        self.assertTrue(UT.suits(_row(1), 0.9))
        for why, row in (
                ("a shrub's hole is what roots do not forgive",
                 _row(2, kind="shrub")),
                ("taller than a front yard's edge", _row(3, tall=0.9)),
                ("nothing says how tall", _row(4, tall=None)),
                ("a sun plant", _row(5, sun="full_sun")),
                ("a tree drinks first", _row(6, water="high")),
                ("a runner", _row(7, spread_habit="aggressive_rhizomatous")),
                ("highly poisonous", _row(8, toxicity_humans="high"))):
            with self.subTest(why):
                self.assertFalse(UT.suits(row, 0.9))

    def test_a_light_shade_takes_more_kinds(self):
        self.assertFalse(UT.suits(_row(1, sun=SOME), 0.9))
        self.assertTrue(UT.suits(_row(1, sun=SOME), 0.5))

    def test_the_bigger_the_ground_the_more_kinds(self):
        rows = [_row(i) for i in range(1, 12)]
        self.assertEqual([len(UT.choose(rows, 0.9, a))
                          for a in (1.5, 5, 9, 13, 100)], [1, 2, 3, 4, 6])

    def test_woodland_plants_first_and_the_rare_last(self):
        rows = [_row(1, sun=SOME), _row(2, availability_class="rare"),
                _row(3, water="medium,high"), _row(4), _row(5)]
        self.assertEqual([r["id"] for r in UT.choose(rows, 0.5, 5)], [4, 5])
        self.assertNotIn(2, [r["id"] for r in UT.choose(rows, 0.5, 13)])

    def test_never_grass_alone(self):
        rows = [_row(1, kind="grass"), _row(2)]
        self.assertEqual([r["id"] for r in UT.choose(rows, 0.9, 1.5)], [2])


@unittest.skipUnless(_HAVE_SHAPELY, "needs shapely")
class TheLayout(unittest.TestCase):

    KINDS = [_row(1, tall=0.15), _row(2, tall=0.5), _row(3, tall=0.3)]

    def _piece(self, r=2.0, **more):
        return UT.ground(LOT, [_tree(5, 5, r=r, **more)]).pieces[0]

    def test_everything_stands_on_its_ground(self):
        from shapely.geometry import Point
        piece = self._piece()
        spots = UT.lay_out(piece, self.KINDS, 0.6)
        self.assertGreater(len(spots), 20)
        for _row_, x, y in spots:
            self.assertTrue(piece.shape.contains(Point(x, y)))
            self.assertGreater(piece.inside_crown(x, y), 0.15)

    def test_it_covers_what_was_asked(self):
        from shapely.geometry import Point
        from shapely.ops import unary_union
        piece = self._piece(3.0)
        cover = []
        for target in (0.3, 0.7):
            discs = unary_union([Point(x, y).buffer(0.225) for _r, x, y in
                                 UT.lay_out(piece, self.KINDS, target)])
            cover.append(discs.intersection(piece.shape).area
                         / piece.shape.area)
        self.assertLess(cover[0], 0.5)
        self.assertGreater(cover[1], 0.55)

    def test_each_kind_in_patches(self):
        """A plant's nearest neighbour is nearly always of its own kind."""
        spots = UT.lay_out(self._piece(3.0), self.KINDS, 0.7)
        own = 0
        for i, (row, x, y) in enumerate(spots):
            j = min((k for k in range(len(spots)) if k != i),
                    key=lambda k: math.hypot(spots[k][1] - x, spots[k][2] - y))
            own += spots[j][0]["id"] == row["id"]
        self.assertGreater(own / len(spots), 0.75)
        self.assertEqual({r["id"] for r, _x, _y in spots}, {1, 2, 3})

    def test_not_in_rows(self):
        """Laid out on a grid's own points, they stood in rows and columns."""
        spots = UT.lay_out(self._piece(3.0), self.KINDS, 0.7)
        for axis in (1, 2):
            line = Counter(round(s[axis], 2) for s in spots)
            self.assertLess(max(line.values()), 6, line.most_common(3))

    def test_the_same_every_time_and_another_when_asked(self):
        piece = self._piece()
        one, two, other = (
            [(r["id"], round(x, 3), round(y, 3)) for r, x, y in
             UT.lay_out(piece, self.KINDS, 0.6, variant=v)] for v in (0, 0, 1))
        self.assertEqual(one, two)
        self.assertNotEqual(one, other)

    def test_the_taller_farther_back(self):
        spots = UT.lay_out(self._piece(3.0), self.KINDS, 0.7,
                           depth=lambda x, y: y)
        middle = {k: [y for r, _x, y in spots if r["id"] == k]
                  for k in (1, 2)}
        low, tall = (sum(v) / len(v) for v in (middle[1], middle[2]))
        self.assertGreater(tall, low + 0.5)

    def test_with_few_to_give_a_few_good_groups(self):
        """Six specks of two or three under a big elm read as nothing."""
        piece = self._piece(4.5, height=12.0)
        spots = UT.lay_out(piece, self.KINDS * 2, 0.7, most=21)
        self.assertLessEqual(len(spots), 21)
        self.assertGreaterEqual(len(spots), 15)
        counts = Counter(r["id"] for r, _x, _y in spots)
        self.assertGreaterEqual(min(counts.values()), 5, counts)

    def test_clear_of_what_stands_there(self):
        piece = self._piece()
        stand = [(6.0, 5.0, 1.0)]
        for _r, x, y in UT.lay_out(piece, self.KINDS, 0.6, taken=stand):
            self.assertGreater(math.hypot(x - 6.0, y - 5.0), 0.5)

    def test_nothing_from_nothing(self):
        self.assertEqual(UT.lay_out(self._piece(), [], 0.6), [])
        self.assertEqual(UT.lay_out(self._piece(), self.KINDS, 0.6, most=0),
                         [])


@unittest.skipUnless(_HAVE_SHAPELY, "needs shapely")
class WholePlans(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        from src import zoning
        from src.db import plants
        plants.init_db()
        cls.rows = {r["id"]: r for r in plants.get_all_plants()}
        cls._grid = zoning.site_elevation_grid
        zoning.site_elevation_grid = lambda *a, **k: None
        cls._kept: dict = {}

    @classmethod
    def tearDownClass(cls):
        from src import zoning
        zoning.site_elevation_grid = cls._grid

    def _plan(self, features, **kw):
        from src.llm_design import generate_design_offline
        return generate_design_offline(
            site_config=dict(SITE), boundary=LOT, goals=[],
            existing_features=features, **kw)

    def _front(self, *trees):
        """A front yard's bed round ``trees``, planned once for the class."""
        key = repr(trees)
        if key not in self._kept:
            self._kept[key] = self._plan([_bed(1, 1, 7, 6), *trees],
                                         setting="front", cover=0.7)
        return self._kept[key]

    @staticmethod
    def _spots(project):
        return [(p["plant_id"], *P.to_xy(p["lat"], p["lng"]))
                for p in project.placed_plants]

    @staticmethod
    def _notes(project):
        return (project.as_dict().get("properties") or {}).get(
            "generation_notes") or []

    def test_the_bare_circle_is_planted(self):
        project = self._front(_tree(4, 3.5))
        under = [(self.rows[pid], math.hypot(x - 4, y - 3.5))
                 for pid, x, y in self._spots(project)
                 if math.hypot(x - 4, y - 3.5) < 2.0]
        self.assertGreater(len(under), 25)
        for row, d in under:
            with self.subTest(row["common_name"]):
                self.assertGreaterEqual(d, 0.6)
                self.assertLessEqual(row["mature_height_meters"], 0.6)
                self.assertTrue(UT.suits(row, 0.9))
        self.assertGreaterEqual(len({r["id"] for r, _d in under}), 3)

    def test_it_says_so_in_the_plan(self):
        for trees, words in (((_tree(4, 3.5),),
                              ("the tree already here", "its shade")),
                             ((_tree(2.8, 3.5, r=1.6), _tree(5.6, 3, r=1.4)),
                              ("the trees already here", "their shade"))):
            project = self._front(*trees)
            notes = [n for n in self._notes(project)
                     if n.get("code") == "under_tree"]
            self.assertEqual(len(notes), 1)
            line, = plan_notes.could_not(notes, plan_notes.DID)
            for w in words + ("between the roots", "add no soil"):
                self.assertIn(w, line)
            self.assertNotIn("{", line)

    def test_each_plant_there_says_why(self):
        from src import why_here
        project = self._front(_tree(4, 3.5))
        for f in project.as_dict()["features"]:
            props = f.get("properties") or {}
            if props.get("element_type") != "plant":
                continue
            lng, lat = f["geometry"]["coordinates"]
            x, y = P.to_xy(lat, lng)
            if math.hypot(x - 4, y - 3.5) < 1.9:
                self.assertIn(why_here.UNDER_TREE, repr(props))

    def test_the_shade_plants_stay_under_it(self):
        """The fill grew them out into the sun of the rest of the bed."""
        spots = self._spots(self._front(_tree(4, 3.5)))
        out = [pid for pid, x, y in spots if math.hypot(x - 4, y - 3.5) >= 2.0
               and "full_sun" not in self.rows[pid]["sun_requirement"]]
        self.assertEqual(len(out), 0,
                         Counter(self.rows[p]["common_name"] for p in out))

    def test_a_conifer_keeps_its_ground(self):
        spots = self._spots(self._front(_tree(4, 3.5, foliage="evergreen")))
        self.assertTrue(spots)
        self.assertFalse([s for s in spots
                          if math.hypot(s[1] - 4, s[2] - 3.5) < 2.0])

    def test_without_a_leafy_tree_a_plan_is_what_it_was(self):
        """The pass is asked and has nothing to do: the plan with it is the
        plan without it, to the last plant."""
        from unittest import mock
        for trees in ((), (_tree(4, 3.5, foliage="evergreen"),)):
            with mock.patch.object(UT, "ground", return_value=None):
                without = self._spots(self._plan(
                    [_bed(1, 1, 7, 6), *trees], setting="front", cover=0.7))
            self.assertEqual(self._spots(self._front(*trees)), without)

    def test_a_bed_wholly_under_a_tree(self):
        project = self._plan([_bed(3, 3, 6, 7), _tree(4.5, 5, r=4.0,
                                                      foliage="deciduous")])
        spots = self._spots(project)
        self.assertGreater(len(spots), 15)
        for _pid, x, y in spots:
            self.assertTrue(3 <= x <= 6 and 3 <= y <= 7, (x, y))

    def test_the_cover_line_counts_only_ground_left_bare(self):
        """*About this plan* says how much of the ground is under a tree with
        nothing planted there: none of it, once it is planted."""
        from shapely.geometry import box
        from src import plan_cover
        trees = [_tree(4, 3.5), _tree(12, 5, r=2.0, foliage="evergreen")]
        area = box(0, 0, 15, 10)
        both = plan_cover._under_trees(P, area, trees)
        lat, lng = P.to_latlng(4.8, 3.5)
        one = plan_cover._under_trees(P, area, trees,
                                      [{"lat": lat, "lng": lng}])
        self.assertAlmostEqual(both, 2 * one, delta=0.005)


if __name__ == "__main__":
    unittest.main()

"""
tests/test_bed_layout.py — the beds laid in a yard that has none (V5.29, F567).

What a person has to live with, held on made-up yards of the shapes Edmonton
has: a bed is in the outline and off what is drawn, wide enough to plant in, a
mower's turn from the next one, and shuts nobody off from any of the yard. The
rule was made on some three dozen real lots, whose addresses stay out of here
(docs/plans/V5.29-a-plan-lays-its-own-beds.md has what was measured on them).

:class:`Lot` below draws a yard in metres, x east and y north, its street along
the south.
"""

import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src import bed_layout, scene_parts, yard_kinds  # noqa: E402
from src.bed_layout import Yard  # noqa: E402
from src.projection import Projector  # noqa: E402
from tests import _houses as made  # noqa: E402

try:
    from shapely.geometry import LineString, Point, Polygon, box
    from shapely.ops import unary_union
    _HAVE_SHAPELY = True
except ImportError:
    _HAVE_SHAPELY = False

P = Projector(53.5461, -113.4938)


def _ring(points):
    ring = [[P.to_latlng(x, y)[1], P.to_latlng(x, y)[0]] for x, y in points]
    return ring + [ring[0]]


def _at(x, y):
    lat, lng = P.to_latlng(x, y)
    return [lng, lat]


class Lot:
    """A yard to lay beds in, drawn a thing at a time."""

    def __init__(self, *corners, size=(15, 34)):
        w, d = size
        corners = corners or ((0, 0), (w, 0), (w, d), (0, d))
        self.corners = corners
        self.features = [{
            "type": "Feature", "properties": {
                "element_type": "property_boundary"},
            "geometry": {"type": "Polygon", "coordinates": [_ring(corners)]}}]
        self.taken = []                 # what no bed may lie on, in metres
        self.built = []                 # and nobody can walk through

    def area(self, kind, x, y, w, h, keep=True, **over):
        points = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
        props = yard_kinds.drawn_props(kind, **over)
        props.update(shape_id=f"{kind}-{len(self.features)}", label="")
        self.features.append({
            "type": "Feature", "properties": props,
            "geometry": {"type": "Polygon", "coordinates": [_ring(points)]}})
        if keep:
            self.taken.append(Polygon(points))
        if kind == "building":
            self.built.append(Polygon(points))
        return self

    def house(self, x=2, y=9, w=11, h=10):
        return self.area("building", x, y, w, h, building="house")

    def put(self, struct_id, x, y, **props):
        self.features.append({
            "type": "Feature",
            "properties": dict(props, element_type="structure",
                               struct_id=struct_id,
                               struct_def={"id": struct_id}),
            "geometry": {"type": "Point", "coordinates": _at(x, y)}})
        return self

    def tree(self, x, y, radius, foliage="deciduous"):
        self.features.append({
            "type": "Feature",
            "properties": {"element_type": "existing_tree", "height_m": 10,
                           "canopy_radius_m": radius, "tree_foliage": foliage},
            "geometry": {"type": "Point", "coordinates": _at(x, y)}})
        return self

    def fence(self, *points):
        self.features.append({
            "type": "Feature", "properties": yard_kinds.drawn_props("fence"),
            "geometry": {"type": "LineString",
                         "coordinates": [_at(*p) for p in points]}})
        return self

    @property
    def project(self):
        return {"type": "FeatureCollection", "properties": {},
                "features": list(self.features)}

    @property
    def outline(self):
        return Polygon(self.corners)

    def read(self, setting="", **kw):
        return Yard.read(self.project, setting=setting, **kw)


def _on_the_lot(yard, bed):
    """``bed`` in the lot's own metres, by way of the map: what is kept."""
    return Polygon([P.to_xy(lat, lng) for lng, lat in yard.ring(bed)])


#: Yards of the shapes there are, each with what a person might have drawn.
LOTS = {
    "a house on a usual lot": lambda: Lot().house(),
    "a path, a patio and doors": lambda: (
        Lot().house().area("path", 4, 0, 1.2, 9).area("patio", 3, 19, 5, 4)
        .put("door", 4.6, 9).put("door", 10, 19)),
    "a garage and a drive on the lane": lambda: (
        Lot(size=(15, 40)).house()
        .area("building", 8, 32, 6, 6, building="garage")
        .area("path", 9, 38, 4, 2)),
    "trees": lambda: (Lot().house().tree(3, 30, 2.5, "evergreen")
                      .tree(8, 26, 2.5).tree(13, 24, 1.5)),
    "a shed and a fire pit": lambda: (
        Lot().house().put("fire_pit", 10, 28)
        .area("building", 0.8, 30, 3, 3, building="shed")),
    "a wide lot": lambda: Lot(size=(28, 30)).house(5, 9, 16, 9),
    "a pie lot": lambda: Lot((0, 0), (9, 0), (22, 34), (-9, 36)).house(
        1, 9, 9, 9),
    "a corner lot, L-shaped": lambda: Lot(
        (0, 0), (20, 0), (20, 12), (11, 12), (11, 30), (0, 30)).house(
        1, 8, 8, 9),
    "a small garden and no house": lambda: Lot(size=(12, 9)),
}


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class WhatAPersonHasToLiveWith(unittest.TestCase):
    """The same questions of every yard, front and back, in every set and
    size."""

    @classmethod
    def setUpClass(cls):
        cls.laid = []
        for name, make in LOTS.items():
            lot = make()
            for setting in ("front", "back"):
                yard = lot.read(setting)
                for share, variant in ((0.30, 0), (0.30, 1), (0.30, 2),
                                       (0.15, 0), (0.50, 0)):
                    cls.laid.append((f"{name}, {setting}, {share:.0%}, "
                                     f"set {variant}", lot, yard,
                                     yard.lay(share, variant)))

    def _each(self, check):
        for name, lot, yard, layout in self.laid:
            with self.subTest(name):
                check(lot, [_on_the_lot(yard, b) for b in layout.beds])

    def test_every_yard_gets_some_and_not_many(self):
        def check(_lot, beds):
            self.assertTrue(1 <= len(beds) <= 5, len(beds))
        self._each(check)

    def test_they_are_in_the_outline_and_off_what_is_drawn(self):
        def check(lot, beds):
            for bed in beds:
                self.assertTrue(bed.is_valid)
                self.assertLess(bed.difference(
                    lot.outline.buffer(0.05)).area, 0.05)
                for thing in lot.taken:
                    self.assertLess(bed.intersection(thing).area, 0.1)
        self._each(check)

    def test_wide_enough_to_plant_in(self):
        """A low plant before a taller one, all the way along."""
        r = bed_layout.NARROWEST_M / 2.0 - 0.06

        def check(_lot, beds):
            for bed in beds:
                self.assertGreaterEqual(bed.area, bed_layout.LEAST_M2 - 0.2)
                wide = bed.buffer(-r).buffer(r + 0.5)
                self.assertLess(bed.difference(wide).area, 0.25,
                                "a strip too thin to plant")
        self._each(check)

    def test_a_mower_fits_between_two(self):
        """But at a wall both stand against, where a way to it ends."""
        def check(lot, beds):
            walls = unary_union(lot.built).buffer(1.2)
            free = [b.difference(walls) for b in beds]
            for i, a in enumerate(free):
                for b in free[i + 1:]:
                    if not (a.is_empty or b.is_empty):
                        self.assertGreater(a.distance(b), 0.95)
        self._each(check)

    def test_nobody_is_shut_off_from_any_of_the_yard(self):
        """What is left open is one piece of ground to walk, paved or not, but
        for nooks no bigger than the back of a shed."""
        r = bed_layout.THROUGH_M / 2.0 - 0.03

        def check(lot, beds):
            ground = lot.outline.difference(unary_union(lot.built))
            was = [p for p in _pieces(ground.buffer(-r)) if p.area > 0.5]
            left = [p for p in _pieces(ground.difference(unary_union(
                beds)).buffer(-r)) if p.area > 2.0]
            self.assertLessEqual(len(left), len(was),
                                 [round(p.area, 1) for p in left])
        self._each(check)

    def test_as_much_as_was_asked_for(self):
        """Within a fifth. A front some 40 m² big is asked for less than one
        bed may be small, or for more than its walks leave."""
        far = []
        for name, _lot, yard, layout in self.laid:
            want = yard.wanted(layout.share)
            if not 0.8 < layout.m2 / want < 1.2:
                far.append((name, round(want, 1), round(layout.m2, 1)))
        self.assertLess(len(far), 0.12 * len(self.laid), far)
        for name, want, got in far:
            self.assertTrue(0.5 < got / want < 1.6, (name, want, got))

    def test_a_front_is_before_the_house_and_a_back_behind_it(self):
        for name, lot, yard, layout in self.laid:
            if "no house" in name:
                continue
            house = lot.taken[0]
            for bed in layout.beds:
                y = _on_the_lot(yard, bed).centroid.y
                if ", front," in name:
                    self.assertLess(y, house.centroid.y, name)
                else:
                    self.assertGreater(y, house.centroid.y, name)

    def test_the_street_edge_is_mown(self):
        """The neat edge a wild planting is forgiven for."""
        for name, _lot, yard, layout in self.laid:
            if ", front," in name and "pie" not in name:
                for bed in layout.beds:
                    self.assertGreater(
                        _on_the_lot(yard, bed).bounds[1],
                        bed_layout.STREET_M - 0.1, name)


def _pieces(shape):
    return [p for p in getattr(shape, "geoms", [shape]) if not p.is_empty]


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class OneRule(unittest.TestCase):

    def _wkt(self, layout):
        return [b.wkt for b in layout.beds]

    def test_the_same_every_time_and_another_when_asked(self):
        lot = Lot(size=(28, 30)).house(5, 9, 16, 9)
        a, b = lot.read("back").lay(), lot.read("back").lay()
        self.assertEqual(self._wkt(a), self._wkt(b))
        sets = {tuple(self._wkt(lot.read("back").lay(variant=n)))
                for n in range(4)}
        self.assertEqual(len(sets), 4)

    def test_more_bed_is_the_same_beds_deeper(self):
        yard = Lot().house().read("back")
        small, big = (unary_union(yard.lay(s).beds) for s in (0.2, 0.4))
        self.assertGreater(big.area, 1.5 * small.area)
        self.assertGreater(small.intersection(big).area, 0.85 * small.area)

    def test_a_corner_is_deeper_than_a_long_fence(self):
        """The one curve the rule draws: more to lean on, more bed."""
        yard = Lot(size=(16, 40)).house(3, 9, 10, 8).read("back")
        beds = unary_union([_on_the_lot(yard, b) for b in yard.lay().beds])

        def depth(x, y, dx, dy):
            ray = LineString([(x, y), (x + 14 * dx, y + 14 * dy)])
            return ray.intersection(beds).length
        corner = max(depth(0.05, 39.95, 0.707, -0.707),
                     depth(15.95, 39.95, -0.707, -0.707))
        along = min(depth(0.05, 28, 1, 0), depth(15.95, 28, -1, 0))
        self.assertGreater(corner, along)

    def test_how_much_a_yard_wants(self):
        yard = Lot().house().read("back")
        self.assertAlmostEqual(yard.wanted(), 0.30 * yard.m2, delta=0.5)
        self.assertLessEqual(yard.wanted(0.9), 0.5 * yard.m2 + 0.01)
        # An acre of lawn is not asked to become a bed one plan cannot fill.
        big = Lot(size=(45, 50)).house(15, 9, 16, 10).read("back")
        self.assertAlmostEqual(big.wanted(), bed_layout.MOST_M2, delta=0.5)


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class WhatIsDrawn(unittest.TestCase):

    def _beds(self, lot, setting="back", **kw):
        yard = lot.read(setting, **kw)
        return unary_union([_on_the_lot(yard, b) for b in yard.lay().beds])

    def test_the_way_to_the_front_door_stays_open(self):
        for lot, x in ((Lot().house(), 7.5),                  # supposed
                       (Lot().house().put("door", 4, 9), 4)):   # drawn
            way = box(x - 0.8, 0, x + 0.8, 9)
            self.assertLess(self._beds(lot, "front").intersection(way).area,
                            0.1)
        # Paved from the street already: no second way is left for a door
        # nobody drew.
        paved = Lot().house().area("path", 2.2, 0, 1.2, 9)
        self.assertGreater(self._beds(paved, "front").intersection(
            box(6.7, 0, 8.3, 9)).area, 0.5)

    def test_the_way_out_of_the_back_door(self):
        lot = Lot().house().put("door", 10, 19)
        self.assertLess(self._beds(lot).intersection(
            box(9.2, 19, 10.8, 21.9)).area, 0.1)

    def test_a_fire_pit_has_its_three_metres(self):
        lot = Lot().house().put("fire_pit", 10, 28)
        self.assertGreater(self._beds(lot).distance(Point(10, 28)),
                           yard_kinds.BY_KEY["fire_pit"].clear_m - 0.1)

    def test_the_way_out_goes_round_a_corner(self):
        """The drive on the back lane, where the bins go out, was shut off:
        the way to it was cut straight, half of it through the garage."""
        lot = LOTS["a garage and a drive on the lane"]()
        for share in (0.15, 0.30, 0.50):
            yard = lot.read("back")
            beds = unary_union([_on_the_lot(yard, b)
                                for b in yard.lay(share).beds])
            left = lot.outline.difference(unary_union(lot.built + [beds]))
            walked = [p for p in _pieces(left.buffer(-0.42))
                      if p.distance(Point(11, 39)) < 0.3]
            self.assertTrue(any(p.distance(Point(7.5, 21)) < 0.5
                                for p in walked), share)

    def test_a_shed_in_the_corner_is_not_planted_all_round(self):
        """A bed may stand square to it, and one can walk to its door."""
        lot = Lot().house().area("building", 11, 30, 3, 3, building="shed")
        shed = lot.taken[-1]
        beds = self._beds(lot)
        round_it = shed.buffer(0.6).difference(shed.buffer(0.1))
        self.assertLess(beds.intersection(round_it).area,
                        0.95 * round_it.intersection(lot.outline).area)

    def test_a_tree_by_a_bed_is_taken_in(self):
        """One in the middle of the lawn stays there, alone."""
        bare = Lot().house()
        near = Lot().house().tree(2, 27, 1.5)
        spot = Point(2, 27).buffer(1.2)
        self.assertGreater(self._beds(near).intersection(spot).area,
                           self._beds(bare).intersection(spot).area)
        alone = Lot(size=(26, 40)).house(7, 9, 12, 9).tree(13, 29, 1.5)
        self.assertLess(self._beds(alone).intersection(
            Point(13, 29).buffer(1.0)).area, 0.3)

    def test_a_spruces_ground_is_not_counted_as_bed(self):
        """Nothing is planted under one: a bed with a spruce in it is that
        much bigger."""
        yard = Lot().house().tree(3, 31, 3.0, "evergreen").read("back")
        layout = yard.lay()
        crown = unary_union(yard._bare)
        taken = sum(b.intersection(crown).area for b in layout.beds)
        self.assertGreater(taken, 5.0)
        self.assertAlmostEqual(layout.m2 - taken, yard.wanted(),
                               delta=0.2 * yard.wanted())

    def test_a_yard_drawn_as_lawn_is_where_beds_go(self):
        whole = Lot().house().area("lawn", 0, 19, 15, 15, keep=False)
        self.assertGreater(self._beds(whole).area, 30.0)
        # A lawn that leaves ground beside it is one to keep.
        some = Lot().house().area("lawn", 3, 21, 9, 10)
        self.assertLess(self._beds(some).intersection(some.taken[-1]).area,
                        0.1)
        self.assertGreater(self._beds(some).area, 15.0)

    def test_a_bed_there_already_is_counted_and_kept_clear_of(self):
        none, one = Lot().house(), Lot().house().area("bed", 0, 28, 8, 6)
        self.assertEqual(none.read("back").beds, [])
        yard = one.read("back")
        self.assertEqual([round(b.area) for b in yard.beds], [48])
        self.assertEqual(one.read("front").beds, [])
        there = one.taken[-1]
        new = self._beds(one)
        self.assertGreater(new.distance(there), bed_layout.LAWN_M - 0.1)
        self.assertLessEqual(new.area + there.area, 0.55 * yard.m2)

    def test_a_rain_garden_is_not_a_bed_and_is_kept_clear_of(self):
        lot = Lot().house().area("rain_garden", 2, 28, 5, 4)
        yard = lot.read("back")
        self.assertEqual(yard.beds, [])
        self.assertGreater(self._beds(lot).distance(lot.taken[-1]),
                           bed_layout.LAWN_M - 0.1)

    def test_a_fence_inside_the_outline_is_leaned_on(self):
        lot = Lot(size=(30, 40)).house(8, 9, 12, 10)
        with_it = Lot(size=(30, 40)).house(8, 9, 12, 10).fence(
            (2, 34), (28, 34))
        band = box(2, 32.5, 28, 34)
        self.assertGreater(self._beds(with_it).intersection(band).area,
                           self._beds(lot).intersection(band).area)

    def test_the_street_is_where_a_person_says(self):
        """The planner reads the side of the street off the outline and the
        house; told otherwise, the front is the other side."""
        lot = Lot().house()
        told = lot.read("front", street="north")
        for bed in told.lay().beds:
            self.assertGreater(_on_the_lot(told, bed).centroid.y, 14)

    def test_left_out_ground_stays_left_out(self):
        """*Other beds* after one was unticked: laid clear of it."""
        yard = Lot(size=(28, 30)).house(5, 9, 16, 9).read("back")
        out = yard.lay().beds[0]
        for variant in range(3):
            for bed in yard.less([out]).lay(0.35, variant).beds:
                self.assertGreater(bed.distance(out),
                                   bed_layout.LAWN_M - 0.1)
        self.assertEqual(yard.less([]).lay().beds[0].wkt, out.wkt)


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class TheDoorsNobodyDrew(unittest.TestCase):
    """V5.36 (F580): of 36 real lots, 9 had a bed across the way to the front
    door or into the garage that the 3D draws on the house. Both ask one rule
    now (``scene_parts.doors_of``)."""

    def _ways(self, project):
        """``[(kind, the ground from each door to the street or the lane)]``."""
        out = []
        for d in scene_parts.doors_of(project):
            x, y = made.metres(d["lng"], d["lat"])
            far = -18 if d["bearing"] == 180 else 18
            half = d["width_m"] / 2 if d["kind"] == "garage" else 0.8
            out.append((d["kind"], box(x - half, min(y, far), x + half,
                                       max(y, far))))
        return out

    def _in_the_way(self, project, setting="front"):
        """How much bed lies in each, the most over the sets and the sizes."""
        ways, most = self._ways(project), {}
        yard = Yard.read(project, setting=setting)
        for share, variant in ((0.3, 0), (0.3, 1), (0.3, 2), (0.15, 0),
                               (0.5, 0)):
            beds = unary_union([Polygon([made.metres(*q) for q in
                                         yard.ring(b)])
                                for b in yard.lay(share, variant).beds])
            for kind, way in ways:
                most[kind] = max(most.get(kind, 0.0),
                                 beds.intersection(way).area)
        return most

    def _without_the_rule(self, project):
        ways = self._ways(project)
        with mock.patch.object(scene_parts, "doors_of", lambda *a: []), \
                mock.patch.object(self, "_ways", lambda _p: ways):
            return self._in_the_way(project)

    def test_both_are_left_open(self):
        for house in (made.front_garage(), made.bungalow()):
            project = made.yard(house, made.STREET)
            for kind, area in self._in_the_way(project).items():
                self.assertLess(area, 0.1, kind)
        # And beds would lie there, had nobody asked.
        was = self._without_the_rule(made.yard(made.front_garage(),
                                               made.STREET))
        self.assertGreater(was["front"], 3.0)
        self.assertGreater(was["garage"], 3.0)

    def test_the_way_into_a_garage_on_the_lane(self):
        project = made.yard(made.bungalow(), made.garage(4, 13), made.STREET,
                            made.road(-90, 24, 90, 24, "service"))
        self.assertEqual({k for k, _w in self._ways(project)},
                         {"front", "garage"})
        self.assertLess(self._in_the_way(project, "back")["garage"], 0.1)

    def test_a_drive_is_the_way_in_where_one_is_drawn(self):
        """Beside it a bed may stand before the rest of the door. And it is no
        way to the front door: until V5.36 any paving to the house was."""
        drive = made.area("patio", made.box(-4.4, -18, -1.4, -10))
        most = self._in_the_way(made.yard(made.front_garage(), made.STREET,
                                          drive))
        self.assertLess(most["front"], 0.1)
        self.assertGreater(most["garage"], 1.0)

    def test_a_path_is_the_way_to_the_door_it_comes_to(self):
        """The door by rule is where it ends, and the beds come up to it."""
        path = made.area("path", made.box(3, -18, 4.2, -6))
        project = made.yard(made.front_garage(), made.STREET, path)
        (way,) = [w for k, w in self._ways(project) if k == "front"]
        self.assertAlmostEqual(way.centroid.x, 3.6, delta=0.1)
        self.assertGreater(self._in_the_way(project)["front"], 0.5)
        walk = [("path", box(3, -18, 4.2, -6))]
        with mock.patch.object(self, "_ways", lambda _p: walk):
            self.assertLess(self._in_the_way(project)["path"], 0.1)


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class WhereThereIsNone(unittest.TestCase):

    def test_no_yard_to_lay_one_in(self):
        for name, lot in (
                ("paved all over", Lot(size=(12, 9)).area(
                    "patio", 0, 0, 12, 9)),
                ("a doorstep", Lot(size=(2, 2))),
                ("an acreage and no house on it", Lot(size=(220, 200))),
                ("no room beside its bed", Lot(size=(8, 8)).area(
                    "bed", 0, 0, 7, 7))):
            self.assertIsNone(lot.read("back"), name)
        self.assertIsNone(Yard.read({"features": []}))
        self.assertIsNone(Yard.read({}))

    def test_a_strip_is_a_bed_already(self):
        """Nobody keeps a lawn in it: the boulevard, the narrow side."""
        for lot in (Lot(size=(14, 1.6)), Lot(size=(6, 4))):
            yard = lot.read("front")
            layout = yard.lay()
            self.assertTrue(layout.whole)
            self.assertEqual(len(layout.beds), 1)
            self.assertAlmostEqual(layout.m2, lot.outline.area, delta=0.3)
        self.assertFalse(Lot(size=(12, 9)).read("front").whole)

    def test_an_acreages_beds_are_by_its_house(self):
        yard = Lot(size=(60, 80)).house(22, 30, 16, 10).read("back")
        house = box(22, 30, 38, 40)
        for bed in yard.lay().beds:
            self.assertLess(_on_the_lot(yard, bed).distance(house),
                            bed_layout.WALK_M + 0.5)


@unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
class OnTheMap(unittest.TestCase):

    def test_a_bed_is_what_a_person_would_have_drawn(self):
        """An ordinary bed, on what is lawn now, that the map draws and the
        planner fills."""
        from src import project as project_io
        yard = Lot().house().read("back")
        bed = yard.lay().beds[0]
        f = bed_layout.feature_of(yard.ring(bed), "shape_bed_1")
        self.assertTrue(yard_kinds.is_fill(f))
        self.assertEqual(yard_kinds.kind_of(f).key, "bed")
        self.assertFalse(yard_kinds.own_planting_of(f))
        self.assertEqual(f["properties"]["now"], "lawn")
        self.assertAlmostEqual(f["properties"]["area_m2"], bed.area,
                               delta=0.02 * bed.area)
        shape = project_io.feature_to_shape(f)
        self.assertEqual(shape["shape_id"], "shape_bed_1")
        ring = f["geometry"]["coordinates"][0]
        self.assertEqual(ring[0], ring[-1])
        self.assertLess(len(ring), 60)

    def test_how_much_of_a_plan_is_in_the_yard_asked_for(self):
        yard = Lot().house().read("back")
        back, front = P.to_latlng(5, 25), P.to_latlng(5, 3)
        self.assertEqual(yard.share_of([back, back, front, front]), 0.5)
        self.assertEqual(yard.share_of([]), 0.0)


if __name__ == "__main__":
    unittest.main()

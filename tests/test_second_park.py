"""
tests/test_second_park.py — the second example park (V5.21, F530).

The owner, 29 December 2026: *"I'd also like a few changes made to the park
design (though I want it to appear as a second park design in the app rather
than replacing this one)."* What was asked for, one test to each: the water
under the two wooden pieces of path as a rain garden and a swale; the food beds
in the ground, all but the five nearest the sidewalk; fruit trees where one
poplar stood; a pergola among them. And that the first park stands as it was.

And the day after (V5.22, F537): *"The example park design 2 should not include
hardscaping. replace with gravel"*. And after that (V5.23, F538): *"The in
ground beds can be more dense (without obstructing a path) as the raised beds
will be the accessible section."* And after that (V5.26, F561): *"replant the
fruit trees to be a safe distance from the firepit and also not crowd the
pergola quite so much."*

Of the Edmonton pack by name, unlike ``tests/test_more_examples.py``, which
asks the same of every example a pack holds. ``docs/THE_SECOND_PARK.md`` says
why each thing stands where it does.
"""

import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import temp_db  # noqa: E402

temp_db()

from shapely.geometry import LineString, Point, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

from src import fruit_trees, onboarding, region, yard_kinds  # noqa: E402

FIRST, SECOND = "ravine_park", "orchard_park"
#: The City's strip along the top of the ravine, as the first park keeps it.
CITY_M = 10.0
#: What the City asks between a fire pit and anything that can burn, and what
#: this park keeps between it and the crown of a grown fruit tree.
PIT_M, FRUIT_M = 3.0, 10.0
#: What a grown fruit tree leaves free round the pergola.
ROOM_M = 2.0


class Park:
    """One entry of the pack, in its own metres."""

    def __init__(self, key: str):
        self.entry = next(e for e in region.default().examples
                          if e["key"] == key)
        self.lot = Polygon(self.entry["outline"])

    def areas(self, kind: str, starts: str = "") -> list:
        return [(f["props"], Polygon(f["ring"])) for f in self.entry["features"]
                if "ring" in f and _kind(f) == kind
                and str(f["props"].get("label") or "").startswith(starts)]

    def lines(self, kind: str) -> list:
        return [(f["props"], LineString(f["points"]))
                for f in self.entry["features"]
                if "points" in f and _kind(f) == kind]

    def things(self, what: str) -> list:
        return [(f["props"], Point(f["at"])) for f in self.entry["features"]
                if "at" in f and what in (f["props"].get("struct_id"), f["kind"])]

    def plants(self) -> list:
        return [(names[0], Point(at)) for names, at in self.entry["planting"]]

    def sides(self) -> list:
        ring = self.entry["outline"]
        return list(zip(ring, ring[1:] + ring[:1]))

    def food_beds(self) -> list:
        """The beds left open for people to garden, the nearest the sidewalk
        first. The sidewalk runs along the lot's longest side, its west one."""
        walk = max(map(LineString, self.sides()), key=lambda s: s.length)
        return sorted(((p, g) for p, g in self.areas("bed")
                       if "(open: vegetables)" in (p.get("label") or "")),
                      key=lambda bed: walk.distance(bed[1]))


def _looks(a, b) -> float:
    """Which way a side of the lot faces, in degrees round from north. The
    outline runs clockwise, so outside is to the left of it."""
    return math.degrees(math.atan2(a[1] - b[1], b[0] - a[0])) % 360


def _kind(f: dict) -> str:
    found = yard_kinds.kind_of({"properties": dict(f["props"],
                                                   element_type=f["kind"])})
    return found.key if found else ""


class TheSecondPark(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.first, cls.park = Park(FIRST), Park(SECOND)

    def test_the_first_park_is_as_it_was(self):
        """A second park beside it, not one in its place."""
        was, now = self.first, self.park
        self.assertEqual([p["raised_cm"] for p, _g in was.food_beds()].count(0), 0)
        self.assertEqual(len(was.food_beds()), 20)
        self.assertEqual(was.areas("rain_garden") + was.lines("swale")
                         + was.things("pergola"), [])
        self.assertFalse([p for p, _at in was.things("existing_tree")
                          if fruit_trees.to_plant(p)])
        self.assertLess(was.lot.hausdorff_distance(now.lot), 0.03)
        for same in ("centre", "street_side", "own_place"):
            self.assertEqual(was.entry[same], now.entry[same], same)

    def test_the_five_beds_nearest_the_sidewalk_stay_raised(self):
        """*"The 5 nearest to the sidewalk can remain raised beds for
        accessibility but the other ones should be in ground."*"""
        beds = self.park.food_beds()
        self.assertEqual([p["raised_cm"] for p, _g in beds[:5]],
                         [90, 90, 90, 60, 60])
        self.assertEqual([p["raised_cm"] for p, _g in beds[5:]], [0] * 27)
        self.assertEqual({p["label"].split(" (")[0] for p, _g in beds[:5]},
                         {"Raised bed"})
        self.assertEqual({p["label"].split(" (")[0] for p, _g in beds[5:]},
                         {"Garden bed"})
        # The raised ones where the first park has them, with room round each
        # for a wheelchair to pass and, on the ground side, to turn.
        raised = [g for _p, g in beds[:5]]
        for now, (_q, was) in zip(raised, self.first.food_beds()):
            self.assertLess(now.symmetric_difference(was).area, 0.02)
        for i, bed in enumerate(raised):
            for other in raised[i + 1:]:
                self.assertGreater(bed.distance(other), 1.1)
            self.assertGreater(min(bed.distance(low)
                                   for _p, low in beds[5:]), 1.5)

    def test_the_beds_in_the_ground_stand_close_and_off_the_paths(self):
        """*"The in ground beds can be more dense (without obstructing a
        path)"*: half a metre apart, never so wide that the middle is out of
        reach, each with an end on a ring path, and every path clear."""
        low = [g for _p, g in self.park.food_beds()[5:]]
        rings = unary_union([g for _p, g in self.park.areas("path", "Ring path")])
        for bed in low:
            nearest = min(bed.distance(other) for other in low
                          if other is not bed)
            self.assertGreater(nearest, 0.48)
            self.assertLess(nearest, 0.55)
            corner = bed.minimum_rotated_rectangle.exterior.coords
            self.assertLess(min(math.dist(corner[0], corner[1]),
                                math.dist(corner[1], corner[2])), 1.25)
            self.assertLess(bed.distance(rings), 0.03)
        # A path that has a name: its own pieces, and the way between two of
        # them where a garden path goes through the rows of beds.
        ways = [g for p, g in self.park.areas("path")
                if p["label"] != "Garden court"]
        (_p, circle), = self.park.areas("patio", "Fire circle")
        fire = circle.centroid
        spokes = [g for _p, g in self.park.areas("path", "Garden path")]
        self.assertEqual(len(spokes), 9)
        turn = lambda g: math.degrees(math.atan2(g.centroid.y - fire.y,   # noqa: E731
                                                 g.centroid.x - fire.x))
        for way in (-135, -90, -45):
            pieces = [g for g in spokes if abs(turn(g) - way) < 3]
            self.assertEqual(len(pieces), 3)
            ways.append(unary_union(pieces).convex_hull)
        clear = unary_union([g.buffer(-0.05) for g in ways])
        self.assertEqual([bed.centroid.coords[0] for bed in low
                          if clear.intersects(bed)], [])

    def test_the_water_goes_through_a_rain_garden(self):
        """Down a swale into the garden, and out of it by another into the
        hollow the water reaches today."""
        (_p, garden), = self.park.areas("rain_garden")
        swales = self.park.lines("swale")
        self.assertEqual(len(swales), 2)
        ends = [[garden.contains(Point(line.coords[i])) for i in (0, -1)]
                for _q, line in swales]
        self.assertEqual(sorted(ends), [[False, True], [True, False]])
        self.assertGreater(garden.area, 20)
        # Digging that lets water into the ground keeps off the City's strip.
        ravine = [LineString(side) for side in self.park.sides()
                  if 0 < _looks(*side) < 95]
        self.assertGreaterEqual(
            min(side.distance(garden) for side in ravine), CITY_M)

    def test_nothing_in_it_is_paved(self):
        """*"should not include hardscaping. replace with gravel"*: whatever
        is walked or sat on is gravel, but for the two footbridges, which the
        water runs under. The first park's fire circle is flagstone still."""
        def underfoot(park, *kinds):
            return [(p["label"], p.get("surface"), p.get("depth_cm"))
                    for kind in kinds for p, _g in park.areas(kind)]
        now = underfoot(self.park, "path", "patio")
        self.assertEqual({(surface, deep) for _l, surface, deep in now},
                         {("gravel", 15)})
        self.assertEqual([label for label, _s, _d in
                          underfoot(self.park, "patio")],
                         ["Fire circle", "Under the pergola"])
        self.assertEqual({label for label, _s, _d in
                          underfoot(self.park, "deck")},
                         {"Footbridge over the swale"})
        self.assertEqual([row[:2] for row in underfoot(self.first, "patio")],
                         [("Fire circle", "flagstone")])

    def test_nothing_stands_where_water_runs_or_people_walk(self):
        """No plant in a swale, on a bridge, a path or a floor, nor in a bed
        that is left for people's own gardens."""
        (_p, garden), = self.park.areas("rain_garden")
        shut = {"swale": [line.buffer(p["width_m"] / 2, cap_style="flat")
                          .difference(garden)
                          for p, line in self.park.lines("swale")]}
        for kind in ("path", "deck", "patio"):
            shut[kind] = [g for _p, g in self.park.areas(kind)]
        shut["food bed"] = [g for _p, g in self.park.food_beds()]
        for what, where in shut.items():
            place = unary_union(where).buffer(-0.03)
            self.assertFalse(place.is_empty, what)
            self.assertEqual([(name, at.coords[0]) for name, at
                              in self.park.plants() if place.contains(at)],
                             [], what)

    def _fruit(self) -> list:
        """The fruit trees: what each is, where it stands, its grown crown."""
        return [(fruit_trees.to_plant(p)["key"], at, p["canopy_radius_m"])
                for p, at in self.park.things("existing_tree")
                if fruit_trees.to_plant(p)]

    def test_the_orchard_and_its_pergola(self):
        """*"some other orchard style fruit trees (apple, pear, plum,
        cherry)"*, each clear of the next one's crown when both are grown and
        of the paths, and *"not crowd the pergola quite so much"*."""
        (_p, lawn), = self.park.areas("native_lawn", "Orchard lawn")
        (_q, meadow), = self.park.areas("bed", "Orchard meadow")
        paths = unary_union([g for p, g in self.park.areas("path")
                             if not p["label"].startswith("Way in")])
        trees = self._fruit()
        self.assertEqual(sorted(key for key, _at, _r in trees),
                         ["apple", "apple", "cherry", "pear", "pear", "plum"])
        (pergola, middle), = self.park.things("pergola")
        self.assertEqual((pergola["size_m"], pergola["width_m"],
                          pergola["bearing_deg"]), (4.0, 3.0, 90.0))
        roof = box(middle.x - 2.0, middle.y - 1.5, middle.x + 2.0, middle.y + 1.5)
        for i, (key, at, radius) in enumerate(trees):
            with self.subTest(key, at=at.coords[0]):
                self.assertTrue(lawn.contains(at) or meadow.contains(at),
                                "off the orchard's ground")
                for other, there, r in trees[i + 1:]:
                    self.assertGreater(at.distance(there), radius + r + 0.5,
                                       f"in the {other}'s crown")
                self.assertGreater(at.distance(roof), radius + ROOM_M)
                self.assertGreater(at.distance(paths), radius)
                self.assertGreater(at.distance(self.park.lot.exterior), radius)

    def test_the_fruit_trees_keep_away_from_the_fire(self):
        """*"a safe distance from the firepit"*: ten metres from its edge to a
        grown crown, and the City's three from it to anything planted. The
        plum's crown came to four, half a metre off the circle's gravel."""
        from src.db.plants import get_all_plants, init_db
        init_db()
        wide = {p["common_name"]: p["mature_canopy_m"] or 0
                for p in get_all_plants()}
        (pit, fire), = self.park.things("fire_pit")
        edge = fire.buffer(pit["size_m"] / 2)
        for key, at, radius in self._fruit():
            self.assertGreater(at.distance(edge), radius + FRUIT_M, key)
        self.assertEqual([(name, at.coords[0]) for name, at in self.park.plants()
                          if at.distance(edge) < PIT_M + wide[name] / 2], [])

    def test_what_grows_under_the_fruit_trees_takes_their_shade(self):
        """Three of them stand in a meadow: nothing in it that must have sun
        stands under a grown crown, and nothing at a trunk."""
        from src.db.plants import get_all_plants, init_db
        init_db()
        sun = {p["common_name"]: p["sun_requirement"] for p in get_all_plants()}
        under = [(name, at, r - at.distance(there))
                 for name, at in self.park.plants()
                 for _key, there, r in self._fruit() if at.distance(there) < r]
        self.assertGreater(len(under), 60)
        self.assertEqual([(name, at.coords[0]) for name, at, deep in under
                          if deep > 0.05 and "shade" not in sun[name]], [])
        self.assertGreater(min(at.distance(there) for _n, at in self.park.plants()
                               for _k, there, _r in self._fruit()), 0.5)


class InTheApp(unittest.TestCase):
    """Built as the app builds it, and drawn as its 3D is given it."""

    @classmethod
    def setUpClass(cls):
        from src.db.plants import init_db
        init_db()
        cls.project, cls.missing = onboarding.build_example_project(
            example=onboarding.example_for(SECOND))

    def test_the_pergola_opens_at_both_its_sizes(self):
        sizes = [(f["properties"]["struct_def"]["size_m"],
                  f["properties"]["struct_def"]["width_m"])
                 for f in self.project["features"]
                 if f["properties"].get("struct_id") == "pergola"
                 or (f["properties"].get("struct_def") or {}).get("id") == "pergola"]
        self.assertEqual(sizes, [(4.0, 3.0)])

    def test_no_wild_tree_grows_into_the_fruit(self):
        """The first park's poplar grows 12 m wide in the middle of what is
        the orchard here, and a pin cherry stood where the plum was first put."""
        from src.db.plants import get_all_plants
        wide = {p["common_name"]: p["mature_canopy_m"]
                for p in get_all_plants() if p["plant_type"] == "tree"}
        park = Park(SECOND)
        fruit = [(p["label"], at, p["canopy_radius_m"])
                 for p, at in park.things("existing_tree")
                 if fruit_trees.to_plant(p)]
        self.assertEqual([(name, label) for name, at in park.plants()
                          if name in wide for label, there, r in fruit
                          if at.distance(there) < wide[name] / 2 + r], [])

    def test_its_gravel_is_drawn_soaked_into_and_paid_for(self):
        """The fire circle and the floor under the pergola, as the paths are.
        As flagstone they were drawn as slabs, their rain ran off them, and no
        price counted them."""
        from src import loose_ground
        from src.scene_contract import build_scene
        self.assertFalse([f for f in self.project["features"]
                          if yard_kinds.is_paved(f)])
        drawn = {row["kind"] for row in
                 build_scene(self.project, year=5)["surfaces"]}
        self.assertIn("gravel", drawn)
        self.assertFalse(drawn & set(yard_kinds.PAVED_SURFACES))
        ((surface, deep, m2, what),) = loose_ground.of(self.project).paths
        self.assertEqual((surface, deep, what),
                         ("gravel", 15.0, "path and patio"))
        paths = unary_union([g for _p, g in Park(SECOND).areas("path")])
        self.assertAlmostEqual(m2 - paths.area, 72 + 19, delta=2)

    def test_both_pieces_of_path_are_bridges_over_the_water(self):
        """*"The path of water that currently has 2 wooden path parts
        across"*: the 3D lays each over the swale as a footbridge."""
        from src.scene_contract import build_scene
        scene = build_scene(self.project, year=5)
        spans = [row for row in scene["surfaces"] if row.get("spans")]
        self.assertEqual([row["label"] for row in spans],
                         ["Footbridge over the swale"] * 2)


if __name__ == "__main__":
    unittest.main()

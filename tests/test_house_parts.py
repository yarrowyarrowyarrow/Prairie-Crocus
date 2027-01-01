"""
tests/test_house_parts.py — a building in its parts (V5.36, F579;
``docs/plans/V5.36-a-garage-a-porch-and-a-front-door.md``).

A scan keeps what is one storey high of a house on the building itself
(``src/low_roofs.py`` finds it), and ``src/house_parts.py`` alone reads that.
What is held here:

* a file's word is not taken for it: what is no number, or too much, is nothing;
* the outline is cut where the low part stands, on the lines the map shows, and
  a part that no longer fits its building is not one: a height typed by hand, an
  outline drawn anew and a part that was left behind all win over it;
* a house that is moved takes its garage along;
* the shade goes by each part's own height, on the map, in a plan and in 3D;
* the rest of a scene goes on reading one building.
"""

import copy
import json
import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src import house_parts as hp  # noqa: E402
from src import project as project_module  # noqa: E402
from src import shade  # noqa: E402
from src.geometry import in_ring, signed_area  # noqa: E402
from src.projection import Projector  # noqa: E402
from tests import _houses as made  # noqa: E402


def area(ring):
    return abs(signed_area([tuple(p[:2]) for p in ring]))


def parts_of(feature):
    """``(ring, parts)`` in the made-up houses' own metres."""
    def xy(lat, lng):
        return made.metres(lng, lat)
    ring = [xy(p[1], p[0]) for p in feature["geometry"]["coordinates"][0]]
    return ring, hp.in_metres(feature["properties"][hp.KEY], xy)


def cut(feature):
    ring, parts = parts_of(feature)
    return hp.apart(ring, parts, feature["properties"]["height_m"])


def box(ring):
    return tuple(round(f(p[k] for p in ring), 1)
                 for f, k in ((min, 0), (min, 1), (max, 0), (max, 1)))


class AFilesWordIsNotTaken(unittest.TestCase):
    """A design file is somebody else's JSON (V4.32)."""

    def good(self, **other):
        return dict(made.part(made.GARAGE, 4.5, 2.8, 1, 3), **other)

    def test_what_a_scan_wrote_comes_back_as_it_was(self):
        self.assertEqual(hp.clean([self.good()]), [self.good()])
        json.dumps(hp.clean([self.good()]))

    def test_what_is_no_part_is_nothing(self):
        for raw in (None, "roof", 7, {}, {"ring": []}, [None], ["x"], [[]],
                    [{}], [{"ring": "M0 0", "height_m": 4}]):
            with self.subTest(raw=raw):
                self.assertEqual(hp.clean(raw), [])
        ring = self.good()["ring"]
        for other in ({"ring": ring[:3]}, {"ring": ring + ring[:1]},
                      {"ring": [[math.nan, 53.0]] + ring[1:]},
                      {"ring": [["-113", "53"]] + ring[1:]},
                      {"ring": [[-113.5]] + ring[1:]},
                      {"ring": [[-113.5, 153.0]] + ring[1:]},
                      {"height_m": None}, {"height_m": "4.5"},
                      {"height_m": True}, {"height_m": math.inf},
                      {"height_m": 1e9}, {"height_m": -4}):
            with self.subTest(other=other):
                self.assertEqual(hp.clean([self.good(**other)]), [])

    def test_what_is_only_half_of_one_is_made_whole(self):
        """Its eave is as high as its roof at most, and somebody can stand under
        it; the sides its roof falls to are sides it has."""
        for eave, want in ((None, 4.5), ("low", 4.5), (9.0, 4.5), (0.2, 1.9)):
            self.assertEqual(hp.clean([self.good(eave_m=eave)])[0]["eave_m"],
                             want)
        for falls, want in ((None, []), ("1", []), ([1, 1, 3], [1, 3]),
                            ([7, -1, True, "2", 2.0, 0], [0])):
            self.assertEqual(hp.clean([self.good(falls=falls)])[0]["falls"],
                             want)

    def test_nothing_else_of_it_is_kept_and_no_more_than_a_few(self):
        got = hp.clean([self.good(name="<img src=x>", __proto__=3)] * 40)
        self.assertEqual(len(got), hp.MOST)
        self.assertEqual(set(got[0]), {"ring", "height_m", "eave_m", "falls"})

    def test_a_hostile_building_still_makes_a_scene(self):
        for raw in ("x", [1, 2], [{"ring": [[1e308, 1e308]] * 4,
                                   "height_m": 3}],
                    [self.good(ring=[[0, 0]] * 4)],
                    [self.good(ring=[[-113.5, 53.5]] * 4)]):
            house = made.building(made.FRONT, 7.9)
            house["properties"][hp.KEY] = raw
            with self.subTest(raw=str(raw)[:40]):
                scene = made.scene(made.yard(house))
                self.assertEqual(len(scene["buildings"]), 1)
                self.assertNotIn("part", scene["buildings"][0])
                self.assertEqual(len(shade.casters_from_project(
                    made.yard(house))), 1)


class TheOutlineIsCut(unittest.TestCase):

    def test_a_garage_and_a_porch_come_off_the_house(self):
        mains, lows = cut(made.front_garage())
        self.assertEqual([box(r) for r in mains], [(-6.0, -4.0, 6.0, 10.0)])
        self.assertEqual([box(p["ring"]) for p in lows],
                         [(-6.0, -10.0, 0.2, -4.0), (0.2, -6.0, 6.0, -4.0)])
        garage, porch = lows
        self.assertEqual((garage["height_m"], garage["eave_m"]), (4.5, 2.8))
        # Its two sides and its front look out, and the porch's two.
        self.assertEqual(set(garage["free"]), {"u0", "u1", "v0"})
        self.assertEqual(set(porch["free"]), {"u1", "v0"})
        self.assertEqual(set(garage["falls"]), {"u0", "u1"})
        self.assertEqual(porch["falls"], ("v0",))
        whole = sum(area(r) for r in mains) + sum(
            area(p["ring"]) for p in lows)
        self.assertAlmostEqual(whole, area(made.FRONT), delta=0.1)

    def test_whichever_way_it_stands_and_on_the_lines_of_the_map(self):
        for deg in (17, 45, 81, 133):
            with self.subTest(deg=deg):
                turn = lambda pts: made.turned(pts, deg)        # noqa: E731
                house = made.building(
                    turn(made.FRONT), 7.9,
                    made.part(turn(made.GARAGE), 4.5, 2.8, 1, 3),
                    made.part(turn(made.PORCH), 3.5, 2.7, 0))
                mains, lows = cut(house)
                self.assertEqual((len(mains), len(lows)), (1, 2))
                corners = {tuple(round(q, 2) for q in p)
                           for r in mains + [p["ring"] for p in lows]
                           for p in r}
                for p in turn(made.FRONT):
                    self.assertIn(True, [math.dist(p, q) < 0.02
                                         for q in corners], p)
                self.assertAlmostEqual(
                    sum(area(r) for r in mains) + sum(
                        area(p["ring"]) for p in lows),
                    area(made.FRONT), delta=0.3)

    def test_a_side_near_the_outline_is_the_outlines(self):
        """A survey's cells are 0.4 m: a part's sides come out that far off."""
        off = made.box(-5.7, -9.7, 0.0, -3.8)
        house = made.building(made.FRONT, 7.9, made.part(off, 4.5, 2.8, 1, 3))
        mains, lows = cut(house)
        self.assertEqual(box(lows[0]["ring"]), (-6.0, -10.0, 0.2, -3.8))
        # No hair of the house is left round it.
        self.assertEqual(len(mains), 1)
        self.assertEqual(len(mains[0]), 6)

    def test_a_sliver_of_the_house_beside_it_is_the_garages(self):
        """A step in a garage's front wall, narrower than anybody builds."""
        front = [(-6, -10), (-1.0, -10), (-1.0, -9), (0.2, -9), (0.2, -4),
                 (6, -4), (6, 10), (-6, 10)]
        house = made.building(front, 7.9, made.part(
            made.box(-6, -10, -1.0, -4), 4.5, 2.8, 1, 3))
        mains, lows = cut(house)
        self.assertEqual([box(r) for r in mains], [(-6.0, -4.0, 6.0, 10.0)])
        self.assertEqual(box(lows[0]["ring"]), (-6.0, -10.0, 0.2, -4.0))

    def test_what_it_gives_is_not_changed_by_whoever_asks_next(self):
        house = made.front_garage()
        first = copy.deepcopy(cut(house))
        made.scene(made.yard(house, made.STREET))
        self.assertEqual(cut(house), first)


class APartThatIsNoneAnyMore(unittest.TestCase):

    def test_a_height_typed_by_hand_wins(self):
        """"My house is 4 m tall": then no part of it is the lower one. Just
        under a metre is no storey either."""
        for height, left in ((7.9, 2), (5.6, 2), (5.4, 1), (4.0, 0)):
            house = made.front_garage()
            house["properties"]["height_m"] = height
            got = cut(house)
            self.assertEqual(len(got[1]) if got else 0, left, height)

    def test_one_left_behind_by_its_building_is_not_drawn(self):
        """Its outline was drawn anew somewhere else."""
        house = made.front_garage()
        moved = [[p[0] + 30, p[1]] for p in made.FRONT]
        house["geometry"]["coordinates"] = [made.ring(moved)]
        self.assertIsNone(cut(house))

    def test_one_in_the_middle_of_it_is_no_garage(self):
        house = made.building(made.box(-8, -8, 8, 8), 7.9, made.part(
            made.box(-3, -3, 3, 3), 4.5, 2.8, 1, 3))
        self.assertIsNone(cut(house))

    def test_one_that_stands_askew_is_not_read(self):
        house = made.building(made.FRONT, 7.9, made.part(
            made.turned(made.GARAGE, 20), 4.5, 2.8, 1, 3))
        self.assertIsNone(cut(house))

    def test_a_house_keeps_most_of_itself(self):
        house = made.building(made.box(-5, -5, 5, 5), 7.9, made.part(
            made.box(-5, -5, 5, 3.2), 4.5, 2.8, 0))
        self.assertIsNone(cut(house), "a garage with a closet on it")

    def test_nor_is_a_scrap_of_it_left_standing_beside_a_low_part(self):
        """A line on the map that the roofs do not follow: the low part runs
        across it, and what is past that is no house."""
        jut = [(-5, -6), (6, -6), (6, 6), (-5, 6), (-5, 0), (-9, 0), (-9, -5),
               (-5, -5)]
        for inner, stands in ((-7.2, False), (-9.0, True)):
            house = made.building(jut, 7.9, made.part(
                made.box(inner, -5, -5, 0), 4.5, 2.8, 0, 2))
            self.assertEqual(cut(house) is not None, stands, inner)

    def test_what_is_no_rectangle_with_its_wings_stays_whole(self):
        house = made.building([(0, 0), (9, 2), (4, 11)], 7.9, made.part(
            made.box(1, 1, 4, 4), 4.5, 2.8, 1, 3))
        self.assertIsNone(cut(house))


class AHouseIsOneThingToMove(unittest.TestCase):

    def edited(self, ring_of):
        project = made.yard(made.front_garage(shape_id="s1"))
        house = project["features"][1]
        before = house["geometry"]["coordinates"][0]
        points = [[lat, lng] for lng, lat in ring_of(before[:-1])]
        self.assertTrue(project_module.update_shape_geometry(
            project, "s1", points))
        return house

    def test_its_garage_goes_along(self):
        east, north = made.ll(5, -3)[0] - made.LNG, \
            made.ll(5, -3)[1] - made.LAT
        house = self.edited(lambda ring: [
            [lng + east, lat + north] for lng, lat in ring])
        mains, lows = cut(house)
        self.assertEqual(box(mains[0]), (-1.0, -7.0, 11.0, 7.0))
        self.assertEqual([box(p["ring"]) for p in lows],
                         [(-1.0, -13.0, 5.2, -7.0), (5.2, -9.0, 11.0, -7.0)])

    def test_one_corner_pulled_moves_no_garage(self):
        before = made.front_garage()["properties"][hp.KEY]
        pulled = made.ll(6, 12)
        house = self.edited(lambda ring: [
            pulled if i == 4 else p for i, p in enumerate(ring)])
        self.assertEqual(house["properties"][hp.KEY], before)
        # Nor does a corner less, or no move at all.
        house = self.edited(lambda ring: ring[:-1])
        self.assertEqual(house["properties"][hp.KEY], before)
        house = self.edited(lambda ring: ring)
        self.assertEqual(house["properties"][hp.KEY], before)


class ItCastsAsItStands(unittest.TestCase):

    def test_each_part_from_its_own_height(self):
        casters = shade.casters_from_project(made.yard(made.front_garage()))
        self.assertEqual([c["height_m"] for c in casters], [7.9, 4.5, 3.5])
        self.assertEqual({c["kind"] for c in casters}, {"building"})
        rings = [[made.metres(*p) for p in c["footprint"]] for c in casters]
        self.assertEqual([box(r) for r in rings], [
            (-6.0, -4.0, 6.0, 10.0), (-6.0, -10.0, 0.2, -4.0),
            (0.2, -6.0, 6.0, -4.0)])
        for c, ring in zip(casters, rings):
            self.assertTrue(in_ring(*made.metres(c["lng"], c["lat"]), ring))

    def test_a_house_with_none_casts_as_it_did(self):
        """A design saved before has no parts, and a scan that found none says
        so with an empty list: neither changes a number of its shade."""
        plain = made.front_garage()
        del plain["properties"][hp.KEY]
        empty = made.front_garage()
        empty["properties"][hp.KEY] = []
        a, b = (shade.casters_from_project(made.yard(h))
                for h in (plain, empty))
        self.assertEqual(a, b)
        self.assertEqual([c["height_m"] for c in a], [7.9])

    def test_a_front_yard_north_of_its_garage_has_more_sun(self):
        """The change a person sees, on the south side of a street: a garage as
        tall as the house shaded most of the yard before it."""
        turn = lambda pts: made.turned(pts, 180)               # noqa: E731
        low = made.building(turn(made.FRONT), 7.9, made.part(
            turn(made.GARAGE), 4.5, 2.8, 1, 3), made.part(
            turn(made.PORCH), 3.5, 2.7, 0))
        tall = copy.deepcopy(low)
        del tall["properties"][hp.KEY]
        (west, north), (east, south) = made.ll(-9, 18), made.ll(9, -18)
        elev = {"bbox": {"north": north, "south": south, "east": east,
                         "west": west},
                "rows": 36, "cols": 18, "grid": [[650.0] * 18] * 36}
        at = {}
        for name, house in (("low", low), ("tall", tall)):
            grid = shade.shade_grid(shade.casters_from_project(
                made.yard(house)), elev)
            # The eight metres between the garage and the street.
            at[name] = sum(sum(grid[r][8:16]) for r in range(8)) / 64
        self.assertLess(at["low"], at["tall"] - 0.05, at)

    def test_the_scene_casts_the_same(self):
        """What the map's shade, a plan's and the 3D go by is one reading."""
        project = made.yard(made.front_garage(), made.STREET)
        scene = made.scene(project)
        proj = Projector(scene["origin"]["lat"], scene["origin"]["lng"])
        drawn = {(b["height_m"], round(area(b["ring"])))
                 for b in scene["buildings"]}
        cast = {(c["height_m"], round(area(
            [proj.to_xy(p[1], p[0]) for p in c["footprint"]])))
            for c in shade.casters_from_project(project)}
        self.assertEqual(drawn, cast)


class SeenFromTheSide(unittest.TestCase):
    """*Over time* and the print draw the yard from the side."""

    @staticmethod
    def blocks(*houses):
        from src import growth_picture
        at = growth_picture._looking(180.0, Projector(made.LAT, made.LNG))
        return growth_picture._blocks(made.yard(*houses), at, [])

    def test_the_garage_and_the_porch_stand_before_the_house(self):
        house, garage, porch = self.blocks(made.front_garage())
        self.assertEqual([b.look for b in (house, garage, porch)],
                         ["building"] * 3)
        for got, like in ((house, (-6, 6, -4, 7.9)),
                          (garage, (-6, 0.2, -10, 4.5)),
                          (porch, (0.2, 6, -6, 3.5))):
            for a, b in zip((got.left, got.right, got.back, got.tall), like):
                self.assertAlmostEqual(a, b, delta=0.06)

    def test_a_house_with_none_is_one_block_as_it_was(self):
        (house,) = self.blocks(made.bungalow())
        self.assertAlmostEqual(house.tall, 4.6, 2)
        for a, b in zip((house.left, house.right, house.back), (-5.5, 5.5, -6)):
            self.assertAlmostEqual(a, b, delta=0.02)


class TheSceneGoesOnReadingOneBuilding(unittest.TestCase):

    def test_what_goes_by_where_it_is_does_not_change(self):
        """Whose house it is, the view from it, what the ground is: as they were
        for the same outline at one height."""
        low = made.front_garage()
        plain = copy.deepcopy(low)
        del plain["properties"][hp.KEY]
        a, b = (made.scene(made.yard(h, made.front_garage(-17.5), made.STREET))
                for h in (low, plain))
        for key in set(a) - {"buildings", "views"}:
            self.assertEqual(a[key], b[key], key)
        self.assertEqual(a["views"]["house"], b["views"]["house"])
        # From the street nobody steps back for a garage one storey high.
        self.assertGreaterEqual(a["views"]["street"]["eye"][1],
                                b["views"]["street"]["eye"][1])
        self.assertNotIn("up", a["views"]["street"])
        self.assertEqual(len(b["buildings"]), 1 + 3)
        self.assertEqual(len(a["buildings"]), 3 + 3)

    def test_every_part_says_whose_it_is(self):
        scene = made.scene(made.yard(
            made.front_garage(), made.front_garage(-17.5), made.STREET))
        mine, other = scene["buildings"][:3], scene["buildings"][3:]
        self.assertEqual({b["own"] for b in mine}, {True})
        self.assertEqual({b["own"] for b in other}, {False})
        self.assertEqual(len({json.dumps(b.get("paint")) for b in mine}), 1)
        for bodies in (mine, other):
            self.assertEqual([b.get("part") for b in bodies],
                             [None, "garage", "porch"])
            # They stand on one level, and each says whose.
            self.assertEqual(len({json.dumps(b["outline"])
                                  for b in bodies}), 1)
            self.assertAlmostEqual(area(bodies[0]["outline"]),
                                   area(made.FRONT), delta=0.2)
        json.dumps(scene)
        self.assertNotIn("_told", json.dumps(scene))


if __name__ == "__main__":
    unittest.main()

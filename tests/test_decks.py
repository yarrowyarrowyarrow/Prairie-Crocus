"""
tests/test_decks.py: a deck at the height a person gave it (V5.42, F344).

``src/decks.py`` says where its stairs go, which of its edges are open and where
the house has a door out to it; ``html/scene3d/02ya-deck.js`` how high its floor
is on the ground there, how many steps that makes and where it has a railing.
That it is put together whole, and walked upon, is ``tests/test_deck_drawn.py``'s.
"""

import json
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from src import decks, scene_parts, yard_kinds  # noqa: E402
from src.geometry import in_ring  # noqa: E402
from tests import _houses as made  # noqa: E402
from tests._support import (  # noqa: E402
    run_node, skip_without_node, viewer_function,
)

try:
    from shapely.geometry import Polygon
    _HAVE_SHAPELY = True
except ImportError:                                        # pragma: no cover
    _HAVE_SHAPELY = False

_CHUNKS = (pathlib.Path(__file__).resolve().parent.parent
           / "html" / "scene3d")

#: Along the back wall of the house (``made.bungalow``), which is at y = 6.
BACK = made.box(-4, 6, 2, 10)
HOUSE = made.bungalow(height_m=6.2)


def deck(points=BACK, cm=95, **props):
    return made.area("deck", points, deck_cm=cm, **props)


def plant(x, y):
    return {"type": "Feature",
            "geometry": {"type": "Point", "coordinates": made.ll(x, y)},
            "properties": {"element_type": "plant", "plant_id": 1,
                           "common_name": "Wild Bergamot"}}


def fence(*points):
    return {"type": "Feature",
            "geometry": {"type": "LineString",
                         "coordinates": [made.ll(*p) for p in points]},
            "properties": {"element_type": "hedgerow", "style": "fence",
                           "kind": "fence"}}


def rows(*features, house=HOUSE, **more) -> list:
    """The decks among a scene's surfaces, in the order they were drawn."""
    scene = made.scene(made.yard(*([house] if house else []), *features), **more)
    return [s for s in scene["surfaces"] if s["kind"] == "deck"]


def stairs(*features, **more):
    """Where the first deck's stairs are, ``(x, y, the way down)``."""
    got = rows(*features, **more)[0].get("stairs")
    if got is None:
        return None
    way = {(0, 1): "north", (0, -1): "south", (1, 0): "east",
           (-1, 0): "west"}[(round(got[2]), round(got[3]))]
    return got[0], got[1], way


class TheQuestion(unittest.TestCase):

    def test_one_question_by_its_steps(self):
        kind = yard_kinds.BY_KEY["deck"]
        option, = kind.options
        self.assertEqual((option.key, option.default), ("deck_cm", 17))
        highs = [cm for cm, _words in option.choices]
        self.assertEqual(highs, sorted(highs))
        for cm, words in option.choices:
            n = decks.steps(cm / 100)
            self.assertTrue(words.startswith(("One", "Two", "Three", "Four",
                                              "Five", "Six", "Seven")[n - 1]),
                            (words, n))

    def test_one_drawn_before_it_was_asked_is_what_it_was(self):
        old = deck()
        del old["properties"]["deck_cm"]
        self.assertFalse(decks.is_built(old))
        row, = rows(old)
        self.assertEqual(row, rows(deck(cm=17))[0])
        self.assertNotIn("level", row)
        self.assertNotIn("stairs", row)
        self.assertNotIn("open", row)

    def test_a_number_from_a_file_is_one_the_list_has(self):
        """A design file is anybody's."""
        for said, cm in ((None, 17), ("", 17), ("x", 17), (-5, 17), (0, 17),
                         (float("nan"), 17), (1e9, 135), (float("inf"), 135),
                         ("55", 55), (55.0, 55), ([1], 17), ({}, 17)):
            with self.subTest(said):
                self.assertEqual(decks.height_cm({"deck_cm": said}), cm)
        self.assertEqual(decks.height_cm(None), 17)
        row, = rows(deck(cm=1e9))
        self.assertEqual(row["lift_m"], 1.35)
        json.dumps(row, allow_nan=False)

    def test_what_it_is_called(self):
        from src.project import kind_words
        self.assertEqual(kind_words(deck(cm=17)), "Deck")
        self.assertEqual(kind_words(deck(cm=55)), "Deck, 55 cm up")

    def test_a_deck_over_a_swale_is_a_bridge_and_has_no_stairs(self):
        swale = {"type": "Feature", "geometry": {
            "type": "LineString", "coordinates": [
                made.ll(-8, 13), made.ll(8, 13)]},
            "properties": {"element_type": "hedgerow", "kind": "swale",
                           "style": "swale"}}
        row, = rows(deck(made.box(-0.6, 11.5, 0.6, 14.5)), swale)
        self.assertIn("spans", row)
        self.assertNotIn("level", row)
        self.assertNotIn("stairs", row)


class WhereItsStairsAre(unittest.TestCase):

    def test_out_to_the_garden_at_the_end_of_its_far_side(self):
        row, = rows(deck())
        x, y, nx, ny, wide = row["stairs"]
        self.assertEqual((x, y, nx, ny, wide), (1.4, 10.0, 0.0, 1.0, 1.2))
        # And its edges are open but for them, and but for the wall.
        self.assertEqual({tuple(e) for e in row["open"]}, {
            (2.0, 6.0, 2.0, 10.0), (0.8, 10.0, -4.0, 10.0),
            (-4.0, 10.0, -4.0, 6.0)})

    def test_to_what_was_drawn_to_meet_it(self):
        path = made.area("path", made.box(2.2, 7.5, 8, 8.7))
        x, y, way = stairs(deck(), path)
        self.assertEqual(way, "east")
        self.assertTrue(7.5 < y < 8.7, y)
        patio = made.area("patio", made.box(-3.5, 10, -0.5, 14))
        x, y, way = stairs(deck(), patio)
        self.assertEqual(way, "north")
        self.assertTrue(-3.5 < x < -0.5, x)
        # A path before a patio: who drew one drew where to walk.
        self.assertEqual(stairs(deck(), patio, path)[2], "east")

    def test_never_into_a_bed(self):
        before = made.area("bed", made.box(-4, 10, 2, 11.5))
        self.assertIn(stairs(deck(), before)[2], ("east", "west"))
        round_it = [before, made.area("bed", made.box(-6, 6, -4, 12)),
                    made.area("bed", made.box(2, 6, 4, 12))]
        row, = rows(deck(), *round_it)
        self.assertNotIn("stairs", row)
        self.assertEqual(len(row["open"]), 3, "its railing goes all round")

    def test_nor_on_to_a_plant_nor_through_a_fence(self):
        x, _y, way = stairs(deck(), plant(1.4, 10.6))
        self.assertEqual(way, "north")
        self.assertLess(x + 0.6, 1.4 - decks.PLANT_M + 0.01)
        self.assertNotEqual(stairs(deck(), fence((-9, 11), (9, 11)))[2],
                            "north")

    def test_a_plant_that_goes_in_later_keeps_them_off_from_the_first(self):
        """The stairs are where they are in every year of it."""
        late = plant(1.4, 10.6)
        late["properties"]["stage_year"] = 3
        project, where = made.yard(HOUSE, deck(), late), set()
        for year in (1, 2, 3, 5):
            scene = made.scene(project, year=year)
            self.assertEqual(scene["stage"]["waiting"], int(year < 3))
            where |= {tuple(s["stairs"]) for s in scene["surfaces"]
                      if s["kind"] == "deck"}
        self.assertEqual(where, {tuple(rows(deck(), plant(1.4, 10.6))[0][
            "stairs"])})

    def test_never_past_the_lot_line(self):
        edge = made.box(-4, 13, 2, 17.5)            # the lot ends at y = 18
        house = made.bungalow(y=1.0, height_m=6.2)
        self.assertIn(stairs(deck(edge), house=house)[2], ("east", "west"))

    def test_down_on_to_a_lower_one_and_not_into_one_as_high(self):
        lower = deck(made.box(-4, 10, 2, 13), 55)
        x, y, way = stairs(deck(cm=115), lower)
        self.assertEqual((y, way), (10.0, "north"))
        as_high = deck(made.box(-4, 10, 2, 13), 115)
        self.assertNotEqual(stairs(deck(cm=115), as_high)[2], "north")

    def test_one_by_itself_has_them_toward_the_house(self):
        self.assertEqual(stairs(deck(made.box(-3, 12, 1, 15), 55))[2], "south")

    def test_a_house_set_askew(self):
        house = made.building(made.turned(made.box(-5.5, -6, 5.5, 6), 12), 6.2)
        row, = rows(deck(made.turned(BACK, 12)), house=house)
        x, y, nx, ny, _wide = row["stairs"]
        (want_x, want_y), = made.turned([(1.4, 10.0)], 12)
        self.assertAlmostEqual(x, want_x, delta=0.06)
        self.assertAlmostEqual(y, want_y, delta=0.06)
        self.assertEqual(len(row["open"]), 3)

    def test_drawn_short_of_the_wall_it_is_built_up_to_it(self):
        """By hand over a picture from the air nobody meets a wall."""
        row, = rows(deck(made.box(-4, 6.4, 2, 10)))
        self.assertAlmostEqual(min(y for _x, y in row["ring"]), 6.0, delta=0.02)
        self.assertEqual(len(row["open"]), 3)
        # And one that stands off on purpose is left where it is.
        row, = rows(deck(made.box(-4, 7, 2, 10)))
        self.assertAlmostEqual(min(y for _x, y in row["ring"]), 7.0, delta=0.02)

    def test_with_no_outline_and_with_no_house(self):
        project = made.yard(HOUSE, deck())
        project["features"].pop(0)
        row = next(s for s in made.scene(project)["surfaces"]
                   if s["kind"] == "deck")
        # (Its metres are counted from another place then.)
        self.assertEqual(row["stairs"][:2], [max(
            x for x, _y in row["ring"]) - 0.6, max(y for _x, y in row["ring"])])
        row, = rows(deck(), house=None)
        self.assertIn("stairs", row)
        # Open all round but for them, and they are at a corner.
        self.assertEqual(len(row["open"]), 4)

    def test_a_shape_no_deck_has(self):
        for points in ([(0, 8), (0.05, 8), (0.05, 8.05)],
                       [(-3, 7), (3, 7), (-3, 7.01)],
                       [(-3, 7), (3, 10), (3, 7), (-3, 10)]):
            with self.subTest(points):
                rows(deck(points))


class TheDoorOutToIt(unittest.TestCase):

    @staticmethod
    def doors(*features, house=HOUSE) -> list:
        return [(d["kind"], tuple(d["at"][:2]), d["w"], d.get("deck", False))
                for b in made.scene(made.yard(house, *features, made.STREET))[
                    "buildings"] for d in b.get("doors", ())]

    def test_one_in_the_middle_of_the_wall_behind_it(self):
        self.assertIn(("garden", (-1.0, 6.0), 1.8, True), self.doors(deck()))

    def test_a_deck_of_one_step_changes_nothing(self):
        self.assertEqual(self.doors(deck(cm=17)), self.doors())

    def test_none_where_a_person_put_one(self):
        mine = made.door(-3, 6, 0)
        self.assertNotIn("garden", [d[0] for d in self.doors(deck(), mine)])
        # Nor in the other wall, where it goes round a corner of the house.
        round_it = deck([(2, 9), (2, 6), (5.5, 6), (5.5, 2), (8.5, 2), (8.5, 9)])
        self.assertIn("garden", [d[0] for d in self.doors(round_it)])
        self.assertNotIn("garden", [d[0] for d in self.doors(
            round_it, made.door(3, 6, 0))])
        # One farther along the wall is not on the deck.
        beside = made.door(4.5, 6, 0)
        self.assertIn("garden", [d[0] for d in self.doors(deck(), beside)])

    def test_a_narrow_deck_has_a_narrow_one(self):
        got = self.doors(deck(made.box(-3, 6, -1, 9), 55))
        self.assertIn(("garden", (-2.0, 6.0), 0.9, True), got)
        got = self.doors(deck(made.box(-3, 6, -2, 9), 55))
        self.assertNotIn("garden", [d[0] for d in got])

    def test_none_under_low_eaves(self):
        """A door up there would reach into the roof; a person can put one."""
        low = made.bungalow(height_m=4.6)
        eave = low["properties"]["height_m"]
        self.assertGreater(eave, 1.35)
        self.assertIn("garden", [d[0] for d in self.doors(
            deck(cm=55), house=low)])
        self.assertNotIn("garden", [d[0] for d in self.doors(
            deck(cm=135), house=made.bungalow(height_m=3.0))])

    def test_one_by_itself_has_none(self):
        self.assertNotIn("garden", [d[0] for d in self.doors(
            deck(made.box(-3, 12, 1, 15)))])

    def test_before_the_front_door_the_door_stands_on_it(self):
        front = self.doors()
        (kind, (x, _y), _w, on), = [d for d in front if d[0] == "front"]
        self.assertFalse(on)
        got = self.doors(deck(made.box(x - 2, -9, x + 2, -6), 55))
        self.assertEqual([(d[0], d[3]) for d in got], [("front", True)])

    def test_one_floor_lies_behind_one_wall(self):
        """Its windows go up with the floor that is in there, and a wall with a
        door down on the ground in it only where the deck is."""
        def up(*more):
            return [f for b in made.scene(made.yard(
                HOUSE, deck(made.box(-5.5, 6, 1, 9)), *more, made.STREET))[
                    "buildings"] for f in b.get("floors", ())]
        (x, y, nx, ny, which), = up()
        self.assertEqual((y, nx, ny), (6.0, 0.0, 1.0))
        (*_at, fewer), = up(made.door(4, 6, 0))
        self.assertLess(len(fewer), len(which))

    def test_the_view_from_the_house_is_at_its_edge(self):
        views = made.scene(made.yard(HOUSE, deck(), made.STREET, plant(0, 14),
                                     plant(-1, 15)))["views"]
        x, y = views["house"]["eye"][:2]
        self.assertTrue(in_ring(x, y, BACK), (x, y))
        self.assertAlmostEqual(y, 10 - decks.AT_RAIL_M, delta=0.2)


class WhatKeepsItsStairsClear(unittest.TestCase):

    def test_they_are_among_the_ways_of_a_yard(self):
        ways = scene_parts.doors_of(made.yard(HOUSE, deck(), made.STREET),
                                    "south")
        stairs_, = [w for w in ways if w["kind"] == "stairs"]
        x, y = made.metres(stairs_["lng"], stairs_["lat"])
        self.assertAlmostEqual(x, 1.4, delta=0.02)
        self.assertAlmostEqual(y, 10.0, delta=0.02)
        self.assertAlmostEqual(stairs_["run_m"], decks.run_m(0.95), places=2)
        self.assertNotIn("garden", [w["kind"] for w in ways])

    @unittest.skipUnless(_HAVE_SHAPELY, "shapely not installed")
    def test_the_beds_the_app_lays_leave_them_open(self):
        from src.bed_layout import Yard
        # One that reaches near the back of the lot, where the beds lie.
        long = made.box(-4, 6, 2, 14)
        way = Polygon(made.box(0.8, 14, 2.0, 14 + decks.run_m(0.95) + 1.0))

        def over(cm):
            yard = Yard.read(made.yard(HOUSE, deck(long, cm), made.STREET),
                             setting="back")
            return sum(Polygon([made.metres(*q) for q in yard.ring(b)])
                       .intersection(way).area for variant in range(4)
                       for b in yard.lay(0.5, variant).beds)
        self.assertGreater(over(17), 1.0, "no bed would lie there anyway")
        self.assertLess(over(95), 0.01)


@skip_without_node
class OnTheGroundThere(unittest.TestCase):
    """The viewer's sums, under Node: the ground is a plane there."""

    @classmethod
    def setUpClass(cls):
        text = (_CHUNKS / "02ya-deck.js").read_text(encoding="utf-8")
        doors = (_CHUNKS / "02qa-doors.js").read_text(encoding="utf-8")
        table = doors[doors.index("const DOORS = {"):]
        cls.js = "\n".join((
            table[:table.index("};") + 2],
            viewer_function("_drAt", "02qa-doors.js"),
            viewer_function("_inRing", "02d-kinds.js"),
            "const SURFACE_LOOK = { deck: { rank: 6 } }, _SITE_LIFT_M = 0.004;"
            "const SITE_RISES = [];"
            "const landHeightAt = (x, y, t) => (t ? t.a + t.b * x + t.c * y : 0),"
            " groundHeightAt = landHeightAt, siteRiseAt = () => 0;",
            text))

    def said(self, row, terrain=None):
        """Of a deck on a plane: how high it is, its steps, railings and what
        stops somebody at it."""
        return run_node(self.js + """
const s = %s, t = %s, top = _dkTop(s, t);
console.log(JSON.stringify({
  top, steps: deckSteps(s, t), rails: deckRails(s, t),
  walls: deckWalls({ surfaces: [s], terrain: t }),
  solids: deckSolids({ surfaces: [s], terrain: t }),
  snow: deckSnow({ surfaces: [s], terrain: t }).length,
}));
""" % (json.dumps(row), json.dumps(terrain)))

    def test_level_ground(self):
        for cm, _words in yard_kinds.DECK_CM[1:]:
            with self.subTest(cm):
                row, = rows(deck(cm=cm))
                got = self.said(row)
                self.assertAlmostEqual(got["top"], cm / 100 + 0.028, places=3)
                # Nobody steps higher than at a door, up to the first tread, from
                # each to the next, and on to the floor.
                at = [0] + [z for _a, _b, z in reversed(got["steps"])] + [
                    got["top"]]
                ups = [b - a for a, b in zip(at, at[1:])]
                self.assertLessEqual(max(ups), 0.225)
                self.assertLess(max(ups) - min(ups), 0.001, "of one height")
                # A railing where one could fall 60 cm, and nowhere under that.
                self.assertEqual(bool(got["rails"]), cm > 60)
                self.assertEqual(got["snow"], 1 + len(got["steps"]))

    def test_its_railing_goes_round_its_corners_and_leaves_its_stairs(self):
        row, = rows(deck())
        got = self.said(row)
        runs = sorted(got["rails"], key=len)
        self.assertEqual([len(r) for r in runs], [2, 3])
        (x0, y0), (x1, y1) = runs[0]                # from the wall to the stairs' side
        for run in got["rails"]:
            for x, y in run:
                self.assertTrue(in_ring(x, y, BACK), (x, y))
                self.assertFalse(0.8 < x < 2.0 - 0.1 and y > 9.5, (x, y))
        ends = [p for run in got["rails"] for p in (run[0], run[-1])]
        self.assertEqual(sum(abs(y - 6.045) < 0.01 for _x, y in ends), 2,
                         "at the wall on both sides")

    def test_on_a_slope_it_is_level(self):
        """It falls 30 cm a metre to the north: 1.2 m under this one."""
        row, = rows(deck(cm=35))
        fall = {"a": 1.8, "b": 0, "c": -0.3}
        got = self.said(row, fall)
        # Clear of the highest of the ground, and no lower than it was said.
        self.assertAlmostEqual(got["top"], 0.0 + 0.12 + 0.028, places=2)
        self.assertEqual([len(r) for r in got["rails"]].count(3), 1)
        foot = 1.8 - 0.3 * (10 + got["steps"][-1][1])
        self.assertLess(got["steps"][-1][2] - foot, 0.3)
        self.assertGreater(len(got["steps"]), 5)

    def test_no_step_higher_than_at_a_door(self):
        """Whatever the ground does before it: a step more, sooner than one
        that is too high."""
        row, = rows(deck(cm=75))
        counts = set()
        for fall in (-0.2, -0.13, -0.06, 0.01, 0.05, 0.09, 0.13, 0.17, 0.2):
            got = self.said(row, {"a": 10 * fall, "b": 0, "c": -fall})
            n = len(got["steps"])
            counts.add(n)
            foot = -fall * (n * 0.3 + 0.08)        # (where they end)
            at = [foot] + [z for _a, _b, z in reversed(got["steps"])] + [
                got["top"]]
            with self.subTest(fall):
                self.assertLess(n, 9)
                self.assertLessEqual(max(b - a for a, b in zip(at, at[1:])),
                                     0.221)
        self.assertGreater(len(counts), 4)

    def test_no_more_steps_than_it_has(self):
        row, = rows(deck(cm=135))
        cliff = {"a": 30.0, "b": 0, "c": -3.0}
        got = self.said(row, cliff)
        self.assertLessEqual(len(got["steps"]), 9)
        for v in [got["top"], *(z for *_r, z in got["steps"])]:
            self.assertIsNotNone(v)

    def test_what_stops_somebody_at_it(self):
        """A railing, a handrail, and an edge higher than one steps."""
        def stops(cm):
            row, = rows(deck(cm=cm))
            return self.said(row)["walls"]
        self.assertEqual(stops(35), [])
        low = stops(55)
        self.assertTrue(low and all(w["r"] < 0.03 for w in low))
        # (Two of a high one's are the handrails of its stairs.)
        high = stops(95)
        out = [w for w in high if min(w["seg"][1], w["seg"][3]) < -10.5]
        self.assertEqual(len(out), 2)
        xs = sorted(round(w["seg"][0], 2) for w in out)
        self.assertAlmostEqual(xs[1] - xs[0], 1.2 + 0.09, places=2)

    def test_what_an_animal_goes_round(self):
        row, = rows(deck())
        solid, = self.said(row)["solids"]
        self.assertAlmostEqual(solid["top"], 0.95 + 0.128, places=3)
        self.assertEqual(len(solid["ring"]), len(row["ring"]))


if __name__ == "__main__":
    unittest.main()

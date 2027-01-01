"""
tests/test_house_doors.py — where a garage's door and a front door are, by rule
(V5.36, F580; ``docs/plans/V5.36-a-garage-a-porch-and-a-front-door.md``).

The rule was tried over satellite pictures of eight real Edmonton blocks, where
the driveways can be seen. Each test here is a made-up house (``tests/_houses.py``,
no real home) of a shape the rule once got wrong there, through the app's own
``build_scene``. The street runs along the south.
"""

import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src import house_doors, scene_house, scene_parts, scene_roofs  # noqa: E402
from src.geometry import in_ring  # noqa: E402
from tests import _houses as made  # noqa: E402

S, W, N, E = 180, 270, 0, 90
LANE = made.road(-90, 24, 90, 24, "service")
WIDE_LOT = ((-16, -20), (16, -20), (16, 20), (-16, 20))


def mine(points, height_m, *parts, **props):
    return made.building(points, height_m, *parts, building="house", **props)


def doors(*features, **more):
    return made.doors(made.yard(*features, **more))


def kinds(found):
    return sorted(d[0] for d in found)


class ThereIsADoorOrNone(unittest.TestCase):

    def test_a_garage_before_the_house_and_a_porch_beside_it(self):
        garage, front = sorted(doors(mine(
            made.FRONT, 7.9, made.part(made.GARAGE, 4.5, 2.8, 1, 3),
            made.part(made.PORCH, 3.5, 2.7, 0)), made.STREET),
            key=lambda d: d[0] != "garage")
        self.assertEqual(garage[2:], (-10.0, S, "garage", True))
        self.assertAlmostEqual(garage[1], -2.9, delta=0.1)
        # The front door is in the house's own wall, under the porch.
        self.assertEqual(front[2:], (-4.0, S, None, True))
        self.assertTrue(0.2 < front[1] < 6.0)

    def test_nothing_where_nobody_said_where_the_street_is(self):
        """Never guessed: a door is not drawn on a side that may be the back."""
        self.assertEqual(doors(made.front_garage(), street=None), [])

    def test_the_side_that_was_told_is_enough(self):
        self.assertEqual(kinds(doors(made.front_garage())),
                         ["front", "garage"])

    def test_a_neighbours_house_has_them_too_by_the_road(self):
        found = doors(made.front_garage(), made.front_garage(-17.5),
                      made.STREET)
        self.assertEqual(kinds([d for d in found if not d[5]]),
                         ["front", "garage"])

    def test_what_is_no_house_has_none(self):
        for what, feature in (
                ("apartments", made.building(made.box(-14, -9, 14, 9), 12.0)),
                ("a tower", made.building(made.box(-7, -7, 7, 7), 15.0)),
                ("a shed", made.building(made.box(0, 0, 3, 3), 2.6,
                                         building="shed"))):
            with self.subTest(what=what):
                self.assertEqual(doors(feature, made.STREET, lot=WIDE_LOT), [])

    def test_a_yard_has_one_front_door(self):
        """A garage of 90 m² behind a house was given a front door of its own."""
        found = doors(made.bungalow(), made.garage(3, 13, 9, 10, 5.4),
                      made.STREET)
        self.assertEqual(kinds(found).count("front"), 1)
        self.assertLess(next(d for d in found if d[0] == "front")[2], 0)

    def test_no_plant_moves_a_door(self):
        """The same while the yard is planted, and in every year of it."""
        yard = made.yard(made.front_garage(), made.STREET)
        before = made.doors(yard)
        for i in range(12):
            lng, lat = made.ll(-5 + i, -11.0)
            yard["features"].append({
                "type": "Feature", "geometry": {"type": "Point",
                                                "coordinates": [lng, lat]},
                "properties": {"element_type": "plant", "plant_id": 1}})
        self.assertEqual(made.doors(yard), before)


class TheGaragesDoor(unittest.TestCase):

    def one(self, *features, **more):
        found = [d for d in doors(*features, **more) if d[0] == "garage"]
        self.assertTrue(found, "no garage door")
        return found[0]

    def test_in_a_wing_of_a_house_of_one_storey(self):
        wing = [(-6, -10), (0.5, -10), (0.5, -5), (6, -5), (6, 6), (-6, 6)]
        got = self.one(mine(wing, 4.6), made.STREET)
        self.assertEqual(got[2:5], (-10.0, S, None))

    def test_a_narrow_or_a_shallow_wing_is_a_bay(self):
        for wide, out in ((4.5, 5.0), (6.5, 1.5)):
            wing = [(-6, -5 - out), (-6 + wide, -5 - out), (-6 + wide, -5),
                    (6, -5), (6, 6), (-6, 6)]
            self.assertEqual(kinds(doors(mine(wing, 4.6), made.STREET)),
                             ["front"], (wide, out))

    def test_a_long_narrow_wing_is_driven_into_from_its_side(self):
        """All eight of the real ones were, off the court beside them."""
        wing = [(-8, -12), (-2, -12), (-2, -2), (8, -2), (8, 8), (-8, 8)]
        got = self.one(mine(wing, 5.0), made.STREET)
        self.assertEqual(got[3], E)
        self.assertAlmostEqual(got[1], -2.0, delta=0.05)
        self.assertTrue(-12 < got[2] < -4)

    def test_none_on_a_house_with_a_garage_of_its_own(self):
        wing = [(-6, -10), (0.5, -10), (0.5, -5), (6, -5), (6, 6), (-6, 6)]
        found = doors(mine(wing, 4.6), made.garage(4, 14), made.STREET, LANE)
        garage = [d for d in found if d[0] == "garage"]
        self.assertEqual(len(garage), 1)
        self.assertEqual(garage[0][2:4], (17.4, N))     # its own, to the lane

    def test_by_itself_to_the_lane_and_with_no_lane_to_the_street(self):
        house, street = mine(made.box(-5, -6, 5, 5), 4.6), made.STREET
        self.assertEqual(self.one(house, made.garage(4, 14), street,
                                  LANE)[3], N)
        # At the side of the house near the street.
        self.assertEqual(self.one(mine(made.box(-8, -6, 2, 5), 4.6),
                                  made.garage(7, -5), street,
                                  lot=WIDE_LOT)[3], S)
        # Where no road is on record the older neighbourhoods' way.
        self.assertEqual(self.one(house, made.garage(4, 14))[3], N)

    def test_a_shallow_low_part_with_a_lane_behind_is_a_porch(self):
        """Where the cars are behind, what stands before a small house 2.4 m
        deep is its porch; where no lane is, it is a garage's front."""
        house = mine([(-4, -8.4), (4, -8.4), (4, 4), (-4, 4)], 7.0, made.part(
            made.box(-4, -8.4, 4, -6), 3.4, 2.7, 0))
        self.assertEqual(kinds(doors(house, made.STREET, LANE)), ["front"])
        self.assertEqual(kinds(doors(house, made.STREET)), ["garage"])

    def test_on_a_corner_it_looks_on_the_street_it_is_on(self):
        """Toward the nearest street was wrong on corner lots."""
        points = [(-9, -8), (6, -8), (6, 8), (-3, 8), (-3, 1), (-9, 1)]
        got = self.one(mine(points, 7.9, made.part(
            made.box(-9, -8, -3, 1), 4.5, 2.8, 0, 2)), made.STREET,
            made.road(-24, -90, -24, 90))
        self.assertEqual(got[3:5], (W, "garage"))

    def test_two_doors_where_there_is_the_room(self):
        for wide, n in ((6.2, 1), (8.8, 2)):
            points = made.box(-6, -10, -6 + wide, -4)
            house = mine([(-6, -10), (-6 + wide, -10), (-6 + wide, -4),
                          (7, -4), (7, 10), (-6, 10)], 7.9,
                         made.part(points, 4.5, 2.8, 1, 3))
            self.assertEqual(kinds(doors(house, made.STREET)).count("garage"),
                             n, wide)

    def test_a_front_with_a_step_in_it_has_one_either_side(self):
        """Hung on the squared wall, the one behind the step was sunk in it."""
        house = mine([(-6, -10), (-2.6, -10), (-2.6, -10.6), (0.8, -10.6),
                      (0.8, -4), (6, -4), (6, 10), (-6, 10)], 7.9, made.part(
                          made.box(-6, -10.6, 0.8, -4), 4.5, 2.8, 1, 3))
        found = sorted(d[1:3] for d in doors(house, made.STREET)
                       if d[0] == "garage")
        self.assertEqual([y for _x, y in found], [-10.0, -10.6])
        self.assertTrue(found[0][0] < -2.6 < found[1][0])

    def test_clear_of_a_door_that_somebody_put_in_it(self):
        side = made.door(-5.2, -10, S, wide=0.9)
        got = self.one(made.front_garage(), side, made.STREET)
        self.assertGreater(got[1] - 4.9 / 2, -5.2 + 0.45)


class WhereADrivewayEnds(unittest.TestCase):
    """V5.37 (F581). A garage flush with the front of its house is no wing and
    no low part, so nothing said that it was there; the drive to it does."""

    def drive(self, x0, y0, x1, y1, surface="concrete"):
        return made.area("driveway", made.box(x0, y0, x1, y1), surface=surface)

    def found(self, *features, **more):
        """``[(kind, its middle, its width, the way it looks)]``."""
        scene = made.scene(made.yard(*features, **more))
        return sorted((d["kind"], round(d["at"][0], 1), round(d["at"][1], 1),
                       d["w"], round(math.degrees(math.atan2(
                           d["at"][2], d["at"][3]))) % 360)
                      for b in scene["buildings"] for d in b.get("doors", ()))

    def garages(self, *features, **more):
        return [d[1:] for d in self.found(*features, **more)
                if d[0] == "garage"]

    def setUp(self):
        self.house = mine(made.box(-6, -6, 6, 6), 6.2)

    def test_in_a_wall_that_says_nothing(self):
        self.assertEqual(kinds(self.found(self.house, made.STREET)), ["front"])
        front, garage = self.found(self.house, made.STREET,
                                   self.drive(-5.8, -18, -0.3, -6))
        self.assertEqual(garage, ("garage", -3.1, -6.0, 4.9, S))
        # And the house is gone into beside it, not through it.
        self.assertEqual(front[0], "front")
        self.assertGreater(front[1] - front[3] / 2, -3.1 + 4.9 / 2)

    def test_a_patio_there_decides_nothing(self):
        """What is called a patio is where people sit."""
        patio = made.area("patio", made.box(-5.8, -18, -0.3, -6))
        self.assertEqual(self.garages(self.house, patio, made.STREET), [])

    def test_as_many_cars_wide_as_the_drive(self):
        """Two cars' drive of 5.2 m had one car's door: a wall 0.3 m wider
        than the drive was a little short of two cars'."""
        for wide, widths in ((2.6, [2.5]), (3.7, [2.7]), (4.5, [4.9]),
                             (5.2, [4.9]), (8.8, [2.45, 4.9])):
            house = mine(made.box(-8.5, -6, 8.5, 6), 6.2)
            got = self.garages(house, self.drive(-6, -18, -6 + wide, -6),
                               made.STREET)
            with self.subTest(wide=wide):
                self.assertEqual(sorted(w for _x, _y, w, _f in got), widths)
                for x, _y, w, _facing in got:       # each opens on to it
                    self.assertGreater(x - w / 2, -6 - 0.6)
                    self.assertLess(x + w / 2, -6 + wide + 0.6)
        # And into a garage by itself, whose door by rule is to the lane.
        got = self.garages(mine(made.box(-6, -6, 1, 4), 4.6), made.garage(
            3.2, 13, 9.2, 6.4), self.drive(-1.2, 6, 7.6, 9.8), made.STREET,
            LANE)
        self.assertEqual(sorted(w for _x, _y, w, _f in got), [2.45, 4.9])

    def test_in_a_wall_with_just_the_room(self):
        garage = made.building(made.box(2.3, 10.6, 7.9, 17), 3.9,
                               building="garage")
        house = mine(made.box(-6, -6, 1.6, 6), 4.6)
        self.assertEqual(self.garages(house, garage, made.STREET, self.drive(
            2.4, -18, 7.8, 10.6)), [(5.1, 10.6, 4.9, S)])

    def test_past_the_house_to_the_garage_behind(self):
        """Into that, not into the house it goes by; and not to the lane, where
        a garage by itself has its door by rule."""
        garage = made.building(made.box(2.3, 10.6, 7.9, 17), 3.9,
                               building="garage")
        house = mine(made.box(-6, -6, 4.6, 6), 4.6)
        ((x, y, _w, facing),) = self.garages(house, garage, made.STREET, LANE)
        self.assertEqual((y, facing), (17.0, N))
        ((x, y, _w, facing),) = self.garages(
            house, garage, made.STREET, LANE, self.drive(5, -18, 7.8, 10.6))
        self.assertEqual((y, facing), (10.6, S))
        self.assertTrue(5 < x < 7.8)

    def test_into_its_side(self):
        garage = made.building(made.box(-8, 10, -1.6, 17), 3.9,
                               building="garage")
        self.assertEqual(self.garages(
            mine(made.box(-6, -6, 4.6, 6), 4.6), garage, made.STREET, LANE,
            self.drive(-1.6, 11, 9, 16))[0][0::3], (-1.6, E))

    def test_a_court_before_it_is_the_garages(self):
        """The cars turn between the house and a garage behind it: the court
        comes to the back wall of the one and to the doors of the other."""
        court = made.area("driveway", [
            (-1.6, 6.3), (4.4, 6.3), (4.4, 7.2), (9, 7.2), (9, 9.2),
            (4.4, 9.2), (4.4, 10.4), (-1.6, 10.4)])
        garage = made.building(made.box(-2, 10.6, 4.6, 17), 3.9,
                               building="garage")
        got = self.garages(mine(made.box(-6, -6, 4.6, 6), 4.6), garage, court,
                           made.STREET, LANE)
        self.assertEqual([d[1:] for d in got], [(10.6, 4.9, S)])

    def test_one_that_goes_along_a_wall_does_not_end_there(self):
        stepped = mine([(-6, -6), (6, -6), (6, -2), (4, -2), (4, 6), (-6, 6)],
                       6.2)
        for what, house, pad in (
                ("a pad beside it", self.house, (6.1, -5.5, 8.9, 0.5)),
                ("one that goes by", self.house, (6.1, -18, 8.9, 17)),
                ("and by a short wall", stepped, (6.1, -18, 8.9, 17))):
            with self.subTest(what=what):
                self.assertEqual(self.garages(
                    house, self.drive(*pad), made.STREET), [])

    def test_one_that_comes_to_the_rules_doors_moves_none(self):
        """The one that a scan offers, taken, made two doors into one on two of
        some hundred real houses, and moved others by a hand's breadth."""
        wide = mine([(-8, -10), (1, -10), (1, -4), (7, -4), (7, 8), (-8, 8)],
                    7.9, made.part(made.box(-8, -10, 1, -4), 4.5, 2.8, 1, 3))
        for house, drive in ((wide, self.drive(-7.6, -18, 0.6, -10)),
                             (made.front_garage(building="house"),
                              self.drive(-5.9, -18, 0.1, -10))):
            self.assertEqual(self.found(house, made.STREET, drive),
                             self.found(house, made.STREET))

    def test_the_planner_sees_what_the_picture_does(self):
        """It reads only what stands near the yard (``scene_parts.doors_of``)."""
        yard = [self.house, self.drive(-5.8, -18, -0.3, -6), made.STREET]
        block = [made.front_garage(x) for x in (-52.5, -35, -17.5, 17.5, 35)]
        alone, among = (scene_parts.doors_of(made.yard(*yard, *more))
                        for more in ((), block))
        self.assertEqual([d["kind"] for d in alone], ["garage", "front"])
        self.assertEqual(alone, among)


class TheFrontDoor(unittest.TestCase):

    def front(self, *features, **more):
        found = [d for d in doors(*features, **more) if d[0] == "front"]
        self.assertLessEqual(len(found), 1)
        return found[0] if found else None

    def test_a_door_that_somebody_placed_wins(self):
        for x, y in ((3, -4), (3, -6)):          # in the wall, or the porch's
            self.assertIsNone(self.front(made.front_garage(), made.STREET,
                                         made.door(x, y, S)))
        # One at the back is no front door.
        self.assertIsNotNone(self.front(made.front_garage(), made.STREET,
                                        made.door(3, 10, N)))

    def test_where_a_path_comes_to_the_house(self):
        house = made.bungalow()
        by_rule = self.front(house, made.STREET)
        path = made.area("path", made.box(3.2, -18, 4.4, -6.0))
        got = self.front(house, made.STREET, path)
        self.assertAlmostEqual(got[1], 3.8, delta=0.1)
        self.assertNotAlmostEqual(by_rule[1], 3.8, delta=1.0)
        # Or to the edge of the porch before it, where the step then is.
        porch = made.front_garage()
        walk = made.area("path", made.box(4, -18, 5.2, -6.0))
        self.assertAlmostEqual(self.front(porch, made.STREET, walk)[1], 4.6,
                               delta=0.1)
        # One that only runs along the wall comes to no door.
        along = made.area("path", made.box(-9, -7.2, 9, -6.0))
        self.assertEqual(self.front(house, made.STREET, along), by_rule)

    def test_never_behind_a_bed_or_a_pond(self):
        """Whoever plants the ground before a wall knows that nobody comes in
        there. It stays where it is until something lies right before it."""
        house = made.bungalow()
        x = self.front(house, made.STREET)[1]
        for kind in ("bed", "pond", "rain_garden", "mulch"):
            before = made.area(kind, made.box(x - 1.2, -8, x + 1.2, -6.05))
            got = self.front(house, made.STREET, before)
            self.assertGreater(abs(got[1] - x), 1.6, kind)
        for far in (made.area("bed", made.box(x - 1.2, -11, x + 1.2, -8)),
                    made.area("bed", made.box(x + 1, -8, x + 3, -6.05)),
                    made.area("patio", made.box(x - 2, -9, x + 2, -6))):
            self.assertEqual(self.front(house, made.STREET, far)[1], x)
        # With a bed along the whole of it there is no place for one.
        self.assertIsNone(self.front(house, made.STREET, made.area(
            "bed", made.box(-6, -8, 6, -6.05))))

    def test_in_an_entry_that_stands_out_of_the_front(self):
        points = [(-5.5, -6), (-1, -6), (-1, -7.2), (1.4, -7.2), (1.4, -6),
                  (5.5, -6), (5.5, 6), (-5.5, 6)]
        self.assertEqual(self.front(mine(points, 4.6), made.STREET)[1:4],
                         (0.2, -7.2, S))

    def test_beside_the_garage_and_not_across_the_house_from_it(self):
        points = [(-9, -10), (-2.5, -10), (-2.5, -5), (9, -5), (9, 6), (-9, 6)]
        got = self.front(mine(points, 4.6), made.STREET, lot=WIDE_LOT)
        self.assertEqual(got[2:4], (-5.0, S))
        self.assertLess(got[1], 0.0)

    def test_it_does_not_look_at_its_own_garage(self):
        """Two real ones looked at the back wall of their own, 3 m away."""
        # A garage low and broad before the house, a gap behind part of it.
        points = [(-7, -12), (3, -12), (3, -6), (-1, -6), (-1, -2), (7, -2),
                  (7, 8), (-7, 8)]
        got = self.front(mine(points, 7.9, made.part(
            made.box(-7, -12, 3, -6), 4.5, 2.8, 0, 2)), made.STREET,
            lot=WIDE_LOT)
        self.assertGreater(got[1], 3.0, "behind its own garage")

    def test_a_house_that_is_all_garage_before_has_none_in_sight(self):
        house = mine([(-4, -12), (4, -12), (4, 4), (-4, 4)], 7.9, made.part(
            made.box(-4, -12, 4, -6), 4.4, 2.8, 1, 3))
        self.assertIsNone(self.front(house, made.STREET))


class OnTheWallAsItIsDrawn(unittest.TestCase):
    """The rule reads a squared outline. On eight real blocks 165 of 704 doors
    were sunk in their own wall by it, or stood off it."""

    def check(self, yard):
        n = 0
        for bld in made.scene(yard)["buildings"]:
            for d in bld.get("doors", ()):
                n += 1
                x, y, nx, ny = d["at"]
                self.assertAlmostEqual(math.hypot(nx, ny), 1.0, delta=1e-3)
                # Both ends of it, and its middle, on one wall of its body.
                for k in (-0.5, 0.0, 0.5):
                    px, py = x - ny * k * d["w"], y + nx * k * d["w"]
                    off = min(house_doors._off_line(px, py, p, q)
                              for p, q in zip(bld["ring"], bld["ring"][1:]
                                              + bld["ring"][:1]))
                    self.assertLess(off, 0.03, (d, bld["ring"]))
                self.assertFalse(in_ring(x + nx * 0.1, y + ny * 0.1,
                                         bld["ring"]), "it opens inward")
        return n

    def test_however_the_house_stands(self):
        for deg in range(0, 180, 20):
            with self.subTest(deg=deg):
                turn = lambda pts: made.turned(pts, deg)        # noqa: E731
                (ax, ay), (bx, by) = turn([(-90, -27), (90, -27)])
                house = mine(turn(made.FRONT), 7.9, made.part(
                    turn(made.GARAGE), 4.5, 2.8, 1, 3), made.part(
                    turn(made.PORCH), 3.5, 2.7, 0))
                road = made.road(ax, ay, bx, by)
                self.assertEqual(self.check(made.yard(
                    house, road, lot=turn(made.LOT))), 2)

    def test_a_wall_that_somebody_drew_a_little_askew(self):
        points = [(-6, -10.0), (0.2, -10.35), (0.2, -4), (6, -4.2), (6, 10),
                  (-6, 10)]
        house = mine(points, 7.9, made.part(
            made.box(-6, -10.2, 0.2, -4), 4.5, 2.8, 1, 3))
        self.assertEqual(self.check(made.yard(house, made.STREET)), 2)


class WhatTheSceneSaysOfAHouse(unittest.TestCase):

    def setUp(self):
        self.yard = made.yard(made.front_garage(), made.STREET)
        self.main, self.garage, self.porch = made.scene(
            self.yard)["buildings"]

    def test_a_porch_has_posts_where_nothing_holds_its_roof(self):
        """Out at its corner and half way, none against the garage or the
        house; a beam along each side that is open; and a floor that one steps
        up to from the street, a hand under the door's sill."""
        posts = self.porch["posts"]
        self.assertEqual(len(posts), 2)
        for x, y in posts:
            self.assertTrue(in_ring(x, y, self.porch["ring"]))
            self.assertAlmostEqual(y, -6 + scene_parts.POST_IN_M, delta=0.01)
        self.assertAlmostEqual(max(x for x, _y in posts),
                               6 - scene_parts.POST_IN_M, delta=0.01)
        self.assertEqual(len(self.porch["beams"]), 2)
        front = self.main["doors"][0]
        self.assertTrue(front["porch"])
        self.assertAlmostEqual(self.porch["floor"],
                               front["sill"] - scene_parts.SILL_UP_M,
                               delta=0.011)
        x, y, nx, ny = self.porch["step"]
        self.assertEqual((y, nx, ny), (-6.0, 0.0, -1.0))
        self.assertAlmostEqual(x, front["at"][0], delta=0.01)
        self.assertNotIn("corners", self.porch)
        self.assertEqual(self.porch["windows"], [])

    def test_a_low_porch_still_has_a_door_one_can_walk_through(self):
        """Some are hardly over 2 m at their eaves: the sill comes down first,
        then the door."""
        for eave in (2.7, 2.3, 2.1):
            house = mine(made.FRONT, 7.9, made.part(
                made.GARAGE, 4.5, 2.8, 1, 3), made.part(
                made.PORCH, 3.3, eave, 0))
            main, _garage, porch = made.scene(made.yard(
                house, made.STREET))["buildings"]
            door = main["doors"][0]
            self.assertLessEqual(door["sill"] + door["h"],
                                 porch["eave_m"] if "eave_m" in porch
                                 else eave - scene_parts.OVER_DOOR_M + 0.011)
            self.assertGreaterEqual(door["sill"], scene_parts.LEAST_SILL_M)
            self.assertGreater(door["h"], 1.75)

    def test_a_porch_beside_a_garage_in_the_houses_own_wall(self):
        """The floor was taken from the garage's door, which has no sill, and no
        scene was made at all (a real house in Summerside)."""
        points = [(-6, -11), (0.5, -11), (0.5, -7.4), (6, -7.4), (6, 6),
                  (-6, 6)]
        house = mine(points, 5.4, made.part(
            made.box(0.5, -7.4, 6, -5), 3.4, 2.7, 0))
        found = made.scene(made.yard(house, made.STREET))["buildings"]
        self.assertEqual(sorted(d["kind"] for d in found[0]["doors"]),
                         ["front", "garage"])
        self.assertEqual(found[1]["part"], "porch")
        self.assertAlmostEqual(found[1]["floor"], scene_house.FLOOR_M
                               - scene_parts.SILL_UP_M, delta=0.011)

    def test_the_boards_at_its_corners(self):
        """Whole at the house's own corners, and under a porch, where it is
        seen; from the low roof up where a garage is built against it; none
        where a part meets the house."""
        corner = dict(zip((tuple(p) for p in self.main["ring"]),
                          self.main["corners"]))
        self.assertEqual(corner[6.0, 10.0], 0.0)
        self.assertEqual(corner[-6.0, 10.0], 0.0)
        self.assertTrue(2.5 < corner[-6.0, -4.0] < 4.5)     # over the garage's
        self.assertEqual(corner[6.0, -4.0], 0.0)            # under the porch's
        corner = dict(zip((tuple(p) for p in self.garage["ring"]),
                          self.garage["corners"]))
        self.assertEqual((corner[-6.0, -10.0], corner[0.2, -10.0]), (0.0, 0.0))
        self.assertEqual((corner[-6.0, -4.0], corner[0.2, -4.0]), (None, None))

    def test_the_inside_corner_between_the_garage_and_the_house(self):
        (x, y, ux, uy, vx, vy, high), = self.garage["nooks"]
        self.assertEqual((x, y), (0.2, -4.0))
        self.assertEqual({(ux + 0.0, uy), (vx, vy + 0.0)},
                         {(0.0, -1.0), (1.0, 0.0)})
        self.assertEqual(high, 2.8)

    def test_windows_keep_clear_of_what_stands_before_them(self):
        """Over the garage's roof, and none behind it, nor in a door."""
        front = [w for w in self.main["windows"] if w[1] < -3.9]
        self.assertTrue([w for w in front if w[0] < 0.2], "a blind storey")
        for w in front:
            if w[0] < 0.2:
                self.assertGreater(w[5], 2.8, w)
        door = self.main["doors"][0]
        for w in front:
            if w[5] < 2.2 and w[0] > 0.2:
                self.assertGreater(abs(w[0] - door["at"][0]),
                                   (w[4] + door["w"]) / 2, w)

    def test_two_low_roofs_meet_in_a_valley(self):
        """Between a garage's roof and the porch's in the corner beside it there
        was a hole, and then one stood through the other. One of the two is
        there at every place of them, and they meet at one height."""
        roofs = [self.garage["roof"], self.porch["roof"]]
        eaves = [2.8, 2.7]
        both = worst = 0
        for i in range(1, 60):
            for k in range(1, 30):
                x, y = -5.9 + 11.8 * i / 60, -5.9 + 1.8 * k / 30
                up = [None if h is None else h + e for h, e in zip(
                    (scene_roofs.height_at(r, x, y) for r in roofs), eaves)]
                self.assertTrue(any(u is not None for u in up), (x, y))
                if None not in up:
                    both += 1
                    worst = max(worst, abs(up[0] - up[1]))
        self.assertLess(both, 60, "one runs on under the other")
        self.assertLess(worst, 0.1)

    def test_whoever_leaves_the_way_open_knows_where_they_are(self):
        """``doors_of``, for the beds the app lays and the driveway."""
        from src.projection import Projector
        scene = made.scene(self.yard)
        proj = Projector(scene["origin"]["lat"], scene["origin"]["lng"])
        found = scene_parts.doors_of(made.yard(
            made.front_garage(), made.front_garage(-17.5), made.STREET))
        self.assertEqual(sorted(d["kind"] for d in found),
                         ["front", "garage"], "and the neighbours' not")
        for d in found:
            self.assertEqual(d["bearing"], S)
            x, y = proj.to_xy(d["lat"], d["lng"])
            want = [e["at"] for b in scene["buildings"]
                    for e in b.get("doors", ()) if e["kind"] == d["kind"]][0]
            self.assertAlmostEqual(x, want[0], delta=0.02)
            self.assertAlmostEqual(y, want[1], delta=0.02)
        # A plan is asked for with a side before the design has one.
        bare = made.yard(made.front_garage(), street=None)
        self.assertEqual(scene_parts.doors_of(bare), [])
        self.assertEqual(len(scene_parts.doors_of(bare, "south")), 2)
        self.assertEqual(bare["properties"]["site_config"], {})


class AHouseWithoutAnyOfIt(unittest.TestCase):

    def test_it_is_drawn_as_it_was(self):
        """No street and no low part: the one record it had, to the last
        number, and a roof on every one (one whose low parts are refused had
        been left without)."""
        scene = made.scene(made.yard(made.bungalow(), street=None))
        (bld,) = scene["buildings"]
        for key in ("part", "outline", "corners", "nooks", "doors", "_told"):
            self.assertNotIn(key, bld)
        self.assertTrue(bld["roof"]["form"])
        refused = made.building(made.box(-5, -6, 5, 6), 4.0, made.part(
            made.box(-5, -6, 1, -1), 3.6, 2.6, 1, 3))
        (bld,) = made.scene(made.yard(refused, street=None))["buildings"]
        self.assertTrue(bld["roof"]["form"])
        self.assertNotIn("part", bld)

    def test_what_a_design_comes_to_is_worked_out_once(self):
        """``build_scene`` runs at every step of a slider."""
        yard = made.yard(made.front_garage(), made.STREET)
        made.scene(yard)
        before = scene_parts._drawn.cache_info()
        made.scene(yard, year=5)
        after = scene_parts._drawn.cache_info()
        self.assertEqual((after.hits - before.hits,
                          after.misses - before.misses), (1, 0))


if __name__ == "__main__":
    unittest.main()

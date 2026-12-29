"""
tests/test_yard_wind.py — how much of the strong wind reaches a yard, in words
(V5.13, F504).

The Wind page taught the least of all the pages the use test of December 2026
walked. Between close houses its picture is one colour; and with real winds on it
half the yards were told of a light southerly, the commonest wind there by a few
days, and to plant a hedge across it, where every wind over 20 km/h came from the
north-west. Here yards of a known shape stand in winds from a known side, and the
sentences are held to them, the advice included: the hedge it names is put into
the design and read again.
"""

import math
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import temp_db  # noqa: E402

temp_db()

from src import wind, yard_wind as yw                            # noqa: E402
from src.projection import Projector                             # noqa: E402
from src.shadow_geometry import _HAVE_SHAPELY                    # noqa: E402

_HERE = Projector(53.5, -113.5)
#: A lot 16 m wide and 40 m deep in metres about its middle, the street on the
#: south, the house across nearly all of it.
_LOT = [(-8, -20), (8, -20), (8, 20), (-8, 20)]
_HOUSE = [(-7, -10), (7, -10), (7, 0), (-7, 0)]
_BEARING = {"north": 0.0, "east": 90.0, "south": 180.0, "west": 270.0}


def _ring(points):
    out = [list(reversed(_HERE.to_latlng(x, y))) for x, y in points]
    return out + [out[0]]


def _building(points, tall=6.0):
    return {"type": "Feature",
            "geometry": {"type": "Polygon", "coordinates": [_ring(points)]},
            "properties": {"element_type": "canopy_footprint",
                           "shape_type": "Building (OSM)",
                           "caster_kind": "building", "height_m": tall}}


def _hedge(a, b, tall=1.5):
    return {"type": "Feature",
            "geometry": {"type": "LineString", "coordinates": [
                list(reversed(_HERE.to_latlng(*p))) for p in (a, b)]},
            "properties": {"element_type": "hedgerow", "style": "windbreak",
                           "height_m": tall}}


def _yard(*more, lot=_LOT, house=_HOUSE, street="south"):
    features = list(more)
    if lot:
        features.append({"type": "Feature", "geometry": {
            "type": "Polygon", "coordinates": [_ring(lot)]},
            "properties": {"element_type": "property_boundary"}})
    if house:
        features.append(_building(house))
    return {"type": "FeatureCollection", "features": features,
            "properties": {"site_config": {"street_side": street}
                           if street else {}}}


def _open(project, winds):
    return {p["name"]: p["open"] for p in yw.read(project, winds)["parts"]}


def _from(deg):
    return [(deg, 1.0)]


@unittest.skipUnless(_HAVE_SHAPELY and yw._HAVE_NUMPY, "needs shapely and numpy")
class TheReading(unittest.TestCase):

    def test_a_house_keeps_the_wind_off_what_is_behind_it(self):
        north, south = _open(_yard(), _from(0.0)), _open(_yard(), _from(180.0))
        self.assertLess(north["front"], 0.3)          # what comes round its ends
        self.assertGreater(north["back"], 0.95)
        self.assertGreater(south["front"], 0.95)
        self.assertLess(south["back"], 0.65)          # 20 m deep, a 14 m house

    def test_each_wind_counts_for_as_much_as_it_blows(self):
        """One direction for all of them is brittle: a back yard was a tenth out
        of the wind from one point of the compass, and all of it from the
        next."""
        both = _open(_yard(), [(0.0, 0.7), (180.0, 0.3)])
        north, south = _open(_yard(), _from(0.0)), _open(_yard(), _from(180.0))
        for part in ("front", "back"):
            self.assertAlmostEqual(
                both[part], 0.7 * north[part] + 0.3 * south[part], delta=0.02)

    def test_the_houses_next_door_count(self):
        next_door = _building([(-24, -10), (-10, -10), (-10, 20), (-24, 20)])
        alone, beside = _yard(), _yard(next_door)
        west = _from(270.0)
        self.assertGreater(_open(alone, west)["back"], 0.95)
        self.assertLess(_open(beside, west)["back"], 0.15)
        self.assertFalse(yw.read(alone, west)["neighbours"])
        self.assertTrue(yw.read(beside, west)["neighbours"])

    def test_a_windy_end_is_told_of(self):
        """The house next door stands beside the near half of the back yard: the
        far half has the west wind to itself."""
        half = _building([(-24, -10), (-10, -10), (-10, 9), (-24, 9)])
        back = [p for p in yw.read(_yard(half), _from(270.0))["parts"]
                if p["name"] == "back"][0]
        self.assertEqual(back.get("end"), "north")
        self.assertNotIn("end", [p for p in yw.read(
            _yard(), _from(270.0))["parts"] if p["name"] == "back"][0])

    def test_with_nobody_knowing_the_street_it_is_one_yard(self):
        said = yw.read(_yard(street=None), _from(0.0))
        self.assertEqual([p["name"] for p in said["parts"]], ["yard"])

    def test_a_big_place_is_looked_at_in_as_many_places_as_a_small_one(self):
        from shapely.geometry import box
        for side, most in ((10.0, 110), (300.0, 700)):
            x, _y = yw._places(box(0, 0, side, side))
            self.assertLessEqual(len(x), most)
            self.assertGreater(len(x), 80)


@unittest.skipUnless(_HAVE_SHAPELY and yw._HAVE_NUMPY, "needs shapely and numpy")
class TheHedge(unittest.TestCase):

    def test_it_stands_where_the_wind_comes_in_and_never_at_the_house(self):
        seen = 0
        for street, faces in _BEARING.items():
            turn = math.radians(faces - 180.0)
            def at(p):
                return (p[0] * math.cos(turn) + p[1] * math.sin(turn),
                        p[1] * math.cos(turn) - p[0] * math.sin(turn))
            yard = _yard(lot=[at(p) for p in _LOT],
                         house=[at(p) for p in _HOUSE], street=street)
            for i in range(16):
                deg = i * 22.5
                hedge = yw.read(yard, _from(deg))["hedge"]
                if hedge is None:
                    continue
                seen += 1
                house = faces if hedge["part"] == "back" else faces + 180.0
                for side in hedge["sides"]:
                    off = abs((_BEARING[side] - deg + 180) % 360 - 180)
                    self.assertLess(off, 70.0, (street, deg, hedge))
                    self.assertNotEqual(_BEARING[side], house % 360.0,
                                        (street, deg, hedge))
        self.assertGreater(seen, 50)

    def test_the_one_it_advises_would_keep_off_much_of_it(self):
        """"would keep off much of it" is a promise: planted there, shoulder
        high, no more than half of what came in comes in."""
        yard = _yard()
        winds = [(292.5, 0.5), (315.0, 0.3), (337.5, 0.2)]
        said = yw.read(yard, winds)
        self.assertEqual(said["hedge"], {"part": "back",
                                         "sides": ["west", "north"]})
        was = _open(yard, winds)["back"]
        now = _open(_yard(_hedge((-7.5, 19.5), (7.5, 19.5)),
                          _hedge((-7.5, 1.0), (-7.5, 19.5))), winds)["back"]
        self.assertGreater(was, 0.8)
        self.assertLess(now, was / 2)

    def test_none_where_most_of_it_is_kept_off_already(self):
        close = [_building([(x, -20), (x + 14, -20), (x + 14, 20), (x, 20)])
                 for x in (-24, 10)]
        said = yw.read(_yard(*close), _from(270.0))
        self.assertIsNone(said["hedge"])
        self.assertEqual(yw.sentences(said)[-1],
                         "There is little for a hedge or a fence to add.")


class TheWords(unittest.TestCase):

    _ROSE = {"annual": {"prevailing_deg": 157.5, "prevailing_label": "SSE",
                        "mean_speed": 11.0, "matrix": [
                            [0, 0, 0, {13: 4.0, 14: 3.0, 7: 0.6}.get(i, 0.0), 0]
                            for i in range(16)]}}

    def _part(self, share, **more):
        return yw._part_words(dict({"name": "back", "open": share}, **more))

    def test_they_go_with_the_share(self):
        self.assertEqual([self._part(v) for v in (0.1, 0.3, 0.5, 0.7, 0.95)], [
            "Your back yard is sheltered from nearly all of it.",
            "Your back yard is sheltered from most of it.",
            "Your back yard is open to about half of it.",
            "Your back yard is open to most of it.",
            "Your back yard is open to nearly all of it."])
        self.assertEqual(self._part(0.3, end="west"), "Your back yard is "
                         "sheltered from most of it, but for its west end.")
        self.assertEqual(self._part(0.7, end="west"), "Your back yard is open "
                         "to most of it, its west end above all.")

    def test_front_and_back_alike_are_one_line(self):
        said = {"parts": [{"name": "front", "open": 0.05, "m2": 60.0},
                          {"name": "back", "open": 0.15, "m2": 90.0}],
                "hedge": None, "house": True, "neighbours": True}
        self.assertEqual(yw.sentences(said), [
            "Front and back, your yard is sheltered from nearly all of it.",
            "There is little for a hedge or a fence to add."])

    @unittest.skipUnless(_HAVE_SHAPELY and yw._HAVE_NUMPY, "needs shapely")
    def test_a_yard_is_told_of_the_strong_wind_and_not_the_common_one(self):
        said = yw.lines(_yard(), self._ROSE)
        self.assertEqual(said[0], "The strong wind here comes mostly from the "
                                  "west and north-west.")
        self.assertRegex(said[1], "^Your front yard is ")
        self.assertRegex(said[2], "^Your back yard is open to nearly all of it")
        self.assertEqual(said[3], "A hedge or a row of shrubs along your back "
                         "yard's west and north sides would keep off much of "
                         "it.")
        self.assertEqual(said[4:], [yw.NO_NEIGHBOURS])

    @unittest.skipUnless(_HAVE_SHAPELY and yw._HAVE_NUMPY, "needs shapely")
    def test_what_is_missing_is_said(self):
        self.assertEqual(yw.lines(_yard(), None), [])
        self.assertEqual(yw.lines(_yard(), {"annual": {}}), [])
        self.assertEqual(yw.lines(_yard(lot=None, house=None), self._ROSE)[1:],
                         [yw.NO_OUTLINE])
        # No hedge is advised for a house nobody has drawn.
        self.assertEqual(yw.lines(_yard(house=None), self._ROSE)[1:],
                         ["As drawn, your yard is open to nearly all of it.",
                          yw.NO_HOUSE])

    def test_without_the_geometry_it_says_only_where_the_wind_is_from(self):
        with mock.patch.object(yw, "_HAVE_SHAPELY", False):
            self.assertEqual(len(yw.lines(_yard(), self._ROSE)), 1)


if __name__ == "__main__":
    unittest.main()

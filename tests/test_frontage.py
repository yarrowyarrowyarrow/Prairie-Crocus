"""
tests/test_frontage.py — which edge faces the street (V2.58).

``cues_to_care`` needs to know which side the public sees, and until now the app
held no road data at all, so it reused the ``sidewalk`` camera's documented
south-edge assumption and said so. The author asked for the real thing.

Roads now come from the same Overpass source that already supplies trees and
buildings. Everything here is network-free — roads go in as data.
"""

import math
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

_TMP = tempfile.mkdtemp(prefix="permadesign_frontage_")
try:
    import src.db.plants as _plants_mod
    _plants_mod._DATA_DIR = _TMP
    _plants_mod._DB_PATH = os.path.join(_TMP, "t.db")
except Exception:  # pragma: no cover
    pass

from src import frontage as fr  # noqa: E402

#: A ~65 m square lot centred near (53.5005, -113.4995).
_RING = [[-113.500, 53.500], [-113.499, 53.500], [-113.499, 53.501],
         [-113.500, 53.501], [-113.500, 53.500]]


def _road(line, name="Test St", highway="residential"):
    return {"line": line, "name": name, "highway": highway}


def _project(roads=None):
    p = {"type": "FeatureCollection", "properties": {}, "features": [
        {"type": "Feature",
         "properties": {"element_type": "property_boundary"},
         "geometry": {"type": "Polygon", "coordinates": [_RING]}}]}
    if roads:
        fr.store_roads(p, roads)
    return p


class TestItFindsTheRightEdge(unittest.TestCase):
    """A street on each side, from a road line that runs well past the lot —
    which is the case that broke the first implementation."""

    _CASES = {
        "east":  [[-113.4988, 53.4990], [-113.4988, 53.5020]],
        "west":  [[-113.5002, 53.4990], [-113.5002, 53.5020]],
        "south": [[-113.5010, 53.5002], [-113.4980, 53.5002]],
        "north": [[-113.5010, 53.5008], [-113.4980, 53.5008]],
    }

    def test_each_direction(self):
        for side, line in self._CASES.items():
            with self.subTest(side=side):
                f = fr.frontage_from_roads(_RING, [_road(line)])
                self.assertTrue(f.measured, f"{side} road was not measured")
                self.assertEqual(f.side, side)

    def test_it_uses_the_closest_point_not_the_nearest_endpoint(self):
        """The bug the four-direction test caught: a road running north–south
        well past the lot has both endpoints diagonally away, so taking an
        endpoint reported a due-east street as 'south-east'. The frontage would
        have named the wrong edge on most real lots."""
        f = fr.frontage_from_roads(_RING, [_road(self._CASES["east"])])
        self.assertEqual(f.side, "east")
        self.assertAlmostEqual(f.bearing, 90.0, delta=5.0)

    def test_the_nearest_road_wins(self):
        far = _road([[-113.4900, 53.4990], [-113.4900, 53.5020]], name="Far")
        near = _road(self._CASES["south"], name="Near")
        f = fr.frontage_from_roads(_RING, [far, near])
        self.assertEqual(f.road_name, "Near")


class TestItAdmitsWhenItIsGuessing(unittest.TestCase):
    """A measurement that cannot say when it is a guess is worse than a guess
    that admits it."""

    def test_no_roads_falls_back_and_says_so(self):
        f = fr.frontage_from_roads(_RING, [])
        self.assertFalse(f.measured)
        self.assertEqual(f.side, "south")
        self.assertIn("assuming", f.note)

    def test_a_distant_road_is_not_this_property_s_frontage(self):
        far = _road([[-113.4900, 53.4990], [-113.4900, 53.5020]])
        self.assertFalse(fr.frontage_from_roads(_RING, [far]).measured)

    def test_no_boundary_falls_back(self):
        self.assertFalse(
            fr.frontage_from_roads([], [_road([[0, 0], [0, 1]])]).measured)

    def test_a_measured_note_names_the_road(self):
        f = fr.frontage_from_roads(
            _RING, [_road([[-113.4988, 53.4990], [-113.4988, 53.5020]],
                          name="Maple Street")])
        self.assertIn("Maple Street", f.note)
        self.assertIn("mapped road data", f.note)
        self.assertNotIn("assuming", f.note)


def _at(x, y, lat0=53.55, lng0=-113.45):
    """``[lng, lat]`` for a spot ``x`` east and ``y`` north of a middle, in m."""
    from src.projection import Projector
    lat, lng = Projector(lat0, lng0).to_latlng(x, y)
    return [lng, lat]


def _turned(points, deg):
    """The points turned ``deg`` clockwise, as a lot stands off the compass."""
    a = math.radians(deg)
    return [(x * math.cos(a) + y * math.sin(a), y * math.cos(a) - x * math.sin(a))
            for x, y in points]


def _lot(points, *roads, told="", buildings=()):
    """A design whose outline is ``points`` in metres, with ``(highway, line)``
    roads beside it."""
    ring = [_at(*p) for p in points]
    p = {"type": "FeatureCollection", "properties": {"site_config": {}},
         "features": [
             {"type": "Feature",
              "properties": {"element_type": "property_boundary"},
              "geometry": {"type": "Polygon",
                           "coordinates": [ring + ring[:1]]}}]}
    for b in buildings:
        walls = [_at(*q) for q in b]
        p["features"].append({
            "type": "Feature",
            "properties": {"element_type": "canopy_footprint",
                           "shape_type": "Building (OSM)",
                           "caster_kind": "building", "height_m": 5.0},
            "geometry": {"type": "Polygon",
                         "coordinates": [walls + walls[:1]]}})
    fr.store_roads(p, [_road([_at(*q) for q in line], name=highway,
                             highway=highway) for highway, line in roads])
    if told:
        p["properties"]["site_config"]["street_side"] = told
    return p


class TestTheLotHasSides(unittest.TestCase):
    """V5.13, F454. On all 18 of 18 laned lots drawn at random from Edmonton's,
    the lane was taken for the street: it is the nearer of the two."""

    #: A bungalow's lot, 15 by 38 m, its front to the west.
    LOT = [(-19, -7.5), (19, -7.5), (19, 7.5), (-19, 7.5)]
    STREET = ("residential", [(-31, -200), (-31, 200)])     # 12 m off its front
    LANE = ("service", [(22, -200), (22, 200)])             # 3 m off its back

    def test_the_lane_is_not_the_street(self):
        f = fr.frontage_for_project(_lot(self.LOT, self.LANE, self.STREET))
        self.assertEqual((f.side, f.road_name), ("west", "residential"))
        self.assertAlmostEqual(f.bearing, 270.0, delta=0.2)

    def test_a_lane_is_better_than_nothing(self):
        f = fr.frontage_for_project(_lot(self.LOT, self.LANE))
        self.assertTrue(f.measured)
        self.assertEqual(f.side, "east")

    def test_a_house_on_a_green_looks_over_it(self):
        """No street within 40 m of any side: the one across the green, before
        the lane behind."""
        across = ("residential", [(-73, -200), (-73, 200)])
        f = fr.frontage_for_project(_lot(self.LOT, self.LANE, across))
        self.assertEqual(f.side, "west")

    def test_of_two_streets_a_lot_is_entered_over_its_narrow_side(self):
        flank = ("residential", [(-200, -18), (200, -18)])
        f = fr.frontage_for_project(_lot(self.LOT, flank, self.STREET))
        self.assertEqual(f.side, "west")

    def test_a_cut_corner_is_nobody_s_front(self):
        """Where two streets meet the corner is cut off, and it is the nearest
        thing to both."""
        lot = [(-13, -7.5), (19, -7.5), (19, 7.5), (-19, 7.5), (-19, -1.5)]
        flank = ("residential", [(-200, -18), (200, -18)])
        p = _lot(lot, flank, self.STREET)
        self.assertEqual([s.cut for s in fr.sides_of(
            [(x, y) for x, y in lot])].count(True), 1)
        self.assertEqual(fr.frontage_for_project(p).side, "west")
        for word, way in (("west", 270.0), ("south", 180.0)):
            with self.subTest(word):
                told = fr.frontage_for_project(_lot(lot, told=word))
                self.assertAlmostEqual(told.bearing, way, delta=0.2)

    def test_it_faces_as_the_lot_stands(self):
        """The bearing was the way to a point on the road, and then a word of
        eight: every lot turned from the compass was drawn askew."""
        for deg in (5, 18, 27, 44):
            with self.subTest(deg):
                p = _lot(_turned(self.LOT, deg),
                         ("residential", _turned(self.STREET[1], deg)),
                         ("service", _turned(self.LANE[1], deg)))
                f = fr.frontage_for_project(p)
                self.assertAlmostEqual(f.bearing, 270.0 + deg, delta=0.2)

    def test_the_street_bends(self):
        """A front that follows a crescent is one side and not four."""
        bow = [(-19 - 2 * math.cos(math.radians(a)), 7.5 * math.sin(math.radians(a)))
               for a in (60, 30, 0, -30, -60)]
        lot = [(19, -7.5), (19, 7.5), *bow]
        self.assertEqual(len(fr.sides_of(lot)), 4)

    def test_an_answer_left_as_it_was_offered_keeps_the_street(self):
        """Plan My Yard fills in what the roads say. Pressing its button kept
        the word and threw the street away."""
        lot = _turned(self.LOT, -18)
        roads = [(h, _turned(line, -18)) for h, line in (self.LANE, self.STREET)]
        seen = fr.frontage_for_project(_lot(lot, *roads))
        kept = fr.frontage_for_project(_lot(lot, *roads, told=seen.side))
        self.assertTrue(kept.told and kept.measured)
        self.assertAlmostEqual(kept.bearing, seen.bearing, delta=0.01)
        self.assertEqual(kept.road_name, "residential")
        self.assertIn("as you said", kept.note)

    def test_a_word_means_the_side_nearest_to_it(self):
        """And not the longest: a flank of 38 m won over a front of 15 as soon
        as the lot stood turned."""
        lot = _turned(self.LOT, -18)                     # its front faces 252
        for word in ("west", "south-west"):
            with self.subTest(word):
                f = fr.frontage_for_project(_lot(lot, told=word))
                self.assertAlmostEqual(f.bearing, 252.0, delta=0.2)
                self.assertEqual(f.side, word)
                self.assertFalse(f.measured)

    def test_the_person_wins(self):
        p = _lot(self.LOT, self.LANE, self.STREET, told="south")
        f = fr.frontage_for_project(p)
        self.assertEqual(f.side, "south")
        self.assertFalse(f.measured, "no street runs past that side")
        flank = ("residential", [(-200, -18), (200, -18)])
        f = fr.frontage_for_project(
            _lot(self.LOT, self.STREET, flank, told="south"))
        self.assertTrue(f.measured and f.told)
        self.assertAlmostEqual(f.bearing, 180.0, delta=0.2)

    def test_a_corner_to_the_street_keeps_the_word(self):
        f = fr.frontage_for_project(
            _lot([(0, -20), (12, 10), (-12, 10)], told="south"))
        self.assertAlmostEqual(f.bearing, 180.0, delta=0.2)

    def test_nothing_is_read_from_no_lot(self):
        for ring in ([], [(0, 0)], [(0, 0), (1, 1)], [(0, 0)] * 5,
                     [(0, 0), (1, 0), (2, 0)]):
            with self.subTest(ring):
                fr.sides_of(ring)
                self.assertEqual(fr.side_toward(ring, 200.0), 200.0)


class TestTheYardsOwnRoofs(unittest.TestCase):
    """What the Water page starts from (V5.13, F459)."""

    LOT = [(-8, -20), (8, -20), (8, 20), (-8, 20)]
    HOUSE = [(-6, -10), (6, -10), (6, 0), (-6, 0)]
    GARAGE = [(-7, 12), (-1, 12), (-1, 18), (-7, 18)]
    NEXT_DOOR = [(12, -12), (28, -12), (28, 6), (12, 6)]

    def test_the_neighbours_shed_nothing_on_it(self):
        p = _lot(self.LOT, buildings=(self.NEXT_DOOR, self.GARAGE, self.HOUSE))
        self.assertEqual([round(m2) for m2 in fr.roofs_in(p)], [120, 36])

    def test_a_yard_with_no_building_of_its_own(self):
        self.assertEqual(fr.roofs_in(_lot(self.LOT)), [])
        self.assertEqual(
            fr.roofs_in(_lot(self.LOT, buildings=(self.NEXT_DOOR,))), [])
        self.assertEqual(fr.roofs_in(None), [])

    def test_with_no_outline_nobody_says_whose_they_are(self):
        def without(*buildings):
            p = _lot(self.LOT, buildings=buildings)
            p["features"] = p["features"][1:]
            return [round(m2) for m2 in fr.roofs_in(p)]
        self.assertEqual(without(self.HOUSE), [120])
        self.assertEqual(without(self.HOUSE, self.NEXT_DOOR), [])


class TestEveryoneIsGivenTheSameAnswer(unittest.TestCase):
    """The street's side is read by the plan, the neat edge, the front and the
    back of the yard, the water run, the 3D street and its first view."""

    def setUp(self):
        sides = TestTheLotHasSides
        self.lot = _turned(sides.LOT, -18)                    # faces 252
        self.roads = [(h, _turned(line, -18))
                      for h, line in (sides.LANE, sides.STREET)]
        self.house = _turned([(-4, -5), (8, -5), (8, 5), (-4, 5)], -18)

    def _all(self, project):
        from src import bed_composition, runoff_flow, scene_views
        said = project["properties"]["site_config"].get("street_side", "")
        return {
            "frontage": fr.frontage_for_project(project).bearing,
            "the bed composer": bed_composition.street_bearing_for(
                "front", said, project["properties"]["site_config"],
                {"features": project["features"]}),
            "the water": runoff_flow.street_bearing(project),
            "the 3D view": scene_views.street_bearing(project)[0]}

    def test_told_in_any_of_the_eight_words(self):
        """The composer knew four of them, and looked for a street told to the
        south-west in the roads, lane and all."""
        for told in ("", "west", "south-west"):
            for who, way in self._all(
                    _lot(self.lot, *self.roads, told=told)).items():
                with self.subTest(who, told=told):
                    self.assertAlmostEqual(way, 252.0, delta=0.3)

    def test_the_neat_edge_runs_along_the_whole_front(self):
        """Along the word itself, the metre was a wedge in one corner."""
        from src import street_band
        ring = [_at(*p) for p in self.lot]
        band = street_band.Band([(la, ln) for ln, la in ring], "south-west")
        self.assertAlmostEqual(band.poly.area, 15.0, delta=0.2)
        self.assertGreater(len(band.seats()), 30)

    def test_front_and_back_are_about_this_house(self):
        """After a scan the largest building in a design is a neighbour's as
        often as not. The owner's own front bed read as a back yard."""
        from src import yard_overview
        big = _turned([(-12, 14), (12, 14), (12, 34), (-12, 34)], -18)
        for walls in ((self.house,), (self.house, big), (big, self.house)):
            with self.subTest(len(walls)):
                parts = yard_overview.yard_parts(
                    _lot(self.lot, *self.roads, buildings=walls))
                self.assertLess(parts["back"], parts["front"])
                self.assertAlmostEqual(parts["front"] + parts["back"],
                                       570 - 120, delta=2)

    def test_the_house_beside_a_back_yard(self):
        """A back yard outlined up to its house: the house beside it, and not
        the larger one next door."""
        lot = [(0, 0), (15, 0), (15, 12), (0, 12)]
        mine = [(2, -11), (13, -11), (13, 0), (2, 0)]
        next_door = [(18, -14), (34, -14), (34, 2), (18, 2)]
        self.assertEqual(fr.house_of(lot, [next_door, mine]), mine)
        self.assertEqual(fr.house_of([], [next_door, mine]), next_door)
        self.assertIsNone(fr.house_of(lot, []))


class TestStorage(unittest.TestCase):
    def test_roads_round_trip_through_the_project(self):
        p = _project([_road([[-113.4988, 53.4990], [-113.4988, 53.5020]])])
        self.assertEqual(len(fr.roads_in_project(p)), 1)
        self.assertTrue(fr.frontage_for_project(p).measured)

    def test_re_storing_replaces_rather_than_accumulates(self):
        """Move the pin, re-fetch — the old street must not linger."""
        p = _project([_road([[-113.4988, 53.4990], [-113.4988, 53.5020]])])
        fr.store_roads(p, [_road([[-113.5002, 53.4990], [-113.5002, 53.5020]])])
        self.assertEqual(len(fr.roads_in_project(p)), 1)
        self.assertEqual(fr.frontage_for_project(p).side, "west")

    def test_storing_roads_leaves_other_features_alone(self):
        p = _project([_road([[-113.4988, 53.4990], [-113.4988, 53.5020]])])
        kinds = [(f.get("properties") or {}).get("element_type")
                 for f in p["features"]]
        self.assertIn("property_boundary", kinds)


class TestTheOsmSide(unittest.TestCase):
    def test_the_parser_reads_an_open_two_node_way(self):
        """_ring_lnglat demands three vertices and closes the ring — both wrong
        for a street. A two-node way is a real road segment."""
        from src.osm_features import parse_elements
        data = {"elements": [{
            "type": "way",
            "tags": {"highway": "residential", "name": "Maple St"},
            "geometry": [{"lat": 53.499, "lon": -113.4988},
                         {"lat": 53.502, "lon": -113.4988}]}]}
        roads = [f for f in parse_elements(data) if f["kind"] == "road"]
        self.assertEqual(len(roads), 1)
        self.assertEqual(len(roads[0]["line"]), 2)
        self.assertNotEqual(roads[0]["line"][0], roads[0]["line"][-1],
                            "the road line was closed like a ring")

    def test_footpaths_are_not_streets(self):
        """The question is which edge the public sees from the road; a back-lane
        cycle path is not that."""
        from src.osm_features import parse_elements
        data = {"elements": [{
            "type": "way", "tags": {"highway": "footway"},
            "geometry": [{"lat": 53.499, "lon": -113.4988},
                         {"lat": 53.502, "lon": -113.4988}]}]}
        self.assertEqual(
            [f for f in parse_elements(data) if f["kind"] == "road"], [])

    def test_roads_do_not_inflate_the_import_count(self):
        """A road is useful precisely because it is outside the property.
        Counting it as an imported feature would pad 'found 12 buildings' with
        things the user never asked to place."""
        from src.osm_features import import_osm_result
        p = _project()
        out = import_osm_result(
            {"buildings": [], "trees": [],
             "roads": [_road([[-113.4988, 53.4990], [-113.4988, 53.5020]])]},
            p, boundary=None)
        self.assertEqual(out["added"], 0)
        self.assertEqual(len(fr.roads_in_project(p)), 1)

    def test_a_failed_fetch_still_reports_failure(self):
        from src.osm_features import import_osm_result
        out = import_osm_result(None, _project())
        self.assertEqual(out["added"], 0)
        self.assertIn("didn't answer", out["message"])


class TestCuesToCareUsesIt(unittest.TestCase):
    def test_the_line_reports_a_measurement_when_there_is_one(self):
        from src import cues_to_care as cc
        p = _project([_road([[-113.4988, 53.4990], [-113.4988, 53.5020]],
                            name="Maple Street")])
        line = [c for c in cc.assess(p, get_plant=lambda _i: {})
                if c.key == cc.MOWN_EDGE][0].line
        self.assertIn("east edge", line)
        self.assertIn("Maple Street", line)
        self.assertNotIn("assuming", line)

    def test_it_still_says_assuming_with_no_road_data(self):
        from src import cues_to_care as cc
        line = [c for c in cc.assess(_project(), get_plant=lambda _i: {})
                if c.key == cc.MOWN_EDGE][0].line
        self.assertIn("assuming", line)

    def test_only_the_mown_edge_mentions_the_frontage(self):
        """Unchanged from V2.56: a wrong frontage still costs one line."""
        from src import cues_to_care as cc
        p = _project([_road([[-113.4988, 53.4990], [-113.4988, 53.5020]])])
        for cue in cc.assess(p, get_plant=lambda _i: {}):
            if cue.key == cc.MOWN_EDGE:
                continue
            with self.subTest(cue=cue.key):
                self.assertNotIn("edge, from mapped", cue.line or "")


if __name__ == "__main__":
    unittest.main()

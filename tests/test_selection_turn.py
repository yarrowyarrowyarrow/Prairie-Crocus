"""
tests/test_selection_turn.py — what was placed together picked together, and
a selection turned as a whole (V4.37, F376).

The owner, 19 December 2026: "The ability to select and rotate/move as a
whole the beds (or other elements) that were placed together or selected
together." Moving is V3.85's (``tests/test_move_selection.py``). These hold,
in Python, what one turn writes into the design (every kind, an object's
bearing with it, the plants through the store, twenty-four turns back where
they began) and which things the map is told were placed together; that the
map's arithmetic is Python's, under node; and in the real map page in headless
Chromium (``html/turn_probe.html``), that the badge offers the rest of a row,
that its ↻ and the R key turn everything picked about one middle and tell
Python once, and that one thing picked leaves R to the object under the
pointer.
"""

import json
import math
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import run_node, skip_without_node  # noqa: E402
from src import selection_turn as st  # noqa: E402
from src.project_store import ProjectStore  # noqa: E402

_ROOT = Path(__file__).resolve().parent.parent
_LAT, _LNG = 53.5461, -113.4938
_KX = 111320.0 * math.cos(math.radians(_LAT))


def _at(east, north):
    return _LAT + north / 111320.0, _LNG + east / _KX


def _metres(lat, lng):
    return (lng - _LNG) * _KX, (lat - _LAT) * 111320.0


def _point(props, east, north):
    lat, lng = _at(east, north)
    return {"type": "Feature", "properties": props,
            "geometry": {"type": "Point", "coordinates": [lng, lat]}}


def _bed(shape_id, east, north, group=""):
    ring = []
    for de, dn in ((-1, -0.5), (1, -0.5), (1, 0.5), (-1, 0.5), (-1, -0.5)):
        lat, lng = _at(east + de, north + dn)
        ring.append([lng, lat])
    props = {"element_type": "custom_shape", "shape_id": shape_id,
             "kind": "bed"}
    if group:
        props["placement_group_id"] = group
    return {"type": "Feature", "properties": props,
            "geometry": {"type": "Polygon", "coordinates": [ring]}}


def _design():
    return {"type": "FeatureCollection", "properties": {}, "features": [
        _point({"element_type": "plant", "plant_id": 7, "common_name": "Aster",
                "feature_id": "p1"}, 4.0, 0.0),
        _point({"element_type": "structure", "struct_id": "bench",
                "name": "Bench", "bearing_deg": 30.0,
                "placement_group_id": "g-benches"}, 0.0, 6.0),
        _point({"element_type": "structure", "struct_id": "bench",
                "name": "Bench", "placement_group_id": "g-benches"}, 3.0, 6.0),
        _bed("bed1", -4.0, 0.0, "g-beds"),
        _bed("bed2", 0.0, 0.0, "g-beds"),
        _bed("alone", 0.0, -6.0, "g-one"),
        {"type": "Feature", "geometry": {
            "type": "LineString",
            "coordinates": [list(reversed(_at(-5.0, 3.0))),
                            list(reversed(_at(5.0, 3.0)))]},
         "properties": {"element_type": "hedgerow", "hedge_id": "fence1"}},
        _point({"element_type": "annotation", "annotation_id": "n1",
                "text": "Wet here"}, 2.0, -3.0),
    ]}


def _payload(project, degrees=90.0):
    plant = project["features"][0]["geometry"]["coordinates"]
    new = st.turned(plant[1], plant[0], degrees, _LAT, _LNG)
    bench = project["features"][1]["geometry"]["coordinates"]
    return {"dlat": 0, "dlng": 0,
            "turn": {"deg": degrees, "lat": _LAT, "lng": _LNG},
            "plants": {"originals": [{"markerId": "a", "plantId": 7,
                                      "lat": plant[1], "lng": plant[0]}],
                       "moved": [{"markerId": "a", "plantId": 7,
                                  "lat": new[0], "lng": new[1]}]},
            "structures": [["bench", bench[1], bench[0]]],
            "shapes": ["bed1", "bed2"], "lines": ["fence1"],
            "measurements": [], "notes": ["n1"]}


class OneTurnInTheDesign(unittest.TestCase):

    def setUp(self):
        self.project = _design()
        self.store = ProjectStore(self.project)

    def _where(self, i):
        c = self.project["features"][i]["geometry"]["coordinates"]
        return _metres(c[1], c[0])

    def test_a_quarter_turn_clockwise_puts_east_to_the_south(self):
        n = st.apply_turn(self.project, self.store, _payload(self.project))
        self.assertEqual(n, 6)          # plant, bench, two beds, fence, note
        e, nn = self._where(0)          # the plant stood 4 m east
        self.assertAlmostEqual(e, 0.0, places=6)
        self.assertAlmostEqual(nn, -4.0, places=6)
        e, nn = self._where(1)          # the bench stood 6 m north
        self.assertAlmostEqual(e, 6.0, places=6)
        self.assertAlmostEqual(nn, 0.0, places=6)

    def test_an_object_faces_the_way_it_did_turned(self):
        st.apply_turn(self.project, self.store, _payload(self.project, 15.0))
        self.assertEqual(
            self.project["features"][1]["properties"]["bearing_deg"], 45.0)
        st.apply_turn(self.project, self.store, _payload(self.project, -60.0))
        self.assertEqual(
            self.project["features"][1]["properties"]["bearing_deg"], 345.0)

    def test_what_was_not_named_stays(self):
        before = [json.dumps(self.project["features"][i]) for i in (2, 5)]
        st.apply_turn(self.project, self.store, _payload(self.project))
        self.assertEqual(
            [json.dumps(self.project["features"][i]) for i in (2, 5)], before)

    def test_a_bed_keeps_its_size(self):
        """Its sides, measured about the turn's own middle: 2 m by 1 m before
        and after, and its corners still square. (Not ``ring_area_m2``, which
        sums at the map's full coordinates and is good to about 0.01 m² on a
        2 m² bed: CI's Python read 1.992 before the turn and 2.0 after.)"""
        def sides(ring):
            pts = [_metres(c[1], c[0]) for c in ring]
            return [math.dist(a, b) for a, b in zip(pts, pts[1:])]

        def diagonals(ring):
            pts = [_metres(c[1], c[0]) for c in ring]
            return [math.dist(pts[0], pts[2]), math.dist(pts[1], pts[3])]
        ring = self.project["features"][3]["geometry"]["coordinates"][0]
        before = sides(ring)
        st.apply_turn(self.project, self.store, _payload(self.project, 37.0))
        after = self.project["features"][3]["geometry"]["coordinates"][0]
        for was, now in zip(before, sides(after)):
            self.assertAlmostEqual(was, now, places=6)
        for d in diagonals(after):
            self.assertAlmostEqual(d, math.hypot(2.0, 1.0), places=6)
        self.assertEqual(after[0], after[-1])           # still closed

    def test_twenty_four_turns_bring_everything_back(self):
        before = json.loads(json.dumps(self.project["features"]))
        for _ in range(24):
            st.apply_turn(self.project, self.store,
                          _payload(self.project, 15.0))
        for was, now in zip(before, self.project["features"]):
            a = json.dumps(was["geometry"])
            b = now["geometry"]
            flat_a = _flat(json.loads(a)["coordinates"])
            flat_b = _flat(b["coordinates"])
            for x, y in zip(flat_a, flat_b):
                self.assertAlmostEqual(x, y, places=9)
        self.assertEqual(
            self.project["features"][1]["properties"]["bearing_deg"], 30.0)

    def test_the_plant_goes_through_the_store(self):
        st.apply_turn(self.project, self.store, _payload(self.project))
        rec = self.store.placed_plants[0]
        e, n = _metres(rec["lat"], rec["lng"])
        self.assertAlmostEqual(e, 0.0, places=6)
        self.assertAlmostEqual(n, -4.0, places=6)

    def test_a_turn_that_is_not_one_changes_nothing(self):
        before = json.dumps(self.project)
        for turn in ({}, {"deg": "x", "lat": 1, "lng": 2},
                     {"deg": float("nan"), "lat": _LAT, "lng": _LNG},
                     {"deg": 15}):
            bad = dict(_payload(self.project), turn=turn)
            self.assertEqual(st.apply_turn(self.project, self.store, bad), 0)
        self.assertEqual(json.dumps(self.project), before)

    def test_the_words(self):
        self.assertEqual(st.turned_words(0, 15), "Nothing turned.")
        self.assertIn("Turned 1 thing 15° clockwise", st.turned_words(1, 15))
        self.assertIn("Turned 20 things 15° anticlockwise",
                      st.turned_words(20, -15))


def _flat(coords):
    if coords and isinstance(coords[0], (int, float)):
        return list(coords)
    out = []
    for c in coords:
        out.extend(_flat(c))
    return out


class WhoWasPlacedWithWhom(unittest.TestCase):

    def test_groups_of_two_or_more_and_no_others(self):
        g = st.groups_for_map(_design())
        self.assertEqual(g["shapes"], {"bed1": "g-beds", "bed2": "g-beds"})
        self.assertEqual(sorted(o[0] for o in g["objects"]),
                         ["bench", "bench"])
        self.assertEqual({o[3] for o in g["objects"]}, {"g-benches"})
        lat, lng = _at(0.0, 6.0)
        self.assertIn(["bench", lat, lng, "g-benches"], g["objects"])

    def test_a_design_with_none_says_none(self):
        self.assertEqual(st.groups_for_map({"features": []}),
                         {"shapes": {}, "objects": [], "plans": []})

    def test_a_row_of_beds_from_the_yard_tab_is_one(self):
        from src import yard_patterns as yp
        feats = yp.area_features(
            {"kind": "bed", "place": "rectangle", "place_length_m": 2.0,
             "place_width_m": 1.1},
            [{"lat": _LAT, "lng": _LNG, "bearing": 0.0},
             {"lat": _LAT, "lng": _LNG + 3 / _KX, "bearing": 0.0}])
        g = st.groups_for_map({"features": feats})
        self.assertEqual(len(g["shapes"]), 2)
        self.assertEqual(len(set(g["shapes"].values())), 1)

    def test_the_parks_twenty_beds_are_one_group(self):
        """Laid out by one rule, as a row from the Yard tab is: one bed
        picked on the example park offers the other nineteen."""
        from src import onboarding
        from src.db.plants import init_db
        init_db()
        project, _missing = onboarding.build_example_project(
            example=onboarding.example_for("ravine_park"))
        g = st.groups_for_map(project)
        beds = [f["properties"] for f in project["features"]
                if "Raised bed" in ((f.get("properties") or {}).get("label")
                                    or "")]
        self.assertEqual(len(beds), 20)
        self.assertEqual(len({g["shapes"][b["shape_id"]] for b in beds}), 1)
        # A place named once is in no group.
        fire = next(f["properties"] for f in project["features"]
                    if (f.get("properties") or {}).get("label")
                    == "Fire circle")
        self.assertNotIn(fire["shape_id"], g["shapes"])

    def test_a_plans_group_is_named_as_one(self):
        """F487 (V5.13): a plan is one placement group, and a drag of one of
        its plants took all of them. A row placed by hand is not a plan."""
        def plant(gid, kind):
            return {"type": "Feature", "geometry": {
                        "type": "Point", "coordinates": [_LNG, _LAT]},
                    "properties": {"element_type": "plant", "plant_id": 1,
                                   "placement_group_id": gid,
                                   "pattern_kind": kind}}
        g = st.groups_for_map({"features": [
            plant("plan-1", "generated"), plant("plan-1", "generated"),
            plant("row-1", "row"), plant("", "generated")]})
        self.assertEqual(g["plans"], ["plan-1"])

    def test_the_map_is_told_after_every_draw_and_every_plan(self):
        for name in ("persistence.py", "generation.py"):
            src = (_ROOT / "src" / "controllers" / name).read_text(
                encoding="utf-8")
            self.assertIn("selection_turn.tell_map(", src, name)
        told = []
        st.tell_map(type("Map", (), {"run_js": staticmethod(told.append)}),
                    {"features": []})
        self.assertEqual(len(told), 1)
        self.assertTrue(told[0].startswith("setPlacementGroups(JSON.parse("),
                        told)


@skip_without_node
class TheMapsArithmeticIsPythons(unittest.TestCase):

    def test_turned_about(self):
        src = (_ROOT / "html" / "map" / "04c-group-turn.js").read_text(
            encoding="utf-8")
        cases = [(53.5463, -113.4931, 15.0), (53.5460, -113.4940, -75.0),
                 (53.5461, -113.4938, 200.0), (53.5470, -113.4950, 90.0)]
        got = run_node(src + "\nconsole.log(JSON.stringify(%s.map(function (c)"
                       " { return turnedAbout(c[0], c[1], c[2], %r, %r); })));"
                       % (json.dumps(cases), _LAT, _LNG))
        for (lat, lng, deg), theirs in zip(cases, got):
            mine = st.turned(lat, lng, deg, _LAT, _LNG)
            self.assertAlmostEqual(mine[0], theirs[0], places=12)
            self.assertAlmostEqual(mine[1], theirs[1], places=12)


def _chromium():
    from tests.test_boundary_press import _find_chromium
    return _find_chromium()


@unittest.skipIf(_chromium() is None,
                 "no Chromium binary (set CHROME= to run this gate)")
class OnTheRealMap(unittest.TestCase):
    m = None

    @classmethod
    def setUpClass(cls):
        from tests.test_boundary_press import _run_probe
        cls.m = _run_probe("turn_probe.html")

    def setUp(self):
        self.assertNotIn("error", self.m, self.m.get("error"))

    def test_one_bed_of_a_row_offers_the_rest(self):
        one = self.m["one_bed"]
        self.assertEqual(one["mates"], 2)
        self.assertIn("Whole group (+2)", one["badge"])
        whole = self.m["whole_group"]
        self.assertEqual(whole["picked"], ["bed1", "bed2", "bed3"])
        self.assertEqual(whole["mates_left"], 0)
        self.assertFalse(whole["offered_again"])

    def test_the_badges_buttons_are_big_enough_to_press(self):
        for name, width, height in self.m["one_bed"]["buttons"]:
            self.assertGreaterEqual(width, 24, name)
            self.assertGreaterEqual(height, 24, name)

    def test_a_bed_drawn_alone_has_no_group_and_still_turns(self):
        self.assertEqual(self.m["alone"],
                         {"mates": 0, "offered": False, "turns": True})

    def test_an_objects_right_click_offers_its_group(self):
        self.assertEqual(self.m["bench_menu"][0],
                         "▣ Select the 2 placed together")
        self.assertEqual(self.m["bench_group"], ["structure", "structure"])

    def test_the_badge_turns_the_group_and_tells_python_once(self):
        t = self.m["turn"]
        self.assertEqual(t["calls"], 1)
        p = t["payload"]
        self.assertEqual(p["turn"]["deg"], 15)
        self.assertEqual(sorted(p["shapes"]), ["bed1", "bed2", "bed3"])
        self.assertEqual((p["structures"], p["plants"]["moved"]), ([], []))
        self.assertEqual(t["still"], ["shape", "shape", "shape"])
        # What the map drew is what Python will store: its own arithmetic
        # about the middle it sent.
        c = p["turn"]
        for bed in ("bed1", "bed2", "bed3"):
            for was, now, drawn in zip(t["before"]["beds"][bed]["record"],
                                       t["after"]["beds"][bed]["record"],
                                       t["after"]["beds"][bed]["drawn"]):
                mine = st.turned(was[0], was[1], 15, c["lat"], c["lng"])
                self.assertAlmostEqual(mine[0], now[0], places=10)
                self.assertAlmostEqual(mine[1], now[1], places=10)
                self.assertAlmostEqual(drawn[0], now[0], places=10)
                self.assertAlmostEqual(drawn[1], now[1], places=10)
        # The bed nobody picked, the benches and the plant stayed.
        for key in ("benches", "plant", "fence"):
            self.assertEqual(t["after"][key], t["before"][key], key)
        self.assertEqual(t["after"]["beds"]["alone"],
                         t["before"]["beds"]["alone"])

    def test_the_middle_one_of_three_turns_on_the_spot(self):
        """The middle is the mean of the three beds' middles, which is the
        middle bed's: it turns where it stands."""
        t = self.m["turn"]

        def mid(points):
            return (sum(p[0] for p in points) / len(points),
                    sum(p[1] for p in points) / len(points))
        was = mid(t["before"]["beds"]["bed2"]["record"])
        now = mid(t["after"]["beds"]["bed2"]["record"])
        self.assertAlmostEqual(was[0], now[0], places=9)
        self.assertAlmostEqual(was[1], now[1], places=9)
        self.assertNotEqual(t["before"]["beds"]["bed1"]["record"],
                            t["after"]["beds"]["bed1"]["record"])

    def test_twenty_four_turns_come_back_round(self):
        t = self.m["turn"]
        self.assertEqual(t["round_calls"], 24)
        for bed in ("bed1", "bed2", "bed3"):
            for was, now in zip(t["before"]["beds"][bed]["record"],
                                t["round"]["beds"][bed]["record"]):
                self.assertAlmostEqual(was[0], now[0], places=9)
                self.assertAlmostEqual(was[1], now[1], places=9)

    def test_r_turns_everything_picked_about_one_middle(self):
        k = self.m["key"]
        self.assertTrue(k["turned"])
        self.assertEqual(k["own_turn_calls"], 0)   # not the one bench alone
        p = k["payload"]
        self.assertEqual(len(p["shapes"]), 5)
        self.assertEqual(len(p["structures"]), 2)
        self.assertEqual(len(p["plants"]["moved"]), 1)
        self.assertEqual(p["lines"], ["fence1"])
        self.assertEqual(p["stayed"]["wall"], ["Door"])
        c = p["turn"]
        for was, now in zip(k["before"]["benches"], k["after"]["benches"]):
            mine = st.turned(was["lat"], was["lng"], 15, c["lat"], c["lng"])
            self.assertAlmostEqual(mine[0], now["lat"], places=10)
            self.assertAlmostEqual(mine[1], now["lng"], places=10)
            self.assertAlmostEqual((was["bearing"] + 15) % 360, now["bearing"])
            self.assertNotEqual(was["drawn"], now["drawn"])
        was, now = k["before"]["plant"], k["after"]["plant"]
        mine = st.turned(was[0], was[1], 15, c["lat"], c["lng"])
        self.assertAlmostEqual(mine[0], now[0], places=10)
        self.assertAlmostEqual(now[0], now[2], places=10)    # drawn there too
        for was, now in zip(k["before"]["fence"], k["after"]["fence"]):
            mine = st.turned(was[0], was[1], 15, c["lat"], c["lng"])
            self.assertAlmostEqual(mine[0], now[0], places=10)
            self.assertAlmostEqual(mine[1], now[1], places=10)

    def test_the_other_way_undoes_it(self):
        k = self.m["key"]
        for was, now in zip(k["before"]["benches"], k["back"]["benches"]):
            self.assertAlmostEqual(was["lat"], now["lat"], places=9)
            self.assertAlmostEqual(was["lng"], now["lng"], places=9)
            self.assertAlmostEqual(was["bearing"], now["bearing"])

    def test_one_thing_picked_leaves_r_to_the_pointer(self):
        self.assertEqual(self.m["one"], {"key": False, "dragged": 0})


if __name__ == "__main__":
    unittest.main()

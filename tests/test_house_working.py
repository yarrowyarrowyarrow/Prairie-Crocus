"""
tests/test_house_working.py — the example's house working (V4.15, F330):
windows by rule (``src/scene_house.py``), the example's doors, downspouts,
spigot and rain barrel on its walls (``src/onboarding.py``), and the rain
moment's water (``src/scene_water.py``, ``html/scene3d/28e-rain.js``, the
JS run under Node word for word).

The windows, the eavestroughs, the downspouts climbing to them and the rain
falling on the worked example were measured in the real viewer in headless
Chromium (the plan's pictures and numbers).
"""

import math
import os
import pathlib
import sys
import unittest
from types import SimpleNamespace

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import run_node, skip_without_node  # noqa: E402

_ROOT = pathlib.Path(__file__).resolve().parent.parent
_S3D = _ROOT / "html" / "scene3d"


def _between(path, start, end):
    code = (_S3D / path).read_text(encoding="utf-8")
    i = code.index(start)
    return code[i:code.index(end, i)]


class _Flat:
    """A projector that is the identity: a test's points are metres."""

    def to_xy(self, lat, lng):
        return lng, lat


def _door(x, y):
    return {"type": "Feature",
            "geometry": {"type": "Point", "coordinates": [x, y]},
            "properties": {"element_type": "structure", "struct_id": "door",
                           "struct_def": {"id": "door", "size_m": 0.9,
                                          "on_wall": True}}}


#: A bungalow 12 m by 14 m with a gable (walls 3.04 m), and a garage.
_HOUSE = {"ring": [[0, 0], [12, 0], [12, 14], [0, 14]], "height_m": 5.5,
          "kind": "building",
          "roof": {"form": "gable", "ridge": [[6, 0], [6, 14]],
                   "rise_m": 2.46}}
_GARAGE = {"ring": [[0, 0], [8, 0], [8, 7.8], [0, 7.8]], "height_m": 3.5,
           "kind": "building",
           "roof": {"form": "gable", "ridge": [[0, 3.9], [8, 3.9]],
                    "rise_m": 1.3}}


class WindowsByRule(unittest.TestCase):

    def setUp(self):
        from src import scene_house
        self.h = scene_house

    def test_a_bungalow_has_one_storey_of_windows_round_it(self):
        wins = self.h.windows_for(dict(_HOUSE), [])
        # Four on each wall: (length - 2 × 0.9 + 3 - 1.2) // 3, for 12 and
        # 14 m alike.
        self.assertEqual(len(wins), 4 * 4)
        self.assertEqual({(w[5], w[6]) for w in wins}, {(1.2, 2.4)})
        for x, y, nx, ny, *_ in wins:
            # On the walls, facing out.
            self.assertTrue(x in (0, 12) or y in (0, 14), (x, y))
            self.assertGreater((x - 6) * nx + (y - 7) * ny, 0)

    def test_no_window_near_a_corner(self):
        for x, y, *_ in self.h.windows_for(dict(_HOUSE), []):
            for cx, cy in _HOUSE["ring"]:
                self.assertGreaterEqual(math.hypot(x - cx, y - cy),
                                        self.h.CORNER_M + self.h.WINDOW_W / 2)

    def test_none_over_a_door(self):
        # Out from the east wall, where its second window would be.
        project = {"features": [_door(12.65, 5.5)]}
        doors = self.h.doors(project, _Flat())
        self.assertEqual(doors, [(12.65, 5.5, 0.9)])
        east = [w for w in self.h.windows_for(dict(_HOUSE), doors)
                if w[0] == 12]
        self.assertEqual(len(east), 3)
        for w in east:
            self.assertGreaterEqual(abs(w[1] - 5.5), 0.6 + 0.45 + 0.3)

    def test_two_storeys_when_the_walls_are_tall(self):
        tall = dict(_HOUSE, height_m=6.0, roof={"form": "flat"})
        self.assertEqual(self.h.storeys(self.h.wall_top(tall)), 2)
        heads = {w[6] for w in self.h.windows_for(tall, [])}
        self.assertEqual(len(heads), 2)

    def test_two_storeys_over_a_raised_floor_are_not_three(self):
        """A street of the newer suburbs, 7.0 to 7.4 m to its eaves in the
        City's survey, had three rows of windows and four, like blocks of
        flats (V5.13)."""
        for top, n in ((2.4, 1), (3.3, 1), (4.8, 2), (7.0, 2), (7.4, 2),
                       (8.2, 3), (11.0, 4)):
            self.assertEqual(self.h.storeys(top), n, top)
        tall = dict(_HOUSE, height_m=7.4, roof={"form": "flat"})
        sills = sorted({w[5] for w in self.h.windows_for(tall, [])})
        self.assertEqual(len(sills), 2)
        self.assertGreater(sills[1] - sills[0], self.h.STOREY_M + 0.3,
                           "the upper row half way up a tall wall")

    def test_an_outbuilding_gets_small_windows_on_its_longest_wall(self):
        """One every four metres since V5.12: one alone on eight metres of wall
        was the first thing two readers said of it."""
        for long, n in ((3.0, 1), (6.7, 1), (8.0, 2), (12.0, 3)):
            ring = [[0, 0], [long, 0], [long, 2.8], [0, 2.8]]
            wins = self.h.windows_for(dict(_GARAGE, ring=ring), [])
            self.assertEqual(len(wins), n, long)
            self.assertEqual({w[4] for w in wins}, {self.h.SMALL_W})
            self.assertEqual(len({(w[2], w[3]) for w in wins}), 1)
            for w in wins:
                self.assertTrue(0.9 < w[0] < long - 0.9, w)

    def test_a_narrow_house_is_not_an_outbuilding(self):
        """A house off the map is six metres to its ridge for two storeys, and
        one of 12 m by 5.8 is under 75 m²: it had a shed's windows, in one row."""
        from src import scene_site
        ring = [[0, 0], [12, 0], [12, 5.8], [0, 5.8]]
        house = {"ring": ring, "height_m": 6.0, "roof": scene_site.roof_for(ring, 6.0)}
        self.assertGreater(self.h.wall_top(house), self.h.OUTBUILDING_WALL_M)
        wins = self.h.windows_for(house, [])
        self.assertEqual({w[4] for w in wins}, {self.h.WINDOW_W})
        self.assertEqual(len({w[5] for w in wins}), 2, "one row of windows on a house of two storeys")
        self.assertLess(max(w[6] for w in wins), self.h.wall_top(house) + 0.01)
        # The same walls at a garage's height are a garage.
        garage = {"ring": ring, "height_m": 3.4, "roof": scene_site.roof_for(ring, 3.4)}
        self.assertEqual({w[4] for w in self.h.windows_for(garage, [])}, {self.h.SMALL_W})

    def test_a_shed_keeps_its_window_under_its_own_low_eaves(self):
        """Its roof is pitched since V5.12, which leaves its walls under two
        metres: too low for a house's window, and it lost the one it had."""
        from src import scene_site
        for height, long, deep in ((2.4, 3.0, 2.4), (2.6, 4.2, 3.2)):
            ring = [[0, 0], [long, 0], [long, deep], [0, deep]]
            roof = scene_site.roof_for(ring, height, None, shed=True)
            shed = {"ring": ring, "height_m": height, "roof": roof}
            top = self.h.wall_top(shed)
            self.assertLess(top, self.h.MIN_WALL_M)
            wins = self.h.windows_for(shed, [])
            self.assertEqual(len(wins), 1, (height, top))
            sill, head = wins[0][5:7]
            self.assertAlmostEqual(head - sill, self.h.SMALL_H, places=2)
            self.assertLessEqual(head, top - 0.4, "it is behind the gutter")
            self.assertGreater(sill, 0.85)

    def test_low_walls_and_tree_crowns_get_none(self):
        shed = dict(_HOUSE, height_m=2.0, roof={"form": "flat"})
        self.assertEqual(self.h.windows_for(shed, []), [])
        crown = dict(_HOUSE, kind="canopy")
        self.assertEqual(self.h.windows_for(crown, []), [])
        blds = [crown]
        self.h.dress(blds, {"features": []}, _Flat())
        self.assertNotIn("windows", blds[0])


class TheExampleHouse(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        from src.onboarding import build_example_project
        cls.project = build_example_project()[0]
        cls.features = cls.project["features"]

    def _on_walls(self, sid):
        return [f["properties"] for f in self.features
                if (f["properties"].get("struct_def") or {}).get("id") == sid]

    def test_a_front_door_to_the_street_and_a_back_door(self):
        # The street is east (the pack's street_side): out of the house.
        doors = sorted(p["facing_deg"] for p in self._on_walls("door"))
        self.assertEqual(doors, [90.0, 270.0])

    def test_four_downspouts_and_a_spigot_on_the_back_wall(self):
        spouts = self._on_walls("downspout")
        self.assertEqual(len(spouts), 4)
        self.assertEqual(sorted(p["facing_deg"] for p in spouts),
                         [90.0, 90.0, 270.0, 270.0])
        (tap,) = self._on_walls("spigot")
        self.assertEqual(tap["facing_deg"], 270.0)

    def test_one_downspout_has_a_rain_barrel(self):
        from src import runoff
        barrels = [runoff.barrels_at(la, ln, self.features)
                   for _k, la, ln, _p in runoff.downspouts(self.features)]
        self.assertEqual(sorted(barrels), [0, 0, 0, 1])

    def test_the_house_has_windows_and_none_at_its_doors(self):
        from src.scene_contract import build_scene
        scene = build_scene(self.project, wind=False,
                            get_plant=lambda _i: None)
        house = scene["buildings"][0]          # the pack's first: House
        self.assertEqual(house["roof"]["form"], "gable")
        # 11.7 m walls hold three; of the 13.9 m walls, each with a door in
        # it, what is left on either side two (V5.36: until then a door took
        # a window's place, and a wall with one had fewer).
        self.assertEqual(len(house["windows"]), 3 + (2 + 2) + 3 + (2 + 2))
        doors = [s for s in scene["structures"] if s["struct_id"] == "door"]
        self.assertEqual(len(doors), 2)
        for x, y, _nx, _ny, width, _sill, _head in house["windows"]:
            for d in doors:
                self.assertGreater(math.hypot(x - d["x"], y - d["y"]),
                                   (width + d["size_m"]) / 2 + 0.1)


def _runoff(ends, path=(), barrels=0):
    from src import runoff
    return runoff.Runoff(key="k", start=(0.00001, 0.00002),
                         path=list(path), ends=ends, length_m=23.0,
                         roof_m2=41.0, spout=(0.0, 0.0), barrels=barrels)


class TheWaterForTheRain(unittest.TestCase):

    def test_a_traced_run_is_handed_over_in_metres(self):
        from src import runoff, scene_water
        r = _runoff(runoff.LEAVES, path=[(0.0, 0.0), (-0.0002, 0.0)])
        (w,) = scene_water.for_scene([r], {"lat": 0.0, "lng": 0.0})
        self.assertEqual(w["spout"], [0.0, 0.0])
        self.assertEqual(len(w["path"]), 2)
        self.assertAlmostEqual(w["path"][1][1], -22.2, delta=0.3)
        self.assertEqual(w["words"], "23 m south, out of the yard")

    def test_the_words_over_the_shower_are_few(self):
        """Four downspouts' sentences covered the house whose water it was
        (V5.13): a few words each, and nothing the sentence does not say."""
        from src import runoff, runoff_words as rw
        path = [(0.0, 0.0), (0.0002, 0.0)]
        for ends, more, said, alike in (
                (runoff.LEAVES, {"exit": "street"}, "23 m north, to the street",
                 "toward the street"),
                (runoff.LEAVES, {"exit": "back"}, "23 m north, out the back",
                 "out the back"),
                (runoff.LEAVES, {"exit": "east"},
                 "23 m north, onto the neighbour's yard",
                 "onto the neighbour's yard"),
                (runoff.POOLS, {}, "23 m north, to a low spot, where it pools",
                 "pools in a low spot"),
                (runoff.AGAINST, {"against": "the garage"},
                 "23 m north, to the garage, where it stands",
                 "stands against the garage"),
                (runoff.CAUGHT, {"caught_by": "rain garden"},
                 "23 m north, into the rain garden", "into the rain garden"),
                (runoff.FLAT, {}, "too flat to say", "too flat"),
                (runoff.UNKNOWN, {"why_unknown": "coarse"},
                 "not known, the map has no fine heights here", "no heights")):
            r = _runoff(ends, path=path)
            for key, value in more.items():
                setattr(r, key, value)
            self.assertEqual(rw.brief(r), said)
            self.assertIn(alike, rw.route(r))
            self.assertLessEqual(len(said), 45)
        near = _runoff(runoff.CAUGHT)
        near.length_m, near.caught_by = 0.0, "rain garden"
        self.assertEqual(rw.brief(near), "into the rain garden")

    def test_no_path_is_invented_where_the_ground_is_too_flat(self):
        from src import runoff, scene_water
        r = _runoff(runoff.FLAT, path=[(0.0, 0.0), (0.0002, 0.0)])
        (w,) = scene_water.for_scene([r], {"lat": 0.0, "lng": 0.0})
        self.assertEqual(w["path"], [])
        self.assertIn("too flat", w["words"])

    def test_nothing_without_an_origin_and_a_bad_result_is_left_out(self):
        from src import scene_water
        self.assertEqual(scene_water.for_scene([object()], None), [])
        self.assertEqual(scene_water.for_scene(
            [SimpleNamespace(spout=("x", 1))], {"lat": 0, "lng": 0}), [])

    def test_the_viewer_calls_are_guarded(self):
        from src import map3d_js
        self.assertTrue(map3d_js.set_water([]).startswith(
            "window.permaSetWater && "))
        self.assertTrue(map3d_js.show_rain(True).startswith(
            "window.permaRain && "))


@skip_without_node
class TheRainInTheViewer(unittest.TestCase):

    def _js(self):
        return ("const _esc = (s) => String(s);\n"
                + _between("28e-rain.js", "// Downspouts that say the same",
                           "// ── the sky closes"))

    def test_downspouts_that_say_the_same_are_said_once(self):
        html = run_node(self._js() + "console.log(JSON.stringify(rainNoteHtml(["
                        "{words: 'flat'}, {words: 'flat'}, {words: 'runs'},"
                        " {words: 'flat'}])));")
        self.assertIn("<b>1, 2 and 4</b>: flat", html)
        self.assertIn("<b>3</b>: runs", html)

    def test_no_downspout_says_how_to_place_one(self):
        html = run_node(self._js() + "console.log(JSON.stringify("
                        "rainNoteHtml([])));")
        self.assertIn("No downspout is drawn", html)

    def test_the_route_runs_from_the_spout_without_doubled_points(self):
        got = run_node(self._js() + """
const w = {spout: [0, 0], start: [2, 0], path: [[2, 0], [2, 3]]};
const pts = waterRoute(w), lens = routeLengths(pts);
console.log(JSON.stringify({pts, lens, mid: routeAt(pts, lens, 3.5),
  past: routeAt(pts, lens, 99), one: routeAt([[1, 1]], [0], 4)}));""")
        self.assertEqual(got["pts"], [[0, 0], [2, 0], [2, 3]])
        self.assertEqual(got["lens"], [0, 2, 5])
        self.assertEqual(got["mid"], [2, 1.5])
        self.assertEqual(got["past"], [2, 3])
        self.assertEqual(got["one"], [1, 1])

    def test_the_loop_calls_it_guarded_and_it_loads_after_the_journal(self):
        modes = (_S3D / "08-modes.js").read_text(encoding="utf-8")
        self.assertIn("if (typeof stepRain === 'function') stepRain(t);",
                      modes)
        chunks = (_S3D / "chunks.js").read_text(encoding="utf-8")
        self.assertLess(chunks.index("'scene3d/28d-journal.js'"),
                        chunks.index("'scene3d/28e-rain.js'"))
        self.assertLess(chunks.index("'scene3d/28e-rain.js'"),
                        chunks.index("'scene3d/29-camera.js'"))


if __name__ == "__main__":
    unittest.main()

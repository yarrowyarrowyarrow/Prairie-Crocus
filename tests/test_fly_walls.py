"""
tests/test_fly_walls.py — where Fly as a bee starts, and the walls that stop
it (V4.01, F317).

The owner's notes (docs/feedback/2026-12-12-owner-3d-notes.txt): *"For one you
can fly through buildings which shouldn't happen. You also should start in the
front yard not an arbitrary point (you start in the neighbour yard in the
example)."*

The functions are ``html/scene3d/08-modes.js``'s own, cut out of it and run
under Node on a 20 by 30 m lot with a gabled house in it, its street view
looking north up the middle of the lot: scene metres, +x east, +y north; the
viewer's z is -y.
"""

import json
import math
import pathlib
import re
import unittest

from tests._support import run_node, skip_without_node

_ROOT = pathlib.Path(__file__).resolve().parent.parent
_MODES = _ROOT / "html" / "scene3d" / "08-modes.js"

_SCENE = {
    "boundary": [[0, 0], [20, 0], [20, 30], [0, 30]],
    # Walls 4 m, ridge 6 m, running north-south down x = 10: 5 m each side.
    "buildings": [{"ring": [[5, 15], [15, 15], [15, 25], [5, 25]],
                   "height_m": 6,
                   "roof": {"form": "gable", "ridge": [[10, 15], [10, 25]],
                            "rise_m": 2}}],
    "plants": [],
}
_STREET = {"street": {"eye": [10, -10], "look": [10, 20]}}


def _run(scenario: str, scene=None, views=_STREET):
    text = _MODES.read_text(encoding="utf-8")
    start = text.index("function ringNearest(")
    ring = text[start:text.index("\n}\n", start) + 3]
    start = text.index("// Where the street view's line of sight")
    section = text[start:text.index("function setWalkHintUI(")]
    script = "\n".join([
        "var lastSceneObj = %s, lastViews = %s, lastTerrain = null;"
        % (json.dumps(scene or _SCENE), json.dumps(views)),
        "function groundHeightAt() { return 0; }",
        "function terrainHeightAt() { return 0; }",
        "function standing() { return true; }",
        "function P(x, y, z) { return {x: x, y: y, z: z}; }",
        ring, section, scenario])
    return run_node(script)


@skip_without_node
class TheFlyerStartsInTheFrontYard(unittest.TestCase):

    def test_the_front_is_where_the_street_view_enters_the_lot(self):
        self.assertEqual(_run("console.log(JSON.stringify(frontOfYard()));"),
                         [10, 0])

    def test_it_starts_there_facing_the_nearest_flower(self):
        s = _run("console.log(JSON.stringify(flyStart([P(10, 0.8, -3)])));")
        self.assertAlmostEqual(s["x"], 10)
        self.assertAlmostEqual(s["z"], 0)
        self.assertAlmostEqual(s["y"], 1.0, msg="a metre up, level with it")
        self.assertAlmostEqual(s["yaw"], 0, msg="yaw 0 looks north, at it")
        self.assertAlmostEqual(s["pitch"], math.atan2(-0.2, 3), places=6)

    def test_a_flower_at_the_front_is_backed_off_toward_the_street(self):
        s = _run("console.log(JSON.stringify(flyStart([P(10, 0.5, -1)])));")
        self.assertAlmostEqual(s["x"], 10)
        self.assertAlmostEqual(-s["z"], -1.5, msg="2.5 m short of it")
        self.assertAlmostEqual(s["yaw"], 0)

    def test_it_does_not_start_inside_a_shrub(self):
        scene = dict(_SCENE, plants=[{"x": 10, "y": 0, "height_m": 3,
                                      "canopy_m": 2}])
        s = _run("console.log(JSON.stringify(flyStart([P(10, 0.8, -3)])));",
                 scene=scene)
        self.assertGreater(math.hypot(s["x"] - 10, -s["z"]), 1.3)

    def test_with_no_street_the_old_start_stays(self):
        """A walk through a wild community has no street (beeSpawn's own)."""
        self.assertIsNone(_run("console.log(JSON.stringify(flyStart([])));",
                               views={}))

    def test_the_fly_view_uses_it(self):
        fly = (_ROOT / "html" / "scene3d" / "06-fly.js").read_text(encoding="utf-8")
        self.assertIn("flyStart(beeBeacons.map((b) => b.pos))", fly)
        self.assertIn("keepOutOfBuildings(camera.position", fly)


@skip_without_node
class WallsStopItAndRoofsHoldIt(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.out = _run(r"""
          var out = {};
          function step(name, p, aim) {
            var walled = keepOutOfBuildings(p, aim);
            out[name] = {x: p.x, y: p.y, z: p.z, walled: walled};
          }
          step('wall', P(4.8, 2, -20));
          step('eaves', P(4.8, 4.3, -20));
          step('slope', P(7, 4.9, -20));
          step('over', P(10, 6.5, -20));
          step('bed', P(4.8, 2, -20), P(4.0, 0.5, -20));
          step('clear', P(2, 1, -5));
          out.roof = [roofAt(flySolids()[0], 10, 20), roofAt(flySolids()[0], 5, 20),
                      roofAt(flySolids()[0], 7, 20)];
          console.log(JSON.stringify(out));""")

    def test_a_gable_falls_from_the_ridge_to_the_walls(self):
        self.assertEqual([round(r, 6) for r in self.out["roof"]], [6, 4, 4.8])

    def test_a_wall_stops_it_and_says_so(self):
        w = self.out["wall"]
        self.assertAlmostEqual(w["x"], 4.5, msg="half a metre off the wall")
        self.assertEqual((w["y"], w["z"]), (2, -20))
        self.assertTrue(w["walled"])

    def test_just_under_the_eaves_it_is_lifted_over_them(self):
        e = self.out["eaves"]
        self.assertAlmostEqual(e["y"], 4.4)
        self.assertAlmostEqual(e["x"], 4.8)
        self.assertFalse(e["walled"])

    def test_on_the_roof_the_roof_is_a_floor(self):
        self.assertAlmostEqual(self.out["slope"]["y"], 5.2)
        self.assertFalse(self.out["slope"]["walled"])
        over = self.out["over"]
        self.assertEqual((over["x"], over["y"], over["z"]), (10, 6.5, -20))

    def test_the_autopilot_does_not_climb_at_the_wall_of_its_own_bed(self):
        bed = self.out["bed"]
        self.assertAlmostEqual(bed["x"], 4.5)
        self.assertFalse(bed["walled"])

    def test_nothing_happens_away_from_a_building(self):
        c = self.out["clear"]
        self.assertEqual((c["x"], c["y"], c["z"], c["walled"]), (2, 1, -5, False))


class TheOwnersWordsAreQuoted(unittest.TestCase):

    def test_the_section_quotes_the_notes_verbatim(self):
        notes = (_ROOT / "docs" / "feedback" / "2026-12-12-owner-3d-notes.txt"
                 ).read_text(encoding="utf-8")
        text = _MODES.read_text(encoding="utf-8")
        start = text.index("// The owner: *\"For one")
        quote = re.search(r"\*\"(.+?)\"\*", text[start:start + 600], re.S).group(1)
        quote = " ".join(ln.lstrip("/ ").strip() for ln in quote.splitlines())
        self.assertIn(quote, notes)


if __name__ == "__main__":                         # pragma: no cover
    unittest.main()

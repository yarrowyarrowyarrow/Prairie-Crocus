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
    # How high a building's walls start, which a house and its low parts share (V5.36).
    site = (_MODES.parent / "02c-site.js").read_text(encoding="utf-8")
    start = site.index("function houseLevel(")
    level = site[start:site.index("\n}\n", start) + 3]
    script = "\n".join([
        "var lastSceneObj = %s, lastViews = %s, lastTerrain = null;"
        % (json.dumps(scene or _SCENE), json.dumps(views)),
        "function groundHeightAt() { return 0; }",
        "function terrainHeightAt() { return 0; }",
        "function standing() { return true; }",
        "function P(x, y, z) { return {x: x, y: y, z: z}; }",
        ring, level, section, scenario])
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


#: A city lot of fifteen metres by thirty-seven, its front at y = 0; who flies over it holds
#: W, and the heading is turned by html/scene3d/06-fly.js's own two functions.
_LOT = {"min_x": -7.5, "min_y": 0, "max_x": 7.5, "max_y": 37}


def _home_numbers():
    text = (_ROOT / "html" / "scene3d" / "06-fly.js").read_text(encoding="utf-8")
    return re.search(r"^const HOME_PAST_M = ([\d.]+), HOME_TURN = ([\d.]+);", text, re.M).groups()


def _fly(scenario: str):
    from tests._support import viewer_function
    return run_node("\n".join([
        "const HOME_PAST_M = %s, HOME_TURN = %s;" % _home_numbers(),
        "let beeHomeward = 0, beeSwing = 0, beeYaw = 0, beePitch = 0, beeAuto = null, beeDragging = false, beeMsg = '', beeMsgUntil = 0, said = 0;",
        "const beeKeys = new Set(), camera = {position: {x: 0, y: 2, z: 0}}, BOX = %s, frameBox = () => BOX;" % json.dumps(_LOT),
        "const updateBeeHud = () => { said++; };",
        viewer_function("homeSide", "06-fly.js"), viewer_function("turnHome", "06-fly.js"),
        # Four metres a second, as it is; how far outside the lot, and over how much of the time above it.
        """const out = () => Math.hypot(Math.max(BOX.min_x - camera.position.x, 0, camera.position.x - BOX.max_x), Math.max(BOX.min_y + camera.position.z, 0, -camera.position.z - BOX.max_y));
           const fly = (secs, from, yaw, keys) => {
             camera.position.x = from[0]; camera.position.z = -from[1]; beeYaw = yaw; beeHomeward = beeSwing = 0; beeKeys.clear(); (keys || ['KeyW']).forEach((k) => beeKeys.add(k));
             const got = {far: 0, over: 0, turned: 0, turns: 0, quickest: 0}; let way = 0;
             for (let i = 0; i < secs * 60; i++) {
               const was = beeYaw; turnHome(i * 1000 / 60, 1 / 60);
               if (beeHomeward && !way) got.turns++; way = beeHomeward;
               got.turned += Math.abs(beeYaw - was); got.quickest = Math.max(got.quickest, Math.abs(beeYaw - was) * 60);
               const go = beeKeys.has('KeyW') ? 4 : beeKeys.has('KeyS') ? -4 : 0;
               camera.position.x += Math.sin(beeYaw) * go / 60; camera.position.z -= Math.cos(beeYaw) * go / 60;
               got.far = Math.max(got.far, out()); got.over += out() === 0 ? 1 / (secs * 60) : 0;
             }
             return got;
           };""",
        scenario]))


@skip_without_node
class TheGardensEdge(unittest.TestCase):
    """V5.33 (F574): W held took the flyer twenty-five metres past the side of a city lot, out
    over the neighbours' roofs, and the way back was the person's to find."""

    def test_it_turns_a_little_past_the_edge_and_only_when_leaving(self):
        out = _fly("""
          const at = (x, y, yaw, side) => homeSide(x, -y, yaw, BOX, side || 0);
          const N = 0, E = Math.PI / 2, S = Math.PI, W = -Math.PI / 2;
          console.log(JSON.stringify({
            inside: [N, E, S, W].map((a) => at(0, 10, a)), edge: [at(7.5, 10, E), at(9.4, 10, E)],
            past: at(9.6, 10, E), along: [at(9.6, 10, N), at(9.6, 10, S)], back: at(9.6, 10, W),
            corner: [at(9.6, 39.5, N), at(9.6, 39.5, E), at(9.6, 39.5, W + 0.1), at(9.6, 39.5, S - 0.1)],
          }));""")
        self.assertEqual(out["inside"], [0, 0, 0, 0])
        self.assertEqual(out["edge"], [0, 0])
        self.assertNotEqual(out["past"], 0)
        # Beside it, neither in nor out: whoever follows the fence is left to it.
        self.assertEqual(out["along"], [0, 0])
        self.assertEqual(out["back"], 0)
        self.assertTrue(all(out["corner"][:2]), out["corner"])

    def test_it_turns_the_shorter_way_and_on_until_it_looks_at_the_garden(self):
        out = _fly("""
          // East of the middle of the lot: with its back to it, a little to the north and a little to the south of due east.
          const at = (yaw, side) => homeSide(12, -18.5, yaw, BOX, side), E = Math.PI / 2;
          console.log(JSON.stringify([at(E - 0.2, 0), at(E + 0.2, 0), at(0, -1), at(-E + 0.4, -1), at(-E + 0.2, -1), homeSide(7, -18.5, E, BOX, -1)]));""")
        self.assertEqual(out, [-1, 1, -1, -1, 0, 0])

    def test_w_held_for_three_minutes_goes_over_the_garden_again_and_again(self):
        out = _fly("""
          const all = []; for (const [x, y] of [[0, 2], [-5, 30], [6, 18]]) for (let k = 0; k < 16; k++) all.push(fly(180, [x, y], k * Math.PI / 8 + 0.01));
          console.log(JSON.stringify({far: Math.max(...all.map((a) => a.far)), over: Math.min(...all.map((a) => a.over)), turns: all.map((a) => a.turns),
                                      quickest: Math.max(...all.map((a) => a.quickest)), said}));""")
        self.assertLess(out["far"], 10, "the stage's spring begins at 25 m")
        self.assertGreater(out["over"], 0.5)
        # Not a top either: a turn is a slow one, and there are a few of them to a minute.
        self.assertTrue(all(9 <= n <= 30 for n in out["turns"]), out["turns"])
        self.assertLess(out["quickest"], 1.8)
        self.assertGreater(out["said"], 0)

    def test_nobody_is_turned_who_does_not_fly_forwards_or_turns_the_view_themselves(self):
        out = _fly("""
          const hover = fly(10, [20, 10], Math.PI / 2, []), back = fly(3, [8, 10], -Math.PI / 2, ['KeyS']), aside = fly(3, [20, 10], 0, ['KeyD']);
          beeDragging = true; const hand = fly(3, [8, 10], Math.PI / 2); beeDragging = false;
          beeAuto = {}; const itself = fly(3, [8, 10], Math.PI / 2); beeAuto = null;
          console.log(JSON.stringify([hover, back, aside, hand, itself].map((a) => a.turned).concat(said)));""")
        self.assertEqual(out, [0, 0, 0, 0, 0, 0])

    def test_the_flight_asks_it(self):
        text = (_ROOT / "html" / "scene3d" / "06-fly.js").read_text(encoding="utf-8")
        step = text[text.index("function beeStep(t) {"):]
        self.assertIn("let strafe = turnHome(t, dt);", step[:step.index("const dir = new THREE.Vector3")])


if __name__ == "__main__":                         # pragma: no cover
    unittest.main()

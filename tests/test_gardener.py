"""
tests/test_gardener.py — the gardener, his walk, and the garden answering
him (V4.14, F328).

``html/scene3d/20b-gardener.js``'s gait and ``html/scene3d/20c-brush.js``'s
leaning plants and lifting insects, run under Node word for word. The
figure's look, the lean on the worked example and a bee lifting off and
settling were measured in the real viewer (the plan's pictures and numbers).
"""

import json
import math
import os
import pathlib
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import run_node, skip_without_node  # noqa: E402

_ROOT = pathlib.Path(__file__).resolve().parent.parent
_S3D = _ROOT / "html" / "scene3d"


def _between(path, start, end):
    code = (_S3D / path).read_text(encoding="utf-8")
    i = code.index(start)
    return code[i:code.index(end, i)]


def _gait():
    return (_between("20b-gardener.js", "const GARDENER = {",
                     "// The pose the net is held in")
            + _between("20b-gardener.js", "const GAIT = {",
                       "function poseWalker"))


def _brush():
    return _between("20c-brush.js", "const BRUSH = {", "function _brushIndex")


_VEC = """
function V3(x, y, z) { this.x = x || 0; this.y = y || 0; this.z = z || 0; }
V3.prototype.set = function (x, y, z) { this.x = x; this.y = y; this.z = z; return this; };
V3.prototype.copy = function (v) { this.x = v.x; this.y = v.y; this.z = v.z; return this; };
const THREE = { Vector3: V3 };
"""


@skip_without_node
class TheWalk(unittest.TestCase):

    def _angles(self, phases, running=False):
        return run_node(_gait() + "console.log(JSON.stringify(%s.map((p) => "
                        "gaitAngles(p, 1, %s))));"
                        % (json.dumps(phases), "true" if running else "false"))

    def test_the_hips_swing_evenly_each_way(self):
        a = self._angles([math.pi / 2, 3 * math.pi / 2])
        self.assertAlmostEqual(a[0]["hip"], -a[1]["hip"])
        self.assertAlmostEqual(a[0]["hip"], 0.4, places=3)

    def test_the_knee_folds_one_way_most_in_the_swing(self):
        """A knee does not bend backwards: never above zero, deepest in
        mid-swing (the hip moving forward fastest), near straight as the
        heel comes down."""
        phases = [i * math.pi / 12 for i in range(24)]
        a = self._angles(phases)
        knees = [x["knee"] for x in a]
        self.assertTrue(all(k <= 0 for k in knees))
        self.assertEqual(knees.index(min(knees)), 0, "deepest at mid-swing")
        heel = a[6]["knee"]                          # the leg at its forward-most
        self.assertGreater(heel, -0.1, "near straight at the heel strike")
        self.assertLess(min(knees), -0.9, "folded about 60 degrees")

    def test_a_run_is_bigger_than_a_walk(self):
        walk = self._angles([0.0])[0]
        run = self._angles([0.0], running=True)[0]
        self.assertLess(run["knee"], walk["knee"])

    def test_the_feet_keep_pace_with_the_ground(self):
        """walkStep advances the phase by distance over the stride, so a
        step's length is what the legs reach: about 1.4 m a cycle walking."""
        out = run_node(_gait() + "console.log(JSON.stringify("
                       "[strideOf(false), strideOf(true)]));")
        self.assertAlmostEqual(out[0], 1.42, places=1)
        self.assertGreater(out[1], out[0])
        modes = (_S3D / "08-modes.js").read_text(encoding="utf-8")
        self.assertIn("strideOf(running)", modes)
        self.assertIn("poseWalker(walkAvatar", modes)
        self.assertIn("typeof poseWalker === 'function'", modes)

    def test_he_is_a_persons_height(self):
        out = run_node(_gait() + "console.log(JSON.stringify(GARDENER));")
        self.assertEqual(out["height"], 1.75)
        legs = out["thigh"] + out["shin"]
        self.assertAlmostEqual(out["hip"], legs + 0.08, places=2,
                               msg="the hip at the legs' length over the boot")


@skip_without_node
class PlantsLean(unittest.TestCase):

    def _want(self, plant, wx, wy):
        return run_node(_brush() + "console.log(JSON.stringify(leanWanted(%s, %s, %s)));"
                        % (json.dumps(plant), wx, wy))

    def test_away_from_him_the_nearer_the_more(self):
        p = {"x": 0, "y": 0, "height_m": 0.8, "canopy_m": 0.5}
        near = self._want(p, 0.2, 0)
        far = self._want(p, 0.5, 0)
        self.assertLess(near["x"], 0, "away from him, who is east of it")
        self.assertAlmostEqual(near["y"], 0)
        self.assertGreater(abs(near["x"]), abs(far["x"]))

    def test_beyond_his_reach_nothing(self):
        p = {"x": 0, "y": 0, "height_m": 0.8, "canopy_m": 0.5}
        self.assertEqual(self._want(p, 0.7, 0), {"x": 0, "y": 0})

    def test_he_walks_round_a_tree(self):
        p = {"x": 0, "y": 0, "height_m": 6.0, "canopy_m": 4.0}
        self.assertEqual(self._want(p, 0.2, 0), {"x": 0, "y": 0})

    def test_a_woody_plant_leans_less(self):
        soft = {"x": 0, "y": 0, "height_m": 0.8, "canopy_m": 0.5}
        woody = dict(soft, plant_type="shrub")
        self.assertLess(abs(self._want(woody, 0.2, 0)["x"]),
                        abs(self._want(soft, 0.2, 0)["x"]))

    def test_it_springs_back_past_upright_and_settles(self):
        out = run_node(_brush() + """
          const s = { a: 0.4, v: 0 }; let most = 0; const trace = [];
          for (let i = 0; i < 300; i++) { springStep(s, 0, 1 / 60); most = Math.min(most, s.a); }
          console.log(JSON.stringify({ end: s.a, over: most }));
        """)
        self.assertLess(out["over"], -0.005, "a stem overshoots upright")
        self.assertGreater(out["over"], -0.1, "a little, not a whip")
        self.assertAlmostEqual(out["end"], 0, places=3)

    def test_pushed_it_goes_over_to_what_is_wanted(self):
        out = run_node(_brush() + """
          const s = { a: 0, v: 0 };
          for (let i = 0; i < 60; i++) springStep(s, 0.3, 1 / 60);
          console.log(JSON.stringify(s.a));
        """)
        self.assertAlmostEqual(out, 0.3, places=3)


@skip_without_node
class InsectsLift(unittest.TestCase):

    def _run(self, kind, rewrites):
        """A creature resting by the walker, then left alone. ``rewrites``:
        whether its round rewrites its position each frame (a flier's does,
        a resting beetle's x and z are left as they were)."""
        lift = _between("20c-brush.js", "function _liftInsects", "function stepBrush")
        return run_node(_VEC + _brush() + lift + """
          const o = { position: new V3(1, 0.5, 2), visible: true,
                      userData: { critterInfo: { kind: '%s' } } };
          const c = { obj: o, dwell: 50, seed: 3, wanderPh: 0 };
          var wildlifeCritters = [c];
          const walker = { position: new V3(1.5, 0, 2) };
          const ys = [];
          let t = 0;
          const frame = (w) => {
            if (%s) o.position.set(1, 0.5, 2);           // the round's place
            t += 16.7; _liftInsects(1 / 60, w, t); ys.push(o.position.y);
          };
          for (let i = 0; i < 90; i++) frame(walker);
          const high = o.position.y, away = o.position.x;
          for (let i = 0; i < 900; i++) frame(null);
          console.log(JSON.stringify({ high, away, end: [o.position.x, o.position.y, o.position.z],
                                       k: c._lift ? c._lift.k : null }));
        """ % (kind, "true" if rewrites else "false"))

    def test_a_bee_lifts_off_and_comes_back_down(self):
        out = self._run("bee", True)
        self.assertGreater(out["high"] - 0.5, 0.2, "lifted a hand's breadth or more")
        self.assertLess(out["away"], 1, "and away from him, who is east of it")
        self.assertEqual(out["k"], 0)
        self.assertEqual(out["end"], [1, 0.5, 2])

    def test_a_resting_beetle_does_not_walk_away(self):
        """Its round leaves x and z as they were: the lift must not add
        itself up frame on frame."""
        out = self._run("beetle", False)
        self.assertGreater(out["high"] - 0.5, 0.2)
        self.assertLess(out["high"] - 0.5, 0.8)
        for got, want in zip(out["end"], [1, 0.5, 2]):
            self.assertAlmostEqual(got, want, places=6)

    def test_a_bird_is_not_an_insect(self):
        out = self._run("bird", True)
        self.assertEqual(out["high"], 0.5)


_THREE = (_ROOT / "html" / "vendor" / "three" / "three.core.js").as_uri()


@skip_without_node
class HeFacesTheWayHeWalks(unittest.TestCase):
    """F343 (V4.29). The owner: "The human figure walking walks all wrong,
    facing backwards from the direction he is heading." walkStep's own lines,
    the step's forward and right, the heading he eases to and the turn of his
    body, run under Node with the vendored three.js: his front, −z in his own
    frame (20b-gardener.js), must be where the step carries him. Until V4.29
    the body took the heading itself, and walking east he faced west."""

    def _fronts(self, headings):
        lines = "\n".join([
            _between("08-modes.js", "function walkerTurn", "\n}\n") + "\n}",
            "for (const walkYaw of %s) {" % json.dumps(headings),
            _between("08-modes.js", "  const fwd = new THREE.Vector3(", "\n"),
            _between("08-modes.js", "  const right = new THREE.Vector3(", "\n"),
            "  for (const move of [fwd.clone(), right.clone(), fwd.clone().negate(),"
            " right.clone().negate()]) {",
            _between("08-modes.js", "    const target = Math.atan2(", "\n"),
            "    const body = new THREE.Object3D();",
            "    body.rotation.y = walkerTurn(target);",
            "    const front = new THREE.Vector3(0, 0, -1).applyQuaternion(body.quaternion);",
            "    out.push([front.x, front.z, move.x, move.z]);",
            "  }",
            "}"])
        return run_node("(async () => {\nconst THREE = await import(%s);\n"
                        "const out = [];\n%s\nconsole.log(JSON.stringify(out));\n"
                        "})();" % (json.dumps(_THREE), lines))

    def test_he_faces_where_each_key_takes_him(self):
        """Ahead, right, back and left, at headings all round the compass."""
        headings = [0.0, 0.7, math.pi / 2, 2.4, math.pi, -math.pi / 2, -0.9]
        for fx, fz, mx, mz in self._fronts(headings):
            self.assertAlmostEqual(fx, mx, places=6)
            self.assertAlmostEqual(fz, mz, places=6)

    def test_walking_east_he_faces_east(self):
        """The case the owner saw: north is −z, so east is +x."""
        (fx, fz, _mx, _mz), *_rest = self._fronts([math.pi / 2])
        self.assertAlmostEqual(fx, 1.0, places=6)
        self.assertAlmostEqual(fz, 0.0, places=6)

    def test_both_places_that_turn_him_use_it(self):
        modes = (_S3D / "08-modes.js").read_text(encoding="utf-8")
        self.assertEqual(modes.count("walkAvatar.rotation.y = walkerTurn("), 2)
        self.assertNotIn("walkAvatar.rotation.y = walkYaw", modes)
        self.assertNotIn("walkAvatar.rotation.y = walkFacing", modes)


class TheWiring(unittest.TestCase):

    def test_the_chunks_load_in_order(self):
        chunks = (_S3D / "chunks.js").read_text(encoding="utf-8")

        def at(name):
            return chunks.index(f"'scene3d/{name}'")
        self.assertLess(at("05b-grow.js"), at("20c-brush.js"))
        self.assertLess(at("07-wildlife.js"), at("20c-brush.js"))
        self.assertLess(at("20-walker.js"), at("20b-gardener.js"))

    def test_the_loop_calls_it_after_the_creatures_move(self):
        modes = (_S3D / "08-modes.js").read_text(encoding="utf-8")
        self.assertIn("if (typeof stepBrush === 'function') stepBrush(t);", modes)
        self.assertLess(modes.index("animateWildlife(t);"),
                        modes.index("stepBrush(t);"))

    def test_one_body_only(self):
        walker = (_S3D / "20-walker.js").read_text(encoding="utf-8")
        self.assertNotIn("function makeWalker", walker)
        self.assertIn("function makeWalker",
                      (_S3D / "20b-gardener.js").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()

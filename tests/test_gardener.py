"""
tests/test_gardener.py — the gardener, his walk, and the garden answering
him (V4.14, F328; the man himself V4.98, F406).

He is a file, ``html/assets/people/gardener.glb``: what the viewer needs of it
(html/scene3d/20b-gardener.js, 20d-bench.js) is read out of it here, without a
browser. That he goes, sits and is seen is tests/test_bench.py's and
tests/test_figures.py's. ``html/scene3d/20c-brush.js``'s leaning plants and
lifting insects run under Node word for word.
"""

import json
import math
import os
import pathlib
import re
import struct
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


def _brush():
    return _between("20c-brush.js", "const BRUSH = {", "function _brushIndex")


_VEC = """
function V3(x, y, z) { this.x = x || 0; this.y = y || 0; this.z = z || 0; }
V3.prototype.set = function (x, y, z) { this.x = x; this.y = y; this.z = z; return this; };
V3.prototype.copy = function (v) { this.x = v.x; this.y = v.y; this.z = v.z; return this; };
const THREE = { Vector3: V3 };
"""


_PEOPLE = _ROOT / "html" / "assets" / "people"


def _file():
    """What the file says: its JSON, and a reader of its numbers."""
    raw = (_PEOPLE / "gardener.glb").read_bytes()
    magic, _version, length = struct.unpack("<4sII", raw[:12])
    assert magic == b"glTF" and length == len(raw), "not a whole GLB"
    many = struct.unpack("<I", raw[12:16])[0]
    said = json.loads(raw[20:20 + many].decode("utf-8"))
    rest = raw[20 + many + 8:]

    def numbers(n):
        a = said["accessors"][n]
        view = said["bufferViews"][a["bufferView"]]
        kind, size = {5120: ("b", 1), 5121: ("B", 1), 5122: ("h", 2), 5123: ("H", 2), 5125: ("I", 4), 5126: ("f", 4)}[a["componentType"]]
        wide = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}[a["type"]]
        at, step = view.get("byteOffset", 0) + a.get("byteOffset", 0), view.get("byteStride") or size * wide
        return [struct.unpack_from("<%d%s" % (wide, kind), rest, at + i * step) for i in range(a["count"])]
    return said, numbers


class HisFile(unittest.TestCase):
    """The man is a file, made by tools/person/ from Microsoft's Rocketbox."""

    @classmethod
    def setUpClass(cls):
        cls.said, cls.numbers = _file()[0], staticmethod(_file()[1])
        cls.moves = {a["name"]: a for a in cls.said["animations"]}
        cls.code = (_S3D / "20b-gardener.js").read_text(encoding="utf-8")

    def _long(self, name):
        return max(self.said["accessors"][s["input"]]["max"][0] for s in self.moves[name]["samplers"])

    def test_every_movement_that_the_viewer_plays_is_in_it(self):
        bench = (_S3D / "20d-bench.js").read_text(encoding="utf-8")
        played = set(re.findall(r"\bat\.(\w+) = ", self.code + bench)) | set(re.findall(r"wants\.(\w+) = 1", bench))
        self.assertLessEqual({"walk", "run", "look", "sitdown", "standup", "sit"}, played, "the reading of the chunks is at fault")
        self.assertLessEqual(played | {"stand", "left", "right", "rest", "hold"}, set(self.moves))
        for name in set(self.moves) - {"hold"}:
            self.assertGreater(self._long(name), 0.5, name)

    def test_the_bones_it_is_asked_for_are_there(self):
        there = {n.get("name") for n in self.said["nodes"]}
        for bone in ("R_Hand", "R_UpperArm", "Head", "LEye", "REye", "L_Hand", "L_Calf", "R_Calf", "L_Foot", "R_Foot"):
            self.assertIn(bone, there)
        self.assertEqual(sorted(m["name"] for m in self.said["meshes"]), ["body", "head"],
                         "his head is a mesh of its own: the view from his eyes leaves it out")

    def test_the_feet_keep_pace_with_the_ground(self):
        """walkStep advances his step by the ground he has covered over the
        ground its recording covered: another number and his feet skate."""
        says = self.said["scenes"][0]["extras"]["moves"]
        said = re.search(r"stride: \{ walk: ([\d.]+), run: ([\d.]+) \}", self.code)
        self.assertEqual([float(v) for v in said.groups()], [says["walk"]["m"], says["run"]["m"]])
        modes = (_S3D / "08-modes.js").read_text(encoding="utf-8")
        self.assertIn("strideOf(running)", modes)
        self.assertIn("poseWalker(walkAvatar", modes)
        self.assertIn("typeof poseWalker === 'function'", modes)
        # So many steps a minute at the speed he is walked at: a person's brisk walk, not a shuffle nor a scurry.
        speed = float(re.search(r"running \? [\d.]+ : ([\d.]+)", modes).group(1))
        self.assertTrue(110 < 120 * speed / says["walk"]["m"] < 145, 120 * speed / says["walk"]["m"])

    def test_a_turn_begins_at_nothing_and_ends_all_the_way_round(self):
        for name in ("left", "right"):
            turns = self.said["scenes"][0]["extras"]["moves"][name]["turns"]
            self.assertAlmostEqual(turns[0], 0, delta=0.02)
            self.assertAlmostEqual(turns[-1], 1, delta=0.02)
            self.assertTrue(all(b >= a - 0.03 for a, b in zip(turns, turns[1:])), name)

    def test_he_sits_as_high_as_a_bench(self):
        """He is made to sit on the seat that 02e-furniture.js draws."""
        tool = (_ROOT / "tools" / "person" / "make.py").read_text(encoding="utf-8")
        seat = float(re.search(r"^SEAT_M = ([\d.]+)", tool, re.M).group(1))
        drawn = re.search(r"bench: \{[^}]*seat_m: ([\d.]+)", (_S3D / "02e-furniture.js").read_text(encoding="utf-8"))
        self.assertEqual(seat, float(drawn.group(1)))

    def test_he_is_not_heavy(self):
        """He is in every install, and is read before anybody walks."""
        self.assertLess((_PEOPLE / "gardener.glb").stat().st_size, 2_000_000)
        faces = sum(self.said["accessors"][p["indices"]]["count"] // 3 for m in self.said["meshes"] for p in m["primitives"])
        self.assertLess(faces, 12_000)
        self.assertLessEqual(len(self.said["images"]), 6)
        for image in self.said["images"]:
            self.assertIn("bufferView", image, "a picture outside the file: the page may not fetch it")

    def test_whose_he_is_goes_with_him(self):
        """The library is Microsoft's, under the MIT licence: its notice goes
        with every copy, so it lies beside him and in the file."""
        notice = (_PEOPLE / "LICENSE.txt").read_text(encoding="utf-8")
        self.assertIn("Copyright (c) 2020 Microsoft", notice)
        self.assertIn("The above copyright notice and this permission notice shall be included in all", notice)
        self.assertIn("Copyright (c) 2020 Microsoft", self.said["asset"]["copyright"])
        for doc in ("docs/3D_ASSETS.md", "docs/REFERENCES.md"):
            self.assertIn("Rocketbox", (_ROOT / doc).read_text(encoding="utf-8"), doc)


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
        self.assertLess(at("20b-gardener.js"), at("20d-bench.js"))
        self.assertLess(at("02e-furniture.js"), at("20d-bench.js"))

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

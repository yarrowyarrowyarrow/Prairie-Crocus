"""
tests/test_creature_rounds.py — a creature's round, seen (V4.10, F323).

``html/scene3d/10c-rounds.js`` run under Node word for word: the trail that
fades behind a creature, the camera that follows one whose card is open, and
the card's list of the plants on its round. The round itself is Python's
(``src/scene_wildlife.foraging_round``, ``tests/test_scene_wildlife.py``). How
the camera follows is ``10d-cometo.js`` since V5.30, and that one chosen by its
name is come near to is held by ``tests/test_come_to_it.py``.
"""

import json
import pathlib
import unittest

from tests._support import run_node, skip_without_node, viewer_function

_ROOT = pathlib.Path(__file__).resolve().parent.parent
_ROUNDS = _ROOT / "html" / "scene3d" / "10c-rounds.js"
_COMES = _ROOT / "html" / "scene3d" / "10d-cometo.js"

# What the chunk reads from its siblings, as little as it needs.
_STUBS = """
function V(x, y, z) { this.x = x || 0; this.y = y || 0; this.z = z || 0; }
V.prototype.copy = function (o) { this.x = o.x; this.y = o.y; this.z = o.z; return this; };
const THREE = { Vector3: V };
const drawnSizeOf = () => 0.03;
"""


def _run(scenario: str):
    return run_node(_STUBS + _ROUNDS.read_text(encoding="utf-8") + "\n"
                    + _COMES.read_text(encoding="utf-8") + "\n" + scenario)


def _js(value) -> str:
    return json.dumps(value)


@skip_without_node
class TheTrail(unittest.TestCase):

    def test_it_forgets_after_its_time(self):
        out = _run("""
          const pts = [];
          for (let t = 0; t <= 5000; t += 50) trailPoints(pts, {x: t / 1000, y: 0, z: 0}, t);
          console.log(JSON.stringify({n: pts.length, first: pts[0].t, last: pts[pts.length - 1].t,
                                      most: TRAIL_POINTS, ms: TRAIL_MS}));
        """)
        self.assertLessEqual(out["n"], out["most"])
        self.assertLessEqual(out["last"] - out["first"], out["ms"])
        self.assertGreater(out["n"], 10)

    def test_a_jump_is_not_drawn_as_flight(self):
        """A new push re-places a creature: no line across the yard."""
        out = _run("""
          const pts = [];
          trailPoints(pts, {x: 0, y: 0, z: 0}, 0);
          trailPoints(pts, {x: 0.1, y: 0, z: 0}, 100);
          trailPoints(pts, {x: 12, y: 0, z: 0}, 200);
          console.log(JSON.stringify(pts.map((p) => p.x)));
        """)
        self.assertEqual(out, [12])

    def test_it_fades_to_nothing_behind(self):
        out = _run("console.log(JSON.stringify([trailAlpha(0, 10), trailAlpha(5, 10),"
                   " trailAlpha(9, 10), trailAlpha(0, 1), TRAIL_ALPHA]));")
        tail, mid, head, alone, most = out
        self.assertEqual(tail, 0)
        self.assertGreater(mid, 0)
        self.assertLess(mid, head)
        self.assertAlmostEqual(head, most)
        self.assertEqual(alone, 0)

    def test_what_is_not_drawn_came_from_nowhere(self):
        """An insect waits, unseen, until it has been given a flower. Its trail began where it
        waited: for the first seconds a straight pale line lay over every yard that had just
        opened, up to two metres of it (V5.33, F576)."""
        out = _run("""
          class Geometry { constructor() { this.attributes = {}; } setAttribute(k, v) { this.attributes[k] = v; } setDrawRange(a, n) { this.n = n; } dispose() {} }
          THREE.BufferGeometry = Geometry;
          THREE.BufferAttribute = class { setXYZ() {} setXYZW() {} };
          THREE.LineBasicMaterial = class { dispose() {} };
          THREE.Line = class { constructor(g, m) { this.geometry = g; this.material = m; } };
          THREE.Group = class { add() {} remove() {} };
          const at = {x: 0, y: 1, z: 0}, obj = {visible: false, getWorldPosition: (v) => v.copy(at)};
          globalThis.scene = {add() {}}; globalThis.wildlifeGroup = {visible: true}; globalThis.wildlifeCritters = [{obj}];
          const seen = [];
          for (let t = 0; t < 400; t += 100) { at.x += 0.01; stepTrails(t); }
          seen.push(_trails.get(obj).pts.length, _trails.get(obj).line.geometry.n);
          obj.visible = true; at.x = 2;                       // its first flower, two metres from there
          for (let t = 400; t < 800; t += 100) { at.x += 0.01; stepTrails(t); }
          seen.push(_trails.get(obj).pts.length, Math.min(..._trails.get(obj).pts.map((p) => p.x)));
          obj.visible = false; stepTrails(900);
          seen.push(_trails.get(obj).line.geometry.n);
          console.log(JSON.stringify(seen));
        """)
        self.assertEqual(out[:3], [0, 0, 4])
        self.assertGreaterEqual(out[3], 2)
        self.assertEqual(out[4], 0)


@skip_without_node
class TheRoundOnTheCard(unittest.TestCase):

    STOPS = [{"id": 1, "name": "Wild Bergamot", "rel": "nectar"},
             {"id": 1, "name": "Wild Bergamot", "rel": "nectar"},
             {"id": 2, "name": "Smooth Aster", "rel": "pollen"},
             None]

    def _words(self, at, dwelling):
        return _run("console.log(JSON.stringify(roundWords(%s, %d, %s)));"
                    % (_js(self.STOPS), at, "true" if dwelling else "false"))

    def test_each_plant_once_with_its_count_in_the_order_it_goes(self):
        rows = self._words(0, True)
        self.assertEqual([(r["name"], r["count"]) for r in rows],
                         [("Wild Bergamot", 2), ("Smooth Aster", 1)])

    def test_the_one_it_is_at_or_heading_to_is_marked(self):
        self.assertEqual([r["now"] for r in self._words(2, True)], ["", "here now"])
        self.assertEqual([r["now"] for r in self._words(1, False)], ["on its way", ""])
        # Over the water or in the sky: nothing marked, nothing invented.
        self.assertEqual([r["now"] for r in self._words(3, False)], ["", ""])

    def test_no_round_says_nothing(self):
        self.assertEqual(_run("console.log(JSON.stringify(roundWords([], 0, true)));"), [])


_WORLD = """
let selection = {type: 'fauna', key: 'Brown-belted Bumble Bee'};
let beeMode = false, walkMode = false, cinematic = false;
const wildlifeGroup = {visible: true};
const bee = {obj: {userData: {critterInfo: {name: 'Brown-belted Bumble Bee', stops: []}},
                   getWorldPosition(v) { return v.copy({x: 4, y: 1, z: -2}); }},
             ri: 0, dwell: 0};
const wildlifeCritters = [bee];
const controls = {target: new V(0, 0, 0)};
const camera = {position: new V(0, 5, 10)};
"""


@skip_without_node
class TheCameraFollows(unittest.TestCase):

    def test_it_closes_on_the_creature_keeping_the_angle(self):
        out = _run(_WORLD + """
          for (let i = 0; i < 200; i++) _stepFollow(0.05);
          const off = {x: camera.position.x - controls.target.x,
                       y: camera.position.y - controls.target.y,
                       z: camera.position.z - controls.target.z};
          console.log(JSON.stringify({t: controls.target, off: off}));
        """)
        self.assertAlmostEqual(out["t"]["x"], 4, places=3)
        self.assertAlmostEqual(out["t"]["y"], 1, places=3)
        self.assertAlmostEqual(out["t"]["z"], -2, places=3)
        # The person's angle and distance stay theirs.
        self.assertAlmostEqual(out["off"]["x"], 0, places=6)
        self.assertAlmostEqual(out["off"]["y"], 5, places=6)
        self.assertAlmostEqual(out["off"]["z"], 10, places=6)

    def test_not_where_another_mode_owns_the_camera(self):
        for mode in ("beeMode", "walkMode", "cinematic"):
            out = _run(_WORLD + mode + " = true; _stepFollow(1);"
                       " console.log(JSON.stringify([following(), controls.target.x]));")
            self.assertEqual(out, [False, 0], mode)

    def test_not_for_a_plant_or_an_animal_not_drawn(self):
        out = _run(_WORLD + """
          const a = following();
          selection = {type: 'plant', key: 1};
          const b = following();
          selection = {type: 'fauna', key: 'Monarch'};
          const c = following();
          console.log(JSON.stringify([a, b, c]));
        """)
        self.assertEqual(out, [True, False, False])

    def test_let_go_until_the_next_card(self):
        out = _run(_WORLD + """
          stepRounds(16);
          stopFollowing();
          stepRounds(32);
          const off = following();
          selection = {type: 'plant', key: 1}; stepRounds(48);
          selection = {type: 'fauna', key: 'Brown-belted Bumble Bee'}; stepRounds(64);
          console.log(JSON.stringify([off, following()]));
        """)
        self.assertEqual(out, [False, True])


@skip_without_node
class WhatLetsGoOfIt(unittest.TestCase):
    """What looks somewhere else, and nothing else (V5.30): a left drag moves no camera and lost the animal all the same."""

    def _after(self, *did) -> bool:
        return run_node("""
          const on = {}, here = { addEventListener: (k, f) => { on[k] = f; } }, renderer = { domElement: here };
          globalThis.addEventListener = here.addEventListener;
          const document = { addEventListener() {}, querySelector: () => null, getElementById: () => null };
          """ + _STUBS + _ROUNDS.read_text(encoding="utf-8") + """
          const c = { obj: { userData: { critterInfo: { name: 'Bee' } } }, dwell: 1, ri: 0, route: [], stops: [] };
          let selection = { type: 'fauna', key: 'Bee' }, wildlifeCritters = [c], wildlifeGroup = { visible: true };
          const before = following();
          """ + " ".join(f"on.{kind}({json.dumps(event)});" for kind, event in did)
                        + "console.log(JSON.stringify([before, following()]));")

    def _drag(self, button):
        return self._after(("pointerdown", {"button": button, "clientX": 100, "clientY": 100}),
                           ("pointermove", {"clientX": 140, "clientY": 100}), ("pointerup", {}))

    def test_a_drag(self):
        self.assertEqual(self._drag(1), [True, False])      # the middle button: a pan
        self.assertEqual(self._drag(2), [True, True])       # the right one goes round it
        self.assertEqual(self._drag(0), [True, True])       # the left one does nothing

    def test_a_key(self):
        self.assertEqual(self._after(("keydown", {"code": "ArrowLeft"})), [True, False])
        self.assertEqual(self._after(("keydown", {"code": "KeyR"})), [True, True])


@skip_without_node
class TheLinesToItsPlants(unittest.TestCase):
    """Since V5.30 they begin a little way off their animal: a bee close by was under all ten of them."""

    def _clear(self, *asked):
        inspect = (_ROOT / "html" / "scene3d" / "10-inspect.js").read_text(encoding="utf-8")
        consts = "".join(line + "\n" for line in inspect.splitlines() if line.startswith("const THREAD_"))
        return run_node(consts + viewer_function("threadClear", "10-inspect.js")
                        + f"console.log(JSON.stringify([{', '.join('threadClear(%s, %s)' % a for a in asked)}]))")

    def test_clear_of_it_by_its_own_length(self):
        (none, whole), = self._clear((0.03, 10))
        self.assertAlmostEqual(none * 10, 0.036)               # a bee 3 cm long: nothing for 3.6 cm
        self.assertAlmostEqual(whole * 10, 0.108)              # and all of it 11 cm on, which is nothing from across a yard

    def test_never_most_of_a_line(self):
        """A grouse is half a metre long and may stand beside its plant."""
        (none, whole), = self._clear((0.5, 2))
        self.assertEqual(whole, 0.25)
        self.assertLess(none, whole)

    def test_nowhere_to_go_and_no_size(self):
        self.assertEqual(self._clear((0.03, 0), (0, 5)), [[0, 0], [0, 0]])


class TheWiring(unittest.TestCase):

    def test_loaded_after_the_threads_and_called_from_the_loop(self):
        chunks = (_ROOT / "html" / "scene3d" / "chunks.js").read_text(encoding="utf-8")
        modes = (_ROOT / "html" / "scene3d" / "08-modes.js").read_text(encoding="utf-8")
        self.assertLess(chunks.index("'scene3d/10-inspect.js'"),
                        chunks.index("'scene3d/10c-rounds.js'"))
        self.assertIn("if (typeof stepRounds === 'function') stepRounds(t);", modes)
        self.assertLess(modes.index("stepThreads(t)"), modes.index("stepRounds(t)"))
        # How it follows is a chunk of its own, and the small pictures it goes by are taken
        # after the frame, of what stands as it was drawn (V5.30).
        self.assertLess(chunks.index("'scene3d/10c-rounds.js'"), chunks.index("'scene3d/10d-cometo.js'"))
        loop = modes[modes.index("renderer.setAnimationLoop(viewLoop"):]
        self.assertLess(loop.index("renderer.render(scene, camera)"), loop.index("stepLooks()"))

    def test_the_threads_read_the_round(self):
        inspect = (_ROOT / "html" / "scene3d" / "10-inspect.js").read_text(encoding="utf-8")
        wild = (_ROOT / "html" / "scene3d" / "07-wildlife.js").read_text(encoding="utf-8")
        self.assertIn("stops: Array.isArray(spec.stops) ? spec.stops : []", wild)
        wanted = inspect[inspect.index("function threadsWanted()"):]
        self.assertIn("c.info.stops", wanted[:wanted.index("\n}\n")])


if __name__ == "__main__":                         # pragma: no cover
    unittest.main()

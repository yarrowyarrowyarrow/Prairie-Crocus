"""
tests/test_creature_rounds.py — a creature's round, seen (V4.10, F323).

``html/scene3d/10c-rounds.js`` run under Node word for word: the trail that
fades behind a creature, the camera that follows one whose card is open, and
the card's list of the plants on its round. The round itself is Python's
(``src/scene_wildlife.foraging_round``, ``tests/test_scene_wildlife.py``).
"""

import json
import pathlib
import unittest

from tests._support import run_node, skip_without_node

_ROOT = pathlib.Path(__file__).resolve().parent.parent
_ROUNDS = _ROOT / "html" / "scene3d" / "10c-rounds.js"

# What the chunk reads from its siblings, as little as it needs.
_STUBS = """
function V(x, y, z) { this.x = x || 0; this.y = y || 0; this.z = z || 0; }
V.prototype.copy = function (o) { this.x = o.x; this.y = o.y; this.z = o.z; return this; };
const THREE = { Vector3: V };
"""


def _run(scenario: str):
    return run_node(_STUBS + _ROUNDS.read_text(encoding="utf-8") + "\n" + scenario)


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


class TheWiring(unittest.TestCase):

    def test_loaded_after_the_threads_and_called_from_the_loop(self):
        chunks = (_ROOT / "html" / "scene3d" / "chunks.js").read_text(encoding="utf-8")
        modes = (_ROOT / "html" / "scene3d" / "08-modes.js").read_text(encoding="utf-8")
        self.assertLess(chunks.index("'scene3d/10-inspect.js'"),
                        chunks.index("'scene3d/10c-rounds.js'"))
        self.assertIn("if (typeof stepRounds === 'function') stepRounds(t);", modes)
        self.assertLess(modes.index("stepThreads(t)"), modes.index("stepRounds(t)"))

    def test_the_threads_read_the_round(self):
        inspect = (_ROOT / "html" / "scene3d" / "10-inspect.js").read_text(encoding="utf-8")
        wild = (_ROOT / "html" / "scene3d" / "07-wildlife.js").read_text(encoding="utf-8")
        self.assertIn("stops: Array.isArray(spec.stops) ? spec.stops : []", wild)
        build = inspect[inspect.index("function buildThreads()"):]
        self.assertIn("c.info.stops", build[:build.index("\n}\n")])


if __name__ == "__main__":                         # pragma: no cover
    unittest.main()

"""
tests/test_no_jumps.py — an animal goes on from where it is (V5.33, F576;
docs/plans/V5.33-small-things-in-the-3d.md).

Until V5.33 a bird was somewhere else from one frame to the next, every few seconds: a
waxwing with one tree to sit in was a metre up in the air for a single frame whenever it had
rested, a robin half a metre lower in the first frame of every glide, and a whole rise higher
or lower as it set off and as it came down. Who walks kept to a straight line from the height
of one plant to that of the next, through a raised bed between them, and every shadow lay at
the height of the ground where its animal had first been put.

What a bird's beat does to its path is run here under Node, for every bird of the catalogue;
with ``--all`` four moments of two yards on a slope are put into the real viewer and their
animals watched for three minutes of their own time, frame by frame.
"""

import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from tests._support import (run_node, skip_without_node, slow,  # noqa: E402
                            temp_db, viewer_function)

_TMP_DIR = temp_db()


def _every_flight() -> dict:
    """{name: flight} of every animal of the catalogue that rises and falls as it beats its
    wings, as a scene says it."""
    from src.db import fauna
    from src.db.plants import get_connection, init_db
    from src.scene_wildlife import _flight_for
    init_db()
    conn = get_connection()
    try:
        rows = [dict(r) for r in conn.execute("SELECT * FROM fauna")]
    finally:
        conn.close()
    bees, leps, birds = fauna.bee_morphology(), fauna.lep_morphology(), fauna.bird_morphology()
    flights = {r["common_name"]: _flight_for(r, bees.get(r["id"]), leps.get(r["id"]), birds.get(r["id"])) for r in rows}
    return {name: f for name, f in flights.items() if f.get("dip_m") and f.get("burst")}


@skip_without_node
class TheBeatAndThePath(unittest.TestCase):
    """18-flight.js boundOffset, 07-wildlife.js boundRoom."""

    def _beats(self, flights):
        return run_node(viewer_function("_boutPhase", "18-flight.js") + viewer_function("boundOffset", "18-flight.js") + """
const out = {};
for (const [name, flight] of Object.entries(%s)) {
  const c = { flight, beatPhase: 0.37 }, cycle = 1000 * flight.burst / Math.max(0.01, flight.hz) + 1000 * flight.pause_s;
  let was = null, step = 0, low = 9, high = -9;
  for (let t = 0; t < cycle * 3; t += 0.5) { const y = boundOffset(c, t); if (was !== null) step = Math.max(step, Math.abs(y - was)); was = y; low = Math.min(low, y); high = Math.max(high, y); }
  out[name] = { dip: flight.dip_m, style: flight.style, step, low, high };
}
console.log(JSON.stringify(out));""" % json.dumps(flights))

    def test_a_rise_and_a_fall_meet(self):
        """Half a millisecond further on it is at most a few hundredths of its rise higher or
        lower, at every moment of its beat. A glider was half of it lower at once."""
        flights = _every_flight()
        styles = {f["style"] for f in flights.values()}
        self.assertGreater(len(flights), 100)
        self.assertGreaterEqual(len(styles), 2, styles)
        for name, b in self._beats(flights).items():
            with self.subTest(name, style=b["style"]):
                self.assertLess(b["step"], 0.04 * b["dip"])
                self.assertGreaterEqual(b["low"], 0)
                self.assertLessEqual(b["high"], b["dip"] * (1 if b["style"] == "bounding" else 0.5) + 1e-9)
                self.assertGreater(b["high"], 0.4 * b["dip"])

    def test_none_of_it_as_it_sets_off_nor_as_it_comes_down(self):
        got = run_node(viewer_function("boundRoom", "07-wildlife.js") + """
const near = []; for (let d = 0; d <= 3; d += 0.01) near.push(boundRoom(d, 9), boundRoom(9, 0.25 + d));
console.log(JSON.stringify({ off: boundRoom(0, 9), down: boundRoom(9, 0.25), on: boundRoom(3, 3), past: boundRoom(9, 0.1), short: boundRoom(0.4, 0.4), least: Math.min(...near), most: Math.max(...near) }));""")
        self.assertEqual((got["off"], got["down"], got["on"], got["past"]), (0, 0, 1, 0))
        self.assertEqual((got["least"], got["most"]), (0, 1))
        self.assertLess(got["short"], 0.2)              # from one twig to the next it does not bound


# ── four moments of two yards on a slope, in the real viewer ─────────────────

_THREE_MINUTES = """
permaAdaptHold(); renderer.setAnimationLoop(null); permaSetQuality(0.5);
const watch = async (name) => {
  const sc = await get(name), plants = sc.plants;
  sc.plants = plants.slice(0, 1); permaSetScene(sc); await until(() => permaModelsReady(), 'its plants');      // (the animals have their round already: what grows need not be drawn)
  permaSetWildlife(sc.animals, null); let t = performance.now() + 1e6;
  const S = wildlifeCritters.map((c) => ({ name: c.obj.userData.critterInfo.name, kind: c.obj.userData.critterInfo.kind, anim: c.anim, stops: c.route.length, step: 0, low: 9, high: 0, shade: 0, moved: 0, sits: 0, turn: 0, came: null, gone: 0, paces: 0, stride: 0, at: null, was: null }));
  for (let i = 0; i < 5400; i++) {
    animateWildlife(t += 33.34);
    wildlifeCritters.forEach((c, k) => {
      const s = S[k], p = c.obj.position, g = terrainHeightAt(p.x, -p.z, lastTerrain);
      if (!c.obj.visible) { s.was = null; return; }
      if (s.was) { const d = s.was.distanceTo(p); s.step = Math.max(s.step, d); s.moved += d; s.gone += Math.hypot(p.x - s.was.x, p.z - s.was.z); }
      const legs = c.obj.userData.step;        // (a bird's that walks: how many strides, and how long one is)
      if (legs) { if (s.at !== null) s.paces += (legs.at - s.at + 1) % 1; s.at = legs.at; s.stride = 4 * BIRD_STEP.far * legs.legs[0].long * c.obj.scale.x; }
      s.was = (s.was || new THREE.Vector3()).copy(p);
      if (c.anim === 'perch') {                // (how far it turns from one landing to the next start)
        if (c.dwell > 0) { const y = c.obj.rotation.y; s.came ??= y; s.sits++; s.turn = Math.max(s.turn, Math.abs(Math.atan2(Math.sin(y - s.came), Math.cos(y - s.came)))); }
        else s.came = null;
      }
      if (c.shadow.scale.x > 0) s.shade = Math.max(s.shade, Math.abs(c.shadow.position.y - 0.02 - g));
      if (i > 90) { s.low = Math.min(s.low, p.y - g); s.high = Math.max(s.high, p.y - g); }      // (the first three seconds: it comes to its perch)
    });
  }
  const T = lastTerrain ? lastTerrain.grid || lastTerrain.heights || [] : [], flat = [].concat(...T);
  return { animals: S.map(({ was, ...s }) => s), fall: flat.length ? Math.max(...flat) - Math.min(...flat) : 0 };
};
const out = {}; for (const name of NAMES) out[name] = await watch(name);
return out;
"""


@slow("two yards in the real viewer")
class TestThreeMinutesOnASlope(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        import datetime
        import math
        import render_yard as ry
        from tests.test_quick_scene import _BUILT, _PAGE
        if ry.find_chromium() is None:
            raise unittest.SkipTest("no Chromium")
        ry.use_throwaway_database()
        from src import onboarding, scene_wildlife
        from src.scene_contract import build_scene

        def ground(project, fall=3.0, n=25):
            """It falls ``fall`` metres from west to east, with a hollow and a rise: made up."""
            at = []

            def walk(o):
                if isinstance(o, (list, tuple)) and len(o) >= 2 and all(isinstance(v, (int, float)) for v in o[:2]):
                    at.append(o[:2])
                elif isinstance(o, (list, tuple)):
                    for q in o:
                        walk(q)
            for f in project["features"]:
                walk((f.get("geometry") or {}).get("coordinates") or [])
            w, e, s, north = (min(p[0] for p in at), max(p[0] for p in at), min(p[1] for p in at), max(p[1] for p in at))
            mx, my = 0.4 * (e - w), 0.4 * (north - s)
            return {"grid": [[650 + fall * (1 - i / (n - 1)) + 0.5 * math.sin(3 * j / (n - 1) * math.pi) for i in range(n)] for j in range(n)],
                    "bbox": {"west": w - mx, "east": e + mx, "south": s - my, "north": north + my}, "rows": n, "cols": n}

        cls.asked = {"example": (None, 5, 7, 13), "autumn": (None, 10, 9, 13), "park": ("ravine_park", 5, 7, 13), "night": ("ravine_park", 10, 7, 23)}
        files = {}
        for name, (park, year, month, hour) in cls.asked.items():
            project, _ = onboarding.build_example_project(**({"example": onboarding.example_for(park)} if park else {}))
            scene = build_scene(project, year=year, when=datetime.datetime(2026, month, 21, hour, 0), elevation=ground(project))
            scene["animals"] = scene_wildlife.wildlife_for_scene(scene)
            files[f"/__yard/{name}.json"] = scene
        js = _BUILT + f"const NAMES = {json.dumps(list(cls.asked))};" + _THREE_MINUTES
        srv = ry.Server(dict(files, **{"/__yard/steps.js": js.encode(), "/__steps.html": (_PAGE % ("", "steps")).encode()}))
        try:
            cls.said = ry.run_live(srv, "__steps.html")
        finally:
            srv.stop()
        cls.got = cls.said.get("out") or {}

    def setUp(self):
        self.assertEqual((self.said.get("wrong"), self.said.get("errors")), (None, []))

    def _each(self):
        for yard, got in self.got.items():
            for a in got["animals"]:
                yield yard, a

    def test_there_is_somebody_to_watch(self):
        kinds = {(a["kind"], a["anim"]) for _, a in self._each()}
        self.assertTrue({("bird", "perch"), ("bird", "walk"), ("bird", "hover"), ("mammal", "flier"), ("mammal", "ground")} <= kinds, kinds)
        self.assertGreater(min(got["fall"] for got in self.got.values()), 3)
        self.assertGreater(len([a for _, a in self._each() if a["moved"] > 20]), 20)

    def test_nobody_is_somewhere_else_in_the_next_frame(self):
        """30 frames a second: a hawk goes 11 cm in one of them."""
        for yard, a in self._each():
            with self.subTest(a["name"], yard=yard):
                self.assertLess(a["step"], 0.2)

    def test_who_has_one_tree_stays_in_it(self):
        one = [a for _, a in self._each() if a["anim"] == "perch" and a["stops"] == 1]
        self.assertGreaterEqual(len(one), 2)
        for a in one:
            with self.subTest(a["name"]):
                self.assertLess(a["high"] - a["low"], 0.1)

    def test_who_sits_keeps_the_way_it_came(self):
        """Since V5.38 there is a twig of its own under it. It looked about by turning round, which would sweep the twig round."""
        sat = [(yard, a) for yard, a in self._each() if a["sits"] > 60]
        self.assertGreaterEqual(len(sat), 8)
        for yard, a in sat:
            with self.subTest(a["name"], yard=yard):
                self.assertLess(a["turn"], 0.15)

    def test_who_walks_has_the_ground_under_its_feet(self):
        for yard, a in self._each():
            if a["anim"] not in ("walk", "ground"):
                continue
            with self.subTest(a["name"], yard=yard):
                self.assertGreater(a["low"], -0.05)
                if a["anim"] == "ground":
                    self.assertLess(a["high"], 0.1)
        # … and up on to a raised bed it hops, and down from it again.
        self.assertGreater(max(a["high"] for yard, a in self._each() if a["anim"] == "walk" and yard == "park"), 0.3)

    def test_a_bird_that_walks_strides_over_the_ground_it_goes(self):
        """Since V5.38 it has legs that step. As many strides as its way is long, so it neither slides nor treads on the spot."""
        walked = [(yard, a) for yard, a in self._each() if a["stride"] and a["gone"] > 2]
        self.assertTrue(walked, "no bird walked")
        for yard, a in walked:
            with self.subTest(a["name"], yard=yard):
                self.assertAlmostEqual(a["paces"] * a["stride"], a["gone"], delta=0.03 * a["gone"])

    def test_every_shadow_lies_on_the_ground(self):
        for yard, a in self._each():
            with self.subTest(a["name"], yard=yard):
                self.assertLess(a["shade"], 0.01)


if __name__ == "__main__":                         # pragma: no cover
    unittest.main()

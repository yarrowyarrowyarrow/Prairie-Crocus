"""
tests/test_the_shower.py — what falls in the 3D: the Flyover's shower and the
winter's snow (V5.13, F433 and F434; ``docs/plans/V5.13-a-use-test-and-the-rain.md``).

The owner, 28 December 2026: "Note I would like the precipitation to be more
nicely visually represented." A use test the same day found that the shower was
hardly to be seen at all: since V4.86 its own month ended it, a second after it
began over the month before.

``TheRules`` runs the shower's own arithmetic under Node. ``TheLiveShower``
opens the viewer by the clock on the wall, offers it June over a standing
September, asks for rain at once as the window did, and reads the picture's
light before, during and after. The window's half, a beat that waits for its
picture, is with the Flyover's other tests (``tests/test_scene3d_window.py``).
"""

from __future__ import annotations

import json
import pathlib
import unittest

from tests._support import run_node, skip_without_node, slow

_S3D = pathlib.Path(__file__).resolve().parent.parent / "html" / "scene3d"


def _js(name: str) -> str:
    return (_S3D / name).read_text(encoding="utf-8")


def _piece(code: str, start: str, end: str) -> str:
    i = code.index(start)
    return code[i:code.index(end, i)]


@skip_without_node
class TheRules(unittest.TestCase):

    def test_the_sky_closes_before_it_rains_and_opens_as_it_ends(self):
        rain = _js("28e-rain.js")
        got = run_node(_piece(rain, "const RAIN = {", "// A shower's sky")
                       + _piece(rain, "const _easeRain", "// One frame of it.")
                       + "console.log(JSON.stringify([0, 0.7, 3.6, 9, RAIN.seconds,"
                       " RAIN.seconds + RAIN.fade].map(rainAt)));")
        start, first, full, middle, last, end = got
        self.assertEqual((start["sky"], start["much"]), (0, 0))
        self.assertEqual(first["much"], 0, "a cloud comes over before a drop falls")
        self.assertGreater(first["sky"], 0)
        for at in (full, middle, last):
            self.assertEqual((at["sky"], at["much"]), (1, 1))
        self.assertEqual((end["sky"], end["much"]), (0, 0))

    def test_a_drop_lands_on_the_roof_the_scene_says(self):
        """As high over a gable's ridge as the building is, lower toward its
        eaves, on every part of a house that is more than one rectangle, and
        nothing where there is no building."""
        from src import scene_site
        ell = [[20, 0], [32, 0], [32, 8], [25, 8], [25, 13], [20, 13]]
        got = run_node(_piece(_js("02d-kinds.js"), "function _inRing(", "\n}\n") + "\n}\n"
                       + _piece(_js("02c-site.js"), "function roofFacesAt(", "\n}\n") + "\n}\n"
                       + _piece(_js("02c-site.js"), "function houseLevel(", "\n}\n") + "\n}\n"
                       + _piece(_js("08-modes.js"), "let _flySolidsFor", "// Keep the flyer out")
                       + _piece(_js("28e-rain.js"), "function _rainOnRoof(", "function _flecks(") + """
const groundHeightAt = () => 1, lastTerrain = null;
const ring = [[0, 0], [10, 0], [10, 8], [0, 8]], on = (b, x, y) => { lastSceneObj = { buildings: [b] }; return _rainOnRoof(x, y); };
let lastSceneObj = null;
const house = { ring, height_m: 5.5, roof: { form: 'gable', ridge: [[0, 4], [10, 4]], rise_m: 2.4 } }, parts = %s;
console.log(JSON.stringify([on(house, 5, 4), on(house, 5, 6), on(house, 5, 7.999), on(house, 5, 9),
  on({ ring, height_m: 3, roof: { form: 'flat' } }, 5, 6), on({ ring, kind: 'canopy', height_m: 3 }, 5, 6),
  on(parts, 28, 4), on(parts, 22.5, 12), on(parts, 28, 10)]));"""
                       % json.dumps({"ring": ell, "height_m": 6.0,
                                     "roof": scene_site.roof_for(ell, 6.0)}))
        # One metre up the ground it stands on.
        self.assertAlmostEqual(got[0], 6.5)
        self.assertAlmostEqual(got[1], 5.3)
        self.assertAlmostEqual(got[2], 4.1, 2)
        self.assertEqual(got[3:6], [None, 4, None])
        self.assertAlmostEqual(got[6], 7.0, 2)              # its main ridge
        self.assertAlmostEqual(got[7], 7.0 - 0.42 * 1.5, 2)      # its wing's, lower
        self.assertIsNone(got[8], "beside the wing")

    def test_a_shower_waits_for_the_month_it_was_asked_for_with(self):
        """The window asks for June and for rain in one breath, and June comes
        when it is ready. Called off meanwhile, it never begins."""
        rain = _js("28e-rain.js")
        got = run_node("""
let WATER = [], _rain = null, _rainAwaits = false, cinematic = false, coming = true, seen = [], _wetAt = 0;
const window = {}, RAIN_WET = { uRnWet: { value: 0 } }, askRain = () => {}, quickNow = () => ({ waiting: coming });
const startRain = (on) => { seen.push(on); };
""" + _piece(rain, "window.permaSetWater = ", "// Another scene (the yard edited") + """
const step = () => { if (_rainAwaits && !_sceneComes()) { _rainAwaits = false; startRain(true); } };
window.permaRain(true); step(); const early = seen.slice();
coming = false; step(); step(); const late = seen.slice();
seen = []; coming = true; window.permaRain(true); window.permaRain(false); coming = false; step(); const off = seen.slice();
seen = []; window.permaRain(true); const now = seen.slice();
console.log(JSON.stringify({ early, late, off, now }));""")
        self.assertIn("if (_rainAwaits && !_sceneComes()) { _rainAwaits = false; startRain(true); }", rain)
        self.assertEqual(got, {"early": [False], "late": [False, True],
                               "off": [False, False], "now": [True]})

    def test_nothing_of_it_is_in_a_dry_picture(self):
        """Each term it adds to a shader is behind a number that is 0 until it
        rains, so no other picture is another for it."""
        self.assertIn("if ( uRnWet > 0.0 ) {", _js("28e-rain.js"))
        self.assertIn("if (uClouds > 0.0) {", _js("01-core.js"))
        self.assertIn("uClouds:  { value: 0 }", _js("01-core.js"))
        self.assertIn("const RAIN_WET = { uRnWet: { value: 0 }", _js("28e-rain.js"))

    def test_the_seam_in_the_grounds_shader_is_there(self):
        """The ground's file asks for the rain's part by name, and the rain's
        looks for the line of it that it goes before."""
        ground = _js("02h-groundlook.js")
        self.assertIn("if (typeof groundWets === 'function') f = groundWets(shader, f, made.of);", ground)
        self.assertEqual(ground.count("diffuseColor *= gdColour;"), 1)
        self.assertIn("fragment.replace('diffuseColor *= gdColour;'", _js("28e-rain.js"))


#: September stands, June is offered, and rain is asked for in the same breath.
_SHOWER = """
const yard = async (n) => (await fetch('/__yard/' + n + '.json')).json(), rest = (ms) => new Promise((ok) => setTimeout(ok, ms)), bad = [];
const said = console.error; console.error = (...a) => { bad.push(String(a[0]).slice(0, 400)); said(...a); };
const until = async (what, why) => { for (const t0 = performance.now(); !what();) { if (performance.now() - t0 > 240000) throw new Error('never: ' + why); await rest(10); } };
const light = () => JSON.stringify([skyU.uZenith.value.toArray(), skyU.uHorizon.value.toArray(), skyU.uSunGlow.value.toArray(), skyU.uClouds.value, sun.color.toArray(), sun.intensity,
  hemi.color.toArray(), hemi.groundColor.toArray(), hemi.intensity, scene.fog.color.toArray(), scene.fog.near, scene.fog.far, renderer.toneMappingExposure]);
const paints = () => { const all = new Set(); designGroup.traverse((o) => { if (o.isMesh && o.renderOrder < 0) all.add(o.material); }); return all; };
window.permaAdaptHold(); RAIN.seconds = 5;
const out = {};
window.permaSetScene(await yard('september'));
await until(() => !programsWanted() && designGroup, 'September'); await rest(300);
const start = startRain; let before = null, paint = null;
// A quarter of a second of it to a frame, however long this machine takes over one, and looked at after each: beside three
// other modules the whole shower went by between two looks.
const step = stepRain; let clock = 0, each = null; window.stepRain = () => { step(clock += 250); if (each) each(); };
const atFrame = (what, why) => new Promise((ok, no) => { let left = 400; each = () => { if (what()) { each = null; ok(); } else if (!--left) { each = null; no(new Error('never: ' + why)); } }; });
window.startRain = (on) => { if (on !== false && !before) { before = light(); paint = paints(); } return start(on); };
window.permaSetWater([{ spout: [0, 0], start: [1, 0], path: [[1, 0], [3, 1], [5, 1]], ends: 'pools', barrels: 0, words: 'Its water runs 4 m.' }]);
// (Every ground of this yard is a photographed square: a path nobody gave a covering is only painted.)
const june = await yard('june'); june.surfaces.push({ kind: 'path', ring: [[-2, -2], [2, -2], [2, -1], [-2, -1]] });
window.permaOfferScene(june);
window.permaRain(true);
out.asked = { month: lastSceneObj.month, rains: !!_rain };
await until(() => _rain, 'the shower');
out.begun = { month: lastSceneObj.month, comes: quickNow().waiting };
await atFrame(() => _rain && _cloudK === 1 && RAIN_WET.uRnWet.value > 0.05, 'its middle');
out.middle = { month: lastSceneObj.month, dimmed: sun.intensity < JSON.parse(before)[5] * 0.3, near: scene.fog.near, note: document.body.classList.contains('raining'),
  painted: _painted.length, darker: _painted.every(([m, dry, twin]) => m.material === twin && twin.color.r < dry.color.r), group: _rain.group.children.length, run: _rain.items[0].run.material.uniforms.uReach.value >= 0 };
window.permaSetScene(lastSceneObj);                       // the same made again: another Detail, or other bodies
out.again = !!_rain;
await until(() => !_rain, 'its end');
out.after = light() === before; out.light = [before, light()];
out.left = scene.children.some((o) => o.name === 'rain-moment') || document.body.classList.contains('raining');
RAIN_WET.uRnWet.value = 0.0001; await until(() => !_painted, 'the ground dry'); out.dry = [...paints()].every((m) => paint.has(m) || SITE_MATS[Object.keys(SITE_MATS).find((k) => SITE_MATS[k] === m)] === m);
window.permaRain(true); await until(() => _rain && _rain.t0 !== null, 'another shower');
window.permaSetScene(await yard('january'));
out.january = { rains: !!_rain, wet: RAIN_WET.uRnWet.value, fog: [scene.fog.near, scene.fog.far] };
await until(() => precipGroup && precipGroup.visible && precipGroup.children[0].userData.u.uGone.value.y < 0, 'snow');
out.snow = precipGroup.children.map((m) => m.geometry.instanceCount);
out.faults = window.permaLoopFaults(); out.bad = [...new Set(bad)];
return out;
"""


@slow("two months and a shower in the live viewer, drawn in software")
class TheLiveShower(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        from tests.test_quick_scene import _PAGE, live_yard
        ry, routes = live_yard((("september", 9, 13), ("june", 6, 15), ("january", 1, 13)))
        routes["/__yard/shower.js"] = _SHOWER.encode()
        routes["/__shower.html"] = (_PAGE % ("?threads=1", "shower")).encode()
        srv = ry.Server(routes)
        try:
            cls.page = ry.run_live(srv, "__shower.html")
        finally:
            srv.stop()
        cls.reports = srv.csp_reports
        cls.got = cls.page.get("out") or {}

    def setUp(self):
        self.assertEqual((self.page.get("wrong"), self.page.get("errors")), (None, []))

    def test_every_shader_was_taken_and_nothing_failed(self):
        self.assertEqual((self.got["bad"], self.got["faults"], self.reports), ([], 0, []))

    def test_it_rains_on_the_month_it_was_asked_for_with(self):
        """It began over September, and June, when it stood, ended it."""
        self.assertEqual(self.got["asked"], {"month": 9, "rains": False})
        self.assertEqual(self.got["begun"], {"month": 6, "comes": False})
        self.assertEqual(self.got["middle"]["month"], 6)

    def test_the_sky_closes_and_the_ground_is_wet(self):
        middle = self.got["middle"]
        self.assertTrue(middle["dimmed"] and middle["note"] and middle["run"], middle)
        self.assertLess(middle["near"], 100, "the far side of the street in a haze")
        self.assertGreater(middle["painted"], 0, "ground that is only painted is wet too")
        self.assertTrue(middle["darker"])

    def test_the_same_scene_made_again_does_not_end_it(self):
        self.assertTrue(self.got["again"])

    def test_the_light_is_what_it_was_to_the_last_bit(self):
        self.assertTrue(self.got["after"], self.got["light"])
        self.assertFalse(self.got["left"])
        self.assertTrue(self.got["dry"], "and each sheet wears its own paint")

    def test_another_month_ends_it_and_is_dry(self):
        self.assertEqual(self.got["january"], {"rains": False, "wet": 0, "fog": [380, 1500]})

    def test_it_snows_in_january(self):
        self.assertEqual(len(self.got["snow"]), 3)
        self.assertGreater(sum(self.got["snow"]), 20000)


if __name__ == "__main__":
    unittest.main()

"""
tests/test_fly_lights.py — which of an insect's flowers are lit while flying
as one (V5.27, F565; docs/plans/V5.27-which-flowers-are-lit.md).

The owner: *"As an insect I would like the option to toggle between all
appropriate flowers being illuminated, one of each kind, or none lit up."*

The viewer's own functions (``html/scene3d/06-fly.js``) run here under Node on
a small yard, with the markers that would be drawn written down instead. The
list in the window's Fly row is ``src/scene3d_lights_flow.py``. That the three
look so in the real viewer is a part of ``tests/test_still.py``, which flies.
"""

import re
import unittest
from pathlib import Path

from tests._support import run_node, skip_without_node, viewer_function

_ROOT = Path(__file__).resolve().parent.parent
_FLY = _ROOT / "html" / "scene3d" / "06-fly.js"

_STUBS = r"""
var window = {};
function V(x, y, z) { this.x = x; this.y = y; this.z = z; }
V.prototype.distanceTo = function (o) {
  return Math.hypot(this.x - o.x, this.y - o.y, this.z - o.z); };
V.prototype.clone = function () { return new V(this.x, this.y, this.z); };
var THREE = { Vector3: V }, camera = { position: new V(0, 1, 0) };
var scene = { add: function () {}, remove: function () {} };
var beeMode = true, beeTargetIds = new Set(['1', '2', '3', '4']), beeHostIds = new Set(['9']),
    beeBeacons = [], beeHosts = [], beeVisited = new Set(), beeKinds = new Set(),
    beeLights = 'all', beeLamps = [], beeLit = new Set(), beeAuto = null, beeMsg = '',
    beeMsgUntil = 0, beaconGroup = null, tourMode = false, tourSeen = { ids: new Set() },
    lastTerrain = null, lastSceneObj = null, inBloom = {};
function dropMarkers() { beaconGroup = null; }
function disposeBeacons() { dropMarkers(); beeBeacons = []; beeHosts = []; beeLamps = []; }
function terrainHeightAt() { return 0; }
function hashPid(id) { return id * 7; }
function inBloomNow(p) { return !!inBloom[p.plant_id]; }
function updateBeeHud() {}
function markerDrunk() {}
function spawnBurst() {}
function _esc(s) { return String(s); }
var lit = null;                         // what is handed to the markers
function flyMarkers(flowers, hosts) { lit = { flowers: flowers, hosts: hosts }; return {}; }
function P(id, x) { return { plant_id: id, x: x, y: 0, height_m: 0.6, common_name: 'Plant ' + id }; }
// One kind near and far; one whose nearest stands in the light of the first's; one there is a single one of; and what its
// caterpillars eat. The fourth flowers in another month.
lastSceneObj = { plants: [P(1, 2), P(1, 3), P(1, 10), P(2, 2.2), P(2, 6), P(3, 2.1), P(4, 9), P(4, 30), P(9, 4), P(9, 5), P(9, 20)] };
inBloom = { 1: true, 2: true, 3: true };
var said = function () { return [lit.flowers.map(function (b) { return b.pid + '@' + b.pos.x; }).sort(),
                                 lit.hosts.map(function (b) { return b.pid + '@' + b.pos.x; }).sort()]; };
var flower = function (x) { return beeBeacons.filter(function (b) { return b.pos.x === x; })[0]; };
"""


def _section() -> str:
    """From what an insect drinks from to the drinking itself."""
    src = _FLY.read_text(encoding="utf-8")
    cut = re.search(r"\nfunction rebuildBeacons\(\).*?(?=\n// A short-lived sparkle burst)", src, re.S)
    assert cut, "the section moved"
    return cut.group(0)


def _run(scenario: str):
    return run_node(_STUBS + _section() + scenario + "\nconsole.log(JSON.stringify(out));")


@skip_without_node
class WhichAreLit(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.out = _run(r"""
          var out = {};
          rebuildBeacons(); out.all = said(); out.all_count = nectarCount();
          window.permaSetBeeLights('one'); out.one = said(); out.one_count = nectarCount();
          // The flyer goes on, and the hour changes.
          camera.position = new V(10, 1, 0); rebuildBeacons(); out.later = said();
          // Another month: the second kind is over, and the fourth is out.
          inBloom = { 1: true, 3: true, 4: true }; rebuildBeacons(); out.month = said();
          window.permaSetBeeLights('none'); out.none = said();
          out.none_count = nectarCount(); out.none_flowers = beeBeacons.length;
          // Asked for again, from where the flyer is now.
          window.permaSetBeeLights('one'); out.again = said();
          window.permaSetBeeLights('sideways'); out.unknown = [beeLights, said()];""")

    def test_all_of_them_until_somebody_says_otherwise(self):
        self.assertEqual(self.out["all"], [
            ["1@10", "1@2", "1@3", "2@2.2", "2@6", "3@2.1"],
            ["9@20", "9@4", "9@5"]])
        self.assertEqual(self.out["all_count"], {"got": 0, "total": 6})

    def test_one_of_each_kind_the_nearest_and_not_in_another_s_light(self):
        """The second kind's nearest is 20 cm from the first's, and has a
        fellow that stands clear; the third has none, and is lit where it is."""
        self.assertEqual(self.out["one"], [["1@2", "2@6", "3@2.1"], ["9@4"]])
        self.assertEqual(self.out["one_count"], {"got": 0, "total": 3})

    def test_a_light_stays_where_it_is(self):
        """Not on whichever is nearest at the moment: it would run along the
        bed with the flyer."""
        self.assertEqual(self.out["later"], self.out["one"])

    def test_another_month_lights_what_has_come_into_flower(self):
        self.assertEqual(self.out["month"], [["1@2", "3@2.1", "4@9"], ["9@4"]])

    def test_none_and_they_are_all_still_there_to_drink_from(self):
        self.assertEqual(self.out["none"], [[], []])
        self.assertEqual(self.out["none_flowers"], 6)
        self.assertEqual(self.out["none_count"], {"got": 0, "total": 6})

    def test_asked_for_again_it_is_the_nearest_to_where_one_is(self):
        self.assertEqual(self.out["again"], [["1@10", "3@2.1", "4@9"], ["9@5"]])

    def test_a_word_it_does_not_know_lights_them_all(self):
        self.assertEqual(self.out["unknown"][0], "all")
        self.assertEqual(len(self.out["unknown"][1][0]), 6)


@skip_without_node
class DrinkingWithOneOfEachKindLit(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.out = _run(r"""
          var out = {}, dim = function () { return beeLamps.filter(function (b) { return b.visited; })
            .map(function (b) { return b.pid; }); };
          rebuildBeacons(); window.permaSetBeeLights('one');
          collectBeacon(flower(3), 0); out.unlit = [dim(), nectarCount()];
          collectBeacon(flower(10), 0); out.same_kind = nectarCount();
          rebuildBeacons(); out.pushed = nectarCount();
          collectBeacon(flower(6), 0); out.lit = [dim(), nectarCount()];
          beeAuto = { key: 'x' }; window.permaSetBeeLights('all');
          out.all = nectarCount(); out.auto = beeAuto;
          // On the tour a kind is done for the month it is in.
          window.permaSetBeeLights('one'); tourMode = true;
          out.tour_before = dim(); tourSeen.ids.add('3'); out.tour = dim();""")

    def test_any_flower_of_a_kind_does_the_kind(self):
        self.assertEqual(self.out["unlit"], [["1"], {"got": 1, "total": 3}])
        self.assertEqual(self.out["same_kind"], {"got": 1, "total": 3})
        self.assertEqual(self.out["lit"], [["1", "2"], {"got": 2, "total": 3}])

    def test_what_was_drunk_from_is_remembered(self):
        """When the scene is pushed again, and when more are lit."""
        self.assertEqual(self.out["pushed"], {"got": 1, "total": 3})
        self.assertEqual(self.out["all"], {"got": 3, "total": 6})
        self.assertIsNone(self.out["auto"], "it flies on to one that is not lit any more")

    def test_on_the_tour_each_month_begins_with_all_its_kinds(self):
        self.assertEqual((self.out["tour_before"], self.out["tour"]), ([], ["3"]))


@skip_without_node
class WhatTheHintSaysOfOneWithNoFlower(unittest.TestCase):
    """Of a silk moth that the adult does not feed, and of a moth nobody has recorded at a flower only that (V5.30)."""

    def _says(self, feeds: str) -> str:
        return run_node("""
          const h = { innerHTML: '', classList: { remove() {} } }, document = { getElementById: () => h }, _CREATURE_ICON = {}, _MONTHS3 = [], _esc = String;
          let beeMode = true, beeMsg = '', beeMsgUntil = 0, beeKind = 'moth', beeLabel = 'Acleris celiana', beeHosts = [1], beeLights = 'all', tourMode = false,
              beeTargetIds = new Set(), beeHostIds = new Set(['1']), sceneMonth = 7, beeFeeds = true;
          const nectarCount = () => ({ got: 0, total: 0 });
          """ + viewer_function("updateBeeHud", "06-fly.js") + f"beeFeeds = {feeds}; updateBeeHud(0); console.log(JSON.stringify(h.innerHTML));")

    def test_nobody_has_recorded_one(self):
        said = self._says("true")
        self.assertIn("<b>Acleris celiana</b>: no flower is on record as its food.", said)
        self.assertNotIn("feed as an adult", said)
        self.assertIn("caterpillar host plants", said)

    def test_it_does_not_feed(self):
        said = self._says("false")
        self.assertIn("<b>Acleris celiana</b> doesn't feed as an adult.", said)
        self.assertNotIn("on record", said)

    def test_the_window_says_which(self):
        fly = _FLY.read_text(encoding="utf-8")
        self.assertIn("beeFeeds = feeds !== false;", fly)
        window = (_ROOT / "src" / "scene3d_window.py").read_text(encoding="utf-8")
        self.assertIn("feeds = not adult_never_feeds(fid)", window)


def _webengine():
    try:
        import PyQt6.QtWebEngineWidgets                         # noqa: F401
        return True
    except Exception:                                          # noqa: BLE001
        return False


@unittest.skipUnless(_webengine(), "PyQt6-WebEngine not installed")
class TheListInTheFlyRow(unittest.TestCase):
    """``src/scene3d_lights_flow.py`` by itself; that the window has it, keeps
    it and tells the page in time is ``tests/test_scene3d_window.py``'s."""

    def setUp(self):
        from PyQt6.QtCore import QSettings
        from src import scene3d_lights_flow as lights
        from tests._support import qapp
        self._app, self.lights = qapp(), lights
        QSettings().remove(lights.KEY)
        self.addCleanup(QSettings().remove, lights.KEY)

    def _win(self):
        class _Win:
            told, focused, fitted = [], 0, 0

            def __init__(self):
                self.told, self.viewer, self.doors = [], self, self

            def set_bee_lights(self, which):
                self.told.append(which)

            def setFocus(self, *_reason):
                self.focused += 1

            def fit(self):
                self.fitted += 1
        return _Win()

    def test_its_words_are_the_choice_s_own(self):
        win = self._win()
        btn = self.lights.button(win)
        self.addCleanup(btn.deleteLater)
        acts = btn.menu().actions()
        self.assertEqual([a.text() for a in acts],
                         ["All flowers lit", "One of each kind lit", "No flowers lit"])
        self.assertIn("All flowers lit", btn.text())
        self.assertEqual([a.isChecked() for a in acts], [True, False, False])
        for i, act in enumerate(acts):
            act.trigger()
            with self.subTest(act.text()):
                self.assertIn(act.text(), btn.text())
                self.assertEqual([a.isChecked() for a in acts],
                                 [n == i for n in range(3)])
        self.assertEqual(win.told, ["all", "one", "none"])

    def test_a_choice_gives_the_flight_its_keyboard_back(self):
        """The list had taken it: W, A, S and D would go to the button."""
        win = self._win()
        btn = self.lights.button(win)
        self.addCleanup(btn.deleteLater)
        btn.menu().actions()[1].trigger()
        self.assertEqual((win.focused, win.fitted), (1, 1))

    def test_something_else_in_the_settings_lights_them_all(self):
        from PyQt6.QtCore import QSettings
        QSettings().setValue(self.lights.KEY, "sideways")
        self.assertEqual(self.lights.chosen(), "all")


if __name__ == "__main__":
    unittest.main()

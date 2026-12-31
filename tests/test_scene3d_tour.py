"""
tests/test_scene3d_tour.py — Tour the year in the 3D window (V4.01, F319).

The owner's notes (docs/feedback/2026-12-12-owner-3d-notes.txt): *"It should
be able to get through all the plants before the month moves forward. If
there are no plants it states this before moving forward. It should only be
flying during the months listed that it flies."*

The months and what would flower in each are Python's (src/scene3d_tour.py),
moved on by the window's glue (src/scene3d_tour_flow.py, with a stand-in
window here); the pacing is the viewer's (html/scene3d/06b-tour.js), run under
Node from the chunk's own source.
"""

import json
import pathlib
import unittest
import unittest.mock

from src import scene3d_tour, scene3d_tour_flow
from tests._support import run_node, skip_without_node

_ROOT = pathlib.Path(__file__).resolve().parent.parent
_TOUR_JS = _ROOT / "html" / "scene3d" / "06b-tour.js"

_ROWS = {
    1: {"common_name": "Wild Bergamot", "scientific_name": "Monarda fistulosa",
        "bloom_period": "July-August"},
    2: {"common_name": "Fireweed",
        "scientific_name": "Chamaenerion angustifolium",
        "bloom_period": "July-August"},
    3: {"common_name": "Prairie Crocus",
        "scientific_name": "Pulsatilla nuttalliana", "bloom_period": "April-May"},
    4: {"common_name": "Garden Lupin", "scientific_name": "Lupinus polyphyllus",
        "bloom_period": "June-July"},
    5: {"common_name": "Sandbar Willow", "scientific_name": "Salix interior",
        "bloom_period": ""},
    6: {"common_name": "Golden Alexanders", "scientific_name": "Zizia aurea",
        "bloom_period": "May-July"},
}


def _native(row):
    return row["scientific_name"] != "Lupinus polyphyllus"


class TheMonthsItFlies(unittest.TestCase):

    def test_only_the_creatures_flight_months_in_order(self):
        self.assertEqual(scene3d_tour.months([9, 4, 5, 5, 0, 13, "x", None]),
                         [4, 5, 9])

    def test_an_undocumented_season_tours_the_whole_year(self):
        """P9: a blank is not a window, so it is not guessed at."""
        self.assertEqual(scene3d_tour.months([]), list(range(1, 13)))
        self.assertEqual(scene3d_tour.months(None), list(range(1, 13)))

    def test_it_knows_when_the_season_is_not_recorded(self):
        self.assertTrue(scene3d_tour.recorded([5, 6]))
        self.assertFalse(scene3d_tour.recorded([]))
        self.assertFalse(scene3d_tour.recorded([0, 13, "x"]))

    def test_it_starts_in_a_month_the_creature_flies(self):
        tour = [4, 5, 6, 7, 8, 9]
        self.assertEqual(scene3d_tour.first_month(tour, 11), 4)
        self.assertEqual(scene3d_tour.first_month(tour, 6), 6)

    def test_the_next_month_goes_round_the_year(self):
        self.assertEqual(scene3d_tour.next_month([4, 5, 9], 5), 9)
        self.assertEqual(scene3d_tour.next_month([4, 5, 9], 9), 4)
        self.assertEqual(scene3d_tour.next_month([4, 5, 9], 12), 4)


class WhatWouldFlower(unittest.TestCase):
    """A month with nothing in flower for the creature names what would be."""

    def _would(self, **kw):
        kw.setdefault("placed_ids", [2])
        kw.setdefault("counts_native", _native)
        kw.setdefault("get_plant", _ROWS.get)
        return scene3d_tour.would_flower(_ROWS, [4, 5, 6, 7, 8], **kw)

    def test_natives_not_in_the_design_that_flower_that_month(self):
        self.assertEqual(self._would(), {
            4: ["Prairie Crocus"],
            5: ["Golden Alexanders", "Prairie Crocus"],
            6: ["Golden Alexanders"],
            7: ["Golden Alexanders", "Wild Bergamot"],
            8: ["Wild Bergamot"],
        })

    def test_never_one_in_the_design_a_non_native_or_an_unrecorded_bloom(self):
        names = {n for ns in self._would().values() for n in ns}
        self.assertNotIn("Fireweed", names, "it is in the design already")
        self.assertNotIn("Garden Lupin", names, "not native by the design's rule")
        self.assertNotIn("Sandbar Willow", names,
                         "no recorded bloom: the scene's summer is a drawing")

    def test_a_month_names_at_most_the_limit(self):
        self.assertEqual(self._would(limit=1)[5], ["Golden Alexanders"])
        self.assertEqual(scene3d_tour.WOULD_LIMIT, 3)

    def test_the_plan_reads_the_scene_and_the_designs_native_rule(self):
        """Every placed plant is in the design, standing yet or not; native
        is ``design_native.rule`` at the pin."""
        scene = {"plants": [{"plant_id": 2}, {"plant_id": None}]}
        plan = scene3d_tour.plan([1, 2, 4], [7], scene,
                                 {"latitude": 53.5461, "longitude": -113.4938},
                                 get_plant=_ROWS.get)
        self.assertEqual(plan["months"], [7])
        self.assertEqual(plan["would"], {7: ["Wild Bergamot"]})
        self.assertTrue(plan["recorded"])
        self.assertFalse(scene3d_tour.plan([], [], scene, {},
                                           get_plant=_ROWS.get)["recorded"])

    def test_the_plan_gives_each_name_its_plant_id_in_order(self):
        """V4.09 (F335): Plant one beside each name needs its plant."""
        plan = scene3d_tour.plan([1, 2, 3, 4], [5, 6, 7], {"plants": []},
                                 {"latitude": 53.5461, "longitude": -113.4938},
                                 get_plant=_ROWS.get)
        for m, names in plan["would"].items():
            with self.subTest(month=m):
                self.assertEqual([_ROWS[i]["common_name"]
                                  for i in plan["would_ids"][m]], names)


class _Spy:
    def __init__(self, value=None):
        self.calls, self.now = [], value

    def __getattr__(self, name):
        def record(*args):
            self.calls.append((name,) + args)
            if name == "setValue":
                self.now = args[0]
            return self.now if name in ("value", "isChecked") else None
        return record


class _Window:
    """What the glue reads and writes on ``Scene3DWindow``."""

    def __init__(self, months, month, *, touring=True):
        self._tour_months = months
        self._month = _Spy(month)
        self._tour_btn = _Spy(touring)
        self._flying = _Spy(True)          # the flight (V4.03)
        self._tour_timer = _Spy()
        self.viewer = _Spy()
        self._scene = {"plants": []}

    def _site_config(self):
        return {}


class TheWindowFollowsTheViewer(unittest.TestCase):

    def test_asked_for_the_next_month_it_moves_on_and_restarts_the_stall(self):
        win = _Window([4, 5, 9], 5)
        scene3d_tour_flow.on_next(win)
        self.assertEqual(win._month.now, 9)
        self.assertIn(("start", scene3d_tour_flow.STALL_MS), win._tour_timer.calls)

    def test_with_the_tour_off_a_late_ask_changes_nothing(self):
        win = _Window([4, 5, 9], 5, touring=False)
        scene3d_tour_flow.on_next(win)
        self.assertEqual(win._month.now, 5)

    def test_the_plan_goes_to_the_viewer_and_its_months_are_kept(self):
        win = _Window([], 6)
        scene3d_tour_flow.push_plan(win, [], [6, 7])
        self.assertEqual(win._tour_months, [6, 7])
        (name, plan), = win.viewer.calls
        self.assertEqual(name, "set_tour_plan")
        self.assertEqual(plan, {"months": [6, 7], "would": {6: [], 7: []},
                                "would_ids": {6: [], 7: []},
                                "recorded": True})

    def test_a_plan_that_fails_still_tours_the_flight_months(self):
        win = _Window([], 6)
        with unittest.mock.patch.object(scene3d_tour, "plan",
                                        side_effect=RuntimeError("no catalogue")):
            scene3d_tour_flow.push_plan(win, [1], [8, 6])
        self.assertEqual(win.viewer.calls,
                         [("set_tour_plan", {"months": [6, 8], "would": {},
                                             "recorded": True})])

    def test_the_window_no_longer_moves_the_month_on_a_clock(self):
        """The four-second timer is gone: the stall timer is single-shot and
        long, and the window answers the viewer's ask."""
        self.assertGreaterEqual(scene3d_tour_flow.STALL_MS, 60_000)
        src = (_ROOT / "src" / "scene3d_tour_flow.py").read_text(encoding="utf-8")
        self.assertIn("setSingleShot(True)", src)
        window = (_ROOT / "src" / "scene3d_window.py").read_text(encoding="utf-8")
        self.assertIn("bridge.tour_next.connect(self._on_tour_next)", window)
        self.assertNotIn("start(4000)", window)


_STUBS = r"""
var window = {};
function V(x, y, z) { this.x = x; this.y = y; this.z = z; }
V.prototype.distanceTo = function (o) {
  return Math.hypot(this.x - o.x, this.y - o.y, this.z - o.z); };
V.prototype.clone = function () { return new V(this.x, this.y, this.z); };
var camera = {position: new V(0, 0, 0)};
var sceneMonth = 7, beeBeacons = [], beeAuto = null, tourMode = false;
var beeMode = true;
var beeLamps = null;                    // the lit ones, where one of each kind is (V5.27)
function soughtFlowers() { return beeLamps || beeBeacons; }
var _MONTHS3 = ['', 'January', 'February', 'March', 'April', 'May', 'June',
  'July', 'August', 'September', 'October', 'November', 'December'];
var _esc = function (s) { return String(s); };
function updateBeeHud() {}
var asked = [];
var _bridge = {tourNext: function () { asked.push(sceneMonth); }};
function beacon(key, pid, x) {
  return {key: key, pid: pid, name: 'Plant ' + pid, pos: new V(x, 0, 0)}; }
// The autopilot reaches its flower and drinks from it (collectBeacon).
function arrive() {
  var b = beeBeacons.filter(function (x) { return x.key === beeAuto.key; })[0];
  camera.position = b.pos.clone(); beeAuto = null; tourCollected(b);
}
"""


def _tour_run(scenario: str):
    return run_node(_STUBS + _TOUR_JS.read_text(encoding="utf-8") + scenario)


@skip_without_node
class TheViewerPacesTheTour(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.out = _tour_run(r"""
          window.permaSetBeeTour(true);
          window.permaSetTourPlan({months: [7, 8],
                                   would: {8: ['Wild Bergamot', 'Fireweed']}});
          // Two kinds in flower: three flowers of the first near, one far.
          beeBeacons = [beacon('a', 1, 2), beacon('b', 1, 3), beacon('c', 1, 4),
                        beacon('d', 2, 20)];
          var out = {targets: []};
          tourStep(0); out.targets.push(beeAuto.key); arrive();
          out.hud_half = tourHud('🐝', 'Bee', '');
          tourStep(10); out.targets.push(beeAuto.key); arrive();
          tourStep(20); out.left = beeAuto;
          out.hud_done = tourHud('🐝', 'Bee', '');
          tourStep(1020); out.asked_early = asked.slice();
          tourStep(1620); out.asked = asked.slice();
          tourStep(9020); out.asked_once = asked.slice();
          // August: nothing in flower for it here.
          sceneMonth = 8; beeBeacons = [];
          out.hud_empty = tourHud('🐝', 'Bee', '');
          tourStep(30000); tourStep(34000); out.asked_empty_early = asked.slice();
          tourStep(35100); out.asked_empty = asked.slice();
          // A creature out in June alone goes round June again.
          window.permaSetBeeTour(true);
          window.permaSetTourPlan({months: [6], would: {}});
          sceneMonth = 6; asked = []; camera.position = new V(0, 0, 0);
          beeBeacons = [beacon('e', 3, 2)];
          tourStep(40000); arrive(); tourStep(40010);
          out.hud_single = tourHud('🐝', 'Bee', '');
          tourStep(41700); out.single_asked = asked.slice();
          tourStep(41710); out.single_again = beeAuto && beeAuto.key;
          // One of each kind lit: to those, though another is nearer (V5.27).
          window.permaSetBeeTour(true); sceneMonth = 5; beeAuto = null;
          camera.position = new V(0, 0, 0);
          beeBeacons = [beacon('near', 1, 1), beacon('lit', 1, 6)];
          beeLamps = [beeBeacons[1]];
          tourStep(50000); out.lit = beeAuto.key; beeLamps = null; beeAuto = null;
          // No flight season recorded: every month, and January says why.
          window.permaSetTourPlan({months: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12],
                                   would: {}, recorded: false});
          sceneMonth = 1; beeBeacons = [];
          out.hud_unrecorded = tourHud('🐝', 'Bee', '');
          console.log(JSON.stringify(out));""")

    def test_one_flower_of_each_kind_nearest_first(self):
        """Not the two other flowers of the first kind, which are nearer."""
        self.assertEqual(self.out["targets"], ["a", "d"])
        self.assertIsNone(self.out["left"])
        self.assertIn("kinds in flower visited 1/2", self.out["hud_half"])

    def test_it_goes_to_the_one_that_is_lit_of_a_kind(self):
        self.assertEqual(self.out["lit"], "lit")

    def test_it_asks_for_the_next_month_once_after_the_last_kind(self):
        self.assertIn("all 2 kinds in flower for 🐝 Bee visited. On to August",
                      self.out["hud_done"])
        self.assertEqual(self.out["asked_early"], [])
        self.assertEqual(self.out["asked"], [7])
        self.assertEqual(self.out["asked_once"], [7])

    def test_a_month_with_nothing_for_it_says_so_then_moves_on(self):
        hud = self.out["hud_empty"]
        self.assertIn("<b>August</b>", hud)
        self.assertIn("nothing it drinks from is in flower here", hud)
        self.assertIn("Planted, <b>Wild Bergamot</b> or <b>Fireweed</b> would be",
                      hud)
        self.assertIn("On to July", hud)
        self.assertEqual(self.out["asked_empty_early"], [7],
                         "it waits long enough for the line to be read")
        self.assertEqual(self.out["asked_empty"], [7, 8])

    def test_an_unrecorded_season_is_said(self):
        hud = self.out["hud_unrecorded"]
        self.assertIn("Its flight season is not recorded, so the tour visits "
                      "every month.", hud)
        self.assertIn("On to February", hud)
        self.assertNotIn("not recorded", self.out["hud_empty"])

    def test_a_creature_out_in_one_month_goes_round_it_again(self):
        self.assertIn("It flies only in June.", self.out["hud_single"])
        self.assertEqual(self.out["single_asked"], [])
        self.assertEqual(self.out["single_again"], "e")


@skip_without_node
class PlantOneFromTheToursEmptyMonth(unittest.TestCase):
    """V4.09 (F335): an empty month's plants each with Plant one, where the
    window can put one on the trowel, and the tour waits while someone is on
    the hint."""

    def _run(self, scenario):
        return _tour_run(r"""
          var held = false;
          var hint = {classList: {contains: function () { return true; }},
                      matches: function () { return held; },
                      contains: function () { return false; }};
          // Declared after the chunk ran (var is hoisted, so its load-time
          // style block saw no document), read by tourHeld at call time.
          document = {getElementById: function () { return hint; },
                      activeElement: null};
          window.permaSetBeeTour(true);
          window.permaSetTourPlan({months: [7, 8],
                                   would: {8: ['Wild Bergamot', 'Fireweed']},
                                   would_ids: {8: [41, 17]}});
          sceneMonth = 8; beeBeacons = [];
        """ + scenario + "\nvar document;")

    def test_each_name_has_a_button_with_its_plant(self):
        out = self._run(r"""
          window.permaEditReady = function () { return true; };
          console.log(JSON.stringify(tourHud('🐝', 'Bee', '')));""")
        self.assertIn('data-plant-one="41"', out)
        self.assertIn('data-plant-one="17"', out)
        self.assertLess(out.index('"41"'), out.index('"17"'), "in the names' order")
        self.assertIn('aria-label="Plant one Wild Bergamot"', out)

    def test_no_button_where_nothing_can_plant(self):
        out = self._run("console.log(JSON.stringify(tourHud('🐝', 'Bee', '')));")
        self.assertNotIn("data-plant-one", out)
        self.assertIn("Planted, <b>Wild Bergamot</b> or <b>Fireweed</b> would be",
                      out)

    def test_the_tour_waits_while_the_pointer_is_on_the_hint(self):
        out = self._run(r"""
          tourStep(1000); held = true; tourStep(7000); tourStep(20000);
          var waited = asked.slice();
          held = false; tourStep(24000); var early = asked.slice();
          tourStep(25100);
          console.log(JSON.stringify([waited, early, asked]));""")
        waited, early, after = out
        self.assertEqual(waited, [], "held: no next month")
        self.assertEqual(early, [], "the full wait again once let go")
        self.assertEqual(after, [8])


if __name__ == "__main__":                         # pragma: no cover
    unittest.main()

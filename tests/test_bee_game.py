"""
tests/test_bee_game.py — the bee game's two small fixes (V3.78, F282), and
its hint for each way the flowers are lit (V5.27, F565).

The owner: pressing *Fly* left the keyboard on the button, so W, A, S and D
went to the toolbar until the 3D view was clicked; and nothing said what the
glowing orbs were. Entering the fly view (and the walk, which had the same
fault) now gives the view the keyboard, and the hint says what an orb is until
the first one is drunk from.
"""

import os
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import run_node, skip_without_node  # noqa: E402

_FLY = Path(__file__).resolve().parent.parent / "html" / "scene3d" / "06-fly.js"


def _webengine():
    try:
        import PyQt6.QtWebEngineWidgets                         # noqa: F401
        return True
    except Exception:                                          # noqa: BLE001
        return False


class _FakeView:
    def __init__(self):
        self.js, self.focused = [], 0

    def run_js(self, code):
        self.js.append(code)

    def setFocus(self, *_reason):
        self.focused += 1


@unittest.skipUnless(_webengine(), "PyQt6-WebEngine not installed")
class TheViewTakesTheKeyboard(unittest.TestCase):

    def test_flying_takes_it_and_landing_does_not(self):
        from src.map3d_widget import Map3DWidget
        v = _FakeView()
        Map3DWidget.set_bee_mode(v, True)
        self.assertEqual(v.focused, 1)
        Map3DWidget.set_bee_mode(v, False)
        self.assertEqual(v.focused, 1)
        self.assertEqual(len(v.js), 2)

    def test_walking_takes_it_too(self):
        from src.map3d_widget import Map3DWidget
        v = _FakeView()
        Map3DWidget.set_walk_mode(v, True)
        Map3DWidget.set_walk_mode(v, False)
        self.assertEqual(v.focused, 1)


def _hud(got: int, total: int, lights: str = "all", hosts: int = 0) -> str:
    """Run the viewer's own updateBeeHud with the scene stubbed: ``total``
    flowers, or with one of each kind lit that many kinds, ``got`` of them
    drunk from, and ``hosts`` plants that its caterpillars eat."""
    src = _FLY.read_text(encoding="utf-8")
    hud = re.search(r"// ── nectar HUD.*?(?=\n// The overlay tint)", src, re.S)
    assert hud, "the nectar HUD section moved"
    stubs = """
// V4.09: the hint takes the mouse only on the tour's empty month (classList).
var el = { innerHTML: '', classList: { remove: function () {} } };
var document = { getElementById: function () { return el; } };
function V(x, z) { return { x: x, y: 0, z: z,
  distanceTo: function (o) { return Math.hypot(o.x - x, o.z - z); } }; }
var camera = { position: V(0, 0) };
var beeMode = true, beeMsg = '', beeMsgUntil = 0, beeKind = 'bee',
    beeLabel = 'Two-spotted bumble bee', beeHosts = [], tourMode = false,
    beeTargetIds = new Set(['1']), beeHostIds = new Set(), beeYaw = 0,
    beeVisited = new Set(), sceneMonth = 6,
    _MONTHS3 = ['', 'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul'];
function _esc(s) { return String(s); }
var beeBeacons = [], beeLights = '%s', beeLamps = [], many = %d;
if (many) { beeHosts = [{ pos: V(1, 1) }]; beeHostIds.add('9'); }
for (var i = 0; i < %d; i++)
  (beeLights === 'one' ? beeLamps : beeBeacons).push({ name: 'f' + i, pos: V(3 + i, -4), visited: i < %d });
// (Two more of the first kind, which are not lit and not counted.)
if (beeLights === 'one') beeBeacons = beeLamps.concat([{ name: 'f0', pos: V(1, 0) }, { name: 'f0', pos: V(2, 0) }]);
""" % (lights, hosts, total, got)
    sought = re.search(r"function soughtFlowers\(\).*?\n}\n", src, re.S)
    assert sought, "what a flight counts moved"
    stubs += sought.group(0)
    script = stubs + hud.group(0) + "\nupdateBeeHud(0);\n" \
        "console.log(JSON.stringify(el.innerHTML));"
    return run_node(script)


@skip_without_node
class TheOrbsAreExplained(unittest.TestCase):

    def test_said_before_the_first_drink(self):
        line = _hud(0, 3)
        self.assertIn("glowing orbs are its flowers in bloom", line)
        self.assertIn("Nectar 0/3", line)

    def test_not_repeated_once_it_has_drunk(self):
        line = _hud(1, 3)
        self.assertNotIn("glowing orbs", line)
        self.assertIn("Nectar 1/3", line)

    def test_with_one_of_each_kind_lit_it_counts_the_kinds(self):
        """V5.27. And the arrow is to the nearest that is lit, 5 m off, not to
        the flower a metre away that is not."""
        line = _hud(0, 3, "one")
        self.assertIn("One of each kind it drinks from is lit", line)
        self.assertIn("Kinds of flower 0/3", line)
        self.assertIn("nearest 5 m", line)
        self.assertNotIn("is lit", _hud(1, 3, "one"))
        self.assertIn("All 3 kinds visited!", _hud(3, 3, "one"))
        self.assertIn("All 1 kind visited!", _hud(1, 1, "one"))
        self.assertIn("All 3 blooms visited!", _hud(3, 3))

    def test_with_none_lit_it_does_not_speak_of_a_light(self):
        line = _hud(0, 3, "none", hosts=1)
        self.assertIn("Its flowers in bloom are not lit: fly into one to drink", line)
        self.assertIn("Nectar 0/3", line)
        self.assertNotIn("orb", line)
        self.assertNotIn("green", line)
        self.assertIn("green = caterpillar host", _hud(0, 3, "one", hosts=1))


if __name__ == "__main__":
    unittest.main()

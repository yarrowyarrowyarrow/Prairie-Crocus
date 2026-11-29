"""
tests/test_bee_game.py — the bee game's two small fixes (V3.78, F282).

The owner: pressing *Fly* left the keyboard on the button, so W, A, S and D
went to the toolbar until the 3D view was clicked; and nothing said what the
glowing orbs were. Entering the fly view (and the walk, which had the same
fault) now gives the view the keyboard, and the hint says what an orb is until
the first one is drunk from.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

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


def _node():
    return shutil.which("node") or shutil.which("nodejs")


def _hud(got: int, total: int) -> str:
    """Run the viewer's own updateBeeHud with the scene stubbed."""
    src = _FLY.read_text(encoding="utf-8")
    hud = re.search(r"// ── nectar HUD.*?(?=\n// The overlay tint)", src, re.S)
    assert hud, "the nectar HUD section moved"
    stubs = """
var el = { innerHTML: '' };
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
var beeBeacons = [];
for (var i = 0; i < %d; i++)
  beeBeacons.push({ name: 'f' + i, pos: V(3 + i, -4), visited: i < %d });
""" % (total, got)
    script = stubs + hud.group(0) + "\nupdateBeeHud(0);\n" \
        "console.log(JSON.stringify(el.innerHTML));"
    proc = subprocess.run([_node(), "-"], input=script, capture_output=True,
                          text=True, timeout=60, encoding="utf-8")
    if proc.returncode != 0:
        raise AssertionError(proc.stderr)
    return json.loads(proc.stdout)


@unittest.skipIf(_node() is None, "no node binary")
class TheOrbsAreExplained(unittest.TestCase):

    def test_said_before_the_first_drink(self):
        line = _hud(0, 3)
        self.assertIn("glowing orbs are its flowers in bloom", line)
        self.assertIn("Nectar 0/3", line)

    def test_not_repeated_once_it_has_drunk(self):
        line = _hud(1, 3)
        self.assertNotIn("glowing orbs", line)
        self.assertIn("Nectar 1/3", line)


if __name__ == "__main__":
    unittest.main()

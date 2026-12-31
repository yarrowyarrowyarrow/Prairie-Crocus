"""
tests/test_hint_fold.py — the mode's instructions fold to the corner (V4.37,
F377).

The owner, 19 December 2026: "When I open "fly as", the instructions should
be minimizable, the whole tab can be minimized to the corner to no block the
view of the bee visually." ``html/hint_fold_probe.html`` drives the real
viewer page in headless Chromium at the window's size and beside the map: the
hint with its −, folded to a chip in the corner, the hint rewritten as the fly
view rewrites it, the chip and the H key opening it, and a line that asks for
an answer opening a folded hint. The source is held without Chromium below.
"""

import html
import json
import os
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import SWIFTSHADER, headless_dom   # noqa: E402
from tests.test_boundary_press import _find_chromium   # noqa: E402
from tests.test_scene3d_render import fail_on_viewer_errors   # noqa: E402

_ROOT = Path(__file__).resolve().parent.parent
_CHUNK = _ROOT / "html" / "scene3d" / "28f-hint-fold.js"


def _run_probe():
    proc = headless_dom("hint_fold_probe.html", *SWIFTSHADER, budget=30000)
    fail_on_viewer_errors(proc.stdout)
    match = re.search(r"MEASURED (\{.*?\})</title>", proc.stdout, re.S)
    if not match:
        raise unittest.SkipTest(
            "the probe never reported — Chromium could not load the page "
            f"(chromium exit {proc.returncode})")
    got = json.loads(html.unescape(match.group(1)))
    if "error" in got:
        raise AssertionError("hint fold probe: " + got["error"])
    return got


@unittest.skipIf(_find_chromium() is None,
                 "no Chromium binary (set CHROME= to run this gate)")
class TheHintFolds(unittest.TestCase):
    m = None

    @classmethod
    def setUpClass(cls):
        cls.m = _run_probe()

    def _sizes(self):
        self.assertEqual([s["viewport"] for s in self.m["sizes"]],
                         [[960, 700], [446, 531]])
        return self.m["sizes"]

    def test_look_has_neither(self):
        for s in self._sizes():
            self.assertEqual(s["look"], {"fold": None, "chip": None})

    def test_open_it_has_a_button_big_enough_on_its_corner(self):
        for s in self._sizes():
            hint, fold = s["open"]["hint"], s["open"]["fold"]
            self.assertIsNone(s["open"]["chip"])
            self.assertGreaterEqual(fold["width"], 24)
            self.assertGreaterEqual(fold["height"], 24)
            # On the hint's top right corner, inside the window.
            self.assertLess(abs(fold["right"] - hint["right"]), 14)
            self.assertLess(fold["top"], hint["top"])
            self.assertGreater(fold["bottom"], hint["top"])
            self.assertLessEqual(fold["right"], s["viewport"][0])
            self.assertIn("H folds this away",
                          hint["words"].replace("\xa0", " "))

    def test_folded_the_middle_of_the_picture_is_clear(self):
        """The point of it: the insect you fly as is drawn at the bottom
        middle, where the hint was."""
        for s in self._sizes():
            f = s["folded"]
            self.assertTrue(f["body"])
            self.assertIsNone(f["hint"])
            self.assertIsNone(f["fold"])
            chip = f["chip"]
            self.assertLess(chip["right"], s["viewport"][0] / 3,
                            "the chip is in the corner")
            self.assertLess(chip["width"], 160)
            self.assertGreaterEqual(chip["height"], 24)
            self.assertGreaterEqual(chip["font_px"], 12)
            # In the corner's column, with the note and the creature chips.
            self.assertGreaterEqual(chip["left"], f["corner"]["left"])
            self.assertLessEqual(chip["bottom"], f["corner"]["bottom"])

    def test_it_stays_folded_when_the_fly_view_writes_it_again(self):
        for s in self._sizes():
            self.assertIsNone(s["rewritten"]["hint"])
            self.assertIsNotNone(s["rewritten"]["chip"])

    def test_the_chip_and_h_open_it(self):
        for s in self._sizes():
            self.assertEqual(s["chip_click"], {"hint": True, "chip": False})
            self.assertEqual(s["key_once"], {"hint": False, "chip": True})
            self.assertEqual(s["key_twice"], {"hint": True, "chip": False})

    def test_h_is_not_taken_where_no_hint_shows(self):
        for s in self._sizes():
            self.assertFalse(s["key_in_look"]["taken"])

    def test_a_line_that_asks_opens_it(self):
        """The tour's empty month offers buttons in the hint: folded, they
        could not be pressed."""
        for s in self._sizes():
            self.assertEqual(s["asked"], {"hint": True, "chip": False})

    def test_the_choice_is_kept(self):
        for s in self._sizes():
            self.assertIn(s["kept"]["stored"], ("1", "unreadable"))

    def test_the_chip_says_what_changes_while_flying(self):
        self.assertEqual(self._sizes()[0]["chip_words"],
                         ["🚶 How to walk", "🐝 How to fly", "🦋 3/14 ↗",
                          "🐝 14/14"])


class TheSourceSaysSo(unittest.TestCase):

    def test_the_viewer_loads_the_chunk_before_the_camera(self):
        chunks = (_ROOT / "html" / "scene3d" / "chunks.js").read_text(
            encoding="utf-8")
        self.assertIn("'scene3d/28f-hint-fold.js'", chunks)
        self.assertLess(chunks.index("28f-hint-fold.js"),
                        chunks.rindex("29-camera.js"))
        self.assertLess(chunks.index("'scene3d/08-modes.js'"),
                        chunks.index("'scene3d/28f-hint-fold.js'"))

    def test_the_fold_is_on_the_dark_surface_and_big_enough(self):
        src = _CHUNK.read_text(encoding="utf-8")
        self.assertIn("rgba(18,28,20,.86)", src)
        self.assertIn("min-width: 24px; min-height: 24px", src)
        self.assertIn("font: 13px", src)

    def test_h_is_bound_once_in_the_viewer(self):
        """Bind a key once: nothing else in the viewer takes H."""
        found = []
        for path in sorted((_ROOT / "html" / "scene3d").glob("*.js")):
            if "'KeyH'" in path.read_text(encoding="utf-8"):
                found.append(path.name)
        self.assertEqual(found, ["28f-hint-fold.js"])

    def test_the_fly_view_says_the_key(self):
        fly = (_ROOT / "html" / "scene3d" / "06-fly.js").read_text(
            encoding="utf-8")
        self.assertIn("<b>H</b>&nbsp;folds&nbsp;this&nbsp;away", fly)


if __name__ == "__main__":
    unittest.main()

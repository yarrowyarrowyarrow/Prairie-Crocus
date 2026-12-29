"""
tests/test_presentation_still.py — F69, the 3D view as an image in a document.

What a picture of the 3D view has to know, without Qt: its size on paper, and
the cameras a page of several pictures may ask the viewer for, which have to be
there at both ends. (Until V5.13 this file held a list of moments made from the
docent's script, handing in a script of its own; the app's was never made, and
every test passed: F485. ``tests/test_scene3d_picture.py`` presses the button.)
"""

import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src import presentation_still as ps

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class TestHowLargeItIs(unittest.TestCase):
    def test_a_view_keeps_its_shape(self):
        """What is saved is what was on the screen, not a slice of it."""
        for size in ((960, 610), (1920, 940), (450, 700), (1366, 1366)):
            w, h = ps.view_size(*size)
            self.assertEqual(max(w, h), ps.PRINT_WIDTH_PX, size)
            self.assertAlmostEqual(w / h, size[0] / size[1], delta=0.01)
            self.assertLessEqual(max(w, h), 2048,
                                 "permaSnapshot clamps each edge to 2048")

    def test_a_window_with_no_size_yet_is_no_fault(self):
        self.assertEqual(ps.view_size(0, 0), (ps.PRINT_WIDTH_PX,) * 2)

    def test_render_request_asks_for_print_resolution(self):
        req = ps.render_request({"year": 5, "month": 7, "camera": "sidewalk"})
        self.assertEqual((req["year"], req["month"], req["camera"]),
                         (5, 7, "sidewalk"))
        self.assertGreaterEqual(req["width"] * req["pixel_ratio"], 2400,
                                "a page image needs ~300 dpi across ~10 inches")
        self.assertLessEqual(req["width"], 2048,
                             "permaSnapshot clamps each edge to 2048")
        self.assertGreater(req["pixel_ratio"], 1,
                           "without an explicit ratio the capture's real size "
                           "depends on the display the app happens to be on")


class TestViewerContract(unittest.TestCase):
    """The presets have to exist at both ends, or a camera asked for is the
    default one, and nothing says so."""

    def _read(self, rel):
        with open(os.path.join(_ROOT, rel), encoding="utf-8") as fh:
            return fh.read()

    def test_viewer_implements_every_preset(self):
        src = self._read("html/scene3d/08-modes.js")
        self.assertIn("permaSetCameraPreset", src)
        table = re.search(r"const _CAMERA_PRESETS = \{(.*?)\n\};", src, re.S)
        self.assertIsNotNone(table, "08-modes.js lost _CAMERA_PRESETS")
        have = set(re.findall(r"^\s{2}(\w+):\s*\{", table.group(1), re.M))
        missing = set(ps.CAMERA_PRESETS) - have
        self.assertFalse(
            missing,
            f"src/presentation_still.py offers {sorted(missing)} but the viewer "
            f"implements {sorted(have)}: a panel asking for one of those would "
            f"silently render from the default camera")

    def test_docent_beats_only_use_cameras_the_viewer_knows(self):
        """The scripting API hands the beats out (``docent_script``)."""
        src = self._read("src/docent.py")
        used = set(re.findall(r'camera="(\w+)"', src))
        self.assertTrue(used, "docent.py stopped naming cameras on its beats")
        self.assertFalse(used - set(ps.CAMERA_PRESETS))


if __name__ == "__main__":
    unittest.main()

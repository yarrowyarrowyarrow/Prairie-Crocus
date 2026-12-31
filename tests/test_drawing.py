"""
tests/test_drawing.py — what is drawn corner by corner (V5.13, F436).

A use test of the whole app drew beds that lost corners. Each tool's elastic
line was taken off the map and made anew at every move of the mouse, and it took
clicks, so what lay under a press was gone before the release and the browser
sent no click: with a hand that moves one pixel between the two, a bed kept three
of seven corners. It is html/map/05i-drawing.js's now, one line moved for every
tool, taking no clicks. ``html/drawing_probe.html`` drives the real map and keeps
the browser's own rule about a press; the rest is the window's half
(``src/drawing_flow.py``): Ctrl+Z while something is half drawn.
"""

import json
import pathlib
import unittest

from tests._support import run_node, skip_without_node
from tests.test_boundary_press import _run_probe
from tests.test_scene3d_render import _find_chromium

_MAP = pathlib.Path(__file__).resolve().parent.parent / "html" / "map"


@unittest.skipIf(_find_chromium() is None,
                 "no Chromium binary (set CHROME= to run this gate)")
class DrawingOnTheMap(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.m = _run_probe("drawing_probe.html")

    def setUp(self):
        self.assertNotIn("error", self.m, self.m.get("error"))

    def test_no_corner_is_lost(self):
        self.assertEqual(self.m["kept"], dict.fromkeys(
            ("bed", "outline", "fence", "fill", "contour"), 7))

    def test_nothing_drawn_while_drawing_takes_a_click(self):
        self.assertEqual(self.m["takes_clicks"], [])
        self.assertFalse(self.m["row_takes_clicks"])

    def test_each_way_of_closing_an_area(self):
        for tool, ways in self.m["closes"].items():
            for how, got in ways.items():
                with self.subTest(tool, how=how):
                    if how == "quick second":      # the double-click's to finish
                        self.assertEqual((got["sent"], got["corners"]), ([], 4))
                        continue
                    self.assertEqual(got["sent"], [4])
                    self.assertEqual((got["mode"], got["left"]), ("none", 0))
                    # The click that finished it is not one on the outline
                    # under it, nor on what was just drawn.
                    self.assertFalse(got["editing"])
                    self.assertFalse(got["zoomed"])

    def test_the_words_beside_the_pointer(self):
        none, one, two, three, closing = self.m["words"]
        side = f"{self.m['metres']['side']:.1f} m"
        self.assertEqual((none["says"], none["hint"]), ("", "Click the first corner"))
        self.assertEqual((one["says"], one["hint"]), (side, ""))
        self.assertRegex(two["says"], r"^\d+\.\d m · [\d.]+ m²$")
        self.assertEqual(three["hint"], "Click the first corner to finish")
        self.assertEqual(closing["hint"], "Click to finish")
        self.assertIn(f"{self.m['metres']['three']:.0f}"[:3], closing["says"])
        for said in self.m["words"]:
            self.assertGreaterEqual(said["size"], 12)
            self.assertEqual(said["takes"], "none")
        self.assertRegex(self.m["line"]["says"], r"^\d+\.\d m · \d+\.\d m in all$")
        self.assertEqual(self.m["line"]["hint"], "Double-click to finish")
        self.assertIsNone(self.m["after"])

    def test_half_way_round(self):
        got = self.m["half_way"]
        self.assertEqual(self.m["told"], [1, 2, 3, 2])
        self.assertEqual(got["back"], [True, 2, 2])
        self.assertEqual(got["redrawn"], ["shape", 2, "bed"],
                         "a redraw put down the tool in hand")
        self.assertEqual(got["again"], 2, "pressing Draw again lost the corners")
        self.assertEqual((got["other"], got["dots"], got["nothing"]), (0, 0, False))

    def test_an_outlines_colour(self):
        colours = self.m["colours"]
        self.assertEqual(colours[0], "green")
        self.assertEqual(colours[-1], "red")
        self.assertEqual(len(set(colours)), 12)
        self.assertEqual(self.m["next_design"], "green")

    def test_esc_and_the_next_design(self):
        self.assertEqual(self.m["esc"], [1, 1, "none", True])
        self.assertEqual(self.m["turn"], 0)

    def test_the_wheel_zooms_over_a_tree_as_anywhere(self):
        """F455: it made the tree wider instead and said nothing, over a crown
        the City's LiDAR had measured. ``[the map zoomed, metres of radius]``."""
        self.assertEqual(self.m["wheel"], {"alone": [True, 0],
                                           "shift": [False, 0.5]})

    def test_what_a_press_would_do_is_said_only_when_it_would(self):
        """With a tool in the hand a press draws. The house's card said "Click
        to edit outline" over the ground a bed was being drawn on."""
        self.assertIn("Click to edit outline", self.m["tips"].pop("idle"))
        self.assertEqual(self.m["tips"],
                         {"bed": False, "outline": False, "fence": False})

    def test_no_frame_round_what_the_mouse_pressed(self):
        self.assertEqual(self.m["frame"]["mouse"], "none")
        self.assertNotEqual(self.m["frame"]["keyboard"], "none")


@skip_without_node
class TheSameToolAgain(unittest.TestCase):
    """Whether arming the map again goes on with the corners that are down."""

    CASES = (
        (True, "boundary", None, "boundary", None),
        (True, "fill", {"_fillMode": True}, "fill", None),
        (True, "shape", {"kind": "bed", "raised": 0}, "shape",
         {"kind": "bed", "raised": 0.3}),
        (True, "hedgerow", {"style": "fence", "kind": "fence"}, "hedgerow",
         {"style": "fence", "kind": "fence", "fence_kind": "rail"}),
        (False, "shape", {"kind": "bed"}, "shape", {"kind": "pond"}),
        (False, "shape", {"kind": "bed"}, "shape",
         {"kind": "bed", "place": "rectangle"}),
        (False, "shape", {"kind": "bed"}, "boundary", None),
        (False, "boundary", None, "none", None),
    )

    def test_it(self):
        script = (_MAP / "05i-drawing.js").read_text(encoding="utf-8")
        got = run_node(script + "\nconsole.log(JSON.stringify(%s.map(function (c) {"
                       "return sameToolAgain(c[1], c[2], c[3], c[4]); })));"
                       % json.dumps(self.CASES))
        self.assertEqual(got, [c[0] for c in self.CASES])


if __name__ == "__main__":
    unittest.main()

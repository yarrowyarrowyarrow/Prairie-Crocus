"""
tests/test_web_on_the_map.py — the relationship web hovered and clicked under
the plants (V3.85, F214).

The web is drawn in a pane under the plants (the owner, V3.77: keep it there),
and the plants' canvas covers every pane below its own, so from the first
plant on the web's animals, halos and lines heard nothing: no tooltip, no
fading, no popup, while its legend said "Click any plant or animal for
detail." The map now asks the web first (``relationshipAt``,
``html/map/07-network.js``), as it asks the boundary and the lines. These run
the real map page in headless Chromium (``html/web_probe.html``) with a plant
drawn, so the canvas is what is under the pointer, and check the source wiring.
"""

import os
import pathlib
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests.test_scene3d_render import _find_chromium  # noqa: E402

_MAP = pathlib.Path(__file__).resolve().parent.parent / "html" / "map"


class TheMapAsksTheWeb(unittest.TestCase):
    def test_click_and_hover_go_to_the_web_first(self):
        src = (_MAP / "02-boundary.js").read_text(encoding="utf-8")
        click = src.index("function boundaryClicked")
        self.assertLess(src.index("relationshipClicked(e)", click),
                        src.index("lineClicked(e)", click))
        hover = src.index("function boundaryHover")
        self.assertIn("relationshipHover(e)", src[hover:hover + 200])

    def test_the_web_stays_under_the_plants(self):
        """The owner's V3.77 decision: routed, not lifted over the plants."""
        src = (_MAP / "07-network.js").read_text(encoding="utf-8")
        self.assertIn("p.style.zIndex = 385", src)


@unittest.skipIf(_find_chromium() is None,
                 "no Chromium binary (set CHROME= to run this gate)")
class OnTheRealMap(unittest.TestCase):
    m = None

    @classmethod
    def setUpClass(cls):
        from tests.test_boundary_press import _run_probe
        cls.m = _run_probe("web_probe.html")

    def setUp(self):
        self.assertNotIn("error", self.m, self.m.get("error"))

    def test_the_canvas_does_cover_the_web(self):
        """The condition the rest is about."""
        self.assertEqual(self.m["under_chip"], "CANVAS")
        self.assertEqual(self.m["click_chip"], "CANVAS")

    def test_hovering_an_animal_names_it_and_fades_the_rest(self):
        self.assertEqual(self.m["hover"], {"tooltip": True, "bee_line": 0.8,
                                           "moth_line": 0.12})
        self.assertEqual(self.m["away"], {"tooltip": False, "moth_line": 0.8})

    def test_a_line_says_what_it_is(self):
        self.assertTrue(self.m["line_tooltip"])
        self.assertFalse(self.m["line_after"])

    def test_clicking_an_animal_or_a_halo_opens_its_detail(self):
        self.assertTrue(self.m["chip_popup"])
        self.assertEqual(self.m["under_halo"], "CANVAS")
        self.assertTrue(self.m["halo_popup"])

    def test_it_keeps_out_of_the_way_of_a_tool_and_when_hidden(self):
        self.assertFalse(self.m["placing_tooltip"])
        self.assertFalse(self.m["hidden_popup"])
        self.assertIsNone(self.m["cleared"])


if __name__ == "__main__":
    unittest.main()

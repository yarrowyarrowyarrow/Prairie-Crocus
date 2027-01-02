"""
tests/test_graphics_adapt.py — the 3D view on the laptop it is for, in the page
(V3.84, F267).

The V3.43 review's 3D-8: no picture where Chromium blocks the graphics driver,
and a frame rate nobody had measured. These hold, in node, the two rules the
page decides by (what counts as drawn in software; which rung a slow count
takes next), and, in the real viewer in headless Chromium, what each case
looks like: drawn in software (SwiftShader), the note and every rung of the
ladder with what it changed; WebGL off, the error screen's buttons for each
system and mode, and the title a click sets, which is how Python hears it.
"""

import json
import os
import re
import subprocess
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import headless_dom, node  # noqa: E402
from tests.test_scene3d_render import _find_chromium  # noqa: E402

_CHUNK = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(
    __file__))), "html", "scene3d", "28-adapt.js")
_NODE = node()


def _node(expr: str):
    """Evaluate ``expr`` in node with the chunk's pure parts in scope."""
    code = (f"const A = require({json.dumps(_CHUNK)});"
            f"console.log(JSON.stringify({expr}));")
    out = subprocess.run([_NODE, "-e", code], capture_output=True, text=True,
                         timeout=60, encoding="utf-8")
    if out.returncode:
        raise AssertionError(out.stderr)
    return json.loads(out.stdout)


@unittest.skipIf(_NODE is None, "node is not installed")
class TheRules(unittest.TestCase):
    def test_what_counts_as_drawn_in_software(self):
        names = [
            "ANGLE (Google, Vulkan 1.3.0 (SwiftShader Device (Subzero)), "
            "SwiftShader driver)",
            "ANGLE (Mesa, llvmpipe (LLVM 20.1.2 256 bits), OpenGL ES 3.2)",
            "ANGLE (Microsoft, Microsoft Basic Render Driver Direct3D11 "
            "vs_5_0 ps_5_0, D3D11-10.0.19041.1)",
            "ANGLE (Intel, Intel(R) UHD Graphics 620 Direct3D11 vs_5_0 ps_5_0)",
            "ANGLE (Apple, ANGLE Metal Renderer: Apple M1, Unspecified Version)",
            ""]
        got = _node("[" + ",".join(f"A.isSoftwareRenderer({json.dumps(n)})"
                                   for n in names) + "]")
        self.assertEqual(got, [True, True, True, False, False, False])
        # And the app's own question of it, before there is a page (V4.88,
        # src/scene3d_early_flow.py), is the same one.
        from src.graphics_mode import is_software
        names += ["Swarplane 3", "WARP", "a softpipe", "Lavapipe", "SoftWare", None]
        self.assertEqual([is_software(n) for n in names],
                         _node("[" + ",".join(f"A.isSoftwareRenderer({json.dumps(n)})" for n in names) + "]"))

    def test_the_ladder_in_order_each_rung_once(self):
        ctx = {"behind": True, "ratio": 1.5, "soft": True, "map": 3072,
               "ground": True, "quality": 2}
        got = _node("[0,1,2,3,4,5,6,7].map((n) => A.nextRung(10, "
                    f"{json.dumps(ctx)}, A.RUNGS.slice(0, n)))")
        self.assertEqual(got, ["background", "fine_shadows", "pixels", "shadows",
                               "ground", "fewer_pixels", "detail", None])

    def test_the_finer_shadow_is_the_first_to_go(self):
        """V5.12 (F431) made the sun's shadow map two or three times as fine:
        where that is too much for a machine it is as it was before anything
        else is made plainer, and one that is as it was is not taken from."""
        got = _node("[3072, 2048, 1024, 512].map((map) => A.nextRung(10, "
                    "{ratio: 1, soft: true, map: map, ground: true, quality: 1}, []))")
        self.assertEqual(got, ["fine_shadows", "fine_shadows", "shadows", "shadows"])

    def test_but_a_soft_background_goes_before_it(self):
        """V5.45 (F366): in Fly alone, and only where it is being drawn."""
        got = _node("[true, false].map((behind) => A.nextRung(10, "
                    "{behind: behind, ratio: 1, soft: true, map: 3072, ground: true, quality: 1}, []))")
        self.assertEqual(got, ["background", "fine_shadows"])

    def test_detail_waits_for_a_choppy_view(self):
        got = _node("[A.nextRung(18, {ratio: 0.75, soft: false, quality: 1},"
                    " []), A.nextRung(A.DETAIL_FPS - 1, {ratio: 0.75, "
                    "soft: false, quality: 1}, [])]")
        self.assertEqual(got, [None, "detail"])

    def test_a_view_fast_enough_takes_nothing(self):
        got = _node("[A.nextRung(A.SLOW_FPS, {ratio: 1.5, soft: true, "
                    "quality: 2}, []), A.nextRung(60, {ratio: 2, soft: true, "
                    "quality: 2}, [])]")
        self.assertEqual(got, [None, None])

    def test_what_is_already_low_is_skipped_and_stylised_is_the_floor(self):
        got = _node("[A.nextRung(5, {ratio: 0.75, soft: false, quality: 0}, []),"
                    " A.nextRung(5, {ratio: 0.75, soft: false, quality: 1}, [])]")
        self.assertEqual(got, [None, "detail"])


    def test_the_rate_is_that_of_the_middle_frame(self):
        """Until V4.86 it was how many frames came in a while: one long wait
        among good ones, or the loop's own limit, read as a slow computer, and
        a yard was drawn plainer for the rest of the session on a graphics card
        four fifths idle."""
        good = [16.7] * 60
        got = _node("[A.steadyFps([]), A.steadyFps([16, 17]), "
                    f"A.steadyFps({good}), A.steadyFps({good + [900.0, 1400.0]}), "
                    f"A.steadyFps({[33.4] * 30 + [50.0] * 20}), A.steadyFps({[70.0, 90.0, 60.0] * 9}), "
                    "A.steadyFps(new Float32Array([40, 20, 30, 10])), A.SLOW_FPS]")
        self.assertEqual(got[:2], [None, None], "too few to say")
        slow = got[-1]
        self.assertAlmostEqual(got[2], 59.9, 1)
        self.assertEqual(got[3], got[2], "two long waits are two long waits")
        self.assertGreater(got[4], slow, "a quiet view, unevenly drawn")
        self.assertLess(got[5], slow, "one that is slow all the time")
        self.assertEqual(got[6], 40.0, "the two in the middle, between them")


class ThePictureTool(unittest.TestCase):
    def test_a_picture_has_the_detail_it_asked_for(self):
        """However slow the machine: on a busy one the yard's overhead view
        came back Stylised among seventeen that were not (V4.64)."""
        with open(_CHUNK, encoding="utf-8") as fh:
            chunk = fh.read()
        self.assertIn("window.permaAdaptHold = () => { state.held = true; };", chunk)
        timer = chunk[chunk.index("setInterval(() => {"):]
        self.assertIn("if (state.held ||", timer[:timer.index("nextRung(")])
        page = os.path.join(os.path.dirname(_CHUNK), "..", "yard_probe.html")
        with open(page, encoding="utf-8") as fh:
            self.assertIn("w.permaAdaptHold()", fh.read())

    def test_and_so_has_every_page_that_measures(self):
        """V4.66's CI was red on two modules for one tree and one shrub, each
        of which had been measured as the step down was taken. The script every
        such page loads holds it; the page that tests the step loads another."""
        html = os.path.join(os.path.dirname(_CHUNK), "..")
        with open(os.path.join(html, "probe_watch.js"), encoding="utf-8") as fh:
            self.assertIn("w.permaAdaptHold();", fh.read())
        pages = [n for n in sorted(os.listdir(html)) if n.endswith("_probe.html")]
        free = []
        for name in pages:
            with open(os.path.join(html, name), encoding="utf-8") as fh:
                text = fh.read()
            if "scene3d.html" in text and 'src="probe_watch.js"' not in text:
                free.append(name)
        self.assertEqual(free, ["graphics_probe.html"])


def _probe(args: list, query: str) -> dict:
    proc = headless_dom("graphics_probe.html?q=" + query.replace("&", "%26"),
                        "--disable-gpu-sandbox", *args)
    match = re.search(r"MEASURED (\{.*?\})</title>", proc.stdout, re.S)
    if not match:
        raise unittest.SkipTest(
            f"the probe never reported (chromium exit {proc.returncode})")
    got = json.loads(match.group(1).replace("&amp;", "&")
                     .replace("&lt;", "<").replace("&gt;", ">"))
    if "error" in got:
        raise AssertionError(got["error"])
    return got


_SOFTWARE = ["--enable-unsafe-swiftshader", "--use-angle=swiftshader"]
_NO_GL = ["--disable-webgl", "--disable-3d-apis"]


@unittest.skipIf(_find_chromium() is None,
                 "no Chromium binary (set CHROME= to run this gate)")
class DrawnInSoftware(unittest.TestCase):
    m = None

    @classmethod
    def setUpClass(cls):
        cls.m = _probe(_SOFTWARE, "graphics=auto&os=win")

    def test_it_says_what_drew_it_and_that_it_is_slow(self):
        self.assertTrue(self.m["renderer"]["webgl"])
        self.assertTrue(self.m["renderer"]["software"])
        self.assertIn("SwiftShader", self.m["renderer"]["name"])
        self.assertTrue(self.m["title"].startswith("prairie-crocus:renderer:"))
        self.assertIn("without the graphics card", self.m["note"])

    def test_a_fast_count_changes_nothing(self):
        self.assertIsNone(self.m["fast"])

    def test_a_slow_count_steps_down_each_rung_once(self):
        steps = [s for s in self.m["steps"] if s]
        self.assertEqual(steps[-1], "detail")
        self.assertEqual(len(steps), len(set(steps)))
        self.assertTrue(self.m["before"]["soft"])
        self.assertFalse(self.m["after"]["soft"])
        self.assertEqual(self.m["after"]["map"], 512)
        self.assertEqual(self.m["after"]["ratio"], 0.75)
        self.assertEqual(self.m["after"]["quality"],
                         self.m["before"]["quality"] - 1)

    def test_nobody_has_a_soft_background_who_lost_anything_else(self):
        """V5.45 (F366): not begun without a graphics card; the first thing to go where it is drawn on a slow
        one; and gone for good with any other rung, whichever door that was taken in."""
        soft = self.m["soft"]
        self.assertEqual((soft["was"], soft["rung"], soft["on"], soft["after"]), (False, "background", False, False))
        self.assertIn("it is drawn with everything in focus.", soft["note"])

    def test_the_detail_it_lowered_is_told_to_python(self):
        self.assertTrue(self.m["after_title"].startswith(
            f"prairie-crocus:detail:{self.m['after']['quality']}:"))
        self.assertIn("plainer shadows", self.m["after_note"])
        self.assertIn("less detail", self.m["after_note"])

    def test_a_finer_detail_chosen_in_spite_of_the_line_is_what_it_says(self):
        """Until V5.33 (F573) whoever chose Lifelike on a slow computer got its plants at three
        quarters of the dots, on plain ground with plain shadows, under a line that went on
        saying the yard was drawn with less detail."""
        ladder, finer = self.m["choice"]["ladder"], self.m["choice"]["finer"]
        self.assertEqual((ladder["ratio"], ladder["soft"], ladder["near"]), (0.75, False, 0), "the ladder had been at work")
        self.assertIn("To keep it moving", ladder["note"])
        self.assertEqual(finer["wanted"], 2)
        self.assertEqual((finer["ratio"], finer["soft"], finer["map"], finer["near"]),
                         (self.m["before"]["ratio"], True, self.m["before"]["map"], 1))
        self.assertEqual((finer["taken"], finer["note"]), ([], ""))
        self.assertIsNone(finer["next"], "and it takes nothing from a choice")
        self.assertIs(finer["behind"], False, "what is behind a flower goes soft again only where there is a graphics card")

    def test_and_a_plainer_one_sets_it_to_work_again(self):
        plainer = self.m["choice"]["plainer"]
        self.assertEqual((plainer["wanted"], plainer["taken"]), (1, []))
        self.assertIn("without the graphics card", plainer["note"])
        self.assertIsNotNone(plainer["next"])

    def test_sixty_frames_only_with_an_animal_in_view(self):
        self.assertIs(self.m["in_view"], False)          # none at all
        self.assertEqual(self.m["animal"], {"ahead": True, "behind": False})

    def test_a_photo_that_cannot_be_had_is_not_the_viewers_error(self):
        # V4.44: the boot script's error listener wrote "3D viewer error:
        # failed to load http://127.0.0.1:<port>/__image?k=..." over the
        # picture whenever a card's photograph failed.
        self.assertEqual(self.m["photo"], {"gone": True, "hud_kept": True})

    def test_the_loop_asks_it(self):
        with open(os.path.join(os.path.dirname(_CHUNK), "08-modes.js"),
                  encoding="utf-8") as fh:
            loop = fh.read()
        self.assertIn("typeof animalInView === 'function' ? animalInView(t)",
                      loop)


@unittest.skipIf(_find_chromium() is None,
                 "no Chromium binary (set CHROME= to run this gate)")
class NoWebGL(unittest.TestCase):
    def test_windows_is_offered_both_ways(self):
        m = _probe(_NO_GL, "graphics=auto&os=win")
        self.assertFalse(m["renderer"]["webgl"])
        self.assertEqual(m["buttons"], ["Try the graphics card anyway",
                                        "Draw without the graphics card "
                                        "(slower)"])
        self.assertTrue(m["clicked_title"].startswith(
            "prairie-crocus:graphics:card:"))
        self.assertIn("map and everything else still work", m["message"])
        # V4.44 (F388): the click is the page's listener, not an onclick the
        # page's policy refuses; and a photograph that cannot be had takes
        # its figure, or itself, away as its onerror used to.
        self.assertEqual(m["inline_handlers"], 0)
        self.assertEqual(m["gone"], {"figure": True, "picture": True,
                                     "row_kept": True})

    def test_after_the_card_failed_elsewhere_it_offers_the_way_back(self):
        m = _probe(_NO_GL, "graphics=card&os=linux&undone=software")
        self.assertEqual(m["buttons"], ["Use the graphics card as before"])
        self.assertIn("block lifted", m["message"])
        self.assertIn("did not start", m["message"])
        self.assertTrue(m["clicked_title"].startswith(
            "prairie-crocus:graphics:auto:"))


if __name__ == "__main__":
    unittest.main()

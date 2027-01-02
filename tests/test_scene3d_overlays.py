"""
tests/test_scene3d_overlays.py — the picture's overlays on the app's dark
surface, apart and readable (V4.03, F308's part; planned in
docs/plans/V4.02-three-doors.md).

The summary (``#hud``) was a white box on a pale sky; the graphics note
(``#gfx-note``, white too) and the creature-speed chips (``#wild-speed``)
were both placed at the bottom-left corner, so they overlapped whenever the
note showed (every software-rendered shot since V3.84), and the mode's hint
(``#bee-hint``) ran under the note in a narrow window. Now the note sits over
the chips in one column (``#corner``), the hint is centred in what is left of
the bottom row or goes up a line, and the summary and the row stop short of
the roster and of an open card.

``html/overlay_probe.html`` fills each overlay with the longest words it is
given, at 960 × 700 and 1366 × 728, and since V4.04 at 446 × 531, the picture
beside the map on a laptop, and reads every rectangle, the smallest text and
the lowest contrast (against its own backgrounds laid on white, the worst
sky). Beside the map the summary keeps clear of the roster only while it
shows, and an open card takes the width with the picture's words under it.
Since V4.06 *In this garden* is measured too: at the right like the card, and
beside the map a sheet over the top half. Since V4.08 the card carries its
months as buttons (the hardest colours to letter among them) and the drawer
its bars as buttons and a link back to a card, all measured as the rest. Since
V5.43 the player that plays the years and the seasons is measured in the hint's
place, alone and beside a card and the drawer. The overlays are plain page, so no WebGL is needed to place them; the source
guards at the bottom need no Chromium either.
"""

import html
import itertools
import json
import os
import pathlib
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import (  # noqa: E402
    SWIFTSHADER, headless_dom, run_node, skip_without_node)
from tests.test_scene3d_render import (  # noqa: E402
    _find_chromium, fail_on_viewer_errors)

_ROOT = pathlib.Path(__file__).resolve().parent.parent
_PAGE = _ROOT / "html" / "scene3d.html"

#: Between two overlays, at least this much picture (px).
GAP = 2

#: The picture beside the map (V4.04): the 3D's half of a 1366 × 728 window
#: with the side panel open, less its strip.
BESIDE = [446, 531]

#: Narrower than this, an open card takes the width (html/scene3d.html).
NARROW = 600


def _run_probe():
    proc = headless_dom("overlay_probe.html", *SWIFTSHADER, budget=30000)
    fail_on_viewer_errors(proc.stdout)
    match = re.search(r"MEASURED (\{.*?\})</title>", proc.stdout, re.S)
    if not match:
        raise unittest.SkipTest(
            "the probe never reported — Chromium could not load the page "
            f"(chromium exit {proc.returncode})")
    got = json.loads(html.unescape(match.group(1)))
    if "error" in got:
        raise AssertionError("overlay probe: " + got["error"])
    return got


def _cases(measured):
    for size in measured["sizes"]:
        for case, boxes in size["cases"].items():
            yield size, case, boxes


@unittest.skipIf(_find_chromium() is None,
                 "no Chromium binary (set CHROME= to run this gate)")
class TheOverlays(unittest.TestCase):
    m = None

    @classmethod
    def setUpClass(cls):
        cls.m = _run_probe()

    def test_every_size_and_every_case_was_measured(self):
        self.assertEqual([s["viewport"] for s in self.m["sizes"]],
                         [[960, 700], [1366, 728], BESIDE])
        for size, case, boxes in _cases(self.m):
            if ("card" in case or "garden" in case) and size["viewport"][0] <= NARROW:
                continue                    # under the card, by design
            self.assertIn("hud", boxes, (size["size"], case))
            self.assertEqual("bee-hint" in boxes, "play" not in case,
                             (size["size"], case))
        walk = self.m["sizes"][0]["cases"]["walk"]
        self.assertTrue({"gfx-note", "wild-speed"} <= set(walk), walk)
        for size, case, boxes in _cases(self.m):
            self.assertEqual("garden" in boxes, "garden" in case,
                             (size["size"], case))

    def test_no_two_overlays_touch(self):
        for size, case, boxes in _cases(self.m):
            for (a, ra), (b, rb) in itertools.combinations(boxes.items(), 2):
                apart = (ra["right"] + GAP <= rb["left"]
                         or rb["right"] + GAP <= ra["left"]
                         or ra["bottom"] + GAP <= rb["top"]
                         or rb["bottom"] + GAP <= ra["top"])
                self.assertTrue(apart, f"{a} and {b} touch at {size['size']} "
                                       f"in the {case} case: {ra} {rb}")

    def test_every_overlay_is_inside_the_picture(self):
        for size, case, boxes in _cases(self.m):
            w, h = size["viewport"]
            for name, r in boxes.items():
                self.assertTrue(0 <= r["left"] and r["right"] <= w
                                and 0 <= r["top"] and r["bottom"] <= h,
                                (size["size"], case, name, r))

    def test_every_word_is_12px_and_4_5_to_1(self):
        """CLAUDE.md's floors, read off the page as it draws."""
        for size, case, boxes in _cases(self.m):
            for name, r in boxes.items():
                self.assertGreaterEqual(r["font_px"], 12, (case, name, r))
                self.assertGreaterEqual(r["contrast"], 4.5,
                                        (case, name, r["worst"]))

    def test_every_control_is_24px(self):
        """CLAUDE.md's floor for a control, read off the page: a button, a
        fold, a row a person can focus (since V4.06, for the drawer's rows)."""
        measured = 0
        for size, case, boxes in _cases(self.m):
            for name, r in boxes.items():
                if "target_px" not in r:
                    continue
                measured += 1
                self.assertGreaterEqual(r["target_px"], 24,
                                        (size["size"], case, name,
                                         r["smallest"]))
        self.assertTrue(measured, "no control was measured")

    def test_an_open_card_keeps_the_picture_s_words_to_its_left(self):
        """Or, narrow, takes the width with them under it till it closes: at
        360 px beside a 446-px picture it left them a column of 60 px."""
        words = ("hud", "bee-hint", "gfx-note", "wild-speed", "player")
        for size, case, boxes in _cases(self.m):
            if "card" not in case:
                continue
            card = boxes["inspect-card"]
            width = size["viewport"][0]
            if width <= NARROW:
                self.assertFalse(set(words) & set(boxes), size["size"])
                self.assertLessEqual(card["left"], 12 + GAP, size["size"])
                self.assertGreaterEqual(card["right"], width - 12 - GAP,
                                        size["size"])
                continue
            for name in set(words) & set(boxes):
                self.assertLessEqual(boxes[name]["right"] + GAP, card["left"],
                                     (size["size"], name))

    def test_in_this_garden_keeps_the_picture_s_words_clear(self):
        """V4.06: the drawer at the picture's right, with the summary and
        the bottom row to its left as for a card; beside the map a sheet over
        the top half, the summary and the hint stepping aside and the corner
        left below it, where the planting it lights stays in sight."""
        for size, case, boxes in _cases(self.m):
            if "garden" not in case:
                continue
            drawer = boxes["garden"]
            width, height = size["viewport"]
            self.assertGreaterEqual(drawer["right"], width - 12 - GAP)
            if width <= NARROW:
                self.assertFalse({"hud", "bee-hint"} & set(boxes),
                                 size["size"])
                self.assertLessEqual(drawer["left"], 12 + GAP)
                self.assertLessEqual(drawer["bottom"], height / 2 + GAP)
                for name in {"gfx-note", "wild-speed", "player"} & set(boxes):
                    self.assertGreaterEqual(boxes[name]["top"],
                                            drawer["bottom"] + GAP, name)
                continue
            self.assertLessEqual(drawer["right"] - drawer["left"], 330 + GAP)
            for name in {"hud", "bee-hint", "gfx-note", "wild-speed",
                         "player"} & set(boxes):
                self.assertLessEqual(boxes[name]["right"] + GAP,
                                     drawer["left"], (size["size"], name))

    def test_the_player_stands_where_the_hint_does(self):
        """V5.43 (F284): while the years or the seasons are played through the
        player has the hint's place, in every size, and a card that takes the
        whole width covers it as it covers the hint."""
        for size, case, boxes in _cases(self.m):
            under = "card" in case and size["viewport"][0] <= NARROW
            self.assertEqual("player" in boxes, "play" in case and not under,
                             (size["size"], case))
            if "player" in boxes:
                self.assertLessEqual(boxes["player"]["bottom"] - boxes["player"]["top"], 52)
                self.assertEqual(boxes["player"]["overflow_x"], 0)

    def test_the_months_are_measured_as_buttons(self):
        """V4.08 (F322): with the window listening for a month, a card's
        months and the drawer's bars are buttons, so the floors above hold
        them: 24 px, 12 px, and 4.5:1 for a letter on any flower's colour,
        white and the mid grey included. The rows fit the card, and the drawer
        a card's month opened says so at its head, with a way back."""
        for size, case, boxes in _cases(self.m):
            if "card" in case:
                card = boxes["inspect-card"]
                self.assertEqual(card["months"], 12 * 5, size["size"])
                self.assertLessEqual(card["overflow_x"], 0, size["size"])
            if "garden" in case:
                drawer = boxes["garden"]
                self.assertEqual(drawer["months"], 12, size["size"])
                self.assertTrue(drawer["back"] and drawer["said"], size["size"])
                self.assertLessEqual(drawer["overflow_x"], 0, size["size"])

    def test_the_summary_has_the_width_until_the_roster_shows(self):
        """Beside the map it was held clear of a roster that was not there:
        150 px and five lines (V4.04)."""
        size = next(s for s in self.m["sizes"] if s["viewport"] == BESIDE)
        hud = size["cases"]["walk"]["hud"]
        self.assertGreaterEqual(hud["right"] - hud["left"],
                                0.9 * (BESIDE[0] - 20))
        with_roster = size["cases"]["roster"]
        self.assertLessEqual(with_roster["hud"]["right"] + GAP,
                             with_roster["wild-roster"]["left"])


class TheSourceSaysSo(unittest.TestCase):
    """What the probe would find, held without Chromium."""

    css = _PAGE.read_text(encoding="utf-8")

    def _rule(self, selector):
        start = self.css.index(selector + " {")
        return self.css[start:self.css.index("}", start)]

    def test_the_overlays_are_on_the_dark_surface(self):
        for selector in ("#hud", "#gfx-note", "#wild-speed", "#bee-hint",
                         "#wild-roster"):
            rule = self._rule(selector)
            self.assertIn("rgba(18,28,20,.86)", rule, selector)
            self.assertNotIn("rgba(255,255,255", rule, selector)

    def test_the_note_and_the_chips_share_one_corner(self):
        body = self.css[self.css.index("<body>"):]
        row = body[body.index('<div id="bottom-row">'):]
        row = row[:row.index("</div>\n</div>") + 12]
        self.assertIn('<div id="corner">', row)
        corner = row[row.index('<div id="corner">'):]
        self.assertLess(corner.index('id="gfx-note"'),
                        corner.index('id="wild-speed"'),
                        "the note goes over the chips")
        self.assertIn('id="bee-hint"', row)
        for name in ("gfx-note", "wild-speed", "bee-hint"):
            self.assertEqual(body.count(f'id="{name}"'), 1, name)
            self.assertNotIn("position: absolute", self._rule("#" + name), name)

    def test_the_roster_says_on_the_body_when_it_shows(self):
        """The summary keeps clear of it by ``body.roster-open``: a roster
        shown or hidden anywhere but ``_rosterShown`` would leave the two
        overlapping, or the summary held short for nothing (V4.04)."""
        roster = (_ROOT / "html" / "scene3d" / "19-roster.js").read_text(
            encoding="utf-8")
        start = roster.index("function _rosterShown(")
        helper = roster[start:roster.index("\n}\n", start)]
        rest = roster.replace(helper, "")
        self.assertIn("roster-open", helper)
        self.assertNotIn("style.display", rest)
        self.assertIn("body.roster-open #hud", self.css)

    @skip_without_node
    def test_the_summary_is_the_moment_and_the_plants_that_stand(self):
        """V5.13 (F498, the owner: "I want it to feel less cluttered"): what
        had died and which trees were there before are not said over the
        picture. A design still being planted says how far it has got."""
        core = (_ROOT / "html" / "scene3d" / "01-core.js").read_text(
            encoding="utf-8")
        body = core[core.index("const _HUD_MONTHS"):]
        body = body[:body.index("\n}\n") + 3]
        plants = ([{"plant_id": 3}] * 4 + [{"plant_id": None, "existing": True}]
                  + [{"plant_id": 3, "gone": "shade", "health_state": "dead"}]
                  + [{"plant_id": 3, "gone": "short_lived"}])
        stage = {"year": 2, "years": 5, "waiting": 1240}
        said = run_node(
            "const standing = (p) => !p.gone && p.health_state !== 'dead';\n"
            "const whenWords = () => 'Fifth summer';\n" + body +
            f"const p = {json.dumps(plants)};\n"
            "console.log(JSON.stringify([\n"
            "  hudText({ year: 5, month: 7, plants: p }),\n"
            "  hudText({ year: 5, month: 7, plants: [p[4]] }),\n"
            f"  hudText({{ year: 2, month: 7, plants: p, stage: {json.dumps(stage)} }})]));")
        dot = " &nbsp;·&nbsp; "
        self.assertEqual(said, [
            dot.join(("<b>Fifth summer</b>", "July", "4 plants")),
            dot.join(("<b>Fifth summer</b>", "July")),
            dot.join(("<b>Fifth summer</b>", "July", "4 plants",
                      "year 2 of 5 of planting", "1,240 still to go in"))])


if __name__ == "__main__":
    unittest.main()

"""
tests/test_flyover_presents.py — the Flyover as the presentation mode (F308)
and the creatures' faces and cards (F282), V4.18
(``docs/plans/V4.18-the-flyover-presents.md``).

The window's half (the strip hidden while the tour plays, the dialog's rows
and card) is in ``tests/test_scene3d_window.py``; here the Qt-free card, the
one query for the photographs, the one-creature card, and the page's rule
and way out.
"""

import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src import scene3d_creature_card as card  # noqa: E402
from tests._support import run_node, skip_without_node  # noqa: E402

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _read(rel):
    with open(os.path.join(_ROOT, rel), encoding="utf-8") as f:
        return f.read()


class TheWordsOfABeat(unittest.TestCase):
    """F482 (V5.13): they go up with their picture and not after it."""

    @skip_without_node
    def test_they_wait_for_their_own_moment(self):
        js = _read("html/scene3d/08-modes.js")
        part = js[js.index("let _cineNext = null;"):js.index("// What the keys do, in the bottom letterbox bar.")]
        got = run_node("""
const window = {}, said = [];
let cinematic = true;
const setCinematicCaption = (big, sub) => said.push(big + '|' + sub);
%s
cineNextUp({ year: 5, month: 7 });                    // nothing was sent
window.permaCineNext(7, 7, 'Year 7', 'filling in');
cineNextUp({ year: 5, month: 7 });                    // the last beat's, come late
cineNextUp({ year: 7, month: 7, part: true });        // some of a yard that is opening
cineNextUp(null);
const early = said.length;
cineNextUp({ year: 7, month: 7 });
cineNextUp({ year: 7, month: 7 });                    // said once
window.permaCineNext(9, 7, 'Year 9', '');
cinematic = false;
cineNextUp({ year: 9, month: 7 });                    // it was left meanwhile
console.log(JSON.stringify([early, said]));""" % part)
        self.assertEqual(got, [0, ["Year 7|filling in"]])

    def test_half_the_way_round_is_the_years_and_the_seasons(self):
        """The camera's own time (``CINE.half``) is that of the beats before
        the shower: with other beats it is behind the house, or not yet there,
        when the evening comes."""
        from src import scene3d_stops
        beat = int(re.search(r"^BEAT_MS = (\d+)", _read("src/scene3d_flyover_flow.py"), re.M).group(1))
        before = scene3d_stops.flyover_storyboard(rain=True).index(scene3d_stops.RAIN_BEAT)
        half = float(re.search(r"\bhalf: ([\d.]+)", _read("html/scene3d/29-camera.js")).group(1))
        self.assertAlmostEqual(half, before * beat / 1000, delta=1)

    def test_leaving_forgets_them(self):
        js = _read("html/scene3d/08-modes.js")
        turn = js[js.index("window.permaSetCinematic = function"):]
        self.assertIn("_cineNext = null;", turn[:turn.index("};")])


class TheCard(unittest.TestCase):

    ENTRY = {"name": "Tricoloured Bumble Bee",
             "scientific_name": "Bombus ternarius",
             "taxon_label": "native bee", "season": "Apr–Sep",
             "facts": ["nests in the ground"],
             "uses": [{"plant": "Wild Bergamot", "plant_id": 3,
                       "does": "drinks its nectar"}]}

    def test_it_says_what_it_eats_here(self):
        html = card.card_html(self.ENTRY, "© A. Person, CC BY")
        for words in ("Tricoloured Bumble Bee", "<i>Bombus ternarius</i>",
                      "native bee", "Apr–Sep", "nests in the ground",
                      "In this design", "Wild Bergamot", "drinks its nectar",
                      "© A. Person, CC BY"):
            self.assertIn(words, html)
        self.assertNotIn(card.NOT_RECORDED, html)

    def test_none_recorded_is_not_none(self):
        html = card.card_html({"name": "A Moth"})
        self.assertIn("not the same as none being", html)
        self.assertNotIn("📷", html, "no photograph, no credit line")

    def test_its_words_are_escaped(self):
        html = card.card_html({"name": "<b>x</b>", "description": "a & b"})
        self.assertIn("&lt;b&gt;x&lt;/b&gt;", html)
        self.assertIn("a &amp; b", html)

    def test_the_designs_card_first_then_one_read_by_id(self):
        dossier = {"fauna": {"Tricoloured Bumble Bee": self.ENTRY}}
        bee = {"fid": 4, "name": "Tricoloured Bumble Bee"}
        self.assertIs(card.entry_for(bee, dossier), self.ENTRY)
        asked = []
        got = card.entry_for({"fid": 9, "name": "A Moth"}, dossier,
                             card=lambda fid: asked.append(fid) or {"x": 1})
        self.assertEqual((asked, got), ([9], {"x": 1}))
        self.assertEqual(card.entry_for(None, dossier), {})

    def test_a_rows_credit_is_its_second_line(self):
        self.assertEqual(card.row_words("A Moth", "© B, CC0"),
                         "A Moth\n📷 © B, CC0")
        self.assertEqual(card.row_words("A Moth", ""), "A Moth")


class ThePhotographs(unittest.TestCase):

    def test_one_query_cached_and_credited_only(self):
        asked = []
        rows = [{"id": 1, "image_url": "u1", "image_attribution": "(c) A",
                 "image_license": "cc-by"},
                {"id": 2, "image_url": "u2", "image_attribution": "(c) B",
                 "image_license": "cc-by"},                # not cached
                {"id": 3, "image_url": "u3", "image_attribution": "",
                 "image_license": ""},                     # no credit
                {"id": 4, "image_url": "", "image_attribution": "(c) D"}]
        got = card.cached_photos(
            [3, 1, None, 2, 4, 1],
            query=lambda ids: asked.append(ids) or rows,
            cached=lambda url: {"u1": "/p/1.jpg", "u3": "/p/3.jpg"}.get(url))
        self.assertEqual(asked, [[1, 2, 3, 4]], "one query, each id once")
        self.assertEqual(got, {1: {"path": "/p/1.jpg", "attribution": "(c) A",
                                   "licence": "cc-by"}})

    def test_nothing_asked_nothing_read(self):
        self.assertEqual(card.cached_photos([], query=lambda _i: 1 / 0), {})

    def test_a_failure_is_no_photographs(self):
        self.assertEqual(card.cached_photos([1], query=lambda _i: 1 / 0), {})


class OneCreaturesCard(unittest.TestCase):

    def test_by_its_id_with_no_uses(self):
        from src import scene_dossier
        row = {"id": 7, "common_name": "Mourning Cloak",
               "scientific_name": "Nymphalis antiopa", "taxon": "lepidoptera"}
        got = scene_dossier.fauna_card(
            7, get_fauna=lambda fid: row,
            fauna_attrs=lambda fid, taxon: {"flight_season": "Mar–Oct"})
        self.assertEqual((got["name"], got["season"], got["uses"]),
                         ("Mourning Cloak", "Mar–Oct", []))
        self.assertEqual(scene_dossier.fauna_card(
            8, get_fauna=lambda fid: None), {})


class ThePresentation(unittest.TestCase):

    def test_every_overlay_goes_by_one_rule_but_the_show(self):
        html = _read("html/scene3d.html")
        rule = re.search(r"body\.cinematic > (:not\([^)]*\))+", html)
        self.assertIsNotNone(rule, "one rule over the page's overlays")
        kept = set(re.findall(r":not\(([^)]*)\)", rule.group(0)))
        self.assertEqual(kept, {"canvas", ".cine-bar", "#cine-cap",
                                "#rain-note", "#offline",
                                "script", "style"})

    def test_the_way_out_is_in_the_letterbox(self):
        js = _read("html/scene3d/08-modes.js")
        hint = js[js.index("function cineHint"):js.index("function cineHandOn")]
        self.assertIn('id="cine-exit"', hint)
        self.assertIn("Leave the Flyover (Esc)", hint)
        self.assertIn("backToLook", hint)

    def test_the_exit_is_a_control_a_person_can_hit(self):
        """24 px and 12 px text, as every control (CLAUDE.md)."""
        css = _read("html/scene3d.html")
        block = css[css.index("#cine-exit {"):]
        block = block[:block.index("}")]
        self.assertGreaterEqual(int(re.search(r"min-height:\s*(\d+)px",
                                              block).group(1)), 24)
        self.assertGreaterEqual(int(re.search(r"font:\s*(\d+)px",
                                              block).group(1)), 12)

    @skip_without_node
    def test_leave_asks_the_window(self):
        js = _read("html/scene3d/08-modes.js")
        start = js.index("function cineLeave")
        fn = js[start:js.index("\n}\n", start) + 3]
        got = run_node("""
let asked = 0, off = null;
const _bridge = { backToLook() { asked++; } };
window = { permaSetCinematic(v) { off = v; } };
""" + fn + "cineLeave(); console.log(JSON.stringify([asked, off]));")
        self.assertEqual(got, [1, None])


if __name__ == "__main__":
    unittest.main()

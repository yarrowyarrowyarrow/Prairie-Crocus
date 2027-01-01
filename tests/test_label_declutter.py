"""
tests/test_label_declutter.py — labels that do not pile up (V4.09, F314).

From the V3.98 polish review: *labels hidden where they collide on screen
(nearest wins), one species repeated shown once with its count.* The rule is
``html/scene3d/10b-labels.js``'s, run here under Node word for word: the whole
chunk is loaded (its top level only declares), and what needs a camera or a
canvas is stubbed after it.
"""

import pathlib
import unittest

from tests._support import run_node, skip_without_node

_ROOT = pathlib.Path(__file__).resolve().parent.parent
_LABELS = _ROOT / "html" / "scene3d" / "10b-labels.js"


def _run(scenario: str):
    return run_node(_LABELS.read_text(encoding="utf-8") + "\n" + scenario)


def _pick(items, gap=None):
    import json
    arg = "" if gap is None else ", %d" % gap
    return _run("console.log(JSON.stringify(pickLabels(%s%s)));"
                % (json.dumps(items), arg))


def _box(i, key, d, x, y, w=100, h=20):
    return {"id": i, "key": key, "d": d, "x": x, "y": y, "w": w, "h": h}


@skip_without_node
class TheNearestWins(unittest.TestCase):

    def test_two_that_overlap_show_the_nearer(self):
        self.assertEqual(_pick([_box(0, "a", 9, 100, 100),
                                _box(1, "b", 4, 140, 110)]), {"1": 1})

    def test_two_apart_both_show(self):
        self.assertEqual(_pick([_box(0, "a", 9, 100, 100),
                                _box(1, "b", 4, 100, 130)]),
                         {"0": 1, "1": 1})

    def test_the_gap_is_kept(self):
        """22 px apart, 20 px tall: clear by 2 px, which is the default gap;
        a gap of 3 asks for more."""
        both = [_box(0, "a", 9, 100, 100), _box(1, "b", 4, 100, 122)]
        self.assertEqual(_pick(both), {"0": 1, "1": 1})
        self.assertEqual(_pick(both, 3), {"1": 1})

    def test_a_hidden_label_hides_nothing(self):
        """A overlaps B, B overlaps C, A clears C: B loses to A, and C, which
        only B was in the way of, shows."""
        self.assertEqual(_pick([_box(0, "a", 1, 100, 100),
                                _box(1, "b", 2, 100, 115),
                                _box(2, "c", 3, 100, 130)]),
                         {"0": 1, "2": 1})

    def test_behind_the_camera_or_unmeasured_is_left_out(self):
        self.assertEqual(_pick([_box(0, "a", 1, float("nan"), 100),
                                _box(1, "b", 2, 100, 100)]), {"1": 1})
        self.assertEqual(_pick([]), {})


@skip_without_node
class OneSpeciesSaidOnce(unittest.TestCase):

    def test_the_nearest_of_a_name_is_shown_with_the_count(self):
        out = _pick([_box(0, "Bumble Bee", 9, 100, 100),
                     _box(1, "Bumble Bee", 3, 400, 100),
                     _box(2, "Bumble Bee", 6, 700, 100),
                     _box(3, "Monarch", 5, 100, 300)])
        self.assertEqual(out, {"1": 3, "3": 1})

    def test_the_words_carry_the_count(self):
        self.assertEqual(_run("console.log(JSON.stringify("
                              "[labelWords('Bumble Bee', 3), labelWords('Monarch', 1)]));"),
                         ["Bumble Bee ×3", "Monarch"])

    def test_the_sprites_are_hidden_and_counted(self):
        """``declutterLabels`` over sprites, with the screen measured by a
        stub: the farther of two overlapping is hidden, a repeated name is
        written once with its count, and a label keeps its height when its
        words change width."""
        out = _run(r"""
          var drawn = [];
          setSpriteText = function (sp, text) { drawn.push(text); sp.userData.aspect = text.length / 2; };
          // A stub screen: 10 px of box for each unit of the sprite's height.
          labelRect = function (sp) { return {x: sp.r.x, y: sp.r.y, d: sp.r.d,
            h: sp.scale.y * 10, w: sp.scale.x * 10}; };
          function S(x, y, d) { return {r: {x: x, y: y, d: d},
                                         visible: true, userData: {}, scale: {x: 10, y: 2}}; }
          var a = S(100, 100, 3), b = S(120, 105, 8), c = S(400, 100, 2), c2 = S(700, 300, 5);
          declutterLabels([{sprite: a, key: 'nectar · Monarch', text: 'nectar · Monarch'},
                           {sprite: b, key: 'pollen · Mason Bee', text: 'pollen · Mason Bee'},
                           {sprite: c, key: 'Bee', text: 'Bee'},
                           {sprite: c2, key: 'Bee', text: 'Bee'}]);
          var first = drawn.slice();
          declutterLabels([{sprite: a, key: 'nectar · Monarch', text: 'nectar · Monarch'}]);
          console.log(JSON.stringify({vis: [a.visible, b.visible, c.visible, c2.visible],
                                      drawn: first, again: drawn.length,
                                      scale: [c.scale.x, c.scale.y]}));""")
        self.assertEqual(out["vis"], [True, False, True, False])
        self.assertEqual(sorted(out["drawn"]), ["Bee ×2", "nectar · Monarch"])
        self.assertEqual(out["again"], 2, "the same words are not drawn again")
        self.assertEqual(out["scale"], [len("Bee ×2") / 2 * 2, 2])

    def test_no_label_is_drawn_too_small_to_read(self):
        """V4.09: the threads' labels measured 10-11 px of box on screen, 7 px
        of text; every label is raised to 18 px of box, 12 px of text, and a
        bigger one is left as it is."""
        out = _run(r"""
          setSpriteText = function () {};
          labelRect = function (sp) { return {x: sp.x, y: 100, d: 3,
            h: sp.scale.y * 10, w: sp.scale.x * 10}; };
          var small = {x: 100, visible: true, userData: {}, scale: {x: 4, y: 1}};
          var big = {x: 600, visible: true, userData: {}, scale: {x: 12, y: 3}};
          declutterLabels([{sprite: small, key: 'a', text: 'a'},
                           {sprite: big, key: 'b', text: 'b'}]);
          console.log(JSON.stringify([small.scale, big.scale, LABEL_MIN_PX]));""")
        small, big, least = out
        self.assertEqual(least, 18)
        self.assertAlmostEqual(small["y"] * 10, 18)
        self.assertAlmostEqual(small["x"] / small["y"], 4, msg="its shape kept")
        self.assertEqual(big, {"x": 12, "y": 3})


class BothKindsAreWired(unittest.TestCase):
    """The threads and Identify's names both go through the rule, after they
    are sized, and the chunk loads after the threads'."""

    def test_wired(self):
        scene3d = _ROOT / "html" / "scene3d"
        inspect = (scene3d / "10-inspect.js").read_text(encoding="utf-8")
        wild = (scene3d / "07-wildlife.js").read_text(encoding="utf-8")
        chunks = (scene3d / "chunks.js").read_text(encoding="utf-8")
        step = inspect[inspect.index("function stepThreads("):]
        step = step[:step.index("\n}\n")]
        self.assertLess(step.index("scaleThreadLabel(o)"),
                        step.index("declutterThreadLabels(threadGroup)"))
        self.assertLess(step.index("buildThreads(want)"),
                        step.index("declutterThreadLabels(threadGroup)"),
                        "a rebuilt label is never drawn before the rule sees it")
        self.assertIn("declutterWildLabels(wildlifeCritters)", wild)
        self.assertLess(chunks.index("'scene3d/10-inspect.js'"),
                        chunks.index("'scene3d/10b-labels.js'"))


if __name__ == "__main__":                         # pragma: no cover
    unittest.main()

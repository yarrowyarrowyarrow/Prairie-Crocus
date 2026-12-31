"""
tests/test_flower_clusters.py — a flower cluster near the eye is its flowers,
and a card beyond (V4.35, F360; docs/plans/V4.35-flowers-near-the-eye.md).

``html/scene3d/15h-clusters.js``. The pure parts run under Node word for
word: where the flowers of each architecture stand, how many are drawn, and
which clusters are flowers at a moment. The slow tier pushes real plants
through the real viewer in headless Chromium (``html/cluster_probe.html``)
and reads back that the cards near the eye became flowers built in the
card's own frame, standing at the card's own matrix, and went back to cards
when the eye left. How it LOOKS is the owner's to judge
(docs/OWNER_CHECKS.md).
"""

import html as _html
import json
import os
import pathlib
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from tests._support import run_node, skip_without_node, slow  # noqa: E402

_S3D = pathlib.Path(ROOT) / "html" / "scene3d"
_THREE = pathlib.Path(ROOT) / "html" / "vendor" / "three" / "three.module.js"


def _js(name):
    return (_S3D / name).read_text(encoding="utf-8")


def _pure():
    """The chunk's constants and pure functions, as Node can run them."""
    code = _js("15h-clusters.js")
    return (code[code.index("const NEAR_BLOOMS = {"):code.index("// ── a cluster's geometry")]
            + "\nlet k = 7; const rnd = () => ((k = (k * 1664525 + 1013904223) >>> 0) / 4294967296);\n")


def _architectures():
    m = re.search(r"const FLORET_ARCHITECTURES = \[([^\]]*)\]", _js("15-florets.js"), re.S)
    return re.findall(r"'(\w+)'", m.group(1))


@skip_without_node
class WhereTheFlowersStand(unittest.TestCase):

    def _plans(self, n=24, sh=0.12):
        archs = _architectures()
        return archs, run_node(
            _pure() + "const out = {}; for (const a of %s) out[a] = clusterPlan(a, %d, %s, rnd);"
            "console.log(JSON.stringify(out));" % (json.dumps(archs), n, sh))

    def test_every_architecture_the_catalogue_records_has_a_layout(self):
        archs, plans = self._plans()
        self.assertEqual(len(archs), 9)
        for arch in archs:
            with self.subTest(arch):
                self.assertTrue(plans[arch], "nothing stands in this cluster")

    def test_a_cluster_stays_in_its_cards_frame(self):
        """It takes the card's own matrix, so anything outside a unit wide and
        a unit tall is drawn outside where the card was."""
        archs, plans = self._plans()
        for arch in archs:
            for f in plans[arch]:
                with self.subTest(arch):
                    self.assertLessEqual(abs(f["x"]), 0.5)
                    self.assertLessEqual(abs(f["z"]), 0.5)
                    self.assertTrue(0 <= f["y"] <= 1, f)
                    self.assertAlmostEqual(
                        f["ax"] ** 2 + f["ay"] ** 2 + f["az"] ** 2, 1, places=6)
                    self.assertGreater(f["size"], 0)

    def test_it_draws_as_many_as_it_was_asked(self):
        archs, plans = self._plans(n=24)
        for arch in archs:
            with self.subTest(arch):
                want = 1 if arch in ("solitary", "head") else 24
                self.assertEqual(len(plans[arch]), want)

    def test_a_spike_and_a_raceme_open_from_the_foot(self):
        """The buds are the top of it and nothing else is in bud."""
        archs, plans = self._plans(n=30)
        for arch in archs:
            buds = [f for f in plans[arch] if f["bud"]]
            with self.subTest(arch):
                if arch in ("spike", "raceme"):
                    self.assertTrue(buds)
                    self.assertLess(len(buds), len(plans[arch]) / 3)
                    lowest_bud = min(f["y"] for f in buds)
                    highest_open = max(f["y"] for f in plans[arch] if not f["bud"])
                    self.assertGreater(lowest_bud, highest_open)
                else:
                    self.assertFalse(buds)

    def test_a_flat_top_is_flat_and_a_spike_is_tall(self):
        _, plans = self._plans(n=30)
        height = lambda fs: max(f["y"] for f in fs) - min(f["y"] for f in fs)
        width = lambda fs: max(f["x"] for f in fs) - min(f["x"] for f in fs)
        self.assertLess(height(plans["corymb"]), 0.3)
        self.assertGreater(width(plans["corymb"]), 0.6)
        self.assertGreater(height(plans["spike"]), 0.75)
        self.assertLess(width(plans["spike"]), 0.3)
        # A panicle is a cone: wider at its foot than at its tip.
        low = [f for f in plans["panicle"] if f["y"] < 0.4]
        high = [f for f in plans["panicle"] if f["y"] > 0.7]
        self.assertGreater(width(low), width(high))


@skip_without_node
class HowManyAreDrawn(unittest.TestCase):

    def _n(self, arch, sh, has, most):
        return run_node(_pure() + "console.log(JSON.stringify(clusterFlorets(%s, %s, %s, %s)));"
                        % (json.dumps(arch), sh, has, most))

    def test_never_more_than_the_plant_has_nor_than_the_detail_allows(self):
        self.assertEqual(self._n("spike", 0.05, 12, 48), 12)
        self.assertEqual(self._n("spike", 0.05, 140, 48), 48)
        self.assertEqual(self._n("panicle", 0.04, 140, 30), 30)

    def test_a_few_large_flowers_are_a_few(self):
        """An evening primrose's spike is five flowers a quarter of its width
        each, not forty-eight."""
        self.assertLessEqual(self._n("spike", 0.25, 140, 48), 8)

    def test_one_flower_is_one(self):
        self.assertEqual(self._n("solitary", 0.9, 1, 48), 1)
        self.assertEqual(self._n("head", 0.9, 90, 48), 1)


@skip_without_node
class WhichAreFlowersNow(unittest.TestCase):

    def _pick(self, d, shown, reach=4.0, keep=1.15, most=72):
        return run_node(_pure() + "console.log(JSON.stringify(nearChoice(%s.map((x) => x * x), "
                        "new Set(%s), %s, %s, %s)));"
                        % (json.dumps(d), json.dumps(shown), reach, keep, most))

    def test_within_reach_and_nearest_first(self):
        self.assertEqual(self._pick([5.0, 1.0, 3.0, 0.2], []), [3, 1, 2])

    def test_one_already_shown_stays_a_little_past_the_reach(self):
        """Or a cluster at the edge flickers as the eye drifts."""
        self.assertEqual(self._pick([4.3], []), [])
        self.assertEqual(self._pick([4.3], [0]), [0])
        self.assertEqual(self._pick([4.7], [0]), [])

    def test_the_nearest_win_when_there_are_more_than_may_be_drawn(self):
        got = self._pick([0.5, 0.4, 0.3, 0.2, 0.1], [0], most=3)
        self.assertEqual(got, [4, 3, 2])

    def test_the_cost_is_bounded_whatever_the_garden_holds(self):
        """The whole point of choosing: 110 clusters of at most 48 flowers."""
        got = run_node(_pure() + "console.log(JSON.stringify(NEAR_BLOOMS));")
        self.assertEqual(got["reach"][0], 0, "Stylised draws no flowers at all")
        self.assertEqual(got["most"][0], 0)
        self.assertLessEqual(got["most"][2], 120)
        self.assertLessEqual(got["florets"][2], 50)
        self.assertLess(got["most"][1], got["most"][2])
        self.assertLess(got["reach"][1], got["reach"][2])


class TheWiring(unittest.TestCase):

    def test_the_loop_calls_it_guarded_and_after_the_brush(self):
        """15h-clusters.js loads after the loop starts: unguarded, the first
        frame throws (_loopFault). After the brush, whose lean the card
        carries and the flowers copy."""
        modes = _js("08-modes.js")
        self.assertIn("if (typeof stepNearBlooms === 'function') stepNearBlooms(t);", modes)
        self.assertLess(modes.index("stepBrush(t);"), modes.index("stepNearBlooms(t);"))

    def test_the_chunks_load_in_order(self):
        chunks = _js("chunks.js")
        at = lambda name: chunks.index(f"'scene3d/{name}'")
        self.assertLess(at("15g-petals.js"), at("15h-clusters.js"))
        self.assertLess(at("15c-woodybloom.js"), at("15h-clusters.js"))

    def test_the_card_builder_says_what_each_card_was_painted_from(self):
        bloom = _js("15c-woodybloom.js")
        self.assertIn("nearBloomsRegister(mesh, gr.items.map(it => it.spec))", bloom)
        for field in ("arch", "petals", "shape:", "sym:", "sh:", "has:", "centre:", "aspect:"):
            self.assertIn(field, bloom[bloom.index("const spec = {"):bloom.index("const anchors")])

    def test_a_card_is_collapsed_and_never_moved(self):
        """Its matrix is what the walker's brush and the year's growth keep a
        copy of and write back: a card hidden by its matrix would come back
        the moment the walker brushed its plant."""
        bloom = _js("15c-woodybloom.js")
        self.assertIn("transformed *= 1.0 - aGone;", bloom)
        clusters = _js("15h-clusters.js")
        step = clusters[clusters.index("function stepNearBlooms("):clusters.index("// For a still")]
        self.assertNotIn("c.mesh.setMatrixAt", step)
        self.assertIn("c.mesh.getMatrixAt(c.i, _nbM);", step)
        self.assertIn("where.pool.setMatrixAt(where.slot, _nbM);", step)

    def test_a_still_chooses_first(self):
        flowers = _js("05-flowers.js")
        snap = flowers[flowers.index("window.permaSnapshot = function"):]
        self.assertIn("nearBloomsNow();", snap[:1600])

    def test_the_shader_hooks_are_in_the_vendored_three_js(self):
        three = _THREE.read_text(encoding="utf-8")
        for name in ("15h-clusters.js", "15c-woodybloom.js"):
            for hook in set(re.findall(r"'(#include <\w+>)'", _js(name))):
                with self.subTest(f"{name} {hook}"):
                    self.assertIn(hook, three)
        self.assertIn("USE_COLOR_ALPHA", three)

    def test_no_hook_and_no_control(self):
        self.assertNotIn("window.perma", _js("15h-clusters.js"))


# ── the real viewer ──────────────────────────────────────────────────────────

#: Natives whose clusters are cards, one of each kind of cluster, and the
#: month each is in flower.
# (Fireweed was the raceme here until V4.48 made it by hand, 15n-fireweed.js;
# the prairie goldenrod the panicle until V4.52, a row of 15s-flattops.js.)
PLANTS = (("Heuchera richardsonii", 7), ("Astragalus canadensis", 7),
          ("Solidago canadensis", 8), ("Rosa woodsii", 6), ("Prunus virginiana", 5))


def _scenes():
    import model_references as mr
    rows = {r["scientific_name"]: r for r in
            json.loads((pathlib.Path(ROOT) / "data" / "plants_master.json").read_text(encoding="utf-8"))}
    # by_rule (V4.53): the cluster layer's subjects whatever is made by hand since.
    return {sci: mr.scene_for(rows[sci], i, month, by_rule=True) for i, (sci, month) in enumerate(PLANTS)}


@slow("the real viewer in headless Chromium, five plants")
class TheClustersInTheRealViewer(unittest.TestCase):
    got = None

    @classmethod
    def setUpClass(cls):
        import render_yard
        from tests.test_scene3d_render import fail_on_viewer_errors
        try:
            server = render_yard.Server({"/__yard/job.json": {"scenes": _scenes()}})
        except OSError as exc:
            raise unittest.SkipTest(f"cannot bind a local port: {exc}")
        try:
            dom = render_yard.run_probe(
                server.url("cluster_probe.html?job=/__yard/job.json"),
                budget_ms=90000, timeout=420)
        except (OSError, RuntimeError, Exception) as exc:    # noqa: BLE001
            server.stop()
            raise unittest.SkipTest(f"Chromium would not run headlessly: {exc}")
        server.stop()
        fail_on_viewer_errors(dom)
        match = re.search(r"<title>MEASURED (\{.*\})</title>", dom, re.S)
        if not match:
            raise unittest.SkipTest("the probe never reported: no WebGL in "
                                    "this environment")
        cls.got = json.loads(_html.unescape(match.group(1)))["scenes"]

    def test_every_plant_here_carries_cards(self):
        for sci, row in self.got.items():
            with self.subTest(sci):
                self.assertGreater(row["card_meshes"], 0)
                self.assertGreater(row["near"]["cards"], 0)

    def test_near_the_eye_they_are_flowers(self):
        for sci, row in self.got.items():
            with self.subTest(sci):
                near = row["near"]
                self.assertGreater(near["shown"], 0)
                self.assertLessEqual(near["shown"], 110)
                self.assertEqual(sum(p["count"] for p in near["pools"]), near["shown"])
                self.assertEqual(near["gone"], near["shown"],
                                 "a cluster drawn as flowers still shows its card, or the reverse")

    def test_the_flowers_stand_where_the_card_stood(self):
        for sci, row in self.got.items():
            with self.subTest(sci):
                self.assertEqual(row["near"]["moved"], 0)

    def test_a_cluster_is_built_whole_and_in_the_cards_frame(self):
        for sci, row in self.got.items():
            for pool in row["near"]["pools"]:
                with self.subTest(f"{sci} {pool['key']}"):
                    self.assertEqual(pool["bad"], 0, "a coordinate that is not a number")
                    self.assertGreater(pool["triangles"], 8)
                    self.assertLess(pool["triangles"], 6000)
                    x0, y0, z0, x1, y1, z1 = pool["box"]
                    # A flower stands out past its own centre by half its width.
                    self.assertGreater(x0, -1.0)
                    self.assertLess(x1, 1.0)
                    self.assertGreater(y0, -0.6)
                    self.assertLess(y1, 1.6)
                    self.assertEqual(pool["colour"], 4,
                                     "three components are read as baked shade (01c-leaves.js)")

    def test_a_cluster_of_many_has_its_axis_in_its_own_green(self):
        alumroot = self.got["Heuchera richardsonii"]["near"]["pools"]
        self.assertTrue(any(p["own"] > 0 for p in alumroot))

    def test_a_picture_was_drawn(self):
        for sci, row in self.got.items():
            with self.subTest(sci):
                self.assertGreater(row["picture"], 1000)

    def test_from_far_off_every_cluster_is_a_card_again(self):
        for sci, row in self.got.items():
            with self.subTest(sci):
                far = row["far"]
                self.assertEqual(far["shown"], 0)
                self.assertEqual(far["gone"], 0, "a card left collapsed with no flowers in its place")
                self.assertEqual(sum(p["count"] for p in far["pools"]), 0)


if __name__ == "__main__":
    unittest.main()

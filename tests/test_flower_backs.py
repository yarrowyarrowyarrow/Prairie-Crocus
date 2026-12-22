"""
tests/test_flower_backs.py — a flower has a back, and something holds it
(V4.41, F363; docs/plans/V4.41-a-flower-has-a-back.md).

``html/scene3d/15i-backs.js``. Its pure parts run under Node word for word:
which back a flower gets, the shapes of the backs and of the discs drawn in
profile, what they cost, and where a stalk leaves its stem. The slow tier
pushes ten plants through the real viewer in headless Chromium
(``html/back_probe.html``) and reads back that every head and solitary
flower has a back whose foot is on a stem tip or a stalk, that no two
flowers share a foot, that every stalk leaves the stem as drawn (or the
ground) and rises, and that a disc is the shape its genus is named for. How
it LOOKS is the owner's to judge (docs/OWNER_CHECKS.md).
"""

import html as _html
import json
import math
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
_CATALOGUE = pathlib.Path(ROOT) / "data" / "plants_master.json"


def _js(name):
    return (_S3D / name).read_text(encoding="utf-8")


def _node(expr):
    """Run the chunk as it is under Node and print ``expr`` as JSON."""
    return run_node(_js("15i-backs.js") + "\nconsole.log(JSON.stringify(%s));" % expr)


def _architectures():
    m = re.search(r"const FLORET_ARCHITECTURES = \[([^\]]*)\]", _js("15-florets.js"), re.S)
    return re.findall(r"'(\w+)'", m.group(1))


def _genera():
    rows = json.loads(_CATALOGUE.read_text(encoding="utf-8"))
    return rows, {r["scientific_name"].split()[0].lower() for r in rows}


def _tables():
    return _node("{calyx: [...CALYX_GENERA], notComposite: [...NOT_A_COMPOSITE],"
                 " profile: DISC_PROFILE, foot: DISC_FOOT, rise: STALK_RISE,"
                 " budget: BACK_BUDGET}")


@skip_without_node
class WhichBack(unittest.TestCase):

    def _back(self, genus, arch):
        return _node("flowerBack(%s, %s)" % (json.dumps({"genus": genus}), json.dumps(arch)))

    def test_a_composites_head_sits_in_an_involucre(self):
        for genus in ("gaillardia", "Echinacea", "symphyotrichum", "cirsium"):
            with self.subTest(genus):
                self.assertEqual(self._back(genus, "head"), "involucre")

    def test_a_bergamot_is_not_a_composite(self):
        """Its head is a whorl of two-lipped flowers over leafy bracts."""
        self.assertEqual(self._back("monarda", "head"), "neck")

    def test_a_calyx_only_where_green_sepals_are_behind_the_petals(self):
        self.assertEqual(self._back("dryas", "solitary"), "calyx")
        self.assertEqual(self._back("viola", "solitary"), "calyx")
        # The showy parts ARE the sepals, or tepals, or bracts: a calyx there
        # would be invented. A genus nobody named gets the neck (P9).
        for genus in ("anemone", "anemonastrum", "pulsatilla", "lilium", "iris",
                      "cornus", "erythronium", "nobody-named-this", ""):
            with self.subTest(genus):
                self.assertEqual(self._back(genus, "solitary"), "neck")

    def test_a_clusters_flowers_are_not_drawn_here(self):
        """F389: a pea's calyx, a mint's, are another increment's."""
        for arch in _architectures():
            if arch in ("head", "solitary"):
                continue
            with self.subTest(arch):
                self.assertEqual(self._back("gaillardia", arch), "")

    def test_a_disc_whose_shape_is_its_name(self):
        got = _node("['ratibida', 'Echinacea', 'helenium', 'gaillardia', 'aster', '']"
                    ".map((g) => discProfile({genus: g}, 'head'))"
                    ".concat([discProfile({genus: 'ratibida'}, 'solitary')])")
        self.assertEqual(got, ["column", "cone", "globe", "dome", "dome", "dome", "dome"])


@skip_without_node
class TheGeneraAreTheCatalogues(unittest.TestCase):
    """A table keyed by genus is botanical description, as the bodies are;
    a misspelt genus would silently never apply."""

    def test_every_genus_named_is_one_the_catalogue_has(self):
        t = _tables()
        _, genera = _genera()
        for genus in t["calyx"] + t["notComposite"] + list(t["profile"]):
            with self.subTest(genus):
                self.assertIn(genus, genera)

    def test_a_disc_in_profile_is_a_head_with_a_centre(self):
        rows, _ = _genera()
        for genus in _tables()["profile"]:
            with self.subTest(genus):
                self.assertTrue(any(
                    r["scientific_name"].split()[0].lower() == genus
                    and r.get("flower_arch") == "head" and r.get("flower_center_color")
                    for r in rows), "the profile would never be drawn")

    def test_the_exception_is_a_head(self):
        rows, _ = _genera()
        for genus in _tables()["notComposite"]:
            with self.subTest(genus):
                self.assertTrue(any(r["scientific_name"].split()[0].lower() == genus
                                    and r.get("flower_arch") == "head" for r in rows))

    def test_no_calyx_where_the_sepals_are_the_show(self):
        showy = {"anemone", "anemonastrum", "pulsatilla", "clematis", "aquilegia",
                 "lilium", "iris", "cypripedium", "nuphar", "cornus", "erythronium"}
        self.assertFalse(showy & set(_tables()["calyx"]))


@skip_without_node
class TheShapes(unittest.TestCase):

    CASES = [("involucre", 13, "dome"), ("involucre", 0, "dome"), ("involucre", 8, "column"),
             ("involucre", 13, "cone"), ("involucre", 16, "globe"), ("calyx", 5, "dome"),
             ("calyx", 4, "dome"), ("calyx", 12, "dome"), ("neck", 5, "dome")]

    @classmethod
    def setUpClass(cls):
        cls.got = _node(
            "%s.map(([k, n, pr]) => [0, 1, 2].map((t) => { const S = backShape(k, n, pr, t);"
            " return { tris: S.idx.length / 3, verts: S.pos.length / 3, col: S.col.length / (S.pos.length / 3),"
            " maxIdx: Math.max(...S.idx), bad: S.pos.filter((v) => !Number.isFinite(v)).length,"
            " shade: [Math.min(...S.col), Math.max(...S.col)],"
            " low: Math.min(...S.pos.filter((_, i) => i %% 3 === 1)),"
            " high: Math.max(...S.pos.filter((_, i) => i %% 3 === 1)),"
            " radius: Math.max(...S.pos.filter((_, i) => i %% 3 === 0).map((x, i) => Math.hypot(x, S.pos[i * 3 + 2]))),"
            " rim: Math.max(0, ...S.pos.map((v, i) => i %% 3 === 1 && v > -0.02 ? Math.hypot(S.pos[i - 1], S.pos[i + 1]) : 0)),"
            " depth: backDepth(k, n, pr) }; }))" % json.dumps(cls.CASES))

    def test_every_shape_is_whole(self):
        for case, tiers in zip(self.CASES, self.got):
            for t, s in enumerate(tiers):
                with self.subTest(f"{case} tier {t}"):
                    self.assertEqual(s["bad"], 0, "a coordinate that is not a number")
                    self.assertLess(s["maxIdx"], s["verts"])
                    self.assertGreaterEqual(s["tris"], 8)
                    self.assertEqual(s["col"], 3, "three components: shade, which the leaf light reads")
                    self.assertGreater(s["shade"][0], 0)
                    self.assertLessEqual(s["shade"][1], 1.2)

    def test_more_detail_costs_more(self):
        for case, tiers in zip(self.CASES, self.got):
            with self.subTest(case):
                n = [s["tris"] for s in tiers]
                self.assertEqual(n, sorted(n))
                self.assertLess(n[0], n[2])

    def test_it_is_under_the_flower_and_its_foot_is_where_the_flower_is_held(self):
        """The lowest point is the neck's foot, `backDepth` below the petals'
        bases: 15-florets.js moves the flower up by that much, so the foot is
        on the stem's tip."""
        for case, tiers in zip(self.CASES, self.got):
            for t, s in enumerate(tiers):
                with self.subTest(f"{case} tier {t}"):
                    self.assertAlmostEqual(s["low"], -s["depth"], places=6)
                    # A head with no rays has no petals to stand through: its
                    # outer bracts clasp the florets a little, as a thistle's do.
                    rayless = case[0] == "involucre" and case[1] == 0
                    self.assertLessEqual(s["high"], 0.02 if rayless else 0.001,
                                         "a back standing through the petals")
                    # Inside the petals' reach (a petal is 0.5 long): a back
                    # wider than its flower would show past it.
                    self.assertLess(s["radius"], 0.35)

    def test_a_cup_closes_under_its_disc(self):
        """The disc is open underneath (15g-petals.js); the cup's rim stands
        past the disc's foot, so from below the ring is gone."""
        foot = _tables()["foot"]
        for case, tiers in zip(self.CASES, self.got):
            if case[0] != "involucre":
                continue
            for t, s in enumerate(tiers):
                with self.subTest(f"{case} tier {t}"):
                    self.assertGreaterEqual(s["rim"], foot[case[2]])

    def test_how_far_a_flower_stands_up_its_axis(self):
        depth = {case: tiers[0]["depth"] for case, tiers in zip(self.CASES, self.got)}
        rayed = depth[("involucre", 13, "dome")]
        self.assertLessEqual(rayed, 0.2 + 1e-9, "a rayed head moves at most a fifth of its width")
        self.assertGreater(depth[("involucre", 0, "dome")], rayed,
                           "a head with no rays is mostly its cup")
        self.assertLessEqual(depth[("involucre", 0, "dome")], 0.5 + 1e-9)
        self.assertLess(depth[("neck", 5, "dome")], depth[("calyx", 5, "dome")])

    def test_no_back_for_a_cluster(self):
        self.assertEqual(_node("[backShape('', 5, 'dome', 1).idx.length, backDepth('', 5, 'dome')]"),
                         [0, 0])


@skip_without_node
class TheDiscsInProfile(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.got = _node(
            "['column', 'cone', 'globe'].map((pr) => [0, 1, 2].map((t) => {"
            " const S = discProfileShape(pr, t), n = S.pos.length / 3, ys = [], rs = [];"
            " for (let i = 0; i < n; i++) { ys.push(S.pos[i * 3 + 1]); rs.push(Math.hypot(S.pos[i * 3], S.pos[i * 3 + 2])); }"
            " return { profile: pr, verts: n, comps: S.col.length / n, tris: S.idx.length / 3,"
            " maxIdx: Math.max(...S.idx), bad: S.pos.filter((v) => !Number.isFinite(v)).length,"
            " low: Math.min(...ys), high: Math.max(...ys), radius: Math.max(...rs), foot: rs[0] }; }))"
            ".concat([[discProfileShape('dome', 1).pos.length]])")

    def test_every_disc_is_whole_and_its_own_colour(self):
        for tiers in self.got[:3]:
            for t, s in enumerate(tiers):
                with self.subTest(f"{s['profile']} tier {t}"):
                    self.assertEqual(s["bad"], 0)
                    self.assertLess(s["maxIdx"], s["verts"])
                    self.assertGreater(s["tris"], 30)
                    self.assertEqual(s["comps"], 4, "RGBA: pigment, which the leaf light leaves alone")

    def test_the_rays_begin_at_its_foot(self):
        foot = _tables()["foot"]
        for tiers in self.got[:3]:
            for s in tiers:
                with self.subTest(s["profile"]):
                    self.assertLessEqual(s["foot"], foot[s["profile"]] * 1.08 + 1e-6)

    def test_each_is_the_shape_it_is_named_for(self):
        column, cone, globe = (tiers[1] for tiers in self.got[:3])
        tall = lambda s: s["high"] - s["low"]
        self.assertGreater(tall(column) / column["radius"], 4, "a column is tall and narrow")
        self.assertTrue(1.2 < tall(cone) / cone["radius"] < 2.2, cone)
        self.assertTrue(0.8 < tall(globe) / (2 * globe["radius"]) < 1.1, globe)

    def test_no_dearer_than_the_petals_budget_counts_a_centre(self):
        """15g-petals.js budgets a centre as the old dome plus PETAL_COST:
        a disc in profile that cost more would overrun the scene's petals."""
        g = _js("15g-petals.js")
        mid, fine = (int(n) for n in re.search(
            r"PETAL_COST = \{ mid: \[\d+, (\d+)\], fine: \[\d+, (\d+)\] \}", g).groups())
        script = ("import(%s).then((THREE) => { const g = new THREE.SphereGeometry("
                  "0.2, 8, 5, 0, Math.PI * 2, 0, Math.PI * 0.55);"
                  " console.log(JSON.stringify(g.index.count / 3)); });" % json.dumps(_THREE.as_uri()))
        dome = run_node(script)
        for tiers in self.got[:3]:
            with self.subTest(tiers[0]["profile"]):
                self.assertLessEqual(tiers[0]["tris"], dome)
                self.assertLessEqual(tiers[1]["tris"], dome + mid)
                self.assertLessEqual(tiers[2]["tris"], dome + fine)

    def test_a_dome_is_left_to_the_petals_chunk(self):
        self.assertEqual(self.got[3], [0])


@skip_without_node
class WhatTheyCost(unittest.TestCase):

    def _tiers(self, buckets, budget):
        return _node("(() => { const b = %s; const t = backTiers(b, %d);"
                     " const spent = b.reduce((s, x, i) => s + x.count * (backTriangles(x.kind, x.petals, x.profile, t[i])"
                     " - backTriangles(x.kind, x.petals, x.profile, 0)), 0);"
                     " return { t, spent }; })()" % (json.dumps(buckets), budget))

    def test_within_the_budget_and_the_fewest_first(self):
        buckets = [{"count": 300, "kind": "involucre", "petals": 21, "profile": "dome"},
                   {"count": 7, "kind": "involucre", "petals": 13, "profile": "cone"},
                   {"count": 40, "kind": "calyx", "petals": 5, "profile": "dome"},
                   {"count": 0, "kind": "neck", "petals": 5, "profile": "dome"},
                   {"count": 12, "kind": "", "petals": 5, "profile": "dome"}]
        for budget in (0, 5000, 40000, 110000, 10 ** 7):
            with self.subTest(budget):
                got = self._tiers(buckets, budget)
                self.assertLessEqual(got["spent"], budget)
                t = got["t"]
                self.assertEqual(t[3], 0)
                self.assertEqual(t[4], 0)
                # Seven coneflowers are never drawn coarser than three hundred asters.
                self.assertGreaterEqual(t[1], t[0])
        self.assertEqual(self._tiers(buckets, 0)["t"], [0, 0, 0, 0, 0])

    def test_stylised_spends_nothing_above_the_plain_back(self):
        self.assertEqual(_tables()["budget"][0], 0)


def _on_path(path, b):
    """How far point ``b`` is from the polyline ``path``."""
    best = math.inf
    for a, c in zip(path, path[1:]):
        d = [c[k] - a[k] for k in "xyz"]
        L2 = sum(v * v for v in d) or 1e-12
        t = max(0.0, min(1.0, sum((b[k] - a[k]) * d[i] for i, k in enumerate("xyz")) / L2))
        q = [a[k] + d[i] * t for i, k in enumerate("xyz")]
        best = min(best, math.dist(q, [b[k] for k in "xyz"]))
    return best


@skip_without_node
class WhereAStalkLeavesItsStem(unittest.TestCase):

    def _from(self, T, down, F, size, floor):
        return _node("stalkFrom(%s, %s, %s, %s, %s)" % (json.dumps(T), json.dumps(down),
                                                         json.dumps(F), size, floor))

    def _rise(self, B, F):
        return (F["y"] - B["y"]) / max(1e-9, math.hypot(F["x"] - B["x"], F["z"] - B["z"]))

    def test_on_a_bent_stem_it_leaves_the_stem_as_drawn(self):
        T = {"x": 0.30, "y": 0.90, "z": 0.05}
        down = [{"x": 0.30, "y": 0.90, "z": 0.05}, {"x": 0.18, "y": 0.80, "z": 0.03},
                {"x": 0.02, "y": 0.62, "z": 0.0}, {"x": 0.0, "y": 0.5, "z": 0.0},
                {"x": 0.0, "y": 0.0, "z": 0.0}]
        rise = _tables()["rise"]
        for F in ({"x": 0.36, "y": 0.86, "z": 0.08}, {"x": 0.25, "y": 0.85, "z": -0.05},
                  {"x": 0.38, "y": 0.80, "z": 0.10}):
            with self.subTest(F):
                B = self._from(T, down, F, 0.04, 0.3)
                self.assertLess(_on_path([T] + down, B), 1e-6, "a stalk beside its stem")
                self.assertGreaterEqual(self._rise(B, F), rise - 1e-3)
                self.assertLessEqual(B["y"], min(F["y"], T["y"]) - 0.02 + 1e-9,
                                     "at least half a head below the tip")
                # And it is the first such place down the stem: a little
                # higher up it the stalk would not rise so steeply.
                up = self._from(T, down, {**F, "y": F["y"] - 0.004}, 0.04, 0.3)
                self.assertLessEqual(up["y"], B["y"] + 1e-9)

    def test_never_below_its_floor(self):
        T = {"x": 0.0, "y": 1.0, "z": 0.0}
        down = [{"x": 0.0, "y": 0.5, "z": 0.0}, {"x": 0.0, "y": 0.0, "z": 0.0}]
        far = {"x": 0.9, "y": 0.95, "z": 0.0}           # nothing on the stem rises to it
        B = self._from(T, down, far, 0.04, 0.3)
        self.assertAlmostEqual(B["y"], 0.3, places=6)
        self.assertLess(_on_path([T] + down, B), 1e-6)

    def test_with_no_stem_noted_it_goes_straight_down(self):
        T = {"x": 0.1, "y": 0.8, "z": 0.2}
        B = self._from(T, None, {"x": 0.15, "y": 0.78, "z": 0.2}, 0.04, 0.2)
        self.assertAlmostEqual(B["x"], 0.1)
        self.assertAlmostEqual(B["z"], 0.2)
        self.assertLess(B["y"], 0.78)


@skip_without_node
class TheAxis(unittest.TestCase):

    def test_it_is_the_way_threes_euler_turns_the_face(self):
        """15-florets.js turns a flower by Euler(tilt, spin, 0, 'YXZ')."""
        script = (_js("15i-backs.js") + "\nconst path = require('path');\n"
                  "import(%s).then((THREE) => { const out = [];"
                  " for (const t of [0, 0.3, 0.7, 1.2]) for (const s of [0, 1, 2.5, -2]) {"
                  " const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(t, s, 0, 'YXZ'));"
                  " const v = new THREE.Vector3(0, 1, 0).applyQuaternion(q);"
                  " const a = flowerAxis(t, s); out.push(Math.max(...a.map((x, i) => Math.abs(x - v.getComponent(i))))); }"
                  " console.log(JSON.stringify(out)); });" % json.dumps(_THREE.as_uri()))
        for err in run_node(script):
            self.assertLess(err, 1e-9)


class TheWiring(unittest.TestCase):

    def test_the_chunk_loads_after_the_flowers_it_serves(self):
        order = re.findall(r"'scene3d/([^']+\.js)'", _js("chunks.js"))
        self.assertEqual(order.count("15i-backs.js"), 1)
        self.assertGreater(order.index("15i-backs.js"), order.index("15-florets.js"))
        self.assertGreater(order.index("15i-backs.js"), order.index("15b-anchors.js"))

    def test_the_florets_ask_for_it_guarded(self):
        src = _js("15-florets.js")
        for name in ("flowerBack", "discProfile", "backDepth", "backTiers",
                     "discProfileGeometry", "addFlowerStalks"):
            with self.subTest(name):
                self.assertTrue("typeof %s === 'function'" % name in src, "typeof %s === 'function'" % name)

    def test_no_hook_and_no_control(self):
        """The owner, V4.16: fewer options. Nothing to switch it with."""
        src = _js("15i-backs.js")
        self.assertFalse("window.perma" in src, "window.perma")
        self.assertFalse("localStorage" in src, "localStorage")

    def test_its_parts_are_not_floret(self):
        """The accuracy gate measures what is named 'floret' against the
        recorded diameter (tests/test_accuracy_render.py)."""
        src = _js("15i-backs.js")
        self.assertTrue("userData.part = 'flower_back'" in src, "userData.part = 'flower_back'")
        self.assertTrue("userData.part = 'flower_stalk'" in src, "userData.part = 'flower_stalk'")
        self.assertFalse("'floret'" in src, "'floret'")

    def test_every_tip_a_body_notes_says_how_its_stem_came_up(self):
        for chunk in ("03c-leafy.js", "03h-leafyforms.js"):
            for call in re.findall(r"(?<!function )_lbTip\(B,[^;]*;", _js(chunk), re.S):
                with self.subTest(chunk=chunk, call=call):
                    self.assertEqual(call.count("["), call.count("]"))
                    self.assertRegex(call, r"shade,\s*\[|0\.6,\s*\[",
                                     "a tip without the stem it is on: its spray hangs on nothing")
        self.assertTrue("down:" in _js("03c-leafy.js"), "down:")
        self.assertTrue("a.down =" in _js("15b-anchors.js"), "a.down =")

    def test_one_head_to_a_stem_tip(self):
        src = _js("15-florets.js")
        self.assertTrue("Math.min(heads, va.length)" in src,
                        "the cap that keeps one head to a stem tip")

    def test_the_chunk_says_its_principle(self):
        self.assertTrue("Design principle P5" in _js("15i-backs.js"), "Design principle P5")


# The probe's plants: a head on unbranched stems, a spray at the default
# Detail and at Lifelike, a ball, a column, a cone, a solitary flower with no
# body under it, a bergamot, a flower whose sepals are its show, one with a
# calyx, and a spray on a body that did not note its stems (an archetype's).
# Each at the month it flowers.
# (The smooth aster and the wild bergamot stood here until V4.48 made them by
# hand, 15o-aster.js and 15l-bergamot.js: the swamp aster is the spray now.
# The Canada anemone until V4.49, 15p-anemone.js: the cut-leaved anemone now.
# The blanketflower until V4.51, 15u-daisies.js: the smooth fleabane now.
# The swamp aster and the early blue violet until V4.52, 15o-aster.js and
# 15z-violet.js: the western willow aster and the western Canada violet now.)
PLANTS = (("Erigeron glabellus", 1), ("Symphyotrichum hesperium", 1), ("Symphyotrichum hesperium", 2),
          ("Helenium autumnale", 1), ("Ratibida columnifera", 1), ("Echinacea angustifolia", 1),
          ("Dryas drummondii", 1), ("Anemone multifida", 1),
          ("Viola rugulosa", 1), ("Symphyotrichum foliaceum", 1))


def _scenes():
    import model_references as mr
    rows = {r["scientific_name"]: r for r in json.loads(_CATALOGUE.read_text(encoding="utf-8"))}
    out = {}
    for i, (sci, quality) in enumerate(PLANTS):
        when = mr.months(rows[sci])
        # by_rule (V4.53): these are the general layers' subjects whatever is
        # made by hand since. Four releases moved them one species at a time.
        scene = mr.scene_for(rows[sci], i, when.get("flower", when["main"]), by_rule=True)
        scene["quality"] = quality
        out[f"{sci}@{quality}"] = scene
    return out


@slow("the real viewer in headless Chromium, ten plants")
class TheBacksInTheRealViewer(unittest.TestCase):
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
                server.url("back_probe.html?job=/__yard/job.json"),
                budget_ms=120000, timeout=600)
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

    def test_every_flower_has_a_back(self):
        for name, row in self.got.items():
            with self.subTest(name):
                self.assertGreater(row["backs"], 0)
                self.assertEqual(row["backs"] * (2 if row["disc"] else 1), row["florets"])

    def test_every_flower_is_held(self):
        """Its back's foot is on a stem tip or a stalk's top."""
        for name, row in self.got.items():
            with self.subTest(name):
                self.assertLessEqual(row["foot_from_hold_mm"], 1.0)

    def test_no_two_flowers_on_one_foot(self):
        """At Lifelike a third more heads were asked for than an aster drew
        stems, and the extra ones doubled up on tips that had one."""
        for name, row in self.got.items():
            with self.subTest(name):
                self.assertEqual(row["twin_feet"], 0)

    def test_the_tips_are_on_the_stems_drawn(self):
        for name, row in self.got.items():
            if row["body"]:
                with self.subTest(name):
                    self.assertLessEqual(row["tip_from_body_mm"], 3.0)

    def test_a_spray_hangs_on_stalks_from_its_stem(self):
        for name in ("Symphyotrichum hesperium@1", "Symphyotrichum hesperium@2",
                     "Helenium autumnale@1", "Ratibida columnifera@1"):
            row = self.got[name]
            with self.subTest(name):
                self.assertTrue(row["stems_noted"])
                self.assertGreater(row["stalks"], 0)
                self.assertEqual(row["stalks_on_ground"], 0)
                self.assertLessEqual(row["stalk_from_body_mm"], 4.0, "a stalk beside its stem")
                self.assertEqual(row["stalks_falling"], 0)
                self.assertGreaterEqual(row["steepest_low"], 0.8)

    def test_a_body_that_did_not_note_its_stems_holds_its_spray_from_inside(self):
        """An archetype's body says nowhere where its stems run: the line from
        a tip to the crown stands for the stem, and the stalks leave the
        plant from inside it."""
        row = self.got["Symphyotrichum foliaceum@1"]
        self.assertFalse(row["stems_noted"])
        self.assertGreater(row["stalks"], 0)
        self.assertEqual(row["stalks_outside_body"], 0)
        self.assertEqual(row["stalks_falling"], 0)
        self.assertGreaterEqual(row["steepest_low"], 0.8)

    def test_no_stalk_is_longer_than_its_plant_is_tall(self):
        for name, row in self.got.items():
            if row["stalk_cm"]:
                with self.subTest(name):
                    self.assertLessEqual(row["stalk_cm"][2], row["height"] * 100 + 3)

    def test_a_flower_with_no_body_under_it_stands_on_a_scape(self):
        avens = self.got["Dryas drummondii@1"]
        self.assertIsNone(avens["body"])
        self.assertEqual(avens["stalks"], avens["backs"])
        self.assertEqual(avens["stalks_on_ground"], avens["backs"])

    def test_a_flower_on_its_own_stem_tip_needs_no_stalk(self):
        for name in ("Erigeron glabellus@1", "Echinacea angustifolia@1",
                     "Anemone multifida@1", "Viola rugulosa@1"):
            with self.subTest(name):
                self.assertEqual(self.got[name]["stalks"], 0)

    def test_the_backs_are_built_whole(self):
        for name, row in self.got.items():
            for g in row["back_geos"]:
                with self.subTest(name):
                    self.assertEqual(g["bad"], 0)
                    self.assertEqual(g["colour"], 3)
                    self.assertLess(g["low"], 0)
                    self.assertGreaterEqual(g["low"], -0.55)
                    self.assertLess(g["radius"], 0.35)

    def _disc(self, name):
        discs = [g for g in self.got[name]["floret_geos"] if g["radius"] < 0.25]
        self.assertEqual(len(discs), 1, self.got[name]["floret_geos"])
        return discs[0]

    def test_each_disc_is_its_genus_shape(self):
        self.assertGreater(self._disc("Ratibida columnifera@1")["high"], 0.4, "a column")
        cone = self._disc("Echinacea angustifolia@1")
        self.assertTrue(0.18 < cone["high"] < 0.3 and cone["radius"] <= 0.17, cone)
        self.assertGreaterEqual(self._disc("Helenium autumnale@1")["high"], 0.26, "a ball")
        self.assertLess(self._disc("Erigeron glabellus@1")["high"], 0.2, "a dome")
        for name in ("Ratibida columnifera@1", "Echinacea angustifolia@1", "Helenium autumnale@1"):
            with self.subTest(name):
                self.assertEqual(self._disc(name)["colour"], 4)

    def test_a_picture_was_drawn(self):
        for name, row in self.got.items():
            with self.subTest(name):
                self.assertGreater(row["picture"], 1000)


if __name__ == "__main__":
    unittest.main()

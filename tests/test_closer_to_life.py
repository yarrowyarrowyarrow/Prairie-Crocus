"""
tests/test_closer_to_life.py — the gardener, the insect you fly as, petals
and leaves, closer to life (V4.34, F356 to F359;
docs/plans/V4.34-closer-to-life.md).

What a test can hold of a picture: the pure parts run under Node word for
word (a bee's plates, a wing's outline, the petals' budget, the head's shape,
the leaf shader's hooks), the vocabularies the viewer draws from are held to
Python's, and the wiring is read from the source. How any of it LOOKS was
read off pictures of the real viewer (the plan's sheets) and is the owner's
to judge on a graphics card (docs/OWNER_CHECKS.md).
"""

import json
import os
import pathlib
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests._support import run_node, skip_without_node  # noqa: E402

_ROOT = pathlib.Path(__file__).resolve().parent.parent
_S3D = _ROOT / "html" / "scene3d"


def _js(name):
    return (_S3D / name).read_text(encoding="utf-8")


def _function(name, chunk):
    """The source of top-level ``function name(…) {…}`` in ``chunk``."""
    code = _js(chunk)
    i = code.index(f"\nfunction {name}(") + 1
    return code[i:code.index("\n}\n", i) + 3]


def _order():
    chunks = _js("chunks.js")
    return lambda name: chunks.index(f"'scene3d/{name}'")


@skip_without_node
class ABeesPlates(unittest.TestCase):
    """The abdomen is six plates, each its own colour (06c-flyer.js)."""

    def _plates(self, app):
        return run_node(_function("beePlates", "06c-flyer.js")
                        + "console.log(JSON.stringify(beePlates(%s)));" % json.dumps(app))

    def test_six_recorded_tergites_are_drawn_as_recorded(self):
        cols = ["#f2c12e", "#d8722a", "#d8722a", "#f2c12e", "#26211c", "#26211c"]
        self.assertEqual(self._plates({"band_colours": cols, "fuzz": "#fff", "dark": "#000"}), cols)

    def test_fewer_recorded_are_spread_over_the_six_in_order(self):
        got = self._plates({"band_colours": ["#a", "#b", "#c"], "fuzz": "#f", "dark": "#d"})
        self.assertEqual(got, ["#a", "#a", "#b", "#b", "#c", "#c"])

    def test_with_no_record_the_count_of_bands_stands_in(self):
        got = self._plates({"bands": 2, "fuzz": "#f", "dark": "#d"})
        self.assertEqual(got, ["#f", "#d", "#f", "#d", "#d", "#d"])
        self.assertEqual(self._plates({"bands": 0, "fuzz": "#f", "dark": "#d"}), ["#d"] * 6)

    def test_a_recorded_bee_is_never_given_a_colour_it_does_not_have(self):
        """Nothing invented (P9): every plate is one of the recorded colours."""
        cols = ["#26211c", "#f2c12e", "#f2c12e", "#26211c", "#26211c", "#26211c"]
        got = self._plates({"band_colours": cols, "fuzz": "#ff00ff", "dark": "#00ff00",
                            "cuckoo": True})
        self.assertTrue(set(got) <= set(cols), got)


@skip_without_node
class AWingsOutline(unittest.TestCase):
    """A butterfly's wing is cut to the outline its record names."""

    def _outlines(self):
        from src.data_quality import WING_SHAPES
        return WING_SHAPES, run_node(
            _function("_lepOutline", "06c-flyer.js")
            + "const out = {}; for (const s of %s) out[s] = _lepOutline(s, false);"
              "console.log(JSON.stringify(out));" % json.dumps(list(WING_SHAPES)))

    def test_every_recorded_shape_has_both_wings(self):
        shapes, out = self._outlines()
        for shape in shapes:
            with self.subTest(shape):
                for wing in ("fore", "hind"):
                    pts = out[shape][wing]
                    self.assertGreaterEqual(len(pts), 8)
                    for x, y in pts:
                        self.assertTrue(0 <= x <= 1 and 0 <= y <= 1, (shape, wing, x, y))

    def test_a_tailed_hind_wing_has_its_tail(self):
        """The one shape whose outline is what it is known by: the hind wing
        reaches the card's foot in a tail no rounded wing has."""
        _, out = self._outlines()
        low = lambda pts: max(y for _, y in pts)
        self.assertEqual(low(out["tailed"]["hind"]), 1.0)
        self.assertLess(low(out["rounded"]["hind"]), 1.0)
        self.assertNotEqual(out["tailed"]["hind"], out["rounded"]["hind"])

    def test_every_recorded_pattern_is_painted(self):
        from src.data_quality import WING_PATTERNS
        code = _js("06c-flyer.js")
        for pattern in WING_PATTERNS:
            with self.subTest(pattern):
                self.assertIn(f"'{pattern}'", code,
                              "a wing_pattern the catalogue records and the painter never reads")


@skip_without_node
class ThePetalsBudget(unittest.TestCase):
    """Detail goes to the kinds with the fewest flowers, out of one budget."""

    def _tiers(self, buckets, budget):
        code = _js("15g-petals.js")
        code = code[code.index("const PETAL_TIERS"):code.index("// A petal's half-width")] \
            + re.search(r"^const PETAL_COST = .*;$", code, re.M).group(0) \
            + _function("petalTiers", "15g-petals.js")
        return run_node(code + "console.log(JSON.stringify(petalTiers(%s, %s)));"
                        % (json.dumps(buckets), budget))

    def test_a_few_big_flowers_get_the_fine_petal(self):
        self.assertEqual(self._tiers([{"count": 40, "petals": 13}], 90000), [2])

    def test_a_bed_of_asters_does_not_take_the_scene_with_it(self):
        """3,400 heads of 20 rays: 68,000 petals. At the fine petal's 13
        triangles more each that is 884,000 triangles for one kind."""
        asters = {"count": 3400, "petals": 20}
        few = {"count": 40, "petals": 13}
        tiers = self._tiers([asters, few], 220000)
        self.assertEqual(tiers[1], 2, "the few big flowers are served first")
        self.assertLess(tiers[0], 2, "and the asters take what is left")

    def test_the_whole_never_spends_more_than_the_budget(self):
        buckets = [{"count": c, "petals": p, "disc": d} for c, p, d in
                   ((3400, 20, True), (900, 5, False), (40, 13, True), (220, 8, True),
                    (5000, 5, False), (12, 60, True), (360, 5, True))]
        per = {0: (0, 0), 1: (3, 20), 2: (13, 170)}
        for budget in (0, 5000, 90000, 220000):
            tiers = self._tiers(buckets, budget)
            spent = sum(b["count"] * (b["petals"] * per[t][0] + (per[t][1] if b["disc"] else 0))
                        for b, t in zip(buckets, tiers))
            self.assertLessEqual(spent, budget, (budget, tiers))
        self.assertEqual(self._tiers(buckets, 0), [0] * len(buckets))

    def test_a_centre_is_counted_too(self):
        """An anemone's boss of stamens is some 200 triangles and it has five
        petals: counted by its petals alone, 360 flowers cost 23,000 and
        spent 97,000 (the first build went a third over its budget so)."""
        anemones = {"count": 360, "petals": 5, "disc": True}
        self.assertEqual(self._tiers([anemones], 30000), [1])
        self.assertEqual(self._tiers([dict(anemones, disc=False)], 30000), [2])

    def test_the_floret_layer_asks_and_keeps_the_old_petal_for_the_others(self):
        florets = _js("15-florets.js")
        self.assertIn("petalTiers(", florets)
        self.assertIn("PETAL_BUDGET[", florets)
        # The nodding flowers and the pond's ask with no tier and get the flat
        # petal and the material with no colour of its own: a geometry with
        # no colour under a vertex-coloured material draws black.
        self.assertIn("floretMaterial(!!geo.attributes.color)", florets)
        self.assertIn("vertexColors: !!pigment", florets)

    def test_pigment_is_four_components(self):
        """01c-leaves.js takes a three-component colour as baked shade and
        divides it back out of the pigment; a petal's gradient must not go
        the same way."""
        petals = _js("15g-petals.js")
        self.assertEqual(petals.count("Float32BufferAttribute(out.col, 4)"), 1)
        self.assertIn("Float32BufferAttribute(col, 4)", petals)
        self.assertNotIn("Float32BufferAttribute(col, 3)", petals)
        self.assertIn("USE_COLOR_ALPHA", _js("01c-leaves.js"))


@skip_without_node
class TheGardenersHead(unittest.TestCase):
    """One surface shaped from a ball (20b-gardener.js _headShape)."""

    def _at(self, pts):
        return run_node(_function("_headShape", "20b-gardener.js")
                        + "console.log(JSON.stringify(%s.map((p) => _headShape(p[0], p[1], p[2]))));"
                        % json.dumps(pts))

    def test_it_is_the_same_on_both_sides(self):
        pts = [[0.6, 0.2, -0.77], [0.37, 0.03, -0.93], [0.62, -0.2, -0.76], [0.5, -0.7, 0.5]]
        right = self._at(pts)
        left = self._at([[-x, y, z] for x, y, z in pts])
        for a, b in zip(right, left):
            self.assertAlmostEqual(a[0], -b[0], places=9)
            self.assertAlmostEqual(a[1], b[1], places=9)
            self.assertAlmostEqual(a[2], b[2], places=9)

    def test_a_jaw_narrower_than_the_skull_and_a_face_flatter_than_the_back(self):
        temple, jaw, front, back, crown, chin = self._at(
            [[1, 0.3, 0], [0.8, -0.6, 0], [0, 0, -1], [0, 0, 1], [0, 1, 0], [0, -1, 0]])
        self.assertGreater(temple[0], jaw[0] / 0.8 * 1.0 * 1.05)
        self.assertLess(-front[2], back[2])
        # A head is taller than it is wide, and about a person's: 23 cm by 15.
        self.assertAlmostEqual(crown[1] - chin[1], 0.23, delta=0.02)
        self.assertAlmostEqual(2 * self._at([[1, 0, 0]])[0][0], 0.155, delta=0.02)

    def test_the_sockets_are_set_back_and_the_chin_comes_forward(self):
        socket, between, chin, mouth = self._at(
            [[0.37, 0.03, -0.928], [0, 0.03, -0.9995], [0, -0.82, -0.572], [0.6, -0.82, -0.572 * 0.6]])
        self.assertGreater(socket[2], between[2] * 0.93, "a socket is behind the bridge of the nose")
        self.assertLess(chin[2], 0, "the chin is in front of the head's middle")


class TheLeafsRelief(unittest.TestCase):
    """A midrib, veins and a fold, drawn by the shader (01c-leaves.js)."""

    def test_only_a_geometry_that_says_where_it_is_on_the_leaf_gets_it(self):
        """A geometry with no `uv` reads as all midrib: every leaf of a baked
        model or an older builder would be drawn a pale stripe."""
        self.assertIn("!!arch.attributes.uv", _js("04-quality.js"))
        surface = _js("01b-surface.js")
        self.assertIn("(relief ? '|r' : '')", surface,
                      "the relief is not in the material's key or its program's")
        self.assertEqual(surface.count("(relief ? '|r' : '')"), 2)
        self.assertIn("relief = !!relief && !STYLISED", surface)

    def test_what_is_not_a_leaf_is_left_alone(self):
        leafy = _js("03c-leafy.js")
        self.assertIn(".fill(9)", leafy, "a stem's vertices must not read as a leaf's")
        self.assertIn("abs( vLeafUv.x ) < 1.5", _js("01c-leaves.js"))

    def test_veins_along_a_grass_and_across_a_broad_leaf(self):
        leaves = _js("01c-leaves.js")
        m = re.search(r"const LEAF_PARALLEL = \{([^}]*)\};", leaves)
        shapes = set(re.findall(r"(\w+): 1", m.group(1)))
        self.assertEqual(shapes, {"linear", "strap", "needle", "awl", "scale"})
        # A top-level const is not on `window`: asked for there it is never found.
        for name in ("03c-leafy.js", "03d-woody.js"):
            self.assertNotIn("window.LEAF_PARALLEL", _js(name))

    def test_it_fades_where_a_vein_is_thinner_than_a_pixel(self):
        leaves = _js("01c-leaves.js")
        self.assertIn("fwidth( vLeafUv.x )", leaves)
        self.assertRegex(leaves, r"float lrF = fwidth\(.*LEAF_VEINS")
        self.assertRegex(leaves, r"lrShow = [^;]*lrF")

    def test_it_costs_no_triangle(self):
        """The budget a leafy plant spends is counted off a leaf actually
        built (leafyLeafCost): a relief in geometry would have bought fewer
        leaves. It adds an attribute and nothing to the index."""
        leafy = _js("03c-leafy.js")
        blade = leafy[leafy.index("function _lbBlade("):leafy.index("// One leaf of any outline")]
        self.assertEqual(blade.count("B.idx.push("), 2)
        self.assertEqual(blade.count("B.pos.push("), 2)


class ACardsRelief(unittest.TestCase):
    """A cut-out card is painted twice: its outline, and what is on it."""

    def test_the_mask_and_the_relief_are_one_set_of_strokes(self):
        woody = _js("03d-woody.js")
        paint = woody[woody.index("function _wdPaintLeaf("):woody.index("function _wdLeafShape(")]
        self.assertEqual(paint.count("_wdLeafShape("), 2, "painted once on each canvas")
        self.assertIn("S.setTransform(g.getTransform())", paint)

    def test_unpainted_is_neutral_and_the_material_is_lifted_by_it(self):
        woody = _js("03d-woody.js")
        self.assertIn("g.fillStyle = _wdGrey(CARD_NEUTRAL)", woody)
        for name in ("01b-surface.js", "15c-woodybloom.js"):
            self.assertIn("mat.color.setScalar(255 / CARD_NEUTRAL)", _js(name))

    def test_leaves_whorls_and_flower_clusters_all_have_one(self):
        self.assertIn("woodyMask(key, cv, relief)", _js("03d-woody.js"))
        self.assertIn("woodyMask('whorl|' + shape, cv, relief)", _js("03h-leafyforms.js"))
        self.assertIn("shade: cardShade(relief)", _js("15c-woodybloom.js"))


class TheWiring(unittest.TestCase):

    def test_the_chunks_load_in_order(self):
        at = _order()
        self.assertLess(at("06-fly.js"), at("06c-flyer.js"))
        self.assertLess(at("06c-flyer.js"), at("21-critters.js"))
        self.assertLess(at("15-florets.js"), at("15g-petals.js"))
        self.assertLess(at("01b-surface.js"), at("01c-leaves.js"))
        self.assertLess(at("03d-woody.js"), at("15c-woodybloom.js"))

    def test_one_body_for_the_flyer(self):
        fly = _js("06-fly.js")
        self.assertNotIn("function makeBeeAvatar", fly)
        self.assertNotIn("function makeButterflyAvatar", fly)
        flyer = _js("06c-flyer.js")
        self.assertIn("function makeBeeAvatar(app, lod)", flyer)
        self.assertIn("function makeButterflyAvatar(moth, app, lod)", flyer)
        # 09 is the only chunk that may not register a hook, but nor does this.
        self.assertNotIn("window.perma", flyer)

    def test_a_body_length_is_the_bodys(self):
        """Antennae and trailing legs are not part of a bee's 15 mm: both
        places that size a creature measure `core` where a body has one."""
        self.assertIn("setFromObject(beeAvatar.userData.core || beeAvatar)", _js("06-fly.js"))
        self.assertIn("setFromObject(obj.userData.core || obj)", _js("07-wildlife.js"))
        self.assertIn("g.userData.core = core;", _js("06c-flyer.js"))

    def test_an_ambient_one_is_the_same_animal_with_less_hair(self):
        critters = _js("21-critters.js")
        self.assertIn("makeBeeAvatar(app, 0)", critters)
        self.assertIn("makeButterflyAvatar(app.kind === 'moth', app, 0)", critters)

    def test_the_flyer_shows_its_back(self):
        fly = _js("06-fly.js")
        self.assertIn("beeAvatar.rotation.x = _AVATAR_PITCH;", fly)
        m = re.search(r"const _AVATAR_PITCH = ([\d.]+);", fly)
        self.assertTrue(0.3 < float(m.group(1)) < 1.2)
        # It is turned after it is measured: a tipped body's length along z
        # is shorter than the body.
        size = fly[fly.index("function _sizeAvatarToLife"):fly.index("function _viewHalfHeight")]
        self.assertLess(size.index("setFromObject("), size.index("rotation.x = _AVATAR_PITCH"))

    def test_the_gardener_casts_a_shadow(self):
        gardener = _js("20b-gardener.js")
        loft = gardener[gardener.index("function _loft("):gardener.index("function _ball(")]
        self.assertIn("m.castShadow = true;", loft)


if __name__ == "__main__":
    unittest.main()

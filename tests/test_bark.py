"""
tests/test_bark.py — bark round its own stem, and a twig that is not a slab
(V4.63, F369).

``html/scene3d/02f-bark.js`` paints eight patterns and wears them round a
stem; ``html/scene3d/22e-woodybark.js`` says what nine species' barks are. What
holds them together:

* a pattern tiles both ways, is the same each time it is painted, says
  something, and carries no colour of its own;
* a species' row names a plant the catalogue has, patterns there are, and
  colours; its looks run from the thinnest wood to the thickest;
* every body the app grows says where each vertex of its wood is on its own
  stem, so a pattern does not depend on where the plant stands;
* a twig too thin for a tube is two triangles that turn to face the eye, at
  its true thickness; a cane's prickles are two more, only on wood thick
  enough to carry them;
* wood is drawn after the soft shadow it stands in, a plant drawn by rule wears
  its class, and Stylised keeps its flat facets.

With ``--all`` the real viewer draws them (``html/bark_probe.html``): a trunk
40 m from the scene's middle has the bark one at the middle has, a birch
whitens as it thickens, a bare shrub is as full from every side, and nothing
the shadow does reaches a stem's foot. How they LOOK is the owner's to judge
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
from tests.test_hand_models import _STUBS                     # noqa: E402

_S3D = pathlib.Path(ROOT) / "html" / "scene3d"
_THREE = pathlib.Path(ROOT) / "html" / "vendor" / "three" / "three.module.js"
_CORE = pathlib.Path(ROOT) / "html" / "vendor" / "three" / "three.core.js"

#: The two chunks, with what they call on: a colour, the seeded numbers, and
#: the leafy bodies' small vectors (03c-leafy.js).
def _code():
    return ("globalThis.window = globalThis; let STYLISED = false;\n" + _STUBS + _js("03c-leafy.js")
            + _js("02f-bark.js") + _js("22e-woodybark.js"))


def _js(name):
    return (_S3D / name).read_text(encoding="utf-8")


def _chunks():
    return re.findall(r"'scene3d/([\w.-]+)'", _js("chunks.js"))


def _catalogue():
    from src.existing_trees import records
    from src.scene_contract import _species_of
    rows = json.loads((pathlib.Path(ROOT) / "data" / "plants_master.json").read_text(encoding="utf-8")) + list(records())
    return {_species_of(r): r for r in rows}


@skip_without_node
class ThePatterns(unittest.TestCase):
    """Painted small (96 texels a side), which every pattern can be: its marks
    are in metres and its fields in cells."""

    @classmethod
    def setUpClass(cls):
        cls.got = run_node(_code() + """
const out = {};
for (const name in BARK_SHEETS) {
  const a = barkBytes(name, 96), b = barkBytes(name, 96), row = { w: a.w, h: a.h, same: true, tall: BARK_SHEETS[name].tall };
  for (const part of ['skin', 'relief']) for (let i = 0; i < a[part].length; i++) if (a[part][i] !== b[part][i]) row.same = false;
  // The step across the sheet's own edge against the steps inside it, across and up.
  const step = (x0, y0, x1, y1) => { let d = 0; for (const part of ['skin', 'relief']) for (let k = 0; k < 4; k++)
    d += Math.abs(a[part][(y0 * a.w + x0) * 4 + k] - a[part][(y1 * a.w + x1) * 4 + k]); return d; };
  const cols = [], rows = [];
  for (let x = 0; x < a.w; x++) { let d = 0; for (let y = 0; y < a.h; y++) d += step(x, y, (x + 1) % a.w, y); cols.push(d / a.h); }
  for (let y = 0; y < a.h; y++) { let d = 0; for (let x = 0; x < a.w; x++) d += step(x, y, x, (y + 1) % a.h); rows.push(d / a.w); }
  const most = (v) => Math.max(...v.slice(0, -1));
  row.across = [cols[a.w - 1], most(cols)]; row.up = [rows[a.h - 1], most(rows)];
  // How far each channel ranges over it.
  row.range = {};
  [['tone', 'skin', 0], ['mark', 'skin', 1], ['bare', 'skin', 2], ['high', 'skin', 3],
   ['slopeX', 'relief', 0], ['slopeY', 'relief', 1], ['veil', 'relief', 3]].forEach(([k, part, c]) => {
    let lo = 255, hi = 0; for (let i = c; i < a[part].length; i += 4) { lo = Math.min(lo, a[part][i]); hi = Math.max(hi, a[part][i]); }
    row.range[k] = [lo, hi];
  });
  let marked = 0; for (let i = 1; i < a.skin.length; i += 4) if (a.skin[i] > 100) marked++;
  row.marked = marked / (a.skin.length / 4);
  out[name] = row;
}
console.log(JSON.stringify(out));""")

    def test_there_are_ten_and_each_is_the_same_twice(self):
        self.assertEqual(sorted(self.got), ["aspen", "furrow", "lens", "old", "paper", "plates", "pores", "ridge", "smooth", "stem", "strips"])
        for name, row in self.got.items():
            with self.subTest(name):
                self.assertTrue(row["same"], "painted from a clock or a counter: two installs would differ")
                self.assertEqual((row["w"], row["h"]), (96, 96 * row["tall"]))

    def test_each_tiles_both_ways(self):
        """A step across the sheet's edge no larger than the largest within it:
        a stem wears a sheet round itself with no seam, and one above another."""
        for name, row in self.got.items():
            for way in ("across", "up"):
                edge, most = row[way]
                with self.subTest(f"{name} {way}"):
                    self.assertLessEqual(edge, most * 1.02)

    def test_each_says_something(self):
        for name, row in self.got.items():
            with self.subTest(name):
                self.assertGreater(row["range"]["tone"][1] - row["range"]["tone"][0], 90, "one flat tone")
                self.assertGreater(row["range"]["mark"][1], 90, "no dash, pore or furrow on it")
                self.assertTrue(0.002 < row["marked"] < 0.45, f"marks over {row['marked']:.3f} of it")
                for slope in ("slopeX", "slopeY"):
                    lo, hi = row["range"][slope]
                    self.assertTrue(lo < 127 < hi, "no relief to light")
                self.assertGreater(row["range"]["veil"][1] - row["range"]["veil"][0], 150,
                                   "two looks meet in a line where this noise is flat")

    def test_none_has_a_colour_of_its_own(self):
        """One sheet serves a young poplar, a willow and an alder."""
        code = _js("02f-bark.js")
        painters = code[code.index("// ── the eleven"):code.index("const BARK_SHEETS")]
        self.assertIsNone(re.search(r"#[0-9a-fA-F]{6}|THREE\.Color", painters))


@skip_without_node
class TheSpecies(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.got = run_node(_code() + "console.log(JSON.stringify([WOODY_BARKS, BARK_LOOKS, Object.keys(BARK_SHEETS)]));")

    def test_each_is_a_woody_plant_the_catalogue_has(self):
        """A tree or a shrub, or a groundcover drawn as a shrub's body: the
        Creeping Juniper is recorded as a groundcover and is wood all the same.
        Or a vine whose stems last the winter, which is one with a row of its
        own among those drawn by hand (22j-twining.js)."""
        from src.shrub_habit import form_for
        from src.vine_habit import is_vine
        rows, twining = _catalogue(), _js("22j-twining.js")
        for key in self.got[0]:
            with self.subTest(key):
                self.assertIn(key, rows)
                self.assertTrue(rows[key]["plant_type"] in ("tree", "shrub") or form_for(rows[key])
                                or (is_vine(rows[key]) and f"'{key}': {{ cover:" in twining), "nothing in it is wood")

    def test_each_look_is_a_pattern_there_is_in_colours_there_are(self):
        rows, classes, sheets = self.got
        for key, spec in {**rows, **classes}.items():
            for look in spec["looks"] + ([spec["foot"]] if spec.get("foot") else []):
                with self.subTest(f"{key} {look['sheet']}"):
                    self.assertIn(look["sheet"], sheets)
                    self.assertEqual(len(look["face"]), 2)
                    for c in look["face"] + [look["under"], look["mark"]]:
                        if key in classes:
                            self.assertTrue(0 < c < 1.5, "a class multiplies the plant's own recorded colour")
                        else:
                            self.assertRegex(c, r"^#[0-9a-f]{6}$")

    def test_the_looks_run_from_thin_wood_to_thick(self):
        rows, classes, _ = self.got
        for key, spec in {**rows, **classes}.items():
            with self.subTest(key):
                self.assertNotIn("from", spec["looks"][0], "the thinnest wood has a look too")
                last = 0
                for look in spec["looks"][1:]:
                    a, b = look["from"]
                    self.assertTrue(last <= a < b < 0.5, look)
                    last = a
                if spec.get("foot"):
                    self.assertLess(spec["foot"]["from"][0], spec["foot"]["from"][1])
                    # (A Scots Pine is grey-brown to a third of its height, and orange above: V5.39.)
                    self.assertTrue(0 < spec["foot"]["up"] < (6 if key == "pinus sylvestris" else 3))

    def test_the_five_classes_are_the_catalogues_five_words(self):
        said = {(r.get("bark_texture") or "").lower() for r in _catalogue().values()} - {""}
        self.assertLessEqual(said, set(self.got[1]))
        self.assertIn("furrowed", self.got[1], "what a plant with no word wears")

    def test_by_rule_stylised_and_every_other_plant_wear_their_class(self):
        got = run_node(_code() + """
const own = { species: 'betula papyrifera' }, out = [!!woodyBarkFor(own), woodyBarkFor({ species: 'betula papyrifera', by_rule: true }),
  woodyBarkFor({ species: 'nobody here' }), woodyBarkFor(null), woodyBarkKey(own), woodyBarkKey({ species: 'nobody here' })];
STYLISED = true; out.push(woodyBarkFor(own), woodyBarkKey(own));
console.log(JSON.stringify(out));""")
        self.assertEqual(got, [True, None, None, None, "|bark", "", None, ""])

    def test_a_bark_is_form_and_nothing_of_use(self):
        """P12, and the rule on the free-text notes."""
        for name in ("02f-bark.js", "22e-woodybark.js"):
            for field in ("permaculture_uses", "edible_parts", "sourcing_notes", ".notes"):
                self.assertNotIn(field, _js(name), name)


@skip_without_node
class TheTwigs(unittest.TestCase):

    def test_a_strip_is_two_triangles_at_the_twigs_own_thickness(self):
        got = run_node(_code() + """
const B = Object.assign(_lbNew(), { wd: [] });
woodStrip(B, [0, 0, 0], [0.3, 0.4, 0], 0.003, 0.001, 0.8);
woodComb(B, [0, 0, 0], [0.3, 0.4, 0], 0.004, 0.003, 1.5);
console.log(JSON.stringify(B));""")
        self.assertEqual(len(got["idx"]), 12, "two triangles each")
        self.assertEqual(len(got["pos"]) / 3, 8)
        self.assertEqual(len(got["wd"]) / 4, 8)
        self.assertEqual(len(got["col"]) / 3, 8)
        marks = [got["wd"][4 * i] for i in range(8)]
        self.assertEqual(marks, [-10, 10, -10, 10, -20, 20, -20, 20])
        # As wide as the twig is thick, square to it.
        for i, r in ((0, 0.003), (2, 0.001)):
            a, b = got["pos"][3 * i:3 * i + 3], got["pos"][3 * i + 3:3 * i + 6]
            across = [p - q for p, q in zip(b, a)]
            self.assertAlmostEqual(sum(c * c for c in across) ** 0.5, 2 * r, places=6)
            self.assertAlmostEqual(across[0] * 0.6 + across[1] * 0.8, 0, delta=1e-5)
        # A comb says how far along the cane it is, so the next length goes on from it.
        self.assertAlmostEqual(got["wd"][4 * 4 + 2], 1.5)
        self.assertAlmostEqual(got["wd"][4 * 6 + 2], 2.0)

    def test_the_finished_body_lays_them_on_their_own_axis_with_the_way_they_run(self):
        """A body is squeezed to its plant's shape after it is built, and a
        strip's turn to the eye needs its true axis and its true width."""
        got = run_node(_code() + """
THREE.BufferAttribute = class { constructor(array, itemSize) { this.array = array; this.itemSize = itemSize; this.count = array.length / itemSize; } };
const B = Object.assign(_lbNew(), { wd: [] }), sxz = 0.5, sy = 0.25;
B.pos.push(0, 0, 0); B.col.push(1, 1, 1); B.wd.push(1, 0, 0, 0.02);               // a vertex of a tube
woodStrip(B, [0, 0, 0], [0.4, 0.8, 0], 0.004, 0.002, 1);
const g = { attributes: { position: { array: new Float32Array(B.pos.map((v, i) => v * (i % 3 === 1 ? sy : sxz))) },
                          normal: { array: new Float32Array(B.pos.length) } }, setAttribute(k, v) { this[k] = v; } };
woodFrame(g, B, sxz);
console.log(JSON.stringify({ w: Array.from(g.aWood.array), n: Array.from(g.attributes.normal.array), p: Array.from(g.attributes.position.array) }));""")
        self.assertAlmostEqual(got["w"][3], 0.01, places=6, msg="a tube's radius goes with the body's width")
        self.assertEqual(got["n"][:3], [0, 0, 0], "a tube keeps the normal it has")
        k = (0.2 ** 2 + 0.2 ** 2) ** 0.5
        for i in range(1, 5):
            with self.subTest(i):
                for have, want in zip(got["n"][3 * i:3 * i + 3], (0.2 / k, 0.2 / k, 0)):
                    self.assertAlmostEqual(have, want, places=5)
        a, b = got["p"][3:6], got["p"][6:9]
        self.assertAlmostEqual(sum((p - q) ** 2 for p, q in zip(a, b)) ** 0.5, 2 * 0.004 * 0.5, places=6)

    def test_only_wood_thick_enough_carries_prickles(self):
        got = run_node(_code() + """
const cane = (ra, y) => ({ a: [0, y, 0], b: [0, y + 0.2, 0], ra: ra, rb: ra * 0.8 });
const G = { S: Object.assign(_lbNew(), { wd: [] }), canes: [cane(0.004, 0), cane(0.0005, 0.2), cane(0.003, 0.4)] };
woodyPrickles(G, { from: 0.001, every: 0.01, len: [0.004, 0.01], wide: 0.001, hex: '#a98457' });
console.log(JSON.stringify([G.S.idx.length / 3, G.S.wd[4 * 4 + 2]]));""")
        self.assertEqual(got[0], 4, "two lengths of three, two triangles each")
        self.assertAlmostEqual(got[1], 0.2, msg="the second begins as far along as the first ended")


class WhereItIsWired(unittest.TestCase):

    def test_the_chunks_load_in_order(self):
        order = _chunks()
        self.assertLess(order.index("01b-surface.js"), order.index("02f-bark.js"))
        for name in ("03d-woody.js", "03e-crowns.js"):
            self.assertLess(order.index("02f-bark.js"), order.index(name))
        self.assertLess(order.index("22e-woodybark.js"), order.index("22k-woodyparts.js"),
                        "a body's key asks for its bark")

    def test_every_body_the_app_grows_says_where_its_wood_is(self):
        woody, crowns = _js("03d-woody.js"), _js("03e-crowns.js")
        self.assertIn("if (B.wd) woodFrame(g, B, sxz);", woody)
        for name, code in (("03d-woody.js", woody), ("03e-crowns.js", crowns)):
            with self.subTest(name):
                self.assertIn("S: Object.assign(_lbNew(), { wd: [] })", code)
                self.assertIn("woodStrip(", code)
                self.assertNotIn("_wdStrip(", code, "the flat diamond, seen from one side only")

    def test_a_body_with_its_own_bark_is_its_own(self):
        """The key ends with whether it has one, so a plant drawn by rule and
        one with its own bark, brows and prickles never share a cached body."""
        for name in ("03d-woody.js", "03e-crowns.js"):
            with self.subTest(name):
                self.assertIn("(window.woodyBarkKey ? woodyBarkKey(p) : '')", _js(name))

    def test_both_layers_ask_for_the_wood_and_draw_it_after_its_shadow(self):
        woody, quality, own = _js("03d-woody.js"), _js("04-quality.js"), _js("22e-woodybark.js")
        self.assertIn("woodMaterial(items[0], bark, arch.stemGeo, !!arch.vertexColorBark)", woody)
        self.assertIn("woodMaterial(items[0], bark, arch.branchGeo, vcBark)", quality)
        self.assertIn("if (stems) stems.renderOrder = WOOD_ORDER;", woody)
        self.assertIn("branch.renderOrder = WOOD_ORDER;", quality)
        self.assertIn("sh.renderOrder = WOOD_ORDER - 1;", quality)
        # The shadow is blended among the solid things or its order means nothing.
        soft = quality[quality.index("const softShadow = (opacity) => new THREE.MeshBasicMaterial("):]
        self.assertIn("transparent: false,", soft[:soft.index("});")])
        for which in ("shadow: softShadow(", "shade: softShadow("):
            self.assertIn(which, quality)
        # What has no place on its stems keeps the class's old lookup: a baked tree, and all of Stylised.
        self.assertIn("if (!geo || !geo.getAttribute('aWood')) return surfaceMaterial(MAT_PRESETS.bark, cls, vc);", own)

    def test_the_programs_are_told_apart(self):
        """three.js reuses a compiled program by its key: two barks that are not
        put together the same way with one key would both be put together as the
        first. What differs from one to the next only in number is handed to one
        program (V4.86), and no two barks hand it the same."""
        surface = _js("01b-surface.js")
        self.assertIn("(wood ? '|w' + barkWords(wood).key : '')", surface)
        self.assertIn("for (const k in WOODY_BARKS) WOODY_BARKS[k].key = k;", _js("22e-woodybark.js"))
        self.assertIn("for (const k in BARK_LOOKS) BARK_LOOKS[k].key = k;", _js("02f-bark.js"))

    @skip_without_node
    def test_barks_put_together_the_same_way_are_one_program(self):
        got = run_node(_code() + """
const out = {};
for (const set of [BARK_LOOKS, WOODY_BARKS]) for (const k in set) { const w = barkWords(set[k]); out[k] = [w.key, w.text, w.sheets.join() + '|' + Array.from(w.numbers).join()]; }
console.log(JSON.stringify(out));""")
        texts = {}
        for name, (key, text, _numbers) in got.items():
            with self.subTest(name):
                self.assertEqual(texts.setdefault(key, text), text, "one name, two programs")
                self.assertNotRegex(re.sub(r"uBk\[\d+\]", "", text), r"vec3\(\s*[01]\.\d+\s*,\s*[01]\.\d+\s*,", "a colour is written into the program")
        self.assertEqual(len(set(texts.values())), len(texts), "two names for one program")
        self.assertEqual(len({n for _k, _t, n in got.values()}), len(got), "two barks that are the same bark")
        self.assertLess(len(texts), 0.4 * len(got), "most barks should share a program")

    def test_the_shader_hooks_are_in_the_vendored_three_js(self):
        three = _THREE.read_text(encoding="utf-8") + _CORE.read_text(encoding="utf-8")
        for hook in set(re.findall(r"'(#include <\w+>)'", _js("02f-bark.js"))):
            with self.subTest(hook):
                self.assertIn(hook, three)
        for word in ("vViewPosition", "isOrthographic", "roughnessFactor", "onBeforeRender( renderer, scene, camera, geometry, object, group )"):
            with self.subTest(word):
                self.assertIn(word, three.replace("onBeforeRender( /* renderer, scene, camera, geometry, object, group */ )",
                                                  "onBeforeRender( renderer, scene, camera, geometry, object, group )"))

    def test_the_pattern_is_looked_up_on_the_stem_and_not_in_the_yard(self):
        """What the turn round a trunk is taken from is the vertex's own: until
        V4.63 the plant's place was added first, and a trunk 5 m from the
        origin wore 1.4 texels of its bark."""
        code = _js("02f-bark.js")
        self.assertIn("vec2 bkAt = vec2(atan(vWood.y, vWood.x) * 0.15915494, vWood.z);", code)
        self.assertIn("vWood = vec4(aWood.xy, aWood.z + bkOwn, aWood.w * bkWide);", code)
        self.assertEqual(code.count("instanceMatrix[3]"), 1, "where the plant stands is read once, for where up its own stem a pattern starts")

    def test_no_month_and_no_control(self):
        for name in ("02f-bark.js", "22e-woodybark.js"):
            self.assertIsNone(re.search(r"month\s*[<>=!]=?\s*\d", _js(name)), name)
            self.assertNotIn("window.perma", _js(name), name)


#: The trunk of a tree, from a metre and a half (the widest in the picture: one
#: on several trunks has none in its middle); and a shrub, from two metres, from eight sides.
def _trunk(x, z, y=1.3, away=1.5, **more):
    return dict({"name": "trunk", "at": [x, y, z + away], "looks_at": [x, y, z], "fov": 30, "find": True}, **more)


@slow("draws the barks in the real viewer")
class TheBarkInTheRealViewer(unittest.TestCase):
    got = None

    @classmethod
    def setUpClass(cls):
        import math

        import model_references as mr
        import render_yard as ry
        from tests.test_scene3d_render import fail_on_viewer_errors
        if ry.find_chromium() is None:
            raise unittest.SkipTest("no Chromium")
        ry.use_throwaway_database()
        rows, routes, scenes = _catalogue(), {}, {}

        def add(name, key, month=1, at=(0.0, 0.0), tall=None, shots=(), detail=2, by_rule=False, trunks=None):
            scene = mr.scene_for(rows[key], len(routes), month, by_rule=by_rule)
            plant = mr._subject(scene, rows[key])
            for q in scene["plants"]:
                q["x"], q["y"] = q["x"] + at[0], q["y"] + at[1]
                drawn = q.get("drawn") or {}
                if drawn.get("x") is not None:
                    drawn["x"], drawn["y"] = drawn["x"] + at[0], drawn["y"] + at[1]
            if trunks:
                plant["drawn"]["trunks"] = trunks
            if tall:
                k = tall / float(plant["height_m"])
                for d in (plant, plant.get("drawn") or {}):
                    for size in ("height_m", "canopy_m"):
                        if d.get(size):
                            d[size] = float(d[size]) * k
            url = f"/__yard/bark_{name}.json"
            routes[url] = scene
            scenes[name] = {"scene": url, "detail": detail, "shots": list(shots)}
            return plant

        # What stands north is at -z in the viewer.
        # On one trunk, so that what is compared is its bark and not which trunk stands before which.
        add("birch_middle", "betula papyrifera", trunks=1, shots=[_trunk(0, 0, half=0.10)])
        add("birch_far_off", "betula papyrifera", at=(40.0, 30.0), trunks=1,
            shots=[_trunk(40, -30, half=0.10), _trunk(40, -30, y=0.35, half=0.10, foot=True, name="foot")])
        # Bare, and no snow on the ground.
        add("birch_in_october", "betula papyrifera", month=10, at=(40.0, 30.0), trunks=1,
            shots=[_trunk(40, -30, y=0.35, half=0.10, foot=True, name="foot")])
        add("birch_young", "betula papyrifera", tall=2.2, shots=[_trunk(0, 0, y=0.5, away=0.6, half=0.03)])
        add("birch_by_rule", "betula papyrifera", at=(40.0, 30.0), by_rule=True, shots=[_trunk(40, -30, half=0.10)])
        add("birch_stylised", "betula papyrifera", detail=0)
        add("dogwood", "cornus sericea", at=(6.0, 5.0), shots=[
            {"name": f"round{k}", "at": [6 + 3.2 * math.sin(k * math.pi / 4), 1.0, -5 + 3.2 * math.cos(k * math.pi / 4)],
             "looks_at": [6, 0.9, -5], "fov": 50} for k in range(8)])
        for key in ("populus balsamifera", "populus tremuloides", "betula occidentalis", "prunus pensylvanica",
                    "pinus banksiana", "picea glauca"):
            add(key.replace(" ", "_"), key, at=(12.0, 9.0), shots=[_trunk(12, -9, half=0.05)])
        # (The Prairie Rose is knee high, and looked at from nearer: of 1.4 m its own wood was 327
        # pixels, too few to measure on, once its twigs' ends were pictures alone, V4.76.)
        for key in ("rosa woodsii", "rosa acicularis", "rosa arkansana", "amelanchier alnifolia"):
            low = key == "rosa arkansana"
            add(key.replace(" ", "_"), key, at=(3.0, 8.0),
                shots=[{"name": "stems", "at": [3, 0.4 if low else 0.6, -7.1 if low else -6.6],
                        "looks_at": [3, 0.2 if low else 0.45, -8], "fov": 40}])
        # A twig wider than a pixel from where it is looked at, and one a quarter of that.
        routes["/__yard/bark.json"] = {"px": 240, "scenes": scenes, "twigs": [0.004, 0.0015]}
        try:
            server = ry.Server(routes)
        except OSError as exc:
            raise unittest.SkipTest(f"cannot bind a local port: {exc}")
        try:
            dom = ry.run_probe(server.url("/bark_probe.html?job=/__yard/bark.json"), budget_ms=240000, timeout=600)
        finally:
            server.stop()
        fail_on_viewer_errors(dom)
        said = re.search(r'<pre id="bark">(.*?)</pre>', dom, re.S)
        cls.got = json.loads(_html.unescape(said.group(1))) if said else {}
        if not cls.got:
            raise unittest.SkipTest("the probe never reported: no WebGL in this environment")
        cls.wanted, cls.twigs = scenes, cls.got.pop("twigs", [])

    def _shot(self, name, which="trunk"):
        return self.got[name]["shots"][which]

    def test_every_scene_was_read_and_every_shot_shows_wood(self):
        self.assertEqual(sorted(self.got), sorted(self.wanted))
        self.assertEqual(len(self.twigs), 2)
        for name, row in self.got.items():
            for which, shot in row["shots"].items():
                with self.subTest(f"{name} {which}"):
                    self.assertGreater(shot["cover"], 400)

    def test_every_vertex_of_wood_says_where_it_is_on_its_stem(self):
        for name, row in self.got.items():
            if name == "birch_stylised":
                continue
            with self.subTest(name):
                self.assertEqual(len(row["stems"]), 1)
                body = row["stems"][0]
                self.assertEqual(body["wood"], body["vertices"])
                self.assertEqual(body["bad"], 0)
                self.assertTrue(body["coverage"])
                self.assertEqual(body["order"], 51)
                if name != "rosa_arkansana":           # knee high: every cane is thinner than wood is drawn round (8 mm)
                    self.assertGreater(body["tubes"], 40)
                self.assertGreater(body["strips"], 40, "its fine twigs")

    def test_stylised_has_none_of_it(self):
        for body in self.got["birch_stylised"]["stems"]:
            self.assertEqual((body["wood"], body["coverage"]), (0, False))

    def test_a_trunk_has_its_bark_wherever_it_stands(self):
        """40 m east and 30 m north of the scene's middle, the bark the one at
        the middle has: as much fine light and dark up it and round it, and the
        same colour. (Round it is where the old lookup failed: stretched until
        nothing changed from one side of the trunk to the other.)"""
        a, b = self._shot("birch_middle"), self._shot("birch_far_off")
        for way in ("up", "round"):
            with self.subTest(way):
                self.assertGreater(a[way], 0.015, "a flat trunk")
                self.assertTrue(0.6 < b[way] / a[way] < 1.7, (a, b))
        # The same colour; how bright is the limb's shadow that happens to lie across it.
        self.assertAlmostEqual(a["rgb"][0] / a["rgb"][2], b["rgb"][0] / b["rgb"][2], delta=0.12)
        self.assertTrue(0.6 < sum(b["rgb"]) / sum(a["rgb"]) < 1.7, (a, b))
        self.assertGreater(self._shot("birch_by_rule")["round"], 0.015, "a class is worn at its true size too")

    def test_a_birch_whitens_as_it_thickens(self):
        """The owner: 'a very unique papery appearance which changes as the
        plant ages and grows.' The same row on thin wood and on thick."""
        young, old = self._shot("birch_young")["rgb"], self._shot("birch_far_off")["rgb"]
        self.assertGreater(young[0], 1.5 * young[2], f"a sapling's stem is copper: {young}")
        self.assertLess(max(old), 1.35 * min(old), f"a grown one's is paper, in a low winter sun: {old}")
        self.assertGreater(sum(old), 1.35 * sum(young))

    def test_the_barks_are_their_own_colours(self):
        red, aspen, copper = (self._shot(*n)["rgb"] for n in (
            ("dogwood", "round0"), ("populus_tremuloides",), ("betula_occidentalis",)))
        self.assertGreater(red[0], 1.7 * red[1], f"the dogwood's stems: {red}")
        self.assertLess(max(aspen), 1.35 * min(aspen), f"the aspen's bole: {aspen}")
        self.assertGreater(copper[0], 1.3 * copper[2], f"the water birch never whitens: {copper}")
        self.assertGreater(sum(aspen), 1.5 * sum(copper))

    def test_a_thin_twig_is_as_wide_from_every_side(self):
        """Each was one flat face: broad from one side, a line from another and
        gone from behind. It turns to the eye. A twig 8 mm thick, a metre
        long, from 2.4 m: 187 pixels a metre there, so 1.5 by 187."""
        for cover in self.twigs:
            self.assertGreater(min(cover), 0.75 * max(cover), cover)
        self.assertTrue(200 < self.twigs[0][0] < 620, self.twigs[0])

    def test_a_bare_shrub_is_as_full_from_every_side(self):
        cover = [self._shot("dogwood", f"round{k}")["cover"] for k in range(8)]
        self.assertGreater(min(cover), 0.7 * max(cover), cover)

    def test_the_shadow_it_stands_in_does_not_reach_its_foot(self):
        foot = self._shot("birch_in_october", "foot")
        self.assertTrue(foot["shadow"], "no soft shadow to test")
        self.assertLess(foot["apart"], 2, "the ground's shadow is drawn over the wood")
        self.assertFalse(self._shot("birch_far_off", "foot")["shadow"], "a flat disc in January's snow, half of it under (V4.83)")

    def test_a_rose_is_armed_and_a_saskatoon_is_not(self):
        for name in ("rosa_woodsii", "rosa_acicularis", "rosa_arkansana"):
            with self.subTest(name):
                self.assertGreater(self.got[name]["stems"][0]["combs"], 10)
        self.assertEqual(self.got["amelanchier_alnifolia"]["stems"][0]["combs"], 0)

    def test_what_stands_off_a_bark_is_there_and_costs_the_leaves_little(self):
        """The brows over a birch's limbs and its curls of paper come out of the
        tree's own budget, and its leaves get what is left: a tenth fewer of
        them at the most, each that much larger. (A card that turns to the eye
        shows a sixth more of itself than a painted one, `SPRIG.seen`, and there
        are so many the fewer: V4.72. And a birch's crown is open: it wears `open`
        of what an even one would, its photographs' own share: V4.76.)"""
        own, rule = self.got["birch_middle"], self.got["birch_by_rule"]
        body, leaves = own["stems"][0], own["leaves"][0]
        self.assertGreater(body["own"], 60, "no brow and no curl of paper")
        self.assertEqual(rule["stems"][0]["own"], 0)
        self.assertLessEqual(leaves["triangles"], leaves["budget"])
        habit = _js("22h-habit.js")
        is_open = float(re.search(r"'betula papyrifera': \{ open: ([\d.]+)", habit)[1])
        self.assertGreater(leaves["cards"] * 0.77 / 0.65 / is_open, 0.9 * rule["leaves"][0]["cards"])
        self.assertLess(leaves["gain"], 1.1 * rule["leaves"][0]["gain"])


if __name__ == "__main__":
    unittest.main()

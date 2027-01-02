"""
tests/test_woody_parts.py — a tree's or a shrub's parts made by hand (V4.57,
F369; docs/plans/woody-by-hand/design.md).

A woody plant keeps the body the app grows for it and its species gets a model
that says what stands on that body: its parts (``html/scene3d/22k-woodyparts.js``
and one chunk a family after it). What holds that together:

* a model is keyed by a species the catalogue has, with a body of its own to
  carry its parts; a plant marked ``by_rule``, a species with no model,
  Stylised and a plant with no such body are the general layers' as before;
* every part builds, in full and lighter, in every stage its year can name,
  inside its own box and its budget, and its year follows the plant's own
  recorded months;
* the body says where each twig ends and where it starts, the layer is called
  after the bodies and before the flowers, the loop steps it, a still chooses
  first and a rebuild keeps its pictures;
* a plant of a model with ``kinds`` (a willow's sexes) is one of them by where
  it stands, the same from one scene to the next; a male sets no seed;
* a tree's parts end where its leaves do, and catkins that hang are plumb
  whatever way their twig runs (V4.62).

With ``--all`` the made plants are drawn by the real viewer through their year
(``html/part_probe.html``): each part's foot on a twig of its body and its axis
along that twig or plumb; near the eye itself and within the cap, beyond it its
picture; riding the wind with the leaves it sits among. How it LOOKS is the
owner's to judge (docs/OWNER_CHECKS.md).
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

from src import town_trees  # noqa: E402
from tests._support import run_node, skip_without_node, slow  # noqa: E402
from tests.test_hand_models import _STUBS  # noqa: E402  (the layer evaluates under the herbs' own stubs)

_S3D = pathlib.Path(ROOT) / "html" / "scene3d"
_THREE = pathlib.Path(ROOT) / "html" / "vendor" / "three" / "three.module.js"
_CORE = pathlib.Path(ROOT) / "html" / "vendor" / "three" / "three.core.js"
_MODULE = "const THREE = {\n"                # the stubs' three.js, which the real one stands in for in _with_three
LAYER = "22k-woodyparts.js"

#: A full build's and a lighter build's most triangles (the design's budgets).
FULL_MOST, LIGHT_MOST = 6000, 600
#: The words a part's stage may be ('' is "not carried this month").
STAGES = {"", "rest", "bud", "flower", "late", "green", "turn", "fruit", "held"}


def _js(name):
    return (_S3D / name).read_text(encoding="utf-8")


def _chunks():
    return re.findall(r"'scene3d/([\w.-]+)'", _js("chunks.js"))


def _family_chunks():
    """The families' chunks: what chunks.js lists after the layer and before
    the pond. A new one goes there, whatever it is called."""
    names = _chunks()
    return names[names.index(LAYER) + 1:names.index("23-pond.js")]


def _models():
    """{scientific name: chunk} for every model a chunk registers."""
    out = {}
    for name in _family_chunks():
        code = _js(name)
        for key in re.findall(r"WOODY_MODELS\['([a-z -]+)'\] = ", code):
            out[key] = name
        # A chunk that makes its kin from one model names them in a table.
        if re.search(r"WOODY_MODELS\[\w+\] = ", code):
            table = code[code.index("const KINDS = {"):re.search(r"let T = KINDS\[|for \(const \w+ in KINDS\)", code).start()]
            for key in re.findall(r"^    '([a-z]+ [a-z-]+)': \{", table, re.M):
                out[key] = name
            for key in re.findall(r"^  KINDS\['([a-z]+ [a-z-]+)'\] = \{", table, re.M):
                out[key] = name
    return out


def _layer():
    return _STUBS + _js("15j-byhand.js") + _js(LAYER)


def _all_code():
    return _layer() + "".join(_js(c) for c in _family_chunks())


def _lengths():
    """``Math.hypot`` by our own hand (V4.86): 03c-leafy.js's two functions."""
    code = _js("03c-leafy.js")
    return code[code.index("function _lbLen2("):code.index("function _lbUnit(")]


def _with_three(body):
    """A Node script: the vendored three.js as ``THREE``, the stubs' other
    names, the kit, the layer and the families' chunks, then ``body``."""
    code = _all_code()
    end = code.index("};\n", code.index(_MODULE)) + 3
    code = code[:code.index(_MODULE)] + code[end:] + _lengths()
    return ("(async () => {\nconst THREE = await import(%s);\n%s\n%s\n})()"
            ".catch((e) => { console.error(e); process.exit(1); });" % (json.dumps(_CORE.as_uri()), code, body))


#: How far apart, in metres, a part's pieces stand at the most: a piece is what
#: triangles join, and each is measured to the nearest of the others.
_WIDEST_GAP = """
function widestGap(B) {
  const pts = [], up = [], pieces = {};
  const root = (i) => { while (up[i] !== i) i = up[i] = up[up[i]]; return i; };
  for (const body of ['leaf', 'pig', 'fuzz']) {
    const P = B[body], at = pts.length;
    for (let i = 0; i < P.pos.length; i += 3) { up.push(pts.length); pts.push([P.pos[i], P.pos[i + 1], P.pos[i + 2]]); }
    for (let i = 0; i < P.idx.length; i += 3) for (const j of [1, 2]) up[root(at + P.idx[i + j])] = root(at + P.idx[i]);
  }
  pts.forEach((p, i) => { const r = root(i); (pieces[r] = pieces[r] || []).push(p); });
  const list = Object.values(pieces), far = list.map(() => 1e9), left = new Set(list.keys());
  let at = 0, most = 0;
  left.delete(0);
  while (left.size) {
    let next = -1;
    for (const i of left) {
      for (const a of list[at]) for (const b of list[i]) far[i] = Math.min(far[i], Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]));
      if (next < 0 || far[i] < far[next]) next = i;
    }
    most = Math.max(most, far[next]);
    left.delete(at = next);
  }
  return most;
}
"""


def _catalogue():
    """Every body the layer may draw: the catalogue's plants and an orchard's trees (V5.21)."""
    import model_references as mr
    rows = mr.rows_by_name()
    return {mr.look_of(sci, rows): r for sci, r in rows.items()}


def _months(row):
    """A plant's own months, as the scene carries them."""
    from src.scene_contract import _bloom_months
    bloom, fruit = _bloom_months(row.get("bloom_period")), _bloom_months(row.get("fruit_period"))
    return {"bloom_start": bloom[0], "bloom_end": bloom[1], "fruit_start": fruit[0], "fruit_end": fruit[1],
            "fruit_held_until": int(row.get("fruit_held_until") or 0)}


def _within(month, first, last):
    """Whether ``month`` is in the months ``first`` to ``last``, which may run past December."""
    return bool(first) and (month - first) % 12 <= (last - first) % 12


class TheModelsAndTheCatalogue(unittest.TestCase):

    @skip_without_node
    def test_the_layer_registers_what_the_chunks_name(self):
        """Read off the chunks and asked of the layer once they are loaded:
        the same models. Nothing here counts them or names one, so a batch
        adds none of its own to this file."""
        got = run_node(_all_code() + "console.log(JSON.stringify(Object.keys(WOODY_MODELS).sort()));")
        self.assertEqual(got, sorted(_models()))
        self.assertTrue(got, "no family's chunk registers a model")

    def test_no_chunk_among_them_makes_nothing(self):
        named = set(_models().values())
        for chunk in _family_chunks():
            with self.subTest(chunk):
                self.assertIn(chunk, named, "between the layer and 23-pond.js every chunk is a family's")

    def test_every_model_is_a_plant_the_catalogue_has_with_a_body_of_its_own(self):
        """A renamed species would leave its model drawing nothing; and a part
        needs a body that says where its twigs are (a shrub or a tree that was
        read, src/shrub_habit.py and src/tree_habit.py; or a vine, whose stems
        22-vines.js lays), or it is never set."""
        import model_references as mr
        import render_yard as ry
        ry.use_throwaway_database()
        rows = _catalogue()
        for key in _models():
            with self.subTest(key):
                self.assertIn(key, rows)
                scene = mr.scene_for(rows[key], 0, 7)
                # The scene names the species as the model is keyed; a vine is not the tallest thing in its own.
                plants = [p for p in scene["plants"] if p["species"] == key]
                self.assertTrue(plants, "the scene names the species as the model is keyed")
                drawn = plants[0].get("drawn") or {}
                if rows[key]["plant_type"] == "vine":
                    self.assertEqual({p["drawn"]["habit"] for p in plants}, {"climbing", "sprawling"})
                    self.assertNotEqual(rows[key].get("foliage_type"), "herbaceous", "it has no shoots to stand on in winter")
                else:
                    self.assertIn(drawn.get("body"), ("woody", "crown"))

    @skip_without_node
    def test_by_rule_stylised_no_model_and_no_body_are_the_general_layers(self):
        key = sorted(_models())[0]
        got = run_node(
            "let STYLISED = false; function woodyKeyFor(p) { return p.drawn ? 'body' : null; }\n" + _all_code() + """
const key = %s, p = (more) => Object.assign({ species: key, drawn: {} }, more);
const out = { made: !!woodyModelFor(p()), by_rule: woodyModelFor(p({ by_rule: true })),
              no_body: woodyModelFor({ species: key }), no_model: woodyModelFor(p({ species: 'nobody here' })),
            };
STYLISED = true;
out.stylised = woodyModelFor(p());
console.log(JSON.stringify(out));""" % json.dumps(key))
        self.assertTrue(got["made"])
        for way in ("by_rule", "no_body", "no_model", "stylised"):
            self.assertIsNone(got[way], way)

    def test_the_general_layers_tests_mark_their_subjects(self):
        """A test of a general layer that reads a real woody species keeps it
        by marking it ``by_rule``: the flower clusters' and the crowns' do."""
        for name in ("test_flower_clusters.py", "test_crown_render.py", "test_accuracy_render.py"):
            with self.subTest(name):
                self.assertIn("by_rule", (pathlib.Path(ROOT) / "tests" / name).read_text(encoding="utf-8"))

    def test_no_hook_and_no_control(self):
        for name in [LAYER] + _family_chunks():
            self.assertNotIn("window.perma", _js(name), name)

    def test_the_shader_hooks_are_in_the_vendored_three_js(self):
        three = _THREE.read_text(encoding="utf-8") + _CORE.read_text(encoding="utf-8")
        wind = _js("01b-surface.js")
        wind = wind[wind.index("function applyWindShader("):wind.index("function _windSway(")]
        for hook in set(re.findall(r"'(#include <\w+>)'", _js(LAYER) + wind)):
            with self.subTest(hook):
                self.assertIn(hook, three)
        for word in ("ALPHA_TO_COVERAGE", "USE_INSTANCING", "cameraPosition", "instanceMatrix",
                     "vec4 mvPosition = vec4( transformed, 1.0 );"):
            self.assertIn(word, three)

    def test_a_model_is_form_and_nothing_of_use(self):
        """P12, and the rule on the free-text notes: a model is the plant's
        botanical form. No chunk reads a field that says what a plant is for."""
        for name in [LAYER] + _family_chunks():
            for field in ("permaculture_uses", "edible_parts", "sourcing_notes", ".notes"):
                with self.subTest(f"{name} {field}"):
                    self.assertNotIn(field, _js(name))


class WhereItIsWired(unittest.TestCase):

    def test_the_parts_go_on_after_the_bodies_and_before_the_flowers(self):
        code = _js("04-quality.js")
        build = code[code.index("function buildPlants("):]
        parts = build.index("woodyPartsSteps(plants, month, year, terrain)")
        self.assertIn("window.buildWoodyParts &&", build, "the layer loads after this chunk")
        self.assertGreater(parts, build.index("handLayerSteps(byHand"))
        self.assertGreater(parts, build.index("buildShrubLayer(byKind.shrub"))
        self.assertLess(parts, build.index("buildFlowers(plants"))
        self.assertLess(parts, build.index("buildFruit(plants"))
        # What a model makes, the general layers leave out.
        self.assertIn("buildFlowers(plants.filter(p => !(made && made.flowers.has(p)))", build)
        self.assertIn("buildFruit(plants.filter(p => !(made && made.fruit.has(p)))", build)

    def test_the_loop_steps_them_behind_a_guard(self):
        modes = _js("08-modes.js")
        self.assertIn("if (typeof stepWoodyParts === 'function') stepWoodyParts(t);", modes)
        self.assertLess(modes.index("stepHandModels(t);"), modes.index("stepWoodyParts(t);"))
        self.assertLess(modes.index("stepBrush(t);"), modes.index("stepWoodyParts(t);"),
                        "after the brush, whose lean a part's picture carries and the part copies")

    def test_a_still_chooses_first(self):
        flowers = _js("05-flowers.js")
        snap = flowers[flowers.index("window.permaSnapshot = function"):]
        self.assertIn("woodyPartsNow();", snap[:1800])
        self.assertLess(snap.index("handNearNow();"), snap.index("woodyPartsNow();"))
        self.assertLess(snap.index("woodyPartsNow();"), snap.index("renderer.render(scene, camera)"))

    def test_a_rebuild_keeps_their_pictures(self):
        flowers = _js("05-flowers.js")
        dispose = flowers[flowers.index("function disposeDesignGroup("):flowers.index("let lastSceneObj")]
        self.assertIn("window.woodyPartsShared()", dispose)

    def test_the_chunks_load_in_order(self):
        order = _chunks()
        layer = order.index(LAYER)
        for before in ("15ia-handcards.js", "15j-byhand.js", "15h-clusters.js", "03d-woody.js", "03e-crowns.js",
                       "22-vines.js", "22b-vineleaves.js"):
            self.assertLess(order.index(before), layer, before)
        self.assertLess(layer, order.index("23-pond.js"))
        self.assertLess(layer, order.index("29-camera.js"))
        # Between the herbs' kit and 16-editing.js every chunk is a herb's (tests/test_hand_models.py).
        self.assertGreater(layer, order.index("16-editing.js"))

    def test_the_bodies_say_where_each_twig_is(self):
        woody, crowns = _js("03d-woody.js"), _js("03e-crowns.js")
        self.assertIn("function woodySites(P, pts, feet, sxz, sy, floor)", woody)
        self.assertIn("G.tips.push(_lbAdd(at, T, hh)); G.feet.push(at);", woody)
        for line in ("woodyTwigs(foliageGeo, P, G.tips, G.feet, sxz, sy, low);",
                     "woodyTwigs(stemGeo, P, G.shoots.map(s => s.b), G.shoots.map(s => s.a), sxz, sy, low);",
                     "once('crown', () => woodyEnds(W, pts(), W.sxz, W.sy, W.floor));",
                     "once('sites', () => woodySites(W, pts(), feet(), W.sxz, W.sy, W.floor));"):
            self.assertIn(line, woody)
        for line in ("woodyTwigs(foliageGeo, P, G.tips, G.feet, sxz, sy, P.base * 0.9);",
                     "woodyTwigs(branchGeo, P, G.shoots.map(s => s.b), G.shoots.map(s => s.a), sxz, sy, P.base * 0.9);"):
            self.assertIn(line, crowns)

    def test_a_plant_bends_as_one(self):
        """A crown's leaves had a sway four times its branches' and slid over
        them, by a metre at the top of a grown birch, and what a model puts among
        the leaves went with the leaves (V4.76). One figure bends them all, and a
        leaf's own toss is about the twig that holds it."""
        code = _js("04-quality.js")
        got = run_node(code[code.index("const SWAY ="):code.index("function ensurePlantMats(")] + "console.log(JSON.stringify(MAT_PRESETS));")
        for name in ("crown", "shrubLeaf", "needle"):
            self.assertEqual(got[name]["wind"], got["bark"]["wind"], name)
        self.assertLess(got["needle"]["toss"], got["shrubLeaf"]["toss"], "needles are stiffer than leaves")
        self.assertIn("branch:  plantMaterial({ roughness: 0.92, wind: SWAY,", code)
        self.assertIn("  const wind = MAT_PRESETS.bark.wind;\n", _js("22k-woodyparts.js"))
        look = _js("22f-spraylook.js")
        self.assertIn("applyWindShader(shader, wind, stiff, false, toss > 0 ? _SP_TOSS : '');", look)
        # How far is a number handed over (V4.86); that it does at all is in the program's key.
        self.assertIn("shader.uniforms.uSpToss = { value: Number((1.2 * toss).toFixed(4)) };", look)
        self.assertIn("(wind > 0 && toss > 0 ? '|toss' : '')", look, "the program's key must tell a toss from none")

    def test_the_wind_takes_a_host_and_the_kit_passes_it(self):
        surface, kit, cards = _js("01b-surface.js"), _js("15j-byhand.js"), _js("15ia-handcards.js")
        self.assertIn("function applyWindShader(shader, strength, stiffness, host, more, nods)", surface)
        self.assertIn("applyWindShader(shader, strength, opts.stiffness ?? 1.0, opts.host, '', opts.nods);", surface)
        self.assertIn("(opts.host ? '|h' : '')", surface, "the program's key must tell the two shaders apart")
        # One formula, for a plant's own vertices, for what sits on it and for the grass; and nobody else
        # works out a gust but the insects, who are held to it by tests/test_insect_seats.py.
        self.assertEqual(surface.count("float gust = "), 1)
        self.assertEqual({name for name in _chunks() if "uGust" in _js(name)}, {"01-core.js", "01b-surface.js", "21g-seats.js"})
        self.assertIn("function handMaterial(kind, surf, host, how)", kit)
        self.assertIn("(host ? '|host' : '')", kit)
        self.assertEqual(kit.count("host: !!host"), 2)
        self.assertIn("function handCardLit(shader, surf)", cards)
        material = cards[cards.index("function _hdCardMaterial("):cards.index("function handCardLit(")]
        self.assertIn("handCardLit(shader, surf);", material)

    def test_every_mesh_it_adds_says_what_it_is(self):
        """The body probes take any mesh with a plant's id and no `part` for a
        body. A picture carries its plant's name for a click; a part near the
        eye does not."""
        layer = _js(LAYER)
        # (One more is photographed on a branch end and thrown away: it is never in the scene.)
        self.assertEqual(layer.count("new THREE.InstancedMesh("), 4)
        self.assertIn("mesh.userData.part = 'part_twig';", layer)
        self.assertIn("mesh.userData.part = 'part_picture';", layer)
        self.assertIn("mesh.userData.part = 'part_near';", layer)
        near = layer[layer.index("function _wpPool("):layer.index("function _wpTris(")]
        self.assertNotIn("userData.pick", near)

    def test_a_picture_is_collapsed_and_never_moved(self):
        """Its matrix is what the walker's brush and the year's growth keep a
        copy of and write back, and what the part copies each frame."""
        layer = _js(LAYER)
        self.assertIn("transformed *= 1.0 - aGone;", layer)
        step = layer[layer.index("function stepWoodyParts("):layer.index("// For a still and a probe")]
        self.assertNotIn(".mesh.setMatrixAt", step)
        self.assertIn("w.it.b.mesh.getMatrixAt(w.it.i, T.M);", step)

    def test_the_size_rule_is_one_named_number(self):
        """The owner, 22 December 2026, of blossom and fruit beside leaves drawn
        larger than life: *"enlarged to match"*. One number says it."""
        layer = _js(LAYER)
        self.assertRegex(layer, r"const WOODY_PARTS = \{\s*size: 1,")
        self.assertEqual(layer.count("WOODY_PARTS.size"), 2, "the rule's own words and one use of it")
        self.assertIn("const larger = F.bare ? 1 : 1 + (F.gain - 1) * WOODY_PARTS.size", layer)

    def test_the_change_is_where_the_flower_clusters_change(self):
        layer = _js(LAYER)
        self.assertIn("(WOODY_PARTS.reach || NEAR_BLOOMS.reach)[q]", layer)
        self.assertRegex(layer, r"\n  reach: null,")


@skip_without_node
class TheParts(unittest.TestCase):
    """Every model, every part, every kind, stage and variant, both ways."""

    @classmethod
    def setUpClass(cls):
        rows = _catalogue()
        cls.got = run_node(_all_code() + """
const W = __MONTHS__, WORDS = __WORDS__, out = {};
for (const key in WOODY_MODELS) {
  const m = WOODY_MODELS[key];
  for (const part of m.parts) {
    for (const kind of (m.kinds && m.kinds.length ? m.kinds : [''])) {
      // Every stage its function names (a quoted word that is one of the stages' words: a kind's name is not),
      // and every one its plant's own year does, in leaf and out.
      const stages = new Set((String(part.stage).match(/'[a-z]+'/g) || []).map((s) => s.slice(1, -1))
        .filter((s) => WORDS.indexOf(s) >= 0));
      for (let month = 1; month <= 12; month++) for (const look of ['green', 'bare']) {
        const s = part.stage(Object.assign({ opacity: 1, season: { look: look } }, W[key]), month, kind);
        if (s) stages.add(s);
      }
      for (const stage of stages) {
        for (let v = 0; v < (part.variants || 1); v++) {
          const cut = part.sit && part.sit.twig, twig = typeof cut === 'function' ? cut(stage, kind) : cut;
          for (const lod of twig ? [1, 2, 'cut'] : [1, 2]) {
            const B = handPen(lod === 'cut' ? 2 : lod), H = part.len * (lod === 'cut' ? 0.5 : 1);
            part.build(B, { stage: stage, v: v, H: H, W: part.wid, kind: kind, rnd: mulberry32(7 + v * 7919) });
            let bad = 0, tris = 0, y0 = 1e9, y1 = -1e9, r = 0;
            for (const body of ['leaf', 'pig', 'fuzz']) {
              const P = B[body];
              tris += P.idx.length / 3;
              if (P.idx.length % 3 || P.col.length / P.w !== P.pos.length / 3) bad++;
              if (P.uv && P.uv.length / 2 !== P.pos.length / 3) bad++;
              if (P.back && P.back.length !== P.pos.length) bad++;
              for (let i = 0; i < P.pos.length; i += 3) {
                if (!isFinite(P.pos[i]) || !isFinite(P.pos[i + 1]) || !isFinite(P.pos[i + 2])) bad++;
                y0 = Math.min(y0, P.pos[i + 1]); y1 = Math.max(y1, P.pos[i + 1]);
                r = Math.max(r, Math.hypot(P.pos[i], P.pos[i + 2]));
              }
              for (const c of P.col) if (!isFinite(c) || c < 0) bad++;
              for (const i of P.idx) if (i < 0 || i >= P.pos.length / 3) bad++;
            }
            out[[key, part.name, kind, stage, v, lod].join('|')] =
              { bad: bad, tris: tris, y0: y0 / H, y1: y1 / H, r: r / part.wid, twig: twig || '' };
          }
        }
      }
    }
  }
}
console.log(JSON.stringify(out));
""".replace("__MONTHS__", json.dumps({key: _months(rows[key]) for key in _models()}))
                           .replace("__WORDS__", json.dumps(sorted(STAGES - {""}))))

    def test_every_stage_builds_both_ways(self):
        self.assertGreaterEqual(len(self.got), len(_models()) * 2 * 2)
        for key, g in self.got.items():
            with self.subTest(key):
                self.assertEqual(g["bad"], 0, "a number that is not one, or an index past the end")
                self.assertGreater(g["tris"], 8)

    def test_it_is_built_inside_its_own_box(self):
        """A tenth larger than its `len` and `wid`, its foot at the origin."""
        for key, g in self.got.items():
            if key.endswith("|cut"):
                continue
            with self.subTest(key):
                self.assertGreater(g["y0"], -0.1, "behind its own foot")
                self.assertLess(g["y1"], 1.1, "longer than it says it is")
                self.assertLess(g["r"], 0.55, "wider than it says it is")

    def test_a_twig_cut_to_a_shoot_ends_where_the_shoot_does(self):
        """A willow's part is a length of twig. In the picture of a whole branch
        end it runs from a shoot's foot to its end (`sit.twig`), so its builder
        is told that length and lays its catkins along no more than that, as
        many of them as there is room for (V4.64)."""
        cuts = {}
        for key, g in self.got.items():
            if key.endswith("|cut"):
                cuts[key] = g
        self.assertGreater(len(cuts), 20)
        for key, g in cuts.items():
            with self.subTest(key):
                self.assertEqual(g["bad"], 0)
                self.assertLess(g["y1"], 1.4, "it runs on past the shoot's end")
                if "catkin" not in key:
                    continue                    # two cones or berries beside a shoot may stop where they like
                self.assertGreater(g["y1"], 0.8, "it stops short of the shoot's end")
                self.assertLess(g["tris"], 0.85 * self.got[key[:-3] + "2"]["tris"], "as many catkins on half the twig")

    def test_a_metre_off_too_the_fruit_hangs_from_something(self):
        """V5.22: the lighter plum, sour cherry and pin cherry were built
        without the short twig their stalks run to, so in the second example
        park a plum hung in the air, 6 cm from the next thing drawn. No piece of
        the build may stand further than this from the rest of it."""
        keys = [k for k, chunk in _models().items() if chunk == "22m-cherries.js"]
        self.assertGreater(len(keys), 8)
        gaps = run_node(_all_code() + _WIDEST_GAP + """
const out = {};
for (const key of %s) {
  const m = WOODY_MODELS[key];
  for (const part of m.parts) for (const stage of ['green', 'turn', 'fruit']) for (let v = 0; v < part.variants; v++) {
    const B = handPen(1);
    part.build(B, { stage: stage, v: v, H: part.len, W: part.wid, kind: '', rnd: mulberry32(7 + v * 7919) });
    out[[key, stage, v].join('|')] = widestGap(B);
  }
}
console.log(JSON.stringify(out));
""" % json.dumps(keys))
        self.assertGreaterEqual(len(gaps), 3 * 3 * len(keys))
        for key, gap in gaps.items():
            with self.subTest(key):
                self.assertLess(gap, 0.02)      # an apple's first ring is 14 mm from its stalk's end

    def test_the_lighter_build_is_light_and_the_full_one_bounded(self):
        for key, g in self.got.items():
            if not key.endswith("|1"):
                continue
            full = self.got[key[:-1] + "2"]
            with self.subTest(key):
                self.assertLess(g["tris"], LIGHT_MOST, "a hundred of them are themselves at once")
                self.assertLess(g["tris"], full["tris"])
                self.assertLess(full["tris"], FULL_MOST)


@skip_without_node
class TheYear(unittest.TestCase):
    """A part's stage comes from the plant's own recorded months."""

    @classmethod
    def setUpClass(cls):
        rows = _catalogue()
        cls.months = {key: _months(rows[key]) for key in _models()}
        cls.got = run_node(_all_code() + """
const W = %s, out = {};
for (const key in W) {
  const m = WOODY_MODELS[key];
  for (const kind of (m.kinds && m.kinds.length ? m.kinds : [''])) {
    for (const part of m.parts) {
      const row = { leafy: [], bare: [], faint: [], lasting: !!part.lasting, keeps: !!part.keeps };
      for (let month = 1; month <= 12; month++) {
        row.leafy.push(part.stage(Object.assign({ opacity: 1, season: { look: 'green' } }, W[key]), month, kind));
        row.bare.push(part.stage(Object.assign({ opacity: 1, season: { look: 'bare' } }, W[key]), month, kind));
        row.faint.push(part.stage(Object.assign({ opacity: 0.1, season: { look: 'green' } }, W[key]), month, kind));
      }
      out[[key, part.name, kind].join('|')] = row;
    }
  }
}
console.log(JSON.stringify(out));
""" % json.dumps(cls.months))

    def _years(self, lasting=False):
        """What a year's flowers and fruit do; or, `lasting`, what stays on its
        plant from one year to the next (a cone, a juniper's berry)."""
        for name, row in self.got.items():
            if row["lasting"] != lasting:
                continue
            months = self.months[name.split("|")[0]]
            for look in ("leafy", "bare"):
                yield f"{name} {look}", row[look], months

    def test_in_flower_in_its_recorded_months(self):
        for name, year, m in self._years():
            start, end = m["bloom_start"], m["bloom_end"]
            if not start:
                continue
            with self.subTest(name):
                flowering = [year[k - 1] for k in range(1, 13) if _within(k, start, end)]
                if not any(flowering):
                    continue                  # a model may make only a plant's fruit
                self.assertIn(year[start - 1], ("bud", "flower"), "its first month in flower")
                self.assertIn(year[end - 1], ("flower", "late"), "its last")
                self.assertNotIn(year[(start - 3) % 12], ("flower", "late"), "two months before it flowers")

    def test_fruit_in_its_fruit_months_and_green_only_before_them(self):
        for name, year, m in self._years():
            first, last, start, end = m["fruit_start"], m["fruit_end"], m["bloom_start"], m["bloom_end"]
            with self.subTest(name):
                for k in range(1, 13):
                    stage = year[k - 1]
                    if first and _within(k, first, last) and "fruit" in year:
                        # A month recorded in both (a bracted honeysuckle's July) is its flowers' last beside its first fruit.
                        # And the last of several may be its going over: an elm's seeds, green in May, are straw in June (V5.02).
                        # A narrow-leaf willow's May, recorded as both, is one of flower (V5.16).
                        flowering = bool(start) and _within(k, start, end)
                        both = flowering or (first != last and k == last)
                        self.assertIn(stage, ("fruit",) + ("late",) * both + ("flower",) * flowering, f"month {k}")
                    if stage in ("green", "turn"):
                        self.assertFalse(start and _within(k, start, end), f"month {k}: still in flower")
                        if first:
                            # After its flowering and before its fruit, never after it.
                            ahead = (first - k) % 12
                            self.assertTrue(0 < ahead < 6, f"month {k}: {stage} {ahead} months before its fruit")

    def test_held_no_longer_than_it_is_recorded(self):
        for name, year, m in self._years():
            # A Meadowsweet's cases and a clematis's plumes are what its flowers leave, and no month of fruit is on record
            # for either: they are counted from its last flowers (V5.19).
            last, until = m["fruit_end"] or m["bloom_end"], m["fruit_held_until"]
            with self.subTest(name):
                for k in range(1, 13):
                    if year[k - 1] != "held":
                        continue
                    if self.got[name.rsplit(" ", 1)[0]]["keeps"]:
                        # Dry, and there until it flowers again: a maple's keys, brown on the bare tree (V5.17).
                        self.assertTrue(_within(k, last % 12 + 1, (m["bloom_start"] - 2) % 12 + 1), f"month {k}: held past its next flowers")
                        continue
                    self.assertTrue(until, f"month {k}: nothing records that it holds its fruit")
                    self.assertTrue(_within(k, last % 12 + 1, until), f"month {k}: held past month {until}")

    def test_what_stays_for_years_is_there_in_every_month(self):
        """A cone does not wait for a month (V4.65): it is on its tree all the
        year round, new, ripe or old, and in flower only in the months the
        tree is recorded to flower in."""
        seen = 0
        for name, year, m in self._years(lasting=True):
            with self.subTest(name):
                self.assertNotIn("", year)
                self.assertGreater(len(set(year)), 0)
                for k in range(1, 13):
                    if year[k - 1] == "flower":
                        self.assertTrue(_within(k, m["bloom_start"], m["bloom_end"]), f"month {k}")
                    if year[k - 1] == "held" and m["fruit_held_until"]:
                        self.assertTrue(_within(k, m["fruit_end"] % 12 + 1, m["fruit_held_until"]), f"month {k}")
                    if year[k - 1] == "green" and m["fruit_start"] and "juniperus" not in name:
                        # A dwarf birch's cones, ripe in August and September, were green again in October (V5.16).
                        # (A juniper's berries take two years and more, and next year's are green all winter.)
                        self.assertTrue(0 < (m["fruit_start"] - k) % 12 < 6, f"month {k}: green once its fruit months are past")
                seen += 1
        self.assertGreater(seen, 0, "no conifer's cones among the models")

    def test_a_plant_nearly_gone_carries_none(self):
        for name, row in self.got.items():
            with self.subTest(name):
                self.assertEqual(set(row["faint"]), {""})

    def test_a_male_sets_no_seed_and_a_female_does(self):
        """The owner, of the plants that carry male and female apart: *"get
        both sexes made and mix them"*. Whatever a willow's or a poplar's year,
        her seed is hers alone, and it comes after her flowers."""
        males = {name.rsplit("|", 1)[0] for name in self.got if name.endswith("|male")}
        # (A garden's own tree may be one male many times over: the Swedish Columnar Aspen, V5.39.)
        two = {name for name in males if f"{name}|female" in self.got}
        self.assertTrue(two, "no model with two sexes")
        for name in males:
            for look in ("leafy", "bare"):
                self.assertFalse({"green", "turn", "fruit", "held"} & set(self.got[f"{name}|male"][look]), name)
        for key in {name.split("|")[0] for name in two}:
            # Her seed may be a part of its own, as a Manitoba Maple's keys are (V5.17).
            hers = [row for name, row in self.got.items() if name.startswith(f"{key}|") and name.endswith("|female")]
            for look in ("leafy", "bare"):
                with self.subTest(f"{key}, {look}"):
                    seed = [k for k in range(1, 13) if any(row[look][k - 1] in ("green", "fruit") for row in hers)]
                    self.assertTrue(seed, "she carries none")
                    # Counted from her last flowers and not from January: a clematis's silk outlasts the year.
                    after = sorted((k - self.months[key]["bloom_end"] - 1) % 12 for k in seed)
                    self.assertEqual(after, list(range(len(seed))), "from the month after her flowers, and without a gap")
        for name in two:
            months = self.months[name.split("|")[0]]
            with self.subTest(name):
                male, female = self.got[f"{name}|male"], self.got[f"{name}|female"]
                for look in ("leafy", "bare"):
                    # In flower they are out together.
                    for k in range(1, 13):
                        if _within(k, months["bloom_start"], months["bloom_end"]):
                            self.assertEqual(male[look][k - 1], female[look][k - 1], f"month {k}")

    def test_every_stage_named_is_a_word_the_layer_knows(self):
        for name, row in self.got.items():
            with self.subTest(name):
                self.assertLessEqual(set(row["leafy"]) | set(row["bare"]), STAGES)

    def test_the_check_knows_the_same_words(self):
        sys.path.insert(0, os.path.join(ROOT, "tools", "hand_models"))
        import check_woody
        self.assertEqual(set(check_woody.STAGES), STAGES - {""})

    def test_the_plants_own_year(self):
        """woodyYear: where a month falls in the flowering and the fruit, the
        months the fruit is held after it, and whether the leaves are down."""
        got = run_node(_layer() + """
const p = { bloom_start: 5, bloom_end: 6, fruit_start: 8, fruit_end: 9, fruit_held_until: 11, season: { look: 'bare' } };
const y = (k, q) => woodyYear(q || p, k);
console.log(JSON.stringify({
  bloom: [y(5).bloom, y(6).bloom, y(7).bloom, y(4).bloom], fruit: [y(8).fruit, y(9).fruit, y(7).fruit, y(10).fruit],
  held: [8, 9, 10, 11, 12, 1, 7].map((k) => y(k).held), bare: y(1).bare, look: y(1).look,
  leafy: woodyYear(Object.assign({}, p, { season: { look: 'green' } }), 7).bare,
  none: [woodyYear({}, 5).bloom, woodyYear({}, 5).fruit, woodyYear({}, 5).held],
  // Held into the new year, and a record that ends inside the fruit's own months holds nothing after them.
  over: [11, 12, 1, 2, 3].map((k) => woodyYear({ fruit_start: 9, fruit_end: 10, fruit_held_until: 2 }, k).held),
  inside: [9, 10, 11, 5].map((k) => woodyYear({ fruit_start: 8, fruit_end: 10, fruit_held_until: 9 }, k).held) }));""")
        self.assertEqual(got["bloom"], [0, 1, 2, -1])
        self.assertEqual(got["fruit"], [0, 1, -1, 2])
        self.assertEqual(got["held"], [False, False, True, True, False, False, False])
        self.assertTrue(got["bare"])
        self.assertEqual(got["look"], "bare")
        self.assertFalse(got["leafy"])
        self.assertEqual(got["none"], [None, None, False])
        self.assertEqual(got["over"], [True, True, True, True, False])
        self.assertEqual(got["inside"], [False, False, False, False])

    def test_no_chunk_compares_a_month_to_a_number(self):
        """tests/test_scene_season.py holds it for every chunk; said here for
        the ones a batch writes: a part's year is woodyYear."""
        for name in [LAYER] + _family_chunks():
            with self.subTest(name):
                self.assertNotRegex(_js(name), r"[mM]onth\s*(?:>=|<=|===|==|<|>)\s*\d")


@skip_without_node
class ThePureParts(unittest.TestCase):

    def _sites(self, pts, feet, floor=0.25):
        code = _js("03d-woody.js")
        fn = code[code.index("function woodySites("):code.index("// What makes two shrubs' bodies the same geometry")]
        return run_node(_lengths() + fn + "console.log(JSON.stringify(woodySites({ R: 2, H: 4 }, %s, %s, 0.25, 0.25, %s)));"
                        % (json.dumps(pts), json.dumps(feet), floor))

    def test_the_sites_keep_every_end_with_its_twig_outermost_first(self):
        pts = [[0.2, 2.0, 0.1], [1.9, 2.0, 0.0], [0.0, 3.9, 0.0], [1.0, 0.5, 1.0], [0.3, 1.2, 0.2], [1.5, 3.0, 0.0]]
        feet = [[0.1, 1.8, 0.1], [1.6, 1.9, 0.0], [0.0, 3.6, 0.0], [0.8, 0.4, 0.8], [0.3, 1.0, 0.2], [1.2, 2.8, 0.0]]
        got = self._sites(pts, feet)
        self.assertEqual(len(got), len(pts), "every end is kept")
        for site in got:
            self.assertEqual(set(site), {"x", "y", "z", "fx", "fy", "fz", "len", "root"})
            self.assertIsNone(site["root"], "only a card of a whole branch end says where on the wood it starts")
            self.assertGreater(site["len"], 0)
        # Into the unit frame (here a quarter), the twig's length in the body's own metres.
        first = got[0]
        self.assertAlmostEqual(first["x"], 1.9 * 0.25)
        self.assertAlmostEqual(first["fy"], 1.9 * 0.25)
        self.assertAlmostEqual(first["len"], (0.3 ** 2 + 0.1 ** 2) ** 0.5)
        far = [((s["x"] / 0.25 / 2) ** 2 + (s["z"] / 0.25 / 2) ** 2 + (s["y"] / 0.25 / 4) ** 2) ** 0.5 for s in got]
        high = [s["y"] >= 0.25 for s in got]
        self.assertEqual(high, [True] * 5 + [False], "what is under the floor comes after all the rest")
        self.assertEqual(far[:5], sorted(far[:5], reverse=True), "outermost first")

    def test_the_sites_of_nothing_are_none(self):
        self.assertEqual(self._sites([], []), [])

    def _choice(self, near, budget, whole):
        return run_node(_layer() + "console.log(JSON.stringify([partChoice(%s, %s, %s), WOODY_PARTS.full]));"
                        % (json.dumps(near), budget, whole))

    def test_the_choice_never_passes_its_budget_and_takes_the_nearest_first(self):
        near = [{"d2": (0.2 + 0.01 * k) ** 2, "full": 5000, "light": 450} for k in range(300)]
        for budget in (0, 400, 5000, 45000, 100000):
            got, share = self._choice(near, budget, 1.0)
            spent = sum(c["full"] if g == 2 else c["light"] if g == 1 else 0 for c, g in zip(near, got))
            with self.subTest(budget):
                self.assertEqual(len(got), len(near))
                self.assertLessEqual(spent, budget)
                # The ones that are themselves are the nearest: nothing after the first picture.
                self.assertEqual(sorted(got, reverse=True), got)
                full = sum(c["full"] for c, g in zip(near, got) if g == 2)
                self.assertLessEqual(full, budget * share + 1e-9, "the full builds' share, so the rest are not all pictures")
        # At Lifelike: seven in full (35,000 of the 100,000) and what the rest buys lighter, 144.
        got, _share = self._choice(near, 100000, 1.0)
        self.assertEqual((got.count(2), got.count(1), got.count(0)), (7, 144, 149))

    def test_only_what_is_close_is_built_in_full(self):
        near = [{"d2": 0.25, "full": 1000, "light": 100}, {"d2": 4.0, "full": 1000, "light": 100},
                {"d2": 0.3, "full": 1000, "light": 100}]
        got, _share = self._choice(near, 100000, 1.0)
        self.assertEqual(got, [2, 1, 2])
        self.assertEqual(self._choice([], 100000, 1.0)[0], [])

    def test_a_trees_part_ends_where_its_leaves_do(self):
        """A tree's leaf card is longer than the shoot drawn on it: the leaves
        stop a little past halfway, and parts set at the card's end stood 0.2 to
        0.3 m out in the air (V4.62). The body says how far up its card they
        reach and a part ends there, on the same twig; a body that says nothing
        (a shrub's fills its card) has its parts at the card's end, to the bit."""
        got = run_node(_with_three("""
const sites = [{ x: 0.4, y: 0.6, z: 0.1, fx: 0.2, fy: 0.5, fz: 0, len: 0.3 }, { x: -0.3, y: 0.8, z: 0, fx: -0.3, fy: 0.5, fz: 0.1, len: 0.3 }];
let reach;
globalThis.MAT_PRESETS = { bark: { wind: 0 } };
globalThis.vineHostOf = () => ({ x: 3, z: -2, gy: 0.5, rotY: 0.7, sxz: 4, sy: 8, geos: [{ userData: { sites: sites, gain: 1.3, woody: {}, reach: reach } }] });
const p = { season: { look: 'green' } }, ask = (r) => { reach = r; return partFrames(p, 6).frames; };
console.log(JSON.stringify({ whole: ask(undefined), one: ask(1), half: ask(0.55) }));"""))
        self.assertEqual(got["whole"], got["one"])
        for whole, half in zip(got["whole"], got["half"]):
            self.assertAlmostEqual(half["len"], whole["len"] * 0.55)
            for at, way in (("x", "dx"), ("y", "dy"), ("z", "dz")):
                self.assertAlmostEqual(half[way], whole[way], msg="the same twig")
                self.assertAlmostEqual(half[at], whole[at] - whole[way] * whole["len"] * 0.45)
            # The frame a specimen's own part is placed in agrees with the scene's.
            for at, back in (("ux", "vx"), ("uy", "vy"), ("uz", "vz")):
                self.assertAlmostEqual(half[at] + half[back], whole[at] + whole[back], msg="its foot is where it was")
        crowns = _js("03e-crowns.js")
        self.assertIn("reach: 1.3 * h / S", crowns)
        self.assertIn("foliageGeo.userData.reach = P.sprig ? 1 : P.spray.reach || 1;", crowns, "a branch end's shoot is where its picture has it")
        self.assertNotIn("userData.reach", _js("03d-woody.js"), "a shrub's leaves fill their card")

    def test_where_a_part_goes_is_three_js_own_arithmetic(self):
        """Worked out by hand from the plant's matrix (V4.86: a park has sixty
        thousand of them, inside a slider's step). three.js's own words for it
        are written here, and the two are the same to the last bit."""
        got = run_node(_with_three("""
let seed = 11; const chance = () => { seed = (Math.imul(seed, 1664525) + 1013904223) | 0; return (seed >>> 0) / 4294967296; }, at = () => 2 * chance() - 1;
const three = () => [at(), at(), at()], V = (q) => new THREE.Vector3(q[0], q[1], q[2]);
globalThis.MAT_PRESETS = { bark: { wind: 0 } };
let host = null, differ = 0, n = 0, leant = 0;
globalThis.vineHostOf = () => host;
for (let t = 0; t < 60; t++) {
  const sites = Array.from({ length: 40 }, (_, i) => { const e = three(), f = i % 13 ? three() : e.slice(), lies = i % 3 === 0;
    return { x: e[0], y: e[1], z: e[2], fx: f[0], fy: f[1], fz: f[2], len: chance(), root: lies ? three() : null, T: lies ? three() : undefined, N: lies ? three() : undefined }; });
  const reach = t % 4 ? 0.3 + chance() : undefined;
  host = { x: 40 * at(), z: 40 * at(), gy: at(), rotY: 7 * at(), sxz: 5 * chance() + 0.1, sy: 9 * chance() + 0.1, geos: [{ userData: { sites: sites, gain: 1.3, woody: {}, reach: reach } }] };
  const q = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), host.rotY), M = new THREE.Matrix4().compose(V([host.x, host.gy, host.z]), q, V([host.sxz, host.sy, host.sxz]));
  const want = [];
  for (const s of sites) {
    const a = V([s.x, s.y, s.z]).applyMatrix4(M), b = V([s.fx, s.fy, s.fz]).applyMatrix4(M), d = a.clone().sub(b), len = Math.hypot(d.x, d.y, d.z);
    if (!(len > 1e-6)) continue;
    a.lerp(b, 1 - (reach || 1));
    const ox = a.x - host.x, oz = a.z - host.z, out = Math.hypot(ox, oz);
    want.push([s.root ? V(s.root).applyMatrix4(M).toArray() : null, a.x, a.y, a.z, d.x / len, d.y / len, d.z / len, len * (reach || 1), ox / out, oz / out, s.T ? [s.T, s.N].map((v) => V(v).applyQuaternion(q).toArray()) : null]);
  }
  const mine = partFrames({ season: { look: 'green' } }, 6).frames.map((f) => [f.root, f.x, f.y, f.z, f.dx, f.dy, f.dz, f.len, f.ox, f.oz, f.lies]);
  n += want.length; leant += want.filter((w) => w[10]).length;
  if (mine.length !== want.length) differ += 1000; else want.forEach((w, i) => { if (JSON.stringify(w) !== JSON.stringify(mine[i])) differ++; });
}
console.log(JSON.stringify({ differ, n, leant }));"""))
        self.assertEqual(got["differ"], 0)
        self.assertGreater(got["n"], 2000)
        self.assertGreater(got["leant"], 500)

    def test_no_two_cuts_of_a_part_go_by_one_name(self):
        """A part that is a length of twig is cut to its shoot, and what a thread
        has cut waits for the page by its name (V4.86): by its length to the
        centimetre, 16 mm of a juniper's berries were 21 mm of them."""
        names = _js("15id-handgeo.js")
        names = (names[names.index("function handGeoKey("):names.index("\n}\n", names.index("function handGeoKey(")) + 3]
                 + re.search(r"^const handLentKey = .*\n", names, re.M).group(0))
        got = run_node(_all_code() + names + """
const twice = []; let n = 0;
for (const key in WOODY_MODELS) for (const part of WOODY_MODELS[key].parts) {
  const names = WORN_CUTS.map((c) => handLentKey(_wpKit(WOODY_MODELS[key], part, ''), 'fruit', 0, 2, c * part.len, part.wid));
  n++; if (new Set(names).size < WORN_CUTS.length) twice.push(key + '/' + part.name);
}
console.log(JSON.stringify({ n, twice }));""")
        self.assertGreater(got["n"], 40)
        self.assertEqual(got["twice"], [])
        self.assertIn("const key = handLentKey(w.kit, w.stage, v, 2, H, w.part.wid);", _js("28gc-aheadwoody.js"))

    def test_a_part_goes_in_with_the_leaves_it_hangs_on(self):
        """A card of leaves seen edge-on draws in to its twig's foot, and the
        berries at its end stayed where they were: from across a yard a saskatoon
        had clusters hanging in the sky beside it (V4.76). A frame says how its
        card lies, in the yard's own axes, and the pictures' shader asks how far
        in the card is by the leaves' own rule, which is written once."""
        got = run_node(_with_three("""
const s2 = Math.SQRT1_2, sites = [{ x: 0.4, y: 0.6, z: 0.1, fx: 0.2, fy: 0.4, fz: 0.1, len: 0.3, root: [0.2, 0.4, 0.1], T: [s2, s2, 0], N: [-s2, s2, 0] },
                                  { x: -0.3, y: 0.8, z: 0, fx: -0.3, fy: 0.5, fz: 0.1, len: 0.3, root: null }];
globalThis.MAT_PRESETS = { bark: { wind: 0 } };
globalThis.vineHostOf = () => ({ x: 3, z: -2, gy: 0.5, rotY: Math.PI / 2, sxz: 4, sy: 4, geos: [{ userData: { sites: sites, gain: 1.3, woody: {} } }] });
console.log(JSON.stringify(partFrames({ season: { look: 'green' } }, 6).frames));"""))
        lies, wood = got
        self.assertIsNone(wood["lies"], "a twig of the wood's has no card")
        along, face = lies["lies"]
        for got_, want in zip(along, (lies["dx"], lies["dy"], lies["dz"])):
            self.assertAlmostEqual(got_, want, 6, "turned with the plant, as its twig is")
        self.assertAlmostEqual(sum(a * b for a, b in zip(along, face)), 0)
        self.assertAlmostEqual(face[1], 0.70711, 4)
        look, parts = _js("22f-spraylook.js"), _layer()
        self.assertEqual(look.count("float spOut( vec2 at, float turned, float on )"), 1)
        self.assertNotIn("smoothstep( ${f(SPRIG.slim[0])}", parts, "one rule, in one place")
        for code in (look, parts):
            self.assertIn("spSeen()", code)
            self.assertRegex(code, r"1\.0 - spOut\( \w+, \w+")
        self.assertIn("mvPosition.xyz += ( 1.0 - spOut( cAt, spTurned( cAt ), dot( normalize( cEye ), aAlong ) ) ) * aIn;", parts)
        self.assertIn("{ root: at.slice(), T: T, N: N }", _js("22d-woodysprays.js"))

    def test_a_models_parts_may_stand_all_over_the_crown(self):
        """A plant carries 900 parts and a tree has several thousand shoots:
        dealt to the outermost first, its top was in blossom and everything at
        eye level was bare (V4.62). A model's `spread` deals them evenly over
        that share of its ends, each end once; without one it is the outermost
        in their order, as it was."""
        got = run_node(_with_three("""
const sites = [];
for (let i = 0; i < 4000; i++) sites.push({ x: 0.1, y: (8000 - i) / 1000, z: 0, fx: 0, fy: (7800 - i) / 1000, fz: 0, len: 0.3 });
globalThis.MAT_PRESETS = { bark: { wind: 0 } };
globalThis.vineHostOf = () => ({ x: 0, z: 0, gy: 0, rotY: 0, sxz: 1, sy: 1, geos: [{ userData: { sites: sites, gain: 1.3, woody: {} } }] });
const p = { season: { look: 'green' } }, total = [];
const ends = (most, spread) => { const F = partFrames(p, 5, most, spread); total.push(F.total); return F.frames.map((f) => Math.round(8000 - f.y * 1000)); };
console.log(JSON.stringify({ outer: ends(900), whole: ends(900, 1), half: ends(900, 0.5), few: ends(150, 1), all: ends(null, 1), total: total }));"""))
        self.assertEqual(got["outer"], list(range(900)))
        self.assertEqual(sorted(got["all"]), list(range(4000)), "every end has its turn, and has it once")
        self.assertEqual(set(got["total"]), {4000}, "a share is of all its ends, wherever they are dealt")
        for name, ends, n in (("whole", 4000, 900), ("half", 2000, 900), ("few", 4000, 150)):
            self.assertEqual(len(set(got[name])), n)
            for tenth in range(10):
                here = sum(1 for i in got[name] if tenth * ends / 10 <= i < (tenth + 1) * ends / 10)
                self.assertAlmostEqual(here, n / 10, delta=4, msg="%s: evenly, tenth %d of the crown" % (name, tenth))
        self.assertIn("partEnds(p, month, WOODY_PARTS.most, model.spread, model.over)", _layer())

    def test_a_part_built_for_several_slopes_gives_each_twig_the_nearest(self):
        """A part is laid along its twig, and one twig lies level where another
        stands and a third droops: a part that hangs things from the twig itself
        is built for several `slopes` of it (radians up from level), and
        ``partVariant`` gives each twig the nearest, its builds by turns."""
        got = run_node(_layer() + """
const some = { variants: 10, slopes: [-0.75, -0.2, 0.3, 0.75, 1.2] }, none = { variants: 4 }, rows = [];
for (let deg = -90; deg <= 90; deg += 3) rows.push([deg, [0, 1, 2, 3, 4].map((n) => partVariant(some, Math.sin(deg / 57.29578), n))]);
console.log(JSON.stringify({ rows: rows, none: [0, 1, 2, 3, 4, 5].map((n) => partVariant(none, 0.4, n)), slopes: some.slopes }));""")
        for deg, picks in got["rows"]:
            el = math.radians(deg)
            nearest = min(range(5), key=lambda i: abs(got["slopes"][i] - el))
            with self.subTest(deg):
                self.assertAlmostEqual(abs(got["slopes"][picks[0] % 5] - el), abs(got["slopes"][nearest] - el), places=6)
                self.assertEqual({v % 5 for v in picks}, {picks[0] % 5}, "whichever its turn")
                self.assertEqual({v // 5 for v in picks}, {0, 1}, "and both builds of it, by turns")
        self.assertEqual(got["none"], [0, 1, 2, 3, 0, 1], "a part without slopes takes its builds in turn")

    def test_catkins_that_hang_are_plumb_whatever_way_their_twig_runs(self):
        """Turned to the world's own up, every build of every part with `slopes`
        keeps over its twig: what hangs from it ends beneath where it began, so
        nothing stands out past the twig's ends, before or behind, by more than
        its own thickness, and in flower it hangs a catkin's length below."""
        got = run_node(_all_code() + """
const out = [];
for (const key in WOODY_MODELS) for (const part of WOODY_MODELS[key].parts) {
  if (!part.slopes) continue;
  const S = part.slopes;
  for (const kind of WOODY_MODELS[key].kinds || [''])
    for (let v = 0; v < part.variants; v++) {
      const B = handPen(2), H = part.len, el = S[v % S.length], c = Math.cos(el), s = Math.sin(el);
      part.build(B, { stage: 'flower', v: v, H: H, W: part.wid, kind: kind, rnd: mulberry32(5 + v) });
      let behind = 0, ahead = 0, side = 0, deep = 0;
      for (const body of [B.leaf, B.pig]) for (let i = 0; i < body.pos.length; i += 3) {
        // The part's own frame: +y along the twig, -z the ground's side. So the world's level and up are these.
        const y = body.pos[i + 1], z = body.pos[i + 2], level = y * c - z * s, up = y * s + z * c;
        behind = Math.max(behind, -level); ahead = Math.max(ahead, level - H * c); side = Math.max(side, Math.abs(body.pos[i]));
        deep = Math.max(deep, Math.max(0, Math.min(H * c, level)) / c * s - up);
      }
      out.push({ of: key + ' ' + part.name, kind: kind, v: v, el: el, runs: part.variants % S.length, behind: behind, ahead: ahead, side: side, deep: deep });
    }
}
console.log(JSON.stringify(out));""")
        self.assertGreater({row["of"] for row in got}, {"populus balsamifera catkins", "corylus cornuta catkins"})
        for row in got:
            with self.subTest(of=row["of"], kind=row["kind"], build=row["v"], slope=row["el"]):
                self.assertEqual(row["runs"], 0, "as many builds of each slope")
                self.assertLess(row["behind"], 0.02)
                self.assertLess(row["ahead"], 0.032)
                self.assertLess(row["side"], 0.055, "it swings out sideways")
                if row["of"].endswith("catkins"):
                    self.assertGreater(row["deep"], 0.034, "it hangs")

    def test_the_caps_are_the_designs(self):
        caps = run_node(_layer() + "console.log(JSON.stringify(WOODY_PARTS));")
        self.assertEqual(caps["most"], 900, "pictures of parts one plant carries")
        self.assertEqual(caps["tris"], [0, 45000, 100000])
        self.assertEqual(caps["tris"][0], 0, "Stylised draws none")
        self.assertLess(caps["whole"][1], caps["whole"][2])
        self.assertLessEqual(caps["sheets"], 48)
        self.assertEqual(caps["size"], 1)

    def test_a_plants_kind_is_from_where_it_stands(self):
        """The owner, 22 December 2026, of the plants that carry male and female
        apart: *"get both sexes made and mix them"*. A plant of a model with
        `kinds` is one of them by where it stands: the same every time it is
        asked, an even share to each, and no pattern along a row."""
        got = run_node(_layer() + """
WOODY_MODELS['salix testus'] = { key: 'salix testus', kinds: ['female', 'male'], parts: [] };
WOODY_MODELS['salix own'] = { key: 'salix own', kinds: ['a', 'b', 'c'], kindOf: (p, h) => (h < 0.5 ? 'c' : 'not one of them'), parts: [] };
WOODY_MODELS['prunus none'] = { key: 'prunus none', parts: [] };
const at = (x, y, more) => Object.assign({ species: 'salix testus', x: x, y: y }, more);
const n = { female: 0, male: 0 }, hs = [];
let alike = 0, pairs = 0;
for (let row = 0; row < 40; row++) for (let i = 0; i < 60; i++) {
  const a = woodyKindOf(at(i * 1.5 - 40, row * 2.1 - 30)), b = woodyKindOf(at((i + 1) * 1.5 - 40, row * 2.1 - 30));
  n[a]++; hs.push(woodyPlace(at(i * 1.5 - 40, row * 2.1 - 30)));
  if (a === b) alike++; pairs++;
}
console.log(JSON.stringify({ n: n, alike: alike / pairs, low: Math.min(...hs), high: Math.max(...hs),
  again: woodyKindOf(at(4.2, -7.5)) === woodyKindOf(at(4.2, -7.5)),
  place: [woodyPlace(at(4.21, -7.5)), woodyPlace(at(4.24, -7.48)), woodyPlace(at(9, 3))],
  none: woodyKindOf(at(1, 1, { species: 'prunus none' })), unknown: woodyKindOf(at(1, 1, { species: 'nobody here' })),
  by_rule: woodyKindOf(at(1, 1, { by_rule: true })),
  origin: [woodyPlace(at(0, 0)), woodyKindOf(at(0, 0))],
  marked: [0, 1, 2, 3, 4, 5].map((i) => woodyKindOf(at(i * 3.7, 2, { woody_kind: 'male' }))),
  mismarked: [woodyKindOf(at(0, 0, { woody_kind: 'neither' })), woodyKindOf(at(1, 1, { species: 'prunus none', woody_kind: 'male' }))],
  own: [0, 1, 2, 3, 4, 5, 6, 7].map((i) => [woodyKindOf(at(i * 3, 0, { species: 'salix own' })), woodyPlace(at(i * 3, 0))]) }));""")
        total = got["n"]["female"] + got["n"]["male"]
        self.assertEqual(total, 2400)
        self.assertAlmostEqual(got["n"]["female"] / total, 0.5, delta=0.05)
        self.assertAlmostEqual(got["alike"], 0.5, delta=0.06, msg="neighbours along a row are no more alike than chance")
        self.assertGreaterEqual(got["low"], 0)
        self.assertLess(got["high"], 1)
        self.assertTrue(got["again"])
        self.assertEqual(got["place"][0], got["place"][1], "to the decimetre")
        self.assertNotEqual(got["place"][0], got["place"][2])
        self.assertEqual((got["none"], got["unknown"], got["by_rule"]), ("", "", ""),
                         "a model with no kinds, no model and a plant drawn by rule have none")
        # A model's own kindOf is asked, handed the place, and an answer that is not a kind is its first.
        for kind, place in got["own"]:
            self.assertEqual(kind, "c" if place < 0.5 else "a")
        # Where a picture tool stands its one plant, it is the first kind listed; marked, it is the kind it is
        # marked wherever it stands (shoot.py --kind), and a mark its model does not name is no mark.
        self.assertEqual(got["origin"], [0, "female"])
        self.assertEqual(set(got["marked"]), {"male"})
        self.assertEqual(got["mismarked"], ["female", ""])

    def test_the_layer_hands_a_plants_kind_to_its_parts(self):
        layer = _js(LAYER)
        build = layer[layer.index("function buildWoodyParts("):layer.index("// The parts of one kind, stage and variant")]
        self.assertIn("kind = woodyKindOf(p)", build)
        self.assertIn("_wpStage(part, p, month, kind)", build)
        self.assertRegex(layer, r"const _wpStage = \(part, p, month, kind\) => \(woodyBears\(p\) \? part\.stage\(p, month, kind\) : ''\)", "on one old enough")
        self.assertIn("v(stage, kind)", build, "and to where it sits")
        # Its builder and its picture are told the plant's kind, but for a stage the part calls alike (V4.59):
        # then every kind carries the same thing, built and pictured once and told no kind.
        self.assertIn("const as = part.alike && part.alike.indexOf(stage) >= 0 ? '' : kind;", build)
        self.assertIn("_wpKit(model, part, as)", build)
        self.assertIn("latePart(model, part, stage, v, sheetCol, surf, as)", build, "its picture, or what is worn until it is there")
        self.assertIn("partPicture(...ask)", _js("28o-late.js"))
        kit = layer[layer.index("function _wpKit("):layer.index("// A plant's year for its parts")]
        self.assertIn("part.build(B, Object.assign(o, { kind: kind || '' }))", kit)
        self.assertIn("(kind ? '/' + kind : '')", kit, "its geometry and its picture are kept by it")


class TheTools(unittest.TestCase):
    """tools/hand_models: a made tree or shrub has a row of pictures of its
    own, and cameras that reach where its parts are."""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, os.path.join(ROOT, "tools", "hand_models"))
        import shoot
        cls.shoot, cls.plan = shoot, shoot.spec(woody=True)
        cls.rows = _catalogue()

    def test_every_photograph_a_row_names_is_one_of_that_plants(self):
        """V5.02: fourteen numbers written from memory were nobody's, and the
        next reader would have looked for them in vain."""
        found = {}
        for name in ("photo_candidates", "fruit_tree_photos", "town_tree_photos"):      # an orchard's trees, V5.21; a street's, V5.39
            found.update(json.loads((pathlib.Path(ROOT) / "data" / "fetched" / f"{name}.json").read_text(encoding="utf-8")))
        for name in list(found):                   # the viewer knows a variety's model by its two-word name (V5.24)
            found.setdefault(" ".join(name.split()[:2]), found[name])
        rows = json.loads((pathlib.Path(ROOT) / "tools" / "hand_models" / "woody_shots.json").read_text(encoding="utf-8"))
        for name, row in rows.items():
            have = {p["photo"] for group in found[name]["groups"].values() for p in group}
            with self.subTest(name):
                self.assertTrue(row.get("refs"))
                self.assertEqual([n for n in row["refs"] if n not in have], [])

    def test_every_model_has_a_row_and_every_row_a_model(self):
        have = {_key(sci) for sci in self.plan}
        self.assertEqual(have, set(_models()), "tools/hand_models/woody_shots.json: a row with the model")

    def test_a_row_asks_only_for_views_there_are(self):
        cams = self.shoot.woody_cameras(5.0, 4.5)
        for sci, row in self.plan.items():
            taken = set()
            for month, views in row["shots"].items():
                with self.subTest(f"{sci} {month}"):
                    self.assertTrue(1 <= int(month) <= 12)
                    self.assertLessEqual(set(views), set(cams))
                taken |= {f"m{int(month)}_{v}" for v in views}
            for key, caption in row.get("year") or []:
                with self.subTest(f"{sci} {key}"):
                    # (`_male`: the same view of the plant as that kind, shoot.py --kind.)
                    self.assertIn(re.sub(r"_(fe)?male$", "", key), taken)
                    self.assertTrue(caption)

    def test_a_shrubs_cameras_stand_off_its_crown_not_in_it(self):
        height, width = 5.0, 4.5
        cams = self.shoot.woody_cameras(height, width, 0.6, 0.95)
        self.assertEqual(set(cams), {"macro", "near", "m1", "m4", "m4b", "m10", "m40", "m40long", "foot", "above"})
        off = lambda view: sum((a - b) ** 2 for a, b in zip(*cams[view][:2])) ** 0.5
        for view, metres in (("macro", 0.3), ("near", 0.7), ("m1", 1.0), ("m4", 4.0), ("m4b", self.shoot.WOODY_SWAP)):
            self.assertAlmostEqual(off(view), metres, delta=metres * 0.06, msg=view)
            at, looks_at, _fov = cams[view]
            self.assertGreater((at[0] ** 2 + at[2] ** 2) ** 0.5, 0.47 * width * 0.95, f"{view} stands inside the crown")
            self.assertAlmostEqual(looks_at[1], 0.6 * height)
        # Either side of where a part becomes its picture at Lifelike (4.2 m), the same size on the screen.
        self.assertLess(4.0, 4.2)
        self.assertGreater(self.shoot.WOODY_SWAP, 4.2 * 1.1, "past where one already itself stays itself")
        self.assertIsNone(cams["m4"][2])
        self.assertLess(cams["m4b"][2], 50)
        self.assertAlmostEqual(off("m10"), 10, delta=0.6)
        self.assertAlmostEqual(off("m40"), 40, delta=1.5)
        self.assertGreater(cams["above"][0][1], height + 4)
        self.assertLess(cams["foot"][0][1], 1.0)
        # The herbs' own, and a leaf's length off one (V4.75).
        self.assertEqual(set(self.shoot.cameras(0.8, 0.45, 0.9)), {"close", "whole", "far", "high", "above", "leaf"})

    def test_the_picture_taker_can_draw_them_either_way(self):
        shot = (pathlib.Path(ROOT) / "tools" / "hand_models" / "shot.cjs").read_text(encoding="utf-8")
        for word in ("s.draw === 'parts'", "s.draw === 'pictures'", "woodyPartsNow()", "job.quality"):
            self.assertIn(word, shot)
        # And with the air held still, so the same camera takes the same picture twice.
        self.assertIn("if (s.still) windUniforms.uWindAmp.value = 0;", shot)
        self.assertIn("finally { windUniforms.uWindAmp.value = blowing; }", shot)
        tool = (pathlib.Path(ROOT) / "tools" / "hand_models" / "shoot.py").read_text(encoding="utf-8")
        self.assertIn('"still": bool(args.woody)', tool, "a herb's pictures are taken as they were")

    def test_it_can_photograph_a_plant_as_each_kind(self):
        """A willow is male or female by where it stands, and the one plant a
        picture is taken of stands at the origin: `--kind` marks it."""
        import tempfile
        sci = sorted(self.plan)[0]
        month = int(sorted(self.plan[sci]["shots"], key=int)[0])
        with tempfile.TemporaryDirectory() as tmp:
            out = pathlib.Path(tmp)
            routes, shots = self.shoot.woody_jobs([sci], out, months=(month,), kind="male")
            plain, plain_shots = self.shoot.woody_jobs([sci], out, months=(month,))
        self.assertTrue(shots)
        for scene in routes.values():
            self.assertEqual([p.get("woody_kind") for p in scene["plants"]].count("male"), 1)
        for scene in plain.values():
            self.assertFalse(any("woody_kind" in p for p in scene["plants"]))
        self.assertTrue(all(s["name"].endswith("_male") for s in shots))
        self.assertEqual({s["name"] + "_male" for s in plain_shots}, {s["name"] for s in shots})
        self.assertFalse(set(routes) & set(plain), "the two scenes are served apart")
        self.assertIn("p.woody_kind", _js(LAYER))

    @skip_without_node
    def test_the_check_says_what_these_tests_hold(self):
        import check_woody
        want = check_woody.plants(list(self.plan))
        got = check_woody.build(want)
        self.assertEqual(got["__broken"], [])
        for key in _models():
            with self.subTest(key):
                self.assertEqual(check_woody.faults(key, got[key], want[key]), [])
        # And it says so when a year or a build is wrong.
        key = sorted(_models())[0]
        row = json.loads(json.dumps(got[key]))
        part = row["parts"][0]
        part["builds"][0]["light"]["tris"] = LIGHT_MOST + 1
        part["builds"][0]["full"]["r"] = 0.7
        said = check_woody.faults(key, row, want[key])
        self.assertEqual(len(said), 2, said)


# ── the real viewer ──────────────────────────────────────────────────────────

#: The made plants and the months each is read back in: its blossom, its
#: fruit before and in season, and what it holds on its bare twigs. A model
#: added to a family's chunk adds its row here. The first of a family is read
#: at both details; its kin, whose parts go by the same road, at the higher.
MADE = {"Prunus virginiana": (5, 7, 8, 10), "Salix discolor": (1, 3, 4, 5),
        "Amelanchier alnifolia": (5, 8), "Prunus pensylvanica": (5, 8), "Crataegus chrysocarpa": (5, 10),
        "Salix bebbiana": (4, 5, 6), "Populus balsamifera": (1, 4, 6), "Salix petiolaris": (5, 6), "Salix interior": (5, 6),
        "Cornus sericea": (6, 8), "Viburnum opulus": (6, 9), "Viburnum edule": (6, 9),
        "Dasiphora fruticosa": (7, 1), "Rosa woodsii": (6, 8), "Rosa acicularis": (6, 1), "Rosa arkansana": (6, 9),
        "Symphoricarpos albus": (6, 9), "Lonicera involucrata": (6, 8), "Elaeagnus commutata": (6, 8, 1),
        "Symphoricarpos occidentalis": (6, 1), "Shepherdia canadensis": (4, 5, 7),
        "Betula papyrifera": (1, 5, 9), "Betula occidentalis": (1, 5), "Alnus alnobetula": (4, 9), "Alnus incana": (1, 4),
        "Corylus cornuta": (4, 9), "Populus tremuloides": (4, 5),
        "Ribes hudsonianum": (5, 8), "Ribes glandulosum": (5, 7), "Ribes americanum": (4, 8), "Ribes triste": (5, 7),
        "Ribes lacustre": (5, 8), "Ribes oxyacanthoides": (5, 7),
        "Ledum groenlandicum": (6, 8, 1), "Vaccinium myrtilloides": (5, 8),
        "Ulmus americana": (4, 5, 6), "Quercus macrocarpa": (5, 8, 9)}
AT_BOTH = ("Prunus virginiana", "Salix discolor")
#: A month in which its model says it carries nothing: then nothing is drawn on
#: it, and no general layer stands in. A plant that carries something in every
#: month (winter buds, a honeysuckle's dry bracts) has no row.
BARE_OF_PARTS = {"Prunus virginiana": 1, "Salix discolor": 7, "Amelanchier alnifolia": 1, "Prunus pensylvanica": 1,
                 "Crataegus chrysocarpa": 1, "Salix bebbiana": 7, "Populus balsamifera": 7, "Salix petiolaris": 8, "Salix interior": 8,
                 "Cornus sericea": 1, "Viburnum opulus": 4, "Viburnum edule": 2, "Rosa woodsii": 4, "Rosa acicularis": 4, "Rosa arkansana": 4,
                 "Symphoricarpos albus": 4, "Elaeagnus commutata": 4, "Symphoricarpos occidentalis": 4,
                 "Shepherdia canadensis": 9, "Populus tremuloides": 7,
                 "Ribes hudsonianum": 1, "Ribes glandulosum": 1, "Ribes americanum": 1, "Ribes triste": 1,
                 "Ribes lacustre": 1, "Ribes oxyacanthoides": 1, "Vaccinium myrtilloides": 1, "Ulmus americana": 8, "Quercus macrocarpa": 1}
#: A made plant drawn by rule, and the general layer that then draws it.
BY_RULE = {"Prunus virginiana": ((5, "bloom_card"), (8, "fruit_card")), "Salix discolor": ((3, "bloom_card"), (4, "bloom_card")),
           "Prunus pensylvanica": ((5, "bloom_card"),), "Populus balsamifera": ((4, "bloom_card"),),
           "Cornus sericea": ((6, "bloom_card"), (8, "fruit_card")), "Rosa woodsii": ((6, "bloom_card"), (8, "fruit_card")),
           "Symphoricarpos albus": ((6, "bloom_card"), (9, "fruit_card"))}
#: What no real model asks of the layer in so plain a form is held with made-up
#: ones: the first model's own part (LIKE), registered by the probe under the
#: name of a species there is none of, on the body of one there is. (Until V4.71
#: they stood on real species nobody had made yet, and batch by batch those ran
#: out.) Two kinds of plant, told apart by name, and a part lying back along the
#: bare twigs of a shrub, which is a catkin's twig in March. A tree, whose crown
#: is another body than a shrub's, is a real one (TREE).
LIKE = "prunus virginiana"
MADE_UP = {"kinds": ("Prunus testa", "Prunus virginiana"), "lying": ("Corylus testa", "Corylus cornuta")}
TREE = "Populus balsamifera"
KINDS_AT = (-15.0, -9.0, -3.0, 3.0, 9.0, 15.0)
LYING = {"how": "along", "back": 1, "share": 0.3, "most": 300}


def _key(sci):
    """What the viewer knows a plant by: its first two words, or its record's (V5.46)."""
    import model_references as mr
    return mr.look_of(sci, {r["scientific_name"]: r for r in town_trees.trees()})


def _scenes():
    """(scenes, made-up models, {what: species}) for the probe."""
    import model_references as mr
    import render_yard as ry
    ry.use_throwaway_database()
    rows = mr.rows_by_name()
    scenes = {}

    def add(name, sci, month, quality, by_rule=False):
        scene = mr.scene_for(rows[sci], len(scenes), month, by_rule=by_rule)
        scene["quality"] = quality
        scenes[name] = scene
        return scene

    for sci, months in MADE.items():
        for month in months:
            for quality in (2, 1) if sci in AT_BOTH else (2,):
                add(f"{sci}|{month}|{quality}", sci, month, quality)
    for sci, month in BARE_OF_PARTS.items():
        add(f"{sci}|{month}|none", sci, month, 2)
    for sci, ways in BY_RULE.items():
        for month, _part in ways:
            add(f"{sci}|{month}|rule", sci, month, 2, by_rule=True)
    def made_up(what, name, month, quality):
        name_of, body = MADE_UP[what]
        scene = add(name, body, month, quality)
        for plant in scene["plants"]:
            if plant["species"] == _key(body):
                plant["species"] = _key(name_of)
        return scene

    models = {_key(MADE_UP["kinds"][0]): {"like": LIKE, "kinds": ["a", "b"], "stage": "flower"},
              _key(MADE_UP["lying"][0]): {"like": LIKE, "stage": "held", "sit": LYING}}
    made_up("lying", "lying", 1, 2)
    # Six of one shrub in a row, six metres apart; the same scene again after another, for a rebuild.
    for name, month in (("kinds|a", 6), ("kinds|between", 8), ("kinds|b", 6)):
        scene = made_up("kinds", name, month, 1)
        one = scene["plants"][0]
        scene["plants"] = [dict(one, x=x) for x in KINDS_AT]
        scene["bounds"] = {"min_x": -20.0, "max_x": 20.0, "min_y": -6.0, "max_y": 6.0}
    return scenes, models, {what: _key(name) for what, (name, _body) in MADE_UP.items()}


@slow("the real viewer in headless Chromium, a made shrub through its year")
class ThePartsInTheRealViewer(unittest.TestCase):
    got = None

    @classmethod
    def setUpClass(cls):
        import render_yard
        from tests.test_scene3d_render import fail_on_viewer_errors
        scenes, models, cls.on = _scenes()
        job = {"scenes": scenes, "models": models}
        try:
            server = render_yard.Server({"/__yard/job.json": job})
        except OSError as exc:
            raise unittest.SkipTest(f"cannot bind a local port: {exc}")
        try:
            dom = render_yard.run_probe(server.url("part_probe.html?job=/__yard/job.json"),
                                        budget_ms=40000 + 5000 * len(scenes), timeout=900)
        except (OSError, RuntimeError, Exception) as exc:    # noqa: BLE001
            server.stop()
            raise unittest.SkipTest(f"Chromium would not run headlessly: {exc}")
        server.stop()
        fail_on_viewer_errors(dom)
        match = re.search(r"<title>MEASURED (\{.*\})</title>", dom, re.S)
        if not match:
            raise unittest.SkipTest("the probe never reported: no WebGL in this environment")
        cls.all = json.loads(_html.unescape(match.group(1)))
        cls.got = cls.all["scenes"]

    def _made(self, made_up=True):
        """The scenes in which a model's parts stand: the made plants' months
        and, with ``made_up``, the made-up model's along bare twigs."""
        for name, row in self.got.items():
            sci, _, rest = name.partition("|")
            if sci in MADE and not rest.endswith(("|rule", "|none")):
                yield name, row
            elif made_up and name == "lying":
                yield name, row

    def test_a_made_plant_is_drawn_by_its_model_and_by_no_general_layer(self):
        for name, row in self._made(made_up=False):
            with self.subTest(name):
                drawn = row["drawn"]
                self.assertGreater(drawn.get("part_picture", 0), 0)
                self.assertLessEqual(drawn["part_picture"], self.all["caps"]["most"])
                for general in ("bloom_card", "fruit_card", "fruit_points", "bloom_near", "floret"):
                    self.assertNotIn(general, drawn)
                self.assertNotIn("picture_without_a_name", drawn, "a click on a picture finds its plant")

    def test_by_rule_the_same_plant_is_the_general_layers(self):
        for sci, ways in BY_RULE.items():
            for month, part in ways:
                drawn = self.got[f"{sci}|{month}|rule"]["drawn"]
                with self.subTest(f"{sci} {month}"):
                    self.assertGreater(drawn.get(part, 0), 0)
                    self.assertNotIn("part_picture", drawn)
                    self.assertNotIn("part_near", drawn)
                    self.assertEqual(self.got[f"{sci}|{month}|rule"]["seats"]["parts"], 0)

    def test_in_a_month_it_carries_none_nothing_stands_in(self):
        for sci, month in BARE_OF_PARTS.items():
            with self.subTest(sci):
                self.assertIn(sci, MADE)
                self.assertEqual(self.got[f"{sci}|{month}|none"]["drawn"], {})

    def test_every_part_sits_on_a_twig_of_its_body(self):
        for name, row in self._made():
            seats = row["seats"]
            with self.subTest(name):
                self.assertGreater(seats["parts"], 0)
                self.assertLess(seats["off"], 1e-4, "a foot off its twig, in metres")
                self.assertLess(seats["turned"], 2e-3, "an axis off its twig, or off plumb where it hangs, in radians")

    def test_a_part_may_lie_back_along_a_bare_twig_and_end_where_it_ends(self):
        """The willows' half of the design, held before any willow is made: a
        part told `back: 1` lies along its twig with its far end at the twig's
        end (and where the twig is shorter than the part, starts where the twig
        starts)."""
        row = self.got["lying"]
        seats = row["seats"]
        self.assertTrue(seats["bare"], "the scene is of a shrub out of leaf")
        self.assertEqual(seats["hang"], 0)
        self.assertAlmostEqual(seats["back"][1], 1, places=4, msg="none lies wholly along its twig")
        self.assertGreater(seats["back"][0], 0)

    def test_a_part_is_its_true_size_near_and_far(self):
        """As its plant's leaves are, which since V4.64 are life size on every
        crown a part is made for; and a picture is one size at every distance
        (before then a bare plant's grew, so that its buds were seen)."""
        for name, row in self._made():
            seats = row["seats"]
            near, far = row["grown"]
            with self.subTest(name):
                self.assertAlmostEqual(seats["gain"], 1, delta=0.05)
                self.assertGreaterEqual(seats["size"][0], seats["scale"] * 0.85)
                self.assertLessEqual(seats["size"][1], seats["scale"] * 1.15)
                self.assertGreater(near, 0)
                self.assertAlmostEqual(far / near, 1, delta=0.07)

    def test_in_leaf_each_near_part_brings_the_twig_it_stands_on(self):
        """A card of leaves draws in to its foot while the eye is in its plane,
        and its twig with it: a string of flowers hung in the air a hand's
        breadth clear of a currant (V4.72). So each part near the eye brings
        its own twig, from where that card leaves the wood to its own foot. On
        bare twigs, which are wood already, it brings none."""
        leafy = {"Ribes hudsonianum|5|2", "Ribes triste|7|2", "Ribes oxyacanthoides|7|2", "Prunus virginiana|5|2", "Amelanchier alnifolia|8|2"}
        bare = {"Salix discolor|1|2", "Betula papyrifera|1|2", "Populus tremuloides|4|2"}
        for name in leafy | bare:
            row = self.got[name]["near"]
            with self.subTest(name):
                self.assertGreater(row["shown"], 0)
                self.assertEqual(row["twigs"]["twigs"], min(row["shown"], 600) if name in leafy else 0)
                self.assertLess(row["twigs"]["off_part"], 1e-3, "from the end of its twig to the part, in metres")
                self.assertLess(row["twigs"]["off_wood"], 1e-3, "from the foot of its twig to where the card starts, in metres")

    def test_near_the_eye_they_are_themselves_within_the_cap(self):
        for name, row in self._made():
            near = row["near"]
            now = near["now"]
            with self.subTest(name):
                self.assertGreater(now["full"], 0, "the nearest in full")
                self.assertTrue(now["light"] or now["full"] == now["parts"],
                                "one further off in the lighter build; a low shrub is near all over, and all of it in full")
                self.assertLessEqual(now["triangles"], near["cap"])
                self.assertEqual(near["shown"], now["full"] + now["light"])
                self.assertEqual(near["gone"], near["shown"], "a part itself still shows its picture, or the reverse")
                self.assertEqual(near["moved"], 0, "a part stands at its picture's own matrix")
                self.assertEqual(near["bad"], 0)
                self.assertEqual(near["named"], 0)

    def test_from_twelve_metres_every_part_is_its_picture(self):
        for name, row in self._made():
            far = row["far"]
            with self.subTest(name):
                self.assertEqual(far["now"]["full"] + far["now"]["light"], 0)
                self.assertEqual(far["shown"], 0)
                self.assertEqual(far["gone"], 0, "a picture left collapsed with no part in its place")

    def test_a_picture_was_drawn(self):
        for name, row in self._made():
            with self.subTest(name):
                self.assertGreater(row["picture"], 1000)

    def test_every_sheet_of_pictures_holds_a_part(self):
        sheets = {}
        for row in self.got.values():
            for sheet in row["sheets"]:
                sheets[sheet["key"]] = sheet
        self.assertGreaterEqual(len(sheets), len(MADE) * 3)
        for key, sheet in sheets.items():
            with self.subTest(key):
                self.assertGreater(sheet["cover"], 0.01, "all clear: a part that vanishes at a distance")
                self.assertLess(sheet["cover"], 0.75, "all covered: a part drawn as a square")
        self.assertEqual(len({sheet["soft"] for sheet in sheets.values()}), 1)
        # So many megabytes are kept beside the scene's own (one plant here: a
        # part's variants). Every model's year together is more than that, and
        # that is not a fault. Until V4.88 it was a number of pictures, the
        # scene's own among them, and a park's two months were over it: each
        # was photographed again, plant by plant, in the middle of its build.
        most = 0
        for name, row in self.got.items():
            with self.subTest(name):
                beside = sum(sheet["mb"] for sheet in row["sheets"] if not sheet["stands"])
                self.assertLessEqual(beside, self.all["caps"]["sheets"])
                most = max(most, beside)
        self.assertGreater(most, 0.8 * self.all["caps"]["sheets"], "the year of every model never came near it")

    def test_a_branch_ends_picture_has_its_blossom_on_it(self):
        """A crown's card is the picture of a dozen shoots, and a part stands
        on one of them: with one raceme to a card a saskatoon in May was green
        (V4.64). So the others are photographed with theirs, in the months the
        model says and in no others; and never on a plant drawn by rule, whose
        flowers are the general layers'. Not in the months a model says its
        shoots carry too few: buds asleep, and a rose's hips or a snowberry's
        dark winter knots, which are a few to a shrub and are all of them parts."""
        asleep = {"Salix discolor|1|2", "Salix discolor|1|1", "Populus balsamifera|1|2", "Salix interior|5|2",
                  "Rosa woodsii|8|2", "Rosa acicularis|1|2", "Rosa arkansana|9|2", "Symphoricarpos occidentalis|1|2"}
        # A crown of the shortest branch ends, or of few and large leaves, has one side shoot
        # or two to an end: where a part would reach out of the picture there, it is left off,
        # and one shoot at less than even odds carries what the ends before it were owed (V4.73).
        few = {"Corylus cornuta|4|2": 3, "Corylus cornuta|9|2": 3, "Ledum groenlandicum|6|2": 2, "Ledum groenlandicum|8|2": 2,
               "Ledum groenlandicum|1|2": 1, "Vaccinium myrtilloides|5|2": 2, "Vaccinium myrtilloides|8|2": 1}
        for name, row in self.got.items():
            sci = name.split("|")[0]
            if sci not in MADE:
                continue
            with self.subTest(name):
                looks = row["worn"]
                self.assertEqual(len(looks), 1, "one species, one picture")
                if name.endswith(("|rule", "|none")) or name in asleep:
                    self.assertEqual(looks[0]["worn"], 0)
                else:
                    self.assertGreaterEqual(looks[0]["worn"], few.get(name, 4), "one to each of the four branch ends at the least")

    def test_two_kinds_of_plant_are_two_pictures(self):
        """A male and a female standing in one bed share a body and not a picture."""
        looks = self.got["kinds|a"]["worn"]
        self.assertEqual(len(looks), 2)
        self.assertEqual(sum(l["plants"] for l in looks), len(KINDS_AT))
        for look in looks:
            self.assertGreaterEqual(look["worn"], 4)

    def test_a_stage_both_kinds_share_is_pictured_once(self):
        """Asleep and in bud a male pussy willow's twig is a female's: the
        part says so (`alike`), and its sheets then carry no kind. In flower
        they are two things, and each sheet names the plant's kind."""
        seen = {"bud": set(), "flower": set()}
        for row in self.got.values():
            for sheet in row["sheets"]:
                parts = sheet["key"].split("|")
                if parts[0].startswith("salix discolor/catkins") and parts[1] in seen:
                    seen[parts[1]].add(parts[0])
        self.assertEqual(seen["bud"], {"salix discolor/catkins"})
        self.assertEqual(seen["flower"], {"salix discolor/catkins/female"})
        # And its kin's (every plant here stands at the origin, where it is a female). A
        # buffaloberry opens half its flowers on the bare twig, and a male's show their stamens.
        kin, two = set(), set(run_node(_all_code() + "console.log(JSON.stringify(Object.keys(WOODY_MODELS).filter((k) => WOODY_MODELS[k].kinds)));"))
        apart = {"shepherdia canadensis": ("rest",)}
        for row in self.got.values():
            for sheet in row["sheets"]:
                kit, stage = sheet["key"].split("|")[:2]
                species, _part, *kind = kit.split("/")
                if species in two:
                    kin.add(species)
                    with self.subTest(sheet["key"]):
                        self.assertEqual(kind, [] if stage in apart.get(species, ("rest", "bud")) else ["female"])
        self.assertEqual(kin, two & {_key(sci) for sci in MADE})

    def test_a_part_rides_the_wind_with_the_leaves_it_sits_among(self):
        """A speck on the crown where a part sits, one drawn by the pictures'
        material and one by the parts' own, each alone on the screen at two
        moments of a strong wind: all three move alike."""
        for name, row in self._made():
            wind = row["wind"]
            with self.subTest(name):
                for kind in ("leaf", "picture", "part"):
                    self.assertIsNotNone(wind[kind], f"the {kind}'s speck was not seen")
                leaf = wind["leaf"]
                self.assertGreater((leaf[0] ** 2 + leaf[1] ** 2) ** 0.5, 3, "the crown did not move: nothing was tested")
                for kind in ("picture", "part"):
                    off = ((wind[kind][0] - leaf[0]) ** 2 + (wind[kind][1] - leaf[1]) ** 2) ** 0.5
                    self.assertLess(off, 1.5, f"the {kind} moved {off:.2f} px apart from its leaves")

    def test_the_layers_year_is_the_fruit_layers(self):
        for name, row in self.got.items():
            with self.subTest(name):
                self.assertEqual(row["year"], [True] * 12, "woodyYear's held and fruitInSeason's disagree in a month")

    def test_the_bodies_say_where_every_twig_is(self):
        """A shrub's and a tree's: as many sites as leaf cards, each end a
        card's end, each with a twig of some length, and how much larger than
        life the leaves are drawn beside them."""
        seen = 0
        for name, row in self.got.items():
            for body in row["sites"]:
                seen += 1
                with self.subTest(f"{name} {body['name']} leaves={body['leaves']}"):
                    self.assertGreater(body["sites"], 20)
                    self.assertEqual(body["short"], 0)
                    self.assertGreaterEqual(body["gain"], 1)
                    self.assertGreater(body["sites"], body["ends"], "the general layers' ends are a third of them")
                    if body["leaves"]:
                        self.assertEqual(body["sites"], body["cards"])
                        self.assertEqual(body["astray"], 0)
        self.assertGreaterEqual(seen, 2 * len(self.got) - 3, "a tree out of leaf notes its wood alone")
        tree = {body["leaves"] for body in self.got[f"{TREE}|{MADE[TREE][-1]}|2"]["sites"]}
        self.assertEqual(tree, {True, False}, "a tree's crown and its wood both say")

    def test_a_plant_is_one_kind_by_where_it_stands_and_stays_it(self):
        """Six plants of a made-up model with two kinds, six metres apart: both
        kinds are there, each plant's parts are all of its own, a second build
        gives each plant the kind it had, and it is the kind the pure function
        says for that place."""
        first, again = self.got["kinds|a"]["seats"]["plants"], self.got["kinds|b"]["seats"]["plants"]
        self.assertEqual(len(first), len(KINDS_AT))
        self.assertEqual([p["x"] for p in first], list(KINDS_AT))
        for plant in first:
            with self.subTest(plant["x"]):
                self.assertEqual(len(plant["kinds"]), 1, "one plant, one kind")
                self.assertEqual(plant["kinds"][0], plant["is"])
                self.assertEqual(plant["is"], "a" if plant["at"] < 0.5 else "b")
        self.assertEqual({p["kinds"][0] for p in first}, {"a", "b"}, "both kinds among six")
        self.assertEqual([(p["x"], p["kinds"]) for p in first], [(p["x"], p["kinds"]) for p in again])
        if node_places := _places(KINDS_AT):
            self.assertEqual([round(p["at"], 9) for p in first], [round(h, 9) for h in node_places])
        # Each kind has its own pictures, and its parts' stage and build were told which.
        kinds = {k["key"].split("|")[0].split("/")[2] for k in self.got["kinds|a"]["seats"]["kinds"]}
        self.assertEqual(kinds, {"a", "b"})
        told = self.all["told"][self.on["kinds"]]
        self.assertEqual(set(told["stage"]), {"a", "b"})
        self.assertEqual(set(told["build"]), {"a", "b"})
        # A model with no kinds is told '' and nothing else.
        self.assertEqual(set(self.all["told"][self.on["lying"]]["build"]), {""})


def _places(xs):
    """woodyPlace for plants at (x, 0), under Node; None where there is none."""
    from tests._support import node
    if node() is None:
        return None
    return run_node(_layer() + "console.log(JSON.stringify(%s.map((x) => woodyPlace({ x: x, y: 0 }))));" % json.dumps(list(xs)))


if __name__ == "__main__":
    unittest.main()

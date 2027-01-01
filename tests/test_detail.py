"""A change of Detail is made beside the picture that stands (V4.90, F398;
html/scene3d/28l-detail.js).

The owner, 24 December 2026: *"Next focus on improving the speed at which 3d
scene loads and also speed at which scene changes … I do not want to drop
quality"*. Another Detail used to build the whole yard again inside the click,
nine seconds of a still picture in the example park. What could go wrong with
two Details beside each other, and is held here:

  * **a mixture**: a plant of one in the other's leaves, or a frame of the one
    that stands drawn by the other's rules;
  * **another picture** than the one that is built at once;
  * **too much of it**: the one before shown on the way to the one that is
    wanted, or built twice, or by somebody who changed it back;
  * **something left behind**: the bodies of a Detail that nobody looks at any
    more, in the page and on the graphics card.
"""

from __future__ import annotations

import re
import unittest

from tests._support import slow
from tests.test_quick_scene import _BUILT, _PAGE, _js, live_yard


class WhatEachIsKeptUnder(unittest.TestCase):
    """What is made for one Detail is not to be found by the other."""

    def test_a_body_is_kept_under_its_detail_last(self):
        """04-quality.js ``bodiesHeld`` finds a Detail's bodies by the end of
        their names."""
        for name, key in (("03d-woody.js", "const shrubArchKey = "), ("03e-crowns.js", "const crownArchKey = "),
                          ("03f-tufts.js", "const key = tuftKeyFor(p)"), ("04-quality.js", "const key = cls + '_'"),
                          ("04-quality.js", "const key = formName + '_'")):
            with self.subTest(key):
                code = _js(name)
                line = code[code.index(key):code.index("\n", code.index(key))]
                self.assertRegex(line, r"q' \+ QUALITY;$")

    def test_a_threads_job_says_which_detail_it_is_for(self):
        """One asked for in another Detail while it is out is another job, or it
        would be waited for until the page gave it up."""
        code = _js("28gc-aheadwoody.js")
        line = next(l for l in code.split("\n") if "first: 3.5" in l and "key: name" in l)
        self.assertIn("'|q' + QUALITY", line)


_DETAIL = _BUILT + """
const out = {}, gl = renderer.getContext(), told = { shown: 0 };
_bridge = { sceneShown: () => { told.shown++; }, sceneForeseen: () => {} };
const all = {}; for (const name of ['july', 'august', 'january']) { all[name] = await get(name); all[name].of = 1; }
AHEAD.still = 1e9;                       // (nobody rests: nothing is looked ahead at)
const line = () => document.getElementById('hud').textContent, says = () => (line().match(/drawing it in \\w+ detail…/) || [''])[0];
const rest = () => !permaQuick().waiting && !programsWanted(), ready = (q, month, what) => until(() => DETAIL.now === q && lastSceneObj && lastSceneObj.month === month && rest(), what);

// 0. Nothing stands: it is the Detail from the start.
permaOfferQuality(2); out.empty = [QUALITY, DETAIL.wanted]; permaOfferQuality(1); out.empty.push(QUALITY);
permaOfferScene(all.july); await ready(1, 7, 'July');
permaShowView('street');

// Every frame drawn while one is on its way: what stood, in what, and what the line said.
let frames = null, took = []; const drawn = renderer.render;
renderer.render = function (s, c) {
  if (frames && s === scene && !renderer.getRenderTarget()) frames.push([designGroup.id, QUALITY, STYLISED, says()]);
  return drawn.call(this, s, c);
};
const take = standTake; standTake = (sc) => { const r = take(sc); took.push([sc.month, DETAIL.now, r]); return r; };
let builds = 0; const run = sceneSteps; sceneSteps = function* () { builds++; yield* run.apply(this, arguments); };
// What stands is what stood, before a step of the other and after it; and what it shares with all of its Detail.
const same = [], step = standStep, plan = _ahAs, has = () => { const s = _stHas(); return { all: [...s.own, ...s.told, MATS, ARCH, STYLISED], looks: new Map(s.looks.map(([m, ...rgb]) => [m, rgb.join()])) }; };
const kept = (fn) => function () {
  const was = has(), r = fn.apply(this, arguments), is = has(), i = was.all.findIndex((v, i) => !Object.is(v, is.all[i]));
  same.push(i < 0 ? [...was.looks].every(([m, rgb]) => is.looks.get(m) === rgb) || 'a colour' : i); return r;
};
standStep = kept(step); _ahAs = kept(plan);
// The bodies that were not there when it was put together, so that the page had to grow them itself.
let grown = 0;
for (const all of [TREE_CACHE, SHRUB_CACHE]) { const put = all.set; all.set = function () { if (_stUnder) grown++; return put.apply(this, arguments); }; }

const views = () => {
  const px = new Uint8Array(4 * gl.drawingBufferWidth * gl.drawingBufferHeight), got = [], t = lastSceneObj.plants.find((p) => p.common_name === 'Creeping Juniper');
  landLight(); windUniforms.uTime.value = 1.25; HAND_CLOCK.value = 1e5;
  const shot = () => { controls.update(); camera.updateMatrixWorld(); handNearNow(); woodyPartsNow(); bladesNow(); HAND_CLOCK.value = 1e5; drawn.call(renderer, scene, camera);
    gl.readPixels(0, 0, gl.drawingBufferWidth, gl.drawingBufferHeight, gl.RGBA, gl.UNSIGNED_BYTE, px); got.push(px.slice()); };
  for (const v of ['above', 'street']) { permaShowView(v); shot(); }
  controls.target.set(t.x, 0.2, -t.y); camera.position.set(t.x + 0.9, 1, -t.y + 0.9); shot();
  permaShowView('street'); controls.update(); camera.updateMatrixWorld();
  return got;
};
const other = (a, b) => a.map((px, k) => { let n = 0; for (let i = 0; i < px.length; i++) if (px[i] !== b[k][i]) n++; return n; });
// What stands beside the same scene built at once in the same Detail, every body made again by the page.
const beside = () => {
  const was = built(), looks = views();
  bodiesForget(); window.permaSetScene(Object.assign({}, lastSceneObj));
  const now = built();
  return { meshes: was.length, other: was.filter((m, i) => m !== now[i]).length + Math.abs(was.length - now.length), pixels: other(looks, views()) };
};
const settled = () => until(() => !_stGoing.length && _kpAll.every((k) => k.mb != null) && DETAIL.made.size <= 1 + new Set(_kpAll.map(_stDetail)).size, 'what stood settled');

// 1. Each beside another, and beside the same built at once.
out.there = {};
for (const q of [2, 0, 1]) {
  keptForget(); await settled();
  const from = QUALITY, stood = designGroup.id, shown = told.shown, wore = MATS;
  frames = []; took = []; same.length = 0; grown = 0;
  permaOfferQuality(q);
  const now = [QUALITY, designGroup.id === stood, says()];
  await ready(q, 7, 'another Detail'); await until(() => told.shown > shown, 'the word that it is there');
  const saw = frames; frames = null;
  const row = out.there[from + ' to ' + q] = { now, saw: saw.filter((f) => f[0] === stood).length, of: [...new Set(saw.map((f) => f[0] === stood ? JSON.stringify(f.slice(1)) : 'the other'))],
    kept: [...new Set(same)], steps: same.length, took: took.slice(), after: says(), shown: told.shown - shown, change: permaQuick().change, grown, mats: MATS === wore,
    months: _kpAll.map((st) => [st.sc.month, _stDetail(st)]) };
  // 2. Back is a swap, and there again.
  builds = 0; permaOfferQuality(from); await ready(from, 7, 'back'); permaOfferQuality(q); await ready(q, 7, 'and there again');
  row.again = builds;
  Object.assign(row, beside());
}

// 3. A month asked for while it is on its way is made in it, and the one that stands is not shown in it first.
await settled(); keptForget(); took = [];
permaOfferQuality(2); permaOfferScene(Object.assign({}, all.august)); await ready(2, 8, 'August');
out.meanwhile = { took: took.slice(), months: _kpAll.map((st) => [st.sc.month, _stDetail(st)]) };
// One that is nearly there is shown as it is, and then in the other.
const usual = Object.assign({}, STANDS), slowly = () => Object.assign(STANDS, { hurry: 0.01, lively: 0.01, most: 0.01 }), half = (what) => until(() => _stNow && _stNow.steps && _stNow.spent > 0, what);
took = []; slowly();
permaOfferScene(Object.assign({}, all.january)); await half('January begun');
permaOfferQuality(1); Object.assign(STANDS, usual); await ready(1, 1, 'January');
out.nearly = took.slice();

// 4. A change of mind: two in a row, and back again before anything was there.
took = []; keptForget(); slowly();
permaOfferQuality(2); await half('January in the other');
permaOfferQuality(0); out.mind = { making: !!_qkMaking }; Object.assign(STANDS, usual); await ready(0, 1, 'January, the third way');
await until(() => !_qkWatch, 'that it was seen');       // (or the word of it comes while the next is on its way: V4.92's run on GitHub)
out.mind.took = took; took = []; keptForget(); slowly();
const stood = designGroup.id, shown = told.shown; builds = 0;
permaOfferQuality(2); await half('January in the other again'); const animals = []; const setWild = rebuildWildlife; rebuildWildlife = function () { animals.push(1); return setWild.apply(this, arguments); };
permaSetWildlife([], null); const waited = animals.length;
permaOfferQuality(0);
out.mind.back = { stands: designGroup.id === stood, in: QUALITY, took: took.length, waits: permaQuick().waiting, making: !!_stNow, says: says(), shown: told.shown - shown, animals: [waited, animals.length] };
rebuildWildlife = setWild; Object.assign(STANDS, usual);

// 5. What nobody looks at is let go: of the page, and of the card.
permaOfferQuality(1); await ready(1, 1, 'as it was'); keptForget(); await settled();
// (Without the canvases plants are photographed on, which the page puts away when it has rested: V5.13.)
const count = () => { handPhotoRest(); return [renderer.info.memory.geometries, renderer.info.memory.textures]; }, bodies = () => [0, 1, 2].map((q) => bodiesHeld(q).length);
const mb = KEPT.mb; KEPT.mb = 0;         // (there is room for no other month)
out.card = []; out.bodies = [];
for (let i = 0; i < 3; i++) for (const q of [2, 1]) {
  permaOfferQuality(q); await ready(q, 1, 'the ' + i + 'th'); await settled(); drawn.call(renderer, scene, camera);
  if (q === 1) { out.card.push(count()); out.bodies.push([bodies(), [...DETAIL.made]]); }
}
KEPT.mb = mb;
out.names = [TREE_CACHE, SHRUB_CACHE, HERB_CACHE, TUFT_CACHE].map((all) => [...all.keys()].filter((k) => !/q[012]$/.test(k)).length);

// 6. A picture is of what was asked for last, whatever is under way.
permaOfferQuality(2); permaSnapshot(64); out.picture = [QUALITY, permaQuick().waiting];
renderer.render = drawn; standTake = take; sceneSteps = run; standStep = step; _ahAs = plan;
return out;
"""


@slow("the viewer opened by the clock on the wall, and a yard drawn in each Detail a few times over in software")
class BesideThePictureThatStands(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        ry, routes = live_yard((("july", 7, 15), ("august", 8, 15), ("january", 1, 15)))
        routes["/__yard/detail.js"] = _DETAIL.encode()
        routes["/__detail.html"] = (_PAGE % ("?threads=1&memory=15.7", "detail")).encode()
        srv = ry.Server(routes)
        try:
            cls.said = ry.run_live(srv, "__detail.html")
        finally:
            srv.stop()
        cls.got = cls.said.get("out") or {}

    def setUp(self):
        self.assertEqual((self.said.get("wrong"), self.said.get("errors")), (None, []))

    def test_with_nothing_standing_it_is_at_once(self):
        self.assertEqual(self.got["empty"], [2, 2, 1])

    def test_what_stands_goes_on_as_it_is(self):
        """Drawn in the Detail it was made in, and the line above says what is on
        its way; until the other is there whole."""
        for what, row in self.got["there"].items():
            with self.subTest(what):
                was, to = int(what[0]), int(what[-1])
                words = f"drawing it in {'more' if to > was else 'less'} detail…"
                self.assertEqual(row["now"], [was, True, words], "the click itself changes nothing")
                self.assertGreater(row["saw"], 1)
                self.assertEqual([o for o in row["of"] if o != "the other"], [f'[{was},{str(was == 0).lower()},"{words}"]'], "a frame of it was drawn by the other's rules")
                self.assertGreater(row["steps"], 8)
                self.assertEqual(row["kept"], [True], "something of the standing yard was left the other's")
                self.assertEqual(row["took"], [[7, to, True]], "put together beside it, and shown once")
                self.assertEqual((row["after"], row["shown"], row["change"]), ("", 1, "detail"))
                self.assertEqual(row["mats"], bool(was) == bool(to), "Stylised has materials of its own")
                if to:
                    self.assertEqual(row["grown"], 0, "its bodies are made by the threads, before it is put together")

    def test_it_is_the_picture_that_is_built_at_once(self):
        """Mesh for mesh and dot for dot, with every body made again by the page."""
        for what, row in self.got["there"].items():
            with self.subTest(what):
                self.assertGreater(row["meshes"], 40)
                self.assertEqual(row["other"], 0)
                self.assertEqual(row["pixels"], [0, 0, 0])

    def test_back_again_is_a_swap(self):
        """So that somebody can look at the one and the other."""
        for what, row in self.got["there"].items():
            with self.subTest(what):
                self.assertEqual(row["months"], [[7, int(what[0])]])
                self.assertEqual(row["again"], 0, "no builder is run, back or there again")

    def test_a_month_asked_for_meanwhile(self):
        self.assertEqual(self.got["meanwhile"]["took"], [[8, 2, True]], "it is made in the Detail that is wanted, and July is not shown in it first")
        self.assertEqual(self.got["meanwhile"]["months"], [], "nor is July kept in the other")
        self.assertEqual(self.got["nearly"], [[1, 2, True], [1, 1, True]], "one that is half made is shown, and then in the other Detail")

    def test_a_change_of_mind(self):
        mind = self.got["mind"]
        self.assertFalse(mind["making"], "the first is not made to its end")
        self.assertEqual(mind["took"], [[1, 0, True]], "nor shown")
        back = mind["back"]
        self.assertEqual((back["stands"], back["in"], back["took"], back["waits"], back["making"]), (True, 0, 0, False, False),
                         "back before the other was there: nothing is made")
        self.assertEqual((back["says"], back["shown"]), ("", 1), "and the window is told that it stands")
        self.assertEqual(back["animals"], [0, 1], "the animals that came meanwhile are its own")

    def test_nothing_is_left_of_the_other(self):
        for held, made in self.got["bodies"]:
            self.assertEqual((held[0], held[2], made), (0, 0, [1]))
            self.assertGreater(held[1], 0)
        self.assertEqual(self.got["names"], [0, 0, 0, 0], "a body whose Detail its name does not say")
        geometries, textures = zip(*self.got["card"])
        self.assertEqual(len(set(geometries)), 1, geometries)
        self.assertEqual(len(set(textures[1:])), 1, textures)

    def test_a_picture_is_of_what_was_asked_for(self):
        self.assertEqual(self.got["picture"], [2, False])


class TheWindowsSide(unittest.TestCase):

    def test_the_page_is_asked_and_not_told(self):
        from src.map3d_js import set_quality
        self.assertEqual(set_quality(2), "window.permaOfferQuality && window.permaOfferQuality(2);")

    def test_the_ladder_asks_too(self):
        """28-adapt.js lowers it to keep moving: a rebuild inside a frame would
        be the longest stop of all. And it says that it is itself who asks: what
        somebody chooses in spite of it is kept to (V5.33)."""
        code = _js("28-adapt.js")
        self.assertTrue(re.search(r"window\.permaOfferQuality \|\| window\.permaSetQuality\)\(q, true\)", code))
        self.assertIn("if (stands && !itself", _js("28l-detail.js"))


if __name__ == "__main__":
    unittest.main()

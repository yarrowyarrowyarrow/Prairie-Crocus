"""The months a slider left are kept as they stood, and the next ones are put
together while nobody asks (V4.88, F397; html/scene3d/28k-kept.js).

The owner, 24 December 2026: "the sliders are not smooth whatsoever". To go back
to a month, or on to its neighbour, is a swap between two frames. What could go
wrong with that, and is held here:

  * **another picture**: a month that comes back is the one that would be built
    now, mesh for mesh and dot for dot, with what was near the eye chosen again
    and what somebody brushed by upright;
  * **too much kept**: each cache keeps so many megabytes, by the machine's
    memory. Months lose a picture that it lets go of, and stay (V4.95,
    28o-late.js); with a body or a light plant they go too;
  * **something left behind**: on the graphics card, or of another state of the
    design, another detail, other bodies, a card that was taken away.
"""

from __future__ import annotations

import re
import unittest

from tests._support import run_node, skip_without_node, slow
from tests.test_quick_scene import _BUILT, _PAGE, _js, live_yard


def _part(name: str, *starts: str) -> str:
    """Whole top-level statements of a chunk, each from its first words to the
    line that closes it."""
    code, out = _js(name), []
    for start in starts:
        at = code.index("\n" + start) + 1
        line = re.split(r"\s{2,}//", code[at:code.index("\n", at)])[0].rstrip()
        if line.endswith((";", "}")) and line.count("{") == line.count("}"):
            out.append(line)
        else:
            out.append(code[at:re.compile(r"\n[}\]];?", re.M).search(code, at).end()])
    return "\n".join(out)


class HowMuchIsKept(unittest.TestCase):

    @skip_without_node
    def test_by_the_machines_memory(self):
        """What it says of itself in the page's address (src/machine_memory.py),
        or else what the browser guesses; and less when a card gave out."""
        got = run_node(_part("28g-ahead.js", "const AHEAD_KEEPS = [", "function aheadMayKeep(", "function aheadMemory(") + """
const may = (gb, lost) => aheadMayKeep(gb, lost);
const says = (search, guess) => { globalThis.location = { search }; Object.defineProperty(globalThis, 'navigator', { value: { deviceMemory: guess }, configurable: true }); return aheadMemory(); };
console.log(JSON.stringify({ all: [64, 31.3, 15.7, 7.9, 3.8, 1.9, 0].map((gb) => may(gb)), lost: [1, 2, 9].map((n) => may(15.7, n)),
  memory: [says('?threads=1&memory=15.7', 8), says('?threads=1', 8), says('', undefined), says('?memory=x', 2)] }));""")
        every = got["all"]
        self.assertEqual(every[0], every[1])
        for more, less in zip(every[1:], every[2:-1]):
            self.assertTrue(all(more[k] > less[k] for k in more), (more, less))
        self.assertEqual(every[-1], every[-2])
        self.assertEqual(every[-1]["months"], 0, "with next to no memory no month is kept")
        self.assertGreaterEqual(every[2]["sheets"], 940, "sixteen gigabytes hold a small yard's whole year")
        self.assertLessEqual(every[4]["sheets"], 160)
        self.assertEqual(got["lost"], [every[3], every[4], every[5]])
        self.assertEqual(got["memory"], [15.7, 8, 4, 2])

    @skip_without_node
    def test_how_near_one_month_is_to_another(self):
        got = run_node("const " + _part("28k-kept.js", "function _kpFar(").replace("function _kpFar", "_kpFar = function") + """;
const at = (year, month) => ({ year, month }), far = (a, b) => _kpFar(at(...a), at(...b));
console.log(JSON.stringify([far([5, 7], [5, 8]), far([5, 12], [5, 1]), far([5, 1], [5, 7]), far([5, 7], [7, 7]), far([5, 7], [4, 7]), far([5, 7], [20, 7]), far([7, 7], [5, 9])]));""")
        self.assertEqual(got[:3], [1, 1, 6], "December is next to January")
        self.assertTrue(1 < got[3] < 2 and 1 < got[4] < 2, "the years either side are nearly as near as the months")
        self.assertGreater(got[5], 2)
        self.assertGreater(got[6], got[3] + 1.5)

    @skip_without_node
    def test_what_is_wanted_as_much_is_not_let_go_for_another(self):
        """While one month is made ready, the pictures of a nearer one stay; and
        whoever is let go takes the months that wear it with it."""
        got = run_node(_part("15id-handgeo.js", "const HAND_ASKS = ", "function handStands(", "function handSoon(", "const HAND_NIGH", "function handOldest(",
                             "function handGoing(") + """
let told = 0; globalThis.keptWithout = (go) => { told += go.length; };
HAND_ASKS.build = 4;
let used = 0; const c = (key, soon) => ({ key, mb: 40, used: ++used, soon });
const all = [c('stands'), c('next', 4.5), c('back', 4.4), c('as far', 4.25), c('farther', 4.2), c('nobody', 3.9)];
HAND_ASKS.by.add(all[0]);
const go = (keep, dear) => handGoing(all, keep, dear).map((x) => x.key).sort();
console.log(JSON.stringify([go(0), go(0, 0.25), go(130, 0.25), go(1000), told]));""")
        self.assertEqual(got[0], ["as far", "back", "farther", "next", "nobody"], "over the budget all but what stands may go")
        self.assertEqual(got[1], ["farther", "nobody"], "nothing that is wanted as much as what is being made")
        self.assertEqual(got[2:4], [["farther", "nobody"], []])
        self.assertEqual(got[4], 9)


#: The viewer as the app opens it, with the window's word for which month is which (``all``), and what may be asked of it.
LIVE = _BUILT + """
const out = {}, gl = renderer.getContext(), told = [];
_bridge = { sceneShown: () => {}, sceneForeseen: (room) => told.push(room) };
const all = {}; for (const name of MONTHS) { all[name] = await get(name); all[name].of = 1; }
const there = (sc, what) => until(() => lastSceneObj === sc && !permaQuick().waiting && !programsWanted() && !lateDue(), what);
const kept = () => keptNow().map((k) => [k.year, k.month, k.whole]).sort();
let turns = 0; const each = stepStands; stepStands = function () { turns++; return each.apply(this, arguments); };
// (Of the frames meanwhile two are drawn: each is a sixth of a second in software, and nothing is read off them.)
let resting = 0;
const settled = async () => { const t = turns + 9; resting = 1; await until(() => turns > t && !_stGoing.length && _kpAll.every((k) => k.mb != null), 'what stood settled'); resting = 0; };
// Every builder run, and every frame of the old month drawn between the asking and the having.
let steps = 0; const run = sceneSteps; sceneSteps = function* () { steps++; yield* run.apply(this, arguments); };
const drawn = renderer.render; let frames = 0, wanted = null;
renderer.render = function (s, c) {
  const yard = s === scene && !renderer.getRenderTarget();
  if (yard && resting && resting++ > 2) return undefined;
  if (yard && wanted && lastSceneObj !== wanted) frames++;
  return drawn.call(this, s, c);
};
const go = async (sc, what) => { const s = steps; frames = 0; wanted = sc; permaOfferScene(sc); await there(sc, what); wanted = null; return { steps: steps - s, frames }; };
// A picture of what stands, off the card, from above, from the street, of the whole yard and from among a juniper's shoots.
const views = () => {
  const px = new Uint8Array(4 * gl.drawingBufferWidth * gl.drawingBufferHeight), got = [], t = lastSceneObj.plants.find((p) => p.common_name === 'Creeping Juniper');
  landLight(); windUniforms.uTime.value = 1.25; HAND_CLOCK.value = 1e5;
  const take = () => { controls.update(); camera.updateMatrixWorld(); handNearNow(); woodyPartsNow(); bladesNow(); HAND_CLOCK.value = 1e5; drawn.call(renderer, scene, camera);
    gl.readPixels(0, 0, gl.drawingBufferWidth, gl.drawingBufferHeight, gl.RGBA, gl.UNSIGNED_BYTE, px); got.push(px.slice()); };
  for (const v of ['above', 'street', 'whole']) { permaShowView(v); take(); }
  controls.target.set(t.x, 0.2, -t.y); camera.position.set(t.x + 0.9, 1, -t.y + 0.9); take();
  permaShowView('street'); controls.update(); camera.updateMatrixWorld();
  return got;
};
const other = (a, b) => a.map((px, k) => { let n = 0; for (let i = 0; i < px.length; i++) if (px[i] !== b[k][i]) n++; return n; });
// What stands beside the same scene built at once now.
const beside = async (sc) => {
  const was = built(), looks = views(), light = lit();
  window.permaSetScene(Object.assign({}, sc));
  const now = built();
  return { meshes: was.length, other: was.filter((m, i) => m !== now[i]).length + Math.abs(was.length - now.length), pixels: other(looks, views()), light: light.filter((r, i) => r !== lit()[i]) };
};
"""

_KEPT = LIVE.replace("MONTHS", "['july', 'august', 'august_night', 'october', 'july_7']") + """
permaOfferScene(all.july); await there(all.july, 'July');
permaShowView('street');

// 1. On to August, and back. The eye has been among the plants meanwhile, and somebody has walked through some.
AHEAD.still = 1e9;                       // (nobody rests: nothing is looked ahead at)
out.first = await go(all.august, 'August'); await settled();
out.kept = { months: kept(), mb: keptNow()[0].mb, own: scene.children.includes(designGroup), one: scene.children.filter((o) => o.isGroup && o.children.length > 40).length };
// What July alone is drawn with, and how much the caches think that wanted.
{ const alone = [..._stBy(_kpAll[0])].filter((c) => !HAND_ASKS.by.has(c)); out.kept.alone = alone.length; out.kept.wanted = [...new Set(alone.map((c) => +handSoon(c).toFixed(6)))]; }
const t = all.august.plants.find((p) => p.common_name === 'Creeping Juniper');
controls.target.set(t.x, 0.2, -t.y); camera.position.set(t.x - 0.7, 0.8, -t.y - 0.6); controls.update(); camera.updateMatrixWorld(); handNearNow(); woodyPartsNow(); bladesNow();
const upright = built();
{ const touched = new Set(); for (const e of _brushIndex().plants.slice(0, 9)) { e.moving = true; e.sx.a = 0.4; e.sy.a = -0.2; _applyLean(e, touched); }
  out.leaned = built().filter((m, i) => m !== upright[i]).length; }
out.back = await go(all.july, 'July again');
out.upright = await (async () => { await go(all.august, 'August again'); const now = built(); return upright.filter((m, i) => m !== now[i]).length; })();
await go(all.july, 'July once more');
out.july = await beside(all.july);
// (that was built at once: what stood is not kept twice)
out.august = { row: await go(Object.assign({}, all.august), 'August from the kept') };
Object.assign(out.august, await beside(all.august));

// 2. By night: the same month under another hour's light, taken from the kept.
await go(Object.assign({}, all.july), 'July before the night');
out.night = { row: await go(all.august_night, 'August by night') };
out.night.lit = _simpleBlooms.length > 0 && _simpleBlooms.every((m) => m.material.blending === THREE.AdditiveBlending);
Object.assign(out.night, await beside(all.august_night));

// 3. With nobody asking: October and the seventh year are put together behind the picture, and taken in one frame.
await go(Object.assign({}, all.july), 'July'); await settled(); keptForget(); await settled();
AHEAD.still = 0; told.length = 0;
const stuck = AHEAD.stuck; AHEAD.stuck = 1e9;       // (however long a crowded machine is over one thing: V4.96's run on GitHub was ten seconds over one, and October was given up on)
let looked = steps;
permaForesee(Object.assign({}, all.october)); permaForesee(Object.assign({}, all.july_7));
await until(() => told.length === 2 && !_stNow, 'October and the seventh year put together'); await settled();
out.ahead = { room: told.slice(), kept: keptNow().map((k) => [k.year, k.month, k.want.toFixed(3), k.whole]).sort(), steps: steps - looked, stands: lastSceneObj.month };
permaForesee(Object.assign({}, all.october)); await until(() => told.length === 3, 'October looked at again');
out.ahead.again = steps - looked - 2;
AHEAD.still = 1e9; AHEAD.stuck = stuck;
// The card is over a picture, and what is made ready waits for it, a minute long: no other thing was made meanwhile.
{ const plan = { sc: lastSceneObj, quiet: true, soon: 1, detail: DETAIL.now, geos: [], page: [{ key: 'never', make: () => {}, ready: () => false }], seen: new Map(), steps: null, lots: null, of: [] };
  const waits = (ago) => { const at = performance.now(); plan.moved = 0; _ahFences.push({ sync: gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0), at: at - ago, n: 1 }); aheadStep(plan, 1, true); gl.deleteSync(_ahFences.pop().sync); return plan.moved >= at; };
  await until(() => !_ahFences.length || !_ahPhotoRoom() || !_ahFences.length, 'the card'); _ahFences.length = 0;
  gl.getSyncParameter = () => gl.UNSIGNALED; out.card_is = [waits(20000), waits(70000)]; delete gl.getSyncParameter;
  aheadStep(Object.assign(plan, { moved: 0 }), 1, true); out.card_is.push(plan.moved > 0); }
out.october = { row: await go(all.october, 'October from the kept') };
Object.assign(out.october, await beside(all.october));
out.year = { row: await go(all.july_7, 'the seventh year') };
Object.assign(out.year, await beside(all.july_7));

// 4. The slider goes by one that is half made, and comes back: it is finished when nobody asks, and kept.
await go(Object.assign({}, all.july), 'July'); keptForget(); await settled();
const usual = Object.assign({}, STANDS); Object.assign(STANDS, { hurry: 0.01, lively: 0.01, most: 0.01 });
const july = lastSceneObj;
permaOfferScene(all.october); await until(() => _stNow && _stNow.steps && _stNow.spent > 0, 'October begun');
permaOfferScene(Object.assign({}, july)); await until(() => !permaQuick().waiting, 'July after all');
out.by = { stands: lastSceneObj.month, quiet: !!_stNow && _stNow.quiet, want: _stNow && _stNow.want };
Object.assign(STANDS, usual); AHEAD.still = 0;
await until(() => !_stNow, 'October finished'); AHEAD.still = 1e9; await settled();
out.by.kept = kept();

// (The Flyover's words, sent ahead: up in the first frame that shows their month, and not before it.)
{ const cap = () => document.querySelector('#cine-cap .big').textContent, sees = renderer.render, next = Object.assign({}, all.august); let first = null;
  permaSetCinematic(true); permaCineNext(next.year, next.month, 'August', 'high summer');
  renderer.render = function (s, c) { if (first === null && s === scene && !renderer.getRenderTarget() && lastSceneObj === next) first = cap(); return sees.call(this, s, c); };
  const before = cap(), row = go(next, 'August, in the Flyover'), offered = cap(); await row;
  out.words = [before, offered, first]; renderer.render = sees; permaSetCinematic(false); out.words.push(cap()); }
// (And of a month that has to be built, whose programs are asked for on the way: those words came two frames after it.)
{ const cap = () => document.querySelector('#cine-cap .big').textContent, sees = renderer.render, next = Object.assign({}, all.october); let first = null;
  await settled(); keptForget(); await settled(); permaSetCinematic(true); permaCineNext(next.year, next.month, 'October', 'autumn colour');
  renderer.render = function (s, c) { if (first === null && s === scene && !renderer.getRenderTarget() && lastSceneObj === next) first = cap(); return sees.call(this, s, c); };
  const row = await go(next, 'October, in the Flyover'); out.built_words = [row.steps, first]; renderer.render = sees; permaSetCinematic(false); }

// 5. There and back, many times: the card holds what it held.
const count = () => [renderer.info.memory.geometries, renderer.info.memory.textures];
for (const name of ['august', 'october', 'july']) await go(Object.assign({}, all[name]), name); await settled();
out.card = [];
for (let i = 0; i < 3; i++) {
  for (const name of ['august', 'october', 'july']) out.last = await go(Object.assign({}, all[name]), name);
  await settled(); out.card.push(count());
}

// 6. Let go, and how: of each, what is kept after it, with nothing left of them on the card.
const full = async () => { for (const name of ['august', 'october', 'july']) await go(Object.assign({}, all[name]), name); await settled(); return kept().length; };
out.gone = {};
const gone = async (what, act, undo) => {
  const had = await full(), stands = _stWears(designGroup), held = new Set();
  // Every geometry and picture of theirs alone, until it is taken off the card.
  for (const x of keptWears().flatMap((worn) => [...worn])) for (const y of [x].concat(x.isMaterial ? [x.map, x.alphaMap] : []))
    if (y && (y.isBufferGeometry || y.isTexture) && !stands.has(y) && !held.has(y)) { held.add(y); y.addEventListener('dispose', () => held.delete(y)); }
  const theirs = held.size, r = act(); if (r && r.then) await r;
  await settled(); await until(() => !programsWanted(), 'programs');
  const kept_by_builders = new Set(buildersKeep().geo), living = _stLiving();
  out.gone[what] = { had, theirs, left: kept(), held: [...held].filter((x) => !kept_by_builders.has(x) && !(living && living.has(x)) && !(x.isTexture)).length };
  if (undo) undo();
};
await gone('a picture let go', () => { const was = HAND_CARD.keep; HAND_CARD.keep = 0; handTrims(); HAND_CARD.keep = was; });
await gone('a light plant let go', () => { const was = HAND_KEEP.mb; HAND_KEEP.mb = 0; handTrims(); HAND_KEEP.mb = was; });
await gone('too many', () => { KEPT.most = 1; }, () => { KEPT.most = 24; });
const mb = KEPT.mb;
await gone('too much', () => { KEPT.mb = 0.01; }, () => { KEPT.mb = mb; });
await gone('the same scene again', () => { window.permaSetScene(lastSceneObj); });
await gone('another state of the design', () => go(Object.assign({}, all.july, { of: 2 }), 'an edit'));
// Plainer shadows are other programs: those of a kept month are asked for too, and it comes back as it is drawn now.
await full(); renderer.shadowMap.type = THREE.PCFShadowMap;
for (const root of [scene].concat(standGroups())) root.traverse((o) => { for (const m of [].concat(o.material || [])) m.needsUpdate = true; });
out.shadows = { row: await go(Object.assign({}, all.august), 'August in plainer shadows') };
Object.assign(out.shadows, await beside(all.august));
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
await full(); permaSetQuality(2); await settled();
out.gone['another detail'] = { left: kept() };
permaSetQuality(1); await full();
const memory = [KEPT.mb, HAND_CARD.keep];
cardWentAway(); out.lost = { left: kept(), budget: [memory, [KEPT.mb, HAND_CARD.keep]] };
cardCameBack(); await until(() => !permaQuick().waiting && !programsWanted(), 'the card given back');
out.lost.month = lastSceneObj.month; out.lost.built = built().length;
renderer.render = drawn; sceneSteps = run; stepStands = each;
return out;
"""


@slow("the viewer opened by the clock on the wall, and some thirty months drawn in software")
class ComesBackAsItWas(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        ry, routes = live_yard((("july", 7, 15), ("august", 8, 15), ("august_night", 8, 23), ("october", 10, 15), ("july_7", 7, 15, 7)))
        routes["/__yard/kept.js"] = _KEPT.encode()
        routes["/__kept.html"] = (_PAGE % ("?threads=1&memory=15.7", "kept")).encode()
        srv = ry.Server(routes)
        try:
            cls.said = ry.run_live(srv, "__kept.html")
        finally:
            srv.stop()
        cls.got = cls.said.get("out") or {}

    def setUp(self):
        self.assertEqual((self.said.get("wrong"), self.said.get("errors")), (None, []))

    def _is_what_would_be_built(self, it):
        self.assertGreater(it["meshes"], 40)
        self.assertEqual(it["other"], 0)
        self.assertEqual(it["light"], [])
        self.assertEqual(it["pixels"], [0, 0, 0, 0])

    def test_back_again_is_a_swap(self):
        got = self.got
        self.assertEqual(got["first"]["steps"], 1, "the first time it is put together")
        self.assertGreater(got["first"]["frames"], 4)
        self.assertEqual(got["kept"]["months"], [[5, 7, True]])
        # (8.0 of the yard as it was until V5.37, 8.3 since its garage and driveway: its lawn is half as wide again.)
        self.assertTrue(0.1 < got["kept"]["mb"] < 9, got["kept"]["mb"])
        self.assertTrue(got["kept"]["own"])
        self.assertGreater(got["kept"]["alone"], 5)
        self.assertEqual(got["kept"]["wanted"], [0.4], "the caches know that all it is drawn with is wanted")
        for what, row in (("back", got["back"]), ("August", got["august"]["row"]), ("by night", got["night"]["row"]), ("October", got["october"]["row"]),
                          ("a year", got["year"]["row"])):
            with self.subTest(what):
                self.assertEqual(row["steps"], 0, "no builder is run")
                self.assertEqual(row["frames"], 0, "and the next frame is of it")

    def test_it_is_the_month_that_would_be_built_now(self):
        for what in ("july", "august", "october", "year"):
            with self.subTest(what):
                self._is_what_would_be_built(self.got[what])

    def test_at_another_hour(self):
        self.assertTrue(self.got["night"]["lit"], "the flowers shine by night")
        self._is_what_would_be_built(self.got["night"])

    def test_what_somebody_brushed_by_stands_upright(self):
        self.assertGreater(self.got["leaned"], 0)
        self.assertEqual(self.got["upright"], 0)

    def test_the_next_ones_are_put_together_with_nobody_asking(self):
        ahead = self.got["ahead"]
        self.assertEqual(ahead["kept"], [[5, 10, "0.500", True], [7, 7, "0.333", True]])
        self.assertEqual((ahead["steps"], ahead["again"], ahead["stands"]), (2, 0, 7))
        self.assertEqual(ahead["room"], [2, 2], "and the window is told there is room for more")

    def test_a_slow_card_is_not_taken_for_a_stuck_one(self):
        """V4.93's run on GitHub: a picture took that machine ten seconds, ten seconds with nothing made was given up on, and October was not kept."""
        self.assertEqual(self.got["card_is"], [True, False, False], "for a minute it is waited for; and with no picture on its way it is not")

    def test_one_that_the_slider_went_by_is_finished(self):
        self.assertEqual(self.got["words"], ["", "", "August", ""],
                         "the Flyover's, with the picture and not before it (F482)")
        steps, first = self.got["built_words"]
        self.assertGreater(steps, 0, "and those of a month that had to be built")
        self.assertEqual(first, "October")
        by = self.got["by"]
        self.assertEqual((by["stands"], by["quiet"]), (7, True))
        self.assertAlmostEqual(by["want"], 0.4 / 3, 6, "October is three months from July")
        self.assertEqual(by["kept"], [[5, 10, True]])

    def test_nothing_is_left_on_the_card(self):
        self.assertEqual(self.got["last"]["steps"], 0)
        # From one round to the next it may hold less (what the photographs were taken with goes a while after the
        # last of them, V4.93's run on a slow machine), and never more.
        for what, held in zip(("geometries", "textures"), zip(*self.got["card"])):
            with self.subTest(what):
                self.assertEqual(sorted(held, reverse=True), list(held))
                self.assertGreater(held[-1], 50)

    def test_they_go_when_they_must(self):
        gone = self.got["gone"]
        for what, left in (("a picture let go", 2), ("a light plant let go", 0), ("too much", 0), ("the same scene again", 0), ("another state of the design", 0), ("too many", 1)):
            with self.subTest(what):
                self.assertEqual(gone[what]["had"], 2)
                self.assertEqual(len(gone[what]["left"]), left, gone[what])
                self.assertGreater(gone[what]["theirs"], 50)
                self.assertEqual(gone[what]["held"], 0, "something of them is on the card yet")
        self.assertEqual(gone["another detail"]["left"], [])

    def test_in_plainer_shadows_it_is_drawn_as_all_else_is(self):
        self.assertEqual(self.got["shadows"]["row"]["steps"], 0)
        self._is_what_would_be_built(self.got["shadows"])

    def test_a_card_that_was_taken_away_is_asked_for_less(self):
        lost = self.got["lost"]
        self.assertEqual(lost["left"], [])
        was, now = lost["budget"]
        self.assertTrue(now[0] < was[0] and now[1] < was[1], lost["budget"])
        self.assertEqual(lost["month"], 7)
        self.assertGreater(lost["built"], 40)


if __name__ == "__main__":
    unittest.main()

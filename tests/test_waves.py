"""An opening that fills in (V4.93, F401; html/scene3d/28n-waves.js).

The owner, 24 December 2026: "It takes 20 s from when I click the 3d preview
button for the image to actually load". A yard stood without its plants after a
second or two, and then nothing changed until the last of them was made. Now
they come as they are made.

What can go wrong is of three kinds. A yard on the way may be wrong itself: a
plant in it that is not made yet, or one drawn from something else than the
whole yard's, so that the page has to make it there and then. The yard at the
end may be another than it would have been. Or what is asked for in the middle
of it (another month, another hour, a walk, a picture) may be lost, or find
some of a yard where it wants all of it. ``AYardThatFillsIn`` opens the viewer
as the app does, by the clock on the wall, and holds its plants back until it is
said which may come.
"""

from __future__ import annotations

import unittest

from tests._support import run_node, skip_without_node, slow
from tests.test_kept_months import _part
from tests.test_quick_scene import _BUILT, _PAGE, _js, live_yard

_WAVES = ("const WAVES = {", "function lotFor(", "function lotJob(", "function waveThere(", "function lotAt(", "function _wvPicture(", "function _wvWork(", "function lotsInOrder(", "function pageInOrder(",
          "function waveWaits(", "let _wvStands = null", "function _wvYard(", "function waveNone(", "function waveStands(", "function waveSeen(", "function wavesStand(",
          "function wavePace(", "function _wvToGo(", "function waveComes(")

#: What those ask the rest of the viewer: a yard that stands without its plants, and an eye that looks north from over its south end.
_ROUND = """
const performance = { now: () => clock }; let clock = 0;
let designGroup = {}, newYard = false, stoodOn = null, _ahEach = 0;
const _qkNewYard = () => newYard, terrainHeightAt = () => 0, handClimbs = (p) => !!p.climbs;
const THREE = { Vector3: class {} }, camera = { position: { x: 0, y: 1.6, z: 0 }, fov: 50, aspect: 1.5, getWorldDirection: () => ({ x: 0, y: 0, z: -1 }) };
const _qkBareOf = (sc, waits) => ({ stand: sc.plants.filter((p) => !waits.has(p)).map((p) => p.n) });
""" + _part("01-core.js", "function standing(", "function takesRoom(")

_PURE = _ROUND + _part("28n-waves.js", *_WAVES)


class WhichComeFirst(unittest.TestCase):

    @skip_without_node
    def test_the_most_of_the_picture_for_the_least_work(self):
        """Each time the kind that shows most for what is still to be done for
        it: and what an earlier one wants too is not done twice."""
        got = run_node(_PURE + """
const plan = { sc: { plants: [] }, lots: [], of: [] }, job = (what, more) => Object.assign({ ask: Object.assign({ what: what }, more) });
const kind = (n, size, ...jobs) => { const p = { n: n, x: 0, y: 20, height_m: size, canopy_m: size }; plan.sc.plants.push(p); lotFor(plan, [p]); for (const j of jobs) lotJob(plan, j); };
const wood = job('bodies', { vs: [0] }), bark = job('bark'), herb = job('plant', { lod: 2 }), ends = job('ends'), other = job('bodies', { vs: [0, 1] }), had = Object.assign(job('bark'), { has: () => true });
kind('herb', 1, herb); kind('tree', 4, wood, bark); kind('of that bark', 1.5, ends, bark, had); kind('small', 0.4, other);
lotFor(plan, null); const ground = lotJob(plan, job('ground'));
lotsInOrder(plan);
console.log(JSON.stringify([[wood, bark, herb, ends, other].map((j) => j.lot), ground.lot === undefined, had.lot === undefined, plan.lots.map((l) => l.jobs.size), bark.lots.length]));""")
        self.assertEqual(got[0], [1, 1, 3, 2, 4], "the tree; what is of its bark, for which only its branch ends are left; the herb; and the small one")
        self.assertEqual(got[1:3], [True, True], "the ground goes before them all, and what is there is not asked for")
        self.assertEqual(got[3:], [[1, 2, 3, 1], 2])

    @skip_without_node
    def test_and_the_page_takes_its_pictures_in_it(self):
        """A slow card is longer over the pictures, which only the page can take,
        than the threads are over all else. In the order the plants are found
        in, which begins with the herbs, the trees' came last, and for half a
        minute there was next to nothing that could stand."""
        got = run_node(_PURE + """
const plan = { sc: { plants: [] }, lots: [], of: [], page: [], steps: null }, keys = (plan) => plan.page.map((j) => j.key).join(' ');
const kind = (plan, n, size, there, shots) => { const p = { x: 0, y: 20, height_m: size, canopy_m: size }; plan.sc.plants.push(p); lotFor(plan, [p]); lotJob(plan, { ask: { what: 'bodies', vs: [0] }, done: there });
  for (let i = 0; i < shots; i++) plan.page.push(lotJob(plan, { key: n + (i || '') })); };
kind(plan, 'herb', 1, false, 1); kind(plan, 'bush', 1.2, false, 3); kind(plan, 'tree', 5, false, 2); lotFor(plan, null); plan.page.push(lotJob(plan, { key: 'ground' }));
const order = (each) => { _ahEach = each; lotsInOrder(plan); pageInOrder(plan); return keys(plan); }, out = [order(2), order(400)];
plan.of = [plan.lots[2]]; plan.page.push(lotJob(plan, { key: 'look' })); plan.of = []; pageInOrder(plan); out.push(keys(plan));
const had = { sc: { plants: [] }, lots: [], of: [], page: [], steps: null }; kind(had, 'herb', 1, true, 1); kind(had, 'tree', 5, true, 1); pageInOrder(had); out.push(keys(had));
const month = { lots: null, page: [{ key: 'b' }, { key: 'a' }] }; pageInOrder(month); out.push(keys(month));
console.log(JSON.stringify(out));""")
        self.assertEqual(got[0], "ground tree tree1 bush bush1 bush2 herb", "on a quick card what the threads do is all there is to it")
        self.assertEqual(got[1], "ground tree tree1 herb bush bush1 bush2", "on a slow one each picture is as much, and the bush has three")
        self.assertEqual(got[2], "ground tree tree1 look herb bush bush1 bush2", "what a job adds on the way is for the same plants")
        self.assertEqual(got[3], "tree herb", "and where there is nothing for the threads to do")
        self.assertEqual(got[4], "b a", "a month that is asked for shows none before the last")

    @skip_without_node
    def test_as_large_as_it_looks_from_where_the_eye_is(self):
        got = run_node(_PURE + """
const p = (x, y, h) => ({ x: x, y: y, height_m: h, canopy_m: h }), sc = { plants: [] }, there = _wvPicture(sc);
const near = there(p(0, 5, 2)), far = there(p(0, 50, 2)), behind = there(p(0, -5, 2)), aside = there(p(40, 5, 2)), under = there(p(0, 0.3, 0.2));
newYard = true; const first = _wvPicture(sc);
console.log(JSON.stringify([near / far, near / behind, aside / there(p(0, Math.hypot(40, 5), 2)), under < 0.02, first(p(0, 5, 2)) === first(p(0, 50, 2)), first(p(0, 5, 4)) / first(p(0, 5, 2)), first({ x: 0, y: 0 })]));""")
        self.assertAlmostEqual(got[0], (50 ** 2 + 0.6 ** 2) / (5 ** 2 + 0.6 ** 2), places=6)
        self.assertAlmostEqual(got[1], 10, places=6, msg="what is not in the view counts a tenth: somebody may turn round")
        self.assertAlmostEqual(got[2], 0.1, places=6)
        self.assertEqual(got[3:], [True, True, 4, 0], "before the yard stands there is no eye in it, and each is as large as it is")

    @skip_without_node
    def test_the_threads_are_given_it_in_that_order(self):
        """And in another once the yard stands and there is an eye in it: a wood
        behind a garden is much of the yard, and little of what is seen from
        among its beds. The ground goes before them, and what nobody waits for
        after."""
        got = run_node(_PURE + _part("28g-ahead.js", "function aheadNear(", "function _ahSort(") + """
const _ahAs = () => {}, job = (n, first) => ({ n: n, first: first, quiet: n === 'another month', ask: { what: 'bodies', vs: [0] } });
const plan = { sc: { plants: [] }, lots: [], of: [], steps: null }, kind = (n, y, size, first) => { const j = job(n, first); lotFor(plan, [{ x: 0, y: y, height_m: size, canopy_m: size }]); return lotJob(plan, j); };
const jobs = [job('another month', 9), kind('a bed', 4, 1, 1), kind('a wood', 80, 12, 3), kind('a hedge', 30, 2, 2)]; lotFor(plan, null);
let _ahQueue = jobs.concat(lotJob(plan, job('the ground', 5)));
const order = () => _ahQueue.map((j) => j.n), out = [];
newYard = true; _ahSort(plan); out.push(order());
newYard = false; aheadNear(plan); out.push(order());
plan.lots = null; for (const j of jobs) delete j.lot; _ahSort(plan); out.push(order());
console.log(JSON.stringify(out));""")
        self.assertEqual(got[0], ["the ground", "a wood", "a hedge", "a bed", "another month"])
        self.assertEqual(got[1], ["the ground", "a bed", "a wood", "a hedge", "another month"])
        self.assertEqual(got[2], ["the ground", "a wood", "a hedge", "a bed", "another month"], "a month that is asked for shows none before the last: the longest first")


class WhenSomeOfThemAreShown(unittest.TestCase):

    #: A yard that stands bare, seen at 1,000 ms after 200 of them, whose plants can stand or not.
    _YARD = _PURE + """
const yard = (sizes, ready, pace, more) => {
  const plants = sizes.map((s, n) => Object.assign({ n: n, x: 0, y: 20, height_m: s, canopy_m: s }, more && more[n])), plan = { sc: { plants: plants }, lots: [], of: [], steps: null, pace: pace };
  plants.forEach((p, n) => { lotFor(plan, [p]); lotJob(plan, { ask: { what: 'bodies', vs: [0] }, done: ready.includes(n) }); });
  return { plan: plan };
};
const seen = (at, took) => { waveNone(); clock = at; waveSeen(at - took); };
// so many of the threads' jobs and of the page's own done and left, a second after it began
const pace = (did, left) => ({ from: { at: 0, did: [0, 0] }, did: did, left: left });
"""

    @skip_without_node
    def test_how_long_the_rest_takes(self):
        """Each part as fast as it has gone, and the longer of them: on a slow
        card the pictures are, when the threads have done."""
        got = run_node(self._YARD + """
const plan = { geos: new Array(10), page: new Array(40) }, at = (now, left) => { wavePace(plan, now, left); return _wvToGo(plan, now); };
console.log(JSON.stringify([at(1000, [8, 40]), at(2000, [4, 35]), at(3000, [0, 20]), at(4000, [0, 0])]).replace('null', '"never"'));""")
        self.assertEqual(got, ["never", 7000, 2000, 0], "nothing done yet: no telling; then as each has gone since the first look")

    @skip_without_node
    def test_only_where_it_shows_much_more(self):
        got = run_node(self._YARD + """
const shows = (ready, p) => { seen(1000, 200); const c = waveComes(yard([4, 1, 1, 1, 1, 1, 1], ready, p || pace([1, 10], [10, 0])), 2000); return c && [c.stand || c.sc.stand, +c.share.toFixed(3)]; };
console.log(JSON.stringify([shows([1]), shows([1, 2, 3]), shows([0]), shows([0], pace([5, 10], [2, 0])), shows([])]));""")
        self.assertIsNone(got[0], "a twentieth of the picture is not worth a scene")
        self.assertEqual((got[1][0], got[2][0]), ([1, 2, 3], [0]))
        self.assertAlmostEqual(got[1][1], 3 / 22, places=2)
        self.assertAlmostEqual(got[2][1], 16 / 22, places=2)
        self.assertIsNone(got[3], "and with the rest there in less than a second, neither is most of it")
        self.assertIsNone(got[4])

    @skip_without_node
    def test_a_slow_card_is_given_fewer(self):
        """What is shown sooner is weighed against what comes later for it: by
        about as long as the last took."""
        got = run_node(self._YARD + """
const shows = (took, ready) => { seen(1000, took); return !!waveComes(yard([4, 1, 1, 1, 1, 1, 1], ready, pace([1, 10], [2, 0])), 2000); };
console.log(JSON.stringify([shows(200, [1, 2, 3]), shows(900, [1, 2, 3]), shows(900, [0]), shows(6000, [0])]));""")
        self.assertEqual(got, [True, False, True, False])

    @skip_without_node
    def test_so_many_and_so_far_apart(self):
        got = run_node(self._YARD + """
const o = (ready) => yard([4, 1, 1, 1, 1, 1, 1], ready, pace([1, 10], [10, 0])), out = [];
seen(1000, 200);
const look = (ready, now) => { clock = now; const c = waveComes(o(ready), now); if (c) { waveStands(c); } return c ? c.sc.stand.length : 0; };
out.push(look([1, 2], 1050), look([1, 2, 3], 1100), look([1, 2, 3], 1400));             // the second look is too soon after the first
out.push(wavesStand(), look([0, 1, 2, 3], 2000));                                          // and the first of them has not been seen yet
waveSeen(clock - 200); out.push(look([0, 1, 2, 3], 2300), look([0, 1, 2, 3], 2700));
waveSeen(clock - 200); out.push(look([0, 1, 2, 3, 4], 9000));                              // (a little more than stands)
_wvStands.waves = WAVES.most; _wvStands.share = 0.1; out.push(look([0, 1, 2, 3, 4], 9900));
console.log(JSON.stringify([out, WAVES.most]));""")
        self.assertEqual(got, [[0, 0, 3, 1, 0, 0, 4, 0, 0], 3])

    @skip_without_node
    def test_who_waits(self):
        """All that lacks something it is drawn with; and a vine, which finds
        what it climbs when it is built. Who does not stand is not counted."""
        got = run_node(self._YARD + """
const o = yard([1, 1, 1, 1, 1, 1], [0, 1, 2, 3], pace([1, 1], [1, 0]), { 1: { plant_type: 'vine' }, 2: { climbs: 1 }, 3: { health_state: 'dead' }, 4: { gone: 'short_lived' } }), w = waveWaits(o.plan);
console.log(JSON.stringify([[...w.waits].map((p) => p.n).sort(), w.share, o.plan.sc.plants.map(takesRoom), [takesRoom({ gone: 'coming' }), standing({ gone: 'coming' })]]));""")
        self.assertEqual(got[0], [1, 2, 4, 5])
        self.assertEqual(got[1], 0.25, "one of the four that stand in the end")
        self.assertEqual(got[2], [True, True, True, False, False, True])
        self.assertEqual(got[3], [True, False], "nobody is put where one is to come, and nothing is drawn of it")


class AWood(unittest.TestCase):

    @skip_without_node
    def test_is_drawn_from_one_build_of_each_size(self):
        """A crown read off photographs has a branching for each of three sorts
        of it; a wood of measured trees has one of each of its many sizes, and
        a part of it, on the way, the very same ones."""
        got = run_node(_part("01-core.js", "function standing(", "function takesRoom(") + _part("04-quality.js", "const TREE_WOOD", "const TREE_SUBVARS", "function treeBuckets(") + """
const profileFor = () => ({ id: 'a' }), treeFormFor = () => 'oval', tierFor = () => 1, barkClassFor = () => 'smooth', leafSurfaceFor = () => 'leaf', woodyWornKey = () => '';
const indHash = (p) => p.n, hashPid = (s) => String(s).length * 5 + 1; globalThis.window = { crownKeyFor: (p) => p.own }; const crownKeyFor = window.crownKeyFor;
const wood = (many) => Array.from({ length: many }, (_, n) => ({ n: n, own: 'aspen' + 'x'.repeat(n % 4), existing: true, plant_type: 'tree' }));
const keys = (list, all) => Object.keys(treeBuckets(list, 7, all)).sort(), many = wood(60), few = wood(24), own = wood(60).map((p) => Object.assign(p, { existing: false }));
const part = many.slice(0, 9), coming = many.map((p, n) => (n < 9 ? p : Object.assign({}, p, { gone: 'coming' }))), dead = many.map((p, n) => (n < 9 ? p : Object.assign({}, p, { gone: 'felled' })));
console.log(JSON.stringify([keys(many).length, keys(few).length, keys(own).length, keys(part, coming).every((k) => keys(many).includes(k)), keys(part, dead).length, keys(part).length]));""")
        self.assertEqual(got[0], 4, "one of each size")
        self.assertEqual(got[1:3], [12, 12], "a few trees, and a person's own, are of three sorts each")
        self.assertTrue(got[3], "some of a wood, with the rest to come")
        self.assertEqual(got[4], got[5], "and not with the rest gone")
        self.assertGreater(got[4], 4)

    def test_both_ask_with_all_of_them(self):
        self.assertIn("treeBuckets(byKind.tree, month, scenePlants)", _js("04-quality.js"))
        self.assertIn("treeBuckets(byKind.tree, month, all)", _js("28g-ahead.js"))


#: The viewer as the app opens it. Its plants come when it is said which may, and the yard itself when that is.
_FILLS = _BUILT + """
const out = {}, told = { shown: 0 }, gl = renderer.getContext();
_bridge = { sceneShown: () => { told.shown++; }, sceneForeseen: () => {} };
const all = {}; for (const name of ['july', 'evening', 'night', 'october']) all[name] = await get(name);
AHEAD.still = 1e9;                       // (nobody rests: nothing is looked ahead at)
Object.assign(WAVES, { first: 1e-6, gain: 1e-6, apart: 0, worth: 0, weigh: 0, looks: 0 });
let may = new Set(), whole = false;
const there = waveThere, step = aheadStep;
waveThere = (job) => there(job) && (job.lots || []).some((lot) => lot.plants.some((p) => may.has(p.common_name)));
let planned = null;
aheadStep = function (plan) { const done = step.apply(this, arguments); plan.moved = performance.now(); if (plan.lots) planned = plan; return done && whole; };
const says = () => /drawing the plants…/.test(document.getElementById('hud').textContent), stands = () => (lastSceneObj ? lastSceneObj.plants.filter(standing).map((p) => p.common_name).sort() : null);
const every = (sc) => sc.plants.filter(standing).map((p) => p.common_name).sort();
// Every yard that takes its place: how many plants of what month, whether it had been put together beside the last, in what Detail.
let took = []; const take = standTake; standTake = (sc) => { const r = take(sc); took.push([sc.month, sc.plants.filter(standing).length, r, DETAIL.now]); return r; };
// What had to be made while one was being put together, because it was not there.
let spot = []; for (const kept of [_HAND_GEO, _HAND_CARDS, _WP_SHEETS, _SPRIG_LOOKS, TREE_CACHE, SHRUB_CACHE]) { const put = kept.set; kept.set = function (key) { if (_stUnder) spot.push(String(key).slice(0, 90)); return put.apply(this, arguments); }; }
// Every frame of the yard: whose it was, or none. (While nobody looks at them they are not drawn: in software that is most of the time.)
let frames = null, looked = true, olds = 0; const drawn = renderer.render;
renderer.render = function (s, c) {
  const frame = s === scene && !renderer.getRenderTarget();
  if (frames && frame) frames.push(designGroup ? designGroup.id : 0);
  if (frame && _qkMaking) olds++;        // (of what stands, while the next is put together)
  if (looked || !frame) drawn.call(this, s, c);
};

let nth = 0;
const elsewhere = (sc, more) => Object.assign({}, sc, { of: ++nth, origin: { lat: sc.origin.lat + nth * 1e-3, lng: sc.origin.lng } }, more);
const bare = async (yard) => { whole = false; may = new Set(); took = []; spot = []; permaOfferScene(yard); await until(() => _qkStandsBare() && !_qkWatch && lastSceneObj.of === null && !wavesStand(), 'a yard without its plants'); return yard; };
// (Several asked for at once are to come at once: they are let through when all that each of them needs is there, whichever the threads had
// made first. On a busy machine the bergamot was there before the birch, and came alone.)
const some = async (...kinds) => {
  const n = wavesStand(), theirs = () => planned.lots.filter((lot) => lot.plants.some((p) => kinds.includes(p.common_name)));
  if (kinds.length > 1) await until(() => planned && theirs().length && theirs().every((lot) => [...lot.jobs].every(there)), 'what some of its plants need: ' + kinds);
  for (const k of kinds) may.add(k);
  await until(() => wavesStand() > n && !_qkWatch, 'some of its plants: ' + kinds);
};
const ready = () => !permaQuick().waiting && !_qkWatch && !programsWanted();
// (With no more of it on the way: whether there would be time for that is this machine's to say.)
const theRest = async () => { const most = WAVES.most; WAVES.most = 0; whole = true; for (const p of all.july.plants) may.add(p.common_name); await until(ready, 'the yard itself'); WAVES.most = most; };
const slowly = (on) => Object.assign(STANDS, on ? { hurry: 0.01, lively: 0.01, most: 0.01 } : usual), usual = Object.assign({}, STANDS);
const making = (part) => until(() => _qkMaking && !!_qkMaking.part === part && _qkMaking.stand.spent > 0, part ? 'some of it begun' : 'the yard begun');

const views = (from) => {
  const px = new Uint8Array(4 * gl.drawingBufferWidth * gl.drawingBufferHeight), got = [];
  landLight(); windUniforms.uTime.value = 1.25;
  const look = (v) => { permaShowView(v); controls.update(); camera.updateMatrixWorld(); handNearNow(); woodyPartsNow(); bladesNow(); HAND_CLOCK.value = 1e5; };
  look('street');                        // (a far plant keeps its picture until the eye has moved enough, so where it was before would show)
  for (const v of from) {
    look(v); drawn.call(renderer, scene, camera);
    gl.readPixels(0, 0, gl.drawingBufferWidth, gl.drawingBufferHeight, gl.RGBA, gl.UNSIGNED_BYTE, px); got.push(px.slice());
  }
  return got;
};
// What stands beside the same scene built at once.
const beside = (...from) => {
  if (!from.length) from.push('whole');
  const was = built(), looks = views(from), light = lit(), sc = lastSceneObj;
  window.permaSetScene(Object.assign({}, sc));
  const now = built(), again = views(from), after = lit();
  return { plants: sc.plants.filter(standing).length, meshes: was.length, other: was.filter((m, i) => m !== now[i]).length + Math.abs(was.length - now.length),
           pixels: looks.map((px, k) => { let n = 0; for (let i = 0; i < px.length; i++) if (px[i] !== again[k][i]) n++; return n; }), light: light.filter((r, i) => r !== after[i]) };
};

// 1. A yard is opened, and its plants come in three parts.
frames = [];
permaOfferScene(all.july); permaLookAtPlant(all.july.plants[0]);
await until(() => _qkStandsBare() && !_qkWatch, 'the yard without its plants');
out.bare = { stands: stands(), room: lastSceneObj.plants.filter(takesRoom).length, says: says(), build: HAND_ASKS.build, box: lit()[2] };
await some('Paper Birch', 'Wild Bergamot');
out.some = { stands: stands(), says: says(), waves: wavesStand(), part: !!lastSceneObj.part, of: lastSceneObj.of, box: lit()[2], told: told.shown, waits: _qkAfter.length, share: _wvStands.share };
await some('Shrubby Cinquefoil', 'Harebell', "Sprengel's Sedge");
out.more = { stands: stands(), share: _wvStands.share };
await some('Smooth Aster');
may.add('Boreal Yarrow'); await until(() => !_ahOut.size, 'the threads'); const n = took.length; await new Promise((ok) => setTimeout(ok, 400));
out.enough = [took.length - n, wavesStand(), stands().length];
await theRest();
out.all = { stands: stands(), every: every(all.july), scene: lastSceneObj === all.july, says: says(), builds: HAND_ASKS.build - out.bare.build, told: told.shown, waits: _qkAfter.length, took: took.slice(), spot: spot.slice(), times: permaQuick() };
out.all.page = [planned.sorted === planned.page.length, planned.page.every((j, i) => !i || j.lot >= planned.page[i - 1].lot), planned.page.some((j) => j.lot > 1)];
{ const seen = frames; frames = null; looked = false; out.all.frames = [seen.length, seen.slice(seen.findIndex(Boolean)).filter((id) => !id).length]; }
out.all.beside = beside('above', 'street', 'whole');

// 2. A card that is long over the yard as it stands is not given it again and again while the rest is on its way; and the time since one was
// last on its way is not how long it is over one.
let yard = await bare(elsewhere(all.july));
await some('Paper Birch');
{ const was = _qkOldTook, asks = _qkOldWaits, still = AHEAD.still, pause = (ms) => new Promise((ok) => setTimeout(ok, ms)), slow = out.slow = {};
  AHEAD.still = -1; _livelyTill = 0; _qkDrawn = performance.now() - 6e5; Object.assign(_qkOld, { no: -1, first: null, sync: null, last: -1, took: 0 });
  let n = _viewNo; await until(() => _viewNo > n + 3 && !_qkOld.sync && _qkOld.last >= 0, 'a few frames'); slow.took = _qkOld.last < 3e5;
  _qkOldTook = () => 1e6; await pause(60); n = _viewNo; await pause(500); slow.drawn = _viewNo - n; slow.waits = permaQuick().waiting;
  AHEAD.still = 1e9; await until(() => _viewNo > n, 'a frame for who looks about'); AHEAD.still = -1;
  for (const hand of [new KeyboardEvent('keydown', { key: 'Shift', code: 'ShiftLeft', bubbles: true }), new Event('resize')]) {
    _livelyTill = 0; await pause(60); n = _viewNo; (hand.bubbles ? document.body : window).dispatchEvent(hand); await until(() => _viewNo > n, 'a frame after a ' + hand.type); }
  _livelyTill = 0; slowly(true); olds = 0; may.add('Harebell'); await making(true); await pause(200); slowly(false);
  await until(() => wavesStand() === 2 && !_qkWatch, 'the harebell, on a slow card'); slow.olds = olds; slow.stands = stands();
  // One that is not so slow is handed the next behind what stands, frame after frame.
  slow.met = []; _qkOldTook = () => 250; STANDS.warm = 0.05; _qkOldWaits = function () { const r = asks.apply(this, arguments); if (_qkMaking && _qkMaking.stand.met) slow.met.push(r); return r; };
  may.add('Wild Bergamot'); await until(() => wavesStand() === 3 && !_qkWatch, 'the bergamot, on one that is not so slow'); slowly(false);
  _qkOldWaits = asks; _qkOldTook = was; AHEAD.still = still; }

// 2b. Another hour while some of them stand, and into the night: at once, and the rest come by its light.
yard = await bare(elsewhere(all.july));
await some('Paper Birch');
permaOfferScene(Object.assign({}, yard, lightOf(all.evening))); landLight();
out.hour = { sun: JSON.stringify(lastSceneObj.sun) === JSON.stringify(all.evening.sun), stands: stands(), took: took.length };
slowly(true); may.add('Harebell'); await making(true); permaMoveLight(lightOf(all.night)); slowly(false);
await until(() => wavesStand() === 2 && !_qkWatch, 'the harebell by night');
out.night = { night: sceneNight, stands: stands() };
await theRest(); out.night.spot = spot.slice(); out.night.beside = beside(); out.night.lit = sceneNight;

// 3. Another month while some stand and more are on their way: those are not shown, the next that come are its own.
yard = await bare(elsewhere(all.july)); await some('Paper Birch');
slowly(true); may.add('Harebell'); await making(true); took = [];
const autumn = Object.assign({}, all.october, { of: yard.of, origin: yard.origin });
permaOfferScene(autumn); out.month = { making: !!_qkMaking, stands: stands() }; slowly(false);
await until(() => wavesStand() === 2 && !_qkWatch, 'some of October'); out.month.some = [lastSceneObj.month, stands()];
await theRest(); out.month.took = took.slice(); out.month.beside = beside(); out.month.month = lastSceneObj.month;
// And while the yard itself is being put together, with some of it standing.
yard = await bare(elsewhere(all.october)); await some('Paper Birch');
slowly(true); whole = true; for (const p of all.july.plants) may.add(p.common_name); await making(false); took = [];
permaLookAtPlant(yard.plants[0]); out.late = { waits: _qkAfter.length };
permaOfferScene(Object.assign({}, all.july, { of: yard.of, origin: yard.origin })); slowly(false); await until(ready, 'July after all');
Object.assign(out.late, { month: lastSceneObj.month, took: took.slice(), goes: _qkAfter.length, beside: beside() });

// 4. Another Detail while more are on their way.
yard = await bare(elsewhere(all.july)); await some('Paper Birch');
slowly(true); may.add('Harebell'); await making(true); took = [];
permaOfferQuality(2); out.detail = { making: !!_qkMaking }; slowly(false); await theRest(); await until(() => QUALITY === 2 && ready(), 'the other Detail');
Object.assign(out.detail, { took: took.slice(), beside: beside() });
permaOfferQuality(1); await until(() => QUALITY === 1 && ready(), 'the Detail it was');

// 5. Another design in the middle of it: nothing of the first comes any more.
yard = await bare(elsewhere(all.july)); await some('Paper Birch');
slowly(true); may.add('Harebell'); await making(true);
const second = elsewhere(all.october); slowly(false); await bare(second); out.design = { of: _qkOffer.sc.of === second.of, stands: stands() };
await some('Paper Birch'); await theRest(); Object.assign(out.design, { took: took.slice(), scene: lastSceneObj === second });

// 6. The window closed in the middle of it: no more parts, and all of it is there when it is opened again.
yard = await bare(elsewhere(all.july)); await some('Paper Birch'); took = [];
permaUnseen(true); may.add('Harebell'); await new Promise((ok) => setTimeout(ok, 500)); out.closed = { some: took.length };
await theRest(); permaUnseen(false); await until(ready, 'the window opened again'); Object.assign(out.closed, { took: took.slice(), scene: lastSceneObj === yard });

// 7. A picture of it in the middle: it is of all of it.
yard = await bare(elsewhere(all.july)); await some('Paper Birch'); slowly(true); may.add('Harebell'); await making(true);
permaSnapshot(64); slowly(false); out.still = { stands: stands().length, scene: lastSceneObj === yard, waits: permaQuick().waiting };
await until(ready, 'the picture taken');

// 8. The card taken away and given back in the middle.
yard = await bare(elsewhere(all.july)); await some('Paper Birch'); slowly(true); may.add('Harebell'); await making(true); out.olds = olds; slowly(false);
cardWentAway(); cardCameBack(); await theRest(); out.card = { scene: lastSceneObj === yard, beside: beside() };

// 9. A walk begun before there are any plants: at once, and not in the tree that is to stand there. (Six metres of one, and the farthest thing out, too: the light is laid over it.)
{ const st = all.july.views.street.eye, tree = all.july.plants.findIndex((p) => p.common_name === 'Paper Birch');
  yard = await bare(elsewhere(all.july, { plants: all.july.plants.map((p, i) => (i === tree ? Object.assign({}, p, { x: st[0] + 0.2, y: st[1] + 0.1, height_m: 6, canopy_m: 2.4, drawn: Object.assign({}, p.drawn, { height_m: 6, canopy_m: 2.4 }) }) : p)) }));
  permaSetWalkMode(true); const at = walkAvatar.position.clone();
  out.walk = { box: lit()[2], on: walkMode, waits: _qkAfter.length, off: Math.hypot(at.x - st[0] - 0.2, at.z + st[1] + 0.1), solid: walkObstacles.length };
  await some('Harebell'); out.walk.stays = walkAvatar.position.distanceTo(at) < 0.01 && walkMode;
  await theRest(); out.walk.same = walkObstacles.length; out.walk.boxed = lit()[2]; permaSetWalkMode(false); window.permaSetScene(Object.assign({}, yard)); permaSetWalkMode(true);
  out.walk.there = walkAvatar.position.distanceTo(at); permaSetWalkMode(false); }

// 10. Opened again and again: the card holds what it held. (Counted without the canvases plants are photographed on: the
// page puts those away itself when its threads have rested, and on a slow machine that came between two counts, V5.13.)
out.held = []; const look = () => drawn.call(renderer, scene, camera);
for (let i = 0; i < 3; i++) {
  await bare(elsewhere(all.july)); look(); await some('Paper Birch'); look(); await some('Harebell'); look(); await theRest(); look(); const months = _kpAll.length; keptForget();
  await until(() => !_stGoing.length, 'what stood settled'); look();
  handPhotoRest(); out.held.push([renderer.info.memory.geometries, renderer.info.memory.textures, months]);
}
renderer.render = drawn; standTake = take; aheadStep = step; waveThere = there;
return out;
"""


@slow("the viewer opened by the clock on the wall, and a dozen yards filled in in software")
class AYardThatFillsIn(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        ry, routes = live_yard((("july", 7, 15), ("evening", 7, 18), ("night", 7, 23), ("october", 10, 15)))
        routes["/__yard/fills.js"] = _FILLS.encode()
        routes["/__fills.html"] = (_PAGE % ("?threads=1&memory=15.7", "fills")).encode()
        srv = ry.Server(routes)
        try:
            cls.said = ry.run_live(srv, "__fills.html")
        finally:
            srv.stop()
        cls.got = cls.said.get("out") or {}

    def setUp(self):
        self.assertEqual((self.said.get("wrong"), self.said.get("errors")), (None, []))

    def _is_what_would_be_built(self, it, plants=17):
        self.assertEqual(it["plants"], plants)
        self.assertGreater(it["meshes"], 40)
        self.assertEqual((it["other"], set(it["pixels"]), it["light"]), (0, {0}, []))

    def test_its_plants_come_as_they_are_made(self):
        bare, some, more, enough, whole = (self.got[k] for k in ("bare", "some", "more", "enough", "all"))
        self.assertEqual((bare["stands"], bare["room"], bare["says"]), ([], 17, True))
        self.assertEqual(some["stands"], ["Paper Birch", "Wild Bergamot"])
        self.assertEqual((some["says"], some["waves"], some["part"], some["of"]), (True, 1, True, None), "a yard on the way is no month of the design's")
        self.assertEqual(more["stands"], ["Harebell", "Paper Birch", "Shrubby Cinquefoil", "Sprengel's Sedge", "Wild Bergamot"])
        self.assertTrue(0 < some["share"] < more["share"] < 1)
        self.assertEqual(enough, [0, 3, 6], "three of them, and then the yard")
        self.assertEqual(whole["stands"], whole["every"])
        self.assertEqual((whole["scene"], whole["says"]), (True, False))
        self.assertEqual([row[1:3] for row in whole["took"]], [[0, False], [2, True], [5, True], [6, True], [17, True]], "each put together beside the last, the yard itself too")

    def test_nothing_is_made_on_the_spot(self):
        """What a yard on the way is drawn with is what the whole one is, and
        had been asked for: or the page would stand still to make it."""
        self.assertEqual(self.got["all"]["spot"], [])
        self.assertEqual(self.got["night"]["spot"], [])

    def test_the_yard_is_the_one_that_would_be_built(self):
        self._is_what_would_be_built(self.got["all"]["beside"])

    def test_the_page_does_its_part_in_the_order_of_the_threads(self):
        self.assertEqual(self.got["all"]["page"], [True, True, True], "what was added on the way too")

    def test_there_is_a_yard_in_every_frame(self):
        drawn, none = self.got["all"]["frames"]
        self.assertGreater(drawn, 4)
        self.assertEqual(none, 0)

    def test_the_light_is_the_whole_yards_from_the_start(self):
        """Its shadows are laid over all that is to come, so that no shadow
        moves when it does."""
        walk = self.got["walk"]
        self.assertEqual(walk["box"], walk["boxed"], "with a tree still to come at its edge")
        self.assertNotEqual(walk["box"], self.got["bare"]["box"], "which the light reaches out to")
        self.assertEqual(self.got["bare"]["box"], self.got["some"]["box"])

    def test_who_waits_for_the_yard_is_told_when_all_of_it_stands(self):
        some, whole = self.got["some"], self.got["all"]
        self.assertEqual((some["told"], some["waits"]), (0, 1), "neither the window nor who wants to look at a plant")
        self.assertEqual((whole["told"], whole["waits"]), (1, 0))
        self.assertEqual(whole["builds"], 1, "what is on the way to a yard is no scene of its own to the caches")
        times = whole["times"]
        self.assertTrue(0 < times["yard_ms"] < times["part_ms"] < times["opened_ms"], times)

    def test_a_slow_card_is_not_given_the_old_frame_all_the_time(self):
        """A park with some of its plants took four seconds a frame in software,
        and was drawn over and over: what was still to come was fifty seconds
        later for it."""
        slow = self.got["slow"]
        self.assertTrue(slow["took"], "ten minutes with nothing on its way are no frame of ten minutes")
        self.assertEqual((slow["drawn"], slow["waits"]), (0, True))
        self.assertEqual(slow["olds"], 0, "nor while the next of them are put together, nor once more to hand them over behind it")
        self.assertGreater(self.got["olds"], 0, "where a quick one draws it all the time")
        self.assertEqual(slow["stands"], ["Harebell", "Paper Birch"], "which are given to it, and seen")
        self.assertEqual(set(slow["met"]), {False}, "a card with a few frames a second has them to be handed things behind")

    def test_another_hour_in_the_middle(self):
        hour, night = self.got["hour"], self.got["night"]
        self.assertEqual((hour["sun"], hour["stands"], hour["took"]), (True, ["Paper Birch"], 2), "the light alone")
        self.assertEqual((night["night"], night["stands"], night["lit"]), (True, ["Harebell", "Paper Birch"], True))
        self._is_what_would_be_built(night["beside"])

    def test_another_month_in_the_middle(self):
        month, late = self.got["month"], self.got["late"]
        self.assertEqual((month["making"], month["stands"]), (False, ["Paper Birch"]), "more of July is not wanted now")
        self.assertEqual(month["some"], [10, ["Harebell", "Paper Birch"]])
        self.assertEqual([row[:3] for row in month["took"]], [[10, 2, True], [10, 17, True]])
        self.assertEqual(month["month"], 10)
        self._is_what_would_be_built(month["beside"])
        self.assertEqual((late["waits"], late["goes"]), (1, 0), "a plant is looked at when it stands")
        self.assertEqual((late["month"], [row[:3] for row in late["took"]]), (7, [[10, 17, True], [7, 17, True]]), "October was nearly there, all of it: it is shown, as any month is")
        self._is_what_would_be_built(late["beside"])

    def test_another_detail_in_the_middle(self):
        detail = self.got["detail"]
        self.assertFalse(detail["making"])
        self.assertEqual({row[3] for row in detail["took"]}, {2}, "none of it comes in the one that is not wanted")
        self.assertEqual(detail["took"][-1][:3], [7, 17, True])
        self._is_what_would_be_built(detail["beside"])

    def test_another_design_in_the_middle(self):
        design = self.got["design"]
        self.assertEqual((design["of"], design["stands"]), (True, []))
        self.assertEqual([row[:2] for row in design["took"]], [[10, 0], [10, 1], [10, 17]])
        self.assertTrue(design["scene"])

    def test_the_window_closed_in_the_middle(self):
        closed = self.got["closed"]
        self.assertEqual(closed["some"], 0, "there is nobody to show some of it to")
        self.assertEqual([row[1] for row in closed["took"]], [17])
        self.assertTrue(closed["scene"])

    def test_a_picture_in_the_middle(self):
        self.assertEqual(self.got["still"], {"stands": 17, "scene": True, "waits": False})

    def test_the_card_lost_in_the_middle(self):
        self.assertTrue(self.got["card"]["scene"])
        self._is_what_would_be_built(self.got["card"]["beside"])

    def test_a_walk_can_begin_before_there_are_plants(self):
        walk = self.got["walk"]
        self.assertEqual((walk["on"], walk["waits"], walk["stays"]), (True, 0, True), "at once, and he goes on when they come")
        self.assertGreater(walk["off"], 0.3, "clear of the tree that is to stand where he would")
        self.assertEqual(walk["solid"], walk["same"])
        self.assertLess(walk["there"], 0.01, "and just where he would be put with all of it there")

    def test_nothing_is_left_of_them(self):
        geometries, textures, months = zip(*self.got["held"][1:])
        self.assertEqual((len(set(geometries)), len(set(textures))), (1, 1), self.got["held"])
        self.assertEqual(set(months), {0}, "nor is one kept as a month to come back to")


if __name__ == "__main__":
    unittest.main()

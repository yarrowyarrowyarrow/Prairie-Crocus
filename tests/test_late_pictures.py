"""A month stands before its pictures, and two months have what is the same in
them once (V4.95, F404; html/scene3d/28o-late.js, 22kb-partlist.js).

The owner, 25 December 2026: "The time of day slider is now snappy but the same
cannot be said for the year and time of year sliders." What a month was waited
for is photographs of its plants, so it stands without them and they are put on
as they come. What could go wrong with that, and is held here:

  * **another picture**: once they are all there it is the month that would have
    been built at once, mesh for mesh and dot for dot, whether they came while it
    stood, or it was kept without them, or was asked for in the middle;
  * **something half made in a still**, an opening or another Detail: those wait
    for all of it, as they did;
  * **a month that is written into by another**: the rows that two of them share
    are the same array. One of them grows, or goes, and the other is what it was.
"""

from __future__ import annotations

import unittest

from tests._support import run_node, skip_without_node, slow
from tests.test_kept_months import LIVE, _part
from tests.test_quick_scene import _PAGE, _js, live_yard

_LATE = "28o-late.js"


class ThePictures(unittest.TestCase):

    @skip_without_node
    def test_what_is_worn_meanwhile(self):
        """Another month's leaves of its own, those last looked at; and leaves for leaves and flowers for flowers where
        there is a choice. Never one that is about to go."""
        got = run_node(_part(_LATE, "function _ltLike(") + """
const c = (name, like, used, worn) => ({ name, like, used, worn }), all = new Map([c('June', 'rose', 5), c('May', 'rose', 7, 'flowers'), c('birch', 'birch', 9)].map((x) => [x.name, x]));
const pick = (...a) => { const x = _ltLike(all, ...a); return x && x.name; };
console.log(JSON.stringify([pick('rose'), pick('rose', null, (x) => (x.worn ? 0 : 1)), pick('rose', [all.get('May')]), pick('elm'), pick('birch', [all.get('birch')])]));""")
        self.assertEqual(got, ["May", "June", "June", None, None])

    @skip_without_node
    def test_one_taken_off_is_handed_over_again(self):
        """The meshes of a month go to the graphics card in lots, and how many have gone is a count."""
        got = run_node(_part(_LATE, "function _ltHanded(") + """
const st = { meshes: ['a', 'b', 'c', 'd'], asked: 3, warm: 2 }, seen = [];
const say = (...a) => { _ltHanded(st, ...a); seen.push([st.meshes.join(''), st.asked, st.warm]); };
say('b', true); say('d', false); say('e', true);
console.log(JSON.stringify(seen));""")
        self.assertEqual(got, [["acdb", 2, 1], ["acb", 2, 1], ["acbe", 2, 1]])

    @skip_without_node
    def test_one_that_is_asked_for_is_taken_as_it_is(self):
        """What it was given since it was kept goes to the card with the frame it is seen in, unless that is more than a lot."""
        got = run_node("const STANDS = { warm: 3 };" + _part(_LATE, "function lateLeaves(") + """
const st = (n, warm, asked, dress) => ({ steps: {}, dress, meshes: Array(n).fill(0), warm, asked, lit: 'day' });
const go = (s) => [lateLeaves(s), s.steps === null, s.dress, s.warm, s.asked, s.lit];
console.log(JSON.stringify([go(st(9, 7, 7, true)), go(st(9, 4, 4, true)), go(st(9, 9, 9, true)), go(st(9, 4, 4, false)), lateLeaves(null)]));""")
        self.assertEqual(got[0], [True, True, False, 9, 9, ""], "two to be handed over: with its first frame, and its programs are asked for")
        self.assertEqual(got[1], [True, True, False, 4, 4, ""], "five: a lot at a time")
        self.assertEqual(got[2], [True, True, False, 9, 9, "day"], "none")
        self.assertEqual(got[3][:2], [False, False], "one that is being built is no such one")
        self.assertFalse(got[4])

    @skip_without_node
    def test_the_light_plants_go_last(self):
        """A month stands on them. Until this was so, seven of the park's twenty months went with the first few that were let go."""
        got = run_node(_part("15id-handgeo.js", "const HAND_ASKS = ", "function handStands(", "function handSoon(", "const HAND_NIGH", "function handOldest(", "const _hdGeoWorth") + """
HAND_ASKS.build = 4; let used = 0;
const g = (key, mb, soon, light) => ({ key, mb, soon, light, used: ++used });
const all = [g('whole, the next one', 30, 4.9), g('light, the next one', 1, 4.9, true), g('light, a far one', 1, 4.1, true), g('light, of none', 1, 3, true), g('whole, a far one', 30, 4.1)];
console.log(JSON.stringify([60, 33, 3, 0].map((keep) => handOldest(all, keep, Infinity, _hdGeoWorth).map((x) => x.key).sort())));""")
        self.assertEqual(got[0], ["light, of none", "whole, a far one"])
        self.assertEqual(got[1], got[0], "one that no month in sight stands on is worth no more than another")
        self.assertEqual(got[2], ["light, of none", "whole, a far one", "whole, the next one"])
        self.assertEqual(len(got[3]), 5)


class TheRows(unittest.TestCase):

    @skip_without_node
    def test_what_is_the_same_is_there_once(self):
        """To the last bit: what two months have the same number for number is one array, and one number that is another's
        makes a row of its own."""
        got = run_node(_js("22kb-partlist.js") + """
const rows = (n, f) => ({ array: Float32Array.from({ length: n }, (_, i) => f(i)) });
const month = (tweak) => {
  const S = partList({ buckets: [] });
  for (const [name, n] of [['fruit|ripe|0', 5], ['bud|green|1', 3]]) {
    const attributes = {}, b = { name, n: 0, at: S.made.length, root: new Float64Array(4 * n), names: [], ids: [],
                                 mesh: { userData: {}, instanceMatrix: rows(16 * n, (i) => i / 7), instanceColor: null, geometry: { attributes, setAttribute(k, v) { attributes[k] = v; } } } };
    for (const [k, size] of [['aHost', 4], ['aAt', 4], ['aIn', 3], ['aAlong', 3], ['aFace', 3]]) attributes[k] = rows(size * n, (i) => i / 3);
    S.made.push(b); S.buckets.push(b);
    for (let i = 0; i < n; i++) { partPut(S, b, i, 0, i, 2 * i, 3, i % 2); b.n++; b.names.push('Rose'); b.ids.push(7); }
  }
  S.hosts.push({ p: 'the rose', twig: null });
  partsAll(S);
  if (tweak) tweak(S);
  return S;
};
const share = (S, others) => { for (const _ of partsShared(S, others)); return S; }, seven = (S, k) => _PL_ROWS.map(([get]) => get(S.buckets[k])).filter(Boolean);
const a = month(), b = share(month(), [null, a]), c = share(month((S) => { S.buckets[0].mesh.instanceMatrix.array[3] = -0; S.buckets[0].mesh.instanceMatrix.array[0] = -0; S.xyz[2] = 4; }), [a]);
const same = (S, k) => seven(S, k).map((x, i) => x === seven(a, k)[i]);
const own = month(), arrays = partArrays(own), it = partItem(own, 6);
console.log(JSON.stringify({ b: [same(b, 0), same(b, 1), b.xyz === a.xyz, b.of === a.of, b.buckets[0].names === a.buckets[0].names && b.buckets[0].mesh.userData.pick === a.buckets[0].names],
  c: [same(c, 0), same(c, 1), c.xyz === a.xyz, c.of === a.of], arrays: [arrays.length, partArrays(null).length], none: [...partsShared(null, [a])].length,
  it: [it.b === own.made[1], it.i, it.p, it.x, it.y, it.z, it.rooted], items: partItems(own).length, room: [own.room, own.xyz.length],
  cut: (() => { const S = month(); partsCut(S, 4); return [S.n, S.made.map((x) => x.n)]; })() }));""")
        self.assertEqual(got["b"], [[True] * 6, [True] * 6, True, True, True])
        self.assertEqual(got["c"], [[False] + [True] * 5, [True] * 6, False, True], "nought and minus nought are two numbers to the graphics card")
        self.assertEqual(got["arrays"], [5 + 2 * 7, 0], "every array that is weighed (28k-kept.js)")
        self.assertEqual(got["none"], 0)
        self.assertEqual(got["it"], [True, 1, "the rose", 1, 2, 3, True])
        self.assertEqual((got["items"], got["room"]), (8, [8, 24]))
        self.assertEqual(got["cut"], [4, [4, 0]])

    @skip_without_node
    def test_the_list_grows(self):
        got = run_node(_js("22kb-partlist.js") + """
const S = partList({ buckets: [] }), b = { at: 0, n: 0 }; S.made.push(b);
for (let i = 0; i < 9001; i++) { partPut(S, b, i, 3, i, 0, -i, i % 3 === 0); b.n++; }
const before = S.room; partsAll(S); partsFar(S);
const d = S.d2, sum = (a) => a.reduce((x, y) => x + y, 0);
partsFar(S);
console.log(JSON.stringify([before, S.room, S.xyz.length, S.xyz[27000], S.xyz[27002], S.no[9000], S.who[9000], sum(S.rooted), S.d2 === d, S.d2.length]));""")
        self.assertEqual(got, [16384, 9001, 27003, 9000, -9000, 9000, 3, 3001, True, 9001])


#: A yard gone through as the sliders do, and stopped at every place where a month could be caught half made.
_SCRIPT = LIVE.replace("MONTHS", "['july', 'august', 'october', 'july_7']") + """
// How many pictures a month was without as it took its place, and of what kinds: read there, for a page that draws in software is asked nothing for a second.
let swap = null; const takes = standTake; standTake = function () { const r = takes.apply(this, arguments); swap = { due: lateDue(), kinds: [...new Set(_wears.filter((w) => !w.on).map((w) => w.kind))].sort() }; return r; };
const step = async (sc, what) => { const s = steps; frames = 0; wanted = sc; permaOfferScene(sc); await until(() => lastSceneObj === sc, what); wanted = null; return Object.assign({ steps: steps - s, frames }, swap); };
const shown = (m) => { for (let o = m; o; o = o.parent) if (!o.visible) return false; return true; };
const none = () => { const was = [HAND_CARD.keep, SPRIG.keep, WOODY_PARTS.sheets]; HAND_CARD.keep = SPRIG.keep = WOODY_PARTS.sheets = 0; handTrims(); [HAND_CARD.keep, SPRIG.keep, WOODY_PARTS.sheets] = was; };
const lacks = (month) => { const st = _kpAll.find((k) => k.sc.month === month); return st ? _ltDue(_stWearsOf(st)) : null; };
AHEAD.still = 1e9;                       // (nobody rests: nothing is looked ahead at)

// 1. The yard is opened: it waits for everything, as it did.
permaOfferScene(all.july); await there(all.july, 'July');
out.opened = { due: swap ? swap.due : 0, kinds: [...new Set(_wears.map((w) => w.kind))].sort() };
permaShowView('street');

// 2. August stands without its pictures, with the light plants in their place; and has them soon after.
out.august = await step(all.august, 'August');
out.august.drawn = _wears.filter((w) => !w.on && w.kind !== 'sheet').every((w) => (w.c ? shown(w.mesh) : !shown(w.mesh)));
await there(all.august, 'the pictures of August'); await settled();
out.august.taken = HAND_PHOTO.taken;
Object.assign(out.august, await beside(all.august));

// 3. A still waits for them.
await go(Object.assign({}, all.july), 'July'); await settled(); keptForget(); none(); await settled();
{ const was = stepLate; stepLate = () => true;                          // (none of them comes by itself meanwhile)
  out.still = { before: await step(Object.assign({}, all.october), 'October'), due: lateDue() };
  window.permaSnapshot(); out.still.after = lateDue(); stepLate = was; }
Object.assign(out.still, await beside(all.october));

// 4. A kept month loses its pictures, and is there all the same; it has them again when it stands.
await go(Object.assign({}, all.august), 'August'); await go(Object.assign({}, all.july), 'July'); await settled();
out.lost = { had: lacks(8), rows: [_kpRowsMb(), _kpAll.reduce((n, st) => n + partArrays(_stParts(st)).reduce((m, a) => m + 2 * a.byteLength, 0) / 1e6, 0), _kpAll.length] };
none(); out.lost.lacks = lacks(8);
Object.assign(out.lost, await step(Object.assign({}, all.august), 'August without its pictures'));
await there(lastSceneObj, 'its pictures again'); await settled();
Object.assign(out.lost, await beside(all.august));

// 5. It is asked for while it is being given them with nobody waiting; and another month is, and it stays.
const giving = async (then) => {
  keptForget(); await go(Object.assign({}, all.august), 'August'); await go(Object.assign({}, all.july), 'July'); await settled(); none(); _ltFull = -1;
  const was = keptLate; let lacks = 0;
  keptLate = function () { const more = was(); if (_stNow && _stNow.dress) { lacks = _ltDue(_stWearsOf(_stNow)); AHEAD.still = 1e9; } return more; };      // (and there it rests)
  AHEAD.still = 0; await until(() => lacks, 'August given its pictures'); keptLate = was;
  return { lacks, step: await then() };
};
out.asked = await giving(() => step(Object.assign({}, all.august), 'August in the middle'));
await there(lastSceneObj, 'the rest of them'); await settled(); Object.assign(out.asked, await beside(all.august));
out.passed = await giving(() => step(Object.assign({}, all.october), 'October instead'));
await there(lastSceneObj, 'October'); await settled(); out.passed.kept = kept();
out.passed.again = await step(Object.assign({}, all.august), 'August after all');
await there(lastSceneObj, 'August after all'); await settled(); Object.assign(out.passed, await beside(all.august));

// 6. What two months have the same is there once: the one goes, and the other is what it was.
await go(Object.assign({}, all.july), 'July'); keptForget(); await settled(); await go(Object.assign({}, all.august), 'August'); await settled();
const both = () => { const st = _kpAll[0], theirs = new Set(partArrays(_stParts(st))), own = partArrays(_wp); return [own.filter((a) => theirs.has(a)).length, own.length]; };
out.shared = { both: both() };
const before = views(); keptForget(); await settled(); out.shared.pixels = other(before, views()); out.shared.wrong = gl.getError();
Object.assign(out.shared, { august: await beside(all.august) });
await go(Object.assign({}, all.july), 'July'); keptForget(); await settled(); await go(Object.assign({}, all.august), 'August'); await go(Object.assign({}, all.july), 'July after all'); await settled();
window.permaSetScene(Object.assign({}, all.july, { of: 2 })); await settled();        // (the one that shared them stood, and goes; so does the kept one)
out.shared.left = kept().length; Object.assign(out.shared, { july: await beside(Object.assign({}, all.july, { of: 2 })) });

// 7. A year is left while its plants are growing into it. The rows they share with the year before are being written into.
await go(Object.assign({}, all.july), 'July'); await settled();
const grows = Object.assign({}, all.july_7, { ease_growth: true });
const grow = stepGrowth; stepGrowth = () => {};                             // (it stops a third of the way, for as long as is wanted)
permaOfferScene(grows); await until(() => lastSceneObj === grows && growing(), 'the seventh year, growing');
_applyGrowth(0.35); out.grown = { items: _grow.items.length };
out.grown.row = await step(Object.assign({}, all.july), 'July in the middle of it'); stepGrowth = grow; await there(lastSceneObj, 'July'); await settled();
Object.assign(out.grown, await beside(all.july));

// 8. A hand drags the slider over months that are there: nothing else is begun until it rests, but where nobody sees the page. (How long a
// hand is on its way is said for the test: a step in software takes longer than a hand does.)
{ const begun = { late: 0, kept: 0, ahead: 0 }, were = [stepLate, stepKept, aheadLook], hand = QUICK.hand;
  await go(Object.assign({}, all.august), 'August'); await go(Object.assign({}, all.july), 'July'); await settled(); none(); _ltFull = -1;
  stepLate = function () { begun.late++; return were[0].apply(this, arguments); }; stepKept = function () { begun.kept++; return were[1].apply(this, arguments); };
  aheadLook = function () { begun.ahead++; return were[2].apply(this, arguments); };
  QUICK.hand = 1e6; AHEAD.still = 0; const at = [];
  for (const m of ['august', 'july', 'august']) at.push(await step(Object.assign({}, all[m]), m + ', dragged'));
  const t = turns + 6; await until(() => turns > t, 'a few frames more');
  out.hand = { swaps: at.map((s) => s.steps), due: lateDue(), begun: Object.assign({}, begun) };
  AHEAD.still = 1e9; QUICK.hand = hand; await there(lastSceneObj, 'its pictures, once it rests'); Object.assign(out.hand, { rests: Object.assign({}, begun), left: lateDue() });
  await settled(); QUICK.hand = 1e6; _qkAsked = performance.now(); const u = turns + 3; await until(() => turns > u, 'a few frames under the hand'); const seen = begun.late;
  _qkUnseen = true; const v = turns + 3; await until(() => turns > v, 'a few that nobody sees'); _qkUnseen = false; out.hand.unseen = begun.late > seen; QUICK.hand = hand;
  [stepLate, stepKept, aheadLook] = were; await settled(); }

// 9. Another Detail waits for everything.
swap = null; permaSetQuality(2); await until(() => DETAIL.now === 2 && !permaQuick().waiting && swap, 'Lifelike'); out.detail = swap;
return out;
"""


@slow("the viewer opened by the clock on the wall, and some thirty months drawn in software")
class TheMonthFirst(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        ry, routes = live_yard((("july", 7, 15), ("august", 8, 15), ("october", 10, 15), ("july_7", 7, 15, 7)))
        routes["/__yard/late.js"] = _SCRIPT.encode()
        routes["/__late.html"] = (_PAGE % ("?threads=1&memory=15.7", "late")).encode()
        srv = ry.Server(routes)
        try:
            cls.said = ry.run_live(srv, "__late.html")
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

    def test_an_opening_and_another_detail_wait_for_everything(self):
        self.assertEqual(self.got["opened"]["due"], 0)
        self.assertEqual(self.got["opened"]["kinds"], ["look", "part", "sheet"], "the yard wears all three kinds")
        self.assertEqual(self.got["detail"], {"due": 0, "kinds": []})

    def test_a_month_stands_without_its_pictures(self):
        august = self.got["august"]
        self.assertGreater(august["due"], 5)
        self.assertEqual(self.got["still"]["before"]["kinds"], ["look", "part", "sheet"], "October lacks some of all three kinds")
        self.assertTrue(august["drawn"], "a crown or a flower has another month's picture, or is not drawn")

    def test_and_with_them_it_is_what_it_was(self):
        self._is_what_would_be_built(self.got["august"])

    def test_a_still_waits_for_them(self):
        still = self.got["still"]
        self.assertGreater(still["due"], 10)
        self.assertEqual(still["after"], 0)
        self._is_what_would_be_built(still)

    def test_a_kept_month_may_lose_its_pictures(self):
        lost = self.got["lost"]
        self.assertEqual(lost["had"], 0)
        self.assertGreater(lost["lacks"], 5)
        self.assertEqual((lost["steps"], lost["frames"]), (0, 0), "it is a swap all the same")
        self.assertEqual(lost["due"], lost["lacks"])
        self._is_what_would_be_built(lost)

    def test_one_that_is_being_given_them_is_taken_at_once(self):
        asked = self.got["asked"]
        self.assertGreater(asked["lacks"], 0, "it was caught in the middle")
        self.assertEqual((asked["step"]["steps"], asked["step"]["frames"], asked["step"]["due"]), (0, 0, asked["lacks"]))
        self._is_what_would_be_built(asked)

    def test_and_stays_where_another_is_asked_for(self):
        passed = self.got["passed"]
        self.assertEqual(passed["step"]["steps"], 1, "October was not there")
        self.assertEqual(passed["kept"], [[5, 7, True], [5, 8, True]])
        self.assertEqual((passed["again"]["steps"], passed["again"]["frames"]), (0, 0))
        self._is_what_would_be_built(passed)

    def test_what_two_months_share_outlives_either(self):
        shared, (same, every) = self.got["shared"], self.got["shared"]["both"]
        self.assertGreater(same, every / 3, "July's twigs are August's")
        once, each, months = self.got["lost"]["rows"]
        self.assertGreater(months, 1)
        self.assertLess(once, 0.9 * each, "and is weighed once")
        self.assertEqual((shared["pixels"], shared["wrong"], shared["left"]), ([0, 0, 0, 0], 0, 0))
        self._is_what_would_be_built(shared["august"])
        self._is_what_would_be_built(shared["july"])

    def test_nothing_that_can_wait_is_begun_while_a_hand_drags(self):
        """The pictures of the month that stands, what the next might be, and
        the weighing of what was set aside: between two steps of a drag they
        held the page longer than the month did."""
        hand, nothing = self.got["hand"], {"late": 0, "kept": 0, "ahead": 0}
        self.assertEqual(hand["swaps"], [0, 0, 0], "the months were there")
        self.assertGreater(hand["due"], 5, "there was something to begin")
        self.assertEqual(hand["begun"], nothing)
        self.assertGreater(hand["rests"]["late"], 0)
        self.assertEqual(hand["left"], 0, "it has them once the hand rests")
        self.assertTrue(hand["unseen"], "where nobody sees the page there is no hand")

    def test_a_year_that_is_left_while_it_grows(self):
        grown = self.got["grown"]
        self.assertGreater(grown["items"], 5)
        self.assertEqual(grown["row"]["steps"], 0)
        self._is_what_would_be_built(grown)


if __name__ == "__main__":
    unittest.main()

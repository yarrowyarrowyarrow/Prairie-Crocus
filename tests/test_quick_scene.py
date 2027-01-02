"""A 3D scene that opens and changes sooner, and is the same scene (V4.86, F396).

The owner, 24 December 2026: "Next focus on improving the speed at which 3d
scene loads and also speed at which scene changes for the months time of day
and years sliders. I do not want to drop quality".

So everything V4.86 did is held to one rule: what is made ahead, by another
thread, by quicker arithmetic or in another order is **the same thing**, to the
last bit. ``TheSameNumbers`` reads the quicker arithmetic against the plain one
it took the place of. ``WhatAThreadLoads`` runs the thread's script where there
is no page at all. ``TheLivePage`` opens the viewer as the app does and by the
clock on the wall, offers it a yard, drags the sliders, takes its graphics card
away and gives it back, and lays what it then draws beside a page that built the
same scenes at once, the way it always was. ``HowOftenAFrameIsDrawn`` runs the
loop's rule on the ticks of a dozen screens.

The window's half is in ``tests/test_scene3d_make.py``, ``test_scene3d_settle.py`` and
``tests/test_viewer_profile.py``; what is kept, and for how long, with the
plants it is kept for (``tests/test_hand_models.py``, ``test_woody_parts.py``).
"""

from __future__ import annotations

import json
import os
import pathlib
import re
import sys
import tempfile
import unittest

from tests._support import run_node, skip_without_node, slow

ROOT = pathlib.Path(__file__).resolve().parent.parent
HTML = ROOT / "html"
sys.path.insert(0, str(ROOT / "scripts"))


def _js(name: str) -> str:
    return (HTML / "scene3d" / name).read_text(encoding="utf-8")


def _function(code: str, name: str) -> str:
    """One top-level function of a script, as it is written there."""
    start = code.index(f"function {name}(")
    return code[start:code.index("\n}\n", start) + 3]


def _chunks() -> list:
    return re.findall(r"'scene3d/([\w.-]+)'", _js("chunks.js"))


#: Numbers of every size, the same ones every run: ``some(k)`` is about 10 to the
#: power -k to k, of either sign, and now and then nothing at all.
_NUMBERS = """
let seed = 86;
const chance = () => { seed = (Math.imul(seed, 1664525) + 1013904223) | 0; return (seed >>> 0) / 4294967296; };
const some = (k) => (chance() < 0.08 ? 0 : (chance() < 0.5 ? -1 : 1) * (1 + chance()) * 10 ** (k * (2 * chance() - 1)));
const bits = (a, b) => a.length === b.length && a.every((v, i) => Object.is(v, b[i]));
"""


@skip_without_node
class TheSameNumbers(unittest.TestCase):

    def test_a_length_is_the_languages_own(self):
        """``Math.hypot`` is a tenth of the speed of the three sums under it,
        and it is not those sums: it scales by the largest and carries what each
        addition drops. Ours does the same, or a leaf moves by its last figure."""
        leafy, kit = _js("03c-leafy.js"), _js("15j-byhand.js")
        got = run_node(_NUMBERS + _function(leafy, "_lbLen2") + _function(leafy, "_lbLen") + _function(kit, "_hdLen") + """
let two = 0, three = 0, list = 0;
for (let i = 0; i < 60000; i++) {
  const k = i % 3 ? 2 : 9, x = some(k), y = i % 7 ? some(k) : x, z = some(k);
  if (!Object.is(_lbLen2(x, y), Math.hypot(x, y))) two++;
  if (!Object.is(_lbLen(x, y, z), Math.hypot(x, y, z))) three++;
  if (!Object.is(_hdLen([x, y, z]), Math.hypot(x, y, z))) list++;
}
console.log(JSON.stringify([two, three, list, _lbLen(0, 0, 0), _lbLen2(0, 0)]));""")
        self.assertEqual(got, [0, 0, 0, 0, 0])

    def test_which_way_a_surface_faces_is_three_js_own(self):
        core = (HTML / "vendor" / "three" / "three.core.js").as_uri()
        got = run_node("(async () => {\nconst THREE = await import(%s);\n" % json.dumps(core) + _NUMBERS
                       + _function(_js("15id-handgeo.js"), "_hdNormals") + """
let same = 0;
for (let t = 0; t < 40; t++) {
  const n = 12 + t, pos = new Float32Array(3 * n).map(() => some(2)), idx = Uint32Array.from({ length: 3 * 3 * n }, () => Math.floor(chance() * n));
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setIndex(new THREE.BufferAttribute(idx, 1)); g.computeVertexNormals();
  if (bits(Array.from(_hdNormals(pos, idx)), Array.from(g.attributes.normal.array))) same++;
}
console.log(JSON.stringify(same));
})();""")
        self.assertEqual(got, 40)

    def test_a_kept_room_is_a_list(self):
        """What a plant's numbers are written in is kept from plant to plant, and
        the code that writes does not know it: ``push``, ``slice`` and ``map`` do
        what a list's do. Written past its end it says how long it would have
        been, and the plant is written again in a larger one."""
        code = _js("15id-handgeo.js")
        room = code[code.index("const HAND_ROOM = "):code.index("});", code.index("Object.assign(HandRoom.prototype")) + 3]
        got = run_node(room + """
const one = new HandRoom(12), two = [], says = [];
for (const some of [[1, 2, 3], [], [4], [5, 6, 7, 8]]) says.push(one.push(...some) === two.push(...some));
for (const [a, b] of [[0, 3], [2], [-3], [1, -2], [], [5, 99], [4, 2]]) says.push(JSON.stringify(one.slice(a, b)) === JSON.stringify(two.slice(a, b)));
one.map((v, i) => v * 10 + i); says.push(JSON.stringify(one.slice()) === JSON.stringify(two.map((v, i) => v * 10 + i)));
one.push(9, 9, 9, 9, 9, 9);
says.push(one.length === 14, one[12] === undefined, Array.isArray(one.slice(0, 2)));
console.log(JSON.stringify(says));""")
        self.assertEqual(got, [True] * len(got))

    def test_a_plant_too_big_for_its_room_comes_out_the_same(self):
        from tests.test_hand_models import _all_code
        code = _all_code()
        self.assertEqual(code.count("const HAND_ROOM = 1 << 17;"), 1)
        ask = """
const of = (k, stage) => { const a = handArrays(HAND_MODELS[k], stage, 0, 2, 0.5, 0.4), out = [];
  for (const part of HAND_PARTS) if (a[part]) for (const [name, list, size] of a[part].attrs.concat([['index', a[part].index, 1]])) { let h = 0; for (const v of new Uint32Array(list.buffer.slice(list.byteOffset, list.byteOffset + (list.byteLength & ~3)))) h = (Math.imul(h, 31) + v) | 0; out.push(part + name + list.length + ':' + h); }
  return out; };
console.log(JSON.stringify([of('achillea borealis', 'bloom'), of('geum triflorum', 'fruit')]));"""
        usual, small = run_node(code + ask), run_node(code.replace("const HAND_ROOM = 1 << 17;", "const HAND_ROOM = 1 << 5;") + ask)
        self.assertGreater(len(usual[0]), 4)
        self.assertEqual(usual, small)

    def test_what_is_seen_at_a_place_is_asked_of_everything(self):
        """The lawn's fringe asks what is painted at each hand's breadth of every
        edge. Only what reaches the metre it lies in is asked; the plain question,
        of every outline in the order they are painted, is written here."""
        look = _js("02h-groundlook.js")
        got = run_node(_NUMBERS + "const SURFACE_LOOK = { lawn: { rank: 0 }, bed: { rank: 2 }, path: { rank: 5 }, custom: { rank: 1 }, under: { rank: -3 } };\n"
                       + "".join(_function(_js("02d-kinds.js"), n) for n in ("_inRing", "byMetre", "inRingOf")) + _function(_js("02c-site.js"), "openGround") + _function(look, "_gdLies")
                       + _function(look, "_gdTopAt") + """
const ring = (x, y, r, n) => Array.from({ length: n }, (_, i) => { const a = 2 * Math.PI * i / n, k = r * (0.5 + chance()); return [x + k * Math.cos(a), y + k * Math.sin(a)]; });
const kinds = ['lawn', 'bed', 'path', 'nobody knows', 'under'], at = () => 20 * chance() - 10;
const surfaces = Array.from({ length: 60 }, (_, i) => ({ kind: kinds[i % 5], ring: ring(at(), at(), 1 + 3 * chance(), 3 + i % 9) })), buildings = [{ kind: 'house', ring: ring(1, 1, 3, 6) }, { kind: 'canopy', ring: ring(-4, -4, 3, 6) }];
surfaces.push({ kind: 'bed', ring: [] }, { kind: 'bed' });
const sc = { surfaces, buildings }, lies = _gdLies(sc);
const plain = (x, y) => {
  if (buildings.some((b) => b.kind !== 'canopy' && _inRing(x, y, b.ring))) return null;
  let best = null, r = -1;
  surfaces.forEach((s, i) => { const k = (SURFACE_LOOK[s.kind] || SURFACE_LOOK.custom).rank + i * 1e-3; if (s.ring && s.ring.length > 2 && k > r && _inRing(x, y, s.ring)) { r = k; best = s.kind; } });
  return best;
};
let differ = 0; const seen = {};
for (let i = 0; i < 8000; i++) { const x = at(), y = at(), a = plain(x, y); seen[a] = (seen[a] || 0) + 1; if (a !== _gdTopAt(lies, x, y)) differ++; }
console.log(JSON.stringify({ differ, seen }));""")
        self.assertEqual(got["differ"], 0)
        self.assertGreater(min(got["seen"][k] for k in ("lawn", "bed", "path", "null")), 50, "the places asked about are of every kind")
        self.assertNotIn("under", got["seen"])


    def test_a_trees_twigs_worked_out_late_are_worked_out_the_same(self):
        """Where flowers and fruit may go on a tree is asked of few of a wood's
        trees. Until it is, its twigs are numbers in a row, which a thread hands
        over without copying; what is asked for is then what it always was."""
        woody = _js("03d-woody.js")
        got = run_node(_NUMBERS + "".join(_function(_js("03c-leafy.js"), n) for n in ("_lbLen2", "_lbLen")) + _function(_js("01b-surface.js"), "_lcg")
                       + "".join(_function(woody, n) for n in ("woodyEnds", "woodySites", "woodyTwigs", "woodySays")) + """
const at = () => 3 * chance() - 1.5, three = () => [at(), Math.abs(at()), at()], pts = Array.from({ length: 300 }, three);
const feet = pts.map((q, i) => { const f = three(); if (i % 3) Object.assign(f, { root: three(), T: three(), N: three() }); return f; });
const P = { R: 1.5, H: 1.7 }, geo = { userData: {} };
woodyTwigs(geo, P, pts, feet, 0.7, 0.6, 0.3);
const asked = (n, d) => 'value' in Object.getOwnPropertyDescriptor(d, n), early = asked('sites', geo.userData) || asked('crown', geo.userData);
const sent = { twigs: structuredClone(geo.userData.twigs, { transfer: [geo.userData.twigs.at.buffer] }) }; woodySays(sent);
const plain = { sites: woodySites(P, pts, feet, 0.7, 0.6, 0.3), crown: woodyEnds(P, pts, 0.7, 0.6, 0.3) };
const same = ['sites', 'crown'].map((n) => JSON.stringify(sent[n]) === JSON.stringify(plain[n]));
console.log(JSON.stringify({ early, same, late: asked('sites', sent), once: sent.sites === sent.sites, n: [plain.sites.length, plain.crown.length] }));""")
        self.assertEqual((got["early"], got["same"], got["late"], got["once"]), (False, [True, True], True, True))
        self.assertGreater(min(got["n"]), 50)


#: The thread's script and all it loads, where there is no page: ``thread()`` is its world.
_THREAD = r"""
const vm = require('vm'), fs = require('fs'), path = require('path');
const thread = async () => {
  const html = %s, core = await import(%s), box = { console, performance, Math, setTimeout };
  box.self = box; vm.createContext(box);
  const run = (f) => vm.runInContext(fs.readFileSync(path.join(html, f), 'utf8'), box, { filename: f });
  const list = { window: {}, navigator: {}, location: { search: '' } }; vm.createContext(list); vm.runInContext(fs.readFileSync(path.join(html, 'scene3d/chunks.js'), 'utf8'), list);
  run('scene3d_thread.js'); box.THREE = core; for (const f of list.window.SCENE3D_THREAD) run(f);
  return box;
};
""" % (json.dumps(str(HTML)), json.dumps((HTML / "vendor" / "three" / "three.core.js").as_uri()))


@skip_without_node
class WhatIsShownMeanwhile(unittest.TestCase):
    """28h-quick.js: what is on the screen while a scene is on its way."""

    def test_on_a_slow_card(self):
        js = (HTML / "scene3d" / "28h-quick.js").read_text(encoding="utf-8")
        code = "\n".join([re.search(r"^const QUICK = \{.*?^\};", js, re.S | re.M).group(0)]
                         + [re.search(r"^function %s\(.*?(?:\}$|^\})" % name, js, re.S | re.M).group(0) for name in ("yardComes", "oldFrameEvery")])
        got = run_node(code + """
console.log(JSON.stringify({ quick: [yardComes(5, 900), yardComes(60, 900)], slow: yardComes(5, 9000),
  every: [oldFrameEvery(16, false, 0), oldFrameEvery(40, true, 0), oldFrameEvery(300, false, 0), oldFrameEvery(300, true, 0), oldFrameEvery(9000, true, 0)],
  itself: [oldFrameEvery(16, false, 28), oldFrameEvery(16, false, 90), oldFrameEvery(16, false, 200), oldFrameEvery(300, true, 200), oldFrameEvery(9000, true, 4000)] }));""")
        self.assertEqual(got["quick"], [False, True], "a yard with little left waits for it, where that is soon")
        self.assertTrue(got["slow"], "and is shown where the little is slow")
        self.assertEqual(got["every"][0], 0, "a card that keeps up draws the old month all the while")
        self.assertEqual(got["every"][1], 400)
        self.assertEqual(got["every"][2:4], [1200, 1200], "one that does not has the new one to draw")
        self.assertEqual(got["every"][4], 2500, "and still it does not look as if it had stopped")
        self.assertEqual(got["itself"], [0, 0, 600, 1200, 48000],
                         "unless the frame itself is what it is long over: the new month has two thirds of its time, and more of a very slow one's")

    def test_a_card_that_is_busy_is_not_a_slow_one(self):
        """How long it is over a frame of what stands is asked of the card
        itself. What it was handed before that, the pictures of the plants that
        are to come, was counted in at first: any card that was behind with
        those was taken for a slow one, was drawn the old picture less often
        and was given a whole month in one frame, and the page stood for it.
        Here a card that does one thing after another, and a page that may be
        two frames ahead of it."""
        from tests.test_kept_months import _part      # (which imports this module)
        code = _part("28h-quick.js", "const _qkOld = ", "function _qkOldTook(", "function _qkOldBegins(", "function _qkOldLooks(", "function _qkOldWaits(")
        got = run_node("""
let now = 1000, free = 0, fences = 0, _viewNo = 0, _livelyTill = 0, _qkDrawn = -1e9, _qkWatch = null;
Object.defineProperty(globalThis, 'performance', { value: { now: () => now } });
const give = (ms) => { free = Math.max(free, now) + ms; };
const gl = { SYNC_STATUS: 1, SIGNALED: 2, fenceSync: () => { fences++; return { at: free }; }, deleteSync: (f) => { if (f) fences--; }, getSyncParameter: (f) => (now >= f.at ? 2 : 0), flush() {} };
const renderer = { getContext: () => gl }, timers = [], drawn = [0, 0];
globalThis.setTimeout = (fn, ms) => { timers.push([now + Math.max(1, ms), fn]); };
// What the page does until `t`: whatever it has been told to do by then.
const until = (t) => { for (;;) { timers.sort((a, b) => a[0] - b[0]); if (!timers.length || timers[0][0] > t) break; const [at, fn] = timers.shift(); now = Math.max(now, at); fn(); } now = Math.max(now, t); };
""" + code + """
// `pictures` ms of them whenever it has done the last, `work` ms of the page's own, and a frame it is `own` ms over.
const turns = (n, pictures, work, own, held) => { const most = []; for (let i = 0; i < n; i++) {
    until(Math.max(Math.floor(now / 16) * 16 + 16, drawn[drawn.length - 2])); now += work;
    if (pictures && free <= now) give(pictures);
    if (!_qkOldWaits(now, false, 0)) { give(own); _viewNo++; drawn.push(free); if (held) now = free; }
    most.push(_qkOldTook()); }
  const now3 = most.slice(-Math.ceil(n / 3)); return [Math.min(...now3), Math.max(...now3)].map(Math.round); };
const out = { quick: turns(60, 0, 4, 8), behind: turns(200, 900, 4, 8), working: turns(60, 0, 90, 8), slow: turns(30, 0, 4, 1500), both: turns(30, 900, 4, 1500), held: turns(30, 900, 4, 1500, true), quick_again: turns(60, 0, 4, 8) };
// It is over: ten minutes in which nobody asks, and the next.
until(now + 6e5); out.after = _qkOldTook(); turns(3, 0, 4, 8); out.next = _qkOldTook(); until(now + 1000);
turns(1, 0, 4, 900); until(now + 2000); out.once = _qkOldTook(); turns(1, 0, 4, 8); until(now + 1000);
// One that was let through and not drawn, for its programs were on their way; and the card is taken away in the middle of one.
_qkOldWaits(now, false, 0); until(now + 1000); out.undrawn = [_qkOldTook(), !!_qkOld.first]; out.fences = fences;
_qkOldWaits(now, false, 0); give(5000); _viewNo++; until(now + 100); _qkOld.first = _qkOld.sync = null; until(now + 1000); out.gone = [_qkOldTook(), timers.length];
console.log(JSON.stringify(out));""")
        self.assertLess(got["quick"][1], 20)
        self.assertLess(got["behind"][1], 20, "it is behind with the pictures, and over a frame it is as quick as before")
        self.assertLess(got["working"][1], 100, "nor is it slow for what the page does")
        for name in ("slow", "both"):
            with self.subTest(name):
                self.assertTrue(1480 < got[name][0] <= got[name][1] < 1520, got)
        self.assertGreater(got["held"][0], 1480, "one that holds up the page itself, which cannot ask it then, is slow")
        self.assertLess(got["quick_again"][1], 20)
        self.assertTrue(got["after"] < 20 and got["next"] < 20, "and ten minutes with nothing on its way are no frame")
        self.assertLess(got["once"], 20, "a frame that took long once says nothing of the next")
        self.assertTrue(got["undrawn"][0] < 20 and not got["undrawn"][1], "nor is one that was not drawn")
        self.assertEqual(got["fences"], 0, "none of them is left behind")
        self.assertTrue(got["gone"][0] < 20 and not got["gone"][1], "and of a card that is gone nothing more is asked")


@skip_without_node
class HowOftenAFrameIsDrawn(unittest.TestCase):

    def test_as_evenly_as_the_screen_ticks(self):
        """A frame can only be shown on a tick of the screen. Until V4.86 the
        loop let one through after 33.33 ms or 16.67, which is two ticks of the
        commonest screen or one, to the microsecond: chance decided, a quiet
        view had 23 uneven frames a second and a walk 38, on any computer."""
        modes = _js("08-modes.js")
        rule = modes[modes.index("const PACE = {"):modes.index("let _lastFrame = 0")]
        ask = _NUMBERS + rule + """
const out = {};
for (const hz of [50, 59.94, 60, 72, 75, 90, 100, 120, 143.86, 144, 165, 200, 240]) out[hz] = [true, false].map((lively) => {
  // Each tick a fifth of a millisecond early or late, as a browser says them.
  const ticks = []; let last = 0, at = 0;
  for (let i = 1; i < 6000; i++) { const t = i * 1000 / hz + 0.4 * (chance() - 0.5); if (frameDue(t - last, lively)) { ticks.push(i - at); last = t; at = i; } }
  return [Math.min(...ticks), Math.max(...ticks), hz / ticks[0]];
});
console.log(JSON.stringify(out));"""
        for hz, (lively, quiet) in run_node(ask).items():
            with self.subTest(screen=hz):
                self.assertEqual((lively[0], quiet[0]), (lively[1], quiet[1]),
                                 "the same number of ticks from each frame to the next")
                self.assertGreaterEqual(lively[2], min(50, float(hz)), "while something is moved")
                self.assertTrue(24 <= quiet[2] <= 40, quiet)
        # What it was, asked the same way: so that this would have seen it.
        was = run_node(ask.replace("lively: 9.5,", "lively: 16.67,").replace("quiet: 26,", "quiet: 33.33,"))
        self.assertNotEqual(was["60"][0][0], was["60"][0][1])
        self.assertNotEqual(was["60"][1][0], was["60"][1][1])


@skip_without_node
class WhatAThreadLoads(unittest.TestCase):
    """``html/scene3d_thread.js`` with the chunks that ``chunks.js`` names for it."""

    #: chunks.js as a page runs it, with nothing of a page.
    LIST = "const window = {}, navigator = {}, location = { search: '' };\n"

    def test_the_chunks_are_the_viewers_own_in_the_viewers_order(self):
        got = run_node(self.LIST + _js("chunks.js") + "\nconsole.log(JSON.stringify(window.SCENE3D_THREAD));")
        names = [f.split("/")[-1] for f in got]
        self.assertGreater(len(names), 40)
        self.assertEqual(names, [c for c in _chunks() if c in set(names)], "each is listed, and none is loaded before what it stands on")
        for name in ("15j-byhand.js", "22k-woodyparts.js", "02g-ground.js", "03d-woody.js", "28gc-aheadwoody.js"):
            self.assertIn(name, names)
        for name in ("01-core.js", "05-flowers.js", "28g-ahead.js"):
            self.assertNotIn(name, names, "it wants a page")

    def test_as_many_threads_as_the_machine_has_room_for(self):
        ask = lambda cores, gb: run_node(  # noqa: E731
            "const window = {}, navigator = { hardwareConcurrency: %d, deviceMemory: %d }, location = { search: '' };\n" % (cores, gb)
            + _js("chunks.js") + "\nconsole.log(window.SCENE3D_THREADS);")
        self.assertEqual([ask(1, 4), ask(2, 4), ask(4, 8), ask(8, 8), ask(16, 8), ask(16, 4)], [1, 1, 3, 5, 6, 3])

    def test_it_works_where_there_is_no_page(self):
        """A thread has no ``document`` and no graphics card. The chunks it
        loads must not ask for one as they load, nor for what it is asked to do."""
        got = run_node(_THREAD + r"""
(async () => {
  const box = await thread();
  const does = (m) => vm.runInContext('THREAD_DOES', box)[m.what](m), n = (x) => (x && x.length ? x.length : 0);
  const plant = does({ what: 'plant', model: 'achillea borealis', stage: 'bloom', v: 0, lod: 2, H: 0.5, W: 0.4, shape: true });
  const P = vm.runInContext("WOODY_MODELS['dasiphora fruticosa'].parts[0]", box), stage = String(P.stage).match(/'([a-z]+)'/)[1];
  const part = does({ what: 'plant', model: 'dasiphora fruticosa', part: P.name, kind: '', stage: stage, v: 0, lod: 2, H: P.len, W: P.wid });
  const bark = does({ what: 'bark', name: Object.keys(vm.runInContext('BARK_SHEETS', box))[0] });
  const ground = does({ what: 'ground', kind: 'lawn' });
  const gives = vm.runInContext('threadGives', box)(plant, new Set()).size;
  console.log(JSON.stringify({ plant: n(plant.leaf.attrs[0][1]), bent: !!plant.shape, part: Object.keys(part).length, bark: Object.keys(bark || {}).length, ground: !!ground, gives, page: typeof box.document }));
})().catch((e) => { console.error(e); process.exit(1); });
""")
        self.assertGreater(got["plant"], 500)
        self.assertTrue(got["bent"])
        self.assertGreater(got["part"], 0)
        self.assertGreater(got["bark"], 0)
        self.assertTrue(got["ground"])
        self.assertGreater(got["gives"], 4, "its arrays are handed over, and not copied")
        self.assertEqual(got["page"], "undefined")

    @slow("every shape of every plant made by hand, twice over")
    def test_a_shape_is_its_own_whatever_was_built_before_it(self):
        """What a builder keeps beside it, the kind it is building and the like,
        is still there for the next. A poplar's catkins in flower never said
        where their twig began, and stood where the last willow twig of the
        winter had left it, up to 14 cm along (V4.62 to V4.85). Which was the
        last is a matter of luck once threads build them. So each is built twice,
        in the models' order and in one shuffled (the same every run: backwards
        is no good, a poplar then follows twigs that leave nothing behind)."""
        from tests.test_woody_parts import STAGES, _catalogue, _months
        months = {name: _months(row) for name, row in _catalogue().items()}
        got = run_node(_THREAD + r"""
(async () => {
  const box = await thread(); box.MONTHS = %s; box.WORDS = %s;
  console.log(vm.runInContext(`(() => {
    let died = false; diedBack = () => died;                  // (what a stage asks the page's 01d-season.js)
    const year = (of, name, kind) => {
      const all = new Set((String(of.stage).match(/'[a-z]+'/g) || []).map((s) => s.slice(1, -1)).filter((s) => WORDS.indexOf(s) >= 0));
      for (let month = 1; month <= 12; month++) for (const look of ['green', 'bare']) for (died of [false, true]) all.add(of.stage(Object.assign({ opacity: 1, season: { look } }, MONTHS[name]), month, kind));
      all.delete(''); return all;
    };
    const jobs = new Map(), add = (name, make) => jobs.set(name, make);
    for (const name in HAND_MODELS) { const m = HAND_MODELS[name]; for (const stage of year(m, name)) add([name, stage].join(' '), () => handArrays(m, stage, 0, 1, 0.62, 0.37)); }
    for (const name in WOODY_MODELS) for (const part of WOODY_MODELS[name].parts) for (const kind of WOODY_MODELS[name].kinds || ['']) for (const stage of year(part, name, kind)) {
      const as = part.alike && part.alike.indexOf(stage) >= 0 ? '' : kind, kit = _wpKit(WOODY_MODELS[name], part, as);
      for (let v = 0; v < (part.variants || 1); v++) add([name, part.name, as, stage, v].join(' '), () => handArrays(kit, stage, v, 1, part.len, part.wid));
    }
    const said = (make) => { let h = 2166136261; const made = make(); for (const body of HAND_PARTS) if (made[body]) for (const [, list] of made[body].attrs.concat([['index', made[body].index]]))
      { const v = new Uint32Array(list.buffer.slice(list.byteOffset, list.byteOffset + (list.byteLength & ~3))); for (let i = 0; i < v.length; i++) h = Math.imul(h ^ v[i], 16777619); h = Math.imul(h ^ list.length, 16777619); } return h; };
    const names = [...jobs.keys()], once = {}, again = {};
    const mixed = names.slice(), chance = mulberry32(86); for (let i = mixed.length - 1; i > 0; i--) { const j = Math.floor(chance() * (i + 1)); [mixed[i], mixed[j]] = [mixed[j], mixed[i]]; }
    for (const n of names) once[n] = said(jobs.get(n));
    for (const n of mixed) again[n] = said(jobs.get(n));
    return JSON.stringify({ n: names.length, differ: names.filter((n) => once[n] !== again[n]) });
  })()`, box));
})().catch((e) => { console.error(e); process.exit(1); });
""" % (json.dumps(months), json.dumps(sorted(STAGES - {""}))))
        self.assertGreater(got["n"], 900)
        self.assertEqual(got["differ"], [])

    def test_the_two_it_brings_itself_are_the_pages(self):
        """The random numbers a plant is grown by, and a plant's own number: a
        thread cannot load 01-core.js, which makes the page's canvas."""
        thread, page = (HTML / "scene3d_thread.js").read_text(encoding="utf-8"), _js("01-core.js")
        ask = """
const r = mulberry32(8607), out = [];
for (let i = 0; i < 200; i++) out.push(r());
console.log(JSON.stringify(out.concat([null, 0, -7, 12, 'a plant', 'Ä 1', ''].map(hashPid))));"""
        both = [run_node(_function(code, "mulberry32") + _function(code, "hashPid") + ask) for code in (thread, page)]
        self.assertEqual(both[0], both[1])


#: One whose heads are the general layer's simple ones, which shine by night (html/scene3d/05-flowers.js
#: lightBlooms), and stays so when a hand makes a model of it (``by_rule``, 15j-byhand.js).
_SIMPLE = "Giant Wild Rye"

#: What both pages of the live test have: a wait, and what a scene was built of. Every
#: mesh of it, in the order they are drawn: its shape's numbers, where its plants
#: stand, their colours. Without what the eye chooses (which are near enough to be
#: drawn whole, which side of a far one is shown), for the two pages look from
#: different places.
_BUILT = """
const pictured = () => until(() => !lateDue(), 'the pictures it stood without');      // (28o-late.js)
const get = async (name) => { const sc = await (await fetch('/__yard/' + name + '.json')).json(); sc.ease_growth = false; return sc; };
const until = (ok, what, ms) => new Promise((yes, no) => {
  const t0 = performance.now(), look = () => { let is = false; try { is = ok(); } catch (e) { return no(e); }
    if (is) yes(Math.round(performance.now() - t0)); else if (performance.now() - t0 > (ms || 240000)) no(new Error('waited too long for ' + what)); else setTimeout(look, 4); };
  look();
});
const hash = (a) => { let h = 2166136261 >>> 0; const v = new Uint8Array(a.buffer, a.byteOffset, a.byteLength); for (let i = 0; i < v.length; i++) h = Math.imul(h ^ v[i], 16777619) >>> 0; return h + ':' + a.length; };
const built = () => {
  const out = [];
  designGroup.traverse((m) => {
    if (!m.geometry || /^(hand_near|part_near|part_twig|bloom_near|blades|loose:\\w+)$/.test(m.userData.part || m.name || '')) return;
    const g = m.geometry, row = [m.userData.part || m.name || m.type, m.count || 1, m.renderOrder, m.castShadow, m.receiveShadow, m.position.toArray().join()];
    if (g.index) row.push('index ' + hash(g.index.array));
    for (const n of Object.keys(g.attributes).sort()) if (n !== 'aGone' && n !== 'aView') row.push(n + ' ' + hash(g.attributes[n].array || g.attributes[n].data.array));
    if (m.instanceMatrix) row.push('at ' + hash(m.instanceMatrix.array));
    if (m.instanceColor) row.push('colours ' + hash(m.instanceColor.array));
    out.push(row.join(' | '));
  });
  return out;
};
// The light a scene stands in: all that its hour decides, to the last bit.
const lit = () => {
  const c = sun.shadow.camera, seen = (o) => !!(o && o.visible), of = (v) => (v && v.toArray ? v.toArray() : v);
  return [['sun', sun.color, sun.position, sun.target.position, sun.intensity], ['sky', hemi.color, hemi.groundColor, hemi.intensity],
          ['shadows', c.left, c.right, c.top, c.bottom, c.near, c.far], ['air', scene.fog.color, renderer.toneMappingExposure],
          ['dome', ...Object.keys(skyU).map((k) => skyU[k].value)], ['moon', seen(moonMesh), 'stars', seen(starField), 'night', sceneNight],
          ['flowers', _simpleBlooms.length, ..._simpleBlooms.map((m) => m.geometry.attributes.position.getX(1) + ' ' + m.material.blending)]].map((row) => JSON.stringify(row.map(of)));
};
const lightOf = (sc) => ({ sun: sc.sun, is_night: sc.is_night });
// What is in each kept picture, read back off the graphics card: its colours, and which way each leaf faces.
const pictures = () => {
  const out = {};
  for (const [what, kept] of [['plant', _HAND_CARDS], ['part', _WP_SHEETS], ['branch end', _SPRIG_LOOKS]])
    for (const [key, c] of kept) { const p = c.pic || c; if (p.map) out[what + ' ' + key] = hash(handPhotoPixels(p.map)) + ' ' + hash(handPhotoPixels(p.faces)); }
  return out;
};
permaAdaptHold(); permaSetQuality(1);
"""

#: The viewer as the app opens it: its threads started with it, a yard offered.
_OFFERED = _BUILT + """
const told = { shown: 0, room: [] }, out = {}, gl = renderer.getContext();
_bridge = { sceneShown: () => told.shown++, sceneForeseen: (room) => told.room.push(room) };
// Every program the driver is given, by its text.
const given = []; { const link = gl.linkProgram; gl.linkProgram = function (p) { given.push((gl.getAttachedShaders(p) || []).map((s) => gl.getShaderSource(s)).join('~')); return link.call(gl, p); }; }
const text = document.getElementById('hud'), stands = () => designGroup && plantsGroup ? plantsGroup.children.length : -1, asked = () => _ahNo;
const shown = async (what, ms) => { const n = told.shown; return until(() => told.shown > n && !_qkOffer, what, ms); };

// 1. A window just opened: the yard first, and what wants its plants waits for them.
const all = {}; for (const name of ['july', 'july_evening', 'july_night', 'august', 'september', 'october', 'october_noon', 'november']) all[name] = await get(name);
const july = all.july, later = all.july_evening, noon = all.october_noon, november = all.november, first = shown('the first yard');
// (Its plants are held back until it has been looked at. On a busy machine the threads had all of them before the page
// drew its second frame, and a yard with nothing left to wait for is not shown without them: V4.90's run on GitHub.)
const stepped = aheadStep; aheadStep = (plan, ...more) => { stepped(plan, ...more); plan.moved = performance.now(); return false; };
permaOfferScene(july);
permaLookAtPlant(july.plants[0]);
out.waits = _qkAfter.length;
await until(() => _qkStandsBare(), 'the yard without its plants');
out.bare = { says: text.textContent, plants: stands(), offered: !!_qkOffer, build: HAND_ASKS.build, busy: quickBusyAt() === Infinity };
// The hour moved while they are on their way: the light at once, the plants of that hour when they come.
permaOfferScene(later);
out.light = { sun: JSON.stringify(lastSceneObj.sun) === JSON.stringify(later.sun), still: _qkStandsBare(), again: HAND_ASKS.build - out.bare.build };
aheadStep = stepped;
await first;
out.first = { says: text.textContent, plants: stands(), builds: HAND_ASKS.build - out.bare.build, scene: lastSceneObj === later, waits: _qkAfter.length,
              threads: _ahThreads && _ahThreads.length, asked: asked(), wrong: [..._ahWrong] };
out.july = built(); out.july_pictures = pictures();

// 1b. The light alone (the window's way of saying another hour): on into the night, and back to the day; and from hour to hour the sun goes along.
const light = (sc) => { permaMoveLight(lightOf(sc)); landLight(); return { lit: lit(), built: built() }; };
{ const n = HAND_ASKS.build, g = designGroup;
  out.night = light(all.july_night); out.day = light(later);
  permaMoveLight(lightOf(july));
  const from = lit()[0], t0 = performance.now(); let between = 0;
  await until(() => { if (lit()[0] !== from && _qkGlide) between++; return !_qkGlide; }, 'the sun');
  out.glide = { moved: lit()[0] !== from, between: between, ms: performance.now() - t0, says: JSON.stringify(lastSceneObj.sun) === JSON.stringify(july.sun) };
  permaMoveLight(lightOf(later)); permaSnapshot(64); out.picture = lit();          // (a picture is of the hour it was asked for)
  out.still_there = designGroup === g && HAND_ASKS.build === n; }

// 1c. Every dot of the canvas is solid when a frame has been drawn: the page behind it is seen through none (01-core.js, closeTheCanvas).
{ const frame = () => { renderer.render(scene, camera); const px = new Uint8Array(4 * gl.drawingBufferWidth * gl.drawingBufferHeight); gl.readPixels(0, 0, gl.drawingBufferWidth, gl.drawingBufferHeight, gl.RGBA, gl.UNSIGNED_BYTE, px); return px; };
  const soft = (px) => { let n = 0; for (let i = 3; i < px.length; i += 4) if (px[i] !== 255) n++; return n; }, cure = closeTheCanvas;
  permaShowView('whole'); frame();
  const now = frame(); closeTheCanvas = () => {}; const was = frame(); closeTheCanvas = cure;
  let other = 0; for (let i = 0; i < now.length; i++) if (i % 4 !== 3 && now[i] !== was[i]) other++;
  out.canvas = { now: soft(now), was: soft(was), other: other, dots: now.length / 4, cleared: renderer.getClearAlpha() }; }

// 2. A slider dragged through three months builds the last. (As if the driver compiled beside the page, and took nine looks.)
const plainly = programsToCome; let looks = 0; programsToCome = () => (looks < 9 ? ++looks : 0);
const fringe = () => { let g = null; designGroup.traverse((m) => { if (m.name === 'fringe') g = m.geometry; }); return g; }, grass = fringe();
let freed = 0; grass.addEventListener('dispose', () => freed++);
let from = HAND_ASKS.build, group = designGroup, done = shown('October');
for (const m of ['august', 'september', 'october']) { permaOfferScene(all[m]); await until(() => !_qkOffer || _qkOffer.plan, 'a plan'); out[m] = designGroup === group; }
await done;
out.dragged = { builds: HAND_ASKS.build - from, month: lastSceneObj.month };
out.looks = looks; programsToCome = plainly;
{ const sc = lastSceneObj; out.fringe = { kept: fringe() === grass && fringeOf(sc).lawn === grass && !freed };      // (and another yard's is another)
  out.fringe.another = fringeOf(Object.assign({}, sc, { surfaces: sc.surfaces.slice(1) })).lawn !== grass && freed === 1; fringeOf(sc); }
out.counted = Number.isFinite(quickBusyAt());

// 3. Another hour of it: the light, and nothing is built.
from = HAND_ASKS.build; group = designGroup; done = told.shown;
permaOfferScene(noon);
out.hour = { builds: HAND_ASKS.build - from, same: designGroup === group, sun: lastSceneObj === noon, told: told.shown - done };

// 3b. What the month after needs, found out a step to a frame, is what is found out at once.
{ const far = [_ahSince, _ahFar], queue = _ahQueue;
  const find = (ms) => { _ahQueue = []; const p = aheadPlan(november, true); let n = 0; while (p.steps) { _ahFind(p, ms); n++; }
    return { n: n, needs: p.geos.concat(p.page).map((j) => j.key), asked: _ahQueue.map((j) => j.key), first: _ahQueue.map((j) => j.first) }; };
  const slow = find(-1), once = find(Infinity);
  out.found = { steps: [slow.n, once.n], needs: slow.needs.length, same: JSON.stringify([slow.needs, slow.asked]) === JSON.stringify([once.needs, once.asked]),
                asked: slow.asked.length, twice: slow.asked.length - new Set(slow.asked).size, first: slow.first.every((f, i) => !i || slow.first[i - 1] >= f) };
  const p = aheadPlan(november, false); out.found.before = !_ahQueue.length && !!p.steps; _ahFind(p, Infinity); out.found.mine = _ahQueue.every((j) => !j.quiet);
  [_ahSince, _ahFar] = far; _ahQueue = queue; }

// 4. The month after, made ready while nobody asks for it, and then there.
permaForesee(november);
await until(() => told.room.length, 'November made ready');
const had = [HAND_PHOTO.taken, asked()];
out.ready = { room: told.room.slice(), stands: lastSceneObj.month };
{ const set = window.permaSetScene; let by = null; window.permaSetScene = function () { by = [HAND_PHOTO.taken - had[0], asked() - had[1]]; return set.apply(this, arguments); };
  done = shown('November'); permaOfferScene(november); await done; window.permaSetScene = set;
  out.then = { taken: by[0], asked: by[1], month: lastSceneObj.month }; }
await pictured();
out.november = built();

// 5. No program is put together twice.
out.programs = { given: given.length, texts: new Set(given).size, held: permaQuick().programs };

// 6. The graphics card taken away, and given back.
const before = pictures(), el = renderer.domElement, ext = gl.getExtension('WEBGL_lose_context'), on = (n) => new Promise((ok) => el.addEventListener(n, () => setTimeout(ok, 0), { once: true }));
let went = on('webglcontextlost'); ext.loseContext(); await went;
out.gone = { kept: _HAND_CARDS.size + _WP_SHEETS.size, stands: !!designGroup };
done = shown('the yard again', 90000); went = on('webglcontextrestored'); ext.restoreContext(); await went;
try { await done; } catch (e) { out.back = { never: String(e) }; return out; }
const after = pictures(), worn = Object.keys(after);          // (what the yard wears that stands: the other months' are not taken again)
// (three.js gives last month's buffers back by names the new card never had, and is refused: nothing is lost by it.)
while (gl.getError()) { /* read */ }
for (let i = 0; i < 3; i++) renderer.render(scene, camera);
out.back = { built: built(), pictures: worn.length, other: worn.filter((k) => before[k] !== after[k]), wrong: gl.getError() };

// 7. What the browser drops behind three.js's back (01-core.js, sayDepthAgain): before a frame, and among its shadows.
const lost = () => { gl.disable(gl.DEPTH_TEST); gl.depthMask(false); gl.disable(gl.CULL_FACE); gl.frontFace(gl.CCW); };
let casts = 0, lose = 0; scene.traverse((o) => { if (o.castShadow) o.onAfterShadow = () => { if (++casts === lose) lost(); }; });
const drawn = () => { const px = new Uint8Array(4 * gl.drawingBufferWidth * gl.drawingBufferHeight); casts = 0; castsAgain();
  renderer.render(scene, camera); gl.readPixels(0, 0, gl.drawingBufferWidth, gl.drawingBufferHeight, gl.RGBA, gl.UNSIGNED_BYTE, px); return px; };
const apart = (a, b) => { let n = 0; for (let i = 0; i < a.length; i += 4) if (a[i] !== b[i] || a[i + 1] !== b[i + 1] || a[i + 2] !== b[i + 2]) n++; return n; };
const right = drawn(), says = sayDepthAgain;
sayDepthAgain = () => {}; lost(); const unsaid = drawn(); sayDepthAgain = says;
lost(); const before_it = drawn(); lose = casts; const among = drawn();
let nth = 0; sayDepthAgain = () => { if (!nth++) says(); }; const half = drawn(); sayDepthAgain = says;     // (said at the frame's start alone)
out.depth = { shadows: lose, unsaid: apart(right, unsaid), before: apart(right, before_it), among: apart(right, among), half: apart(right, half), again: (lose = 0, apart(right, drawn())) };

// 8. A slow machine's plainer shadows (28-adapt.js) are every program again.
let rung = ''; for (let i = 0; i < 5 && rung !== 'shadows'; i++) rung = permaAdaptStep(1);
out.eased = { rung: rung, asked: programsWanted(), busy: quickBusyAt() === Infinity };
await until(() => !programsWanted(), 'plainer shadows');
return out;
"""

#: The same scenes built at once, one after another, as a probe or a still builds them.
_AT_ONCE = _BUILT + """
const out = { level: [] }, take = handPhotograph;
// (In one photograph, too, which of two kinds of thing level with each other is seen is said.)
handPhotograph = function (meshes) {
  const at = new Map();
  for (const m of meshes) { const had = at.get(m.renderOrder); if (had && had !== m.material) out.level.push(had.customProgramCacheKey() + ' and ' + m.material.customProgramCacheKey()); at.set(m.renderOrder, m.material); }
  return take.apply(this, arguments);
};
permaSetScene(await get('july_night')); out.night = { lit: lit(), built: built() }; out.evening_pictures = pictures();
permaSetScene(await get('november')); out.november = built(); out.after_a_night = lit()[5];
// And of what is drawn whole, close to.
const near = lastSceneObj.plants.filter((p) => p.common_name.startsWith('Creeping Juniper') || p.common_name.startsWith('Harebell'));
out.order = [];
for (const p of near) {
  permaLookAtPlant(p, { ease: false }); camera.position.set(p.x + 1, 1, -p.y + 1); camera.updateMatrixWorld(); handNearNow(); woodyPartsNow(); bladesNow();
  for (const b of _hand.buckets) for (const part of HAND_PARTS) for (const of of [b.far, b.near]) if (of && of[part]) out.order.push(['plant', part, of[part].renderOrder]);
  scene.traverse((m) => { if (/^part_(near|twig)$/.test(m.userData.part)) out.order.push(['part', m.userData.partBody || 'twig', m.renderOrder]); });
}

permaSetScene(await get('july_evening')); out.evening = built(); out.day = { lit: lit(), built: out.evening };

// A material's name says which parts its program's text has: one name, one text, and no
// two texts that differ only in their numbers (html/scene3d/01b-surface.js).
const lib = (m) => THREE.ShaderLib[m.isMeshStandardMaterial ? 'physical' : m.isMeshLambertMaterial ? 'lambert' : m.isMeshBasicMaterial ? 'basic' : ''];
const names = new Map(), bare = new Map(), look = (m) => {
  if (!m || m.isShaderMaterial || !lib(m)) return;
  const s = { uniforms: {}, defines: {}, vertexShader: lib(m).vertexShader, fragmentShader: lib(m).fragmentShader };
  m.onBeforeCompile(s, renderer);
  const name = m.type + ' ' + m.customProgramCacheKey(), code = s.vertexShader + '~' + s.fragmentShader, plain = m.type + ' ' + code.replace(/\\b\\d+\\.?\\d*(e-?\\d+)?\\b/g, '#');
  for (const [map, key, value] of [[names, name, code], [bare, plain, code]]) { if (!map.has(key)) map.set(key, new Set()); map.get(key).add(value); }
};
let n = 0;
for (const key in HAND_MODELS) for (const part of HAND_PARTS) for (const surf of ['', 'hairy', 'waxy', 'glossy']) { const m = handMaterial(part, surf, false, HAND_MODELS[key]); look(m); look(_hdPhotoMaterial(part, surf, HAND_MODELS[key])); n++; }
scene.traverse((o) => { for (const m of [].concat(o.material || [])) { look(m); n++; } });
out.materials = { looked: n, names: names.size, twice: [...names].filter(([, t]) => t.size > 1).map(([k]) => k), numbers: [...bare].filter(([, t]) => t.size > 1).map(([k]) => k.slice(0, 60)) };
return out;
"""

#: The page that opens the viewer in a frame, runs a script in it once it has all come, and says what it found.
_PAGE = """<!doctype html><meta charset="utf-8"><title>live</title><style>html,body{margin:0}iframe{border:0;display:block}</style>
<iframe id="f" width="480" height="320" src="scene3d.html%s"></iframe><script>
(async () => {
  const say = (x) => fetch('/__said', { method: 'POST', body: JSON.stringify(x) }), f = document.getElementById('f'), errors = [];
  try {
    await new Promise((ok) => f.addEventListener('load', ok));
    const w = f.contentWindow, wants = ['permaOfferScene', 'permaForesee', 'permaSetScene', 'permaAdaptHold', 'permaSetQuality', 'permaLookAtPlant', 'permaQuick', 'permaModelsReady', 'moveCamera'];
    w.addEventListener('error', (e) => errors.push(String(e.message)));
    const missing = () => wants.filter((n) => w.eval('typeof ' + n) !== 'function');
    for (const t0 = performance.now(); missing().length || !w.permaModelsReady();) {
      if (performance.now() - t0 > 180000) throw new Error('the viewer never came: ' + (missing().join() || 'its models'));
      await new Promise((ok) => setTimeout(ok, 25));
    }
    // What the viewer's own loop draws while a script waits is looked at by nobody, and in software it was most of the time these
    // pages took: a corner of it is drawn (V5.12). The card is handed all that a whole one hands it, its shadows are whole, and
    // so is every picture a script draws for itself.
    w.eval(`{ const loop = viewLoop; renderer.setAnimationLoop(viewLoop = (...a) => {
      renderer.setScissor(0, 0, 8, 8); renderer.setScissorTest(true); try { return loop(...a); } finally { renderer.setScissorTest(false); } }); }`);
    const out = await w.eval('(async () => {' + await (await fetch('/__yard/%s.js')).text() + '\\n})()');
    await say({ out, errors });
  } catch (e) { await say({ wrong: String((e && e.stack) || e), errors }); }
})();
</script>"""


def live_yard(moments) -> tuple:
    """``render_yard`` and the scenes of a small yard with a bit of everything in
    it, as its server hands them out: ``moments`` is [(name, month, hour)], in
    the fifth year, or [(…, year)]. A juniper is added, whose berries are cut to
    the length of the shoots they stand on, to the millimetre; and a grass whose
    heads shine by night."""
    import render_yard as ry
    if ry.find_chromium() is None:
        raise unittest.SkipTest("no Chromium")
    ry.use_throwaway_database()
    from src.project import load_project
    with open(ROOT / "docs" / "walks" / "the-ground.perma.geojson", encoding="utf-8") as f:
        design = json.load(f)
    lng, lat = next(f["geometry"]["coordinates"] for f in design["features"] if f["properties"].get("common_name") == "Shrubby Cinquefoil")
    for n, name in enumerate(("Creeping Juniper", _SIMPLE)):
        design["features"].append({"type": "Feature", "geometry": {"type": "Point", "coordinates": [lng + 3e-5, lat + n * 2e-5]},
                                   "properties": {"element_type": "plant", "plant_id": 0, "common_name": name, "feature_id": f"pf_test{n}", "quantity": 1}})
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "yard.perma.geojson")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(design, f)
        design = load_project(path)
    routes = {f"/__yard/{name}.json": ry.scene(design, *(year or (5,)), month, hour) for name, month, hour, *year in moments}
    for made in routes.values():
        for plant in made["plants"]:
            if plant["common_name"] == _SIMPLE:
                plant["by_rule"] = True
    return ry, routes


@slow("two viewers opened by the clock on the wall, a yard made four times over in software")
class TheLivePage(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        ry, routes = live_yard((("july", 7, 15), ("july_evening", 7, 18), ("july_night", 7, 23), ("august", 8, 15), ("september", 9, 15),
                                ("october", 10, 15), ("october_noon", 10, 12), ("november", 11, 15)))
        routes["/__yard/offered.js"], routes["/__yard/at_once.js"] = _OFFERED.encode(), _AT_ONCE.encode()
        routes["/__offered.html"] = (_PAGE % ("?threads=1", "offered")).encode()
        routes["/__at_once.html"] = (_PAGE % ("", "at_once")).encode()
        srv = ry.Server(routes)
        try:
            cls.offered, cls.at_once = (ry.run_live(srv, page) for page in ("__offered.html", "__at_once.html"))
        finally:
            srv.stop()
        cls.reports = srv.csp_reports
        cls.got = cls.offered.get("out") or {}

    def setUp(self):
        for page in (self.offered, self.at_once):
            self.assertEqual((page.get("wrong"), page.get("errors")), (None, []))

    def test_the_page_kept_to_its_policy(self):
        """A thread is a script of the page's own, and nothing else is asked for."""
        self.assertEqual(self.reports, [])

    def test_the_yard_is_there_before_its_plants(self):
        bare, first = self.got["bare"], self.got["first"]
        self.assertTrue(bare["offered"], "its plants are still on their way")
        self.assertEqual(bare["plants"], 0)
        self.assertIn("drawing the plants", bare["says"])
        self.assertGreater(first["plants"], 20)
        self.assertNotIn("drawing the plants", first["says"])

    def test_what_wants_its_plants_waits_for_them(self):
        self.assertEqual((self.got["waits"], self.got["first"]["waits"]), (1, 0))

    def test_an_hour_moved_meanwhile_is_not_lost(self):
        self.assertEqual(self.got["light"], {"sun": True, "still": True, "again": 0})
        self.assertTrue(self.got["first"]["scene"], "the scene that came is the last one asked for")
        self.assertEqual(self.got["first"]["builds"], 1)

    def test_another_hour_is_its_light_and_nothing_else(self):
        """Said as two numbers (V4.86). From day to night and back too: until
        then a slider that crossed dusk built the whole yard."""
        for name in ("night", "day"):
            for part in ("lit", "built"):
                with self.subTest(name, part=part):
                    mine, plain = self.got[name][part], self.at_once["out"][name][part]
                    self.assertEqual([m for m, p in zip(mine, plain) if m != p], [])
                    self.assertEqual(len(mine), len(plain))
        night, day = self.got["night"]["lit"], self.got["day"]["lit"]
        self.assertEqual((night[5], day[5]), ('["moon",true,"stars",true,"night",true]', '["moon",false,"stars",false,"night",false]'))
        self.assertGreater(json.loads(day[6])[1], 0, "a flower that shines by night is among them")
        self.assertNotEqual(night[6], day[6])
        self.assertTrue(self.got["still_there"], "and nothing was built")

    def test_the_sun_goes_along(self):
        glide = self.got["glide"]
        self.assertTrue(glide["moved"] and glide["says"])
        self.assertGreater(glide["ms"], 150)
        self.assertEqual(self.got["picture"], self.got["day"]["lit"], "a picture does not wait for it")

    def test_a_day_built_after_a_night_has_no_moon(self):
        self.assertEqual(self.at_once["out"]["after_a_night"], '["moon",false,"stars",false,"night",false]')

    def test_the_page_is_seen_through_no_plant(self):
        """The owner, 24 December 2026: "I also dislike the white/light border
        the plants have from a distance". A plant drawn from its picture left
        its soft edge in the canvas as a dot that could be seen through, on a
        pale page; a picture read back from the canvas has nothing behind it,
        and showed nothing of this."""
        got = self.got["canvas"]
        self.assertGreater(got["was"], got["dots"] / 500, "there are such edges in this view")
        self.assertEqual((got["now"], got["other"]), (0, 0), "all solid, and every colour what it was")

    def test_threads_made_it(self):
        first = self.got["first"]
        self.assertGreater(first["threads"], 0)
        self.assertGreater(first["asked"], 20)
        self.assertEqual(first["wrong"], [])

    def test_a_slider_dragged_through_three_months_builds_the_last(self):
        self.assertEqual([self.got[m] for m in ("august", "september", "october")], [True] * 3,
                         "the month that stood went on standing")
        self.assertEqual(self.got["dragged"], {"builds": 1, "month": 10})

    def test_the_grass_along_the_edges_is_the_yards(self):
        """And not the month's: a park's two hundred outlines were walked again
        for every step of a slider."""
        self.assertEqual(self.got["fringe"], {"kept": True, "another": True})

    def test_it_is_shown_when_it_has_been_drawn(self):
        """A new scene's first frame waits for its programs where the driver
        compiles them beside the page. The window heard that it was on the
        screen before that, and worked out the cards and the visitors, on the
        thread that shows a picture, just as it came."""
        self.assertEqual(self.got["looks"], 9)

    def test_another_hour_builds_nothing(self):
        self.assertEqual(self.got["hour"], {"builds": 0, "same": True, "sun": True, "told": 1})

    def test_what_a_month_needs_is_found_out_a_step_to_a_frame(self):
        """Sixty ms of the park, in one piece, whenever a month was begun."""
        got = self.got["found"]
        self.assertGreater(got["steps"][0], 8, "it is found out in one piece")
        self.assertEqual(got["steps"][1], 1)
        self.assertTrue(got["same"], "and is what it would be at once")
        self.assertGreater(got["needs"], 8)
        self.assertGreater(got["asked"], 0)
        self.assertEqual(got["twice"], 0)
        self.assertTrue(got["first"], "the heaviest first")
        self.assertTrue(got["before"] and got["mine"], "one that is asked for goes before what nobody has asked for")

    def test_a_month_made_ready_has_nothing_left_to_make(self):
        self.assertEqual(self.got["ready"], {"room": [2], "stands": 10}, "and it is not shown until it is asked for")
        self.assertEqual(self.got["then"], {"taken": 0, "asked": 0, "month": 11})

    def test_it_is_the_scene_that_is_built_at_once(self):
        """Everything above is about when. This is about what: every mesh, every
        leaf's place and colour, and the order they are drawn in."""
        for name, once in (("july", "evening"), ("november", "november")):
            with self.subTest(name):
                mine, plain = self.got[name], self.at_once["out"][once]
                self.assertGreater(len(plain), 40)
                self.assertEqual([m.split(" | ")[0] for m in mine], [m.split(" | ")[0] for m in plain])
                self.assertEqual([m for m, p in zip(mine, plain) if m != p], [])

    def test_and_so_is_every_picture_its_plants_wear(self):
        """To the texel. Two lengths a juniper's berries are cut to, 16 mm and 21,
        went by one name between a thread and the page, and its branch ends were
        photographed with the one for the other: a shade in one pixel of two
        thousand, and wrong."""
        mine, plain = self.got["july_pictures"], self.at_once["out"]["evening_pictures"]
        self.assertTrue([k for k in plain if k.startswith("branch end sprig|juniperus horizontalis")])
        self.assertGreater(len(plain), 15)
        self.assertEqual(sorted(mine), sorted(plain))
        self.assertEqual([k for k in plain if mine[k] != plain[k]], [])

    def test_which_of_two_things_level_with_each_other_is_seen_is_said(self):
        """The graphics card is handed what a yard holds in some order, and of a
        flower and a leaf exactly as far off the one drawn last is seen. Until
        V4.86 that hung on whose picture had been made first, and so on what was
        shown before: a flower went behind its leaf when a slider was moved
        there and back. Each kind of part says its place (15j-byhand.js
        ``handOrder``, 22k-woodyparts.js ``WOODY_PARTS.order``), a leaf first."""
        out, place = self.at_once["out"], {}
        for of, kind, order in out["order"]:
            place.setdefault((of, kind), set()).add(order)
        self.assertEqual({k: o for k, o in place.items() if len(o) > 1}, {}, "one kind, one place, near and far")
        at = {k: next(iter(o)) for k, o in place.items()}
        self.assertEqual(len(set(at.values())), len(at), "and no two kinds the same: %r" % at)
        self.assertLess(at["plant", "leaf"], at["plant", "pig"])
        self.assertLess(at["plant", "pig"], at["part", "twig"])
        self.assertLess(at["part", "twig"], at["part", "pig"])
        pictures = [float(m.split(" | ")[2]) for m in out["evening"] + out["november"] if m.startswith("part_picture")]
        self.assertGreater(len(pictures), 1)
        self.assertGreater(min(pictures), at["plant", "fuzz"], "what a shrub bears is over every leaf")
        self.assertLess(max(pictures), at["part", "twig"])
        self.assertEqual(out["level"], [], "nor in any photograph")

    def test_no_program_is_put_together_twice(self):
        """What the graphics card's driver is slowest at. A new scene is new
        materials, and three.js throws a program away with the last that uses it."""
        said = self.got["programs"]
        self.assertGreater(said["given"], 15)
        self.assertEqual(said["given"], said["texts"])

    def test_a_card_taken_away_and_given_back(self):
        """A driver restarted, a laptop woken: the plants' pictures are on the
        card alone. They were blank from then on until the window was closed."""
        gone, back = self.got["gone"], self.got["back"]
        self.assertEqual(gone, {"kept": 0, "stands": False})
        self.assertNotIn("never", back)
        self.assertGreater(back["pictures"], 5)
        self.assertEqual((back["other"], back["wrong"]), ([], 0), "each picture taken again, and the same")
        self.assertEqual(back["built"], self.got["november"])

    def test_what_the_browser_drops_is_said_again(self):
        """The app's own window lost its depth test in the middle of a frame and
        kept it lost: the sky stood over the ground, and a house was seen
        through its front (Linux, Qt over Mesa). three.js cannot know."""
        got = self.got["depth"]
        self.assertGreater(got["shadows"], 5)
        self.assertGreater(min(got["unsaid"], got["half"]), 5000, "it is lost here as it is there")
        self.assertEqual((got["before"], got["among"], got["again"]), (0, 0, 0))

    def test_a_slow_machine_is_not_eased_in_the_middle_of_a_change(self):
        """Where frames come slowly 28-adapt.js draws plainer shadows, which is
        every program compiled again. It counted a change of month on its way
        as slowness, and took the step in the middle of it: 18 s for a month in
        the app, drawn in software, where 4 would do. And they are asked for
        together now, with the picture up meanwhile."""
        self.assertTrue(self.got["bare"]["busy"], "a yard on its way is no measure of anything")
        self.assertTrue(self.got["counted"], "and once it stands the frames are counted")
        self.assertEqual(self.got["eased"], {"rung": "shadows", "asked": True, "busy": True})

    def test_a_materials_name_is_its_programs_text(self):
        got = self.at_once["out"]["materials"]
        self.assertGreater(got["looked"], 1000)
        self.assertEqual((got["twice"], got["numbers"]), ([], []))
        self.assertLess(got["names"], 80)


if __name__ == "__main__":
    unittest.main()

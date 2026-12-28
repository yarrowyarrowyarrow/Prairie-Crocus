"""A month put together beside the one that stands (V4.88, F397; html/scene3d/28i-stands.js).

The owner, 24 December 2026: "the sliders are not smooth whatsoever". The next
month is built a few ms to a frame while this one goes on moving, and then takes
its place whole. The builders are the ones that always built it, and they leave
what they found in names every chunk reads: where the vines' hosts stand, how
deep the snow lies, which plants are near the eye. Those names are each month's
own, and are put in place for a step and taken out again.

So there are two ways for it to go wrong, and a class for each.
``WhatIsAMonthsOwn`` reads the code: every name a builder gives a new value is
one of those, or is said here to be nobody's month. ``BesideTheOneThatStands``
opens the viewer as the app does, by the clock on the wall, and asks what it
drew meanwhile, what the month that came is made of beside the same one built
at once, and what is left behind.
"""

from __future__ import annotations

import re
import unittest

from tests._support import slow
from tests.test_quick_scene import _BUILT, _PAGE, _chunks, _js, live_yard


# ── what is each month's own ────────────────────────────────────────────────

#: Names a builder gives a new value that are not a month's, and why.
_MADE_ONCE = "made by whoever asks first, and the same from then on"
_THE_YARDS = "the yard's, kept with what it was made from: a month of the same yard finds it as it was"
_ONE_STEPS = "written and read within one step, and left as it was found"
_OF_THEM_ALL = "which months there are: a cache that lets go of a picture drops those that wear it (28k-kept.js)"
_NOBODYS = {
    **dict.fromkeys(("DETAIL_TEX", "_leafNetTex", "GROUND_DORMANT_MAT", "GROUND_MAT", "GROUND_SNOW_MAT", "_sidingTex", "_gdPhoto", "_WIRE", "_TF_ICO",
                     "_TF_OCT", "ARCH", "MATS", "SHADOW_TEX", "FLOWER_QUAD", "FLOWER_TEX", "_nightQuad", "FRUIT_TEX", "_STAMEN_GEO", "_BACK_MAT",
                     "_ldKept", "_STALK_GEO", "_hdSamples", "_hdCardScene", "_hdHalver", "_hdReader", "_HAND_FUZZ", "_spCan", "BARK_VIEW", "_ltNone", "_ltBlank"), _MADE_ONCE),
    "GROUND_U.uGdWide": _MADE_ONCE, "GROUND_U.uGdTurf": _MADE_ONCE,
    **dict.fromkeys(("_FRINGE", "_wtOf", "_WT.uWtFar", "_WT.uWtBox", "_BL_GROUND", "_LIE_KEPT"), _THE_YARDS),
    **dict.fromkeys(("renderer", "_hdFloor", "_hdLeafy", "_hdRoomsOut", "_wpSheet", "_wpT"), _ONE_STEPS),
    **dict.fromkeys(("_stNow", "_kpAll", "_kpRows"), _OF_THEM_ALL),
}

_QUOTED = re.compile(r"//[^\n]*|/\*.*?\*/|'(?:\\.|[^'\\\n])*'|\"(?:\\.|[^\"\\\n])*\"|`(?:\\.|[^`\\])*`", re.S)
_WORD = re.compile(r"(?<![\w$])([A-Za-z_$][\w$]*)")
#: A new value for a name; for what it holds, where that is emptied or is one thing of a function's own; and what the materials are told.
_GIVES = re.compile(r"(?<![\w$.])([A-Za-z_$][\w$]*)\s*(?:=(?![=>])|[-+*/|&]=|\+\+|--)|(?:\+\+|--)\s*([A-Za-z_$][\w$]*)")
_HOLDS = re.compile(r"(?<![\w$.])([A-Za-z_$][\w$]*)(?:\.clear\(|\.length = |\.canvas = |\.by = )")
_TELLS = re.compile(r"(?<![\w$.])([A-Za-z_$][\w$]*(?:\.[\w$]+)*)\.value(?:\[\w+\])?(?:\.(?:set|copy)\(|\s*=(?!=))")


def _code(name: str) -> str:
    """A chunk without its comments, or what its strings say."""
    return _QUOTED.sub(lambda m: " " if m.group()[0] == "/" else "''" + "\n" * m.group().count("\n"), _js(name))


def _to_its_end(code: str, at: int) -> str:
    """From there to the ``;`` that ends the statement."""
    depth = 0
    for i in range(at, len(code)):
        depth += (code[i] in "([{") - (code[i] in ")]}")
        if code[i] == ";" and not depth:
            return code[at:i]
    return code[at:]


def _to_its_brace(code: str, at: int, head: int) -> str:
    """From there to the ``}`` that closes what follows its parameters, which begin at ``head``."""
    depth = 0
    for i in range(head, len(code)):
        depth += (code[i] in "([{") - (code[i] in ")]}")
        if code[i] == "}" and not depth:
            return code[at:i + 1]
    return code[at:]


def _declared(text: str) -> list:
    """The names of one ``let a = …, b``."""
    depth, parts = 0, [""]
    for ch in text:
        depth += (ch in "([{") - (ch in ")]}")
        if ch == "," and not depth:
            parts.append("")
        else:
            parts[-1] += ch
    return [m.group(1) for m in (re.match(r"\s*([\w$]+)", p) for p in parts) if m]


def _read_viewer() -> tuple:
    """Its top-level names, and its functions: name -> their texts."""
    tops, funcs = set(), {}
    for chunk in _chunks():
        code = _code(chunk)
        for m in re.finditer(r"^(?:let|const|var) ", code, re.M):
            text = _to_its_end(code, m.end())
            tops.update(_declared(text))
            f = re.match(r"([\w$]+)\s*=\s*(?:\(|[\w$]+\s*=>|function)", text)
            if f:
                funcs.setdefault(f.group(1), []).append(text)
        for m in re.finditer(r"^( *)(?:window\.([\w$]+) = (?:async )?function|(?:async )?function\*? ([\w$]+)\()", code, re.M):
            if m.group(3) and m.group(1):
                continue                                   # (one inside another)
            funcs.setdefault(m.group(2) or m.group(3), []).append(_to_its_brace(code, m.start(), code.index("(", m.start())))
    return tops, funcs


def _written_from(starts: tuple) -> tuple:
    """How many functions can be reached from ``starts``, and the top-level
    names that those give a new value (of what the materials are told, the name
    they know it by: ``GROUND_U.uGdShade``): name -> who does."""
    tops, funcs = _read_viewer()
    tops |= set(funcs)                                     # (one keeps a canvas of its own)
    seen, queue, writes = set(), list(starts), {}
    while queue:
        name = queue.pop()
        if name in seen:
            continue
        seen.add(name)
        for body in funcs[name]:
            own = set(_WORD.findall(body[:body.find("{")]))
            for m in re.finditer(r"\b(?:let|const|var) ([^;]*)", body):
                own.update(_declared(re.sub(r"[\[\]{}]", " ", m.group(1))))
            queue += [w for w in set(_WORD.findall(body)) if w in funcs and w not in seen and w not in own]
            for m in [*_GIVES.finditer(body), *_HOLDS.finditer(body), *_TELLS.finditer(body)]:
                w = next(g for g in m.groups() if g)
                if w.split(".")[0] in tops and w.split(".")[0] not in own:
                    writes.setdefault(w, set()).add(name)
    return len(seen), writes


class WhatIsAMonthsOwn(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        code = _js("28i-stands.js")
        table = code[code.index("const _ST_OWN = ["):code.index("\n];", code.index("const _ST_OWN = ["))]
        cls.rows = re.findall(r"\[\(\) => ([\w$.]+), \(v\) => \{ ([\w$.]+) = v; \}, \(\) => ", table)
        cls.lines = [line for line in table.split("\n")[1:] if line.strip().startswith("[")]
        told = code[code.index("function _stTold() {"):code.index("\n}\n", code.index("function _stTold() {"))]
        cls.told = re.findall(r"\[([\w$.]+), ", told[told.index("_stTold.all = ["):])
        cls.reached, cls.writes = _written_from(("sceneSteps", "sceneSays"))

    def test_the_table_is_read(self):
        self.assertEqual(len(self.rows), len(self.lines))
        self.assertEqual([r for r in self.rows if r[0] != r[1]], [], "what is read is what is put")
        self.assertGreater(len(self.rows), 25)
        self.assertGreater(len(self.told), 8)

    def test_the_builders_are_read(self):
        self.assertGreater(self.reached, 500)
        for name in ("_snow", "VINE_HOSTS", "_hand", "SNOW_ON", "GROUND_U.uGdShade", "_WT.uWtA", "groundShade", "HAND_ASKS", "MATS"):
            self.assertIn(name, self.writes, "the reading missed it")

    def test_every_name_a_builder_gives_a_new_value_is_placed(self):
        """A new one that is left out is another month's snow under this month's
        plants, now and then, while a slider is dragged."""
        months = {r[0].split(".")[0] for r in self.rows} | set(self.told)
        left = {n: sorted(who) for n, who in self.writes.items() if n not in months and n not in _NOBODYS}
        self.assertEqual(left, {}, "say whose it is: a month's own goes in _ST_OWN, or _stTold where the materials are told it "
                                   "(html/scene3d/28i-stands.js); anything else in _NOBODYS here, with why")

    def test_nobodys_are_still_there(self):
        self.assertEqual(sorted(set(_NOBODYS) - set(self.writes)), [], "no builder writes it any more: take it out")


# ── the live page ───────────────────────────────────────────────────────────

_BESIDE = _BUILT + """
const out = {}, gl = renderer.getContext();
_bridge = { sceneShown: () => {}, sceneForeseen: () => {} };
const all = {}; for (const name of ['july', 'august', 'october', 'january']) all[name] = await get(name);
const said = [], warn = console.warn; console.warn = (...a) => { said.push(a.join(' ').slice(0, 300)); };
const there = (sc, what) => until(() => lastSceneObj === sc && !permaQuick().waiting && !programsWanted() && !lateDue(), what);

// Every frame that is drawn while a month is on its way, and what it was of.
let frames = null; const drawn = renderer.render;
const strangers = () => scene.children.filter((o) => o.parent !== scene);       // (what is in it for one frame)
const nothing = (o) => (o.isInstancedMesh ? o.count : o.geometry.drawRange.count) === 0;
renderer.render = function (s, c) {
  if (frames && s === scene && !renderer.getRenderTarget()) { const lot = strangers(); frames.push([designGroup.id, !!_stNow, lot.length, lot.every((g) => g.children.length && g.children.every(nothing))]); }
  return drawn.call(this, s, c);
};
// What stands is what stood, before a step of the other and after it.
const same = []; const step = standStep;
standStep = function (st) {
  const was = _stHas(), r = step.apply(this, arguments), is = _stHas();
  same.push(was.own.every((v, i) => Object.is(v, is.own[i])) && was.told.every((v, i) => Object.is(v, is.told[i])) && was.looks.every((l, i) => l.every((v, k) => v === is.looks[i][k])) && _stGroup(st) !== designGroup);
  return r;
};
permaOfferScene(all.july); await there(all.july, 'July');
permaShowView('street');
// A picture of what stands, off the card, from three places.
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

// 1. Three months, one after the other, each put together beside the one before, and beside the same built at once.
// (A few ms at a time however slow the frames are here.)
_qkOldTook = () => 0;                    // (as if the card kept up: one as slow as this is spared the old picture, tests/test_waves.py)
const usual = Object.assign({}, STANDS), turns = (ms) => Object.assign(STANDS, { hurry: ms, lively: ms, most: ms });
turns(4);
out.months = {};
for (const name of ['october', 'january', 'august']) {
  const sc = all[name], stood = designGroup.id, builds = HAND_ASKS.build, taken = HAND_ASKS.by;
  frames = []; same.length = 0;
  permaOfferScene(sc); await there(sc, name);
  const saw = frames; frames = null;
  const row = out.months[name] = { builds: HAND_ASKS.build - builds, steps: same.length, kept: same.every(Boolean), before: saw.filter((f) => f[1] && f[0] === stood).length,
    between: saw.filter((f) => f[0] !== stood && f[0] !== designGroup.id).length, own: HAND_ASKS.by !== taken,
    lots: saw.filter((f) => f[2]).length, unseen: saw.every((f) => f[3]), left: strangers().length };
  const beside = built(), looks = views();
  window.permaSetScene(Object.assign({}, sc));
  row.other = beside.filter((m, i) => m !== built()[i]).length; row.meshes = beside.length; row.pixels = other(looks, views());
}
// On a card that is a second over a frame too: somebody is looking at this one.
{ const stood = designGroup.id; frames = []; _qkOldTook = () => 1000; permaOfferScene(all.july); await there(all.july, 'July, on a slow card'); _qkOldTook = () => 0;
  const saw = frames; frames = null; out.slowly = { lots: saw.filter((f) => f[2] && f[0] === stood).length, unseen: saw.every((f) => f[3]) }; }

// 2. A change of mind: while one is put together another is offered, and a third set down at once.
standStep = step;
turns(0.01);                             // (so that it is caught half way)
permaOfferScene(all.october); await until(() => _stNow && _stNow.steps && _stNow.spent > 0, 'October begun');
permaOfferScene(all.january);
out.mind = { waits: _qkOffer && _qkOffer.sc.month, made: _qkMaking && _qkMaking.sc.month, busy: quickBusyAt() === Infinity };
const seen = []; const take = standTake; standTake = (sc) => { const r = take(sc); seen.push([sc.month, r]); return r; };
turns(4);                                // (caught: now it may be finished)
await there(all.january, 'January at last');
out.mind.seen = seen.splice(0); turns(0.01);
permaOfferScene(all.october); await until(() => _stNow && _stNow.steps && _stNow.spent > 0, 'October begun again');
window.permaSetScene(all.july);
out.mind.dropped = { stands: lastSceneObj.month, making: !!_qkMaking, now: !!_stNow, offered: !!_qkOffer };
// A picture is of what was asked for last, whatever is under way.
permaOfferScene(all.october); await until(() => _stNow && _stNow.steps && _stNow.spent > 0, 'October begun a third time');
permaSnapshot(64);
out.mind.picture = { stands: lastSceneObj.month, now: !!_stNow, seen: seen.splice(0) };
Object.assign(STANDS, usual);

// 3. There and back, and there again: nothing is left on the card.
const count = () => [renderer.info.memory.geometries, renderer.info.memory.textures];
await until(() => !_stGoing.length, 'the last of them gone');
out.card = [];
for (let i = 0; i < 4; i++) for (const name of ['august', 'october']) {
  permaOfferScene(all[name]); await there(all[name], name + ' again'); await until(() => !_stGoing.length, 'what stood gone');
  if (name === 'october') out.card.push(count());
}
// Nor of one that the card had been handed when somebody thought better of it.
STANDS.warm = 0.01;                      // (one thing to a frame, so that it is caught at it)
for (let i = 0; i < 2; i++) {
  permaOfferScene(all.january); await until(() => _stNow && _stNow.warm > 0 && _stNow.warm < _stNow.meshes.length, 'some of January handed over');
  window.permaSetScene(Object.assign({}, all.october)); await until(() => !_stGoing.length && !programsWanted(), 'and gone again');
  renderer.render(scene, camera); out.card.push(count());
}
Object.assign(STANDS, usual);

// 4. A builder that throws: said, and the scene is built at once as it always was.
const fruit = buildFruit; let threw = 0;
buildFruit = function () { if (_stUnder && !threw++) throw new Error('a pip'); return fruit.apply(this, arguments); };
said.length = 0;
permaOfferScene(all.august); await there(all.august, 'August all the same');
buildFruit = fruit;
out.threw = { said: said.filter((s) => s.includes('put together')).length, month: lastSceneObj.month, now: !!_stNow, built: built().length };
console.warn = warn; renderer.render = drawn;
return out;
"""


@slow("the viewer opened by the clock on the wall, and a dozen months drawn in software")
class BesideTheOneThatStands(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        ry, routes = live_yard((("july", 7, 15), ("august", 8, 15), ("october", 10, 15), ("january", 1, 15)))
        routes["/__yard/beside.js"] = _BESIDE.encode()
        routes["/__beside.html"] = (_PAGE % ("?threads=1", "beside")).encode()
        srv = ry.Server(routes)
        try:
            cls.said = ry.run_live(srv, "__beside.html")
        finally:
            srv.stop()
        cls.got = cls.said.get("out") or {}

    def setUp(self):
        self.assertEqual((self.said.get("wrong"), self.said.get("errors")), (None, []))

    def test_the_month_that_stands_goes_on_being_drawn(self):
        for name, m in self.got["months"].items():
            with self.subTest(name):
                # (August is the lightest, and a machine that is busy draws the old month less often: 28h-quick.js.)
                self.assertGreater(m["steps"], 2, "it was put together over several frames")
                self.assertGreater(m["before"], 2, "and the one that stood was drawn between them")
                self.assertEqual(m["between"], 0, "nothing half made was ever shown")
                self.assertEqual(m["builds"], 1)

    def test_the_card_is_handed_it_before_it_is_shown(self):
        """In lots that go into the scene for one frame with nothing of them to be
        seen, and are taken out again."""
        for name, m in self.got["months"].items():
            with self.subTest(name):
                self.assertGreater(m["lots"], 0)
                self.assertTrue(m["unseen"])
                self.assertEqual(m["left"], 0)

    def test_on_a_slow_card_as_well(self):
        """It is given its first plants with the frame they are first seen in, where
        a yard is opened (tests/test_waves.py): there is nothing to look at before."""
        self.assertGreater(self.got["slowly"]["lots"], 0)
        self.assertTrue(self.got["slowly"]["unseen"])

    def test_a_step_leaves_no_trace_in_what_stands(self):
        for name, m in self.got["months"].items():
            with self.subTest(name):
                self.assertTrue(m["kept"], "a name of the standing month's was left another's")
                self.assertTrue(m["own"])

    def test_it_is_the_month_that_is_built_at_once(self):
        """Every mesh, and every dot of the picture: from above, from the street,
        of the whole yard, and with the eye among a juniper's shoots."""
        for name, m in self.got["months"].items():
            with self.subTest(name):
                self.assertGreater(m["meshes"], 40)
                self.assertEqual(m["other"], 0)
                self.assertEqual(m["pixels"], [0, 0, 0, 0])

    def test_one_that_is_being_made_is_shown(self):
        """A slider that is dragged offers the next before the last is there. If
        that one were let go each time, nothing would move until the hand stopped."""
        mind = self.got["mind"]
        self.assertEqual((mind["made"], mind["waits"], mind["busy"]), (10, 1, True))
        self.assertEqual(mind["seen"], [[10, True], [1, True]])

    def test_what_is_set_down_at_once_ends_it(self):
        mind = self.got["mind"]
        self.assertEqual(mind["dropped"], {"stands": 7, "making": False, "now": False, "offered": False})
        self.assertEqual(mind["picture"], {"stands": 10, "now": False, "seen": [[7, False], [10, True]]})

    def test_nothing_is_left_on_the_card(self):
        card = self.got["card"]
        self.assertEqual(len(card), 6)
        self.assertLessEqual(max(geometries for geometries, _ in card), card[0][0])
        self.assertLessEqual(max(textures for _, textures in card), card[0][1])

    def test_a_builder_that_throws_costs_a_pause(self):
        threw = self.got["threw"]
        self.assertEqual((threw["said"], threw["month"], threw["now"]), (1, 8, False))
        self.assertGreater(threw["built"], 40)


if __name__ == "__main__":
    unittest.main()

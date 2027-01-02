"""A month's new animals are made between the frames (V5.38, F583;
html/scene3d/28p-animals.js).

Since V5.38 a bird's feathers are painted one by one, and that is thirty to
seventy thousandths of a second of the page's time for each bird that was not
in the yard before. All of a month's animals were set down in one moment, and
the picture stood still for it: for a quarter of a second at a step of the
Season slider. So they are made while their month is on its way, and what could
go wrong with that is held here:

  * **another animal**: whether it is made between two frames, or a thread has
    painted it, or it is a copy of one drawn at another size, it is the one that
    would have been made at once, point for point and dot for dot;
  * **an empty yard, or half of one**: those that stood go on until all the new
    ones are there, and then they are set down together;
  * **a list that lags**: what is said of them is said at once;
  * **a picture without them**: one that somebody is to have waits for nobody;
  * **the last yard's animals in the next**: they go when it goes.
"""

from __future__ import annotations

import datetime
import json
import unittest

from tests._support import run_node, skip_without_node, slow
from tests.test_kept_months import _part
from tests.test_quick_scene import _BUILT, _PAGE, _THREAD

_FILE = "28p-animals.js"


class WhoMakesThem(unittest.TestCase):
    """The rule by itself, with threads and a clock of the test's own."""

    RULE = """
let clock = 0, each = 1, told = [], _ahThreads = null, _ahQueue = [], _ahSends = 0;
const performance = { now: () => clock }, _ahWrong = new Set(), _ahOut = new Set(), made = new Set(), painted = new Set(), by = [];
const _ahSend = () => { _ahSends++; }, critterMade = (c) => made.has(c.name), birdCoatName = (look) => look, birdCoatThere = (look) => painted.has(look), birdPainted = () => {};
const critterFigure = (c) => { clock += c.kind === 'bird' ? 40 : 2; made.add(c.name); by.push(c.name); if (c.kind === 'dragon') throw new Error('there are none'); };
const bird = (name) => ({ kind: 'bird', name, app: { look: name } }), fly = (name) => ({ kind: 'fly', name, app: {} }), some = (now, ...list) => ({ left: new Set(list), at: clock, now });
const frame = (d) => { by.length = 0; const did = _anMake(d, clock); return [did, by.join(' '), [...d.left].map((c) => c.name).join(' ')]; };
"""

    def _node(self, body: str):
        return run_node(self.RULE + _part(_FILE, "const ANIMALS = ", "function _anJob(", "function _anReady(", "function _anMake(") + body)

    @skip_without_node
    def test_one_bird_to_a_frame_and_as_many_insects_as_go_into_it(self):
        got = self._node("""
_ahThreads = [];                                   // (this machine has none to spare)
const d = some(false, fly('a'), fly('b'), fly('c'), fly('d'), bird('robin'), bird('jay'), { kind: 'dragon', name: 'x' }, fly('e'));
console.log(JSON.stringify([1, 2, 3, 4, 5].map(() => frame(d))));""")
        self.assertEqual(got, [[True, "a b c", "d robin jay x e"], [True, "d robin", "jay x e"], [True, "jay", "x e"], [True, "x e", ""], [False, "", ""]],
                         "and one that cannot be made is left out, and holds nobody up")

    @skip_without_node
    def test_while_its_month_is_on_its_way_a_bird_waits_for_its_feathers(self):
        """The threads are asked for them once, and have what the month itself wants first."""
        got = self._node("""
const d = some(false, bird('robin'), fly('a')), out = [];
out.push(frame(d), _ahQueue.length);               // the threads are not there yet: the month will want them too
_ahThreads = [{}]; _ahQueue = [{ key: 'a rose' }];
out.push(frame(d), _ahQueue.map((j) => j.key + (j.now ? ', now' : '')), frame(d), _ahQueue.length, _ahSends);
_ahOut.add(_ahQueue.pop().key); clock += 1e6; out.push(frame(d), _ahQueue.length);      // one of them is at it, however long it takes
painted.add('robin'); out.push(frame(d));
console.log(JSON.stringify(out));""")
        self.assertEqual(got[0], [True, "a", "robin"])
        self.assertEqual(got[1], 0)
        self.assertEqual(got[2:7], [[False, "", "robin"], ["a rose", "coat|robin"], [False, "", "robin"], 2, 1])
        self.assertEqual(got[7:9], [[False, "", "robin"], 1])
        self.assertEqual(got[9], [True, "robin", ""])

    @skip_without_node
    def test_once_they_are_all_that_is_waited_for(self):
        """Before all else; and the page paints one itself that no thread has painted for a while, or where there is none."""
        got = self._node("""
const out = [];
out.push(frame(some(true, bird('robin'))));        // no thread is awake: none is woken for this
_ahThreads = [{}]; _ahQueue = [{ key: 'a rose' }, { key: 'coat|jay' }];
const d = some(true, bird('jay'));
out.push(frame(d), _ahQueue.map((j) => j.key + (j.now ? ', now' : '')), frame(d)[0], _ahSends);
clock += ANIMALS.long; out.push(frame(d)); clock += 1; out.push(frame(d));
_ahWrong.add('coat|wren'); out.push(frame(some(true, bird('wren'))), frame(some(false, bird('wren'))), ANIMALS.long);
console.log(JSON.stringify(out));""")
        self.assertEqual(got[0], [True, "robin", ""])
        self.assertEqual(got[1:5], [[False, "", "jay"], ["coat|jay, now", "a rose"], False, 1])
        self.assertEqual(got[5:7], [[False, "", "jay"], [True, "jay", ""]])
        self.assertEqual(got[7], [True, "wren", ""], "no thread could paint it")
        self.assertEqual(got[8], [False, "", ""], "and now there is one like it")
        self.assertLessEqual(got[9], 5000)


class TheFeathers(unittest.TestCase):

    @staticmethod
    def _marks(paint) -> set:
        """What is painted on a bird, kind by kind: streaks on the body, a bar across a feather."""
        marks = {f"{m.get('on', 'whole')} {k}" for m in paint["marks"] for k in (*m, *(m.get("each") or ()))}
        return marks | {f"feather {k}" for quill in paint["quills"].values() for k in quill} | {f"all {k}" for k in paint["feather"]}

    @classmethod
    def _few(cls, looks: dict) -> dict:
        """The fewest birds that between them wear every kind of mark there is. All forty-eight, each painted twice, were
        half a minute here and over the minute a run of Node is given on the machine that tests a release."""
        wears = {name: cls._marks(look["paint"]) for name, look in looks.items()}
        left, few = set().union(*wears.values()), {}
        while left:
            name = max(wears, key=lambda n: len(wears[n] & left))
            few[name], left = looks[name], left - wears[name]
        return few

    @skip_without_node
    def test_a_thread_paints_what_the_page_would(self):
        """With no page to ask, every kind of bird there is, and whichever came before it: a thread has them in any order."""
        from src import bird_forms
        looks = self._few({name: bird_forms.look_for(name) for name in bird_forms.BIRDS})
        self.assertGreater(len(looks), 4)
        got = run_node(_THREAD + r"""
(async () => {
  const box = await thread(), looks = %s, names = Object.keys(looks), said = (px) => { let h = 2166136261; for (let i = 0; i < px.length; i++) h = Math.imul(h ^ px[i], 16777619); return h; };
  const does = vm.runInContext('THREAD_DOES', box), gives = vm.runInContext('threadGives', box), one = (n) => does.coat({ what: 'coat', look: looks[n] });
  const first = one(names[0]), once = {}, again = {};
  for (const n of names) once[n] = said(one(n));
  for (const n of names.slice().reverse()) again[n] = said(one(n));
  // By day and by night it wears one sheet, under two lights; and one that a thread painted is not painted again.
  box.LOOK = looks[names[0]]; box.PX = first;
  const worn = vm.runInContext(`(() => {
    sceneNight = false; let n = 0; const paint = plSheet; plSheet = (...a) => { n++; return paint(...a); };
    birdPainted(LOOK, PX); const there = birdCoatThere(LOOK), day = birdCoat(LOOK, birdSkin(LOOK)); sceneNight = true; const night = birdCoat(LOOK, birdSkin(LOOK));
    const other = JSON.parse(JSON.stringify(LOOK)); other.paint.feather = { body: 0.3 }; const before = birdCoatThere(other); birdCoat(other, birdSkin(other));
    return [there, day !== night, day.map === night.map, day.map.image.data === PX, birdCoat(LOOK, birdSkin(LOOK)) === night, before, n, _plPainted.size];
  })()`, Object.assign(box, { sceneNight: false }));
  console.log(JSON.stringify({ size: first.length, whole: first.byteLength === first.buffer.byteLength, given: gives(first, new Set()).size, n: names.length, two: new Set(Object.values(once)).size, differ: names.filter((n) => once[n] !== again[n]), worn }));
})().catch((e) => { console.error(e); process.exit(1); });
""" % json.dumps(looks))
        self.assertEqual((got["size"], got["whole"], got["given"]), (512 * 512 * 4, True, 1), "handed over, and not copied")
        self.assertEqual(got["differ"], [])
        self.assertGreater(got["two"], got["n"] // 2, "they are not all one")
        self.assertEqual(got["worn"], [True, True, True, True, True, False, 1, 0])


#: The months of a yard that the page is given: name -> (month, hour). Three birds are new in August, one in September and two in April.
MOMENTS = {"july": (7, 15), "august": (8, 15), "september": (9, 15), "april": (4, 15)}
_KINDS = ("Saskatoon", "Chokecherry", "Wild Bergamot", "Smooth Aster", "White Spruce", "Paper Birch", "Blanketflower", "Canada Goldenrod", "Red Osier Dogwood")


def _months() -> dict:
    """A yard of nine plants, and who lives on them: name -> (its scene, its animals)."""
    from src.permadesign_api import Project, query_plants
    from src.scene_contract import build_scene
    from src.scene_wildlife import wildlife_for_scene
    lat, lng = 53.5232, -113.5263
    yard = Project.create("Nine plants", boundary=[(lat + 1e-4, lng - 2e-4), (lat + 1e-4, lng + 2e-4), (lat - 1e-4, lng + 2e-4), (lat - 1e-4, lng - 2e-4)])
    for n, name in enumerate(_KINDS):
        row = next(r for r in query_plants(query=name) if name.lower() in r["common_name"].lower())
        yard.place_plant(row["id"], lat + 5e-5 - 6e-5 * (n // 3), lng - 1.2e-4 + 1.3e-4 * (n % 3))
    out = {}
    for name, (month, hour) in MOMENTS.items():
        scene = build_scene(yard.as_dict(), year=5, when=datetime.datetime(2026, month, 15, hour), wind=False)
        out[name] = scene, wildlife_for_scene(scene)
    return out


#: What both pages have: the months, and an animal as it was made.
_ANIMALS = _BUILT + """
const all = {}, wild = {}, out = {};
for (const n of MOMENTS) { all[n] = await get(n); wild[n] = await (await fetch('/__yard/' + n + '_animals.json')).json(); }
const names = () => wildlifeCritters.map((c) => c.obj.userData.critterInfo.name), told = () => WILDLIFE.map((c) => c.name), due = () => permaQuick().animals;
// Its shapes, where each is on it, what is painted on it and how it shines, and how large it is from afar.
const body = (o) => {
  const u = o.userData, row = [u.critterInfo.name, u.metre.toArray().join(), u.lifeSize.m, u.lifeSize.true_m];
  o.traverse((m) => {
    if (m !== o) row.push(m.name + ' ' + m.position.toArray().join() + ' ' + m.scale.toArray().join());
    if (!m.geometry) return;
    const g = m.geometry, k = m.material, map = k.map && k.map.image && k.map.image.data;
    for (const n of Object.keys(g.attributes).sort()) row.push(n + ' ' + hash(g.attributes[n].array));
    if (g.index) row.push(hash(g.index.array));
    row.push([k.type, k.transparent, k.opacity, k.emissiveIntensity, map ? hash(map) : ''].join());
  });
  return hash(new TextEncoder().encode(row.join('|'))) + ' ' + u.critterInfo.name;
};
const bodies = () => wildlifeCritters.map((c) => body(c.obj));
"""

_OFFERED = _ANIMALS + """
// Which animals each frame made, of what kind; how often they were set down; and how many sheets the page painted itself.
let frame = [], frames = [], sets = 0, painted = 0, held = false;
{ const made = figureMade, step = stepOffer, set = rebuildWildlife, paint = plSheet, ready = _anReady;
  figureMade = function (key) { frame.push(JSON.parse(key)[0]); return made.apply(this, arguments); };
  stepOffer = function () { frame = []; const r = step.apply(this, arguments); if (frame.length) frames.push(frame); return r; };
  rebuildWildlife = function () { sets++; return set.apply(this, arguments); };
  plSheet = function () { painted++; return paint.apply(this, arguments); };
  _anReady = function (c) { return ready.apply(this, arguments) && !(held && c.kind === 'bird'); }; }      // (held: no thread has come round to a bird's feathers)
ANIMALS.long = 1e9; AHEAD.still = 1e9;
const offer = async (n, sc) => {
  frames = []; sets = painted = 0;
  permaOfferScene(sc || all[n]); permaSetWildlife(wild[n], {});
  const before = names();
  await until(() => lastSceneObj === (sc || all[n]) && !permaQuick().waiting, n);
  return { before, told: told(), stood: names(), due: due() };
};
const there = async (what) => { await until(() => !due(), 'the animals of ' + what); return { all: names(), most: Math.max(0, ...frames.map((f) => f.filter((k) => k === 'bird').length)), birds: frames.flat().filter((k) => k === 'bird').length, sets, painted, bodies: bodies() }; };

// 1. The window opens on July.
out.july = await offer('july'); Object.assign(out.july, await there('July'));

// 2. August stands before its three new birds are there. Somebody has the card of one of them open.
held = true; out.august = await offer('august');
{ let turns = 0; const step = stepOffer; stepOffer = function () { turns++; return step.apply(this, arguments); }; await until(() => turns > 20, 'twenty frames'); stepOffer = step; }
Object.assign(out.august, { later: names(), still: due(), sets_so_far: sets });
selection = { type: 'fauna', key: 'Blue Jay' }; comeToIt('Blue Jay'); buildThreads(); out.august.threads = [threadGroup ? threadGroup.userData.threads.length : 0];
await new Promise((ok) => setTimeout(ok, 300));                    // (the camera has been told that it is not there)
held = false; Object.assign(out.august, await there('August'));
await until(() => _coming, 'the camera to turn to it'); out.august.comes = [_coming.key, !!_coming.near];
out.august.threads.push(threadGroup ? threadGroup.userData.threads.filter((q) => wildlifeCritters.some((c) => c.obj === q.obj)).length : 0);
selection = null; clearThreads(); stopFollowing();

// 3. A picture is asked for before September's is.
held = true; out.september = await offer('september');
permaSnapshot(64); Object.assign(out.september, await there('September')); held = false;

// 4. Into Fly, where each is as large as it is, and back: nothing is made again.
{ frame = []; setCritterLifeSize(true); const size = wildlifeCritters.map((c) => [drawnSizeOf(c.obj), c.obj.userData.lifeSize.true_m]); setCritterLifeSize(false);
  out.fly = { made: frame.length, life: size.every(([a, b]) => Math.abs(a - b) < 1e-9), n: size.length, back: JSON.stringify(bodies()) === JSON.stringify(out.september.bodies) }; }

// 5. A yard somewhere else is opened, and its animals are still to be made: nobody who lived in this one lives there meanwhile.
held = true; figuresTrim(0); const away = Object.assign({}, all.july, { origin: { lat: all.july.origin.lat + 0.01, lng: all.july.origin.lng } });
{ const first = until(() => _qkStandsBare() || lastSceneObj === away, 'the other yard'), came = offer('july', away); await first; out.away = { first: names() };
  Object.assign(out.away, await came); held = false; Object.assign(out.away, await there('the other yard')); }

// 6. No thread is left: the page does it all, a bird to a frame.
for (const t of _ahThreads.slice()) _ahLost(t, 'the test lets it go');
out.april = await offer('april'); Object.assign(out.april, await there('April'));
return out;
"""

_AT_ONCE = _ANIMALS + """
for (const n of MOMENTS) { permaSetScene(all[n]); permaSetWildlife(wild[n], {}); out[n] = { all: names(), due: due(), bodies: bodies() }; }
return out;
"""


@slow("two viewers opened by the clock on the wall, and five months of a small yard drawn in software")
class InTheWindow(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        import scripts.render_yard as ry
        if ry.find_chromium() is None:
            raise unittest.SkipTest("no Chromium")
        ry.use_throwaway_database()
        cls.months = _months()
        routes = {}
        for name, (scene, wild) in cls.months.items():
            routes[f"/__yard/{name}.json"], routes[f"/__yard/{name}_animals.json"] = scene, wild
        for page, asks, script in (("offered", "?threads=1&memory=15.7", _OFFERED), ("at_once", "", _AT_ONCE)):
            routes[f"/__yard/{page}.js"] = script.replace("MOMENTS", json.dumps(list(MOMENTS))).encode()
            routes[f"/__{page}.html"] = (_PAGE % (asks, page)).encode()
        srv = ry.Server(routes)
        try:
            cls.offered, cls.at_once = (ry.run_live(srv, page) for page in ("__offered.html", "__at_once.html"))
        finally:
            srv.stop()
        cls.got, cls.once = cls.offered.get("out") or {}, cls.at_once.get("out") or {}

    def setUp(self):
        for page in (self.offered, self.at_once):
            self.assertEqual((page.get("wrong"), page.get("errors")), (None, []))

    def _names(self, month: str) -> list:
        return [c["name"] for c in self.months[month][1]]

    def _birds(self, month: str) -> set:
        return {c["name"] for c in self.months[month][1] if c["kind"] == "bird"}

    def test_this_yard_asks_the_question(self):
        """Each month brings birds that were in none before it."""
        seen, new = set(), {}
        for month in MOMENTS:
            new[month] = self._birds(month) - seen
            seen |= new[month]
        self.assertGreaterEqual(len(new["july"]), 4)
        self.assertGreaterEqual(len(new["august"]), 2)
        self.assertIn("Blue Jay", new["august"])
        self.assertGreaterEqual(min(len(new["september"]), len(new["april"])), 1)

    def test_they_are_the_animals_that_would_have_been_made_at_once(self):
        """Point for point and dot for dot, in the same order."""
        for month in MOMENTS:
            with self.subTest(month):
                self.assertEqual(self.got[month]["all"], self._names(month))
                self.assertEqual(self.got[month]["bodies"], self.once[month]["bodies"])

    def test_no_frame_makes_more_than_one_bird(self):
        for month in ("july", "august", "april"):
            with self.subTest(month):
                self.assertGreater(self.got[month]["birds"], 1)
                self.assertEqual(self.got[month]["most"], 1)

    def test_the_threads_paint_them(self):
        self.assertEqual([self.got[m]["painted"] for m in ("july", "august")], [0, 0])
        self.assertEqual(self.got["april"]["painted"], self.got["april"]["birds"], "and the page does where there is no thread")

    def test_those_that_stood_go_on_until_all_the_new_ones_are_there(self):
        """And what is said of them is said as soon as the month stands."""
        august = self.got["august"]
        self.assertEqual(august["before"], self._names("july"), "while the month is on its way")
        self.assertEqual(august["told"], self._names("august"))
        self.assertEqual(august["stood"], self._names("july"))
        self.assertEqual((august["later"], august["sets_so_far"]), (self._names("july"), 0))
        self.assertGreater(min(august["due"], august["still"]), 1)
        self.assertEqual(august["sets"], 1, "and then they are set down once, together")

    def test_an_open_card_has_its_threads_when_its_animal_comes(self):
        none, some = self.got["august"]["threads"]
        self.assertEqual(none, 0)
        self.assertGreater(some, 0)

    def test_the_camera_comes_to_one_that_was_chosen_by_its_name_before_it_was_there(self):
        self.assertEqual(self.got["august"]["comes"], ["Blue Jay", True])

    def test_a_picture_that_somebody_is_to_have_waits_for_nobody(self):
        self.assertGreater(self.got["september"]["due"], 0)
        self.assertEqual(self.got["september"]["sets"], 1)

    def test_going_into_fly_makes_none_of_them_again(self):
        fly = self.got["fly"]
        self.assertEqual((fly["made"], fly["life"], fly["back"]), (0, True, True))
        self.assertEqual(fly["n"], len(self._names("september")))

    def test_who_lived_in_one_yard_does_not_live_in_the_next(self):
        away = self.got["away"]
        self.assertEqual((away["first"], away["stood"]), ([], []))
        self.assertEqual((away["told"], away["all"]), (self._names("july"),) * 2)
        self.assertEqual(away["bodies"], self.once["july"]["bodies"])

    def test_a_scene_set_down_at_once_has_its_animals_at_once(self):
        for month in MOMENTS:
            self.assertEqual((self.once[month]["due"], self.once[month]["all"]), (0, self._names(month)))


if __name__ == "__main__":
    unittest.main()

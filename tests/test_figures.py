"""An animal, the insect one flies as and the walker are one drawing between two
joints, and look as they did (V4.92, F400; html/scene3d/07d-figures.js).

A graphics card is kept waiting by the number of drawings it is told of. The
twenty-three animals of the example yard were 236 of the 319 of a frame, ten
or more to a bee, and the walker a hundred with sixty-eight more for his
shadow (he is out of a file since V4.98, in two drawings, and his net in two
more). What could go wrong with joining them, and is held here, is the
picture: a piece in another place, a colour, a shine or a glow of its
neighbour's, a face turned inside out where a wing or an ear was mirrored, a
wing that no longer beats, an animal that a click does not find, a shadow that
does not follow.

And one that was made before is not made again (V4.95, F404): a step of the
Season slider has its own animals, most of them like those of the step before,
and the next one like it is a copy with joints of its own. There the faults
would be one that beats with its neighbour's wings, one that looks as another
was made, and shapes that are thrown away while they are worn, or never.

An insect is built whole since V5.30 (html/scene3d/21b-insects.js): there is
nothing in it to join, and the rest of this holds of it as of the others.
"""

from __future__ import annotations

import json
import re
import unittest

from src import bird_body_plan, fauna_body_plan, scene_wildlife
from tests._support import slow
from tests.test_quick_scene import _BUILT, _PAGE, _chunks, _js, live_yard


def _as_told(taxon, name, size, lep="butterfly", **record):
    """A bee, a butterfly or a moth as Python tells the viewer of it."""
    row = {"taxon": taxon, "scientific_name": name, "common_name": name}
    app = scene_wildlife._appearance_for(row, record, lep_kind=lep)
    return (app["kind"], app, size)


def _insect(group, name, size):
    """And any other insect."""
    app = fauna_body_plan.insect_appearance(group, name)
    return (app["kind"], app, size)


def _bird(name, size, **more):
    """And a bird, which walks where its build stands on the ground."""
    return ("bird", dict(bird_body_plan.appearance("", name), **more), size)


#: One animal of every make: the insects', each of the files 21c to 21f has its
#: own, the birds of 21k and the mammals of 09-models.js.
_ANIMALS = [
    _as_told("bee", "Bombus ternarius", 0.045, band_pattern="yellow,yellow,orange,orange,yellow,black,black"),
    _as_told("bee", "Agapostemon virescens", 0.034),
    _as_told("bee", "Megachile frigida", 0.034),
    _as_told("lepidoptera", "Danaus plexippus", 0.08),
    _as_told("lepidoptera", "Celastrina lucia", 0.06),
    _as_told("lepidoptera", "Epargyreus clarus", 0.055, lep="skipper"),
    _as_told("lepidoptera", "Pyrrharctia isabella", 0.05, lep="moth"),
    _bird("Falco columbarius", 0.56),
    _bird("Archilochus colubris", 0.1),
    _bird("Bonasa umbellus", 0.56, anim="walk"),
    _bird("Bombycilla cedrorum", 0.3),
    _insect("hoverfly", "Syrphus ribesii", 0.034),
    _insect("bee_fly", "Bombylius major", 0.038),
    _insect("odonata", "Anax junius", 0.07),
    _insect("social_wasp", "Vespula alascensis", 0.034),
    _insect("lady_beetle", "Hippodamia convergens", 0.033),
    _insect("bug", "Cosmopepla lintneriana", 0.033),
    _insect("ant", "Formica obscuripes", 0.033),
    _insect("grasshopper", "Melanoplus bivittatus", 0.046),
    _insect("bug", "Macrosiphum albifrons", 0.03),
    ("mammal", {"body": "#3a2f28", "form": "bat"}, 0.2),
    ("mammal", {"body": "#8a6f52", "form": "mouse"}, 0.2),
]
_WHOLE = {"bee", "butterfly", "moth", "fly", "wasp", "beetle", "bug", "ant", "grasshopper", "bird"}


def _named(app):
    return app.get("form") or app.get("build")


_FIGURES = _BUILT + """
const LIST = %s.map(([kind, app, m], i) => ({ kind, app: Object.assign({ kind, size: 1 }, app), size: { m, true_m: m, axis: 'z', boost: 1 }, name: 'animal ' + i, on: '', rel: '', on_id: 0,
  seed: 1000 + 977 * i, x: 6 + 1.3 * i, y: 4, h: app.anim === 'walk' ? 0 : 0.5, route: [[6 + 1.3 * i, 4, app.anim === 'walk' ? 0 : 0.5]], stops: [] }));
const out = { animals: {}, night: {}, walker: {}, flyer: {} }, W = 240, H = 180;
permaSetQuality(1); permaAdaptHold(); renderer.setAnimationLoop(null);
const yard = await get('july'); yard.plants = []; permaSetScene(yard); await until(() => permaModelsReady(), 'what stands in it'); thingsNow();      // (its wood and its paint come when they are first worn, V5.12)
const kept = new THREE.WebGLRenderTarget(W, H), eye = new THREE.PerspectiveCamera(40, W / H, 0.004, 900);
const draw = (at, far, from) => { eye.position.set(at.x + far * from[0], at.y + far * from[1], at.z + far * from[2]); eye.lookAt(at); eye.updateMatrixWorld(); castsAgain();
  renderer.setRenderTarget(kept); renderer.render(scene, eye); renderer.setRenderTarget(null); const px = new Uint8Array(W * H * 4); renderer.readRenderTargetPixels(kept, 0, 0, W, H, px); return px; };
const other = (a, b, by) => { let n = 0; for (let i = 0; i < a.length; i += 4) if (Math.max(Math.abs(a[i] - b[i]), Math.abs(a[i + 1] - b[i + 1]), Math.abs(a[i + 2] - b[i + 2])) > by) n++; return n; };
const pieces = (root) => { let n = 0; root.traverseVisible((o) => { if (o.isMesh) n += o.material.transparent && o.material.side === THREE.DoubleSide && !o.material.forceSinglePass ? 2 : 1; }); return n; };
const casts = (root) => { let n = 0; root.traverseVisible((o) => { if (o.isMesh && o.castShadow) n++; }); return n; };
const kept_look = (m) => !!(m && m.userData && m.userData.kept);          // (one that every animal of a kind wears: nobody's to change or to throw away)
const joined = figureJoined, twice = (root) => root.traverse((o) => { if (o.material && o.material.transparent && !kept_look(o.material)) o.material.forceSinglePass = false; });
// The same thing twice: apart as it was built, each wing in its two passes; and as it is now. (Apart it takes the shade it
// stands in as well, which a joined one is told at the end of its joining since V5.47: the house here shades six of them.)
const shaded = (r) => { r.traverse((o) => { if (o.isMesh) o.receiveShadow = true; }); return r; };
const both = (make) => { figuresTrim(0); figureJoined = shaded; const was = make(true); figuresTrim(0); figureJoined = joined; const is = make(false); return [was, is]; };

let day = null; const asMade = {};
for (const dark of [false, true]) {
  sceneNight = dark;
  const rows = both((apart) => { permaSetWildlife(LIST, {}); if (apart) twice(wildlifeGroup); _wildPrevT = 0; _wildClock = 0; let k = 0; const shots = [];
    for (const beat of [9, 26]) { for (; k < beat; k++) animateWildlife(1000 + k * 17); critShadowsNow();
      shots.push(wildlifeCritters.map((c) => { const m = drawnSizeOf(c.obj); return [draw(c.obj.position, 2.4 * m, [0.7, 0.5, 0.6]), draw(c.obj.position, 2.4 * m, [-0.3, 0.9, -0.4])]; })); }
    return { shots, of: wildlifeCritters.map((c) => pieces(c.obj)) }; });
  wildlifeGroup.visible = false; const none = wildlifeCritters.map((c) => draw(c.obj.position, 2.4 * drawnSizeOf(c.obj), [0.7, 0.5, 0.6])); wildlifeGroup.visible = true;
  LIST.forEach((l, i) => { out[dark ? 'night' : 'animals'][i + ' ' + l.kind + ' ' + (l.app.form || l.app.build || '')] = {
    off: Math.max(...[0, 1].flatMap((b) => [0, 1].map((v) => other(rows[0].shots[b][i][v], rows[1].shots[b][i][v], 3)))), there: other(rows[1].shots[1][i][0], none[i], 3),
    beats: other(rows[1].shots[0][i][0], rows[1].shots[1][i][0], 3), was: rows[0].of[i], is: rows[1].of[i],
    glows: day ? other(day[i], rows[1].shots[1][i][0], 3) : 0 }; });
  day = rows[1].shots[1].map((s) => s[0]); asMade[dark] = rows[1].shots[0].map((s) => s[0]);
}
sceneNight = false; permaSetWildlife(LIST, {}); animateWildlife(5000); critShadowsNow();

// A click finds an animal, and a shadow lies where whoever moved its animal put it.
{ const c = wildlifeCritters[0], at = c.obj.getWorldPosition(new THREE.Vector3()); camera.position.set(at.x + 0.1, at.y + 0.05, at.z + 0.1); camera.near = 0.01; camera.updateProjectionMatrix(); camera.lookAt(at); camera.updateMatrixWorld(); scene.updateMatrixWorld(true);
  const box = renderer.domElement.getBoundingClientRect(), hit = scenePick(box.left + box.width / 2, box.top + box.height / 2, { plants: false }); out.click = hit && [hit.type, hit.key]; }
wildlifeCritters[3].shadow.position.set(7, 1.25, -9); critShadowsNow();
{ const m = new THREE.Matrix4(), rows = wildlifeCritters.map((c, i) => { _critShadows.getMatrixAt(i, m); const p = new THREE.Vector3().setFromMatrixPosition(m), s = new THREE.Vector3().setFromMatrixScale(m); return p.distanceTo(c.shadow.position) + s.distanceTo(c.shadow.scale); });
  _critShadows.getMatrixAt(3, m); out.shadows = [_critShadows.count, Math.max(...rows), new THREE.Vector3().setFromMatrixPosition(m).toArray()]; }
// Behind the eye, all of them; the shadow of one before it; that one itself. (The shadows are one thing, that stands at the yard's middle.)
camera.position.set(0, 2, 12); camera.lookAt(0, 0, 0); camera.near = 0.1; camera.updateProjectionMatrix(); camera.updateMatrixWorld(); for (const c of wildlifeCritters) { c.obj.position.set(0, 1, 60); c.obj.updateMatrixWorld(); c.shadow.position.set(0, 0, 60); }
const seen = () => { _inViewAt = -1e9; return animalInView(1e6); }, one = wildlifeCritters[2]; out.seen = [seen()];
one.shadow.position.set(0, 0, 2); out.seen.push(seen()); one.shadow.position.set(0, 0, 60); one.obj.position.set(0, 0.5, 2); one.obj.updateMatrixWorld(); out.seen.push(seen());
const looks = _figureLooks.size; let disposed = 0; for (const m of _figureLooks.values()) m.addEventListener('dispose', () => { disposed++; }); permaSetWildlife([], {}); out.after = [!!_critShadows, disposed, looks];

// A driver that works beside the page is asked for what the walker and the insect one flies as wear while nobody waits: whoever enters a door is there at once.
{ const beside = _lnBeside, mine = () => renderer.info.programs.filter((p) => /figure|fly-facet/.test(p.cacheKey) || markerLooks().some((m) => renderer.properties.get(m).currentProgram === p)), of = (who) => { const had = new Set(mine()); scene.add(who); eye.position.set(0, 1, 4); eye.lookAt(0, 1, 0); eye.updateMatrixWorld(); renderer.render(scene, eye); scene.remove(who); return mine().filter((p) => !had.has(p)).length; };
  for (const p of mine()) { p.usedTimes = 1; } _lnBeside = () => true; _lnFigures = false; _qkWatch = null; const had = mine().length; for (let i = 0; i < 3; i++) stepOffer(performance.now()); out.asked = [had, mine().length];
  beeKind = 'bee'; beeApp = Object.assign({}, LIST[0].app, { real_size: LIST[0].size }); beeAvatarKind = ''; ensureAvatar(); camera.remove(beeAvatar); const spots = LIST.map((l, i) => ({ pos: new THREE.Vector3(i / 4, 1, 0), phase: i, visited: false }));
  const flight = () => { const group = flyMarkers(spots, spots), n = of(group); group.traverse((o) => { if (o.geometry) o.geometry.dispose(); if (o.material) o.material.dispose(); }); return n; };
  const him = makeWalker(); await until(() => him.userData.man, 'the walker'); him.userData.net.visible = true;
  out.door = [of(him), of(beeAvatar), flight(), flight()]; _lnBeside = beside; }

// The walker: standing, in his stride, at a run, and with his net out.
const POSES = [['stands', 0, false, false, false], ['walks', 1.2, true, false, false], ['runs', 4.0, true, true, false], ['net', 2.0, true, false, true]];
{ const him = makeWalker(); await until(() => him.userData.man, 'the walker'); scene.add(him); him.position.set(2, terrainHeightAt(2, -3, lastTerrain), 3); him.rotation.y = 0.4; const mid = him.position.clone().setY(him.position.y + 0.95);
  const shoot = () => [draw(mid, 3.4, [0.3, 0.25, -1]), draw(mid, 3.4, [-0.9, 0.2, 0.5])], shots = {}, nobody = (him.visible = false, shoot()); him.visible = true;
  for (const [tag, stride, moving, running, net] of POSES) { him.userData.net.visible = net; for (let i = 0; i < 30; i++) poseWalker(him, stride, moving, running, 0.05, 4000 + i * 50); shots[tag] = shoot(); }
  out.walker = { there: other(nobody[0], shots.stands[0], 3), walks: other(shots.stands[1], shots.walks[1], 3), runs: other(shots.walks[1], shots.runs[1], 3), with_net: [pieces(him), casts(him)] };
  // His net hangs from his hand, and is one drawing and its bag's: as it is, and as it was built.
  const net = him.userData.net; let held = net; while (held && held !== him.userData.man.bones.R_Hand) held = held.parent; out.walker.held = !!held;
  net.visible = false; out.walker.without = [pieces(him), casts(him)]; scene.remove(him);
  const nets = both(() => { const n = makeNet(); n.position.set(2, 1, 3); scene.add(n); const got = [draw(n.position, 2.2, [0.4, 0.5, -1]), draw(n.position, 2.2, [-0.9, 0.3, 0.5])], is = [pieces(n), casts(n)]; scene.remove(n); return { got, is }; });
  out.walker.net = [Math.max(other(nets[0].got[0], nets[1].got[0], 3), other(nets[0].got[1], nets[1].got[1], 3)), nets[0].is, nets[1].is]; }

// A thing mirrored, one inside another that is turned and stretched, and one with no numbered corners: none of the figures has them today.
const odd = both(() => { const g = new THREE.Group(), left = new THREE.Mesh(new THREE.ConeGeometry(0.2, 0.7, 5), _cmat('#c04030', { flat: true })), on = new THREE.Mesh(new THREE.SphereGeometry(0.12, 9, 7), _cmat('#3050c0'));
  left.scale.set(-1, 1, 0.6); left.rotation.set(0.5, 0.3, 0.2); on.position.set(0.05, 0.4, 0.1); on.scale.set(1, 1.7, 0.5); left.add(on); const bare = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.3, 0.2).toNonIndexed(), _cmat('#40a050', { flat: true })); bare.position.set(0.5, 0, 0);
  g.add(left, bare); figureJoined(g, []); g.position.set(1, 3, 1); scene.add(g); const shots = [draw(g.position, 2.2, [0.6, 0.5, 0.7]), draw(g.position, 2.2, [-0.7, -0.2, -0.7])]; scene.remove(g); return { shots, is: pieces(g) }; });
out.odd = [Math.max(other(odd[0].shots[0], odd[1].shots[0], 3), other(odd[0].shots[1], odd[1].shots[1], 3)), odd[0].is, odd[1].is];

// What one flies as.
for (const [kind, i] of [['bee', 0], ['butterfly', 3], ['moth', 6]]) {
  const rows = both((apart) => { beeKind = kind; beeApp = Object.assign({}, LIST[i].app, { real_size: LIST[i].size }); beeAvatarKind = ''; ensureAvatar(); camera.remove(beeAvatar); if (apart) twice(beeAvatar);
    beeAvatar.position.set(0, 3, 0); beeAvatar.rotation.set(0, 0, 0); scene.add(beeAvatar); const shots = []; for (const at of [100, 145]) { flapWings(beeAvatar, at); shots.push(draw(beeAvatar.position, 2.6 * LIST[i].size.m, [0.3, 0.9, 0.5])); } scene.remove(beeAvatar); return { shots, is: pieces(beeAvatar) }; });
  out.flyer[kind] = { off: Math.max(other(rows[0].shots[0], rows[1].shots[0], 3), other(rows[0].shots[1], rows[1].shots[1], 3)), beats: other(rows[1].shots[0], rows[1].shots[1], 3), was: rows[0].is, is: rows[1].is };
}

// The same animals again, as the next step of a slider brings them, and again; by night as well, and the smaller of two that are else the same.
{ const shoot = () => { _wildPrevT = 0; _wildClock = 0; for (let k = 0; k < 9; k++) animateWildlife(1000 + k * 17); critShadowsNow(); return wildlifeCritters.map((c) => draw(c.obj.position, 2.4 * drawnSizeOf(c.obj), [0.7, 0.5, 0.6])); };
  const bare = async () => { permaSetWildlife([], {}); figuresTrim(0); }, worn = () => { const all = new Set(); for (const c of wildlifeCritters) c.obj.traverse((o) => { for (const x of [o.geometry, o.material]) if (x) all.add(x); }); return all; };
  const off = (shots, dark) => Math.max(...shots.map((s, i) => other(s, asMade[dark][i], 0)));
  await bare(); sceneNight = false; permaSetWildlife(LIST, {}); const first = worn(), those = wildlifeCritters.map((c) => c.obj), again = out.again = { first: off(shoot(), false), made: _figuresMade.size };
  let gone = 0; const own = [...first].filter((x) => !kept_look(x)); for (const x of own) x.addEventListener('dispose', () => { gone++; });
  for (let i = 0; i < 3; i++) permaSetWildlife(LIST, {});
  Object.assign(again, { own: own.length, copies: wildlifeCritters.every((c, i) => c.obj !== those[i]), same: [...worn()].every((x) => first.has(x)) && worn().size === first.size, second: off(shoot(), false), stays: _figuresMade.size, thrown: gone });
  sceneNight = true; permaSetWildlife(LIST, {}); again.night = off(shoot(), true); again.nights = _figuresMade.size; sceneNight = false;
  permaSetWildlife([], {}); again.none = gone; figuresTrim(0); again.all = gone; again.left = _figuresMade.size;

  // Two bees of one kind and one twice as long (a copy too since V5.38, of its own size), with beats too fast to be drawn; and then thirty steps of the slider.
  const flies = { hz: 160, true_hz: 160, render: 'blur', basis: 'estimated' }, bee = (over) => Object.assign({}, LIST[0], { flight: flies }, over), three = () => [bee({}), bee({ x: 9, seed: 5 }), bee({ x: 12, size: { m: 0.09, true_m: 0.09, axis: 'z', boost: 1 } })];
  const amps = () => wildlifeCritters.map((c) => c.obj.userData.flap.amp);
  permaSetWildlife(three(), {}); const [a, b, c] = wildlifeCritters.map((w) => w.obj), wing = (o) => o.userData.wings[0].pivot, under = (o, of) => { for (let p = o; p; p = p.parent) if (p === of) return true; return false; };
  out.bees = { made: _figuresMade.size, amps: amps(), apart: a.userData.flap !== b.userData.flap && wing(a) !== wing(b), under: under(wing(a), a) && under(wing(b), b) && !under(wing(b), a), sizes: [drawnSizeOf(a), drawnSizeOf(b), drawnSizeOf(c)],
    shared: wing(a).children.length === wing(b).children.length };
  const still = wing(b).rotation.toArray().join(); wing(a).rotation.z += 0.5; out.bees.still = wing(b).rotation.toArray().join() === still;
  for (let i = 0; i < 30; i++) permaSetWildlife(three(), {}); out.bees.later = amps();
  // More kinds than are kept: those that were not asked for the longest go.
  const most = FIGURES.most, names = () => [..._figuresMade.keys()].map((k) => { const app = JSON.parse(k)[1]; return app.form || app.build; }); FIGURES.most = 4;
  permaSetWildlife(LIST.slice(0, 6), {}); out.bees.kept = names(); permaSetWildlife([LIST[2], LIST[6]], {}); out.bees.then = names(); FIGURES.most = most; await bare(); }
return out;
""" % json.dumps(_ANIMALS)


class WhereItIsCalled(unittest.TestCase):

    def test_the_shadows_are_put_down_after_the_last_that_moves_an_animal(self):
        loop = _js("08-modes.js")
        at = [loop.index(call) for call in ("animateWildlife(t);", "stepBrush(t);", "critShadowsNow();")]
        self.assertEqual(at, sorted(at))

    def test_every_figure_is_joined_once_it_is_finished(self):
        """Its colours, its size and the night's light go into its points, so
        whatever changes one of them comes before."""
        wild, fly, kit = _js("07-wildlife.js"), _js("06-fly.js"), _js("20-walker.js")
        for before in ("scaleCritterToLife(obj, spec.size);", "m.emissiveIntensity = Math.min(1.5"):
            self.assertLess(wild.index(before), wild.index("figureJoined(obj,"))
        self.assertLess(fly.index("  _sizeAvatarToLife();\n"), fly.index("figureJoined(beeAvatar,"))
        self.assertLess(kit.index("net.add(handle, butt, ferrule, hoop, bag);"), kit.index("figureJoined(net, [])"))
        names = _chunks()
        self.assertIn("07d-figures.js", names)
        self.assertLess(names.index("01-core.js"), names.index("07d-figures.js"))

    def test_a_wing_of_one_plain_colour_needs_no_second_pass(self):
        """three.js draws a see-through thing with two sides in two passes, and
        works its program out anew for each of them in every frame."""
        for name in ("07-wildlife.js", "09-models.js"):
            for made in re.findall(r"MeshBasicMaterial\(\{(.*?)\}\)", _js(name), re.S):
                if "transparent: true" in made and "DoubleSide" in made:
                    with self.subTest(name):
                        self.assertIn("forceSinglePass: true", made)


@slow("a figure of every kind drawn joined and apart in the viewer, about 25 s")
class TheSamePicture(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        ry, routes = live_yard((("july", 7, 15),))
        routes["/__yard/figures.js"] = _FIGURES.encode()
        routes["/__figures.html"] = (_PAGE % ("?memory=15.7", "figures")).encode()
        srv = ry.Server(routes)
        try:
            cls.said = ry.run_live(srv, "__figures.html")
        finally:
            srv.stop()
        cls.got = cls.said.get("out") or {}

    def setUp(self):
        self.assertEqual((self.said.get("wrong"), self.said.get("errors")), (None, []))

    def test_an_animal_of_every_kind(self):
        for when in ("animals", "night"):
            self.assertEqual(len(self.got[when]), len(_ANIMALS))
            for name, row in self.got[when].items():
                with self.subTest(name, when=when):
                    self.assertGreater(row["there"], 250, "it is not in the picture: it proves nothing")
                    self.assertLessEqual(row["off"], 6, "it looks another than it did in pieces")
                    if name.split()[1] in _WHOLE:
                        self.assertEqual(row["is"], row["was"], "it is built whole: there is nothing to join")
                        self.assertLessEqual(row["is"], 5)
                    else:
                        self.assertLessEqual(row["is"], 6)
                        self.assertLess(row["is"], row["was"])
                    if when == "night" and "bat" not in name:          # (whose fur is all but black)
                        self.assertGreater(row["glows"], 200, "it does not stand out from the dark")

    def test_its_wings_beat(self):
        for name, row in self.got["animals"].items():
            if name.split()[1] in ("butterfly", "moth") or "hummer" in name or "bat" in name:
                with self.subTest(name):
                    self.assertGreater(row["beats"], 150)

    def test_the_walker(self):
        him = self.got["walker"]
        self.assertGreater(him["there"], 1500, "nobody is there")
        self.assertGreater(him["walks"], 600, "he does not move his limbs")
        self.assertGreater(him["runs"], 600, "he runs as he walks")
        self.assertEqual((him["without"], him["with_net"]), ([2, 2], [5, 3]), "his skins, and his net's solid parts and its bag, whose two sides are two drawings")
        self.assertTrue(him["held"], "the net does not hang from his hand")

    def test_his_net(self):
        off, (was, cast), (now, casts_now) = self.got["walker"]["net"]
        self.assertLessEqual(off, 6, "it looks another than it did in pieces")
        self.assertEqual((was, now), (6, 3))
        self.assertEqual((cast, casts_now), (4, 1))

    def test_whoever_enters_a_door_waits_for_no_program(self):
        had, asked = self.got["asked"]
        self.assertLess(had, asked, "none was asked for: it proves nothing")
        self.assertEqual(self.got["door"], [0, 0, 0, 0], "the walker, the bee, its markers, and those of the next flight")

    def test_a_mirrored_piece_keeps_its_outside_out(self):
        off, was, now = self.got["odd"]
        self.assertEqual((was, now), (3, 2), "(faceted and smooth are two looks)")
        self.assertLessEqual(off, 6)

    def test_what_one_flies_as(self):
        for kind, row in self.got["flyer"].items():
            with self.subTest(kind):
                self.assertLessEqual(row["off"], 6)
                self.assertGreater(row["beats"], 200)
                self.assertLess(2 * row["is"], row["was"])

    def test_the_next_one_like_it_is_a_copy_and_the_same(self):
        again = self.got["again"]
        self.assertEqual((again["first"], again["second"], again["night"]), (0, 0, 0), "it is not as it was made: to the last dot")
        self.assertEqual((again["copies"], again["same"]), (True, True), "another figure, of the same shapes and looks")
        self.assertEqual((again["made"], again["stays"], again["nights"]), (len(_ANIMALS), len(_ANIMALS), 2 * len(_ANIMALS)),
                         "each is made once by day and once by night")

    def test_what_they_wear_stays_until_no_more_are_kept(self):
        again = self.got["again"]
        self.assertGreater(again["own"], len(_ANIMALS))
        self.assertEqual((again["thrown"], again["none"]), (0, 0), "a shape was thrown away that the next one like it wears")
        self.assertEqual((again["all"], again["left"]), (again["own"], 0))

    def test_each_beats_its_own_wings_and_goes_on_beating_them(self):
        """Until V4.95 all the bees had one setting between them, every bee
        made it a third as wide again, and after a few of them no bee's wings
        moved at all."""
        bees = self.got["bees"]
        self.assertEqual((bees["made"], bees["apart"], bees["under"], bees["shared"], bees["still"]), (1, True, True, True, True))
        self.assertEqual(len(set(bees["amps"])), 1)
        self.assertGreater(bees["amps"][0], 0.2, "nobody would see it beat")
        self.assertEqual(bees["later"], bees["amps"])

    def test_one_of_another_size_is_a_copy_as_large_as_it_is(self):
        small, same, large = self.got["bees"]["sizes"]
        self.assertEqual(small, same)
        self.assertAlmostEqual(large / small, 2, places=3)

    def test_those_not_asked_for_the_longest_go(self):
        builds = [_named(app) for _, app, _ in _ANIMALS]
        self.assertEqual(self.got["bees"]["kept"], builds[2:6])
        self.assertEqual(self.got["bees"]["then"], [builds[i] for i in (4, 5, 2, 6)], "the third was asked for again, so the fourth goes")

    def test_a_click_finds_it_and_its_shadow_follows(self):
        self.assertEqual(self.got["click"], ["fauna", "animal 0"])
        count, off, third = self.got["shadows"]
        self.assertEqual(count, len(_ANIMALS))
        self.assertLess(off, 1e-5)
        self.assertEqual(third, [7, 1.25, -9])
        self.assertEqual(self.got["seen"], [False, True, True], "the pace goes by whether an animal is in view")
        left, disposed, looks = self.got["after"]
        self.assertFalse(left)
        self.assertEqual(disposed, 0, "the next animals would wait for their look to be made again")
        self.assertLessEqual(looks, 4)


if __name__ == "__main__":
    unittest.main()

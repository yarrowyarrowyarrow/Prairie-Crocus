"""An animal, the insect one flies as and the walker are one drawing between two
joints, and look as they did (V4.92, F400; html/scene3d/07d-figures.js).

A graphics card is kept waiting by the number of drawings it is told of. The
twenty-three animals of the example yard were 236 of the 319 of a frame, ten
or more to a bee, and the walker a hundred with sixty-eight more for his
shadow. What could go wrong with joining them, and is held here, is the
picture: a piece in another place, a colour, a shine or a glow of its
neighbour's, a face turned inside out where a wing or an ear was mirrored, a
wing that no longer beats, an animal that a click does not find, a shadow that
does not follow.
"""

from __future__ import annotations

import json
import re
import unittest

from tests._support import slow
from tests.test_quick_scene import _BUILT, _PAGE, _chunks, _js, live_yard

#: One animal of every form that 09-models.js or 21-critters.js can make.
_ANIMALS = [
    ("bee", {"fuzz": "#f2c12e", "dark": "#26211c", "bands": 2, "shape": "round", "build": "round",
             "band_colours": ["#f2c12e", "#f2c12e", "#b5541c", "#26211c", "#26211c", "#e8e2d4"]}, 0.045),
    ("bee", {"fuzz": "#3a6b63", "dark": "#1d2b33", "bands": 0, "shape": "stout", "build": "stout", "metallic": True}, 0.034),
    ("bee", {"fuzz": "#8a7a63", "dark": "#2a2520", "bands": 3, "shape": "slender", "build": "slender"}, 0.034),
    ("butterfly", {"fore": "#6a5638", "hind": "#c06a38", "edge": "#c9a45a", "build": "butterfly"}, 0.06),
    ("butterfly", {"fore": "#8fb2e6", "hind": "#a8c6ee", "edge": "#2a2c34", "build": "swallowtail"}, 0.08),
    ("butterfly", {"fore": "#c08a3a", "hind": "#7a5228", "edge": "#2a1c10", "build": "skipper"}, 0.055),
    ("moth", {"fore": "#8a7a5a", "hind": "#6a5a44", "edge": "#3a3020", "build": "moth"}, 0.05),
    ("bird", {"body": "#7a5a3a", "belly": "#e0d2b0", "wing": "#3a2a1e", "build": "raptor", "anim": "perch", "perch_pitch": 1.0}, 0.56),
    ("bird", {"body": "#2f7d4f", "belly": "#d8cbb0", "wing": "#3a2a20", "hummer": True, "build": "hummer", "anim": "hover"}, 0.1),
    ("bird", {"body": "#7a6a4a", "belly": "#c0a878", "wing": "#3a3020", "build": "grouse", "anim": "walk"}, 0.56),
    ("bird", {"body": "#b79a72", "belly": "#d8c8a0", "wing": "#3a2c22", "build": "passerine", "anim": "perch"}, 0.2),
    ("fly", {"group": "bee_fly", "body": "#a88a60", "wing": "#eef4f8", "elongate": False}, 0.038),
    ("fly", {"body": "#3a6a8a", "wing": "#eef4f8", "elongate": True}, 0.07),
    ("beetle", {"body": "#b3261e", "spots": True}, 0.033),
    ("mammal", {"body": "#3a2f28", "form": "bat"}, 0.2),
    ("mammal", {"body": "#8a6f52", "form": "mouse"}, 0.2),
]

_FIGURES = _BUILT + """
const LIST = %s.map(([kind, app, m], i) => ({ kind, app: Object.assign({ kind, size: 1 }, app), size: { m, true_m: m, axis: 'z', boost: 1 }, name: 'animal ' + i, on: '', rel: '', on_id: 0,
  seed: 1000 + 977 * i, x: 6 + 1.3 * i, y: 4, h: app.anim === 'walk' ? 0 : 0.5, route: [[6 + 1.3 * i, 4, app.anim === 'walk' ? 0 : 0.5]], stops: [] }));
const out = { animals: {}, night: {}, walker: {}, flyer: {} }, W = 240, H = 180;
permaSetQuality(1); permaAdaptHold(); renderer.setAnimationLoop(null);
const yard = await get('july'); yard.plants = []; permaSetScene(yard);
const kept = new THREE.WebGLRenderTarget(W, H), eye = new THREE.PerspectiveCamera(40, W / H, 0.004, 900);
const draw = (at, far, from) => { eye.position.set(at.x + far * from[0], at.y + far * from[1], at.z + far * from[2]); eye.lookAt(at); eye.updateMatrixWorld(); castsAgain();
  renderer.setRenderTarget(kept); renderer.render(scene, eye); renderer.setRenderTarget(null); const px = new Uint8Array(W * H * 4); renderer.readRenderTargetPixels(kept, 0, 0, W, H, px); return px; };
const other = (a, b, by) => { let n = 0; for (let i = 0; i < a.length; i += 4) if (Math.max(Math.abs(a[i] - b[i]), Math.abs(a[i + 1] - b[i + 1]), Math.abs(a[i + 2] - b[i + 2])) > by) n++; return n; };
const pieces = (root) => { let n = 0; root.traverseVisible((o) => { if (o.isMesh) n += o.material.transparent && o.material.side === THREE.DoubleSide && !o.material.forceSinglePass ? 2 : 1; }); return n; };
const casts = (root) => { let n = 0; root.traverseVisible((o) => { if (o.isMesh && o.castShadow) n++; }); return n; };
const joined = figureJoined, twice = (root) => root.traverse((o) => { if (o.material && o.material.transparent) o.material.forceSinglePass = false; });
// The same thing twice: apart as it was built, each wing in its two passes; and as it is now.
const both = (make) => { figureJoined = (r) => r; const was = make(true); figureJoined = joined; const is = make(false); return [was, is]; };

let day = null;
for (const dark of [false, true]) {
  sceneNight = dark;
  const rows = both((apart) => { permaSetWildlife(LIST, {}); if (apart) twice(wildlifeGroup); _wildPrevT = 0; _wildClock = 0; let k = 0; const shots = [];
    for (const beat of [9, 26]) { for (; k < beat; k++) animateWildlife(1000 + k * 17); critShadowsNow();
      shots.push(wildlifeCritters.map((c) => { const m = drawnSizeOf(c.obj); return [draw(c.obj.position, 2.4 * m, [0.7, 0.5, 0.6]), draw(c.obj.position, 2.4 * m, [-0.3, 0.9, -0.4])]; })); }
    return { shots, of: wildlifeCritters.map((c) => pieces(c.obj)) }; });
  wildlifeGroup.visible = false; const none = wildlifeCritters.map((c) => draw(c.obj.position, 2.4 * drawnSizeOf(c.obj), [0.7, 0.5, 0.6])); wildlifeGroup.visible = true;
  LIST.forEach((l, i) => { out[dark ? 'night' : 'animals'][i + ' ' + l.kind + ' ' + (l.app.build || l.app.form || '')] = {
    off: Math.max(...[0, 1].flatMap((b) => [0, 1].map((v) => other(rows[0].shots[b][i][v], rows[1].shots[b][i][v], 3)))), there: other(rows[1].shots[1][i][0], none[i], 3),
    beats: other(rows[1].shots[0][i][0], rows[1].shots[1][i][0], 3), was: rows[0].of[i], is: rows[1].of[i],
    glows: day ? other(day[i], rows[1].shots[1][i][0], 3) : 0 }; });
  day = rows[1].shots[1].map((s) => s[0]);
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
  out.door = [of(makeWalker()), of(beeAvatar), flight(), flight()]; _lnBeside = beside; }

// The walker: standing, in his stride, at a run, and with his net out.
const POSES = [['stands', 0, false, false, false], ['walks', 1.2, true, false, false], ['runs', 4.0, true, true, false], ['net', 2.0, true, false, true]];
const men = both(() => { const him = makeWalker(); scene.add(him); him.position.set(2, terrainHeightAt(2, -3, lastTerrain), 3); him.rotation.y = 0.4; const shots = {}, mid = him.position.clone().setY(him.position.y + 0.95);
  for (const [tag, stride, moving, running, net] of POSES) { him.userData.net.visible = net; for (let i = 0; i < 30; i++) poseWalker(him, stride, moving, running, 0.05, 4000 + i * 50);
    shots[tag] = [draw(mid, 3.4, [0.3, 0.25, -1]), draw(mid, 3.4, [-0.9, 0.2, 0.5]), draw(mid.clone().setY(mid.y + 0.7), 0.8, [0.4, 0, -1])]; }
  him.userData.net.visible = false; const is = [pieces(him), casts(him)]; scene.remove(him); return { shots, is }; });
for (const [tag] of POSES) out.walker[tag] = Math.max(...[0, 1, 2].map((v) => other(men[0].shots[tag][v], men[1].shots[tag][v], 3)));
out.strides = other(men[1].shots.walks[1], men[1].shots.runs[1], 3); out.man = [men[0].is, men[1].is];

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
        wild, fly, man = _js("07-wildlife.js"), _js("06-fly.js"), _js("20b-gardener.js")
        for before in ("scaleCritterToLife(obj, spec.size);", "m.emissiveIntensity = Math.min(1.5"):
            self.assertLess(wild.index(before), wild.index("figureJoined(obj,"))
        self.assertLess(fly.index("  _sizeAvatarToLife();\n"), fly.index("figureJoined(beeAvatar,"))
        self.assertLess(man.index("right.hand.add(net);"), man.index("figureJoined(g, turns)"))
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
        for pose, off in self.got["walker"].items():
            with self.subTest(pose):
                self.assertLessEqual(off, 6)
        self.assertGreater(self.got["strides"], 600, "he does not move his limbs")
        (was, cast), (now, casts_now) = self.got["man"]
        self.assertGreater(was, 90)
        self.assertLessEqual(now, 28)
        self.assertLessEqual(casts_now, 18)
        self.assertGreater(cast, 60)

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

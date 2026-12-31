"""What the eye comes near is grown by the threads before it is there, and what
is new to a scene waits for the graphics card unseen (V4.90, F398;
html/scene3d/28m-near.js, 28ga-links.js ``newcomersWait``).

The owner, 24 December 2026: *"The way plants appear from up close is
realistic"*, and *"the sliders are not smooth whatsoever"*. A plant is drawn
whole within five metres of the eye, and the page used to work it out in the
frame that wanted it: a walk down a path stood still for a tenth of a second or
two at every new kind along it. What could go wrong with a plant that comes a
moment later, and is held here:

  * **a hole**: its picture taken away before the plant is there;
  * **never**: a job that is lost with a queue that was cleared, or behind a
    month on its way;
  * **a picture for somebody** (a still, a card) without it;
  * **something hidden for good**, because its program never came.
"""

from __future__ import annotations

import unittest

from tests._support import slow
from tests.test_quick_scene import _BUILT, _PAGE, live_yard

_NEAR = _BUILT + """
const out = {};
_bridge = { sceneShown: () => {}, sceneForeseen: () => {} };
AHEAD.still = 1e9;                       // (nobody rests: nothing is looked ahead at)
_lnBeside = () => true;                  // (as if the driver compiled beside the page, as Direct3D's does)
permaSetQuality(2);
const july = await get('july'); july.of = 1;
const rest = () => !permaQuick().waiting && !programsWanted() && !_qkWatch && lastSceneObj;
permaOfferScene(july); await until(rest, 'July');
const far = () => { controls.target.set(0, 0, 0); camera.position.set(400, 160, 400); controls.update(); camera.updateMatrixWorld(); };
far(); await until(() => !_ahAsked.size && !_ahQueue.length && !_lnSoon.length, 'the threads');

// 1. Something comes into the scene that no program is there for yet: it is not drawn until it is, and nobody else finds it hidden.
{ const seen = [], drawn = renderer.render, box = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshToonMaterial({ color: 0x336699 })), ask = _lnAsk; let there = false, asked = 0;
  renderer.render = function (s, c) { if (s === scene && !renderer.getRenderTarget()) seen.push(box.layers.mask); return drawn.call(this, s, c); };
  _lnAsk = (walk) => { const had = new Set(renderer.info.programs), n = ask(walk); asked++; for (const p of renderer.info.programs) if (!had.has(p)) p.isReady = () => there; return n; };
  scene.add(box);
  const outside = []; const frames = async (n) => { const was = seen.length; await until(() => { outside.push(box.layers.mask); return seen.length >= was + n; }, 'a few frames'); };
  const come = LINKS.come; LINKS.come = 1e9;            // (however long four frames take: on a slow machine they took longer than anything is waited for)
  await frames(4); const hid = seen.slice(-3); there = true; await frames(3); const shown = seen.slice(-2);
  // One whose program never comes is drawn all the same, as it always was: then the frame waits.
  const other = new THREE.Mesh(box.geometry, new THREE.MeshPhongMaterial({ color: 0x996633 })), how = []; there = false; LINKS.come = 60;
  scene.add(other); renderer.render = function (s, c) { if (s === scene && !renderer.getRenderTarget()) how.push(other.layers.mask); return drawn.call(this, s, c); };
  await until(() => how.length > 2 && how[how.length - 1] === 1, 'the one that never comes', 20000);
  out.newcomer = { hid: hid, shown: shown, outside: [...new Set(outside)], asked: asked, never: [how[0], how[how.length - 1]] };
  LINKS.come = come; renderer.render = drawn; _lnAsk = ask; scene.remove(box, other); }

// From here each step is taken by hand.
renderer.setAnimationLoop(null);
let clock = 1e7, mine = 0; const make = handArrays; handArrays = function () { mine++; return make.apply(this, arguments); };
const step = (still) => { clock += 1000; mine = 0; stepHandModels(clock, still); stepWoodyParts(clock, still); return mine; };
const at = (x, y, z, off) => { controls.target.set(x, y, z); camera.position.set(x + off, y + 0.2, z); controls.update(); camera.updateMatrixWorld(); };
const key = (b) => handGeoKey(b.model, b.stage, b.v, 2, b.mh, b.mw), drawnFar = (it) => it.b.card ? it.b.card.geometry.attributes.aGone.getX(it.i) : it.b.ref.geometry.attributes.aGone.getX(it.i);
const answered = (it) => until(() => handGeoHas(key(it.b)), 'a thread'), quiet = () => until(() => !_ahAsked.size && !_ahQueue.length, 'the threads');
// The same yard put up again, with none of its whole plants there yet, and the eye far off. The plant to try: the farthest from the rest.
const again = async () => {
  await quiet(); permaSetScene(Object.assign({}, lastSceneObj)); far();
  for (const k of [..._HAND_GEO.keys()]) if (k.split('|')[3] === '2' || k.includes('/')) _HAND_GEO.delete(k);
  step(); return _hand.items.map((it) => [Math.min(..._hand.items.filter((o) => o.b !== it.b).map((o) => Math.hypot(o.x - it.x, o.z - it.z))), it]).sort((a, b) => b[0] - a[0])[0][1];
};

// 2. The eye jumps to one: it stays its picture, and is asked for before everything else; and then it is there whole.
const programs = () => renderer.info.programs.length;
{ const it = await again(), had = programs();
  at(it.x, it.y, it.z, 1.2); const before = step(), k = _hand.items.indexOf(it);
  out.jump = { mine: before, shown: _hand.shown.has(k), picture: drawnFar(it), asked: _ahOut.has(key(it.b)) || _ahQueue.some((j) => j.now && j.key === key(it.b)) };
  await answered(it);
  out.jump.then = { mine: step(), shown: _hand.shown.has(k), picture: drawnFar(it), slots: it.b.near.used >= 1, stands: handStands(_HAND_GEO.get(key(it.b))) };
  renderer.render(scene, camera); out.jump.programs = programs() - had; }

// 3. A little further off than that it is asked for, after what somebody waits for; and is whole as soon as the eye is there.
{ const it = await again(); out.round = {};
  const send = _ahSend; _ahSend = () => {};                            // (what is asked stays in the queue, to be looked at)
  _ahQueue = [{ key: 'waited for', first: 2, quiet: false, ask: { what: 'bark' }, has: () => false }];
  at(it.x, it.y, it.z, 1.3 * HAND_NEAR.reach[2]); out.round.mine = step();
  out.round.queue = _ahQueue.map((j) => [j.key === 'waited for' ? 'waited for' : j.key === key(it.b) ? 'it' : 'others', !!j.quiet, !!j.now]).filter((r) => r[0] !== 'others');
  const n = _ahQueue.length; step(); out.round.once = _ahQueue.length === n;
  // The eye goes on to it before it is there: it is before the others now.
  at(it.x, it.y, it.z, 1.2); step(); out.round.front = [_ahQueue[0].now, _ahQueue.filter((j) => j.key === key(it.b)).length, _ahQueue.findIndex((j) => j.key === 'waited for') > 0];
  out.round.next = _ahQueue[_ahNext({ did: new Set(['bark']) }, () => true)].now;
  out.round.nearest = _ahQueue.filter((j) => j.now).findIndex((j) => j.key === key(it.b));
  _ahQueue = []; _ahSend = send;                                       // the queue is cleared, as for a month that is asked for: it is asked for again
  step(); await answered(it); out.round.then = [step(), _hand.shown.has(_hand.items.indexOf(it))]; }

// 4. A shrub's flowers and fruit are the same.
{ await again(); const it = partItem(_wp, 0);
  const had = programs(), gone = () => it.b.mesh.geometry.attributes.aGone.getX(it.i);
  at(it.x, it.y, it.z, 0.6); out.parts = { mine: step(), shown: _wp.shown.size, picture: gone() };
  await until(() => !_ahAsked.size && !_ahQueue.length, 'the parts');
  out.parts.then = [step(), _wp.shown.size > 0, _wp.shown.has(0), gone()];
  renderer.render(scene, camera); out.parts.programs = programs() - had; }

// 5. A picture for somebody has them all, and so has a page without threads.
{ let it = await again(); at(it.x, it.y, it.z, 1.2); out.still = [step(true) > 0, _hand.shown.has(_hand.items.indexOf(it)), _wp.shown.size > 0];
  it = await again(); const threads = _ahThreads; _ahThreads = []; at(it.x, it.y, it.z, 1.2); out.alone = [step() > 0, _hand.shown.has(_hand.items.indexOf(it))]; _ahThreads = threads; }
out.wrong = [..._ahWrong];
handArrays = make;
return out;
"""


@slow("the viewer opened by the clock on the wall, and its near plants grown one by one")
class WhatTheEyeComesNear(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        ry, routes = live_yard((("july", 7, 15),))
        routes["/__yard/near.js"] = _NEAR.encode()
        routes["/__near.html"] = (_PAGE % ("?threads=1&memory=15.7", "near")).encode()
        srv = ry.Server(routes)
        try:
            cls.said = ry.run_live(srv, "__near.html")
        finally:
            srv.stop()
        cls.got = cls.said.get("out") or {}

    def setUp(self):
        self.assertEqual((self.said.get("wrong"), self.said.get("errors")), (None, []))
        self.assertEqual(self.got["wrong"], [], "a thread could not make one")

    def test_one_that_is_not_there_yet_stays_its_picture(self):
        jump = self.got["jump"]
        self.assertEqual((jump["mine"], jump["shown"], jump["picture"], jump["asked"]), (0, False, 0, True), "the page grew it in the frame, or took its picture away")
        then = jump["then"]
        self.assertEqual((then["mine"], then["shown"], then["picture"], then["slots"]), (0, True, 1, True))
        self.assertTrue(then["stands"], "it is kept while the scene stands")
        self.assertEqual(jump["programs"], 0, "what draws it had been asked for with its scene")

    def test_what_will_be_near_is_asked_for_on_the_way(self):
        row = self.got["round"]
        self.assertEqual(row["mine"], 0)
        self.assertEqual(row["queue"], [["waited for", False, False], ["it", True, False]], "after what somebody waits for")
        self.assertTrue(row["once"], "it is asked for again and again")
        self.assertEqual(row["front"], [True, 1, True], "once the eye is there it goes before everything")
        self.assertTrue(row["next"], "and a thread takes it before another of the kind it has just made")
        self.assertEqual(row["nearest"], 0, "the nearest first")
        self.assertEqual(row["then"], [0, True])

    def test_a_shrubs_flowers_and_fruit(self):
        parts = self.got["parts"]
        self.assertEqual((parts["mine"], parts["shown"], parts["picture"]), (0, 0, 0))
        self.assertEqual(parts["then"], [0, True, True, 1])
        self.assertEqual(parts["programs"], 0)

    def test_a_picture_for_somebody_waits_for_nobody(self):
        self.assertEqual(self.got["still"][:2], [True, True])

    def test_without_threads_it_is_as_it_was(self):
        self.assertEqual(self.got["alone"], [True, True])

    def test_what_is_new_to_the_scene_waits_unseen(self):
        new = self.got["newcomer"]
        self.assertEqual(new["hid"], [0, 0, 0], "drawn before its program was there: that frame stood still")
        self.assertEqual(new["shown"], [1, 1])
        self.assertEqual(new["outside"], [1], "somebody else found it hidden: a click, or a picture")
        self.assertEqual(new["asked"], 2, "each is asked for once")
        self.assertEqual(new["never"], [0, 1], "one whose program never comes is drawn all the same")


if __name__ == "__main__":
    unittest.main()

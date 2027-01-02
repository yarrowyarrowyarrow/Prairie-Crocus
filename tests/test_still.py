"""What stands still in a yard is not worked out again in every frame, and what
looks the same is one drawing (V4.92, F400; html/scene3d/01f-still.js,
06d-markers.js, 02c-site.js ``surfacesJoined``, 02e-furniture.js
``furnitureJoined``).

The owner, 24 December 2026: *"the sliders are not smooth whatsoever"*, with
the example park at 34 to 36 frames a second and their graphics card busy for a
sixth of the time: it was kept waiting by the number of drawings it is told of,
1,921 to a frame. What could go wrong with leaving some of them out, and is held
here:

  * **a shadow left behind**, or one that is missing: of what moved, came, went
    or was cut down, under another sun, in a map of another size, on a card that
    went away and came back;
  * **a thing left behind** where it was, since nobody works out its place;
  * **a plant that cannot be clicked**, since the picture no longer holds its
    body;
  * **a surface under one that it lay over**, or a marker behind one that it is
    in front of.
"""

from __future__ import annotations

import unittest

from tests._support import slow
from tests.test_quick_scene import _BUILT, _PAGE, _js, live_yard

_STILL = _BUILT + """
const out = {}, gl = renderer.getContext(), told = { shown: 0 };
_bridge = { sceneShown: () => { told.shown++; }, sceneForeseen: () => {} };
AHEAD.still = 1e9;                       // (nobody rests: nothing is looked ahead at)
const sure = CASTS.sure; CASTS.sure = 1e9;   // (nor is anything drawn again for safety's sake, but where that is looked at)
const again = CASTS.again; CASTS.again = 1e9;   // (nor does what has stopped go back among the still ones, but where that is waited for: on a slow machine two frames take longer than its second and a half)
permaSetQuality(2);
const all = {}; for (const name of ['july', 'evening', 'august']) { all[name] = await get(name); all[name].of = 1; }
const rest = () => !permaQuick().waiting && !programsWanted() && !_qkWatch && lastSceneObj;
// From here each frame is taken by hand; but for a scene on its way, which the loop puts together as it does for a person.
let t = performance.now();
const put = async (sc, what) => { const n = told.shown; renderer.setAnimationLoop(viewLoop); if (sc) permaOfferScene(sc); await until(() => (!sc || told.shown > n) && rest(), what);
  renderer.setAnimationLoop(null); t = Math.max(t, performance.now()); };
const wait = (ms) => new Promise((ok) => setTimeout(ok, ms));

const read = (m) => { const px = new Uint8Array(m.width * m.height * 4); renderer.readRenderTargetPixels(m, 0, 0, m.width, m.height, px); return new Uint32Array(px.buffer); };
const nobody = new THREE.PerspectiveCamera(50, 1, 0.01, 0.011); nobody.position.set(0, 900, 0); nobody.updateMatrixWorld();
let whole = null, last = '';
// One frame of the loop's; and then every shadow drawn afresh, into another map. [what the frame did, dots of the two that differ, whether anything stands in it, dots where only one of them has a shadow]
const look = (ms) => {
  const had = Object.assign({}, _cs.frames); t += ms || 100; viewLoop(t);
  const how = Object.keys(had).filter((k) => _cs.frames[k] !== had[k]).join('+') || 'not drawn';
  const mine = read(sun.shadow.map), keep = sun.shadow.map, stale = _cs.stale, size = sun.shadow.mapSize;
  if (!whole || whole.width !== size.x) whole = new THREE.WebGLRenderTarget(size.x, size.y, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
  CASTS.on = false; sun.shadow.map = whole; renderer.render(scene, nobody); sun.shadow.map = keep; CASTS.on = true; _cs.stale = stale;
  const fresh = read(whole); let other = 0, drawn = 0, edge = 0;
  for (let i = 0; i < fresh.length; i++) { if (fresh[i] !== mine[i]) { other++; if ((fresh[i] === 0xffffffff) !== (mine[i] === 0xffffffff)) edge++; } if (fresh[i] !== 0xffffffff) drawn++; }
  last = hash(mine); return [how, other, drawn > 2000, edge];
};
const run = (n, ms, each) => { const rows = []; for (let i = 0; i < n; i++) { if (each) each(i); rows.push(look(ms)); } return { how: rows.map((r) => r[0]), other: Math.max(...rows.map((r) => r[1])), there: rows.every((r) => r[2]), edge: Math.max(...rows.map((r) => r[3])), map: last }; };
// Is everything of the design where its own numbers say? [whether there is much of it, who works its place out in every frame, the farthest that one is off]
const places = () => {
  const own = new THREE.Matrix4(), world = new THREE.Matrix4(); let n = 0, off = 0; const auto = [];
  designGroup.traverse((o) => { n++; if (o.matrixAutoUpdate) auto.push(o.userData.part || o.name || o.type);
    own.compose(o.position, o.quaternion, o.scale); world.multiplyMatrices(o.parent.matrixWorld, own);
    for (let i = 0; i < 16; i++) off = Math.max(off, Math.abs(own.elements[i] - o.matrix.elements[i]), Math.abs(world.elements[i] - o.matrixWorld.elements[i])); });
  return [n > 60, auto, off];
};
const view = (x, y, z, ax, ay, az) => { camera.position.set(x, y, z); controls.target.set(ax, ay, az); controls.update(); camera.updateMatrixWorld(); };
const picture = () => permaSnapshot({ width: 480, height: 320, pixelRatio: 1, mime: 'image/png', alone: true });
// How many dots of two pictures are another colour.
const apart = async (a, b) => { const [p, q] = await Promise.all([a, b].map(async (url) => { const im = new Image(), c = document.createElement('canvas'); im.src = url; await im.decode(); c.width = im.width; c.height = im.height;
    const g = c.getContext('2d'); g.drawImage(im, 0, 0); return new Uint32Array(g.getImageData(0, 0, c.width, c.height).data.buffer); })); let n = 0; for (let i = 0; i < p.length; i++) if (p[i] !== q[i]) n++; return n; };
// How many drawings a frame is, its shadows with it.
const calls = () => { const had = renderer.info.autoReset; renderer.info.autoReset = false; renderer.info.reset(); t += 100; viewLoop(t); const n = renderer.info.render.calls; renderer.info.autoReset = had; return n; };

const laid = async (n, ms) => { await wait(again + 200); CASTS.again = again; const rows = run(n, ms); CASTS.again = 1e9; return rows; };        // what has stopped is one of the still ones again
const settle = async () => { run(1); await laid(1); };        // (the last lot of a month was handed to the card a moment ago: it has just moved)

await put(all.july, 'July'); permaShowView('street');
await put(null, 'its programs');

// 1. A yard that stands still, looked at from here and there.
await settle(); out.stands = run(4); out.looks = run(3, 100, () => { controls.target.x += 0.6; camera.position.x += 1.2; });
CASTS.on = false; const drew = calls(); CASTS.on = true; run(2); out.calls = [calls(), drew];
out.places = { july: places() };
const floor = CASTS.frames; CASTS.sure = CASTS.frames = 0; out.sure = run(2); CASTS.frames = 3; out.floor = run(6); CASTS.sure = 1e9; CASTS.frames = floor; out.sure.after = [sure, floor];

// 2. What is drawn for its shadow alone: in the picture it is nothing, and a click finds it.
{ const light = []; scene.traverse((o) => { if (o.layers.mask === 1 << CASTS_ONLY) light.push(o); });
  const west = Math.min(...all.july.boundary.map(([x]) => x));          // (the beds are along that side; the yard grew on the other, V5.37)
  view(west + 3.25, 0.7, 3, west + 9.25, 0.3, 0); run(1);          // (from low down, where one stands in front of another)
  const pots = []; plantsGroup.traverse((o) => { if (o.isInstancedMesh && o.userData.pickId) pots.push(o); });
  const picks = () => { const got = []; for (let i = 1; i < 60; i++) for (let j = 1; j < 40; j++) { _ptr.set(i / 30 - 1, 1 - j / 20); _ray.setFromCamera(_ptr, camera); const hit = _ray.intersectObjects(pots, false)[0]; got.push(hit ? hit.object.userData.pickId[hit.instanceId] : null); } return got; };
  const found = picks(), as = picture(); _ray.layers.set(0); const without = picks(); _ray.layers.enable(CASTS_ONLY);
  for (const o of light) o.layers.mask = 1; const drawn = picture(), before = picks(); for (const o of light) o.layers.set(CASTS_ONLY);
  const click = found.findIndex((k) => k !== null), r = renderer.domElement.getBoundingClientRect(), hit = scenePick(r.left + r.width * (Math.floor(click / 39) + 1) / 60, r.top + r.height * (click % 39 + 1) / 40);
  out.light = { bodies: light.length, parts: [...new Set(light.map((o) => o.isInstancedMesh && o.userData.part))].sort(), apart: await apart(as, drawn), as_before: String(found) === String(before), missed: found.filter((k, i) => k !== without[i]).length, click: !!hit && hit.key === found[click] };
  permaShowView('street'); await put(null, 'its programs'); }

// 3. A walk: his own figure goes, and what he brushes by leans. (Each frame a twentieth of a second. His shadow is laid again however little he stirs.)
const stirs = MAN.still; MAN.still = 0; permaSetWalkMode(true); await until(() => walkAvatar.userData.man, 'the walker'); run(2, 50);
{ const kinds = new Map(); for (const e of _brushIndex().plants) if (!kinds.has(e.p.common_name)) kinds.set(e.p.common_name, e);
  const by = [...kinds.values()].slice(0, 4), one = by[0]; let leant = 0;
  out.walks = run(24, 50, (i) => { const p = by[i >> 3 & 3 % by.length].p; walkAvatar.position.x = p.x + 0.25; walkAvatar.position.z = -p.y; leant = Math.max(leant, _brush.plants.filter((e) => e.moving).length); });
  out.leant = leant;
  // Which of them lean is what asking every one of them says.
  { const sees = []; for (const e of by) { for (const o of _brush.plants) { o.moving = false; o.sx.a = o.sx.v = o.sy.a = o.sy.v = 0; }
      walkAvatar.position.x = e.p.x + 0.93 * brushReach(e.p); walkAvatar.position.z = -e.p.y; const wx = walkAvatar.position.x, wy = -walkAvatar.position.z;
      const want = _brush.plants.filter((o) => { const l = leanWanted(o.p, wx, wy); return l.x || l.y; }); _leanPlants(0.05, walkAvatar);
      const got = _brush.plants.filter((o) => o.moving); sees.push(want.length > 0 && want.length === got.length && want.every((o) => got.includes(o))); }
    out.asked = sees; }
  // He stands among them: once they have leant as far as they will, nothing is written for them any more.
  for (let i = 0; i < 160; i++) { t += 50; stepBrush(t); }
  const wrote = () => [..._brush.meshes.keys()].reduce((n, m) => n + m.instanceMatrix.version, 0), had = wrote(); for (let i = 0; i < 20; i++) { t += 50; stepBrush(t); }
  out.settled = [_brush.plants.some((e) => e.moving && Math.abs(e.sx.a) + Math.abs(e.sy.a) > 0.01), wrote() - had];
  out.among = run(2, 50);
  // He goes, and they stand up again; and by and by they are among the still ones.
  walkAvatar.position.x += 300; run(1, 50); for (let i = 0; i < 160; i++) { t += 50; stepBrush(t); }
  out.gone = run(2, 50); out.rested = await laid(2, 50); out.moving = _cs.moving.length && _cs.moving.every((o) => { let p = o; while (p && p !== walkAvatar) p = p.parent; return p === walkAvatar; }); }
out.places.walk = places();
// Standing there he only breathes: his shadow is laid again when that would show in it, and nobody else's is.
MAN.still = stirs; walkAvatar.position.set(-4, 0, 6); for (let i = 0; i < 40; i++) { t += 50; walkStep(t); } run(2, 50); out.breathes = run(40, 50); out.breathes.fine = sun.shadow.mapSize.x / 1024; out.never = _cs.rec.get(walkAvatar.userData.man.body).moves;
permaSetWalkMode(false); run(1); out.back = run(3);

// 4. A thing that comes, is moved, is cut, is hidden, and goes.
{ const box = new THREE.Mesh(new THREE.BoxGeometry(3, 3, 3), new THREE.MeshStandardMaterial({ color: 0x884422 })), at = out.box = {}; box.castShadow = true; box.position.set(0, 9, 0);
  designGroup.add(box); at.comes = run(2);
  at.moved = run(2, 100, () => { box.position.x += 1; }); at.stays = run(2);
  box.geometry = new THREE.BoxGeometry(1, 5, 1); at.cut = run(2); at.rests = await laid(2);
  box.geometry.attributes.position.setX(0, 4); box.geometry.attributes.position.needsUpdate = true; at.written = run(1); await laid(1);
  box.visible = false; at.hidden = run(2); box.visible = true; at.shown = run(2); designGroup.remove(box); at.goes = run(2); }

// 5. Fly, and its markers.
permaSetBeeTargets([...new Set(all.july.plants.filter((p) => inBloomNow(p)).map((p) => String(p.plant_id)))], 'Bumble bee', 'bee', [], null);
permaSetBeeMode(true); beeGraceUntil = 1e15; out.flies = run(3, 50); out.places.fly = places();
out.markers = { flowers: beeBeacons.length, drawings: beaconGroup.children.length };
{ // Which of them are lit (V5.27, F565): all, one of each kind, none; and an unlit one is drunk from as a lit one is.
  // (Each kind that flowers here is a single plant: a fellow of each, three metres off, is told of and not drawn. And what is out of flower feeds its caterpillars.)
  const yard = lastSceneObj.plants, green = new Set(yard.filter((p) => !inBloomNow(p)).map((p) => String(p.plant_id)).slice(0, 2)); beeHostIds = green;
  lastSceneObj.plants = yard.concat(yard.filter((p) => inBloomNow(p) || green.has(String(p.plant_id))).map((p) => Object.assign({}, p, { x: p.x + 3, y: p.y + 1 }))); rebuildBeacons();
  const facets = () => { const m = beaconGroup.children.find((o) => o.name === 'facets'); return m ? m.geometry.instanceCount : 0; };
  const many = () => { const m = beaconGroup.children.find((o) => o.name === 'markers'); return m ? m.geometry.instanceCount - facets() : 0; }, keys = () => beeLamps.map((b) => b.key).sort().join(' '), lit = out.lit = { flowers: beeBeacons.length, kinds: new Set(beeBeacons.map((b) => b.pid)).size, all: many(), green: [beeHosts.length, facets()] };
  permaSetBeeLights('one'); lit.one = many(); lit.green.push(facets()); lit.pids = new Set(beeLamps.map((b) => b.pid)).size; const first = keys(), stood = camera.position.clone();
  camera.position.x += 6; run(1, 50); rebuildBeacons(); lit.stays = keys() === first; lit.said = document.getElementById('bee-hint').textContent;
  permaSetBeeLights('none'); lit.none = many(); lit.green.push(facets()); lit.there = beeBeacons.length; const one = beeBeacons[0];
  camera.position.copy(one.pos); beeGraceUntil = 0; run(1, 50); lit.drunk = [one.visited, beeKinds.has(one.pid)]; beeGraceUntil = 1e15;
  permaSetBeeLights('all'); lit.back = many(); permaSetBeeMode(false); permaSetBeeLights('one'); permaSetBeeMode(true); beeGraceUntil = 1e15; run(1, 50);
  // A new flight, with one of each kind lit already: the nearest of its kind to where it starts, or the next that is a metre from another light.
  lit.fresh = [many(), nectarCount().got, beeLamps[0].key === nearestUnvisited().b.key]; permaSetBeeLights('all'); camera.position.copy(stood); lastSceneObj.plants = yard; beeHostIds = new Set(); }
permaSetBeeMode(false); run(1);
{ const was = camera.position.clone(), of = (z, phase) => ({ pos: new THREE.Vector3(0, 1, z), phase: phase, visited: false }), flowers = [of(-5, 0.1), of(-9, 0.2), of(-7, 0.3)], hosts = [of(-8, 0.4)];
  const group = flyMarkers(flowers, hosts), mesh = group.children.find((o) => o.name === 'markers').geometry, order = () => [0, 1, 2, 3].map((i) => mesh.attributes.aMark.getZ(i)), is = () => [0, 1, 2, 3].map((i) => mesh.attributes.aIs.getX(i) + 2 * mesh.attributes.aIs.getY(i));
  camera.position.set(0, 1, 0); markersNow(1000, 0.02); out.markers.order = order(); out.markers.is = is();
  camera.position.set(0, 1, -20); markersNow(1020, 0.02); out.markers.behind = order(); const version = mesh.attributes.aMark.version; markersNow(1040, 0.02); out.markers.stays = mesh.attributes.aMark.version === version;
  flowers[2].visited = true; markerDrunk(); markersNow(1060, 0.02); out.markers.drunk = is(); camera.position.copy(was); camera.updateMatrixWorld(); }

// 6. Another hour, another month, and a shrub pulled out.
await put(all.evening, 'the evening'); landLight(); run(1); out.evening = run(3);
await put(all.august, 'August'); await settle(); out.august = run(3); out.places.august = places(); out.light.august = 0; designGroup.traverse((o) => { if (o.layers.mask === 1 << CASTS_ONLY) out.light.august++; });
{ const shrub = all.august.plants.filter((p) => /shrub/.test(p.plant_type || '')).sort((a, b) => b.height_m - a.height_m)[0];
  await put(Object.assign({}, all.august, { of: 2, plants: all.august.plants.filter((p) => p !== shrub) }), 'one pulled out'); await settle(); out.pulled = run(2); out.places.pulled = places(); }

// 7. Lawns, beds and paths of one look are one drawing, and so are benches: and the picture is the same. (Two of each: one by itself, and one half over the first.
// No plants in it: which side of one its far picture shows goes by where the eye was before, so the same scene set down twice is another by a few dots of them.)
{ const site = surfacesJoined, chairs = furnitureJoined, things = thingsJoined, seen = [], many = (which) => { let n = 0; designGroup.traverse((o) => { if (o.isMesh && (!which || which.test(o.name))) n++; }); return n; };
  const lie = all.july.surfaces.flatMap((s) => [s].concat(/^(bed|mulch|gravel)$/.test(s.kind) ? [[11, 3], [0.6, 0.4]].map(([dx, dy]) => Object.assign({}, s, { ring: s.ring.map(([x, y]) => [x + dx, y + dy]) })) : []));
  const sc = Object.assign({}, all.july, { surfaces: lie, structures: [['bench', 3, 3, 40], ['bench', -4, 2, 130], ['fire_pit', 0, 6, 0], ['bench', 5, -3, 10]].map(([id, x, y, turn]) => ({ struct_id: id, name: id, x: x, y: y, size_m: id === 'bench' ? 1.8 : 1.2, height_m: 1, width_m: 0.6, bearing_deg: turn })) });
  for (const joined of [true, false]) { if (!joined) { surfacesJoined = () => {}; furnitureJoined = (group, own) => own.forEach((o) => group.add(o));
      thingsJoined = (group, all) => { const by = new Map(); all.forEach((x, i) => { const k = x.at.elements.join(); (by.get(k) || by.set(k, []).get(k)).push(x); }); return [...by.values()].flatMap((own) => things(group, own)); }; }
    permaSetScene(sc); await until(() => permaModelsReady(), 'what the benches wear'); thingsNow(); plantsGroup.visible = false; const eyes = []; for (const v of [[0, 30, 26, 0, 0, 0], [3, 2.2, 12, 0, 0.5, 0], [-9, 5, -8, 0, 0, 0]]) { view(...v); renderer.render(scene, camera); eyes.push(picture()); } seen.push([many(), eyes, many(/^surface:/), many(/^thing:/), new Set(designGroup.children.filter((o) => /^thing:/.test(o.name)).map((o) => o.name)).size]); }
  surfacesJoined = site; furnitureJoined = chairs; thingsJoined = things;
  out.joined = { meshes: [seen[0][0], seen[1][0]], surfaces: [seen[0][2], seen[1][2]], things: [seen[0][3], seen[1][3], seen[0][4]], apart: [] }; for (let i = 0; i < 3; i++) out.joined.apart.push(await apart(seen[0][1][i], seen[1][1][i]));
  // A lawn laid over a bed stays over it; one that touches nothing goes with its like.
  const mats = { lawn: new THREE.MeshBasicMaterial({ color: 0x559944, depthWrite: false }), bed: new THREE.MeshBasicMaterial({ color: 0x553322, depthWrite: false }) }, group = () => { const g = new THREE.Group();
    for (const [kind, x, w, order] of [['lawn', 0, 10, -9], ['bed', 0, 4, -7], ['lawn', 1, 2, -5], ['lawn', 20, 4, -4.9], ['bed', 20.5, 1, -4.8], ['bed', -20, 2, -4.7]]) { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, w).rotateX(-Math.PI / 2).translate(x, 0, 0), mats[kind]); m.name = 'surface:' + kind; m.renderOrder = order; g.add(m); } return g; };
  const above = new THREE.OrthographicCamera(-25, 25, 8, -8, 0.1, 50), drawn = (g) => { const s = new THREE.Scene(), at = new THREE.WebGLRenderTarget(250, 80); above.position.set(0, 20, 0); above.lookAt(0, 0, 0); above.updateMatrixWorld(); s.add(g); renderer.setRenderTarget(at); renderer.render(s, above); renderer.setRenderTarget(null); return hash(read(at)); };
  const before = drawn(group()), g = group(); surfacesJoined(g); out.joined.over = { same: drawn(g) === before, are: g.children.map((o) => (o.userData.areas || [0]).length) }; }

// 8. A slow machine's plainer shadows are a map of another size.
await put(all.august, 'August again'); run(2);
{ let rung = ''; for (let i = 0; i < 5 && rung !== 'shadows'; i++) rung = permaAdaptStep(1);
  await put(null, 'plainer shadows'); out.eased = Object.assign(run(3), { rung: rung, wide: [sun.shadow.map.width, _cs.still.width] }); }

// 9. The graphics card taken away, and given back.
{ const el = renderer.domElement, ext = gl.getExtension('WEBGL_lose_context'), on = (n) => new Promise((ok) => el.addEventListener(n, () => setTimeout(ok, 0), { once: true })), n = told.shown;
  let went = on('webglcontextlost'); ext.loseContext(); await went; went = on('webglcontextrestored'); ext.restoreContext(); await went;
  const had = _cs.frames.still; renderer.render(scene, camera); out.new_card = _cs.frames.still - had; renderer.setAnimationLoop(viewLoop);      // (the yard is made again: this is the frame before)
  await until(() => told.shown > n && rest(), 'the yard again'); renderer.setAnimationLoop(null); t = Math.max(t, performance.now()); while (gl.getError()) { /* read */ }
  whole = null; run(1); out.came_back = run(3); out.wrong = gl.getError(); out.on = CASTS.on; }
return out;
"""


class WhatTheChunksPromise(unittest.TestCase):

    def test_every_ray_that_looks_for_a_plant_sees_what_only_casts(self):
        """A body that is drawn for its shadow alone is on a layer of its own,
        and three.js's own ray does not look there."""
        for name in ("01-core.js", "16-editing.js"):
            with self.subTest(name):
                self.assertIn("pickingRay()", _js(name))
        # The plant that is pulled is the one scenePick finds, with 01-core.js's ray (V5.13, F514).
        self.assertIn("plantPressed(scenePick(", _js("16-editing.js"))
        self.assertEqual(_js("17-anim.js").count("new THREE.Raycaster()"), 1, "one more ray: does it look for plants? (the other looks for animals)")


@slow("the viewer opened by the clock on the wall, its shadows drawn twice in every frame of a walk")
class AYardThatStandsStill(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        ry, routes = live_yard((("july", 7, 15), ("evening", 7, 19), ("august", 8, 15)))
        routes["/__yard/still.js"] = _STILL.encode()
        routes["/__still.html"] = (_PAGE % ("?threads=1&memory=15.7", "still")).encode()
        srv = ry.Server(routes)
        try:
            cls.said = ry.run_live(srv, "__still.html")
        finally:
            srv.stop()
        cls.got = cls.said.get("out") or {}

    def setUp(self):
        self.assertEqual((self.said.get("wrong"), self.said.get("errors")), (None, []))

    def _right(self, row, said=""):
        self.assertEqual(row["other"], 0, f"{said}: the shadows are not what they would be if all were drawn")
        self.assertTrue(row["there"], f"{said}: nothing stands in the map")

    def test_a_yard_that_stands_still_draws_no_shadow_again(self):
        for name in ("stands", "looks", "back"):
            with self.subTest(name):
                self._right(self.got[name], name)
                self.assertEqual(set(self.got[name]["how"]), {"kept"})
        self._right(self.got["sure"], "for safety's sake")
        self.assertEqual(self.got["sure"]["how"], ["still", "still"], "what the browser lost in the middle of them would stay")
        ms, frames = self.got["sure"]["after"]
        self.assertLessEqual(ms, 10000)
        self.assertTrue(30 <= frames <= 150, "no oftener than that, and at thirty a second still every five seconds")
        # V5.32: on a computer where drawing all of them takes as long as the five seconds are, each
        # frame came after them and drew all of them again.
        self._right(self.got["floor"], "no oftener than so many frames")
        self.assertEqual(self.got["floor"]["how"], ["kept", "kept", "kept", "still", "kept", "kept"])
        kept, before = self.got["calls"]
        self.assertLess(kept, 0.7 * before, "a frame makes as many drawings as it did")

    def test_the_walker_and_what_he_brushes_are_drawn_over_the_rest(self):
        self.assertGreater(self.got["leant"], 0)
        for name in ("walks", "among", "gone", "rested"):
            with self.subTest(name):
                self._right(self.got[name], name)
        self.assertGreater(self.got["walks"]["how"].count("over"), 16)
        self.assertTrue(self.got["moving"], "what he brushed by goes on being drawn in every frame")

    def test_a_man_who_only_breathes(self):
        """V4.98, F406. He is never quite still, and a map laid for every breath
        would be one laid in every frame that somebody stands and looks."""
        row = self.got["breathes"]
        self.assertGreater(row["how"].count("kept"), 28, row["how"])
        self.assertGreater(row["how"].count("over"), 0, "his shadow never follows him")
        self.assertNotIn("still", row["how"], "all the others are drawn again for him")
        self.assertTrue(self.got["never"], "he was put among what stands still: the next breath draws all of them again")
        # (Twenty-five dots of a map of 1,024: a finer one has as many more along the same edge, V5.12.)
        self.assertLess(row["edge"], 25 * row["fine"], "it shows that his shadow is an old one")

    def test_only_what_he_is_near_is_asked_and_only_what_moves_is_written(self):
        self.assertEqual(self.got["asked"], [True] * len(self.got["asked"]))
        leans, wrote = self.got["settled"]
        self.assertTrue(leans, "nothing leant beside him")
        self.assertEqual(wrote, 0, "a plant that has leant as far as it will is written again")

    def test_whatever_changes_is_seen(self):
        box = self.got["box"]
        for name, row in box.items():
            with self.subTest(name):
                self._right(row, name)
        maps = [box[n]["map"] for n in ("comes", "moved", "cut", "written", "hidden")]
        self.assertEqual(len(set(maps)), 5, "one of them left no mark in the map: it proves nothing")
        self.assertEqual(box["hidden"]["map"], box["goes"]["map"])
        self.assertEqual(box["goes"]["map"], self.got["back"]["map"], "something of it stayed")
        self.assertEqual(box["comes"]["how"], ["still", "kept"])
        self.assertEqual(box["moved"]["how"], ["still", "over"], "what moves is drawn by itself, over the rest")
        self.assertEqual((box["stays"]["how"], box["stays"]["map"]), (["kept", "kept"], box["moved"]["map"]), "it has stopped: nothing is drawn")

    def test_another_sun_and_another_yard(self):
        for name in ("evening", "august", "pulled"):
            with self.subTest(name):
                self._right(self.got[name], name)
                self.assertEqual(self.got[name]["how"][-1], "kept")
        flies = self.got["flies"]                      # (there he stands, for scale, and breathes)
        self.assertEqual((flies["how"][-1], flies["there"]), ("kept", True))
        self.assertLess(flies["edge"], 25)
        maps = [self.got[n]["map"] for n in ("back", "evening", "august", "pulled")]
        self.assertEqual(len(set(maps)), 4)

    def test_a_smaller_map_and_a_card_that_came_back(self):
        eased = self.got["eased"]
        self._right(eased, "plainer")
        self.assertEqual((eased["rung"], eased["wide"], eased["how"][-1]), ("shadows", [512, 512], "kept"))
        self.assertEqual(self.got["new_card"], 1, "the new card was shown a map that it never drew")
        self._right(self.got["came_back"], "came back")
        self.assertEqual(self.got["came_back"]["how"][-1], "kept")
        self.assertEqual((self.got["wrong"], self.got["on"]), (0, True))

    def test_everything_is_where_its_numbers_say(self):
        """Nobody works out the place of a thing of the design again once it
        stands: so none of them may move without saying so."""
        for name, (many, auto, off) in self.got["places"].items():
            with self.subTest(name):
                self.assertTrue(many)
                self.assertLessEqual(set(auto), {"hand_near", "part_near", "part_twig", "bloom_near"},
                                     "only what was made since, as the eye came near, works its place out in every frame")
                self.assertLess(off, 1e-6, "one is not where its numbers say")

    def test_what_is_drawn_for_its_shadow_alone(self):
        light = self.got["light"]
        self.assertGreater(light["bodies"], 5)
        self.assertGreater(light["august"], 5, "the next month's were left in the picture")
        self.assertEqual(light["parts"], ["hand_fuzz", "hand_leaf", "hand_pig"])
        self.assertEqual(light["apart"], 0, "it was something in the picture after all")
        self.assertTrue(light["as_before"], "a click finds something else")
        self.assertTrue(light["click"])
        self.assertGreater(light["missed"], 0, "no click here needed one of these bodies: it proves nothing")

    def test_surfaces_and_furniture_of_one_look(self):
        joined = self.got["joined"]
        self.assertLess(max(joined["apart"]), 5, "the picture is another: more than a dot or two at an edge")
        # (A bench was twenty pieces until V5.12, and is two or three now: what is saved is one of each by each that is like it.)
        self.assertLess(joined["meshes"][0], joined["meshes"][1] - 12)
        together, apart, looks = joined["things"]
        self.assertEqual(together, looks, "two drawings of one look")
        self.assertGreater(apart, together + 4)
        self.assertEqual(joined["surfaces"], [14, 21])          # (13 and 20 until the yard had asphalt as well, V5.37)
        self.assertEqual(joined["over"], {"same": True, "are": [1, 1, 2, 2]})

    def test_which_of_its_flowers_are_lit(self):
        """V5.27, F565; the choosing itself is ``tests/test_fly_lights.py``."""
        lit = self.got["lit"]
        self.assertGreater(lit["all"], lit["kinds"], "one flower of each kind: it proves nothing")
        self.assertEqual((lit["all"], lit["one"], lit["none"], lit["back"]),
                         (lit["flowers"], lit["kinds"], 0, lit["flowers"]))
        self.assertEqual(lit["pids"], lit["kinds"], "two lights on one kind")
        hosts, *green = lit["green"]
        self.assertGreater(hosts, 2)
        self.assertEqual(green, [hosts, 2, 0], "what its caterpillars eat is lit in the same way")
        self.assertTrue(lit["stays"], "the lights went along with the flyer")
        self.assertIn(f"Kinds of flower 0/{lit['kinds']}", lit["said"])
        self.assertEqual((lit["there"], lit["drunk"]), (lit["all"], [True, True]), "what is not lit cannot be drunk from")
        self.assertEqual(lit["fresh"], [lit["kinds"], 0, True])

    def test_flys_markers_are_two_drawings_in_order(self):
        marks = self.got["markers"]
        self.assertGreater(marks["flowers"], 5)
        self.assertLessEqual(marks["drawings"], 2)
        self.assertEqual(marks["order"], [-9, -8, -7, -5], "they are seen through one another: the farthest first")
        self.assertEqual(marks["is"], [0, 2, 0, 0])
        self.assertEqual(marks["behind"], [-5, -7, -8, -9])
        self.assertTrue(marks["stays"], "put in order again though the eye has not moved")
        self.assertEqual(marks["drunk"], [0, 1, 2, 0])


if __name__ == "__main__":
    unittest.main()

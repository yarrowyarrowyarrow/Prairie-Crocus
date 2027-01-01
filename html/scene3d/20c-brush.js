// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings, so load ORDER is dependency
// order. Do not add ES `import`/`export` here.

// ── The garden answers the walker (V4.14, F328) ─────────────────────────────
// Design principle P11 (the body and the site know things the screen does
// not) — see docs/DESIGN_PHILOSOPHY.md.
//
// The owner's notes: *"interacting with the garden."* The V3.100 plan:
// *plants lean as the walker brushes past, insects lift off them and
// resettle.* Two things a person walking through a planting feels and sees,
// and the screen showed neither: he walked through the asters as if they
// were air, and the bees on them sat still while his boots went by.
//
// **Plants lean.** A planting the walker's legs reach (its crown's half
// width and his stride's) tips away from him, the more the nearer, and
// springs back when he has gone, overshooting a little as a stem does. Soft
// plants lean most, woody ones little, and anything taller than his
// shoulder not at all: he walks round a tree. Every instance of a planting
// is turned about the planting's own base, found as V4.12's growth finds it
// (`nearestPlanting`, `pickId`), and its built matrix put back exactly when
// it stands again. A plant that stands as a patch (V5.32, 15ie-patch.js) does not
// tip over as one plate: each of its shoots leans about its own foot, and by how
// near he is to that one.
//
// **Insects lift.** An insect resting on a plant (bees, butterflies, moths,
// flies, beetles: the net's own list) within reach of him lifts off, a
// hand's breadth to an arm's length up and a little away, wings going, and
// hangs there while he is close; when he has moved off it settles back onto
// the same flower. Its round is not changed: it is drawn lifted, so a
// creature whose time on the flower ends while it is up flies on from there.
//
// Called from the animation loop after the creatures have moved
// (`stepBrush`, through a typeof guard: this chunk loads after the loop
// starts). Does nothing outside the walk but let things settle.

const BRUSH = {
  reach: 0.38,        // m beyond a crown's half width that his legs touch
  tallest: 1.6,       // m; a planting taller than this is walked round
  lean: 0.42,         // rad, the most a soft plant leans
  woody: 0.3,         // a woody plant leans this share of that
  inRate: 10,         // how fast a plant gives (1/s)
  spring: 26,         // how stiffly it comes back (1/s²)
  damping: 6.5,       // and how soon it settles (1/s)
  lift: 1.25,         // m: an insect this near him lifts
  calm: 2.4,          // m: and settles again once he is this far
  wait: 1.2,          // s it waits after that before coming down
};

const _BRUSH_INSECTS = new Set(['bee', 'butterfly', 'moth', 'fly', 'wasp', 'beetle', 'bug', 'grasshopper']);      // (an ant and a crowd of aphids stay where they are)

let _brush = null;              // {plants: [...], meshes: Map(mesh -> base), near: x, y and the reach squared of each plant}
let _brushPrevT = 0;

// How near a planting's middle he brushes it, m.
function brushReach(p) { return Math.max(0.15, (Number(p.canopy_m) || 0) / 2) + BRUSH.reach; }

// The lean a planting wants with the walker at (wx, wy) in scene metres
// (y north): {x, y} away from him in scene axes, as an angle in radians.
function leanWanted(p, wx, wy) {
  const h = Number(p.height_m) || 0;
  if (!(h > 0) || h > BRUSH.tallest) return { x: 0, y: 0 };
  const dx = p.x - wx, dy = p.y - wy;
  const d = Math.hypot(dx, dy);
  const r = brushReach(p);
  if (d >= r) return { x: 0, y: 0 };
  // The nearer, the further over; a plant he stands in leans away from his
  // way through it rather than in no direction at all.
  const k = 1 - d / r;
  const most = BRUSH.lean * (plantIsWoody(p) ? BRUSH.woody : 1)
    * (h > 1.0 ? 1 - (h - 1.0) / (BRUSH.tallest - 1.0) * 0.6 : 1);
  const a = most * Math.min(1, k * 1.6);
  if (d < 1e-3) return { x: 0, y: a };
  return { x: a * dx / d, y: a * dy / d };
}

function plantIsWoody(p) {
  if (p.woody_stems) return true;
  return /shrub|tree|woody|vine/i.test(String(p.plant_type || ''));
}

// One step of a stem's spring: it is pushed toward `want`, and with nothing
// pushing it swings back through upright and settles. {a, v} per axis.
function springStep(s, want, dt) {
  if (want !== 0) {
    s.v = 0;
    s.a += (want - s.a) * Math.min(1, dt * BRUSH.inRate);
    return s;
  }
  s.v += (-BRUSH.spring * s.a - BRUSH.damping * s.v) * dt;
  s.a += s.v * dt;
  return s;
}

// What is to lean: the planting `p`, or one body of it, and what it turns about.
function _brushEntry(p, gx, gy, gz) {
  return { p: p, sx: { a: 0, v: 0 }, sy: { a: 0, v: 0 }, inst: [], moving: false, ax: 0, ay: 0, gx: gx, gy: gy, gz: gz };
}
// Whether he brushes it at all.
function _brushes(p) { return p.plant_id != null && standing(p) && Number(p.height_m) <= BRUSH.tallest; }
// One for each body of `mesh`, which is made by hand and says whose each is (`own`): for a shoot of a patch, as if it
// were a plant of its own. Null for what he does not brush.
function _brushBodies(mesh, plants) {
  const { own, shoot } = mesh.userData, a = mesh.instanceMatrix.array;
  return Array.from(own, (j, i) => {
    const p = plants[j], q = 16 * i + 12;
    if (!p || !_brushes(p)) return null;
    const one = shoot[i] || +p.patch        // (as wide as 15j-byhand.js _hdStand draws it)
      ? Object.assign(Object.create(p), { x: a[q], y: -a[q + 2], canopy_m: p.canopy_m / (+p.patch ? p.spread_factor || 1 : 1) }) : p;
    return _brushEntry(one, a[q], a[q + 1], a[q + 2]);
  });
}

function _brushIndex() {
  if (_brush) return _brush;
  _brush = { plants: [], meshes: new Map() };
  const sc = typeof lastSceneObj !== 'undefined' ? lastSceneObj : null;
  if (typeof plantsGroup === 'undefined' || !plantsGroup || !sc) return _brush;
  const byId = new Map(), all = [], bodies = new Map();
  for (const p of sc.plants || []) {
    if (!_brushes(p)) continue;
    const e = _brushEntry(p, p.x, terrainHeightAt(p.x, p.y, lastTerrain), -p.y);
    const k = String(p.plant_id);
    if (!byId.has(k)) byId.set(k, []);
    byId.get(k).push(e.p);
    e.p._brush = e;
    all.push(e);
  }
  plantsGroup.updateMatrixWorld(true);
  const m = new THREE.Matrix4(), v = new THREE.Vector3();
  plantsGroup.traverse((o) => {
    if (!o.isInstancedMesh || !o.userData.pickId) return;
    let used = false;
    const own = o.userData.own;
    if (own) {
      if (!bodies.has(own)) { bodies.set(own, _brushBodies(o, sc.plants)); for (const e of bodies.get(own)) if (e) all.push(e); }
      bodies.get(own).forEach((e, i) => { if (e) { e.inst.push({ mesh: o, i: i }); used = true; } });
    } else for (let i = 0; i < o.count; i++) {
      o.getMatrixAt(i, m);
      v.setFromMatrixPosition(m).applyMatrix4(o.matrixWorld);
      const p = nearestPlanting(byId, o.userData.pickId[i], v.x, -v.z);
      if (!p || !p._brush) continue;
      p._brush.inst.push({ mesh: o, i: i });
      used = true;
    }
    if (used) _brush.meshes.set(o, o.instanceMatrix.array.slice());
  });
  for (const e of all) { delete e.p._brush; if (e.inst.length) _brush.plants.push(e); }
  _brush.near = Float64Array.from(_brush.plants.flatMap((e) => [e.p.x, e.p.y, brushReach(e.p) ** 2]));
  return _brush;
}

// `mesh` is drawn from now on where `like` is, plant for plant (15ia-handcards.js handCardOn): it leans with it.
function brushToo(mesh, like) {
  const base = _brush && _brush.meshes.get(like);
  if (!base) return;
  _brush.meshes.set(mesh, base);
  for (const e of _brush.plants) { const o = e.inst.find((q) => q.mesh === like); if (o) e.inst.push({ mesh: mesh, i: o.i }); }
}

const _bM = new THREE.Matrix4(), _bT = new THREE.Matrix4(), _bR = new THREE.Matrix4();
const _bAxis = new THREE.Vector3();

function _applyLean(e, touched) {
  const ax = e.sx.a, ay = e.sy.a;
  const ang = Math.hypot(ax, ay);
  for (const { mesh, i } of e.inst) {
    const base = _brush.meshes.get(mesh);
    _bM.fromArray(base, i * 16);
    if (ang > 1e-4) {
      // Lean toward (ax, ay) in scene axes = (ax, −ay) in the world's x, z:
      // a turn about the horizontal axis square to that, through the base.
      _bAxis.set(-ay, 0, -ax).normalize();
      _bT.makeTranslation(-e.gx, -e.gy, -e.gz);
      _bM.premultiply(_bT);
      _bR.makeRotationAxis(_bAxis, ang);
      _bM.premultiply(_bR);
      _bT.makeTranslation(e.gx, e.gy, e.gz);
      _bM.premultiply(_bT);
    }
    mesh.setMatrixAt(i, _bM);
    touched.add(mesh);
  }
}

function _leanPlants(dt, walker) {
  const B = _brushIndex();
  if (!B.plants.length) return;
  const touched = new Set();
  const wx = walker ? walker.position.x : 0, wy = walker ? -walker.position.z : 0;
  for (let i = 0; i < B.plants.length; i++) {
    // (He is near a few of them, and in the park there are two thousand: V4.92.)
    const e = B.plants[i], dx = B.near[3 * i] - wx, dy = B.near[3 * i + 1] - wy, by = walker && dx * dx + dy * dy < B.near[3 * i + 2];
    if (!by && !e.moving) continue;
    const want = by ? leanWanted(e.p, wx, wy) : { x: 0, y: 0 };
    if (!e.moving && want.x === 0 && want.y === 0) continue;
    springStep(e.sx, want.x, dt);
    springStep(e.sy, want.y, dt);
    const still = want.x === 0 && want.y === 0 && Math.abs(e.sx.a) + Math.abs(e.sy.a) < 2e-3
      && Math.abs(e.sx.v) + Math.abs(e.sy.v) < 2e-3;
    if (still) { e.sx.a = e.sx.v = e.sy.a = e.sy.v = 0; }
    e.moving = !still;
    // While he stands among them it leans as far as it will: a tenth of a
    // millimetre at its top is not written, nor its shadow drawn, again (V4.92).
    if (!still && Math.abs(e.sx.a - e.ax) + Math.abs(e.sy.a - e.ay) < 1e-4) continue;
    _applyLean(e, touched);
    e.ax = e.sx.a; e.ay = e.sy.a;
  }
  for (const mesh of touched) mesh.instanceMatrix.needsUpdate = true;
}

// How high an insect is drawn above where its round puts it, and how far
// away from him: {up, away, t0} on the creature, eased.
function _liftInsects(dt, walker, now) {
  if (typeof wildlifeCritters === 'undefined') return;
  for (const c of wildlifeCritters) {
    const o = c && c.obj, info = o && o.userData && o.userData.critterInfo;
    if (!info || !_BRUSH_INSECTS.has(info.kind) || c.anim === 'still' || !o.visible) continue;
    const L = c._lift || (c._lift = { k: 0, calmAt: 0, dx: 0, dz: 0 });
    let want = 0;
    if (walker) {
      const dx = o.position.x - walker.position.x, dz = o.position.z - walker.position.z;
      const d = Math.hypot(dx, dz);
      if (d < BRUSH.lift && c.dwell > 0 && L.k < 0.05) {
        L.dx = d > 1e-3 ? dx / d : 1; L.dz = d > 1e-3 ? dz / d : 0;   // away from him
        L.calmAt = 0;
        want = 1;
      } else if (L.k > 0) {
        if (d < BRUSH.calm) { want = 1; L.calmAt = 0; }
        else if (!L.calmAt) { L.calmAt = now; want = 1; }
        else want = (now - L.calmAt) / 1000 < BRUSH.wait ? 1 : 0;
      }
    }
    // Up fast, down slowly, as an insect leaves a flower and comes back to it.
    L.k += (want - L.k) * Math.min(1, dt * (want > L.k ? 5 : 1.1));
    // Where its round put it this frame. A flier's round rewrites its
    // position every frame; a resting beetle's leaves x and z as they were,
    // which is last frame's lifted place: an axis still holding what was
    // drawn there is taken back to what it was drawn from, or the lift
    // would add itself up frame on frame and walk the beetle away.
    const base = L.base || (L.base = new THREE.Vector3());
    for (const a of ['x', 'y', 'z']) {
      base[a] = (L.drawn && o.position[a] === L.drawn[a]) ? base[a] : o.position[a];
    }
    if (L.k < 0.004) {
      L.k = 0;
      if (L.drawn) { o.position.copy(base); L.drawn = null; }
      continue;
    }
    const up = (0.25 + ((c.seed || 0) % 10) * 0.05) * L.k;
    o.position.set(base.x + L.dx * 0.35 * L.k, base.y + up, base.z + L.dz * 0.35 * L.k);
    (L.drawn || (L.drawn = new THREE.Vector3())).copy(o.position);
    if (c.shadow) c.shadow.position.set(o.position.x, c.shadow.position.y, o.position.z);
    // Wings going while it is up, whatever its round's pose says.
    if (L.k > 0.08 && typeof flapWings === 'function') {
      flapWings(o, typeof _wildClock !== 'undefined' ? _wildClock : now, 1, c.wanderPh, true);
    }
  }
}

function stepBrush(t) {
  const step = (t - _brushPrevT) / 1000;
  const dt = _brushPrevT && step > 0 ? Math.min(0.05, step) : 0.016;
  _brushPrevT = t;
  // Not while the plants are growing between years (05b-grow.js owns their
  // matrices then); the next frame after picks up from where they stand.
  if (typeof _grow !== 'undefined' && _grow) return;
  const walker = (typeof walkMode !== 'undefined' && walkMode && walkAvatar
                  && walkAvatar.visible) ? walkAvatar : null;
  if (!walker && !_brush) return;
  _leanPlants(dt, walker);
  // Somebody who sits still on a bench is nothing to be afraid of (V4.98, 20d-bench.js).
  _liftInsects(dt, typeof benchSits === 'function' && benchSits() ? null : walker, t);
}

// A new scene is new meshes. What he was brushing by stands upright again in the old ones,
// which may be kept as they stand (V4.88, 28k-kept.js), and they are forgotten.
function brushRest() {
  const touched = new Set();
  for (const e of _brush ? _brush.plants : []) {
    if (!e.moving) continue;
    e.sx.a = e.sx.v = e.sy.a = e.sy.v = 0;
    _applyLean(e, touched);
  }
  for (const mesh of touched) mesh.instanceMatrix.needsUpdate = true;
  _brush = null;
}
(function () {
  const setScene = window.permaSetScene;
  if (typeof setScene !== 'function') return;
  window.permaSetScene = function () {
    brushRest();
    return setScene.apply(this, arguments);
  };
})();

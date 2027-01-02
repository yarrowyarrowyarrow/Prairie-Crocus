// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC script by
// the bootstrap in scene3d.html (the list is scene3d/chunks.js); it shares the
// global scope with its siblings, so load ORDER is dependency order. Do not add
// ES `import`/`export` here.

// ── The year slider grows the plants (V4.12, F311) ──────────────────────────
// Design principle P4 (time is the most undervalued design variable) — see
// docs/DESIGN_PHILOSOPHY.md.
//
// The V3.98 polish review: *"the year is a whole number and build_scene
// rebuilds on each tick, so a plant jumps a year's growth at once."* Every push
// rebuilds the planting from nothing (05-flowers.js permaSetScene), so a
// plant's new size was simply there. Now, when the window says a push follows
// a move of the Year slider (`sc.ease_growth`), each plant is drawn first at
// the size it was shown at and grows (or shrinks, going back) to its new size
// over GROW_MS: every instance of every planting is scaled about its own
// plant's base, height by the height's ratio and width by the canopy's, and
// eased to 1. The data never changes: `height_m` and `canopy_m` are the new
// year's from the first frame (P9); only the drawing catches up.
//
// Where the years are played through (V5.43, src/scene3d_play_flow.py) the push
// says how many ms it takes: there somebody is looking on to see them grow. It
// begins slowly then, in the first frame that shows the new year, and ends slowly.
//
// Opt-in on purpose. The probes, the contact sheets and the stills push a
// scene and measure or render it at once, and must get the scene as it is;
// `permaSnapshot` finishes any growth before it renders (finishGrowth).
//
// An instance is matched to its planting by its kind (`userData.pickId`, which
// every plant mesh but one in the worked example carries) and the nearest
// planting of that kind; a mesh without one is left as it is built.

const GROW_MS = 450;            // how long a year's growth takes on screen
const GROW_MIN = 0.01;          // a size change smaller than this is not eased

let _grow = null;               // {t0, ms, no, items: [{mesh, own, from, base, sphere}], starts, at}; no: of one that is watched, the frames drawn before it
let _growShown = null;          // planting key -> {h, c}: the size now drawn; null until somebody asks, of
let _growOf = null;             // these: the plants of the scene that stands
let _growOrigin = null;

// A planting's identity across years: its kind and where it stands. (Asked three times at a step of the slider, and
// again when it comes back, so it is written once: V4.95.)
const _growKeys = new WeakMap();
function growKey(p) {
  let key = _growKeys.get(p);
  if (!key) _growKeys.set(p, key = String(p.plant_id) + '@' + Number(p.x).toFixed(2) + ',' + Number(p.y).toFixed(2));
  return key;
}

function _sizeOf(p) {
  return { h: Math.max(0.01, Number(p.height_m) || 0), c: Math.max(0.01, Number(p.canopy_m) || 0) };
}

// The ratio each planting starts at: the size it is shown at now over its new
// size. Pure, for the test. `shown` is the map above; a planting not shown
// before, or one whose size did not change, is absent (not eased).
function growStarts(shown, plants) {
  const out = new Map();
  for (const p of plants || []) {
    if (p.plant_id == null) continue;
    const key = growKey(p), was = shown.get(key);
    if (!was) continue;
    const now = _sizeOf(p);
    const rh = was.h / now.h, rc = was.c / now.c;
    if (Math.abs(rh - 1) < GROW_MIN && Math.abs(rc - 1) < GROW_MIN) continue;
    out.set(key, { rh: rh, rc: rc });
  }
  return out;
}

// Where a ratio is `k` of the way through (0..1), eased out; or eased in as well, where it is `watched`.
function grownRatio(r0, k, watched) {
  k = Math.max(0, Math.min(1, k));
  const e = watched ? k * k * (3 - 2 * k) : 1 - Math.pow(1 - k, 3);
  return r0 + (1 - r0) * e;
}

// The planting of kind `id` nearest (x, y), from {id: [planting...]}.
function nearestPlanting(byId, id, x, y) {
  const list = byId.get(String(id));
  if (!list) return null;
  let best = null, bd = Infinity;
  for (const p of list) {
    const d = (p.x - x) * (p.x - x) + (p.y - y) * (p.y - y);
    if (d < bd) { bd = d; best = p; }
  }
  return best;
}

// The size each planting is drawn at this moment: mid-growth, part way.
function _shownNow(t) {
  if (!_growShown) {
    _growShown = new Map();
    for (const p of _growOf || []) if (p.plant_id != null) _growShown.set(growKey(p), _sizeOf(p));
  }
  if (!_grow) return _growShown;
  const k = (t - _grow.t0) / _grow.ms, watched = _grow.no != null;
  const out = new Map();
  for (const [key, s] of _growShown) {
    const st = _grow.starts.get(key);
    out.set(key, st ? { h: s.h * grownRatio(st.rh, k, watched), c: s.c * grownRatio(st.rc, k, watched) } : s);
  }
  return out;
}

// Which planting each thing drawn of a month is part of: the nearest of its kind, as its place among the scene's
// plants, or -1. It is worked out once (V4.95): a month that is kept comes back with the same things (28k-kept.js).
const _growOwn = new WeakMap();                                            // mesh -> one number for each of its instances
const _gP = new THREE.Vector3();
// What is made by hand says so itself (`own`, V5.32): a shoot of one plant may stand nearer to another of its kind.
function _plantingsOf(mesh, byId) {
  if (mesh.userData.own) return mesh.userData.own;
  let own = _growOwn.get(mesh);
  if (own && own.length === mesh.count) return own;
  const a = mesh.instanceMatrix.array, ids = mesh.userData.pickId;
  own = new Int32Array(mesh.count);
  for (let i = 0; i < own.length; i++) {
    _gP.fromArray(a, 16 * i + 12).applyMatrix4(mesh.matrixWorld);
    const p = nearestPlanting(byId(), ids[i], _gP.x, -_gP.z);
    own[i] = p ? p.at : -1;
  }
  _growOwn.set(mesh, own);
  return own;
}

let _growRoom = new Float32Array(0);                                       // what the instances are put back to, one mesh after the other
function _startGrowth(sc, starts) {
  _grow = null;
  if (!starts.size || typeof plantsGroup === 'undefined' || !plantsGroup) return;
  const plants = sc.plants || [], n = plants.length, col = () => new Float64Array(n);
  // Of each planting that changes: where it stands, the ratios it starts at (0: it does not) and those of this moment.
  const at = { x: col(), y: col(), z: col(), rh: col(), rc: col(), h: col(), c: col(), who: [], far: 0 };
  plants.forEach((p, j) => {
    const st = p.plant_id != null && standing(p) && starts.get(growKey(p));
    if (!st) return;
    at.x[j] = p.x; at.y[j] = terrainHeightAt(p.x, p.y, lastTerrain); at.z[j] = -p.y;
    at.rh[j] = st.rh; at.rc[j] = st.rc; at.who.push(j);
    const size = _sizeOf(p);
    at.far = Math.max(at.far, Math.hypot(size.h * (1 - st.rh), size.c * (1 - st.rc)));
  });
  let kinds = null;
  const byId = () => {
    if (kinds) return kinds;
    kinds = new Map();
    plants.forEach((p, j) => {
      if (p.plant_id == null || !standing(p)) return;
      const k = String(p.plant_id);
      if (!kinds.has(k)) kinds.set(k, []);
      kinds.get(k).push({ x: p.x, y: p.y, at: j });
    });
    return kinds;
  };
  const items = [];
  let most = 0;
  plantsGroup.traverse((o) => {
    if (!o.isInstancedMesh || !o.userData.pickId) return;
    const own = _plantingsOf(o, byId);
    if (!own.some((j) => j >= 0 && at.rh[j] > 0)) return;
    items.push({ mesh: o, own: own, from: most });
    most += 16 * own.length;
  });
  if (!items.length) return;
  if (_growRoom.length < most) _growRoom = new Float32Array(most);
  for (const it of items) {
    // The instances' own matrices, to scale from and to put back exactly; and their bounds, wide enough for
    // both sizes, so nothing on its way is culled at the screen's edge.
    it.base = _growRoom.subarray(it.from, it.from + 16 * it.own.length);
    it.base.set(it.mesh.instanceMatrix.array.subarray(0, it.base.length));
    const was = it.sphere = it.mesh.boundingSphere;
    if (was) { it.mesh.boundingSphere = was.clone(); it.mesh.boundingSphere.radius += at.far; }
  }
  const ms = Number(sc.ease_growth) > 1 ? Number(sc.ease_growth) : 0;      // (true: a slider's step, which has its own time)
  _grow = { t0: performance.now(), ms: ms || GROW_MS, no: ms ? _viewNo : null, items: items, starts: starts, at: at };
  _applyGrowth(0);
}

// Scale each eased instance about its planting's base: its sideways rows by the width's ratio and its upright one by
// the height's. The meshes are at the origin of the scene (the plants group is), so the instance matrices are in
// world metres, which is what the plantings' (x, ground, -y) are.
function _applyGrowth(k) {
  const at = _grow.at, watched = _grow.no != null;
  for (const j of at.who) { at.h[j] = grownRatio(at.rh[j], k, watched); at.c[j] = grownRatio(at.rc[j], k, watched); }
  for (const { mesh, own, base } of _grow.items) {
    const out = mesh.instanceMatrix.array;
    for (let i = 0; i < own.length; i++) {
      const j = own[i];
      if (j < 0 || !at.rh[j]) continue;
      const h = at.h[j], c = at.c[j], q = 16 * i, foot = q + 12;
      for (let e = q; e < foot; e += 4) { out[e] = base[e] * c; out[e + 1] = base[e + 1] * h; out[e + 2] = base[e + 2] * c; }
      out[foot] = at.x[j] + (base[foot] - at.x[j]) * c;
      out[foot + 1] = at.y[j] + (base[foot + 1] - at.y[j]) * h;
      out[foot + 2] = at.z[j] + (base[foot + 2] - at.z[j]) * c;
    }
    mesh.instanceMatrix.needsUpdate = true;
  }
}

// Put every instance back exactly as built and stop.
function finishGrowth() {
  if (!_grow) return;
  for (const it of _grow.items) {
    it.mesh.instanceMatrix.array.set(it.base);
    it.mesh.instanceMatrix.needsUpdate = true;
    it.mesh.boundingSphere = it.sphere;                                    // (null: it had none yet, and is measured at the size it is)
  }
  _grow = null;
}

function growing() { return !!_grow; }
// Each frame (08-modes.js, typeof-guarded).
function stepGrowth(t) {
  if (!_grow) return;
  if (_grow.no === _viewNo) _grow.t0 = performance.now();                  // (nobody has seen it yet)
  const k = (performance.now() - _grow.t0) / _grow.ms;
  if (k >= 1) { finishGrowth(); return; }
  _applyGrowth(k);
}

// Wrap the scene push: before the rebuild, what each planting is drawn at;
// after it, the growth from there, when the window asked for it.
(function () {
  const setScene = window.permaSetScene;
  if (typeof setScene !== 'function') return;
  window.permaSetScene = function (sc) {
    const eases = !!sc && !!sc.bounds && !!sc.ease_growth, shown = eases ? _shownNow(performance.now()) : null;
    finishGrowth();
    const out = setScene.apply(this, arguments);
    if (!sc || !sc.bounds) return out;
    if (typeof playDressed === 'function') playDressed();                  // (28ea-play.js)
    const o = sc.origin || {};
    const same = _growOrigin && _growOrigin.lat === o.lat && _growOrigin.lng === o.lng;
    _growOrigin = { lat: o.lat, lng: o.lng };
    if (eases && same) _startGrowth(sc, growStarts(shown, sc.plants));
    _growShown = null; _growOf = sc.plants;
    return out;
  };
  // A still is the scene as it is, never half grown.
  const snap = window.permaSnapshot;
  if (typeof snap === 'function') {
    window.permaSnapshot = function () { finishGrowth(); return snap.apply(this, arguments); };
  }
})();

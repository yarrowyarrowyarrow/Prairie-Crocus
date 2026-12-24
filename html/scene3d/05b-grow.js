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
// Opt-in on purpose. The probes, the contact sheets and the stills push a
// scene and measure or render it at once, and must get the scene as it is;
// `permaSnapshot` finishes any growth before it renders (finishGrowth).
//
// An instance is matched to its planting by its kind (`userData.pickId`, which
// every plant mesh but one in the worked example carries) and the nearest
// planting of that kind; a mesh without one is left as it is built.

const GROW_MS = 450;            // how long a year's growth takes on screen
const GROW_MIN = 0.01;          // a size change smaller than this is not eased

let _grow = null;               // {t0, items: [{mesh, base, list}]}
let _growShown = new Map();     // planting key -> {h, c}: the size now drawn
let _growOrigin = null;

// A planting's identity across years: its kind and where it stands.
function growKey(p) {
  return String(p.plant_id) + '@' + Number(p.x).toFixed(2) + ',' + Number(p.y).toFixed(2);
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
    const was = shown.get(growKey(p));
    if (!was) continue;
    const now = _sizeOf(p);
    const rh = was.h / now.h, rc = was.c / now.c;
    if (Math.abs(rh - 1) < GROW_MIN && Math.abs(rc - 1) < GROW_MIN) continue;
    out.set(growKey(p), { rh: rh, rc: rc });
  }
  return out;
}

// Where a ratio is `k` of the way through (0..1), eased out.
function grownRatio(r0, k) {
  const e = 1 - Math.pow(1 - Math.max(0, Math.min(1, k)), 3);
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
  if (!_grow) return _growShown;
  const k = (t - _grow.t0) / GROW_MS;
  const out = new Map();
  for (const [key, s] of _growShown) {
    const st = _grow.starts.get(key);
    out.set(key, st ? { h: s.h * grownRatio(st.rh, k), c: s.c * grownRatio(st.rc, k) } : s);
  }
  return out;
}

const _gM = new THREE.Matrix4(), _gT = new THREE.Matrix4(), _gS = new THREE.Matrix4();
const _gP = new THREE.Vector3();

function _startGrowth(sc, starts) {
  _grow = null;
  if (!starts.size || typeof plantsGroup === 'undefined' || !plantsGroup) return;
  const byId = new Map();
  for (const p of sc.plants || []) {
    if (p.plant_id == null || !starts.has(growKey(p))) continue;
    const k = String(p.plant_id);
    if (!byId.has(k)) byId.set(k, []);
    byId.get(k).push(p);
  }
  const items = [];
  plantsGroup.updateMatrixWorld(true);
  plantsGroup.traverse((o) => {
    if (!o.isInstancedMesh || !o.userData.pickId) return;
    const list = [];
    for (let i = 0; i < o.count; i++) {
      o.getMatrixAt(i, _gM);
      _gP.setFromMatrixPosition(_gM).applyMatrix4(o.matrixWorld);
      const p = nearestPlanting(byId, o.userData.pickId[i], _gP.x, -_gP.z);
      if (!p) continue;
      const st = starts.get(growKey(p));
      const gy = terrainHeightAt(p.x, p.y, lastTerrain);
      list.push({ i: i, rh: st.rh, rc: st.rc, gx: p.x, gy: gy, gz: -p.y });
    }
    if (!list.length) return;
    // The instances' own matrices, to scale from and to put back exactly.
    items.push({ mesh: o, base: o.instanceMatrix.array.slice(), list: list });
  });
  if (!items.length) return;
  _grow = { t0: performance.now(), items: items, starts: starts };
  _applyGrowth(0);
}

// Scale each eased instance about its planting's base. The meshes are at the
// origin of the scene (the plants group is), so the instance matrices are in
// world metres, which is what the plantings' (x, ground, -y) are.
function _applyGrowth(k) {
  for (const it of _grow.items) {
    const m = it.mesh;
    for (const e of it.list) {
      const rh = grownRatio(e.rh, k), rc = grownRatio(e.rc, k);
      _gM.fromArray(it.base, e.i * 16);
      _gT.makeTranslation(-e.gx, -e.gy, -e.gz);
      _gS.makeScale(rc, rh, rc);
      _gM.premultiply(_gT).premultiply(_gS);
      _gT.makeTranslation(e.gx, e.gy, e.gz);
      _gM.premultiply(_gT);
      m.setMatrixAt(e.i, _gM);
    }
    m.instanceMatrix.needsUpdate = true;
    // The bounds are the larger of the two sizes, so nothing growing past
    // them is culled at the screen's edge.
    if (k === 0) m.boundingSphere = null;
  }
}

// Put every instance back exactly as built and stop.
function finishGrowth() {
  if (!_grow) return;
  for (const it of _grow.items) {
    it.mesh.instanceMatrix.array.set(it.base);
    it.mesh.instanceMatrix.needsUpdate = true;
    it.mesh.boundingSphere = null;
  }
  _grow = null;
}

function growing() { return !!_grow; }
// Each frame (08-modes.js, typeof-guarded).
function stepGrowth(t) {
  if (!_grow) return;
  const k = (performance.now() - _grow.t0) / GROW_MS;
  if (k >= 1) { finishGrowth(); return; }
  _applyGrowth(k);
}

// Wrap the scene push: before the rebuild, what each planting is drawn at;
// after it, the growth from there, when the window asked for it.
(function () {
  const setScene = window.permaSetScene;
  if (typeof setScene !== 'function') return;
  window.permaSetScene = function (sc) {
    const now = performance.now();
    const shown = _shownNow(now);
    finishGrowth();
    const out = setScene.apply(this, arguments);
    if (!sc || !sc.bounds) return out;
    const o = sc.origin || {};
    const same = _growOrigin && _growOrigin.lat === o.lat && _growOrigin.lng === o.lng;
    _growOrigin = { lat: o.lat, lng: o.lng };
    if (sc.ease_growth && same) _startGrowth(sc, growStarts(shown, sc.plants));
    _growShown = new Map();
    for (const p of sc.plants || []) {
      if (p.plant_id != null) _growShown.set(growKey(p), _sizeOf(p));
    }
    return out;
  };
  // A still is the scene as it is, never half grown.
  const snap = window.permaSnapshot;
  if (typeof snap === 'function') {
    window.permaSnapshot = function () { finishGrowth(); return snap.apply(this, arguments); };
  }
})();

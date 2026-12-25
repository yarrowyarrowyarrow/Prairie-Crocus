// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// ── A month put together beside the one that stands (V4.88, F397) ───────────
//
// The owner, 24 December 2026: *"the sliders are not smooth whatsoever"*. V4.86
// made what a month is made of ahead of it (28g-ahead.js), and then set it down
// at once: a quarter of a second in a large garden here, and as long again for
// the graphics card to be handed eight hundred new things in one frame. The
// picture stood still for both.
//
// Now a month is put together a few ms at a time in a group of its own, while the
// one that stands goes on moving, and it is handed to the graphics card in lots,
// behind the picture. When all of it is there it takes the other's place between
// one frame and the next.
//
//   * **the same builders.** sceneSteps (05-flowers.js) is what permaSetScene has
//     always run, one builder after the other. It stops now and then (`yield`),
//     where another month may be drawn before it goes on;
//   * **what a builder leaves behind is its own month's.** Where the vines' hosts
//     stand, how deep the snow is, which plants are near the eye: names that every
//     chunk reads. They are put in place for a step and taken out again after it
//     (_stAs), so that the builders find their own month's and the frame between
//     finds the standing one's. The table is below; a test holds it complete
//     (tests/test_stands.py);
//   * **it cannot change a picture.** The month that takes its place is the one
//     permaSetScene would have built, mesh for mesh, and that is tested too.
//
// A yard that is opened has nothing standing to go on showing, and is built at
// once, as is whatever is asked of permaSetScene itself (a test, a still).

const STANDS = {
  hurry: 20,                // ms of a frame for a month that is waited for; and no less than all else in a frame takes,
  lively: 9,                // so half of a slow machine's time. Less while somebody moves the view, and half as much as the rest
  most: 1200,               // but never more than this
  asks: 60,                 // of its meshes whose programs are asked for at once (28ga-links.js),
  warm: 90,                 // and that are handed to the graphics card in a frame a sixtieth of a second long
  apart: 4,                 // ms of a frame for taking apart one that has stood
};

// ── what is each month's own ────────────────────────────────────────────────
// [read it, put it, what a month begins with]
const _ST_OWN = [
  [() => designGroup, (v) => { designGroup = v; }, () => new THREE.Group()],
  [() => plantsGroup, (v) => { plantsGroup = v; }, () => null],
  [() => _near, (v) => { _near = v; }, () => null],                      // which of its plants the eye is near
  [() => _hand, (v) => { _hand = v; }, () => null],
  [() => _wp, (v) => { _wp = v; }, () => null],
  [() => _simpleBlooms, (v) => { _simpleBlooms = v; }, () => []],
  [() => _snow, (v) => { _snow = v; }, () => null],                      // what it lies under, and what the ground does
  [() => SITE_RISES, (v) => { SITE_RISES = v; }, () => []],
  [() => SITE_WATERS, (v) => { SITE_WATERS = v; }, () => []],
  [() => VINE_HOSTS, (v) => { VINE_HOSTS = v; }, () => new Map()],       // where a thing stands that another sits on
  [() => VINE_ANCHORS, (v) => { VINE_ANCHORS = v; }, () => new Map()],
  [() => POND_ANCHORS, (v) => { POND_ANCHORS = v; }, () => new Map()],
  [() => SUCC_ANCHORS, (v) => { SUCC_ANCHORS = v; }, () => new Map()],
  [() => _BLOOM_BODY, (v) => { _BLOOM_BODY = v; }, () => new Map()],     // (these three only while it is built)
  [() => _EAVES, (v) => { _EAVES = v; }, () => []],
  [() => _streetRun, (v) => { _streetRun = v; }, () => 0],
  [() => groundShade.canvas, (v) => { groundShade.canvas = v; }, () => null],
  [() => HAND_ASKS.by, (v) => { HAND_ASKS.by = v; }, () => new Set()],   // what it is drawn with (15id-handgeo.js)
  // What it says of itself (05-flowers.js sceneSays).
  [() => lastSceneObj, (v) => { lastSceneObj = v; }, () => null],
  [() => lastOrigin, (v) => { lastOrigin = v; }, () => null],
  [() => lastMonth, (v) => { lastMonth = v; }, () => 6],
  [() => sceneMonth, (v) => { sceneMonth = v; }, () => 6],
  [() => sceneSeason, (v) => { sceneSeason = v; }, () => null],
  [() => sceneNight, (v) => { sceneNight = v; }, () => false],
  [() => lastYear, (v) => { lastYear = v; }, () => 0],
  [() => lastBounds, (v) => { lastBounds = v; }, () => null],
  [() => lastFocus, (v) => { lastFocus = v; }, () => null],
  [() => lastViews, (v) => { lastViews = v; }, () => null],
  [() => lastTerrain, (v) => { lastTerrain = v; }, () => null],
];
// What its materials are told, which every month's share: [the uniform, what a month begins with].
// Some are written into where they are, so each month has its own to write into.
function _stTold() {
  const v4 = () => new THREE.Vector4(), v2 = () => new THREE.Vector2(), many = () => Array.from({ length: POND_WATER.most }, v4);
  return _stTold.all || (_stTold.all = [
    [SNOW_ON, () => 0], [_LT.uLtYard, () => null], [_LT.uLtBox, v4], [_LT.uLtOld, () => 0.3],
    [GROUND_U.uGdShade, () => null], [GROUND_U.uGdShadeBox, () => new THREE.Vector4(0, 0, 1, 1)],
    [_WT.uWtA, many], [_WT.uWtB, many], [_WT.uWtN, () => 0], [_STAGE_U.uStageC, v2], [_STAGE_U.uStageR, v2]]);
}
// The ground's own colours, which turn with the year on materials that stay: [[material, red, green, blue]].
function _stLooks() {
  const all = siteSharedMats();
  if (GROUND_MAT) all.push(GROUND_MAT);
  if (GROUND_DORMANT_MAT) all.push(GROUND_DORMANT_MAT);
  return all.filter((m) => m.color).map((m) => [m, m.color.r, m.color.g, m.color.b]);
}
function _stHas() { return { own: _ST_OWN.map(([get]) => get()), told: _stTold().map(([u]) => u.value), looks: _stLooks() }; }
function _stPut(s) {
  _ST_OWN.forEach(([, put], i) => put(s.own[i]));
  _stTold().forEach(([u], i) => { u.value = s.told[i]; });
  for (const [m, r, g, b] of s.looks) { m.color.r = r; m.color.g = g; m.color.b = b; }
}
function _stFresh() { return { own: _ST_OWN.map(([, , fresh]) => fresh()), told: _stTold().map(([, fresh]) => fresh()), looks: [] }; }
const _ST_AT = { group: 0, by: _ST_OWN.findIndex(([get]) => /\.by$/.test(String(get).trim())) };
function _stGroup(st) { return st.state.own[_ST_AT.group]; }

// `fn` as if `st` stood.
let _stUnder = null;                     // the standing month's, while another is in its place
function _stAs(st, fn) {
  const was = _stUnder = _stHas();
  _stPut(st.state);
  try { return fn(); } finally {
    st.state = _stHas();
    _stPut(was);
    _stUnder = null;
  }
}

// ── one put together ────────────────────────────────────────────────────────
// {sc, state, steps: what is still to be done, meshes, asked, warm: how many of them have been so far, since, met, spent: ms,
//  at, took: when it last had a turn and how long that was, rests: and the time between, failed}
let _stNow = null;                       // the one that is being put together
let _stTaken = null;                     // the one that is about to take its place (05-flowers.js permaSetScene)

function standBegin(sc) {
  if (_stNow) standDrop(_stNow);
  const st = { sc: sc, state: _stFresh(), steps: null, meshes: null, asked: 0, warm: 0, since: 0, met: false, spent: 0, at: 0, took: 0, rests: [], failed: false };
  st.steps = (function* () { sceneSays(sc); yield* sceneSteps(sc); })();
  return (_stNow = st);
}
// What there is to hand over: every mesh of it that the standing month is not drawn with.
function _stMeshes(st) {
  const out = [], there = new Set();
  if (designGroup) designGroup.traverse((o) => { if (o.geometry && !o.isInstancedMesh) there.add(o.geometry); });
  _stGroup(st).traverse((o) => { if ((o.isMesh || o.isLine || o.isPoints) && o.geometry && !there.has(o.geometry)) out.push(o); });
  return out;
}
// (three.js works it out in the first frame it is seen in, from every one of its plants.)
function _stBounds(o) {
  if (!o.frustumCulled) return;
  if (o.isInstancedMesh) { if (!o.boundingSphere) o.computeBoundingSphere(); } else if (!o.geometry.boundingSphere) o.geometry.computeBoundingSphere();
}
// How long its turn is: as long as all else in a frame takes, which halves the pace of a slow
// machine at the worst and is not felt on a quick one. By the middle one of the last three frames:
// one that took long for a reason of its own says nothing of the rest.
function standTurn(st, now, still) {
  if (st.at) st.rests.push(Math.max(0, now - st.at - st.took));
  const rest = st.rests.slice(-3).concat(0, 0).slice(0, 3).sort((a, b) => a - b)[1];
  return Math.min(STANDS.most, still ? Math.max(STANDS.hurry, rest) : Math.max(STANDS.lively, rest / 2));
}
const _stMet = new WeakSet();            // the programs that have been asked what they are told
// Some more of it. True when it can take its place. `now`: performance.now().
function standStep(st, now, still) {
  const ms = standTurn(st, now, still), t0 = performance.now(), late = () => performance.now() - t0 > ms;
  st.pace = Math.max(1, Math.min(60, st.at ? (now - st.at) / 16.7 : 1));
  st.at = now;
  try { return _stStep(st, late); } catch (e) {
    st.failed = true;                    // (it will be built at once instead, and whatever is wrong is said there)
    console.warn('[scene3d] a scene could not be put together: ' + String((e && e.stack) || e).slice(0, 300));
    return true;
  } finally { st.took = performance.now() - t0; st.spent += st.took; }
}
function _stStep(st, late) {
  if (st.steps) {
    _stAs(st, () => { do if (st.steps.next().done) { st.steps = null; return; } while (!late()); });
    if (st.steps) return false;
    st.meshes = _stMeshes(st);
    if (late()) return false;
  }
  while (st.asked < st.meshes.length) {
    const some = st.meshes.slice(st.asked, st.asked + STANDS.asks);
    some.forEach(_stBounds);
    _lnAsk((fn) => some.forEach(fn));
    st.asked += some.length;
    if (st.asked >= st.meshes.length) st.since = performance.now();
    if (late()) return false;
  }
  if (programsToCome() && performance.now() - st.since < LINKS.wait) return false;
  // The first that is asked of a program is an answer from the card, and the page stands for it.
  for (const p of renderer.info.programs || []) {
    if (_stMet.has(p)) continue;
    p.getUniforms();
    _stMet.add(p);
    if (late()) return false;
  }
  st.met = true;
  return st.warm >= st.meshes.length;
}
// All that is left of it, now: for a still.
function standFinish(st) {
  if (st.steps) _stAs(st, () => { atOnce(st.steps); st.steps = null; });
}

// From the loop, just before a frame is drawn (08-modes.js): the next lot of a month on its way goes into
// the scene for that one frame, each with none of its plants to draw. So three.js hands the card
// all it is made of and sets up how it is drawn, and there is nothing of it in the picture. What comes back takes
// them out again.
let _stIn = null;
function standWarm() {
  if (_stIn) _stIn();                    // (a frame that threw)
  const st = _stNow;
  if (!st || !st.met || st.failed || st.warm >= st.meshes.length) return null;
  const some = st.meshes.slice(st.warm, st.warm + Math.ceil(STANDS.warm * st.pace)), lot = new THREE.Group(), was = [];
  st.warm += some.length;
  for (const o of some) {
    was.push([o, o.frustumCulled, o.isInstancedMesh ? o.count : o.geometry.drawRange.count]);
    o.frustumCulled = false;
    if (o.isInstancedMesh) o.count = 0; else o.geometry.drawRange.count = 0;
  }
  lot.children = some;                   // (they stay their own group's)
  scene.children.push(lot);
  _stIn = () => {
    _stIn = null;
    const i = scene.children.indexOf(lot);
    if (i >= 0) scene.children.splice(i, 1);
    lot.children = [];
    for (const [o, culled, n] of was) {
      o.frustumCulled = culled;
      if (o.isInstancedMesh) o.count = n; else o.geometry.drawRange.count = n;
    }
  };
  return _stIn;
}

// ── it takes its place ──────────────────────────────────────────────────────
// From permaSetScene (05-flowers.js), for the scene `sc`: true where it has been put together already, and stands now.
function standTake(sc) {
  const st = _stTaken;
  _stTaken = null;
  if (!st || st.sc !== sc || st.steps || st.failed) { standDrop(st); return false; }
  if (_stNow === st) _stNow = null;
  if (designGroup) { scene.remove(designGroup); _stApart({ state: _stHas() }); }
  _stPut(st.state);
  st.state = null;
  scene.add(designGroup);
  // It was built at an hour that may have gone by, and turned to an eye that may have moved.
  if (!!sc.is_night !== sceneNight) { sceneNight = !!sc.is_night; lightBlooms(); }
  if (_hand) { _hand.last = -1e9; handCardsTurn(_hand.buckets, camera.position, 0, true); }
  if (_wp) _wp.last = -1e9;
  if (_near) _near.last = -1e9;
  return true;
}
// The one permaSetScene is about to be asked for; and whether the graphics card has been given all of it.
function standNext(st) { _stTaken = st; }
function standHanded(st) { return !st.steps && !st.failed && !!st.meshes && st.warm >= st.meshes.length; }
// One that nobody waits for any more.
function standDrop(st) {
  if (!st) return;
  if (_stNow === st) _stNow = null;
  if (st.state) _stApart(st);
}

// ── and is taken apart again ────────────────────────────────────────────────
const _stGoing = [];                     // {steps}
// Everything a month that stands, or will, is drawn with.
function _stLiving() {
  const all = new Set(), add = (group) => group && group.traverse((o) => {
    const g = o.geometry;
    if (g) { all.add(g); all.add(g.index); for (const name in g.attributes) all.add(g.attributes[name]); }
    for (const m of [].concat(o.material || [])) all.add(m);
  });
  add(designGroup);
  if (_stNow) add(_stGroup(_stNow));
  all.delete(null);
  return all;
}
function _stApart(st) {
  const group = _stGroup(st), told = st.state.told;
  _stGoing.push({ steps: (function* () {
    yield;                               // (not in the frame it was taken out of: that one has enough to do)
    yield* disposeSteps(group, _stLiving());
    for (const v of told) if (v && v.isTexture && !_stTold().some(([u]) => u.value === v)) v.dispose();      // its own ground's shade and its leaves
  })() });
}
function standsWear(c) {                 // (15id-handgeo.js handStands)
  return !!(_stUnder && _stUnder.own[_ST_AT.by].has(c)) || !!(_stNow && _stNow.state.own[_ST_AT.by].has(c));
}
// From the loop, each frame.
function stepStands() {
  if (!_stGoing.length || (_stNow && _stGoing.length < 3)) return;       // (after the one that is waited for, unless they pile up)
  const t0 = performance.now();
  do if (_stGoing[0].steps.next().done) _stGoing.shift(); while (_stGoing.length && performance.now() - t0 < STANDS.apart);
}
// Another detail, other bodies, or the graphics card gone: none of it is right any more.
function standsForget() {
  standDrop(_stNow);
  for (const g of _stGoing.splice(0)) atOnce(g.steps);
}

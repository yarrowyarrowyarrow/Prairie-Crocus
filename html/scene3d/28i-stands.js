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
  hurry: 40,                // ms of a frame for a month that is waited for; and no less than all else in a frame takes,
  lively: 9,                // so half of a slow machine's time. Less while somebody moves the view, and half as much as the rest
  most: 1200,               // but never more than this
  asks: 60,                 // of its meshes whose programs are asked for at once (28ga-links.js),
  warm: 90,                 // and that are handed to the graphics card in a frame a sixtieth of a second long
  slow: 300,                // ms of a frame from which a yard that is opened is given its plants with the first they are seen in: one more would cost more than the stop it saves
  apart: 4,                 // ms of a frame for taking apart one that has stood
};

// ── what is each month's own ────────────────────────────────────────────────
// [read it, put it, what a month begins with]
const _ST_OWN = [
  [() => designGroup, (v) => { designGroup = v; }, () => new THREE.Group()],
  [() => DETAIL.now, (v) => { DETAIL.now = v; }, () => DETAIL.wanted],   // and what its plants' bodies share with it (04-quality.js)
  [() => plantsGroup, (v) => { plantsGroup = v; }, () => null],
  [() => _near, (v) => { _near = v; }, () => null],                      // which of its plants the eye is near
  [() => _hand, (v) => { _hand = v; }, () => null],
  [() => _wp, (v) => { _wp = v; }, () => null],
  [() => _simpleBlooms, (v) => { _simpleBlooms = v; }, () => []],
  [() => _snow, (v) => { _snow = v; }, () => null],                      // what it lies under, and what the ground does
  [() => SITE_RISES, (v) => { SITE_RISES = v; }, () => []],
  [() => SITE_WATERS, (v) => { SITE_WATERS = v; }, () => []],
  [() => SEEDBED, (v) => { SEEDBED = v; }, () => null],
  [() => SITE_SHAPES, (v) => { SITE_SHAPES = v; }, () => []],            // its dips and mounds (02n-lie.js)
  [() => SITE_LINES, (v) => { SITE_LINES = v; }, () => null],
  [() => _blades, (v) => { _blades = v; }, () => null],                  // the grass that stands near the eye (02r-blades.js)
  [() => _loose, (v) => { _loose = v; }, () => null],                    // and what lies loose there (02s-loose.js)
  [() => VINE_HOSTS, (v) => { VINE_HOSTS = v; }, () => new Map()],       // where a thing stands that another sits on
  [() => VINE_ANCHORS, (v) => { VINE_ANCHORS = v; }, () => new Map()],
  [() => POND_ANCHORS, (v) => { POND_ANCHORS = v; }, () => new Map()],
  [() => SUCC_ANCHORS, (v) => { SUCC_ANCHORS = v; }, () => new Map()],
  [() => _BLOOM_BODY, (v) => { _BLOOM_BODY = v; }, () => new Map()],     // (these three only while it is built)
  [() => _EAVES, (v) => { _EAVES = v; }, () => []],
  [() => _streetRun, (v) => { _streetRun = v; }, () => 0],
  [() => groundShade.canvas, (v) => { groundShade.canvas = v; }, () => null],
  [() => HAND_ASKS.by, (v) => { HAND_ASKS.by = v; }, () => new Set()],   // what it is drawn with (15id-handgeo.js)
  [() => _wears, (v) => { _wears = v; }, () => []],                      // and which pictures, those among them that are not there yet (28o-late.js)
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
const _stIs = (what) => _ST_OWN.findIndex(([get]) => what.test(String(get).trim()));
const _ST_AT = { group: 0, detail: 1, by: _stIs(/\.by$/), wears: _stIs(/_wears$/), parts: _stIs(/_wp$/) };
function _stGroup(st) { return st.state.own[_ST_AT.group]; }
function _stBy(st) { return st.state.own[_ST_AT.by]; }
function _stWearsOf(st) { return st.state.own[_ST_AT.wears]; }
function _stParts(st) { return st.state.own[_ST_AT.parts]; }
function _stDetail(st) { return st.state.own[_ST_AT.detail]; }
// Whether `st`, which does not stand, is `sc`'s month in the Detail that is wanted.
function standIs(st, sc) { return sameMonth(st.sc, sc) && _stDetail(st) === DETAIL.wanted; }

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
// {sc, state, steps: what is still to be done, same: and then, what it has the same as another month, meshes, asked, warm: how many of them have been so far, since, met, spent: ms,
//  at, took: when it last had a turn and how long that was, rests: and the time between, turn: whether this frame is one, failed,
//  lit: the light its programs were asked for in, quiet: nobody waits for it, want: and how much it is wanted all the same (28k-kept.js),
//  late: it may stand before its pictures are there, dress: and is being given them (28o-late.js)}
let _stNow = null;                       // the one that is being put together
let _stTaken = null;                     // the one that is about to take its place (05-flowers.js permaSetScene)
let _stStood = null;                     // the one that stands, where it was put together so

const _stNew = (sc, state) => ({ sc: sc, state: state, steps: null, same: null, meshes: null, asked: 0, warm: 0, since: 0, met: false, spent: 0, at: 0, took: 0, rests: [],
                                 turn: false, failed: false, lit: '', quiet: false, want: 0, late: false, dress: false });
function standBegin(sc) {
  _stAside();
  const st = _stNew(sc, _stFresh());
  st.steps = (function* () { sceneSays(sc); yield* sceneSteps(sc); })();
  return (_stNow = st);
}
// What is under way makes room for another. (One that was only being given its pictures is kept as it is: 28o-late.js.)
function _stAside() {
  const st = _stNow;
  if (!st || !lateLeaves(st)) { standDrop(st); return; }
  _stNow = null;
  keepAside(st, st.want);
}
// The one of this month: under way already, or kept as it stood, or else begun. `want`: nobody waits for it, and
// how much it is wanted all the same. `late`: it may stand before its pictures are there (28o-late.js).
function standFor(sc, want, late) {
  const kept = keptOf(sc);
  if (kept && !standHanded(kept)) {      // (it stood where nobody saw it: there is some of it to be handed over)
    _stAside();
    keptOut(kept); _stNow = kept;
  }
  const st = kept || (_stNow && !_stNow.failed && standIs(_stNow, sc) ? _stNow : standBegin(sc));
  if (!want) lateLeaves(st);
  return Object.assign(st, { sc: sc, quiet: !!want, want: want || 0, late: st.late || !!late });
}
// Nobody waits for it any more, for `sc` is to stand, or does: it may be wanted all the same.
function standLater(st, sc) {
  if (!KEPT.mb || st.failed || !sc || !_kpBeside(st, sc, DETAIL.wanted)) { standDrop(st); return; }
  st.quiet = true; st.want = KEPT.back / _kpFar(st.sc, sc);
}
// What there is to hand over: every mesh of it that the standing month is not drawn with.
function _stMeshes(st) {
  const out = [], there = new Set();
  if (designGroup) designGroup.traverse((o) => { if (o.geometry && !o.isInstancedMesh) there.add(o.geometry); });
  _stGroup(st).traverse((o) => { if ((o.isMesh || o.isLine || o.isPoints) && o.geometry && !there.has(o.geometry) && !o.userData.waits) out.push(o); });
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
  const ms = st.quiet ? AHEAD.quiet : standTurn(st, now, still), t0 = performance.now(), late = () => performance.now() - t0 > ms;
  st.turn = true;
  st.pace = Math.max(1, Math.min(st.quiet ? 4 : 60, st.at ? (now - st.at) / 16.7 : 1));
  st.at = now;
  try { return _stStep(st, late); } catch (e) {
    st.failed = true;                    // (it will be built at once instead, and whatever is wrong is said there)
    console.warn('[scene3d] a scene could not be put together: ' + String((e && e.stack) || e).slice(0, 300));
    return true;
  } finally { st.took = performance.now() - t0; st.spent += st.took; }
}
function _stStep(st, late) {
  if (standHanded(st)) return true;
  if (st.steps) {
    _stAs(st, () => { do if (st.steps.next().done) { st.steps = null; return; } while (!late()); });
    if (st.steps) return false;
  }
  if (!st.meshes) {
    st.same = st.same || partsShared(_stParts(st), [_wp].concat(_kpAll.map(_stParts)));                    // 22kb-partlist.js
    do if (st.same.next().done) { st.same = null; standsStill(_stGroup(st)); st.meshes = _stMeshes(st); break; } while (!late());
    if (!st.meshes || late()) return false;
  }
  while (st.asked < st.meshes.length) {
    const some = st.meshes.slice(st.asked, st.asked + STANDS.asks);
    some.forEach(_stBounds);
    _lnAsk((fn) => some.forEach(fn));
    st.asked += some.length; st.lit = _kpLit();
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
  // (Where that is a yard without them. A month that somebody looks at would stand still for it, on any card.)
  if (!st.quiet && _qkStandsBare() && _qkOldTook() > STANDS.slow) st.warm = st.meshes.length;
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
  const st = _stNow, turn = st && st.turn;
  if (st) st.turn = false;               // (one that nobody waits for has none while somebody moves the view)
  if (!st || !st.met || st.failed || st.warm >= st.meshes.length || (st.quiet && !turn)) return null;
  const some = st.meshes.slice(st.warm, st.warm + Math.ceil((st.quiet ? KEPT.warm : STANDS.warm) * st.pace)), lot = new THREE.Group(), was = [];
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
  const st = _stTaken, stood = _stStood || Object.assign(_stNew(), { meshes: [], met: true });      // (one that was built at once has been drawn since)
  _stTaken = _stStood = null;
  if (!st || st.sc !== sc || st.steps || st.failed) { standDrop(st); return false; }
  if (_stNow === st) _stNow = null;
  keptOut(st);
  if (designGroup) {                     // it is kept as it is (28k-kept.js), or taken apart
    scene.remove(designGroup);
    Object.assign(stood, { sc: lastSceneObj, state: _stHas(), lit: _kpLit(), at: 0 });
    if (!keepStood(stood, sc, _stDetail(st))) _stApart(stood);
  }
  _stPut(st.state);
  st.state = null;
  _stStood = st;
  lastSceneObj = sc;                     // (where it was kept, the same month at another hour)
  scene.add(designGroup);
  // It was built at an hour that may have gone by, and turned to an eye that may have moved.
  if (!!sc.is_night !== sceneNight) { sceneNight = !!sc.is_night; lightBlooms(); }
  if (_hand) { _hand.last = -1e9; handCardsTurn(_hand.buckets, camera.position, 0, true); }
  if (_wp) _wp.last = -1e9;
  if (_near) _near.last = -1e9;
  return true;
}
// The one permaSetScene is about to be asked for, and the Detail that comes with it; and whether the graphics card
// has been given all of it.
function standNext(st) { _stTaken = st; }
function standComes() { return _stTaken ? _stDetail(_stTaken) : DETAIL.wanted; }
function standHanded(st) { return !st.steps && !st.failed && !!st.meshes && st.warm >= st.meshes.length; }
// One that nobody waits for any more.
function standDrop(st) {
  if (!st) return;
  if (_stNow === st) _stNow = null;
  keptOut(st);
  if (st.state) _stApart(st);
}
// What there is beside the month that stands: it is not in the scene, and whoever changes how things are drawn asks for it (28-adapt.js).
function standGroups() { return _kpAll.concat(_stNow || []).map(_stGroup); }

// ── and is taken apart again ────────────────────────────────────────────────
const _stGoing = [];                     // {steps}
// Everything `group` is drawn with.
function _stWears(group) {
  const all = new Set();
  group.traverse((o) => {
    const g = o.geometry;
    if (o.isInstancedMesh) for (const a of [o.instanceMatrix, o.instanceColor]) if (a) all.add(a);
    if (g) { all.add(g); if (g.index) all.add(g.index); for (const name in g.attributes) all.add(g.attributes[name]); }
    for (const m of [].concat(o.material || [])) all.add(m);
  });
  return all;
}
// What the months that stand, or will, or are kept, are drawn with: {has}; null where there are none (05-flowers.js
// disposeSteps). `but`: the one that stands is not among them, for it goes.
function _stLiving(but) {
  const all = keptWears().concat(_stNow ? [_stWears(_stGroup(_stNow))] : [], designGroup && !but ? [_stWears(designGroup)] : []);
  return all.length ? { has: (x) => !!x && all.some((worn) => worn.has(x)) } : null;
}
function standLiving() { return _stLiving(true); }      // (for one that is built at once in its place)
function _stApart(st) {
  const group = _stGroup(st), told = st.state.told;
  _stGoing.push({ steps: (function* () {
    yield;                               // (not in the frame it was taken out of: that one has enough to do)
    yield* disposeSteps(group, _stLiving());
    for (const v of told) if (v && v.isTexture && !_stTold().some(([u]) => u.value === v)) v.dispose();      // its own ground's shade and its leaves
  })() });
}
function standsWear(c) {                 // (15id-handgeo.js handStands)
  return !!(_stUnder && _stUnder.own[_ST_AT.by].has(c)) || !!(_stNow && _stBy(_stNow).has(c));
}
// From the loop, each frame. `dragged`: a slider is being moved (28h-quick.js), and what was set aside can be weighed after.
function stepStands(dragged) {
  if (_stNow && !_stNow.quiet && _stGoing.length < 3) return;            // (after the one that is waited for, unless they pile up)
  if (!_stGoing.length) { if (!dragged) stepKept(); return; }
  const t0 = performance.now();
  do if (_stGoing[0].steps.next().done) _stGoing.shift(); while (_stGoing.length && performance.now() - t0 < STANDS.apart);
}
// Other bodies, or the graphics card gone: none of it is right any more.
function standsForget() {
  standDrop(_stNow); keptForget();
  for (const g of _stGoing.splice(0)) atOnce(g.steps);
}

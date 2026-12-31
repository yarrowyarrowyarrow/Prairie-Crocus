// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// ── Months kept as they stood (V4.88, F397) ─────────────────────────────────
//
// The owner, 24 December 2026: *"the sliders are not smooth whatsoever"*. A month
// that a slider left was taken apart, and put together again when the slider came
// back; the one it went to was put together while it waited. Now the one it leaves
// is set aside whole, and the months and years either side are put together too,
// while nobody is asking for anything. To go to one of those is a swap, between one
// frame and the next.
//
//   * **the month itself is small**: its rows of plants, and most of those are another
//     month's too and there once (22kb-partlist.js). What it is drawn with it shares with
//     the other months, and that is large: the plants' photographs, which each cache
//     keeps up to so many megabytes of (28g-ahead.js aheadMayKeep);
//   * **so the caches decide** (15id-handgeo.js handGoing). When a cache lets go of a
//     body that a month is drawn with, the month goes too, and is put together again if it
//     is wanted. A photograph is taken off it, and the month stays (V4.95, 28o-late.js).
//     What the nearest month wants is let go last;
//   * **it is the month that stood**, and cannot be another picture: the same meshes,
//     with the state its builders left (28i-stands.js), under the light of the hour
//     it is wanted at. The plants near the eye are chosen again, for the eye has moved.
//
// They are kept for one state of the design. When it changes, or the bodies of its
// plants do, or the graphics card is taken away, all of them go. Of another Detail
// only this same month is kept, for whoever changes it back to compare the two
// (V4.90, 28l-detail.js), and what its plants' bodies weigh is counted as its own.

const KEPT = {
  most: 24,                 // months and years kept at the most: every one a slider can reach from here in one move
  mb: 0,                    // and megabytes that are theirs alone (28g-ahead.js aheadMayKeep, by the machine's memory; 0: none is kept)
  thing: 8e3,               // bytes that a mesh is, beside what it is drawn from (weighed in the example park: 773 meshes, 6.5 megabytes)
  warm: 60,                 // meshes handed to the graphics card in a frame, of one that nobody waits for
  back: 0.4,                // how much the one just left is wanted: the likeliest next is a half, the second a third (_ahSoon)
};
let _kpAll = [];                         // the stands kept (28i-stands.js), with {want, mb, wears, lit}

// Whether two scenes are one month of one state of the yard, which the window says (`of`, 28j-named.js): one that is
// sent whole does not say, and is nobody's.
function sameMonth(a, b) { return !!a && !!b && a.of != null && a.of === b.of && a.year === b.year && a.month === b.month; }
function keptOf(sc) { return _kpAll.find((st) => standIs(st, sc)) || null; }
function keptOut(st) { _kpAll = _kpAll.filter((k) => k !== st); _kpRows = null; }
// The scene that a note of the window's is of (28j-named.js), where the month that stands or one that is kept still has it.
function keptScene(note) {
  if (sameMonth(lastSceneObj, note) && !_qkStandsBare()) return lastSceneObj;
  const st = _kpAll.find((k) => sameMonth(k.sc, note));
  return st ? st.sc : null;
}

// ── set aside ───────────────────────────────────────────────────────────────
const _kpLit = () => sceneNight + '|' + renderer.shadowMap.type;       // what decides how its programs are written
// All that it is drawn with is wanted as much as it is itself, from the build `from` on.
function _kpWanted(st, from) { for (const c of _stBy(st)) c.soon = Math.max(c.soon || 0, from + st.want); }
function keepAside(st, want) {
  Object.assign(st, { quiet: false, want: want, mb: null, wears: null });
  _kpAll.push(st); _kpRows = null;
  _kpWanted(st, HAND_ASKS.build);
}
// Whether `st` is worth having beside `sc`, drawn in `detail`.
function _kpBeside(st, sc, detail) { return !!st.sc && st.sc.of != null && st.sc.of === sc.of && (_stDetail(st) === detail || sameMonth(st.sc, sc)); }
// From standTake (28i-stands.js): `st` stood until now, and `sc` takes its place, in `detail`. True where it is kept.
function keepStood(st, sc, detail) {
  if (!KEPT.mb || _qkStandsBare() || !_kpBeside(st, sc, detail)) return false;
  keepAside(st, KEPT.back);
  return true;
}
// How far one month is from another, for the sliders: a step of either is one, and a little more
// where the years are further apart.
function _kpFar(a, b) {
  const m = Math.abs((a.month || 6) - (b.month || 6)), y = Math.abs((a.year || 0) - (b.year || 0));
  return Math.max(1, Math.min(m, 12 - m) + (y ? 1 + y / (3 + Math.min(a.year || 0, b.year || 0)) : 0));
}
// From permaSetScene (28h-quick.js), which is about to set down `sc`: those of another state of the yard go, and of
// the rest each is wanted as it is near.
function keptAround(sc) {
  for (const st of _kpAll.concat(_stNow && _stNow.quiet ? [_stNow] : [])) {
    if (!_kpBeside(st, sc, standComes())) { standDrop(st); continue; }
    st.want = KEPT.back / _kpFar(st.sc, sc);
    _kpWanted(st, HAND_ASKS.build + 1);
  }
}

// ── put together with nobody waiting ────────────────────────────────────────
// Whether there is room for one that is wanted so much, beside those that are wanted as much or more.
function keptRoom(want) {
  const mb = (all) => all.reduce((n, st) => n + (st.mb || 0), 0), dearer = _kpAll.filter((st) => st.want >= want);
  return dearer.length < KEPT.most && mb(dearer) + mb(_kpAll) / (_kpAll.length || 1) + _kpRowsMb() <= KEPT.mb;
}
// From aheadLook (28g-ahead.js): what `plan`'s month is made of is all there, and it is begun, where it can be kept.
function keptBegin(plan) {
  const sc = plan.sc, want = plan.soon - HAND_ASKS.build;
  if (!KEPT.mb || sc.of == null || !designGroup || sc.of !== lastSceneObj.of || _qkStandsBare() || !keptRoom(want)) return false;
  standFor(sc, want, plan.late);
  return true;
}
// And some more of it, each frame that nobody moves the view. True when there is no more to do.
function keptStep(now) {
  const st = _stNow;
  if (!standStep(st, now, true)) return false;
  if (st.failed) standDrop(st); else { _stNow = null; keepAside(st, st.want); }
  return true;
}
// One that a slider could ask for next is there: how much it is wanted is all there is to say. (The one that a yard
// was opened with is, but for what of it was never in the picture.)
function keptLooked(sc) {
  const st = keptOf(sc);
  if (!st || !standHanded(st)) return false;
  st.want = Math.max(st.want, _ahSoon(sc, true) - HAND_ASKS.build);
  _kpWanted(st, HAND_ASKS.build);
  return true;
}

// ── let go ──────────────────────────────────────────────────────────────────
// From handGoing (15id-handgeo.js): these are let go. A month that is drawn with some of them stays without those that are
// pictures (28o-late.js), and goes with the rest: a body, a light plant.
function keptWithout(go) {
  for (const st of _kpAll.slice()) if (!lateWithout(st, go)) standDrop(st);
}
function keptForget() {
  for (const st of _kpAll.slice()) standDrop(st);
  if (_stNow && _stNow.quiet) standDrop(_stNow);
}
// Megabytes that are a month's alone: its rows of plants, its ground, and what the ground is told, here and on the
// graphics card; and its meshes themselves. But its shrubs' parts are most of that, and nearly all of them where they
// were last month: of those there is one count for all the months (_kpRowsMb).
function _kpWeigh(st) {
  const theirs = new Set(), mine = new Set(partArrays(_stParts(st))), other = new Set(_stDetail(st) === DETAIL.now ? [] : bodiesHeld(_stDetail(st)));
  const each = (g, fn) => { for (const name in g.attributes) fn(g.attributes[name]); if (g.index) fn(g.index); };
  for (const g of buildersKeep().geo) if (g && !other.has(g)) each(g, (a) => theirs.add(a));  // 05-flowers.js
  let n = 0, things = 0;
  const add = (a) => { if (a && a.array && !theirs.has(a) && !mine.has(a.array)) { mine.add(a.array); n += a.array.byteLength; } };
  _stGroup(st).traverse((o) => {
    things++;
    if (o.isInstancedMesh) { add(o.instanceMatrix); add(o.instanceColor); }
    if (o.geometry) each(o.geometry, add);
  });
  for (const v of st.state.told) if (v && v.isTexture && v.image) n += 16 / 3 * (v.image.width || 0) * (v.image.height || 0);
  return (2 * n + KEPT.thing * things) / 1e6;
}
let _kpRows = null;                      // (null: they are other months than when it was last asked)
function _kpRowsMb() {
  if (_kpRows === null) {
    const all = new Set();
    for (const st of _kpAll) for (const a of partArrays(_stParts(st))) all.add(a);
    _kpRows = 0;
    for (const a of all) _kpRows += 2 * a.byteLength / 1e6;
  }
  return _kpRows;
}
// From the loop (28i-stands.js stepStands): what was set aside is weighed, one to a frame, and the
// least wanted go where they are too many or too much; and then the bodies nothing is drawn with (28l-detail.js).
function stepKept() {
  const st = _kpAll.find((k) => k.mb == null), over = () => _kpAll.length > KEPT.most || _kpAll.reduce((n, k) => n + k.mb, 0) + _kpRowsMb() > KEPT.mb;
  if (st) { st.mb = _kpWeigh(st); handTrims(); } else if (_kpAll.length && over()) standDrop(_kpAll.reduce((a, b) => (b.want < a.want ? b : a)));
  else if (typeof stepDetails === 'function') stepDetails();
}
// All that those are drawn with, a list for each (28i-stands.js _stLiving). None of it changes while it waits, but for the
// pictures it is given or loses (28o-late.js), and then the list is made again.
function keptWears() { return _kpAll.map((st) => st.wears || (st.wears = _stWears(_stGroup(st)))); }

aheadBudget();                           // (28g-ahead.js: everything that keeps something is there now)

// For the frame-rate readout and a probe.
function keptNow() {
  return _kpAll.map((st) => ({ year: st.sc.year, month: st.sc.month, detail: _stDetail(st), want: st.want, mb: st.mb, whole: standHanded(st), late: _ltDue(_stWearsOf(st)) }));
}

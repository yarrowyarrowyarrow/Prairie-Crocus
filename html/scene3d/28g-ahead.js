// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// ── What a scene is made of, made ahead of it (V4.86, F396) ─────────────────
//
// Another month of a garden is other stages of its plants: a hundred kinds to
// work out, leaf by leaf, and to photograph for the distance. Until V4.86 all
// of it was done inside the slider's move, with the window frozen for as long
// as it took. Now the old month stays, moving, while the new one is made ready
// beside it, and then takes its place at once; and while nobody is asking for
// anything, the months and years either side are made ready too.
//
// **It cannot change a picture.** What is made here goes where the builders
// look for it (_HAND_GEO, _HAND_CARDS, _WP_SHEETS, _SPRIG_LOOKS, the bodies,
// the barks), by the builders' own functions and under their own keys. The
// scene is then built by permaSetScene as it always was, and what was missed is
// made on the spot, as it always was. All that can go wrong here is time.
//
//   * **what it needs** (aheadPlan): asked of the functions that sort a scene's
//     plants into meshes (04-quality.js, 03d-woody.js, 15j-byhand.js,
//     22k-woodyparts.js), so the two cannot disagree;
//   * **threads** (scene3d_thread.js) do what is arithmetic: the geometry of
//     the made plants and of the shrubs' parts, the barks, the pieces of the
//     ground and what their picture comes to (28gb-aheadground.js), and the
//     trees and shrubs with their branch ends (28gc-aheadwoody.js);
//   * **the page** does the rest, a few ms of each frame: the general bodies, and
//     the photographs, never more of those than the graphics card is keeping up with.

const AHEAD = {
  each: 2,                  // asked of a thread at once, so the next is there when it has done one
  rest: 45000,              // ms with nothing to do before the threads are let go
  hurry: 24, quiet: 14,     // ms of a frame for what only the page can do: for a scene that is waited for, and looking ahead (a view at rest is drawn every 26, 08-modes.js PACE)
  first: 60,                // and for the first scene of all, with nothing on the screen to keep moving
  photos: 8,                // pictures handed to the graphics card in a frame, at most, once it has shown it can
  stuck: 10000,             // ms without anything made before a scene is built with what there is,
  card: 60000,              // but not while the graphics card is over a picture, for as long as this: it is slow, and nothing is stuck
  still: 900,               // ms the view has not moved, before the page itself looks ahead
};

// Megabytes that may be kept for scenes that do not stand, by the machine's
// memory in gigabytes: the made plants' sheets, their geometry, the branch ends,
// the pictures of shrubs' parts, and of months kept as they stood what is theirs alone
// (28k-kept.js). The sheets are the graphics card's memory alone (15ic-photograph.js):
// until V4.86 each was in the page's as well, with all that was ever made, and a
// full garden's page held 2.3 gigabytes. A month of twenty kinds is 140 of sheets, and
// a year of them 940; one of a park 450, with 40 of parts. Of a park's twenty others, that a slider could ask for, each
// has 13 of its own, and all of them 600 with the rows of their parts (V4.95): with sixteen gigabytes they are all kept.
const AHEAD_KEEPS = [
  [28, { sheets: 1440, geometry: 640, sprigs: 320, parts: 144, months: 800 }],
  [14, { sheets: 960, geometry: 480, sprigs: 240, parts: 96, months: 640 }],
  [7, { sheets: 480, geometry: 320, sprigs: 144, parts: 72, months: 240 }],
  [3.5, { sheets: 160, geometry: 192, sprigs: 96, parts: 40, months: 48 }],
  [0, { sheets: 96, geometry: 96, sprigs: 72, parts: 16, months: 0 }],
];
// `lost`: how often its graphics card was taken away. What it was asked to hold may have been too much.
function aheadMayKeep(gb, lost) {
  const at = AHEAD_KEEPS.findIndex(([from]) => gb >= from);
  return AHEAD_KEEPS[Math.min(AHEAD_KEEPS.length - 1, at + (lost || 0))][1];
}
// As the app's window says (src/machine_memory.py): a browser says 8 for 8 and for all that is more.
function aheadMemory() {
  const said = typeof location !== 'undefined' ? Number(new URLSearchParams(location.search).get('memory')) : 0;
  return said > 0 ? said : (typeof navigator !== 'undefined' && navigator.deviceMemory) || 4;
}
function aheadBudget(lost) {
  const may = aheadMayKeep(aheadMemory(), lost);
  HAND_CARD.keep = may.sheets; HAND_KEEP.mb = may.geometry; SPRIG.keep = may.sprigs; WOODY_PARTS.sheets = may.parts; KEPT.mb = may.months;
}

// ── the threads ─────────────────────────────────────────────────────────────
let _ahThreads = null;                   // [{w, on: the numbers it has been asked, did: the kinds of work}], once they were wanted
let _ahNo = 0, _ahLast = 0;              // the next number; when a thread was last asked or answered
const _ahAsked = new Map();              // number -> the job
const _ahOut = new Set();                // the keys of those
const _ahWrong = new Set();              // the keys no thread could make: the page's own
let _ahQueue = [];                       // jobs for the threads, the first first; {quiet} is looking ahead

function _ahStart() {
  if (_ahThreads) return _ahThreads.length > 0;
  _ahThreads = [];
  if (typeof Worker !== 'function' || !window.sceneThread) return false;
  for (let i = 0; i < window.SCENE3D_THREADS; i++) {
    const th = { w: null, on: new Set(), did: new Set() };
    try { th.w = window.SCENE3D_STARTED.shift() || window.sceneThread(); } catch (e) { break; }      // (chunks.js)
    th.w.onmessage = (e) => _ahAnswer(th, e.data);
    th.w.onerror = (e) => { if (e.preventDefault) e.preventDefault(); _ahLost(th, e.message || 'a thread stopped'); };
    _ahThreads.push(th);
  }
  _ahLast = performance.now();
  return _ahThreads.length > 0;
}
// What a job is like: a thread is slow at what it has not done before. The browser turns
// what is run often into machine code, for each thread again, and with every thread at
// everything that took a third of the processors' time through an opening.
function _ahKind(ask) {
  return ask.what === 'plant' ? 'plant ' + ask.model : ask.what === 'square' ? 'ground'
    : ask.what === 'bodies' || ask.what === 'ends' ? 'wood ' + ask.p.plant_type : ask.what;
}
// So each keeps to its own kinds while there are any, then takes one that is nobody's, and
// only then helps with another's. But the ground is everybody's: a yard is seen by it
// before its plants are there (28h-quick.js yardFirst).
function _ahNext(th, can) {
  const first = _ahQueue.some((j) => !j.later && can(j)), may = first ? (j) => !j.later && can(j) : can;        // (what a month can stand without comes after: 28o-late.js)
  const like = (want) => _ahQueue.findIndex((j) => may(j) && want(_ahKind(j.ask)));
  let at = _ahQueue.findIndex((j) => j.now);                             // somebody stands before it (28m-near.js)
  if (at < 0) at = like((k) => k === 'ground');
  if (at < 0) at = like((k) => th.did.has(k));
  if (at < 0) at = like((k) => !_ahThreads.some((t) => t.did.has(k)));
  return at < 0 ? _ahQueue.findIndex(may) : at;
}
function _ahSend() {
  if (!_ahThreads) return;
  const at = pageUnseen() ? Math.max(1, _ahThreads.length - 1) : _ahThreads.length;       // (28h-quick.js: somebody is at the map meanwhile)
  _ahThreads.slice(0, at).forEach((th, i) => {
    while (th.on.size < AHEAD.each) {
      // Looking ahead is one thread's work while somebody is walking about, and all but one's while nobody is.
      const at = _ahNext(th, (j) => !j.quiet || i < (_ahIdle ? _ahThreads.length - 1 : 1) || !i);
      if (at < 0) return;
      const j = _ahQueue.splice(at, 1)[0];
      if (j.has() || _ahOut.has(j.key)) continue;
      const n = ++_ahNo;
      th.did.add(_ahKind(j.ask));
      th.on.add(n); _ahAsked.set(n, j); _ahOut.add(j.key);
      th.w.postMessage(Object.assign({ n: n }, j.ask));
      _ahLast = performance.now();
    }
  });
}
function _ahAnswer(th, m) {
  const j = _ahAsked.get(m.n);
  th.on.delete(m.n); _ahAsked.delete(m.n);
  _ahLast = performance.now();
  if (j) {
    _ahOut.delete(j.key);
    HAND_ASKS.soon = j.soon;
    if (m.out) try { j.take(m.out); j.done = true; } catch (e) { m.wrong = (e && e.message) || e; }
    if (!j.done) { _ahWrong.add(j.key); console.warn('[scene3d] a thread could not make ' + j.key + ': ' + m.wrong); }
    HAND_ASKS.soon = 0;
  }
  _ahSend();
}
// A thread that stopped: what it was asked is the page's own to make, or another's.
function _ahLost(th, why) {
  console.warn('[scene3d] a background thread was lost: ' + why);
  for (const n of th.on) { const j = _ahAsked.get(n); _ahAsked.delete(n); if (j) { _ahOut.delete(j.key); _ahWrong.add(j.key); } }
  _ahThreads = _ahThreads.filter((t) => t !== th);
  try { th.w.terminate(); } catch (e) { /* it has gone */ }
}
// Nothing asked of them for a while: they are let go, and started again when wanted.
function _ahRest(now) {
  if (!_ahThreads && window.SCENE3D_STARTED.length && now > AHEAD.rest) _ahStart();      // started with the page (chunks.js), and not wanted since
  if (!_ahThreads || !_ahThreads.length || _ahAsked.size || _ahQueue.length || now - _ahLast < AHEAD.rest) return;
  for (const th of _ahThreads) th.w.terminate();
  _ahThreads = null;
  handPhotoRest();
}

// ── what a scene needs ──────────────────────────────────────────────────────
// A thread's job is {key, ask, first, has, take, make}: what it is told, how early
// (the greater the sooner), whether what it makes is there, how that is put there,
// and how the page makes it. While `ask` is null it cannot be asked yet. What only
// the page can do is {key, make, ready, body: whether it is made from a baked body},
// and a `make` finds its own work done where it was.
// Which plants each is for is said by whoever asks (lotFor, 28n-waves.js), so that a yard can show those of
// its plants for which all is there.
function _ahThread(plan, job) {
  if (!plan.seen.has(job.key)) { job.soon = plan.soon; job.later = plan.lag; plan.seen.set(job.key, job); plan.geos.push(job); }
  const it = plan.seen.get(job.key);
  if (!plan.lag) it.later = false;
  return lotJob(plan, it);
}
// What `fn` asks for is for pictures: a month that may stand without them has it done after the rest (28o-late.js), as `later`.
function _ahLag(plan, fn) {
  const was = plan.lag;
  plan.lag = plan.late;
  try { return fn(); } finally { plan.lag = was; }
}
function _ahGrow(model, of, stage, v, lod, H, W, shape) {
  const key = handGeoKey(model, stage, v, lod, H, W);
  return { key: key, first: lod, ask: Object.assign({ what: 'plant', stage: stage, v: v, lod: lod, H: H, W: W, shape: !!shape }, of),
           has: () => handGeoHas(key), take: (out) => handGeoTake(key, out, lod < 2), make: () => handGeometry(model, stage, v, lod, H, W) };
}
function _ahGeo(plan, ...what) {
  const job = _ahGrow(...what);
  if (job.has()) handAsked(_HAND_GEO.get(job.key));                      // (it is wanted, so it stays)
  return _ahThread(plan, job);
}
function _ahBark(plan, name) {
  return _ahThread(plan, { key: 'bark|' + name, first: 3, ask: { what: 'bark', name: name }, has: () => barkHas(name),
                    take: (out) => barkSheet(name, out), make: () => barkSheet(name) });
}
// Whether a thread's job is there, or is the page's own to do on the way.
function _ahMade(job) { return job.done || job.has() || !_ahThreads || !_ahThreads.length || _ahWrong.has(job.key); }
function _ahPage(plan, key, make, ready, body) {
  if (!plan.seen.has(key)) {
    const job = { key: key, make: make, ready: ready || null, body: !!body, done: false, later: plan.lag, shoots: /^(sheet|part|look|shot)\|/.test(key) };
    plan.seen.set(key, job); plan.page.push(job);
  }
  lotJob(plan, plan.seen.get(key));
}
// A plant near enough to the eye to be drawn whole (15j-byhand.js stepHandModels) is wanted whole at once.
function _ahNear(plants, sc) {
  const reach = 1.3 * HAND_NEAR.reach[Math.max(0, Math.min(2, QUALITY))], e = camera.position;
  return reach > 0 && !_qkNewYard(sc) && plants.some((p) => {          // (in a new yard nobody stands anywhere yet: aheadNear)
    const dy = terrainHeightAt(p.x, p.y, sc.terrain || null) - e.y;
    return Math.hypot(p.x - e.x, dy, -p.y - e.z) < reach;
  });
}
// The eye stands somewhere now that did not when `plan` was made (28h-quick.js yardFirst): what is seen from there comes
// first, and before that those of its plants that are near.
function aheadNear(plan) {
  _ahSort(plan);
  _ahAs(plan, () => {
    const sc = plan.sc, all = sc.plants || [];
    for (const b of handBuckets(plantsByKind(all.filter(standing)).byHand, sc.month || 6, all, sc.terrain || null).values())
      if (_ahNear(b.plants, sc)) _ahNow(_ahGeo(plan, b.model, { model: b.model.key }, b.stage, b.v, 2, b.mh, b.mw));
  });
}
// (In steps, 04-quality.js atOnce: in a garden of two thousand plants it is a frame or two to find out. From _ahFind.)
function* _ahNeeds(plan) {
  const sc = plan.sc, month = sc.month || 6, all = sc.plants || [], terrain = sc.terrain || null;
  const { byKind, byHand } = plantsByKind(all.filter(standing));
  if (typeof aheadGround === 'function') aheadGround(plan);
  yield;
  // (Each thing's program is asked for when it is first made: soonDrawn, 28ga-links.js.)
  const worn = (c) => { if (c) soonDrawn(c.geo, c.mat); };
  for (const b of handBuckets(byHand, month, all, terrain, true).values()) {
    yield;
    lotFor(plan, b.plants);
    const of = { model: b.model.key };
    for (const part of HAND_PARTS) soonDrawn(lnPiece(part), handMaterial(part, b.surf, false, b.model));
    _ahGeo(plan, b.model, of, b.stage, b.v, 1, b.mh, b.mw);
    if (HAND_CARD.on && !b.model.afloat) {
      const col = handSheetColour(b, month), key = handCardKey(b, col);
      if (!_HAND_CARDS.has(key)) _ahLag(plan, () => {
        const geo = _ahGeo(plan, b.model, of, b.stage, handCardVariant(b), 2, b.mh, b.mw, true);
        _ahPage(plan, 'sheet|' + key, () => worn(handCardsFor(b, col)), () => _ahMade(geo) && cameraReady('plant'));
      }); else handAsked(_HAND_CARDS.get(key));
    }
    if (_ahNear(b.plants, sc)) _ahLag(plan, () => _ahGeo(plan, b.model, of, b.stage, b.v, 2, b.mh, b.mw));
  }
  const parts = (p) => {
    for (const ask of woodyPictures(p, month)) {
      const key = partPictureKey(...ask), [model, part, stage, v, , surf, kind] = ask;
      for (const body of HAND_PARTS) soonDrawn(lnPiece(body), handMaterial(body, surf, true));
      if (_WP_SHEETS.has(key)) { handAsked(_WP_SHEETS.get(key)); continue; }
      _ahLag(plan, () => {
        const geo = _ahGeo(plan, _wpKit(model, part, kind), { model: model.key, part: part.name, kind: kind }, stage, v, 2, part.len, part.wid);
        _ahPage(plan, 'part|' + key, () => worn(partPicture(...ask)), () => _ahMade(geo) && cameraReady('plant'));
      });
    }
  };
  const wood = function* (buckets, archOf, tree) {
    yield;
    lotFor(plan, null);
    const grown = aheadBodies(plan, buckets, tree);                    // by a thread (28gc-aheadwoody.js)
    for (const k in buckets) {
      yield;
      lotFor(plan, buckets[k].items);
      const b = buckets[k], job = lotJob(plan, grown.get(k)), spec = b.own && woodSpec(b.items[0], b.bark);
      const barks = spec ? spec.looks.concat(spec.foot || []).map((L) => _ahBark(plan, L.sheet)) : null;
      _ahPage(plan, 'body|' + k, () => {
        const arch = archOf(b), geo = arch.foliageGeo, stem = arch.stemGeo || arch.branchGeo;       // which is there from now on, and says what its cards wear
        // (Not before its bark is there: asking for its program makes what is missing.)
        if (stem && barks) _ahPage(plan, 'stem|' + k, () => soonDrawn(stem, woodMaterial(b.items[0], b.bark, stem, !!arch.vertexColorBark)), () => barks.every(_ahMade));
        if (b.own) aheadTwigs(b, month, geo, stem);
        if (geo.userData.sprig) aheadCrown(plan, 'look|' + k, geo, b, month);
      }, job && (() => _ahMade(job)), !b.own);                         // (one grown from its own numbers wants no baked model)
      b.items.forEach(parts);
    }
  };
  yield;
  yield* wood(treeBuckets(byKind.tree, month, all), treeArchOf, true);
  yield;
  yield* wood(shrubBuckets(byKind.shrub, month), shrubArchOf, false);
  for (const p of byKind.vine) { lotFor(plan, [p]); parts(p); aheadTwiner(plan, p, month); }
  yield;
  // The general bodies of the rest.
  for (const [buckets, archOf] of [[herbBuckets(byKind.herb), herbArchOf], [tuftBuckets(byKind.tuft), tuftArchOf]])
    for (const k in buckets) { lotFor(plan, buckets[k].items); _ahPage(plan, 'low|' + k, () => archOf(buckets[k]), null, true); }
  for (const [layer, list, of] of [['grass', byKind.grass, (p) => aspectBucket(p, 'grass')], ['aquatic', byKind.aquatic, (p) => aspectBucket(p, 'aquatic')],
    ['horsetail', byKind.horsetail, horsetailBucket], ['ground', byKind.groundcover, groundcoverBucket]])
    if (list.length) { lotFor(plan, list); _ahPage(plan, 'layer|' + layer, () => {            // (which there are is the baked models' to say)
      buildArchetypes();
      const many = _archMany[layer]();
      for (const p of list) { const v = ((of(p) % many) + many) % many; _ahPage(plan, layer + '|' + v, () => layerArch(layer, v)); }
    }, null, true); }
  lotFor(plan, null);
}

// As if `plan`'s scene stood: what a month's colours and bare branches are read from (01d-season.js), and the Detail
// that it is made in (04-quality.js).
function _ahAs(plan, fn) {
  const was = [sceneSeason, sceneMonth, sceneNight, DETAIL.now], sc = plan.sc;
  sceneSeason = sc.season || null; sceneMonth = sc.month || 6; sceneNight = !!sc.is_night;
  DETAIL.now = plan.detail;
  HAND_ASKS.soon = plan.soon;
  try { return fn(); } finally {
    [sceneSeason, sceneMonth, sceneNight, DETAIL.now] = was;
    HAND_ASKS.soon = 0;
  }
}
// Until which build what is made for `sc` is wanted (15id-handgeo.js handAsked): one that is
// waited for until its own, the second in a new yard, whose ground is shown first (28h-quick.js
// yardFirst); of the rest the first since the last build is the likeliest.
let _ahSince = -1, _ahFar = 0;
function _ahSoon(sc, quiet) {
  if (!quiet) return HAND_ASKS.build + (_qkNewYard(sc) ? 2 : 1);
  if (_ahSince !== HAND_ASKS.build) { _ahSince = HAND_ASKS.build; _ahFar = 1; }
  return HAND_ASKS.build + 1 / ++_ahFar;
}
// {sc, detail, soon, geos, page, steps, left, all, moved, lots}: what `sc` needs, whether there or not. `quiet`: nobody waits for it.
// It is found out over some frames (`steps`: what is left of that), but at once where nothing stands that ought to move.
// `late`: it can stand without its pictures (28o-late.js), and `left` is of the rest; or it `stands` so, and they are what is
// wanted (`quiet`: how much, for one that is kept).
function aheadPlan(sc, quiet, late) {
  const stands = late === 'stands';
  const plan = { sc: sc, detail: DETAIL.wanted, quiet: !!quiet, soon: stands ? HAND_ASKS.build + (quiet || 1) : _ahSoon(sc, quiet), geos: [], page: [], seen: new Map(), steps: null, left: 0, all: 0,
                 moved: performance.now(), lots: late || (!quiet && (_qkNewYard(sc) || _qkStandsBare())) ? [] : null, of: [], late: !!late, stands: stands, lag: false, later: 0 };
  plan.steps = _ahNeeds(plan);
  if (!quiet) { _ahQueue = []; lateStops(); }                           // (a scene that is asked for goes before any that is not)
  if (!designGroup || _qkNewYard(sc)) _ahFind(plan, Infinity);
  return plan;
}
// Some more of what `plan` needs is found out, for about `ms`, and the threads are told.
function _ahFind(plan, ms) {
  const t0 = performance.now(), had = plan.geos.length;
  try {
    while (plan.steps) if (_ahAs(plan, () => plan.steps.next()).done) plan.steps = null; else if (performance.now() - t0 > ms) break;
  } catch (e) { plan.steps = null; _ahSay(e, 'a scene'); }
  plan.moved = t0;
  // (What a month to come can stand without is not begun before every one of them stands: 28o-late.js keptLate.)
  const jobs = plan.geos.slice(had).filter((j) => { j.quiet = plan.quiet; return j.ask && !(j.later && plan.quiet && !plan.stands) && !j.has(); });
  if (jobs.length) { _ahQueue = _ahQueue.concat(jobs); _ahSort(plan); }
}
// The ground first, which is asked for twice; and the heaviest plants before the rest, so that no thread is left with
// one at the end. Or, in a yard that is opened, what shows most of it for the least work (28n-waves.js).
function _ahSort(plan) {
  if (plan.lots && !plan.steps) lotsInOrder(plan);
  _ahQueue.sort((a, b) => a.quiet - b.quiet || !!a.later - !!b.later || (a.lot || 0) - (b.lot || 0) || b.first - a.first);
}
// One that could not be asked until now: for a scene that is waited for, before all others; or for one of its pictures, in its turn.
function _ahNow(job) {
  if (job.has() || _ahOut.has(job.key) || !_ahThreads || !_ahThreads.length) return;      // (with no threads the page does it: aheadStep)
  _ahQueue = _ahQueue.filter((j) => j !== job);
  job.lot = lotAt(job);
  const at = job.later ? _ahQueue.findIndex((j) => (j.quiet || false) > (job.quiet || false) || (j.quiet === job.quiet && j.later && (j.lot || 0) >= job.lot)) : job.quiet ? -1 : 0;
  _ahQueue.splice(at < 0 ? _ahQueue.length : at, 0, job);
  _ahSend();
}
const _ahSaid = new Set();
function _ahSay(e, what) {
  const line = String((e && e.stack) || e).slice(0, 300);
  if (_ahSaid.has(line) || _ahSaid.size > 20) return;
  _ahSaid.add(line);
  console.warn('[scene3d] ' + what + ' could not be made ahead: ' + line);
}

// ── the photographs, no faster than the graphics card takes them ────────────
const _ahFences = [];                    // {sync, at, n}: what it was handed, when, and how many
let _ahRoom = 1;                         // how many this frame may hand over
let _ahTook = 0, _ahEach = 0;            // ms it took over the last of them, and over each of those
function _ahPhotoRoom() {
  const gl = renderer.getContext(), before = _ahFences.length;
  while (_ahFences.length && gl.getSyncParameter(_ahFences[0].sync, gl.SYNC_STATUS) === gl.SIGNALED) {
    const f = _ahFences.shift();
    gl.deleteSync(f.sync); _ahTook = performance.now() - f.at; _ahEach = _ahTook / f.n;
  }
  if (before && !_ahFences.length) _ahRoom = Math.min(pageUnseen() ? QUICK.unseen : AHEAD.photos, _ahRoom * 2);
  else if (_ahFences.length > 1) _ahRoom = 1;
  return _ahFences.length > 1 ? 0 : _ahRoom;
}
function aheadBehind() { return _ahFences.length > 1; }      // it has not caught up
// How slow it is: ms over the last pictures, or over those it has if that is longer already.
function aheadTakes() { return _ahFences.length ? Math.max(_ahTook, performance.now() - _ahFences[0].at) : _ahTook; }
function _ahPhotographed(n) {
  const gl = renderer.getContext(), sync = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0);
  gl.flush();
  if (sync) _ahFences.push({ sync: sync, at: performance.now(), n: n });
}

// Do some of what `plan` needs, for about `ms`, and at least one thing. True
// when nothing is left. `models`: whether the baked bodies have come (09-models.js),
// without which a body made now would be the wrong one.
function aheadStep(plan, ms, models) {
  const t0 = performance.now(), alone = !_ahStart(), finding = plan.steps;
  if (finding) _ahFind(plan, plan.late ? ms : ms / 2);
  let did = finding ? 1 : 0, room = _ahPhotoRoom();
  if (_ahFences.length && t0 - _ahFences[0].at < AHEAD.card) plan.moved = t0;
  const left = [0, 0], waits = (j) => j.later && !plan.stands && ++later;                   // of the threads', and of the page's own; and what comes after
  const late = () => did && performance.now() - t0 > ms;
  let later = 0;
  const make = (j) => {
    did++;
    plan.of = j.lots || []; plan.lag = !!j.later;                       // (what it asks for on the way is for the same plants)
    try { _ahAs(plan, j.make); } catch (e) { _ahSay(e, j.key); }
    plan.of = []; plan.lag = false;
    j.done = true;
  };
  for (const j of plan.geos) {
    if (j.done) continue;
    if (j.has()) { j.done = true; plan.moved = t0; continue; }
    if (waits(j)) continue;
    if (j.ask && (alone || _ahWrong.has(j.key)) && !late()) { make(j); plan.moved = t0; } else left[0]++;
  }
  pageInOrder(plan);                                                    // (28n-waves.js)
  for (const j of plan.page) {                                          // (a body adds its look to the end)
    if (j.done || waits(j)) continue;
    if ((j.ready && !j.ready()) || (j.body && !models) || (room < 1 && (j.shoots || !plan.late)) || late()) { left[1]++; continue; }
    const taken = HAND_PHOTO.taken;
    make(j); plan.moved = t0;
    if (HAND_PHOTO.taken > taken) room -= HAND_PHOTO.taken - taken;
  }
  // (What is wanted less goes as they come, or the card holds twice what may be kept.)
  if (HAND_PHOTO.taken > _ahTaken) { _ahPhotographed(HAND_PHOTO.taken - _ahTaken); _ahTaken = HAND_PHOTO.taken; handTrims(plan.soon - HAND_ASKS.build); }
  _ahSend();
  askSoon();
  plan.left = left[0] + left[1] + (plan.steps ? 1 : 0); plan.later = later; plan.all = Math.max(plan.all, plan.geos.length + plan.page.length);
  wavePace(plan, t0, left);                                             // (28n-waves.js)
  return !plan.left;
}
let _ahTaken = 0;

// ── looking ahead ───────────────────────────────────────────────────────────
let _ahToCome = [];                      // scenes the sliders could ask for next, the likeliest first
let _ahPlan = null;
const _ahEye = new Float64Array(16);
let _ahMoved = 0;                        // when the view last did
let _ahIdle = false;                     // and that it has not for a while
function aheadStill(now) {
  const e = camera.matrixWorld.elements;
  let same = true;
  for (let i = 0; i < 16; i++) if (Math.abs(e[i] - _ahEye[i]) > 1e-5) { same = false; _ahEye[i] = e[i]; }
  if (!same) _ahMoved = now;
  return now - _ahMoved > AHEAD.still;
}
// Whether what is looked ahead at will be kept as it stands (28k-kept.js), and so need not have its pictures yet (28o-late.js).
function _ahKeeps() { return LATE.on && !playRuns() && !!KEPT.mb && !!lastSceneObj && lastSceneObj.of != null; }
// From the loop when no scene is waited for (28h-quick.js).
function aheadLook(now) {
  const still = _ahIdle = aheadStill(now);
  // (_stNow: a month is being put together though nobody waits for it, this plan's or one that a slider went by: 28k-kept.js.)
  if (!_ahPlan && !_stNow) {
    const sc = _ahToCome.shift();
    if (!sc) { if (still && keptLate()) return true; if (!_ltKept) _ahRest(now); else _ltKept.plan.moved = now; _ahSend(); return false; }
    if (keptLooked(sc)) { _ahReady(); return false; }
    _ahPlan = aheadPlan(sc, true, _ahKeeps());
  }
  // Somebody is looking about: the threads go on, and the page keeps its frames to itself. (It waits, and is not stuck.)
  if (!still) { if (_ahPlan) _ahPlan.moved = now; _ahSend(); return false; }
  if (_stNow) {
    const its = _ahPlan && _ahPlan.sc === _stNow.sc;
    if (keptStep(now)) { if (its) _ahReady(); else handTrims(); }
    return true;
  }
  const plan = _ahPlan, done = aheadStep(plan, AHEAD.quiet, window.permaModelsReady());
  const full = !plan.late && !handRoomAhead(plan.soon - HAND_ASKS.build, 1);      // it alone, with what is wanted more, is all that may be kept
  if (!done && !full && now - plan.moved <= AHEAD.stuck) return true;
  if (!done || full || !keptBegin(plan)) _ahReady();                     // (or it is put together too, where it can be kept)
  return true;
}
// The one foreseen is ready, or as much of it as there is room for. The app's window is told so, and what there is
// room for: 2, whatever is next; 1, only what has the pictures of the month that stands, another year of it; 0, nothing.
// Any more would push out what is nearer. (Where months are kept there need be no room for their pictures: those are
// taken after, the nearest month's first, as far as there is any. 28o-late.js keptLate.)
function _ahReady() {
  _ahPlan = null;
  _ahQueue = _ahQueue.filter((j) => !j.quiet);
  handTrims();
  const want = 1 / ((_ahSince === HAND_ASKS.build ? _ahFar : 1) + 1);     // the next one's (_ahSoon)
  const room = _ahKeeps() ? (keptRoom(want) ? 2 : 0) : handRoomAhead(want, 0.8) ? 2 : KEPT.mb && keptRoom(want) ? 1 : 0;
  if (room < 2) _ahToCome = room ? _ahToCome.filter((sc) => lastSceneObj && sc.month === lastSceneObj.month) : [];
  if (typeof _bridge !== 'undefined' && _bridge && _bridge.sceneForeseen) _bridge.sceneForeseen(room);
}
function aheadForget() { _ahToCome = []; _ahPlan = _ltKept = null; _ahQueue = _ahQueue.filter((j) => !j.quiet); namedForget(); }
// The app's window, once its sliders have rested (src/scene3d_ahead_flow.py): a scene that is not
// shown, the nearest first, and the next when it is told that this one is ready and there is room.
window.permaForesee = function (sc) {
  if (sc && sc.fetch) namedForeseen(sc);                                 // (where it lies: 28j-named.js)
  else if (sc && sc.bounds && _ahToCome.length < 40) _ahToCome.push(sc);
};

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
  hurry: 24, quiet: 7,      // ms of a frame for what only the page can do: for a scene that is waited for, and looking ahead
  first: 60,                // and for the first scene of all, with nothing on the screen to keep moving
  photos: 8,                // pictures handed to the graphics card in a frame, at most, once it has shown it can
  stuck: 10000,             // ms without anything made before a scene is built with what there is
  still: 900,               // ms the view has not moved, before the page itself looks ahead
};

// Megabytes that may be kept for scenes that do not stand, by the machine's
// memory (some browsers say 8 gigabytes for 8 and for more): the made plants'
// sheets, their geometry, the branch ends, and the pictures of shrubs'
// parts. The sheets are the graphics card's memory alone (15ic-photograph.js):
// until V4.86 each was in the page's as well, with all that was ever made, and a
// full garden's page held 2.3 gigabytes. A month of twenty kinds is 130 of sheets, and one of a
// park's shrubs 16 of parts.
function aheadMayKeep(gb) {
  return gb >= 16 ? { sheets: 640, geometry: 320, sprigs: 192, parts: 96 }
    : gb >= 8 ? { sheets: 480, geometry: 320, sprigs: 144, parts: 72 }
    : gb >= 4 ? { sheets: 160, geometry: 192, sprigs: 96, parts: 40 }
      : { sheets: 96, geometry: 96, sprigs: 72, parts: 16 };
}
if (typeof HAND_CARD !== 'undefined') {
  const may = aheadMayKeep(typeof navigator !== 'undefined' && navigator.deviceMemory || 4);
  HAND_CARD.keep = may.sheets; HAND_KEEP.mb = may.geometry; SPRIG.keep = may.sprigs; WOODY_PARTS.sheets = may.parts;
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
function _ahNext(th, may) {
  const like = (want) => _ahQueue.findIndex((j) => may(j) && want(_ahKind(j.ask)));
  let at = like((k) => k === 'ground');
  if (at < 0) at = like((k) => th.did.has(k));
  if (at < 0) at = like((k) => !_ahThreads.some((t) => t.did.has(k)));
  return at < 0 ? _ahQueue.findIndex(may) : at;
}
function _ahSend() {
  if (!_ahThreads) return;
  _ahThreads.forEach((th, i) => {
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
function _ahThread(plan, job) {
  if (!plan.seen.has(job.key)) { job.soon = plan.soon; plan.seen.set(job.key, job); plan.geos.push(job); }
  return plan.seen.get(job.key);
}
function _ahGeo(plan, model, of, stage, v, lod, H, W, shape) {
  const key = handGeoKey(model, stage, v, lod, H, W);
  if (handGeoHas(key)) handAsked(_HAND_GEO.get(key));                    // (it is wanted, so it stays)
  return _ahThread(plan, { key: key, first: lod, ask: Object.assign({ what: 'plant', stage: stage, v: v, lod: lod, H: H, W: W, shape: !!shape }, of),
                           has: () => handGeoHas(key), take: (out) => handGeoTake(key, out), make: () => handGeometry(model, stage, v, lod, H, W) });
}
function _ahBark(plan, name) {
  return _ahThread(plan, { key: 'bark|' + name, first: 3, ask: { what: 'bark', name: name }, has: () => barkHas(name),
                    take: (out) => barkSheet(name, out), make: () => barkSheet(name) });
}
// Whether a thread's job is there, or is the page's own to do on the way.
function _ahMade(job) { return job.done || job.has() || !_ahThreads || !_ahThreads.length || _ahWrong.has(job.key); }
function _ahPage(plan, key, make, ready, body) {
  if (plan.seen.has(key)) return;
  plan.seen.set(key, null);
  plan.page.push({ key: key, make: make, ready: ready || null, body: !!body, done: false });
}
// A plant near enough to the eye to be drawn whole (15j-byhand.js stepHandModels) is wanted whole at once.
function _ahNear(plants, sc) {
  const reach = 1.3 * HAND_NEAR.reach[Math.max(0, Math.min(2, QUALITY))], e = camera.position;
  return reach > 0 && !_qkNewYard(sc) && plants.some((p) => {          // (in a new yard nobody stands anywhere yet: aheadNear)
    const dy = terrainHeightAt(p.x, p.y, sc.terrain || null) - e.y;
    return Math.hypot(p.x - e.x, dy, -p.y - e.z) < reach;
  });
}
// Those of `plan` near the eye, which stands somewhere now that did not when it was made (28h-quick.js yardFirst).
function aheadNear(plan) {
  _ahAs(plan, () => {
    const sc = plan.sc, all = sc.plants || [];
    for (const b of handBuckets(plantsByKind(all.filter(standing)).byHand, sc.month || 6, all, sc.terrain || null).values())
      if (_ahNear(b.plants, sc)) _ahNow(_ahGeo(plan, b.model, { model: b.model.key }, b.stage, b.v, 2, b.mh, b.mw));
  });
}
function _ahNeeds(plan) {
  const sc = plan.sc, month = sc.month || 6, all = sc.plants || [], terrain = sc.terrain || null;
  const { byKind, byHand } = plantsByKind(all.filter(standing));
  if (typeof aheadGround === 'function') aheadGround(plan);
  // (Each thing's program is asked for when it is first made: soonDrawn, 28ga-links.js.)
  const worn = (c) => { if (c) soonDrawn(c.geo, c.mat); };
  for (const b of handBuckets(byHand, month, all, terrain, true).values()) {
    const of = { model: b.model.key };
    for (const part of HAND_PARTS) soonDrawn(lnPiece(part), handMaterial(part, b.surf, false, b.model));
    _ahGeo(plan, b.model, of, b.stage, b.v, 1, b.mh, b.mw);
    if (HAND_CARD.on && !b.model.afloat) {
      const col = handSheetColour(b, month), key = handCardKey(b, col);
      if (!_HAND_CARDS.has(key)) {
        const geo = _ahGeo(plan, b.model, of, b.stage, handCardVariant(b), 2, b.mh, b.mw, true);
        _ahPage(plan, 'sheet|' + key, () => worn(handCardsFor(b, col)), () => _ahMade(geo) && cameraReady('plant'));
      } else handAsked(_HAND_CARDS.get(key));
    }
    if (_ahNear(b.plants, sc)) _ahGeo(plan, b.model, of, b.stage, b.v, 2, b.mh, b.mw);
  }
  const parts = (p) => {
    for (const ask of woodyPictures(p, month)) {
      const key = partPictureKey(...ask), [model, part, stage, v, , , kind] = ask;
      if (_WP_SHEETS.has(key)) { handAsked(_WP_SHEETS.get(key)); continue; }
      const geo = _ahGeo(plan, _wpKit(model, part, kind), { model: model.key, part: part.name, kind: kind }, stage, v, 2, part.len, part.wid);
      _ahPage(plan, 'part|' + key, () => worn(partPicture(...ask)), () => _ahMade(geo) && cameraReady('plant'));
    }
  };
  const wood = (buckets, archOf, tree) => {
    const grown = aheadBodies(plan, buckets, tree);                    // by a thread (28gc-aheadwoody.js)
    for (const k in buckets) {
      const b = buckets[k], job = grown.get(k), spec = b.own && woodSpec(b.items[0], b.bark);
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
  wood(treeBuckets(byKind.tree, month), treeArchOf, true);
  wood(shrubBuckets(byKind.shrub, month), shrubArchOf, false);
  for (const p of byKind.vine) { parts(p); aheadTwiner(plan, p, month); }
  // The general bodies of the rest.
  for (const [buckets, archOf] of [[herbBuckets(byKind.herb), herbArchOf], [tuftBuckets(byKind.tuft), tuftArchOf]])
    for (const k in buckets) _ahPage(plan, 'low|' + k, () => archOf(buckets[k]), null, true);
  for (const [layer, list, of] of [['grass', byKind.grass, (p) => aspectBucket(p, 'grass')], ['aquatic', byKind.aquatic, (p) => aspectBucket(p, 'aquatic')],
    ['horsetail', byKind.horsetail, horsetailBucket], ['ground', byKind.groundcover, groundcoverBucket]])
    if (list.length) _ahPage(plan, 'layer|' + layer, () => {            // (which there are is the baked models' to say)
      buildArchetypes();
      const many = _archMany[layer]();
      for (const p of list) { const v = ((of(p) % many) + many) % many; _ahPage(plan, layer + '|' + v, () => layerArch(layer, v)); }
    }, null, true);
}

// As if `plan`'s scene stood: what a month's colours and bare branches are read from (01d-season.js).
function _ahAs(plan, fn) {
  const was = [sceneSeason, sceneMonth, sceneNight], sc = plan.sc;
  sceneSeason = sc.season || null; sceneMonth = sc.month || 6; sceneNight = !!sc.is_night;
  HAND_ASKS.soon = plan.soon;
  try { return fn(); } finally {
    [sceneSeason, sceneMonth, sceneNight] = was;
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
// {sc, soon, geos, page, left, all, moved}: what `sc` needs, whether there or not. `quiet`: nobody waits for it.
function aheadPlan(sc, quiet) {
  const plan = { sc: sc, quiet: !!quiet, soon: _ahSoon(sc, quiet), geos: [], page: [], seen: new Map(), left: 0, all: 0, moved: performance.now() };
  try { _ahAs(plan, () => _ahNeeds(plan)); } catch (e) { _ahSay(e, 'a scene'); }
  // The ground first, which is asked for twice; and the heaviest plants before the rest,
  // so that no thread is left with one at the end.
  const jobs = plan.geos.filter((j) => { j.quiet = !!quiet; return j.ask && !j.has(); });
  jobs.sort((a, b) => b.first - a.first);
  _ahQueue = quiet ? _ahQueue.concat(jobs) : jobs;                      // (a scene that is asked for goes before any that is not)
  return plan;
}
// One that could not be asked until now: for a scene that is waited for, before all others.
function _ahNow(job) {
  if (job.has() || _ahOut.has(job.key) || !_ahThreads || !_ahThreads.length) return;      // (with no threads the page does it: aheadStep)
  _ahQueue = _ahQueue.filter((j) => j !== job);
  if (job.quiet) _ahQueue.push(job); else _ahQueue.unshift(job);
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
const _ahFences = [];                    // {sync, at}: what it was handed, and when
let _ahRoom = 1;                         // how many this frame may hand over
let _ahTook = 0;                         // ms it took over the last of them
function _ahPhotoRoom() {
  const gl = renderer.getContext(), before = _ahFences.length;
  while (_ahFences.length && gl.getSyncParameter(_ahFences[0].sync, gl.SYNC_STATUS) === gl.SIGNALED) {
    const f = _ahFences.shift();
    gl.deleteSync(f.sync); _ahTook = performance.now() - f.at;
  }
  if (before && !_ahFences.length) _ahRoom = Math.min(AHEAD.photos, _ahRoom * 2);
  else if (_ahFences.length > 1) _ahRoom = 1;
  return _ahFences.length > 1 ? 0 : _ahRoom;
}
function aheadBehind() { return _ahFences.length > 1; }      // it has not caught up
// How slow it is: ms over the last pictures, or over those it has if that is longer already.
function aheadTakes() { return _ahFences.length ? Math.max(_ahTook, performance.now() - _ahFences[0].at) : _ahTook; }
function _ahPhotographed() {
  const gl = renderer.getContext(), sync = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0);
  gl.flush();
  if (sync) _ahFences.push({ sync: sync, at: performance.now() });
}

// Do some of what `plan` needs, for about `ms`, and at least one thing. True
// when nothing is left. `models`: whether the baked bodies have come (09-models.js),
// without which a body made now would be the wrong one.
function aheadStep(plan, ms, models) {
  const t0 = performance.now(), alone = !_ahStart();
  let left = 0, did = 0, room = _ahPhotoRoom();
  const late = () => did && performance.now() - t0 > ms;
  const make = (j) => {
    did++;
    try { _ahAs(plan, j.make); } catch (e) { _ahSay(e, j.key); }
    j.done = true;
  };
  for (const j of plan.geos) {
    if (j.done) continue;
    if (j.has()) { j.done = true; plan.moved = t0; continue; }
    if (j.ask && (alone || _ahWrong.has(j.key)) && !late()) { make(j); plan.moved = t0; } else left++;
  }
  for (const j of plan.page) {                                          // (a body adds its look to the end)
    if (j.done) continue;
    if ((j.ready && !j.ready()) || (j.body && !models) || room < 1 || late()) { left++; continue; }
    const taken = HAND_PHOTO.taken;
    make(j); plan.moved = t0;
    if (HAND_PHOTO.taken > taken) room -= HAND_PHOTO.taken - taken;
  }
  if (HAND_PHOTO.taken > _ahTaken) { _ahTaken = HAND_PHOTO.taken; _ahPhotographed(); }
  _ahSend();
  askSoon();
  plan.left = left; plan.all = Math.max(plan.all, plan.geos.length + plan.page.length);
  return !left;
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
// From the loop when no scene is waited for (28h-quick.js).
function aheadLook(now) {
  const still = _ahIdle = aheadStill(now);
  if (!_ahPlan) {
    const sc = _ahToCome.shift();
    if (!sc) { _ahRest(now); return false; }
    _ahPlan = aheadPlan(sc, true);
  }
  // Somebody is looking about: the threads go on, and the page keeps its frames to itself. (It waits, and is not stuck.)
  if (!still) { _ahPlan.moved = now; _ahSend(); return false; }
  if (aheadStep(_ahPlan, AHEAD.quiet, window.permaModelsReady()) || now - _ahPlan.moved > AHEAD.stuck) {
    _ahPlan = null;
    handTrims();
    const room = handRoomAhead();
    if (!room) _ahToCome = [];                                          // any more would push out what is nearer
    if (typeof _bridge !== 'undefined' && _bridge && _bridge.sceneForeseen) _bridge.sceneForeseen(room);
  }
  return true;
}
function aheadForget() { _ahToCome = []; _ahPlan = null; _ahQueue = _ahQueue.filter((j) => !j.quiet); namedForget(); }
// The app's window, once its sliders have rested (src/scene3d_ahead_flow.py): a scene that is not
// shown, the nearest first, and the next when it is told that this one is ready and there is room.
window.permaForesee = function (sc) {
  if (sc && sc.fetch) namedForeseen(sc);                                 // (where it lies: 28j-named.js)
  else if (sc && sc.bounds && _ahToCome.length < 40) _ahToCome.push(sc);
};

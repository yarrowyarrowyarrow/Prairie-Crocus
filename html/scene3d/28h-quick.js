// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// ── A scene that changes without a wait (V4.86, F396) ───────────────────────
//
// The owner, 24 December 2026: *"Next focus on improving the speed at which 3d
// scene loads and also speed at which scene changes for the months time of day
// and years sliders. I do not want to drop quality"*.
//
// So nothing here draws anything differently. A scene is built by the same
// code, permaSetScene, whichever way it is asked for, and this chunk only
// decides what need not be done, and when the rest is:
//
//   * **compiled programs outlive their materials** (holdPrograms). three.js
//     deletes a program with the last material that uses it, and a new scene is
//     new materials: every push compiled up to thirty-three programs that had
//     been thrown away a moment before, which is the slowest thing a graphics
//     card is ever asked for;
//   * **an hour moves the light** (permaMoveLight, sunMoved). Where nothing of a
//     scene differs from the one that stands but its sun, or whether it is
//     night, the light is changed and nothing is rebuilt; between two hours of
//     a day the sun goes along (stepLight);
//   * **the newest scene wins** (permaOfferScene, which the app's window calls):
//     one offered after another takes its place, so a slider dragged through six
//     months builds the last;
//   * **it is made ready first** (28g-ahead.js): the month that stands goes on
//     moving until all that the new one is made of is there; then the new one is
//     put together beside it, a little to a frame, and takes its place whole
//     (V4.88, 28i-stands.js). One that is being put together is shown, though a
//     newer was offered meanwhile, or a slider that is dragged would show none;
//   * **one that was kept is there** (V4.88, 28k-kept.js): the month a slider
//     left, and those either side of this one, stand in the next frame;
//   * **a yard stands before its plants** (yardFirst). A window just opened has
//     no month to go on showing, and what grows in a yard takes most of the time:
//     its ground, its house and its fences are shown as soon as they are made, then
//     its plants as they are (V4.93, 28n-waves.js), and the last of them come as a
//     month does, with nothing standing still for them;
//   * **it is begun before it is asked for** (V4.88, permaUnseen): for somebody who
//     uses the 3D view, the app's window makes it while they are at the map
//     (src/scene3d_early_flow.py), and a click finds it there, or well on its way.
//
// permaSetScene itself still builds at once, for a test, a probe, a still and
// anything that reads the scene as soon as it has asked for it.
//
// This chunk is listed after every one that wraps permaSetScene: what it skips
// they must not hear of (a shower goes on when the hour changes).

const QUICK = {
  programs: 220,            // compiled programs kept at once, the longest unused going first
  models: 6000,             // ms a first scene waits for the baked models, so as not to be built twice
  hidden: 1500,             // ms an offered scene waits for a frame before it is built without one
  drawn: 400,               // ms between frames of the old scene while the graphics card is busy with the new and nobody moves,
  share: 4,                 // and so many times what the card takes over a picture, if that is longer,
  most: 2500,               // up to this: a view that does not stir for longer looks as if it had stopped;
  third: 3,                 // and so many times what that frame of the old scene takes itself, if it is a slow one,
  still: 1000,              // or more, if it is so many ms: wind in the leaves is a row of stills then;
  old: 120,                 // and no fewer than this on any card, while a month is waited for: every frame of what goes is one that what comes waits for,
  few: 12,                  // things still to be made, up to which a yard waits for its plants,
  long: 2500,               // unless it has been waited for this many ms: then the few are slow ones
  rested: 150,              // ms the sliders have stood on a month before it is planned while another is put together
  hand: 200,                // ms from a slider's last step in which nothing is begun that can wait: a hand that drags it is at the next by then
  glide: 220,               // ms the sun takes from one hour to the next
  unseen: 4,                // pictures handed to the graphics card in a step while nobody sees the page: it draws the map too
  slow: 500,                // ms from which a change is written to the debug log,
  lines: 60,                // so many times a run
};

// ── programs ────────────────────────────────────────────────────────────────
const _qkHeld = new Map();               // program -> when a material last used it
let _qkBeat = 0;
// Hold every program there is: one use of it is ours, so it is never the last.
// Called before anything is thrown away.
function holdPrograms() {
  const all = renderer.info.programs, now = ++_qkBeat;
  if (!all) return 0;
  for (const p of all) {
    if (!_qkHeld.has(p)) { p.usedTimes++; _qkHeld.set(p, now); }
    if (p.usedTimes > 1) _qkHeld.set(p, now);
  }
  if (_qkHeld.size > QUICK.programs) {
    const idle = [..._qkHeld].filter(([p]) => p.usedTimes <= 1).sort((a, b) => a[1] - b[1]);
    for (const [p] of idle.slice(0, _qkHeld.size - QUICK.programs)) {
      _qkHeld.delete(p);
      const i = all.indexOf(p);            // as three.js's own releaseProgram
      if (--p.usedTimes > 0 || i < 0) continue;
      all[i] = all[all.length - 1]; all.pop();
      p.destroy();
    }
  }
  return _qkHeld.size;
}

// ── what of a scene has changed ─────────────────────────────────────────────
// A scene but for its light, as text. `ease_growth` and `soft` ask for how a
// change is shown, and are no part of the scene: they are taken out, for a name
// that one scene has and the other has not comes at another place in the text.
function _qkBody(sc) {
  const { ease_growth, soft, ...body } = sc;
  return JSON.stringify(Object.assign(body, { sun: null, is_night: null }));
}
let _qkOf = null, _qkText = '';          // the scene last asked about, and its body
// Whether `sc` is the standing scene at another hour. (By night there is no sun.)
function sunMoved(was, sc) {
  if (!was || was === sc) return false;
  if (was.month !== sc.month || was.year !== sc.year || JSON.stringify(was.sun || null) === JSON.stringify(sc.sun || null)) return false;
  if (_qkOf !== was) { _qkOf = was; _qkText = _qkBody(was); }
  return _qkBody(sc) === _qkText;
}
// `sc` is the standing scene at another hour: its light, and nothing else. From
// one hour of the day to another the sun goes along, where it may be seen to.
let _qkGlide = null;                     // {from, to, at, now}: [azimuth, altitude], degrees
function _qkLight(sc, along) {
  const sunAt = (s) => [s.azimuth_deg, s.altitude_deg];
  const was = lastSceneObj, night = sceneNight;
  if (_qkOf === was) _qkOf = sc;         // (the same body: what it is told by stays)
  lastSceneObj = sc;
  if (along && !document.hidden && !_qkUnseen && !night && !sc.is_night && sc.sun && was && was.sun) {
    const from = _qkGlide ? _qkGlide.now : sunAt(was.sun);
    _qkGlide = { from: from, to: sunAt(sc.sun), at: performance.now(), now: from };
    stayLively(QUICK.glide + PACE.after);
    return;
  }
  _qkGlide = null;
  if (sc.is_night) setNight();
  else { setDay(); if (sc.sun) setSun(...sunAt(sc.sun)); }
  if (night !== sceneNight) lightBlooms();
  placeShadow(sc, true);
}
// From the loop, each frame. At the end it stands to the last bit where a scene
// built at that hour has it.
function stepLight(now) {
  const g = _qkGlide;
  if (!g) return;
  const k = Math.min(1, Math.max(0, (now - g.at) / QUICK.glide));
  const turn = ((g.to[0] - g.from[0] + 540) % 360) - 180;                // the short way round
  g.now = k < 1 ? [g.from[0] + turn * k, g.from[1] + (g.to[1] - g.from[1]) * k] : g.to;
  if (k >= 1) _qkGlide = null;
  setSun(g.now[0], g.now[1]);
  placeShadow(lastSceneObj, true);
}
function landLight() { if (_qkGlide) stepLight(Infinity); }

// ── a scene offered ─────────────────────────────────────────────────────────
let _qkOffer = null;                     // {sc, at, wild, plan}
let _qkComing = null;                    // one the page has been told of, whose text is on its way (28j-named.js): {sc: whose it is, at, light, wild}
let _qkMaking = null;                    // the one offered that is being put together (28i-stands.js): {…, stand}; `part`: some of its plants (28n-waves.js)
let _qkAfter = [];                       // what was asked for that wants the yard on its way, in order
const QK_WANT_THE_YARD = ['permaSetCameraPreset', 'permaShowView', 'permaLookAtPlant', 'permaResetView',
  'permaSetWalkMode', 'permaSetBeeMode', 'permaSetBeeTargets', 'permaSetBeeTour', 'permaSetCinematic',
  'permaShowCreature', 'permaRain', 'permaSetEditMode'];
// Of those, what has no need of its plants. (A walker is not put where one is to come: 08-modes.js.)
const QK_WANT_ITS_GROUND = ['permaSetCameraPreset', 'permaShowView', 'permaResetView', 'permaSetWalkMode'];
const _qkTimes = { what: '', ms: 0, build: 0, opened: 0, yard: 0, part: 0, ready: 0, lines: 0 };      // (part: its first plants; ready: before it was asked for)
let _qkWatch = null;                     // the change being timed: {what, at, build, sync}
let _qkUnseen = false;                   // nobody sees the page: what is made is made ready for a window that is not open
function pageUnseen() { return _qkUnseen; }
// Such a page is given no frames: Qt hands on none that nobody sees, and the browser makes no more until it has. So
// it takes its steps itself, for as long as there is something to make.
let _qkSteps = 0;
// And nothing holds its frames back, as the browser does those that are seen. So it draws one when it must, for the
// card to have what it will be seen by, and no other until that is there: a card that takes a second over a frame was
// once handed three hundred of them, and whoever opened the window then waited for them all.
let _qkOwn = null;                       // the fence behind the last one
function ownFrame() {
  const gl = renderer.getContext();
  if (_qkOwn && gl.getSyncParameter(_qkOwn, gl.SYNC_STATUS) !== gl.SIGNALED) return false;
  if (_qkOwn) gl.deleteSync(_qkOwn);
  _qkOwn = null;
  return true;
}
function takeSteps() {
  if (!_qkUnseen || _qkSteps) return;
  const on = () => {
    _qkSteps = _qkUnseen && (_qkComing || _qkOffer || _qkMaking || _qkWatch || _stGoing.length || lateDue() || wildlifeDue) ? setTimeout(on, 4) : 0;
    if (!_qkSteps || performance.now() - _rafAt <= 100) return;
    const n = _viewNo, gl = renderer.getContext();
    viewLoop(performance.now(), true);
    if (_viewNo > n) { _qkOwn = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0); gl.flush(); }
  };
  on();
}
let _qkBusyAt = -1e9;                    // when a frame last had more to do than to be drawn
// For the count of the frame rate (28-adapt.js): when a scene was last being made, or made ready. While one
// is, or its programs are waited for, that is now: a slow machine may be longer over a frame than the count is apart.
function quickBusyAt() { return _qkComing || _qkOffer || _qkMaking || _qkWatch || programsWanted() ? Infinity : _qkBusyAt; }
// The app's window works out what follows a picture once it is there (src/scene3d_settle_flow.py).
function _qkShown() {
  if (typeof _bridge !== 'undefined' && _bridge && _bridge.sceneShown) _bridge.sceneShown();
}

function _qkWhat(was, sc, detail) {
  if (!was || _qkStandsBare()) return 'opening';
  if (was.month !== sc.month) return 'month';
  if (was.year !== sc.year) return 'year';
  if (detail !== DETAIL.now) return 'detail';
  return !was.is_night !== !sc.is_night ? 'night' : 'yard';
}

// Whether what stands came by an offer, as in the app's window, and not at once, as a still's or a probe's does.
let _qkCame = false;
function quickOffered() { return _qkCame; }

// Whether the scene on its way is another yard than the one that stands (the
// window just opened, or another design was).
function _qkNewYard(sc) {
  const a = lastSceneObj && lastSceneObj.origin, b = sc.origin;
  return !lastSceneObj || JSON.stringify(a || null) !== JSON.stringify(b || null);
}
// The yard that stands without its plants yet (yardFirst), or without some of them, if one does.
let _qkBare = null;
function _qkStandsBare() { return !!_qkBare && _qkBare === lastSceneObj; }
// A view, a walk or a plant asked for before its yard stands waits for it.
// Wrapped at the first offer: the page has loaded by then, and the last
// chunk's hooks with it.
let _qkWrapped = false;
function _qkHooksWait() {
  if (_qkWrapped) return;
  _qkWrapped = true;
  for (const name of QK_WANT_THE_YARD) {
    const hook = window[name];
    if (typeof hook !== 'function') continue;
    window[name] = function () {
      const o = _qkAwaited();
      if (!o || !(_qkNewYard(o.sc) || (_qkStandsBare() && !QK_WANT_ITS_GROUND.includes(name)))) return hook.apply(this, arguments);
      _qkAfter.push([hook, Array.from(arguments), name]);
    };
  }
}
// What is waited for, where it is another yard than stands, or the plants of this one.
function _qkAwaited() { return _qkComing || _qkOffer || (_qkStandsBare() ? _qkMaking : null); }
// And what waited for it goes on, as far as what it wants is there.
function _qkHooksGo() {
  const o = _qkAwaited();
  if (o && _qkNewYard(o.sc)) return;
  for (const a of _qkAfter.splice(0)) if (!_qkStandsBare() || QK_WANT_ITS_GROUND.includes(a[2])) a[0].apply(window, a[1]); else _qkAfter.push(a);
}

// The yard of the scene on its way, without its plants, or without those that `waits` has: shown from where it is
// to be looked at. They are in its list as plants that are still to come (01-core.js standing), so that every builder
// leaves them out by the rule it has, and a vine finds what it climbs by its place in the list. What needs plants, the
// hooks above and the window's lists, waits for them all. (`of`: it is no month of the yard's, and never taken for one.
// `part`: with some of them, it is on the way to a scene, and what that one is waiting for is wanted as much as before.)
function _qkBareOf(sc, waits) {
  const plants = (sc.plants || []).map((p) => (standing(p) && (!waits || waits.has(p)) ? Object.assign({}, p, { gone: 'coming' }) : p));
  return Object.assign({}, sc, { of: null, part: !!waits, plants: plants, ease_growth: false });
}
function _qkBareSays(sc) { document.getElementById('hud').innerHTML = hudText(sc) + ' &nbsp;·&nbsp; drawing the plants…'; }
function yardFirst(o) {
  const t0 = performance.now(), sc = _qkBare = _qkBareOf(o.sc);
  waveNone();
  disposeWildlife();                     // (who lived in the last yard does not live in this one)
  window.permaSetScene(sc);
  _qkOffer = o; _qkCame = true;          // (still on its way)
  _qkBareSays(o.sc);
  wantPrograms();
  _qkHooksGo();
  aheadNear(o.plan);                     // from where the eye is now
  _qkTimeThis('yard', o, t0);
}

// Build what was offered, now: all that is left of it to be done.
function takeOffer() {
  if (_qkOffer) _qkHad(_qkOffer);
  const o = _qkOffer || _qkMaking;
  if (!o) return false;
  if (o === _qkMaking) standFinish(o.stand);
  _qkOffer = null;
  _qkTake(o);
  return true;
}
function _qkTake(o) {
  const what = o.part ? 'part' : _qkWhat(lastSceneObj, o.sc, o.stand && !o.stand.failed ? _stDetail(o.stand) : DETAIL.wanted), t0 = performance.now(), handed = o.stand && standHanded(o.stand);
  if (what === 'opening') o.sc.ease_growth = false;                      // (there is nothing for it to grow from)
  if (o.part) { _qkBare = o.sc; waveStands(o); }
  if (_qkNewYard(o.sc)) disposeWildlife();
  window.permaSetScene(o.sc);
  _qkCame = true;
  if (o.part) _qkBareSays((_qkOffer || o).sc);
  if (o.wild) window.permaSetWildlife(...o.wild);
  if (!_qkOffer) lateGoesOn(o.plan);                                     // (its pictures, where it stands without them: 28o-late.js)
  detailSays();                                                          // (one that is on its way after it: 28l-detail.js)
  if (!handed || o.stand.lit !== _kpLit()) wantPrograms();               // (or its programs are there, and are those of this light)
  _qkTimeThis(what, o, t0);
  _qkHooksGo();
}
// What is being put together is not wanted any more: another month may stand (`sc`), and it be wanted yet
// (28k-kept.js). Or it is wanted, `again`, of other things.
function _qkUnmake(again, sc) {
  const o = _qkMaking;
  if (!o) return;
  _qkMaking = null;
  if (again) standDrop(o.stand); else standLater(o.stand, sc);
  o.stand = o.plan = null;
  if (again && !_qkOffer) _qkOffer = o;
}
// The month of `o`, the one offered, was kept as it stood, or is being put together already though nobody waited
// for it: then it is the one that is being made, and there may be nothing left to do. (What was being made is not lost.)
// But what is played waits for its pictures first (28ea-play.js).
function _qkHad(o) {
  const st = keptOf(o.sc) || (_stNow && _stNow.quiet && !_stNow.failed && standIs(_stNow, o.sc) ? _stNow : null);
  if (!st || (playRuns() && lateLacks(st))) return;
  _qkUnmake(false, o.sc);
  o.stand = standFor(o.sc);
  _qkOffer = null; _qkMaking = o;
}

// Whether a new yard is shown before its plants, with `left` things of it to be made and `waited` ms gone by.
function yardComes(left, waited) { return left > QUICK.few || waited > QUICK.long; }
// ms between two frames of the old scene while nobody moves the view, on a card that takes `takes`
// over a picture and has fallen `behind` or not (0: all of them). A frame costs a slow one as much
// again: until this was asked it drew the old month ten times while it was wanted for the new.
// And one that is long over the frame itself, `took` ms, has two thirds of its time for the new, or more (V4.93:
// a yard with some of its plants took four seconds in software, and was drawn all the time that they were waited for).
function oldFrameEvery(takes, behind, took) {
  return Math.max(behind || takes > QUICK.drawn / 4 ? Math.min(QUICK.most, Math.max(QUICK.drawn, QUICK.share * takes)) : 0,
                  took > QUICK.drawn / 4 ? QUICK.third * took * Math.max(1, took / QUICK.still) : 0);
}
// How long the graphics card is over a frame of the old scene: the shorter of the last two, for one that is slow for a
// reason of its own says nothing of the next. What it was handed before that frame (`first`), the pictures of the plants
// that are to come above all, is no time of the frame's: a quick card that is behind with those is not a slow one. So it
// is asked every few ms, which the loop is not to be counted on for, and a frame is timed from when it cannot have been
// begun any sooner (`at`). Where a card is so slow that the page itself is held up and cannot ask, all of it counts.
const _qkOld = { no: -1, at: 0, first: null, sync: null, last: 0, took: 0 };
function _qkOldTook() { return _qkOld.sync && !_qkOld.first ? Math.max(_qkOld.took, performance.now() - _qkOld.at) : _qkOld.took; }
function _qkOldBegins() {
  const F = _qkOld, gl = renderer.getContext();
  if (F.first || F.sync) return;                                         // (it is over the last one yet)
  F.no = _viewNo; F.at = performance.now(); F.first = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0);
  gl.flush();                                                            // (sent off with the frame, a driver would say that it has both or neither)
  setTimeout(_qkOldLooks, 0);
}
function _qkOldLooks() {
  const F = _qkOld, gl = renderer.getContext(), now = performance.now();
  const has = (what) => {
    if (F[what] && gl.getSyncParameter(F[what], gl.SYNC_STATUS) !== gl.SIGNALED) return false;
    gl.deleteSync(F[what]); F[what] = null;
    return true;
  };
  if (F.no >= 0) {                                                       // the frame that was let through has been drawn, or it was not (its programs are on their way)
    if (_viewNo > F.no) F.sync = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0);
    else { gl.deleteSync(F.first); F.first = null; }
    F.no = -1;
    gl.flush();
  }
  if (!F.sync) return;                                                   // (or the card is gone)
  if (!has('first')) F.at = now;
  else if (has('sync')) { F.took = Math.min(F.last, now - F.at); F.last = now - F.at; return; }
  setTimeout(_qkOldLooks, 4);
}
// The same where a hand on a slider waits for the new one: every frame of the old is one that it is not worked on in, on any card (V4.95).
function _qkOldEvery(takes, behind) { return Math.max(QUICK.old, oldFrameEvery(takes, behind, _qkOldTook())); }
// Whether this frame need not be drawn, where nobody would miss it (`still`); if it is, it is the last one from now on.
// (A yard that has just been set down has not been seen yet, and is no old scene. And whoever has just pressed a key
// waits for what it does, and a window of another size is blank: 08-modes.js stayLively.)
function _qkOldWaits(now, still, every) {
  if (still && now > _livelyTill && !(_qkWatch && !_qkWatch.sync) && now - _qkDrawn < every) return true;
  _qkDrawn = now;
  _qkOldBegins();
  return false;
}

// From the loop, each frame, before the frame is drawn (08-modes.js, guarded).
// True where this one need not be drawn: the graphics card is behind with what
// the new scene is made of, and the view has not moved.
let _qkDrawn = 0, _qkCameras = false, _qkAsked = -1e9;                       // (and when a slider last asked for something)
function stepOffer(now) {
  if (_qkGone || typeof stepAnimals !== 'function') return false;         // there is nothing to make it with; or the chunks after this one are on their way
  const dragged = !_qkUnseen && now - _qkAsked < QUICK.hand;
  stepStands(dragged);
  stepMelt(now);                                                         // (28eb-melt.js)
  if (_qkOffer) _qkHad(_qkOffer);
  const o = _qkOffer, making = _qkMaking, gliding = !!_qkGlide;
  stepLight(now);
  // With a yard on its way, or in the app's own page, where one will be (chunks.js): once the sky has been drawn.
  if (!_qkCameras && renderer.info.render.frame && (o || window.SCENE3D_STARTED.length)) { _qkCameras = true; askCameras(); }
  if (o || making || _qkWatch) _qkBusyAt = now;
  if (_qkWatch) _qkTime(now);
  if ((o || making) && !dragged) animalsAhead(o || making, now);         // (28p-animals.js)
  if (making) {
    // The threads begin on the next, if a hand has rested there, while the page puts this one together.
    if (o && !o.plan && now - o.at > QUICK.rested) o.plan = aheadPlan(o.sc, false, lateFor(o.sc));
    else if (standStep(making.stand, now, aheadStill(now))) _qkTake(making);
    if (o && o.plan) {
      if (!making.part) { if (o.plan.steps) _ahFind(o.plan, 2); }
      // (The yard itself is waited for meanwhile; and with all of it there, some of it that is only begun is not shown any more.)
      else if (aheadStep(o.plan, AHEAD.quiet, true) && _qkMaking === making && making.stand.steps) _qkUnmake();
      o.plan.moved = now; _ahSend();
    }
    // (It is given to the graphics card a frame at a time, from when its programs are there: 28i-stands.js standWarm.)
    return _qkOldWaits(now, aheadStill(now) && !gliding && _qkMaking === making && !making.stand.met, _qkOldEvery(0, false));
  }
  const waits = _qkUnseen && _viewNo && !(_qkWatch && !_qkWatch.sync);  // nobody sees what stands, and it has been drawn since it does
  if (!o) {
    const rests = aheadStill(now);
    if (dragged) { _qkBusyAt = now; return false; }                      // (what stands is drawn, and the page is free for the next step)
    if (!_qkWatch) askFigures();
    if (!_qkWatch && stepAnimals(now)) { _qkBusyAt = now; return false; }      // (its new animals, once it has been seen: 28p-animals.js)
    // What the month that stands has no picture of yet, and then what is likely next.
    const late = stepLate(now, rests);
    if (late || aheadLook(now)) _qkBusyAt = now;
    return waits || (late && _qkOldWaits(now, rests && !gliding, oldFrameEvery(aheadTakes(), aheadBehind(), _qkOldTook())));
  }
  if (!o.plan) {
    o.plan = aheadPlan(o.sc, false, lateFor(o.sc));
    if (_qkNewYard(o.sc) && _qkCameras) askYard(o.sc);
  }
  // The models come a second or so after the page: a scene built before them is built again.
  const models = window.permaModelsReady() || now - o.at > QUICK.models, still = aheadStill(now);
  const nothing = _qkUnseen || !lastSceneObj || (_qkStandsBare() && !wavesStand() && still);           // on the screen that ought to move
  const old = () => waits || _qkOldWaits(now, still && !gliding, _qkOldEvery(aheadTakes(), aheadBehind()));
  if ((aheadStep(o.plan, nothing ? AHEAD.first : AHEAD.hurry, models) && models) || now - o.plan.moved > AHEAD.stuck) {
    if (_qkNewYard(o.sc) || (_qkStandsBare() && _qkUnseen)) { takeOffer(); return false; }
    _qkOffer = null; _qkMaking = o;
    o.stand = standFor(o.sc, 0, o.plan.late);
    return old();
  }
  const some = models && _qkStandsBare() && !_qkUnseen && waveComes(o, now);
  if (some) { _qkMaking = Object.assign(some, { at: o.at, begun: now, part: true, stand: standFor(some.sc) }); return old(); }
  if (models && yardComes(o.plan.left, now - o.at) && _qkNewYard(o.sc) && (o.sc.plants || []).length && aheadGroundMade(o.plan)) { yardFirst(o); return false; }
  return old();
}

// How long the last change took, from when it was asked for until the graphics
// card had drawn it.
function _qkTimeThis(what, o, t0) {
  if (_qkWatch && _qkWatch.sync) renderer.getContext().deleteSync(_qkWatch.sync);     // (one overtaken by this)
  _qkWatch = { what: what, at: o.at, begun: o.begun || t0, build: performance.now() - t0 + (o.stand ? o.stand.spent : 0), sync: null, from: _viewNo };
}
function _qkTime(now) {
  const w = _qkWatch, gl = renderer.getContext();
  if (!w.sync) {
    if (programsWanted() || (_qkUnseen && _viewNo === w.from)) return;                 // no frame of it has been drawn yet: its programs are on their way (28ga-links.js)
    w.sync = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0);                           // the one that drew it has been handed over
    gl.flush();
    _qkDrawn = now;
    if (w.sync) return;
  } else if (gl.getSyncParameter(w.sync, gl.SYNC_STATUS) !== gl.SIGNALED && performance.now() - w.at < 60000) return;
  if (w.sync) gl.deleteSync(w.sync);
  _qkWatch = null;
  if (!_qkComing && !_qkOffer && !_qkMaking) _qkShown();
  if (_qkStandsBare()) waveSeen(w.begun);
  Object.assign(_qkTimes, { what: w.what, ms: Math.round(performance.now() - w.at), build: Math.round(w.build) });
  if (w.what === 'opening') _qkTimes[_qkUnseen ? 'ready' : 'opened'] = _qkTimes.ms;
  if (w.what === 'yard' && !_qkUnseen) Object.assign(_qkTimes, { yard: _qkTimes.ms, part: 0 });
  if (w.what === 'part' && !_qkUnseen && !_qkTimes.part) _qkTimes.part = _qkTimes.ms;
  if ((w.what === 'opening' || w.what === 'yard' || w.what === 'part' || _qkTimes.ms >= QUICK.slow) && _qkTimes.lines < QUICK.lines) {
    _qkTimes.lines++;
    window._pinglog && window._pinglog('3d ' + w.what + (_qkUnseen ? ', unseen, ' : ' ') + _qkTimes.ms + ' ms, ' + _qkTimes.build + ' of it building');
  }
}

(function () {
  const setScene = window.permaSetScene, setWild = window.permaSetWildlife;
  if (typeof setScene !== 'function') return;
  window.permaSetScene = function (sc) {
    if (sc && sc.bounds && designGroup && DETAIL.now === DETAIL.wanted && sunMoved(lastSceneObj, sc)) { _qkLight(sc); return; }
    if (_qkMaking && _qkMaking.sc === sc) { standNext(_qkMaking.stand); _qkMaking = null; }      // it is there, or nearly
    else {
      if (sc !== lastSceneObj) { _qkOffer = null; namedStop(); }         // asked for later than what waits
      _qkUnmake(sc === lastSceneObj, sc);
    }
    if (sc === lastSceneObj) keptForget(); else keptAround(sc);          // the same again: another detail, or other bodies
    _qkCame = false;
    _qkGlide = null;                                                     // (it is built in its own light)
    aheadForget();                                                       // what was likely next is another now
    holdPrograms();
    return setScene.apply(this, arguments);
  };
  window.permaSetWildlife = function () {
    const o = _qkComing || _qkOffer || _qkMaking;
    if (o) { o.wild = Array.from(arguments); return; }                   // they live on the plants of the scene to come
    holdPrograms();
    return setWild.apply(this, arguments);
  };
  // The app's window: the scene as the sliders say now. It is on the screen as
  // soon as it can be, and never before one offered after it.
  window.permaOfferScene = function (sc) {
    if (!sc || !(sc.bounds || sc.fetch)) return;
    _qkAsked = performance.now();
    _qkHooksWait();
    if (sc.fetch) { namedComes(sc); return; }                            // where it lies, and not the thing itself
    namedStop();
    if (designGroup && DETAIL.now === DETAIL.wanted
        && ((sameMonth(lastSceneObj, sc) && !_qkStandsBare()) || sunMoved(lastSceneObj, sc))) {                  // it stands: the slider came back before another did
      _qkOffer = null; _qkUnmake(false, sc); aheadForget(); _qkLight(sc, true); _qkShown(); _qkHooksGo();
      return;
    }
    // Or it is on its way already: the slider came back to it, or the window was opened while it was being made ready.
    const coming = _qkMaking && standIs(_qkMaking.stand, sc) ? _qkMaking : _qkOffer && sameMonth(_qkOffer.sc, sc) ? _qkOffer : null;
    if (coming) {
      if (coming === _qkMaking) _qkOffer = null;
      for (const how of ['ease_growth', 'soft']) if (sc[how]) coming.sc[how] = sc[how];
      window.permaMoveLight({ sun: sc.sun, is_night: sc.is_night });
      return;
    }
    if (_qkNewYard(sc) || (_qkMaking && _qkMaking.part)) _qkUnmake();    // (some of the plants of one that is not wanted now)
    if (_qkStandsBare() && !wavesStand()) {                              // its sun moves at once, as any yard's does
      const bare = _qkBareOf(sc);
      if (sunMoved(_qkBare, bare)) { _qkBare = bare; _qkLight(bare, true); }
    }
    if (_qkOffer && _qkOffer.sc.ease_growth) sc.ease_growth = sc.ease_growth || _qkOffer.sc.ease_growth;      // it passes the years between by
    const o = _qkOffer = { sc: sc, at: performance.now(), wild: null };
    // A window that is covered draws no frames.
    setTimeout(() => { if ((_qkOffer === o || _qkMaking === o) && document.hidden && !_qkUnseen && !_qkGone) takeOffer(); }, QUICK.hidden);
    takeSteps();
  };
  // Nobody sees the page: its window has not been opened, or was closed (src/scene3d_early_flow.py). It goes on, and
  // leaves more of the machine to the map. And then it is opened: what is on its way is waited for from here on,
  // and where the yard stands already the next frame is all there is to wait for.
  window.permaUnseen = function (on) {
    if (_qkUnseen === !!on) return;
    _qkUnseen = !!on;
    if (on) { takeSteps(); return; }
    const now = performance.now(), waits = [_qkComing, _qkOffer, _qkMaking, _qkWatch].filter(Boolean);
    for (const o of waits) o.at = now;
    if (!waits.length && designGroup) _qkWatch = { what: 'opening', at: now, build: 0, sync: null };
  };
  // Another hour of what stands, and of what is on its way: `light` is its sun, and whether it is night
  // (src/scene_contract.py light_at). All of a slider's step but this is the same scene again.
  window.permaMoveLight = function (light) {
    const was = lastSceneObj;
    if (!light) return;
    if (_qkComing) Object.assign(_qkComing.light, light);
    for (const o of [_qkOffer, _qkMaking]) if (o) Object.assign(o.sc, light);
    if (!designGroup || !was || !was.bounds) return;
    const sc = Object.assign({}, was, light);
    if (_qkStandsBare()) _qkBare = sc;
    _qkLight(sc, true);
  };
  // The sun put somewhere is there.
  const putSun = window.permaSetSun;
  if (typeof putSun === 'function') {
    window.permaSetSun = function () { _qkGlide = null; return putSun.apply(this, arguments); };
  }
  // A picture is of what was asked for, whether or not it stands yet.
  const snap = window.permaSnapshot;
  if (typeof snap === 'function') {
    window.permaSnapshot = function () { takeOffer(); lateNow(); landLight(); animalsNow(); return snap.apply(this, arguments); };
  }
})();

// ── the graphics card taken away and given back ─────────────────────────────
// A driver restarted, a laptop woken: all that was on the card is gone. three.js
// makes its own again and sends up what the page has a copy of, and a plant's
// photographs have none (15ic-photograph.js). So they are forgotten, with the
// yard that wears them, and it is made again as it stood.
let _qkGone = false;                     // it has been taken away, and not given back yet
let _qkLost = 0;                         // and how often that was
function _qkForgetCard() {
  _agCards++;
  _qkHeld.clear(); _ahFences.length = 0; _qkWatch = _qkOwn = _qkOld.first = _qkOld.sync = null; _hdReader = null; _qkCameras = false;
  aheadForget();
  _qkUnmake(true); standsForget();
  if (_qkOffer) _qkOffer.plan = null;
  if (designGroup) { disposeDesignGroup(designGroup); scene.remove(designGroup); designGroup = null; plantsGroup = null; }
  for (const c of [..._HAND_CARDS.values(), ..._WP_SHEETS.values()]) { c.geo.dispose(); c.mat.dispose(); }
  for (const c of _SPRIG_LOOKS.values()) { c.depth.dispose(); for (const m of c.mats.values()) m.dispose(); }
  _HAND_CARDS.clear(); _WP_SHEETS.clear(); _SPRIG_LOOKS.clear(); handPhotoRest(); lateForget();
  _spCan = null;
  // A square of ground asked for while there was no card was left without its picture.
  if (Object.values(GROUND_SQUARES).includes(null)) {
    for (const k in GROUND_SQUARES) if (!GROUND_SQUARES[k]) delete GROUND_SQUARES[k];
    for (const k in SITE_MATS) { SITE_MATS[k].dispose(); delete SITE_MATS[k]; }
  }
}
function cardWentAway() {
  _qkGone = true;
  aheadBudget(++_qkLost);                // (it may have been asked to hold too much: 28g-ahead.js)
  _qkForgetCard();
}
function cardCameBack() {
  _qkForgetCard();                       // (what was made meanwhile was made on nothing)
  _qkGone = false;
  if (!_qkComing && !_qkOffer && lastSceneObj) window.permaOfferScene(lastSceneObj);
}
if (typeof renderer !== 'undefined' && renderer) {
  renderer.domElement.addEventListener('webglcontextlost', cardWentAway);
  renderer.domElement.addEventListener('webglcontextrestored', cardCameBack);
}

// For the frame-rate readout (26-perf.js) and a probe.
function quickNow() {
  return { change: _qkTimes.what, change_ms: _qkTimes.ms, build_ms: _qkTimes.build,
           opened_ms: _qkTimes.opened, yard_ms: _qkTimes.yard, part_ms: _qkTimes.part, ready_ms: _qkTimes.ready, waiting: !!(_qkComing || _qkOffer || _qkMaking), animals: wildlifeDue ? wildlifeDue.left.size + 1 : 0, programs: _qkHeld.size };
}
window.permaQuick = quickNow;
window.takeOffer = takeOffer;

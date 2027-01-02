// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// ── A scene that is fetched (V4.88, F397) ───────────────────────────────────
//
// The owner, 24 December 2026: *"the sliders are not smooth whatsoever"*. A month
// of the example park is four megabytes of text. It came as a script, which held
// the app's window while it was handed over and the page for a tenth of a second
// while it was read, so the slider's handle and the picture both stood still at
// every step before anything of the month had been made.
//
// Now the window says where a scene lies (src/scene3d_make_flow.py) and the page
// fetches it from the app's own server (src/web_assets.py), which holds up
// neither, and reads it a few ms at a time. It comes in lines (src/scene_text.py):
// the scene without its plants, and then the plants, forty to a line. The plants'
// cards, two megabytes more, come the same way after the picture.
//
//   * **it is the same scene**, to the letter (tests/test_named_scenes.py);
//   * **the newest wins**, as ever (28h-quick.js): one whose text is on its way is
//     let go when another is told of. The one that was read before it is made and
//     shown meanwhile;
//   * **what is said meanwhile is said of it**: the hour, its animals, and of
//     another yard the view as well;
//   * **what was read is kept**, as the window keeps what it made, so a slider
//     that goes back has it at once.

const NAMED = {
  read: 6, quiet: 3,        // ms of reading at a time, and then the page has its turn; and of one that nobody waits for
  kept: 24e6,               // letters of the scenes kept as they were read, five of a park's: one that has stood is kept as it stood, with its scene (28k-kept.js)
};
const _nmKept = new Map();               // address -> {sc, size}, the longest unasked for first
let _nmOf = null;                        // the state of the design they are of
let _nmStop = null, _nmQuiet = null;     // what ends the fetching of the one that is waited for, and of the one foreseen

// A scene as the slider wants it: what was read, at the hour it says. The plants are the same
// list each time, which is how the month is known again (28i-stands.js).
function _nmAt(sc, note, light) {
  const own = Object.assign({}, sc, light);
  own.of = note.of;
  return own;
}
function _nmLight(note) {
  const light = {};
  for (const k of ['sun', 'is_night', 'ease_growth', 'soft']) if (k in note) light[k] = note[k];
  return light;
}
// One that has been read, if it has; it is asked for, so it stays. (A month that is kept has its own: 28k-kept.js.)
function _nmHas(note) {
  if (note.of !== _nmOf) { _nmKept.clear(); _nmOf = note.of; }           // another state of the design: none of the last is asked for again
  const had = _nmKept.get(note.fetch);
  if (!had) return keptScene(note);
  _nmKept.delete(note.fetch); _nmKept.set(note.fetch, had);
  return had.sc;
}
function _nmKeep(note, sc, size) {
  if (note.of !== _nmOf) return;
  _nmKept.set(note.fetch, { sc: sc, size: size });
  let all = 0;
  for (const m of _nmKept.values()) all += m.size;
  for (const [key, m] of _nmKept) {
    if (all <= NAMED.kept || key === note.fetch) break;
    _nmKept.delete(key); all -= m.size;
  }
}

// What src/scene_text.py wrote, fetched from its `address` and read `ms` at a time: {is, size}; null where it was stopped.
async function _nmRead(address, stop, ms) {
  const answer = await fetch(address, { signal: stop.signal, cache: 'no-store' });
  if (!answer.ok) throw new Error('the answer was ' + answer.status);
  const from = answer.body.getReader(), say = new TextDecoder();
  let is = null, left = '', size = 0, spent = 0;
  const line = (text) => {
    const more = JSON.parse(text);
    if (!is) { is = more; return; }
    for (const k in more) if (Array.isArray(more[k])) for (const one of more[k]) is[k].push(one); else Object.assign(is[k], more[k]);
  };
  for (;;) {
    const { done, value } = await from.read();
    let t0 = performance.now(), at = 0;
    if (value) { size += value.length; left += say.decode(value, { stream: true }); }
    for (let end = left.indexOf('\n'); end >= 0; end = left.indexOf('\n', at)) {
      line(left.slice(at, end));
      at = end + 1;
      if (spent + performance.now() - t0 < ms || document.hidden) continue;
      await new Promise((go) => setTimeout(go));
      if (stop.signal.aborted) return null;
      spent = 0; t0 = performance.now();
    }
    left = left.slice(at);
    if (done) break;
    spent += performance.now() - t0;
  }
  if (left) line(left);
  return { is: is, size: size };
}
async function _nmFetch(note, stop, ms) {
  const got = await _nmRead(note.fetch, stop, ms);
  if (got) _nmKeep(note, got.is, got.size);
  return got && got.is;
}

// It is sent whole, and said.
function _nmMissed(what, e) {
  console.warn('[scene3d] ' + what + ' could not be fetched: ' + String((e && e.message) || e).slice(0, 200));
  if (typeof _bridge !== 'undefined' && _bridge && _bridge.sceneMissed) _bridge.sceneMissed();
}

// From permaOfferScene (28h-quick.js): the window tells of the scene the sliders ask for.
function namedComes(note) {
  if (_qkComing && _qkComing.from === note.fetch) { Object.assign(_qkComing.light, _nmLight(note)); return; }       // (its text is on its way)
  namedStop();
  const c = { sc: { origin: note.origin }, from: note.fetch, at: performance.now(), light: _nmLight(note), wild: null }, had = _nmHas(note);
  const here = (sc) => {
    _qkComing = _nmStop = null;
    const own = _nmAt(sc, note, c.light);
    window.permaOfferScene(own);
    if (_qkOffer && _qkOffer.sc === own) _qkOffer.at = c.at;             // it has been waited for since it was told of
    if (c.wild) window.permaSetWildlife(...c.wild);
  };
  if (had) { here(had); return; }
  const stop = _nmStop = new AbortController();
  _qkComing = c;
  // With nothing on the screen there is nothing to keep moving.
  _nmFetch(note, stop, designGroup ? NAMED.read : Infinity).then((sc) => { if (!stop.signal.aborted) here(sc); }).catch((e) => {
    if (stop.signal.aborted) return;
    namedStop();
    _nmMissed('a scene', e);
  });
}
// Something newer was asked for.
function namedStop() {
  if (_nmStop) _nmStop.abort();
  _qkComing = _nmStop = null;
}

// From permaForesee (28g-ahead.js): one a slider could ask for next.
function namedForeseen(note) {
  namedForget();
  const had = _nmHas(note), here = (sc) => window.permaForesee(_nmAt(sc, note, _nmLight(note)));
  if (had) { here(had); return; }
  const stop = _nmQuiet = new AbortController();
  _nmFetch(note, stop, NAMED.quiet).then((sc) => {
    if (stop.signal.aborted) return;
    _nmQuiet = null;
    here(sc);
  }).catch(() => { if (_nmQuiet === stop) _nmQuiet = null; });            // (it is asked for again if a slider goes there)
}
function namedForget() {
  if (_nmQuiet) _nmQuiet.abort();
  _nmQuiet = null;
}

// ── the plants' cards ───────────────────────────────────────────────────────
let _nmCards = null;                     // what ends the fetching of them
(function () {
  const setDossier = window.permaSetDossier;                             // 10-inspect.js
  if (typeof setDossier !== 'function') return;
  window.permaSetDossier = function (d) {
    if (_nmCards) _nmCards.abort();
    _nmCards = null;
    if (!d || !d.fetch) return setDossier.apply(this, arguments);
    const stop = _nmCards = new AbortController();
    _nmRead(d.fetch, stop, NAMED.quiet).then((got) => {
      if (stop.signal.aborted) return;
      _nmCards = null;
      setDossier(got.is);
    }).catch((e) => { if (!stop.signal.aborted) _nmMissed('the cards', e); });
  };
})();

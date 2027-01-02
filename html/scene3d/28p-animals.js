// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// ── A month's new animals, made between the frames (V5.38, F583) ────────────
//
// An animal like one that was made before is a copy of it (07d-figures.js). One that
// was not is two to five thousandths of a second of the page's time if it is an insect,
// and thirty to seventy if it is a bird, whose every feather is painted
// (21i-birdplumage.js). A month of a yard may bring four such birds, and its opening a
// dozen. All the animals of a month are set down in one moment, so the picture stood
// still for that: a quarter of a second at a step of the Season slider, and for more than
// half of one at the opening, where the plain birds before them took a fifth.
//
// So in the app's window they are made while the month they come with is on its way:
//
//   * a bird's painted feathers, which are half of it and plain sums, are the
//     threads' to do (28g-ahead.js);
//   * the rest of it is the page's, one bird to a frame, or as many insects as go into one;
//   * and the month's animals are set down with it, all together, as they always were.
//
// Where one is still to be made by then, or the month was there already, the animals that
// stand go on until it is. What is said of the new ones, in the lists and on the cards, is
// said at once (WILDLIFE): only their bodies wait. A picture that somebody is to have waits
// for nobody (animalsNow), and where a scene is set down at once, for a still or by a probe,
// its animals are too.

const ANIMALS = { ms: 5, long: 3000 };   // ms of a frame for those that are soon made; how long one that is waited for leaves its feathers to the threads

// The threads' job for a bird's feathers; null for an animal that has none to be painted.
function _anJob(c) {
  const look = c.kind === 'bird' && c.app && c.app.look;
  return look ? { key: 'coat|' + birdCoatName(look), ask: { what: 'coat', look: look }, has: () => birdCoatThere(look), take: (px) => birdPainted(look, px),
                  first: 0, lot: 0, soon: 0, quiet: false } : null;
}
// Whether `c` can be made here with no more ado. If its feathers are still to be painted they are asked for: `now`, before all
// else, or beside what the month itself is waiting for, which comes first. (A new month empties the queue, and they are
// asked for again.)
function _anReady(c, now) {
  const j = _anJob(c);
  if (!j || j.has() || _ahWrong.has(j.key)) return true;
  if (!_ahThreads || !_ahThreads.length) return now || !!_ahThreads;     // (the month wakes them if it wants them. For this alone it is not worth it)
  if (_ahOut.has(j.key)) return false;                                   // (it is being painted)
  const had = _ahQueue.find((q) => q.key === j.key);
  if (had && (had.now || !now)) return false;
  _ahQueue = _ahQueue.filter((q) => q !== had);
  j.now = now;
  if (now) _ahQueue.unshift(j); else _ahQueue.push(j);
  _ahSend();
  return false;
}
// A frame's worth of those that `d` has left: {left, at: since when, now: whether they are all that is waited for}. True where
// one was made.
function _anMake(d, now) {
  const t0 = performance.now();
  let did = false;
  for (const c of d.left) {
    if (did && performance.now() - t0 > ANIMALS.ms) return true;
    if (!critterMade(c)) {
      if (!_anReady(c, d.now) && !(d.now && now - d.at > ANIMALS.long)) continue;
      try { critterFigure(c); } catch (e) { /* it is left out, as it always was */ }
      did = true;
    }
    d.left.delete(c);
  }
  return did;
}

// From stepOffer (28h-quick.js): of the animals that come with the scene of `o`, which is on its way. In its light: one
// that is made for the night shines a little.
function animalsAhead(o, now) {
  if (!o.wild || !Array.isArray(o.wild[0])) return;
  if (!o.animals || o.animals.of !== o.wild[0]) o.animals = { of: o.wild[0], left: new Set(wildlifeSeen(o.wild[0])), at: now, now: false };
  if (!o.animals.left.size) return;
  const was = sceneNight;
  sceneNight = !!o.sc.is_night;
  try { _anMake(o.animals, now); } finally { sceneNight = was; }
}

// From 07-wildlife.js, which has the animals that are to stand. True where they come by and by.
function animalsWait() {
  wildlifeDue = null;
  if (!quickOffered()) return false;
  const left = new Set(WILDLIFE.filter((c) => !critterMade(c)));
  if (!left.size) return false;
  wildlifeDue = { left: left, at: performance.now(), now: true };
  for (const c of left) _anReady(c, true);
  takeSteps();                           // (where nobody sees the page it takes its steps itself)
  return true;
}
// From stepOffer, when no scene is waited for: a frame's worth of them. True where there was something to do.
function stepAnimals(now) {
  if (!wildlifeDue) return false;
  const did = _anMake(wildlifeDue, now);
  if (did || wildlifeDue.left.size) return did;
  animalsNow();                          // (in a frame of its own)
  return true;
}
// All of them, here and now: they are there, or a picture that somebody is to have wants them. And the threads of an open card,
// which was drawn again when they were told of (10-inspect.js cardFollows).
function animalsNow() {
  if (!wildlifeDue) return;
  wildlifeStands();
  if (selection) buildThreads();
}

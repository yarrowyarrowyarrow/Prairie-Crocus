// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// ── What the eye comes near, grown before it is there (V4.90, F398) ─────────
//
// A made plant is drawn whole within five metres of the eye (15j-byhand.js), and
// a shrub's flowers and fruit within a few (22k-woodyparts.js). One whole plant is
// tens of thousands of triangles, a hundredth of a second to a tenth to work out.
// Until V4.90 the page worked them out in the frame that wanted them, so a walk
// down a path stood still at each new kind along it, and the Fly door, which sets
// the eye among the flowers, held the picture for a quarter of a second in a
// garden and most of a second in the park.
//
// Now the threads do, as for a month on its way (28g-ahead.js):
//
//   * what is a little further off than that (`round`) is asked for, after
//     everything that somebody waits for: it is there when the eye is;
//   * what is wanted and is not there yet, because the eye jumped, is asked for
//     before everything else, and stays the picture that it was until it comes.
//
// It is the same plant from the same numbers (15id-handgeo.js handArrays), so
// nothing is drawn another way for it, only a moment later. Where there is no
// thread, or none could make it, the page makes it on the spot, as it always
// did; and so it does for a picture that somebody is to have (`still`).

const NEAR = { round: 1.6 };             // times as far as a thing is drawn whole from: where it is asked for

// The threads' jobs for a bucket's whole plants, in full and (a part of a shrub's) in the lighter build.
function _nrJobs(b) {
  if (b.jobs) return b.jobs;
  return (b.jobs = b.kit
    ? [2, 1].map((lod) => _ahGrow(b.kit, { model: b.model.key, part: b.part.name, kind: b.as }, b.stage, b.v, lod, b.part.len, b.part.wid))
    : [_ahGrow(b.model, { model: b.model.key }, b.stage, b.v, 2, b.mh, b.mw)]);
}
// Whether they are there to be drawn, or are the page's own to make. What is not is asked for: `now`, before all
// others, in the order that it is asked in; or else after them, one thread's work while somebody is walking about.
function _nrGrown(b, now) {
  let there = true, asked = false;
  for (const j of _nrJobs(b)) {
    if (j.has() || _ahWrong.has(j.key) || !_ahStart()) continue;
    there = false;
    const had = _ahQueue.find((q) => q.key === j.key);
    if (_ahOut.has(j.key) || (had && (had.now || !now))) continue;       // (it is on its way)
    _ahQueue = _ahQueue.filter((q) => q !== had);
    j.now = now; j.quiet = !now; j.soon = 0;
    const at = now ? _ahQueue.findIndex((q) => !q.now) : -1;
    _ahQueue.splice(at < 0 ? _ahQueue.length : at, 0, j);
    asked = true;
  }
  if (asked) _ahSend();
  return there;
}

// From 15j-byhand.js stepHandModels: whether the plants of a bucket can be drawn whole; and those of `items` that will be before long.
function nearGrown(b) { return _nrGrown(b, true); }
function nearRound(items, reach) {
  const e = camera.position, far = (NEAR.round * reach) ** 2, seen = new Set();
  for (const it of items) {
    if (seen.has(it.b)) continue;
    const x = it.x - e.x, y = it.y - e.y, z = it.z - e.z;
    if (x * x + y * y + z * z < far) { seen.add(it.b); _nrGrown(it.b, false); }
  }
}
// From 22k-woodyparts.js stepWoodyParts: of the parts it picked, those that can be drawn as themselves.
function nearPartsGrown(S, pick, reach) {
  const seen = new Map(), e = camera.position;
  const out = pick.filter((i) => { const b = S.items[i].b; if (!seen.has(b)) seen.set(b, _nrGrown(b, true)); return seen.get(b); });
  for (const pl of S.plants) {
    if (!(reach > 0) || Math.hypot(pl.x - e.x, pl.y - e.y, pl.z - e.z) - pl.r > NEAR.round * reach) continue;
    if (!pl.of) { pl.of = new Set(); for (let i = pl.from; i < pl.to; i++) pl.of.add(S.items[i].b); }
    for (const b of pl.of) if (!seen.has(b)) seen.set(b, _nrGrown(b, false));
  }
  return out;
}

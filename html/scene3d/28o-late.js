// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// ── The month first, its pictures after (V4.95, F404) ───────────────────────
//
// What a month or a year is waited for is photographs. August in the example park
// is 118 of them that July did not have, and behind each is a whole plant to be
// grown: three seconds on a quick machine, and as many hundred megabytes on the
// graphics card, so no more than a neighbour or two could be made ready ahead
// (28g-ahead.js). The rest of a month, its ground, its bodies, its rows of plants, is
// a third of a second. So the rest stands as soon as it is there, and its
// pictures are put on as they come, what shows most first (28n-waves.js), in
// the second or two after. What is drawn until then:
//
//   * a made plant: the light one it is made of anyhow, for its shadow
//     (15j-byhand.js), which is what was drawn from a distance until V4.54;
//   * a crown: another month's leaves of its own, in this month's colour, which is
//     the mesh's and not the picture's; in leaf for in leaf, bare for bare. Where there
//     are none it is its wood;
//   * a shrub's flowers and fruit: the same ones as they were taken beside other
//     leaves, or none.
//
// When all of them are there it is the picture it always was, to the last number.
//
// **Who may stand without them** is a month or a year of a yard that stands, put
// together beside it (28i-stands.js, `late`). An opening, another Detail, a still and
// whatever is built at once wait for everything, as they did.
//
// **A month that is kept may lose them** (28k-kept.js). What there is too much of is
// let go picture by picture, and until V4.95 the first that went took every month
// that was drawn with it along. Now it is taken off, and the month stays.
//
// Every picture that a month wears is in a list of its own, `_wears`: which it is, on
// what, and what is worn in its place. The three kinds are in `_LT_OF`: where they are
// kept, how one is taken, put on and taken off.

const LATE = {
  on: true,                 // (off: a month waits for its pictures, as it did until V4.95)
  apart: 150,               // ms between two goes at putting on what has come: where a crown is among it the shadows are drawn again
};

// {kind, key, c: what is worn now, on: whether that is its own picture, never: it cannot be taken, and what its kind goes by}
let _wears = [];                         // of the month that stands, or is being built (28i-stands.js _ST_OWN)
function lateBegins() { _wears = []; }   // from plantsSteps (04-quality.js)

// Whether what is being built just now may stand without its pictures.
function lateMay() { return LATE.on && !!(_stUnder && _stNow && _stNow.late); }
// Whether the scene on its way may: another month or year, or another state, of the yard that stands, in the Detail that it stands in.
function lateFor(sc) { return LATE.on && !playRuns() && !!designGroup && !_qkNewYard(sc) && !_qkStandsBare() && DETAIL.now === DETAIL.wanted; }

// ── the three kinds ─────────────────────────────────────────────────────────
// What is not there is drawn as nothing: it has no picture to be drawn with, and is not handed to the card (28i-stands.js _stMeshes).
let _ltNone = null, _ltBlank = null;
function _ltNothing() {
  if (_ltNone) return _ltNone;
  const g = _ltNone = new THREE.BufferGeometry();
  for (const [name, n] of [['position', 3], ['normal', 3], ['uv', 2]]) g.setAttribute(name, new THREE.BufferAttribute(new Float32Array(3 * n), n));
  g.setIndex([0, 0, 0]); g.computeBoundingSphere();
  return g;
}
function lateBlank() { return _ltBlank || (_ltBlank = new THREE.MeshBasicMaterial()); }
function _ltShown(mesh, there) { mesh.visible = there; mesh.userData.waits = !there; }

// The most of a kind to be worn meanwhile: of the same thing (`like`), and of those what `worth` says, or the last used.
function _ltLike(all, like, but, worth) {
  let best = null, most = -Infinity;
  for (const c of all.values()) {
    if (c.like !== like || (but && but.includes(c))) continue;
    const n = (worth ? worth(c) : 0) * 1e9 + c.used;
    if (n > most) { most = n; best = c; }
  }
  return best;
}
// The mesh keeps its own rows of plants, and has the shape of `geo` (15j-byhand.js _hdOwn).
function _ltShape(mesh, geo) {
  const g = mesh.geometry;
  for (const name of Object.keys(g.attributes)) if (!g.attributes[name].isInstancedBufferAttribute) g.deleteAttribute(name);
  g.setIndex(geo.index);
  for (const name in geo.attributes) g.setAttribute(name, geo.attributes[name]);
  if (!geo.boundingSphere) geo.computeBoundingSphere();
  g.boundingSphere = geo.boundingSphere.clone(); mesh.boundingSphere = null;
}
const _LT_OF = {
  // A made plant's, for a bucket of them (15j-byhand.js, 15ia-handcards.js).
  sheet: {
    all: () => _HAND_CARDS,
    take: (w) => handCardsFor(w.b, w.col),
    on: (w, c) => handCardOn(w.H, w.b, c),
    off: (w) => handCardOff(w.H, w.b),
    like: () => null,
  },
  // A crown's (22f-spraylook.js).
  look: {
    all: () => _SPRIG_LOOKS,
    take: (w) => woodySprigLook(w.mesh.geometry, w.b.items[0], w.month),
    on: (w, c) => { w.mesh.material = crownMaterial(w.b, c); wearCut(w.mesh, c); _ltShown(w.mesh, true); return w.mesh; },
    off: (w) => { w.mesh.material = lateBlank(); _ltShown(w.mesh, false); },
    like: (w, but) => _ltLike(_SPRIG_LOOKS, w.like, but, (c) => (!c.worn === !w.worn ? 1 : 0)),
  },
  // A shrub's flowers or fruit (22k-woodyparts.js).
  part: {
    all: () => _WP_SHEETS,
    take: (w) => partPicture(...w.ask),
    on: (w, c) => { Object.assign(c, { ask: w.ask, like: w.like }); _ltShape(w.mesh, c.geo); w.mesh.material = c.mat; _ltShown(w.mesh, true); return w.mesh; },
    off: (w) => { _ltShape(w.mesh, _ltNothing()); w.mesh.material = lateBlank(); _ltShown(w.mesh, false); },
    like: (w, but) => _ltLike(_WP_SHEETS, w.like, but),
  },
};

// ── what a month is built with ──────────────────────────────────────────────
// From handLayerSteps (15j-byhand.js), for the plants of `b`, which stand in their places: their picture, or its name.
function lateSheet(H, b, col) {
  if (!HAND_CARD.on) return;
  const w = { kind: 'sheet', key: handCardKey(b, col), H: H, b: b, col: col, c: null, on: false, never: false };
  const c = _HAND_CARDS.has(w.key) || !lateMay() ? handCardsFor(b, col) : null;
  if (c) _ltOn(w, c); else if (!lateMay()) return;                       // (none can be taken: they stay light)
  _wears.push(w);
}
// From crownLook (22f-spraylook.js): what the crown wears that is waiting for its own look, or null where that is there or is to
// be taken now. `late`: whose place it is in; `none`: there is nothing to wear.
function lateLook(geo, p, month) {
  const sp = geo.userData.sprig;
  if (!lateMay()) return null;
  const S = _spState(sp, p, month);
  if (_SPRIG_LOOKS.has(S.look)) return null;
  const like = _spLike(sp, S.state), worn = S.worn ? 1 : 0, c = _LT_OF.look.like({ like: like, worn: worn });
  const says = { late: S.look, like: like, worn: worn };
  return c ? Object.assign(Object.create(handAsked(c)), says) : Object.assign(says, { none: true, sprig: sp, state: S.state });
}
// From wearCut, once the crown's mesh stands: `b` is its bucket, and `cut` what it wears.
function lateCrown(mesh, cut, b, month) {
  _wears.push({ kind: 'look', key: cut.late || cut.key, mesh: mesh, b: b, month: month, like: cut.like, worn: cut.worn,
                c: cut.none ? null : cut.late ? Object.getPrototypeOf(cut) : cut, on: !cut.late, never: false });
  if (cut.none) _ltShown(mesh, false);
}
// From woodyPartsSteps (22k-woodyparts.js): partPicture's, or what is worn until it is there.
function latePart(...ask) {
  const key = partPictureKey(...ask), like = key.replace(ask[4].getHexString(), '');      // (the same part, in the same state, by other leaves)
  if (!lateMay() || _WP_SHEETS.has(key)) { const c = partPicture(...ask); return c && Object.assign(c, { ask: ask, like: like }); }
  const c = _LT_OF.part.like({ like: like }), says = { late: key, ask: ask, like: like };
  return c ? Object.assign(Object.create(handAsked(c)), says) : Object.assign(says, { none: true, geo: _ltNothing(), mat: lateBlank() });
}
function latePartStands(b) {
  const pic = b.pic;
  _wears.push({ kind: 'part', key: pic.late || pic.key, mesh: b.mesh, ask: pic.ask, like: pic.like,
                c: pic.none ? null : pic.late ? Object.getPrototypeOf(pic) : pic, on: !pic.late, never: false });
  if (pic.none) _ltShown(b.mesh, false);
}

// ── put on, and taken off ───────────────────────────────────────────────────
// `c` on what `w` says, in the month that is in place. The mesh that is drawn with it.
function _ltOn(w, c) {
  const was = w.c, mesh = _LT_OF[w.kind].on(w, handAsked(c));            // (what the month is drawn with stays: 15id-handgeo.js)
  w.c = c; w.on = true;
  mesh.updateMatrixWorld(true); mesh.matrixAutoUpdate = false;           // (01f-still.js standsStill)
  if (was && was !== c && !_wears.some((x) => x !== w && x.c === was)) HAND_ASKS.by.delete(was);
  return mesh;
}
// From keptWithout (28k-kept.js): those of `go` are let go. They are taken off the kept month `st`; false where it cannot be
// without one of them, a body or a light plant.
function lateWithout(st, go) {
  const by = _stBy(st), wears = _stWearsOf(st), off = go.filter((c) => by.has(c)).map((c) => [c, wears.filter((w) => w.c === c)]);
  if (off.some(([, on]) => !on.length)) return false;
  for (const [c, on] of off) {
    for (const w of on) {
      const of = _LT_OF[w.kind], like = of.like(w, go), was = w.kind === 'sheet' ? w.b.card : null;
      if (like) of.on(w, like); else of.off(w);
      w.c = like; w.on = false;
      if (like) by.add(like);
      if (was) _ltHanded(st, was, false);
    }
    by.delete(c);
  }
  if (off.length) st.wears = st.mb = null;
  return true;
}
// `mesh` is no more among what has been handed to the card of `st`; `again`: it is to be handed over once more.
function _ltHanded(st, mesh, again) {
  const i = st.meshes ? st.meshes.indexOf(mesh) : -1;
  if (i >= 0) {
    st.meshes.splice(i, 1);
    if (i < st.asked) st.asked--;
    if (i < st.warm) st.warm--;
  }
  if (again) st.meshes.push(mesh);
}

// ── of the month that stands ────────────────────────────────────────────────
let _ltPlan = null, _ltAt = -1e9;        // what is still to be made for it (28g-ahead.js aheadPlan), `group`: its; when some of it was last put on
function _ltDue(wears) { let n = 0; for (const w of wears) if (!w.on && !w.never) n++; return n; }
function lateDue() { return _ltDue(_wears); }
function lateStops() { _ltPlan = null; }                                 // (another scene is waited for, and the threads are told of that)
// From _qkTake (28h-quick.js): the scene of `plan` stands, and what it could stand without is next.
function lateGoesOn(plan) {
  if (!plan || !plan.late || !lateDue() || plan.sc !== lastSceneObj) return;
  Object.assign(plan, { stands: true, group: designGroup, soon: HAND_ASKS.build + 1, moved: performance.now() });      // (what is made on the way is wanted until the next)
  for (const j of plan.geos) if (!j.done) j.soon = plan.soon;
  _ltPlan = plan;
}
// From the loop, when no scene is waited for (28h-quick.js stepOffer). True while there is something to come.
function stepLate(now, still) {
  if (!designGroup || !lateDue()) { _ltPlan = null; return false; }
  if (!_ltPlan || _ltPlan.group !== designGroup) _ltPlan = Object.assign(aheadPlan(lastSceneObj, false, 'stands'), { group: designGroup });
  const plan = _ltPlan, done = aheadStep(plan, pageUnseen() ? AHEAD.first : still ? AHEAD.hurry : AHEAD.quiet, true) || now - plan.moved > AHEAD.stuck;
  if (!done && now - _ltAt < LATE.apart) return true;
  if (typeof growing === 'function' && growing()) return true;           // (05b-grow.js: they are on their way to where they stand)
  _ltAt = now;
  lateNow(done ? 1 : 0);
  return true;
}
// Puts on what is there, and takes as many more here and now (all of them, for a still).
function lateNow(take = Infinity) {
  if (take === Infinity && typeof finishGrowth === 'function' && lateDue()) finishGrowth();
  for (const w of _wears) if (!w.on && !w.never) _ltNext(w, take-- > 0);
}
// `w` as it is to be, if its picture is there, or can be taken now. The mesh, if so.
function _ltNext(w, now) {
  const of = _LT_OF[w.kind], c = of.all().get(w.key) || (now ? of.take(w) : null);
  if (c) return _ltOn(w, c);
  if (now) w.never = true;                                               // (a card that takes no pictures)
  return null;
}

// ── of those that are kept ──────────────────────────────────────────────────
let _ltKept = null;                      // {st, plan}: the one whose pictures are being made
// Whether `st` is to stand with a picture missing that is in no cache: what is played waits for those (28h-quick.js _qkHad).
function lateLacks(st) { return !!(st.late && st.steps) || _stWearsOf(st).some((w) => !w.on && !w.never && !_LT_OF[w.kind].all().has(w.key)); }
let _ltFull = -1;                        // the build since which there is no more room for them
// From aheadLook (28g-ahead.js), with no scene to be put together: the pictures of the month that is wanted most of those that lack
// some, while there is room; and then it is taken up again to be given them (28i-stands.js). True where there was something to do.
function keptLate() {
  if (_ltKept && !_kpAll.includes(_ltKept.st)) _ltKept = null;
  if (!_ltKept) {
    if (_ltFull === HAND_ASKS.build) return false;
    const lacks = _kpAll.filter((st) => standHanded(st) && _ltDue(_stWearsOf(st))), st = lacks.reduce((a, b) => (a && a.want >= b.want ? a : b), null);
    if (!st) return false;
    if (!handRoomAhead(st.want, 0.8)) { _ltFull = HAND_ASKS.build; return false; }
    _ltKept = { st: st, plan: aheadPlan(st.sc, st.want, 'stands') };
  }
  const { st, plan } = _ltKept, done = aheadStep(plan, AHEAD.quiet, true), full = !handRoomAhead(st.want, 1);
  if (!done && !full && performance.now() - plan.moved <= AHEAD.stuck) return true;
  if (full) _ltFull = HAND_ASKS.build;
  _ltKept = null;
  keptOut(st);
  st.steps = (function* () {
    for (const w of _wears) {
      if (w.on || w.never) continue;
      const mesh = _ltNext(w, !full);
      if (mesh) _ltHanded(st, mesh, true);
      yield;
    }
    st.dress = false;
  })();
  _stNow = Object.assign(st, { quiet: true, dress: true });
  return true;
}
// It is wanted while they are being put on, or another month is: it is as it is, and is given the rest when it stands. What it
// has been given goes to the graphics card with the frame it is seen in, unless it is more than a lot (28i-stands.js standWarm).
function lateLeaves(st) {
  if (!st || !st.dress) return false;
  st.steps = null; st.dress = false;
  if (st.asked < st.meshes.length) st.lit = '';                          // (their programs are to be asked for: 28h-quick.js _qkTake)
  if (st.meshes.length - st.warm <= STANDS.warm) st.asked = st.warm = st.meshes.length;
  return true;
}
function lateForget() { _wears = []; _ltPlan = _ltKept = null; _ltFull = -1; }      // (the graphics card is gone: 28h-quick.js)

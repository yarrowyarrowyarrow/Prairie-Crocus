// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// ── The parts of a month, in few megabytes (V4.95, F404) ────────────────────
//
// The shrubs and trees of the example park carry 75,000 flowers and fruit in
// August and 145,000 buds in January (22k-woodyparts.js). Each was an object of
// its own beside its row of numbers, and a month that is kept (28k-kept.js) was
// some forty megabytes of those: with twenty-two months and years within reach
// of the sliders, a gigabyte. Now:
//
//   * **the list is columns of numbers** (partList): where each stands, which
//     bucket it is drawn by and in which row, and whose it is. An object is made of
//     one only for the few that are looked at (partItem);
//   * **what two months have the same they share** (partsShared). A cherry's twigs
//     are where they were last month, so its rows are, number for number: nine
//     tenths of what a month weighed. The month that is being put together takes the
//     rows of one that is there, where they are the same to the last bit, and the
//     graphics card is not given them again.
//
// Whoever writes into the rows of the month that stands puts them back as they
// were before another takes its place: a year's growth (05b-grow.js finishGrowth)
// and what a walker brushes by (20c-brush.js brushRest).

// Columns: numbers to each, and of which kind. `of`: its bucket's place in `made`; `no`: its row there; `who`: its plant's in `hosts`.
const _PL_COLS = [['xyz', 3, Float32Array], ['of', 1, Uint16Array], ['no', 1, Uint32Array], ['who', 1, Uint16Array], ['rooted', 1, Uint8Array]];
function partList(more) {
  const S = Object.assign({ n: 0, room: 0, made: [], hosts: [], d2: null, true2: null }, more);
  for (const [name] of _PL_COLS) S[name] = null;
  return S;
}
function _plRoom(S, room) {
  for (const [name, size, kind] of _PL_COLS) {
    const was = S[name], a = new kind(room * size);
    if (was) a.set(room < S.room ? was.subarray(0, room * size) : was);
    S[name] = a;
  }
  S.room = room;
}
function partPut(S, b, i, who, x, y, z, rooted) {
  if (S.n === S.room) _plRoom(S, S.room ? S.room * 2 : 4096);
  const k = S.n++;
  S.xyz[3 * k] = x; S.xyz[3 * k + 1] = y; S.xyz[3 * k + 2] = z;
  S.of[k] = b.at; S.no[k] = i; S.who[k] = who; S.rooted[k] = rooted ? 1 : 0;
}
// Those from the `from`th on are not there after all.
function partsCut(S, from) {
  for (let k = from; k < S.n; k++) S.made[S.of[k]].n--;
  S.n = from;
}
// There are no more: each column is as long as it is.
function partsAll(S) { if (S.room !== S.n) _plRoom(S, S.n); }
function partOf(S, k) { return S.made[S.of[k]]; }
// {b, i, p, as, x, y, z, rooted}
function partItem(S, k) {
  const as = S.hosts[S.who[k]];
  return { b: partOf(S, k), i: S.no[k], p: as.p, as: as, x: S.xyz[3 * k], y: S.xyz[3 * k + 1], z: S.xyz[3 * k + 2], rooted: !!S.rooted[k] };
}
// For a probe: all of them.
function partItems(S) { return Array.from({ length: S ? S.n : 0 }, (_, k) => partItem(S, k)); }
// How far each is, for the step (22k-woodyparts.js): the month that stands is the only one that is asked.
let _plFar = [new Float32Array(0), new Float32Array(0)];
function partsFar(S) {
  if (S.d2 && S.d2.length === S.n && S.d2.buffer === _plFar[0].buffer) return;
  if (_plFar[0].length < S.n) _plFar = [new Float32Array(S.n), new Float32Array(S.n)];
  S.d2 = _plFar[0].subarray(0, S.n); S.true2 = _plFar[1].subarray(0, S.n);
}

// ── what is the same in two months is there once ────────────────────────────
// Every array that the parts of `S` are (null: it has none).
function partArrays(S) {
  const out = [];
  if (!S) return out;
  for (const [name] of _PL_COLS) if (S[name]) out.push(S[name]);
  for (const b of S.buckets) { out.push(b.root); for (const [get] of _PL_ROWS) { const a = get(b); if (a) out.push(a.array); } }
  return out;
}
function _plWords(a) { return a.byteLength % 4 ? new Uint8Array(a.buffer, a.byteOffset, a.byteLength) : new Uint32Array(a.buffer, a.byteOffset, a.byteLength / 4); }
function _plSame(a, b) {
  if (a === b) return true;
  if (!a || !b || a.length !== b.length || a.constructor !== b.constructor) return false;
  const x = _plWords(a), y = _plWords(b);
  for (let i = 0, n = x.length; i < n; i++) if (x[i] !== y[i]) return false;
  return true;
}
// What the parts of a bucket are drawn by, each to be had and to be put in its place.
const _PL_ROWS = [
  [(b) => b.mesh.instanceMatrix, (b, a) => { b.mesh.instanceMatrix = a; }],
  [(b) => b.mesh.instanceColor, (b, a) => { b.mesh.instanceColor = a; }],
  ...['aHost', 'aAt', 'aIn', 'aAlong', 'aFace'].map((name) => [(b) => b.mesh.geometry.attributes[name], (b, a) => { b.mesh.geometry.setAttribute(name, a); }]),
];
// The rows of the parts of `S`, taken from one of `others` where they are the same there. From 28i-stands.js, once a month's
// builders are done and before any of it is given to the graphics card.
function* partsShared(S, others) {
  others = others.filter((o) => o && o !== S);
  if (!S || !others.length) return;
  for (const [name] of _PL_COLS) { const o = others.find((x) => _plSame(x[name], S[name])); if (o) S[name] = o[name]; }
  yield;
  const by = others.map((o) => new Map(o.buckets.map((b) => [b.name, b])));
  for (const b of S.buckets) {
    const theirs = by.map((m) => m.get(b.name)).filter((o) => o && o.n === b.n);
    for (const [get, put] of _PL_ROWS) {
      const own = get(b), a = own && theirs.map(get).find((x) => x && _plSame(x.array, own.array));
      if (a) put(b, a);
    }
    const root = theirs.find((o) => _plSame(o.root, b.root)), all = (x, y) => x.length === y.length && x.every((v, i) => v === y[i]);
    if (root) b.root = root.root;
    const said = theirs.find((o) => all(o.ids, b.ids) && all(o.names, b.names));
    if (said) { b.names = b.mesh.userData.pick = said.names; b.ids = b.mesh.userData.pickId = said.ids; }
    yield;
  }
}

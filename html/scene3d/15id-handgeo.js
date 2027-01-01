// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// ── A made plant's geometry: built once, by whoever has the time (V4.86, F396) ──
//
// A kind of plant at a stage is one geometry (15j-byhand.js says why there are
// two of each, whole and light), worked out from its model in a hundredth of a
// second to a tenth, and a month of a garden wants a hundred of them. Until
// V4.86 they were all worked out inside the slider's move, with the window
// frozen. Now the working out is a function that gives plain numbers back
// (`handArrays`), which a background thread can run as well as the page can
// (../scene3d_thread.js, 28g-ahead.js), and they are the same numbers either way:
// tests/test_quick_scene.py has both do every model.
//
// What asks for a geometry has not changed. `handGeometry` gives the one that
// was made ahead, or makes it on the spot. So nothing here can change a picture:
// a thread that never answers costs the time it was to save.
//
// And they are let go. Every one ever asked for used to be kept, on the graphics
// card too: a year of a full garden looked through was half a gigabyte of each.

const HAND_KEEP = { mb: 192 };           // megabytes of geometry kept that the standing scene is not drawn with
const _HAND_GEO = new Map();             // key -> {leaf, pig, fuzz, tris, mb, used, soon, light, shape, own}

// ── who is asking ───────────────────────────────────────────────────────────
// `build` counts the scenes that have stood. What one asks for while it is built, and
// while it stands, is in `by`, and is not let go: each has a list of its own, and one
// put together beside another its own from the start (28i-stands.js). What is made for a
// scene to come (`soon`, 28g-ahead.js: the number of the build it is wanted until,
// and of a nearer scene the greater) is wanted until that build. Where there is too
// much, what no scene in sight wants goes first, the longest unused before the rest,
// and then what the farthest wants. The pictures and the branch ends are kept by the same rule.
const HAND_ASKS = { build: 0, soon: 0, turn: 0, by: new Set() };
function handAsked(c) {
  c.used = ++HAND_ASKS.turn;
  if (HAND_ASKS.soon) c.soon = Math.max(c.soon || 0, HAND_ASKS.soon); else HAND_ASKS.by.add(c);
  return c;
}
function handStands(c) { return HAND_ASKS.by.has(c) || (typeof standsWear === 'function' && standsWear(c)); }
function handSoon(c) { return Math.max(0, (c.soon || 0) - HAND_ASKS.build); }      // how near the scene that wants it is; 0, none in sight
const HAND_NIGH = 1e-6;                  // (how near two such numbers are the same)
// Which of `all` ({used, soon, mb}) go: none of the standing scene's, nor any that is wanted
// as much as `dear`, and of the rest the least wanted, until those left are under `keep` megabytes. `worth`: how much each is. Pure.
function handOldest(all, keep, dear = Infinity, worth = handSoon) {
  const left = all.filter((c) => !handStands(c));
  let mb = left.reduce((n, c) => n + c.mb, 0);
  if (mb <= keep) return [];                                            // (as it nearly always is: this is asked in every frame that made something)
  mb = 0;
  return left.sort((a, b) => worth(b) - worth(a) || b.used - a.used).filter((c) => (mb += c.mb) > keep && handSoon(c) < dear - HAND_NIGH);
}
// Those of `all` that go now; and with them any month that was kept as it stood and is drawn with one of them (28k-kept.js).
function handGoing(all, keep, dear, worth) {
  const go = handOldest(all, keep, dear, worth);
  if (go.length && typeof keptWithout === 'function') keptWithout(go);
  return go;
}

function handGeoKey(model, stage, v, lod, H, W) {
  return [model.key, stage, v, lod, H.toFixed(2), W.toFixed(2)].join('|');
}

// The normals three.js's computeVertexNormals gives, to the last bit, in a
// tenth of its time: it reads and writes each number through a call.
function _hdNormals(pos, idx) {
  const n = new Float32Array(pos.length);
  for (let i = 0; i < idx.length; i += 3) {
    const a = idx[i] * 3, b = idx[i + 1] * 3, c = idx[i + 2] * 3, x = pos[b], y = pos[b + 1], z = pos[b + 2];
    const px = pos[c] - x, py = pos[c + 1] - y, pz = pos[c + 2] - z, qx = pos[a] - x, qy = pos[a + 1] - y, qz = pos[a + 2] - z;
    const u = py * qz - pz * qy, v = pz * qx - px * qz, w = px * qy - py * qx;
    n[a] += u; n[a + 1] += v; n[a + 2] += w; n[b] += u; n[b + 1] += v; n[b + 2] += w; n[c] += u; n[c + 1] += v; n[c + 2] += w;
  }
  for (let i = 0; i < n.length; i += 3) {
    const x = n[i], y = n[i + 1], z = n[i + 2], k = 1 / (Math.sqrt(x * x + y * y + z * z) || 1);
    n[i] = x * k; n[i + 1] = y * k; n[i + 2] = z * k;
  }
  return n;
}

// ── room to write in ────────────────────────────────────────────────────────
// A plain list that grows is copied each time to a larger place, which the
// machine has to clear first, and that was most of what it cost to write a plant
// down. So a pen's lists are written in rooms that are kept from plant to plant:
// numbers in a row, with a `length` of their own that says how far they are
// written, or would have been. A plant too big for them is written again in
// larger ones, and those are kept. (Whoever asks for a pen without saying gets
// plain lists, as ever: 15j-byhand.js handPen.)
const HAND_ROOM = 1 << 17;               // numbers to a list at first, a megabyte: most plants fit
class HandRoom extends Float64Array { length = 0; }
Object.assign(HandRoom.prototype, {
  push: function () {
    let n = this.length;
    for (let i = 0; i < arguments.length; i++) this[n++] = arguments[i];
    return (this.length = n);
  },
  slice: function (from, to) {           // as a list's, a plain one
    const n = this.length, at = (i, none) => (i == null ? none : i < 0 ? Math.max(0, n + i) : Math.min(n, i)), out = [];
    for (let i = at(from, 0), end = at(to, n); i < end; i++) out.push(this[i]);
    return out;
  },
  map: function (fn) {                   // where it stands: nobody wants what it was
    for (let i = 0; i < this.length; i++) this[i] = fn(this[i], i);
    return this;
  },
});
const _HD_ROOMS = [];                    // one for each list of a pen's, once they were wanted
let _hdRoomsOut = false;                 // somebody is writing in them
function _hdRoom(i) {
  const r = _HD_ROOMS[i] || (_HD_ROOMS[i] = new HandRoom(HAND_ROOM));
  r.length = 0;
  return r;
}
// Did what was just written fit? Where it did not there is room now, by what it came to.
function _hdRoomsHeld() {
  let held = true;
  _HD_ROOMS.forEach((r, i) => { if (r.length > r.byteLength / 8) { held = false; _HD_ROOMS[i] = new HandRoom(2 ** Math.ceil(Math.log2(r.length))); } });
  return held;
}

function _hdFloats(list, n) {
  const out = new Float32Array(n);
  for (let i = 0; i < n; i++) out[i] = list[i];
  return out;
}
// One body of a pen's as the numbers the graphics card is sent: {attrs: [[name,
// numbers, how many each]], index}. `k`: the model's units, metres to heights.
// `deep`: how deep in the plant each vertex is (15ib-handdepth.js), a leaf's in
// its colour's brightness.
function _hdArrays(part, k, deep) {
  const n = part.pos.length, P = part.pos, I = part.idx, m = I.length;
  if (!n) return null;
  const pos = new Float32Array(n), attrs = [['position', pos, 3]];
  for (let i = 0; i < n; i++) pos[i] = P[i] * k;
  const col = _hdFloats(part.col, part.col.length);
  if (deep && part.w === 3) for (let v = 0, i = 0; i < col.length; v++, i += 3) { const d = 1 - deep[v]; col[i] *= d; col[i + 1] *= d; col[i + 2] *= d; }
  else if (deep) attrs.push(['aDeep', deep, 1]);
  attrs.push(['color', col, part.w]);
  if (part.uv) attrs.push(['uv', _hdFloats(part.uv, part.uv.length), 2]);
  if (part.back) attrs.push(['aBack', _hdFloats(part.back, part.back.length), 3]);
  const idx = n / 3 > 65535 ? new Uint32Array(m) : new Uint16Array(m);
  for (let i = 0; i < m; i++) idx[i] = I[i];
  attrs.push(['normal', _hdNormals(pos, idx), 3]);
  return { attrs: attrs, index: idx };
}

// A model as those numbers: {leaf, pig, fuzz, tris}. Pure.
function handArrays(model, stage, v, lod, H, W) {
  if (!_hdRoomsOut) {
    _hdRoomsOut = true;
    try {
      for (let go = 0; go < 2; go++) {
        let i = 0;
        const made = _hdWritten(handPen(lod, () => _hdRoom(i++)), model, stage, v, lod, H, W);
        if (_hdRoomsHeld()) return made;
      }
    } finally { _hdRoomsOut = false; }
  }
  return _hdWritten(handPen(lod), model, stage, v, lod, H, W);
}
function _hdWritten(B, model, stage, v, lod, H, W) {
  const out = { tris: 0 };
  model.build(B, { stage: stage, v: v, H: H, W: W,
                   rnd: mulberry32(1013 + v * 7919 + model.key.length * 131) });
  // What floats is a film on open water, and its fronds are coloured by how deep each lies: no depth, nor its neighbours'.
  const deep = lod >= 2 && !model.afloat && typeof handDepth === 'function' ? handDepth(HAND_PARTS.map((n, i) => ({ pos: B[n].pos, idx: B[n].idx, k: [1, 0.7, 0.3][i] }))) : [];
  HAND_PARTS.forEach((n, i) => { out[n] = _hdArrays(B[n], 1 / H, deep[i]); out.tris += B[n].idx.length / 3; });
  return out;
}

// Geometries of them.
function _hdMade(arrays) {
  const g = { tris: arrays.tris, mb: 0, used: 0, light: false, shape: arrays.shape || null };
  for (const part of HAND_PARTS) {
    const a = arrays[part];
    g[part] = null;
    if (!a) continue;
    const geo = g[part] = new THREE.BufferGeometry();
    for (const [name, list, size] of a.attrs) { geo.setAttribute(name, new THREE.BufferAttribute(list, size)); g.mb += list.byteLength / 1e6; }
    geo.setIndex(new THREE.BufferAttribute(a.index, 1));
    g.mb += a.index.byteLength / 1e6;
  }
  return g;
}

// (`lent`: built for one use and not kept, whoever asks throws it away. One a thread
// has built is in _HAND_LENT, as its numbers, for whoever asks next: by its very length,
// for a part is cut to its shoot, and two of a juniper's cuts are 16 mm and 21.)
const _HAND_LENT = new Map();
const handLentKey = (model, stage, v, lod, H, W) => handGeoKey(model, stage, v, lod, H, W) + '|' + H;
function handGeometry(model, stage, v, lod, H, W, lent) {
  const key = handGeoKey(model, stage, v, lod, H, W);
  let g = lent ? null : _HAND_GEO.get(key);
  if (!g) {
    g = _hdMade(lent && _HAND_LENT.get(handLentKey(model, stage, v, lod, H, W)) || handArrays(model, stage, v, lod, H, W));
    if (!lent) _HAND_GEO.set(key, g);
  }
  g.light = lod < 2;
  return handAsked(g);
}
function handLend(key, arrays) {
  for (const old of _HAND_LENT.keys()) { if (_HAND_LENT.size < 160) break; _HAND_LENT.delete(old); }
  _HAND_LENT.set(key, arrays);
}
// Is it there, and here is one made elsewhere (28g-ahead.js). One that is there stays: something may be drawn with it.
function handGeoHas(key) { return _HAND_GEO.has(key); }
// The one there is, or null: for whoever wants a look at it and does not make it wait to be let go (21g-seats.js).
function handGeoPeek(key) { return _HAND_GEO.get(key) || null; }
function handGeoTake(key, arrays, light) {
  if (_HAND_GEO.has(key)) return;
  _HAND_GEO.set(key, handAsked(Object.assign(_hdMade(arrays), { light: !!light })));
}
// A whole plant has been photographed: the graphics card's copy goes, unless a
// plant near the eye is drawn with it (`own`). It is sent again if one comes near.
function handGeoSeen(g) {
  if (g && !g.own) for (const part of HAND_PARTS) if (g[part]) g[part].dispose();
}

// A light plant is a thirtieth of a whole one, and is what a month stands on (28o-late.js): the whole ones, which it can
// stand without, go first.
const _hdGeoWorth = (g) => { const n = handSoon(g); return n && g.light ? 1e3 + n : n; };
function handGeoTrim(dear) {
  const go = new Set(handGoing([..._HAND_GEO.values()], HAND_KEEP.mb, dear, _hdGeoWorth));
  if (go.size) for (const [key, g] of [..._HAND_GEO]) {
    if (!go.has(g)) continue;
    for (const o of [g, g.own]) for (const part of HAND_PARTS) if (o && o[part]) o[part].dispose();
    _HAND_GEO.delete(key);
  }
}
// Everything kept for a scene that does not stand, down to what each may keep. `dear`: but what is wanted so much stays.
function handTrims(dear) {
  handGeoTrim(dear);
  if (typeof handCardsTrim === 'function') handCardsTrim(dear);
  if (typeof woodySpraysTrim === 'function') woodySpraysTrim(dear);
  if (typeof woodyPicturesTrim === 'function') woodyPicturesTrim(dear);
}
// Whether what is wanted so much, or more, leaves room for as much again: it fills less than `share` of what may be kept.
function handRoomAhead(dear, share) {
  const mb = (all) => all.reduce((n, c) => n + (handStands(c) || handSoon(c) < dear - HAND_NIGH ? 0 : c.mb), 0);
  return [[_HAND_CARDS, HAND_CARD.keep], [_SPRIG_LOOKS, SPRIG.keep], [_WP_SHEETS, WOODY_PARTS.sheets]].every(([kept, most]) => mb([...kept.values()]) < share * most);
}
// What a scene's rebuild must not free (15j-byhand.js handShared).
function handGeoShared() {
  const geos = [];
  for (const g of _HAND_GEO.values()) for (const part of HAND_PARTS) for (const o of [g, g.own]) if (o && o[part]) geos.push(o[part]);
  return geos;
}

if (typeof window !== 'undefined') window.handGeometry = handGeometry;
if (typeof module !== 'undefined') module.exports = { handArrays, handGeometry, handOldest, handAsked, HAND_ASKS, HAND_KEEP };

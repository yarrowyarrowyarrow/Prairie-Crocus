// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// ── Where an insect sits (V5.30, F568) ──────────────────────────────────────
//
// Until V5.30 an insect stopped in the air, over the middle of its plant at nine tenths of
// its height: beside the flower, or inside a leaf. Now it sits on the plant that is drawn.
//
//   * **A seat is a point of the plant's own shape** (seatsIn): the top of a flower, found
//     from its petals' points, or of a leaf, or of the highest stem. Nobody wrote down where
//     the flowers of two hundred plants are, and a model that is changed takes its seats along.
//   * **It is read again in every frame** (seatNow) from the plant's own row of numbers, so an
//     insect goes where its flower goes: in the wind (swayNow, the shader's own sum), when
//     somebody brushes by, while a year grows.
//   * **A shape is gone over when somebody wants to sit on it**, a couple to a frame, and its
//     seats are kept under the shape's name.
//
// A plant is drawn light from a distance and whole from near by, and the two do not hold
// their flowers in the same place: a seat is on the one that is drawn, and `stands` says
// whether it still is (21h-goings.js, which says what an insect does with a seat).
//
// Python says which plant an animal is at, and for what (src/scene_wildlife.py). On which
// of its flowers is chance, always the same chance, and no record of anybody's.

const SEATS = {
  most: 18, points: 6000,                // seats kept of a shape, and how many of its points are gone over
  flower: 0.012, leaf: 0.02,             // m: so much of it is one place
  apart: 0.028, leaves: 0.045,           // m between two of them, on flowers and on leaves
  low: 0.25, high: 2.2,                  // m over the ground: where on a shrub or a tree, if there is a choice
  near: 1.5, round: 0.6,                 // m from its stop: the plant that is meant, and others of the kind beside it
  clear: 0.11,                           // m between two insects
  faces: 1.2, side: 0.25,                // for one that is looked at: what it is worth that a seat faces the eye, and is so far (m) on its side of the plant
  asked: 48, crown: 10,                  // of a crown's flowers: so many are looked at, and so many gone over
  frame: 2, kept: 500,                   // shapes gone over in one frame, and kept
};

// A number from 0 to 1, always the same for the same three: nothing that an insect does is left to the frame it is done in.
function seatChance(a, b, c) { return mulberry32((a * 7919 + b * 104729 + (c || 0) * 1299709 + 17) >>> 0)(); }

// ── the seats of a shape ────────────────────────────────────────────────────
// How much of a flower a coloured point is: a petal lets light through (`a`) and is not green; a stem does neither.
function petalOf(r, g, b, a) {
  const hi = Math.max(r, g, b), green = Math.max(0, Math.min(1, (g - Math.max(r, b)) * 5));
  return a * hi * (1 - green);
}
// The points of a plant's bodies ([{pos, nor, col, w}], `w` numbers to a colour) as [x, y, z, its way out (3), how much it counts].
function seatPoints(bodies, want) {
  const rows = [], n = bodies.reduce((s, p) => s + p.pos.length / 3, 0), step = Math.max(1, Math.ceil(n / SEATS.points));
  for (const p of bodies) for (let i = 0; i * 3 < p.pos.length; i += step) {
    const c = p.col, k = p.w * i, v = want !== 'flower' ? 1 : p.w === 4 ? petalOf(c[k], c[k + 1], c[k + 2], c[k + 3]) : 0;
    rows.push([p.pos[3 * i], p.pos[3 * i + 1], p.pos[3 * i + 2], p.nor[3 * i], p.nor[3 * i + 1], p.nor[3 * i + 2], v]);
  }
  return rows;
}
// The same of a plant without a model of its own: the middles of its faces, for a card of leaves is clear at its corners.
// `top`: nothing above that.
function seatFaces(geo, top) {
  const P = geo.attributes.position.array, N = geo.attributes.normal.array, I = geo.index && geo.index.array;
  const n = (I ? I.length : P.length / 3) / 3, step = Math.max(1, Math.ceil(n / SEATS.points)), rows = [], low = [];
  for (let f = 0; f < n; f += step) {
    const q = [0, 0, 0, 0, 0, 0, 1];
    for (let j = 0; j < 3; j++) { const v = 3 * (I ? I[3 * f + j] : 3 * f + j); for (let a = 0; a < 3; a++) { q[a] += P[v + a] / 3; q[3 + a] += N[v + a] / 3; } }
    rows.push(q); if (q[1] <= top) low.push(q);
  }
  return low.length > 40 ? low : rows;
}
// The ways somebody on a flower may have his back: up, round about, and between the two. Turned by `turn` for each
// seat, or all who sit on a spike would sit on one side of it.
function _seatWays(turn) {
  const out = [[0, 1, 0]];
  for (let k = 0; k < 12; k++) { const a = 2 * Math.PI * (k / 8 + turn), y = k < 8 ? 0.2 : 0.7, r = Math.sqrt(1 - y * y); out.push([r * Math.cos(a), y, r * Math.sin(a)]); }
  return out;
}
// The seats among such points: [[x, y, z, its way up (3), how good it is], …], the best first, in the shape's own units, of
// which one is `m` metres. They are where the petals are thickest, and the higher the better.
function seatsIn(P, m, want) {
  if (!P.length) return [];
  const c = (want === 'flower' ? SEATS.flower : SEATS.leaf) / m, cells = new Map(), at = (v) => Math.floor(v / c);
  const key = (x, y, z) => (x + 2048) * 16777216 + (y + 2048) * 4096 + z + 2048;
  let lo = Infinity, hi = -Infinity;
  for (const p of P) {
    const X = at(p[0]), Y = at(p[1]), Z = at(p[2]), k = key(X, Y, Z);
    let q = cells.get(k);
    if (!q) cells.set(k, q = { X: X, Y: Y, Z: Z, w: 0, of: [] });
    q.w += p[6]; q.of.push(p); lo = Math.min(lo, p[1]); hi = Math.max(hi, p[1]);
  }
  const round = (X, Y, Z, fn) => { for (let x = -1; x <= 1; x++) for (let y = -1; y <= 1; y++) for (let z = -1; z <= 1; z++) { const o = cells.get(key(X + x, Y + y, Z + z)); if (o) fn(o); } };
  const all = [];
  for (const q of cells.values()) {
    const high = hi > lo ? (q.Y * c - lo) / (hi - lo) : 1;
    let w = 0; round(q.X, q.Y, q.Z, (o) => { w += o.w; });
    all.push([q, want === 'tip' ? Math.pow(Math.max(0, high), 8) : w * (0.4 + 0.6 * high)]);
  }
  all.sort((a, b) => b[1] - a[1]);
  const out = [], mids = [], apart = (want === 'flower' ? SEATS.apart : SEATS.leaves) / m, off = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
  for (const [q, worth] of all) {
    if (out.length >= SEATS.most || !(worth > all[0][1] * 0.12)) break;
    // What is round it: its middle C, and which way it faces (N, the shorter the less it agrees).
    const C = [0, 0, 0], N = [0, 0, 0]; let W = 0, n = 0, of = 0;
    round(q.X, q.Y, q.Z, (o) => { n++; of += o.of.length; for (const p of o.of) { W += p[6]; for (let j = 0; j < 3; j++) { C[j] += p[6] * p[j]; N[j] += p[6] * p[3 + j]; } } });
    if (!(W > 0)) continue;
    for (let j = 0; j < 3; j++) { C[j] /= W; N[j] /= W; }
    if (mids.some((o) => off(o, C) < 0.6 * apart)) continue;
    const f = Math.hypot(N[0], N[1], N[2]), unit = (a) => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
    // Which way its back goes. On a daisy that is up, or wherever the daisy faces; on a spike there is more of the spike
    // over it, and it holds on to the side. So each way is gone along from the middle, half a cell at a time: where the
    // flower ends, and how much there is in the next 24 mm, where its body would be.
    let U = [0, 1, 0], ends = 0, room = 1;
    if (want === 'flower') {
      let most = -Infinity;
      const ways = _seatWays(out.length * 0.618);
      if (f > 0.2) for (const s of [1 / f, -1 / f]) if (N[1] * s > -0.15) ways.push(unit([N[0] * s, N[1] * s + 0.25, N[2] * s]));
      for (const D of ways) {
        const there = []; let end = 0, held = 0;
        for (let k = 0; k < 9; k++) { const s = 0.5 * c * k, o = cells.get(key(at(C[0] + D[0] * s), at(C[1] + D[1] * s), at(C[2] + D[2] * s))); there.push(o ? Math.min(1, o.of.length * n / of) : 0); }
        for (let k = 1; k < 5 && there[k] > 0.25; k++) end = k;
        for (let k = end + 1; k < end + 5; k++) held += there[k] || 0;
        const good = 0.6 * D[1] + 1.6 * Math.abs(D[0] * N[0] + D[1] * N[1] + D[2] * N[2]) - held;
        if (good > most) { most = good; U = D; ends = end; room = 1 / (1 + held); }
      }
    }
    // What it can stand on lies across that way: a petal and a leaf do, a stamen and a stalk stand along it. Of those within
    // some 6 mm of the line through the middle the farthest out, but for the eighth beyond it: a few anthers are not where the flower is.
    const s = 0.5 * c * ends, E = [C[0] + U[0] * s, C[1] + U[1] * s, C[2] + U[2] * s], floor = []; let sum = 0;
    round(at(E[0]), at(E[1]), at(E[2]), (o) => {
      for (const p of o.of) {
        const x = p[0] - C[0], y = p[1] - C[1], z = p[2] - C[2], h = x * U[0] + y * U[1] + z * U[2], lies = p[3] * U[0] + p[4] * U[1] + p[5] * U[2], side = Math.hypot(x - h * U[0], y - h * U[1], z - h * U[2]) * m;
        if (side < 0.012 || want !== 'flower') { const r = [h * m - 3 * Math.max(0, side - 0.006), p[6] * lies * lies, p]; floor.push(r); sum += r[1]; }
      }
    });
    if (!floor.length) continue;
    floor.sort((a, b) => b[0] - a[0]);
    let k = 0; if (want !== 'tip') for (let n = floor[0][1]; n < 0.125 * sum && k < floor.length - 1; n += floor[k][1]) k++;
    let best = floor[k][2];
    if (want === 'flower') { const h = (best[0] - C[0]) * U[0] + (best[1] - C[1]) * U[1] + (best[2] - C[2]) * U[2]; best = [C[0] + h * U[0], C[1] + h * U[1], C[2] + h * U[2]]; }    // (so high, over the middle: in a cup not up against its side)
    else if (want === 'leaf' && best[4] * best[4] > 0.02) { const up = best[4] < 0 ? -1 : 1; U = [up * best[3], up * best[4], up * best[5]]; }          // (flat on that leaf)
    if (out.some((o) => off(o, best) < apart)) continue;
    mids.push(C); out.push([best[0], best[1], best[2], U[0], U[1], U[2], worth * room]);
  }
  return out.sort((a, b) => b[6] - a[6]);
}

const _SEATS_KEPT = new Map();           // a shape's name and what is wanted of it -> its seats
let _seatsMay = SEATS.frame;             // how many more may be gone over in this frame
function seatsAfresh(n) { _seatsMay = n == null ? SEATS.frame : n; }          // (07-wildlife.js, each frame)
// … or null: not in this frame. `tall`: the points are so many times as high as the shape itself has them, for it is drawn so.
function _seatsOf(name, want, m, points, cost, tall) {
  const key = name + '|' + want;
  let q = _SEATS_KEPT.get(key);
  if (!q) {
    if (_seatsMay <= 0) return null;
    _seatsMay -= cost || 1;
    if (_SEATS_KEPT.size >= SEATS.kept) _SEATS_KEPT.delete(_SEATS_KEPT.keys().next().value);
    _SEATS_KEPT.set(key, q = seatsIn(points(), m, want));
    if (tall) for (const s of q) { s[1] /= tall; s[4] *= tall; }
  }
  return q;
}

// ── where one is now ────────────────────────────────────────────────────────
// What a windbreak leaves of the wind where a plant stands: the shader's look into its sheet.
function leeAt(ix, iz) {
  const u = windUniforms, r = u.uShelterRect.value, img = u.uShelter.value && u.uShelter.value.image;
  if (!(u.uHasShelter.value > 0.5) || !img || !img.data) return 1;
  const s = (ix - r.x) / Math.max(1e-4, r.z), t = (-iz - r.y) / Math.max(1e-4, r.w), w = img.width, h = img.height;
  if (!(s > 0 && s < 1 && t > 0 && t < 1)) return 1;
  const X = s * w - 0.5, Y = t * h - 0.5, i = Math.floor(X), j = Math.floor(Y), a = X - i, b = Y - j;
  const at = (p, q) => img.data[Math.min(h - 1, Math.max(0, q)) * w + Math.min(w - 1, Math.max(0, p))] / 255;
  return (at(i, j) * (1 - a) + at(i + 1, j) * a) * (1 - b) + (at(i, j + 1) * (1 - a) + at(i + 1, j + 1) * a) * b;
}
// How far the wind has a point of a plant over, along uWindDir and in the plant's own frame: 01b-surface.js's _windSway, sum
// for sum (tests/test_insect_seats.py works out both). (x, y, z) the point, `k` how far it gives; the plant stands at (ix, iz).
function swayNow(y, x, z, k, ix, iz) {
  const u = windUniforms, T = u.uTime.value, to = u.uWindDir.value, hf = Math.min(1.2, Math.max(0, y));
  const front = ix * to.x + iz * to.y + 0.9 * Math.sin(0.37 * (ix * to.y - iz * to.x)), own = Math.sin(ix * 2.3 + iz * 3.1);
  const puff = 0.5 * Math.sin(T * 0.9 - front * 0.45 + own * 0.4) + 0.3 * Math.sin(T * 1.7 - front * 0.85 + own) + 0.3 * Math.sin(T * 0.23 - front * 0.11);
  const gust = 1 + u.uGust.value * puff, beat = Math.sin(T * (2 + 40 * k) + own * 3 + x * 1.1 + z * 0.8);
  return gust * (0.6 * (gust - 1 + u.uWindLean.value) + 0.5 * beat) * k * hf * hf * u.uWindAmp.value * leeAt(ix, iz);
}
// A seat is {mesh, i: whose row, x, y, z: where on it, ux, uy, uz: its way up there, k: how far that gives to the wind, nods:
// its head dips as it does (15j-byhand.js), host: it is part of a crown and sways with it, or 'bends': it reaches along its
// plant and goes as that does there, on: a 'flower', a 'leaf' or a 'tip', stands()}. Where it is goes into P, and which way is
// up there into U.
function seatNow(s, P, U) {
  const e = s.mesh.instanceMatrix.array, o = 16 * s.i, to = windUniforms.uWindDir.value;
  let x = s.x, y = s.y, z = s.z, ux = s.ux, uy = s.uy, uz = s.uz;
  if (!s.host && s.k) {                                                       // (01b-surface.js's _windBends: which way the wind goes there, and how far)
    const wide = Math.max(1e-5, Math.hypot(e[o], e[o + 1], e[o + 2])), wx = (e[o] * to.x + e[o + 2] * to.y) / wide, wz = (e[o + 8] * to.x + e[o + 10] * to.y) / wide;
    const a = swayNow(y, x, z, s.k, e[o + 12], e[o + 14]);
    if (s.nods) {
      const up = Math.max(y, 0.001), out = x * wx + z * wz, r = up + Math.abs(out), dips = 2 * a * up / (r * r), way = ux * wx + uz * wz;
      y -= a * (2 * out / r + 0.667 * a / up); ux += dips * uy * wx; uz += dips * uy * wz; uy -= dips * way;
    }
    x += a * wx; z += a * wz;
  }
  P.set(e[o] * x + e[o + 4] * y + e[o + 8] * z + e[o + 12], e[o + 1] * x + e[o + 5] * y + e[o + 9] * z + e[o + 13], e[o + 2] * x + e[o + 6] * y + e[o + 10] * z + e[o + 14]);
  if (s.host) {                                                               // (applyWindShader's `host`)
    const H = s.mesh.geometry.attributes.aHost, A = s.mesh.geometry.attributes.aAt, i = s.i, wide = H.getW(i);
    let ax = A.getX(i), ay = A.getY(i), az = A.getZ(i);
    if (s.host === 'bends') { const dx = (P.x - H.getX(i)) / wide, dz = (P.z - H.getY(i)) / wide, c = Math.cos(H.getZ(i)), n = Math.sin(H.getZ(i)); ay *= P.y - ax; ax = c * dx - n * dz; az = n * dx + c * dz; }
    const a = swayNow(ay, ax, az, A.getW(i), H.getX(i), H.getY(i)) * wide;
    P.x += a * to.x; P.z += a * to.y;
  }
  if (!U) return P;
  if (!(ux || uy || uz)) { U.set(0, 1, 0); return P; }
  const ax = e[o], ay = e[o + 1], az = e[o + 2], bx = e[o + 4], by = e[o + 5], bz = e[o + 6], cx = e[o + 8], cy = e[o + 9], cz = e[o + 10];
  U.set(ux * (by * cz - bz * cy) + uy * (cy * az - cz * ay) + uz * (ay * bz - az * by),
        ux * (bz * cx - bx * cz) + uy * (cz * ax - cx * az) + uz * (az * bx - ax * bz),
        ux * (bx * cy - by * cx) + uy * (cx * ay - cy * ax) + uz * (ax * by - ay * bx)).normalize();
  return P;
}

// ── the plants there are at a stop ──────────────────────────────────────────
const _sP = new THREE.Vector3(), _sU = new THREE.Vector3(), _sO = new THREE.Vector3();
// Each that could be meant is {mesh, i, k, host, stands(), seats(want)}, where `seats` is null until its shape has been gone over.
const _seatBodies = (geos) => geos.filter(Boolean).map((g) => ({ pos: g.attributes.position.array, nor: g.attributes.normal.array, col: g.attributes.color.array, w: g.attributes.color.itemSize }));
const _seatArrays = (made) => HAND_PARTS.map((p) => made[p]).filter(Boolean).map((b) => { const q = Object.fromEntries(b.attrs.map(([name, list, size]) => [name, [list, size]])); return { pos: q.position[0], nor: q.normal[0], col: q.color[0], w: q.color[1] }; });
// The one that is meant, and those of its kind beside it.
function _seatNearest(list, far) {
  const d = list.map((k) => [far(k), k]).sort((a, b) => a[0] - b[0]);
  return d.filter(([r], n) => r < (n ? SEATS.round : SEATS.near)).slice(0, 6).map((q) => q[1]);
}

// Herbs made by hand (15j-byhand.js): the light plant or the whole one, whichever of them is drawn.
function _seatHerbs(id, x, z) {
  const H = typeof _hand !== 'undefined' && _hand && _hand.group === plantsGroup ? _hand : null;
  if (!H) return [];
  if (!H.sits) {                         // whose each is, once to a scene
    H.sits = new Map();
    H.items.forEach((it, k) => { const q = it.b.ref.userData.pickId[it.i]; if (!H.sits.has(q)) H.sits.set(q, []); H.sits.get(q).push(k); });
  }
  return _seatNearest(H.sits.get(id) || [], (k) => Math.hypot(H.items[k].x - x, H.items[k].z - z)).map((k) => {
    const it = H.items[k], b = it.b, key = (lod) => handGeoKey(b.model, b.stage, b.v, lod, b.mh, b.mw), whole = H.shown.has(k) ? handGeoPeek(key(2)) : null;
    return { mesh: b.ref, i: it.i, k: b.model.wind || HAND_WIND, nods: true, host: false, stands: () => H.group === plantsGroup && H.shown.has(k) === !!whole,
             seats: (want) => _seatsOf(key(whole ? 2 : 1), want, b.mh, () => seatPoints(_seatBodies(whole ? HAND_PARTS.map((p) => whole[p]) : Object.values(b.far).map((q) => q.geometry)), want), whole ? 2 : 1) };
  });
}

// The flowers and twig ends of a shrub or a tree (22k-woodyparts.js): some of them, from where one can see an insect.
function _seatCrown(id, x, z, turn) {
  const S = typeof _wp !== 'undefined' && _wp && _wp.group === plantsGroup ? _wp : null;
  let crown = null, near = SEATS.near;
  for (const pl of S ? S.plants : []) {
    const d = Math.hypot(pl.x - x, pl.z - z);
    if (d < near && S.hosts[S.who[pl.from]].p.plant_id === id) { near = d; crown = pl; }
  }
  if (!crown) return [];
  const foot = terrainHeightAt(crown.x, -crown.z, lastTerrain), n = crown.to - crown.from, seen = new Map();
  for (let j = 0; j < Math.min(n, SEATS.asked); j++) {
    const k = crown.from + Math.floor(((turn + j * 0.7548776662) % 1) * n);
    seen.set(k, { k: k, h: S.xyz[3 * k + 1] - foot, out: Math.hypot(S.xyz[3 * k] - crown.x, S.xyz[3 * k + 2] - crown.z) });
  }
  let some = [...seen.values()].filter((q) => q.h > SEATS.low && q.h < SEATS.high);
  if (some.length < 4) some = [...seen.values()].sort((a, b) => a.h - b.h).slice(0, 8);               // it begins higher: its lowest
  const most = Math.max(0.01, ...some.map((q) => q.out)), worth = (q) => q.out / most + 0.2 * q.h;
  return some.sort((a, b) => worth(b) - worth(a)).slice(0, SEATS.crown).map(({ k }) => {
    const b = partOf(S, k), i = S.no[k], lod = S.want.get(k) || 1, e = b.mesh.instanceMatrix.array, key = handGeoKey(b.kit, b.stage, b.v, lod, b.part.len, b.part.wid);
    return { mesh: b.mesh, i: i, k: 0, host: true, stands: () => S.group === plantsGroup && (S.want.get(k) || 1) === lod,
             seats: (want) => _seatsOf(key, want, Math.hypot(e[16 * i], e[16 * i + 1], e[16 * i + 2]), () => {
               const there = handGeoPeek(key);
               return seatPoints(there ? _seatBodies(HAND_PARTS.map((p) => there[p])) : _seatArrays(handArrays(b.kit, b.stage, b.v, 1, b.part.len, b.part.wid)), want);
             }) };
  });
}

// A flower on its card, at Stylised, is held on to in its middle: to the side of it that looks up, or outward from the foot at (x, z).
function _seatCard(mesh, i, x, z) {
  const N = mesh.geometry.attributes.normal.array, C = (mesh.geometry.boundingBox || (mesh.geometry.computeBoundingBox(), mesh.geometry.boundingBox)).getCenter(new THREE.Vector3());
  const s = { mesh: mesh, i: i, x: C.x, y: C.y, z: C.z, ux: N[0], uy: N[1], uz: N[2], k: 0, host: false };
  seatNow(s, _sP, _sU);
  const way = 3 * _sU.y * _sP.distanceTo(_sO.set(x, _sP.y, z)) + _sU.x * (_sP.x - x) + _sU.z * (_sP.z - z) < 0 ? -1 : 1;
  return [[C.x, C.y, C.z, way * N[0], way * N[1], way * N[2], 1]];
}
// A spike or a head of many is a picture from a distance and its flowers from near by, in the same place (15h-clusters.js):
// it is sat on as its flowers are, whichever is drawn.
function _seatCluster(mesh, i, x, z) {
  const spec = (mesh.userData.specs || [])[i], e = mesh.instanceMatrix.array, o = 16 * i;
  if (!spec) return _seatCard(mesh, i, x, z);
  const wide = Math.hypot(e[o], e[o + 1], e[o + 2]), tall = Math.hypot(e[o + 4], e[o + 5], e[o + 6]) / wide;
  return _seatsOf(clusterKey(spec) + '|' + tall.toFixed(2) + '|' + Math.round(6 * Math.log2(wide)), 'flower', wide, () => {
    const P = seatPoints(_seatBodies([clusterGeometry(spec)]), 'flower');
    for (const q of P) q[1] *= tall;
    return P;
  }, 1, tall);
}
// Anything else that stands there, of a plant without a model of its own: a body of leaves, and its flowers, each on a card
// or a shape by itself (15-florets.js, 15f-nodding.js) that goes as its plant goes. One with a middle is sat on there.
const _SEAT_STANDS = new WeakMap();      // the plants of a scene -> the meshes of them that are neither of those above
function _seatOthers(id, x, z, turn, want) {
  const group = plantsGroup, here = [], isCard = (q) => q.o.geometry.attributes.position.count <= 8, part = (q) => q.o.userData.part || '';
  let stands = _SEAT_STANDS.get(group);
  if (!stands) {
    _SEAT_STANDS.set(group, stands = []);
    group.traverse((o) => { if (o.isInstancedMesh && o.userData.pickId && !/^(hand|part)_|_near$/.test(o.userData.part || '')) stands.push(o); });
  }
  for (const o of stands) {
    const ids = o.userData.pickId, m = o.instanceMatrix.array;
    for (let i = 0; i < o.count; i++) if (ids[i] === id) {
      const far = Math.hypot(m[16 * i + 12] - x, m[16 * i + 14] - z);
      if (far < SEATS.near) here.push({ o: o, i: i, far: far, y: m[16 * i + 13], m: Math.hypot(m[16 * i + 4], m[16 * i + 5], m[16 * i + 6]) || 1 });
    }
  }
  const heads = here.filter((q) => part(q) === 'floret'), discs = heads.filter((q) => q.o.userData.disc), flowers = here.filter(isCard).concat(discs.length ? discs : heads);
  const bodies = here.filter((q) => !isCard(q) && !/^flo(wer|ret)/.test(part(q)));
  if (flowers.length && (want === 'flower' || !bodies.length)) {
    const foot = terrainHeightAt(x, -z, lastTerrain), low = flowers.filter((q) => q.y - foot < SEATS.high), from = low.length ? low : flowers, n = Math.min(from.length, SEATS.asked);
    return Array.from({ length: n }, (_, j) => from[n < SEATS.asked ? j : Math.floor(((turn + j * 0.7548776662) % 1) * from.length)]).map((q) => (
      { mesh: q.o, i: q.i, k: 0, host: q.o.geometry.attributes.aHost ? 'bends' : false, on: 'flower', stands: () => group === plantsGroup,
        seats: () => (isCard(q) ? _seatCluster(q.o, q.i, x, z) : _seatsOf((q.o.geometry.userData.of || q.o.geometry.uuid) + '|' + Math.round(6 * Math.log2(q.m)), 'flower', q.m, () => seatFaces(q.o.geometry, Infinity))) }));
  }
  return _seatNearest(bodies, (q) => q.far).map((q) => {
    const top = SEATS.high / q.m;
    return { mesh: q.o, i: q.i, k: q.o.material.userData.sway || 0, host: false, on: 'leaf', stands: () => group === plantsGroup,
             seats: (w) => _seatsOf(q.o.geometry.uuid + '|' + Math.round(10 * Math.min(1.5, top)), w === 'flower' ? 'leaf' : w, q.m, () => seatFaces(q.o.geometry, top), 2) };
  });
}

// ── one of them, for somebody ───────────────────────────────────────────────
// A seat for `c` on the plant `id` that stands at `at`, for its `n`th visit: `want` a 'flower', a 'leaf' or the highest 'tip'.
// null: there is none. undefined: it is not known yet, ask again in the next frame. `from`: it sits there, and wants
// the next one of this plant's. `like`: whichever is nearest to there.
function seatFor(c, id, at, want, n, from, like) {
  if (!plantsGroup || id == null) return null;
  const turn = seatChance(c.seed, n, 1), others = [], eye = typeof comeEye === 'function' ? comeEye(c) : null;      // (somebody is looking at it from near by, 10d-cometo.js)
  for (const o of wildlifeCritters) if (o !== c && o.goes && o.goes.seat) others.push(seatNow(o.goes.seat, new THREE.Vector3()));
  for (const kind of want === 'flower' ? ['flower', 'leaf'] : [want, want === 'tip' ? 'leaf' : 'flower']) {
    let plants = _seatHerbs(id, at.x, at.z);
    if (!plants.length) plants = _seatCrown(id, at.x, at.z, turn);
    if (!plants.length) plants = _seatOthers(id, at.x, at.z, turn, kind);
    let best = null, most = -Infinity, wait = false, some = false;
    plants.forEach((h, a) => {
      const seats = h.seats(kind);
      if (!seats) { wait = true; return; }
      some = some || seats.length > 0;
      seats.forEach((q, j) => {
        const s = { mesh: h.mesh, i: h.i, x: q[0], y: q[1], z: q[2], ux: q[3], uy: q[4], uz: q[5], k: h.k, nods: h.nods, host: h.host, on: h.on || kind, stands: h.stands };
        seatNow(s, _sP, _sU);
        let worth = 0.5 * q[6] / seats[0][6] + 0.9 * seatChance(c.seed, n, 7 + a * 31 + j);
        if (eye) worth += SEATS.faces * (_sU.dot(eye) + Math.max(-1, Math.min(1, ((_sP.x - at.x) * eye.x + (_sP.y - at.y) * eye.y + (_sP.z - at.z) * eye.z) / SEATS.side)));
        if (like) worth = -_sP.distanceTo(like);
        else if (from) { const d = _sP.distanceTo(from); if (d < 0.035) return; worth -= 2.2 * d; }
        for (const p of others) { const d = p.distanceTo(_sP); if (d < (like ? 0.04 : SEATS.clear)) worth -= 2 - d / SEATS.clear; }
        if (worth > most) { most = worth; best = s; }
      });
    });
    if (best && !(wait && like)) return best;
    if (wait) return undefined;
    if (some) return null;               // (it has this plant's only flower: it stays there, and does not go and sit on a leaf)
  }
  return null;
}

if (typeof module !== 'undefined') module.exports = { SEATS, seatChance, petalOf, seatPoints, seatFaces, seatsIn, swayNow, leeAt, seatNow };

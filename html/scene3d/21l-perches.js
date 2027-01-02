// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// Design principle P5 (make the invisible ecology visible) — see
// docs/DESIGN_PHILOSOPHY.md
//
// ── A bird sits where it can be seen (V5.41, F584) ──────────────────────────
//
// Until V5.41 a bird sat where Python says its plant is: over the middle of it, at seven or
// eight tenths of its height, on a twig of its own that began in the air. In July that is
// inside the leaves, and somebody who clicked its name saw leaves. Python knows a plant's
// height and width; where its shoots end only the body knows that is drawn.
//
//   * **The end of a shoot** (_pcShoot). The plant's wood says where each of its shoots ends
//     (`twigs`, 03d-woody.js). A bird sits a hand's breadth beyond one, on a twig that leaves
//     that very shoot in the bark of its plant, across it, and so with its side to whoever
//     looks. Of all of them it is the one that is seen from the most sides by somebody who
//     stands there: its own plant, leaves and wood, is counted in cells (_pcLeaves), what stands
//     round that is what the coming eye goes by (standsRound, 10d-cometo.js).
//   * **A trunk** for a woodpecker (_pcTrunk), **the top** for who has the top of a tree to
//     look out from, **the highest flower** of a herb (21g-seats.js), and **the ground** where
//     its plant is too low to sit in.
//   * **Its place goes with the wind**, twig and all, in every frame (_pcNow), and `c.to` is
//     where that is: it flies there, and the eye that is with it goes ahead of it.
//   * **It comes down on it** (V5.41) from a little way off, and no longer stands still in
//     the air a hand from it to sink to its height.
//
// It is the same plant as ever, and nothing that is written of an animal knows of it. Which
// shoot is chance among the good ones, always the same chance, and no record of anybody's.

const PERCHES = {
  off: 3, eye: 1.6, sides: 8,            // m: somebody stands so far from it (or as far as it is high) and sees from so high; and from so many sides
  cell: 0.14, face: 0.5,                 // m, how fine its leaves and its wood are counted, and how much of a face is in the way: it lies any way round
  hides: 0.35,                           // and of a shoot, where nothing else says where the leaves are
  out: 0.06, long: 0.3,                  // so far beyond the end of its shoot it sits: m, and so much of its own length
  low: 1.2, high: 2.3,                   // m over the ground: higher than one has to stoop for, lower than one has to crane for
  trunk: [0.6, 4.5],                     // m: and on a trunk between these
  near: 1.5, apart: 0.35,                // m: how far from its stop its plant may be; and between two birds
  tried: 260, asked: 12,                 // of a crown's shoots so many are looked at, and so many of those among what stands round them
  wait: 2,                               // s: so long it waits for a plant that is not drawn yet
  lands: 0.7,                            // m: from so far off it comes down
  flare: 0.35,                           // rad: how far it throws itself back as it does
};

// ── the plant ───────────────────────────────────────────────────────────────
// The one that is meant by a stop: of that kind, and the nearest to where Python has it.
function _pcPlant(id, at) {
  let best = null, near = PERCHES.near;
  for (const p of (lastSceneObj && lastSceneObj.plants) || []) {
    if (p.plant_id !== id || !standing(p)) continue;
    const d = Math.hypot(p.x - at.x, -p.y - at.z);
    if (d < near) { near = d; best = p; }
  }
  return best;
}
// Its body, if that says where its twigs end: {H, as it stands; wood, leaves: the shapes that say so}.
function _pcCrown(p) {
  const H = typeof vineHostOf === 'function' ? vineHostOf(p) : null, of = (woody) => H.geos.find((g) => g.userData.twigs && !!g.userData.woody === woody) || null;
  if (!H || !H.geos) return null;
  const wood = of(false), leaves = of(true);
  return wood || leaves ? { p: p, H: H, wood: wood || leaves, leaves: leaves } : _pcLumps(p, H);
}
// At Stylised a crown is a few solid lumps on a stem, which say nothing of twigs. Its shoots are then the points that jut out the
// farthest, one to each side at each height (_crownPoints, 15b-anchors.js), and its highest one; `solid`: nothing is seen through these.
function _pcLumps(p, H) {
  if ((p.plant_type !== 'tree' && p.plant_type !== 'shrub') || typeof _crownPoints !== 'function') return null;
  const bare = p.plant_type === 'shrub' && H.geos.length > 1 && typeof leafless === 'function' && leafless(p, lastSceneObj.month), solid = bare ? [H.geos[1]] : H.geos, ends = _crownPoints(solid).slice();
  let high = { y: 0 };
  for (const g of solid) { const P = g.attributes.position; for (let i = 0; i < P.count; i++) if (P.getY(i) > high.y) high = { x: P.getX(i), y: P.getY(i), z: P.getZ(i) }; }
  if (!high.y) return null;
  const at = new Float64Array(15 * ends.push(high)).fill(NaN);
  ends.forEach((e, i) => at.set([e.x, e.y, e.z, 0.8 * e.x, e.y - 0.04, 0.8 * e.z], 15 * i));
  return { p: p, H: H, wood: { attributes: {}, userData: { twigs: { at: at, sxz: 1, sy: 1 } } }, leaves: null, solid: solid };
}
// A point of the plant's own (metres, its foot at 0, not turned yet) in the yard, and a way.
function _pcYard(H, q, out) { const c = Math.cos(H.rotY), s = Math.sin(H.rotY); return out.set(H.x + q[0] * c + q[2] * s, H.gy + q[1], H.z - q[0] * s + q[2] * c); }

// ── what hides it ───────────────────────────────────────────────────────────
// Its plant in cells: every face of its leaves and its wood by its area, where it is, so much of what goes through there it
// stops. (Against lines to every face, on 29 crowns: r 0.76, and 0.37 of a bird thought to be seen where 0.35 was. Smaller cells
// come no nearer to that, and choose worse: they find a gap between two leaves and take it for open air.)
const _pcG = { n: new Float32Array(0), c: 0, R: 0, top: 0, nx: 0, ny: 0 };
function _pcLeaves(crown) {
  const G = _pcG, H = crown.H, W = (crown.leaves || crown.wood).userData.twigs, A = W.at, kx = W.sxz * H.sxz, ky = W.sy * H.sy;
  let R = 0, top = 0;
  for (let i = 0; i < A.length; i += 15) { R = Math.max(R, Math.abs(A[i]), Math.abs(A[i + 2])); top = Math.max(top, A[i + 1]); }
  G.R = R * kx + 0.1; G.top = top * ky + 0.1; G.c = Math.max(crown.solid ? 0.5 * PERCHES.cell : PERCHES.cell, G.R / 32, G.top / 96);
  G.nx = Math.ceil(2 * G.R / G.c); G.ny = Math.ceil(G.top / G.c);
  const many = G.nx * G.nx * G.ny, cell = (x, y, z) => { const X = Math.floor((x + G.R) / G.c), Y = Math.floor(y / G.c), Z = Math.floor((z + G.R) / G.c); return X < 0 || Y < 0 || Z < 0 || X >= G.nx || Y >= G.ny || Z >= G.nx ? -1 : (Y * G.nx + Z) * G.nx + X; };
  if (G.n.length < many) G.n = new Float32Array(many); else G.n.fill(0, 0, many);
  if (crown.solid) { for (const g of crown.solid) _pcWalls(G, H, g, cell); return G; }
  let faces = 0;
  for (const g of [crown.leaves, crown.wood]) {
    if (!g || !g.index) continue;
    const P = g.attributes.position, I = g.index.array, k = 0.5 * PERCHES.face / (G.c * G.c), a = [0, 0, 0], u = [0, 0, 0], v = [0, 0, 0], at = (i, q) => { q[0] = P.getX(i) * H.sxz; q[1] = P.getY(i) * H.sy; q[2] = P.getZ(i) * H.sxz; };
    for (let i = 0; i + 2 < I.length; i += 3) {
      at(I[i], a); at(I[i + 1], u); at(I[i + 2], v);
      const j = cell((a[0] + u[0] + v[0]) / 3, (a[1] + u[1] + v[1]) / 3, (a[2] + u[2] + v[2]) / 3), x1 = u[0] - a[0], y1 = u[1] - a[1], z1 = u[2] - a[2], x2 = v[0] - a[0], y2 = v[1] - a[1], z2 = v[2] - a[2];
      if (j >= 0) G.n[j] += k * Math.hypot(y1 * z2 - z1 * y2, z1 * x2 - x1 * z2, x1 * y2 - y1 * x2);
    }
    faces += g === crown.leaves ? I.length : 0;
  }
  if (!faces) for (let i = 0; i < A.length; i += 15) {                         // (bare, and it is sat on as in July: each of its shoots is a leafy one)
    const from = isNaN(A[i + 6]) ? 3 : 6, x0 = A[i + from] * kx, y0 = A[i + from + 1] * ky, z0 = A[i + from + 2] * kx, dx = A[i] * kx - x0, dy = A[i + 1] * ky - y0, dz = A[i + 2] * kx - z0;
    const steps = Math.min(12, Math.ceil(Math.hypot(dx, dy, dz) / G.c)) || 1;
    for (let t = 0.5 / steps; t < 1; t += 1 / steps) { const j = cell(x0 + t * dx, y0 + t * dy, z0 + t * dz); if (j >= 0) G.n[j] += PERCHES.hides; }
  }
  return G;
}
// Of solid lumps each face is a wall, in all the cells it goes through.
function _pcWalls(G, H, g, cell) {
  const P = g.attributes.position, I = g.index && g.index.array, p = (i) => { const k = I ? I[i] : i; return [P.getX(k) * H.sxz, P.getY(k) * H.sy, P.getZ(k) * H.sxz]; };
  for (let i = 0, many = I ? I.length : P.count; i + 2 < many; i += 3) {
    const a = p(i), u = _inSub(p(i + 1), a), v = _inSub(p(i + 2), a), n = Math.ceil(Math.max(_inLen(u), _inLen(v), _inLen(_inSub(v, u))) / G.c) || 1;
    for (let s = 0, e = 1 + 0.5 / n; s < e; s += 1 / n) for (let t = 0; s + t < e; t += 1 / n) { const j = cell(a[0] + s * u[0] + t * v[0], a[1] + s * u[1] + t * v[1], a[2] + s * u[2] + t * v[2]); if (j >= 0) G.n[j] = 3; }
  }
}
// How much is left of a look from there that goes (vx, vy, vz), a unit long.
function _pcOpen(G, x, y, z, vx, vy, vz) {
  let n = 0;
  for (let i = 0; i < 200; i++) {
    if (Math.abs(x) >= G.R || Math.abs(z) >= G.R || y < 0 || (y >= G.top && vy >= 0)) break;
    if (n > 5) break;
    if (y < G.top) n += G.n[(Math.floor(y / G.c) * G.nx + Math.floor((z + G.R) / G.c)) * G.nx + Math.floor((x + G.R) / G.c)];
    x += G.c * vx; y += G.c * vy; z += G.c * vz;
  }
  return Math.exp(-n);
}
// How much of a bird is seen from each side past its plant's leaves. `at`: where its feet are, `lies`: how its body does there,
// [x, y, z] of a few points of it from its feet.
const _pcUp = (y) => (PERCHES.eye - y) / Math.max(PERCHES.off, y);                                       // how steeply a look goes up from there
function _pcSides(G, at, lies, out) {
  for (let j = 0; j < PERCHES.sides; j++) {
    const a = 2 * Math.PI * j / PERCHES.sides, c = Math.cos(a), s = Math.sin(a);
    let sum = 0;
    for (const q of lies) { const y = at[1] + q[1], up = _pcUp(y), l = Math.hypot(1, up); sum += _pcOpen(G, at[0] + q[0], y, at[2] + q[2], c / l, up / l, s / l); }
    out[j] = sum / lies.length;
  }
  return out;
}
const _pcWorth = (seen) => { let most = 0, all = 0; for (const s of seen) { most = Math.max(most, s); all += s; } return 0.5 * most + 0.5 * all / seen.length; };
const _pcReach = (y) => 0.5 * Math.max(0, PERCHES.low - y) + 0.12 * Math.max(0, y - PERCHES.high);          // what it costs to be so high

// ── which place ─────────────────────────────────────────────────────────────
const _pcOthers = (c) => wildlifeCritters.filter((o) => o !== c && o.perch && o.perch.seat).map((o) => o.perch.seat.spot);        // who else sits, and where
// The best of `tries`, [{at: its feet, in the plant's own metres, lies, worth}], once what stands round it has been asked as well.
function _pcBest(c, n, crown, G, tries, like) {          // (`like`: the nearest to there)
  const H = crown.H, P = new THREE.Vector3(), cs = Math.cos(H.rotY), sn = Math.sin(H.rotY), eye = typeof comeEye === 'function' ? comeEye(c) : null;
  if (like) { const far = (q) => _pcYard(H, q.at, P).distanceTo(like); return tries.reduce((a, b) => (!a || far(b) < far(a) ? b : a), null); }
  const others = _pcOthers(c);
  const round = typeof standsRound === 'function' ? standsRound({ x: H.x, y: H.gy, z: H.z }, PERCHES.off + G.R) : { bodies: [], walls: [] };
  round.bodies = round.bodies.filter((b) => Math.hypot(b.x - H.x, b.z - H.z) > 0.02);                     // (but for its own plant)
  let best = null, most = -Infinity;
  for (const q of tries.sort((a, b) => b.worth - a.worth).slice(0, PERCHES.asked)) {
    _pcYard(H, q.at, P);
    const up = PERCHES.off * _pcUp(q.at[1]), seen = Array.from(q.seen), past = (x, y, z) => Math.exp(-2.5 * comeHidden(P, { x: x, y: y, z: z }, round));
    for (let j = 0; j < seen.length; j++) { const a = 2 * Math.PI * j / seen.length, x = Math.cos(a), z = Math.sin(a); seen[j] *= past(PERCHES.off * (x * cs + z * sn), up, PERCHES.off * (z * cs - x * sn)); }
    let worth = q.worth - _pcWorth(q.seen) + _pcWorth(seen);
    if (eye) worth += past(PERCHES.off * eye.x, PERCHES.off * eye.y, PERCHES.off * eye.z) * _pcOpen(G, q.at[0], q.at[1] + 0.05, q.at[2], eye.x * cs - eye.z * sn, eye.y, eye.x * sn + eye.z * cs);      // (somebody is with it: on that side of its plant)
    for (const o of others) worth -= Math.max(0, 1 - o.distanceTo(P) / PERCHES.apart);
    if (worth > most) { most = worth; best = q; }
  }
  return best;
}
const _pcLong = (o) => 0.62 * o.userData.sits.span * o.scale.x;                                          // from its bill to the end of its tail, or so

// Which of a crown's shoots are worth a look. A grown tree has thousands: those that reach the farthest out at their height or
// the highest, and are not too high to be seen from the ground; or, for who wants the `top`, the highest there are.
function _pcLikely(A, kx, ky, top, chance) {
  const all = A.length / 15, y = (i) => A[15 * i + 1] * ky, each = Array.from({ length: all }, (_, i) => i), high = each.reduce((h, i) => Math.max(h, y(i)), 0);
  if (top) return each.filter((i) => y(i) > 0.92 * high - 0.05).sort((a, b) => y(b) - y(a)).slice(0, PERCHES.tried);
  if (all <= PERCHES.tried) return each;
  const wide = new Float32Array(25), layer = (i) => Math.floor(24 * Math.max(0, y(i)) / high), out = (i) => Math.hypot(A[15 * i], A[15 * i + 2]) * kx, worth = new Float32Array(all);
  for (const i of each) { const k = layer(i); wide[k] = Math.max(wide[k], out(i)); }
  for (const i of each) worth[i] = Math.max(out(i) / (wide[layer(i)] || 1), y(i) / high) - _pcReach(y(i)) + chance(i);
  const least = worth.slice().sort()[all - PERCHES.tried];
  return each.filter((i) => worth[i] >= least);
}
// The end of a shoot. `top`: one of the highest.
function _pcShoot(c, crown, n, like, top) {
  const G = _pcLeaves(crown), W = crown.wood.userData.twigs, A = W.at, kx = W.sxz * crown.H.sxz, ky = W.sy * crown.H.sy, long = _pcLong(c.obj), e = PERCHES.out + PERCHES.long * Math.min(0.3, long);
  const tries = [], floor = 0.1 + _goesGround(crown.H.x, crown.H.z) - crown.H.gy, likely = _pcLikely(A, kx, ky, top, (i) => 0.3 * seatChance(c.seed, n, 900 + i)), high = A[15 * likely[0] + 1] * ky;     // (out of the snow)
  for (const i of likely) {
    const o = 15 * i, b = [A[o] * kx, A[o + 1] * ky, A[o + 2] * kx], d = _inUnit([b[0] - A[o + 3] * kx, b[1] - A[o + 4] * ky, b[2] - A[o + 5] * kx], [0, 1, 0]);
    // Out from the middle and on as the shoot goes: level where its feet are.
    const r = Math.hypot(b[0], b[2]), k = 1.2 * Math.min(1, r / (0.3 * G.R)), by = 2 * Math.PI * seatChance(c.seed, n, 300 + i), w = r < 0.02 && Math.abs(d[1]) > 0.98 ? 1 : 0.02;
    const h = _inUnit([d[0] + k * b[0] / (r || 1) + w * Math.cos(by), 0, d[2] + k * b[2] / (r || 1) + w * Math.sin(by)], [1, 0, 0]), k0 = top ? 0.25 : 0.6, at = [b[0] + e * (0.55 * d[0] + k0 * h[0]), b[1] + e * (0.55 * d[1] + (top ? 0.6 : 0)), b[2] + e * (0.55 * d[2] + k0 * h[2])];      // (on a top: over it)
    if (at[1] < floor) continue;
    const t = [-h[2], h[0]], lies = [-0.32, 0, 0.3].map((s) => [s * long * t[0], long * (0.25 + 0.3 * s), s * long * t[1]]), seen = _pcSides(G, at, lies, new Float32Array(PERCHES.sides));
    tries.push({ at: at, seen: seen, h: h, tip: b, d: d, foot: [A[o + 3] * kx, A[o + 4] * ky, A[o + 5] * kx], worth: _pcWorth(seen) - (top ? 3 * (1 - b[1] / high) : _pcReach(at[1])) + (top ? 0.05 : 0.25) * seatChance(c.seed, n, 20 + i) });
  }
  const q = _pcBest(c, n, crown, G, tries, like);
  if (!q) return null;
  // Across its twig, either way round: as it comes.
  const H = crown.H, F = _pcYard(H, q.at, new THREE.Vector3()), cs = Math.cos(H.rotY), sn = Math.sin(H.rotY), h = { x: q.h[0] * cs + q.h[2] * sn, z: q.h[2] * cs - q.h[0] * sn };
  const turn = c.perch.at === 'new' ? seatChance(c.seed, n, 5) - 0.5 : h.z * (F.x - c.pos.x) - h.x * (F.z - c.pos.z), s = turn < 0 ? -1 : 1;
  const seat = _pcSeat(c, crown, { on: top ? 'top' : 'shoot', F: F, yaw: critterHeading(s * h.z, -s * h.x), lean: 0 });
  _pcTwig(c, seat, crown, q);
  return seat;
}
// The colour its wood has where it is so thick (m), as light (22e-woodybark.js; the others' is shaded as it is drawn).
function _pcBark(p, r, c) {
  const b = typeof woodyBarkFor === 'function' ? woodyBarkFor(p) : null;
  if (!b) return inShade(inRgb(p.bark_color || c), 0.78);
  const face = inMix(inRgb(b.looks[0].face[0]), inRgb(b.looks[0].face[1]), 0.5);
  return inShade(b.twig ? inMix(inRgb(b.twig[0]), face, Math.max(0, Math.min(1, (r - b.twig[1]) / (b.twig[2] - b.twig[1])))) : face, 0.84);
}
// Its twig, from a third of the way along that shoot: in the bark of its plant, and as thick there as the wood it leaves.
function _pcTwig(c, s, crown, q) {
  const H = crown.H, S = c.obj.userData.sits, k = c.obj.scale.x, A = q.foot.map((v, i) => v + 0.35 * (q.tip[i] - v)), to = _pcYard(H, A, new THREE.Vector3()), W = crown.wood.attributes.aWood, P = crown.wood.attributes.position;
  let r = 0, near = Infinity;
  if (W) for (let i = 0; i < P.count; i++) { const d = (P.getX(i) * H.sxz - A[0]) ** 2 + (P.getY(i) * H.sy - A[1]) ** 2 + (P.getZ(i) * H.sxz - A[2]) ** 2; if (d < near) { near = d; r = W.getW(i) * H.sxz; } }
  // (into the frame it is drawn in: its own, turned as it sits there)
  const cs = Math.cos(s.yaw), sn = Math.sin(s.yaw), own = (x, y, z) => [x * cs - z * sn, y, x * sn + z * cs], at = own((to.x - s.spot.x) / k, (to.y - s.spot.y) / k, (to.z - s.spot.z) / k);
  const e = _pcYard(H, [q.d[0], q.d[1], q.d[2]], _pcP).sub(_pcQ.set(H.x, H.gy, H.z)), pen = inPen();
  const thick = S.perch.r * (S.legs.on === 'trunk' ? 0.45 : 1);                 // (a young tree, and a woodpecker that has no trunk there: no trunk of its own either)
  bdTwig(pen, { perch: Object.assign({}, S.perch, { r: thick }), legs: S.legs }, null, { at: at, d: _inUnit(own(e.x, e.y, e.z)), r: Math.max(0.5 * thick, Math.min(1.6 * thick, r / k)), c: _pcBark(crown.p, thick * k, S.perch.c) });
  s.twig = inMesh(pen, 'twig'); s.twig.scale.setScalar(k); wildlifeGroup.add(s.twig);
  s.hinge = to; s.sways = [A[0] / H.sxz, A[1] / H.sy, A[2] / H.sxz];
}
// On the trunk, or the thickest stem it has: on the side of it that is seen the best, where there is enough of it to hold on to.
function _pcTrunk(c, crown, n, like) {
  const H = crown.H, W = crown.wood.attributes.aWood, P = crown.wood.attributes.position, N = crown.wood.attributes.normal, S = c.obj.userData.sits, r0 = S.perch.r * c.obj.scale.x, long = _pcLong(c.obj), rows = [], tries = [];
  if (!W) return null;
  for (let i = 0; i < P.count; i++) {                                          // (its middle at each of its rings, and every 8 cm between them: it is straight there)
    const r = W.getW(i) * H.sxz, j = Math.floor(P.getY(i) * H.sy / 0.08);
    if (r > 0.7 * r0 && P.getY(i) * H.sy < PERCHES.trunk[1] && (!rows[j] || r > rows[j].r)) rows[j] = { r: r, x: P.getX(i) * H.sxz - r * N.getX(i), y: P.getY(i) * H.sy, z: P.getZ(i) * H.sxz - r * N.getZ(i) };
  }
  const all = [], G = _pcLeaves(crown);
  for (const b of rows.filter(Boolean)) {
    const a = all[all.length - 1], k = a && b.y - a.y < 0.6 ? Math.round((b.y - a.y) / 0.08) : 1;
    for (let i = 1; i < k; i++) { const t = i / k; all.push({ r: a.r + t * (b.r - a.r), x: a.x + t * (b.x - a.x), y: a.y + t * (b.y - a.y), z: a.z + t * (b.z - a.z) }); }
    all.push(b);
  }
  all.forEach((q, j) => {
    if (q.y < PERCHES.trunk[0]) return;
    const a = all[Math.max(0, j - 2)], b = all[Math.min(all.length - 1, j + 2)], up = _inUnit([b.x - a.x, b.y - a.y, b.z - a.z], [0, 1, 0]);
    if (up[1] < 0.7) return;                                                   // (another limb there than here)
    for (let i = 0; i < 12; i++) {
      const t = 2 * Math.PI * (i + seatChance(c.seed, n, 9)) / 12, d = [Math.cos(t), Math.sin(t)], out = q.r, lies = [[-0.32, 0], [-0.1, 0.1], [-0.1, -0.1], [0.14, 0.1], [0.14, -0.1], [0.34, 0]].map(([s, w]) => [long * (s * up[0] + 0.15 * d[0] - w * d[1]), long * s * up[1], long * (s * up[2] + 0.15 * d[1] + w * d[0])]);
      const at = [q.x + out * d[0], q.y, q.z + out * d[1]], seen = _pcSides(G, at, lies, new Float32Array(PERCHES.sides));
      tries.push({ at: at, seen: seen, d: d, up: up, worth: _pcWorth(seen) - _pcReach(q.y) + 0.1 * seatChance(c.seed, n, 40 + 12 * j + i) });
    }
  });
  const q = _pcBest(c, n, crown, G, tries, like);
  if (!q) return null;
  const cs = Math.cos(H.rotY), sn = Math.sin(H.rotY);
  return _pcSeat(c, crown, { on: 'trunk', F: _pcYard(H, q.at, new THREE.Vector3()), yaw: critterHeading(-(q.d[0] * cs + q.d[1] * sn), -(q.d[1] * cs - q.d[0] * sn)), lean: S.lean + Math.atan2(q.up[0] * q.d[0] + q.up[2] * q.d[1], q.up[1]),
    sways: [q.at[0] / H.sxz, q.at[1] / H.sy, q.at[2] / H.sxz] });
}
// On the ground, at a plant that is too low to sit in: beside it, or in it, on the side that is seen the best.
function _pcGround(c, p, at, n, like) {
  const S = c.obj.userData.sits, k = c.obj.scale.x, r = Math.max(0.3, p.canopy_m || 0.5) / 2, round = typeof standsRound === 'function' ? standsRound(at, PERCHES.off + r) : { bodies: [], walls: [] }, eye = typeof comeEye === 'function' ? comeEye(c) : null;
  const P = new THREE.Vector3(), past = (x, y, z) => Math.exp(-2.5 * comeHidden(P, { x: x, y: y, z: z }, round)), others = _pcOthers(c);
  let best = null, most = -Infinity;
  for (let i = 0; i < 24; i++) {
    const a = 2 * Math.PI * (i + seatChance(c.seed, n, 9)) / 12, d = i < 12 ? r + 0.06 : 0.5 * r, seen = [];
    P.set(at.x + d * Math.cos(a), at.y, at.z + d * Math.sin(a));
    resolveCritterCollision(P, 0.1); P.y = _goesGround(P.x, P.z) + 0.05;
    for (let j = 0; j < PERCHES.sides; j++) { const b = 2 * Math.PI * j / PERCHES.sides; seen.push(past(PERCHES.off * Math.cos(b), PERCHES.eye - 0.05, PERCHES.off * Math.sin(b))); }
    let worth = like ? -P.distanceTo(like) : _pcWorth(seen) + 0.1 * seatChance(c.seed, n, 20 + i) + (eye ? past(PERCHES.off * eye.x, PERCHES.off * eye.y, PERCHES.off * eye.z) : 0);
    for (const o of others) worth -= Math.max(0, 1 - o.distanceTo(P) / PERCHES.apart);
    if (worth > most) { most = worth; best = { F: P.clone().setY(P.y - 0.05), a: a }; }
  }
  const s = seatChance(c.seed, n, 5) < 0.5 ? -1 : 1;
  return _pcSeat(c, null, { on: 'ground', F: best.F, yaw: critterHeading(-s * Math.sin(best.a), s * Math.cos(best.a)), lean: 0, pitch: S.stands.pitch, foot: S.stands.foot, stands: () => standing(p) });
}
// A seat: `F` where its feet are and `off` from there to the bird's own middle, `yaw` and `lean` how it is turned, and `spot`
// where that middle is now.
function _pcSeat(c, crown, s) {
  const S = c.obj.userData.sits, k = c.obj.scale.x, [f, y] = s.foot || S.legs.foot, a = s.lean, Y = k * (y * Math.cos(a) + f * Math.sin(a)), Z = k * (y * Math.sin(a) - f * Math.cos(a));
  s.off = s.off || new THREE.Vector3(-Z * Math.sin(s.yaw), -Y, -Z * Math.cos(s.yaw)); s.spot = s.F.clone().add(s.off);
  if (crown) { const H = s.H = crown.H, p = crown.p; s.stands = () => vineHostOf(p) === H && standing(p); }
  return s;
}
const _pcP = new THREE.Vector3(), _pcQ = new THREE.Vector3(), _pcN = new THREE.Vector3(), _pcR = new THREE.Quaternion(), _pcT = new THREE.Quaternion();
// Where it is now: the wind has its plant, and its twig gives `dip` m under it.
function _pcNow(s, dip) {
  if (s.herb) { seatNow(s.herb, s.F); s.spot.copy(s.F).add(s.off); return; }
  if (!s.sways) { s.spot.copy(s.F).add(s.off); s.spot.y -= dip; return; }
  const H = s.H, to = windUniforms.uWindDir.value, cs = Math.cos(H.rotY), sn = Math.sin(H.rotY), a = swayNow(s.sways[1], s.sways[0], s.sways[2], MAT_PRESETS.bark.wind, H.x, H.z) * H.sxz, A = _pcP.set(a * (cs * to.x + sn * to.y), 0, a * (cs * to.y - sn * to.x));
  if (!s.twig) { s.spot.copy(s.F).add(s.off).add(A); return; }
  A.add(s.hinge);
  const far = _pcQ.subVectors(s.F, s.hinge), flat = Math.hypot(far.x, far.z);
  _pcR.setFromAxisAngle(_pcN.set(far.z, 0, -far.x).divideScalar(flat || 1), flat > 0.005 ? Math.min(0.25, dip / far.length()) : 0);  // (about where it leaves the wood: down if it is level, over if it stands up)
  s.twig.quaternion.copy(_pcR).multiply(_pcT.setFromAxisAngle(_pcN.set(0, 1, 0), s.yaw));
  s.twig.position.copy(s.spot.copy(s.F).add(s.off).sub(s.hinge)).applyQuaternion(_pcR).add(A);
  s.spot.copy(far.applyQuaternion(_pcR)).add(A).add(s.off);
}
function _pcDrop(s) { if (s && s.twig) { wildlifeGroup.remove(s.twig); s.twig.geometry.dispose(); s.twig = null; } }

// Where it sits at its stop `k`. undefined: it is not known yet, ask again. There is always one: at the worst it is where Python
// has it, and it brings a twig. `like`: it sat there, and something else is drawn now.
function _pcSeatAt(c, k, like, last) {
  const g = c.perch, info = c.obj.userData.critterInfo, stop = info.stops.length ? info.stops[k] : { id: info.onId }, at = c.route[k], S = c.obj.userData.sits, p = stop && S ? _pcPlant(stop.id, at) : null, crown = p && _pcCrown(p);
  let s = null;
  if (p && S.stands && at.y - _goesGround(at.x, at.z) < 0.02) s = _pcGround(c, p, at, g.n, like);
  else if (crown) {
    if (_seatsMay <= 0) return undefined;
    _seatsMay -= SEATS.frame;                                                  // (one of these to a frame)
    s = (S.legs.on === 'trunk' && _pcTrunk(c, crown, g.n, like)) || _pcShoot(c, crown, g.n, like, at.y - crown.H.gy > 0.93 * p.height_m);
  } else if (p) {
    const q = seatFor(c, stop.id, at, 'tip', g.n, null, like);
    if (q === undefined && !last) return undefined;
    if (q) { const F = seatNow(q, new THREE.Vector3()); s = _pcSeat(c, null, { on: q.on, herb: q, F: F, yaw: 2 * Math.PI * seatChance(c.seed, g.n, 5), lean: 0, stands: q.stands }); }
  } else if (stop && stop.id && !last) return undefined;                       // (its plant may yet be built; 0 is nobody's id)
  if (!s) { const till = _wildClock + 1000 * PERCHES.wait; s = { on: 'stop', F: at.clone(), off: new THREE.Vector3(), spot: at.clone(), yaw: null, lean: 0, stands: () => _wildClock < till }; }      // (and it looks again before long)
  g.n++;
  return s;
}

// ── from one to the next ────────────────────────────────────────────────────
function _pcNew(c) {
  const V = () => new THREE.Vector3();
  return { at: 'new', k: c.ri, n: 0, since: 0, seat: null, old: null, sat: 9, s: 0, T: 1, from: V(), v0: V(), was: V(), dt: 1, yaw: 0, pitch: 0, r: c.shadow ? c.shadow.scale.x : 0 };
}
function _pcTakes(c, g, k, s) { _pcDrop(g.old); g.old = g.seat; g.seat = s; g.k = k; c.to = s.spot; }
const _pcPitch = (c, s) => s.pitch ?? (c.obj.userData.perchPitch ?? _PERCH_PITCH) + s.lean;
function _pcSat(c, g) {                  // it has come down
  _pcDrop(g.old); g.old = null; g.at = 'sit'; g.sat = g.since = 0; c.flown = 0;
  c.dwell = _WILD_MOVE.perch.dwell * (0.6 + (c.seed % 40) / 50) * (typeof comeEye === 'function' && comeEye(c) ? GOES_WATCHED : 1);
}
// From where it is, as fast as it is going, and down on to its seat.
function _pcLand(c, g) {
  const o = c.obj;
  g.at = 'land'; g.s = 0; g.from.copy(o.position); g.v0.subVectors(o.position, g.was).divideScalar(Math.max(1e-3, g.dt)).clampLength(0, 4); g.yaw = o.rotation.y; g.pitch = o.rotation.x;
  g.T = Math.max(0.35, Math.min(0.9, 2 * o.position.distanceTo(g.seat.spot) / Math.max(0.5, g.v0.length())));
  if (g.seat.yaw === null) g.seat.yaw = g.yaw;
}

// One bird that perches, one frame. True when it is seen to: it sits, or comes down. In the air it goes as it did (07-wildlife.js).
function perchStep(c, dt, t, now) {
  const o = c.obj, g = c.perch || (c.perch = _pcNew(c));
  if (g.at === 'new') {                  // it is there when somebody first looks; and it is not drawn until it is known where
    const s = _pcSeatAt(c, c.ri, null, now || (g.since += dt) > PERCHES.wait);
    o.visible = !!s; c.shadow.scale.set(s ? g.r : 0, 1, s ? g.r : 0);
    if (!s) return true;
    _pcTakes(c, g, c.ri, s); _pcSat(c, g); g.sat = 9;
    if (s.yaw === null) s.yaw = c.wanderPh;
  }
  if (g.k !== c.ri || !g.seat.stands()) {                                      // it has given that one up (18b-ways.js), or another plant is drawn there
    const same = g.k === c.ri, there = !same && Math.hypot(c.route[c.ri].x - c.pos.x, c.route[c.ri].z - c.pos.z) < PERCHES.lands, s = _pcSeatAt(c, c.ri, same ? g.seat.spot : null, there);
    if (s) { const hops = same && g.at === 'sit' && s.spot.distanceTo(g.seat.spot) > 0.02 && !now; _pcTakes(c, g, c.ri, s); if (hops) { g.was.copy(o.position); _pcLand(c, g); } else if (g.at === 'sit' && s.yaw === null) s.yaw = c.yaw; }
    else if (!same) { c.to = null; return false; }                             // (on its way there, and it asks again)
  }
  if (g.at === 'sit' && (c.dwell -= dt) <= 0) {
    c.dwell = 0.001;
    const k = (c.ri + 1) % c.route.length, s = c.route.length > 1 ? _pcSeatAt(c, k, null, (g.since += dt) > PERCHES.wait) : null;
    if (s) { _pcTakes(c, g, k, s); c.ri = k; c.dwell = 0; g.at = 'air'; g.was.copy(c.pos); g.dt = dt; return false; }
    if (c.route.length < 2) c.dwell = _WILD_MOVE.perch.dwell;                           // (who has one perch has nowhere to fly: V5.33)
  }
  const s = g.seat;
  if (g.at === 'air') {
    _pcNow(s, 0);
    if (Math.hypot(s.spot.x - c.pos.x, s.spot.z - c.pos.z) < PERCHES.lands && !(c.way && c.way.ri === c.ri && c.way.by.length)) _pcLand(c, g);
    else { g.was.copy(o.position); g.dt = dt; return false; }
  }
  const sits = g.at === 'sit';
  g.sat += dt;
  _pcNow(s, sits && s.on !== 'ground' ? _WILD_MOVE.perch.bob * Math.sin(10 * g.sat) * (0.1 + 0.9 * Math.exp(-1.8 * g.sat)) : 0);
  if (sits) {
    c.pos.copy(s.spot); o.rotation.set(_pcPitch(c, s), s.yaw + Math.sin(t * 0.0009 + c.wanderPh) * 0.06, 0);
  } else {
    const u = g.s = now ? 1 : Math.min(1, g.s + dt / g.T), a = u * u * (3 - 2 * u), d = s.yaw - g.yaw;
    c.pos.copy(g.from).lerp(s.spot, a).addScaledVector(g.v0, u * (1 - u) * (1 - u) * g.T);
    o.rotation.set(g.pitch + (_pcPitch(c, s) - g.pitch) * a + PERCHES.flare * Math.sin(Math.PI * u) * u, g.yaw + Math.atan2(Math.sin(d), Math.cos(d)) * a, 0);
    if (u >= 1) _pcSat(c, g);
  }
  o.position.copy(c.pos); c.yaw = o.rotation.y; c._pitch = o.rotation.x; c._prevY = o.position.y;
  const down = g.at === 'sit';
  _wingState(o, !down); flapWings(o, t, down ? 0 : 1, c.wanderPh, !down);
  const S = o.userData.sits;
  if (S) { S.twig.visible = s.on === 'stop'; if (S.stands) { S.stands.mesh.visible = s.on === 'ground'; S.holds.visible = s.on !== 'ground'; } }
  c.shadow.position.set(o.position.x, _goesGround(o.position.x, o.position.z) + 0.02, o.position.z);
  return true;
}

// Every one where it belongs, for a picture (21h-goings.js insectsNow).
function perchesNow() { for (const c of wildlifeCritters) if (c.anim === 'perch') perchStep(c, 0, _wildClock, true); }

if (typeof module !== 'undefined') module.exports = { PERCHES, _pcLeaves, _pcOpen, _pcSides };

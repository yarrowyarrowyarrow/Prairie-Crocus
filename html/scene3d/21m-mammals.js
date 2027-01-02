// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// Design principle P9 (never false precision) and P13 (a garden has to be
// loved) — see docs/DESIGN_PHILOSOPHY.md
//
// ── The night's small animals (V5.49, F119) ─────────────────────────────────
//
// One bat and one mouse stood for all six there are since V2.12: a lump of 240
// facets on two flat plates, and an egg with a cone for a nose, twenty centimetres
// long whoever it was. The shrew in the example yard is six.
//
// Here are two bodies, and Python says what makes one of them a deer mouse, a vole or
// a shrew, or which of the three bats the other is (src/mammal_forms.py; `app.look`):
// how large, how long in the tail and the ear, and its colours, read off photographs.
// Both are built with the insects' kit (21b-insects.js), so all that is plain is one
// drawing in the look every figure wears.
//
//   * **On the ground** (makeGroundMammal): one skin from nose to rump, over stations
//     that say how high its back is, how low its belly and how wide it is there; fur
//     over it; ears, eyes, whiskers, feet and a tail. Its fore legs and its hind legs
//     are two joints, and `mammalSteps` swings them by the ground it covers.
//   * **In the air** (makeBat): a furred body, and to each side a wing of two joints, the
//     arm at the shoulder and the hand at the wrist. The hand turns about its fifth
//     finger, where the two skins meet, so they never part. `batFlies` has it on the
//     wing all night: round its tree, turning as it goes, and never still.
//
// Forms are built nose to −z and feet at y = 0; a mouse in lengths of its head and body,
// a bat in spans of its wings. How large one is drawn is scaleCritterToLife's.

const MAMMAL = {
  swing: 0.75,                           // rad: how far its legs swing, fore and hind against each other
  stride: 0.9,                           // of its own length: the ground it covers between two touches of its fore feet
  eases: 9,                              // 1/s: how fast it comes to a run, and to a stop
  bat: { turn: 2.6, bank: 0.55, climb: 1.5, near: 1.1, dip: 0.7, ahead: 0.35 },      // rad/s it turns; how far it leans into that; m/s up or down; m from a place it takes the next; m it stoops; s of flight it looks ahead
};

// ── small sums ──────────────────────────────────────────────────────────────
// A body by its stations, from nose to rump: [along, back, belly, half its width, how high that is widest (of its height)].
function mmBody(S, cut, more) {
  const n = S.length - 1;
  const val = (k, t) => {                // smoothly through them all
    const x = Math.max(0, Math.min(n, t * n)), i = Math.min(n - 1, Math.floor(x)), f = x - i;
    const a = S[Math.max(0, i - 1)][k], b = S[i][k], c = S[i + 1][k], d = S[Math.min(n, i + 2)][k];
    return b + 0.5 * f * (c - a + f * (2 * a - 5 * b + 4 * c - d + f * (3 * (b - c) + d - a)));
  };
  const mid = (t) => val(2, t) + (val(1, t) - val(2, t)) * val(4, t), m = n * cut;
  return Object.assign({
    t: Array.from({ length: m + 1 }, (_, i) => i / m), at: (t) => [0, mid(t), val(0, t), 0],
    girth: (t) => [Math.max(1e-3, val(3, t)), Math.max(1e-3, val(1, t) - mid(t)), Math.max(1e-3, mid(t) - val(2, t))],
    along: (z) => { let lo = 0, hi = 1; for (let i = 0; i < 18; i++) { const t = (lo + hi) / 2; if (val(0, t) < z) lo = t; else hi = t; } return (lo + hi) / 2; },      // where that is, of its stations
  }, more);
}
const _mmStep = (x, a, b) => { const k = Math.max(0, Math.min(1, (x - a) / (b - a))); return k * k * (3 - 2 * k); };
// Everything drawn with the pen Q goes on to P's sheet, turned and moved as `M` says (an ear is built upright, and a foot flat).
function mmOn(P, Q, M) {
  const from = P.pos.length / 3, v = new THREE.Vector3(), N = new THREE.Matrix3().getNormalMatrix(M), flip = M.determinant() < 0;
  for (let i = 0; i < Q.pos.length; i += 3) {
    v.set(Q.pos[i], Q.pos[i + 1], Q.pos[i + 2]).applyMatrix4(M); P.pos.push(v.x, v.y, v.z);
    v.set(Q.nor[i], Q.nor[i + 1], Q.nor[i + 2]).applyMatrix3(N).normalize(); P.nor.push(v.x, v.y, v.z);
  }
  for (const k of ['col', 'glow', 'shine']) for (const x of Q[k]) P[k].push(x);
  for (let i = 0; i < Q.idx.length; i += 3) P.idx.push(from + Q.idx[i], from + Q.idx[i + (flip ? 2 : 1)], from + Q.idx[i + (flip ? 1 : 2)]);
}
function mmPlace(at, yaw, pitch, roll) {
  return new THREE.Matrix4().compose(new THREE.Vector3(...at), new THREE.Quaternion().setFromEuler(new THREE.Euler(pitch || 0, yaw || 0, roll || 0, 'YXZ')), new THREE.Vector3(1, 1, 1));
}
// A pelt: hairs that lie along its skin, one over the next, each with one face, and that up. `lift`: how much of its length a
// tip stands off; `down`: how far those of its sides hang. (The insects' fur stands on end, as a bee's does.)
function mmPelt(P, o, n, len, wide, colourAt, seed, lift, down) {
  const roll = inDice(seed);
  let widest = 1e-6;
  for (let i = 0; i <= 12; i++) { const [w, h, l] = o.girth(i / 12); widest = Math.max(widest, w + (h + l) / 2); }
  for (let i = 0, tries = 0; i < n && tries < n * 6; tries++) {
    const t = roll(), [w, h, l] = o.girth(t);
    if (roll() * widest > w + (h + l) / 2) continue;
    i++;
    const a = roll() * Math.PI * 2, c = colourAt(t, a);
    if (!c) continue;
    const [p, m] = inOn(o, t, a), [q] = inOn(o, t > 0.975 ? t - 0.02 : t + 0.02, a), k = t > 0.975 ? -1 : 1, back = _inUnit([k * (q[0] - p[0]), k * (q[1] - p[1]), k * (q[2] - p[2])]);
    const across = _inCross(m, back), turn = (roll() - 0.5) * 0.7, hang = down * Math.abs(m[0]);
    const d = _inUnit([back[0] + across[0] * turn + m[0] * lift, back[1] + across[1] * turn + m[1] * lift - hang, back[2] + across[2] * turn + m[2] * lift]);
    const s = _inUnit(_inCross(m, d)), L = len * (0.65 + 0.7 * roll()), b = wide * (0.35 + 0.3 * roll()), f = 0.88 + 0.24 * roll(), r = 0.0015;
    const N = _inUnit([m[0] + (roll() - 0.5) * 0.5, m[1] + (roll() - 0.5) * 0.5, m[2] + (roll() - 0.5) * 0.5]), root = inShade(c, 0.74 * f), tip = inShade(c, 1.1 * f);
    const from = _inPut(P, [p[0] - s[0] * b + m[0] * r, p[1] - s[1] * b + m[1] * r, p[2] - s[2] * b + m[2] * r], N, root, IN_MATT);
    _inPut(P, [p[0] + s[0] * b + m[0] * r, p[1] + s[1] * b + m[1] * r, p[2] + s[2] * b + m[2] * r], N, root, IN_MATT);
    _inPut(P, [p[0] + d[0] * L, p[1] + d[1] * L, p[2] + d[2] * L], N, tip, IN_MATT);
    P.idx.push(from, from + 2, from + 1);
  }
}
// An ear: a thin cup that opens forward, its root at the origin. `point`: how far its tip is drawn out.
function mmEar(P, M, wide, high, inner, outer, rim, point, deep) {
  const Q = inPen(), D = (deep == null ? 0.3 : deep) * wide, T = [0.004, 0.14, 0.3, 0.42, 0.5, 0.56, 0.7, 0.86, 0.996];
  const r = (t) => Math.sin(Math.PI * t);
  inSolid(Q, { t: T, seg: 16,
    at: (t) => [0, high * 0.5, (t < 0.5 ? 0 : wide * 0.07) + D * (1 - r(t) * r(t)), 0], girth: (t) => [wide * 0.5 * r(t), high * 0.5 * r(t)],
    relief: (t, a) => { const up = Math.sin(a), side = Math.abs(Math.cos(a)); return 1 - (point || 0) * side * Math.max(0, up) * 0.55 - 0.3 * side * Math.max(0, -up); },
    colour: (t) => (t < 0.4 ? inner : t < 0.6 ? rim : outer), shine: IN_MATT });
  mmOn(P, Q, M);
}
// An eye in the head `o`, its spark and the dark lid round it.
function mmEye(P, o, t, a, r, C) {
  const [p, n] = inOn(o, t, a), at = (k) => [p[0] + n[0] * k, p[1] + n[1] * k, p[2] + n[2] * k];
  inBall(P, at(-r * 0.62), [r * 1.24, r * 1.24, r * 1.3], C.lid, IN_MATT, 0, 12);
  const c = at(-r * 0.28); inBall(P, c, [r, r, r], C.eye, IN_EYE, 0, 14);
  const u = _inUnit([n[0] * 0.75, n[1] * 0.5 + 0.55, n[2] * 0.6 - 0.4]), q = r * 0.9;
  inBall(P, [c[0] + u[0] * q, c[1] + u[1] * q, c[2] + u[2] * q], [r * 0.24, r * 0.24, r * 0.24], [1, 1, 1], IN_EYE, 0, 6);
}

// ── on the ground ───────────────────────────────────────────────────────────
// Each by its stations, and where its parts are. A mouse stands high behind, a vole is a loaf, a shrew a cigar with a trunk.
const MM_GROUND = {
  mouse: {
    S: [[-0.5, 0.178, 0.146, 0.014, 0.5], [-0.472, 0.212, 0.122, 0.036, 0.5], [-0.425, 0.252, 0.104, 0.062, 0.48], [-0.36, 0.302, 0.094, 0.09, 0.46], [-0.28, 0.33, 0.09, 0.108, 0.45],
        [-0.19, 0.326, 0.084, 0.114, 0.44], [-0.07, 0.342, 0.07, 0.132, 0.42], [0.08, 0.384, 0.056, 0.158, 0.4], [0.22, 0.402, 0.05, 0.176, 0.4], [0.35, 0.372, 0.052, 0.168, 0.4], [0.45, 0.28, 0.066, 0.118, 0.42], [0.5, 0.16, 0.1, 0.03, 0.5]],
    eye: [-0.352, 0.42, 0.031], ears: { at: [0.074, 0.285, -0.245], wide: 0.155, high: 0.185, yaw: 0.6, pitch: -0.22, roll: 0.5, point: 0.1 },
    fore: [0.082, 0.15, -0.13], hind: [0.118, 0.17, 0.27], foot: { fore: 0.05, hind: 0.2, wide: 0.021 }, tail: { r: 0.021, side: 0.16, up: 0.05 }, whisker: 0.24,
    fur: { n: 5600, len: 0.08, wide: 0.0085, lift: 0.15, down: 0.25 }, line: -0.3, haunch: 0.13,
  },
  vole: {
    S: [[-0.5, 0.196, 0.136, 0.028, 0.5], [-0.478, 0.236, 0.106, 0.06, 0.5], [-0.43, 0.288, 0.086, 0.096, 0.47], [-0.36, 0.334, 0.074, 0.13, 0.45], [-0.27, 0.358, 0.066, 0.153, 0.44],
        [-0.16, 0.37, 0.058, 0.17, 0.42], [-0.02, 0.386, 0.048, 0.19, 0.4], [0.13, 0.396, 0.042, 0.204, 0.4], [0.27, 0.382, 0.042, 0.2, 0.4], [0.39, 0.33, 0.046, 0.168, 0.4], [0.47, 0.236, 0.06, 0.105, 0.42], [0.5, 0.15, 0.09, 0.03, 0.5]],
    eye: [-0.385, 0.5, 0.017], ears: { at: [0.106, 0.288, -0.22], wide: 0.085, high: 0.066, yaw: 0.9, pitch: -0.45, roll: 0.55, point: 0 },
    fore: [0.1, 0.12, -0.17], hind: [0.13, 0.13, 0.25], foot: { fore: 0.042, hind: 0.13, wide: 0.02 }, tail: { r: 0.021, side: 0.05, up: 0.02 }, whisker: 0.14,
    fur: { n: 5600, len: 0.095, wide: 0.0095, lift: 0.24, down: 0.3 }, line: -0.5, haunch: 0.06,
  },
  shrew: {
    S: [[-0.5, 0.142, 0.118, 0.0115, 0.5], [-0.455, 0.152, 0.112, 0.017, 0.5], [-0.405, 0.168, 0.1, 0.03, 0.5], [-0.35, 0.196, 0.084, 0.055, 0.48], [-0.28, 0.226, 0.07, 0.082, 0.46],
        [-0.18, 0.244, 0.058, 0.1, 0.44], [-0.04, 0.262, 0.046, 0.116, 0.42], [0.11, 0.274, 0.04, 0.126, 0.4], [0.25, 0.264, 0.04, 0.122, 0.4], [0.37, 0.226, 0.046, 0.1, 0.42], [0.46, 0.17, 0.062, 0.062, 0.45], [0.5, 0.13, 0.09, 0.022, 0.5]],
    eye: [-0.33, 0.62, 0.0115], ears: { at: [0.068, 0.186, -0.2], wide: 0.055, high: 0.04, yaw: 1.1, pitch: -0.3, roll: 0.7, point: 0 },
    fore: [0.066, 0.1, -0.17], hind: [0.082, 0.1, 0.24], foot: { fore: 0.05, hind: 0.14, wide: 0.015 }, tail: { r: 0.021, side: 0.1, up: 0.03 }, whisker: 0.16,
    fur: { n: 5400, len: 0.052, wide: 0.0075, lift: 0.14, down: 0.1 }, line: -0.42, haunch: 0.05,
  },
};

function makeGroundMammal(app) {
  const F = MM_GROUND[app.form] || MM_GROUND.mouse, L = app.look, g = new THREE.Group(), C = {};
  for (const k of ['back', 'side', 'flank', 'belly', 'face', 'nose', 'ear', 'rim', 'foot', 'tail', 'under', 'eye', 'dark', 'pale']) C[k] = inRgb(L[k]);
  C.lid = inRgb('#1d1613');
  const B = mmBody(F.S, 3, { seg: 26 }), zOf = (t) => B.at(t)[2], roll = inDice(app.seed || 5);
  // the thigh stands out of its side
  B.relief = (t, a) => { const z = zOf(t), q = (z - F.hind[2] + 0.01) / 0.13, up = Math.sin(a) + 0.15; return 1 + F.haunch * Math.exp(-q * q - up * up * 3.4); };
  const skin = (t, a) => {
    const up = Math.sin(a), z = zOf(t), head = 1 - _mmStep(z, -0.3, -0.14), line = F.line + head * 0.22 + 0.05 * Math.sin(z * 31 + (Math.cos(a) > 0 ? 0 : 2));
    if (up < line) return L.chin ? inMix(C.belly, C.face, 0.75 * (1 - _mmStep(z, -0.475, -0.42))) : C.belly;
    const side = inMix(C.flank, inMix(C.side, C.face, head), _mmStep(up, line, line + 0.4));
    return inMix(side, C.back, _mmStep(up, 0.5 - 0.1 * head, 0.98) * (1 - 0.35 * head));
  };
  const E = F.eye, te = B.along(E[0]), eyes = [1, -1].map((s) => inOn(B, te, s > 0 ? E[1] : Math.PI - E[1])[0]);
  const P = inPen();
  inSolid(P, Object.assign(B, { colour: (t, a) => (t < 0.03 ? C.nose : inShade(skin(t, a), 0.8)), shine: IN_MATT }));
  const f = F.fur, bare = (t, a) => { const [p] = inOn(B, t, a); return eyes.some((e) => Math.hypot(p[0] - e[0], p[1] - e[1], p[2] - e[2]) < E[2] * 1.35); };
  const hair = (t, a) => {               // grizzled: dark hairs and pale among the rest
    if (bare(t, a)) return null;
    const c = skin(t, a), r = roll();
    return Math.sin(a) < F.line ? inShade(c, 0.9 + 0.16 * r) : r < L.grizzle ? inMix(c, C.dark, 0.55) : r > 1 - L.grizzle ? inMix(c, C.pale, 0.45) : c;
  };
  const headAt = B.along(-0.24), noseAt = B.along(-0.5 + (app.form === 'shrew' ? 0.1 : 0.022));
  mmPelt(P, B, f.n, f.len, f.wide, (t, a) => (t > headAt ? hair(t, a) : null), 11, f.lift, f.down);
  mmPelt(P, B, f.n * 0.6, f.len * 0.5, f.wide * 0.7, (t, a) => (t > noseAt && t <= headAt + 0.03 ? hair(t, a) : null), 23, f.lift, 0);
  // its nose, its eyes and its ears
  const tip = B.at(0), nr = F.S[1][3] * (app.form === 'shrew' ? 0.95 : 0.5);
  inBall(P, [0, tip[1] + nr * 0.25, tip[2] + nr * 0.25], [nr, nr * 0.8, nr * 0.8], C.nose, IN_SILK, 0, 10);
  for (const s of [1, -1]) mmEye(P, B, te, s > 0 ? E[1] : Math.PI - E[1], E[2], C);
  const e = F.ears;
  for (const s of [1, -1]) mmEar(P, mmPlace([e.at[0] * s, e.at[1], e.at[2]], -e.yaw * s, e.pitch, -e.roll * s), e.wide, e.high, C.ear, inShade(C.ear, 0.8), C.rim, e.point);
  // whiskers, pale and dark, out of the sides of its muzzle
  for (const s of [1, -1]) for (let i = 0; i < 9; i++) {
    const t = B.along(-0.478 + 0.02 * (i % 3) + (app.form === 'shrew' ? 0.03 : 0)), [p] = inOn(B, t, (s > 0 ? 0 : Math.PI) + s * (-0.25 + 0.28 * (i / 3 | 0))), w = F.whisker * (0.6 + 0.5 * roll());
    const d = _inUnit([s * (0.9 + 0.2 * roll()), 0.35 * (i / 3 | 0) - 0.25 + 0.2 * roll(), 0.15 + 0.5 * roll()]), q = (m, up) => [p[0] + d[0] * w * m, p[1] + d[1] * w * m + up * w, p[2] + d[2] * w * m];
    inLimb(P, [p, q(0.5, 0.03), q(1, -0.03)], [0.0016, 0.0012, 0.0005], 3, i % 2 ? [0.62, 0.58, 0.52] : [0.12, 0.1, 0.09]);
  }
  // its tail: dark above and pale below, off the rump, down, and along the ground
  const T = F.tail, long = L.tail_long, z0 = 0.455, y0 = F.S[10][2] + 0.075, low = T.r * 0.62;
  const tail = { t: Array.from({ length: 19 }, (_, i) => i / 18), seg: 8, shine: IN_MATT,
    at: (t) => [T.side * Math.sin(t * 2.6) * t, low + (y0 - low) * Math.pow(1 - Math.min(1, t * 1.8), 2) + T.up * Math.pow(Math.max(0, t - 0.55) / 0.45, 2), z0 + long * t, 0],
    girth: (t) => { const r = T.r * (1 - 0.78 * t) * (1 + 0.6 * Math.exp(-t * 14)); return [r, r]; },
    colour: (t, a) => (L.tip && t > 0.86 ? C.dark : Math.sin(a) > 0.1 ? C.tail : C.under) };
  inSolid(P, tail);
  inFur(P, tail, 420 * L.tail_hair, 0.028, 0.005, (t, a) => tail.colour(t, a), 31, 2.6);
  g.add(inMesh(P, 'body'));
  // Its legs, a pair to a joint: fore feet at the shoulder, hind feet at the hip.
  const legs = (at, draw) => {
    const j = new THREE.Group(), Q = inPen(); j.position.set(0, at[1], at[2]);
    for (const s of [1, -1]) draw(Q, s, (x, y, z) => [x * s, y - at[1], z - at[2]]);
    j.add(inMesh(Q, 'legs')); g.add(j); return j;
  };
  const toes = (Q, s, q, x, z, len, n, r) => { for (let i = 0; i < n; i++) { const w = (i - (n - 1) / 2) / n, x1 = x + w * len * 1.5; inLimb(Q, [q(x + w * 0.02, r * 1.1, z), q(x1, r * 1.5, z - len * 0.55), q(x1 * 1.0 + w * len * 0.4, r * 0.8, z - len)], [r, r * 0.85, r * 0.5], 5, C.foot, IN_MATT); } };
  const W = F.foot.wide, [fx, fy, fz] = F.fore, [hx, hy, hz] = F.hind, fl = F.foot.fore, hl = F.foot.hind;
  const fore = legs(F.fore, (Q, s, q) => {
    inLimb(Q, [q(fx - 0.01, fy, fz), q(fx + 0.006, fy * 0.5, fz + 0.035), q(fx, W * 0.9, fz - 0.03), q(fx, W * 0.45, fz - 0.03 - fl * 0.5)], [fy * 0.27, fy * 0.17, W * 0.62, W * 0.6], 8, [inMix(C.belly, C.flank, 0.3), C.foot, C.foot], IN_MATT);
    toes(Q, s, q, fx, fz - 0.03 - fl * 0.5, fl * 0.62, 4, W * 0.24);
  });
  const hind = legs(F.hind, (Q, s, q) => {
    const heel = hz + 0.06, sole = heel - hl * 0.72;
    inLimb(Q, [q(hx - 0.02, hy, hz), q(hx, hy * 0.5, hz + 0.05), q(hx, W * 1.1, heel), q(hx + 0.006, W * 0.5, heel - hl * 0.3), q(hx + 0.012, W * 0.42, sole)], [hy * 0.34, hy * 0.2, W * 0.62, W * 0.62, W * 0.72], 8, [inMix(C.belly, C.flank, 0.3), inMix(C.belly, C.foot, 0.4), C.foot, C.foot], IN_MATT);
    toes(Q, s, q, hx + 0.012, sole, hl * 0.3, 5, W * 0.26);
  });
  g.userData.long = { x: 2 * F.S[8][3], z: 1 };
  g.userData.turns = [fore, hind];
  g.userData.run = { fore: fore, hind: hind, at: 0, on: 0, hop: L.hop, pace: L.pace, x: null, z: null };
  g.userData.anim = 'ground';
  return g;
}

// A frame of it on the ground: how high it is over its feet, by the way it has come since the last one (m).
function mammalSteps(o, dt) {
  const r = o.userData.run, p = o.position;
  if (!r) return 0;
  const far = r.x === null ? 0 : Math.hypot(p.x - r.x, p.z - r.z) / o.scale.x;
  r.x = p.x; r.z = p.z;
  r.on += ((far > 1e-4 ? 1 : 0) - r.on) * Math.min(1, dt * MAMMAL.eases);
  r.at = (r.at + Math.min(0.4, far / MAMMAL.stride)) % 1;
  const a = Math.sin(r.at * Math.PI * 2) * MAMMAL.swing * r.on;
  r.fore.rotation.x = a; r.hind.rotation.x = -a * 0.8;
  return Math.max(0, Math.sin(r.at * Math.PI * 2 + 0.9)) * r.hop * r.on * o.scale.x;
}

// ── in the air ──────────────────────────────────────────────────────────────
// A wing from its shoulder, in spans of both: [out, up, back] of each joint, and of each finger's tip.
const MM_WING = { elbow: [0.1, 0.014, 0.05], wrist: [0.212, 0.002, -0.05], third: [0.472, -0.012, 0.014], fourth: [0.378, -0.008, 0.124], fifth: [0.232, -0.004, 0.16] };
const _mmLerp = (a, b, k) => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];

// A skin between `f(u, v)`'s four sides, with a face to either side: `over` the colour of the one that looks up, `under` of the other.
function mmSkin(P, f, nu, nv, over, under) {
  const at = (i, j) => f(Math.max(0, Math.min(1, i / nu)), Math.max(0, Math.min(1, j / nv))), tint = (c, u, v) => (typeof c === 'function' ? c(u, v) : c);
  for (const face of [1, -1]) {
    const from = P.pos.length / 3;
    let way = 0;
    for (let i = 0; i <= nu; i++) for (let j = 0; j <= nv; j++) {
      const n = _inUnit(_inCross(_inSub(at(i + 0.5, j), at(i - 0.5, j)), _inSub(at(i, j + 0.5), at(i, j - 0.5)))), s = (n[1] < 0 ? -1 : 1) * face;
      if (i === 1 && j === 1) way = n[1] < 0 ? -face : face;
      _inPut(P, at(i, j), [n[0] * s, n[1] * s, n[2] * s], tint(face > 0 ? over : under, i / nu, j / nv), IN_SKIN);
    }
    for (let i = 0; i < nu; i++) for (let j = 0; j < nv; j++) {
      const a = from + i * (nv + 1) + j, b = a + 1, c = a + nv + 1, d = c + 1;
      if (way > 0) P.idx.push(a, c, b, b, c, d); else P.idx.push(a, b, c, b, d, c);
    }
  }
}
const IN_SKIN = [0.62, 0];
// By night a bat is black before a black sky, and nobody would find it: it has more light of its own than the rest, as if the
// moon were on it, and with less of its colour, as all is by the moon.
function mmMoonlit(P) {
  const G = P.glow;
  if (typeof sceneNight !== 'undefined' && sceneNight) for (let i = 0; i < G.length; i += 3) {
    const grey = 0.3 * G[i] + 0.59 * G[i + 1] + 0.11 * G[i + 2];
    [[0.94, 0.012], [1, 0.013], [1.16, 0.018]].forEach(([moon, least], k) => { G[i + k] = 1.9 * (0.4 * G[i + k] + 0.6 * moon * grey) + least; });
  }
  return P;
}

function makeBat(app) {
  const L = app.look, g = new THREE.Group(), b = L.body, C = {}, W = MM_WING;
  for (const k of ['fur', 'tip', 'belly', 'face', 'ear', 'skin', 'bone']) C[k] = inRgb(L[k]);
  C.eye = inRgb('#0b0908'); C.lid = inShade(C.face, 0.7);
  const B = mmBody([[-0.5, 0.03, -0.035, 0.025, 0.5], [-0.465, 0.075, -0.07, 0.065, 0.48], [-0.41, 0.105, -0.095, 0.095, 0.48], [-0.33, 0.165, -0.115, 0.135, 0.46], [-0.24, 0.165, -0.12, 0.145, 0.45], [-0.15, 0.15, -0.135, 0.145, 0.45],
    [-0.02, 0.19, -0.19, 0.195, 0.46], [0.14, 0.185, -0.19, 0.2, 0.46], [0.3, 0.145, -0.15, 0.155, 0.46], [0.43, 0.085, -0.09, 0.09, 0.48], [0.5, 0.03, -0.035, 0.025, 0.5]].map(([z, t, u, w, m]) => [z * b, t * b, u * b, w * b, m]), 3, { seg: 20 });
  const zOf = (t) => B.at(t)[2] / b, roll = inDice(app.seed || 9);
  const coat = (t, a) => { const up = Math.sin(a); return inMix(C.belly, C.fur, _mmStep(up, -0.45, 0.15)); };
  const P = inPen();
  inSolid(P, Object.assign(B, { colour: (t, a) => (zOf(t) < -0.37 ? C.face : inShade(coat(t, a), 0.75)), shine: IN_MATT }));
  mmPelt(P, B, 3400, 0.13 * b, 0.018 * b, (t, a) => { const z = zOf(t); if (z < -0.37 + 0.03 * Math.sin(a * 3)) return null; const c = coat(t, a); return roll() < 0.4 ? inMix(c, C.tip, 0.5) : c; }, 13, 0.34, 0.15);
  if (L.frost) mmPelt(P, B, 900 * L.frost, 0.15 * b, 0.014 * b, (t, a) => (Math.sin(a) > 0.05 + 0.35 * roll() && zOf(t) > -0.28 ? inMix(C.fur, C.tip, 0.3 + 0.5 * roll()) : null), 41, 0.4, 0.15);
  const te = B.along(-0.4 * b);
  for (const s of [1, -1]) {
    mmEye(P, B, te, s > 0 ? 0.55 : Math.PI - 0.55, 0.028 * b, C);
    mmEar(P, mmPlace([0.085 * b * s, 0.1 * b, -0.285 * b], -0.5 * s, -0.25, -0.42 * s), L.ear_wide * b, L.ear_high * b, C.ear, inShade(C.ear, 0.85), inShade(C.ear, 1.25), 0.5, 0.35);
    inBall(P, [0.014 * b * s, 0.012 * b, -0.502 * b], [0.016 * b, 0.014 * b, 0.014 * b], inShade(C.face, 0.7), IN_SILK, 0, 6);          // the two halves of its nose
  }
  // its legs, the tail between them, and the skin from the one to the other
  const end = 0.47 * b, ankle = [0.072, -0.006, end + 0.03], tailAt = [0, -0.008, end + L.tail], skins = [(u, v) => inMix(C.fur, C.skin, 0.25 + 0.75 * _mmStep(u, 0, 0.4)), (u, v) => inMix(C.belly, C.skin, 0.35 + 0.65 * _mmStep(u, 0, 0.45))];
  for (const s of [1, -1]) {
    const A = [ankle[0] * s, ankle[1], ankle[2]];
    inLimb(P, [[0.02 * s, -0.004, end - 0.06 * b], [0.054 * s, 0.003, end + 0.002], A], [0.0075, 0.0045, 0.003], 6, inMix(C.fur, C.bone, 0.5), IN_MATT);
    for (let i = 0; i < 4; i++) inLimb(P, [A, [A[0] + s * (0.003 * i - 0.002), A[1] - 0.003, A[2] + 0.015 - 0.001 * i]], [0.0018, 0.0008], 4, C.bone, IN_MATT);
    mmSkin(P, (u, v) => { const in0 = [0.004 * s, 0, end - 0.02], q = _mmLerp(in0, A, v), e = _mmLerp(tailAt, [A[0], A[1], A[2] + 0.004], v); e[2] -= Math.sin(Math.PI * v) * 0.01; const p = _mmLerp(q, e, u); p[1] += 0.004 * Math.sin(Math.PI * u) * Math.sin(Math.PI * v); return p; }, 5, 4, skins[0], skins[1]);
  }
  inLimb(P, [[0, 0, end - 0.02], _mmLerp([0, 0.002, end - 0.02], tailAt, 0.5), tailAt], [0.0055, 0.003, 0.0012], 5, C.bone, IN_MATT);
  g.add(inMesh(mmMoonlit(P), 'body'));
  // A wing to each side: the arm turns at the shoulder, and the hand on it at the wrist.
  const over = (u, v) => inShade(C.skin, 0.94 + 0.1 * Math.sin(u * 9 + v * 5)), under = (u, v) => inShade(inMix(C.skin, C.bone, 0.3), 0.96 + 0.1 * Math.sin(u * 7 - v * 6));
  const wings = [], hands = [];
  for (const s of [1, -1]) {
    const at = (q) => [q[0] * s, q[1], q[2]], pivot = new THREE.Group(), A = inPen(), H = inPen(), hung = [0.022, -0.004, end + 0.036 + 0.15 * b];
    pivot.position.set(0.024 * s, 0.3 * 0.19 * b, -0.15 * b);
    const bow = (p, u, v, k) => { p[1] += k * Math.sin(Math.PI * u) * Math.sin(Math.PI * v); return at(p); }, root = [0.002, 0, 0];
    const front = (v) => (v < 0.5 ? _mmLerp(W.wrist, W.elbow, v * 2) : _mmLerp(W.elbow, root, v * 2 - 1));
    mmSkin(A, (u, v) => { const e = _mmLerp(W.fifth, hung, v), k = Math.sin(Math.PI * v); e[2] -= 0.034 * k; e[1] += 0.004 * k; return bow(_mmLerp(front(v), e, u), u, v, 0.016); }, 6, 8, (u, v) => inMix(over(u, v), C.fur, 0.6 * _mmStep(v, 0.72, 1)), (u, v) => inMix(under(u, v), C.belly, 0.6 * _mmStep(v, 0.72, 1)));
    mmSkin(A, (u, v) => { const k = _mmLerp(root, W.wrist, v), e = v < 0.5 ? _mmLerp(root, W.elbow, v * 2) : _mmLerp(W.elbow, W.wrist, v * 2 - 1); k[2] += 0.012 * Math.sin(Math.PI * v); return bow(_mmLerp(k, e, u), u, v, 0.004); }, 3, 6, over, under);
    inLimb(A, [at(root), at(W.elbow), at(W.wrist)], [0.0095, 0.0062, 0.0048], 7, [inMix(C.fur, C.bone, 0.4), C.bone], IN_MATT);
    inLimb(A, [at(W.wrist), at(_mmLerp(W.wrist, W.fifth, 0.5)), at(W.fifth)], [0.0036, 0.0024, 0.0012], 5, C.bone, IN_MATT);
    inLimb(A, [at(W.wrist), at([W.wrist[0] - 0.004, 0.006, W.wrist[2] - 0.014]), at([W.wrist[0] + 0.002, 0.005, W.wrist[2] - 0.024])], [0.0032, 0.0026, 0.001], 5, C.bone, IN_MATT);      // its thumb
    for (const [a, c, sag] of [[W.third, W.fourth, 0.16], [W.fourth, W.fifth, 0.14]]) mmSkin(H, (u, v) => bow(_mmLerp(W.wrist, _mmLerp(a, c, v), Math.max(0.02, u) * (1 - sag * Math.sin(Math.PI * v) * u)), u, v, 0.012), 6, 5, over, under);
    for (const f of [W.third, W.fourth]) { const m = _mmLerp(W.wrist, f, 0.45); m[1] += 0.006; inLimb(H, [at(W.wrist), at(m), at(f)], [0.0042, 0.0026, 0.001], 5, C.bone, IN_MATT); }
    // the hand hangs on its fifth finger, along which the two skins meet
    const along = new THREE.Vector3(...at(W.fifth)).sub(new THREE.Vector3(...at(W.wrist))).normalize(), out = new THREE.Vector3(1, 0, 0).addScaledVector(along, -along.x).normalize();
    const M = new THREE.Matrix4().makeBasis(out, new THREE.Vector3().crossVectors(along, out), along).setPosition(...at(W.wrist)), seat = new THREE.Group(), hand = new THREE.Group(), K = inPen();
    mmOn(K, H, M.clone().invert());
    seat.applyMatrix4(M); seat.add(hand); hand.add(inMesh(mmMoonlit(K), 'hand'));
    pivot.add(inMesh(mmMoonlit(A), 'arm'), seat); g.add(pivot);
    wings.push({ pivot, sign: s }); hands.push({ pivot: hand, sign: s });
  }
  Object.assign(g.userData, { wings, hands, turns: hands.map((h) => h.pivot), flap: { base: -0.55, amp: 1.3, speed: 0.05, skew: 0.44, hold: 0.16 }, long: { x: 1, z: b }, anim: 'flier', flies: 'bat' });
  return g;
}

// A frame of a bat. It does not stop, hang in the air or turn on the spot: it flies on, and its round bends its way.
function batFlies(c, dt, t) {
  const o = c.obj, M = MAMMAL.bat, R = c.route, p = c.pos, ph = c.wanderPh, pace = 2.3 + 0.7 * c.speed;
  if (!o.userData.hands || !R.length) return false;
  const w = c.wing || (c.wing = { yaw: critterHeading(R[1 % R.length].x - p.x, R[1 % R.length].z - p.z), lean: 0, up: 0, was: null });
  let to = R[c.ri % R.length];
  if (Math.hypot(to.x - p.x, to.z - p.z) < M.near + pace * M.ahead) { c.ri = (c.ri + 1) % R.length; to = R[c.ri]; }
  const aim = (typeof critterAim === 'function' && critterAim(c, to, dt)) || to, off = critterHeading(aim.x - p.x, aim.z - p.z) - w.yaw;
  const rate = Math.max(-M.turn, Math.min(M.turn, 3.2 * Math.atan2(Math.sin(off), Math.cos(off)))) + 0.5 * Math.sin(t * 0.0029 + ph) + 0.4 * Math.sin(t * 0.0067 + 2.1 * ph);
  w.yaw += rate * dt;
  p.x -= Math.sin(w.yaw) * pace * dt; p.z -= Math.cos(w.yaw) * pace * dt;
  const stoop = Math.pow(Math.max(0, Math.sin(t * 0.0011 + 3 * ph)), 6), want = aim.y + 0.25 * Math.sin(t * 0.0021 + ph) - M.dip * stoop;      // (after a moth, now and then)
  const y = p.y; w.v = (w.v || 0) + (Math.max(-M.climb, Math.min(M.climb, 1.6 * (want - y))) - (w.v || 0)) * Math.min(1, 5 * dt); p.y += w.v * dt;
  if (typeof resolveCritterCollision === 'function') resolveCritterCollision(p, c.bodyR, aim);
  p.y = Math.max(p.y, _goesGround(p.x, p.z) + 1.2);
  const ease = Math.min(1, 6 * dt);
  w.lean += (M.bank * rate / M.turn - w.lean) * ease; w.up += ((dt > 0 ? Math.atan2(p.y - y, pace * dt) : w.up) - w.up) * ease;
  o.position.copy(p); o.rotation.set(w.up, w.yaw, w.lean);
  flapWings(o, t, Math.max(0.5, typeof beatGain === 'function' ? beatGain(c, t) : 1), ph, true);
  // The hand comes after the arm: it hangs as the wing is lifted, and is spread as it comes down.
  const f = o.userData.flap, now = o.userData.wings[0].pivot.rotation.z * o.userData.wings[0].sign;
  if (dt > 0 && w.was !== null) { const k = Math.max(-1, Math.min(1, (now - w.was) / dt / (f.amp * f.speed * 1000))); for (const h of o.userData.hands) h.pivot.rotation.z = -h.sign * k * (k > 0 ? 1.7 : 0.5); }
  w.was = now;
  if (c.shadow) c.shadow.position.set(p.x, _goesGround(p.x, p.z) + 0.02, p.z);
  return true;
}

function makeMammal(app) { return app.form === 'bat' ? makeBat(app) : makeGroundMammal(app); }

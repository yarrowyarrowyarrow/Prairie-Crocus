// Prices of the first increment's parts, built with the kit's own functions
// (html/scene3d/15j-byhand.js, read and evaluated here; nothing in the
// repository is changed). These are prices at the detail the design asks for,
// not the models themselves.
const fs = require('fs');
const S3D = '/home/user/Prairie-Crocus/html/scene3d/';
const STUBS = `
const THREE = { Color: class { constructor(a, b, c) {
    if (typeof a === 'string') { const n = parseInt(a.slice(1), 16);
      this.r = (n >> 16 & 255) / 255; this.g = (n >> 8 & 255) / 255; this.b = (n & 255) / 255; }
    else { this.r = a; this.g = b; this.b = c; } } }, Matrix4: class {}, Vector3: class {} };
function mulberry32(a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0;
  let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
  return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
`;
const code = STUBS + fs.readFileSync(S3D + '15j-byhand.js', 'utf8') + `
const tris = (B) => (B.leaf.idx.length + B.pig.idx.length + B.fuzz.idx.length) / 3;
const price = (name, make) => { const out = [];
  for (const lod of [2, 1]) { const B = handPen(lod); make(B, mulberry32(11)); out.push(tris(B)); }
  console.log(name.padEnd(70) + ' whole ' + String(out[0]).padStart(6) + '   light ' + String(out[1]).padStart(5));
  return out; };
const W = handRgb('#f4f2ea'), G = handRgb('#6f8a4c'), Y = handRgb('#d8a020'), K = handRgb('#131111'),
      R = handRgb('#8a2a22'), BR = handRgb('#6a4a34'), SIL = handRgb('#c9cacd'), DK = handRgb('#2a2224');

// A chokecherry's flower: five round petals, a gold ring, stamens on the whole one.
function flower(B, o, ax, d) {
  const r = d / 2;
  for (let k = 0; k < 5; k++) { const f = handRing(ax, k * 1.2566 + 0.3, 1.3);
    handSheet(B.pig, o, f.t, f.n, { len: r, wid: r * 0.95, rows: B.n(3, 1), cols: B.n(2, 1),
      profile: (x) => (x < 0.55 ? 0.35 + 0.65 * Math.sin(1.5708 * x / 0.55) : 0.5 + 0.5 * Math.sqrt(Math.max(0, 1 - Math.pow((x - 0.55) / 0.45, 2)))),
      bend: [0, 0.2], cup: 0.3, col: () => handLit(W, 0.8) }); }
  if (B.whole()) handLathe(B.pig, o, ax, [[0, r * 0.1], [r * 0.08, r * 0.24], [r * 0.14, 0]], 6, () => handLit(Y, 0.2));
  if (B.whole()) for (let i = 0; i < 8; i++) { const f = handRing(ax, i * 2.39996, 0.55);
    handTube(B.pig, [o, _hdAdd(o, _hdMul(f.t, r * 0.6))], r * 0.035, 3, handLit(W, 0.4), 2); }
}
function blossomRaceme(B, rnd, n) {
  const ax = handPath([0, 0, 0], [0, 1, 0], [0, 0.8, -0.6], 0.09, B.n(6, 3), 1.4);
  handTube(B.pig, ax, 0.0009, B.n(4, 3), handLit(G, 0.15));
  for (let j = 0; j < n; j++) {
    const k = 0.1 + 0.9 * j / n, q = handAlong(ax, k), f = handRing(q.dir, j * 2.39996, 1.2);
    const end = _hdAdd(q.at, _hdMul(f.t, 0.011));
    if (B.whole()) handTube(B.pig, [q.at, end], 0.0004, 3, handLit(G, 0.15));
    if (k > 0.86) handLathe(B.pig, end, f.t, handEgg(0.005, 0.0022, B.n(3, 2), 1, 0.7), B.n(5, 4), () => handLit(W, 0.5));
    else flower(B, end, f.t, 0.011);
  }
}
price('chokecherry raceme in blossom: 40 flowers round an axis, buds at the tip', (B, rnd) => blossomRaceme(B, rnd, 40));
price('the same with 30 flowers', (B, rnd) => blossomRaceme(B, rnd, 30));

function berry(B, o, ax, r, col, glint) {
  handLathe(B.pig, o, ax, handEgg(r * 2, r, B.n(7, 3), 1, 0.55), B.n(10, 5),
            (k, a) => handLit(glint && k > 0.25 && k < 0.45 && a > 0.6 && a < 1.9 ? handMix(col, W, 0.8) : col, 0.1));
}
function fruitRaceme(B, rnd, n) {
  const ax = handPath([0, 0, 0], [0, 1, 0], [0, 1, 0], 0.08, B.n(5, 3), 1);
  handTube(B.pig, ax, 0.0008, B.n(4, 3), handLit(R, 0.15));
  for (let j = 0; j < n; j++) {
    const q = handAlong(ax, 0.15 + 0.85 * (j + 0.3 * rnd()) / n), f = handRing(q.dir, j * 2.39996, 1.1);
    const end = _hdAdd(q.at, _hdMul(f.t, 0.007));
    handTube(B.pig, [q.at, end], 0.00035, 3, handLit(R, 0.15));
    berry(B, end, f.t, 0.004, j % 4 === 0 ? R : K, true);
  }
}
price('chokecherry raceme in fruit: 14 berries on stalks, a glint each', (B, rnd) => fruitRaceme(B, rnd, 14));
price('the same with 9 berries (a sparse one)', (B, rnd) => fruitRaceme(B, rnd, 9));

// A pussy willow's twig: 28 cm, nine catkins sitting on it out of dark scales.
function catkin(B, o, ax, len, rad, stage, rnd) {
  handLathe(B.pig, o, ax, handEgg(len, rad, B.n(7, 3), 0.85, 0.75), B.n(8, 5), () => handLit(SIL, 0.35));
  handSheet(B.pig, o, ax, _hdPerp(ax), { len: len * 0.35, wid: rad * 1.6, rows: B.n(2, 1), cols: B.n(2, 1), cup: 0.9,
                                           col: () => handLit(DK, 0.1) });
  if (B.whole()) for (let j = 0; j < 6; j++) {
    const r = handRing(ax, j * 1.047, 1.5708).r, pts = [];
    for (let i = 0; i <= 4; i++) { const v = 0.08 + 0.84 * i / 4;
      pts.push(_hdAdd(_hdAdd(o, _hdMul(ax, len * v)), _hdMul(r, rad * Math.sin(Math.PI * Math.pow(v, 0.85))))); }
    handFringe(B.fuzz, pts, r, rad * 0.6, handLit(SIL, 0.9), handRun(HAND_SILK, 0.3, rnd()), 0.6);
  }
  if (stage === 'flower' && B.whole()) for (let i = 0; i < 14; i++) {
    const v = 0.15 + 0.7 * rnd(), f = handRing(ax, i * 2.39996, 1.5), at = _hdAdd(o, _hdMul(ax, len * v));
    handTube(B.pig, [at, _hdAdd(at, _hdMul(f.t, rad * 1.8))], rad * 0.05, 3, handLit(Y, 0.4), 2); }
}
function willowTwig(B, rnd, stage) {
  const pts = handPath([0, 0, 0], [0, 1, 0], [0, 0.95, -0.3], 0.28, B.n(7, 3), 1);
  handTube(B.pig, pts, (k) => 0.0019 * (1 - 0.45 * k), B.n(5, 3), handLit(BR, 0.1), 1);
  for (let j = 0; j < 9; j++) {
    const q = handAlong(pts, 0.12 + 0.86 * j / 8), f = handRing(q.dir, j * 2.39996, 0.35);
    catkin(B, q.at, f.t, stage === 'flower' ? 0.03 : 0.013, stage === 'flower' ? 0.007 : 0.0045, stage, rnd);
  }
}
price('pussy willow twig, 28 cm, nine silver buds with their dark scales', (B, rnd) => willowTwig(B, rnd, 'bud'));
price('the same with the catkins open (stamens out on the whole one)', (B, rnd) => willowTwig(B, rnd, 'flower'));
`;
eval(code);

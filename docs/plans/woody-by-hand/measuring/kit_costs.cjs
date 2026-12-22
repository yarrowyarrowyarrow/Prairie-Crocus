// What the hand kit's primitives cost for woody PARTS, counted by the kit's own
// functions (html/scene3d/15j-byhand.js), read and evaluated here, nothing changed.
// The settings are the ones the made herbs use (15k-crocus.js, 15x-bearberry.js);
// these are prices, not designs.
const fs = require('fs');
const S3D = '/home/user/Prairie-Crocus/html/scene3d/';
const STUBS = `
const THREE = { Color: class { constructor(a, b, c) {
    if (typeof a === 'string') { const n = parseInt(a.slice(1), 16);
      this.r = (n >> 16 & 255) / 255; this.g = (n >> 8 & 255) / 255; this.b = (n & 255) / 255; }
    else { this.r = a; this.g = b; this.c = c; } } }, Matrix4: class {}, Vector3: class {} };
function mulberry32(a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0;
  let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
  return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
let DIED = false; function diedBack() { return DIED; }
`;
const code = STUBS + fs.readFileSync(S3D + '15j-byhand.js', 'utf8') + fs.readFileSync(S3D + '15x-bearberry.js', 'utf8') + `
const count = (B) => { let t = 0, v = 0, bytes = 0; const per = { leaf: 44, pig: 52, fuzz: 60 };
  for (const k of ['leaf', 'pig', 'fuzz']) { t += B[k].idx.length / 3; v += B[k].pos.length / 3; bytes += B[k].pos.length / 3 * per[k] + B[k].idx.length * 4; }
  return { tris: t, verts: v, kB: Math.round(bytes / 1024), leaf: B.leaf.idx.length / 3, pig: B.pig.idx.length / 3, fuzz: B.fuzz.idx.length / 3 }; };
const price = (name, make) => { const out = {};
  for (const lod of [2, 1]) { const B = handPen(lod); make(B, mulberry32(11)); out[lod === 2 ? 'whole' : 'light'] = count(B); }
  console.log(name.padEnd(64) + ' whole ' + String(out.whole.tris).padStart(6) + ' tris (leaf ' + out.whole.leaf + ', pig ' + out.whole.pig + ', fuzz ' + out.whole.fuzz + ')   light ' + out.light.tris);
  return out; };
const W = handRgb('#f4f2ea'), G = handRgb('#6f8a4c'), Y = handRgb('#d8c040'), K = handRgb('#131111'), R = handRgb('#8a2a22'), BR = handRgb('#6a4a34'), SIL = handRgb('#c9cacd');

console.log('--- the bearberry as made (0.15 m tall; the plan says its width), every stage ---');
for (const stage of ['leaf', 'flower', 'green', 'fruit', 'rest']) {
  const m = HAND_MODELS['arctostaphylos uva-ursi'], o = {};
  for (const lod of [2, 1]) { const B = handPen(lod); m.build(B, { stage, v: 0, H: 0.15, W: 0.9, rnd: mulberry32(1013) }); o[lod] = count(B); }
  console.log(('bearberry ' + stage).padEnd(64) + ' whole ' + String(o[2].tris).padStart(6) + ' tris, ' + o[2].verts + ' verts, ' + o[2].kB + ' kB   light ' + o[1].tris);
}

console.log('--- one part, priced with the kit ---');
// a simple leaf as handLeaf makes it by default, and toothed
price('simple leaf, handLeaf defaults (rows 8, cols 4)', (B) => handLeaf(B, [0, 0, 0], [0, 0.3, 1], [0, 1, 0], { len: 0.07, wid: 0.045, stalk: 0.012 }));
price('toothed leaf, 14 teeth a side (a saskatoon, a birch)', (B) => handLeaf(B, [0, 0, 0], [0, 0.3, 1], [0, 1, 0], { len: 0.07, wid: 0.045, stalk: 0.012, teeth: 14 }));
price('cheap leaf (rows 4, cols 2: the bearberry\\'s)', (B) => handLeaf(B, [0, 0, 0], [0, 0.3, 1], [0, 1, 0], { len: 0.04, wid: 0.025, stalk: 0.006, rows: 4, cols: 2 }));
price('least leaf (rows 2, cols 1)', (B) => handLeaf(B, [0, 0, 0], [0, 0.3, 1], [0, 1, 0], { len: 0.04, wid: 0.025, stalk: 0, rows: 2, cols: 1 }));
// a leafy twig tip: 12 cm of twig, 7 alternate leaves
const twig = (B, rnd, leafOpt) => { const pts = handPath([0, 0, 0], [0, 1, 0.2], [0.3, 1, 0.5], 0.12, B.n(5, 2), 1);
  handTube(B.pig, pts, (k) => 0.0016 * (1 - 0.5 * k), B.n(5, 3), handLit(BR, 0.1));
  handLeaves(B, pts, { n: 7, from: 0.15, to: 1, lean: 1.0, leaf: () => leafOpt }, rnd); };
price('leafy twig tip: 12 cm twig + 7 leaves (rows 4, cols 2)', (B, rnd) => twig(B, rnd, { len: 0.05, wid: 0.03, stalk: 0.008, rows: 4, cols: 2 }));
price('leafy twig tip: 12 cm twig + 7 leaves (defaults 8 x 4)', (B, rnd) => twig(B, rnd, { len: 0.05, wid: 0.03, stalk: 0.008 }));
// a five-petalled blossom
const blossom = (B, o, ax, d, rnd, stamens) => { const r = d / 2;
  for (let k = 0; k < 5; k++) { const f = handRing(ax, k * 1.2566 + 0.3, 1.25);
    handSheet(B.pig, o, f.t, f.n, { len: r, wid: r * 0.85, rows: B.n(3, 1), cols: B.n(2, 1), profile: handOutline(0.6, 0.3, 0.6, 0.9), bend: [0, 0.25], cup: 0.3, col: () => handLit(W, 0.8) }); }
  for (let k = 0; k < 5; k++) { const f = handRing(ax, k * 1.2566 + 0.93, 1.5);
    handSheet(B.pig, o, f.t, f.n, { len: r * 0.45, wid: r * 0.3, rows: 1, cols: 1, col: () => handLit(G, 0.3) }); }
  handLathe(B.pig, o, ax, [[0, r * 0.12], [r * 0.1, r * 0.2], [r * 0.16, 0]], B.n(6, 4), () => handLit(Y, 0.2));
  if (B.whole()) for (let i = 0; i < stamens; i++) { const f = handRing(ax, i * 2.39996, 0.5);
    handTube(B.pig, [o, _hdAdd(o, _hdMul(f.t, r * 0.5))], r * 0.03, 3, handLit(Y, 0.3), 2); } };
price('five-petalled blossom, 15 stamens (whole) / none (light)', (B, rnd) => blossom(B, [0, 0, 0], [0, 1, 0], 0.012, rnd, 15));
price('five-petalled blossom, 5 stamens', (B, rnd) => blossom(B, [0, 0, 0], [0, 1, 0], 0.012, rnd, 5));
const raceme = (B, rnd, n, stamens) => { const ax = handPath([0, 0, 0], [0.2, 1, 0], [0.6, 0.6, 0], 0.09, B.n(6, 3), 1);
  handTube(B.pig, ax, 0.0008, 3, handLit(G, 0.15));
  for (let j = 0; j < B.n(n, Math.ceil(n / 3)); j++) { const q = handAlong(ax, 0.1 + 0.9 * j / n), f = handRing(q.dir, j * 2.39996, 1.1), end = _hdAdd(q.at, _hdMul(f.t, 0.008));
    handTube(B.pig, [q.at, end], 0.0004, 3, handLit(G, 0.15)); blossom(B, end, f.t, 0.012, rnd, stamens); } };
price('raceme of 30 such blossoms (a chokecherry\\'s), 15 stamens each', (B, rnd) => raceme(B, rnd, 30, 15));
price('raceme of 30 blossoms, 5 stamens each', (B, rnd) => raceme(B, rnd, 30, 5));
price('raceme of 12 blossoms (a saskatoon\\'s), 5 stamens each', (B, rnd) => raceme(B, rnd, 12, 5));
// a catkin: a pussy willow's, in fur
price('catkin in fur: egg (8 rings, 8 sides) + 8 fringes of silk + scale', (B, rnd) => {
  handLathe(B.pig, [0, 0, 0], [0, 1, 0], handEgg(0.02, 0.006, B.n(8, 3), 0.9, 0.8), B.n(8, 5), () => handLit(SIL, 0.3));
  handSheet(B.pig, [0, 0, 0], [0.3, 1, 0], [1, 0, 0], { len: 0.006, wid: 0.006, rows: 2, cols: 2, col: () => handLit(BR, 0.1) });
  if (B.whole()) for (let j = 0; j < 8; j++) { const r = _hdTurn([1, 0, 0], [0, 1, 0], j * 0.785), pts = [];
    for (let i = 0; i <= 4; i++) { const v = 0.06 + 0.86 * i / 4; pts.push([r[0] * 0.005 * Math.sin(Math.PI * v), 0.02 * v, r[2] * 0.005 * Math.sin(Math.PI * v)]); }
    handFringe(B.fuzz, pts, r, 0.004, handLit(SIL, 0.9), handRun(HAND_SILK, 0.3, rnd()), 0.9); } });
// a catkin with its scales: a birch's or an alder's hanging tassel
price('hanging catkin: core tube + 60 scales (rows 1, cols 1)', (B, rnd) => { const ax = handPath([0, 0, 0], [0.2, -1, 0], [0, -1, 0], 0.06, B.n(6, 3), 1);
  handTube(B.pig, ax, 0.0015, B.n(5, 3), handLit(BR, 0.1), 1);
  for (let i = 0; i < B.n(60, 0); i++) { const q = handAlong(ax, (i + 0.5) / 60), f = handRing(q.dir, i * 2.39996, 1.0);
    handSheet(B.pig, q.at, f.t, f.n, { len: 0.004, wid: 0.004, rows: 1, cols: 1, col: () => handLit(Y, 0.3) }); } });
// berries
price('berry, as the bearberry\\'s (egg of 6 rings, 8 sides)', (B) => handLathe(B.pig, [0, 0, 0], [0, -1, 0], handEgg(0.008, 0.004, B.n(6, 3), 1, 0.5), B.n(8, 5), () => handLit(K, 0.12)));
price('berry, round enough for a highlight (10 rings, 12 sides)', (B) => handLathe(B.pig, [0, 0, 0], [0, -1, 0], handEgg(0.008, 0.004, B.n(10, 3), 1, 0.5), B.n(12, 5), () => handLit(K, 0.12)));
price('hanging cluster of 14 berries on stalks (6 rings, 8 sides)', (B, rnd) => { const ax = handPath([0, 0, 0], [0.3, -0.3, 0], [0, -1, 0], 0.07, B.n(5, 3), 1);
  handTube(B.pig, ax, 0.0006, 3, handLit(R, 0.15));
  for (let j = 0; j < B.n(14, 5); j++) { const q = handAlong(ax, 0.15 + 0.85 * j / 14), f = handRing(q.dir, j * 2.4, 1.0), end = _hdAdd(q.at, _hdMul(f.t, 0.009));
    handTube(B.pig, [q.at, end], 0.0003, 3, handLit(R, 0.15));
    handLathe(B.pig, end, f.t, handEgg(0.008, 0.004, B.n(6, 3), 1, 0.5), B.n(8, 5), () => handLit(K, 0.12)); } });
// a compound leaf: a rose's seven leaflets
price('compound leaf, 7 leaflets (rows 4, cols 2) on a rachis', (B, rnd) => { const ra = handPath([0, 0, 0], [0, 0.3, 1], [0, 0, 1], 0.07, B.n(4, 2), 1);
  handTube(B.leaf, ra, 0.0006, 3, [0.6, 0.65, 0.5]);
  for (let j = 0; j < 7; j++) { const q = handAlong(ra, j === 6 ? 1 : 0.25 + 0.25 * Math.floor(j / 2)), side = j === 6 ? 0 : (j % 2 ? 1 : -1);
    const d = _hdUnit(_hdAdd(q.dir, _hdMul([1, 0, 0], side * 1.2)));
    handLeaf(B, q.at, d, [0, 1, 0], { len: 0.025, wid: 0.014, stalk: 0, rows: 4, cols: 2, teeth: 0 }); } });
price('compound leaf, 7 leaflets toothed (9 teeth a side)', (B, rnd) => { const ra = handPath([0, 0, 0], [0, 0.3, 1], [0, 0, 1], 0.07, B.n(4, 2), 1);
  handTube(B.leaf, ra, 0.0006, 3, [0.6, 0.65, 0.5]);
  for (let j = 0; j < 7; j++) { const q = handAlong(ra, j === 6 ? 1 : 0.25 + 0.25 * Math.floor(j / 2)), side = j === 6 ? 0 : (j % 2 ? 1 : -1);
    const d = _hdUnit(_hdAdd(q.dir, _hdMul([1, 0, 0], side * 1.2)));
    handLeaf(B, q.at, d, [0, 1, 0], { len: 0.025, wid: 0.014, stalk: 0, rows: 4, cols: 2, teeth: 9 }); } });
// needles
const needles = (B, rnd, n, len, per) => { const pts = handPath([0, 0, 0], [0, 0.3, 1], [0, 0.1, 1], 0.1, B.n(4, 2), 1);
  handTube(B.pig, pts, 0.0015, B.n(4, 3), handLit(BR, 0.1));
  handLeaves(B, pts, { n: B.n(n, Math.ceil(n / 4)), from: 0.05, to: 1, per: per, lean: 0.9,
    draw: (b, at, d, up) => handSheet(b.leaf, at, d, up, { len: len, wid: 0.0012, rows: 1, cols: 1, profile: () => 1, uv: 'par', col: () => [0.9, 0.95, 0.85] }) }, rnd); };
price('spruce shoot, 10 cm: 150 needles as one flat quad each', (B, rnd) => needles(B, rnd, 150, 0.015, 1));
price('pine shoot, 10 cm: 40 bundles of 2 needles (3 cm)', (B, rnd) => needles(B, rnd, 40, 0.03, 2));
price('tamarack spur: 20 needles in a rosette (x1 spur)', (B, rnd) => { for (let i = 0; i < B.n(20, 6); i++) { const f = handRing([0, 1, 0], i * 2.39996, 0.3 + 0.9 * Math.sqrt((i + 0.5) / 20));
  handSheet(B.leaf, [0, 0, 0], f.t, f.n, { len: 0.022, wid: 0.0008, rows: 1, cols: 1, profile: () => 1, uv: 'par', col: () => [0.9, 0.95, 0.85] }); } });
// a cone
price('cone: core egg + 40 scales (rows 2, cols 2)', (B, rnd) => { handLathe(B.pig, [0, 0, 0], [0, 1, 0], handEgg(0.04, 0.009, B.n(6, 3), 0.7, 0.8), B.n(8, 5), () => handLit(BR, 0.1));
  for (let i = 0; i < B.n(40, 0); i++) { const v = (i + 0.5) / 40, f = handRing([0, 1, 0], i * 2.39996, 0.9 - 0.5 * v);
    const at = [f.r[0] * 0.008 * Math.sin(Math.PI * Math.pow(v, 0.7)), 0.04 * v, f.r[2] * 0.008 * Math.sin(Math.PI * Math.pow(v, 0.7))];
    handSheet(B.pig, at, f.t, f.n, { len: 0.008, wid: 0.007, rows: 2, cols: 2, profile: handOutline(0.6, 0.6, 0.5, 1), bend: [0, -0.5], cup: -0.4, col: () => handLit(BR, 0.1), back: () => BR }); } });
// bark by the pen: a trunk with peeling curls
price('2 m of trunk (16 sides, 12 rings) + 40 curls of peeling paper (rows 3, cols 2)', (B, rnd) => { const pts = []; for (let i = 0; i <= 12; i++) pts.push([0, 2 * i / 12, 0]);
  handTube(B.pig, pts, (k) => 0.13 - 0.01 * k, B.n(16, 8), handLit(W, 0.05));
  for (let i = 0; i < B.n(40, 0); i++) { const a = rnd() * 6.283, y = 2 * rnd(), r = [Math.cos(a), 0, Math.sin(a)], t = [-Math.sin(a), 0, Math.cos(a)];
    handSheet(B.pig, [r[0] * 0.131, y, r[2] * 0.131], t, r, { len: 0.06 + 0.06 * rnd(), wid: 0.05, rows: 3, cols: 2, profile: () => 1, bend: [0, 1.6], col: () => handLit(W, 0.4), back: () => BR }); } });
`;
eval(code);

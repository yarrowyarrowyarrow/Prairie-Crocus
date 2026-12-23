// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The mints, made by hand (V4.82, F369) ───────────────────────────────────
// Plants of one build: a square stem, its leaves in pairs straight across from each
// other, each pair a quarter turn on from the last, and flowers in the joints
// between them. Every number is a row of `KINDS`, in metres where it is a length.
//
// **Wild mint** (*Mentha canadensis*). The owner reviewed the drawing before this
// one (December 2026): "Flowers occur at the leaf nodes. The leaves are polar
// opposite eachother." What each photograph (iNaturalist, by id) gave:
//   21871186   one ball close: about 540 px for its 15 mm; a flower's face 3.6 mm
//              across, four round lobes, the top one the broadest, a violet throat with
//              white hairs; 22 to 24 open on the near side and a dozen cups and buds.
//   323701029  half a ball, violet-pink: its pins stand 2.6 to 3.9 mm out, dark-headed;
//              cups purple-brown.
//   302589716  a ball in every joint, joints 1.1 balls apart; a leaf 2.7 balls long;
//              blue-lilac petals, darker in the throat.
//   148654659  a leaf 3.5 balls long, 0.46 as wide, seven or eight low teeth a side; the
//              two rings above the open one still in green bud; short leafy shoots in
//              the lower joints.
//   88216962   paler lilac; a leaf 0.34 as wide as long.
//   423151349  a stem top to bottom: a tuft of small upright leaves, a joint of leaves
//              alone, one of buds, one ball open, one half over, two brown-pink ones.
//   415610301  the same a week on; the balls just over are olive before they brown.
//   419076999  the patch: all leaf, a flowering stem every six to eight centimetres.
//   130138892  the first shoots: leaves nearly round, flat, in a cross.
//
// Estimated, no photograph showing it: how many stems a patch 45 cm across has (nine in
// flower, thirteen without), how many joints below the lowest ball, all of the winter.
// Triangles in flower: 58,000, of which 36,000 are its balls (an open flower is 26: 20
// its face, 3 its tube, 3 pins) and 20,000 its leaves.
//
// The other three share a flower of two lips (`flower`): a cup, a tube, a hood over its
// mouth and a lip under it, each by its numbers.
//
// **Marsh hedge nettle** (*Stachys pilosa*):
//   699270467  a ring of six close: a flower 12 mm tall; its lip 9 mm by 9, two side
//              lobes a third of the way down, a notch, a middle lobe two thirds as wide;
//              purple lines from the mouth, broken toward the edge; a hood like a cap;
//              four black anthers under it; a cup of five long spines; a rose-red
//              square stem with white hairs along its edges; rings 13 to 17 mm apart.
//   403694     the same paler, its marks violet dots and dashes.
//   407575425  a whole spike: four rings open, a hairy green cone of buds above them a
//              third as long as the spike, cups under them.
//   540549215  a pinker one: cups purple-brown, four pairs of broad leaves below.
//   47204541   later: the top ring open, five rings of green-brown stars under it.
//   419924653  the fruit: cups 7 mm long with their spines, six a ring, 14 mm apart, a
//              small hanging leaf under each three.
//   403693, 531620423  leaves: no stalk, a third as wide as long, about twenty-five small
//              teeth a side, wrinkled.
// Estimated: how many stems (seven in flower, six without) and the winter. The leaves
// have nine teeth a side, not twenty-five, and their hairs are not drawn, nor the cups'.
// Triangles in flower: 59,000; an open flower is 172, and all of them, their buds and cups
// 38,000; the leaves 18,000.
//
// **Marsh skullcap** (*Scutellaria galericulata*):
//   143255406  a pair close: a violet hood 7 mm long, bent down over the mouth like a
//              cap; a lip 10 mm across, white in the middle with violet dots, blue-violet
//              at its edge; two buds, clubs 7 mm long; cups rose-brown.
//   407484422  a flower from the side: 18 mm from its cup to its lip, the tube curved up
//              and three times as wide at its mouth; a dark red stem.
//   541793918  a whole top: one or two flowers in the joint of a pair of full leaves,
//              both on one side of the stem; leaves 20 to 26 mm, half as wide as long at
//              the foot, three to five low teeth a side.
//   49565475   after: two round caps to a joint, 5 mm, rose-brown, each with a crest,
//              joints 14 to 19 mm apart, all to one side.
//   581395833  a clump: eight stems leaning outward, leafy to the ground.
// Estimated: how many stems (eight in flower, six without) and the winter.
// Triangles in its first month in flower: 53,000; an open flower is 253, all of them with
// their buds and caps 24,000, the leaves 26,000.
//
// **Ledingham's false dragonhead** (*Physostegia ledinghamii*). Two photographs exist:
//   217516224  the top of a stem: pairs crossed, so four rows; flowers straight out,
//              20 mm long and 11 deep, a swollen bag; a tight green cone of buds 13 mm by
//              7 at the tip, three or four round violet ones under it; a pale lip with
//              violet lines; a strap of a leaf with sharp teeth.
//   577164300  one from the side: the hood runs straight on from the tube, blunt; two
//              broad side lobes as long as it, a small middle one hanging; cream anthers
//              under the hood; after, round pale green cups 6 to 7 mm, five short points.
// **Its habit is an estimate** from its kin, for no photograph shows the plant: how many
// stems, how far apart its leaves stand and how long they are, the spike's length, May and
// the winter. Its fruit is the second photograph's, and nothing of its seed is known here.
// Triangles in flower: 31,000; an open flower is 271.

(function () {
  // `tall`: the height (m) the row's lengths are for. `stems` in flower and `fill`, leafy
  // ones among them, each [one variant, the other, light]; `out`: how far from the middle
  // they stand; `high`: how tall, the least and what chance adds, of the plant's height;
  // `thick`: from a stem's middle to a face (m); `stem`: its colour at the foot and the
  // top, `blush` where up it the second begins; `hairs`: how long those on its edges are.
  // Its joints are either counted (`joints`, whole and light, from `from` up, `gather`ing
  // toward the top, the last few in a `tuft`) or spaced from the tip down: `grow`, the
  // first gap (m), how much wider each next is, the widest, and the first gap where no
  // flower is; `drawn`, that first gap by stage, for a spike draws out as it goes over.
  // `leaf`: `most`, the longest (m), and the kit's numbers for a folded blade; `least`,
  // how long the highest are, `bare` and `full`, how far under the tip they begin to be
  // longer and are full grown (m); `under`: how far off the stem one leans, at the least,
  // to lie below its open flowers; `first`: what the spring's differ in, `young` how much
  // larger they are. `shoots`: the chance of a leafy shoot in a lower joint; `boughs`: of a
  // side branch, from and to where, how long.
  // The flowers of a joint are a `ball` (how many, how far off the stem, from and to what
  // height round it) in `whorls` joints, or a `ring`: how many joints have them (`side`, a
  // side branch's), which way each looks round the stem, how far up, and how much smaller
  // the last buds and the empty cups are; `turned`: both look to one side.
  // A `flower` of two lips: its cup and the teeth on it, tube, hood, lip and bud, in metres
  // and shares of them; `lines` and `dots`, what is written on the lip ([along, across]).
  // `waves`: its own shares of `STAGES`.
  const KINDS = {
    'mentha canadensis': {
      green: '#6f9d48', stems: [9, 8, 6], fill: [13, 12, 5], out: 0.38, lean: 0.2, high: [0.78, 0.2], thick: 0.0013, stem: ['#7a5a48', '#93ab58'],
      joints: [15, 8], from: 0.05, gather: 0.3, tuft: 3, shoots: 0.35,
      leaf: { most: 0.047, veins: 7, wide: 0.4, peak: 0.32, foot: 0.24, tip: 0.95, bite: 0.05, slant: 0.7, pleat: 0.01, hang: [0.05, 0.32], asym: 0, edge: [1, 1, 1], stalk: 0.13, lean: 1.15 },
      first: { veins: 6, wide: 0.84, peak: 0.5, foot: 0.4, tip: 0.55, bite: 0.03, slant: 0.3, share: 0.6 },
      whorls: 6, ball: { n: [35, 0], stand: 0.0014, up: [-0.56, 0.8] },
      flower: { cup: 0.0033, wide: 0.0011, tube: 0.0019, lobe: 0.0024, pins: 3, pin: 0.0034 },
      cup: ['#7f8c4a', '#7a4a54'], gone: ['#6c3d3e', '#b58681'], petal: ['#947fda', '#c9bff0'], eye: '#6c4aa0', pin: ['#eee8f8', '#6b4a86'], dry: '#77695a' },
    'stachys pilosa': {
      green: '#66873a', tall: 0.7, stems: [7, 6, 5], fill: [6, 6, 3], out: 0.32, lean: 0.12, high: [0.76, 0.21], thick: 0.001, stem: ['#93a04c', '#b07a72'], blush: 0.5, hairs: 0.0012, hair: '#e6e2d2',
      waves: { leaf: null, budded: [-2, -2], flower: [-0.1, 0.36], full: [0.1, 0.56], late: [0.52, 0.92], seed: [3, 4], dry: [3, 4] },
      grow: [0.003, 1.2, 0.037], drawn: { full: 0.0034, late: 0.0055, seed: 0.0085, dry: 0.0085 }, from: 0.05, young: 1.25,
      leaf: { most: 0.064, veins: 9, wide: 0.31, peak: 0.28, foot: 0.55, tip: 1.2, bite: 0.045, slant: 0.5, pleat: 0.028, hang: [0.1, 0.35], asym: 0, edge: [1, 1, 1], stalk: 0, lean: 0.95, under: 1.98,
              least: 0.0095, bare: 0.05, full: 0.15 },
      ring: { n: 12, at: [0, 0.95, -0.95, 3.14, 4.09, 2.19], lift: 0.28, small: 0.62 },
      flower: {
        cup: { long: 0.0036, wide: 0.0018, shape: [[0, 0.35], [0.5, 0.88], [1, 1]], few: true, teeth: 5, tooth: [[0.0027, 0.2], [0.0029, 0.5]], brown: 1, longer: 1.5 },
        tube: { long: 0.006, r: [0.0008, 0.0015], swell: 1.5, turn: -0.1 },
        hood: { long: 0.0047, wide: 0.0027, shape: [[0.4, 1], [0.75, 0.96], [1, 0.5]], lean: 0.7, arch: 0.95, cup: 1.15, rows: 3, cols: 4 },
        lip: { long: 0.0092, wide: 0.0047, shape: [[0.125, 0.62], [0.25, 1], [0.375, 0.92], [0.5, 0.52], [0.625, 0.66], [0.75, 0.7], [0.875, 0.6], [1, 0.3]], lean: 1.25, arch: 0.15, cup: 0.35, rows: 8, cols: 4 },
        bud: { long: 0.0045, shape: [[0, 0.7], [0.5, 1], [0.85, 0.8], [1, 0.1]] }, pins: 4,
        lines: [[0.05, 0.72, 0.17, 0.21], [0.05, 0.62, -0.12, -0.24], [0.06, 0.42, 0.42, 0.66], [0.06, 0.4, -0.45, -0.68], [0.26, 0.8, 0.02, -0.04], [0.28, 0.66, 0.36, 0.44]],
      },
      cup: ['#8b9050', '#a5796e'], gone: ['#6b8a1f', '#aebb45'], petal: ['#e9d6f4', '#c98fdf', '#d8a0dd'], eye: '#8b3a9e', pin: ['#e8d8ea', '#33222f'], dry: '#6b5642' },
    'scutellaria galericulata': {
      green: '#6e9449', tall: 0.5, stems: [8, 7, 5], fill: [6, 6, 2], out: 0.26, lean: 0.36, high: [0.72, 0.22], thick: 0.0008, stem: ['#7d4a40', '#8f804a'],
      waves: { leaf: null, budded: [-2, -2], flower: [-0.2, 0.24], full: [0.2, 0.46], late: [0.55, 0.8], seed: [3, 4], dry: [3, 4] },
      grow: [0.005, 1.15, 0.027], drawn: { late: 0.007, seed: 0.009, dry: 0.009 }, from: 0.06, young: 1.6, boughs: [0.09, 0.2, 0.6, 0.36],
      leaf: { most: 0.036, veins: 5, wide: 0.44, peak: 0.2, foot: 0.72, tip: 1.05, bite: 0.05, slant: 0.5, pleat: 0.03, hang: [0.2, 0.4], asym: 0, edge: [1, 1, 1], stalk: 0.09, lean: 1.1,
              least: 0.009, bare: 0, full: 0.15 },
      ring: { n: 10, side: 4, turned: 0.36, at: [1, -1], lift: 0.75, small: 0.5, over: 0.85 },
      flower: {
        cup: { long: 0.0042, wide: 0.0013, shape: [[0, 0.5], [0.45, 1], [1, 0.95]], over: [[0, 0.6], [0.3, 1.8], [0.75, 1.65], [1, 0.1]], longer: 1.25, crest: [0.0016, 0.0026, 1.9] },
        tube: { long: 0.0135, r: [0.0009, 0.0026], swell: 1.5, turn: -0.45, rows: 4, tint: 0.5 },
        hood: { long: 0.0072, wide: 0.0034, shape: [[0.35, 1], [0.7, 0.95], [1, 0.45]], lean: 0.12, arch: 1.7, cup: 1.4, rows: 5, cols: 6, pale: 0 },
        lip: { long: 0.0062, wide: 0.0052, shape: [[0.15, 0.62], [0.3, 0.72], [0.5, 1], [0.7, 1], [0.85, 0.85], [1, 0.5]], lean: 1.1, arch: 0.25, cup: -0.5, rows: 7, cols: 6, tint: [2.3, 0.5] },
        bud: { long: 0.008, shape: [[0, 0.55], [0.35, 0.8], [0.7, 1.4], [0.92, 1.1], [1, 0]], hue: '#80678f' },
        dots: [[0.12, -0.2], [0.12, 0.2], [0.26, 0], [0.26, -0.4], [0.26, 0.4], [0.4, -0.2], [0.4, 0.2], [0.54, 0], [0.52, -0.38], [0.52, 0.38]],
      },
      cup: ['#a88a62', '#b08a78'], gone: ['#a35f4e', '#dfa08c'], petal: ['#f1eaf8', '#8d79da', '#7759c6'], eye: '#4c3a94', pin: ['#e8d8ea', '#33222f'], dry: '#8a7360' },
    'physostegia ledinghamii': {
      green: '#5f8a34', tall: 0.6, stems: [6, 5, 4], fill: [4, 4, 1], out: 0.28, lean: 0.14, high: [0.78, 0.2], thick: 0.0013, stem: ['#6b8038', '#8c9a56'],
      waves: { leaf: null, budded: [-2, -2], flower: [-0.1, 0.42], full: [0.1, 0.6], late: [0.5, 1.1], seed: [3, 4], dry: [3, 4] },
      grow: [0.0015, 1.22, 0.042, 0.015], drawn: { late: 0.0024, seed: 0.0042, dry: 0.0042 }, from: 0.05, young: 1.3,
      leaf: { most: 0.074, veins: 9, wide: 0.19, peak: 0.42, foot: 0.45, tip: 0.95, bite: 0.05, slant: 0.7, pleat: 0.012, hang: [0.05, 0.3], asym: 0, edge: [1, 1, 1], stalk: 0, lean: 0.8,
              least: 0.0045, bare: 0.06, full: 0.22 },
      ring: { n: 14, at: [0, 3.14], lift: 0.14, small: 0.72, over: 0.75, up: 1.2, rise: 0.35 },
      flower: {
        cup: { long: 0.0052, wide: 0.0024, sides: 10, shape: [[0, 0.35], [0.5, 0.8], [1, 1]], over: [[0, 0.4], [0.25, 1.1], [0.55, 1.4], [0.85, 1.15], [1, 0.8]], teeth: 5, tooth: [[0.002, 0.1], [0.0024, 0.3]], shut: 0.9, green: '#97a868', longer: 1.2 },
        tube: { long: 0.0145, r: [0.0016, 0.0046], swell: 0.6, turn: 0.05, rows: 3, tint: 0.75 },
        hood: { long: 0.0066, wide: 0.0048, shape: [[0.4, 1], [0.75, 0.86], [1, 0.45]], lean: -0.05, arch: 0.75, cup: 1.4, rows: 4, cols: 6, pale: 0.1 },
        lip: { long: 0.0088, wide: 0.0064, shape: [[0.25, 0.86], [0.45, 1], [0.58, 0.86], [0.68, 0.5], [0.84, 0.5], [1, 0.28]], lean: 0.35, arch: -0.85, cup: 0.6, rows: 8, cols: 6, tint: [1.45, 0.5], back: 0.05 },
        bud: { long: 0.0058, shape: [[0, 0.8], [0.4, 1.35], [0.8, 1.2], [1, 0.1]] }, pins: 4,
        lines: [[0.05, 0.75, 0, 0], [0.05, 0.6, 0.3, 0.42], [0.05, 0.6, -0.3, -0.42]], dots: [[0.3, 0.6], [0.3, -0.6], [0.45, 0.66], [0.45, -0.66]],
      },
      cup: ['#8d9858', '#8a6a5c'], gone: ['#6f8c42', '#9ab466'], petal: ['#dfbdf0', '#b978e0', '#a254d4'], eye: '#7a2f9e', pin: ['#e8d8ea', '#efe3c0'], dry: '#7d6a50' },
  };
  let T = KINDS['mentha canadensis'];
  function colours() {
    if (!T.C) {
      const two = (a) => a.map(handRgb);
      T.C = { stem: two(T.stem), cup: two(T.cup), gone: two(T.gone), petal: two(T.petal), eye: handRgb(T.eye), pin: two(T.pin), dry: handRgb(T.dry), hair: handRgb(T.hair || '#ffffff') };
    }
    return T.C;
  }

  // ── the stem ──────────────────────────────────────────────────────────────
  // Square, each face a strip of its own so that its edges are edges, with a
  // shallow darker groove down the middle of it: `r` from its middle to a face,
  // `ref` the way its first face looks.
  function square(part, pts, ref, r, col) {
    const n = pts.length, at = part.pos.length / 3;
    let u = ref;
    for (let i = 0; i < n; i++) {
      const t = _hdUnit(_hdSub(pts[Math.min(n - 1, i + 1)], pts[Math.max(0, i - 1)])), k = i / (n - 1), c = col(k), rr = r(k);
      u = _hdUnit(_hdSub(u, _hdMul(t, _hdDot(u, t))));
      const v = _hdCross(t, u), q = (a, b) => _hdAdd(pts[i], _hdAdd(_hdMul(u, a * rr), _hdMul(v, b * rr)));
      const deep = [c[0] * 0.78, c[1] * 0.78, c[2] * 0.78, c[3]];
      for (const [a, b, g, h] of [[1, 1, -1, 1], [-1, 1, -1, -1], [-1, -1, 1, -1], [1, -1, 1, 1]]) {
        _hdVert(part, q(a, b), c, 9, 0); _hdVert(part, q((a + g) * 0.42, (b + h) * 0.42), deep, 9, 0); _hdVert(part, q(g, h), c, 9, 0);
      }
    }
    // Where its four edges run, for the hair that stands along them.
    const edges = [0, 1, 2, 3].map((f) => ({ pts: pts.map((c, i) => part.pos.slice((at + i * 12 + f * 3) * 3, (at + i * 12 + f * 3) * 3 + 3)) }));
    for (const e of edges) e.out = e.pts.map((q, i) => _hdUnit(_hdSub(q, pts[i])));
    for (let i = 0; i < n - 1; i++) {
      for (let f = 0; f < 4; f++) {
        for (let e = 0; e < 2; e++) { const a = at + i * 12 + f * 3 + e; part.idx.push(a, a + 1, a + 12, a + 1, a + 13, a + 12); }
      }
    }
    return edges;
  }

  // The joints of a stem: where each is, which way the stem runs there and which
  // way one leaf of its pair looks. The other looks the opposite way, and the
  // next pair is a quarter turn on, however the stem leans.
  function joints(pts, ref, ks, rnd) {
    const n = pts.length, turned = [];
    let u = ref;
    for (let i = 0; i < n; i++) {
      const t = _hdUnit(_hdSub(pts[Math.min(n - 1, i + 1)], pts[Math.max(0, i - 1)]));
      u = _hdUnit(_hdSub(u, _hdMul(t, _hdDot(u, t))));
      turned.push([t, u]);
    }
    return ks.map((k, j) => {
      const q = handAlong(pts, k), [t, s] = turned[Math.round(k * (n - 1))], side = j % 2 ? _hdCross(t, s) : s;
      return { at: q.at, ax: t, side: _hdTurn(side, t, (rnd() - 0.5) * 0.16), k: k, j: j };
    });
  }
  // Out from a joint `lean` radians off the stem toward `r`: [the way, its upper face].
  function off(ax, r, lean) {
    return [_hdAdd(_hdMul(ax, Math.cos(lean)), _hdMul(r, Math.sin(lean))), _hdSub(_hdMul(ax, Math.sin(lean)), _hdMul(r, Math.cos(lean)))];
  }

  // ── a leaf ────────────────────────────────────────────────────────────────
  // Its stalk, and the kit's folded blade: a vein to each tooth.
  function blade(B, at, t, n, len, L, hue, rnd, plain) {
    let q = { at: at, dir: t, up: n };
    if (L.stalk) {
      q = handSheet(B.leaf, at, t, n, { len: len * L.stalk, wid: Math.max(0.0011, len * 0.028), rows: 1, cols: 1, profile: () => 1, uv: 'par',
                                         col: () => [hue[0] * 0.95, hue[1] * 0.95, hue[2] * 0.8] });
    }
    if (plain && B.whole()) {
      handLeaf(B, q.at, q.dir, q.up, { len: len, wid: len * L.wide, peak: L.peak, foot: L.foot, tip: L.tip, rise: 0.1, droop: L.hang[0] + 0.3 * rnd(), fold: 0.3,
                                       rows: 4, cols: 2, shade: (hue[0] + hue[1]) / 2 });
    } else handPleat(B, q.at, q.dir, q.up, L, { len: len, side: 0, shade: hue, rnd: rnd, fine: 2, light: 2 });
  }

  // ── a flower ──────────────────────────────────────────────────────────────
  // The mint's, a few millimetres across, its face in one piece: from the throat
  // at `c` four round-ended lobes about `ax`, the broadest at the top, and a notch
  // between each two.
  const LOBES = [[0, 0.95, 0.5], [1.6, 0.95, 0.4], [3.14, 1.1, 0.38], [4.68, 0.95, 0.4]];
  function face(B, c, ax, up, len, hue, eye) {
    const P = B.pig, at = P.pos.length / 3, s = _hdCross(ax, up), ring = [];
    LOBES.forEach(([a, l, half], i) => {
      const next = i < 3 ? LOBES[i + 1][0] : 6.2832;
      ring.push([a - half, l * 0.74, 0.12, 0.6], [a - half * 0.3, l, -0.04, 1], [a + half * 0.3, l, -0.04, 1], [a + half, l * 0.74, 0.12, 0.6], [(a + next) / 2, 0.38, 0, 0.1]);
    });
    _hdVert(P, _hdAdd(c, _hdMul(ax, -0.35 * len)), eye, 9, 0);
    for (const [a, r, h, k] of ring) {
      _hdVert(P, _hdAdd(c, _hdAdd(_hdMul(ax, h * len), _hdAdd(_hdMul(up, Math.cos(a) * r * len), _hdMul(s, Math.sin(a) * r * len)))),
              handLit(k < 0.5 ? handMix(eye, hue[0], 0.55) : handMix(hue[0], hue[1], k), 0.8), 9, 0);
    }
    for (let j = 0; j < 20; j++) P.idx.push(at, at + 1 + j, at + 1 + (j + 1) % 20);
  }

  // One flower of a ball, from `o` along `d`: a cup, and what stands in it. `as`:
  // 'bud', 'open' or 'gone' (the cup alone, its five hairy teeth spread).
  function small(B, o, d, up, as, size, dry, rnd) {
    const C = colours(), F = T.flower, w = F.wide * size, v = 0.85 + 0.3 * rnd(), lit = (c, a) => handLit(c.map((x) => x * v), a);
    const cone = (len, r, sides, c0, c1) => handStar(B.pig, o, _hdMul(d, -1), rnd() * 6, sides, [r, -len], null, c0, c1);
    if (as === 'gone') {
      const c0 = dry ? _hdMul(C.dry, 0.7) : C.gone[0], c1 = dry ? handMix(C.dry, C.gone[1], 0.35) : C.gone[1], long = F.cup * size * 1.25;
      cone(long * 0.8, w * 1.15, 4, lit(c0, 0.2), lit(handMix(c0, c1, 0.7), 0.3));
      handStar(B.pig, _hdAdd(o, _hdMul(d, long * 0.62)), d, rnd() * 6, 5, [w * 1.35, long * 0.34], [w * 0.7, long * 0.1], lit(c0, 0.2), lit(c1, 0.5), 0.3);
      return;
    }
    if (as === 'bud') {
      const e = _hdAdd(o, _hdMul(d, F.cup * size));
      cone(F.cup * size, w, 4, lit(C.cup[0], 0.2), lit(C.cup[1], 0.3));
      handStar(B.pig, _hdAdd(e, _hdMul(d, 0.0009 * size)), d, rnd() * 6, 5, [w * 0.95, -0.0011 * size], null, handLit(handMix(C.petal[0], C.petal[1], 0.5), 0.6), handLit(handMix(C.petal[0], C.cup[1], 0.35), 0.5));
      return;
    }
    const long = (F.cup + F.tube) * size, c = _hdAdd(o, _hdMul(d, long)), hue = [handMix(C.petal[0], C.petal[1], 0.5 * rnd()), handMix(C.petal[1], [1, 1, 1], 0.3 * rnd())];
    cone(long, F.lobe * 0.42 * size, 3, lit(C.cup[1], 0.2), handLit(handMix(hue[0], C.cup[1], 0.1), 0.6));
    face(B, c, d, up, F.lobe * size, hue, handLit(C.eye, 0.5));
    const s = _hdCross(d, up);
    for (let j = 0; j < F.pins; j++) {
      const a = (j + 0.5) * 6.2832 / F.pins + rnd(), r = 0.2 + 0.2 * rnd();
      const t = _hdUnit(_hdAdd(d, _hdAdd(_hdMul(up, Math.cos(a) * r), _hdMul(s, Math.sin(a) * r))));
      handSliver(B.pig, _hdSub(c, _hdMul(d, 0.0003)), t, _hdPerp(t), F.pin * size * (0.75 + 0.5 * rnd()), 0.0003, 1, handLit(C.pin[0], 0.8), handLit(C.pin[1], 0.4));
    }
  }

  // A ball of them round the stem at one joint, over its two leaves. `gone` and
  // `bud`: the share of its flowers that are over, and still to open.
  function ball(B, q, r, size, gone, bud, dry, rnd) {
    const C = colours(), Q = T.ball, F = T.flower, n = Math.round(B.n(Q.n[0], Q.n[1]) * (1 - 0.35 * bud)), mid = _hdAdd(q.at, _hdMul(q.ax, 0.0016)), v = _hdCross(q.ax, q.side);
    if (!n) {
      const w = (F.cup + F.tube + F.lobe * 0.5) * size + r, hue = dry ? C.dry : gone > 0.5 ? C.gone[1] : bud > 0.5 ? C.cup[0] : handMix(C.petal[0], C.petal[1], 0.6);
      handLathe(B.pig, _hdAdd(mid, _hdMul(q.ax, -w * 0.75)), q.ax, [[0, r], [w * 0.75, w], [w * 1.6, r]], 6, () => handLit(hue, 0.4));
      return;
    }
    // Behind the flowers a heart of cups, dark, so that a ball is no sieve.
    const w = r + F.cup * size * (1.05 - 0.25 * bud), hue = dry ? [C.dry, C.dry] : gone > 0.5 ? [C.gone[0], C.gone[0]] : [C.cup[0], handMix(C.cup[1], C.cup[0], bud)], deep = [_hdMul(hue[0], 0.55 + 0.25 * bud), _hdMul(hue[1], 0.7)];
    handLathe(B.pig, mid, q.ax, [[-w * 0.62, r], [-w * 0.3, w * 0.86], [w * 0.3, w * 0.94], [w * 0.8, r]], 7, () => handLit(handMix(deep[0], deep[1], rnd()), 0.15));
    for (let i = 0; i < n; i++) {
      const x = (i + 0.5) / n, sn = Q.up[0] + (Q.up[1] - Q.up[0]) * x, cs = Math.sqrt(1 - sn * sn), a = i * 2.39996 + 0.3 * rnd();
      const out = _hdAdd(_hdMul(q.side, Math.cos(a)), _hdMul(v, Math.sin(a))), d = _hdUnit(_hdAdd(_hdMul(q.ax, sn), _hdMul(out, cs)));
      const up = _hdUnit(_hdSub(q.ax, _hdMul(d, sn)));
      // The first to open are the first to go; the last buds are the lowest.
      const u = (i * 0.618034 + 0.37 * x) % 1, as = u < gone ? 'gone' : u > 1 - bud ? 'bud' : 'open';
      small(B, _hdAdd(mid, _hdAdd(_hdMul(out, r * 0.8), _hdMul(d, Q.stand * size * (0.7 + 0.6 * rnd())))), d, up, as, size * (0.92 + 0.16 * rnd()) * (as === 'bud' ? 0.85 : 1), dry, rnd);
    }
  }

  // ── a flower of two lips ──────────────────────────────────────────────────
  // The other three's. From the stem at `o`, out along `d`, its hood toward `up`: a
  // cup; a tube that swells and turns (`turn`, toward the hood); and at its mouth
  // two sheets that start as the two halves of its rim, one arching over it, one
  // hanging under it in lobes. `as`: 'green' (a cup still shut), 'bud', 'open', 'gone'.
  const some = (x) => Math.max(0, Math.min(1, x)), ease = (x) => { const k = some(x); return k * k * (3 - 2 * k); };
  function cup(B, o, d, up, as, size, dry, rnd) {
    const C = colours(), Q = T.flower.cup, over = as === 'gone', w = Q.wide * size, v = 0.85 + 0.3 * rnd(), k0 = 0.9 + 0.2 * rnd();
    const hue = dry ? [_hdMul(C.dry, 0.7), C.dry] : over ? C.gone : as === 'green' ? [C.cup[0], Q.green ? handRgb(Q.green) : handMix(C.cup[0], C.cup[1], 0.45)] : C.cup, lit = (c, a) => handLit([c[0] * v * k0, c[1] * v, c[2] * v], a);
    const shape = (over && Q.over) || (as === 'green' && Q.few ? [Q.shape[0], Q.shape[2]] : Q.shape), n = Q.sides || Q.teeth || 6, l = Q.long * size * ((over && Q.longer) || 1), end = shape[shape.length - 1], e = _hdAdd(o, _hdMul(d, end[0] * l));
    handLathe(B.pig, o, d, shape.map(([x, r]) => [x * l, r * w]), n, (k) => lit(handMix(hue[0], hue[1], k), 0.25));
    if (Q.crest) handKite(B.pig, _hdAdd(o, _hdAdd(_hdMul(d, l * 0.45), _hdMul(up, w * 0.85))), _hdUnit(_hdAdd(up, _hdMul(d, 0.7))), _hdCross(d, up), Q.crest[0] * size * (over ? Q.crest[2] : 1), Q.crest[1] * size * (over ? Q.crest[2] : 1), 0.55, lit(hue[0], 0.2), lit(hue[1], 0.4));
    if (!Q.teeth) return e;
    // Its teeth, long points that spread when the flower is over.
    const u = _hdPerp(d), b = _hdCross(d, u), [long, open] = Q.tooth[over ? 1 : 0], r = end[1] * w, P = B.pig, shut = as === 'green' ? -(Q.shut || 0.25) : open;
    const foot = lit(hue[1], 0.25), tip = lit(handMix(hue[1], dry ? C.dry : C.cup[1], over ? 0.6 * (Q.brown || 0) : 0.6), 0.35);
    for (let j = 0; j < Q.teeth; j++) {
      const at = P.pos.length / 3, feet = [[j, r, 0], [j + 1, r, 0]];
      if (Q.sides) feet.splice(1, 0, [j + 0.5, r, 0]);
      for (const [q, x, y] of [[j + 0.5, r * 0.9 + Math.sin(shut) * long * size, Math.cos(shut) * long * size], ...feet]) {
        const z = q / Q.teeth * 6.2832;
        _hdVert(P, _hdAdd(e, _hdAdd(_hdMul(d, y), _hdAdd(_hdMul(u, Math.cos(z) * x), _hdMul(b, Math.sin(z) * x)))), y ? tip : foot, 9, 0);
      }
      for (let i = 1; i < feet.length; i++) P.idx.push(at, at + i, at + i + 1);
    }
    // Over, it is a hollow star: its dark inside.
    if (over) handStar(B.pig, _hdSub(e, _hdMul(d, l * 0.35)), d, 0, n, [r * 0.93, 0], null, lit(_hdMul(hue[0], 0.35), 0), lit(_hdMul(hue[0], 0.5), 0));
    return e;
  }
  // The half of a mouth's rim toward `u`, drawn out into a lip: `a` the way the tube
  // looks at its mouth `m`, `r` its radius there.
  function lip(B, m, a, u, r, size, S, inner, outer) {
    const at = [[0, 1.5708 * r]].concat(S.shape.map(([x, w]) => [x, w * S.wide * size]));
    const half = (x) => {
      let i = 1;
      while (i < at.length - 1 && x > at[i][0]) i++;
      return at[i - 1][1] + (at[i][1] - at[i - 1][1]) * ease((x - at[i - 1][0]) / (at[i][0] - at[i - 1][0]));
    };
    const P = B.pig, from = P.pos.length, n = S.cols;
    handSheet(P, _hdAdd(_hdSub(m, _hdMul(a, r * 0.25)), _hdMul(u, r * 0.97)), a, _hdMul(u, -1), {
      len: S.long * size, wid: 2, rows: S.rows, cols: S.cols, profile: half, wave: S.wave,
      bend: (x) => S.arch * x * x - S.lean * ease(x / 0.35), cup: (x) => 1.5708 + (S.cup - 1.5708) * ease(x / 0.5), col: inner, back: outer });
    // Where a point of it lies, `x` along and `w` across (-1 to 1), a hair over its inner face.
    const over = _hdMul(_hdAdd(_hdMul(u, -Math.cos(S.lean)), _hdMul(a, Math.sin(S.lean))), 0.00012 * size);
    return (x, w) => {
      const i = Math.min(S.rows - 1, Math.floor(x * S.rows)), j = Math.min(n - 1, Math.floor((w + 1) / 2 * n)), f = x * S.rows - i, g = (w + 1) / 2 * n - j;
      const q = (k) => { const o = from + 3 * k; return [P.pos[o], P.pos[o + 1], P.pos[o + 2]]; }, o = i * (n + 1) + j;
      return _hdAdd(over, _hdLerp(_hdLerp(q(o), q(o + 1), g), _hdLerp(q(o + n + 1), q(o + n + 2), g), f));
    };
  }
  function flower(B, o, d, up, as, size, dry, rnd) {
    const C = colours(), F = T.flower, e = cup(B, o, d, up, as, size, dry, rnd);
    if (as === 'green' || as === 'gone') return;
    const pale = C.petal[0], edge = handMix(C.petal[1], C.petal[0], 0.25 * rnd()), top = handMix(C.petal[2], C.petal[1], 0.4 * rnd());
    if (as === 'bud') {
      handLathe(B.pig, _hdSub(e, _hdMul(d, 0.0005 * size)), d, F.bud.shape.map(([x, r]) => [x * F.bud.long * size, r * F.cup.wide * size]), 6, (k) => handLit(F.bud.hue ? handMix(C.cup[1], handRgb(F.bud.hue), 0.35 + k) : handMix(handMix(top, C.cup[1], 0.25), top, k), 0.5));
      return;
    }
    const t = F.tube.turn, pts = handPath(_hdAdd(o, _hdMul(d, F.cup.long * 0.6 * size)), d, _hdAdd(_hdMul(d, Math.cos(t)), _hdMul(up, Math.sin(t))), F.tube.long * size, F.tube.rows || 2, 1), n = pts.length - 1;
    const m = pts[n], a = _hdUnit(_hdSub(m, pts[n - 1])), u = _hdUnit(_hdSub(up, _hdMul(a, _hdDot(up, a)))), s = _hdCross(a, u), r = F.tube.r[1] * size;
    const wide = (k) => size * (F.tube.r[0] + (F.tube.r[1] - F.tube.r[0]) * Math.pow(k, F.tube.swell));
    handTube(B.pig, pts, wide, F.tube.rows ? 7 : 5, (k) => handLit(handMix(pale, top, (F.tube.tint || 0.35) + 0.5 * k), 0.55));
    // The dark of its throat, well down.
    const h = n >> 1;
    handStar(B.pig, pts[h], a, 0, 7, [wide(h / n) * 0.92, 0], null, handLit(_hdMul(C.eye, 0.35), 0), handLit(_hdMul(handMix(top, C.eye, 0.4), 0.8), 0.1));
    lip(B, m, a, u, r, size, F.hood, (x) => handLit(handMix(top, C.eye, 0.35 * (1 - x)), 0.6), (x, w) => handLit(handMix(top, pale, (F.hood.pale == null ? 0.35 : F.hood.pale) * x + 0.2 * w * w), 0.6));
    const tint = F.lip.tint || [1.7, 0.65], on = lip(B, m, a, _hdMul(u, -1), r, size, F.lip, (x, w) => handLit(handMix(pale, edge, ease(Math.max(Math.abs(w) * 0.9, x) * tint[0] - tint[1])), 0.75), () => handLit(handMix(edge, pale, F.lip.back == null ? 0.4 : F.lip.back), 0.7));
    // What is written on its lip: lines that run down it from the mouth, or dots.
    const P = B.pig, ink = (k) => handLit(handMix(edge, C.eye, k), 0.6);
    for (const [x0, x1, w0, w1] of F.lines || []) {
      const at = P.pos.length / 3;
      for (let i = 0; i <= 2; i++) {
        const k = i / 2, x = x0 + (x1 - x0) * k, w = w0 + (w1 - w0) * Math.pow(k, 1.4) + 0.04 * (rnd() - 0.5), g = 0.045 * (1 - 0.6 * k), c = ink(0.95 - 0.35 * k);
        _hdVert(P, on(x, w - g), c, 9, 0); _hdVert(P, on(x, w + g), c, 9, 0);
      }
      for (let i = 0; i < 2; i++) { const e = at + 2 * i; P.idx.push(e, e + 1, e + 2, e + 1, e + 3, e + 2); }
    }
    for (const [x, w] of F.dots || []) {
      const at = P.pos.length / 3, g = 0.028 + 0.02 * rnd(), c = ink(0.6 + 0.4 * rnd()), h = 0.03 + 0.03 * rnd(), y = x + 0.06 * (rnd() - 0.5), z = w + 0.1 * (rnd() - 0.5);
      for (const [e, f] of [[-h, 0], [0, g], [h, 0], [0, -g]]) _hdVert(P, on(some(y + e), z + f), c, 9, 0);
      P.idx.push(at, at + 1, at + 2, at, at + 2, at + 3);
    }
    // Its anthers, in pairs under the hood.
    for (let j = 0; j < (F.pins || 0); j++) {
      const z = (j % 2 ? 1 : -1) * (0.28 + 0.3 * (j >> 1)), p = _hdAdd(m, _hdAdd(_hdMul(a, F.hood.long * size * (0.12 + 0.14 * (j >> 1))), _hdAdd(_hdMul(u, r * (0.75 - 0.2 * (j >> 1))), _hdMul(s, z * r))));
      handKite(P, p, _hdUnit(_hdAdd(_hdMul(s, z), _hdMul(a, 0.6))), u, 0.0008 * size, 0.0005 * size, 0.5, handLit(C.pin[1], 0), handLit(C.pin[1], 0));
    }
  }

  // The flowers of one joint, `T.ring.at` the ways they look round the stem from the
  // first of its leaves. `gone`, `bud`: their shares; `far`: how far above the open
  // ones it is (0 to 1), where a bud is only its cup.
  function ring(B, q, r, size, gone, bud, far, dry, rnd, face) {
    const C = colours(), R = T.ring, F = T.flower, v = _hdCross(q.ax, q.side);
    if (!B.whole()) {
      const as = gone > 0.5 ? 'gone' : bud > 0.5 ? 'green' : 'open', w = r + (as === 'open' ? F.cup.long * 0.5 + F.tube.long + F.hood.long * 0.6 : F.cup.long * 1.6) * size;
      const hue = dry ? C.dry : as === 'gone' ? handMix(C.gone[0], C.gone[1], 0.6) : as === 'green' ? handMix(C.cup[0], C.cup[1], 0.5) : handMix(C.petal[0], C.petal[1], 0.7);
      handLathe(B.pig, _hdAdd(q.at, _hdMul(q.ax, -w * 0.1)), q.ax, [[0, r], [w * 0.4, w], [w * 0.75, r]], 6, () => handLit(hue, 0.4));
      return;
    }
    // `turned`: the flowers of a pair both look to the same side of the stem, `face`.
    const f = R.turned ? _hdUnit(_hdSub(face, _hdMul(q.ax, _hdDot(face, q.ax)))) : q.side, h = R.turned ? _hdCross(q.ax, f) : v;
    for (const at of R.at) {
      const z = at * (R.turned || 1) + 0.25 * (rnd() - 0.5), out = _hdAdd(_hdMul(f, Math.cos(z)), _hdMul(h, Math.sin(z))), l = R.lift + 0.2 * (rnd() - 0.5) + (bud > 0.5 ? (R.up || 0.85) * far : gone > 0.5 ? R.rise || 0 : 0);
      const d = _hdAdd(_hdMul(out, Math.cos(l)), _hdMul(q.ax, Math.sin(l))), up = _hdSub(_hdMul(q.ax, Math.cos(l)), _hdMul(out, Math.sin(l))), x = rnd();
      flower(B, _hdAdd(q.at, _hdMul(out, r * 0.8)), d, up, x < gone ? 'gone' : x > 1 - bud ? (far > 0.2 ? 'green' : 'bud') : 'open', size * (0.92 + 0.16 * rnd()), dry, rnd);
    }
  }

  // ── through the year ──────────────────────────────────────────────────────
  // Flowering climbs a stem. Of its joints that flower, 0 the lowest and 1 the
  // highest: those under the first number are over, those over the second in bud.
  const STAGES = { leaf: null, budded: [-2, -2], flower: [-0.2, 0.62], full: [0.2, 0.9], late: [0.55, 1.2], seed: [3, 4], dry: [3, 4] };

  // ── the plant ─────────────────────────────────────────────────────────────
  // The joints of a stem whose gaps grow away from its tip: the first is `grow[0]`
  // metres, each below it `grow[1]` times the last, and none more than `grow[2]`.
  function gaps(len, from, grow) {
    const ks = [1];
    for (let gap = grow[0], at = 1 - gap / len; at > from; at -= gap / len) { ks.unshift(at); gap = Math.min(grow[2], gap * grow[1]); }
    return ks;
  }

  // One stem from `S.at`: its joints, their leaves, and the flowers in them.
  function shoot(B, S) {
    const rnd = S.rnd, len = S.len, bare = S.bare, dry = S.dry, young = S.young, size = S.size, most = S.most, wave = S.wave, C = colours(), L = T.leaf;
    const early = T.first ? Object.assign({}, L, T.first) : L, pts = handPath(S.at, S.d0, S.d1, len, B.n(S.side ? 5 : 8, 3), 1);
    const thick = (k) => T.thick * S.fat * (1 - 0.35 * k), ref = handRing(_hdUnit(_hdSub(pts[1], pts[0])), S.spin, 1.571).r;
    const hue = (k) => { const c = dry ? C.dry : handMix(C.stem[0], C.stem[1], S.side ? 1 : some(T.blush ? 4 * (k - T.blush) : k * 1.8)), v = S.side ? 1 : 0.6 + 0.4 * Math.min(1, k * 4); return [c[0] * v, c[1] * v, c[2] * v, 0.12]; };
    if (!B.whole() || bare) handTube(B.pig, pts, thick, 3, hue);
    else {
      const edges = square(B.pig, pts, ref, thick, hue), m = Math.round(len / 0.009);
      // Hair along each of its four edges: slivers that stand off it, half its own colour.
      // A fringe of white ones broke into a row of dots from half a metre.
      if (T.hairs && !dry) for (const e of edges) {
        const at0 = rnd();
        for (let j = 0; j < m; j++) {
          const k = (j + (at0 + j * 0.618034) % 1) / m, h = handAlong(e.pts, k), c = hue(k);
          handSliver(B.pig, h.at, _hdUnit(_hdAdd(e.out[Math.round(k * (e.out.length - 1))], _hdMul(h.dir, 0.6 * ((j * 0.755) % 1) - 0.1))), h.dir, T.hairs * (0.6 + 0.8 * ((j * 0.57) % 1)), 0.0003, 0, c, handLit(handMix(c, C.hair, 0.55), 0.5));
        }
      }
    }
    let ks = [], n, span, tuft = T.tuft || 0;
    if (T.grow) {
      const g0 = (!bare && T.drawn && T.drawn[S.st]) || ((young || bare) && T.grow[3]) || T.grow[0] * (young ? 5 : bare ? 3.5 : 1), g1 = 1 + (T.grow[1] - 1) * (g0 > T.grow[0] * 2 ? 0.5 : 1);
      ks = gaps(len, S.side ? 0.3 : T.from, B.whole() ? [g0, g1, T.grow[2]] : [g0 * 2.6, 1 + (g1 - 1) * 2, T.grow[2] * 1.7]);
      n = ks.length; span = T.ring ? Math.min(n - 1, B.whole() ? (S.side ? T.ring.side || T.ring.n : T.ring.n) : Math.ceil(T.ring.n / 2)) : 0;
    } else {
      // Spread along it, and the last few drawn together in a tuft.
      n = B.n(Math.round(T.joints[0] * (young ? 0.6 : bare ? 0.7 : 1)), T.joints[1]);
      const body = n - tuft;
      for (let j = 0; j < body; j++) { const x = j / (body - 1); ks.push(T.from + (0.93 - T.from) * x * (1 + T.gather * (1 - x))); }
      for (let j = tuft - 1; j >= 0; j--) ks.push(1 - 0.02 * j);
      span = Math.max(2, T.whorls * n / T.joints[0]);
    }
    const shift = (T.ball ? 0.3 : 0.16) * (rnd() - 0.5);
    for (const q of joints(pts, ref, ks, rnd)) {
      const t = n - 1 - q.j, low = Math.min(1, 0.7 + 1.6 * q.k), K = young && q.k < 0.75 ? early : L, down = (1 - q.k) * len;
      const small0 = !T.grow ? [0.26, 0.45, 0.66, 0.88][t] || 1 : (L.least + (most - L.least) * Math.pow(some((down - (young || bare ? 0 : L.bare * size)) / ((young || bare ? 0.07 : L.full - L.bare) * size)), 0.8)) / most;
      const l = most * small0 * low * (bare ? 0.92 : 1) * (S.side ? 0.7 : 1) * (young && (K.share || T.young) || 1) * (0.9 + 0.2 * rnd());
      const x = (q.j - (n - tuft - span)) / (span - 1), blooms = wave && !bare && t >= tuft && x >= -0.01, soft = T.ball ? 0.3 : 0.14;
      const gone = blooms && some((wave[0] + shift - x) / soft + 0.5), bud = blooms && some((x - wave[1] - shift) / soft + 0.5);
      if (!dry) {
        let lift = T.grow ? (small0 < 0.25 && !young ? Math.min(1.35, 0.45 + 0.12 * t) : t < 2 ? 0.6 : L.lean + 0.3 * (1 - q.k) + 0.18 * rnd()) : [0.4, 0.72, 0.95][t] || L.lean + 0.18 * rnd();
        if (L.under && blooms) lift += Math.max(0, L.under - lift) * (1 - bud);
        for (const s of [1, -1]) {
          const [d, f] = off(q.ax, _hdMul(q.side, s), lift + 0.14 * (rnd() - 0.5)), v = (0.82 + 0.2 * rnd()) * (0.72 + 0.28 * q.k) * (t < 3 ? 1.12 : 1);
          blade(B, _hdAdd(q.at, _hdMul(q.side, s * thick(q.k) * 0.7)), d, f, l * (0.94 + 0.12 * rnd()), K, [v * (1.02 + 0.08 * q.k), v, v * 0.94], rnd, (bare || q.k < 0.3 || small0 < 0.3) && !young);
          if (!B.whole() || young || bare || S.side) continue;
          // A short leafy shoot in some of the lower joints; or a side branch.
          if (q.k > 0.12 && q.k < 0.5 && rnd() < (T.shoots || 0)) {
            const g = off(q.ax, _hdMul(q.side, s), 0.7), at = _hdAdd(q.at, _hdMul(g[0], l * 0.22));
            handTube(B.pig, [q.at, at], T.thick * 0.45, 3, handLit(C.stem[1], 0.1));
            const f0 = joints([q.at, at], g[1], [0.9, 1], rnd);
            f0.forEach((e, m) => { for (const z of [1, -1]) { const w = off(e.ax, _hdMul(e.side, z), m ? 0.6 : 1.05); blade(B, e.at, w[0], w[1], l * (m ? 0.26 : 0.4), L, [v, v, v * 0.9], rnd, true); } });
          }
          if (T.boughs && q.k > T.boughs[1] && q.k < T.boughs[2] && rnd() < T.boughs[0]) {
            const g = off(q.ax, _hdMul(q.side, s), 0.75)[0];
            shoot(B, Object.assign({}, S, { at: q.at, d0: g, d1: _hdUnit(_hdLerp(g, q.ax, 0.55)), len: len * T.boughs[3] * (0.7 + 0.6 * rnd()), spin: rnd() * 6.2832, fat: 0.7, side: true }));
          }
        }
      } else if (B.whole() && small0 > 0.2 && rnd() < 0.45) {
        // Dead, it keeps a few of them, shrunk and hanging.
        const s = rnd() < 0.5 ? 1 : -1, [d, f] = off(q.ax, _hdMul(q.side, s), 1.5), c = _hdMul(C.dry, 0.75 + 0.5 * rnd()), h = most * small0 * (0.45 + 0.25 * rnd());
        handSheet(B.pig, q.at, d, f, { len: h, wid: h * 0.34, rows: 3, cols: 2, bend: [-0.5, -1.7], cup: 1.5, twist: (x) => 1.6 * x * s, col: () => handLit(c, 0.3) });
      }
      // Its flowers: in the joint, between the leaves.
      if (!blooms) continue;
      if (T.ball) ball(B, q, thick(q.k), size * (1 - 0.42 * bud) * (gone > 0.5 ? 0.86 : 1) * (0.92 + 0.16 * rnd()) * (S.st === 'budded' ? 0.8 : 1), gone, bud, dry, rnd);
      else {
        const far = some((x - Math.max(0, wave[1] + shift)) / Math.max(0.1, 1 - Math.max(0, wave[1])));
        ring(B, q, thick(q.k), size * (bud > 0.5 ? 1 - (1 - T.ring.small) * far : gone > 0.5 ? Math.min(1, (T.ring.over || 0.55) + 0.15 * t) : 1), gone, bud, S.st === 'budded' ? 1 : far, dry, rnd, S.face);
      }
    }
  }

  function build(B, o) {
    const rnd = o.rnd, H = o.H, W = o.W, st = o.stage in STAGES ? o.stage : 'leaf', C = colours(), tall = T.tall || 0.5;
    const v2 = o.v ? 1 : 0, many = B.n(T.stems[v2], T.stems[2]), all = many + (T.fill ? B.n(T.fill[v2], T.fill[2]) : 0);
    for (let i = 0; i < all; i++) {
      // The leafy ones without a flower stand lower, between the others.
      const bare = (i * 0.7548777 + 0.2) % 1 >= many / all, az = i * 2.39996 + rnd() * 0.5, out = Math.sqrt((i + 0.5) / all), spin = rnd() * 6.2832;
      const at = [Math.cos(az) * W * T.out * out, 0, Math.sin(az) * W * T.out * out], d0 = handDir(az, 1.571 - 0.03 - T.lean * out * (0.6 + 0.8 * rnd()));
      const len = H * (T.high[0] + T.high[1] * rnd()) * (1 - 0.1 * out) * (bare ? 0.5 + 0.34 * rnd() : 1);
      shoot(B, { at: at, d0: d0, d1: _hdUnit(_hdLerp(d0, [0, 1, 0], 0.65)), len: len, spin: spin, fat: bare ? 0.8 : 1, bare: bare, dry: st === 'dry', young: st === 'leaf',
                 wave: (T.waves || STAGES)[st], st: st, face: handDir(az + 0.6 * Math.sin(spin * 5), 0), size: Math.min(1.1, Math.max(0.7, H / tall)), most: Math.min(T.leaf.most, H * T.leaf.most / tall), rnd: rnd });
    }
  }

  function stage(p, month) {
    if (typeof diedBack === 'function' && diedBack(p, month)) return 'dry';
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    const ph = handPhase(month, p.bloom_start || 7, p.bloom_end || 8);
    if (ph < -1.5) return 'leaf';
    if (ph < 0) return 'budded';
    if (ph < 0.3) return 'flower';
    if (ph < 0.8) return 'full';
    if (ph <= 1) return 'late';
    return 'seed';
  }

  for (const key in KINDS) {
    HAND_MODELS[key] = {
      key: key, variants: 2, leaf: KINDS[key].green, stage: stage,
      build: (B, o) => { T = KINDS[key]; build(B, o); },
      rises: { leaf: true, budded: true },
    };
  }
  if (typeof module !== 'undefined') module.exports = { stage: stage, STAGES: STAGES };
})();

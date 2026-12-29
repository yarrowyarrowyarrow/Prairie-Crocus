// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The currants and the gooseberry, their strings of small flowers and then
//    of berries, made by hand (V4.72, F369) ─────────────────────────────────
//
// Seven of the genus *Ribes*. What the app drew for all of them was one round
// head of white petals and one hanging bunch of dots. In the photographs
// (iNaturalist photo ids) each is told from the next by its flower and by how
// its string is held:
//
//   * **Northern Black Currant**, *R. hudsonianum*: a string of 15 to 40 that
//     stands, or leans out, over the leaves (657010898, 12 cm long); white stars
//     8 mm across, five narrow points round a green cup, cream anthers
//     (386160328); shut, a tight knot of green-white eggs (509009758). In fruit
//     it bends over: green berries with paler lines (291027407), then black
//     under a grey bloom;
//   * **Skunk Currant**, *R. glandulosum*: short strings that rise from low
//     sprawling stems, 6 to 12 flowers of 7 mm, five round cream petals with a
//     yellow middle and red-tipped stamens, the buds pink (503050101,
//     503125913); berries yellow-green, then clear red, **bristling** all over
//     with fine hairs, a brown wisp at the end of each (293569378, 295384447);
//   * **Wild Black Currant**, *R. americanum*: hanging strings of 8 to 14
//     yellow-green **bells** a centimetre long, five straps rolled back from the
//     mouth and a short pale crown standing in it (388762004, 75076769,
//     392670896); two to five large berries, glossy black, each with the dead
//     flower on its end like a beak (308767194);
//   * **Wild Red Currant**, *R. triste*: two or three strings from one place on
//     the bare wood **below** the leaves, 8 to 14 flat salmon-pink flowers of
//     7 mm with a dark ring in the middle (207915111, 202870644, 3681448); clear
//     shining red berries, the last at the tip still green (8770849);
//   * **Bristly Black Currant**, *R. lacustre*: loose hanging strings, flat
//     flowers of 7 mm, five blunt cream-pink to olive lobes, a salmon ring inside
//     them, big cream anthers in a dark middle, dark red hairs behind
//     (221803778, 175218206); black shining berries on orange-red strings
//     (310550180, 235574084);
//   * **Wild Gooseberry**, *R. oxyacanthoides*: one to three at a joint and no
//     string: a green-white bell, five white straps rolled back, pink at the
//     foot, five white petals standing as a crown (375391623, 470802301); a
//     berry of 12 mm, green with pale veins from end to end, reddening, with
//     the dead flower long on its end (411213917);
//   * **Golden Currant**, *R. aureum* (V5.19): five to eleven narrow golden
//     **trumpets** 15 mm long on a short stem all round, five yellow lobes laid
//     open at the mouth of each and a small red crown in it, the oldest gone
//     orange-red (163767099, 163767105, 621205922, 624093008), at every joint of
//     a dark arching stem; then round berries on thin stalks, amber, red and
//     black, the dead trumpet still on each (214012237, 583843655, 401451522).
//
// The prickles of the last two are a row each in 22e-woodybark.js, and the
// leaves are the genus's in 22c-leafrows.js.
//
// Estimates, stated (P9): the share of a shrub's shoots that carry one, and
// how many of a string's flowers set fruit; the Northern Black Currant's and
// the gooseberry's ripe colour, which no photograph here shows (they are the
// catalogue's); and how many in a string are still green when the rest are ripe.

(function () {
  const rgb = woodyHue;
  const span = (r, x) => r[0] + (r[1] - r[0]) * x;
  // The numbers of the `j`th thing on a part, the same in both its builds, so that the lighter one's hangs where the full one's does.
  const ownOf = (o) => { const seed = Math.floor(o.rnd() * 1e6); return (j) => mulberry32(seed + 7919 * j); };

  // What each row says. len, wid: the box a part is built in. way: by stage, how
  // its string runs: 1 standing, 0 straight out, -1 hanging; it is the sign that
  // decides which of the layer's frames it is built in. strings: by build, how
  // many leave the one place. F, in flower: long and many, a string's length and
  // its flowers; bare, the share of it below the first; stalk, a flower's own;
  // look, how far it turns from its stalk along the string and to the sky; then
  // the flower's own numbers, in metres (`flower`). R, in fruit, the same way.
  const KINDS = {
    'ribes hudsonianum': {
      len: 0.082, wid: 0.135, strings: [1, 2, 1, 1, 2],
      way: { bud: 0.7, flower: 0.8, late: 0.55, turn: -0.5, green: -0.5, fruit: -0.6 },
      F: { long: [0.045, 0.072], many: [17, 25], bare: 0.18, stalk: [0.0032, 0.0052], lean: 0.95, look: [0.25, 0.2], thick: 0.0007, shut: 0.16,
           ovary: [0.0028, 0.0012], cup: [0.0015, 0.0012, 0.002], sepal: { len: 0.0038, wid: 0.0021, form: 'star', lean: 1.12, roll: 0.55 },
           petal: [0.0017, 0.0011, 0.45], stamen: [0.0021, 0.0009, 0.5], bud: [0.0044, 0.0018],
           axis: '#93b358', body: '#a3bd68', white: '#f5f7f0', shade: '#cfdcbd', back: '#dbe6c9', crown: '#eef2e2', cup1: '#b7c55a', deep: '#8fa440', anther: '#eee6bb', shutA: '#a4c46c', shutB: '#e2edca' },
      R: { long: [0.045, 0.062], many: [5, 9], bare: 0.3, stalk: [0.004, 0.0065], r: 0.0046, dust: 0.5, glare: 0.35, glow: 0.12, wisp: [0.0024, 0.0014],
           axis: '#9ab15e', green: '#5f8233', pale: '#93ab58', turning: '#7d4a40', wine: '#4e2434', ripe: '#1f1b27', sky: '#8d97ae', glint: '#e8edf4', dead: '#6a4c34', left: [0.05, 0.12] },
      sit: { bud: [0.55, 640, 0.42], flower: [0.6, 700, 0.45], late: [0.6, 700, 0.45], green: [0.45, 520, 0.35], turn: [0.45, 520, 0.35], fruit: [0.45, 520, 0.35] },
    },
    'ribes glandulosum': {
      len: 0.056, wid: 0.12, strings: [1, 1, 2, 1, 2],
      way: { bud: 0.75, flower: 0.7, late: 0.6, turn: -0.12, green: -0.05, fruit: -0.2 },
      F: { long: [0.028, 0.044], many: [7, 12], bare: 0.3, stalk: [0.0045, 0.007], lean: 0.8, look: [0.2, 0.35], thick: 0.0006, shut: 0.2,
           ovary: [0.0024, 0.0012], hairs: 5, cup: [0.0012, 0.0011, 0.0016], sepal: { len: 0.0025, wid: 0.0025, form: 'round', lean: 1.12, roll: 0.25 },
           petal: [0.0011, 0.0009, 0.6], stamen: [0.0018, 0.0008, 0.55], bud: [0.0034, 0.0017],
           axis: '#94703f', body: '#a7ac58', white: '#f7f5dd', shade: '#e2dfae', back: '#ecd3bf', crown: '#e0998a', cup1: '#d4b132', deep: '#a88d22', anther: '#c9503f', shutA: '#b9b36a', shutB: '#eabfae', hair: '#7a4a34' },
      R: { long: [0.032, 0.046], many: [3, 6], bare: 0.34, stalk: [0.005, 0.0075], r: 0.0039, dust: 0, glare: 0.75, glow: 0.42, hairs: 26, wisp: [0.0021, 0.0013],
           axis: '#94512f', green: '#a3a044', pale: '#c2ba66', turning: '#d4673c', wine: '#94201a', ripe: '#bd2c1e', sky: '#efb08c', glint: '#fbf3ea', dead: '#7a4a34', hair: '#6d3220', left: [0.15, 0.3] },
      sit: { bud: [0.6, 640, 0.45], flower: [0.65, 700, 0.5], late: [0.65, 700, 0.5], green: [0.5, 560, 0.4], turn: [0.5, 560, 0.4], fruit: [0.5, 560, 0.4] },
    },
    'ribes americanum': {
      len: 0.076, wid: 0.07, strings: [1, 2, 1, 2, 1],
      way: { bud: -1, flower: -1, late: -1, turn: -1, green: -1, fruit: -1 },
      F: { long: [0.04, 0.066], many: [9, 14], bare: 0.2, stalk: [0.0012, 0.0024], lean: 0.85, look: [0.75, 0], thick: 0.0007, shut: 0.12, bract: 0.0055,
           ovary: [0.003, 0.0015], cup: [0.0044, 0.0015, 0.0021], sepal: { len: 0.0045, wid: 0.0023, form: 'strap', lean: 0.75, roll: 1.5 },
           petal: [0.0025, 0.0018, 0.12], stamen: [0.0026, 0.0007, 0.25], bud: [0.0052, 0.0017],
           axis: '#9ab15a', body: '#94ab44', white: '#e9eda6', shade: '#c9d069', back: '#dbe08a', crown: '#f4f3c2', cup1: '#cdd36a', deep: '#8a9636', anther: '#e3d896', shutA: '#94ab44', shutB: '#d3da80', leaf: '#8fae4e' },
      R: { long: [0.04, 0.058], many: [2, 6], bare: 0.42, stalk: [0.002, 0.004], r: 0.0048, dust: 0, glare: 1, glow: 0.1, wisp: [0.0042, 0.0013],
           axis: '#8fa552', green: '#7ea03a', pale: '#aec265', turning: '#7d3a2c', wine: '#3f1420', ripe: '#100d13', sky: '#93a9b6', glint: '#f2f7f9', dead: '#4a3526', left: [0.1, 0.12] },
      sit: { bud: [0.6, 700, 0.5], flower: [0.7, 800, 0.55], late: [0.7, 800, 0.55], green: [0.4, 480, 0.32], turn: [0.4, 480, 0.32], fruit: [0.4, 480, 0.32] },
    },
    'ribes triste': {
      len: 0.07, wid: 0.08, strings: [2, 3, 2, 3, 1],
      way: { bud: -1, flower: -1, late: -1, turn: -1, green: -1, fruit: -1 },
      F: { long: [0.036, 0.06], many: [8, 13], bare: 0.16, stalk: [0.003, 0.005], lean: 1.25, look: [0.1, 0.1], thick: 0.0006, shut: 0.12,
           ovary: [0.0022, 0.0011], cup: [0.0011, 0.001, 0.0017], sepal: { len: 0.0024, wid: 0.0034, form: 'round', lean: 1.4, roll: 0.1, wave: 0.3 },
           petal: [0.0009, 0.0011, 1.0], stamen: [0.0013, 0.0008, 0.6], bud: [0.003, 0.0016],
           axis: '#8f6350', body: '#a98a5e', white: '#e9aaa4', shade: '#d18580', back: '#dba597', crown: '#c3605f', cup1: '#c46a66', deep: '#96434a', anther: '#f3ddd0', shutA: '#a98a5e', shutB: '#c76f78' },
      R: { long: [0.04, 0.06], many: [4, 9], bare: 0.2, stalk: [0.003, 0.0055], r: 0.0041, dust: 0, glare: 1, glow: 0.5, wisp: [0.0012, 0.0011],
           axis: '#8c8450', green: '#8fa86c', pale: '#bcc79a', turning: '#dd7560', wine: '#a01024', ripe: '#cb162d', sky: '#f3b2b6', glint: '#ffffff', dead: '#4d3527', left: [0.06, 0.1] },
      sit: { bud: [0.45, 560, 0.34], flower: [0.5, 600, 0.38], late: [0.5, 600, 0.38], green: [0.42, 500, 0.32], turn: [0.42, 500, 0.32], fruit: [0.42, 500, 0.32] },
    },
    'ribes lacustre': {
      len: 0.072, wid: 0.09, strings: [1, 2, 1, 1, 2],
      way: { bud: -0.7, flower: -0.9, late: -0.9, turn: -1, green: -1, fruit: -1 },
      F: { long: [0.04, 0.062], many: [7, 12], bare: 0.18, stalk: [0.005, 0.008], lean: 1.2, look: [0.15, -0.05], thick: 0.0006, shut: 0.15,
           ovary: [0.0025, 0.0012], hairs: 7, cup: [0.0012, 0.0011, 0.0019], sepal: { len: 0.002, wid: 0.0029, form: 'round', lean: 1.3, roll: 0.15, wave: 0.15 },
           petal: [0.0015, 0.0021, 0.8], stamen: [0.0017, 0.0012, 0.4], bud: [0.0031, 0.0017],
           axis: '#9aab58', body: '#93a24c', white: '#dfc4ac', shade: '#bd9e70', back: '#cdb98d', crown: '#dd8c77', cup1: '#9a4433', deep: '#5c2018', anther: '#f5ecc9', shutA: '#93a24c', shutB: '#d2a894', hair: '#7a2440' },
      R: { long: [0.042, 0.06], many: [4, 8], bare: 0.24, stalk: [0.005, 0.008], r: 0.0039, dust: 0, glare: 1, glow: 0.1, hairs: 12, wisp: [0.0018, 0.0014],
           axis: '#a5583a', green: '#7d8c42', pale: '#a3a661', turning: '#7f2f28', wine: '#3c1220', ripe: '#141118', sky: '#929bb0', glint: '#f4f7fb', dead: '#a4643f', hair: '#3a2018', left: [0.03, 0.12] },
      sit: { bud: [0.55, 640, 0.42], flower: [0.6, 700, 0.48], late: [0.6, 700, 0.48], green: [0.5, 580, 0.36], turn: [0.5, 580, 0.36], fruit: [0.5, 580, 0.36] },
    },
    'ribes oxyacanthoides': {
      len: 0.034, wid: 0.05, strings: [2, 1, 3, 2, 1],
      way: { bud: -1, flower: -1, late: -1, turn: -1, green: -1, fruit: -1 },
      F: { long: [0.0045, 0.009], many: [1, 1], bare: 1, stalk: [0.002, 0.0035], lean: 0, look: [1, 0], thick: 0.0006, shut: 0.3, fine: true, bract: 0.003,
           ovary: [0.0034, 0.0016], cup: [0.0038, 0.0015, 0.0022], sepal: { len: 0.0055, wid: 0.0025, form: 'strap', lean: 0.95, roll: 1.75 },
           petal: [0.0029, 0.0021, 0.18], stamen: [0.0035, 0.0009, 0.28], bud: [0.006, 0.0019],
           axis: '#9aae5c', body: '#8fae4c', white: '#f4f2e4', shade: '#dba9a9', back: '#e0c1b4', crown: '#fcfbf3', cup1: '#cfd9a6', deep: '#93a452', anther: '#dcc368', shutA: '#8fae4c', shutB: '#dfe3c4', leaf: '#8fae4e' },
      R: { long: [0.005, 0.009], many: [1, 1], bare: 1, stalk: [0.002, 0.004], r: 0.0062, dust: 0.05, glare: 0.5, glow: 0.3, veins: 10, wisp: [0.0052, 0.0014],
           axis: '#8f9a56', green: '#8dab50', pale: '#a9bf69', vein: '#d6e0ab', turning: '#a8624e', wine: '#6e2c3c', ripe: '#4a2038', sky: '#a99bb0', glint: '#f6f4f2', dead: '#a07a54', left: [0.45, 0.3] },
      sit: { bud: [0.7, 800, 0.6], flower: [0.8, 900, 0.7], late: [0.8, 900, 0.7], green: [0.5, 600, 0.4], turn: [0.5, 600, 0.4], fruit: [0.5, 600, 0.4] },
    },
    // `aged`: the share of a string's flowers, its lowest, that are going over, the colour they go, and how far.
    'ribes aureum': {
      len: 0.064, wid: 0.078, strings: [1, 2, 1, 1, 2],
      way: { bud: 0.6, flower: 0.55, late: 0.5, turn: -0.9, green: -0.8, fruit: -1 },
      F: { long: [0.016, 0.032], many: [6, 11], bare: 0.2, stalk: [0.0015, 0.003], lean: 0.75, look: [0.45, 0.15], thick: 0.0008, shut: 0.25, aged: [0.14, '#df7434', 0.6],
           ovary: [0.0026, 0.0011], cup: [0.0105, 0.0011, 0.0017], sepal: { len: 0.0056, wid: 0.0034, form: 'strap', lean: 1.25, roll: 0.35 },
           petal: [0.0026, 0.0016, 0.2], stamen: [0.0022, 0.0009, 0.25], bud: [0.013, 0.0019],
           axis: '#9aae52', body: '#c0bb44', white: '#f8dd44', shade: '#eac02a', back: '#ecd04c', crown: '#d8502c', cup1: '#eed044', deep: '#cf9232', anther: '#f0d98a', shutA: '#c2b843', shutB: '#eec733' },
      R: { long: [0.015, 0.03], many: [2, 5], bare: 0.2, stalk: [0.003, 0.006], r: 0.0044, dust: 0, glare: 0.9, glow: 0.35, wisp: [0.0075, 0.0014],
           axis: '#93a55a', green: '#9aaa3e', pale: '#c3c454', turning: '#d8a02c', wine: '#8a1a24', ripe: '#1c1018', sky: '#a9b2c4', glint: '#ffffff', dead: '#a0704a', left: [0.12, 0.35] },
      sit: { bud: [0.55, 600, 0.35], flower: [0.6, 640, 0.35], late: [0.6, 640, 0.35], green: [0.45, 540, 0.3], turn: [0.45, 540, 0.3], fruit: [0.45, 540, 0.3] },
    },
  };
  const YOUNG = 0.35;                                 // of its grown height, how small a shrub bears none

  // Hair standing off a round body: a sliver each, dark at its head.
  function bristle(B, o, ax, len, rad, many, long, r, c0, c1) {
    for (let i = 0; i < many; i++) {
      const k = (i + 0.5) / many, s = Math.sqrt(1 - Math.pow(2 * k - 1, 2)), f = handRing(ax, i * 2.39996 + r(), 1.5708), out = _hdUnit(_hdAdd(_hdMul(f.r, s), _hdMul(ax, 2 * k - 1)));
      handSliver(B.pig, _hdAdd(o, _hdAdd(_hdMul(ax, len * k), _hdMul(f.r, rad * s * 0.97))), out, _hdPerp(out), long * (0.7 + 0.6 * r()), 0.00022, 0, handLit(c0, 0.4), handLit(c1, 0.3));
    }
  }

  // A sepal, which here does the work of a petal. A **round** one is a shallow
  // cup of six triangles; a **star**'s point and a **strap** are bent along their
  // length and need rows.
  const TIP = { star: handOutline(0.32, 0.62, 0.95, 0.8), strap: handOutline(0.62, 0.55, 0.42, 1) };
  function sepal(B, o, f, S, C, x, y, fine) {
    if (S.form === 'round') {
      const P = B.pig, at = P.pos.length / 3, side = _hdCross(f.t, f.n), w = (S.wave || 0) * S.len;
      [[0.5, 0, -0.14, 0.75], [0, 0.36, 0, 0], [0.44, 0.52, 0.04, 0.8], [0.88, 0.36, x, 1], [1, 0, y, 1], [0.88, -0.36, -x, 1], [0.44, -0.52, 0.04, 0.8], [0, -0.36, 0, 0]].forEach((q, i) => {
        const p = _hdAdd(o, _hdAdd(_hdMul(f.t, S.len * q[0]), _hdAdd(_hdMul(side, S.wid * q[1]), _hdMul(f.n, i > 2 && i < 6 ? w * q[2] - S.roll * S.len * 0.3 : S.len * q[2]))));
        _hdVert(P, p, handLit(handMix(C.shade, C.white, q[3]), 0.6), 9, 0, handLit(C.back, 0.6));
      });
      for (let j = 0; j < 6; j++) P.idx.push(at, at + 1 + j, at + 2 + j);
      P.idx.push(at, at + 7, at + 1);
      return;
    }
    handSheet(B.pig, o, f.t, f.n, { len: S.len, wid: S.wid, rows: fine ? 6 : S.form === 'strap' ? 4 : 3, cols: fine ? 2 : 1, profile: TIP[S.form], cup: S.form === 'star' ? 0.35 : 0.5,
                                    bend: (k) => -S.roll * k * k * (0.8 + 0.4 * (0.5 + 0.5 * x)), twist: 0.25 * y,
                                    col: (k) => handLit(handMix(C.shade, C.white, Math.min(1, 0.1 + 2.2 * k)), 0.6), back: (k) => handLit(handMix(C.back, C.white, 0.4 * k), 0.6) });
  }

  // One flower from its stalk's end, facing along `ax`: the berry it will be,
  // which in a currant stands below the rest of it; a cup or a tube; five
  // sepals; five petals far smaller inside them; the stamens. A metre and more
  // off, the body and a star of five.
  function flower(B, at, ax, F, C, turn, r) {
    const size = 0.9 + 0.2 * r(), [long, fat] = F.ovary.map((q) => q * size), [deep, r0, r1] = F.cup.map((q) => q * size);
    const foot = _hdAdd(at, _hdMul(ax, long * 0.92)), rim = _hdAdd(foot, _hdMul(ax, deep)), S = F.sepal, wild = r() * 6;
    if (!B.whole()) {
      const P = B.pig, tall = deep > 0.003;
      handPod(P, at, ax, long + (tall ? deep : 0.3 * deep), Math.max(fat, tall ? r1 * 0.95 : 0), tall ? 0.75 : 0.5, handLit(C.body, 0.4), handLit(tall ? handMix(C.body, C.cup1, 0.5) : C.body, 0.4), handLit(C.cup1, 0.5));
      const base = P.pos.length / 3, drop = Math.cos(S.lean + 0.4 * S.roll) * (S.len + r1);
      _hdVert(P, _hdSub(rim, _hdMul(ax, 0.3 * deep)), handLit(handMix(C.deep, C.shade, 0.3), 0.5), 9, 0, handLit(C.back, 0.5));
      for (let k = 0; k < 10; k++) {
        const f = handRing(ax, turn + Math.floor(k / 2) * 1.2566 + (k % 2 ? 0.44 : -0.44), 1.5708);
        _hdVert(P, _hdAdd(rim, _hdAdd(_hdMul(f.r, (r1 + S.len * Math.sin(S.lean + 0.3 * S.roll)) * size), _hdMul(ax, drop))), handLit(C.white, 0.6), 9, 0, handLit(C.back, 0.6));
        if (k % 2) P.idx.push(base, base + k, base + k + 1);
      }
      return;
    }
    const n = F.fine ? 8 : 5;
    woodyBall(B.pig, at, ax, long, fat, n, F.fine ? 3 : 1, (k) => handLit(_hdMul(C.body, 0.85 + 0.25 * k), 0.35));
    if (F.hairs) bristle(B, at, ax, long, fat, F.hairs, 0.0009, r, C.hair, C.hair);
    handLathe(B.pig, foot, ax, deep > 0.003 ? [[-0.0002, r0 * 0.7], [deep * 0.35, r0], [deep, r1], [deep * 0.8, r1 * 0.8], [deep * 0.45, 0]] : [[-0.0002, r0], [deep, r1], [deep * 0.45, 0]], n + (F.fine ? 0 : 1),
              (k, a) => handLit(k > 0.7 ? C.deep : k > 0.6 ? C.cup1 : handMix(C.body, C.cup1, 0.3 + k), 0.45));
    for (let k = 0; k < 5; k++) {
      const x = Math.sin(wild + k * 2.3), y = Math.sin(wild * 1.7 + k * 3.9), f = handRing(ax, turn + k * 1.2566 + 0.1 * y, S.lean + 0.16 * x);
      sepal(B, _hdAdd(rim, _hdMul(f.r, r1 * 0.86)), f, Object.assign({}, S, { len: S.len * size, wid: S.wid * size }), C, x, y, F.fine);
      const g = handRing(ax, turn + 0.6283 + k * 1.2566, F.petal[2] + 0.12 * y);
      handKite(B.pig, _hdAdd(rim, _hdMul(g.r, r1 * 0.7)), g.t, _hdCross(g.t, g.n), F.petal[0] * size, F.petal[1] * size, 0.6, handLit(handMix(C.cup1, C.crown, 0.6), 0.55), handLit(C.crown, 0.6));
      // A stamen: its thread, and its head across the end of it.
      const h = handRing(ax, turn + k * 1.2566 + 0.2 * x, F.stamen[2]), from = _hdAdd(rim, _hdAdd(_hdMul(h.r, r1 * 0.42), _hdMul(ax, -0.35 * Math.min(deep, 0.002)))), head = _hdAdd(from, _hdMul(h.t, F.stamen[0] * size));
      handSliver(B.pig, from, h.t, _hdCross(h.t, h.n), F.stamen[0] * size, 0.0003, 0, handLit(C.crown, 0.5), handLit(C.anther, 0.5));
      handKite(B.pig, _hdSub(head, _hdMul(h.t, F.stamen[1] * 0.4)), h.t, _hdCross(h.t, h.n), F.stamen[1] * 1.2, F.stamen[1], 0.5, handLit(_hdMul(C.anther, 0.85), 0.4), handLit(C.anther, 0.4));
    }
  }

  // One still shut: the berry it will be, and an egg on it.
  function shut(B, at, ax, F, C, r) {
    const size = 0.85 + 0.3 * r(), [long, fat] = F.ovary.map((q) => q * size * 0.9);
    if (!B.whole()) { handPod(B.pig, at, ax, long + F.bud[0] * size * 0.8, F.bud[1] * size, 0.6, handLit(C.body, 0.4), handLit(handMix(C.shutA, C.shutB, 0.6), 0.45), handLit(C.shutB, 0.5)); return; }
    woodyBall(B.pig, at, ax, long, fat, 5, 1, () => handLit(C.body, 0.35));
    woodyBall(B.pig, _hdAdd(at, _hdMul(ax, long * 0.85)), ax, F.bud[0] * size, F.bud[1] * size, F.fine ? 7 : 5, F.fine ? 3 : 2, (k, a) => handLit(handMix(C.shutA, C.shutB, 0.15 + 1.1 * k + 0.12 * Math.cos(5 * a)), 0.45));
  }

  // The flower a fruit came from, dead on its end: a beak, or a wisp.
  function wisp(B, at, ax, R, C, r) {
    const [long, wide] = R.wisp;
    if (!B.whole()) { handSliver(B.pig, at, ax, _hdPerp(ax), long, wide * 1.3, 1, handLit(C.dead, 0.2), handLit(C.dead, 0.2)); return; }
    if (long > 0.003) handLathe(B.pig, _hdSub(at, _hdMul(ax, 0.0003)), ax, [[0, wide * 0.5], [long * 0.45, wide * 0.34], [long * 0.75, wide * 0.55], [long * 0.7, 0]], 5, (k, a) => handLit(_hdMul(C.dead, 0.8 + 0.35 * Math.sin(a * 2 + 6 * k)), 0.2));
    for (let j = 0; j < 5; j++) {
      const f = handRing(ax, j * 1.2566 + r(), 0.25 + 0.6 * r());
      handKite(B.pig, _hdAdd(at, _hdMul(ax, long > 0.003 ? long * 0.6 : 0)), f.t, _hdCross(f.t, f.n), (long > 0.003 ? long * 0.45 : long) * (0.8 + 0.5 * r()), wide * 0.55, 0.5, handLit(C.dead, 0.2), handLit(_hdMul(C.dead, 0.7), 0.2));
    }
  }

  // One berry from its stalk's end. What the eye takes for its shine is painted:
  // a pale band toward `sky`, and a point of light in the middle of it. `veins`:
  // pale lines from one end to the other, under the skin.
  // (`few`: how many sides it has in its lighter build.)
  function berry(B, at, ax, rad, R, C, own, sky, unripe, r, few) {
    const U = _hdPerp(ax), V = _hdCross(ax, U), whole = B.whole(), turn = r();
    const face = (k, a, vein) => {
      const t = 2 * k - 1, s = Math.sqrt(Math.max(0, 1 - t * t)), n = _hdAdd(_hdMul(ax, t), _hdAdd(_hdMul(U, Math.cos(a) * s), _hdMul(V, Math.sin(a) * s))), d = _hdDot(n, sky);
      let c = vein ? handMix(own, C.vein, 0.7 * (unripe ? 1 : 0.22)) : own;
      if (R.dust && !unripe) c = handMix(c, C.sky, R.dust * Math.max(0, Math.min(1, (d + 0.6) / 1.5)));
      c = handMix(_hdMul(c, 0.82 + 0.18 * Math.max(0, d)), C.sky, (whole ? 0.16 : 0.1) * Math.max(0, d));
      return handLit(handMix(c, C.glint, R.glare * (unripe ? 0.5 : 1) * (whole ? Math.max(0, Math.min(1, (d - 0.92) / 0.07)) : 0.35 * Math.max(0, (d - 0.6) / 0.4))), R.glow * (unripe ? 1.2 : 1));
    };
    if (!whole) { woodyBall(B.pig, at, ax, 2 * rad, rad, few, 2, (k, a) => face(k, a)); return; }
    const sides = R.veins ? 2 * R.veins : 10;
    handLathe(B.pig, at, ax, handEgg(2 * rad, rad, R.veins ? 9 : 8, 1, 0.5), sides, (k, a) => face(k, a, R.veins && Math.round(a / 6.2832 * sides) % 2 === 0));
    if (R.hairs) bristle(B, at, ax, 2 * rad, rad, R.hairs, 0.001, () => (r() + turn) % 1, unripe ? handMix(C.pale, C.hair, 0.3) : handMix(own, C.hair, 0.5), C.hair);
  }

  // The part: one to three strings from one place. In the frame that hangs, +y is
  // down and a string that hangs runs along it; in the one that stands, +y is up.
  // Each leaves the wood outward and turns to its way.
  function strings(B, o, T) {
    const st = o.stage, ripe = st === 'green' || st === 'turn' || st === 'fruit', D = ripe ? T.R : T.F, way = T.way[st], up = way > 0 ? 1 : -1, own = ownOf(o), r0 = own(0);
    if (!D.C) { D.C = {}; for (const k in D) if (typeof D[k] === 'string' && D[k][0] === '#') D.C[k] = rgb(D[k]); }
    if (D.aged && !D.old) { D.old = Object.assign({}, D.C); for (const k of ['white', 'shade', 'back', 'cup1', 'body']) D.old[k] = handMix(D.C[k], rgb(D.aged[1]), D.aged[2]); }
    const C = D.C, n = T.strings[o.v % T.strings.length], spin = r0() * 6.283, sky = _hdUnit([0.3, 0.8 * up, 0.5]), whole = B.whole();
    for (let i = 0; i < n; i++) {
      const r = own(i + 1), a = spin + i * 6.2832 / n + 0.7 * (r() - 0.5), c = Math.cos(a), s = Math.sin(a), long = span(D.long, r()) * (st === 'bud' ? 0.6 : 1), level = Math.sqrt(1 - way * way);
      const away = _hdUnit([c, 0.45, s]), to = _hdUnit([c * level + 0.22 * (r() - 0.5), Math.abs(way), s * level + 0.22 * (r() - 0.5)]);
      const line = handPath([0.0012 * c, 0, 0.0012 * s], away, to, long, B.n(D.bare < 1 ? 7 : 3, D.bare < 1 ? 3 : 1), 0.5);
      handTube(B.pig, line, (k) => D.thick ? D.thick * (1 - 0.4 * k) : 0.0006 * (1 - 0.35 * k), B.n(4, 3), handLit(C.axis, 0.3), 1);
      const lots = Math.round(span(D.many, r())), turn = r() * 6.283;
      for (let j = 0; j < lots; j++) {
        const q = own(100 * (i + 1) + j), x = (j + 0.5) / lots, on = handAlong(line, D.bare < 1 ? D.bare + (0.99 - D.bare) * (j + 0.35 + 0.3 * q()) / lots : 1);
        // Its own stalk, shorter to the tip, and which way it faces from the end of it.
        const f = handRing(on.dir, turn + j * 2.39996 + 0.5 * (q() - 0.5), ripe ? 0.95 : D.lean + 0.25 * (q() - 0.5)), stalk = span(D.stalk, q()) * (1 - 0.3 * x);
        const end = _hdAdd(on.at, _hdMul(f.t, stalk));
        if (whole) handTube(B.pig, [on.at, end], 0.0003, 3, handLit(C.axis, 0.3)); else handSliver(B.pig, on.at, f.t, _hdCross(on.dir, f.r), stalk, 0.0007, 1, handLit(C.axis, 0.3), handLit(C.axis, 0.3));
        if (whole && D.bract) handKite(B.pig, on.at, handRing(on.dir, turn + j * 2.39996 + 0.4, 0.8).t, _hdCross(on.dir, f.r), D.bract, D.bract * 0.3, 0.4, handLit(C.leaf, 0.4), handLit(C.leaf, 0.4));
        if (!ripe) {
          const ax = _hdUnit(_hdAdd(f.t, _hdAdd(_hdMul(on.dir, D.look[0]), [0, D.look[1] * up, 0])));
          // It opens from its foot to its tip. In its last month the oldest have set.
          if (st === 'bud' || x > 1 - D.shut * (st === 'late' ? 0.4 : 1)) shut(B, end, ax, D, C, q);
          else if (st === 'late' && (D.bare < 1 ? x : q()) < 0.45) setting(B, end, ax, T, C, q);
          else flower(B, end, ax, D, D.old && x < D.aged[0] * (0.6 + 0.8 * q()) * (st === 'late' ? 1.6 : 1) ? D.old : C, q() * 6.283, q);
          continue;
        }
        // Berries hang from their stalks whatever the string does.
        const ax = _hdUnit(_hdAdd(_hdMul(f.t, 0.7), [0, -0.75 * up * (up > 0 ? 0.35 : 1), 0])), x1 = q(), x2 = q(), tip = 0.6 * Math.max(0, x - 0.7);
        const [raw, red] = st === 'green' ? [1, 0] : st === 'turn' ? [0.72, 0.28] : [D.left[0] + tip, D.left[1]];
        const unripe = x1 < raw, col = unripe ? handMix(C.green, C.pale, x2) : x1 < raw + red ? handMix(C.turning, C.wine, x2) : handMix(C.ripe, C.wine, 0.35 * x2 * x2);
        const rad = D.r * (0.86 + 0.24 * q()) * (st === 'green' ? 0.72 : unripe ? 0.84 : 1);
        berry(B, end, ax, rad, D, C, col, sky, unripe, q, n * lots > 16 ? 4 : 5);
        wisp(B, _hdAdd(end, _hdMul(ax, 2 * rad)), ax, D, C, q);
      }
      // Where flowers set nothing, their stalks are still on it.
      if (whole && ripe && D.bare < 1) for (let j = 0; j < 5; j++) {
        const q = handAlong(line, D.bare * 0.8 + (1 - D.bare * 0.8) * r());
        handSliver(B.pig, q.at, handRing(q.dir, r() * 6.283, 1).t, q.dir, 0.0024 + 0.0016 * r(), 0.0005, 0, handLit(C.axis, 0.3), handLit(C.dead, 0.3));
      }
    }
  }

  // A flower whose berry has begun: a green bead with what is left of it on its end.
  function setting(B, at, ax, T, C, r) {
    const R = T.R, long = R.r * (0.85 + 0.35 * r()), fat = long * 0.48, green = handMix(rgb(R.green), rgb(R.pale), 0.6 * r()), dead = rgb(R.dead), end = _hdAdd(at, _hdMul(ax, long * 0.96));
    if (!B.whole()) { handPod(B.pig, at, ax, long * 1.35, fat, 0.4, handLit(green, 0.35), handLit(green, 0.4), handLit(dead, 0.3)); return; }
    woodyBall(B.pig, at, ax, long, fat, 6, 2, (k, a) => handLit(_hdMul(green, 0.8 + 0.3 * k + 0.1 * Math.cos(a)), 0.4));
    for (let j = 0; j < 4; j++) {
      const f = handRing(ax, j * 1.5708 + r(), 0.3 + 0.5 * r());
      handKite(B.pig, end, f.t, _hdCross(f.t, f.n), R.wisp[0] * (0.5 + 0.4 * r()), R.wisp[1] * 0.6, 0.5, handLit(handMix(dead, C.white, 0.35), 0.3), handLit(dead, 0.2));
    }
  }

  // Its year, from the plant's own months (22k-woodyparts.js woodyYear).
  function stage(p, month) {
    if ((p.opacity == null ? 1 : p.opacity) < 0.25 || (p.drawn && p.drawn.mature_h && p.height_m < YOUNG * p.drawn.mature_h)) return '';
    const y = woodyYear(p, month), b = y.bloom, f = y.fruit;
    if (b !== null && b >= 0 && b <= 1) return b < 1 ? 'flower' : 'late';
    if (f !== null && f >= 0 && f <= 1) return 'fruit';
    if (b !== null && b > 1 && f !== null && f < 0) return f > -1.5 ? 'turn' : 'green';
    if (b !== null && b < 0 && b > -1.5 && !y.bare) return 'bud';
    return '';
  }

  for (const key in KINDS) {
    const T = KINDS[key];
    WOODY_MODELS[key] = {
      key: key, makes: { flowers: true, fruit: true }, spread: 1,
      parts: [{
        name: 'string', len: T.len, wid: T.wid, variants: 5, tile: 128, stage: stage,
        sit: { share: (s) => T.sit[s][0], most: (s) => T.sit[s][1], ends: (s) => T.sit[s][2], how: (s) => (T.way[s] > 0 ? 'up' : 'hang'), back: 0.06 },
        build: (B, o) => strings(B, o, T),
      }],
    };
  }
})();

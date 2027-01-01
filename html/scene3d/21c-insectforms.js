// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// ── Bees, wasps and flies, built (V5.30, F173) ──────────────────────────────
//
// Two insects in three of those a yard is visited by are one plan: a head with its eyes
// and feelers, a thorax that carries the wings and the legs, and an abdomen of six plates.
// What tells a yellowjacket from a hoverfly from a bumble bee is how wide, how long and
// how joined, so each form is a row of numbers here (IN_FORMS) and one builder reads it.
// The colours are the species' (`app.look`, src/insect_forms.py; a bee's own fields).
//
// A row, in body lengths, half widths and half heights:
//   stand     the thorax's middle above the ground, standing
//   head      [w, h, long, up, where along z]     face: how much of it is another colour
//   eye       [w, h, long, x, y, z]               feel: [kind, length, thickness]
//   tho       [w, h, long]
//   waist     [length, thickness]
//   ab        {w, h, len, up, droop, line: how wide down its length, ends: [round, round]}
//   leg       [how long, how thick, the hind pair over the others]
//   wing      {fore: [len, wid], hind, root: [x, up, z], rest, sheet, sweep}
//   fur       {tho: [hairs, length], ab, head}

// A smooth line through [[at, how much], …] that never swings past what it is given.
function inCurve(pts) {
  const n = pts.length, d = [], m = [];
  for (let i = 0; i < n - 1; i++) d.push((pts[i + 1][1] - pts[i][1]) / (pts[i + 1][0] - pts[i][0]));
  for (let i = 0; i < n; i++) m.push(i === 0 ? d[0] : i === n - 1 ? d[n - 2] : d[i - 1] * d[i] <= 0 ? 0 : 2 / (1 / d[i - 1] + 1 / d[i]));
  return (t) => {
    let i = 0;
    while (i < n - 2 && t > pts[i + 1][0]) i++;
    const h = pts[i + 1][0] - pts[i][0], u = Math.max(0, Math.min(1, (t - pts[i][0]) / h)), v = u * u, w = v * u;
    return (2 * w - 3 * v + 1) * pts[i][1] + (w - 2 * v + u) * h * m[i] + (3 * v - 2 * w) * pts[i + 1][1] + (w - v) * h * m[i + 1];
  };
}
// Its ends rounded off over the first and the last of it.
function inEnds(line, a, b) {
  const cap = (x) => (x >= 1 ? 1 : Math.sqrt(Math.max(0, 1 - (1 - x) * (1 - x))));
  return (t) => line(t) * cap(t / (a || 1e-6)) * cap((1 - t) / (b || 1e-6));
}
// Where the rings of such a solid go: close together over its ends, and wherever its colour changes.
function inRings(a, b, more) {
  const T = [0, 1];
  for (let k = 1; k <= 4; k++) { const c = 1 - Math.cos((k / 4) * Math.PI / 2); T.push(a * c, 1 - b * c); }
  for (const t of more) if (t > a && t < 1 - b) T.push(t);
  return T.sort((x, y) => x - y).filter((t, i, all) => !i || t - all[i - 1] > 1e-3);
}

const _IN_LINES = {
  cone: [[0, 0.92], [0.22, 1], [0.5, 0.9], [0.8, 0.5], [1, 0.1]],            // a yellowjacket's, cut off square in front
  spindle: [[0, 0.3], [0.12, 0.62], [0.34, 1], [0.62, 0.88], [0.86, 0.45], [1, 0.1]],   // a paper wasp's
  pear: [[0, 0.14], [0.16, 0.5], [0.42, 1], [0.68, 0.9], [0.88, 0.5], [1, 0.12]],
  jug: [[0, 0.1], [0.16, 0.16], [0.28, 0.5], [0.34, 0.5], [0.4, 0.42], [0.56, 1], [0.76, 0.84], [0.92, 0.4], [1, 0.1]],   // a potter wasp's
  oval: [[0, 0.72], [0.3, 1], [0.6, 0.92], [0.85, 0.6], [1, 0.24]],
  broad: [[0, 0.82], [0.28, 1], [0.66, 0.97], [0.88, 0.66], [1, 0.3]],       // a bumble bee's, a bee fly's
  tube: [[0, 0.8], [0.2, 0.96], [0.6, 1], [0.85, 0.82], [1, 0.45]],
  wand: [[0, 0.3], [0.2, 0.42], [0.55, 0.9], [0.8, 1], [0.94, 0.7], [1, 0.3]],   // a conopid's, a thread-waisted hoverfly's
  knots: [[0, 0.4], [0.1, 0.8], [0.17, 0.62], [0.3, 1], [0.37, 0.8], [0.5, 1], [0.57, 0.8], [0.7, 0.86], [0.76, 0.66], [0.9, 0.5], [1, 0.14]],   // a weevil wasp's
};

const _WASP = { stand: 0.2, head: [0.13, 0.12, 0.06, -0.01, -0.225], eye: [0.045, 0.085, 0.05, 0.092, 0.012, -0.235], feel: ['elbow', 0.34, 0.011], tho: [0.125, 0.125, 0.17], waist: [0.02, 0.02],
  ab: { w: 0.14, h: 0.13, len: 0.52, up: -0.02, droop: 0.12, line: 'cone', ends: [0.1, 0.04] }, leg: [1, 0.0115, 1.25],
  wing: { fore: [0.72, 0.2], hind: [0.48, 0.16], root: [0.07, 0.085, -0.03], rest: 'along', sheet: 'bee', sweep: 0.35 }, fur: { tho: [60, 0.035], head: [20, 0.03] } };
const _FLY = { stand: 0.17, head: [0.15, 0.14, 0.075, 0.005, -0.215], eye: [0.085, 0.125, 0.07, 0.078, 0.02, -0.215], feel: ['stub', 0.07, 0.011], tho: [0.14, 0.135, 0.16], waist: [0, 0.07],
  ab: { w: 0.15, h: 0.1, len: 0.5, up: -0.02, droop: 0.1, line: 'oval', ends: [0.08, 0.1] }, leg: [0.9, 0.01, 1.15],
  wing: { fore: [0.78, 0.27], hind: null, root: [0.085, 0.085, -0.02], rest: 'delta', sheet: 'fly', sweep: 0.3 }, fur: { tho: [70, 0.03] } };
const _BEE = { stand: 0.2, head: [0.145, 0.125, 0.075, -0.02, -0.235], eye: [0.045, 0.095, 0.055, 0.115, 0.008, -0.24], feel: ['elbow', 0.27, 0.011], tho: [0.155, 0.15, 0.175], waist: [0.005, 0.05],
  ab: { w: 0.155, h: 0.135, len: 0.5, up: -0.02, droop: 0.14, line: 'broad', ends: [0.14, 0.1] }, leg: [0.95, 0.0135, 1.25],
  wing: { fore: [0.66, 0.22], hind: [0.44, 0.17], root: [0.075, 0.115, -0.03], rest: 'flat', sheet: 'bee', sweep: 0.42 }, fur: { tho: [520, 0.046], ab: [150, 0.03], head: [100, 0.034] } };
// `base` with some of it changed, a part of a part at a time.
function _inLike(base, more) {
  const out = Object.assign({}, base);
  for (const k of Object.keys(more)) out[k] = more[k] && typeof more[k] === 'object' && !Array.isArray(more[k]) && base[k] ? Object.assign({}, base[k], more[k]) : more[k];
  return out;
}
const IN_FORMS = {
  // ── wasps
  yellowjacket: _WASP,
  paperwasp: _inLike(_WASP, { stand: 0.23, tho: [0.105, 0.11, 0.17], head: [0.115, 0.105, 0.055, 0, -0.215], eye: [0.04, 0.078, 0.046, 0.08, 0.012, -0.225], waist: [0.03, 0.016], ab: { w: 0.112, h: 0.108, len: 0.53, line: 'spindle', droop: 0.2, ends: [0.05, 0.04] }, leg: [1.25, 0.0105, 1.25], wing: { fore: [0.76, 0.17] } }),
  potterwasp: _inLike(_WASP, { stand: 0.22, tho: [0.11, 0.115, 0.15], head: [0.11, 0.105, 0.055, 0, -0.2], eye: [0.036, 0.075, 0.044, 0.078, 0.01, -0.208], waist: [0.03, 0.014], ab: { w: 0.125, h: 0.12, len: 0.6, line: 'jug', droop: 0.25, ends: [0.02, 0.04] }, leg: [1.1, 0.01, 1.2], wing: { fore: [0.62, 0.15] } }),
  masonwasp: _inLike(_WASP, { tho: [0.115, 0.115, 0.17], head: [0.115, 0.11, 0.056, -0.005, -0.222], eye: [0.038, 0.08, 0.046, 0.082, 0.01, -0.23], waist: [0.025, 0.022], ab: { w: 0.112, h: 0.108, len: 0.5, line: 'cone', droop: 0.16, ends: [0.14, 0.05] }, leg: [0.9, 0.0105, 1.2], wing: { fore: [0.6, 0.15] } }),
  threadwaist: _inLike(_WASP, { stand: 0.27, tho: [0.068, 0.075, 0.155], head: [0.085, 0.08, 0.042, 0.012, -0.195], eye: [0.03, 0.06, 0.034, 0.06, 0.02, -0.2], feel: ['thread', 0.3, 0.008], waist: [0.26, 0.011], ab: { w: 0.06, h: 0.064, len: 0.36, up: -0.015, line: 'pear', droop: 0.12, ends: [0.02, 0.05] }, leg: [1.5, 0.0085, 1.35], wing: { fore: [0.46, 0.12], hind: [0.3, 0.1], rest: 'flat' }, fur: { tho: [50, 0.03] } }),
  muddauber: _inLike(_WASP, { stand: 0.27, tho: [0.082, 0.09, 0.17], head: [0.095, 0.09, 0.048, 0.01, -0.215], eye: [0.032, 0.066, 0.038, 0.068, 0.02, -0.222], feel: ['thread', 0.3, 0.009], waist: [0.2, 0.012], ab: { w: 0.08, h: 0.082, len: 0.34, up: 0.01, line: 'pear', droop: 0.12, ends: [0.02, 0.05] }, leg: [1.5, 0.0095, 1.35], wing: { fore: [0.56, 0.15], hind: [0.36, 0.11], rest: 'flat' } }),
  digger: _inLike(_WASP, { stand: 0.25, tho: [0.1, 0.105, 0.185], head: [0.112, 0.105, 0.055, 0.006, -0.235], eye: [0.038, 0.08, 0.044, 0.08, 0.016, -0.242], feel: ['thread', 0.3, 0.01], waist: [0.075, 0.015], ab: { w: 0.098, h: 0.098, len: 0.43, line: 'pear', droop: 0.14, ends: [0.03, 0.05] }, leg: [1.35, 0.0115, 1.3], wing: { fore: [0.62, 0.17], hind: [0.42, 0.13], rest: 'flat' }, fur: { tho: [110, 0.035], head: [30, 0.03] } }),
  squarehead: _inLike(_WASP, { stand: 0.18, tho: [0.125, 0.12, 0.165], head: [0.15, 0.128, 0.085, -0.005, -0.245], eye: [0.045, 0.1, 0.07, 0.115, 0.006, -0.262], feel: ['elbow', 0.2, 0.01], waist: [0.025, 0.022], ab: { w: 0.122, h: 0.108, len: 0.5, line: 'spindle', droop: 0.12, ends: [0.05, 0.04] }, leg: [0.85, 0.0125, 1.2], wing: { fore: [0.56, 0.17], hind: [0.38, 0.13], rest: 'flat' } }),
  weevilwasp: _inLike(_WASP, { stand: 0.18, tho: [0.115, 0.115, 0.16], head: [0.13, 0.115, 0.07, -0.005, -0.23], eye: [0.042, 0.09, 0.055, 0.098, 0.006, -0.242], feel: ['elbow', 0.22, 0.01], waist: [0.03, 0.02], ab: { w: 0.105, h: 0.095, len: 0.53, line: 'knots', droop: 0.14, ends: [0.04, 0.04] }, leg: [0.85, 0.0115, 1.2], wing: { fore: [0.55, 0.16], hind: [0.38, 0.12], rest: 'flat' } }),
  sandwasp: _inLike(_WASP, { stand: 0.19, tho: [0.14, 0.135, 0.17], head: [0.142, 0.13, 0.066, 0, -0.232], eye: [0.055, 0.108, 0.058, 0.1, 0.014, -0.238], feel: ['elbow', 0.2, 0.01], waist: [0.01, 0.05], ab: { w: 0.138, h: 0.115, len: 0.53, line: 'cone', droop: 0.1, ends: [0.14, 0.05] }, leg: [0.9, 0.0125, 1.2], wing: { fore: [0.6, 0.18], hind: [0.42, 0.14], rest: 'flat' }, fur: { tho: [160, 0.045], head: [40, 0.035], ab: [30, 0.025] } }),
  spiderwasp: _inLike(_WASP, { stand: 0.27, tho: [0.085, 0.095, 0.18], head: [0.1, 0.095, 0.05, 0, -0.228], eye: [0.034, 0.072, 0.04, 0.072, 0.012, -0.234], feel: ['thread', 0.42, 0.01], waist: [0.025, 0.016], ab: { w: 0.085, h: 0.088, len: 0.47, line: 'spindle', droop: 0.14, ends: [0.05, 0.04] }, leg: [1.65, 0.0105, 1.45], wing: { fore: [0.66, 0.18], hind: [0.44, 0.14], rest: 'flat' }, fur: { tho: [20, 0.025] } }),
  cuckoowasp: _inLike(_WASP, { stand: 0.19, tho: [0.145, 0.135, 0.2], head: [0.14, 0.115, 0.065, -0.02, -0.262], eye: [0.04, 0.085, 0.05, 0.108, 0, -0.268], feel: ['elbow', 0.24, 0.011], waist: [0.012, 0.05], ab: { w: 0.14, h: 0.125, len: 0.44, line: 'broad', droop: 0.26, ends: [0.12, 0.1], plates: 3 }, leg: [0.8, 0.0115, 1.1], wing: { fore: [0.56, 0.17], hind: [0.36, 0.12], rest: 'flat' }, fur: { tho: [16, 0.022] } }),
  ichneumon: _inLike(_WASP, { stand: 0.24, tho: [0.072, 0.082, 0.155], head: [0.08, 0.078, 0.042, 0.006, -0.195], eye: [0.03, 0.056, 0.034, 0.056, 0.012, -0.2], feel: ['thread', 0.62, 0.0075], waist: [0.07, 0.014], ab: { w: 0.062, h: 0.07, len: 0.5, line: 'spindle', droop: 0.02, ends: [0.04, 0.05] }, tail: [0.26, 0.0045], leg: [1.4, 0.0095, 1.45], wing: { fore: [0.6, 0.18], hind: [0.4, 0.13], rest: 'flat' }, fur: null }),
  chalcid: _inLike(_WASP, { stand: 0.19, tho: [0.15, 0.16, 0.2], head: [0.14, 0.13, 0.055, -0.045, -0.235], eye: [0.045, 0.085, 0.045, 0.1, -0.03, -0.24], feel: ['elbow', 0.24, 0.014], waist: [0.02, 0.03], ab: { w: 0.13, h: 0.145, len: 0.46, line: 'broad', droop: 0.2, ends: [0.14, 0.08] }, thigh: 0.055, leg: [0.85, 0.0125, 1.05], wing: { fore: [0.56, 0.17], hind: null, rest: 'flat' }, fur: { tho: [30, 0.025] } }),
  gallwasp: _inLike(_WASP, { stand: 0.22, tho: [0.13, 0.155, 0.17], head: [0.11, 0.11, 0.05, -0.075, -0.19], eye: [0.036, 0.062, 0.04, 0.078, -0.06, -0.2], feel: ['thread', 0.5, 0.012], waist: [0.015, 0.03], ab: { w: 0.11, h: 0.17, len: 0.5, up: -0.03, line: 'oval', droop: 0.18, ends: [0.2, 0.12], plates: 2 }, leg: [1.05, 0.0125, 1.15], wing: { fore: [0.95, 0.32], hind: [0.6, 0.2], rest: 'flat' }, fur: null }),
  sawfly: _inLike(_WASP, { stand: 0.17, tho: [0.13, 0.115, 0.17], head: [0.13, 0.11, 0.06, -0.01, -0.222], eye: [0.038, 0.066, 0.042, 0.1, 0.006, -0.23], feel: ['thread', 0.26, 0.012], waist: [0, 0.1], ab: { w: 0.125, h: 0.105, len: 0.54, line: 'tube', droop: 0.06, ends: [0.05, 0.12], plates: 8 }, leg: [0.9, 0.0125, 1.15], wing: { fore: [0.72, 0.22], hind: [0.5, 0.18], rest: 'flat' }, fur: { tho: [40, 0.025] } }),
  horntail: _inLike(_WASP, { stand: 0.13, tho: [0.095, 0.09, 0.14], head: [0.085, 0.08, 0.048, 0, -0.18], eye: [0.026, 0.045, 0.03, 0.066, 0.008, -0.186], feel: ['thread', 0.24, 0.009], waist: [0, 0.085], ab: { w: 0.09, h: 0.088, len: 0.66, line: 'tube', droop: 0, ends: [0.04, 0.1], plates: 8 }, tail: [0.1, 0.012], leg: [0.75, 0.0095, 1.15], wing: { fore: [0.7, 0.17], hind: [0.46, 0.13], rest: 'flat' }, fur: { tho: [40, 0.02] } }),
  // ── flies
  hoverfly: _FLY,
  slimhover: _inLike(_FLY, { stand: 0.16, tho: [0.108, 0.108, 0.145], head: [0.128, 0.118, 0.065, 0.005, -0.195], eye: [0.072, 0.105, 0.06, 0.066, 0.016, -0.195], ab: { w: 0.075, h: 0.058, len: 0.58, line: 'tube', ends: [0.05, 0.1] }, leg: [0.95, 0.008, 1.15], wing: { fore: [0.76, 0.22] }, fur: { tho: [30, 0.02] } }),
  wandhover: _inLike(_FLY, { stand: 0.17, tho: [0.09, 0.09, 0.125], head: [0.112, 0.1, 0.055, 0.005, -0.17], eye: [0.062, 0.092, 0.05, 0.058, 0.014, -0.17], ab: { w: 0.066, h: 0.056, len: 0.64, line: 'wand', ends: [0.02, 0.08] }, leg: [1.05, 0.0075, 1.2], wing: { fore: [0.72, 0.2] }, fur: null }),
  dronefly: _inLike(_FLY, { tho: [0.165, 0.155, 0.18], head: [0.16, 0.15, 0.08, 0, -0.24], eye: [0.09, 0.132, 0.074, 0.082, 0.02, -0.24], ab: { w: 0.158, h: 0.125, len: 0.46, line: 'oval', ends: [0.06, 0.12] }, leg: [0.9, 0.0135, 1.25], wing: { fore: [0.74, 0.27] }, fur: { tho: [190, 0.04], ab: [60, 0.03], head: [20, 0.03] } }),
  furryhover: _inLike(_FLY, { stand: 0.19, tho: [0.18, 0.17, 0.19], head: [0.158, 0.148, 0.08, -0.01, -0.245], eye: [0.088, 0.128, 0.072, 0.08, 0.01, -0.245], ab: { w: 0.178, h: 0.15, len: 0.45, line: 'broad', ends: [0.14, 0.14] }, leg: [0.9, 0.0145, 1.2], wing: { fore: [0.74, 0.27] }, fur: { tho: [820, 0.05], ab: [820, 0.048], head: [80, 0.035] } }),
  wasphover: _inLike(_FLY, { tho: [0.13, 0.125, 0.165], head: [0.145, 0.135, 0.07, 0, -0.215], eye: [0.078, 0.116, 0.064, 0.076, 0.014, -0.215], feel: ['horn', 0.14, 0.012], ab: { w: 0.118, h: 0.1, len: 0.54, line: 'tube', ends: [0.06, 0.12] }, leg: [1, 0.0115, 1.25], wing: { fore: [0.72, 0.22] }, fur: { tho: [30, 0.02] } }),
  woodhover: _inLike(_FLY, { tho: [0.12, 0.12, 0.165], head: [0.128, 0.118, 0.065, 0, -0.21], eye: [0.072, 0.104, 0.06, 0.066, 0.014, -0.21], ab: { w: 0.092, h: 0.075, len: 0.55, line: 'tube', ends: [0.05, 0.12] }, leg: [1.05, 0.0115, 1.35], thigh: 0.026, wing: { fore: [0.72, 0.21], rest: 'flat' }, fur: { tho: [70, 0.025] } }),
  beefly: _inLike(_FLY, { stand: 0.24, tho: [0.19, 0.185, 0.2], head: [0.115, 0.11, 0.06, -0.03, -0.235], eye: [0.064, 0.082, 0.05, 0.058, -0.014, -0.24], feel: ['horn', 0.1, 0.01], tongue: [0.42, 0.008], ab: { w: 0.19, h: 0.165, len: 0.36, line: 'broad', up: -0.02, ends: [0.22, 0.24] }, leg: [1.1, 0.0065, 1.3], wing: { fore: [0.92, 0.27], rest: 'out', sweep: 0.55 }, fur: { tho: [900, 0.07], ab: [900, 0.07], head: [130, 0.05] } }),
  flatbeefly: _inLike(_FLY, { stand: 0.19, tho: [0.15, 0.14, 0.165], head: [0.135, 0.12, 0.068, -0.005, -0.215], eye: [0.078, 0.108, 0.06, 0.07, 0.008, -0.215], ab: { w: 0.158, h: 0.088, len: 0.5, line: 'broad', ends: [0.1, 0.14] }, leg: [1, 0.007, 1.3], wing: { fore: [0.94, 0.29], rest: 'out', sweep: 0.5 }, fur: { tho: [170, 0.045], ab: [130, 0.035] } }),
  blowfly: _inLike(_FLY, { tho: [0.165, 0.155, 0.185], head: [0.155, 0.145, 0.078, -0.005, -0.24], eye: [0.082, 0.118, 0.07, 0.082, 0.012, -0.24], ab: { w: 0.168, h: 0.14, len: 0.42, line: 'broad', ends: [0.1, 0.18], plates: 4 }, leg: [0.95, 0.0135, 1.15], wing: { fore: [0.74, 0.27] }, fur: { tho: [46, 0.055], ab: [34, 0.05] } }),
  bristlefly: _inLike(_FLY, { tho: [0.16, 0.155, 0.18], head: [0.15, 0.14, 0.078, -0.005, -0.235], eye: [0.078, 0.112, 0.066, 0.08, 0.012, -0.235], ab: { w: 0.168, h: 0.145, len: 0.44, line: 'broad', ends: [0.1, 0.18], plates: 4 }, leg: [1, 0.013, 1.15], wing: { fore: [0.74, 0.26] }, fur: { tho: [60, 0.07], ab: [110, 0.11] } }),
  slimfly: _inLike(_FLY, { stand: 0.18, tho: [0.115, 0.115, 0.16], head: [0.118, 0.112, 0.062, 0, -0.205], eye: [0.06, 0.09, 0.054, 0.064, 0.012, -0.205], ab: { w: 0.092, h: 0.088, len: 0.5, line: 'tube', ends: [0.06, 0.12], plates: 5 }, leg: [1.15, 0.0105, 1.25], wing: { fore: [0.74, 0.23], rest: 'flat' }, fur: { tho: [60, 0.045], ab: [40, 0.04] } }),
  dungfly: _inLike(_FLY, { stand: 0.19, tho: [0.11, 0.115, 0.16], head: [0.11, 0.105, 0.06, 0, -0.205], eye: [0.05, 0.072, 0.046, 0.066, 0.014, -0.208], ab: { w: 0.086, h: 0.088, len: 0.54, line: 'tube', ends: [0.06, 0.14] }, leg: [1.2, 0.014, 1.2], wing: { fore: [0.82, 0.24], rest: 'flat' }, fur: { tho: [140, 0.05], ab: [190, 0.06] } }),
  waspfly: _inLike(_FLY, { stand: 0.222, tho: [0.095, 0.1, 0.13], head: [0.128, 0.115, 0.075, 0, -0.19], eye: [0.066, 0.09, 0.056, 0.072, 0.012, -0.186], feel: ['horn', 0.16, 0.013], ab: { w: 0.082, h: 0.086, len: 0.6, line: 'wand', droop: 0.28, ends: [0.02, 0.1] }, leg: [1.1, 0.011, 1.2], thigh: 0.022, wing: { fore: [0.62, 0.17], rest: 'flat' }, fur: null }),
  horsefly: _inLike(_FLY, { stand: 0.16, tho: [0.15, 0.135, 0.17], head: [0.17, 0.14, 0.068, 0, -0.222], eye: [0.098, 0.125, 0.064, 0.086, 0.01, -0.222], feel: ['horn', 0.1, 0.012], ab: { w: 0.158, h: 0.095, len: 0.48, line: 'broad', ends: [0.06, 0.16] }, leg: [0.9, 0.0135, 1.05], wing: { fore: [0.8, 0.28] }, fur: { tho: [40, 0.02] } }),
  soldierfly: _inLike(_FLY, { stand: 0.15, tho: [0.135, 0.115, 0.165], head: [0.14, 0.115, 0.06, -0.005, -0.21], eye: [0.076, 0.1, 0.056, 0.074, 0.008, -0.21], feel: ['horn', 0.16, 0.011], ab: { w: 0.172, h: 0.07, len: 0.44, line: 'broad', ends: [0.1, 0.2] }, leg: [0.8, 0.0105, 1.05], wing: { fore: [0.68, 0.23], rest: 'flat' }, fur: { tho: [40, 0.018] } }),
  marchfly: _inLike(_FLY, { stand: 0.18, tho: [0.105, 0.12, 0.16], head: [0.1, 0.095, 0.062, -0.03, -0.2], eye: [0.062, 0.078, 0.052, 0.05, -0.016, -0.2], feel: ['horn', 0.08, 0.014], ab: { w: 0.08, h: 0.076, len: 0.54, line: 'tube', ends: [0.06, 0.12], plates: 8 }, leg: [1.1, 0.013, 1.35], wing: { fore: [0.78, 0.24], rest: 'flat' }, fur: { tho: [70, 0.035], ab: [50, 0.03] } }),
  fruitfly: _inLike(_FLY, { stand: 0.17, tho: [0.135, 0.13, 0.175], head: [0.14, 0.13, 0.075, 0, -0.225], eye: [0.06, 0.088, 0.056, 0.086, 0.01, -0.23], ab: { w: 0.135, h: 0.115, len: 0.45, line: 'oval', ends: [0.1, 0.05], plates: 5 }, leg: [0.95, 0.0125, 1.1], wing: { fore: [0.84, 0.32], rest: 'delta' }, fur: { tho: [24, 0.045] } }),
  midge: _inLike(_FLY, { stand: 0.3, tho: [0.085, 0.11, 0.125], head: [0.07, 0.07, 0.045, -0.05, -0.15], eye: [0.042, 0.05, 0.034, 0.038, -0.04, -0.15], feel: ['thread', 0.34, 0.011], ab: { w: 0.07, h: 0.07, len: 0.62, line: 'tube', droop: 0.16, ends: [0.05, 0.14], plates: 8 }, leg: [1.95, 0.007, 1.25], wing: { fore: [0.9, 0.28], rest: 'flat' }, fur: { tho: [20, 0.05] } }),
  // ── bees
  bee: _BEE,
  bumble: _inLike(_BEE, { stand: 0.23, tho: [0.205, 0.195, 0.2], head: [0.14, 0.135, 0.08, -0.045, -0.252], eye: [0.04, 0.09, 0.052, 0.112, -0.03, -0.26], ab: { w: 0.205, h: 0.18, len: 0.46, line: 'broad', ends: [0.2, 0.16], droop: 0.2 }, leg: [1, 0.0165, 1.2], wing: { fore: [0.66, 0.23], hind: [0.44, 0.18], root: [0.09, 0.15, -0.02] }, fur: { tho: [1000, 0.055], ab: [1000, 0.048], head: [200, 0.04] } }),
  leafcutter: _inLike(_BEE, { tho: [0.16, 0.15, 0.17], head: [0.165, 0.14, 0.085, -0.01, -0.245], eye: [0.046, 0.1, 0.058, 0.13, 0.008, -0.255], ab: { w: 0.158, h: 0.105, len: 0.49, line: 'broad', droop: -0.04, up: -0.01, ends: [0.1, 0.16] }, fur: { tho: [520, 0.046], ab: [150, 0.026], head: [130, 0.038] } }),
  masonbee: _inLike(_BEE, { tho: [0.172, 0.162, 0.18], head: [0.165, 0.145, 0.085, -0.02, -0.25], eye: [0.045, 0.098, 0.056, 0.13, 0, -0.26], ab: { w: 0.172, h: 0.15, len: 0.43, line: 'broad', ends: [0.16, 0.18] }, fur: { tho: [460, 0.042], ab: [130, 0.028], head: [100, 0.034] } }),
  sweatbee: _inLike(_BEE, { tho: [0.125, 0.122, 0.165], head: [0.125, 0.115, 0.066, -0.01, -0.22], eye: [0.038, 0.086, 0.048, 0.098, 0.008, -0.226], ab: { w: 0.118, h: 0.105, len: 0.52, line: 'oval', ends: [0.1, 0.06] }, leg: [0.95, 0.0125, 1.2], wing: { fore: [0.62, 0.2], hind: [0.42, 0.15] }, fur: { tho: [90, 0.03], ab: [40, 0.02], head: [24, 0.025] } }),
  miningbee: _inLike(_BEE, { tho: [0.148, 0.142, 0.175], head: [0.142, 0.125, 0.07, -0.015, -0.232], eye: [0.042, 0.092, 0.05, 0.112, 0.006, -0.24], ab: { w: 0.14, h: 0.115, len: 0.51, line: 'oval', ends: [0.12, 0.08] }, fur: { tho: [520, 0.046], ab: [120, 0.026], head: [110, 0.038] } }),
  diggerbee: _inLike(_BEE, { stand: 0.22, tho: [0.18, 0.17, 0.185], head: [0.15, 0.132, 0.078, -0.025, -0.25], ab: { w: 0.175, h: 0.155, len: 0.45, line: 'broad', ends: [0.18, 0.15] }, fur: { tho: [800, 0.055], ab: [420, 0.038], head: [130, 0.04] } }),
  longhornbee: _inLike(_BEE, { tho: [0.172, 0.165, 0.18], head: [0.15, 0.13, 0.078, -0.025, -0.245], feel: ['long', 0.52, 0.012], ab: { w: 0.168, h: 0.145, len: 0.46, line: 'broad', ends: [0.16, 0.14] }, fur: { tho: [700, 0.055], ab: [260, 0.036], head: [120, 0.04] } }),
  cuckoobee: _inLike(_BEE, { stand: 0.21, tho: [0.122, 0.12, 0.165], head: [0.118, 0.11, 0.06, -0.01, -0.215], eye: [0.036, 0.082, 0.046, 0.092, 0.008, -0.222], ab: { w: 0.118, h: 0.108, len: 0.53, line: 'oval', ends: [0.12, 0.04] }, leg: [1, 0.012, 1.2], wing: { fore: [0.62, 0.19], hind: [0.42, 0.14] }, fur: { tho: [24, 0.02], ab: null, head: [24, 0.02] } }),
  carpenterbee: _inLike(_BEE, { stand: 0.16, tho: [0.118, 0.112, 0.17], head: [0.12, 0.112, 0.07, -0.005, -0.228], eye: [0.036, 0.084, 0.05, 0.094, 0.01, -0.236], ab: { w: 0.112, h: 0.104, len: 0.52, line: 'wand', ends: [0.06, 0.08] }, leg: [0.8, 0.011, 1.1], wing: { fore: [0.56, 0.17], hind: [0.38, 0.13] }, fur: { tho: [18, 0.02], ab: null, head: null } }),
  maskedbee: _inLike(_BEE, { stand: 0.17, tho: [0.105, 0.105, 0.165], head: [0.112, 0.112, 0.055, -0.01, -0.212], eye: [0.032, 0.082, 0.042, 0.088, 0.008, -0.218], ab: { w: 0.096, h: 0.09, len: 0.54, line: 'oval', ends: [0.1, 0.06] }, leg: [0.85, 0.0105, 1.15], wing: { fore: [0.56, 0.17], hind: [0.38, 0.13] }, fur: null }),
  carderbee: _inLike(_BEE, { tho: [0.172, 0.162, 0.175], head: [0.168, 0.14, 0.078, -0.015, -0.242], eye: [0.045, 0.095, 0.054, 0.132, 0.004, -0.25], ab: { w: 0.178, h: 0.145, len: 0.44, line: 'broad', ends: [0.14, 0.18], droop: 0.24 }, fur: { tho: [110, 0.035], ab: [40, 0.02], head: [30, 0.03] } }),
  sharptail: _inLike(_BEE, { tho: [0.148, 0.142, 0.175], head: [0.145, 0.125, 0.07, -0.015, -0.232], eye: [0.042, 0.092, 0.05, 0.114, 0.006, -0.24], ab: { w: 0.14, h: 0.115, len: 0.54, line: 'cone', ends: [0.1, 0.02] }, fur: { tho: [110, 0.035], ab: [40, 0.02], head: [40, 0.035] } }),
};

// ── its colours ─────────────────────────────────────────────────────────────
// `look`: hexes from Python. A bee has none: her own fields say it (hair, body, plates).
function inLook(app) {
  if (app.look) return app.look;
  if (app.kind !== 'bee') return { body: app.body || '#3a3530', wing: 'clear' };
  const bare = !!app.cuckoo, rec = Array.isArray(app.band_colours) && app.band_colours.length;
  return { head: app.dark, thorax: app.dark, abdomen: app.dark, legs: app.dark, feel: app.dark, hair: app.fuzz, metal: !!app.metallic,
    plates: rec || app.form === 'bumble' ? beePlates(app) : null, face: app.face, wing: app.wing_tint || (app.form === 'cuckoobee' ? 'amber' : 'clear'),
    bands: rec ? null : app.bands ? [app.fuzz, bare ? 'full' : 'rear', app.bands] : null, collar: bare ? app.fuzz : null, scopa: app.scopa };
}
// The skin under a coat is seen between the hairs, in the coat's own shade.
function inUnder(skin, hair, n) { return n > 40 ? inMix(skin, inShade(hair, 0.62), Math.min(0.85, n / 300)) : skin; }
// Is a band there? `f` from the front edge of plate `k` to its rear, `x` from −1 to 1 across its back, `over` on its back at all.
const _IN_BANDS = {
  full: (f) => f > 0.34,
  rear: (f) => f > 0.66,
  thin: (f) => f > 0.8,
  front: (f) => f < 0.44,
  jacket: (f, x) => f > 0.34 + 0.34 * Math.exp(-x * x * 40) && !(Math.abs(Math.abs(x) - 0.5) < 0.11 && f < 0.62),   // black points down the middle and a dot to each side
  broken: (f, x) => f > 0.3 && f < 0.72 && Math.abs(x) > 0.16,
  bars: (f, x) => f > 0.22 + 0.3 * Math.abs(x) && f < 0.5 + 0.3 * Math.abs(x) && Math.abs(x) > 0.1,       // a hoverfly's, slanting back from the middle
  spots: (f, x) => Math.abs(x) > 0.42 && f > 0.2 && f < 0.74,
  sides: (f, x) => Math.abs(x) > 0.5,
  wavy: (f, x) => Math.abs(f - 0.56 - 0.2 * Math.cos(x * 9)) < 0.19,
  check: (f, x) => (Math.floor(f * 2) + Math.floor((x + 1) * 3.5)) % 2 === 0,      // a flesh fly's
  lines: (f, x) => Math.abs(x) % 0.5 > 0.25,
};
const _IN_EDGES = { full: [0.34], rear: [0.66], thin: [0.8], front: [0.44], broken: [0.3, 0.72], check: [0.5], jacket: [0.34, 0.5, 0.62], bars: [0.3, 0.5, 0.7], spots: [0.2, 0.74], wavy: [0.3, 0.45, 0.6, 0.8] };

// ── the abdomen ─────────────────────────────────────────────────────────────
function inAbdomen(P, F, L) {
  const A = F.ab, n = A.plates || 6, z0 = F.tho[2] * 0.92 + F.waist[0], y0 = F.stand + (A.up || 0), droop = A.droop || 0;
  const line = inEnds(inCurve(_IN_LINES[A.line] || A.line), A.ends[0], A.ends[1]), base = inRgb(L.abdomen || L.body), under = inRgb(L.belly || L.abdomen || L.body);
  const front = L.front && [inRgb(L.front[0]), L.front[1]], tip = L.tip && [inRgb(L.tip[0]), L.tip[1]], plates = L.plates && L.plates.map(inRgb), coat = F.fur && F.fur.ab && L.hairab ? F.fur.ab[0] * (L.fur == null ? 1 : L.fur) : 0;
  const B = L.bands, band = B && inRgb(B[0]), is = B && _IN_BANDS[B[1]], most = B && B[2] != null ? B[2] : n, from = (B && B[3]) || 0;
  const more = [];
  for (let k = 0; k < n; k++) for (const f of [0, 0.1, 0.9].concat((B && _IN_EDGES[B[1]]) || [0.5])) more.push((k + f) / n);
  for (const q of [front, tip]) if (q) more.push(q[1]);
  const o = {
    t: inRings(A.ends[0], A.ends[1], more), seg: 18,
    at: (t) => [0, y0 - Math.sin(droop) * A.len * t * (0.6 + 0.4 * t), z0 + Math.cos(droop) * A.len * t, droop * 0.9],
    girth: (t) => { const r = line(t); return [A.w * r, A.h * r, A.h * r * 0.86]; },
    relief: (t) => { const f = (t * n) % 1; return n > 2 ? 1 + 0.03 * f - (f < 0.06 ? 0.02 : 0) : 1; },
    shine: L.metal ? IN_METAL : L.shine === 'matt' ? IN_MATT : IN_SILK,
    colour: (t, a) => {
      const k = Math.min(n - 1, Math.floor(t * n)), f = t * n - k, up = Math.sin(a), x = Math.cos(a);
      let c = up < -0.35 ? under : base;
      if (coat) c = inUnder(c, inRgb(L.hairab), coat);
      if (plates) c = inShade(plates[Math.min(5, Math.floor(t * 6))], 0.8);
      if (front && t < front[1]) c = front[0];
      if (tip && t > tip[1]) c = tip[0];
      if (is && k >= from && k < from + most && (up > -0.35 || B[4]) && is(f, x)) c = band;
      return inShade(c, (n > 2 ? (f < 0.06 ? 0.55 : f > 0.92 ? 1.1 : 1) : 1) * (up < -0.5 ? 0.82 : 1));
    },
  };
  return inSolid(P, o);
}

// ── head and feelers ────────────────────────────────────────────────────────
function inHead(P, F, L) {
  const [w, h, l, up, z] = F.head, y = F.stand + up, c = inRgb(L.head || L.thorax || L.body), face = L.face && inRgb(L.face), S = L.metal ? IN_METAL : IN_SILK;
  const o = Object.assign(inEgg([0, y, z], [w, h, l], 0, 9), { seg: 14, shine: S, box: 0.85, colour: (t, a) => (face && t < 0.52 && Math.sin(a) < 0.42 && Math.abs(Math.cos(a)) < 0.8 ? face : c) });
  inSolid(P, o);
  const e = F.eye, eye = inRgb(L.eyes || '#2c1d15'), bar = L.eyebar && inRgb(L.eyebar);
  for (const s of [-1, 1]) inBall(P, [s * e[3], F.stand + e[4], e[5]], [e[0], e[1], e[2]], bar ? (t, a) => (Math.floor((Math.sin(a) + 1) * 2.5) % 2 ? bar : eye) : eye, IN_EYE, 0, 11);
  if (F.jaw) for (const s of [-1, 1]) inLimb(P, [[s * w * 0.55, y - h * 0.5, z - l * 0.7], [s * w * 0.5, y - h * 0.75, z - l * 1.7], [s * w * 0.1, y - h * 0.8, z - l * 2.1]], [F.jaw, F.jaw * 0.8, F.jaw * 0.3], 4, c);
  inFeelers(P, F.feel, [w, h, l], [0, y, z], L);
  if (F.tongue) inLimb(P, [[0, y - h * 0.5, z - l * 0.7], [0, y - h * 0.55, z - l - F.tongue[0]]], [F.tongue[1] * 1.3, F.tongue[1] * 0.5], 4, inRgb('#241a14'));
  return o;
}
// Two of them, from the front of a head `r` (half width, height, length) about `c`.
const IN_FEEL = {};                       // feelers of other kinds: the chunks after this one add theirs
function inFeelers(P, feel, r, c, L) {
  if (!feel) return;
  const [kind, len, thick] = feel, col = inRgb(L.feel || L.head || L.body), end = L.feelend ? inRgb(L.feelend) : col;
  for (const s of [-1, 1]) {
    const x = s * r[0] * 0.26, y = c[1] + r[1] * 0.3, z = c[2] - r[2] * 0.92, k = len;
    if (kind === 'elbow') inLimb(P, [[x, y, z], [x + s * k * 0.13, y + k * 0.3, z - k * 0.14], [x + s * k * 0.24, y + k * 0.28, z - k * 0.44], [x + s * k * 0.36, y + k * 0.14, z - k * 0.72], [x + s * k * 0.42, y - k * 0.03, z - k * 0.9]], [thick * 0.8, thick, thick * 1.15, thick * 1.1, thick * 0.6], 5, [col, end, end, end]);
    else if (kind === 'long') inLimb(P, [[x, y, z], [x + s * k * 0.08, y + k * 0.16, z - k * 0.1], [x + s * k * 0.26, y + k * 0.3, z - k * 0.26], [x + s * k * 0.5, y + k * 0.28, z - k * 0.4], [x + s * k * 0.72, y + k * 0.14, z - k * 0.44]], [thick * 0.8, thick, thick * 1.1, thick, thick * 0.7], 5, [col, end, end, end]);
    else if (kind === 'thread') inLimb(P, [[x, y, z], [x + s * k * 0.09, y + k * 0.16, z - k * 0.14], [x + s * k * 0.22, y + k * 0.3, z - k * 0.4], [x + s * k * 0.36, y + k * 0.34, z - k * 0.66], [x + s * k * 0.48, y + k * 0.26, z - k * 0.88]], [thick, thick, thick * 0.9, thick * 0.75, thick * 0.4], 4, [col, end, end, end]);
    else if (IN_FEEL[kind]) IN_FEEL[kind](P, s, [x, y, z], k, thick, col, end);
    else if (kind === 'horn') inLimb(P, [[x * 0.7, y, z], [x * 0.9 + s * k * 0.1, y + k * 0.14, z - k * 0.5], [x * 0.9 + s * k * 0.24, y + k * 0.06, z - k]], [thick, thick * 1.1, thick * 0.4], 4, col);
    else {                                                                    // a fly's: a drop hanging at the front, and its bristle
      inBall(P, [x * 0.8, y - r[1] * 0.12, z - thick * 0.9], [thick, thick * 1.9, thick], col, IN_SILK, 0.3, 6);
      inLimb(P, [[x * 0.8, y, z - thick], [x * 0.8 + s * k * 0.5, y + k * 0.3, z - k * 0.85]], [thick * 0.35, thick * 0.12], 3, col);
    }
  }
}

// ── thorax, legs, fur ───────────────────────────────────────────────────────
function inThorax(P, F, L) {
  const [w, h, l] = F.tho, fur = F.fur && F.fur.tho, c = inUnder(inRgb(L.thorax || L.body), inRgb(L.hair || L.thorax || L.body), fur ? fur[0] * (L.fur == null ? 1 : L.fur) : 0), collar = L.collar && inRgb(L.collar), scut = L.scut && inRgb(L.scut), side = L.flank && inRgb(L.flank), stripe = L.stripes && inRgb(L.stripes);
  const o = Object.assign(inEgg([0, F.stand, 0], [w, h, l], 0, 9), { seg: 16, box: 0.92, shine: L.metal ? IN_METAL : IN_SILK });
  o.t = inRings(0.14, 0.14, [0.2, 0.3, 0.45, 0.6, 0.72, 0.8]);
  o.colour = (t, a) => {
    const up = Math.sin(a), x = Math.cos(a);
    if (collar && t < 0.2 && t > 0.03 && up > 0) return collar;
    if (scut && t > 0.72 && t < 0.9 && up > 0.72) return scut;
    if (stripe && up > 0.3 && Math.abs(Math.abs(x) - 0.38) < 0.14) return stripe;
    if (side && up < 0.5 && up > -0.5 && t > 0.25 && t < 0.75) return side;
    return c;
  };
  inSolid(P, o);
  if (F.waist[0] > 0.015) inLimb(P, [[0, F.stand - h * 0.1, l * 0.72], [0, F.stand + (F.ab.up || 0), l * 0.9 + F.waist[0] + F.ab.len * 0.04]], [F.waist[1] * 1.2, F.waist[1]], 6, inRgb(L.waist || L.abdomen || L.body));
  return o;
}
// Three pairs: on the ground (`up`), or drawn up and trailing as they are in the air.
function inLegs(P, F, L, up) {
  const S = F.stand, [w, h, l] = F.tho, [k, r, hind] = F.leg, thigh = inRgb(L.legs || L.thorax || L.body), shin = inRgb(L.shin || L.legs || L.thorax || L.body), foot = inRgb(L.foot || L.shin || L.legs || L.thorax || L.body);
  const rows = [[-0.55, 0.16, -0.2, 1], [0.0, 0.22, 0.04, 1], [0.5, 0.18, 0.3, hind]];
  for (const s of [-1, 1]) rows.forEach(([at, out, along, more], i) => {
    const q = k * more, hip = [s * w * 0.42, S - h * 0.62, at * l], big = i === 2 && F.thigh ? F.thigh : r * 1.35;
    let pts;
    if (up) {
      const knee = [hip[0] + s * out * 0.62 * q, Math.max(hip[1] + 0.05 * q, S * 0.9), hip[2] + along * 0.42 * q];
      const ankle = [hip[0] + s * out * 1.02 * q, 0.028, hip[2] + along * 0.86 * q], toe = [hip[0] + s * out * 1.3 * q, 0.004, hip[2] + along * 1.16 * q];
      pts = [hip, [(hip[0] + knee[0]) / 2, (hip[1] + knee[1]) / 2 + 0.008, (hip[2] + knee[2]) / 2], knee, ankle, toe];
    } else {
      const down = F.dangle ? 1.5 : 1, back = [0.04, 0.16, 0.24][i] * q;
      const knee = [hip[0] + s * 0.05 * q, hip[1] - 0.045 * q * down, hip[2] + (i ? back * 0.5 : -0.08 * q)];
      const ankle = [knee[0] + s * 0.012, knee[1] - 0.06 * q * down, knee[2] + (i ? 0.13 : 0.07) * q], toe = [ankle[0], ankle[1] - 0.012 * down, ankle[2] + 0.1 * q];
      pts = [hip, [(hip[0] + knee[0]) / 2, (hip[1] + knee[1]) / 2, (hip[2] + knee[2]) / 2], knee, ankle, toe];
    }
    inLimb(P, pts, [r, big, r * 0.95, r * 0.62, r * 0.35], 5, [thigh, thigh, shin, foot]);
    if (i === 2 && L.scopa === 'hind_leg') {                                  // her pollen, where a bee carries it
      const a = pts[2], b = pts[3], m = [(a[0] * 1.2 + b[0] * 0.8) / 2, (a[1] * 1.2 + b[1] * 0.8) / 2, (a[2] * 1.2 + b[2] * 0.8) / 2];
      inBall(P, [m[0] + s * r, m[1], m[2]], [r * 2.1, r * 3.3, r * 2.5], inRgb('#e0a028'), IN_MATT, 0.5, 8);
    }
  });
}
function inCoat(P, F, L, parts) {
  const hair = inRgb(L.hair || L.thorax || L.body), on = L.hairab ? inRgb(L.hairab) : null, plates = L.plates && L.plates.map(inRgb), fur = F.fur || {}, by = L.fur == null ? 1 : L.fur;
  if (fur.tho && by) inFur(P, parts.tho, fur.tho[0] * by, fur.tho[1], 0.0085, (t, a) => (Math.sin(a) < -0.75 ? null : hair), 11);
  if (fur.head && by) inFur(P, parts.head, fur.head[0] * by, fur.head[1], 0.007, (t, a) => (Math.abs(Math.cos(a)) > 0.75 ? null : inRgb(L.hairhead || L.hair || L.head || L.body)), 37, 0.1);
  if (fur.ab && by) inFur(P, parts.ab, fur.ab[0] * by, fur.ab[1], 0.0085, (t, a) => {
    if (t < 0.03 || Math.sin(a) < (fur.ab[1] > 0.08 ? -0.25 : -0.75)) return null;            // (none under it: it would stand on them)
    if (plates) return plates[Math.min(5, Math.floor(t * 6))];
    return on || inShade(parts.ab.colour(t, a), 1.05);
  }, 23);
}

// ── wings, in the air and folded ────────────────────────────────────────────
function inWingsOf(F, L, g, air, rest) {
  const W = F.wing, sheet = inSheet(W.sheet, L.wing || 'clear', L.wingmark), S = F.stand, [rx, ry, rz] = W.root, wings = [];
  for (const s of [-1, 1]) {
    const Q = inWingPen(), pivot = new THREE.Group();
    pivot.position.set(rx * s, S + ry, rz);
    inWing(Q, s, { root: [0, 0, 0], len: W.fore[0], wid: W.fore[1], yaw: W.sweep });
    if (W.hind) inWing(Q, s, { root: [0.005, -0.006, W.apart ? W.apart[0] : 0.07], len: W.hind[0], wid: W.hind[1], yaw: W.sweep + (W.apart ? W.apart[1] : 0.42), half: 1 });
    const wing = inWingMesh(Q, sheet);
    wing.userData.blur = 0.8;                 // (18-flight.js: how much of it is seen when it beats too fast to be)
    pivot.add(wing); g.add(pivot);
    wings.push({ pivot: pivot, sign: s });
  }
  const Q = inWingPen(), A = F.ab, back = S + (A.up || 0) + A.h, [fl, fw] = W.fore;
  for (const s of [-1, 1]) {
    const over = s > 0 ? 0.006 : 0, root = [rx * 0.8, S + ry, rz];
    if (W.rest === 'along') {                 // folded in two lengthwise and laid along its sides
      if (W.hind) inWing(Q, s, { root: [rx * 0.7, S + ry - 0.004, rz + 0.06], len: W.hind[0], wid: W.hind[1] * 0.6, yaw: 1.38, roll: 0.5, rise: -0.1, half: 1 });
      inWing(Q, s, { root: root, len: fl, wid: fw * 0.55, yaw: 1.33, roll: 0.75, rise: -0.11, cup: 0.03 });
    } else if (W.rest === 'delta') {          // laid back and apart, a fly's
      inWing(Q, s, { root: root, len: fl, wid: fw, yaw: 1.06, roll: 0.16, rise: -0.08, cup: 0.03 });
    } else if (W.rest === 'roof') {           // a roof over its back, a lacewing's
      const top = back + 0.03 + over, roll = inRoof(top - 0.03 - S - (F.ab.up || 0), F.ab.w, F.ab.h, top - 0.05, 0.86 * fw);
      inWing(Q, s, { root: [0.012, top - 0.014, rz + 0.06], len: W.hind[0], wid: W.hind[1], yaw: 1.62, roll: roll, rise: -0.03, cup: 0, half: 1, hinge: 0.92 });
      inWing(Q, s, { root: [0.012, top, rz], len: fl, wid: fw, yaw: 1.62, roll: roll, rise: -0.03, cup: 0, hinge: 0.92 });
    } else if (W.rest === 'spread') {         // straight out to the sides, a dragonfly's
      inWing(Q, s, { root: [rx, S + ry, rz], len: fl, wid: fw, yaw: W.sweep - 0.08, rise: -0.1, cup: 0.01 });
      inWing(Q, s, { root: [rx, S + ry - 0.006, rz + W.apart[0]], len: W.hind[0], wid: W.hind[1], yaw: W.sweep + W.apart[1], rise: -0.1, cup: 0.01, half: 1 });
    } else if (W.rest === 'shut') {           // closed over its back, a damselfly's
      inWing(Q, s, { root: [rx * 0.25, S + ry, rz], len: fl, wid: fw, yaw: 1.5, roll: -1.45, rise: 0.05, cup: 0 });
      inWing(Q, s, { root: [rx * 0.2, S + ry - 0.004, rz + W.apart[0]], len: W.hind[0], wid: W.hind[1], yaw: 1.5, roll: -1.45, rise: 0.02, cup: 0, half: 1 });
    } else if (W.rest === 'out') {            // held out, a bee fly's
      inWing(Q, s, { root: root, len: fl, wid: fw, yaw: 0.72, roll: 0.1, rise: 0.04, cup: 0.03 });
    } else {                                  // one over the other on its back
      if (W.hind) inWing(Q, s, { root: [rx * 0.7, S + ry - 0.008, rz + 0.07], len: W.hind[0], wid: W.hind[1], yaw: 1.3, roll: 0.14, rise: -0.06, half: 1 });
      inWing(Q, s, { root: [rx * 0.6, Math.max(S + ry, back) + over, rz], len: fl, wid: fw, yaw: 1.42, roll: 0.1, rise: -0.06 - (S + ry > back ? 0.04 : 0), cup: 0.02 });
    }
  }
  const fold = inWingMesh(Q, sheet, 'fold');
  g.add(fold); rest.push(fold);
  return wings;
}

// ── one of them, whole ──────────────────────────────────────────────────────
function makeWinged(app, F, wingsOf) {
  const g = new THREE.Group(), L = inLook(app), body = inPen(), parts = {}, rest = [], air = [];
  parts.ab = inAbdomen(body, F, L); parts.tho = inThorax(body, F, L); parts.head = inHead(body, F, L);
  inCoat(body, F, L, parts);
  const end = parts.ab.at(1);
  if (F.tail) inLimb(body, [parts.ab.at(0.96), [0, end[1] - F.tail[0] * 0.06, end[2] + F.tail[0]]], [F.tail[1] * 1.3, F.tail[1] * 0.7], 4, inRgb(L.tail || '#1c1614'));
  if (L.scopa === 'abdomen') inBall(body, [0, parts.ab.at(0.5)[1] - F.ab.h * 0.78, parts.ab.at(0.5)[2]], [F.ab.w * 0.72, F.ab.h * 0.3, F.ab.len * 0.34], inRgb('#e0a028'), IN_MATT, 0, 10);
  g.add(inMesh(body, 'body'));
  const stand = inPen(); inLegs(stand, F, L, true); const legs = inMesh(stand, 'legs'); g.add(legs); rest.push(legs);
  const trail = inPen(); inLegs(trail, F, L, false); const hang = inMesh(trail, 'legs'); g.add(hang); air.push(hang);
  const wings = F.wing ? (wingsOf || inWingsOf)(F, L, g, air, rest, app) : [];
  g.userData.wings = wings; g.userData.folds = rest; g.userData.air = air;
  g.userData.long = { z: end[2] - (F.head[4] - F.head[2]), x: 2 * (F.wing ? F.wing.root[0] + F.wing.fore[0] * Math.cos(F.wing.sweep) : F.tho[0]) };
  g.userData.flap = F.flap ? Object.assign({}, F.flap) : { base: 0.16, amp: 0.8, speed: 0.09 };
  g.userData.anim = 'flier';
  return g;
}

// Who builds a form that is not one of these: the chunks after this one add theirs, by a row's `of`.
const IN_MAKERS = { winged: makeWinged };

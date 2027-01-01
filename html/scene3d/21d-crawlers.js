// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// ── Beetles, true bugs, ants and grasshoppers, built (V5.30, F173) ──────────
//
// Those that go on foot. Until now all four were half a faceted ball with a smaller one
// in front. The kit is 21b-insects.js; head, feelers and legs are 21c-insectforms.js's,
// with the legs out to the sides as a walker's are. The colours are `app.look`, from
// Python (src/insect_forms.py).
//
// Each is one drawing. In the air it has a pair of wings besides, a blur as a bee's is
// (inAirWings): its cases stay shut meanwhile, which is not how a beetle flies, and nobody
// sees it at the pace it goes.

// The wings that are folded away under a beetle's cases, a bug's leather and a hopper's covers:
// hinged at `root` on either side, and seen only while it flies (07-wildlife.js _wingState).
function inAirWings(g, root, len, wid, tint) {
  g.userData.wings = [-1, 1].map((s) => {
    const Q = inWingPen(), pivot = new THREE.Group();
    inWing(Q, s, { root: [0, 0, 0], len: len, wid: wid, yaw: 0.1, cup: 0.04, hinge: 0.3 });
    const wing = inWingMesh(Q, inSheet('fly', tint || 'clear'));
    wing.userData.blur = 0.8;
    pivot.position.set(root[0] * s, root[1], root[2]); pivot.visible = false;
    pivot.add(wing); g.add(pivot);
    return { pivot: pivot, sign: s };
  });
  g.userData.folds = []; g.userData.air = [];
  g.userData.flap = { base: 0.1, amp: 1.1, speed: 0.09 };
}

// Three pairs out to the sides. `L.legs`, `L.shin`, `L.foot`; `F.leg` [long, thick, the hind pair].
function inWalkers(P, F, L, hips, big) {
  const [k, r, hind] = F.leg, thigh = inRgb(L.legs || L.body), shin = inRgb(L.shin || L.legs || L.body), foot = inRgb(L.foot || L.shin || L.legs || L.body);
  const rows = [[-0.62, -0.2, 1], [0.05, 0.03, 1], [0.95, 0.24, hind]];
  for (const s of [-1, 1]) rows.forEach(([out, along, more], i) => {
    const q = k * more, [hx, hy, hz] = hips[i], hip = [s * hx, hy, hz], w = (i === 1 ? 0.2 : 0.17) * q;
    const knee = [hip[0] + s * w * 0.72, hy + 0.055 * q, hz + along * 0.5 * q], ankle = [hip[0] + s * w * 1.25, 0.02, hz + along * 0.95 * q];
    inLimb(P, [hip, [(hip[0] + knee[0]) / 2, (hip[1] + knee[1]) / 2 + 0.006, (hip[2] + knee[2]) / 2], knee, ankle, [hip[0] + s * w * 1.55, 0.004, hz + along * 1.25 * q]],
      [r, (big && i === 2 ? big : r * 1.4), r * 0.9, r * 0.62, r * 0.36], 5, [thigh, thigh, shin, foot]);
  });
}

// ── beetles ─────────────────────────────────────────────────────────────────
// head [w, h, long], pron and ely the same (the shield behind the head, the wing cases):
// `line` how wide the cases are down their length, `low` how flat they are underneath.
const _BEETLE = { of: 'beetle', stand: 0.1, head: [0.08, 0.07, 0.07], pron: [0.13, 0.085, 0.11], ely: [0.155, 0.115, 0.33], line: [[0, 0.86], [0.2, 1], [0.6, 0.98], [0.85, 0.72], [1, 0.3]], ends: [0.08, 0.2], feel: ['thread', 0.22, 0.01], leg: [0.85, 0.012, 1.15], eye: 0.026 };
const _BUG = { of: 'bug', stand: 0.1, head: [0.075, 0.05, 0.065], body: [0.15, 0.075, 0.44], line: [[0, 0.6], [0.16, 0.92], [0.3, 1], [0.7, 0.96], [0.9, 0.7], [1, 0.4]], ends: [0.05, 0.14], shield: [0.3, 0.26, 0.6], film: 0.72, feel: ['thread', 0.34, 0.01], leg: [0.95, 0.0095, 1.25], eye: 0.024 };
Object.assign(IN_FORMS, {
  ladybeetle: _inLike(_BEETLE, { sunk: 1, shield: [[0, 0.6], [0.4, 0.94], [0.75, 1], [1, 0.9]], stand: 0.07, head: [0.1, 0.07, 0.05], pron: [0.19, 0.11, 0.085], ely: [0.345, 0.27, 0.39], line: [[0, 0.72], [0.25, 0.95], [0.5, 1], [0.8, 0.78], [1, 0.3]], ends: [0.18, 0.34], feel: ['club', 0.1, 0.009], leg: [0.72, 0.014, 1], eye: 0.026 }),
  longhorn: _inLike(_BEETLE, { stand: 0.12, head: [0.06, 0.06, 0.07], pron: [0.082, 0.078, 0.1], ely: [0.122, 0.082, 0.36], line: [[0, 0.94], [0.1, 1], [0.5, 0.8], [0.85, 0.56], [1, 0.3]], ends: [0.05, 0.1], feel: ['horns', 0.86, 0.012], leg: [1.25, 0.011, 1.35], eye: 0.024 }),
  slimbeetle: _inLike(_BEETLE, { stand: 0.11, head: [0.068, 0.06, 0.075], pron: [0.09, 0.066, 0.09], ely: [0.108, 0.075, 0.36], line: [[0, 0.88], [0.15, 0.98], [0.75, 1], [0.92, 0.8], [1, 0.4]], ends: [0.05, 0.12], feel: ['horns', 0.42, 0.011], leg: [1.15, 0.011, 1.25], eye: 0.024 }),
  broadbeetle: _BEETLE,
  leafbeetle: _inLike(_BEETLE, { stand: 0.1, head: [0.095, 0.085, 0.07], pron: [0.15, 0.12, 0.095], ely: [0.195, 0.165, 0.35], line: [[0, 0.86], [0.25, 0.98], [0.65, 1], [0.88, 0.72], [1, 0.3]], ends: [0.1, 0.24], feel: ['horns', 0.42, 0.011], leg: [0.85, 0.0135, 1.1], eye: 0.026 }),
  jewelbeetle: _inLike(_BEETLE, { sunk: 1, stand: 0.09, head: [0.1, 0.085, 0.055], pron: [0.13, 0.095, 0.1], ely: [0.142, 0.1, 0.38], line: [[0, 1], [0.2, 0.96], [0.55, 0.92], [0.85, 0.5], [1, 0.14]], ends: [0.03, 0.05], feel: ['horns', 0.16, 0.008], leg: [0.72, 0.0115, 1.05], eye: 0.034 }),
  scarab: _inLike(_BEETLE, { stand: 0.11, head: [0.085, 0.065, 0.075], pron: [0.145, 0.115, 0.105], ely: [0.185, 0.15, 0.27], line: [[0, 0.9], [0.3, 1], [0.7, 0.96], [0.9, 0.74], [1, 0.45]], ends: [0.1, 0.2], tailed: 0.1, feel: ['club', 0.14, 0.01], leg: [1, 0.0155, 1.3], eye: 0.024, fur: [120, 0.04] }),
  wedgebeetle: _inLike(_BEETLE, { sunk: 1, stand: 0.11, head: [0.085, 0.085, 0.05], pron: [0.115, 0.12, 0.11], ely: [0.112, 0.125, 0.3], line: [[0, 1], [0.3, 0.94], [0.7, 0.6], [1, 0.2]], ends: [0.05, 0.06], tailed: 0.17, feel: ['horns', 0.18, 0.008], leg: [0.85, 0.0115, 1.5], eye: 0.026 }),
  rovebeetle: _inLike(_BEETLE, { stand: 0.09, head: [0.075, 0.055, 0.07], pron: [0.1, 0.07, 0.085], ely: [0.115, 0.08, 0.2], line: [[0, 0.9], [0.4, 1], [1, 0.9]], ends: [0.08, 0.08], tailed: 0.3, feel: ['horns', 0.18, 0.009], leg: [0.8, 0.0105, 1.1], eye: 0.02 }),
  groundbeetle: _inLike(_BEETLE, { stand: 0.11, head: [0.075, 0.06, 0.09], pron: [0.118, 0.072, 0.1], ely: [0.15, 0.1, 0.33], ends: [0.08, 0.16], feel: ['horns', 0.4, 0.0105], leg: [1.3, 0.0125, 1.25], eye: 0.022, jaw: 0.016 }),
  carrionbeetle: _inLike(_BEETLE, { sunk: 1, stand: 0.08, head: [0.07, 0.05, 0.065], pron: [0.19, 0.06, 0.12], ely: [0.235, 0.08, 0.33], line: [[0, 0.84], [0.3, 1], [0.7, 0.98], [0.9, 0.76], [1, 0.4]], ends: [0.1, 0.2], feel: ['club', 0.2, 0.011], leg: [0.95, 0.0125, 1.15], eye: 0.02 }),
  // ── true bugs
  shieldbug: _inLike(_BUG, { body: [0.28, 0.12, 0.42], line: [[0, 0.5], [0.2, 1], [0.34, 0.96], [0.7, 0.8], [0.9, 0.5], [1, 0.24]], ends: [0.05, 0.12], shield: [0.28, 0.2, 0.72], head: [0.085, 0.055, 0.07] }),
  burrowbug: _inLike(_BUG, { body: [0.33, 0.2, 0.42], line: [[0, 0.6], [0.3, 1], [0.6, 0.98], [0.85, 0.7], [1, 0.35]], ends: [0.12, 0.22], shield: null, film: 2, head: [0.11, 0.07, 0.06], feel: ['thread', 0.24, 0.01], leg: [0.7, 0.011, 1.1] }),
  plantbug: _BUG,
  seedbug: _inLike(_BUG, { body: [0.132, 0.07, 0.44], line: [[0, 0.55], [0.18, 0.92], [0.3, 1], [0.75, 1], [0.92, 0.76], [1, 0.45]], ends: [0.05, 0.14], shield: [0.3, 0.18, 0.5], leg: [1.15, 0.011, 1.3] }),
  broadhead: _inLike(_BUG, { body: [0.085, 0.07, 0.44], line: [[0, 0.8], [0.2, 1], [0.5, 0.86], [0.8, 0.98], [1, 0.5]], ends: [0.05, 0.12], shield: [0.24, 0.2, 0.42], head: [0.082, 0.06, 0.08], feel: ['thread', 0.5, 0.011], leg: [1.25, 0.0105, 1.45], thigh: 0.03 }),
  lacebug: _inLike(_BUG, { body: [0.24, 0.05, 0.43], line: [[0, 0.5], [0.12, 0.8], [0.3, 1], [0.7, 0.96], [0.94, 0.8], [1, 0.6]], ends: [0.04, 0.08], shield: null, film: 2, lace: true, head: [0.05, 0.05, 0.05], feel: ['club', 0.3, 0.009], leg: [0.8, 0.0085, 1.1], eye: 0.016 }),
  leafhopper: _inLike(_BUG, { body: [0.115, 0.1, 0.46], line: [[0, 0.5], [0.12, 0.94], [0.24, 1], [0.6, 0.84], [0.88, 0.5], [1, 0.28]], ends: [0.1, 0.06], keel: 0.7, shield: [0.22, 0.14, 0.46], film: 0.86, head: [0.1, 0.06, 0.055], feel: ['stub', 0.1, 0.006], leg: [0.75, 0.0105, 1.45], eye: 0.028 }),
  treehopper: _inLike(_BUG, { body: [0.13, 0.17, 0.44], line: [[0, 0.55], [0.14, 0.95], [0.34, 1], [0.66, 0.64], [0.9, 0.3], [1, 0.14]], ends: [0.1, 0.05], keel: 1.35, shield: null, film: 2, horn: [0.24, 0.045], head: [0.09, 0.09, 0.045], feel: null, leg: [0.7, 0.0125, 1.2], eye: 0.024 }),
  spittlebug: _inLike(_BUG, { body: [0.24, 0.19, 0.42], line: [[0, 0.62], [0.25, 1], [0.6, 0.92], [0.86, 0.56], [1, 0.26]], ends: [0.16, 0.14], keel: 0.9, shield: [0.26, 0.16, 0.5], film: 2, head: [0.17, 0.1, 0.06], feel: ['stub', 0.1, 0.007], leg: [0.65, 0.013, 1.2], eye: 0.034 }),
  cicada: _inLike(_BUG, { stand: 0.14, body: [0.16, 0.14, 0.4], line: [[0, 0.8], [0.2, 1], [0.5, 0.9], [0.85, 0.5], [1, 0.2]], ends: [0.08, 0.08], shield: null, film: 2, head: [0.155, 0.085, 0.06], feel: ['stub', 0.1, 0.006], leg: [0.7, 0.013, 1.05], eye: 0.04, glass: { fore: [1.02, 0.36], root: [0.02, 0.19, -0.2], tint: 'clear' } }),
  thrips: _inLike(_BUG, { body: [0.085, 0.07, 0.44], line: [[0, 0.55], [0.2, 0.9], [0.5, 1], [0.8, 0.6], [1, 0.16]], ends: [0.06, 0.04], shield: null, film: 0.3, head: [0.065, 0.06, 0.06], feel: ['thread', 0.2, 0.012], leg: [0.6, 0.012, 1.1], eye: 0.02 }),
  ant: { of: 'ant', stand: 0.19, head: [0.105, 0.085, 0.115], tho: [0.062, 0.068, 0.17], ab: [0.11, 0.1, 0.17], feel: ['elbow', 0.44, 0.01], leg: [1.25, 0.011, 1.25], eye: 0.02 },
});

function inEyesOn(P, c, r, size, L) { for (const s of [-1, 1]) inBall(P, [s * (c[0] + r[0] * 0.84), c[1] + r[1] * 0.18, c[2] - r[2] * 0.2], [size * 0.75, size, size * 1.1], inRgb(L.eyes || '#1a120e'), IN_EYE, 0, 8); }
// A beetle's feelers: long ones sweeping out and back over it, or short and thick at the end.
function inHorns(P, F, L, c, r) {
  const [kind, len, thick] = F.feel, col = inRgb(L.feel || L.head || L.body), end = L.feelend ? inRgb(L.feelend) : col;
  for (const s of [-1, 1]) {
    const a = [s * r[0] * 0.5, c[1] + r[1] * 0.25, c[2] - r[2] * 0.7];
    if (kind === 'horns') {
      const pts = [], rad = [], cols = [];
      for (let i = 0; i <= 9; i++) { const u = i / 9, out = Math.sin(u * 2.1) * 0.52, fwd = Math.sin(Math.min(1, u * 1.5) * Math.PI * 0.5) * 0.34 - u * u * 0.62; pts.push([a[0] + s * len * out, a[1] + len * 0.2 * Math.sin(u * 2.6), a[2] - len * fwd]); rad.push(thick * (1 - 0.55 * u)); cols.push(i % 2 ? end : col); }
      inLimb(P, pts, rad, 4, cols);
    } else if (kind === 'club') {
      const tip = [a[0] + s * len * 0.62, a[1] - len * 0.05, a[2] - len * 0.72];
      inLimb(P, [a, [a[0] + s * len * 0.38, a[1] + len * 0.14, a[2] - len * 0.3], tip], [thick * 0.8, thick * 0.6, thick * 0.9], 4, col);
      inBall(P, tip, [thick * 1.5, thick * 1.3, thick * 2.1], end, IN_SILK, 0, 6);
    } else inFeelers(P, F.feel, r, c, L);
  }
}
// What is painted on a wing case: dots (`t` down it, `x` from the seam to its edge, how large), by name.
const IN_DOTS = {
  two: [[0.44, 0.5, 0.075]],
  nine: [[0.2, 0.46, 0.04], [0.44, 0.24, 0.045], [0.48, 0.8, 0.042], [0.72, 0.46, 0.046], [0.1, 0, 0.042]],
  thirteen: [[0.14, 0.45, 0.026], [0.28, 0.72, 0.03], [0.34, 0.26, 0.03], [0.55, 0.62, 0.034], [0.62, 0.24, 0.034], [0.8, 0.44, 0.032], [0.08, 0, 0.03]],
  brackets: [[0.14, 0.45, 0.024], [0.3, 0.78, 0.026], [0.62, 0.66, 0.05], [0.72, 0.28, 0.05], [0.8, 0.46, 0.04]],
  pairs: [[0.2, 0.34, 0.06], [0.24, 0.82, 0.055], [0.5, 0.5, 0.06], [0.74, 0.32, 0.055], [0.76, 0.76, 0.05]],
  cream: [[0.16, 0.34, 0.06], [0.2, 0.84, 0.05], [0.44, 0.42, 0.06], [0.5, 0.86, 0.05], [0.7, 0.34, 0.055], [0.78, 0.72, 0.05]],
};
// … and bands across or stripes along it: is it there, at `t` down and `x` from the seam (0) to the edge (1)?
const IN_CASES = {
  bars: (t, x) => (t > 0.14 && t < 0.25 && x < 0.86) || (t > 0.42 && t < 0.55 && x > 0.12 && x < 0.9) || (t > 0.7 && t < 0.82 && x > 0.12 && x < 0.8),
  three: (t, x) => t < 0.1 || (t > 0.3 && t < 0.42 && x > 0.1) || (t > 0.6 && t < 0.72 && x > 0.1),
  hooks: (t, x) => [0.1, 0.28, 0.48, 0.7].some((at) => Math.abs(t - at - 0.05 * Math.cos(x * 7)) < 0.032) || t > 0.94,
  patch: (t, x) => t > 0.34 && t < 0.86 && x < 0.62 - Math.abs(t - 0.6) * 0.9,
  spotlong: (t, x) => t > 0.44 && t < 0.92 && x > 0.2 && x < 0.86,
  tip: (t) => t > 0.72, root: (t) => t < 0.22, seam: (t, x) => x < 0.18, edge: (t, x) => x > 0.74,
  stripes: (t, x) => Math.abs(x - 0.28) < 0.1 || Math.abs(x - 0.72) < 0.11,
  red: (t) => (t > 0.1 && t < 0.28) || (t > 0.44 && t < 0.62) || t > 0.9,
  flecks: (t, x) => Math.sin(t * 61 + x * 17) * Math.sin(x * 23 - t * 13) > 0.42,
};
function makeBeetle(app, F) {
  const g = new THREE.Group(), L = inLook(app), P = inPen(), S = F.stand, [hw, hh, hl] = F.head, [pw, ph, pl] = F.pron, [ew, eh, el] = F.ely;
  const shine = L.metal ? IN_METAL : L.shine === 'matt' ? IN_MATT : IN_GLOSS, skin = inRgb(L.abdomen || L.body), dark = inRgb(L.legs || '#1a1512');
  const z0 = pl * 0.5, yE = S + 0.03, line = inEnds(inCurve(F.line), F.ends[0], F.ends[1]), mark = L.mark && IN_CASES[L.mark[1]], paint = L.mark && inRgb(L.mark[0]);
  const more = []; for (let i = 1; i < 20; i++) more.push(i / 20);
  if (F.tailed) {                                                             // what shows behind the cases
    const t = { t: inRings(0.1, 0.3, [0.25, 0.4, 0.55]), seg: 12, at: (u) => [0, yE - 0.005, z0 + el * 2 * 0.86 + u * (F.tailed + el * 0.28)], girth: (u) => { const k = inEnds(inCurve([[0, 1], [0.5, 0.8], [1, 0.12]]), 0.05, 0.08)(u) * line(0.84); return [ew * k * 0.92, eh * k * 0.7, eh * 0.35 * k]; }, colour: (u) => inShade(inRgb(L.tail || L.legs || L.body), (u * 5) % 1 < 0.14 ? 0.6 : 1), shine: IN_SILK };
    inSolid(P, t);
  }
  const cases = { t: inRings(F.ends[0], F.ends[1], more), seg: 24, shine: shine,
    at: (t) => [0, yE, z0 + el * 2 * t], girth: (t) => { const k = line(t); return [ew * k, eh * Math.pow(k, 0.8), eh * 0.3 * k]; },
    relief: (t, a) => (L.ribs && Math.sin(a) > 0 ? 1 + 0.012 * Math.cos(a * 22) : 1),
    colour: (t, a) => { if (Math.sin(a) < -0.02) return dark; const x = Math.abs(Math.cos(a)); return mark && mark(t, x) ? paint : skin; } };
  inSolid(P, cases);
  const seam = []; for (let i = 0; i <= 8; i++) { const q = inOn(cases, 0.03 + 0.93 * (i / 8), Math.PI / 2); seam.push([q[0][0], q[0][1] + 0.0005, q[0][2]]); }
  inLimb(P, seam, seam.map(() => 0.0045), 3, inShade(skin, 0.35), IN_SILK);
  for (const [t, x, r] of IN_DOTS[L.dots && L.dots[1]] || []) for (const s of x ? [-1, 1] : [1]) inMark(P, cases, t, Math.PI / 2 - s * x * 1.25, r * Math.max(0.5, ew / 0.3), inRgb(L.dots[0]), shine);
  const pz = z0 - pl * 0.82, shield = inEnds(inCurve(F.shield || [[0, 0.74], [0.45, 1], [0.8, 1], [1, 0.94]]), 0.22, 0.14);
  const pron = { t: inRings(0.22, 0.14, [0.3, 0.45, 0.6, 0.75]), seg: 18, box: 0.9, shine: shine, at: (t) => [0, S + 0.022 - 0.012 * (1 - t), pz - pl + 2 * pl * t], girth: (t) => { const k = shield(t); return [pw * k, ph * Math.pow(k, 0.85), ph * 0.8 * k]; } }, pc = inRgb(L.pron || L.body), pe = L.pronedge && inRgb(L.pronedge), pm = L.pronmark && inRgb(L.pronmark);
  pron.colour = (t, a) => { const x = Math.abs(Math.cos(a)), up = Math.sin(a); return up < -0.1 ? dark : pe && x > 0.72 ? pe : pm && x < 0.45 && up > 0 ? pm : pc; };
  inSolid(P, pron);
  const hz = pz - pl * 0.9 - hl * (F.sunk ? 0.1 : 0.5), c = [0, S + 0.008, hz];
  inBall(P, c, [hw, hh, hl], inRgb(L.head || L.pron || L.body), shine, 0.25, 12);
  inEyesOn(P, c, [hw, hh, hl], F.eye, L); inHorns(P, F, L, c, [hw, hh, hl]);
  if (F.jaw) for (const s of [-1, 1]) inLimb(P, [[s * hw * 0.5, c[1], hz - hl * 0.8], [s * hw * 0.55, c[1] - 0.005, hz - hl * 1.3], [0, c[1] - 0.008, hz - hl * 1.55]], [F.jaw, F.jaw * 0.8, F.jaw * 0.3], 4, inRgb('#1a1512'));
  const coat = F.fur || (L.hair ? [90, 0.03] : null), lie = F.fur ? 0.55 : 1.5;      // a scarab's stands; another's, where `hair` names its colour, is down and lies back
  if (coat) { const hair = inRgb(L.hair || L.body); inFur(P, pron, coat[0], coat[1], 0.011, (t, a) => (Math.sin(a) < 0 ? null : hair), 5, lie); inFur(P, cases, coat[0] * (F.fur ? 0.8 : 2), coat[1] * (F.fur ? 0.6 : 1), 0.011, (t, a) => (Math.sin(a) < 0.1 ? null : hair), 6, lie); }
  inWalkers(P, F, L, [[pw * 0.55, S - 0.02, pz], [ew * 0.5, S - 0.015, z0 + el * 0.35], [ew * 0.5, S - 0.015, z0 + el * 0.8]], L.thigh ? 0.028 : 0);
  g.add(inMesh(P, 'body'));
  g.userData.long = { z: z0 + el * 2 + (F.tailed || 0) - (hz - hl), x: ew * 2 };
  g.userData.anim = 'crawl';
  inAirWings(g, [pw * 0.5, yE + eh * 0.8, z0 + 0.02], el * 2.3, el * 0.85, L.wing);
  return g;
}

// ── true bugs ───────────────────────────────────────────────────────────────
// Flat, its front wings half leather and half film: the film lies over the end of it and the little
// shield stands between them. What goes round it or along it is its own colour there (`x` from the
// middle out); a line that lies askew is laid on it (IN_LAID), or it would be drawn in steps.
const IN_CLOAKS = {
  edges: (t, x) => x > 0.74 && t < 0.72, belted: (t) => t > 0.44 && t < 0.62, neck: (t) => t < 0.22, cross: (t) => t > 0.19 && t < 0.25,
  mottle: (t, x) => Math.sin(t * 47 + x * 9) * Math.sin(x * 19 - t * 11) > 0.3, lace: (t, x) => (Math.floor(t * 17) + Math.floor(x * 7)) % 2 === 0,
  lines: (t, x) => (x > 0.86 && t < 0.74), marks: (t, x) => (t > 0.15 && t < 0.2) || (x > 0.88 && t < 0.72),
};
const _inSides = (f) => { for (const s of [-1, 1]) f((t, x) => [t, Math.PI / 2 - s * Math.asin(x)]); };
const IN_LAID = {
  cross: (P, o, c, w) => _inSides((q) => { inStripe(P, o, q(0.28, 0.86), q(0.5, 0.05), w * 0.2, c); inStripe(P, o, q(0.5, 0.05), q(0.72, 0.8), w * 0.2, c); }),     // a milkweed bug's X
  lines: (P, o, c, w) => { inStripe(P, o, [0.05, Math.PI / 2], [0.25, Math.PI / 2], w * 0.1, c); _inSides((q) => inStripe(P, o, q(0.32, 0.3), q(0.7, 0.72), w * 0.07, c)); },
  marks: (P, o, c, w) => _inSides((q) => { inStripe(P, o, q(0.5, 0.3), q(0.62, 0.14), w * 0.1, c); }),
  stripes: (P, o, c, w) => _inSides((q) => { inStripe(P, o, q(0.27, 0.36), q(0.86, 0.16), w * 0.2, c); inStripe(P, o, q(0.3, 0.82), q(0.8, 0.62), w * 0.16, c); }),
};
function makeBug(app, F) {
  const g = new THREE.Group(), L = inLook(app), P = inPen(), S = F.stand, [w, h, l] = F.body, [hw, hh, hl] = F.head;
  const skin = inRgb(L.abdomen || L.body), neck = inRgb(L.pron || L.body), under = inRgb(L.belly || L.legs || L.body), film = inRgb(L.film || '#3a332c'), paint = L.mark && inRgb(L.mark[0]), mark = L.mark && IN_CLOAKS[L.mark[1]], scut = inRgb(L.scut || L.pron || L.body), rim = L.rim && inRgb(L.rim);
  const line = inEnds(inCurve(F.line), F.ends[0], F.ends[1]), shine = L.shine === 'matt' ? IN_MATT : L.metal ? IN_METAL : IN_SILK, k = F.keel, collar = F.shield ? F.shield[0] : 0.26, more = [];
  for (let i = 1; i < 24; i++) more.push(i / 24);
  const o = { t: inRings(F.ends[0], F.ends[1], more.concat([collar, F.film < 1 ? F.film : 0.5])), seg: 28, shine: shine, box: 1,
    at: (t) => [0, S + 0.01, -l + 2 * l * t], girth: (t) => { const q = line(t); return [w * q, h * Math.pow(q, 0.8) * (k ? 1 : 0.9 + 0.1 * (t < collar ? 1.4 : 1)), h * 0.55 * q]; },
    relief: (t, a) => (k ? 1 + 0.16 * k * Math.pow(Math.max(0, Math.sin(a)), 6) : 1),
    colour: (t, a) => {
      const up = Math.sin(a), x = Math.abs(Math.cos(a));
      if (up < -0.06) return under;
      if (rim && x > 0.9) return Math.floor(t * 16) % 2 ? rim : skin;
      if (mark && mark(t, x)) return paint;
      if (t < collar) return neck;
      if (t > F.film && x < 0.86) return film;
      return skin;
    } };
  inSolid(P, o);
  const back = Math.PI / 2;
  if (F.shield) {
    const [a, x, b] = F.shield, e = Math.asin(Math.min(0.95, x * 1.5));
    inStripe(P, o, [b, back], [Math.max(b, Math.min(0.99, F.film)), back], w * 0.035, inShade(skin, 0.45), shine, 0.002);           // where the wings meet
    inPatch(P, o, [[a, back - e], [a, back + e], [(a + b) / 2 + 0.02, back + e * 0.5], [b, back], [(a + b) / 2 + 0.02, back - e * 0.5]], scut, shine, 0.005);
  }
  if (L.mark && IN_LAID[L.mark[1]]) IN_LAID[L.mark[1]](P, o, paint, w);
  const c = [0, S + 0.004, -l - hl * 0.45];
  inBall(P, c, [hw, hh, hl], inRgb(L.head || L.pron || L.body), shine, 0.1, 12);
  inEyesOn(P, c, [hw, hh, hl], F.eye, L);
  if (F.feel) inHorns(P, F, L, c, [hw, hh, hl]);
  if (F.horn) {                                                               // a treehopper's thorn, up and forward off its shoulders
    const a = o.at(0.24), y = a[1] + h * 1.05, [H, R] = F.horn;
    inLimb(P, [[0, y - 0.07, a[2] + 0.07], [0, y + 0.01, a[2] + 0.02], [0, y + H * 0.4, a[2] - H * 0.16], [0, y + H * 0.7, a[2] - H * 0.5], [0, y + H * 0.78, a[2] - H * 0.9]], [R * 2.2, R * 1.9, R * 1.15, R * 0.8, R * 0.4], 7, neck, shine);
  }
  inWalkers(P, F, L, [[w * 0.45, S - 0.02, -l * 0.62], [w * 0.5, S - 0.02, -l * 0.25], [w * 0.5, S - 0.02, l * 0.1]], F.thigh);
  g.add(inMesh(P, 'body'));
  let roof = null;
  if (F.glass) {                                                              // a cicada's, a roof over it
    const Q = inWingPen(), G = F.glass, [x, up, z] = G.root, roll = inRoof(up - 0.02, w, h, S + up - 0.06, 0.9 * G.fore[1]);
    for (const s of [-1, 1]) inWing(Q, s, { root: [x, S + up + (s > 0 ? 0.006 : 0), z], len: G.fore[0], wid: G.fore[1], yaw: 1.6, roll: roll, rise: -0.05, cup: 0, hinge: 0.94 });
    roof = inWingMesh(Q, inSheet('lace', L.wing || G.tint, 'sparse')); g.add(roof);
  }
  g.userData.long = { z: 2 * l + hl * 1.45, x: w * 2 };
  g.userData.anim = 'crawl';
  inAirWings(g, [w * 0.45, S + h * 0.9, -l * 0.5], l * 1.75, l * 0.6, L.wing);
  if (roof) g.userData.folds.push(roof);
  return g;
}

// ── an ant ──────────────────────────────────────────────────────────────────
function makeAnt(app, F) {
  const g = new THREE.Group(), L = inLook(app), P = inPen(), S = F.stand, [tw, th, tl] = F.tho, [aw, ah, al] = F.ab, [hw, hh, hl] = F.head;
  const head = inRgb(L.head || L.body), tho = inRgb(L.thorax || L.body), ab = inRgb(L.abdomen || L.body), shine = L.shine === 'matt' ? IN_MATT : IN_GLOSS;
  const trunk = { t: inRings(0.12, 0.14, [0.25, 0.38, 0.5, 0.62, 0.74]), seg: 12, shine: shine, at: (t) => [0, S + 0.018 - 0.03 * t - 0.012 * Math.sin(t * 9), -tl + 2 * tl * t], girth: (t) => { const q = inEnds(inCurve([[0, 0.72], [0.24, 1], [0.5, 0.74], [0.74, 0.8], [1, 0.45]]), 0.1, 0.12)(t); return [tw * q, th * q]; }, colour: () => tho };
  inSolid(P, trunk);
  inBall(P, [0, S + 0.012, tl + 0.038], [0.022, 0.048, 0.02], tho, shine, 0, 8);                                   // the scale of its waist
  inLimb(P, [[0, S - 0.012, tl * 0.9], [0, S - 0.008, tl + 0.085]], [0.016, 0.014], 5, tho);
  const gaster = Object.assign(inEgg([0, S - 0.012, tl + 0.075 + al], [aw, ah, al], 0.18, 9), { seg: 14, shine: shine, colour: (t) => inShade(ab, (t * 4.2) % 1 < 0.12 ? 0.6 : 1) });
  gaster.t = inRings(0.16, 0.14, [0.24, 0.27, 0.35, 0.48, 0.51, 0.6, 0.71, 0.74]);
  inSolid(P, gaster);
  const c = [0, S + 0.02, -tl - hl * 0.72];
  inSolid(P, Object.assign(inEgg(c, [hw, hh, hl], 0.42, 9), { seg: 14, box: 0.85, shine: shine, colour: () => head }));
  inEyesOn(P, c, [hw * 0.9, hh, hl], F.eye, L);
  for (const s of [-1, 1]) inLimb(P, [[s * hw * 0.5, c[1] - hh * 0.5, c[2] - hl * 0.75], [s * hw * 0.55, c[1] - hh * 0.72, c[2] - hl * 1.08], [s * hw * 0.08, c[1] - hh * 0.8, c[2] - hl * 1.28]], [0.016, 0.014, 0.005], 4, inShade(head, 0.8));
  inFeelers(P, F.feel, [hw, hh, hl], c, L);
  inWalkers(P, F, L, [[tw * 0.6, S - 0.03, -tl * 0.5], [tw * 0.6, S - 0.035, 0], [tw * 0.6, S - 0.035, tl * 0.5]]);
  g.add(inMesh(P, 'body'));
  g.userData.long = { z: tl + 0.075 + 2 * al + tl + hl * 1.72, x: hw * 2 };
  g.userData.anim = 'crawl';
  return g;
}
Object.assign(IN_MAKERS, { beetle: makeBeetle, bug: makeBug, ant: makeAnt });
Object.assign(IN_PLAIN, { beetle: 'broadbeetle', bug: 'plantbug', ant: 'ant' });

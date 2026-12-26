// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// A plant made by hand (V5.01, F369): one that flowers before it has a leaf. Read from iNaturalist photographs (their ids in
// brackets). The owner has not reviewed it.
//
// PALMATE-LEAVED COLTSFOOT (Petasites frigidus), 0.5 m tall and 0.9 across in the catalogue.
// * In April thick pale green or purplish stalks come straight up out of the mud, 15 to 30 cm, dressed in long pointed clasping
//   scales, each with a ball of heads at its top, 4 to 6 cm across (248042517, 196787429, 386697308, 71715101).
// * One head is a centimetre: a green or wine cup, a tuft of white or pinkish tubes and a ragged ring of narrow white rays
//   (201787494, 125593744).
// * As it goes over, the stalk and the threads of the heads lengthen, and each is a tuft of white down (132626435, 202083392).
// * Then the leaves, one to a stalk from the root, 12 to 22 cm across and a hand's height up: cut half way or more into five to seven
//   lobes, each with a few coarse teeth; light green and dull above, white-felted beneath (679363910, 85751067, 202508949,
//   288733131, 290545319). The species also has leaves no more than wavy at the edge (133911262, 134597367): not made here, for
//   the catalogue's plant is the palmate one.
// * They go in October. Nothing stands over the winter.
//
// Estimates: how many stalks and leaves stand in the plant's width.
(function () {
  const add = _hdAdd, sub = _hdSub, mul = _hdMul, unit = _hdUnit, lit = handLit, mix = handMix, TAU = 6.2832, GOLD = 2.39996;
  const C = {}, hex = (h) => C[h] || (C[h] = handRgb(h)), own = (h, through) => lit(hex(h), through == null ? 0.15 : through);
  const line = (part, pts, r0, r1, sides, c) => handTube(part, pts, (k) => r0 + (r1 - r0) * k, sides, c, 0);

  // ── The leaf ───────────────────────────────────────────────────────────────
  // Half its outline from the tip round to the notch: [degrees from the tip, how far out, 1 at a lobe's point, 0 in the cut between two].
  const EDGE = [[0, 1, 1], [5, 0.9, 1], [9, 0.8, 1], [15, 0.85, 1], [18, 0.68, 0.8], [21, 0.46, 0.4], [24, 0.29, 0], [27, 0.46, 0.4], [29, 0.64, 0.8], [32, 0.8, 1], [37, 0.76, 1], [42, 0.88, 1], [48, 0.96, 1], [54, 0.84, 1],
    [58, 0.75, 1], [64, 0.8, 1], [68, 0.62, 0.8], [71, 0.44, 0.4], [75, 0.29, 0], [79, 0.44, 0.4], [82, 0.6, 0.8], [85, 0.74, 1], [91, 0.71, 1], [97, 0.8, 1], [102, 0.87, 1], [108, 0.76, 1], [113, 0.7, 1], [118, 0.73, 1],
    [122, 0.54, 0.7], [127, 0.36, 0.1], [132, 0.46, 0.5], [137, 0.6, 1], [144, 0.67, 1], [151, 0.6, 1], [158, 0.52, 1], [165, 0.34, 1], [172, 0.14, 1]];
  // Its veins, each to one point of EDGE: a rib to every lobe, and finer ones to its teeth.
  const RIBS = [[0, 0, 1.4], [12, 0.05, 1.2], [24, 0.08, 1.1], [32, 0.1, 0.9], [3, -0.16, 0.6], [9, 0.16, 0.6], [15, -0.14, 0.6], [21, 0.16, 0.55], [27, -0.12, 0.55]], LIGHT = [0, 3, 6, 9, 12, 15, 18, 21, 24, 29, 32, 36];
  // `deep` 1 where the cuts go more than half way, 0 where the leaf is only wavy.
  function blade(B, at, dir, up, R, deep, tint, droop, rnd) {
    const whole = B.whole(), ph = rnd() * 6, skew = 0.05 * (rnd() - 0.5), pick = whole ? EDGE : LIGHT.map((i) => EDGE[i]), full = (a) => 0.94 - 0.32 * Math.pow(a / 172, 1.6);
    const edge = pick.map(([a, r, open]) => { const cut = r + (1 - open) * (1 - deep) * 0.32, th = a * 0.017453 * (1 + skew), l = R * (cut * (0.35 + 0.65 * deep) + full(a) * (0.65 - 0.65 * deep)) * (0.97 + 0.06 * Math.sin(ph + a * 0.4)); return [Math.sin(th) * l, Math.cos(th) * l]; });
    handRays(B, B.leaf, at, dir, up, { edge: edge, rings: B.n(6, 1), wide: 0.0007 * R / 0.1, veins: whole ? RIBS : null, veinTint: [tint[0] * 1.13, tint[1] * 1.08, tint[2] * 1.12],
      rise: (x, y) => { const r = Math.hypot(x, y) / R, a = Math.atan2(Math.abs(x), y) / 0.017453, q = Math.abs(a - 50 * Math.round(a / 50)) / 25, side = x < 0 ? 1.3 : 0; return R * (0.1 * r + 0.07 * Math.min(1, r * 1.6) * Math.min(1, q) - droop * r * r + 0.035 * Math.sin(ph + side + a * 0.09) * r * r); },
      tint: (x, y, f) => { const a = Math.atan2(Math.abs(x), y) / 0.017453; return mul(tint, 0.92 + 0.08 * f + 0.05 * Math.cos((a - 50 * Math.round(a / 50)) * 0.42) * f); } });
  }
  function leaf(B, foot, az, high, out, R, deep, tint, fold, s, rnd) {
    const lean = handDir(az, 0), top = add(foot, add(mul(lean, out), [0, high, 0])), pts = handPath(foot, unit(add([0, 1, 0], mul(lean, 0.15))), unit(add(sub(top, foot), mul(lean, high * 0.25))), _hdLen(sub(top, foot)), B.n(7, 2), 1), e = handAlong(pts, 1), el = fold ? 0.9 : 0.12 - 0.5 * rnd();
    handTube(B.leaf, pts, (k) => (0.0036 - 0.0012 * k) * s, B.n(7, 3), rnd() < 0.4 ? [1.35, 0.82, 0.95] : [1.12, 1.02, 0.95], 0);
    blade(B, e.at, handDir(az, el), handDir(az, el + 1.5708), R, deep, tint, fold ? -0.5 : 0.16 + 0.2 * rnd(), rnd);
  }

  // ── The flower stalk ───────────────────────────────────────────────────────
  function stalk(B, foot, d, tall, stage, wine, s, rnd) {
    const P = B.pig, seed = stage === 'seed', pts = handPath(foot, d, unit(add(d, [0, 1.6, 0])), tall, B.n(8, 2), 1), pale = mix(hex('#a9c26c'), hex('#8d6272'), wine), a0 = rnd() * TAU, m = B.n(12, 4);
    handTube(P, pts, (k) => (0.0052 - 0.0017 * k) * s, B.n(9, 4), (k) => lit(mul(pale, 0.92 + 0.1 * k), 0.2), 0);
    // Scales: broad and clasping low down, narrower and freer above.
    for (let i = 0; i < m; i++) {
      const k = 0.03 + 0.83 * i / m, q = handAlong(pts, k), g = handRing(q.dir, a0 + i * GOLD, 0.22 + 0.32 * k + 0.12 * rnd()), l = (0.05 - 0.018 * k) * (0.85 + 0.3 * rnd()) * s, c = mix(hex('#9dbb62'), hex('#80505f'), Math.min(1, wine * 1.15)), tip = mix(c, hex('#7c4a52'), 0.45);
      handSheet(P, add(q.at, mul(g.r, (0.0042 - 0.0014 * k) * s)), g.t, mul(g.n, 1), { len: l, wid: (0.0165 - 0.006 * k) * s, rows: B.n(7, 2), cols: B.n(6, 2), profile: handOutline(0.3, 0.85, 1.15, 0.95), cup: (x) => 1.5 - 0.9 * x, bend: (x) => -0.4 * x * x, col: (x, u) => lit(mul(mix(c, tip, Math.max(0, x - 0.55) * 2), 0.93 + 0.1 * Math.cos(u * 14)), 0.4), back: (x) => mul(mix(c, tip, Math.max(0, x - 0.6) * 2), 0.92) });
    }
    // The heads: a ball at first, then on longer and longer threads.
    const n = B.n(seed ? 21 : 24, 9), top = handAlong(pts, 1), len = (seed ? 0.09 : stage === 'full' ? 0.034 : 0.02) * s;
    for (let i = 0; i < n; i++) {
      const f = (i + 0.35) / n, low = f, q = handAlong(pts, 1 - (len / tall) * low * 0.9), g = handRing(top.dir, i * GOLD, (0.1 + 1.25 * Math.sqrt(f)) * (seed ? 0.8 : 1)), l = (seed ? 0.028 + 0.03 * f : 0.0135 + 0.0095 * f) * (0.9 + 0.25 * rnd()) * s, thread = handPath(q.at, g.t, unit(add(g.t, [0, 0.35, 0])), l, B.n(3, 1), 1), e = handAlong(thread, 1);
      line(P, thread, 0.0011 * s, 0.0009 * s, B.n(5, 3), lit(pale, 0.2));
      if (B.whole() && i % 2) { const sd = _hdCross(e.dir, [0, 1, 0.01]); handKite(P, handAlong(thread, 0.45).at, unit(add(e.dir, mul(g.r, 0.3))), unit(sd), 0.011 * s, 0.0026 * s, 0.35, lit(pale, 0.4), lit(mix(pale, hex('#7c4a52'), 0.4), 0.4)); }
      head(B, e.at, unit(add(e.dir, [0, 0.25, 0])), stage === 'flower' && f > 0.8 ? 'bud' : stage, wine, s * (0.92 + 0.2 * rnd()), rnd);
    }
  }
  function head(B, c, d, what, wine, s, rnd) {
    const P = B.pig, cup = mix(hex('#8fae58'), hex('#7a3a4c'), Math.min(1, wine * 1.3)), L = 0.0074 * s, R = 0.0031 * s, turn = rnd() * TAU, white = hex('#f8f6ea'), blush = mix(white, hex('#dcaec0'), 0.25 + 0.6 * wine);
    if (what === 'seed') {
      // Down: fine white bristles in a brush, spreading, out of the withered cup.
      handLathe(P, c, d, [[0, R * 0.35], [L * 0.3, R * 0.8], [L * 0.9, R * 0.75]], B.n(7, 3), (h) => own(h > 0.7 ? '#9a8a5a' : '#8b9a58', 0.2));
      if (B.whole()) handLathe(P, add(c, mul(d, L * 0.7)), d, [[0, R * 0.7], [0.0035 * s, 0.0027 * s], [0.0072 * s, 0.0037 * s], [0.0082 * s, 0.0024 * s], [0.0078 * s, 0]], 9, (h) => own(h > 0.6 ? '#ece8da' : '#cfc9b4', 0.7));
      const m = B.n(66, 7);
      for (let i = 0; i < m; i++) { const g = handRing(d, i * GOLD, 0.8 * Math.sqrt((i + 0.4) / m)), l = (0.0125 + 0.003 * rnd()) * s, w = (B.whole() ? 0.0011 : 0.004) * s; handSliver(P, add(c, mul(d, L * 0.5)), g.t, _hdCross(g.t, g.n), l, w * 0.45, w, own('#ded9c6', 0.7), own('#fffefa', 0.8)); }
      return;
    }
    // The cup: a ring of narrow scales, side by side.
    handLathe(P, c, d, [[0, R * 0.3], [L * 0.12, R * 0.82], [L * 0.6, R], [L, R * 0.96]], B.n(12, 4), (h, a) => lit(mul(mix(cup, hex('#c3d199'), h * 0.35 * (1 - wine)), Math.cos(a * 6) > 0 ? 1.08 : 0.86), 0.3));
    const rim = add(c, mul(d, L * 0.96));
    if (what === 'bud') { handStar(P, rim, d, turn, B.n(9, 4), [R * 0.95, 0], [R * 0.95, 0], lit(mix(white, cup, 0.15), 0.4), lit(mix(white, cup, 0.55), 0.3)); return; }
    // Tubes: each a small five-pointed white star on its neck, closed ones pinker in the middle.
    const m = B.n(19, 3);
    for (let i = 0; i < m; i++) {
      const k = Math.sqrt((i + 0.3) / m), g = handRing(d, i * GOLD + turn, 0.95 * k), e = add(add(rim, mul(g.r, R * 0.9 * k)), mul(g.t, (0.0031 + 0.0014 * rnd()) * s)), open = i > m * 0.18;
      if (B.whole()) handSliver(P, add(rim, mul(g.r, R * 0.7 * k)), g.t, _hdCross(g.t, g.n), 0.0036 * s, 0.0009 * s, 0.0012 * s, lit(mix(white, hex('#cfd9a4'), 0.4), 0.5), lit(blush, 0.6));
      if (open) handStar(P, e, g.t, turn + i, 5, [0.0015 * s, 0.0004 * s], [0.0006 * s, -0.0004 * s], lit(mix(white, hex('#d9b58c'), 0.4), 0.4), lit(white, 0.55)); else handLathe(P, sub(e, mul(g.t, 0.0004 * s)), g.t, [[0, 0.0008 * s], [0.001 * s, 0.0011 * s], [0.0021 * s, 0]], 5, () => lit(mix(blush, hex('#c98aa2'), 0.4 * wine + 0.1), 0.5));
    }
    if (!B.whole()) return;
    // Rays: narrow, ragged, not all there.
    for (let j = 0; j < 17; j++) { const g = handRing(d, turn + j * 0.3696 + 0.25 * (rnd() - 0.5), 0.85 + 0.5 * rnd()); handSheet(P, add(rim, mul(g.r, R * 0.9)), g.t, g.n, { len: (0.0052 + 0.0022 * rnd()) * s, wid: 0.00105 * s, rows: 3, cols: 1, profile: handOutline(0.6, 0.6, 0.8, 0.8), bend: (x) => 0.35 - 0.8 * x, col: (x) => lit(mix(blush, white, Math.min(1, 0.4 + x)), 0.7) }); }
  }

  function coltsfoot(B, o) {
    const { rnd, H, W, stage, v } = o, s = Math.min(1.2, H / 0.42), bloom = stage === 'flower' || stage === 'full', wine = v ? 0.55 : 0.08, deep = v ? 1 : 0.88;
    if (stage === 'rest') {
      // Winter: pointed buds at the mud, and a flat dead leaf or two.
      for (let i = 0; i < B.n(6, 3); i++) { const a = i * GOLD, r = W * 0.3 * Math.sqrt((i + 0.3) / 6); handLathe(B.pig, [Math.cos(a) * r, 0.001, Math.sin(a) * r], handDir(a, 1.3), handEgg(0.024 * s, 0.0062 * s, B.n(6, 2), 0.8, 0.9), B.n(8, 4), (h, w) => lit(mix(hex('#8d6272'), hex('#a7b36c'), 0.5 * h + 0.2 * Math.sin(w * 4)), 0.15)); }
      for (let i = 0; i < B.n(3, 1); i++) { const a = i * GOLD + 1; blade(B, [Math.cos(a) * W * 0.2, 0.012, Math.sin(a) * W * 0.2], handDir(a, 0.03), [0, 1, 0], 0.075 * s, deep, [1.0, 0.6, 0.5], 0.02, rnd); }
      return;
    }
    if (bloom || stage === 'seed') for (let i = 0; i < B.n(5, 4); i++) {
      const a = i * GOLD + 0.5 * rnd(), r = W * 0.27 * Math.sqrt((i + 0.15) / 5), big = i === 0 ? 1 : 0.68 + 0.3 * rnd(), tall = Math.min(0.34, H * 0.62) * (stage === 'flower' ? 0.62 : stage === 'full' ? 0.86 : 1.12) * big;
      stalk(B, [Math.cos(a) * r, 0, Math.sin(a) * r], handDir(a, 1.5 - 0.16 * rnd()), tall, stage, Math.min(1, wine * (0.7 + 0.8 * rnd())), s * (0.88 + 0.16 * big), rnd);
    }
    if (stage === 'flower') return;
    const grown = stage === 'full' ? 0.42 : stage === 'seed' ? 0.8 : stage === 'leaf' ? 0.55 : 1, n = B.n(stage === 'full' ? 7 : 15, 7), aged = stage === 'late' ? 0.2 : 0;
    for (let i = 0; i < n; i++) {
      const a = i * GOLD + 1.1, r = W * 0.34 * Math.sqrt((i + 0.3) / n), turn = a + 0.9 * (rnd() - 0.5), R = W * 0.155 * (0.72 + 0.42 * rnd()) * (0.35 + 0.65 * grown), high = H * (0.42 + 0.34 * rnd()) * grown, t = 0.88 + 0.22 * rnd(), y = rnd() < 0.12 ? aged * 3 : 0;
      leaf(B, [Math.cos(a) * r * 0.72, 0.002, Math.sin(a) * r * 0.72], turn, high, W * 0.05 + r * 0.28, R, i % 4 === 3 ? 0.75 : deep, [t * (1 + 0.8 * y), t * (1 - 0.05 * y), t * (1 - 0.3 * y)], stage === 'full' && i % 2 === 0, s, rnd);
    }
  }
  const died = (p, month) => typeof diedBack === 'function' && diedBack(p, month), little = (p) => (p.opacity == null ? 1 : p.opacity) < 0.25;
  HAND_MODELS['petasites frigidus'] = {
    key: 'petasites frigidus', variants: 2, leaf: '#619a3a', under: ['#dfe6d4', 0.8], rises: { leaf: true }, build: coltsfoot,
    stage: (p, month) => {
      if (died(p, month)) return 'rest';
      if (little(p)) return 'leaf';
      const ph = handPhase(month, p.bloom_start || 4, p.bloom_end || 5);
      return ph < 0 || ph > 5.5 ? 'rest' : ph < 0.99 ? 'flower' : ph <= 1 ? 'full' : ph < 2.5 ? 'seed' : 'late';
    },
  };
})();

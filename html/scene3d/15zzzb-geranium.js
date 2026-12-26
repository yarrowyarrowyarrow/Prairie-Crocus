// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// A plant made by hand (V5.01, F369): WHITE GERANIUM (Geranium richardsonii), 0.6 m tall, 0.45 m across. Read from
// iNaturalist photographs (their ids in brackets). The owner has not reviewed it.
//
// * A mound of leaves on long stalks from the root, and lower ones on short stalks among them (113012501), 7 to 10 cm
//   across, cut three quarters of the way in into five or seven wedges with big teeth down both sides (40490616, 18710369).
//   Up the stems pairs of smaller ones, three to five narrower points (541793562, 113012501). Red in autumn, one leaf
//   before the next (562820332).
// * Four or five slim stems fork, and fork again, at each fork a pair of small leaves, and end in two flowers each on a
//   thread (113012501, 107202749).
// * A flower is 2.8 cm across: five round petals, broadest near the end, white, each with five fine violet lines that fork
//   (321998885, 398829184, 85156782); ten threads with violet anthers about a red-tipped post (70835082, 417075681).
// * Then the crane's bill: a straight beak 2.5 to 3 cm long standing up from five green points; when it is ripe five strips
//   curl up from its foot (419360700, 302550657, 321998920).
//
// Estimate: how many stems a plant this wide has.
(function () {
  const add = _hdAdd, sub = _hdSub, mul = _hdMul, unit = _hdUnit, lit = handLit, mix = handMix, TAU = 6.2832, GOLD = 2.39996;
  const C = {}, hex = (h) => C[h] || (C[h] = handRgb(h)), own = (h, through) => lit(hex(h), through == null ? 0.15 : through);
  const line = (part, pts, r0, r1, sides, c) => handTube(part, pts, (k) => r0 + (r1 - r0) * k, sides, c, 0);

  // A wedge of the leaf, from its midrib to the slit beside it: [how far to the slit, how far out].
  const TOOTH = [[0, 1], [0.1, 0.9], [0.22, 0.9], [0.22, 0.77], [0.42, 0.87], [0.47, 0.73], [0.69, 0.79], [0.7, 0.65], [0.91, 0.68], [0.88, 0.53], [0.98, 0.46], [0.95, 0.3], [1, 0.2]], FEW = [[0, 1], [0.2, 0.72], [0.62, 0.8], [0.8, 0.5], [1, 0.2]], ONE = [[0, 1], [0.7, 0.6], [1, 0.22]];
  // Half a leaf's outline, from the tip round to the notch. lobes: [[angle, half its width, length], ...], the first the end one.
  function outline(lobes, wedge, R, rnd) {
    const out = [];
    lobes.forEach(([a, w, l], i) => {
      const put = (e, r) => { const th = a + e * w; out.push([Math.sin(th) * r * R * l, Math.cos(th) * r * R * l]); };
      if (i) for (let j = wedge.length - 1; j > 0; j--) put(-wedge[j][0], wedge[j][1] * (0.96 + 0.08 * rnd()));
      for (let j = 0; j < wedge.length; j++) put(wedge[j][0], wedge[j][1] * (0.96 + 0.08 * rnd()));
    });
    return out;
  }
  // (On a leaf from the root a lobe is two thirds as wide as it is long and the cut beside it closes to a slit; on the small
  // leaves up the stem there is air between two.)
  const SEVEN = [[0, 0.41, 1], [0.82, 0.41, 0.98], [1.63, 0.4, 0.86], [2.38, 0.35, 0.66]], FIVE = [[0, 0.42, 1], [0.92, 0.43, 0.9], [1.84, 0.4, 0.66]], THREE = [[0, 0.24, 1], [0.86, 0.24, 0.8]];
  function cut(B, at, dir, up, R, lobes, wedge, tint, rnd) {
    const ph = rnd() * 6, bowl = 0.1 + 0.22 * rnd(), veins = [], per = wedge.length * 2 - 1, whole = B.whole(), nerve = mul(tint(0.2), 1.2);
    lobes.forEach((l, i) => veins.push([i ? wedge.length + (i - 1) * per + wedge.length - 1 : 0, 0, 1.15 - 0.1 * i]));
    handRays(B, B.leaf, at, dir, up, { edge: outline(lobes, whole ? wedge : wedge === TOOTH ? FEW : ONE, R, rnd), rings: B.n(2, 1), wide: 0.00055 * R / 0.045, veins: whole ? veins : null, veinTint: nerve,
      rise: (x, y) => { const r = Math.hypot(x, y), th = Math.abs(Math.atan2(x, y)); let e = 9; for (const [a, w] of lobes) e = Math.min(e, Math.abs(th - a) / w); return r * (0.17 * Math.min(1, e) + bowl * (r / R) - 0.34 * (r / R) * (r / R) + 0.05 * Math.sin(ph + th * 4)); },
      tint: (x, y, f) => { const th = Math.abs(Math.atan2(x, y)); let e = 9; for (const [a, w] of lobes) e = Math.min(e, Math.abs(th - a) / w); return mul(tint(f), (1.04 - 0.1 * Math.min(1, e)) * (0.94 + 0.08 * f)); } });
  }

  function build(B, o) {
    const { rnd, H, W, stage } = o, s = Math.min(1.1, H / 0.6), dead = stage === 'dry', ripe = stage === 'seed', n = B.n(29, 8), low = B.whole() ? 9 : 0;
    const shade = (t) => { const c = [t, t, t]; if (!ripe) return () => c;
      // It turns from the edge inward: green, then dull purple with a red edge, then crimson all through.
      const r = rnd(), dusk = [t * 1.35, t * 0.6, t * 1.05], red = [t * 3.4, t * 0.035, t * 0.78]; return r < 0.24 ? () => c : (f) => mix(mix(c, dusk, Math.min(1, r * 1.6)), red, Math.max(0, Math.min(1, (r - 0.62) * 2.6 + Math.pow(f, 2) * (0.25 + 0.75 * r)))); };
    for (let i = 0; !dead && i < n; i++) {
      // Nine of them stand on short stalks among the feet of the rest, so that the clump is leafy to the ground.
      const under = i < low, k = Math.sqrt(((under ? i : i - low) + 0.4) / (under ? low : n - low)), az = i * GOLD + 0.3 * rnd(), reach = under ? 0.05 + W * 0.2 * k : W * 0.41 * k, high = (under ? H * (0.05 + 0.13 * rnd()) : H * (0.5 - 0.3 * k * k) * (0.8 + 0.35 * rnd())) * (stage === 'leaf' ? 0.82 : 1), end = [Math.cos(az) * reach, high, Math.sin(az) * reach], base = 0.012 + 0.046 * k, foot = [Math.cos(az) * base, 0.002, Math.sin(az) * base], mid = add(mul(add(foot, end), 0.5), [-Math.cos(az) * reach * 0.12, high * 0.13, -Math.sin(az) * reach * 0.12]);
      const m = B.n(8, 3), knee = add(mul(mid, 2), mul(add(foot, end), -0.5)), pts = [], t = 0.84 + 0.28 * rnd();
      for (let q = 0; q <= m; q++) { const x = q / m; pts.push(add(add(mul(foot, (1 - x) * (1 - x)), mul(knee, 2 * x * (1 - x))), mul(end, x * x))); }
      handTube(B.leaf, pts, (x) => (0.0015 - 0.0005 * x) * s, B.n(5, 3), [1.12, 0.98, 0.9], 0);
      const el = 0.34 - 0.5 * k + 0.3 * (rnd() - 0.5), dir = handDir(az + 0.5 * (rnd() - 0.5), el);
      cut(B, end, dir, _hdTurn(handDir(az, el + 1.5708), dir, 0.4 * (rnd() - 0.5)), (0.05 + 0.012 * rnd()) * s, SEVEN, TOOTH, shade(t), rnd);
    }
    if (stage === 'leaf') return;
    const stems = B.n(5, 3);
    for (let c = 0; c < stems; c++) {
      const az = c * GOLD + 0.5 * rnd(), lean = c ? 0.2 + 0.12 * rnd() : 0.06, foot = [Math.cos(az) * 0.012, 0, Math.sin(az) * 0.012];
      fork(B, foot, unit(add([0, 1, 0], mul(handDir(az, 0), lean))), H * (0.5 + 0.1 * rnd()), 0.0017 * s, 0, az, stage, s, shade, rnd, H);
    }
  }
  const SKIN = { flower: ['#8a8a54', '#93a55c'], dry: ['#8a5a3c', '#a37a50'], seed: ['#92694a', '#9a9a5a'] };
  // A length of stem, and what stands at its end: a pair of leaves and two or three more lengths, or two flowers.
  function fork(B, at, d, len, rad, order, az, stage, s, shade, rnd, H) {
    const cols = SKIN[stage === 'dry' ? 'dry' : stage === 'seed' ? 'seed' : 'flower'], pts = handPath(at, d, unit(add(d, [0, 0.25, 0])), len, B.n(order ? 3 : 6, 1), 1), e = handAlong(pts, 1), turn = az + 1.5708 + 0.5 * rnd();
    handTube(B.pig, pts, (k) => rad * (1 - 0.25 * k), B.n(5, 3), own(cols[order ? 1 : 0], 0.2), 0);
    if (order < 3 && stage !== 'dry') for (let j = 0; j < 2; j++) {
      const a = turn + j * Math.PI, low = order === 0, R = (low ? 0.04 : order === 1 ? 0.029 : 0.016) * (0.85 + 0.3 * rnd()) * s, el = 0.42 - 0.3 * rnd(), stalk = handPath(e.at, handDir(a, el + 0.3), handDir(a, el), (low ? 0.03 : 0.007) * s, B.n(2, 1), 1), q = handAlong(stalk, 1), dir = handDir(a, el - 0.2);
      handTube(B.leaf, stalk, 0.0008 * s, 3, [1.1, 1, 0.9], 0);
      if (order < 2 || B.whole()) cut(B, q.at, dir, handDir(a, el + 1.37), R, low ? FIVE : THREE, low ? TOOTH : order === 1 ? FEW : ONE, shade(0.9 + 0.22 * rnd()), rnd);
    }
    const more = order === 0 ? 3 : order === 1 ? 2 : 0;
    for (let j = 0; j < more; j++) { const g = handRing(e.dir, turn + 1.2 + j / more * TAU, (order ? 0.42 : 0.4) + 0.18 * rnd()); fork(B, e.at, g.t, H * (order ? 0.115 : 0.17) * (0.75 + 0.45 * rnd()), rad * 0.72, order + 1 + (order === 0 && rnd() < 0.25 && !B.whole() ? 1 : 0), az + j * 2.1, stage, s, shade, rnd, H); }
    if (more) return;
    for (let j = 0; j < 2; j++) {
      const r = rnd(), what = stage === 'flower' ? (r < 0.36 ? 'open' : r < 0.68 ? 'bud' : 'beak') : stage === 'bud' ? (r < 0.27 ? 'open' : 'bud') : stage === 'full' ? (r < 0.24 ? 'open' : r < 0.38 ? 'bud' : 'beak') : 'beak', g = handRing(e.dir, turn + j * Math.PI, 0.42 + 0.2 * rnd()), hang = what === 'bud', ped = handPath(e.at, g.t, hang ? unit(add(g.t, [0, -1.1, 0])) : unit(add(g.t, [0, 0.8, 0])), (0.017 + 0.008 * rnd()) * s, B.n(3, 1), 1), q = handAlong(ped, 1);
      line(B.pig, ped, rad * 0.55, rad * 0.5, B.n(4, 3), own(cols[1], 0.2));
      if (what === 'open') flower(B, q.at, unit(add(q.dir, handDir(az, 0.3))), s * (0.92 + 0.16 * rnd()), rnd);
      else if (hang) cupOf(B, q.at, q.dir, s, 0.32, 0.0088, cols, rnd, true);
      else beak(B, q.at, q.dir, s, stage, cols, rnd);
    }
  }
  // The five green points under a flower: `open` how far they spread.
  function cupOf(B, c, d, s, open, len, cols, rnd, shut) {
    const n = 5, g0 = hex(cols[1] === '#93a55c' ? '#83a052' : cols[1]);
    for (let j = 0; j < n; j++) { const r = handRing(d, j / n * TAU, open); handSheet(B.pig, c, r.t, r.n, { len: len * s, wid: 0.0042 * s, rows: B.n(5, 1), cols: 2, profile: handOutline(0.42, 0.55, 1.25, 0.9), cup: 0.9, bend: (x) => (shut ? 0.55 * x : -0.2 * x), col: (x, u) => lit(mul(g0, 0.95 + 0.2 * Math.abs(u)), 0.35) }); }
    if (shut) handLathe(B.pig, add(c, mul(d, 0.002 * s)), d, handEgg(0.0092 * s, 0.0021 * s, B.n(4, 2), 0.95, 0.7), B.n(6, 3), (k) => own(k > 0.6 ? '#f3e8ee' : '#a9b77a', 0.4));
  }
  function flower(B, c, a, s, rnd) {
    const turn = rnd() * TAU, W0 = hex('#fcfafb'), blush = hex(['#fbf7f8', '#f6e9f0', '#fdfcfa'][Math.floor(rnd() * 3)]), green = hex('#dbe6b4'), violet = lit(hex('#c9a6cf'), 0.7);
    cupOf(B, c, a, s, 1.2, 0.0082, ['', '#93a55c'], rnd, false);
    for (let j = 0; j < 5; j++) {
      const r = handRing(a, turn + j / 5 * TAU, 1.12 + 0.12 * (rnd() - 0.5)), len = 0.0162 * s * (0.94 + 0.12 * rnd()), wid = (0.0108 + 0.0012 * rnd()) * s, at = handSurface(add(c, mul(r.r, 0.0008 * s)), r.t, r.n, { len: len, wid: wid, cup: 0.42, bend: (x) => 0.12 - 0.42 * x, profile: (x) => (x < 0.72 ? 0.12 + 0.88 * Math.pow(Math.sin(1.5708 * x / 0.72), 1.5) : Math.pow(Math.max(0, 1 - Math.pow((x - 0.72) / 0.29, 2.6)), 0.5)) });
      handSkin(B.pig, at, B.n(9, 2), B.n(4, 2), (x, u) => lit(mix(green, mix(blush, W0, x), x * 3.4), 0.75), (x) => mix(green, mul(blush, 0.97), x * 3));
      if (B.whole()) for (const [u0, u1, x1] of [[0, 0, 0.8], [0.3, 0.34, 0.74], [-0.3, -0.34, 0.74], [0.66, 0.7, 0.6], [-0.66, -0.7, 0.6]]) handVein(B.pig, at, [0.2, u0], [x1, u1], 0.0001, 3, violet, 0.012);
    }
    handLathe(B.pig, c, a, [[0, 0.0014 * s], [0.0012 * s, 0.0015 * s], [0.0024 * s, 0.0007 * s], [0.0052 * s, 0.0005 * s], [0.0056 * s, 0]], B.n(6, 3), (k) => own(k < 0.4 ? '#b9cb78' : '#d3d9a4', 0.3));
    if (!B.whole()) return;
    const post = add(c, mul(a, 0.0054 * s));
    for (let j = 0; j < 5; j++) { const g = handRing(a, turn + 0.3 + j / 5 * TAU, 0.95); handSliver(B.pig, post, g.t, _hdCross(g.t, g.n), 0.0019 * s, 0.0005 * s, 0, own('#c8707f', 0.3), own('#d68a94', 0.3)); }
    for (let j = 0; j < 10; j++) { const g = handRing(a, turn + (j + 0.5) / 10 * TAU, 0.44 + 0.22 * (j % 2)), l = (0.0062 + 0.0012 * (j % 2)) * s, e = add(c, mul(g.t, l)); handSliver(B.pig, c, g.t, _hdCross(g.t, g.n), l, 0.0007 * s, 0, own('#ead9df', 0.5), own('#c9a2b6', 0.5)); handKite(B.pig, sub(e, mul(g.r, 0.0009 * s)), unit(add(g.r, mul(a, 0.4))), _hdCross(g.t, g.n), 0.0018 * s, 0.0009 * s, 0.5, own('#76628a', 0.2), own('#9a86a6', 0.2)); }
  }
  // The crane's bill. When it is ripe its five strips have let go at the foot and curl up round it.
  function beak(B, c, d, s, stage, cols, rnd) {
    const old = stage === 'seed' || stage === 'dry', len = (old ? 0.029 : 0.024) * (0.85 + 0.3 * rnd()) * s, c0 = hex(stage === 'dry' ? '#93794a' : old ? '#a9ab63' : '#9aa85a'), c1 = hex(old ? '#b08a56' : '#b98668');
    cupOf(B, c, d, s, old ? 0.8 : 0.5, 0.0086, stage === 'dry' ? cols : ['', '#93a55c'], rnd, false);
    handLathe(B.pig, c, d, [[0, 0.0012 * s], [0.0016 * s, 0.0028 * s], [0.0046 * s, 0.0026 * s], [0.0085 * s, 0.0019 * s], [len * 0.5, 0.0013 * s], [len * 0.86, 0.0007 * s], [len, 0.0003 * s]], B.n(10, 4), (k, w) => lit(mul(mix(c0, c1, k), Math.sin(w * 5) > 0 ? 1.08 : 0.86), 0.2));
    if (!B.whole()) return;
    for (let j = 0; j < 5; j++) { const g = handRing(d, j / 5 * TAU, 0.5); handSliver(B.pig, add(c, mul(d, len * 0.99)), g.t, _hdCross(g.t, g.n), 0.0028 * s, 0.0005 * s, 0, lit(c1, 0.2), lit(c1, 0.2)); }
    if (old && rnd() < 0.3) for (let j = 0; j < 5; j++) { const g = handRing(d, j / 5 * TAU + 0.3, 0.9), from = add(c, mul(d, len * 0.86)); let p = from, t = g.t; const pts = [p]; for (let i = 0; i < 6; i++) { p = add(p, mul(t, 0.0032 * s)); pts.push(p); t = _hdTurn(t, _hdCross(d, g.r), 0.75); } handTube(B.pig, pts, (k) => (0.00045 + 0.0003 * k) * s, 3, lit(c0, 0.2), 0); }
  }

  const stage = (p, month) => {
    if (typeof diedBack === 'function' && diedBack(p, month)) return 'dry';
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    const ph = handPhase(month, p.bloom_start || 6, p.bloom_end || 8);
    return ph < -3.5 || ph > 4 ? 'dry' : ph < 0 ? 'leaf' : ph < 0.01 ? 'bud' : ph < 0.99 ? 'flower' : ph <= 1 ? 'full' : 'seed';
  };
  HAND_MODELS['geranium richardsonii'] = { key: 'geranium richardsonii', variants: 2, leaf: '#5f9440', rises: { leaf: true }, card: { texel: 0.0025 }, skin: 'pubescent', stage: stage, build: build };
})();

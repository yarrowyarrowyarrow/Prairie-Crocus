// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// A plant made by hand (V4.96, F369): BUCKBEAN (Menyanthes trifoliata), 0.3 m tall, 0.45 m across. Read from
// iNaturalist photographs (their ids in brackets). The owner has not reviewed it.
//
// * The leaf: three oval leaflets with a blunt point, 5 to 8 cm, on a stalk as long as a hand, their edges a little wavy, the
//   midrib pale and the net of veins faint (399270808, 232216066, 17833338). They stand up out of the water one by one from a creeping stem as thick as a finger (105798695).
// * The flower stalk stands clear of them with a short dense head of some twenty (17833329, 17833335): pink-tipped round buds
//   at the top (481187268), and white stars of five petals, 2 cm across, whose whole face is a fringe of white threads
//   (6099661), with dark anthers (628728140). They open from below.
// * The fruit: a round capsule a little under 1 cm with the style still on it, green, then red-brown, then tan
//   (41711784, 217808129, 209997631).
//
// Through the year: flowers in May and June, fruit in July, leaves until the frost.
// Estimates: how many leaves and stalks a plant's room holds, how many threads a petal carries (some thirty are drawn).
(function () {
  const add = _hdAdd, sub = _hdSub, mul = _hdMul, unit = _hdUnit, lit = handLit, mix = handMix, TAU = 6.2832, GOLD = 2.39996;
  const own = (h, through) => lit(handRgb(h), through == null ? 0.15 : through), near = (c, by, rnd) => mul(c, 1 - by + 2 * by * rnd());
  const line = (part, pts, r0, r1, sides, c) => handTube(part, pts, (k) => r0 + (r1 - r0) * k, sides, c, 0);
  // Widest at its middle, narrowed to its foot, and with a blunt point (399270808, 232216066).
  const OVAL = (x) => (x < 0.5 ? 0.1 + 0.9 * Math.pow(Math.sin(1.5708 * x / 0.5), 0.92) : Math.pow(Math.max(0, Math.cos(1.5708 * (x - 0.5) / 0.5)), 0.72));

  // A leaf: three smooth leaflets from the end of one stalk, shut upward when young and laid open when old.
  function leaf(B, at, d, az, len, shut, tone, rnd) {
    for (let j = 0; j < 3; j++) {
      const q = handRing(d, az + (j - 1) * 1.85 + (j ? 0 : 0.1) + 0.2 * (rnd() - 0.5), 0.66 - 0.5 * shut + 0.36 * rnd()),      // (they stand, and are not spread to the sun)
         l = len * (j === 1 ? 1.08 : 0.96) * (0.92 + 0.16 * rnd()), t = tone * (0.92 + 0.16 * rnd()), ph = rnd() * 6;
      handSheet(B.leaf, at, q.t, q.n, { len: l, wid: l * (0.49 + 0.07 * rnd()), rows: B.n(16, 4), cols: B.n(6, 2), uv: 'leaf', profile: OVAL, cup: 0.26 + 0.5 * shut, bend: [0.18 * shut, -0.28 + 0.1 * rnd()], wave: { amp: 0.085, k: 3.4, ph: ph }, col: (x, u) => { const e = t * (Math.abs(u) < 0.1 ? 1.2 : 0.94 + 0.08 * Math.abs(u)); return [e, e, e * 0.94]; } });
    }
  }
  // Which way a leaf at `off` from the flower stalk is turned: near it, with the wide gap between its two side leaflets
  // to the stalk, so that the stalk goes up through the gap and not through a blade.
  function spare(d, off, reach, az) {
    if (Math.hypot(off[0], off[2]) > reach) return az;
    const w = unit([off[0], 0, off[2]]);
    return Math.atan2(_hdDot(w, handRing(d, 1.5708, 1.5708).r), _hdDot(w, handRing(d, 0, 1.5708).r));
  }
  // A flower: five white points rolled back, the face of each a mat of curled white hair that hides its edge; dark anthers
  // round a yellow style.
  function star(B, c, d, r, rnd) {
    const turn = rnd() * TAU, W = handRgb('#ffffff'), F = handRgb('#f3ebea'), P = handRgb('#e9b4bd'), white = () => lit(W, 0.95);
    for (let j = 0; j < 5; j++) {
      const q = handRing(d, turn + j / 5 * TAU, 1.0 + 0.12 * rnd()), len = r * (0.98 + 0.14 * rnd()), back = -1.25 - 0.3 * rnd(), foot = add(c, mul(q.r, r * 0.12)), across = _hdCross(q.n, q.t);
      handSheet(B.pig, foot, q.t, q.n, { len: len, wid: len * 0.5, rows: B.n(5, 2), cols: B.n(2, 1), bend: [0.1, back], cup: 0.45, profile: handOutline(0.34, 0.7, 0.85, 1), col: () => lit(F, 0.5), back: () => mix(W, P, 0.75) });
      if (!B.whole()) continue;
      // The line its face follows, and hair standing off it in four rows: two over the edges, two up from the middle.
      const L = [foot], up = []; let p = foot;
      for (let i = 0; i < 5; i++) { const a = 0.1 + (back - 0.1) * (i + 0.5) / 5; p = add(p, mul(add(mul(q.t, Math.cos(a)), mul(q.n, Math.sin(a))), len * 0.19)); L.push(p); }
      for (let i = 0; i <= 5; i++) { const a = 0.1 + (back - 0.1) * i / 5; up.push(add(mul(q.t, -Math.sin(a)), mul(q.n, Math.cos(a)))); }
      for (const [side, out, high] of [[1, 1, 0.36], [-1, 1, 0.36], [0.45, 0.35, 0.36], [-0.45, -0.35, 0.36]]) {
        const w = (k) => len * 0.2 * side * (1 - 0.65 * k), row = L.map((v, i) => add(v, add(mul(across, w(i / 5)), mul(up[i], 0.0002))));
        handFringe(B.fuzz, row, (k) => unit(add(add(mul(up[Math.round(k * 5)], 0.75), mul(across, out * Math.sign(side) * Math.abs(1.1 * side))), mul(q.t, 0.25))), (k) => r * high * (0.75 + 0.35 * Math.sin(9 * k + j)), white, handRun(HAND_SILK, 0.42, rnd()), 0.3 * (rnd() - 0.2));
      }
      for (let i = 0; i < 3; i++) { const k = 1 + i * 1.5 | 0, w = unit(add(up[k], mul(across, 1.2 * (rnd() - 0.5)))); handSheet(B.fuzz, L[k], w, _hdCross(w, across), { len: r * 0.3, wid: r * 0.36, rows: 1, cols: 1, profile: () => 1, uv: HAND_TUFT, col: white }); }
      const s = handRing(d, turn + (j + 0.5) / 5 * TAU, 0.42), top = add(c, mul(s.t, r * 0.62));
      handSliver(B.pig, c, s.t, s.n, r * 0.6, r * 0.05, 0, lit(W, 0.6), lit(W, 0.6)); handKite(B.pig, sub(top, mul(s.n, r * 0.13)), s.n, s.r, r * 0.27, r * 0.11, 0.5, own('#4a2430', 0.1), own('#70393a', 0.1));
    }
    handTube(B.pig, [c, add(c, mul(d, r * 0.72))], () => r * 0.045, B.n(4, 3), own('#e6cf4a', 0.4), 1);
  }
  // A closed one, cream-green at its foot, white, and rose only at the tip, in a green cup.
  function bud(B, c, d, r, pink, rnd) {
    const a = handRgb('#f8f3e6'), b = handRgb('#cf6d80'), g = handRgb('#dfe6bd');
    handLathe(B.pig, c, d, handEgg(r * 1.5, r * 0.52, B.n(7, 3), 1.15, 0.55), B.n(10, 4), (k) => lit(near(k < 0.35 ? mix(g, a, k / 0.35) : mix(a, b, pink * Math.max(0, Math.min(1, (k - 0.62) * 3.2))), 0.04, rnd), 0.35));
    handStar(B.pig, add(c, mul(d, -r * 0.05)), mul(d, -1), 0, 5, [r * 0.5, -r * 0.42], [r * 0.42, -r * 0.16], own('#7d9a48'), own('#93a85a'));
  }
  // The seed case: a yellow-green ball in its five sepals, the withered flower still clinging to it, a rust-brown rag.
  function pod(B, c, d, r, ripe, rnd) {
    const a = handRgb(ripe ? '#8d6238' : '#a3ac48'), b = handRgb(ripe ? '#b58a50' : '#bcb452');
    handLathe(B.pig, c, d, handEgg(r * 1.9, r * 0.92, B.n(6, 3), 1, 0.5), B.n(8, 4), () => lit(mix(a, b, rnd()), 0.2));
    handStar(B.pig, add(c, mul(d, r * 0.1)), mul(d, -1), rnd(), 5, [r * 1.25, -r * 0.75], [r * 0.6, -r * 0.3], own(ripe ? '#6d4c30' : '#7f8f45'), own(ripe ? '#8a6540' : '#a08a4c'));
    for (let i = 0, m = B.n(6, 0); i < m; i++) { const q = handRing(d, i / 6 * TAU + rnd(), 0.25 + 1.1 * rnd()); handSheet(B.pig, add(c, mul(d, r * (1.3 + 0.6 * rnd()))), q.t, q.n, { len: r * (1.7 + 1.1 * rnd()), wid: r * 1.15, rows: 3, cols: 1, bend: [0.6 * (rnd() - 0.5), 2.2 * (rnd() - 0.5)], twist: (x) => 2 * (rnd() - 0.5) * x, profile: (x) => 0.7 - 0.45 * x, col: (x) => lit(near(mix(handRgb('#7d4a2c'), handRgb('#a4683c'), x), 0.14, rnd), 0.3) }); }
  }

  function build(B, o) {
    const { rnd, H, W, stage } = o, rest = stage === 'rest', s = Math.min(1, H / 0.26), roots = 4, young = stage === 'bud' || stage === 'leaf', stems = [];
    for (let i = 0; i < roots; i++) {
      // The creeping stem, thick, ringed with old leaf bases: in the mud, unseen, while the plant is in leaf; the cold months leave it lying bare.
      const a = i * GOLD + 0.5 * rnd(), from = [Math.cos(a) * W * 0.05, 0.0005, Math.sin(a) * W * 0.05], pts = handPath(from, handDir(a, 0), handDir(a + 2.2 * (rnd() - 0.5), 0), W * (0.34 + 0.1 * rnd()), B.n(9, 2), 1).map((p, j, all) => [p[0], p[1] - 0.0043 - 0.007 * Math.max(0, 1 - 1.6 * j / (all.length - 1)), p[2]]), brown = handRgb(rest ? '#54402e' : '#6a6440'), scar = handRgb('#4c3f2b');
      if (rest) handTube(B.pig, pts, (k) => 0.0052 * s * (1 + 0.12 * Math.sin(k * 60)), B.n(7, 3), (k) => lit(mix(brown, scar, 0.5 + 0.5 * Math.sin(k * 60)), 0.1), 1);
      if (rest) { for (let j = 0, m = B.n(4, 2); j < m; j++) { const q = handAlong(pts, 0.3 + 0.7 * j / m), az = rnd() * TAU, l = 0.07 * s * (0.7 + 0.6 * rnd()); line(B.pig, handPath(q.at, handDir(az, 0.5), handDir(az, -0.05), l, 4, 0.6).map((p) => [p[0], Math.max(0.003, p[1]), p[2]]), 0.0016, 0.0009, B.n(4, 3), own('#6b5239', 0.1)); } continue; }
      const q = handAlong(pts, 0.86), az = a + 1.2 * (rnd() - 0.5), len = H * (0.68 + 0.16 * rnd()), stem = handPath(q.at, handDir(az, 1.38), handDir(az + 1, 1.5), len, B.n(6, 2), 1), top = handAlong(stem, 1);
      stems.push([stem, len]);
      if (stage === 'leaf') continue;
      // The flower stalk stands well over the leaves: a dense club, opening from below.
      const club = (stage === 'bud' ? 0.036 : 0.066) * s, seed = stage === 'seed';
      line(B.pig, stem, 0.003 * s, 0.0021 * s, B.n(7, 3), own('#93ab5a', 0.2)); line(B.pig, [top.at, add(top.at, mul(top.dir, club))], 0.002 * s, 0.001 * s, B.n(5, 3), own(seed ? '#8b8a4a' : '#9ab062', 0.2));
      const m = B.n(seed ? 26 : 19, 6), short = seed || stage === 'bud' ? 0.5 : 1;
      for (let j = 0; j < m; j++) {
        const e = j / (m - 1), k = e < 0.6 ? e * 1.13 : 0.68 + (e - 0.6) * 0.62, v = handRing(top.dir, j * GOLD + 0.3 * rnd(), 1.25 - 0.8 * k * k), l = (0.0145 - 0.0085 * k * k) * s * short, at = add(top.at, mul(top.dir, club * k)), end = add(at, mul(v.t, l)), face = unit(add(v.t, mul(top.dir, 0.25)));
        line(B.pig, [at, end], 0.0008 * s, 0.0008 * s, 3, own(seed ? '#8b8a4a' : '#a8b86c', 0.2));
        const open = e < (stage === 'bud' ? 0.2 : 0.56);
        if (seed) pod(B, end, face, 0.0039 * s * (0.85 + 0.3 * rnd()), rnd() < 0.2, rnd);
        else if (open) star(B, add(end, mul(face, 0.004 * s)), face, 0.0098 * s * (0.92 + 0.16 * rnd()), rnd), handTube(B.pig, [end, add(end, mul(face, 0.0045 * s))], (e) => (0.0012 + 0.0008 * e) * s, B.n(5, 3), own('#d9d9b0', 0.4), 0);
        else bud(B, end, face, 0.0062 * s * (1.05 - 0.35 * e), 0.55 + 0.45 * rnd(), rnd);
      }
    }
    if (rest) return;
    // The leaves come up one by one all over the mat, in a sunflower's order by where each one's top stands, on stalks a little aslant.
    for (let j = 0, n = B.n(25, 14); j < n; j++) {
      const r = 0.42 * W * Math.sqrt((j + 0.5) / n), t = j * GOLD + 0.4 * (rnd() - 0.5), az = t + 2.4 * (rnd() - 0.5), lean = 0.06 + 0.24 * rnd(), tall = H * (0.36 + 0.34 * rnd()) * (young ? 0.8 : 1);
      const p = handPath([0, 0, 0], handDir(az, 1.5708 - lean * 1.5), handDir(az, 1.5708 - lean * 0.4), tall, B.n(5, 2), 1), e = p[p.length - 1]; let x = Math.cos(t) * r, z = Math.sin(t) * r, off = [9, 0, 9];
      for (const [stem, len] of stems) { const q = handAlong(stem, Math.min(1, e[1] / len)).at, u = [x - q[0], 0, z - q[2]]; if (Math.hypot(u[0], u[2]) < Math.hypot(off[0], off[2])) off = u; }
      const by = Math.hypot(off[0], off[2]), push = Math.max(0, 0.02 * s - by) / (by || 1); x += off[0] * push; z += off[2] * push;      // (none stands on a flower stalk)
      const stalk = p.map((q) => [q[0] + x - e[0], q[1], q[2] + z - e[2]]), face = handDir(az, 1.5708 - lean * 0.8);
      handTube(B.pig, stalk, (k) => (k < 0.25 ? 0.0036 - 0.0068 * k : 0.0019) * s, B.n(6, 3), own(j % 3 ? '#8fae58' : '#a3966a', 0.25), 0);
      leaf(B, stalk[stalk.length - 1], face, stage === 'leaf' ? rnd() * TAU : spare(face, off, 0.1 * s, rnd() * TAU), (0.06 + 0.018 * rnd()) * s * (young ? 0.82 : 1), young ? 0.35 + 0.35 * rnd() : 0.42 * rnd(), 0.88 + 0.24 * rnd(), rnd);
    }
  }
  const stage = (p, month) => {
    if (typeof diedBack === 'function' && diedBack(p, month)) return 'rest';
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    const ph = handPhase(month, p.bloom_start || 5, p.bloom_end || 6);
    return ph < 0 ? 'leaf' : ph < 0.5 ? 'bud' : ph <= 1 ? 'flower' : 'seed';
  };
  HAND_MODELS['menyanthes trifoliata'] = {
    key: 'menyanthes trifoliata', variants: 2, leaf: '#649a37', stage: stage, rises: { leaf: true }, card: { texel: 0.0016 }, build: build,
  };
})();

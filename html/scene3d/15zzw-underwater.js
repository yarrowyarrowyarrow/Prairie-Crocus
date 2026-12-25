// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// Plants made by hand (V4.96, F369): three that grow in the water. A pond here is an opaque sheet, so what is drawn is what
// comes to the top of it: all their leaves lie in the few millimetres above it, the lowest darkest and bluest, as if through
// water (`under`), and only the flowers stand clear. They are `afloat`: whole near the eye, their own light build beyond.
// Read from iNaturalist photographs (their ids in brackets). The owner has reviewed none of them.
//
// SPIKED WATER-MILFOIL (Myriophyllum sibiricum), 0.75 m across.
// * Long shoots like foxtails, olive to brown-red, crowded and bright at the tip (570827090, 131762229), ringed with fours of
//   feathers 3 cm long, each a rib with some seven pairs of threads (274883604).
// * Spikes 5 to 9 cm tall stand out of the weed (46868956, 543119143), red-stemmed: dark red buds at the top, yellow stamens
//   under them, whitish nutlets below in rings with gaps between (178111355, 178111347); brown in fruit (181288546).
//
// SAGO PONDWEED (Stuckenia pectinata), 0.75 m across.
// * Threads a millimetre wide and 5 to 14 cm long (4979526, in the hand), hundreds of them, all lying the way the water runs in
//   overlapping fans (131252565, 68670400), olive to gold (150019714).
// * Its spikes lie on the top: four or five rings of brown beads apart from each other on a pinkish thread (32910457, 580664402).
//
// COMMON BLADDERWORT (Utricularia vulgaris), 0.75 m across. It has no root.
// * Stems like feather boas, their leaves forked and forked again into hairs (275643285, 82745209), and among the hairs the
//   traps: black, or green when young, 2 to 3 mm (558451442, 82745209).
// * The flower stalk is stout, tan to red-brown, 10 to 13 cm tall here (15 to 20 in 200929285; the catalogue's height is 10 cm)
//   with five to seven flowers near its top, the older stalks turned down with a round pod (17661262). The flower is 1.6 cm,
//   yellow, two-lipped: a small lip that stands, a broad one below with a swelling at the throat streaked red-brown, a spur
//   beneath (409748434, 23261039).
//
// Estimates: how many shoots come to the top of a plant's room, how deep each lies, how many traps are black.
(function () {
  const add = _hdAdd, sub = _hdSub, mul = _hdMul, unit = _hdUnit, lit = handLit, mix = handMix, TAU = 6.2832, GOLD = 2.39996;
  const own = (h, through) => lit(handRgb(h), through == null ? 0.15 : through), flat = (az) => [Math.cos(az), 0, Math.sin(az)];
  const line = (part, pts, r0, r1, sides, c) => handTube(part, pts, (k) => r0 + (r1 - r0) * k, sides, c, 0);

  // ── threads on the water ─────────────────────────────────────────────────
  // All of this lies in the few millimetres over the pond's sheet, and what lies lowest is the darkest and the bluest: seen through water.
  const DEEP = 0.0085;
  const under = (tint, y) => { const d = 0.34 + 0.66 * Math.min(1, y / DEEP); return [tint[0] * d * (0.72 + 0.28 * d), tint[1] * d, tint[2] * (0.35 + 0.65 * d)]; };
  // One thread, a ribbon along `pts` with its face up.
  function thread(P, pts, w0, w1, c0, c1) {
    const b = P.pos.length / 3, n = pts.length;
    for (let i = 0; i < n; i++) {
      const d = sub(pts[Math.min(n - 1, i + 1)], pts[Math.max(0, i - 1)]), l = Math.hypot(d[0], d[2]) || 1, k = i / (n - 1), w = (w0 + (w1 - w0) * k) / 2, s = [-d[2] / l * w, 0, d[0] / l * w], c = mix(c0, c1, k);
      _hdVert(P, sub(pts[i], s), c, 9, 0); _hdVert(P, add(pts[i], s), c, 9, 0);
    }
    for (let i = 0; i < n - 1; i++) { const a = b + 2 * i; P.idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
  }
  // The finest of them: one triangle from its foot to its point.
  function hair(P, p, q, w, c0, c1) {
    const d = sub(q, p), l = Math.hypot(d[0], d[2]) || 1, s = [-d[2] / l * w / 2, 0, d[0] / l * w / 2], b = P.pos.length / 3;
    _hdVert(P, sub(p, s), c0, 9, 0); _hdVert(P, add(p, s), c0, 9, 0); _hdVert(P, q, c1, 9, 0); P.idx.push(b, b + 1, b + 2);
  }
  // A stem that wanders over the water from `from`, at height `y`.
  function drift(from, az, len, wander, n, y, rnd) {
    const pts = [[from[0], -0.004, from[2]]]; let a = az; const w = wander * (rnd() < 0.5 ? -1 : 1), ph = rnd() * 6;
    for (let i = 1; i <= n; i++) { a += w * Math.sin(ph + 3.4 * i / n) / n * 2; const p = pts[i - 1], s = len / n; pts.push([p[0] + Math.cos(a) * s, i === 1 ? 0.001 : Math.max(0.0008, y * (0.8 + 0.4 * Math.sin(ph + 5 * i / n))), p[2] + Math.sin(a) * s]); }
    return pts;
  }

  // The `i`th of `n` such stems, by where its middle is, so that they lie all over the patch and every way.
  function strewn(i, n, R, len, wander, steps, y, rnd) {
    const r = R * 0.84 * Math.sqrt((i + 0.35) / n), a = i * GOLD + 0.4 * rnd(), az = a + 1.3 + i * 1.9 + 0.8 * rnd();
    return drift([Math.cos(a) * r - Math.cos(az) * len * 0.5, 0, Math.sin(a) * r - Math.sin(az) * len * 0.5], az, len, wander, steps, y, rnd);
  }

  // ── The water-milfoil ────────────────────────────────────────────────────
  // A feather: a rib, and hairs in pairs along it, each pair shorter than the last.
  function feather(B, p, az, l, tint, y, rnd) {
    const P = B.leaf, curl = 0.7 * (rnd() - 0.5), tip = [p[0] + Math.cos(az + curl * 0.5) * l, y * 0.9 + 0.0008, p[2] + Math.sin(az + curl * 0.5) * l], c = under(tint, y), c2 = under(mul(tint, 1.18), y);
    if (!B.whole()) { hair(P, p, tip, l * 0.4, mul(c, 0.95), c2); return; }
    const mid = [p[0] + Math.cos(az) * l * 0.5, y, p[2] + Math.sin(az) * l * 0.5], pairs = 7;
    thread(P, [p, mid, tip], 0.0009, 0.0004, c, c2);
    for (let i = 0; i < pairs; i++) {
      const k = 0.14 + 0.8 * i / pairs, a = k < 0.5 ? az : az + curl, q = k < 0.5 ? _hdLerp(p, mid, 2 * k) : _hdLerp(mid, tip, 2 * k - 1), m = l * (0.5 - 0.36 * k) * (0.85 + 0.3 * rnd());
      for (const s of [1, -1]) { const e = a + s * (0.85 + 0.2 * rnd() - 0.25 * k); hair(P, q, [q[0] + Math.cos(e) * m, Math.max(0.0008, y + 0.0022 * (rnd() - 0.4)), q[2] + Math.sin(e) * m], 0.00085, c, c2); }
    }
  }
  // Its spike stands out of the water: red buds shut at the top, then yellow stamens, then pale nutlets, in rings on a red stem.
  function spike(B, foot, az, len, stage, rnd) {
    const pts = handPath(foot, handDir(az, 1.0 - 0.5 * rnd()), handDir(az + rnd() - 0.5, 1.45 - 0.3 * rnd()), len, B.n(8, 2), 0.7), seed = stage === 'seed', red = handRgb('#a24a38'), pale = handRgb('#a88a4a');
    handTube(B.pig, pts, (k) => 0.00095 - 0.0003 * k, B.n(6, 3), (k) => lit(mix(pale, red, 0.35 + 0.65 * k), 0.25), 1);
    const rings = B.n(Math.round(len * 0.86 / 0.0052), 6);
    for (let i = 0; i < rings; i++) {
      const k = 0.14 + 0.86 * i / (rings - 1), q = handAlong(pts, k), bud = !seed && k > (stage === 'flower' ? 0.72 : 0.84), out = !seed && !bud && k > (stage === 'flower' ? 0.42 : 0.6), turn = i * 0.785;
      for (let j = 0; j < 4; j++) {
        const v = handRing(q.dir, turn + j / 4 * TAU, bud ? 0.8 : 1.25), at = add(q.at, mul(v.r, bud ? 0.0004 : 0.0006)), t = 0.85 + 0.3 * rnd();
        if (!B.whole()) { if (j % 2 === 0) handStar(B.pig, add(at, mul(v.r, 0.0008)), v.r, 0, 3, [0.0036, 0], null, own(bud ? '#c23b34' : out ? '#dcc558' : seed ? '#7d6238' : '#dcc9a6', 0.3), own(bud ? '#9c2a2c' : '#a88a5a', 0.3)); continue; }
        if (bud) handLathe(B.pig, at, v.t, handEgg((0.0036 - 0.006 * Math.max(0, k - 0.86)), 0.0014, 3, 1, 0.5), 6, (e) => lit(mul(mix(handRgb('#7d2a2c'), handRgb('#b8403c'), e), t), 0.35));
        else if (out) { handPod(B.pig, at, v.t, 0.0022, 0.0009, 0.5, own('#8f8a45', 0.3), own('#b3ad58', 0.3), own('#b3ad58', 0.3)); for (let a = 0; a < 5; a++) { const w = handRing(v.t, a / 5 * TAU + 0.4, 0.5 + 0.35 * rnd()); handSliver(B.pig, at, w.t, w.n, 0.0026, 0.0003, 0, own('#e9e2b0', 0.5), own('#e9e2b0', 0.5)); handKite(B.pig, add(at, mul(w.t, 0.0021)), w.t, w.r, 0.0019, 0.0011, 0.5, own('#e6cf4e', 0.45), own('#d9bb3e', 0.45)); } }
        else handLathe(B.pig, at, v.t, handEgg(0.0029, 0.0014, 3, 1, 0.5), 6, (e) => lit(mul(seed ? mix(handRgb('#6d5230'), handRgb('#8f7340'), e) : mix(handRgb('#b9a06a'), handRgb('#efdfc6'), e), t), 0.25));
      }
    }
  }
  function milfoil(B, o) {
    const { rnd, W, H, stage } = o, s = Math.min(1, W / 0.6), rest = stage === 'rest', R = W * 0.42, stems = rest ? 5 : 28, tips = [];
    for (let i = 0; i < stems; i++) {
      const y = 0.002 + (DEEP - 0.0025) * ((i * 0.618) % 1), len = R * (0.52 + 0.34 * rnd()) * (rest ? 0.6 : 1), pts = strewn(i, stems, R, len, 0.8, 10, y, rnd);
      const red = own(rest ? '#4e4030' : i % 3 ? '#8a7a45' : '#8f5a42', 0.15), brown = rnd() < 0.36, tone = 0.85 + 0.3 * rnd(), tint = rest ? [0.55, 0.42, 0.34] : brown ? [1.25 * tone, 0.86 * tone, 0.7 * tone] : [0.98 * tone, tone, 0.92 * tone];
      handTube(B.pig, pts, (k) => (0.0015 - 0.0007 * k) * s, B.n(6, 3), (k) => lit(mix(mul(red, 0.6), red, k), 0.15), 1);
      let at = 0.02, w = 0;
      while (at < len) {
        const k = at / len, q = handAlong(pts, k), az = Math.atan2(q.dir[2], q.dir[0]), l = 0.028 * s * Math.min(1, 0.35 + 3 * (1 - k)) * (rest ? 0.6 : 0.85 + 0.3 * rnd());
        for (let j = 0; j < 4; j++) feather(B, q.at, az + (j % 2 ? 1 : -1) * ((j < 2 ? 1.45 : 0.72) - 0.35 * k) + 0.4 * (rnd() - 0.5), l * (j < 2 ? 1 : 0.86), tint, Math.min(DEEP, y * (0.7 + 0.6 * rnd())), rnd);
        at += (0.0178 - 0.0105 * k * k) * (rest ? 2.2 : 1) * s; w++;
      }
      tips.push(pts);
    }
    if (rest || stage === 'leaf') return;
    for (let i = 0, n = stage === 'full' ? 12 : 9; i < n; i++) {
      const q = handAlong(tips[i % stems], 0.3 + 0.62 * ((i * 0.7549 + 0.2) % 1));
      spike(B, [q.at[0], 0, q.at[2]], Math.atan2(q.dir[2], q.dir[0]) + rnd() - 0.5, Math.min(H * 0.4, (0.052 + 0.04 * rnd()) * s), stage, rnd);
    }
  }

  // ── The Sago pondweed ────────────────────────────────────────────────────
  // All of it lies the way the water runs, tuft over tuft of threads, like hair that has been combed.
  function comb(B, foot, az, n, long, tint, y, rnd) {
    const P = B.leaf, steps = B.n(6, 2), bow = 0.5 * (rnd() - 0.5);
    for (let i = 0; i < n; i++) {
      const e = (i % 2 ? 1 : -1) * (0.25 + 0.75 * rnd()), a0 = az + e * 0.62, l = long * (0.45 + 0.65 * rnd()), back = (i + rnd()) / n * long * 1.05, h = Math.max(0.0009, y + 0.0028 * (rnd() - 0.5)), pts = [], c = under(mul(tint, 0.8 + 0.4 * rnd()), h), turn = -e * 0.5 + bow + 0.45 * (rnd() - 0.5);
      let p = [foot[0] + Math.cos(az) * back - Math.sin(az) * e * 0.006, h, foot[2] + Math.sin(az) * back + Math.cos(az) * e * 0.006];
      for (let j = 0; j <= steps; j++) { pts.push(p); const a = a0 + turn * (j + 0.5) / steps; p = [p[0] + Math.cos(a) * l / steps, h * (1 - 0.3 * (j + 1) / steps) + 0.0004, p[2] + Math.sin(a) * l / steps]; }
      thread(P, pts, B.whole() ? 0.00115 : 0.0027, B.whole() ? 0.0005 : 0.0012, mul(c, 0.9), mul(c, 1.12));
    }
  }
  // A spike of beads, in rings that stand apart, at the end of a thread.
  function beads(B, foot, az, s, stage, rnd) {
    const seed = stage === 'seed', pts = handPath(foot, handDir(az, 0.55 + 0.3 * rnd()), handDir(az + 0.8 * (rnd() - 0.5), -0.1 - 0.5 * rnd()), 0.07 * s, B.n(10, 3), 1), c = own('#a9804a', 0.25), rings = B.n(4, 3);
    line(B.pig, pts.map((p) => [p[0], Math.max(0.001, p[1]), p[2]]), 0.0009 * s, 0.0007 * s, B.n(5, 3), c);
    for (let i = 0; i < rings; i++) {
      const q = handAlong(pts, 0.46 + 0.54 * i / (rings - 1)), m = B.n(6, 3); q.at[1] = Math.max(0.0022, q.at[1]);
      for (let j = 0; j < m; j++) {
        const v = handRing(q.dir, j / m * TAU + i, 1.35), r = (seed ? 0.0013 : 0.00105) * s, at = add(q.at, mul(v.r, r * 0.6)), t = 0.8 + 0.4 * rnd();
        handLathe(B.pig, at, v.t, handEgg(r * 2.1, r * (B.whole() ? 1 : 1.3), 4, 1, 0.5), B.n(6, 3), (k) => lit(mul(mix(handRgb(seed ? '#5f4326' : '#7a5230'), handRgb(seed ? '#8b6a3c' : '#b48a66'), k), t), 0.2));
        if (B.whole() && !seed) handStar(B.pig, add(at, mul(v.t, r * 2)), v.t, 0, 4, [r * 0.8, 0], null, own('#e8d8c4', 0.4), own('#d8c0a4', 0.4));
      }
    }
  }
  function pondweed(B, o) {
    const { rnd, W, H, stage } = o, s = Math.min(1, W / 0.65), rest = stage === 'rest', way = 0.35 + 0.5 * rnd(), T = flat(way), N = [-T[2], 0, T[0]], tufts = rest ? 12 : B.n(100, 62), heads = [];
    for (let i = 0; i < tufts; i++) {
      // The lowest first, up the water; a long patch, ragged at its end.
      const u = (i * 0.618 + 0.3) % 1, v = 2 * ((i * 0.7549 + 0.1) % 1) - 1, side = v * (0.36 + 0.08 * Math.sin(5 * u)) * (1 - 0.3 * u * u), along = -0.58 + 0.88 * u + 0.05 * rnd(), foot = add(mul(T, along * W * 0.78), mul(N, side * W * 0.82)), y = 0.0014 + (DEEP - 0.002) * (i / tufts), k = rnd();
      const tint = rest ? [0.8, 0.58, 0.42] : k < 0.34 ? [1.3, 0.98, 0.55] : k < 0.56 ? [0.7, 0.74, 0.55] : [0.96, 0.98, 0.66], az = way + 0.3 * Math.sin(3 * along + 2 * v) + 0.75 * (rnd() - 0.5);
      comb(B, foot, az, rest ? B.n(10, 5) : B.n(17, 7), 0.112 * s * (0.75 + 0.5 * rnd()), tint, y, rnd);
      const st = drift(foot, az, 0.115 * s, 0.25, 4, y, rnd); if (B.whole()) thread(B.leaf, st, 0.0018, 0.001, under([0.9, 0.86, 0.6], y), under([1, 1, 0.7], y));
      heads.push(st);
    }
    if (rest || stage === 'leaf') return;
    for (let i = 0, n = stage === 'flower' ? 8 : 12; i < n; i++) { const st = heads[(i * 23 + 11) % tufts], q = handAlong(st, 0.9); beads(B, [q.at[0], 0.002, q.at[2]], way + 1.4 * (rnd() - 0.5), s, stage, rnd); }
  }

  // ── The bladderwort ──────────────────────────────────────────────────────
  // A leaf that forks and forks again into hairs, with traps on it like black beads.
  const TRAPS = { dark: [own('#2b2f34', 0.05), own('#565e5e', 0.05)], green: [own('#7f9a4a', 0.35), own('#a8b86a', 0.35)] };
  function forked(B, p, az, l, tint, y, traps, rnd) {
    const P = B.leaf, c = under(tint, y), c2 = under(mul(tint, 1.2), y);
    if (!B.whole()) { hair(P, p, [p[0] + Math.cos(az) * l, y, p[2] + Math.sin(az) * l], l * 0.42, mul(c, 0.9), c2); if (traps && rnd() < 0.35) handStar(B.pig, [p[0] + Math.cos(az) * l * 0.5, y + 0.0015, p[2] + Math.sin(az) * l * 0.5], [0, 1, 0], rnd() * 6, 3, [0.0024, 0], null, own('#2c3038', 0.05), own('#2c3038', 0.05)); return; }
    for (const s of [0.42, -0.42]) {
      const a = az + s + 0.25 * (rnd() - 0.5), q = [p[0] + Math.cos(a) * l * 0.4, y, p[2] + Math.sin(a) * l * 0.4];
      hair(P, p, q, 0.0009, c, c);
      for (let i = 0; i < 4; i++) {
        const e = a + (i - 1.5) * 0.44 + 0.25 * (rnd() - 0.5), m = l * (0.62 - 0.07 * Math.abs(i - 1.5)) * (0.75 + 0.4 * rnd()), t = [q[0] + Math.cos(e) * m, Math.max(0.0008, y + 0.003 * (rnd() - 0.4)), q[2] + Math.sin(e) * m];
        hair(P, q, t, 0.0008, c, c2);
        const f = _hdLerp(q, t, 0.45), g = e + (i % 2 ? 0.7 : -0.7); hair(P, f, [f[0] + Math.cos(g) * m * 0.4, f[1], f[2] + Math.sin(g) * m * 0.4], 0.0006, c, c2);
        if (traps && rnd() < 0.42) { const h = _hdLerp(q, t, 0.25 + 0.5 * rnd()), dark = rnd() < 0.6; const [t0, t1] = dark ? TRAPS.dark : TRAPS.green; handPod(B.pig, [h[0], Math.max(0.0012, h[1]), h[2]], unit([Math.cos(e), 0.25, Math.sin(e)]), 0.0026, 0.0011, 0.55, t0, t1, t0); }
      }
    }
  }
  // Its flower has two lips: a small one that stands, a broad one with its sides let down and a swelling at its throat streaked
  // with red, and a spur that comes forward beneath.
  function lips(B, c, fwd, up, r, rnd) {
    const Y = handRgb('#fbd216'), Y2 = handRgb('#ffe640'), O = handRgb('#eda51c'), R = handRgb('#a8541c');
    const fan = (x) => (x < 0.55 ? 0.42 + 0.58 * Math.sin(1.5708 * x / 0.55) : Math.sqrt(Math.max(0.08, 1 - Math.pow((x - 0.55) / 0.45, 2.3))));
    handSheet(B.pig, add(c, mul(up, -r * 0.1)), unit(add(fwd, mul(up, -0.35))), up, { len: r * 1.3, wid: r * 2.0, rows: B.n(8, 2), cols: B.n(10, 2), profile: fan, cup: -0.75, bend: [0.15, -0.55], wave: { amp: 0.07, k: 1.6, ph: rnd() * 6 }, col: (x, u) => lit(mix(Y2, Y, Math.abs(u)), 0.55), back: () => mix(Y, O, 0.15) });
    handSheet(B.pig, add(c, mul(up, r * 0.12)), unit(add(up, mul(fwd, 0.22))), mul(fwd, 1), { len: r * 1.25, wid: r * 1.5, rows: B.n(6, 2), cols: B.n(6, 2), profile: fan, cup: 0.35, bend: [0.35, -0.3], wave: { amp: 0.05, k: 1, ph: rnd() * 6 }, col: (x) => lit(mix(Y, Y2, x), 0.55), back: () => mix(Y, O, 0.12) });
    if (!B.whole()) return;
    handSheet(B.pig, add(c, mul(up, r * 0.04)), unit(add(fwd, mul(up, 0.5))), up, { len: r * 0.95, wid: r * 1.0, rows: 7, cols: 8, cup: -1.2, bend: [0.35, -1.5], profile: handOutline(0.45, 0.6, 0.5, 1), col: (x, u) => lit(mix(mix(Y, O, 0.3 + 0.3 * x), R, Math.round((u + 1) * 4) % 2 && x > 0.2 && x < 0.8 ? 0.35 : 0), 0.45), back: () => Y });
    line(B.pig, handPath(add(c, mul(up, -r * 0.18)), unit(add(mul(up, -1), mul(fwd, 0.15))), unit(add(fwd, mul(up, -0.25))), r * 0.9, 5, 1), r * 0.17, r * 0.05, 7, own('#d99a24', 0.4));
    for (const s of [1, -1]) handSheet(B.pig, add(c, mul(fwd, -r * 0.12)), unit(add(mul(up, s), mul(fwd, 0.5))), mul(fwd, s), { len: r * 0.42, wid: r * 0.4, rows: 3, cols: 2, cup: 0.6, bend: [0, 0.4], profile: handOutline(0.4, 0.6, 0.8, 1), col: () => own('#8a4a34', 0.2) });
  }
  function scape(B, foot, az, tall, stage, s, rnd) {
    const pts = handPath(foot, handDir(az, 1.36), handDir(az + 0.6, 1.5), tall, B.n(7, 2), 1), stem = handRgb(rnd() < 0.5 ? '#94583c' : '#b98a5e'), n = 5 + Math.round(2 * rnd()), late = stage === 'late';
    handTube(B.pig, pts, (k) => (0.0018 - 0.0005 * k) * s, B.n(8, 3), () => lit(stem, 0.2), 1);
    for (let i = 0; i < n; i++) {
      const k = 0.5 + 0.5 * i / (n - 1), q = handAlong(pts, k), a = az + i * GOLD + 0.4 * rnd(), old = i < (late ? n - 2 : stage === 'full' ? 2 : 0), shut = !late && i > n - 3, out = flat(a), l = (0.0125 - 0.004 * k) * s;
      if (old) {                                             // past: the stalk turns down, a round pod in its cup
        const e = handPath(q.at, unit(add(out, [0, 0.4, 0])), unit(add(out, [0, -1.6, 0])), l * 1.1, B.n(5, 2), 1), w = handAlong(e, 1);
        line(B.pig, e, 0.0007 * s, 0.0007 * s, B.n(5, 3), lit(stem, 0.2)); handLathe(B.pig, w.at, w.dir, handEgg(0.0044 * s, 0.0018 * s, B.n(5, 3), 1, 0.5), B.n(8, 3), (x) => lit(mix(handRgb('#8a4a34'), handRgb('#a98a4c'), x), 0.2)); continue;
      }
      const e = handPath(q.at, unit(add(out, [0, 1.1, 0])), unit(add(out, [0, shut ? 1 : 0.35, 0])), l * (shut ? 0.6 : 1), B.n(5, 2), 1), w = handAlong(e, 1);
      line(B.pig, e, 0.0008 * s, 0.0007 * s, B.n(5, 3), lit(stem, 0.2));
      if (shut) handLathe(B.pig, w.at, w.dir, handEgg(0.0058 * s, 0.0021 * s, B.n(6, 3), 1.1, 0.55), B.n(8, 4), (x) => lit(mix(handRgb('#7d5a34'), handRgb('#e9bb2c'), Math.min(1, 0.1 + 1.3 * x)), 0.3));
      else lips(B, w.at, out, [0, 1, 0], 0.0086 * s * (0.9 + 0.2 * rnd()), rnd);
    }
  }
  function bladderwort(B, o) {
    const { rnd, W, H, stage } = o, s = Math.min(1, W / 0.6), rest = stage === 'rest', R = W * 0.44, stems = rest ? 3 : 14, runs = [];
    for (let i = 0; i < stems; i++) {
      const y = 0.002 + (DEEP - 0.0025) * ((i * 0.618) % 1), len = R * (0.62 + 0.36 * rnd()) * (rest ? 0.5 : 1), pts = strewn(i, stems, R, len, 1.6, 12, y, rnd), tone = 0.85 + 0.3 * rnd(), tint = rest ? [0.7, 0.55, 0.45] : rnd() < 0.35 ? [1.3 * tone, 0.95 * tone, 0.75 * tone] : [tone, tone, 0.9 * tone];
      handTube(B.pig, pts, (k) => (0.0012 - 0.0005 * k) * s, B.n(5, 3), own(i % 3 ? '#8f8a4c' : '#9a6a44', 0.2), 1); runs.push(pts);
      const n = Math.round(len / (rest ? 0.016 : 0.0085) / s);
      for (let j = 0; j < n; j++) {
        const k = (j + 0.5) / n, q = handAlong(pts, k), az = Math.atan2(q.dir[2], q.dir[0]), l = 0.027 * s * Math.min(1, 0.3 + 3.2 * (1 - k)) * (rest ? 0.5 : 0.8 + 0.4 * rnd());
        for (const side of [1, -1]) forked(B, q.at, az + side * (1.25 - 0.45 * k) + 0.4 * (rnd() - 0.5), l, tint, Math.min(DEEP, y * (0.7 + 0.6 * rnd())), !rest && k < 0.92, rnd);
      }
    }
    if (rest || stage === 'leaf' || stage === 'seed') return;
    for (let i = 0, n = stage === 'full' ? 7 : 5; i < n; i++) { const q = handAlong(runs[(i * 2 + 1) % stems], 0.15 + 0.6 * ((i * 0.7549 + 0.4) % 1)); scape(B, [q.at[0], 0, q.at[2]], i * GOLD, Math.min(H * 1.28, (0.105 + 0.03 * rnd()) * s), stage, s, rnd); }
  }

  const stage = (start, end) => (p, month) => {
    if (typeof diedBack === 'function' && diedBack(p, month)) return 'rest';
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    const ph = handPhase(month, p.bloom_start || start, p.bloom_end || end);
    return ph < 0 ? 'leaf' : ph < 0.3 ? 'flower' : ph < 0.9 ? 'full' : ph <= 1 ? 'late' : 'seed';
  };
  HAND_MODELS['myriophyllum sibiricum'] = { key: 'myriophyllum sibiricum', variants: 2, leaf: '#889046', under: ['#8a9a62', 0.4], skin: 'glossy', afloat: true, stage: stage(6, 8), build: milfoil };
  HAND_MODELS['stuckenia pectinata'] = { key: 'stuckenia pectinata', variants: 2, leaf: '#88a03a', under: ['#8a9a62', 0.4], skin: 'glossy', afloat: true, stage: stage(6, 8), build: pondweed };
  HAND_MODELS['utricularia vulgaris'] = { key: 'utricularia vulgaris', variants: 2, leaf: '#8a8a46', under: ['#8a9a62', 0.4], skin: 'glossy', afloat: true, stage: stage(6, 8), build: bladderwort };
})();

// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// Plants made by hand (V5.01, F369): two of the aspen wood's floor whose leaf is a whole canopy of leaflets. Read from
// iNaturalist photographs (their ids in brackets). The owner has reviewed neither.
//
// RED BANEBERRY (Actaea rubra), 0.9 m tall and as wide.
// * Many stems from one crown, their big leaves one above the next from the ground to just under the flowers, so the plant
//   is a mound of leaflets (696856166, 41899040). A leaf is three parts, each of three leaflets, 5 to 8 cm long and two
//   thirds as broad, cut into pointed lobes with coarse teeth, the end one in three; the veins sunk (211148792, 732572175,
//   41899035). Yellow-green in May, a deep blue-green by August (296658695).
// * One white brush of flowers a stem, 4 to 5 cm long and nearly as wide, on a bare stalk just over the leaves: mostly
//   threads (404222685, 392667941).
// * Then thirty or so berries, each on a thin stalk that stands straight out: green ovals on purple stalks (41899028), and
//   by August glossy red with a dark line down one side and a dark spot on the end, 8 to 10 mm (250490315, 296658695,
//   8801536).
//
// WILD SARSAPARILLA (Aralia nudicaulis), 0.4 m tall and 0.6 across.
// * One long-stalked leaf from the ground, three arms at its top, each with three to five oval leaflets 7 to 12 cm long,
//   fine-toothed, all lying in one level (334791, 677169040, 415940536). A patch is a few of these. The young leaf is
//   bronze, drooping, its veins puckered (197429284); it is yellow in September, or purple first (740138125, 151109116).
// * The flowers stand apart and lower, on a stalk of their own from the ground: two to seven, mostly three, round heads
//   4 to 5 cm across of some seventy greenish-white flowers, each on a thread, their stamens standing out (209146370,
//   79372359, 391887753, 624415726).
// * Then purple-black berries, 6 to 7 mm, a crown of points on each (539890885, 112488).
// * In winter a short ringed stump with a pointed bud (13597032).
//
// Estimates: how many stems of the baneberry a grown plant has, how many leaves of the sarsaparilla stand in 60 cm.
(function () {
  const add = _hdAdd, sub = _hdSub, mul = _hdMul, unit = _hdUnit, lit = handLit, mix = handMix, TAU = 6.2832, GOLD = 2.39996;
  const C = {}, hex = (h) => C[h] || (C[h] = handRgb(h)), own = (h, through) => lit(hex(h), through == null ? 0.15 : through);
  const near = (c, by, rnd) => mul(c, 1 - by + 2 * by * rnd());
  // An oval, round at both ends.
  const oval = (L, R, n) => Array.from({ length: n + 1 }, (_, i) => [L * 0.5 * (1 - Math.cos(Math.PI * i / n)), R * Math.sin(Math.PI * i / n)]);
  const line = (part, pts, r0, r1, sides, c) => handTube(part, pts, (k) => r0 + (r1 - r0) * k, sides, c, 0);

  // ── Red Baneberry ──────────────────────────────────────────────────────────
  // A leaflet: half its outline from the tip round to the stalk, as [across, along] of its length. The end one is cut into
  // three, a side one is lopsided and cut once on its outer side.
  const END = [[0, 1], [0.035, 0.925], [0.08, 0.905], [0.08, 0.845], [0.128, 0.825], [0.122, 0.765], [0.168, 0.74], [0.158, 0.68], [0.2, 0.655], [0.19, 0.585], [0.245, 0.645], [0.3, 0.7], [0.305, 0.635], [0.355, 0.63], [0.345, 0.565], [0.395, 0.545], [0.372, 0.48], [0.405, 0.44], [0.365, 0.385], [0.385, 0.335], [0.325, 0.28], [0.315, 0.21], [0.21, 0.11], [0.085, 0.035], [0, 0]];
  const SIDE = [[0, 1], [0.04, 0.92], [0.09, 0.9], [0.09, 0.835], [0.14, 0.81], [0.135, 0.745], [0.185, 0.715], [0.175, 0.65], [0.225, 0.615], [0.212, 0.55], [0.262, 0.51], [0.245, 0.445], [0.29, 0.4], [0.268, 0.335], [0.3, 0.285], [0.265, 0.22], [0.2, 0.12], [0.08, 0.035], [0, 0]];
  const PLAIN = [[0, 1], [0.13, 0.8], [0.3, 0.6], [0.34, 0.36], [0.2, 0.12], [0, 0]];
  function leaflet(B, at, dir, up, len, kind, tint, rnd, sag) {
    const whole = B.whole(), broad = whole ? (kind ? 1.24 : 1.08) : 1.1, out = (whole ? (kind ? SIDE : END) : PLAIN).map(([x, y], i) => [x * len * broad * (0.94 + 0.12 * rnd()), y * len * (i && whole ? 0.985 + 0.03 * rnd() : 1)]), n = out.length, ph = rnd() * 6, fold = 0.3 + 0.1 * rnd();
    // Laid from a point a third of the way along, so that every tooth has a triangle of its own and none crosses another.
    const mid = add(at, mul(dir, 0.4 * len)), side = unit(_hdCross(up, dir)), face = _hdCross(dir, side), P = B.leaf, rise = (x, y) => { const f = y / len + 0.4, a = Math.abs(x) / len; return len * (fold * a - 0.55 * a * a - (0.18 + sag) * f * f + 0.018 * Math.sin(ph + f * 13 + (x > 0 ? 1.6 : 0)) * Math.min(1, a * 9)); };
    const put = (x, y, t) => _hdVert(P, add(add(mid, mul(side, x)), add(mul(dir, y - 0.4 * len), mul(face, rise(x, y - 0.4 * len)))), t, Math.min(1, Math.abs(x) / (0.4 * len)) * (x < 0 ? -1 : 1), y / len);
    for (const s of [-1, 1]) {
      const base = P.pos.length / 3, rings = 1;
      put(0, 0.4 * len, mul(tint, 0.96));
      for (let r = 1; r <= rings; r++) for (let j = 0; j < n; j++) { const k = r / rings, [x, y] = out[j]; put(s * x * k, 0.4 * len + (y - 0.4 * len) * k, mul(tint, 0.94 + 0.12 * k + (j % 2 ? 0.03 : 0))); }
      for (let j = 0; j + 1 < n; j++) for (let r = 0; r < rings; r++) {
        const a = r ? base + 1 + (r - 1) * n + j : base, b = r ? a + 1 : base, c = base + 1 + r * n + j, d = c + 1;
        if (s > 0) { P.idx.push(a, c, d); if (r) P.idx.push(a, d, b); } else { P.idx.push(a, d, c); if (r) P.idx.push(a, b, d); }
      }
    }
  }
  function tier(B, at, dir, up, L, hue, old, rnd) {
    // One leaf: three arms, and at the end of each three broad cut leaflets whose edges touch, all near one level.
    const side = unit(_hdCross(up, dir)), shade = () => { const o = old * rnd(), k = 0.92 + 0.16 * rnd(); return [hue[0] * k * (1 + 0.95 * o), hue[1] * k * (1 + 0.22 * o), hue[2] * k * (1 - 0.35 * o)]; };
    const arm = (from, d, len, five) => {
      const e = add(from, mul(d, len)), s2 = unit(_hdCross(up, d)), droop = 0.1 + 0.16 * rnd();
      handTube(B.leaf, [from, add(_hdLerp(from, e, 0.5), mul(up, 0.03 * len)), e], (k) => 0.0011 - 0.0004 * k, B.n(5, 3), [1.05, 1.02, 0.85], 0);
      const put = (at2, dd, l, kind) => { const flat = unit(add(dd, mul(up, 0.12 * (rnd() - 0.5) - 0.04))), foot = add(at2, mul(flat, 0.05 * l)); leaflet(B, foot, flat, unit(add(up, mul(s2, 0.24 * (rnd() - 0.5)))), l, kind, shade(), rnd, droop); };
      put(e, d, L * (0.37 + 0.06 * rnd()), 0);
      for (const s of [-1, 1]) put(e, unit(add(mul(d, 0.5), mul(s2, s * 0.9))), L * (0.3 + 0.06 * rnd()), 1);
      if (five) for (const s of [-1, 1]) put(_hdLerp(from, e, 0.48), unit(add(mul(d, 0.42), mul(s2, s * 0.95))), L * (0.25 + 0.05 * rnd()), 1);
    };
    arm(at, unit(add(dir, mul(up, 0.05))), L * 0.5, true);
    for (const s of [-1, 1]) arm(at, unit(add(mul(dir, 0.36), mul(side, s * 0.95))), L * 0.4, false);
  }
  function baneberry(B, o) {
    const { rnd, H, W, stage } = o, stems = B.n(10, 4), s = Math.min(1.1, H / 0.9), dead = stage === 'dry', spring = stage === 'leaf', old = stage === 'late' ? 0.95 : stage === 'seed' ? 0.08 : 0;
    // Bright yellow-green while it flowers, deep blue-green under its berries.
    const green = { leaf: [1.3, 1.14, 0.8], flower: [1.22, 1.1, 0.8], green: [0.74, 0.86, 0.84], seed: [0.5, 0.66, 0.74], late: [0.9, 0.95, 0.9] }[stage] || [1, 1, 1];
    for (let c = 0; c < stems; c++) {
      const a0 = c * GOLD + 0.5 * rnd(), out = c ? 0.42 + 0.2 * rnd() : 0.08, foot = [Math.cos(a0) * 0.03 * s, 0, Math.sin(a0) * 0.03 * s], tall = H * (0.76 + 0.08 * rnd()) * (spring ? 0.85 : 1) * (c > 3 ? 0.72 + 0.2 * rnd() : 1), pts = handPath(foot, handDir(a0, 1.5 - out * 0.6), handDir(a0, 1.5 - out * 0.35), tall, B.n(8, 3), 1);
      handTube(B.pig, pts, (k) => (0.0034 - 0.0017 * k) * s, B.n(7, 3), (k) => own(dead ? '#6f5a42' : k < 0.25 ? '#7a6a52' : '#79954f', 0.2), 0);
      const n = B.n(5, 3);
      for (let i = 0; !dead && i < n; i++) {
        // From the ground to just under the heads, the lowest on short stalks, half of them turned in over the middle.
        const k = [0.74, 0.52, 0.95, 0.3, 0.13][i], low = k < 0.4, q = handAlong(pts, k), az = a0 + [-0.3, 2.6, 1.2, 0.5, 3.7][i] + 0.8 * (rnd() - 0.5), el = 0.5 - 0.2 * k + 0.15 * rnd(), L = (low ? 0.2 : 0.245 - 0.075 * k) * (0.9 + 0.25 * rnd()) * s, stalk = handPath(q.at, handDir(az, el + 0.35), handDir(az, 0.22), (k < 0.2 ? 0.1 : 0.165 - 0.125 * k) * s, B.n(5, 2), 1), e = handAlong(stalk, 1), t = 0.88 + 0.24 * rnd();
        handTube(B.leaf, stalk, (x) => (0.0018 - 0.0006 * x) * s, B.n(6, 3), [1.0, 1.02, 0.85], 0);
        const dir = handDir(az, 0.06 - 0.1 * rnd());
        tier(B, e.at, dir, handDir(az, 1.63), L, mul(green, t), old, rnd);
      }
      if (spring) continue;
      const top = handAlong(pts, 1), len = (H * 0.93 - top.at[1]) * (c ? 0.42 + 0.2 * rnd() : 0.6), stem = handPath(top.at, unit(add(top.dir, [0, 0.8, 0])), [0, 1, 0], Math.max(0.055, len), B.n(6, 2), 1), purple = own(dead ? '#6d5744' : stage === 'flower' ? '#86a058' : stage === 'green' ? '#7d5a60' : stage === 'seed' ? '#7f8c4c' : '#86703f', 0.2);
      line(B.pig, stem, 0.0017 * s, 0.0011 * s, B.n(6, 3), purple);
      if (dead) { if (c % 2) husks(B, stem, s, rnd); continue; }
      if (stage === 'flower') brush(B, stem, s * (c > 3 ? 0.8 : 1), rnd); else berries(B, stem, s, stage, purple, rnd);
    }
  }
  // The flowers: a brush of white threads. Each flower is a tuft on a short stalk; the lowest open first.
  function brush(B, stem, s, rnd) {
    const n = B.n(50, 14), Lh = 0.022 * s, len = handLen(stem), white = hex('#fdfcf4'), cream = hex('#eeeacb');
    for (let i = 0; i < n; i++) {
      const k = i / (n - 1), q = handAlong(stem, 1 - Lh * (1 - k) / len), az = i * GOLD, lean = 1.95 - 1.85 * Math.pow(k, 2.3), g = handRing(q.dir, az, lean), l = (0.0158 - 0.0018 * k * k) * s * (0.88 + 0.24 * rnd()), e = add(q.at, mul(g.t, l)), threads = B.n(18, 5);
      handSliver(B.pig, q.at, g.t, _hdCross(g.t, g.n), l, 0.0011 * s, 0.0006 * s, own('#a9bc78', 0.4), own('#c8d49a', 0.4));
      for (let j = 0; j < threads; j++) {
        const r = handRing(g.t, j * GOLD + i, 0.16 + 1.25 * Math.sqrt((j + 0.4) / threads)), tl = (0.0062 + 0.0026 * rnd()) * s, sd = _hdCross(r.t, r.n);
        if (B.whole()) handKite(B.pig, e, r.t, sd, tl, 0.00095 * s, 0.9, lit(white, 0.85), lit(j % 4 ? white : cream, 0.85)); else handSliver(B.pig, e, r.t, sd, tl, 0.0018 * s, 0, lit(white, 0.85), lit(cream, 0.85));
      }
      handLathe(B.pig, sub(e, mul(g.t, 0.0004 * s)), g.t, handEgg(0.0032 * s, 0.0011 * s, 2, 0.9, 0.6), B.n(4, 3), () => own('#c9d8a0', 0.5));
      if (B.whole()) for (let j = 0; j < 4; j++) { const r = handRing(g.t, j * 1.57 + 0.4, 1.15), sd = _hdCross(r.t, r.n); handKite(B.pig, e, r.t, sd, 0.0036 * s, 0.0017 * s, 0.6, lit(white, 0.8), lit(white, 0.8)); }
    }
  }
  const handLen = (pts) => { let l = 0; for (let i = 1; i < pts.length; i++) l += _hdLen(sub(pts[i], pts[i - 1])); return l; };
  const BERRY = { green: ['#5f8a3c', '#79a24e', '#3f5a2c'], seed: ['#a5181e', '#bf2a29', '#3a0d10'], late: ['#9a171b', '#b02521', '#2e0a0c'] };
  function berries(B, stem, s, stage, purple, rnd) {
    const n = B.n(stage === 'late' ? 17 : 31, 11), Lh = (stage === 'late' ? 0.045 : 0.036) * s, len = handLen(stem), [a, b, spot] = BERRY[stage].map(hex), size = stage === 'green' ? 0.0064 : 0.0106;
    for (let i = 0; i < n; i++) {
      const k = i / (n - 1), q = handAlong(stem, Math.max(0.02, 1 - Lh * (1 - k) / len)), g = handRing(q.dir, i * GOLD + 0.3 * rnd(), 1.5 - 1.1 * Math.pow(k, 2.0) + 0.2 * (rnd() - 0.5)), l = (0.0215 - 0.0055 * k) * s * (0.84 + 0.3 * rnd()), ped = handPath(q.at, g.t, unit(add(g.t, [0, stage === 'green' ? 0.1 : -0.12, 0])), l, B.n(3, 1), 1), e = handAlong(ped, 1), L = size * s * (0.88 + 0.22 * rnd()), R = L * (stage === 'green' ? 0.35 : 0.395), seam = rnd() * TAU;
      line(B.pig, ped, 0.0005 * s, 0.00065 * s, B.n(5, 3), stage === 'green' ? purple : own(stage === 'seed' ? '#83924e' : '#93754c', 0.2));
      const tone = near(a, 0.1, rnd), top = near(b, 0.08, rnd);
      handLathe(B.pig, sub(e.at, mul(e.dir, 0.0002)), e.dir, oval(L, R, B.n(5, 3)), B.n(9, 5), (h, w) => lit(mul(mix(tone, top, 0.5 + 0.5 * h), Math.cos(w - seam) > 0.93 ? 0.72 : 1), 0.12));
      if (B.whole()) {
        // The bright window on its skin, and the dark stain where the flower was.
        const hi = unit(add([0, 1, 0.1], mul(g.r, 0.5))), c = add(e.at, mul(e.dir, L * 0.5)), r2 = handRing(hi, 0.3, 0); patch(B, add(c, mul(hi, R * 1.03)), hi, r2.r, R * 0.42, lit(mix(top, [1, 1, 1], 0.5), 0.2), 7, lit(top, 0.12));
        patch(B, add(e.at, mul(e.dir, L * 0.998)), e.dir, r2.r, 0.0008 * s, lit(spot, 0.05), 6);
      }
    }
  }
  // A small round patch: a stain of one colour, or a gleam that fades into `rim`, the skin's own.
  function patch(B, c, up, near2, rad, col, n, rim) { const P = B.pig, b = P.pos.length / 3, u = unit(sub(near2, mul(up, _hdDot(near2, up)))), v = _hdCross(up, u); _hdVert(P, c, col, 9, 0); for (let i = 0; i < n; i++) { const a = i / n * TAU; _hdVert(P, add(c, add(mul(u, Math.cos(a) * rad), mul(v, Math.sin(a) * rad))), rim || col, 9, 0); } for (let i = 0; i < n; i++) P.idx.push(b, b + 1 + i, b + 1 + (i + 1) % n); }
  function husks(B, stem, s, rnd) { const n = B.n(12, 5), len = handLen(stem); for (let i = 0; i < n; i++) { const q = handAlong(stem, 1 - 0.07 * s * (1 - i / n) / len), g = handRing(q.dir, i * GOLD, 1.1 + 0.3 * rnd()); line(B.pig, handPath(q.at, g.t, unit(add(g.t, [0, -0.5, 0])), 0.014 * s, 2, 1), 0.0006 * s, 0.0004 * s, 3, own('#6d5744', 0.2)); } }

  // ── Wild Sarsaparilla ──────────────────────────────────────────────────────
  const OVAL = (x) => Math.pow(Math.sin(Math.PI * Math.pow(x, 0.93)), 0.74) * (x > 0.78 ? 1 - 0.32 * (x - 0.78) / 0.22 : 1);
  function blade(B, at, dir, up, len, wid, tint, rnd, sag, pucker) {
    const whole = B.whole(), rows = B.n(15, 3), ph = rnd() * 6, wavy = rnd() - 0.5, at2 = handSurface(at, dir, up, { len: len, wid: wid, cup: 0.16 + 0.16 * rnd(), bend: (x) => 0.08 - (0.2 + sag) * x, twist: (x) => 0.3 * wavy * x,
      profile: (x) => OVAL(x), relief: (x, u) => pucker * Math.sin((x * 1.15 - 0.38 * Math.abs(u)) * 40) * Math.min(1, Math.abs(u) * 5) + 0.05 * Math.sin(ph + x * 7) * Math.abs(u) });
    // The rim is a clean oval; its fine teeth are too small to build, and only just roughen it.
    handSkin(B.leaf, (x, u) => at2(x, Math.abs(u) > 0.99 && whole ? u * (Math.round(x * rows) % 2 ? 1.012 : 0.99) : u), rows, B.n(6, 2), (x, u) => mul(tint, 0.92 + 0.12 * Math.abs(u) + 0.03 * Math.sin(ph + x * 9)), null, (x, u) => [u, x * 0.9]);
  }
  // (In spring the season turns every leaf a third of the way to a young yellow-green, and a tint under 1 is read as shade:
  // mahogany is had from a base near black, and a hue that takes the green out of what the season puts in.)
  const SKIN = { leaf: 'bronze', flower: 'green', full: 'green', green: 'green', seed: 'green', late: 'yellow' };
  function sarsaparilla(B, o) {
    const { rnd, H, W, stage } = o, s = Math.min(1.12, H / 0.4), n = B.n(7, 5), young = stage === 'leaf';
    if (stage === 'rest') { for (let i = 0; i < B.n(4, 3); i++) { const a = i * GOLD, r = W * 0.18 * Math.sqrt(i + 0.3), c = [Math.cos(a) * r, 0, Math.sin(a) * r]; stub(B, c, s, rnd); } return; }
    for (let i = 0; i < n; i++) {
      const az = i * GOLD + 0.6 * rnd(), R = W * 0.34 * Math.sqrt((i + 0.1) / n), foot = [Math.cos(az) * R * 0.55, 0, Math.sin(az) * R * 0.55], tall = H * (0.98 - 0.24 * (i / n) - 0.08 * rnd()) * (young ? 0.86 : 1), top = [Math.cos(az) * R, tall * 0.96, Math.sin(az) * R], pts = [foot, _hdLerp(foot, top, 0.35), add(_hdLerp(foot, top, 0.7), [Math.cos(az) * -0.006, 0, Math.sin(az) * -0.006]), top], tone = SKIN[stage], hue = rnd();
      const tint = () => { const t = 0.86 + 0.24 * rnd(); if (tone === 'bronze') return [t * (0.39 - 0.03 * hue), t * (0.07 + 0.04 * hue), t * 0.5]; if (tone === 'yellow') { const y = hue < 0.25 ? 0.35 : 0.75 + 0.25 * rnd(); return hue > 0.85 ? [t * 1.35, t * 0.62, t * 1.1] : [t * (1 + 2.1 * y), t * (1 + 0.5 * y), t * (1 - 0.45 * y)]; } return [t, t, t]; };
      handTube(B.leaf, pts, (k) => (0.0021 - 0.0006 * k) * s, B.n(7, 3), young ? [0.55, 0.16, 0.5] : [1.08, 0.98, 0.8], 0);
      const face = az + 0.4 * (rnd() - 0.5);
      for (let a = 0; a < 3; a++) {
        const aa = face + (a - 1) * 2.15 + 0.2 * (rnd() - 0.5), d = handDir(aa, young ? 0.32 : 0.16), len = (a === 1 ? 0.062 : 0.056) * s * (0.9 + 0.3 * rnd()), sd = handDir(aa + 1.5708, 0), arm = handPath(top, handDir(aa, 0.45), handDir(aa, young ? 0 : 0.02), len, B.n(4, 2), 1), e = handAlong(arm, 1), five = rnd() < 0.75, sag = young ? 1.0 : 0.22 * rnd(), pk = young ? 0.085 : 0.03, up = [0, 1, 0], L = (0.088 + 0.014 * rnd()) * s * (young ? 0.72 : 1);
        handTube(B.leaf, arm, (k) => (0.0013 - 0.0004 * k) * s, B.n(5, 3), young ? [0.55, 0.16, 0.5] : [1.08, 0.98, 0.8], 0);
        const put = (at, spread, l, stalk) => { const dd = unit(add(mul(d, Math.cos(spread)), mul(sd, Math.sin(spread)))), lv = unit([dd[0], young ? -0.25 : 0.03 + 0.1 * (rnd() - 0.5), dd[2]]); handTube(B.leaf, [at, add(at, mul(lv, stalk * s))], 0.0008 * s, 3, [1.05, 1, 0.8], 0); blade(B, add(at, mul(lv, (stalk - 0.001) * s)), lv, up, l, l * (0.58 + 0.07 * rnd()), tint(), rnd, sag, pk); };
        put(e.at, 0.08 * (rnd() - 0.5), L, 0.012);
        for (const q of [-1, 1]) put(e.at, q * (1.12 + 0.14 * rnd()), L * (0.86 + 0.08 * rnd()), 0.004);
        if (five) for (const q of [-1, 1]) put(handAlong(arm, 0.8).at, q * (2.02 + 0.16 * rnd()), L * (0.58 + 0.1 * rnd()), 0.003);
      }
    }
    // The flower stalks, each its own from the ground and lower than the leaves.
    if (young || stage === 'late') return;
    const stalks = B.n(3, 2);
    for (let i = 0; i < stalks; i++) {
      const az = 0.9 + i * 2.2 + 0.5 * rnd(), out = W * (0.2 + 0.06 * rnd()), foot = [Math.cos(az) * out * 0.55, 0, Math.sin(az) * out * 0.55], h = H * (0.52 + 0.1 * rnd()), pts = handPath(foot, handDir(az, 1.3), handDir(az, 1.25), h, B.n(6, 2), 1), top = handAlong(pts, 1), heads = i === 0 ? 4 : 3, green = own(stage === 'seed' ? '#7e7a4a' : '#8da361', 0.2);
      line(B.pig, pts, 0.0015 * s, 0.0011 * s, B.n(6, 3), green);
      for (let j = 0; j < heads; j++) {
        const mid = j === 3, g = handRing(top.dir, az + j / 3 * TAU + 0.3 * rnd(), mid ? 0.1 : 0.8 + 0.14 * rnd()), l = (mid ? 0.04 : 0.053 + 0.012 * rnd()) * s, ray = handPath(top.at, g.t, unit(add(g.t, [0, 0.35, 0])), l, B.n(4, 1), 1), e = handAlong(ray, 1);
        line(B.pig, ray, 0.0009 * s, 0.0007 * s, B.n(5, 3), green);
        ball(B, e.at, e.dir, s * (mid ? 0.72 : 0.9 + 0.2 * rnd()), stage, green, rnd);
      }
    }
  }
  // A round head: flowers on threads, or berries.
  function ball(B, c, d, s, stage, green, rnd) {
    const ripe = stage === 'seed', fruit = ripe || stage === 'green', n = B.n(fruit ? 25 : 70, fruit ? 8 : 14), white = hex('#f8f5e2'), cream = hex('#e9e6b4'), lime = hex('#cbd593');
    for (let i = 0; i < n; i++) {
      const lean = 0.12 + (fruit ? 2.0 : 2.25) * Math.sqrt((i + 0.4) / n), g = handRing(d, i * GOLD, lean), l = (ripe ? 0.0079 : fruit ? 0.0092 : 0.0152) * s * (0.92 + 0.16 * rnd()), e = add(c, mul(g.t, l)), sd = _hdCross(g.t, g.n);
      if (B.whole()) handTube(B.pig, [c, e], 0.0003 * s, 3, own(ripe ? '#6f5a40' : '#8fa65e', 0.2), 0); else handSliver(B.pig, c, g.t, sd, l, 0.001 * s, 0.0005 * s, green, green);
      if (fruit) {
        const R = (ripe ? 0.0039 : 0.0029) * s * (0.88 + 0.2 * rnd()), tone = hex(ripe ? (rnd() < 0.12 ? '#6a2130' : '#1d1826') : '#7d9c4c'), top = hex(ripe ? '#3b3550' : '#98b364');
        handLathe(B.pig, e, g.t, oval(R * 1.94, R, B.n(6, 3)), B.n(9, 4), (h) => lit(mix(tone, top, 0.35 * h), 0.1));
        if (B.whole()) { const hi = unit(add([0, 1, 0.1], mul(g.r, 0.4))); patch(B, add(add(e, mul(g.t, R * 0.96)), mul(hi, R * 1.03)), hi, handRing(hi, 0.2, 0).r, R * 0.42, lit(mix(top, [1, 1, 1], 0.42), 0.2), 6, lit(mix(tone, top, 0.3), 0.1)); for (let j = 0; j < 5; j++) { const q = handRing(g.t, j * 1.2566, 0.5); handSliver(B.pig, add(e, mul(g.t, R * 1.86)), q.t, _hdCross(q.t, q.n), 0.0014 * s, 0.0005 * s, 0, own('#2c2530', 0.1), own('#4a3d48', 0.1)); } }
        continue;
      }
      // One flower: a green cup, five white points bent back, five stamens standing well out of it.
      handLathe(B.pig, sub(e, mul(g.t, 0.0004 * s)), g.t, [[0, 0.0004 * s], [0.0014 * s, 0.0016 * s], [0.0023 * s, 0.0018 * s], [0.0028 * s, 0]], B.n(6, 3), (h) => own(h > 0.7 ? '#e9e4a6' : '#c3cb88', 0.45));
      if (!B.whole()) { handStar(B.pig, add(e, mul(g.t, 0.002 * s)), g.t, i, 5, [0.0036 * s, 0.001 * s], [0.0012 * s, 0], lit(cream, 0.7), lit(white, 0.7)); continue; }
      const rim = add(e, mul(g.t, 0.0022 * s)), turn = i * 1.3;
      for (let j = 0; j < 5; j++) {
        const p = handRing(g.t, turn + j * 1.2566, 1.55), q = handRing(g.t, turn + (j + 0.5) * 1.2566, 0.62), t2 = (0.0043 + 0.0008 * rnd()) * s, tip = add(rim, mul(q.t, t2));
        handKite(B.pig, add(rim, mul(p.r, 0.0011 * s)), p.t, _hdCross(p.t, p.n), 0.0016 * s, 0.0015 * s, 0.45, lit(cream, 0.7), lit(mix(cream, lime, 0.4), 0.7));
        handSliver(B.pig, rim, q.t, _hdCross(q.t, q.n), t2, 0.00038 * s, 0.00032 * s, lit(white, 0.7), lit(white, 0.7));
        handKite(B.pig, sub(tip, mul(q.r, 0.0006 * s)), unit(add(q.r, mul(g.t, 0.3))), _hdCross(q.t, q.n), 0.0016 * s, 0.0011 * s, 0.5, own('#fffdf0', 0.8), own('#f3eed0', 0.8));
      }
    }
  }
  // What is left in winter: a ringed stump, and next year's bud on it.
  function stub(B, c, s, rnd) {
    const d = unit([0.3 * (rnd() - 0.5), 1, 0.3 * (rnd() - 0.5)]), h = 0.022 * s, prof = [[0, 0.0052 * s]]; const m = B.n(8, 2); for (let i = 1; i <= m; i++) prof.push([h * i / m, (i % 2 ? 0.0047 : 0.0055) * s]); prof.push([h * 1.02, 0]);
    handLathe(B.pig, c, d, prof, B.n(9, 5), (k) => own(k > 0.97 ? '#b09468' : '#6b5238', 0.1));
    handLathe(B.pig, add(c, mul(d, h * 0.98)), unit(add(d, [0.3, 0, 0.1])), handEgg(0.013 * s, 0.0032 * s, B.n(6, 3), 0.8, 0.9), B.n(8, 4), (k) => own(k > 0.5 ? '#a8705c' : '#8a6a4a', 0.15));
  }

  const died = (p, month) => typeof diedBack === 'function' && diedBack(p, month), little = (p) => (p.opacity == null ? 1 : p.opacity) < 0.25;
  HAND_MODELS['actaea rubra'] = { key: 'actaea rubra', variants: 2, leaf: '#5d9340', rises: { leaf: true }, card: { texel: 0.0025 }, build: baneberry,
    stage: (p, month) => { if (died(p, month)) return 'dry'; if (little(p)) return 'leaf'; const ph = handPhase(month, p.bloom_start || 5, p.bloom_end || 6); return ph < -2.5 || ph > 5 ? 'dry' : ph < 0 ? 'leaf' : ph <= 1 ? 'flower' : ph < 2.5 ? 'green' : ph < 3.5 ? 'seed' : 'late'; } };
  HAND_MODELS['aralia nudicaulis'] = { key: 'aralia nudicaulis', variants: 2, leaf: '#5e9048', leafAt: { leaf: '#3a1208' }, rises: { leaf: true }, card: { texel: 0.0025 }, build: sarsaparilla,
    stage: (p, month) => { if (died(p, month)) return 'rest'; if (little(p)) return 'leaf'; const ph = handPhase(month, p.bloom_start || 6, p.bloom_end || 6); return ph < -2.5 || ph > 5 ? 'rest' : ph < 0 ? 'leaf' : ph <= 1 ? 'flower' : ph < 2.5 ? 'green' : ph < 3.5 ? 'seed' : 'late'; } };
})();

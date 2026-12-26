// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// Plants made by hand (V5.01, F369): four small ones of the open grass, each a few upright leafy stems with its flowers at
// the top. Read from iNaturalist photographs (their ids in brackets). The owner has reviewed none of them.
//
// NORTHERN GENTIAN (Gentianella amarella), 0.3 m.
// * Stiff stems, green to purple, a pair of clasping pointed leaves at each joint, 2 to 4 cm (542581883, 464441373).
// * Flowers upright in the angles of the upper leaves, one to three to an angle and more at the top: a tube a good
//   centimetre long, dull green to purple, and five violet points spread to a star a centimetre across, a white fringe in
//   its throat (93441711, 4194582, 303362525). Buds are pointed ovals, green with violet tips, one
//   alone at the end of each stem (555831513, 45349595).
// * Then a slim purple-brown pod standing out of the withered tube (87953748).
//
// YELLOW OWL CLOVER (Orthocarpus luteus), 0.3 m.
// * Stiff red-brown stems, narrow leaves all the way up, the low ones dull purple (433643586, 416813927, 112181586).
// * The top third to half is a spike of broad three-pointed bracts, overlapping, hairy, yellow-green, purple at the tips on
//   some (429619, 432518835, 298369088). Near its top a bright yellow club, 1 to 1.4 cm long, stands out of each; lower
//   down they wither and the bracts hold the seed (323993137, 323992945).
//
// SENECA SNAKEROOT (Polygala senega), 0.3 m.
// * A dozen or more unbranched stems from one crown, leaning out, narrow leaves up them, the largest near the top, 3 to 6 cm
//   (289436367, 520115478, 467395577).
// * One white spike a stem, 2 to 4 cm long, packed with flowers like beads, big below and small and greenish at the tip
//   (131495592, 286064540, 669851497). Later the beads fall from below and small flat green pods are left.
// * In winter straw stems and purple buds at the ground (13300574, 13300571).
//
// BASTARD TOADFLAX (Comandra umbellata), 0.2 m tall and 0.4 across.
// * Many leafy stems from a creeping root, not a clump: grey-green leaves, oblong, 2 to 3 cm (77521845, 489014930,
//   398510990).
// * At the top round clusters of small white stars, 5 to 6 mm, five points each, dark in the middle with gold specks
//   (14053, 77521827, 112695868); leafy shoots grow past them (395961444).
// * Then green egg-shaped fruits, brown later, each narrowing into its dried grey crown (211958594, 398510990).
//
// Estimates: how many stems of each stand in the plant's width.
(function () {
  const add = _hdAdd, sub = _hdSub, mul = _hdMul, unit = _hdUnit, lit = handLit, mix = handMix, TAU = 6.2832, GOLD = 2.39996;
  const C = {}, hex = (h) => C[h] || (C[h] = handRgb(h)), own = (h, through) => lit(hex(h), through == null ? 0.15 : through);
  const near = (c, by, rnd) => mul(c, 1 - by + 2 * by * rnd());
  const line = (part, pts, r0, r1, sides, c) => handTube(part, pts, (k) => r0 + (r1 - r0) * k, sides, c, 0);
  const warm = (t, much) => [t * (1 + 0.85 * much), t * (1 + 0.16 * much), t * (1 - 0.35 * much)];
  // A pointed leaf from `at` on a stem, `el` over level. tint: its colour, or a function of how far along it.
  function blade(B, at, az, el, len, wid, tint, rnd, fall, cup, foot) {
    handSheet(B.leaf, at, handDir(az, el), handDir(az, el + 1.5708), { len: len, wid: wid, rows: B.n(6, 1), cols: B.n(2, 1), profile: foot ? handOutline(0.42, foot, 1.05, 0.9) : handOutline(0.36, 0.55, 1.15, 0.92), cup: (x) => (cup || 0.7) * (1.25 - 0.8 * x), bend: (x) => -fall * x * x, twist: (x) => 0.25 * x, col: (x) => mul(typeof tint === 'function' ? tint(x) : tint, 0.92 + 0.12 * x) });
  }

  // ── Northern Gentian ───────────────────────────────────────────────────────
  function gentian(B, o) {
    const { rnd, H, W, stage } = o, n = B.n(5, 3), s = Math.min(1.15, H / 0.3), dead = stage === 'dry', young = stage === 'leaf';
    for (let c = 0; c < n; c++) {
      const a0 = c * GOLD + 0.6 * rnd(), R = W * 0.27 * Math.sqrt((c + 0.15) / n), foot = [Math.cos(a0) * R, 0, Math.sin(a0) * R], tall = H * (c === 0 ? 0.9 : 0.62 + 0.24 * rnd()) * (young ? 0.5 : 1), dusk = 0.25 + 0.7 * rnd();
      shoot(B, foot, unit(add([0, 1, 0], mul(handDir(a0, 0), 0.05 + 0.08 * rnd()))), tall, 0.0013 * s, a0, B.n(young ? 5 : 8, 4), stage, dusk, s, rnd, true);
    }
  }
  function shoot(B, foot, d, tall, rad, a0, joints, stage, dusk, s, rnd, main) {
    const dead = stage === 'dry', young = stage === 'leaf', ripe = stage === 'seed', pts = handPath(foot, d, unit(add(d, [0, 0.6, 0])), tall, B.n(main ? 8 : 4, 2), 1), stem = own(dead ? '#b39c6e' : ripe ? '#a58e5e' : dusk > 0.6 ? '#7d6a55' : '#8b9a55', 0.2), tint = [1 + 0.35 * dusk, 1 - 0.14 * dusk, 1 + 0.1 * dusk];
    line(B.pig, pts, rad, rad * 0.7, B.n(5, 3), stem);
    for (let i = 0; i < joints; i++) {
      // (Its joints stand closer and closer toward the top, so that the last tiers of buds close up into a spire.)
      const k = main ? 1 - 0.93 * Math.pow(1 - (i + 0.3) / joints, 1.5) : 0.3 + 0.62 * (i + 0.5) / joints, q = handAlong(pts, k), az = a0 + i * 1.5708, low = k < 0.3, l = (low ? 0.028 : 0.041 - 0.011 * k) * (0.85 + 0.3 * rnd()) * s * (main ? 1 : 0.72);
      for (const side of [0, Math.PI]) {
        const aa = az + side, t = 0.86 + 0.24 * rnd(), c = dead || ripe ? [t * 1.45, t * 1.25, t * 0.95] : (x) => mul(mix(tint, [1.5, 0.5, 1.1], 0.75 * dusk * Math.max(0, x - 0.55) / 0.45), 0.74 * t);
        blade(B, q.at, aa, (dead ? 0.1 : low ? 0.25 : 0.3) + 0.3 * rnd(), l, l * 0.36, c, rnd, dead ? 1.3 : 0.45, 0.55);
        if (young || k < 0.4) { if (main && !young && B.whole() && i > 0 && rnd() < 0.4) { const g = handDir(aa, 1.05); shoot(B, q.at, g, tall * (0.2 + 0.14 * rnd()), rad * 0.7, aa, 2, stage, dusk, s, rnd, false); } continue; }
        const m = main ? (k > 0.6 ? 2 + (rnd() < 0.45 ? 1 : 0) : 1 + (rnd() < 0.5 ? 1 : 0)) : 1;
        for (let j = 0; j < B.n(m, 1); j++) bell(B, q.at, unit(add([0, 1, 0], mul(handDir(aa + (j - (m - 1) / 2) * 0.9, 0), 0.34 + 0.24 * rnd()))), (0.004 + 0.011 * rnd()) * s, stage, dusk, main ? k : 0.95, s, stem, rnd);
      }
    }
    if (young) return;
    // One bud ends the stem, and stands clear of the tier below it.
    const e = handAlong(pts, 1);
    bell(B, e.at, e.dir, (main ? 0.013 + 0.004 * rnd() : 0.008) * s, stage, dusk, 1, s, stem, rnd);
  }
  function bell(B, at, d, stalk, stage, dusk, k, s, stem, rnd) {
    const e = add(at, mul(d, stalk)), r = rnd(), P = B.pig, big = (0.88 + 0.26 * rnd()) * s, turn = rnd() * TAU, violet = mix(hex('#a98be0'), hex('#a06fc8'), dusk), pale = hex('#cdbdf0');
    // It opens from below: the top of a stem in flower is all buds.
    const what = stage === 'flower' ? (k < 0.84 && r < 0.42 ? 'open' : 'bud') : stage === 'full' ? (k > 0.84 ? (r < 0.5 ? 'open' : 'bud') : r < 0.24 ? 'open' : 'pod') : 'pod';
    if (B.whole()) handTube(P, [at, e], 0.00055 * s, 4, stem, 0);
    const green = mix(hex(what === 'bud' ? '#b2bd7a' : '#a5ab5c'), hex('#86617c'), dusk * (what === 'bud' ? 0.45 : 0.8)), Lt = (what === 'bud' ? 0.0125 : 0.0135) * big, dry = stage === 'dry';
    // The cup: five narrow green points against the tube.
    if (B.whole()) for (let j = 0; j < 5; j++) { const g = handRing(d, turn + j * 1.2566, 0.07), side = _hdCross(g.t, g.r); handKite(P, add(add(e, mul(g.r, 0.0016 * big)), mul(d, 0.0006 * big)), unit(add(d, mul(g.r, 0.12))), side, 0.0072 * big, 0.0021 * big, 0.35, lit(what === 'pod' ? hex('#c4ae7e') : mix(hex('#8ea452'), green, 0.3), 0.3), lit(what === 'pod' ? hex('#b89f70') : mix(hex('#8ea452'), green, 0.6), 0.3)); }
    if (what === 'bud') { const Lb = 0.0172 * big, Rb = 0.0024 * big; handLathe(P, e, d, B.whole() ? [[0, Rb * 0.35], [Lb * 0.14, Rb * 0.78], [Lb * 0.36, Rb], [Lb * 0.58, Rb * 0.9], [Lb * 0.78, Rb * 0.6], [Lb * 0.92, Rb * 0.26], [Lb, 0]] : [[0, Rb * 0.5], [Lb * 0.4, Rb], [Lb, 0]], B.n(10, 4), (h, w) => lit(mul(mix(green, violet, Math.max(0, h * 1.8 - 0.8)), Math.cos(w * 5 + h * 3.4) > 0.55 ? 0.82 : 1.05), 0.45)); return; }
    if (what === 'pod') {
      const tone = hex(dry ? '#c2ad7e' : '#cdbb8e');
      handLathe(P, e, d, [[0, 0.0009 * big], [0.003 * big, 0.0024 * big], [0.0085 * big, 0.0027 * big], [0.0118 * big, 0.0021 * big]], B.n(7, 3), (h, w) => lit(mix(tone, hex(dry ? '#ddd0a8' : '#b9a08e'), h * (0.5 + 0.4 * Math.sin(w * 5))), 0.35));
      handLathe(P, add(e, mul(d, 0.0095 * big)), d, handEgg(0.0092 * big, 0.0017 * big, B.n(4, 2), 0.9, 0.7), B.n(7, 3), (h) => own(h > 0.85 ? '#8a5250' : dry ? '#6f4a48' : '#6a4048', 0.2));
      if (B.whole()) for (let j = 0; j < 4; j++) { const g = handRing(d, turn + j * 1.6, 0.5 + 0.9 * rnd()); handKite(P, add(add(e, mul(d, 0.0108 * big)), mul(g.r, 0.0018 * big)), g.t, _hdCross(g.t, g.n), 0.0048 * big, 0.0019 * big, 0.4, lit(tone, 0.4), lit(mix(tone, hex('#a184a8'), 0.4), 0.4)); }
      return;
    }
    handLathe(P, e, d, [[0, 0.0009 * big], [0.003 * big, 0.002 * big], [0.009 * big, 0.0025 * big], [Lt, 0.003 * big]], B.n(9, 4), (h, w) => lit(mul(mix(green, violet, Math.max(0, h * 1.5 - 0.5)), Math.cos(w * 5) > 0.4 ? 0.9 : 1.06), 0.45));
    const rim = add(e, mul(d, Lt * 0.985));
    handStar(P, sub(rim, mul(d, 0.002 * big)), d, turn, B.n(8, 5), [0.003 * big, 0.0021 * big], [0.003 * big, 0.0021 * big], lit(hex('#6a4a92'), 0.2), lit(violet, 0.4));
    for (let j = 0; j < 5; j++) {
      const g = handRing(d, turn + j * 1.2566, 1.12 + 0.2 * rnd());
      handSheet(P, add(rim, mul(g.r, 0.0026 * big)), g.t, g.n, { len: 0.0068 * big, wid: 0.0056 * big, rows: B.n(5, 1), cols: 2, profile: handOutline(0.36, 0.6, 0.95, 0.75), cup: 0.45, bend: (x) => -0.25 * x, col: (x, u) => lit(mix(violet, pale, 0.45 * Math.abs(u) + 0.18 * x), 0.65), back: (x, u) => mix(violet, hex('#8d7090'), 0.25) });
      if (B.whole()) for (let i = 0; i < 4; i++) { const f = handRing(d, turn + j * 1.2566 + (i - 1.5) * 0.24, -0.35 + 0.4 * rnd()); handSliver(P, add(rim, mul(f.r, 0.0029 * big)), f.t, _hdCross(f.t, f.n), (0.0014 + 0.0008 * rnd()) * big, 0.0004 * big, 0, own('#e2d8f4', 0.6), own('#f8f5fd', 0.7)); }
    }
    if (B.whole()) for (let j = 0; j < 4; j++) { const f = handRing(d, turn + j * 1.57, 0.4); handKite(P, sub(rim, mul(d, 0.0008 * big)), f.t, _hdCross(f.t, f.n), 0.0019 * big, 0.0009 * big, 0.6, own('#efe6cf', 0.5), own('#e4d5a6', 0.5)); }
  }

  // ── Yellow Owl Clover ──────────────────────────────────────────────────────
  // A bract: twice as long as broad, cut into three points: a long middle one and a narrow one to each side, spread a
  // little; dished round the stem. Half its outline, foot to tip (the tip is the midrib's).
  const TRI = [[0.13, 0], [0.31, 0.15], [0.37, 0.36], [0.5, 0.7], [0.29, 0.49], [0.28, 0.65], [0.15, 0.85]];
  function bract(B, at, d, out, len, tint, tip) {
    const side = unit(_hdCross(d, out)), P = B.pig, b = P.pos.length / 3, whole = B.whole(), put = (x, y) => { const c = 1.25 * x, up = 0.42 * len; _hdVert(P, add(add(at, mul(d, y * len)), add(mul(side, up * 0.95 * Math.sin(c * 1.15)), mul(out, len * (0.05 + 0.2 * y * y) - up * (Math.cos(c * 1.15) < 0.2 ? 0.8 : 1 - Math.cos(c * 1.15)) * 0.75))), lit(mul(tip ? mix(tint, tip, Math.max(0, Math.min(1, (y - 0.4) * 1.5 + (Math.abs(x) > 0.45 ? 0.35 : 0)))) : tint, 0.86 + 0.2 * y + (Math.abs(x) < 0.05 ? 0.07 : 0)), 0.72), 9, 0); };
    if (!whole) { put(0, 0); put(-0.4, 0.6); put(0, 1); put(0.4, 0.6); P.idx.push(b, b + 1, b + 2, b, b + 2, b + 3); return; }
    const mid = [0, 0.22, 0.45, 0.7, 1];
    // Left and right of the midrib, which has corners of its own shared by both.
    for (const y of mid) put(0, y);
    for (const q of [-1, 1]) { const e = P.pos.length / 3; for (const [x, y] of TRI) put(q * x, y); const f = (i, j, k) => (q < 0 ? P.idx.push(i, j, k) : P.idx.push(i, k, j)); f(b, e, e + 1); f(b, e + 1, b + 1); f(b + 1, e + 1, e + 2); f(b + 1, e + 2, b + 2); f(b + 2, e + 2, e + 4); f(e + 2, e + 3, e + 4); f(b + 2, e + 4, e + 5); f(b + 2, e + 5, b + 3); f(b + 3, e + 5, e + 6); f(b + 3, e + 6, b + 4); }
  }
  function owlclover(B, o) {
    const { rnd, H, W, stage } = o, n = B.n(5, 3), s = Math.min(1.15, H / 0.3), dead = stage === 'dry', young = stage === 'leaf', ripe = stage === 'seed';
    for (let c = 0; c < n; c++) {
      const a0 = c * GOLD + 0.6 * rnd(), R = W * 0.3 * Math.sqrt((c + 0.1) / n), foot = [Math.cos(a0) * R, 0, Math.sin(a0) * R], tall = H * (c === 0 ? 0.95 : 0.55 + 0.32 * rnd()) * (young ? 0.55 : 1), red = rnd(), pts = handPath(foot, handDir(a0, 1.5 - 0.12 * rnd()), [0, 1, 0], tall, B.n(8, 3), 1);
      stalk(B, pts, a0, tall, young ? 0 : (stage === 'flower' ? 0.29 : 0.38) + 0.08 * rnd(), stage, red, s, rnd, true);
    }
  }
  function stalk(B, pts, a0, tall, part, stage, red, s, rnd, main) {
    const dead = stage === 'dry', ripe = stage === 'seed', from = 1 - part, leaves = B.n(Math.round((main ? 34 : 7) * (from + 0.1)), 6);
    line(B.pig, pts, (main ? 0.0014 : 0.0009) * s, 0.0008 * s, B.n(5, 3), own(dead ? '#7a5c3e' : '#8a4f42', 0.15));
    if (part && !dead) line(B.pig, [handAlong(pts, from).at, handAlong(pts, from + part * 0.5).at, handAlong(pts, 1).at], 0.0021 * s, 0.0003 * s, B.n(6, 3), own(ripe ? '#8f8a4a' : '#8b9a3c', 0.2));
    for (let i = 0; i < leaves; i++) {
      const k = 0.05 + (from - 0.03) * (i + 0.5) / leaves, q = handAlong(pts, k), low = 1 - k / Math.max(0.3, from), l = (0.026 + 0.012 * rnd()) * s * (main ? 1 : 0.65), t = 0.85 + 0.25 * rnd(), pur = Math.max(0, Math.min(1, 1.7 * low + 0.1)) * (0.7 + 0.3 * red);
      handSheet(B.leaf, q.at, handDir(a0 + i * GOLD, 0.75 + 0.3 * rnd() - (dead ? 0.5 : 0)), handDir(a0 + i * GOLD, 2.32), { len: l, wid: (B.whole() ? 0.0034 : 0.0046) * s, rows: B.n(4, 1), cols: B.n(2, 1), profile: B.whole() ? handOutline(0.3, 0.6, 1.2, 0.95) : (x) => 1 - 0.9 * x, cup: 0.9, bend: (x) => -(dead ? 1.2 : 0.35) * x, col: () => (dead || ripe ? [t * 1.05, t * 0.85, t * 0.7] : [t * (1 - 0.1 * pur), t * (1 - 0.84 * pur), t * (1 + 0.1 * pur)]) });
      // From the angle of a middle leaf, now and then, a side stalk with a spike of its own.
      if (main && part && B.whole() && k > 0.3 * from && k < 0.95 * from && i % 5 === 2 && rnd() < 0.8) { const g = handPath(q.at, handDir(a0 + i * GOLD, 0.95), handDir(a0 + i * GOLD, 1.4), tall * (0.13 + 0.09 * rnd()), 4, 1); stalk(B, g, a0 + i, tall * 0.17, 0.62, stage, red, s, rnd, false); }
    }
    if (!part) return;
    const len = part * tall * (main ? 1 : 1), nb = B.n(Math.round(len / (0.0021 * s)), 11), Lb = (main ? 0.0185 : 0.015) * s, tipc = 0.12 + 0.7 * red;
    for (let i = 0; i < nb; i++) {
      const k = i / nb, q = handAlong(pts, from + part * (0.985 * k)), az = a0 + i * GOLD + 0.7 * (rnd() - 0.5), shut = Math.max(0, k - 0.74) / 0.26, g = handRing(q.dir, az, 0.44 + 0.14 * (rnd() - 0.5) - 0.32 * shut + (ripe || dead ? 0.2 : 0)), l = Lb * (1 - 0.42 * shut) * (0.88 + 0.2 * rnd()), t = 0.9 + 0.2 * rnd(), old = 1 - k;
      const tint = mul(dead ? mix(hex('#8d7350'), hex('#a08a5f'), old) : ripe ? mix(hex('#a8a349'), hex('#b8955a'), old) : mix(hex('#93a041'), hex('#cdd84b'), Math.pow(k, 0.8)), t);
      bract(B, add(q.at, mul(g.r, 0.0008 * s)), g.t, mul(g.n, -1), l, tint, dead ? null : mix(tint, hex('#7a3d58'), tipc));
      if (ripe || dead) continue;
      // The flowers lean out and stand a centimetre clear of the bracts, so that the spike is widest where it is in flower.
      const lo = stage === 'flower' ? 0.5 : 0.62, hi = stage === 'flower' ? 0.9 : 0.94;
      if (k > lo && k < hi && rnd() < 0.42) club(B, add(q.at, mul(g.r, 0.0012 * s)), handRing(q.dir, az, 0.42 + 0.55 * rnd() * rnd() + 0.1 * rnd()).t, (0.0205 + 0.003 * rnd()) * s, false, rnd);
      else if (k > lo - 0.18 && k <= lo && rnd() < 0.3) club(B, add(q.at, mul(g.r, 0.0012 * s)), handRing(q.dir, az, 0.9 + 0.5 * rnd()).t, 0.0185 * s, true, rnd);
    }
  }
  // The flower: a thin tube that swells to a club with a blunt beak.
  function club(B, at, d, L, spent, rnd) {
    const gold = hex(spent ? '#c79255' : rnd() < 0.25 ? '#f3b80c' : '#f9cd06'), pale = hex(spent ? '#e0c79a' : '#f3dc5c'), r = spent ? 0.75 : 1;
    handLathe(B.pig, at, d, [[0, 0.0005], [L * 0.4, 0.0007], [L * 0.52, 0.0015 * r], [L * 0.66, 0.0022 * r], [L * 0.8, 0.002 * r], [L * 0.92, 0.0012 * r], [L * 0.99, 0.0004 * r], [L, 0]], B.n(9, 4), (h, w) => lit(mul(mix(pale, gold, Math.min(1, h * 1.6)), Math.cos(w * 3) > 0.7 ? 0.85 : 1.05), spent ? 0.4 : 0.5));
  }

  // ── Seneca Snakeroot ───────────────────────────────────────────────────────
  function snakeroot(B, o) {
    const { rnd, H, W, stage } = o, n = B.n(14, 7), s = Math.min(1.15, H / 0.3), dead = stage === 'dry', young = stage === 'leaf', old = stage === 'late' ? 1 : 0;
    if (dead && B.whole()) for (let i = 0; i < 9; i++) { const a = i * GOLD, g = handDir(a, 0.55 + 0.5 * rnd()); handLathe(B.pig, [Math.cos(a) * 0.012, 0.002, Math.sin(a) * 0.012], g, handEgg(0.014 * s, 0.0024 * s, 5, 0.9, 0.85), 7, (h) => own(h > 0.75 ? '#a04a6c' : '#7a2f56', 0.15)); }
    for (let c = 0; c < n; c++) {
      const a0 = c * GOLD + 0.5 * rnd(), out = Math.sqrt((c + 0.2) / n), foot = [Math.cos(a0) * 0.02 * out, 0, Math.sin(a0) * 0.02 * out], tall = H * (0.88 - 0.12 * out + 0.12 * rnd()) * (young ? 0.62 : 1), pts = handPath(foot, handDir(a0, 1.5 - 0.62 * out), handDir(a0, 1.52 - 0.2 * out), tall, B.n(8, 3), 1), end = young ? 1 : 0.985;
      if (dead && c % 2) continue;
      handTube(B.pig, pts, (k) => (0.0012 - 0.0005 * k) * s, B.n(5, 3), (k) => own(dead ? '#a9874f' : k < 0.3 ? '#8a6a5c' : '#93a75e', 0.2), 0);
      const m = B.n(dead ? 5 : 17, 6);
      for (let i = 0; i < m; i++) {
        const k = 0.12 + (end - 0.12) * Math.pow((i + 0.6) / m, 0.72), q = handAlong(pts, k), az = a0 + i * GOLD + 0.4 * rnd(), near2 = young ? 0 : Math.max(0, Math.min(1, (k - 0.74) / 0.14)), l = (0.013 + 0.034 * Math.min(1, k / 0.62)) * (0.85 + 0.3 * rnd()) * s * (1 - 0.45 * near2), t = 0.86 + 0.18 * rnd(), c2 = dead ? [t * 1.5, t * 1.15, t * 0.7] : warm(t, old * (0.6 + 0.7 * rnd()));
        blade(B, q.at, az, (dead ? 0 : 0.42 + 0.35 * k) + 0.25 * rnd(), l, l * (0.245 - 0.04 * near2), c2, rnd, dead ? 1.4 : 0.5, 0.3, 0.16);      // (the few under a spike are half as long as the rest, so that it stands clear)
      }
      if (young || dead) { if (dead) continue; continue; }
      const first = handAlong(pts, 0.88), top = handAlong(pts, 1), len = (stage === 'flower' ? 0.031 : 0.038) * (0.8 + 0.4 * rnd()) * s, sp = handPath(top.at, top.dir, unit(add(top.dir, [0, 0.4, 0])), len, B.n(5, 1), 1);
      line(B.pig, sp, 0.0007 * s, 0.0004 * s, 4, own('#a9b87c', 0.3));
      beads(B, sp, len, stage, s, rnd);
    }
  }
  function beads(B, sp, len, stage, s, rnd) {
    const n = B.n(42, 11), white = hex('#e4e9d0'), green = hex('#a6b684'), done = stage === 'seed' || stage === 'late';
    for (let i = 0; i < n; i++) {
      const k = Math.pow((i + 0.3) / n, 0.82), q = handAlong(sp, k), az = i * GOLD + 0.5 * (rnd() - 0.5), tip = Math.max(0, k - 0.52) / 0.48, fell = stage === 'full' ? k < 0.34 : done, g = handRing(q.dir, az, 0.86 - 0.5 * tip);
      if (fell) {
        // A flat pod, two round halves side by side, where a flower was.
        if (rnd() < (stage === 'late' ? 0.75 : 0.35)) continue;
        const e = add(q.at, mul(g.t, 0.001 * s)), sd = _hdCross(g.t, g.n); for (const u of [-1, 1]) handLathe(B.pig, add(e, mul(sd, u * 0.0008 * s)), unit(add(g.t, mul(sd, u * 0.25))), handEgg(0.0033 * s, 0.001 * s, B.n(3, 2), 1.05, 0.55), 5, () => own(stage === 'late' ? '#a99a5c' : '#97ae5e', 0.35)); continue;
      }
      const L = (0.0052 - 0.0028 * tip) * (0.9 + 0.2 * rnd()) * s, e = add(q.at, mul(g.t, 0.0005 * s)), c = mix(white, green, Math.min(1, 1.1 * Math.pow(tip, 0.8)) + (rnd() < 0.1 ? 0.25 : 0));
      // Two round wings shut on each other: a smooth blunt egg, a faint line down its middle.
      handLathe(B.pig, e, g.t, B.whole() ? [[0, L * 0.12], [L * 0.26, L * 0.26], [L * 0.56, L * 0.32], [L * 0.86, L * 0.21], [L, 0]] : [[0, L * 0.2], [L * 0.55, L * 0.33], [L, 0]], B.n(7, 4), (h, w) => lit(mix(c, green, Math.max(0, 0.5 - h * 1.3) + (Math.cos(w - 1.5) > 0.8 && h > 0.15 && h < 0.7 ? 0.2 : 0)), 0.5));
    }
  }

  // ── Bastard Toadflax ───────────────────────────────────────────────────────
  function toadflax(B, o) {
    const { rnd, H, W, stage } = o, n = B.n(12, 8), s = Math.min(1.15, H / 0.2), dead = stage === 'dry', young = stage === 'leaf', fruit = stage === 'seed' || stage === 'late', old = stage === 'late' ? 1 : 0;
    for (let c = 0; c < n; c++) {
      const a0 = c * GOLD + 0.8 * rnd(), R = W * 0.4 * Math.sqrt((c + 0.3) / n), foot = [Math.cos(a0) * R, 0, Math.sin(a0) * R], tall = H * (0.66 + 0.26 * rnd()) * (young ? 0.6 : 1), pts = handPath(foot, handDir(a0 + rnd(), 1.2 + 0.25 * rnd()), [0, 1, 0], tall, B.n(7, 2), 1), rust = rnd() < 0.18 ? 1 : 0;
      handTube(B.pig, pts, (k) => (0.0016 - 0.0004 * k - 0.0006 * Math.max(0, k - 0.7) / 0.3) * s, B.n(6, 3), own(dead ? '#8b7350' : rust ? '#8d7a62' : '#8aa064', 0.2), 0);
      const m = B.n(dead ? 5 : 21, 6), blooms = !young && !dead && c % 7 !== 6;
      for (let i = 0; i < m; i++) {
        const k = 0.1 + 0.86 * (i + 0.5) / m, q = handAlong(pts, k), az = a0 + i * GOLD, l = (0.019 + 0.014 * Math.sin(3 * k)) * (0.85 + 0.3 * rnd()) * s, t = 0.82 + 0.22 * rnd(), c2 = dead ? [t * 1.3, t * 1.0, t * 0.7] : old ? warm(t, 0.5 + 0.8 * rnd()) : rust ? [t * 1.02, t * 0.66, t * 0.8] : [t, t, t], el = (dead ? 0.1 : 0.4 + 0.22 * k) + 0.3 * rnd();
        handSheet(B.leaf, q.at, handDir(az, el), handDir(az, el + 1.5708), { len: l, wid: l * 0.36, rows: B.n(6, 1), cols: B.n(2, 1), uv: [9, 9], profile: handOutline(0.52, 0.5, 0.82, 0.85), cup: (x) => 0.75 - 0.35 * x, bend: (x) => (dead ? -1.2 : 0.12) * x, col: (x) => mul(c2, 0.93 + 0.1 * x) });
      }
      if (!blooms) continue;
      const top = handAlong(pts, 1), heads = B.n(3, 2);
      for (let j = 0; j < heads; j++) {
        const g = handRing(top.dir, a0 + j * 2.2, j ? 0.55 + 0.2 * rnd() : 0.1), at = handAlong(pts, j ? 1 - 0.07 * j : 1).at, l = (j ? 0.011 : 0.005) * s, e = add(at, mul(g.t, l));
        handTube(B.pig, [at, e], 0.0006 * s, B.n(4, 3), own('#93a878', 0.2), 0);
        cluster(B, e, g.t, stage, s * (j ? 0.95 : 1.05), rnd, j);
      }
      // A leafy shoot that has grown past them.
      if (c % 3 === 1 || fruit) { const g = handPath(handAlong(pts, 0.86).at, handDir(a0 + 2, 1.0), handDir(a0 + 2, 1.35), tall * 0.26, B.n(4, 1), 1); line(B.pig, g, 0.0007 * s, 0.0005 * s, 4, own('#93a878', 0.2)); for (let i = 0; i < B.n(8, 2); i++) { const q = handAlong(g, 0.2 + 0.8 * i / 8), t = 0.95 + 0.2 * rnd(); blade(B, q.at, i * GOLD, 0.95 + 0.2 * rnd(), 0.0145 * s, 0.0045 * s, old ? warm(t, 0.9) : [t, t, t], rnd, 0.2, 0.5); } }
    }
  }
  function cluster(B, c, d, stage, s, rnd, side) {
    const fruit = stage === 'seed' || stage === 'late', n = B.n(fruit ? 2 : side ? 8 : 15, fruit ? 2 : 4), P = B.pig, white = hex('#fbf8ea'), blush = hex(rnd() < 0.2 ? '#f2cdbd' : '#f4efda');
    for (let i = 0; i < n; i++) {
      const g = handRing(d, i * GOLD + 0.5, (side ? 1.0 : 1.35) * Math.sqrt((i + 0.25) / n)), l = (side ? 0.0062 : 0.0088) * (0.92 + 0.16 * rnd()) * s, e = add(c, mul(g.t, l)), turn = rnd() * TAU, q = g.t;
      if (B.whole()) handSliver(P, c, g.t, _hdCross(g.t, g.n), l, 0.0011 * s, 0.0011 * s, own('#9db27c', 0.3), own('#a9bb86', 0.3));
      if (fruit) {
        const R = 0.0031 * s * (0.85 + 0.3 * rnd()), tone = hex(stage === 'late' ? '#7d5a42' : '#84a05c'), husk = own('#8b7a7c', 0.2);
        handLathe(P, e, q, [[0, R * 0.34], [R * 0.4, R * 0.82], [R * 1.0, R], [R * 1.65, R * 0.8], [R * 2.1, R * 0.48], [R * 2.4, R * 0.34]], B.n(9, 5), (h) => lit(mix(tone, hex(stage === 'late' ? '#9a7450' : '#97b06c'), h), 0.15));
        // It narrows into what is left of its flower: a short grey crown a third as wide.
        handLathe(P, add(e, mul(q, R * 2.36)), q, [[0, R * 0.34], [R * 0.2, R * 0.3], [R * 0.42, R * 0.38], [R * 0.48, 0]], B.n(6, 3), () => husk);
        if (B.whole()) for (let j = 0; j < 5; j++) { const p = handRing(q, turn + j * 1.2566, 0.3); handKite(P, add(add(e, mul(q, R * 2.7)), mul(p.r, R * 0.28)), p.t, _hdCross(p.t, p.n), 0.0012 * s, 0.0008 * s, 0.4, own('#a3938c', 0.3), own('#84706f', 0.3)); }
        continue;
      }
      if (i % 4 === 3 && stage === 'flower') { handLathe(P, sub(e, mul(q, 0.0008 * s)), q, handEgg(0.0042 * s, 0.0015 * s, B.n(4, 2), 1.05, 0.55), B.n(6, 3), (h) => lit(mix(hex('#b9c795'), white, h * 2), 0.6)); continue; }
      handLathe(P, sub(e, mul(q, 0.0016 * s)), q, [[0, 0.0005 * s], [0.0012 * s, 0.0013 * s], [0.0022 * s, 0.0017 * s]], B.n(5, 3), () => own('#aebf88', 0.35));
      const rim = add(e, mul(q, 0.0005 * s));
      handStar(P, sub(rim, mul(q, 0.0003 * s)), q, turn, 5, [0.0017 * s, 0.0003 * s], [0.0011 * s, 0.0002 * s], own('#5f6424', 0.2), own('#8f9a44', 0.3));
      for (let j = 0; j < 5; j++) {
        const p = handRing(q, turn + j * 1.2566, 0.72 + 0.3 * rnd());
        handSheet(P, add(rim, mul(p.r, 0.0011 * s)), p.t, p.n, { len: 0.0035 * s, wid: 0.0026 * s, rows: B.n(3, 1), cols: 2, profile: handOutline(0.42, 0.62, 0.85, 0.8), cup: 0.75, bend: (x) => 0.2 - 0.55 * x, col: (x) => lit(mix(hex('#cdd494'), mix(white, blush, 0.4), 0.2 + x * 2.2 > 1 ? 1 : 0.2 + x * 2.2), 0.6) });
        if (B.whole()) handKite(P, add(rim, mul(p.r, 0.0009 * s)), unit(add(q, mul(p.r, 0.7))), _hdCross(p.t, p.n), 0.0014 * s, 0.0008 * s, 0.6, own('#d79a2c', 0.3), own('#c0761f', 0.3));
      }
    }
  }

  // The year: `late` how many months after the last flower its seed is out and it yellows, where a plant shows that.
  const died = (p, month) => typeof diedBack === 'function' && diedBack(p, month), little = (p) => (p.opacity == null ? 1 : p.opacity) < 0.25;
  const year = (start, end, late, up, over) => (p, month) => {
    if (died(p, month)) return 'dry';
    if (little(p)) return 'leaf';
    const ph = handPhase(month, p.bloom_start || start, p.bloom_end || end);
    return ph < -up || ph > (over || 5) ? 'dry' : ph < 0 ? 'leaf' : ph < 0.99 ? 'flower' : ph <= 1 ? 'full' : late && ph > late ? 'late' : 'seed';
  };
  const model = (key, row) => Object.assign({ key: key, variants: 2, rises: { leaf: true }, card: { texel: 0.0025 } }, row);
  HAND_MODELS['gentianella amarella'] = model('gentianella amarella', { leaf: '#648d42', stage: year(7, 9, 0, 2.5, 2.5), build: gentian });
  HAND_MODELS['orthocarpus luteus'] = model('orthocarpus luteus', { leaf: '#7b9444', skin: 'pubescent', stage: year(7, 9, 0, 2.5, 2.5), build: owlclover });
  HAND_MODELS['polygala senega'] = model('polygala senega', { leaf: '#578a3f', skin: 'pubescent', stage: year(6, 7, 2.5, 2.5), build: snakeroot });
  HAND_MODELS['comandra umbellata'] = model('comandra umbellata', { leaf: '#7c9866', stage: year(5, 6, 3.5, 1.5), build: toadflax });
})();

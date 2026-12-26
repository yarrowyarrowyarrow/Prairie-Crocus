// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// Plants made by hand (V4.96, F369): three that stand in shallow water on sword leaves. One shoot (`shoot`) serves all
// three, two ranks of blades in a fan; what tells them apart is the head. Read from iNaturalist photographs (their ids in
// brackets). The owner has reviewed none of them.
//
// CATTAIL (Typha latifolia), 2.5 m tall, 0.9 m across.
// * The stand: 22 shoots of six blue-green blades, 2 to 3 cm wide (690824143, a hand's breadth beside it), a little twisted,
//   as tall as the heads or taller (539148238), a few broken over (739073935).
// * The head: a velvet club 20 to 26 cm long and 2.5 cm through, and the male spike straight on above it with no gap (27852579).
//   In June both are green and the upper one is shaggy and gold with pollen (214188751); by July the club is red-brown and the
//   spike a tan rag of a rod (27852579); then a bare wire (437719968).
// * From September seed comes off in cream tufts, first at an edge or an end (317459300, 317459335). In winter the leaves are
//   straw, half of them snapped, and the dark clubs still stand (605207077, 167535780).
//
// GIANT BUR-REED (Sparganium eurycarpum), 1.5 m. Fifteen shoots of narrower, keeled, yellower blades (605575320), six of them in flower.
// * The flower stalk forks. Below are the round white female heads, 2 cm, all threads about a dark middle; above on the same
//   branch a string of male ones, green-gold beads that open one after another into cream pompons (81323214, 306422455,
//   542918211; the threads magnified in 543274860).
// * The fruit is a bur some 3.5 cm across its beaks: sixty five-sided green nutlets, close as cobbles, each drawn to a beak
//   (529065217, 74741309), brown in winter (459316448).
//
// RAT ROOT (Acorus americanus), 0.8 m. Flat upright fans of yellow-green blades 1 to 1.5 cm wide (223931958), each fan out of
// one narrow foot (137804923).
// * One solid spike as long as a finger stands out from the side of a leaf-like stalk, halfway up: cream-green in June
//   (348132788, 581971410), then set all over with little green knobs like an ear of maize (210315992, 52334427), tan by
//   September (563392109). The leaves yellow from the tip and lie down brown (321701343).
//
// Estimates: how many shoots a grown clump has, how many of them flower, how many blades are broken by January.
(function () {
  const add = _hdAdd, sub = _hdSub, mul = _hdMul, unit = _hdUnit, lit = handLit, mix = handMix, TAU = 6.2832, GOLD = 2.39996;
  const C = {}, hex = (h) => C[h] || (C[h] = handRgb(h)), own = (h, through) => lit(hex(h), through == null ? 0.15 : through);
  const near = (c, by, rnd) => mul(c, 1 - by + 2 * by * rnd()), up = [0, 1, 0];
  const along = (pts, k) => { const q = handAlong(pts, k); return [q.at, q.dir]; };

  // A sword of a leaf from `at`, rising `el` above level toward `az`. o: {arch (radians its tip has gone over by), roll,
  // keel (how deep it is folded), flat (its face looks across the fan it stands in, not back at the stem), snap (where along it
  // is broken over, and by how much), foot (how pale its foot is), tone, brown (how far down its tip is brown), gold (how far down it has yellowed)}.
  // (A strap: it holds its width nearly to the top and closes in the last hand's breadth.)
  const EDGE = (x) => (x > 0.985 ? 0.06 : (0.8 + 0.2 * Math.min(1, x * 8)) * (x < 0.7 ? 1 : 1 - 2.4 * (x - 0.7) * (x - 0.7)));
  function sword(B, at, az, el, len, wid, o, rnd) {
    const arch = o.arch || 0, roll = o.roll || 0, snap = o.snap, t = o.tone || 1, foot = o.foot || 0, brown = o.brown || 0, gold = o.gold || 0;
    const face = o.flat ? [-Math.sin(az), 0, Math.cos(az)] : handDir(az, el + 1.5708);
    if (at[1] < 0.001) at = [at[0], -0.012, at[2]];           // (from the ground: its foot is in the mud, and no cut end shows)
    return handSheet(B.leaf, at, handDir(az, el), face, {
      len: len, wid: wid * B.n(1, 1.2), rows: B.n(Math.max(8, Math.min(snap ? 17 : 13, Math.round(len / 0.13 + arch * 3 + (snap ? 7 : 0)))), snap ? 5 : 3), cols: B.n(2, 1), profile: EDGE, uv: 'par', cup: o.keel || 0.5,
      twist: (x) => roll * x * x, bend: (x) => -arch * Math.pow(x, 2.4) - (snap && x > snap[0] ? snap[1] * Math.sin(1.5708 * Math.min(1, (x - snap[0]) * 5.2)) : 0),
      col: (x) => { const k = Math.max(0, 1 - x * 7) * foot, b = Math.max(0, (x - 1 + brown) / (brown || 1)), y = gold ? Math.max(0, Math.min(1, (x - 1 + gold) * 5)) * (1 - b) : 0; return [t * (1 + 0.95 * k + 0.55 * b + 0.62 * y), t * (1 + 0.42 * k - 0.32 * b + 0.12 * y), t * (1 + 0.9 * k - 0.25 * b)]; } });
  }
  // A dead one laid along the ground: up from its foot, over, and flat in a curve.
  function laid(B, foot, az, len, wid, high, turn, t) {
    const n = B.n(10, 3), base = B.leaf.pos.length / 3; let p = add(foot, [0, 0.004, 0]), a = az;
    for (let i = 0; i <= n; i++) {
      const x = i / n, d = handDir(a), side = [-d[2], 0, d[0]], y = 0.006 + high * Math.pow(Math.sin(Math.PI * Math.min(1, 0.06 + x * 1.7)), 2) * (1 - x), w = wid * 0.5 * EDGE(x), tip = 0.35 * Math.sin(5 * x + az), b = Math.max(0, x * 3 - 2);
      for (const u of [-1, 1]) _hdPoint(B.leaf, p[0] + side[0] * w * u, y + 0.3 * w * (1 + tip * u), p[2] + side[2] * w * u, [t * (1 + 0.1 * b), t * (1 - 0.1 * b), t * (1 - 0.1 * b)], u, 2 + x);
      a += turn / n; p = add(p, mul(handDir(a), len / n));
    }
    for (let i = 0; i < n; i++) { const e = base + i * 2; B.leaf.idx.push(e, e + 1, e + 2, e + 1, e + 3, e + 2); }
  }
  // Where shoot `i` of `n` stands in a clump `R` across.
  function place(i, n, R, rnd) {
    const r = R * Math.sqrt((i + 0.4) / n), a = i * GOLD + 0.7 * (rnd() - 0.5);
    return [Math.cos(a) * r, 0, Math.sin(a) * r];
  }
  // A shoot: two ranks of swords in one plane, the innermost tallest and straightest, none of them past the clump's
  // edge. K: {n, tall [least, most] of `H`, lean [inmost, outmost], wid, sprawl (the share of its outer ones that lean far out, and are shorter), …sword's}.
  function shoot(B, foot, az, H, W, K, rnd) {
    const n = B.n(K.n, Math.ceil(K.n / 2));
    for (let i = 0; i < n; i++) {
      const k = i / Math.max(1, n - 1), side = az + (i % 2) * Math.PI + (K.flat ? 0 : 0.5 * (rnd() - 0.5)), len = H * (K.tall[1] - (K.tall[1] - K.tall[0]) * k) * (0.9 + 0.16 * rnd());
      const wide = k > 0.3 && rnd() < (K.sprawl || 0), room = (wide ? 0.7 : 0.56) * W - _hdDot(foot, handDir(side)), lean = wide ? Math.asin(Math.min(0.8, room / len, 0.5 + 0.3 * rnd())) : Math.min((K.lean[0] + K.lean[1] * k) * (0.6 + 0.8 * rnd()), 0.8 * room / len), snap = rnd() < K.snap && !wide && B.whole() ? [(K.snap > 0.3 ? 0.62 : 0.8) + (K.snap > 0.3 ? 0.25 : 0.12) * rnd(), (K.snap > 0.3 ? 2.62 : 2.25) + 0.45 * rnd()] : 0;
      sword(B, add(foot, K.flat ? add(mul(handDir(side), 0.002 + 0.0012 * i), mul(handDir(az + 1.5708), 0.0014 * (i - n / 2))) : mul(handDir(side), 0.004 + 0.004 * i)), side, 1.5708 - lean, len, K.wid * (0.8 + 0.35 * rnd()), { arch: Math.min(K.arch * (0.3 + 1.2 * rnd()) * (0.5 + 0.7 * k), Math.max(0, room - len * lean) / (0.3 * len)), roll: K.roll * (rnd() - 0.5), keel: K.keel, flat: K.flat, snap: snap, foot: K.foot, tone: 0.84 + 0.3 * rnd(), brown: rnd() < K.brown ? 0.06 + 0.2 * rnd() : 0, gold: rnd() < (K.gold || 0) ? 0.3 + 0.5 * rnd() : 0 }, rnd);
    }
  }
  const slab = (B, pts, r0, r1, sides, c) => handTube(B.pig, pts, (k) => r0 + (r1 - r0) * k, sides, c, 0);

  // ── Cattail ────────────────────────────────────────────────────────────────
  // A cylinder of thousands of tiny ends: a fine net whose every corner has a shade and a height of its own, round at
  // both ends. q: {n, sides, rough (how far the corners stand off or in, a share), taper (its tip's width, of its foot's)}.
  function club(B, at, d, len, rad, c0, c1, q, rnd) {
    const n = B.n(q.n || 46, 4), sides = B.n(q.sides || 20, 5), R = handRing(d, 0, 1), P = B.pig, base = P.pos.length / 3, v = _hdCross(d, R.r), cap = Math.min(0.5, rad * 0.9 / len), rough = q.rough || 0.025, patch = B.whole() ? q.patch || 0 : 0, ph = [rnd() * TAU, rnd() * TAU, rnd() * TAU];
    for (let i = 0; i <= n; i++) {
      const t = i / n, k = 0.7 * t + 0.3 * (0.5 - 0.5 * Math.cos(Math.PI * t)), e = Math.min(1, Math.min(k, 1 - k) / cap), r = rad * (1 + ((q.taper || 1) - 1) * k) * Math.sqrt(Math.max(0, 1 - (1 - e) * (1 - e))), p = add(at, mul(d, len * k));
      for (let j = 0; j < sides; j++) {
        const a = (j + (i % 2) * 0.5) / sides * TAU, g = rnd(), s = 0.6 * Math.sin(21 * k + ph[0] + 1.8 * Math.sin(a + ph[1])) + 0.4 * Math.sin(2 * a + 8 * k + ph[2]), w = r * (1 + rough * (2 * g - 1) + 0.2 * patch * s);
        _hdVert(P, add(p, add(mul(R.r, Math.cos(a) * w), mul(v, Math.sin(a) * w))), lit(mul(mix(c0, c1, g), 1 + patch * s), q.patch ? 0.3 : 0.1), 9, 0);
      }
    }
    for (let i = 0; i < n; i++) for (let j = 0; j < sides; j++) {
      const a = base + i * sides + j, b = base + i * sides + (j + 1) % sides;
      if (i % 2) P.idx.push(a, b + sides, a + sides, a, b, b + sides); else P.idx.push(a, b, a + sides, b, b + sides, a + sides);
    }
  }
  // The nap on a ripe club: a fine short pile all over, a shade lighter at its ends, so that its edge is soft and not turned on a lathe.
  function nap(B, at, d, len, rad, c, m, rnd) {
    for (let i = 0, n = B.n(m, 0); i < n; i++) {
      const k = 0.015 + 0.97 * (i + rnd()) / n, q = handRing(d, i * GOLD, 1.5708), w = unit(add(q.r, [0.7 * (rnd() - 0.5), 0.7 * (rnd() - 0.5), 0.7 * (rnd() - 0.5)])), g = 0.8 + 0.5 * rnd();
      handSliver(B.pig, add(add(at, mul(d, len * k)), mul(q.r, rad * (0.94 - 0.25 * Math.max(0, Math.abs(k - 0.5) * 2 - 0.9)))), w, rnd() < 0.5 ? q.t : d, 0.0009 + 0.0007 * rnd(), 0.0012, 0, lit(mul(c, g), 0.4), lit(mul(c, 1.3 * g), 0.6));
    }
  }
  // Seed coming away from it: one soft mass of down from its foot to `k1` of its length, swollen, and up one side of what
  // is still whole a ragged fringe. Tufts of the kit's hair, lying every way over a lumpy core.
  function down(B, top, d, len, rad, k1, rnd) {
    const a = hex('#f0e6d0'), b = hex('#c2a67d'), a0 = rnd() * TAU, m = B.n(Math.round(80 + 460 * k1), 0), fringe = k1 < 0.9 ? 0.3 : 0;
    club(B, add(top, mul(d, -0.02 * len)), d, len * (k1 + 0.02), rad * 1.12, mul(b, 0.9), mix(b, a, 0.6), { n: Math.round(10 + 26 * k1), sides: 14, rough: 0.12, taper: k1 < 0.9 ? 0.9 : 0.96 }, rnd);
    for (let i = 0; i < m; i++) {
      const up = i < m * fringe, k = up ? k1 + (0.9 - k1) * rnd() : k1 * (i + rnd()) / m, q = handRing(d, up ? a0 + 1.3 * (rnd() - 0.5) * (1.2 - k) : i * GOLD, 1.5708), g = rnd();
      const w = unit(add(q.r, [1.1 * (rnd() - 0.5), 1.2 * (rnd() - 0.6), 1.1 * (rnd() - 0.5)])), l = (up ? 0.007 : 0.009) + 0.005 * rnd(), c = lit(mix(b, a, 0.35 + 0.65 * g), 0.9);
      handSheet(B.fuzz, add(add(top, mul(d, len * k)), mul(q.r, rad * (up ? 0.94 : 0.98))), w, _hdCross(w, [rnd() - 0.5, rnd() - 0.5, rnd() - 0.5]), { len: l, wid: l * (1.3 + 0.5 * rnd()), rows: 1, cols: 1, profile: () => 1, uv: HAND_TUFT, col: () => c });
    }
  }
  function cattail(B, o) {
    const { rnd, H, W, stage } = o, dead = stage === 'dry', heads = stage !== 'leaf', n = B.n(22, 10), R = W * 0.35;
    const K = { n: dead ? 5 : 6, tall: [0.64, 1], lean: heads ? [0.015, 0.17] : [0.004, 0.06], wid: 0.0238, arch: heads ? 0.42 : 0.08, roll: 1.8, keel: 0.4, foot: 1, brown: dead ? 0 : stage === 'late' || stage === 'seed' ? 0.7 : 0.18, snap: dead ? 0.5 : 0.015 };
    for (let i = 0; i < n; i++) {
      const foot = place(i, n, R, rnd), az = rnd() * TAU, tall = 0.86 + 0.16 * rnd();
      shoot(B, foot, az, H * tall, W, K, rnd);
      if (!heads || i % 4 !== 1) continue;
      // Its stem, and the two spikes on it, one above the other with nothing between.
      const len = 0.232 * (0.88 + 0.24 * rnd()) * Math.min(1, H / 1.6), rad = 0.0128 * (0.92 + 0.18 * rnd()) * Math.min(1, H / 1.4), tip = add(mul(foot, 1.25), [0.05 * H * (rnd() - 0.5), H * (0.63 + 0.13 * rnd()), 0.05 * H * (rnd() - 0.5)]), pts = handPath(foot, unit(add(sub(tip, foot), [0, 0.2 * H, 0])), unit(sub(tip, foot)), _hdLen(sub(tip, foot)), B.n(5, 2), 1);
      const top = pts[pts.length - 1], d = unit(sub(top, pts[pts.length - 2])), young = stage === 'flower', stem = own(dead ? '#9a7f55' : young ? '#7d9156' : '#76905c', 0.1);
      slab(B, pts, 0.0062, 0.0042, B.n(7, 3), stem);
      const c = young ? ['#767c38', '#928e46'] : dead || stage === 'seed' ? ['#46291a', '#573721'] : stage === 'late' ? ['#5e361e', '#75482a'] : ['#6a371b', '#7f4a28'];
      club(B, top, d, young ? len * 0.85 : len, young ? rad * 0.82 : rad, hex(c[0]), hex(c[1]), { n: 96, sides: 26, rough: 0.018 }, rnd);
      if (!young) nap(B, top, d, len, rad, mix(hex(c[0]), hex(c[1]), 0.5), 1500, rnd);
      const from = add(top, mul(d, (young ? 0.84 : 0.99) * len)), long = len * (0.62 + 0.3 * rnd());
      // The upper spike sheds its pollen, withers to a ragged rod and falls to a bare wire.
      const bare = !young && stage !== 'full', tan = bare ? '#6b4a30' : '#b6976a', e = young ? d : unit(add(d, [0.16 * (rnd() - 0.5), 0, 0.16 * (rnd() - 0.5)]));
      if (young) club(B, from, d, long, rad * 0.72, hex('#8a742b'), hex('#dcc369'), { n: 64, sides: 18, rough: 0.26, taper: 0.62 }, rnd);
      else club(B, from, e, long, bare ? 0.0019 : 0.0042, mul(hex(tan), 0.75), mul(hex(tan), 1.2), { n: bare ? 16 : 40, sides: bare ? 5 : 8, rough: bare ? 0.2 : 0.42, taper: 0.55 }, rnd);
      for (let j = 0, m = B.n(young ? 420 : bare ? 10 : 60, 0); j < m; j++) {                       // what stands off it: anthers, then their rags
        const k = (j + 0.5) / m, q = handRing(e, j * GOLD, 0.5 + 1.1 * rnd()), h = hex(young ? '#c4a94f' : tan);
        handSliver(B.pig, add(add(from, mul(e, long * k)), mul(q.r, young ? rad * 0.66 * (1 - 0.36 * k) * Math.min(1, (1 - k) * 9) : 0.0022)), q.t, q.n, 0.002 + 0.002 * rnd(), 0.0024, 1, lit(near(h, 0.2, rnd), 0.3), lit(near(mul(h, 1.15), 0.2, rnd), 0.4));
      }
      // October: half of them have begun to shed, from the foot up. January: a third are pale clubs, a third half gone, the rest whole.
      const shed = (i >> 2) % 3;
      if (B.whole() && (dead ? shed !== 2 : stage === 'seed' && shed !== 1)) down(B, top, d, len, rad * (dead && !shed ? 1.06 : 1), dead && !shed ? 1 : 0.24 + 0.24 * rnd(), rnd);
    }
  }

  // ── Giant Bur-reed ─────────────────────────────────────────────────────────
  // A bur: sixty wedge-shaped nutlets, five-sided, each drawn to a beak with a dark thread for its point.
  function bur(B, c, rad, G, rnd) {
    const n = B.n(60, 0), a = hex(G.bur[0]), b = hex(G.bur[1]), k0 = lit(hex(G.bur[2]), 0.1);
    handLathe(B.pig, sub(c, [0, rad * (B.whole() ? 0.97 : 1.07), 0]), up, handEgg(rad * 1.24 + (B.whole() ? 0.7 * rad : 0.9 * rad), rad * (B.whole() ? 0.97 : 1.3), B.n(6, 3), 1, 0.5), B.n(9, 5), () => (B.whole() ? k0 : lit(a, 0.1)));
    for (let i = 0; i < n; i++) {
      const y = 1 - 2 * (i + 0.5) / n, r = Math.sqrt(1 - y * y), d = unit([Math.cos(i * GOLD) * r + 0.12 * (rnd() - 0.5), y, Math.sin(i * GOLD) * r + 0.12 * (rnd() - 0.5)]), u = _hdPerp(d), v = _hdCross(d, u), P = B.pig, base = P.pos.length / 3, w = rad * 0.4, t = 0.85 + 0.3 * rnd();
      const side = lit(mul(a, t), 0.15), crown = lit(mul(b, t), 0.2), at = rnd() * TAU, tip = add(add(c, mul(d, rad * (2.1 + 0.28 * rnd()))), mul(u, rad * 0.2 * (rnd() - 0.5)));
      for (const [h, q, s] of [[0.88, 0.96, k0], [1.26, 0.94, side], [1.5, 0.47, crown]]) for (let j = 0; j < 5; j++) { const e = at + j / 5 * TAU; _hdVert(P, add(add(c, mul(d, rad * h)), add(mul(u, Math.cos(e) * w * q), mul(v, Math.sin(e) * w * q))), s, 9, 0); }
      _hdVert(P, tip, lit(hex(G.bur[3]), 0.2), 9, 0);
      for (let e = 0; e < 2; e++) for (let j = 0; j < 5; j++) { const p = base + e * 5 + j, q = base + e * 5 + (j + 1) % 5; P.idx.push(p, q, p + 5, q, q + 5, p + 5); }
      for (let j = 0; j < 5; j++) P.idx.push(base + 10 + j, base + 10 + (j + 1) % 5, base + 15);
    }
  }
  // A head in flower: white threads lying every way over a near-black middle (the lower ones), or a pompon of cream anthers (the upper).
  function pompon(B, c, rad, n, core, c0, c1, wid, splay, rnd) {
    handLathe(B.pig, sub(c, [0, rad * 0.62, 0]), up, handEgg(rad * 1.24, rad * 0.62, B.n(5, 3), 1, 0.5), B.n(8, 4), () => lit(B.whole() ? core : c1, 0.2));
    for (let i = 0, m = B.n(n, 0); i < m; i++) {
      const y = 1 - 2 * (i + 0.5) / m, r = Math.sqrt(1 - y * y), d = unit([Math.cos(i * GOLD) * r, y, Math.sin(i * GOLD) * r]), e = handRing(d, rnd() * TAU, 1.5708), t = unit(add(d, mul(e.r, splay * (0.4 + 0.9 * rnd()))));
      handSliver(B.pig, add(c, mul(d, rad * 0.6)), t, _hdCross(d, e.r), rad * (0.42 + 0.22 * rnd()), wid, 0, lit(c0, 0.4), lit(c1, 0.55));
    }
  }
  // One not open yet: a yellow-green ball peppered with black.
  function bead(B, c, rad, rnd) {
    const a = hex('#d1d165'), b = hex('#eceb98'), k = hex('#77763a');
    handLathe(B.pig, sub(c, [0, rad, 0]), up, handEgg(rad * 2, rad, B.n(9, 3), 1, 0.5), B.n(14, 4), () => lit(rnd() < 0.14 ? mix(k, a, 0.35 * rnd()) : mix(a, b, rnd()), 0.2));
  }
  function burreed(B, o) {
    const { rnd, H, W, stage } = o, dead = stage === 'dry', n = B.n(15, 7), R = W * 0.32, s = Math.min(1, H / 1.1);
    const K = { n: dead ? 5 : 7, tall: [0.5, 0.97], lean: stage === 'leaf' ? [0.004, 0.07] : [0.03, 0.24], wid: 0.017, arch: stage === 'leaf' ? 0.12 : 0.7, roll: 1.2, keel: 0.7, foot: 0.7, brown: stage === 'seed' ? 0.3 : 0.1, gold: stage === 'seed' ? 0.12 : 0, snap: dead ? 0.55 : 0, sprawl: dead || stage === 'leaf' ? 0 : 0.4 };
    const G = { bur: dead ? ['#4d3320', '#6e4c31', '#22160e', '#2a1b11'] : stage === 'seed' ? ['#54801f', '#8aae38', '#33291a', '#45341f'] : ['#4c8420', '#86b234', '#33301a', '#45341f'] };
    for (let i = 0; i < n; i++) {
      const foot = place(i, n, R, rnd), az = rnd() * TAU;
      shoot(B, foot, az, H * (0.82 + 0.16 * rnd()), W, K, rnd);
      if (stage === 'leaf' || i % 5 > 1) continue;
      const now = stage === 'full' && i % 5 === 1 ? 'flower' : stage;      // (in its second month half are still in flower)
      // The stalk goes from side to side; at each turn a leaf of its own, and in its fold a branch.
      const nodes = 6, stalk = own(dead ? '#8b6b43' : '#a3bf52', 0.2), lean = 0.1 + 0.12 * rnd(), pts = [foot]; let p = foot, d = handDir(az, 1.5708 - lean);
      for (let j = 0; j < nodes; j++) { const l = H * (j ? 0.075 - 0.006 * j : 0.42) * (0.9 + 0.2 * rnd()); d = unit(add(handDir(az + (j % 2) * Math.PI, 1.5708 - 0.24), mul(handDir(az), lean))); if (!j) d = handDir(az, 1.5708 - lean); p = add(p, mul(d, l)); pts.push(p); }
      handTube(B.pig, pts, (k) => 0.0042 - 0.002 * k, B.n(6, 3), stalk, 0);
      for (let j = 1; j < nodes; j++) {
        const q = pts[j], side = az + (j % 2 ? 0 : Math.PI) + 0.7 * (rnd() - 0.5), l = H * (0.27 - 0.045 * j) * (0.8 + 0.4 * rnd());
        sword(B, q, side, 0.85 + 0.35 * rnd(), Math.min(l, 0.75 * W - _hdDot(q, handDir(side))), 0.015, { arch: 0.5 + 0.5 * rnd(), roll: 0.6, keel: 0.7, tone: 1.02 + 0.12 * rnd() }, rnd);
        if (j < 5) spray(B, q, handDir(side + 0.25, 0.95), 0.036, j < 4 ? 1 + (rnd() < 0.55) : 0, 5, 0.0042, now, G, stalk, s, rnd);
      }
      spray(B, p, unit(add(d, [0, 0.6, 0])), 0.036, 0, 13 + Math.round(3 * rnd()), 0.0056, now, G, stalk, s, rnd);
    }
  }
  // A branch: burs near its foot, one to a joint, and above them a rope of small round heads in two ranks, each touching
  // the next; when those have fallen, a straight stub with a brown rag at each place.
  function spray(B, at, d0, step, burs, males, big, stage, G, stalk, s, rnd) {
    const all = burs + males, side = _hdPerp(d0), d1 = unit(add(d0, [0, 0.8, 0])), pts = [at]; let p = at;
    for (let i = 1; i <= all; i++) { p = add(p, mul(unit(_hdLerp(d0, d1, i / all)), s * (i <= burs ? step : i === burs + 1 ? step * 0.6 : big * 1.04))); pts.push(p); }
    handTube(B.pig, B.whole() ? pts : [at, pts[all]], (k) => 0.0017 - 0.0007 * k, B.n(5, 3), stalk, 1);
    for (let i = 1; i <= (B.whole() ? all : burs); i++) {
      const w = i % 2 ? 1 : -1, k = (i - burs) / males, c = add(pts[i], mul(side, (i <= burs ? 0.007 : big * 0.86) * w * s));
      if (i <= burs) { if (stage === 'flower') pompon(B, c, 0.0138 * s, 330, hex('#4a4b30'), hex('#c4c9a8'), hex('#f7f7ef'), 0.0017, 1.1, rnd); else bur(B, c, (stage === 'full' ? 0.0077 : 0.0087) * (0.9 + 0.2 * rnd()) * s, G, rnd); }
      else if (stage === 'flower') { if (k < 0.4) pompon(B, c, big * 1.2 * s, 120, hex('#dbd78f'), hex('#e2dfa2'), hex('#f5f2cb'), 0.0011, 1.7, rnd); else bead(B, c, big * s * (1.12 - 0.4 * k), rnd); }
      else if (stage === 'full' ? rnd() < 0.9 : rnd() < 0.5) for (let j = 0, m = B.n(14, 0); j < m; j++) { const e = unit([rnd() - 0.5, rnd() - 0.7, rnd() - 0.5]); handSliver(B.pig, add(pts[i], mul(side, 0.0015 * w)), e, _hdPerp(e), 0.0035 + 0.002 * rnd(), 0.0024, 1, own('#43301f'), own('#75593a')); }
    }
  }

  // ── Rat Root ───────────────────────────────────────────────────────────────
  // Its spike: a blunt finger of one thickness, a little bent, set all over with round-topped knobs side by side. F: the
  // knob's two shades, the seam between them, the flecks that stand in some of the seams, and in how many.
  function finger(B, at, d0, len, rad, F, rnd) {
    const rows = B.n(38, 5), m = B.n(12, 4), line = handPath(at, d0, unit(add(d0, [0.7 * (rnd() - 0.5), 0.75, 0.7 * (rnd() - 0.5)])), len, 8, 1), P = B.pig, a = hex(F[0]), b = hex(F[1]), g = lit(hex(F[2]), 0.15), f = lit(hex(F[3]), 0.3);
    const wide = (k) => (0.86 + 0.14 * Math.min(1, k * 5) - 0.62 * Math.max(0, k - 0.35)) * Math.sqrt(Math.max(0.02, 1 - Math.pow(Math.max(0, 1 - k / 0.05), 2))) * Math.sqrt(Math.max(0.02, 1 - Math.pow(Math.max(0, (k - 0.86) / 0.14), 2)));
    const point = (i, j, r) => { const k = Math.max(0, Math.min(1, i / rows)), [p, t] = along(line, k), q = handRing(t, j / m * TAU, 1.5708); return add(p, mul(q.r, rad * r * wide(k))); };
    for (let i = 0; i <= rows; i++) for (let j = 0; j < m; j++) {
      const c = j + (i % 2) * 0.5, base = P.pos.length / 3, face = lit(mul(mix(a, b, rnd()), 0.9 + 0.2 * rnd()), 0.25), D = [[-1, 0], [0, -0.5], [1, 0], [0, 0.5]];
      _hdVert(P, point(i, c, 1.17), face, 9, 0);
      if (B.whole()) for (const [x, y] of D) _hdVert(P, point(i + x * 0.62, c + y * 0.62, 1.11), face, 9, 0);
      for (const [x, y] of D) _hdVert(P, point(i + x, c + y, 0.92), rnd() < F[4] ? f : g, 9, 0);
      for (let e = 0; e < 4; e++) { const n = (e + 1) % 4, o = base + 1, w = base + 5; P.idx.push(base, o + e, o + n); if (B.whole()) P.idx.push(o + e, w + e, o + n, o + n, w + e, w + n); }
    }
  }
  function ratroot(B, o) {
    const { rnd, H, W, stage } = o, dead = stage === 'dry', n = B.n(17, 8), R = W * 0.33;
    const K = { n: 7, tall: [0.42, 0.97], lean: stage === 'leaf' ? [0.004, 0.08] : [0.02, 0.27], wid: 0.0138, arch: stage === 'leaf' ? 0.06 : 0.36, roll: 1.1, keel: 0.25, foot: 0.8, brown: stage === 'seed' ? 0.75 : 0.08, gold: stage === 'seed' ? 0.8 : 0, snap: stage === 'seed' ? 0.14 : 0, sprawl: stage === 'seed' ? 0.4 : stage === 'leaf' ? 0 : 0.06, flat: true };
    const F = stage === 'flower' ? ['#b4bb58', '#c9ce78', '#7f8a3a', '#ece4ae', 0.3] : stage === 'full' ? ['#7ba33c', '#93b650', '#4c6f27', '#b4633a', 0.5] : dead ? ['#5d4530', '#7a5c3f', '#2f2015', '#8b6d4d', 0.2] : ['#a79a52', '#b99a55', '#655c2b', '#b06a34', 0.35];
    for (let i = 0; i < n; i++) {
      const foot = place(i, n, R, rnd), bears = stage !== 'leaf' && i >= n * 0.35 && i % 5 < 4, az = bears ? Math.atan2(foot[2], foot[0]) + 0.9 * (rnd() - 0.5) : rnd() * TAU;
      if (dead) {                                            // most of its blades lie about its foot; a few stand yet, broken, and are what the snow leaves in sight
        for (let j = 0, m = B.n(2, 1); j < m; j++) { const a = az + (j ? 2.2 : 0) + rnd(); sword(B, foot, a, 1.32 + 0.2 * rnd(), Math.min(H * (0.36 + 0.36 * rnd()), (0.56 * W - _hdDot(foot, handDir(a))) / 0.52), 0.0125, { arch: 0.35 + 0.7 * rnd(), roll: 0.8, keel: 0.4, flat: true, tone: 0.95 + 0.15 * rnd() }, rnd); }
        for (let j = 0, m = B.n(6, 3); j < m; j++) { const a = (j % 2 ? az : az + Math.PI) + 1.3 * (rnd() - 0.5), l = Math.min(H * (0.55 + 0.4 * rnd()), (0.55 * W - _hdDot(foot, handDir(a))) * 1.05); laid(B, foot, a, l, 0.013, 0.03 + 0.24 * rnd() * rnd(), 1.6 * (rnd() - 0.5), 0.85 + 0.35 * rnd()); }
        if (i % 2 === 0) sword(B, foot, az, 1.25 + 0.2 * rnd(), Math.min(H * (0.4 + 0.3 * rnd()), (0.52 * W - _hdDot(foot, handDir(az))) / 0.85), 0.012, { arch: 1.1 + 0.6 * rnd(), roll: 1, keel: 0.5, flat: true, tone: 1 }, rnd);
      } else shoot(B, foot, az, H * (0.8 + 0.2 * rnd()), W, K, rnd);
      if (!bears || dead && i % 3) continue;
      // Its stalk is one more sword, and the spike stands out from its side with the leaf going on above.
      const up1 = 0.46 + 0.15 * rnd(), side = az, at = add(foot, mul(handDir(side), 0.045)), el = 1.5708 - Math.min(0.17 + 0.14 * rnd(), Math.max(0.03, (0.62 * W - _hdLen(at)) / (0.95 * H)));      // (at the clump's outer side, where it is seen)
      sword(B, at, side, el, H * (0.78 + 0.14 * rnd()), 0.0125, { arch: 0.08, roll: 0.2, keel: 0.5, foot: 0.5, tone: 1.05, gold: K.gold ? 0.4 : 0 }, rnd);
      const from = add(at, mul(handDir(side, el), H * up1));
      handTube(B.leaf, [sub(at, [0, 0.012, 0]), from], (k) => 0.0033 - 0.0008 * k, B.n(5, 3), [1.04, 1.03, 1], 0);      // (6 mm thick: seen from its edge the leaf alone was a hair)
      finger(B, from, handDir(side + 0.5 * (rnd() - 0.5), el - (0.66 + 0.3 * rnd())), 0.07 * (0.85 + 0.3 * rnd()) * Math.min(1, H / 0.7) * (dead ? 0.8 : stage === 'flower' ? 0.92 : 1.05), 0.0072 * (stage === 'full' ? 1.12 : dead ? 0.7 : 0.96), F, rnd);
    }
  }

  // The stage a month is at: dead, a shoot, in flower (its first month), then what its flowers turn into.
  function stage(start, end, full) {
    return (p, month) => {
      if (typeof diedBack === 'function' && diedBack(p, month)) return 'dry';
      if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
      const ph = handPhase(month, p.bloom_start || start, p.bloom_end || end);
      return ph < 0 ? 'leaf' : ph < 0.2 ? 'flower' : ph < full ? 'full' : ph <= 1 ? 'late' : 'seed';
    };
  }
  const rises = { leaf: true };
  HAND_MODELS['typha latifolia'] = { key: 'typha latifolia', variants: 2, leaf: '#668b4b', skin: 'glaucous', stage: stage(6, 9, 0.9), rises: rises, card: { texel: 0.0035 }, build: cattail };
  HAND_MODELS['sparganium eurycarpum'] = { key: 'sparganium eurycarpum', variants: 2, leaf: '#87b446', skin: 'matte', stage: stage(6, 7, 2), rises: rises, card: { texel: 0.003 }, build: burreed };
  HAND_MODELS['acorus americanus'] = { key: 'acorus americanus', variants: 2, leaf: '#86b645', skin: 'matte', stage: stage(6, 7, 2), rises: rises, card: { texel: 0.0025 }, build: ratroot };
})();

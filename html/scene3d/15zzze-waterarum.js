// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// Plants made by hand (V5.01, F369): three that creep along a wet edge and rise from it. Read from iNaturalist photographs
// (their ids in brackets). The owner has reviewed none of them.
//
// WATER ARUM (Calla palustris), 0.3 m tall and 0.45 across.
// * From a green creeping root, single leaves on stout round stalks: heart-shaped, 7 to 11 cm long and nearly as wide, a
//   short point at the tip, thick and shining, their fine veins sweeping round to it, the edges often turned up
//   (84043543, 282210643, 300838134).
// * A white hood 4 to 6 cm long, oval, open nearly flat, its tip a thin green roll; its foot wrapped round the stalk;
//   before it a blunt club 2 cm long of round green knobs with flat cream-yellow dots between them (250323250, 81305007,
//   169987735, 284296229).
// * Then a head of berries as big as a thumb's end, green, red in August, the old hood out behind it, curled and a pinkish
//   grey (531843803, 308254883). The leaves go clear yellow
//   (739075369). Nothing but the root stands the winter.
//
// WATER SMARTWEED (Persicaria amphibia), 0.5 m tall and 0.75 across.
// * It has two ways of growing. On open water its oblong leaves lie flat, 6 to 11 cm, on long stalks, and only the flowers
//   stand up (128464962, 210613789, 85560444); on wet ground its stems stand, with longer pointed leaves (312010909,
//   298092224, 58446646). The catalogue's half metre is the second, so this plant stands, with leaves of the first about
//   its foot.
// * Red stems with a swollen joint and a sheath at each leaf, two to three centimetres from one to the next (551760137,
//   58446646).
// * Tight pink spikes, 2.5 to 4 cm long and 1.3 cm across: small deep pink grains at the top, the open flowers below them
//   paler with fine threads standing out (22494714, 58446635, 155970); on the lying stems shorter ones, two together
//   (210613789).
// * Brown-red dead leaves on the stems into winter (460005142).
//
// AMERICAN BROOKLIME (Veronica americana), 0.2 m tall and 0.45 across.
// * Smooth reddish stems that lie, root and turn up at the end, with pairs of oval toothed leaves, 2 to 5 cm, shining
//   (547022452, 191821562, 430566323).
// * From the angles of the upper leaves loose pairs of thin flower stalks, 6 to 12 cm long, each flower on a thread of its
//   own: 8 mm, four blue petals, the top one broadest and the lowest narrow, dark lines to a white eye, two threads
//   standing out (8234588, 145973615, 8234591, 294756543).
// * Then small round pods on the threads (145973615); the leaves turn bronze late in the year (334655860, 358445740).
//
// Estimates: how many leaves and stems of each stand in the plant's width.
(function () {
  const add = _hdAdd, sub = _hdSub, mul = _hdMul, unit = _hdUnit, lit = handLit, mix = handMix, TAU = 6.2832, GOLD = 2.39996;
  const C = {}, hex = (h) => C[h] || (C[h] = handRgb(h)), own = (h, through) => lit(hex(h), through == null ? 0.15 : through);
  const near = (c, by, rnd) => mul(c, 1 - by + 2 * by * rnd());
  const line = (part, pts, r0, r1, sides, c) => handTube(part, pts, (k) => r0 + (r1 - r0) * k, sides, c, 0);
  const gold = (t, y) => [t * (1 + 4 * y), t * (1 + 0.5 * y), t * (1 - 0.8 * y)];
  const oval = (L, R, n) => Array.from({ length: n + 1 }, (_, i) => [L * 0.5 * (1 - Math.cos(Math.PI * i / n)), R * Math.sin(Math.PI * i / n)]);

  // ── Water Arum ─────────────────────────────────────────────────────────────
  // Half a heart, from the tip round to the notch at the stalk: [across, along] of its length, the stalk's end at [0, 0].
  const HEART = [[0, 0.86], [0.011, 0.825], [0.04, 0.79], [0.115, 0.745], [0.212, 0.69], [0.292, 0.617], [0.352, 0.533], [0.396, 0.435], [0.42, 0.335], [0.427, 0.225], [0.413, 0.11], [0.376, 0.01], [0.318, -0.07], [0.244, -0.125], [0.164, -0.14],
    [0.09, -0.115], [0.032, -0.06], [0, -0.01]];
  function heart(B, at, dir, up, L, tint, curl, rnd) {
    const edge = (B.whole() ? HEART : HEART.filter((_, i) => i % 4 === 0 || i === 17)).map(([x, y]) => [x * L * (0.95 + 0.06 * rnd()), y * L]), ph = rnd() * 6;
    handRays(B, B.leaf, at, dir, up, { edge: edge, rings: B.n(5, 1), wide: 0.0006, veins: B.whole() ? [[0, 0, 1.6], [2, 0.2, 0.7], [4, 0.24, 0.8], [6, 0.24, 0.85], [8, 0.2, 0.85], [10, 0.14, 0.8], [13, 0.05, 0.7]] : null, veinTint: mul(tint, 1.2),
      rise: (x, y) => { const u = Math.abs(x) / L, v = y / L; return L * (curl * u * u * 2.2 + 0.09 * u - 0.24 * Math.max(0, v) * v + 0.018 * Math.sin(ph + v * 7 + x * 40) * u * 3); },
      tint: (x, y, f) => mul(tint, 0.95 + 0.07 * f + 0.035 * Math.cos(Math.atan2(Math.abs(x), y + 0.12 * L) * 22)) });
  }
  // Half the heart's breadth at v, near enough for handClear: full to its back lobes, narrowing to its tip.
  const round = (v) => 0.43 * Math.sqrt(Math.max(0, 1 - (v < 0.24 ? Math.pow((0.24 - v) / 0.42, 4) : Math.pow((v - 0.24) / 0.62, 2))));
  function arum(B, o) {
    const { rnd, H, W, stage } = o, s = Math.min(1.15, H / 0.3), P = B.pig, rest = stage === 'rest', young = stage === 'leaf', late = stage === 'late';
    // The root: a jointed green rod half sunk in the mud, in three branches; the leaves stand one after another along each.
    const root = own(rest ? '#76704a' : '#7f8149', 0.1), rod = (a, L) => { const pts = handPath([0, 0.0008 * s, 0], handDir(a + 0.5, 0), handDir(a - 0.4, 0.02), L, B.n(9, 2), 1); handTube(P, pts, (k) => (0.0046 + (Math.round(k * 9) % 2 ? 0.0006 : 0)) * s, B.n(7, 3), root, 1); return pts; };
    const tufts = [rod(0.4, W * 0.24), rod(2.6, W * 0.26), rod(4.6, W * 0.28)];
    handLathe(P, [0, -0.003 * s, 0], [0, 1, 0], [[0, 0.007 * s], [0.0055 * s, 0.0062 * s], [0.0085 * s, 0.003 * s], [0.009 * s, 0]], B.n(8, 4), () => root);
    if (rest) { tufts.forEach((r) => { const e = handAlong(r, 1); handLathe(P, e.at, unit(add(e.dir, [0, 0.8, 0])), handEgg(0.026 * s, 0.0048 * s, B.n(5, 2), 0.9, 0.9), B.n(7, 3), (h) => own(h > 0.6 ? '#9aa25c' : '#7f8a4c', 0.2)); }); return; }
    const set = [];
    tufts.forEach((r, c) => {
      const e0 = handAlong(r, 0.96), out0 = Math.atan2(e0.at[2], e0.at[0]), n = B.n(young ? 4 : 6, 3);
      for (let i = 0; i < n; i++) {
        // By turns to either side of the rod, the oldest furthest back and lowest, each a sheath at its foot, its blade near level.
        const node = handAlong(r, 0.98 - 0.72 * i / n), az = out0 + (i ? (i % 2 ? 1 : -1) * (0.85 + 0.8 * rnd()) : 0.5 * (rnd() - 0.5)), slack = i / n, tilt = 1.42 - 0.62 * slack - 0.18 * rnd(), len = H * (0.86 - 0.24 * slack) * (0.8 + 0.26 * rnd()) * (young ? 0.6 : 1), t = 0.88 + 0.22 * rnd(), y = late ? (rnd() < 0.8 ? 0.7 + 0.35 * rnd() : 0.15) : stage === 'seed' ? (rnd() < 0.2 ? 0.8 : 0) : 0, tint = gold(t, y);
        const L = (0.1 + 0.03 * rnd()) * s * (young ? 0.78 : 1) * (i === 0 ? 0.8 : 1), el = (i ? 0.26 : 0.6) - 0.3 * slack - 0.24 * rnd() + (young ? 0.6 : 0), curl = (young ? 0.9 : 0.16) + 0.34 * rnd();
        const q = handClear(set, (turn, tall) => { const a = az + turn, pts = handPath(add(node.at, mul(handDir(a, 0), 0.004 * s)), handDir(a, 1.5 - 0.3 * slack), handDir(a, tilt), Math.max(0.02, len * tall - L * 0.45), B.n(7, 2), 1); return { at: handAlong(pts, 1).at, dir: handDir(a, el), up: handDir(a, el + 1.5708), L: L, foot: -0.15, tip: 0.86, half: round, sag: (u, v) => curl * u * u * 2.2 + 0.09 * Math.abs(u) - 0.24 * Math.max(0, v) * v, stalk: pts }; });
        handTube(B.leaf, q.stalk, (k) => (0.0036 - 0.0014 * k + 0.0022 * Math.max(0, 0.25 - k) * 4) * s, B.n(7, 3), (k) => mul(gold(1.0, y * 0.7), k < 0.2 ? 1.12 : 1), 0);
        heart(B, q.at, q.dir, q.up, L, tint, curl, rnd);
      }
      if (young || late) return;
      for (let i = 0; i < (c === 0 ? 2 : 1); i++) {
        const az0 = [0.6, 2.7, 4.9][c] + i * 1.9 + 0.4 * rnd(), high = H * (0.62 + 0.16 * rnd());
        // (The hood, or the fruit, is a blade that stands up at the end of its stalk.)
        const q = handClear(set, (turn, tall) => { const a = az0 + 1.6 * turn, pts = handPath(e0.at, unit(add([0, 1, 0], mul(handDir(a, 0), 0.24))), unit(add([0, 1, 0], mul(handDir(a, 0), 0.42))), high * (0.6 + 0.4 * tall), B.n(6, 2), 1); return { at: handAlong(pts, 1).at, dir: [0, 1, 0], up: handDir(a, 0), L: 0.056 * s, foot: -0.05, tip: 1, half: (v) => 0.46 * Math.sqrt(Math.max(0, 1 - Math.pow(1.9 * v - 0.9, 2))), sag: () => 0, stalk: pts, az: a }; }), pts = q.stalk, az = q.az, e = handAlong(pts, 1);
        line(P, pts, 0.0034 * s, 0.0026 * s, B.n(7, 3), own('#8ea553', 0.2));
        if (stage === 'seed') fruit(B, e.at, e.dir, az, s, rnd); else hood(B, e.at, e.dir, az, s * (0.94 + 0.2 * rnd()), stage === 'full' && i % 2 === 1, rnd);
      }
    });
  }
  // Half the hood's width, foot to tip: round shoulders, then a sudden thin roll an eighth of its length.
  const HOOD = [[0, 0.27], [0.06, 0.44], [0.15, 0.7], [0.25, 0.88], [0.38, 0.98], [0.48, 1], [0.6, 0.95], [0.7, 0.89], [0.77, 0.81], [0.815, 0.68], [0.845, 0.46], [0.865, 0.2], [0.88, 0.05], [1, 0.022]];
  function hood(B, c, d, az, s, old, rnd) {
    const P = B.pig, white = hex(old ? '#e9efd2' : '#fdfbf1'), green = hex('#a9bd72'), L = 0.046 * s, back = mix(hex('#dfe6c4'), white, 0.5), wav = rnd() * 6, dir = unit(add(mul(handDir(az, 0), -0.12), [0, 1, 0])), face = unit(add(handDir(az, 0), [0, 0.18, 0]));
    // An oval cup close behind the club: its foot wraps the stalk, its sides turn forward, its tip is a thin green roll.
    const shape = (x) => { let i = 1; while (i < HOOD.length - 1 && HOOD[i][0] < x) i++; const [x0, y0] = HOOD[i - 1], [x1, y1] = HOOD[i], k = Math.max(0, Math.min(1, (x - x0) / (x1 - x0))); return y0 + (y1 - y0) * k; }, at = handSurface(sub(sub(c, mul(d, 0.005 * s)), mul(face, 0.0028 * s)), dir, face, { len: L * 1.2, wid: 0.049 * s, profile: shape, cup: (x) => (x < 0.3 ? 2.3 - 3.1 * x : 1.37 - 0.75 * (x - 0.3)), bend: (x) => -0.3 + 0.66 * x - 0.3 * x * x, relief: (x, u) => (0.1 * Math.sin(wav + x * 6 + (u > 0 ? 1.7 : 0)) - 0.12) * u * u * u * u + 0.012 * Math.cos(u * 21) * Math.min(1, 6 * (0.8 - x)) });
    // Its shoulders stand a little above the foot of the tail, with a notch between them.
    const lobed = (x, u, l) => add(at(x, u, l), mul(dir, x > 0.9 ? 0 : L * 0.13 * Math.max(0, x - 0.62) / 0.28 * Math.sin(Math.PI * Math.min(1, Math.abs(u)))));
    handSkin(P, lobed, B.n(30, 5), B.n(12, 2), (x, u) => lit(mul(mix(white, green, x > 0.9 ? 0.9 : Math.max(0, 0.5 - 2.6 * x) + 0.05 + 0.05 * Math.cos(u * 21)), 0.9 + 0.1 * Math.min(1, Math.abs(u) + x)), 0.42), (x, u) => mix(back, green, x > 0.9 ? 0.9 : x < 0.16 ? 0.6 : 0.16 * Math.abs(Math.cos(u * 8))));
    // The club stands on a short stalk of its own, clear of the hood's foot.
    const stand = unit(add(d, mul(handDir(az, 0), 0.1))), c1 = add(c, mul(stand, 0.0065 * s)); line(P, [c, c1], 0.0025 * s, 0.0024 * s, B.n(6, 3), own('#a9bd72', 0.25));
    club(B, c1, stand, 0.019 * s, 0.0042 * s, old, s, rnd);
  }
  // The club: green knobs in a sunflower's order up a short rod, and flush between them the cream-yellow dots of the pollen.
  function club(B, c, d, L, R, old, s, rnd) {
    const P = B.pig, e = add(c, mul(d, 0.004 * s)), n = B.n(92, 10), knob = hex(old ? '#7f9f43' : '#a9bb5c'), lime = hex(old ? '#97b558' : '#c9d27c');
    line(P, [c, add(e, mul(d, L * 0.9))], 0.0026 * s, R * 0.8, B.n(7, 4), own('#b9c67c', 0.2));
    for (let i = 0; i < n; i++) {
      const k = (i + 0.4) / n, g = handRing(d, i * GOLD, 1.45 - 1.25 * Math.pow(k, 5)), at = add(add(e, mul(d, L * k * 0.96)), mul(g.r, R * 0.62 * Math.sqrt(Math.max(0, 1 - Math.pow(k, 6))))), r = R * 0.35;
      handLathe(P, at, g.t, [[0, r], [r * 0.75, r * 0.9], [r * 1.3, r * 0.45], [r * 1.42, 0]], B.n(5, 3), (h) => lit(mix(knob, lime, h * 0.8), 0.3));
      if (B.whole()) for (let j = 0; j < 3; j++) { const f = handRing(g.t, j * 2.1 + i, 1.5708), w = (0.00085 + 0.0003 * rnd()) * s; handStar(P, add(add(at, mul(f.r, r * 1.12)), mul(g.t, r * (0.95 + 0.4 * rnd()))), g.t, i + j, 4, [w, -0.0002 * s], [w * 0.8, -0.0002 * s], own(old ? '#d8c67c' : '#fbf2b4', 0.45), own(old ? '#b59a55' : '#ecd674', 0.4)); }
    }
  }
  function fruit(B, c, d, az, s, rnd) {
    const P = B.pig, n = B.n(40, 12), L = 0.026 * s, R = 0.0088 * s;
    line(P, [c, add(c, mul(d, L))], 0.003 * s, 0.004 * s, B.n(6, 3), own('#a33a2c', 0.2));
    for (let i = 0; i < n; i++) { const k = (i + 0.4) / n, g = handRing(d, i * GOLD, 1.5 - 1.3 * Math.pow(k, 4)), at = add(add(c, mul(d, 0.003 * s + L * k * 0.92)), mul(g.r, R * 0.42 * Math.sqrt(Math.max(0, 1 - Math.pow(k, 5))))), r = 0.0036 * s * (0.9 + 0.2 * rnd()), red = near(hex(rnd() < 0.12 ? '#c65a34' : '#c5252a'), 0.09, rnd); handLathe(P, at, g.t, [[0, r * 0.7], [r * 0.7, r], [r * 1.35, r * 0.72], [r * 1.7, 0]], B.n(8, 4), (h) => lit(mix(red, hex('#e8655a'), h * 0.4), 0.15)); if (B.whole()) handStar(P, add(at, mul(g.t, r * 1.66)), g.t, i, 4, [r * 0.24, -0.0001 * s], [r * 0.17, -0.0001 * s], own('#3c1a14', 0), own('#7a2a20', 0)); }
    // The hood stays for a while beside them, out and up, curled and gone a dull pinkish grey.
    const w0 = hex('#c9b2a8'), w1 = hex('#a78a7c'), ph = rnd() * 6;
    if (B.whole()) handSkin(P, handSurface(c, handDir(az, 0.62), handDir(az, 2.19), { len: 0.042 * s, wid: 0.028 * s, profile: handOutline(0.45, 0.5, 0.9, 0.9), cup: (x) => 1.9 - 0.7 * x, bend: (x) => -0.3 + 1.1 * x * x, twist: (x) => 0.7 * x, relief: (x, u) => 0.16 * Math.sin(ph + x * 9 + u * 2) * u * u }), 10, 8, (x, u) => lit(mul(mix(w0, w1, Math.max(0, x - 0.5) * 1.6), 0.94 + 0.06 * Math.cos(u * 16)), 0.4), (x) => mix(w0, w1, 0.4 + 0.5 * x));
  }

  // ── Water Smartweed ────────────────────────────────────────────────────────
  // An oblong leaf with a pale midrib, a little wavy at the edge.
  function strap(B, at, dir, up, L, wid, tint, fall, rnd, flat) {
    const ph = rnd() * 6, lobe = handOutline(flat ? 0.45 : 0.34, 0.32, flat ? 0.8 : 1.12, flat ? 0.75 : 0.62), shape = handSurface(at, dir, up, { len: L, wid: wid, profile: lobe, cup: flat ? 0.1 : 0.2, bend: (x) => (flat ? 0.02 : 0.1) - fall * x * x, relief: (x, u) => (flat ? 0.02 : 0.09) * Math.sin(ph + x * 9 + (u > 0 ? 1.9 : 0)) * u * u });
    handSkin(B.leaf, shape, B.n(9, 2), B.n(4, 2), (x, u) => mul(tint, 0.94 + 0.08 * Math.abs(u)), null, (x, u) => [u, x]);
  }
  function smartweed(B, o) {
    const { rnd, H, W, stage } = o, s = Math.min(1.12, H / 0.5), dead = stage === 'dry', young = stage === 'leaf', n = B.n(9, 6), P = B.pig, red = own(dead ? '#7a4a34' : '#9c6a50', 0.15), dusk = own(dead ? '#7a4a34' : '#8f9a5a', 0.2);
    const hue = (t, old) => (dead ? [t * 1.25, t * 0.62, t * 0.55] : [t * (1 + 0.9 * old * old), t * (1 - 0.2 * old), t * (1 - 0.2 * old)]);
    // Upright stems, as on wet ground.
    for (let c = 0; c < n; c++) {
      const a0 = c * GOLD + 0.5 * rnd(), R = W * 0.25 * Math.sqrt((c + 0.2) / n), foot = [Math.cos(a0) * R, 0, Math.sin(a0) * R], tall = H * (c < 3 ? 0.74 + 0.08 * rnd() : 0.48 + 0.24 * rnd()) * (young ? 0.6 : 1), pts = handPath(foot, handDir(a0, 1.2), handDir(a0 + 0.4, 1.5), tall, B.n(10, 3), 1), joints = B.n(young ? 6 : 9, 5);
      handTube(P, pts, (k) => (0.0027 - 0.0011 * k) * s, B.n(6, 3), (k) => (k < 0.45 || c % 3 === 0 ? red : dusk), 0);
      for (let i = 0; i < joints; i++) {
        const k = 0.1 + 0.8 * i / (joints - 1), q = handAlong(pts, k), az = a0 + 0.8 + i * 2.6 + 0.4 * rnd(), l = (0.15 - 0.1 * Math.abs(k - 0.42)) * (0.8 + 0.3 * rnd()) * s, t = 0.86 + 0.26 * rnd(), old = stage === 'seed' ? rnd() : 0;
        // The joint, swollen and dark, and above it a papery sheath close about the stem.
        if (B.whole()) { const r0 = (0.0027 - 0.0011 * k) * s; handLathe(P, sub(q.at, mul(q.dir, 0.001 * s)), q.dir, [[0, r0], [0.0009 * s, r0 * 1.36], [0.0026 * s, r0 * 1.2], [0.0115 * s, r0 * 1.12]], 6, (h) => (h < 0.2 ? own('#87493a', 0.15) : lit(mix(hex(k < 0.45 || c % 3 === 0 ? '#9c6a50' : '#8f9a5a'), hex('#b39478'), 0.35 * h), 0.2))); }
        if (dead && (i % 3 === 1 || q.at[1] < 0.95 * l)) continue;
        const el = dead ? -0.5 : 0.62 + 0.45 * k - 0.35 * rnd(), foot2 = add(q.at, mul(handDir(az, el + 0.2), 0.016 * s));
        handTube(B.leaf, [q.at, foot2], 0.0011 * s, B.n(5, 3), [1.2, 0.9, 0.82], 0);
        strap(B, foot2, handDir(az, el), handDir(az, el + 1.5708), l * (k > 0.8 ? 0.8 : 1), l * (0.32 - 0.15 * Math.max(0, k - 0.5)), hue(t, old), dead ? 1.5 : 0.55, rnd, false);
      }
      // The tip: a few narrow young leaves, one above another, near upright.
      if (!dead) for (let i = 0; i < B.n(3, 1); i++) { const q = handAlong(pts, 0.94 + 0.03 * i), az = a0 + 2 + i * 2.5, el = 0.95 + 0.16 * i + 0.15 * rnd(), l = (0.074 - 0.016 * i) * (0.85 + 0.3 * rnd()) * s, t = 1.0 + 0.2 * rnd(); strap(B, q.at, handDir(az, el), handDir(az, el + 1.5708), l, l * 0.21, stage === 'seed' ? hue(t, 0.4 * rnd()) : [t * 1.08, t, t * 0.95], 0.35, rnd, false); }
      if (young) continue;
      const e = handAlong(pts, 1), heads = c < 2 ? 2 : 1;
      for (let j = 0; j < heads; j++) { const g = j ? handRing(e.dir, a0 + 2, 0.5).t : e.dir, from = j ? handAlong(pts, 0.9).at : e.at, l = H * (0.13 + 0.05 * rnd()) * (j ? 0.75 : 1), ped = handPath(from, g, unit(add(g, [0, 0.8, 0])), l, B.n(4, 1), 1), q = handAlong(ped, 1); line(P, ped, 0.0013 * s, 0.0011 * s, B.n(5, 3), red); spike(B, q.at, q.dir, s * (j ? 0.85 : 1.15) * (0.9 + 0.25 * rnd()), stage, rnd, (c + j) % 3 === 1 ? 'shut' : ''); }
    }
    // Its other way of growing: stems that run out flat on the water, or the mud, their oblong leaves lying to either side.
    for (let c = 0; c < B.n(5, 3); c++) {
      if (dead) break;
      const a0 = c * 1.2566 + 0.4 + 0.5 * rnd(), from = W * 0.08, run = W * (0.32 + 0.07 * rnd()) * (young ? 0.75 : 1), up = 0.024 * s, pts = handPath([Math.cos(a0) * from, up, Math.sin(a0) * from], handDir(a0, 0), handDir(a0 + 0.5 * (rnd() - 0.5), 0), run, B.n(6, 1), 1), m = B.n(9, 3);
      handTube(P, pts, (k) => (0.0021 - 0.0007 * k) * s, B.n(6, 3), red, 0);
      for (let i = 0; i < m; i++) {
        const q = handAlong(pts, 0.14 + 0.86 * (i + 0.5) / m), turn = Math.atan2(q.dir[2], q.dir[0]) + (i % 2 ? 1 : -1) * (i === m - 1 ? 0.25 : 0.95 + 0.3 * rnd()), L = (0.082 + 0.022 * rnd()) * s * (young ? 0.8 : 1), t = 0.92 + 0.2 * rnd(), foot = add(q.at, mul(handDir(turn, 0.05), (0.03 + 0.018 * rnd()) * s));
        handTube(B.leaf, [q.at, foot], 0.0011 * s, B.n(4, 3), [1.3, 0.85, 0.8], 0);
        strap(B, foot, handDir(turn, 0.02), [0, 1, 0], L, L * 0.33, stage === 'seed' ? hue(t, 0.5 + 0.5 * rnd()) : i % 4 === 3 ? [t * 1.25, t * 0.88, t * 0.86] : [t, t, t], 0.05, rnd, true);
      }
      if (young) continue;
      // Its heads are rounder, and stand two by two.
      const q = handAlong(pts, 0.88), ped = handPath(q.at, handDir(a0, 1.1), [0, 1, 0], 0.085 * s * (0.85 + 0.35 * rnd()), B.n(4, 1), 1), e = handAlong(ped, 1), fork = handAlong(ped, 0.62), two = handPath(fork.at, handDir(a0 + 1.6, 0.9), handDir(a0 + 1.6, 1.4), 0.032 * s, B.n(3, 1), 1), e2 = handAlong(two, 1);
      line(P, ped, 0.0014 * s, 0.0011 * s, B.n(5, 3), red); spike(B, e.at, e.dir, s * (0.95 + 0.2 * rnd()), stage, rnd, 'round');
      if (B.whole()) { line(P, two, 0.0011 * s, 0.001 * s, 5, red); spike(B, e2.at, e2.dir, s * (0.8 + 0.15 * rnd()), stage, rnd, 'round'); }
    }
  }
  // `how`: 'shut', none of it open yet, slender and deep pink to its foot; 'round', the short head of a stem on the water; or neither.
  function spike(B, c, d, s, stage, rnd, how) {
    const P = B.pig, round = how === 'round', shut = how === 'shut' && stage === 'flower', L = (round ? 0.021 : shut ? 0.036 : 0.034) * s, R = (round ? 0.0046 : shut ? 0.0031 : 0.0038) * s, n = B.n(round ? 60 : 84, 12), rose = hex('#e2699b'), deep = hex('#d04379'), pale = hex('#f6c3d9'), foot = hex('#a53a60'), seedy = stage === 'seed' || stage === 'dry', brown = hex('#8a4a3c');
    line(P, [c, add(c, mul(d, L * 0.95))], 0.002 * s, 0.0008 * s, 4, own(seedy ? '#8a5a44' : '#c77f86', 0.2));
    for (let i = 0; i < n; i++) {
      const k = (i + 0.4) / n, r = R * (1 - 0.72 * Math.pow(k, 2.4)), g = handRing(d, i * GOLD, 1.12 - 0.62 * k * k), at = add(add(c, mul(d, L * k)), mul(g.r, r * 0.45)), open = !seedy && !shut && k < (round ? 0.72 : stage === 'full' ? 0.62 : 0.36) && rnd() < 0.8;
      if (seedy && rnd() < (stage === 'dry' ? 0.6 : 0.2)) continue;
      if (!open) { const l = (0.0052 - 0.0019 * k) * s, col = seedy ? near(mix(brown, hex('#b5756a'), stage === 'dry' ? 0 : 0.5), 0.12, rnd) : near(mix(rose, deep, k), 0.07, rnd); // Each bud a small egg by itself, dark at its foot, so that one is seen from the next.
        handLathe(P, at, g.t, [[0, l * 0.12], [l * 0.34, l * 0.31], [l * 0.7, l * 0.32], [l, 0]], B.n(6, 3), (h) => lit(seedy ? col : h < 0.2 ? foot : mix(col, pale, 0.3 * Math.max(0, h - 0.4)), 0.35)); continue; }
      // An open flower: a five-sided bell whose lips spread, and threads standing out of it.
      const turn = rnd() * TAU, rim = mix(pale, hex('#ffffff'), 0.15 + 0.3 * rnd()), base = mix(rose, pale, 0.35), e = add(at, mul(g.t, 0.0026 * s));
      handLathe(P, at, g.t, [[0, 0.0006 * s], [0.0014 * s, 0.0015 * s], [0.0042 * s, 0.0025 * s]], 5, (h) => lit(mix(base, rim, h), 0.45));
      handStar(P, add(at, mul(g.t, 0.0022 * s)), g.t, turn, 5, [0.0033 * s, 0.0024 * s], [0.0027 * s, 0.002 * s], lit(mix(rose, pale, 0.45), 0.4), lit(rim, 0.55));
      if (B.whole()) for (let j = 0; j < 3; j++) { const p = handRing(g.t, turn + j * 2.09, 0.34), sd = _hdCross(p.t, p.n), l = 0.0062 * s; handSliver(P, e, p.t, sd, l, 0.00028 * s, 0.00024 * s, lit(pale, 0.6), lit(pale, 0.6)); handKite(P, add(e, mul(p.t, l)), p.t, sd, 0.0007 * s, 0.0007 * s, 0.5, own('#d890b0', 0.4), own('#b76a92', 0.4)); }
    }
  }

  // ── American Brooklime ─────────────────────────────────────────────────────
  // A toothed oval leaf on a short stalk, its midrib sunk.
  const LEAF = (x) => (x < 0.42 ? 0.22 + 0.78 * Math.pow(Math.sin(1.5708 * x / 0.42), 0.85) : Math.pow(Math.max(0, 1 - Math.pow((x - 0.42) / 0.595, 2.1)), 0.68));
  function oval2(B, at, az, el, L, wid, tint, fall, rnd) {
    const dir = handDir(az, el), up = handDir(az, el + 1.5708), whole = B.whole(), rows = B.n(14, 2), ph = rnd() * 6, at2 = handSurface(add(at, mul(dir, 0.003)), dir, up, { len: L, wid: wid, profile: LEAF, cup: 0.42, bend: (x) => 0.16 - (fall + 0.25) * x, twist: (x) => 0.2 * Math.sin(ph) * x, relief: (x, u) => 0.05 * Math.min(1, Math.abs(u) * 3) + 0.05 * Math.sin(ph + x * 8 + (u > 0 ? 2 : 0)) * u * u });
    if (whole) handTube(B.leaf, [at, add(at, mul(dir, 0.0045))], 0.0008, 4, [1.2, 0.9, 0.8], 0);
    handSkin(B.leaf, (x, u) => at2(x, Math.abs(u) > 0.99 && whole ? u * (Math.round(x * rows) % 2 ? 1.012 : 0.975) : u), rows, B.n(4, 2), (x, u) => mul(tint, 0.95 + 0.07 * Math.abs(u)), null, (x, u) => [u, x]);
  }
  function brooklime(B, o) {
    const { rnd, H, W, stage } = o, s = Math.min(1.15, H / 0.2), dead = stage === 'dry', young = stage === 'leaf', n = B.n(dead ? 6 : 13, 7), P = B.pig;
    for (let c = 0; c < n; c++) {
      const at = c * GOLD + 0.4 * rnd(), out = Math.sqrt((c + 0.15) / n), a0 = at + 1.5 * (rnd() - 0.5) + (c % 3 === 0 ? 2.2 : 0), creep = W * (0.2 + 0.16 * rnd()), foot = [Math.cos(at) * W * 0.36 * out - Math.cos(a0) * creep, 0.004, Math.sin(at) * W * 0.36 * out - Math.sin(a0) * creep], rise = Math.min(H * (0.72 - 0.2 * out), W * 0.6) * (0.75 + 0.35 * rnd()) * (young ? 0.6 : dead ? 0.3 : 1);
      // It runs along the mud, then turns up.
      const pts = handPath(foot, handDir(a0, 0.02), handDir(a0, 0.05), creep, B.n(4, 1), 1), up = handPath(handAlong(pts, 1).at, handDir(a0, 0.22), handDir(a0 + 0.6, 1.4), rise, B.n(7, 2), 0.7), all = pts.concat(up.slice(1)), tan = own(dead ? '#7d5a44' : '#ab8470', 0.2), stem = own(dead ? '#7d5a44' : rnd() < 0.45 ? '#a27a62' : '#97a266', 0.2), m = B.n(young ? 6 : 7, 4);
      // Dull pinkish tan where it creeps, greener where it stands.
      handTube(P, all, (k) => (0.0019 - 0.0007 * k) * s, B.n(6, 3), (k) => (k < 0.55 ? tan : stem), 0);
      for (let i = 0; i < m; i++) {
        // A pair at every joint, about a leaf's length apart, closing up at the tip.
        const k = 0.1 + 0.89 * (1 - Math.pow(1 - i / (m - 1), 1.25)), q = handAlong(all, k), az = a0 + (i % 2 ? 1.5708 : 0) + 0.3 * rnd(), top = i / (m - 1), l = (0.041 - 0.01 * top * top) * (0.82 + 0.34 * rnd()) * s * (i === m - 1 ? 0.72 : i === 0 ? 0.75 : 1), low = q.at[1] < 0.02, late = stage === 'late' ? 0.55 + 0.6 * rnd() : dead ? 1.2 : rnd() < 0.08 ? 0.5 : 0;
        for (const side of [0, Math.PI]) { const t = 0.88 + 0.22 * rnd(), el = (low ? 0.22 : 0.35 + 0.4 * top) + 0.2 * rnd(); oval2(B, q.at, az + side, el, l, l * (0.62 + 0.08 * rnd()), [t * (1 + 0.75 * late), t * (1 - 0.24 * late), t * (1 - 0.2 * late)], 0.26, rnd); }
        if (young || dead || stage === 'late' || c > 9 || i < m * 0.5 || i === m - 1) continue;
        for (const side of rnd() < 0.45 ? [0, Math.PI] : [0]) spray(B, q.at, az + side + 0.5, (0.08 + 0.035 * rnd()) * s, stage, top, s, rnd);
      }
    }
  }
  // A loose flower stalk: seeds low on it, open flowers, then buds crowded at the tip.
  function spray(B, at, az, L, stage, top, s, rnd) {
    const P = B.pig, pts = handPath(at, handDir(az, 0.95), handDir(az, 1.3), L, B.n(5, 1), 1), green = own('#8fa45c', 0.25), n = B.n(18, 6), blue = mix(hex('#5474dc'), hex('#7189e4'), rnd());
    line(P, pts, 0.0007 * s, 0.0004 * s, B.n(4, 3), green);
    for (let i = 0; i < n; i++) {
      // The lower half far apart on long threads, two or three pods and then the open flowers; the upper half a tight cone of buds.
      const f = (i + 0.5) / n, tip = Math.max(0, f - 0.5) * 2, k = tip ? 0.86 + 0.14 * tip : 0.34 + 0.96 * f, q = handAlong(pts, k), g = handRing(q.dir, i * GOLD, tip ? 0.85 - 0.6 * tip : 1.15 - 0.6 * k * k), what = k < (stage === 'flower' ? 0.44 : stage === 'full' ? 0.62 : 2) ? 'pod' : tip ? 'bud' : 'open', l = (tip ? 0.0042 - 0.0026 * tip : 0.0135 - 0.0035 * k) * s * (0.85 + 0.3 * rnd()), e = add(q.at, mul(g.t, l));
      if (B.whole()) handSliver(P, q.at, g.t, _hdCross(g.t, g.n), l, 0.0006 * s, 0.0006 * s, green, green);
      if (what === 'open') { if (B.whole() || i % 2) speedwell(B, e, unit(add(g.t, [0, 0.35, 0])), blue, s, rnd); }
      else if (what === 'bud') handLathe(P, sub(e, mul(g.t, 0.0004 * s)), g.t, handEgg(0.0038 * s * (1.1 - 0.45 * tip), 0.0013 * s * (1.1 - 0.35 * tip), B.n(4, 2), 1, 0.6), B.n(6, 3), (h) => own(h > 0.66 && tip < 0.45 ? '#8196dc' : '#8fa85a', 0.3));
      else { handLathe(P, e, g.t, oval(0.0032 * s, 0.0016 * s, B.n(3, 2)), B.n(6, 3), () => own(stage === 'seed' ? '#a3a35e' : '#94ad62', 0.25)); if (B.whole()) for (let j = 0; j < 4; j++) { const p = handRing(g.t, j * 1.5708, 0.85); handSliver(P, e, p.t, _hdCross(p.t, p.n), 0.0032 * s, 0.0013 * s, 0, green, green); } }
    }
  }
  // Four petals: the top one broad, the lowest narrow. `a` the way it looks.
  function speedwell(B, c, a, blue, s, rnd) {
    const P = B.pig, U = unit(sub([0, 1, 0], mul(a, a[1]))), V = _hdCross(a, U), pale = mix(blue, hex('#ffffff'), 0.16), dark = lit(hex('#4b3a9c'), 0.3);
    for (let j = 0; j < 4; j++) {
      const th = j * 1.5708 + 0.05 * (rnd() - 0.5), r = add(mul(U, Math.cos(th)), mul(V, Math.sin(th))), t = unit(add(r, mul(a, 0.24))), n = unit(sub(a, mul(r, 0.24))), wid = [0.005, 0.0041, 0.0023, 0.0041][j] * s, at = handSurface(add(c, mul(a, 0.0008 * s)), t, n, { len: [0.0043, 0.0045, 0.0044, 0.0045][j] * s, wid: wid, profile: (x) => (x < 0.6 ? 0.13 + 0.87 * Math.pow(Math.sin(1.5708 * x / 0.6), 1.2) : Math.pow(Math.max(0, 1 - Math.pow((x - 0.6) / 0.42, 2.2)), 0.55)), cup: 0.35, bend: (x) => 0.1 - 0.3 * x });
      handSkin(P, at, B.n(5, 1), 2, (x, u) => lit(mix(x < 0.12 ? hex('#ffffff') : blue, pale, x < 0.12 ? 0.2 : 0.4 * Math.abs(u)), 0.5), () => mix(blue, hex('#c9cbe6'), 0.25));
      if (B.whole()) for (const u of j === 2 ? [0] : [-0.32, 0, 0.32]) handVein(P, at, [0.12, u], [0.56, u * 1.5], 0.00016 * s, 1, dark, wid);
    }
    if (!B.whole()) return;
    handStar(P, add(c, mul(a, 0.0013 * s)), a, 0.4, 6, [0.0007 * s, 0], [0.0006 * s, 0], own('#dfe9b4', 0.5), own('#f4f6ee', 0.6));
    for (const u of [-1, 1]) { const t = unit(add(add(mul(a, 0.75), mul(V, u * 0.75)), mul(U, -0.1))), e = add(c, mul(t, 0.0044 * s)); handSliver(P, c, t, U, 0.0044 * s, 0.00035 * s, 0.0003 * s, own('#e8e6f6', 0.6), own('#e8e6f6', 0.6)); handKite(P, e, t, U, 0.0012 * s, 0.0008 * s, 0.5, own('#efeaf4', 0.5), own('#a9a3c8', 0.5)); }
    handSliver(P, c, unit(add(a, mul(U, -0.35))), V, 0.005 * s, 0.0003 * s, 0.0003 * s, own('#b7a3d6', 0.5), own('#d9c9ec', 0.5));
  }

  const died = (p, month) => typeof diedBack === 'function' && diedBack(p, month), little = (p) => (p.opacity == null ? 1 : p.opacity) < 0.25;
  const year = (start, end, late, up, rests, over) => (p, month) => {
    const bare = rests ? 'rest' : 'dry';            // both names here: the suite builds the stages it reads in this function
    if (died(p, month)) return bare;
    if (little(p)) return 'leaf';
    const ph = handPhase(month, p.bloom_start || start, p.bloom_end || end);
    return ph < -up || ph > (over || 4.5) ? bare : ph < 0 ? 'leaf' : ph < 0.99 ? 'flower' : ph <= 1 ? 'full' : ph > late ? 'late' : 'seed';
  };
  const model = (key, row) => Object.assign({ key: key, variants: 2, rises: { leaf: true }, card: { texel: 0.0025 } }, row);
  HAND_MODELS['calla palustris'] = model('calla palustris', { leaf: '#5c9a3c', skin: 'glaucous', stage: year(6, 7, 2.5, 2.5, true), build: arum });
  HAND_MODELS['persicaria amphibia'] = model('persicaria amphibia', { leaf: '#457f4a', skin: 'glaucous', stage: year(6, 9, 9, 2.5, false, 2.5), build: smartweed });
  HAND_MODELS['veronica americana'] = model('veronica americana', { leaf: '#5f9c46', stage: year(6, 8, 2.5, 2.5, false), build: brooklime });
})();

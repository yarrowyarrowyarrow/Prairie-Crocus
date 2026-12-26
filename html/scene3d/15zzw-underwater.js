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
// * Long shoots like foxtails that fork and fork (570827090, 131762229), a mat of them with little water between (46868956), green,
//   bronze and crowded at the tip, ringed with fours of feathers 3 cm long, each a rib with some seven pairs of threads that lean
//   toward its end (274883604).
// * Spikes 5 to 9 cm tall stand out of the weed (46868956, 543119143), red-stemmed: a crimson knob of buds at the top, yellow
//   stamens under it, cream nutlets below in rings with gaps between (178111355, 178111347); a dull pink stem and dark nutlets in
//   fruit (181288546).
//
// SAGO PONDWEED (Stuckenia pectinata), 0.75 m across.
// * Threads under a millimetre wide and 5 to 14 cm long (4979526, in the hand), some four thousand, in locks that all bend the way the
//   water runs, with dark water between them (131252565, 68670400), green to olive; on top a few straw-coloured stems that fork,
//   with a fan of threads at each fork (150019714).
// * Its spikes lie on the water: five knots of brown cups on a pinkish thread, the last two touching (32910457, 580664402).
//
// COMMON BLADDERWORT (Utricularia vulgaris), 0.75 m across. It has no root.
// * Half a dozen long stems that fork and cross, like feather boas, bronze to olive, their leaves forked and forked again into
//   hairs (275643285, 558451442, 82745209), and among the hairs the traps: black, or green when young, 2 to 3 mm (82745209).
// * The flower stalk is as thin as a straw, dark red on three in four (200929285, 200929297, 200929313, 23261039) and tan on the
//   rest, 10 to 13 cm tall here (15 to 20 in 200929285; the catalogue's height is 10 cm), with six to eight flowers on its upper half, the older stalks arched over with a pointed pod (17661262). The flower is 1.8 cm,
//   a yellow snapdragon: a mouth shut by an orange cushion streaked red-brown, a lip that stands behind it, a broader one that hangs
//   before it, a spur beneath (409748434, 23261039).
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
  // What of it lies deeper, too dim to make out: one dark ribbon under a whole shoot, half as wide as its threads reach
  // (`half`, by how far along), notched along its edges as finely as the leaves stand (a smooth edge is cut paper) and drawn in
  // at both ends, so that no edge of it shows. Without it the pond's black shows
  // between the threads, where in the photographs the darkest fifth is still weed (558451442, 131252565). It is in `B.pig`,
  // a colour of its own: the leaf shader takes a leaf's darkness for shade, three tenths of it in the sun, and there it was
  // as bright as the threads. (A dark blade under each leaf instead was the teeth of a saw from two metres.)
  // `from`: how far along the first leaf is. It is a point at both ends.
  function murk(B, pts, len, half, dark, from, rnd) {
    const P = B.pig, b = P.pos.length / 3, n = 2 * Math.max(2, Math.ceil(len / 0.0095));
    for (let i = 0; i <= n; i++) {
      const k = i / n, q = handAlong(pts, k), l = Math.hypot(q.dir[0], q.dir[2]) || 1;
      for (const v of [-1, 1]) { const g = v * half(k) * Math.max(0, Math.min(1, (k * len - from) / 0.035, (1 - k) * len / 0.03)) * (i % 2 ? 0.85 + 0.75 * rnd() : 0.3 + 0.25 * rnd()), f = i % 2 ? 0.003 / l : 0; _hdVert(P, [q.at[0] - q.dir[2] / l * g + q.dir[0] * f, 0.0007, q.at[2] + q.dir[0] / l * g + q.dir[2] * f], dark, 9, 0); }
    }
    for (let i = 0; i < n; i++) { const a = b + 2 * i; P.idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
  }
  // How thick a stem is along itself, `r0` to `r1`, drawn out to a thread at both its ends (an end cut square is a twig's).
  const drawn = (r0, r1, len) => (k) => (r0 + (r1 - r0) * k) * Math.min(1, 0.2 + k * len / 0.045, 0.2 + (1 - k) * len / 0.035);
  // A stem that wanders over the water from `from`, at height `y`.
  function drift(from, az, len, wander, n, y, rnd) {
    const sunk = from[1] <= 0, pts = [[from[0], sunk ? -0.004 : from[1], from[2]]]; let a = az; const w = wander * (rnd() < 0.5 ? -1 : 1), ph = rnd() * 6;
    for (let i = 1; i <= n; i++) { a += w * Math.sin(ph + 3.4 * i / n) / n * 2; const p = pts[i - 1], s = len / n; pts.push([p[0] + Math.cos(a) * s, i === 1 && sunk ? 0.001 : Math.max(0.0008, y * (0.8 + 0.4 * Math.sin(ph + 5 * i / n))), p[2] + Math.sin(a) * s]); }
    return pts;
  }

  // The `i`th of `n` such stems, by where its middle is, so that they lie all over the patch and every way.
  function strewn(i, n, R, len, wander, steps, y, rnd) {
    const r = R * 0.84 * Math.sqrt((i + 0.35) / n), a = i * GOLD + 0.4 * rnd(), az = a + 1.3 + i * 1.9 + 0.8 * rnd();
    return drift([Math.cos(a) * r - Math.cos(az) * len * 0.5, 0, Math.sin(a) * r - Math.sin(az) * len * 0.5], az, len, wander, steps, y, rnd);
  }

  // `n` long stems, strewn, and the shoots that fork from each of them, to one side and the other in turn, over the water between.
  function weed(n, R, long, forks, wander, rnd) {
    const all = [];
    for (let i = 0; i < n; i++) {
      const y = 0.002 + (DEEP - 0.0025) * ((i * 0.618) % 1), len = long * (0.8 + 0.4 * rnd()), pts = strewn(i, n, R, len, wander, 10, y, rnd);
      all.push({ pts: pts, len: len, y: y, main: true });
      for (let j = 0; j < forks; j++) {
        const k = 0.14 + 0.68 * (j + 0.7 * rnd()) / forks, q = handAlong(pts, k), l = len * (0.62 - 0.36 * k) * (0.8 + 0.4 * rnd()), h = Math.min(DEEP, Math.max(0.0015, y + 0.004 * (rnd() - 0.5)));
        all.push({ pts: drift([q.at[0], Math.max(0.0008, q.at[1]), q.at[2]], Math.atan2(q.dir[2], q.dir[0]) + ((i + j) % 2 ? 1 : -1) * (0.65 + 0.35 * rnd()), l, wander * 0.6, 6, h, rnd), len: l, y: h });
      }
    }
    return all;
  }

  // ── The water-milfoil ────────────────────────────────────────────────────
  // A feather: a rib, and threads in pairs along it that lean toward its tip, the longest two fifths of the feather.
  const DIM = own('#42502a', 0);
  function feather(B, p, az, l, tint, y, rnd) {
    const P = B.leaf, curl = 0.9 * (rnd() - 0.5), tip = [p[0] + Math.cos(az + curl * 0.5) * l, y * 0.9 + 0.0008, p[2] + Math.sin(az + curl * 0.5) * l], c = under(tint, y), c2 = under(mul(tint, 1.18), y);
    if (!B.whole()) { const dim = rnd() < 0.32; hair(dim ? B.pig : P, tip, p, l * 0.63, dim ? DIM : mul(c2, 0.8), dim ? DIM : mul(c, 0.8)); return; }      // (from afar: three in ten are the dark of it, and each is broad at its end, or the patch has the edge of a saw)
    const mid = [p[0] + Math.cos(az) * l * 0.5, y, p[2] + Math.sin(az) * l * 0.5], pairs = y > 0.4 * DEEP ? 7 : 5;
    thread(P, [p, mid, tip], 0.0007, 0.0004, c, c2);
    for (let i = 0; i < pairs; i++) {
      const k = 0.08 + 0.84 * i / pairs, a = k < 0.5 ? az : az + curl, q = k < 0.5 ? _hdLerp(p, mid, 2 * k) : _hdLerp(mid, tip, 2 * k - 1), m = l * (0.62 - 0.42 * k) * (0.88 + 0.24 * rnd());
      for (const s of [1, -1]) { const e = a + s * (0.84 - 0.22 * k + 0.14 * (rnd() - 0.5)); hair(P, q, [q[0] + Math.cos(e) * m, Math.max(0.0008, y + 0.0022 * (rnd() - 0.4)), q[2] + Math.sin(e) * m], 0.00048, c, c2); }
    }
  }
  // Its spike stands out of the water, its rings closer and closer to the top: a crimson knob of shut buds there, yellow stamens under
  // it, then pale nutlets with their stem showing between; in September a dull pink stem and dark nutlets.
  function spike(B, foot, az, len, stage, rnd) {
    const pts = handPath(foot, handDir(az, 1.0 - 0.5 * rnd()), handDir(az + rnd() - 0.5, 1.45 - 0.3 * rnd()), len, B.n(8, 2), 0.7), seed = stage === 'seed', red = handRgb(seed ? '#b08378' : '#b04c38'), pale = handRgb(seed ? '#bb9a8c' : '#a9743f');
    handTube(B.pig, pts, (k) => 0.0012 - 0.0004 * k, B.n(6, 3), (k) => lit(mix(pale, red, 0.25 + 0.75 * k), 0.25), 1);
    const rings = B.n(Math.round(len / 0.0066), 6);
    for (let i = 0; i < rings; i++) {
      const f = i / (rings - 1), k = 0.16 + 0.84 * (1 - Math.pow(1 - f, 1.4)), q = handAlong(pts, k), bud = !seed && f > (stage === 'flower' ? 0.6 : 0.72), out = !seed && !bud && f > (stage === 'flower' ? 0.34 : 0.5), turn = i * 0.785, big = 1.12 - 0.3 * f;
      for (let j = 0; j < 4; j++) {
        const v = handRing(q.dir, turn + j / 4 * TAU, bud ? 0.95 - 0.5 * Math.max(0, f - 0.7) / 0.3 : 1.25), at = add(q.at, mul(v.r, 0.0007)), t = 0.85 + 0.3 * rnd();
        if (!B.whole()) { if (j % 2 === 0) handStar(B.pig, add(at, mul(v.r, 0.0008)), v.r, 0, 3, [0.0048, 0], null, own(bud ? '#b8304a' : out ? '#dcc558' : seed ? '#5a5044' : '#dfcdb4', 0.3), own(bud ? '#93243a' : '#a88a5a', 0.3)); continue; }
        if (bud) handLathe(B.pig, at, v.t, handEgg(0.0036 * big, 0.0016 * big, 4, 1, 0.5), 6, (e) => lit(mul(mix(handRgb('#7d2434'), handRgb('#b9485a'), e), t), 0.35));
        else if (out) { handPod(B.pig, at, v.t, 0.003, 0.0013, 0.5, own('#8f8a45', 0.3), own('#b3ad58', 0.3), own('#b3ad58', 0.3)); for (let a = 0; a < 5; a++) { const w = handRing(v.t, a / 5 * TAU + 0.4, 0.5 + 0.35 * rnd()); handSliver(B.pig, at, w.t, w.n, 0.0034, 0.0004, 0, own('#e9e2b0', 0.5), own('#e9e2b0', 0.5)); handKite(B.pig, add(at, mul(w.t, 0.0027)), w.t, w.r, 0.0025, 0.0015, 0.5, own('#ecdc7c', 0.45), own('#dcc255', 0.45)); } }
        else handLathe(B.pig, at, v.t, handEgg(0.0036 * big, 0.0017 * big, 3, 1, 0.5), 6, (e) => lit(mul(seed ? mix(handRgb('#6b6152'), handRgb('#443c33'), e) : mix(handRgb('#b98468'), handRgb('#ecdfc6'), Math.min(1, 1.2 * e)), t), 0.25));
      }
    }
  }
  function milfoil(B, o) {
    const { rnd, W, H, stage } = o, s = Math.min(1, W / 0.6), rest = stage === 'rest', early = stage === 'leaf', R = W * (early ? 0.29 : 0.42), all = weed(rest ? 4 : early ? 12 : 21, R, R * (rest ? 0.5 : 0.75), rest ? 1 : early ? 2 : 3, 0.8, rnd);      // (in May it is on its way up, and small)
    for (const { pts, len, y, main } of all) {
      const red = own(rest ? '#4e4030' : rnd() < 0.7 ? '#77773f' : '#8a5a44', 0.15), tone = 0.85 + 0.3 * rnd(), tint = rest ? [0.55, 0.42, 0.34] : [0.95 * tone, tone, 0.95 * tone], bronze = [1.5 * tone, 0.86 * tone, 0.9 * tone], young = rnd() < 0.7 ? 1 : 0.2;
      if (B.whole()) handTube(B.pig, pts.map((p) => [p[0], p[1] - 0.0012, p[2]]), main ? drawn(0.0011 * s, 0.0007 * s, len) : (k) => (0.0008 - 0.0005 * k) * s, 4, (k) => lit(mix(mul(red, 0.6), red, k), 0.15), 1);
      if (B.whole()) murk(B, pts, len, (k) => 0.015 * s * Math.min(1, 0.32 + len * (1 - k) / (0.06 * s)) * (rest ? 0.5 : 1), DIM, main ? 0.02 : 0, rnd);
      let at = main ? 0.02 : 0.008;
      while (at < len) {
        const k = at / len, q = handAlong(pts, k), az = Math.atan2(q.dir[2], q.dir[0]), left = len - at, l = 0.028 * s * Math.min(1, 0.32 + left / (0.06 * s)) * (rest ? 0.6 : 0.85 + 0.3 * rnd()), c = mix(tint, bronze, rest ? 0 : young * Math.max(0, 1 - left / (0.05 * s)));
        for (let j = 0; j < 4; j++) feather(B, q.at, az + (j % 2 ? 1 : -1) * ((j < 2 ? 1.45 : 0.72) - 0.35 * k) + 0.4 * (rnd() - 0.5), l * (j < 2 ? 1 : 0.86), c, Math.min(DEEP, y * (0.7 + 0.6 * rnd())), rnd);
        at += (0.0168 - 0.0092 * Math.max(0, 1 - left / (0.09 * s))) * (rest ? 2.2 : B.n(10, 17) / 10) * s;
      }
    }
    if (rest || stage === 'leaf') return;
    const mains = all.filter((a) => a.main);
    for (let i = 0, n = stage === 'full' ? 12 : 9; i < n; i++) {
      const q = handAlong(mains[(i * (mains.length % 7 ? 7 : 1) + 3) % mains.length].pts, 0.2 + 0.66 * ((i * 0.7549 + 0.2) % 1));
      spike(B, [q.at[0], 0, q.at[2]], Math.atan2(q.dir[2], q.dir[0]) + rnd() - 0.5, Math.min(H * 0.4, (0.05 + 0.035 * rnd()) * s), stage, rnd);
    }
  }

  // ── The Sago pondweed ────────────────────────────────────────────────────
  // A lock of its threads: side by side, bending together the way the water runs there (`flow`), each drawn out to a hair's point.
  const GLOOM = own('#233213', 0);
  function lock(B, foot, n, long, tint, y, flow, s, rnd, bare) {
    const steps = B.n(6, 3), a0 = flow(foot[0], foot[2]), wide = 0.0062 * s;
    for (let i = B.whole() && !bare ? -3 : 0; i < n; i++) {        // (the first three broad and dark, and no end of them past the rest: the mass of it below)
      const low = i < 0, e = low ? (i + 2) * 0.7 : 2 * (i + 0.5) / n - 1 + 0.12 * Math.sin(2.4 * i), off = 0.5 * (rnd() - 0.5) + 0.1 * e, l = long * (low ? 0.66 : 0.6 + 0.5 * rnd()), back = low ? 0.46 * long : ((i * 0.618) % 1) * long * 0.8, h = low ? 0.0009 : Math.max(0.0012, y + 0.0022 * (rnd() - 0.5)), pts = [], c = under(mul(tint, 0.55 + 0.9 * rnd()), h);
      let p = [foot[0] + Math.cos(a0) * back - Math.sin(a0) * e * wide, h, foot[2] + Math.sin(a0) * back + Math.cos(a0) * e * wide];
      for (let j = 0; j <= steps; j++) { pts.push(p); const a = flow(p[0], p[2]) + off * (1 - 1.7 * j / steps); p = [p[0] + Math.cos(a) * l / steps, h * (1 - 0.25 * (j + 1) / steps) + 0.0004, p[2] + Math.sin(a) * l / steps]; }
      const last = pts.pop(), prior = pts[pts.length - 1];
      const broad = !B.whole(), w0 = low ? 0.0006 : broad ? 0.0116 : 0.00012, w1 = low ? 0.0062 : broad ? 0.0096 : 0.00052;
      if (low && !broad) { const m = pts.length >> 1; thread(B.pig, pts.slice(0, m + 1), 0.0004, w1, GLOOM, GLOOM); thread(B.pig, pts.slice(m), w1, 0.0014, GLOOM, GLOOM); hair(B.pig, prior, last, 0.0014, GLOOM, GLOOM); continue; }      // (widest half way, and gone at both its ends)
      if (broad && rnd() < (bare ? 0.08 : 0.25)) { thread(B.pig, pts, w0, w1, GLOOM, GLOOM); hair(B.pig, prior, last, w1, GLOOM, GLOOM); continue; }
      thread(B.leaf, pts, w0, w1, mul(c, 0.7), mul(c, 1.06)); hair(B.leaf, prior, last, w1, mul(c, 1.06), mul(c, 1.14));
    }
  }
  // A stem of it near the top, straw-coloured, that forks and forks, a fan of threads at each fork. Hands back where it forks.
  function sprig(B, foot, long, y, flow, s, rnd) {
    const pts = [[foot[0], Math.max(0.001, y * 0.6), foot[2]]], n = 6; let a = flow(foot[0], foot[2]) + 0.5 * (rnd() - 0.5);
    for (let i = 0; i < n; i++) { const p = pts[i]; a = 0.6 * a + 0.4 * flow(p[0], p[2]); pts.push([p[0] + Math.cos(a) * long / n, y, p[2] + Math.sin(a) * long / n]); }
    const straw = under([1.35, 0.92, 0.85], y), straw2 = under([1.2, 0.94, 0.75], y);
    thread(B.leaf, pts, 0.0015 * s, 0.0009 * s, straw, straw2);
    for (let i = 1; i <= n; i++) {
      const p = pts[i], q = pts[i - 1], az = Math.atan2(p[2] - q[2], p[0] - q[0]), side = i % 2 ? 1 : -1, arm = i === n ? 0 : 0.03 * s * (0.7 + 0.6 * rnd()), b = az + side * (0.3 + 0.12 * rnd()), at = [p[0] + Math.cos(b) * arm, y, p[2] + Math.sin(b) * arm];
      if (arm) thread(B.leaf, [p, [p[0] + Math.cos(b + side * 0.16) * arm * 0.5, y, p[2] + Math.sin(b + side * 0.16) * arm * 0.5], at], 0.001 * s, 0.0008 * s, straw, straw2);
      for (let j = 0, m = B.whole() ? 7 : 2; j < m; j++) {
        const e = 2 * (j + 0.5) / m - 1, l = 0.07 * s * (0.6 + 0.7 * rnd()), t = [0.92, 0.84, 0.66], c = under(mul(t, 0.6 + 0.5 * rnd()), y); let w = (arm ? b : az) + 0.36 * e, z = at; const run = [z];
        for (let g = 0; g < 3; g++) { w = 0.62 * w + 0.38 * flow(z[0], z[2]); z = [z[0] + Math.cos(w) * l / 4, Math.max(0.001, y + 0.0015 * (rnd() - 0.5)), z[2] + Math.sin(w) * l / 4]; run.push(z); }
        thread(B.leaf, run, B.whole() ? 0.0007 : 0.004, B.whole() ? 0.0006 : 0.003, mul(c, 0.95), c); hair(B.leaf, z, [z[0] + Math.cos(w) * l / 4, z[1], z[2] + Math.sin(w) * l / 4], B.whole() ? 0.0007 : 0.003, c, mul(c, 1.12));
      }
    }
    return pts.slice(1, n);
  }
  // Its spike lies on the water: five knots of brown cups on a pinkish thread, the two at the tip touching and the gaps wider and wider
  // back to its stalk, each knot with a few white stigmas.
  function beads(B, foot, az, s, stage, rnd) {
    const seed = stage === 'seed', long = 0.074 * s, pts = handPath(foot, handDir(az, 0.5 + 0.3 * rnd()), handDir(az + 1.3 * (rnd() - 0.5), -0.1 - 0.4 * rnd()), long, B.n(12, 4), 1).map((p) => [p[0], Math.max(0.0016, p[1]), p[2]]);
    line(B.pig, pts, 0.0008 * s, 0.0006 * s, B.n(5, 3), own('#a08355', 0.3));
    [0, 0.0052, 0.0125, 0.0215, 0.0335].forEach((back, i) => {
      if (!B.whole() && i % 2) return;
      const q = handAlong(pts, 1 - back * s / long), r = (i ? 0.0027 : 0.0023) * s * (B.whole() ? 1 : 1.5), m = B.n(6, 3), at = [q.at[0], Math.max(0.0026, q.at[1]), q.at[2]];
      for (let j = 0; j < m; j++) {
        const v = handRing(q.dir, (j + 0.5 * i) / m * TAU, 1.2 + 0.5 * (j % 2)), t = 0.8 + 0.4 * rnd();
        handLathe(B.pig, add(at, mul(v.t, r * 0.15)), v.t, handEgg(r * 0.95, r * 0.46, B.n(4, 2), 1, 0.55), B.n(7, 3), (k) => lit(mul(mix(handRgb(seed ? '#5f4a2c' : '#7a4638'), handRgb(seed ? '#94794a' : '#bd8671'), k), t), 0.2));
      }
      if (B.whole() && !seed) for (let j = 0; j < 4; j++) { const v = handRing([0, 1, 0], j * 1.7 + i, 0.35 + 0.45 * rnd()); handPod(B.pig, add(at, mul(v.t, r * 0.62)), v.t, r * 0.55, r * 0.17, 0.5, own('#f0e6dc', 0.4), own('#e2cfc2', 0.4), own('#fbf6f0', 0.4)); }
    });
  }
  function pondweed(B, o) {
    const { rnd, W, H, stage } = o, s = Math.min(1, W / 0.65), rest = stage === 'rest', early = stage === 'leaf', way = 0.35 + 0.5 * rnd(), T = flat(way), N = [-T[2], 0, T[0]], locks = rest ? 12 : early ? B.n(62, 30) : B.n(122, 58), room = early ? 0.68 : 1, ph = 6 * rnd(), heads = [], forks = [];
    // The way the water runs: long shallow waves, the same for neighbours.
    const flow = (x, z) => { const u = (x * T[0] + z * T[2]) / W, v = (x * N[0] + z * N[2]) / W; return way + 0.36 * Math.sin(5.2 * u + 2.6 * v + ph) + 0.2 * Math.sin(9.5 * v - 3 * u + 2 * ph); };
    for (let i = 0; i < locks; i++) {
      // The lowest first, up the water; a long patch, ragged at its end.
      const u = (i * 0.618 + 0.3) % 1, v = 2 * ((i * 0.7549 + 0.1) % 1) - 1, side = v * (0.37 + 0.08 * Math.sin(5 * u)) * (1 - 0.3 * u * u), along = -0.6 + 0.84 * u + 0.05 * rnd(), foot = add(mul(T, along * W * 0.78 * room), mul(N, side * W * 0.82 * room)), y = 0.0014 + (DEEP - 0.002) * (i / locks), k = rnd();
      const tint = rest ? [0.8, 0.58, 0.42] : k < 0.2 ? [1.12, 0.9, 0.6] : k < 0.5 ? [0.5, 0.56, 0.46] : k < 0.75 ? [0.72, 0.78, 0.6] : [0.92, 0.96, 0.7];
      lock(B, foot, rest ? B.n(10, 5) : B.n(34, 5), 0.15 * s * (0.6 + 0.4 * room) * (0.75 + 0.5 * rnd()), tint, y, flow, s, rnd, u < 0.22);      // (none of the dark where the patch begins: its threads are too fine there to hide any)
      heads.push(foot);
    }
    if (rest) return;
    for (let i = 0; i < 9; i++) { const f = heads[(i * 29 + 17) % locks]; forks.push(...sprig(B, f, 0.17 * s * room * (0.8 + 0.4 * rnd()), DEEP * (0.86 + 0.14 * rnd()), flow, s, rnd)); }
    if (stage === 'leaf') return;
    for (let i = 0, n = stage === 'flower' ? 8 : 12; i < n; i++) { const f = forks[(i * (forks.length % 11 ? 11 : 1) + 3) % forks.length]; beads(B, [f[0], 0.002, f[2]], way + (i % 2 ? 1 : -1) * (0.35 + 0.5 * rnd()), s, stage, rnd); }
  }

  // ── The bladderwort ──────────────────────────────────────────────────────
  // A leaf that forks and forks again into hairs, with traps on it like black beads: `traps`, the share of its hairs that hold one.
  const TRAP = [own('#16181c', 0.05), own('#3d4448', 0.05)], MIRK = own('#352d21', 0);
  function forked(B, p, az, l, tint, y, traps, rnd) {
    const P = B.leaf, c = under(tint, y), c2 = under(mul(tint, 1.2), y);
    if (!B.whole()) { const dim = rnd() < 0.46; hair(dim ? B.pig : P, [p[0] + Math.cos(az) * l, y, p[2] + Math.sin(az) * l], p, l * 0.56, dim ? MIRK : mul(c2, 0.76), dim ? MIRK : mul(c, 0.76)); if (rnd() < traps) handStar(B.pig, [p[0] + Math.cos(az) * l * 0.5, y + 0.0015, p[2] + Math.sin(az) * l * 0.5], [0, 1, 0], rnd() * 6, 3, [0.0024, 0], null, own('#2c3038', 0.05), own('#2c3038', 0.05)); return; }
    // It parts at the stem itself, so that no lane is bare beside it.
    for (const s of [0.5, -0.5]) {
      const a = az + s + 0.25 * (rnd() - 0.5), q = [p[0] + Math.cos(a) * l * 0.13, y, p[2] + Math.sin(a) * l * 0.13];
      hair(P, p, q, 0.001, c, c);
      for (let i = 0; i < 4; i++) {
        const e = a + (i - 1.5) * 0.5 + 0.25 * (rnd() - 0.5), m = l * (0.86 - 0.12 * Math.abs(i - 1.5)) * (0.7 + 0.45 * rnd()), t = [q[0] + Math.cos(e) * m, Math.max(0.0008, y + 0.003 * (rnd() - 0.4)), q[2] + Math.sin(e) * m];
        hair(P, q, t, 0.0005, c, c2);
        const f = _hdLerp(q, t, 0.3 + 0.2 * rnd()), g = e + (i % 2 ? 0.6 : -0.6); hair(P, f, [f[0] + Math.cos(g) * m * 0.5, f[1], f[2] + Math.sin(g) * m * 0.5], 0.00042, c, c2);
        if (rnd() < traps) { const h = _hdLerp(q, t, 0.2 + 0.55 * rnd()), [t0, t1] = TRAP; handPod(B.pig, [h[0], Math.max(0.0014, h[1]), h[2]], unit([Math.cos(e), 0.25, Math.sin(e)]), 0.0031, 0.0014, 0.55, t0, t1, t0); }
      }
    }
  }
  // A cushion about `c`, half as long as `f`, as wide as `w` and as high as `u` (three vectors), with a groove along the middle of its top.
  function cushion(B, c, f, w, u, col) {
    const P = B.pig, m = 12, n = 12, b = P.pos.length / 3;
    for (let i = 0; i <= m; i++) for (let j = 0; j <= n; j++) {
      const p = Math.PI * i / m, a = TAU * j / n, x = Math.sin(p) * Math.cos(a), z = Math.cos(p), y = Math.sin(p) * Math.sin(a), dip = y > 0 ? 1 - 0.2 * Math.exp(-z * z * 14) : 1;
      _hdVert(P, add(c, add(add(mul(f, x), mul(w, z)), mul(u, y * dip))), lit(col(x, z, y, i), 0.42), 9, 0);
    }
    for (let i = 0; i < m; i++) for (let j = 0; j < n; j++) { const g = b + i * (n + 1) + j, h = g + n + 1; P.idx.push(g, g + 1, h, g + 1, h + 1, h); }
  }
  // Its flower is a snapdragon's: a mouth shut by a swollen palate, more orange than the rest and streaked with red-brown, a lip that
  // stands behind it, a broader one that hangs before it like a skirt with a waved hem, and a spur beneath.
  function lips(B, c, fwd, up, r, rnd) {
    const Y = handRgb('#f5bd10'), Y2 = handRgb('#ffd423'), O = handRgb('#efa216'), R = handRgb('#a04a18'), S = _hdCross(up, fwd);
    const fan = (x) => (x < 0.55 ? 0.56 + 0.44 * Math.sin(1.5708 * x / 0.55) : Math.sqrt(Math.max(0.2, 1 - Math.pow((x - 0.55) / 0.45, 2.8))));
    handSheet(B.pig, add(add(c, mul(up, -r * 0.2)), mul(fwd, r * 0.05)), unit(add(fwd, mul(up, -0.2))), up, { len: r * 1.62, wid: r * 2.75, rows: B.n(14, 2), cols: B.n(10, 2), profile: fan, cup: -0.8, bend: [0.1, -1.2], wave: { amp: 0.09, k: 1.6, ph: rnd() * 6 }, col: (x, u) => lit(mix(Y2, Y, Math.min(1, 0.2 + Math.abs(u) + (x < 0.4 ? 0.5 : 0))), 0.5), back: () => mix(Y, O, 0.25) });
    handSheet(B.pig, add(c, mul(up, r * 0.02)), unit(add(up, mul(fwd, 0.18))), fwd, { len: r * 1.35, wid: r * 1.85, rows: B.n(12, 2), cols: B.n(8, 2), profile: fan, cup: 0.55, bend: [0.25, -0.4], wave: { amp: 0.07, k: 1, ph: rnd() * 6 }, col: (x) => lit(mix(Y, Y2, x), 0.5), back: () => mix(Y, O, 0.2) });
    if (!B.whole()) return;
    cushion(B, add(c, add(mul(fwd, r * 0.46), mul(up, r * 0.12))), mul(unit(add(fwd, mul(up, 0.12))), r * 0.56), mul(S, r * 0.66), mul(unit(add(up, mul(fwd, -0.12))), r * 0.44),
      (x, z, y, i) => mix(mix(Y, O, Math.max(0, Math.min(1, 0.35 + 0.8 * y))), R, y > 0.2 && x > -0.6 && x < 0.8 && i % 2 ? 0.5 : 0));
    line(B.pig, handPath(add(c, mul(up, -r * 0.2)), unit(add(mul(up, -1), mul(fwd, 0.15))), unit(add(fwd, mul(up, -0.25))), r * 0.95, 5, 1), r * 0.2, r * 0.05, 7, own('#d99a24', 0.4));
    for (const s of [1, -1]) handSheet(B.pig, add(c, mul(fwd, -r * 0.14)), unit(add(mul(up, s), mul(fwd, 0.5))), mul(fwd, s), { len: r * 0.48, wid: r * 0.46, rows: 3, cols: 2, cup: 0.6, bend: [0, 0.4], profile: handOutline(0.4, 0.6, 0.8, 1), col: () => own('#8a4a34', 0.2) });
  }
  function scape(B, foot, az, tall, stage, s, rnd) {
    const pts = handPath(foot, handDir(az, 1.36), handDir(az + 0.6, 1.5), tall, B.n(7, 2), 1), dark = rnd() < 0.75, stem = handRgb(dark ? '#6b3029' : '#a8704e'), light = mix(stem, [1, 0.86, 0.7], 0.25), n = 6 + Math.round(2 * rnd()), late = stage === 'late';
    handTube(B.pig, pts, (k) => (0.0014 - 0.0005 * k) * s, B.n(8, 3), () => lit(stem, 0.2), 1);
    for (let i = 0; i < n; i++) {
      const k = 0.36 + 0.64 * i / (n - 1), q = handAlong(pts, k), a = az + i * GOLD + 0.4 * rnd(), old = i < (late ? n - 2 : stage === 'full' ? 3 : 1), shut = !late && i > n - 3, out = flat(a), l = (0.0135 - 0.004 * k) * s;
      if (old) {                                             // past: its stalk arches out and down, and ends in a pointed pod between two scales
        const e = handPath(q.at, unit(add(out, [0, 0.75, 0])), unit(add(out, [0, -1.1, 0])), 0.0175 * s * (0.85 + 0.3 * rnd()), B.n(7, 2), 1), w = handAlong(e, 1), g = 0.0064 * s;
        line(B.pig, e, 0.0007 * s, 0.0006 * s, B.n(5, 3), lit(light, 0.2));
        handLathe(B.pig, w.at, w.dir, [[0, 0.1], [0.14, 0.34], [0.4, 0.44], [0.66, 0.32], [0.86, 0.12], [1.05, 0.02]].filter((p, m) => B.whole() || m % 2 === 0 || m === 5).map((p) => [p[0] * g, p[1] * g]), B.n(8, 3), (x) => lit(mix(stem, light, x), 0.2));
        if (B.whole()) for (const v of [1, -1]) { const z = handRing(w.dir, v * 1.57, 0.55); handSheet(B.pig, w.at, z.t, z.n, { len: g * 0.85, wid: g * 0.7, rows: 3, cols: 2, cup: 0.6, bend: [0, 0.5], profile: handOutline(0.4, 0.6, 0.8, 1), col: (x) => lit(mix(stem, handRgb('#8a4a34'), 0.5 * x), 0.2) }); }
        continue;
      }
      const e = handPath(q.at, unit(add(out, [0, 1.1, 0])), unit(add(out, [0, shut ? 1 : 0.35, 0])), l * (shut ? 0.6 : 1), B.n(5, 2), 1), w = handAlong(e, 1);
      line(B.pig, e, 0.0008 * s, 0.0007 * s, B.n(5, 3), lit(stem, 0.2));
      if (shut) handLathe(B.pig, w.at, w.dir, handEgg(0.0058 * s, 0.0021 * s, B.n(6, 3), 1.1, 0.55), B.n(8, 4), (x) => lit(mix(handRgb('#7d5a34'), handRgb('#e9bb2c'), Math.min(1, 0.1 + 1.3 * x)), 0.3));
      else lips(B, w.at, out, [0, 1, 0], 0.0082 * s * (0.9 + 0.2 * rnd()), rnd);
    }
  }
  function bladderwort(B, o) {
    const { rnd, W, H, stage } = o, s = Math.min(1, W / 0.6), rest = stage === 'rest', early = stage === 'leaf', R = W * (early ? 0.3 : 0.42), all = weed(rest ? 2 : early ? 5 : 8, R * 0.78, R * (rest ? 0.6 : 1.02), rest ? 1 : early ? 4 : 5, 2.3, rnd);
    for (const { pts, len, y, main } of all) {
      // (Some shoots are thick with traps, and others have hardly one.)
      const laden = rnd() < 0.42, tone = 0.85 + 0.3 * rnd(), tint = rest ? [0.7, 0.55, 0.45] : rnd() < 0.45 ? [0.93 * tone, 0.77 * tone, 0.8 * tone] : [0.76 * tone, 0.8 * tone, 0.78 * tone];
      handTube(B.pig, pts, main ? drawn(0.0013 * s, 0.0008 * s, len) : (k) => (0.0008 - 0.0005 * k) * s, B.n(5, 3), own(rnd() < 0.5 ? '#6b673c' : '#6f4c34', 0.15), 1);
      // (Those have a string of them down the stem as well: 558451442's shoots are dotted with black from end to end.)
      if (laden && !rest && B.whole()) for (let j = 0, m = Math.round(len / 0.011); j < m; j++) { const q = handAlong(pts, (j + 0.5) / m), a = rnd() * TAU, [t0, t1] = TRAP; handPod(B.pig, [q.at[0] + Math.cos(a) * 0.0024, Math.max(0.0014, q.at[1] + 0.001), q.at[2] + Math.sin(a) * 0.0024], unit([Math.cos(a), 0.3, Math.sin(a)]), 0.003, 0.0014, 0.55, t0, t1, t0); }
      if (B.whole()) murk(B, pts, len, (k) => 0.0115 * s * Math.min(1, 0.34 + len * (1 - k) / (0.08 * s)) * (rest ? 0.5 : 1), MIRK, 0.004, rnd);
      const n = Math.round(len / (rest ? 0.016 : B.n(112, 206) / 1e4) / s);
      for (let j = 0; j < n; j++) {
        const k = (j + 0.5) / n, q = handAlong(pts, k), az = Math.atan2(q.dir[2], q.dir[0]), l = 0.031 * s * Math.min(1, 0.34 + len * (1 - k) / (0.08 * s)) * (main ? 0.7 + 0.3 * Math.min(1, 3 * k) : 1) * (rest ? 0.5 : 0.75 + 0.5 * rnd());
        for (const side of [1, -1]) forked(B, q.at, az + side * (1.2 - 0.4 * k) + 0.5 * (rnd() - 0.5), l, tint, Math.min(DEEP, y * (0.7 + 0.6 * rnd())), rest ? 0 : laden ? 0.4 : 0.05, rnd);
      }
    }
    if (rest || stage === 'leaf' || stage === 'seed') return;
    const runs = all.filter((a) => a.main);
    for (let i = 0, n = stage === 'full' ? 7 : 5; i < n; i++) { const q = handAlong(runs[(i * (runs.length % 5 ? 5 : 1) + 1) % runs.length].pts, 0.15 + 0.6 * ((i * 0.7549 + 0.4) % 1)); scape(B, [q.at[0], 0, q.at[2]], i * GOLD, Math.min(H * 1.28, (0.105 + 0.03 * rnd()) * s), stage, s, rnd); }
  }

  const stage = (start, end) => (p, month) => {
    if (typeof diedBack === 'function' && diedBack(p, month)) return 'rest';
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    const ph = handPhase(month, p.bloom_start || start, p.bloom_end || end);
    return ph < 0 ? 'leaf' : ph < 0.3 ? 'flower' : ph < 0.9 ? 'full' : ph <= 1 ? 'late' : 'seed';
  };
  HAND_MODELS['myriophyllum sibiricum'] = { key: 'myriophyllum sibiricum', variants: 2, leaf: '#74813c', under: ['#8a9a62', 0.4], skin: 'glossy', stage: stage(6, 8), afloat: true, build: milfoil };
  HAND_MODELS['stuckenia pectinata'] = { key: 'stuckenia pectinata', variants: 2, leaf: '#728f16', under: ['#8a9a62', 0.4], afloat: true, stage: stage(6, 8), build: pondweed };
  HAND_MODELS['utricularia vulgaris'] = { key: 'utricularia vulgaris', variants: 2, leaf: '#75633f', under: ['#8a9a62', 0.4], skin: 'glossy', stage: stage(6, 8), afloat: true, build: bladderwort };
})();

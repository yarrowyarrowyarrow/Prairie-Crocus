// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The Spreading Dogbane, made by hand (V4.79, F369) ───────────────────────
// Five or four red-brown stems from one root, leaning out; up each a pair of
// large leaves at every node and, out of the four middle ones, two branches
// arching to the sides, their leaves in two flat rows, every leaf hanging. A
// bunch of small nodding bells ends every stem and most branches; then long
// thin pods hang there in pairs, and the leaves go yellow.
// Every number is a row of `KINDS`, in metres where it is a length.
//
// What each photograph (iNaturalist, by id) gave:
//   626030468  two bells from the side: as long as they are wide at the mouth,
//              half that at the foot, the five lobes rolled right back; white
//              flushed pink; green sepals a quarter as long, their points red;
//              the stalk thickening to the flower.
//   297278648  a bunch from in front, some fifteen open with buds and tan
//              withered ones among them: the star two and a half times as wide
//              as a lobe is long, three pink lines up each lobe, a tan cone;
//              leaves twice as long as wide with five or six pale side veins.
//   519601248  the top of a stem: bunches at its end and in its upper forks,
//              more buds than flowers, nodding; leaves hanging; stems brown-red.
//   85297263   a whole plant from above: branches in pairs, four or five pairs
//              of leaves on each, small bunches at the ends.
//   547802612  young branches from above, their leaves broader.
//   546195970  four pairs of pods from one bunch, thirty times as long as they
//              are thick, green flushed brown, on crooked red stalks.
//   311196641  red-brown pods hanging from the ends in bundles of four to eight.
//   92906070   the leaves in autumn, green-gold to clear yellow, specked brown.
//
// Estimated, no photograph showing it: a bell's true size (8 mm across, from
// its leaf's), the plant out of leaf in winter (its stems and pods gone tan,
// some split with the silk half out), and how many stems a root sends up.
//
// Triangles (V4.79): a flower is 130, a leaf 32, a pair of pods some 170. In
// flower a plant is 55,000, six tenths of it the bells.

(function () {
  const KINDS = {
    'apocynum androsaemifolium': {
      green: '#548a50', under: ['#a3bd9c', 0.7], turned: ['#8ba64a', '#bcc250', '#c9b04a'], speck: '#7d5326',
      stem: ['#7b5040', '#9a5f4c', '#9c8a5a'], dead: ['#5e3d31', '#8a5f4c', '#a5846a'], thick: [0.0024, 0.0012],
      // A flower (m): its bell's rings [how far up it, how wide], a lobe's length, its colours.
      bell: { long: 0.0046, rings: [[0, 0.00115], [0.42, 0.0019], [1, 0.0027]], lobe: 0.0036, white: '#fff4f8', pink: '#f4a6c4', line: '#e5668f', deep: '#ec86a8', sepal: '#c4d184', point: '#e2687a', cone: '#d9a14e', stalk: '#a98a63', bud: ['#cf9a86', '#ea86a2'], spent: ['#b98548', '#d8ab6c'] },
      cluster: { open: 6, buds: 6, arm: 0.013, stalk: 0.006 },
      // A pod: how long, how thick; green, going over, ripe, split.
      pod: { long: [0.085, 0.115], r: 0.0018, tones: { young: ['#86b04a', '#a3a25c'], turning: ['#8c8550', '#8c5442'], ripe: ['#8a4a38', '#6e382c'], dry: ['#8d6c52', '#6d503c'] }, silk: '#efe6d2' },
      // A leaf (m); its half outline, [how far along, how wide].
      leaf: { long: 0.058, wide: 0.58, edge: [[0, 0.12], [0.06, 0.45], [0.2, 0.86], [0.4, 1], [0.6, 0.86], [0.78, 0.52], [0.91, 0.2], [1, 0]] },
      grow: { stems: [5, 4], forks: [0.27, 0.43, 0.59, 0.74], branch: [0.28, 0.12], pairs: [5, 3] },
    },
  };
  let T = KINDS['apocynum androsaemifolium'];           // the kind being built
  const _C = {};
  const C = (hex) => _C[hex] || (_C[hex] = handRgb(hex));
  const three = (cols, x) => (x < 0.5 ? handMix(C(cols[0]), C(cols[1]), x * 2) : handMix(C(cols[1]), C(cols[2]), x * 2 - 1));
  const own = (rnd) => mulberry32(Math.floor(rnd() * 1e9));      // dice of its own: one part's rolls do not move the next's
  const square = (up, d) => _hdUnit(_hdSub(up, _hdMul(d, _hdDot(up, d))));

  // ── the flower ──────────────────────────────────────────────────────────────
  // A bell from `o` opening along `ax`: one skin, ten columns up to its mouth
  // and out into five broad lobes rolled back by `curl` (radians); white and
  // pink outside, three deep lines up each lobe within; five short sepals and
  // a tan cone in its throat.
  function bell(B, o, ax, size, curl, q) {
    const F = T.bell, P = B.pig, s = size, L = F.long * s, u = _hdPerp(ax), v = _hdCross(ax, u), spin = q() * 6.283, lit = 0.97 + 0.08 * q(), blush = q(), base = P.pos.length / 3, W = C(F.white), K = C(F.pink), n = F.rings.length, mouth = F.rings[n - 1][1] * s;
    const way = (a) => _hdAdd(_hdMul(u, Math.cos(a)), _hdMul(v, Math.sin(a))), put = (p, out, inn) => _hdVert(P, p, handLit(_hdMul(out, lit), 0.8), 9, 0, _hdMul(inn, lit));
    F.rings.forEach(([h, r], i) => { for (let j = 0; j < 10; j++) put(_hdAdd(o, _hdAdd(_hdMul(ax, h * L), _hdMul(way(spin + j * 0.62832), r * s * (i ? 1 - 0.05 * (j % 2) : 1)))), handMix(i ? W : handMix(W, C(F.sepal), 0.3), K, (j % 2 ? 0.12 : 0.4) + (i === 1 ? 0.15 : 0) + 0.45 * blush), i < 2 ? C(F.deep) : j % 2 ? handMix(W, C(F.deep), 0.8) : handMix(W, C(F.deep), 0.35)); });
    for (let i = 0; i < n - 1; i++) for (let j = 0; j < 10; j++) { const a = base + i * 10 + j, b = base + i * 10 + (j + 1) % 10; P.idx.push(a, b, a + 10, b, b + 10, a + 10); }
    const rim = base + (n - 1) * 10;
    for (let k = 0; k < 5; k++) {
      const r = way(spin + k * 1.25664), side = _hdCross(ax, r), roll = curl * (0.75 + 0.5 * q()), at = P.pos.length / 3, turn = (x) => 0.32 + roll * Math.pow(x, 1.15), rows = [[0.34, 0.0015, 0.2], [0.7, 0.00088, -0.12]], line = handLit(C(F.line), 0.6), mid = [];
      let c = _hdAdd(o, _hdAdd(_hdMul(ax, L), _hdMul(r, mouth))), x0 = 0;
      const step = (x) => { const a = turn((x0 + x) / 2), l = F.lobe * s * (x - x0); c = _hdAdd(c, _hdAdd(_hdMul(ax, Math.cos(a) * l), _hdMul(r, Math.sin(a) * l))); x0 = x; };
      for (const [x, w, cup] of rows) { step(x); const a = turn(x), up = _hdSub(_hdMul(ax, Math.sin(a)), _hdMul(r, Math.cos(a))); for (const j of [-1, 0, 1]) put(_hdAdd(c, _hdAdd(_hdMul(side, j * w * s), _hdMul(up, Math.abs(j) * w * s * cup))), handMix(W, K, (j ? 0.1 : 0.35) + 0.45 * blush), handMix(W, K, j ? 0.12 : 0.35)); mid.push([_hdAdd(c, _hdMul(up, 0.00014 * s)), w * s, up]); }
      step(1); put(c, handMix(W, K, 0.4), W);
      const a = rim + (2 * k + 9) % 10, m = rim + 2 * k, z = rim + (2 * k + 1) % 10;
      P.idx.push(a, m, at, m, at + 1, at, m, z, at + 1, z, at + 2, at + 1, at, at + 1, at + 3, at + 1, at + 4, at + 3, at + 1, at + 2, at + 4, at + 2, at + 5, at + 4, at + 3, at + 4, at + 6, at + 4, at + 5, at + 6);
      // Three lines up it from the throat, a hair off its inner face.
      const low = _hdAdd(o, _hdAdd(_hdMul(ax, L * 1.01), _hdMul(r, mouth - 0.0002 * s))), b0 = P.pos.length / 3, wid = 0.00023 * s;
      for (const [p, h] of [[low, wid], [mid[0][0], wid * 0.8]]) for (const j of [-1, 1]) _hdVert(P, _hdAdd(p, _hdMul(side, j * h)), line, 9, 0);
      _hdVert(P, mid[1][0], line, 9, 0); P.idx.push(b0, b0 + 1, b0 + 2, b0 + 1, b0 + 3, b0 + 2, b0 + 2, b0 + 3, b0 + 4);
      for (const j of [-0.5, 0.5]) { const e = _hdAdd(mid[0][0], _hdAdd(_hdMul(side, j * 0.95 * mid[0][1]), _hdMul(mid[0][2], 0.1 * mid[0][1]))), f = _hdAdd(low, _hdAdd(_hdMul(side, j * mouth * 0.56), _hdMul(r, -mouth * 0.09))), d = _hdSub(e, f), l = _hdLen(d); handSliver(P, f, _hdMul(d, 1 / l), side, l, wid * 1.7, 0, line, line); }
      // A sepal behind each notch, green with a pink point.
      const g = way(spin + (k + 0.5) * 1.25664), foot2 = _hdAdd(o, _hdMul(g, F.rings[0][1] * s * 1.04));
      handKite(P, foot2, _hdUnit(_hdAdd(ax, _hdMul(g, 0.45))), _hdCross(ax, g), L * 0.36, F.rings[0][1] * s * 1.35, 0.25, handLit(C(F.sepal), 0.5), handLit(C(F.point), 0.5));
    }
    handLathe(P, _hdAdd(o, _hdMul(ax, L * 0.3)), ax, [[0, F.rings[0][1] * s * 0.8], [L * 0.35, F.rings[0][1] * s * 0.72], [L * 0.62, 0]], 5, () => handLit(C(F.cone), 0.4));
  }

  // A bud, a pointed egg going from tan to pink; or, `spent`, a tan rag.
  function bud(B, o, ax, size, q, spent) {
    const F = T.bell, L = F.long * size, tones = spent ? F.spent : F.bud;
    if (spent && B.whole()) { for (let j = 0; j < 4; j++) { const f = handRing(ax, j * 1.7 + q(), 0.35 + 0.5 * q()); handKite(B.pig, o, f.t, _hdCross(f.t, f.r), L * (0.9 + 0.5 * q()), L * 0.5, 0.6, handLit(C(tones[0]), 0.4), handLit(C(tones[1]), 0.4)); } return; }
    handLathe(B.pig, o, ax, [[-L * 0.02, L * 0.14], [L * 0.34, L * 0.27], [L * 0.75, L * 0.2], [L * 1.12, 0]], B.n(5, 3), (k) => handLit(handMix(C(k < 0.2 ? F.sepal : tones[0]), C(tones[1]), k < 0.2 ? 0.1 : Math.min(1, 0.3 + k)), 0.4));
  }

  // ── the pods ────────────────────────────────────────────────────────────────
  // Two from one crooked stalk at `o`, hanging, long and thin, a little curved.
  // `share`: how long of what they will be; `tone`: a row of the kind's.
  function pods(B, o, share, tone, q) {
    const K = T.pod, cols = K.tones[tone].map(C), az = q() * 6.283, r = [Math.cos(az), 0, Math.sin(az)], elbow = _hdAdd(o, _hdAdd(_hdMul(r, 0.006 * q()), [0, -0.007, 0])), e = _hdAdd(elbow, [0.004 * (q() - 0.5), -0.009, 0.004 * (q() - 0.5)]);
    if (B.whole()) handTube(B.pig, [o, elbow, e], (k) => 0.0008 + 0.0006 * k * k, B.n(4, 3), handLit(three(tone === 'dry' ? T.dead : T.stem, 0.4), 0.1));
    for (const s of [1, -1]) {
      const long = (K.long[0] + (K.long[1] - K.long[0]) * q()) * share, open = 0.1 + 0.12 * q(), d0 = _hdUnit(_hdAdd([0, -1, 0], _hdMul(r, s * open))), d1 = _hdUnit(_hdAdd([0, -1, 0], _hdMul(r, -s * (0.12 * q() - 0.02)))), v = 0.88 + 0.24 * q(), line = handPath(_hdAdd(e, _hdMul(r, s * K.r * 0.8)), d0, d1, long, B.n(7, 2), 1);
      handTube(B.pig, line, (k) => K.r * B.n(1, 1.5) * Math.max(0.12, Math.min(0.8 + 2.4 * k, 1, 3.4 * (1 - k))), B.n(5, 3), (k) => handLit(_hdMul(handMix(cols[0], cols[1], (s > 0 ? 0.25 : 0.75) * (0.5 + k)), v), 0.15), true);
      // Split, its silk half out.
      if (tone === 'dry' && B.whole() && q() < 0.5) for (let j = 0; j < 3; j++) { const p = handAlong(line, 0.25 + 0.28 * j), f = handRing(p.dir, az + q() * 2, 1.1); handSheet(B.fuzz, p.at, f.t, f.n, { len: 0.022, wid: 0.02, rows: 1, cols: 1, profile: () => 1, uv: HAND_TUFT, col: () => handLit(C(K.silk), 0.9) }); }
    }
  }

  // ── the leaf ────────────────────────────────────────────────────────────────
  // From a node at `at`, along `dir`, hanging, its face to the sky: a short red
  // stalk and an oval blade with a small point, a little folded on its midrib.
  // `turned`: 0 green to 1 yellow.
  function leaf(B, at, dir, len, hang, turned, q) {
    const E = T.leaf, whole = B.whole(), up = square([0.3 * (q() - 0.5), 1, 0.3 * (q() - 0.5)], dir), side = _hdCross(up, dir), foot = _hdAdd(at, _hdMul(dir, 0.0055)), part = turned ? B.pig : B.leaf, s = 0.86 + 0.28 * q(), y = 0.1 * (q() - 0.5), fold = 0.1 + 0.22 * q(), ph = q() * 6.283, wide = E.wide * (0.9 + 0.22 * q());
    if (whole) handTube(B.pig, [at, foot], 0.0007, 3, handLit(three(T.stem, 0.5), 0.2));
    const base = part.pos.length / 3;                            // after the stalk: a turned leaf is in the same part
    const specks = [], ink = handLit(C(T.speck), 0.4);
    let c = foot, x0 = 0;
    (whole ? E.edge : E.edge.filter((e, i) => i % 3 === 0 || i === 7)).forEach(([x, w], i, all) => {
      const a = 0.12 - (0.12 + hang) * (x + x0) / 2, half = 0.5 * len * wide * w * (whole ? 1 : 1.2);
      c = _hdAdd(c, _hdAdd(_hdMul(dir, Math.cos(a) * len * (x - x0)), _hdMul(up, Math.sin(a) * len * (x - x0)))); x0 = x;
      const n = _hdSub(_hdMul(up, Math.cos(a)), _hdMul(dir, Math.sin(a))), tip = i === all.length - 1;
      for (const u of tip ? [0] : [-1, 0, 1]) {
        const m = s * (u ? 1.02 : 0.96), col = turned ? handLit(_hdMul(three(T.turned, Math.min(1, turned * (0.7 + 0.3 * Math.abs(u)) + 0.15 * x)), s), 0.6) : [m * (1 + y), m, m * (1 - y)];
        _hdVert(part, _hdAdd(c, _hdAdd(_hdMul(side, u * half), _hdMul(n, Math.abs(u) * half * (fold + 0.12 * Math.sin(ph + x * 8 + u))))), col, u, 0.05 + 0.75 * x + 0.2 * Math.abs(u));
      }
      if (turned && whole && i > 1 && i < 6 && q() < 0.7) { const f = (q() - 0.5) * 1.5; specks.push([_hdAdd(c, _hdAdd(_hdMul(side, f * half), _hdMul(n, Math.abs(f) * half * (fold + 0.12) + 0.0004))), 0.0018 + 0.004 * q() * q()]); }
      if (i) for (let k = 0; k < 2; k++) { const a1 = base + (i - 1) * 3 + k, e = base + i * 3 + (tip ? 0 : k); part.idx.push(a1, e, a1 + 1); if (!tip) part.idx.push(a1 + 1, e, e + 1); }
    });
    for (const [at2, l] of specks) handKite(B.pig, at2, dir, side, l, l * 0.7, 0.5, ink, ink);
  }

  // ── the plant ───────────────────────────────────────────────────────────────
  // By stage: how tall (of what it will be); the share of its flowers open and
  // of its buds still shut; what its pods are; how many of its leaves have
  // turned; how many have dropped.
  const STAGES = {
    leaf:   { tall: 0.5 },
    budded: { tall: 0.8, buds: 0.8 },
    bud:    { tall: 0.95, open: 0.35, buds: 1 },
    flower: { tall: 1, open: 1, buds: 0.8, spent: 0.2 },
    late:   { tall: 1, open: 0.35, buds: 0.25, spent: 0.5, pods: 'young', share: 0.75, bear: 0.4 },
    seed:   { tall: 1, pods: 'turning', share: 1, bear: 0.5, turned: 0.6 },
    over:   { tall: 0.98, pods: 'ripe', share: 1, bear: 0.5, turned: 1, fallen: 0.3 },
    dry:    { tall: 0.95, pods: 'dry', share: 1, bear: 0.45, dry: 1 },
  };

  // A bunch at `o`, going on along `dir`: three short arms, flowers, buds and
  // rags nodding on their stalks; or what is left of it, with its pods.
  function cluster(B, o, dir, S, q, big) {
    const G = T.cluster, whole = B.whole(), many = big ? 1.1 : 0.58, ink = handLit(three(S.dry ? T.dead : T.stem, 0.8), 0.15), open = Math.round(many * G.open * (S.open || 0) * (0.7 + 0.6 * q())), shut = Math.round(many * G.buds * (S.buds || 0) * (0.7 + 0.6 * q())), rags = Math.round(4 * many * (S.spent || 0)), n = open + shut + rags, arms = [], spin = q() * 6.283;
    if (S.pods && q() < S.bear * (whole ? 1 : 0.7)) for (let j = 0, m = 1 + Math.floor(q() * 2); j < m; j++) pods(B, _hdAdd(o, _hdMul(handRing(dir, spin + j * 2.6, 1.2).t, 0.007 * (j ? 1 : 0.2))), S.share * (0.85 + 0.2 * q()), S.pods, q);
    if (!whole) { if (n) handSliver(B.pig, o, dir, _hdPerp(dir), G.arm * 1.3, G.arm * (open ? 1.5 : 0.7), 1, handLit(C(T.bell.deep), 0.5), handLit(C(open ? T.bell.white : T.bell.bud[1]), 0.6)); return; }
    if (!n) return;
    for (let j = 0; j < 3; j++) { const f = handRing(dir, spin + j * 2.0944, j ? 0.7 : 0.25), line = handPath(o, f.t, _hdUnit(_hdAdd(f.t, [0, -0.35, 0])), G.arm * (0.8 + 0.4 * q()), 3, 1); handTube(B.pig, line, 0.0005, 3, ink); arms.push(line); }
    for (let i = 0; i < n; i++) {
      const p = handAlong(arms[i % 3], 0.35 + 0.65 * Math.floor(i / 3) / Math.max(1, Math.ceil(n / 3) - 1)), f = handRing(p.dir, spin + i * 2.39996, 0.75 + 0.5 * q()), d = _hdUnit(_hdAdd(f.t, [0, i < open ? -0.55 : -0.2, 0])), e = _hdAdd(p.at, _hdMul(d, G.stalk * (0.7 + 0.5 * q())));
      handTube(B.pig, [p.at, e], (k) => 0.00028 + 0.00042 * k * k, 3, (k) => handLit(handMix(C(T.bell.stalk), C(T.bell.sepal), S.dry ? 0 : 0.6 * k), 0.2));
      const ax = _hdUnit(_hdAdd(d, [0, i < open ? -0.35 : 0, 0]));
      if (i < open) bell(B, e, ax, 0.88 + 0.22 * q(), 1.5 + 1.2 * q(), q); else bud(B, e, ax, i < open + shut ? 0.65 + 0.45 * q() : 0.8, q, i >= open + shut);
    }
  }

  function build(B, o) {
    const G = T.grow, E = T.leaf, rnd = o.rnd, H = o.H, W = o.W, v = o.v ? 1 : 0, whole = B.whole(), S = STAGES[o.stage] || STAGES.leaf, unit = Math.min(1, H / 0.5), spin = rnd() * 6.283, blooms = S.open || S.buds || S.spent || S.pods;
    const ink = (k, k0, k1) => handLit(three(S.dry ? T.dead : T.stem, k0 + (k1 - k0) * k), 0.12), UP = [0, 1, 0];
    const turned = (q) => (S.turned && q() < S.turned ? 0.15 + 0.85 * q() : 0), kept = (q) => !S.dry && !(S.fallen && q() < S.fallen);
    // The two leaves of a node: to either side, lying flat, pointing a little on.
    const pair = (at, side, on, len, hang, q) => {
      for (const s of [1, -1]) {
        const r = q(), l = len * (0.86 + 0.28 * q()), h = hang * (0.7 + 0.6 * q()), t = turned(q);
        if (!kept(q) || (!whole && r < 0.5)) continue;
        leaf(B, at, _hdUnit(_hdAdd(_hdAdd(_hdMul(side, s), _hdMul(on, 0.4 + 0.35 * r)), [0, -0.3 - 0.6 * q(), 0])), l * (whole ? 1 : 1.3), h, t, q);
      }
    };
    const ns = G.stems[v];
    for (let i = 0; i < ns; i++) {
      const q = own(rnd), az = spin + i * 6.2832 / ns + 0.5 * (q() - 0.5), lean = (i ? 0.2 : 0.06) + 0.12 * q(), long = H * S.tall * (i ? 0.82 + 0.14 * q() : 0.97), d0 = handDir(az, 1.5708 - lean * 0.6), d1 = handDir(az, 1.5708 - lean * 2.0);
      const pts = handPath([Math.cos(az) * W * 0.07, 0.001, Math.sin(az) * W * 0.07], d0, d1, long, B.n(11, 4), 1.2), turn = q() * 6.283;
      handTube(B.pig, pts, (k) => unit * (T.thick[0] + (T.thick[1] - T.thick[0]) * k), B.n(6, 3), (k) => ink(k, 0.1, 0.8));
      // Up its lower part a pair of small leaves, then its forks, then two pairs under its own bunch.
      const nodes = [0.15].concat(G.forks, [0.86, 0.95]);
      nodes.forEach((k, j) => {
        const at = handAlong(pts, k), a = turn + j * 1.45 + 0.3 * (q() - 0.5), side = square([Math.cos(a), 0, Math.sin(a)], at.dir), fork = j >= 1 && j <= G.forks.length, size = E.long * unit * (j ? (fork ? 1.05 : 0.85) : 0.6);
        pair(at.at, side, at.dir, size, 0.55, q);
        if (!fork) {
          if (blooms && j > 1 && j === nodes.length - 1) for (const s of [1, -1]) { const line = handPath(at.at, _hdUnit(_hdAdd(_hdMul(side, s), at.dir)), _hdUnit(_hdAdd(_hdMul(side, s), [0, 0.2, 0])), 0.03 * unit, 2, 1); handTube(B.pig, line, 0.0009 * unit, 3, ink(0.7, 0, 1)); const e = handAlong(line, 1); cluster(B, e.at, e.dir, S, q, 1); }
          return;
        }
        const f = (j - 1) / (G.forks.length - 1);
        for (const s of [1, -1]) {
          const l = unit * (G.branch[0] + (G.branch[1] - G.branch[0]) * f) * (0.8 + 0.35 * q()) * S.tall * Math.min(1, W / (1.05 * H)), sd = _hdUnit(_hdAdd(_hdMul(side, s), [0.3 * (q() - 0.5), 0, 0.3 * (q() - 0.5)])), b0 = _hdUnit(_hdAdd(sd, _hdMul(at.dir, 0.95))), b1 = _hdUnit(_hdAdd(sd, [0, -0.12 + 0.3 * q(), 0]));
          const line = handPath(at.at, b0, b1, l, B.n(7, 3), 0.8), np = Math.round(G.pairs[0] + (G.pairs[1] - G.pairs[0]) * f), e = handAlong(line, 1);
          handTube(B.pig, line, (x) => unit * (0.0015 - 0.0007 * x), B.n(4, 3), (x) => ink(x, 0.35, 0.95));
          for (let m = 0; m < np; m++) {
            const x = 0.26 + 0.7 * m / Math.max(1, np - 1), p = handAlong(line, x), flat = _hdUnit(_hdCross(UP, p.dir));
            pair(p.at, flat, p.dir, E.long * unit * (0.98 - 0.42 * x) * (1 - 0.1 * f), 0.45 + 0.35 * q(), q);
          }
          if (blooms && (f > 0.5 || q() < 0.6)) cluster(B, e.at, _hdUnit(_hdAdd(e.dir, [0, 0.15 - 0.5 * q(), 0])), S, q);
        }
      });
      if (blooms) { const e = handAlong(pts, 1); cluster(B, e.at, e.dir, S, q, 1); }
    }
  }

  function stage(p, month) {
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    if (diedBack(p, month)) return 'dry';
    const k = handPhase(month, p.bloom_start, p.bloom_end), months = (p.bloom_end - p.bloom_start + 12) % 12;
    if (k < 0) return k >= -1 ? 'budded' : 'leaf';
    if (k > 2.5) return 'over';
    if (k > 1) return 'seed';
    return k > 0.99 && months ? 'late' : k > 0 || months < 2 ? 'flower' : 'bud';
  }

  for (const key in KINDS) HAND_MODELS[key] = {
    key: key, variants: 2, leaf: KINDS[key].green, under: KINDS[key].under, rises: { leaf: true, budded: true },
    stage: stage, build(B, o) { T = KINDS[key]; build(B, o); } };

  if (typeof module !== 'undefined') module.exports = { stage, STAGES, KINDS, bell, bud, pods, leaf, cluster, name: 'dogbane' };
})();

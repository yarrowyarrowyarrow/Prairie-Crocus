// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The Slender Blue Beardtongue, made by hand (V4.83, F369) ────────────────
// A mat of small folded leaves, and straight dark red stems out of it with two
// to four rings of flowers each, one over another with bare stem between, the
// top one a rounded head. A flower is a tube flaring to two lips, two lobes up
// and three down. Afterwards the same rings are balls of maroon cups with their
// styles curling out, and then of brown pods that stand the winter.
// Every number is a row of `KINDS`, in metres where it is a length.
//
// What each photograph (iNaturalist, by id) gave:
//   208854642  the rings close: a head 27 mm wide and 32 tall, a ring 26 by 17,
//              33 mm of stem from one's middle to the other's; the top of the
//              head in dark bud, its middle flowers facing out, its lowest
//              hanging; a pair of narrow folded leaves under each ring.
//   80770884   a patch in grass: two to five rings a stem, closer together
//              toward the top; tan old flowers among the open ones.
//   395594198  a flower close: a tube two and a half times as wide at its mouth
//              as at its foot, the lower lip twice the mouth across, a pale floor
//              lined dark, a golden thread end in the throat; tubes violet, lobes
//              blue to violet.
//   162926821  the face square on: five broad round lobes, two up, three down.
//   49890      five stems from one mat, a single head on each, its flowers held
//              straight out all round.
//   395297661  in bud: green pointed cups.
//   326232501  after: a ball of maroon cups, five points to each, cream styles
//              curling out, tan dried flowers under it; beside it last year's
//              stem with brown pods split at their points. Leaves five or six
//              centimetres, shining, pale-edged, some gone yellow.
//   314698115  the mat from above: shoots four to six centimetres apart, six to
//              ten folded leaves on each, spoon to lance shaped.
//   90411105   the mat in sun, yellow-green, a few of its leaves bronze-red.
//
// Estimated, no photograph showing it: how many stems and shoots a plant this
// size carries, and the mat in winter (bronze, pressed flat).
//
// Triangles (V4.83): an open flower is 65 with its stalk, a bud 35, a cup 17
// and its style 10, a pod 35, a leaf of the mat 16. In flower a plant is 49,000,
// four fifths of it the rings; the mat is 7,000.

(function () {
  const KINDS = {
    'penstemon procerus': {
      skin: 'glossy', green: '#597336', under: ['#879966', 0.35],
      // The mat: how many shoots; how far out they stand (of half its width); how high a shoot rises; leaves on one; how long a leaf, and how wide for it.
      mat: { shoots: [52, 46], reach: 0.88, tall: [0.004, 0.026], leaves: 8, long: [0.027, 0.046], wide: 0.34, foot: '#7a4636', winter: ['#544739', '#66583e', '#5b423d'] },
      // A stem: how many; how thick at its foot and top; how far it leans (radians); where its own leaves are, and how long and wide they are.
      grow: { stems: [9, 8], thick: [0.0014, 0.00095], lean: [0.02, 0.17], pairs: [0.07, 0.2, 0.36], long: [0.046, 0.022], wide: 0.17 },
      stem: { live: ['#5a2d26', '#6e3d2f', '#6f5232'], dead: ['#574637', '#6e5b48', '#82705c'] },
      // Its rings from the top down: how many flowers in each; the stem from one's middle to the next's; how much of the stem one takes.
      rings: { count: [3, 3, 2, 4, 3, 2, 3, 4, 3], many: [44, 24, 17, 12], apart: [0.033, 0.036, 0.04], deep: [0.0105, 0.005] },
      // A flower: how long its tube, [how far along, how wide]; its lobes, [long, wide, how far they turn out], below and above.
      flower: { long: 0.0084, tube: [[0.06, 0.00075], [0.5, 0.0012], [1, 0.0017]], low: [0.0029, 0.0034, 1.05], high: [0.0022, 0.0029, 0.7],
        foot: '#a06fc6', body: '#8659d6', lobe: ['#5f68e6', '#855fde'], floor: '#9a8bd6', line: '#6a559c', thread: '#b9803f', old: ['#a67450', '#c79a70'] },
      bud: { long: 0.0074, fat: 0.0013, tones: ['#7a68b8', '#4a48a8', '#34357e'] },
      cup: { long: 0.0034, wide: 0.0018, tones: ['#5c3040', '#7d4162'], young: ['#5f7044', '#7b6a58'], after: ['#6c3862', '#9f6ca2'], grown: 1.5, dead: ['#6a4b39', '#906b56'], style: '#eadfca', pod: ['#74455c', '#93606f'], brown: ['#603f2f', '#986a50', '#ba9178'] },
    },
  };
  let T = KINDS['penstemon procerus'];           // the kind being built
  const _C = {};
  const C = (hex) => _C[hex] || (_C[hex] = handRgb(hex));
  const three = (cols, x) => (x < 0.5 ? handMix(C(cols[0]), C(cols[1]), x * 2) : handMix(C(cols[1]), C(cols[2]), x * 2 - 1));
  const own = (rnd) => mulberry32(Math.floor(rnd() * 1e9));      // dice of its own: one part's rolls do not move the next's
  const square = (up, d) => _hdUnit(_hdSub(up, _hdMul(d, _hdDot(up, d))));
  const between = (r, x) => r[0] + (r[1] - r[0]) * x;
  const UP = [0, 1, 0];

  // ── the leaf ────────────────────────────────────────────────────────────────
  const SPOON = [[0, 0.2], [0.28, 0.62], [0.6, 1], [0.87, 0.74], [1, 0.1]], LANCE = [[0, 0.42], [0.25, 1], [0.55, 0.82], [0.8, 0.45], [1, 0.03]];

  // A small leaf from `at` along `dir`, its face to `up`, folded along its middle,
  // the midrib a pale line and no side vein. o: {long, wide, shape, rise and hang
  // (radians up at its foot, down at its tip), fold, tint (of the plant's green),
  // own (a colour of its own)}.
  function leaf(B, at, dir, up, o, q) {
    const part = o.own ? B.pig : B.leaf, side = _hdUnit(_hdCross(up, dir));
    up = _hdCross(dir, side);
    if (!B.whole()) { const e = _hdUnit(_hdAdd(dir, _hdMul(up, o.rise * 0.5))); handKite(B.pig, at, e, side, o.long, o.long * o.wide, 0.55, handLit(C(T.green), 0.4), handLit(C(T.green), 0.4)); return; }
    const base = part.pos.length / 3, half = 0.5 * o.long * o.wide, lift = Math.sin(o.fold), flat = Math.cos(o.fold), t = o.tint || [1, 1, 1], lean = 0.4 * (q() - 0.5);
    let c = at, x0 = 0;
    o.shape.forEach(([x, w], i) => {
      const a = o.rise - (o.rise + o.hang) * (x + x0) / 2, l = o.long * (x - x0), h = half * w;
      c = _hdAdd(c, _hdAdd(_hdMul(dir, Math.cos(a) * l), _hdMul(up, Math.sin(a) * l))); x0 = x;
      const nrm = _hdSub(_hdMul(up, Math.cos(a)), _hdMul(dir, Math.sin(a)));
      for (const s of [-1, 0, 1]) {
        const p = _hdAdd(c, _hdAdd(_hdMul(side, s * h * flat), _hdMul(nrm, Math.abs(s) * h * (lift + s * lean)))), m = s ? 1.26 : 0.74 + 0.1 * x;
        p[1] = Math.max(0.002, p[1]);
        _hdVert(part, p, o.own ? handLit(_hdMul(o.own, m), 0.35) : [m * t[0] * (s ? 1.06 : 0.96), m * t[1], m * t[2] * (s ? 0.86 : 1)], o.own ? 9 : s, o.own ? 0 : 0.38 * Math.abs(s));
      }
      if (i) for (let j = 0; j < 2; j++) { const e = base + i * 3 + j, d = e - 3; part.idx.push(d, e, d + 1, d + 1, e, e + 1); }
    });
  }

  // ── the flower ──────────────────────────────────────────────────────────────
  // Five pointed sepals about `ax` at `o`, `size` times a flower's. `wide`: how far
  // they stand off.
  function cup(B, o, ax, tones, wide, spin, size) {
    const K = T.cup, u = _hdPerp(ax), v = _hdCross(ax, u), a = handLit(C(tones[0]), 0.3), b = handLit(C(tones[1]), 0.4);
    for (let k = 0; k < 5; k++) { const w = spin + k * 1.25664, r = _hdAdd(_hdMul(u, Math.cos(w)), _hdMul(v, Math.sin(w))); handKite(B.pig, _hdAdd(o, _hdMul(r, 0.0006 * size)), _hdUnit(_hdAdd(ax, _hdMul(r, wide))), _hdCross(ax, r), K.long * size, K.wide * size, 0.45, a, b); }
  }

  // An open flower from `o` facing `ax`: a tube of five columns and, between each
  // two at its mouth, a round lobe; three of them are the lower lip.
  function bloom(B, o, ax, size, hue, q) {
    const F = T.flower, P = B.pig, L = F.long * size, up = square(UP, ax), side = _hdCross(ax, up), way = (a) => _hdAdd(_hdMul(up, Math.cos(a)), _hdMul(side, Math.sin(a))), base = P.pos.length / 3, lit = 0.92 + 0.16 * q();
    const lobe = _hdMul(handMix(C(F.lobe[0]), C(F.lobe[1]), hue), lit), body = _hdMul(C(F.body), lit), foot = _hdMul(C(F.foot), lit), floor = C(F.floor), dark = handLit(_hdMul(handMix(body, C(F.line), 0.6), 0.8), 0.3);
    F.tube.forEach(([h, r], i) => { for (let j = 0; j < 5; j++) _hdVert(P, _hdAdd(o, _hdAdd(_hdMul(ax, h * L), _hdMul(way(j * 1.25664), r * size))), handLit(i ? handMix(body, lobe, 0.4 * (i - 1)) : foot, 0.5), 9, 0, j === 2 || j === 3 ? handLit(floor, 0.4) : dark); });
    for (let i = 0; i < 2; i++) for (let j = 0; j < 5; j++) { const a = base + i * 5 + j, b = base + i * 5 + (j + 1) % 5; P.idx.push(a, b, a + 5, b, b + 5, a + 5); }
    const mouth = _hdAdd(o, _hdMul(ax, L)), r = F.tube[2][1] * size;
    for (let j = 0; j < 5; j++) {
      const low = j > 0 && j < 4, [long, wide, turn] = low ? F.low : F.high, a = (j + 0.5) * 1.25664, c = way(a), t = _hdCross(ax, c), th = turn + 0.35 * (q() - 0.5), d = _hdAdd(_hdMul(ax, Math.cos(th)), _hdMul(c, Math.sin(th))), n = _hdSub(_hdMul(ax, Math.sin(th)), _hdMul(c, Math.cos(th))), m = _hdAdd(mouth, _hdMul(c, r * 0.81)), l = long * size * (j === 2 ? 1.1 : 1), w = wide * size, at = P.pos.length / 3;
      const put = (x, y, z, col) => _hdVert(P, _hdAdd(m, _hdAdd(_hdMul(d, l * x), _hdAdd(_hdMul(t, y), _hdMul(n, l * z)))), handLit(col, 0.55), 9, 0, handLit(_hdMul(lobe, 0.95), 0.5));
      const edge = _hdMul(lobe, 1.04), near = low ? handMix(floor, lobe, 0.55) : lobe;
      put(0, 0, 0, low ? floor : _hdMul(lobe, 0.85)); put(0, -r * 0.588, 0, near); put(0.42, -w * 0.48, 0.06, edge); put(0.82, -w * 0.38, -0.04, edge); put(1, 0, -0.12, edge); put(0.82, w * 0.38, -0.04, edge); put(0.42, w * 0.48, 0.06, edge); put(0, r * 0.588, 0, near);
      for (let k = 1; k < 7; k++) P.idx.push(at, at + k, at + k + 1);
      if (j === 2) for (const y of [-0.24, 0, 0.24]) handSliver(P, _hdAdd(m, _hdAdd(_hdMul(t, y * r * 1.6), _hdMul(n, 0.00012))), _hdUnit(_hdAdd(d, _hdMul(t, y * 0.5))), t, l * 0.5, 0.0002, 0, handLit(C(F.line), 0.3), handLit(C(F.line), 0.3));
    }
    handSliver(P, _hdSub(mouth, _hdMul(ax, L * 0.2)), _hdUnit(_hdSub(ax, _hdMul(up, 0.1))), side, L * 0.25, 0.00045, 1, handLit(C(F.thread), 0.3), handLit(C(F.thread), 0.4));
  }

  // A style left behind, a cream thread curling as it dries.
  function style(B, o, ax, q) {
    const P = B.pig, c = handLit(C(T.cup.style), 0.5), a = 6.283 * q(), u = _hdPerp(ax), r = _hdAdd(_hdMul(u, Math.cos(a)), _hdMul(_hdCross(ax, u), Math.sin(a))), bend = 0.15 + 0.55 * q(), at = P.pos.length / 3;
    let p = o, d = ax, n = r;
    for (let i = 0; i < 6; i++) {
      const w = _hdMul(_hdCross(d, n), 0.00023);
      _hdVert(P, _hdAdd(p, w), c, 9, 0); _hdVert(P, _hdSub(p, w), c, 9, 0);
      if (i) P.idx.push(at + 2 * i - 2, at + 2 * i, at + 2 * i - 1, at + 2 * i - 1, at + 2 * i, at + 2 * i + 1);
      const b = bend * (0.4 + 0.3 * i), d2 = _hdUnit(_hdAdd(d, _hdMul(n, b))); n = _hdUnit(_hdSub(n, _hdMul(d, b))); d = d2; p = _hdAdd(p, _hdMul(d, 0.0022));
    }
  }

  // One of a ring's: 'open', 'bud', 'cup' (just over), 'pod' (after: `S.brown`).
  function one(B, o, ax, what, S, q) {
    const K = T.cup, F = T.flower, P = B.pig, spin = 6.283 * q();
    if (what === 'open') { cup(B, o, ax, K.tones, 0.22, spin, 1); bloom(B, o, ax, 0.9 + 0.2 * q(), q(), q); return; }
    if (what === 'bud') {
      const b = T.bud, s = 0.45 + 0.6 * q(), l = b.long * s, f = b.fat * (0.6 + 0.4 * s); cup(B, o, ax, S.green ? K.young : K.tones, 0.2, spin, S.green ? 0.9 : 1);
      handLathe(P, o, ax, [[0.0005, f * 0.55], [l * 0.62, f], [l, 0]], 6, (k) => handLit(three(T.bud.tones, k * 0.7 + 0.3 * s), 0.35)); return;
    }
    const g = K.grown * (0.85 + 0.3 * q());
    if (S.brown) {
      // A dry pod, split at its end into four points.
      const c = K.brown, u = _hdPerp(ax), v = _hdCross(ax, u), l = 0.0046 * (0.85 + 0.3 * q()), lit = 0.85 + 0.3 * q(), gape = 0.25 + 0.7 * q(), dark = handLit(_hdMul(C(c[0]), lit), 0.2), pale = handLit(_hdMul(C(c[1]), lit), 0.25), end = handLit(_hdMul(C(c[2]), lit), 0.3);
      cup(B, o, ax, K.dead, 0.45, spin, g * 0.8);
      handLathe(P, o, ax, [[0.0003, 0.0009], [l * 0.45, 0.0019], [l * 0.8, 0.0015]], 4, (k) => (k < 0.4 ? dark : pale));
      for (let k = 0; k < 4; k++) { const a = k * 1.5708, r = _hdAdd(_hdMul(u, Math.cos(a)), _hdMul(v, Math.sin(a))); handKite(P, _hdAdd(o, _hdAdd(_hdMul(ax, l * 0.72), _hdMul(r, 0.0013))), _hdUnit(_hdAdd(ax, _hdMul(r, gape))), _hdCross(ax, r), l * 0.6, 0.0019, 0.35, pale, end); }
      return;
    }
    cup(B, o, ax, K.after, 0.34 + 0.2 * q(), spin, S.open ? 1 + 0.6 * (g - 1) : g);
    handPod(P, o, ax, 0.0036 * g, 0.0011 * g, 0.45, handLit(C(K.pod[0]), 0.2), handLit(C(K.pod[1]), 0.25), handLit(C(K.pod[1]), 0.25));
    if (q() < 0.6) style(B, _hdAdd(o, _hdMul(ax, 0.003 * g)), ax, q);
    if (q() < S.tan) { const d = _hdUnit(_hdAdd(ax, [0, -0.7, 0])), n = _hdUnit(_hdCross(d, [Math.cos(spin), 0.2, Math.sin(spin)])); handKite(P, _hdAdd(o, _hdMul(ax, 0.002)), d, n, 0.0085, 0.003, 0.7, handLit(C(F.old[0]), 0.4), handLit(C(F.old[1]), 0.5)); }
  }

  // A ring round a stem at `at`, which goes on along `t`: `n` flowers over `deep`
  // of it, the lowest pointing `low` radians from level, the highest `high`.
  // `older`: how much further on than the head it is.
  function ring(B, at, t, n, deep, low, high, S, older, q) {
    const spin = 6.283 * q();
    if (!B.whole()) { const c = handLit(C(S.brown ? T.cup.dead[1] : S.open ? T.flower.lobe[1] : T.cup.after[1]), 0.5); handStar(B.pig, _hdAdd(at, _hdMul(t, deep * 0.5)), t, spin, 6, [0.0125, -deep * 0.5 - 0.004], null, c, c); return; }
    const ink = handLit(C(S.brown ? T.stem.dead[1] : T.cup.tones[0]), 0.2);
    for (let i = 0; i < n; i++) {
      const x = (i + 0.5) / n, az = spin + i * 2.39996, e = low + (high - low) * Math.pow(x, deep > 0.008 ? 1.7 : 1.2) + 0.3 * (q() - 0.5), d = handDir(az, e), foot = _hdAdd(at, _hdMul(t, deep * (x - 0.5))), st = (0.0016 + 0.003 * q()) * (S.gone > 1 ? 1.5 : 1), o = _hdAdd(foot, _hdMul(_hdUnit(_hdAdd(d, [0, 0.25, 0])), st));
      const w = (deep > 0.008 ? 0.82 * x + 0.18 * q() : q()) - older * 0.22, what = w < S.gone ? 'pod' : w < S.gone + S.open ? 'open' : 'bud';
      if (S.brown && q() < 0.12) continue;
      handSliver(B.pig, o, _hdUnit(_hdSub(foot, o)), _hdPerp(d), st, 0.0007, 0, ink, ink);
      one(B, o, d, what, S, q);
    }
  }

  // ── the plant ───────────────────────────────────────────────────────────────
  // By stage: how tall its stems stand (of what they will be); of a ring's flowers
  // the shares gone by and open, the rest in bud; how many keep a tan dried one.
  const STAGES = {
    leaf:   { tall: 0 },
    budded: { tall: 0.62, gone: 0, open: 0, few: 0.8, green: 1 },
    bud:    { tall: 0.9, gone: 0, open: 0.3 },
    flower: { tall: 1, gone: 0.08, open: 0.64, tan: 0.5 },
    late:   { tall: 1, gone: 0.58, open: 0.36, tan: 0.5 },
    seed:   { tall: 1, gone: 9, open: 0, tan: 0.2 },
    over:   { tall: 1, gone: 9, open: 0, brown: 1, turned: 0.3 },
    dry:    { tall: 0.97, gone: 9, open: 0, brown: 1, winter: 1 },
  };

  function build(B, o) {
    const M = T.mat, G = T.grow, R = T.rings, rnd = o.rnd, H = o.H, W = o.W, v = o.v ? 1 : 0, whole = B.whole(), S = STAGES[o.stage] || STAGES.leaf, unit = Math.min(1.1, H / 0.3), spin = 6.283 * rnd(), shoots = whole ? M.shoots[v] : 16, wob = 6.283 * rnd(), spots = [];
    // The mat: short shoots, each a few pairs of leaves crossed one over another.
    for (let i = 0; i < shoots; i++) {
      const q = own(rnd), az = spin + i * 2.39996, r = (W / 2 - 0.035 * unit) * M.reach * Math.sqrt((i + 0.5) / shoots) * (1 + 0.12 * Math.sin(3 * az + wob) + 0.1 * (q() - 0.5)), foot = [Math.cos(az) * r, 0.002, Math.sin(az) * r], high = between(M.tall, q()) * (S.winter ? 0.3 : 1) * unit, up = _hdUnit([0.35 * (q() - 0.5) + 0.2 * Math.cos(az) * r / W, 1, 0.35 * (q() - 0.5) + 0.2 * Math.sin(az) * r / W]), top = _hdAdd(foot, _hdMul(up, high)), a0 = 6.283 * q(), big = (0.8 + 0.4 * q()) * unit, n = whole ? M.leaves + (q() < 0.4 ? 2 : 0) - (q() < 0.3 ? 2 : 0) : 4;
      spots.push(foot);
      if (whole) handTube(B.pig, [foot, top], 0.0009, 3, handLit(C(M.foot), 0.2));
      for (let k = 0; k < n; k++) {
        const x = k / (n - 1), a = a0 + (k % 2) * 3.1416 + (k >> 1) * 1.5708 + 0.5 * (q() - 0.5), el = S.winter ? 0.02 + 0.14 * q() : 0.12 + 0.95 * x * x + 0.35 * q(), r2 = q(), d = handDir(a, el), at = _hdAdd(foot, _hdMul(up, high * (0.35 + 0.65 * x)));
        const bronze = r2 < (S.turned || 0.07), own2 = S.winter ? _hdMul(three(M.winter, q()), 0.8 + 0.5 * r2) : null, s = 0.86 + 0.26 * q();
        leaf(B, at, d, square(UP, d), { long: big * between(M.long, 1 - 0.75 * x) * (0.85 + 0.3 * q()), wide: M.wide * (0.85 + 0.3 * q()), shape: SPOON, rise: (S.winter ? 0.05 : 0.1) + 0.2 * q(), hang: S.winter ? 0.2 : 0.25 + 0.5 * q(), fold: S.winter ? 0.8 : 0.3 + 0.4 * q(), tint: bronze ? [s * 1.35, s * 0.82, s * 0.75] : [s, s, s * 0.96], own: own2 }, q);
      }
    }
    if (!S.tall) return;
    // The stems, out of the mat's own shoots.
    const n = G.stems[v], tones = S.brown ? T.stem.dead : T.stem.live;
    for (let i = 0; i < n; i++) {
      const q = own(rnd), foot = spots[Math.floor((i + 0.3 + 0.5 * q()) / n * spots.length * 0.62)], az = Math.atan2(foot[2], foot[0]) + 0.9 * (q() - 0.5), lean = between(G.lean, q()), full = H * (i ? 0.7 + 0.24 * q() : 0.945), tall = full * S.tall, tone = 0.85 + 0.3 * q(), olive = q() * 0.5;
      const pts = handPath([foot[0], 0.002, foot[2]], handDir(az, 1.5708 - lean * 2.4), handDir(az, 1.5708 - lean * 0.4), tall, B.n(8, 2), 0.7), ink = (k) => handLit(_hdMul(three(tones, Math.min(1, k * 0.7 + olive)), tone), 0.2);
      handTube(B.pig, pts, (k) => unit * between(G.thick, k), B.n(6, 3), ink);
      const many = Math.max(1, Math.min(R.count[(i + v) % R.count.length], Math.floor((tall - 0.07) / (R.apart[0] * 1.05)) + 1)), at = [], turn = 6.283 * q(), sc = S.few || 1;
      let back = 0; for (let j = 0; j < many; j++) { at.push(1 - back / tall); back += R.apart[Math.min(j, 2)] * (0.9 + 0.25 * q()) * unit * (0.6 + 0.4 * S.tall); }
      at.forEach((k, j) => {
        const p = handAlong(pts, Math.max(0.05, k - (j ? 0 : 0.03))), num = Math.round(R.many[j] * (0.85 + 0.3 * q()) * sc);
        ring(B, p.at, p.dir, num, R.deep[j ? 1 : 0] * unit, j ? -0.9 : -1.25, j ? 0.4 : 1.4, S, j, q);
      });
      // Its own leaves in crossed pairs, and a small pair under each ring but the head.
      const where = G.pairs.filter((k) => k < at[at.length - 1] - 0.1).map((k) => [k, 0]).concat(at.slice(1).map((k) => [k - 0.02, 1]));
      where.forEach(([k, up2], j) => {
        const p = handAlong(pts, k), x = Math.min(1, k * 1.2), dead = S.brown;
        if (dead && q() < 0.5) return;
        for (const s of [0, 1]) {
          const f = handRing(p.dir, turn + (j % 2) * 1.5708 + s * 3.1416 + 0.3 * (q() - 0.5), up2 ? 1.2 : 0.75 + 0.3 * q()), l = unit * between(G.long, x) * (up2 ? 0.8 : 1) * (0.85 + 0.3 * q());
          leaf(B, p.at, f.t, f.n, { long: l, wide: G.wide, shape: LANCE, rise: 0.1, hang: (up2 ? 0.9 : 0.6) + 0.5 * q() + (dead ? 0.8 : 0), fold: 0.6, tint: [0.95, 0.95, 0.92], own: dead ? _hdMul(C(T.stem.dead[1]), 0.9) : null }, q);
        }
      });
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
    key: key, variants: 2, leaf: KINDS[key].green, skin: KINDS[key].skin, under: KINDS[key].under, rises: { leaf: true, budded: true },
    stage: stage, build(B, o) { T = KINDS[key]; build(B, o); } };

  if (typeof module !== 'undefined') module.exports = { stage, STAGES, KINDS, leaf, one, ring, SPOON, LANCE, name: 'beardtongue' };
})();

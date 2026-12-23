// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The Strawberry Spinach, made by hand (V4.79, F369) ──────────────────────
// Five or six stems from one root, upright and then arching out, over a ring of
// long-stalked leaves; up each of them balls of fruit, one in the foot of every
// leaf and then, past the last leaf, nine of them crowded to the end. A ball is
// beads packed round a middle, wet and shining, a dark seed showing in half.
// Every number is a row of `KINDS`, in metres where it is a length.
//
// What each photograph (iNaturalist, by id) gave:
//   403914917  a spike: eleven balls, the upper ones half a ball apart in a
//              zigzag and leafless, the lowest four one ball apart, each with a
//              small leaf; the stem a fifth as thick as a ball; some thirty
//              black dots on the side of a ball that is seen; magenta.
//   248639030  a ball close to: ten beads across, each round, split over a dark
//              seed, wet; at the corner an unripe one, pale with pink points.
//   99685917   nine balls touching, crimson, their beads standing out.
//   711141226  coral balls with no seeds showing yet; leaves three and a half
//              balls long and seven tenths as wide, the corners spreading, four
//              or five forward teeth a side, the stalk half the blade or more.
//   150464360  one crimson stem and dark crimson balls; leaves five balls long,
//              red at the edge, the lowest going yellow.
//   69404391   the ring of leaves from above, some fourteen, purple over green.
//   555222113  a whole plant: at least seven arching strings of balls, the
//              largest toward the foot, blood red.
//
// Estimated, no photograph showing it: a ball's true size (12 mm, from floras;
// everything else is measured in balls), the tight green balls of its flowering
// (about half that size), how fast they swell, and its winter: straw stems with
// a few dark shrunken balls.
//
// Triangles (V4.79): a ball is some 520 (ten a bead), a leaf 80 to 145. In
// fruit a plant is 55,600, three quarters of it the balls.

(function () {
  const KINDS = {
    'blitum capitatum': {
      green: '#6b983f', stem: ['#8f4a44', '#93a354', '#c0b86c'], dead: ['#6f5a3c', '#a58c5e', '#c4ad7c'], thick: [0.0024, 0.00095],
      // A ball of fruit (m): how large a ripe one is, how many beads, how many dark seeds show.
      ball: { r: 0.0064, beads: 52, seeds: 24, seed: '#170810', glint: '#ffd9e2',
              ripe: [['#ee3380', '#6d0428'], ['#e42460', '#5c0420'], ['#d62a5a', '#5e0820']], dark: ['#92204a', '#330816'], turning: ['#f0b59a', '#c2586a'], green: ['#b3c66c', '#6f8a3c'], dry: ['#6b4636', '#34201a'] },
      // A blade's half outline, foot to tip, [along, out] of its length: its corner, then each tooth's point, the notch after it and the edge running out to the next.
      edge: [[0, 0.015], [0.03, 0.2], [0.04, 0.4], [0.12, 0.3], [0.2, 0.3], [0.29, 0.345], [0.315, 0.262], [0.4, 0.248], [0.48, 0.275], [0.5, 0.2], [0.58, 0.185], [0.65, 0.2], [0.67, 0.135], [0.75, 0.118], [0.81, 0.12], [0.835, 0.07], [1, 0]],
      grow: { stems: [6, 5], nodes: 20, balls: 14, crowd: 9, leaf: [0.082, 0.025], rosette: [13, 15] },
    },
  };
  let T = KINDS['blitum capitatum'];           // the kind being built
  const _C = {};
  const C = (hex) => _C[hex] || (_C[hex] = handRgb(hex));
  const three = (cols, x) => (x < 0.5 ? handMix(C(cols[0]), C(cols[1]), x * 2) : handMix(C(cols[1]), C(cols[2]), x * 2 - 1));
  const own = (rnd) => mulberry32(Math.floor(rnd() * 1e9));      // dice of its own: one part's rolls do not move the next's
  const square = (up, d) => _hdUnit(_hdSub(up, _hdMul(d, _hdDot(up, d))));

  // ── the fruit ───────────────────────────────────────────────────────────────
  // A ball about `o`: beads all over it in a sunflower's order, no two as large
  // or as deep, each a low dome of ten triangles sunk far enough to meet its
  // neighbours in a crease, that its own normals round off, pale on top and dark
  // in the gaps; on half of them the seed, dark; and on the upper ones a wet
  // glint. `size` of a ripe one; `state`: 'green', 'turning', 'ripe', 'dark' or
  // 'dry'; `hid`: the way its stem lies, where no bead is drawn.
  function ball(B, o, ax, size, state, q, hid) {
    const K = T.ball, R = K.r * size, P = B.pig, tones = state === 'ripe' ? K.ripe[Math.floor(q() * K.ripe.length)] : K[state], top = C(tones[0]), low = C(tones[1]), whole = B.whole();
    handLathe(P, _hdSub(o, _hdMul(ax, R)), ax, [[0, 0], [R * 0.35, R * 0.74], [R, R * 0.93], [R * 1.65, R * 0.74], [R * 2, 0]].map((p) => [p[0], p[1] * (whole ? 0.92 : 1.05)]), B.n(7, 5), () => handLit(whole ? low : handMix(low, top, 0.55), 0.2));
    if (!whole) return;
    const n = Math.max(20, Math.round(K.beads * (state === 'green' ? 0.6 : 1))), r = 2.1 * R / Math.sqrt(n), U = _hdPerp(ax), V = _hdCross(ax, U), spin = q() * 6.283;
    const seeds = state === 'green' || state === 'turning' ? 0 : K.seeds / n, wet = state === 'dry' ? 0 : state === 'ripe' ? 0.8 : 0.3, HIGH = 0.5, IN = 0.52, OUT = 1.14, LOW = -0.52;
    for (let i = 0; i < n; i++) {
      const c = 1 - 2 * (i + 0.5) / n, s = Math.sqrt(1 - c * c), a = spin + i * 2.39996, nrm = _hdAdd(_hdMul(ax, c), _hdMul(_hdAdd(_hdMul(U, Math.cos(a)), _hdMul(V, Math.sin(a))), s));
      if (hid && _hdDot(nrm, hid) > 0.6) continue;
      const big = r * (0.78 + 0.46 * q()), at = _hdAdd(o, _hdMul(nrm, R * (0.85 + 0.22 * q()))), u = _hdPerp(nrm), v = _hdCross(nrm, u), lit = 0.84 + 0.32 * q(), turn = i, c0 = handLit(_hdMul(top, lit), 0.3), c1 = handLit(_hdMul(low, lit), 0.3), base = P.pos.length / 3;
      const put = (h, w, b, col) => _hdVert(P, _hdAdd(at, _hdAdd(_hdMul(nrm, big * h), _hdAdd(_hdMul(u, big * w * Math.cos(b)), _hdMul(v, big * w * Math.sin(b))))), col, 9, 0);
      for (let j = 0; j < 3; j++) put(HIGH, IN, turn + j * 2.0944, c0);
      for (let j = 0; j < 6; j++) put(LOW, OUT, turn + j * 1.0472, c1);
      P.idx.push(base, base + 1, base + 2);
      for (let j = 0; j < 3; j++) {
        const t = base + j, k = 2 * j, foot = (x) => base + 3 + (x + 6) % 6;
        P.idx.push(t, foot(k - 1), foot(k), t, foot(k), foot(k + 1), t, foot(k + 1), base + (j + 1) % 3);
      }
      if (q() < seeds) {
        const dark = handLit(C(K.seed), 0), d = P.pos.length / 3;
        for (let j = 0; j < 3; j++) put(HIGH + 0.06, 0.48, turn + 1.05 + j * 2.0944, dark);
        P.idx.push(d, d + 1, d + 2);
      } else if (nrm[1] > -0.2 && q() < wet) {
        const g = square([0.3, 1, 0.2], nrm), w = handLit(C(K.glint), 0.4);
        handSliver(P, _hdAdd(at, _hdAdd(_hdMul(nrm, big * (HIGH + 0.05)), _hdMul(g, big * 0.05))), g, _hdCross(nrm, g), big * 0.4, big * 0.34, 0, w, w);
      }
    }
  }

  // ── the leaf ────────────────────────────────────────────────────────────────
  // A blade from `at` along `dir`, its face to `up`: a triangle with spreading
  // corners and coarse teeth. o: {len, slim (its width, of a broad one's), rise
  // and hang (radians), fold, shade (a tint), rim (a tint its edge goes
  // toward), dead, rnd}. `u` is the distance from the midrib.
  function blade(B, at, dir, up, o) {
    const rnd = o.rnd, sweep = 0.12 * rnd(), dead = o.dead, part = dead ? B.pig : B.leaf, side = _hdUnit(_hdCross(up, dir)), M = 6, L = o.len, line = [[0, 0]], turn = (x) => o.rise - (o.rise + o.hang) * Math.pow(Math.max(0, x), 1.2), E = T.edge, W = 0.36 * L * o.slim;
    up = _hdCross(dir, side);
    for (let i = 0; i < M; i++) { const a = turn((i + 0.5) / M), q = line[i]; line.push([q[0] + Math.cos(a) * L / M, q[1] + Math.sin(a) * L / M]); }
    const spot = (x, w, z) => {
      const f = Math.min(M - 1e-6, Math.max(0, x * M)), i = Math.floor(f), g = f - i, a = turn(x), back = Math.min(0, x) * L, X = back + line[i][0] + (line[i + 1][0] - line[i][0]) * g - z * Math.sin(a), Y = line[i][1] + (line[i + 1][1] - line[i][1]) * g + z * Math.cos(a);
      const p = _hdAdd(at, _hdAdd(_hdMul(dir, X), _hdAdd(_hdMul(up, Y), _hdMul(side, w)))); p[1] = Math.max(0.003, p[1]); return p;
    };
    const h = o.shade, rim = o.rim || [1, 1, 1];
    if (!B.whole()) {
      const e = _hdSub(spot(1, 0, 0), at);
      handSheet(part, at, _hdUnit(e), square(up, _hdUnit(e)), { len: _hdLen(e), wid: 1.7 * W, rows: 2, cols: 1, profile: (x) => Math.max(0.04, 1 - x), bend: [0, 0], col: () => (dead ? handLit(three(T.dead, 0.4), 0.2) : h) });
      return;
    }
    const rows = L > 0.04 ? 2 : 1, wave = rnd() * 6.283, amp = 0.05 * L * (dead ? 2.5 : 1), fold = (w) => o.fold * Math.abs(w);
    for (const s of [1, -1]) {
      const base = part.pos.length / 3, n = E.length;
      // Its teeth are of no two sizes and its sides not alike: each tooth's own
      // share of `by`, from the leaf's `wave`, so that no dice are thrown for it.
      const odd = (i, by) => { const z = Math.sin(wave * 57 + 3 * s + 13 * Math.floor((i - 4) / 3) + 100 * by) * 4375; return by * (z - Math.floor(z) - 0.5); };
      E.forEach(([x, w], i) => {
        const j = i && i < n - 1 ? 1 : 0, xx = x + j * 0.02 * (rnd() - 0.5) + (i > 3 ? j * odd(i, 0.06) : 0) + (i < 6 ? sweep * Math.min(1, w / 0.3) * (1 - i / 6) : 0), ww = w * o.slim * L * (1 + j * 0.2 * (rnd() - 0.5)) * (1 + (i > 3 && i % 3 === 2 ? odd(i, 0.5) : 0)), x0 = Math.min(1, Math.max(0, xx - 0.3 * w));
        for (let k = 0; k <= rows - (i === n - 1 ? 1 : 0); k++) {              // its point is one point
          const f = k / rows, px = x0 + (xx - x0) * f, pw = ww * f, u = Math.min(1, pw / W), z = fold(pw) + amp * f * f * Math.sin(wave + px * 9 + (s > 0 ? 0 : 2)) - 0.25 * fold(pw) * f * f;
          const v = (0.94 + 0.1 * f) * (dead ? 0.85 + 0.3 * rnd() : 1), c = dead ? handLit(_hdMul(three(T.dead, 0.3 + 0.5 * f), v), 0.3) : [h[0] * v * (1 + (rim[0] - 1) * f * f), h[1] * v * (1 + (rim[1] - 1) * f * f), h[2] * v * (1 + (rim[2] - 1) * f * f)];
          _hdVert(part, spot(px, s * pw, z), c, s * u, 0.7 * px + 0.17 * u);
        }
      });
      for (let i = 0; i < n - 1; i++) for (let k = 0; k < rows; k++) {
        const a = base + i * (rows + 1) + k, b = a + 1, c = a + rows + 1, d = c + 1;
        if (i === n - 2 && k === rows - 1) { if (s > 0) part.idx.push(a, c, b); else part.idx.push(a, b, c); continue; }
        if (s > 0) part.idx.push(a, c, b, b, c, d); else part.idx.push(a, b, c, b, d, c);
      }
    }
  }

  // A leaf on its stalk, out of `at`, the stalk going along `f.t`.
  function leaf(B, at, f, o) {
    const q = o.rnd, long = o.len * o.stalk, end = _hdUnit(_hdAdd(f.t, [0, o.dead ? -0.5 : 0.1, 0])), line = handPath(at, f.t, end, long, B.n(3, 2), 1), e = line[line.length - 1];
    line.forEach((p) => { p[1] = Math.max(0.003, p[1]); });
    handTube(B.pig, line, (k) => 0.0011 * (0.6 + 0.4 * o.len / T.grow.leaf[0]) * (1 - 0.3 * k), B.n(4, 3), handLit(o.dead ? C(T.dead[1]) : handMix(C(T.stem[1]), C(T.stem[0]), o.red || 0), 0.2));
    blade(B, e, end, square([f.n[0] * 0.4, Math.max(0.3, f.n[1]) + 0.6, f.n[2] * 0.4], end), o);
  }

  // A leaf's own green: no two alike, the upper ones yellower.
  function green(k, q) {
    const s = 0.88 + 0.24 * q(), y = 0.14 * (q() - 0.5) + 0.16 * k;
    return [s * (1 + y), s * (1 + 0.06 * k), s * (1 - y)];
  }

  // ── the plant ───────────────────────────────────────────────────────────────
  // By stage: how tall it stands (of what it will), how far its balls have
  // swelled, and what the ball `t` of the way up a stem (0 the lowest) is doing.
  const STAGES = {
    leaf:   { tall: 0.34, cold: 1 },
    budded: { tall: 0.6 },
    flower: { tall: 0.84, size: (t) => 0.62 - 0.26 * t, what: () => 'green' },
    late:   { tall: 0.96, size: (t) => 1.02 - 0.42 * t, what: (t) => (t < 0.62 ? 'ripe' : t < 0.82 ? 'turning' : 'green') },
    fruit:  { tall: 1, size: (t) => 1.1 - 0.24 * t, what: (t, q) => (t < 0.12 && q() < 0.5 ? 'dark' : 'ripe') },
    over:   { tall: 0.98, size: (t) => 0.92 - 0.24 * t, what: (t, q) => (q() < 0.65 ? 'dark' : 'ripe'), old: 1 },
    dry:    { tall: 0.9, dry: 1, size: (t) => 0.5 - 0.12 * t, what: () => 'dry' },
  };

  function build(B, o) {
    const G = T.grow, rnd = o.rnd, H = o.H, W = o.W, v = o.v ? 1 : 0, whole = B.whole(), S = STAGES[o.stage] || STAGES.leaf, dry = S.dry, unit = Math.min(1, H / 0.5), spin = rnd() * 6.283, flat = !S.what && S.cold;
    const cold = flat ? [1.05, 0.62, 1.35] : null;
    // The leaves about its foot, on stalks as long as they are.
    const nr = whole ? G.rosette[v] + (flat ? 3 : 0) : 5;
    for (let i = 0; i < nr; i++) {
      const q = own(rnd), age = 1 - i / nr, az = spin + i * 2.39996 + 0.4 * (q() - 0.5), el = flat ? 0.12 + 0.7 * (1 - age) : 0.25 + 0.6 * q(), len = unit * G.leaf[0] * (flat ? (0.4 + 0.62 * age) * (0.85 + 0.3 * q()) : 0.75 + 0.4 * q()), yellow = q() < (S.old ? 0.7 : S === STAGES.fruit ? 0.35 : 0);
      if (dry) continue;
      const f = handRing([0, 1, 0], az, 1.5708 - el);
      leaf(B, [Math.cos(az) * 0.006, 0.004, Math.sin(az) * 0.006], f, { len: len, slim: 0.8 + 0.2 * q(), stalk: flat ? 0.3 + 0.5 * age : 1.0 + 0.4 * q(), rise: 0.1, hang: 0.35 + 0.4 * q(), fold: 0.18 + 0.15 * q(), shade: yellow ? [1.75, 1.12, 0.55] : cold ? [0.98, 0.86, 1.1] : green(0, q), rim: yellow ? [1.05, 0.62, 0.6] : cold, red: 0.7, rnd: q });
    }
    if (flat) return;
    const ns = whole ? G.stems[v] : Math.min(4, G.stems[v]);
    for (let i = 0; i < ns; i++) {
      const q = own(rnd), az = spin + 0.5 + i * 6.2832 / Math.max(1, ns - 1) + 0.4 * (q() - 0.5), outer = i ? 0.55 + 0.45 * q() : 0, long = H * S.tall * (i ? 0.74 + 0.2 * q() : 0.98);
      // Upright at first, then arching out: the outer ones as far as the plant is wide.
      const d0 = handDir(az, 1.5708 - 0.08 - 0.32 * outer), d1 = handDir(az + 0.5 * (q() - 0.5), 1.5708 - 0.12 - 0.85 * outer * Math.min(1, W / (0.7 * H))), pts = handPath([Math.cos(az) * 0.004, 0.001, Math.sin(az) * 0.004], d0, d1, long, B.n(14, 5), 1.6);
      if (whole) for (let j = 1; j < pts.length; j++) pts[j] = _hdAdd(pts[j], [0.007 * (q() - 0.5) * j / pts.length, 0, 0.007 * (q() - 0.5) * j / pts.length]);
      handTube(B.pig, pts, (k) => unit * (T.thick[0] + (T.thick[1] - T.thick[0]) * Math.pow(k, 0.8)), B.n(6, 3), (k) => handLit(dry ? _hdMul(three(T.dead, 0.3 + 0.5 * k), 1) : three(T.stem, Math.min(1, 0.1 + 1.0 * k)), 0.15));
      // Its nodes from the foot up: a leaf at each of the lower ones, a ball at each of the upper; the last eight crowd together.
      const N = G.nodes, a0 = q() * 6.283, crowd = G.crowd, top = 0.0064 * crowd / long, first = N - G.balls;
      for (let j = 0; j < N; j++) {
        const up = N - 1 - j, k = up < crowd ? 1 - top * up / crowd * 1.0 : 1 - top - (1 - top - 0.06) * Math.pow((up - crowd + 1) / (N - crowd), 1.45), at = handAlong(pts, k), f = handRing(at.dir, a0 + j * 2.39996 + 0.4 * (q() - 0.5), 0.95 + 0.25 * (q() - 0.5));
        const t = (j - first) / (G.balls - 1), leafy = up >= crowd - 2;
        if (leafy && (whole || j % 2) && !(dry && q() < 0.75)) {
          const y = j / (N - crowd + 1), len = unit * (G.leaf[0] + (G.leaf[1] - G.leaf[0]) * Math.pow(y, 1.1)) * (0.85 + 0.3 * q()), yellow = S.old ? q() < 0.7 : S === STAGES.fruit && j < 3 && q() < 0.5;
          leaf(B, at.at, dry ? handRing(at.dir, a0 + j * 2.39996, 2.2) : f, { len: len * (dry ? 0.7 : 1), slim: 1 - 0.42 * y * y, stalk: 0.85 - 0.5 * y, rise: 0.15, hang: dry ? 1.2 : 0.5 + 0.5 * q(), fold: dry ? 0.9 : 0.12 + 0.2 * q(), shade: yellow ? [1.75, 1.15, 0.55] : green(y, q), rim: yellow ? [1.05, 0.62, 0.6] : null, red: 0.4 * (1 - y), dead: dry, rnd: q });
        }
        if (!S.what || t < 0) continue;
        if (dry && q() < 0.35) continue;
        const size = S.size(t) * (0.88 + 0.24 * q()), off = handRing(at.dir, a0 + j * 2.39996 + 0.1, 1.35);
        ball(B, _hdAdd(at.at, _hdMul(off.t, unit * T.ball.r * size * (up < crowd ? 0.6 : 0.95))), _hdUnit(_hdAdd(off.t, [0, 0.3, 0])), unit * size, S.what(t, q), q, _hdMul(off.t, -1));
      }
    }
  }

  function stage(p, month) {
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    if (diedBack(p, month)) return 'dry';
    const k = handPhase(month, p.bloom_start, p.bloom_end);
    if (k < 0) return k >= -1 ? 'budded' : 'leaf';
    if (k > 2.5) return 'over';
    return k > 1 ? 'fruit' : k > 0.99 && p.bloom_end !== p.bloom_start ? 'late' : 'flower';
  }

  for (const key in KINDS) HAND_MODELS[key] = {
    key: key, variants: 2, leaf: KINDS[key].green, rises: { leaf: true, budded: true },
    stage: stage, build(B, o) { T = KINDS[key]; build(B, o); } };

  if (typeof module !== 'undefined') module.exports = { stage, STAGES, KINDS, ball, blade, leaf, green, name: 'spinach' };
})();

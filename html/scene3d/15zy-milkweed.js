// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The Oval-leaf Milkweed, made by hand (V4.83, F369) ──────────────────────
// A few plain upright stems standing a little apart, each with seven or eight
// pairs of soft oval leaves, every pair at a right angle to the last, and at
// its top one to three loose balls of cream-white flowers on thin stalks from
// one point. A flower is five petals folded right down against its stalk and,
// standing on them, a crown of five pointed hoods, each a scoop open to the
// middle. One or two pods to a stem stand straight up on bent stalks, split
// down one side and let out white silk with flat brown seeds.
// Every number is a row of `KINDS`, in metres where it is a length.
//
// What each photograph (iNaturalist, by id) gave:
//   216380300  a stem in flower: five pairs of leaves to be seen, its foot out
//              of the frame, six or seven centimetres apart, the lowest broad
//              ovals and the top ones narrow; two balls of twelve and eight
//              flowers over the top pair; petals six or seven millimetres and
//              not half as wide, hanging, a few only half way down; the hoods
//              five scoops leaning out, apart from half their height, yellow
//              within and white at the rim, going butter yellow all over with
//              age; a pale column in the middle, with a green slit at its foot
//              between each two.
//   529012300  two balls of twenty-five and six, and a third in bud: the buds
//              round and salmon pink; the hoods from above a five-pointed star,
//              a petal between each two.
//   20026808   the leaf: over twice as long as wide, round at its foot, blunt
//              with a small point, seven or eight pale side veins, its edge
//              waved, grey-green; the stem pale and downy.
//   83345711   a stem without flowers, from above.
//   9721289    August: three pods at the top of a stem, eight or nine
//              centimetres, fattest a third of the way up and drawn out to a
//              long neck, pale green flushed grey-pink, on bent stalks.
//   232743907  October: a pod open like a boat, straw within and grey without,
//              an orange-brown strip down its middle, the silk three
//              centimetres long, the seeds five millimetres.
//   26620392   later: slate-grey pods, the silk hanging out in curls, no leaves.
//
// Estimated, no photograph showing it: how many stems stand in the room the
// catalogue gives it (three that flower, one or two that do not), and the
// shoots in May.
//
// Triangles (V4.83): a flower is 320 with its stalk, a leaf 136, a pod 180, open
// 330. In flower a plant is 42,000, three quarters of it the balls.

(function () {
  const KINDS = {
    'asclepias ovalifolia': {
      green: '#6b9a66', under: ['#adc6a4', 0.45],
      // A plant: stems that flower and stems that do not; how far apart they stand, of its width; pairs of leaves up each; how thick a stem.
      grow: { stems: [3, 3], shoots: [2, 1], apart: 0.21, pairs: 8, thick: [0.0017, 0.0011] },
      stem: { live: ['#8a8a52', '#8fa85a', '#a3b970'], late: ['#7c5250', '#8a6655', '#93845a'], dead: ['#7a6958', '#8c7a68', '#9a8b7a'] },
      // A leaf: how long, how wide of its own length low on the stem and high, its yellows when it turns.
      leaf: { long: 0.069, wide: [0.53, 0.36], turned: ['#86a254', '#bcb456', '#c6ae54'] },
      // A ball: flowers in the first, the second and the third; how long their stalks; how long its own.
      ball: { many: [20, 14, 9], stalk: [0.0145, 0.0205], neck: [0.024, 0.036], stalkTone: ['#a8ab72', '#b3a07a'] },
      flower: { petal: [0.0068, 0.003], hood: [0.0054, 0.003], white: '#fdfbe6', base: '#e2e5b8', shade: '#ebe8c6', inside: ['#e0d05c', '#d8b606'], old: '#e6cc22', disc: '#f4f4e2', slit: '#7f8a48', bud: ['#b9b487', '#d9a98a', '#d58f78'] },
      pod: { long: [0.074, 0.092], fat: 0.0088, green: ['#b9c78e', '#b3c088', '#a9a190'], ripe: ['#a79f80', '#9b9484', '#857c74'], dry: ['#8d8781', '#7f7975', '#6b6664'], inside: '#cfbb95', strip: '#a9672f', seed: '#6b4526', silk: '#eeeeea' },
    },
  };
  let T = KINDS['asclepias ovalifolia'];           // the kind being built
  const _C = {};
  const C = (hex) => _C[hex] || (_C[hex] = handRgb(hex));
  const three = (cols, x) => (x < 0.5 ? handMix(C(cols[0]), C(cols[1]), x * 2) : handMix(C(cols[1]), C(cols[2]), x * 2 - 1));
  const own = (rnd) => mulberry32(Math.floor(rnd() * 1e9));      // dice of its own: one part's rolls do not move the next's
  const square = (up, d) => _hdUnit(_hdSub(up, _hdMul(d, _hdDot(up, d))));
  const dim = (c, k) => [c[0] * k, c[1] * k, c[2] * k].concat(c.slice(3));      // a colour made darker, and what it lets through left as it was
  const UP = [0, 1, 0];
  // A width read off a list of [how far along, how wide].
  const table = (list) => (x) => { let i = 1; while (i < list.length - 1 && list[i][0] < x) i++; const [a, u] = list[i - 1], [b, v] = list[i]; return u + (v - u) * Math.max(0, Math.min(1, (x - a) / (b - a))); };
  const PETAL = table([[0, 0.5], [0.2, 0.84], [0.4, 0.98], [0.6, 1], [0.8, 0.8], [1, 0.12]]), HOOD = table([[0, 0.6], [0.25, 0.9], [0.5, 1], [0.75, 0.78], [1, 0.06]]);
  const VEINS = [0, 0.06, 0.17, 0.29, 0.41, 0.53, 0.65, 0.79, 1];     // where along the midrib of a leaf they leave it
  const OVAL = table([[0, 0.1], [0.05, 0.46], [0.12, 0.72], [0.25, 0.92], [0.4, 1], [0.58, 0.97], [0.74, 0.8], [0.87, 0.53], [0.95, 0.28], [1, 0.03]]);
  const SPINDLE = table([[0, 0.22], [0.06, 0.55], [0.16, 0.86], [0.3, 1], [0.44, 0.92], [0.6, 0.62], [0.75, 0.36], [0.9, 0.19], [1, 0.05]]);

  // ── the flower ──────────────────────────────────────────────────────────────
  // On the end of its stalk at `o`, its crown along `ax`. `old`: 0 white, 1 the
  // butter yellow it ends as. Its petals are narrow and hang down round the
  // stalk, some of them only half way; a hood is a scoop, deep and yellow
  // within, with a small horn standing in it; and between two hoods, at the
  // foot of the pale column in the middle, is a green slit.
  function flower(B, o, ax, size, old, q) {
    const F = T.flower, P = B.pig, s = size, u = _hdPerp(ax), v = _hdCross(ax, u), spin = q() * 6.283, lit = 0.96 + 0.08 * q(), way = (a) => _hdAdd(_hdMul(u, Math.cos(a)), _hdMul(v, Math.sin(a)));
    const white = handMix(C(F.white), C(F.old), 0.1 * old), outer = handMix(C(F.white), C(F.old), 0.85 * old), base = handMix(C(F.base), C(F.old), 0.2 * old), lean = 0.42 + 0.3 * old + 0.12 * q(), inside = handMix(C(F.inside[0]), C(F.inside[1]), old), shade = handMix(C(F.shade), C(F.old), 0.2 * old), hang = 1.2 + 0.4 * q();
    const slit = handLit(C(F.slit), 0.2), horn = handLit(inside, 0.4);
    for (let k = 0; k < 5; k++) {
      const r = way(spin + k * 1.25664 + 0.1 * (q() - 0.5)), h = way(spin + (k + 0.5) * 1.25664), down = hang + 0.3 * (q() - 0.5);
      handSheet(P, _hdAdd(o, _hdMul(r, 0.001 * s)), _hdUnit(_hdAdd(r, _hdMul(ax, 0.1))), ax, { len: F.petal[0] * s * (0.94 + 0.12 * q()), wid: F.petal[1] * s, rows: 5, cols: 2, profile: PETAL, cup: -0.6, bend: (x) => -down * Math.min(1, 2.4 * x) + 0.4 * Math.max(0, x - 0.5),
        col: (x, w) => handLit(_hdMul(handMix(base, white, Math.min(1, 0.1 + 1.3 * x + 0.35 * Math.abs(w))), lit * (w ? 1.02 : 0.94)), 0.6), back: () => _hdMul(shade, 0.95) });
      handSheet(P, _hdAdd(o, _hdAdd(_hdMul(h, 0.0012 * s), _hdMul(ax, -0.0004 * s))), _hdUnit(_hdAdd(_hdMul(ax, Math.cos(lean)), _hdMul(h, Math.sin(lean)))), _hdUnit(_hdSub(_hdMul(ax, Math.sin(lean)), _hdMul(h, Math.cos(lean)))), { len: F.hood[0] * s * (0.95 + 0.1 * q()), wid: F.hood[1] * s, rows: 4, cols: 4, profile: HOOD, cup: (x) => 1.4 - 0.4 * x, bend: (x) => 0.12 - 0.42 * x * x,
        col: (x, w) => handLit(_hdMul(handMix(inside, outer, 0.1 * x + 0.85 * w * w), lit * (0.8 + 0.2 * Math.max(x, w * w))), 0.45), back: (x) => _hdMul(handMix(outer, base, 0.4 * (1 - x)), lit) });
      handSliver(P, _hdAdd(o, _hdAdd(_hdMul(h, 0.0014 * s), _hdMul(ax, 0.0014 * s))), _hdUnit(_hdAdd(ax, _hdMul(h, 0.1))), _hdCross(ax, h), 0.0022 * s, 0.0006 * s, 0, horn, horn);
      handKite(P, _hdAdd(o, _hdAdd(_hdMul(r, 0.00135 * s), _hdMul(ax, 0.0002 * s))), ax, _hdCross(ax, r), 0.0017 * s, 0.0005 * s, 0.4, slit, slit);
    }
    handLathe(P, _hdAdd(o, _hdMul(ax, 0.0002 * s)), ax, [[0, 0.0011 * s], [0.0016 * s, 0.0013 * s], [0.0024 * s, 0.001 * s], [0.0025 * s, 0]], 5, (k) => handLit(_hdMul(C(F.disc), k < 0.6 ? 0.84 : 1), 0.4));
  }

  // A bud, round, on the end of its stalk.
  function bud(B, o, ax, size, q) {
    const F = T.flower, r = 0.0021 * size, tone = three(F.bud, q());
    handLathe(B.pig, o, ax, [[0, r * 0.3], [r * 0.5, r * 0.92], [r * 1.25, r], [r * 1.9, r * 0.6], [r * 2.2, 0]], B.n(7, 3), (k, a) => handLit(_hdMul(handMix(C(F.bud[0]), tone, Math.min(1, k * 2.2)), 0.92 + 0.1 * Math.cos(a * 5)), 0.35));
  }

  // One ball at `o`, its stalks leaving one point; `S` {open, old: how yellow}.
  function ball(B, o, dir, many, open, old, q) {
    const K = T.ball, whole = B.whole(), spin = q() * 6.283, st = K.stalkTone.map(C);
    if (!whole) { const r = open ? 0.026 : 0.014, c = handLit(C(open ? T.flower.white : T.flower.bud[1]), 0.6); handStar(B.pig, _hdAdd(o, _hdMul(dir, r * 1.2)), dir, spin, 7, [r, -r * 0.7], null, c, c); return; }
    for (let i = 0; i < many; i++) {
      // From over the top to a little under the middle of the ball.
      const z = 1 - 1.42 * (i + 0.5) / many, f = handRing(dir, spin + i * 2.39996, Math.acos(z) + 0.2 * (q() - 0.5)), shut = i / many >= open, l = (K.stalk[0] + (K.stalk[1] - K.stalk[0]) * q()) * (shut ? 0.72 : 1);
      const line = handPath(o, f.t, _hdUnit(_hdAdd(f.t, _hdMul(UP, 0.28))), l, 3, 1), e = handAlong(line, 1);
      handTube(B.pig, line, (k) => 0.00042 + 0.00016 * k, 3, (k) => handLit(handMix(st[0], st[1], 0.3 + 0.5 * k), 0.25));
      const ax = _hdUnit(_hdAdd(e.dir, [0.24 * (q() - 0.5), 0.12, 0.24 * (q() - 0.5)]));
      if (shut) bud(B, e.at, ax, 0.8 + 0.4 * q(), q); else flower(B, e.at, ax, 0.94 + 0.14 * q(), Math.min(1, Math.max(0, old + 1.4 * (q() - 0.5))), q);
    }
  }

  // ── the pod ─────────────────────────────────────────────────────────────────
  // From `o` on a stalk that goes out toward `az` and turns up: a spindle
  // standing straight, `share` of its full length. tone: a row of the kind's;
  // `split`: open down one side, its silk coming out, `silk` tufts of it.
  function pod(B, o, az, share, tone, split, silk, q) {
    const K = T.pod, whole = B.whole(), r = [Math.cos(az), 0, Math.sin(az)], cols = K[tone], long = (K.long[0] + (K.long[1] - K.long[0]) * q()) * share, fat = K.fat * (0.12 + 0.88 * share), ink = handLit(three(tone === 'dry' ? T.stem.dead : T.stem.late, 0.4), 0.15), v = 0.94 + 0.12 * q();
    const elbow = [[0, 0], [0.004, 0.0005], [0.0072, -0.0018], [0.0092, -0.0042], [0.0112, -0.0044], [0.0124, -0.0015], [0.0126, 0.004]].map(([x, y]) => _hdAdd(o, _hdAdd(_hdMul(r, x * (0.5 + 0.5 * share)), [0, y * (0.5 + 0.5 * share), 0]))), foot = elbow[6];
    if (whole) handTube(B.pig, elbow, (k) => (0.0009 + 0.0007 * k) * (0.6 + 0.4 * share), 5, ink);
    const d0 = _hdUnit(_hdAdd(UP, _hdMul(r, 0.22 + 0.2 * q()))), d1 = _hdUnit(_hdAdd(UP, _hdMul(r, 0.1 * (q() - 0.7)))), line = handPath(foot, d0, d1, long, B.n(11, 4), 1);
    if (!split || !whole) { handTube(B.pig, line, (k) => fat * SPINDLE(k), B.n(9, 4), (k) => handLit(_hdMul(three(cols, k), v * (0.92 + 0.12 * k)), 0.3), 0.6); return; }
    // A boat, its mouth to `m`.
    const m = square(_hdTurn(r, UP, 1.6 * (q() - 0.5)), d0), side = _hdCross(m, d0), gape = 1.35 + 0.5 * q();
    handSheet(B.pig, _hdSub(foot, _hdMul(m, fat * 0.5)), d0, m, { len: long, wid: fat * 4.4, rows: 11, cols: 6, profile: (x) => Math.max(0.05, SPINDLE(x)), cup: gape, bend: (x) => 0.12 - 0.3 * x,
      col: (x, u) => handLit(_hdMul(C(K.inside), v * (0.84 + 0.16 * Math.abs(u))), 0.3), back: (x, u) => _hdMul(three(cols, x), v * (0.9 + 0.12 * Math.cos(u * 9))) });
    const heart = _hdAdd(foot, _hdMul(m, -fat * 0.15));
    handKite(B.pig, _hdAdd(heart, _hdMul(d0, long * 0.12)), _hdUnit(_hdAdd(d0, _hdMul(m, 0.05))), side, long * 0.62, fat * 0.55, 0.4, handLit(C(K.strip), 0.3), handLit(C(K.strip), 0.3));
    const white = handLit(C(K.silk), 0.9);
    for (let i = 0; i < silk; i++) {
      // Out of the mouth, over, and down: a lock of it at a time.
      const k = 0.2 + 0.62 * ((i * 0.618) % 1), at = _hdAdd(_hdAdd(foot, _hdMul(d0, long * k)), _hdAdd(_hdMul(m, fat * (0.1 + 1.1 * q())), _hdMul(side, fat * 1.4 * (q() - 0.5)))), t = _hdUnit(_hdAdd(_hdMul(m, 0.6 + 0.6 * q()), _hdAdd(_hdMul(side, 1.6 * (q() - 0.5)), _hdMul(UP, 1.1 * q() - 0.35)))), l = 0.026 + 0.014 * q();
      handSheet(B.fuzz, at, t, square(_hdAdd(UP, [0.9 * (q() - 0.5), 0, 0.9 * (q() - 0.5)]), t), { len: l, wid: l * (0.5 + 0.4 * q()), rows: 4, cols: 1, profile: () => 1, bend: [0.4 * q(), -0.7 - 1.5 * q()], twist: (x) => 1.2 * (k - 0.5) * x, uv: HAND_TUFT, col: () => white });
      if (i % 2) handKite(B.pig, _hdSub(at, _hdMul(t, 0.003)), t, square(side, t), 0.0055, 0.0036, 0.5, handLit(C(K.seed), 0.1), handLit(C(K.seed), 0.1));
    }
  }

  // ── the leaf ────────────────────────────────────────────────────────────────
  // From `at` along `dir`, its face to `up`: a very short stalk and an oval
  // blade, its edge waved. `turned`: 0 green to 1 yellow. Whole, its mesh follows
  // its veins, seven a side leaning on to its tip: each stretch between two is a
  // cushion with corners of its own, so that the light breaks at the vein.
  function leaf(B, at, dir, up, len, wide, turned, q) {
    const part = turned ? B.pig : B.leaf, s = 0.88 + 0.22 * q(), y = 0.08 * (q() - 0.5), foot = _hdAdd(at, _hdMul(dir, 0.0035));
    const col = turned ? (x, u) => handLit(_hdMul(three(T.leaf.turned, Math.min(1, turned * (0.6 + 0.4 * Math.abs(u)) + 0.2 * x * turned)), s), 0.6) : (x, u) => { const v = s * (0.94 + 0.08 * x) * (u ? 1 : 0.97); return [v * (0.99 + y), v, v * (0.98 - y)]; };
    const curl = [0.12 + 0.12 * q(), -(0.12 + 0.36 * q())], cup = 0.2 + 0.3 * q(), amp = 0.12 + 0.1 * q(), beat = 1.4 + q(), ph = 6.283 * q(), twist = 0.3 * (q() - 0.5);
    if (!B.whole()) { handSheet(part, foot, dir, up, { len: len, wid: len * wide, rows: 2, cols: 1, profile: OVAL, bend: curl, cup: cup, uv: 'leaf', col: col }); return; }
    handTube(B.pig, [at, foot], 0.0009, 4, handLit(three(T.stem.live, 1), 0.3));
    const d0 = _hdUnit(dir), side = _hdUnit(_hdCross(up, d0)), nrm = _hdCross(d0, side), line = [foot], way = (x) => { const a = curl[0] + (curl[1] - curl[0]) * x; return [_hdAdd(_hdMul(d0, Math.cos(a)), _hdMul(nrm, Math.sin(a))), _hdAdd(_hdMul(d0, -Math.sin(a)), _hdMul(nrm, Math.cos(a)))]; };
    for (let i = 0; i < 40; i++) line.push(_hdAdd(line[i], _hdMul(way((i + 0.5) / 40)[0], len / 40)));
    // `m` along the midrib and `u` of the way to the edge, where the veins have carried it on toward the tip.
    const spot = (m, u, puff) => {
      const b = Math.abs(u), x = m + 0.24 * Math.pow(b, 1.3) * Math.min(1, m / 0.16) * (1 - m), f = x * 40, j = Math.min(39, Math.floor(f)), h = _hdTurn(way(x)[1], d0, twist * x), w = 0.5 * len * wide * OVAL(x);
      const rise = w * (cup * 0.5 * b * b + amp * Math.pow(b, 1.5) * Math.sin(6.2832 * beat * x + ph + u * 0.9)) + puff * [0, 1, 0.4][Math.round(2 * b)] * 0.1 * w;
      _hdVert(part, _hdAdd(_hdLerp(line[j], line[j + 1], f - j), _hdAdd(_hdMul(_hdTurn(side, d0, twist * x), u * w), _hdMul(h, rise))), dim(col(x, u), puff ? 1.05 : 0.9), u, 0.38 * b);
    };
    for (let i = 0; i < VEINS.length - 1; i++) for (const s of [-1, 1]) {
      const at0 = part.pos.length / 3;
      for (let r = 0; r < 3; r++) for (const b of s < 0 ? [-1, -0.5, 0] : [0, 0.5, 1]) spot(VEINS[i] + (VEINS[i + 1] - VEINS[i]) * r / 2, b, r === 1 ? 1 : 0);
      for (let r = 0; r < 2; r++) for (let j = 0; j < 2; j++) { const e = at0 + r * 3 + j; part.idx.push(e, e + 3, e + 1, e + 1, e + 3, e + 4); }
    }
  }

  // ── the plant ───────────────────────────────────────────────────────────────
  // By stage: how tall (of what it will be); the share of flowers open in the
  // first, second and third ball (below 0: no such ball yet), how yellow they
  // are; what its pods are, how long, how many of them have split and how much
  // silk is left in one; how many leaves have turned, and dropped.
  const STAGES = {
    leaf:   { tall: 0.62 },
    budded: { tall: 0.84, open: [0, 0, -1] },
    bud:    { tall: 0.94, open: [0.5, 0, 0] },
    flower: { tall: 1, open: [1, 0.72, 0], old: 0.25 },
    late:   { tall: 1, open: [-1, 1, 0.85], old: 0.75, pods: 'green', share: 0.35 },
    seed:   { tall: 1, pods: 'green', share: 1, turned: 0.25 },
    over:   { tall: 1, pods: 'ripe', share: 1, split: 0.55, silk: 26, turned: 1, fallen: 0.35 },
    dry:    { tall: 0.97, pods: 'dry', share: 0.98, split: 1, silk: 11, dry: 1 },
  };

  function build(B, o) {
    const G = T.grow, E = T.leaf, K = T.ball, rnd = o.rnd, H = o.H, W = o.W, v = o.v ? 1 : 0, whole = B.whole(), S = STAGES[o.stage] || STAGES.leaf, unit = Math.min(1, H / 0.5), spin = rnd() * 6.283, late = S.pods && !S.dry;
    const tones = S.dry ? T.stem.dead : late ? T.stem.late : T.stem.live, n = G.stems[v] + G.shoots[v];
    for (let i = 0; i < n; i++) {
      const q = own(rnd), blooms = i < G.stems[v], az = spin + i * 2.39996 + 0.5 * (q() - 0.5), far = W * G.apart * (i ? 0.75 + 0.5 * q() : 0.06), lean = 0.05 + 0.09 * q(), top = 0.058 * (S.open || S.pods ? 1 : 0.2);
      if (S.dry && !blooms) continue;                            // a stem that bore nothing is down by winter
      const tall = Math.max(0.05, H * S.tall * (blooms ? 0.99 - 0.16 * q() * (i ? 1 : 0) : 0.55 + 0.2 * q()) - top * unit), at0 = [Math.cos(az) * far, 0, Math.sin(az) * far], turn = q() * 6.283, tone = 0.9 + 0.2 * q();
      const pts = handPath(at0, handDir(az, 1.5708 - lean), handDir(az + q(), 1.5708 - lean * 0.4), tall, B.n(9, 3), 1), ink = (k) => handLit(_hdMul(three(tones, 0.15 + 0.8 * k), tone), 0.2);
      handTube(B.pig, pts, (k) => unit * (G.thick[0] + (G.thick[1] - G.thick[0]) * k), B.n(7, 3), ink);
      const np = G.pairs - (blooms ? 0 : 1), node = [];
      for (let j = 0; j < np; j++) {
        const x = j / (np - 1), k = 0.1 + 0.89 * Math.pow(x, 0.92), p = handAlong(pts, k), a = turn + j * 1.5708 + 0.2 * (q() - 0.5), size = E.long * unit * (j ? [0, 0.72, 0.9, 1, 1.05, 1.04, 0.96, 0.76][Math.min(7, j)] : 0.45) * (S.tall < 0.7 ? 0.8 : 1), wide = E.wide[0] + (E.wide[1] - E.wide[0]) * x;
        node.push([p, a]);
        if (S.dry) continue;
        for (const s of [0, Math.PI]) {
          const r = q(), t = S.turned && q() < S.turned ? (S.fallen ? 0.35 + 0.65 * q() : 0.1 + 0.35 * q()) : 0, f = handRing(p.dir, a + s, (S.tall < 0.7 ? 0.55 + 0.5 * (1 - x) : 0.72 + 0.3 * (1 - x) + (x > 0.95 && (S.open || S.pods) ? 0.28 : 0)) + 0.26 * r);
          if ((S.fallen && q() < S.fallen) || (!whole && q() < 0.3)) continue;
          leaf(B, p.at, f.t, f.n, size * (0.9 + 0.2 * q()), wide * (0.92 + 0.16 * q()), t, q);
        }
      }
      if (!blooms || !(S.open || S.pods)) continue;
      // Its balls: one over the top, one beside it from the same pair of leaves, one from the pair below.
      const last = node[np - 1], below = node[np - 2], heads = [[last[0], 0.16, last[1] + 1.5708], [last[0], 0.95, last[1] - 1.35], [below[0], 0.62, below[1] + 3.3]], b = i === 1 && !S.pods ? 2 : 3;
      for (let j = 0; j < b; j++) {
        const [p, out, a] = heads[j], open = S.open ? S.open[j] : -1, neck = (K.neck[0] + (K.neck[1] - K.neck[0]) * q()) * unit * [1, 1.35, 1.6][j] * (S.tall < 0.9 ? 0.6 : 1), f = handRing(p.dir, a, out + 0.12 * (q() - 0.5)), line = handPath(p.at, f.t, _hdUnit(_hdAdd(f.t, _hdMul(UP, 0.7))), neck, 3, 1), e = handAlong(line, 1), many = Math.round(K.many[j] * (0.86 + 0.28 * q()));
        const bears = S.pods && (j === 0 ? 1 + (q() < 0.55 ? 1 : 0) : S.open ? 0 : j === 1 && q() < 0.5 ? 1 : 0);
        if (open < 0 && !bears) continue;
        handTube(B.pig, line, (k) => unit * (0.00105 - 0.0001 * k), B.n(5, 3), ink(0.9));
        if (open >= 0) ball(B, e.at, _hdUnit(_hdAdd(e.dir, _hdMul(UP, 0.4))), many, open, S.old || 0, q);
        for (let m = 0; m < bears; m++) pod(B, e.at, a + 0.6 + m * 2.7 + q(), S.share * (0.86 + 0.18 * q()) * unit, S.pods, q() < (S.split || 0), S.silk || 0, q);
      }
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

  if (typeof module !== 'undefined') module.exports = { stage, STAGES, KINDS, flower, bud, ball, pod, leaf, name: 'milkweed' };
})();

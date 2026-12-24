// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The Tall Lungwort, made by hand (V4.83, F369) ───────────────────────────
// A crown of leafy stems leaning apart, each arching over at its top into a
// bunch of hanging blue bells, with thin branches from the joints below it that
// end in smaller ones; long pointed leaves up the stems, hanging by their outer
// halves, and broad heart-footed ones on long stalks at the ground. A bunch
// opens from its foot on: cups that have dropped their bells, bells, and pink
// buds at its end.
// Every number is a row of `KINDS`, in metres where it is a length.
//
// What each photograph (iNaturalist, by id) gave:
//   250177238  two whole stems: ten or eleven leaves each, five or six
//              centimetres apart, the low ones ten to thirteen long and hanging,
//              the top ones half that; the tops arched over, eight to fifteen
//              bells to a bunch; a small leaf standing on past the arch.
//   514759138  three or four thin branches from the upper joints, each a bunch of
//              three to six with a pair of small leaves at its bend.
//   519937155  the bell from the side: a narrow tube, white at its foot, then a
//              step out to a cup twice as wide with five shallow round lobes,
//              fourteen or fifteen millimetres in all; the bud an egg, magenta;
//              hairy stalks and narrow hairy sepals; a cup whose bell has dropped,
//              four yellow-green nutlets in it and a long white style.
//   19816452   into the mouth: broad lobes, a fold between two, deeper blue
//              within, tan anthers at the throat.
//   401577363  a bunch hanging straight down, its sepals grey with white hair.
//   81305361   two leaves over a bunch; the bells going grey with age.
//   394622880  a bunch in the hand, blue, violet and pink together.
//   95968522   the leaf at the ground: hardly longer than wide, heart-shaped at
//              its foot, five or six sunk veins a side that curve with the edge to
//              the tip, blue-green.
//   530364883  the same in the sun, eleven centimetres, yellow-green.
//
// Estimated, no photograph showing it: how many stems a crown bears, and all of
// the fall and the winter.
//
// Triangles (V4.83): a bell is 141 with its cup, a bud 96, a cup with its
// nutlets 65, a leaf 72, one at the ground 420 (four veins a side drawn in it).
// In flower a plant is 52,000, two thirds of it the bunches.

(function () {
  const KINDS = {
    'mertensia paniculata': {
      green: '#5b8a4a', under: ['#9dba8c', 0.4],
      // A plant: stems; how far from the middle they start and how far they lean (radians); how thick; leaves up one; leaves at the ground.
      grow: { stems: [8, 7], foot: 0.035, lean: [0.05, 0.33], thick: [0.0027, 0.0015], nodes: 13, ground: [9, 8] },
      stem: { live: ['#8b985a', '#8ea95a', '#9cba66'], late: ['#8a7c4a', '#98914f', '#a59d5c'], dead: ['#6f5c48', '#84705a', '#96836c'], hair: 0.0010 },
      leaf: { long: [0.122, 0.056], wide: [0.42, 0.33], stalk: [0.026, 0.002], turned: ['#88a04c', '#bfb14e', '#b0904a'], dead: ['#5e4a36', '#7a6248'] },
      heart: { long: [0.085, 0.118], wide: 0.82, stalk: [0.075, 0.125] },
      // A bunch: how many at a stem's end and at a branch's; how long their stalks.
      bunch: { many: [15, 5.4], stalk: [0.010, 0.015], axis: [0.03, 0.016] },
      branch: { many: [3, 2], long: [0.05, 0.095] },
      // A bell: how long, its rings [how far along, how wide], its rim [how much longer at a lobe, how wide there and at the notch].
      bell: { long: 0.0128, rings: [[0.02, 0.0012], [0.38, 0.0018], [0.5, 0.0029], [0.84, 0.0035]], lobe: 0.0022, rim: [0.0044, 0.0037],
        out: '#5479e2', in: '#3454c4', foot: '#a9b9ee', edge: '#7f9ff2', young: '#8d74d2', anther: '#b0935c', scale: '#93a8f0', style: '#ccd7b4' },
      bud: { long: 0.0072, fat: 0.0021, tones: ['#c98ca3', '#b5649a', '#8a66b4'] },
      cup: { long: 0.0047, tones: ['#66745a', '#94a287'], hair: '#c6cfc0', late: ['#6b6040', '#94885c'], nut: ['#a9b85e', '#c3cf86'], brown: ['#5a4632', '#7a6246'] },
    },
  };
  let T = KINDS['mertensia paniculata'];           // the kind being built
  const _C = {};
  const C = (hex) => _C[hex] || (_C[hex] = handRgb(hex));
  const three = (cols, x) => (x < 0.5 ? handMix(C(cols[0]), C(cols[1]), x * 2) : handMix(C(cols[1]), C(cols[2]), x * 2 - 1));
  const own = (rnd) => mulberry32(Math.floor(rnd() * 1e9));      // dice of its own: one part's rolls do not move the next's
  const square = (up, d) => _hdUnit(_hdSub(up, _hdMul(d, _hdDot(up, d))));
  const between = (r, x) => r[0] + (r[1] - r[0]) * x;
  const UP = [0, 1, 0], DOWN = [0, -1, 0];

  // ── the leaf ────────────────────────────────────────────────────────────────
  // How wide a blade is along its length: a stem's, and a ground leaf's.
  const LANCE = [[0, 0.1], [0.06, 0.36], [0.16, 0.72], [0.3, 0.97], [0.42, 1], [0.56, 0.88], [0.7, 0.64], [0.83, 0.38], [0.93, 0.17], [1, 0.012]];
  const HEART = [[0, 0.62], [0.06, 0.86], [0.17, 1], [0.32, 1], [0.48, 0.92], [0.63, 0.76], [0.77, 0.54], [0.89, 0.29], [0.96, 0.13], [1, 0.012]];

  // The line down a blade's middle, bending from `rise` to `hang` as it goes:
  // for each row [how far along, how wide] calls draw(row, centre, along, face).
  function spine(at, dir, up, o, rows, draw) {
    let c = at, x0 = 0;
    rows.forEach(([x, w], i) => {
      const a = o.rise - (o.rise + o.hang) * Math.pow((x + x0) / 2, 1.15), l = o.long * (x - x0);
      c = _hdAdd(c, _hdAdd(_hdMul(dir, Math.cos(a) * l), _hdMul(up, Math.sin(a) * l))); x0 = x;
      draw(i, x, 0.5 * o.long * o.wide * w, c, _hdAdd(_hdMul(dir, Math.cos(a)), _hdMul(up, Math.sin(a))), _hdSub(_hdMul(up, Math.cos(a)), _hdMul(dir, Math.sin(a))));
    });
  }
  const web = (part, base, i, n) => { if (i) for (let j = 0; j < n - 1; j++) { const e = base + i * n + j, d = e - n; part.idx.push(d, e, d + 1, d + 1, e, e + 1); } };

  // From `at` along `dir`, its face to `up`. 01c-leaves.js draws a vein where a
  // vertex says it is: these say veins that leave low and curve on with the edge.
  // o: {long, wide, shape, rise and hang (radians up at its foot, down at its
  // tip), shade, tone (a colour of its own, as a function of how far along and
  // out: a leaf that has turned), lie (it keeps above the ground)}.
  function blade(B, at, dir, up, o, q) {
    const part = o.tone ? B.pig : B.leaf, base = part.pos.length / 3, side = _hdUnit(_hdCross(up, dir)), whole = B.whole(), rows = whole ? o.shape : o.shape.filter((e, i) => i === 0 || i === 3 || i === 6 || i === 9), us = whole ? [-1, -0.5, 0, 0.5, 1] : [-1, 0, 1];
    const fold = 0.1 + 0.2 * q(), wave = 0.05 + 0.08 * q(), ph = 6.283 * q(), y = 0.08 * (q() - 0.5);
    spine(at, dir, _hdCross(dir, side), o, rows, (i, x, h, c, f, nrm) => {
      for (const u of us) {
        const b = Math.abs(u), v = o.shade * (0.93 + 0.08 * x + 0.04 * b), p = _hdAdd(c, _hdAdd(_hdMul(side, u * h), _hdMul(nrm, h * (fold * b - 0.16 * b * b + (b > 0.7 ? wave * Math.sin(ph + x * 8 + u) : 0)))));
        if (o.lie) p[1] = Math.max(0.003, p[1]);
        _hdVert(part, p, o.tone ? handLit(_hdMul(o.tone(x, b), v), 0.5) : [v * (0.98 + y), v, v * (0.96 - y)], u, x - 0.5 * Math.pow(b, 1.6) + 0.38 * b);
      }
      web(part, base, i, us.length);
    });
  }

  // A ground leaf: a heart's foot (`o.heart`: how far back its lobes reach), and
  // columns that follow four veins a side, [how far out each comes to lie, where
  // on the midrib it leaves]: the blade puffed between them, a dark line in each.
  const VEINS = [[0.24, 0.3], [0.46, 0.15], [0.68, 0.03], [0.87, -0.07]];
  function heart(B, at, dir, up, o, q) {
    if (!B.whole()) { blade(B, at, dir, up, o, q); return; }
    const part = o.tone ? B.pig : B.leaf, base = part.pos.length / 3, side = _hdUnit(_hdCross(up, dir)), fold = 0.06 + 0.14 * q(), wave = 0.04 + 0.06 * q(), ph = 6.283 * q(), n = 19, lines = VEINS.concat([0]).map(() => [[], []]);
    const paint = (v, x, b) => (o.tone ? handLit(_hdMul(o.tone(x, b), v), 0.5) : [v * 0.95, v, v * 1.02]);
    spine(at, dir, _hdCross(dir, side), o, o.shape, (i, x, h, c, f, nrm) => {
      const cols = [[0, -0.02, 0.92]]; let was = 0;
      for (const [full, from] of VEINS) { const u = full * Math.pow(Math.max(0, Math.min(1, (x - from) / 0.42)), 0.62); cols.push([(was + u) / 2, 0.26 * (u - was), 1.05], [u, -0.035 * Math.min(1, u / 0.15), 0.86]); was = u; }
      cols.push([1, 0, 1]);
      for (let j = 0; j < n; j++) {
        const k = Math.abs(j - 9), s = j < 9 ? -1 : 1, [b, up2, m] = cols[k], back = o.heart * o.long * Math.sin(2.3 * b) * Math.max(0, 1 - x / 0.34);
        const p = _hdAdd(c, _hdAdd(_hdMul(side, s * b * h), _hdAdd(_hdMul(f, -back), _hdMul(nrm, h * (up2 + fold * b - 0.2 * b * b + (b > 0.6 ? wave * Math.sin(ph + x * 8 + s) : 0))))));
        p[1] = Math.max(0.003, p[1]);
        _hdVert(part, p, paint(m * o.shade * (0.95 + 0.07 * x), x, b), 9, 0);
        if (k % 2 === 0 && x < 0.95 && (k === 0 || b > 0.04)) lines[k / 2][s > 0 ? 1 : 0].push([p, nrm, x, b, k ? 0.0007 : 0.001]);
      }
      web(part, base, i, n);
    });
    for (const pair of lines) for (const l of pair) l.forEach(([p, nrm, x, b, w], i) => {
      const e = part.pos.length / 3, c = paint(0.52 * o.shade, x, b);
      for (const j of [-1, 1]) _hdVert(part, _hdAdd(p, _hdAdd(_hdMul(side, j * w * (1.15 - x)), _hdMul(nrm, 0.0003))), c, 9, 0);
      if (i) part.idx.push(e - 2, e, e - 1, e - 1, e, e + 1);
    });
  }
  const turned = (t) => (t ? (x, b) => three(T.leaf.turned, Math.min(1, t * (0.65 + 0.35 * b) + 0.15 * t * x)) : null);

  // ── the flower ──────────────────────────────────────────────────────────────
  // The hairy cup at `o`: five narrow sepals along `ax`. `spread`: how far they
  // stand off; `late`: brown.
  function cup(B, o, ax, spread, late, q) {
    const K = T.cup, P = B.pig, u = _hdPerp(ax), v = _hdCross(ax, u), spin = 6.283 * q(), tones = late ? K.late : K.tones, a0 = handLit(C(tones[0]), 0.25), a1 = handLit(C(tones[1]), 0.35), hair = handLit(late ? handMix(C(K.hair), C(tones[1]), 0.6) : C(K.hair), 0.5);
    handLathe(P, o, ax, [[-0.0007, 0.0004], [0.0001, 0.0015], [0.0014, 0.0021]], 5, (k) => (k < 0.7 ? a0 : a1));
    for (let k = 0; k < 5; k++) {
      const a = spin + k * 1.25664, r = _hdAdd(_hdMul(u, Math.cos(a)), _hdMul(v, Math.sin(a))), s = _hdCross(ax, r), d = _hdUnit(_hdAdd(ax, _hdMul(r, spread + 0.14 * (q() - 0.5)))), p = _hdAdd(o, _hdAdd(_hdMul(r, 0.0019), _hdMul(ax, 0.0004))), l = K.long * (0.85 + 0.3 * q());
      handKite(P, p, d, s, l, 0.0019, 0.3, a0, a1);
      for (const j of [1, -1]) handSliver(P, _hdAdd(p, _hdMul(d, l * (0.2 + 0.6 * q()))), _hdUnit(_hdAdd(_hdMul(s, j), _hdAdd(_hdMul(d, 0.5), _hdMul(r, 0.5 * q())))), r, 0.0015, 0.0003, 0, hair, hair);
    }
  }

  // A bell from `o` opening along `ax`: ten columns down its tube and its cup,
  // and a rim of twenty, five shallow round lobes with a fold between two.
  function bell(B, o, ax, size, young, q) {
    const F = T.bell, P = B.pig, L = F.long * size, u = _hdPerp(ax), v = _hdCross(ax, u), spin = 6.283 * q(), lit = 0.94 + 0.12 * q(), base = P.pos.length / 3, n = F.rings.length, way = (a) => _hdAdd(_hdMul(u, Math.cos(a)), _hdMul(v, Math.sin(a)));
    const body = handMix(C(F.out), C(F.young), young), edge = handMix(C(F.edge), C(F.young), 0.7 * young), inn = handMix(C(F.in), C(F.young), 0.4 * young), foot = handMix(C(F.foot), C(F.young), 0.4 * young);
    F.rings.forEach(([h, r], i) => { for (let j = 0; j < 10; j++) {
      const c = i ? handMix(body, edge, 0.08 * i + (j % 2 ? 0 : 0.14)) : foot;
      _hdVert(P, _hdAdd(o, _hdAdd(_hdMul(ax, h * L), _hdMul(way(spin + j * 0.62832), r * size * (j % 2 && i > 1 ? 0.95 : 1)))), handLit(_hdMul(c, lit), 0.6), 9, 0, _hdMul(inn, lit * (0.7 + 0.08 * i)));
    } });
    for (let i = 0; i < n - 1; i++) for (let j = 0; j < 10; j++) { const a = base + i * 10 + j, b = base + i * 10 + (j + 1) % 10; P.idx.push(a, b, a + 10, b, b + 10, a + 10); }
    const last = base + (n - 1) * 10, rim = P.pos.length / 3;
    for (let j = 0; j < 20; j++) {
      // A lobe's middle, its two shoulders, and the notch to the next.
      const m = j % 4, h = [1, 0.7, 0, 0.7][m], r = m === 2 ? F.rim[1] : F.rim[0] * (m ? 0.95 : 1), at = spin + j * 0.314159 + [0, 0.1, 0, -0.1][m];
      _hdVert(P, _hdAdd(o, _hdAdd(_hdMul(ax, L * 0.9 + F.lobe * size * h), _hdMul(way(at), r * size * (0.96 + 0.08 * q())))), handLit(_hdMul(m === 2 ? body : edge, lit), 0.65), 9, 0, _hdMul(handMix(inn, edge, m === 2 ? 0.1 : 0.35), lit));
    }
    for (let j = 0; j < 10; j++) { const a = last + j, b = last + (j + 1) % 10, c = rim + 2 * j, d = c + 1, e = rim + (2 * j + 2) % 20; P.idx.push(a, d, c, a, b, d, b, e, d); }
    // At its throat a ring of five pale scales about tan anthers, and the style.
    handStar(P, _hdAdd(o, _hdMul(ax, L * 0.52)), ax, spin, 5, [0.0021 * size, 0.0007], [0.0013 * size, 0.0003], handLit(C(F.anther), 0.4), handLit(C(F.scale), 0.5));
    handSliver(P, _hdAdd(o, _hdMul(ax, L * 0.45)), _hdUnit(_hdAdd(ax, _hdMul(u, 0.06))), u, L * 0.6, 0.0007, 1, handLit(C(F.style), 0.5), handLit(C(F.style), 0.5));
  }

  // One flower at the end of its stalk: 'bell', 'bud', or 'cup' (its bell has
  // dropped: four nutlets and the style; `late` brown).
  function flower(B, o, ax, what, q, late) {
    const K = T.cup, P = B.pig;
    if (what === 'bell') { cup(B, o, ax, 0.5, 0, q); bell(B, o, ax, 0.9 + 0.2 * q(), q() < 0.3 ? 0.55 * q() : 0.06, q); return; }
    if (what === 'bud') {
      const b = T.bud, s = 0.6 + 0.5 * q(), f = b.fat * s, l = b.long * s, x = q(); cup(B, o, ax, 0.3, 0, q);
      handLathe(P, o, ax, [[0, f * 0.5], [l * 0.3, f * 0.75], [l * 0.62, f], [l * 0.86, f * 0.72], [l, 0]], 7, (k) => handLit(three(T.bud.tones, Math.min(1, 0.25 * k + 0.85 * x)), 0.45));
      return;
    }
    cup(B, o, ax, late ? 0.75 : 0.5, late, q);
    const u = _hdPerp(ax), v = _hdCross(ax, u), spin = 6.283 * q(), nut = late ? K.brown : K.nut;
    for (let k = 0; k < 4; k++) {
      if (late && q() < 0.45) continue;                          // a nutlet that has dropped
      const a = spin + k * 1.5708, r = _hdAdd(_hdMul(u, Math.cos(a)), _hdMul(v, Math.sin(a)));
      handPod(P, _hdAdd(o, _hdMul(r, 0.0009)), _hdUnit(_hdAdd(ax, _hdMul(r, 0.12))), 0.0027, 0.00105, 0.5, handLit(C(nut[0]), 0.3), handLit(C(nut[1]), 0.35), handLit(C(nut[1]), 0.35));
    }
    handSliver(P, o, _hdUnit(_hdAdd(ax, _hdMul(u, 0.12))), u, 0.011, 0.0005, 0, handLit(C(late ? K.late[1] : T.bell.style), 0.5), handLit(C(late ? K.late[1] : T.bell.style), 0.5));
  }

  // ── a bunch ─────────────────────────────────────────────────────────────────
  // At the end of an arched stalk, `at` going on along `dir`: a short axis and
  // its flowers hanging from it, oldest first. S: {gone, open, shut: the shares
  // of them that are cups, bells and buds; late: the cups brown}.
  function bunch(B, at, dir, many, long, S, tones, q) {
    const K = T.bunch, whole = B.whole(), ink = (x) => handLit(three(tones, 0.4 + 0.5 * x), 0.2);
    if (!whole) {
      const c = S.open ? C(T.bell.out) : S.shut ? C(T.bud.tones[1]) : C(T.cup.tones[1]), w = long * (S.open ? 1 : 0.6);
      handSliver(B.pig, at, DOWN, _hdPerp(DOWN), long * 1.1, w, 1, handLit(C(T.cup.tones[1]), 0.4), handLit(c, 0.6)); handSliver(B.pig, at, DOWN, [0, 0, 1], long * 1.1, w, 1, handLit(C(T.cup.tones[1]), 0.4), handLit(c, 0.6)); return;
    }
    const axis = handPath(at, dir, _hdUnit(_hdAdd(dir, _hdMul(DOWN, 1.6))), long, 4, 1), total = S.gone + S.open + S.shut, n = Math.max(2, Math.round(many * (0.82 + 0.36 * q()))), spin = 6.283 * q();
    handTube(B.pig, axis, (k) => 0.0011 - 0.0004 * k, 5, ink(0.6));
    for (let i = 0; i < n; i++) {
      const x = (i + 0.5) / n, w = x * total, what = w < S.gone ? 'cup' : w < S.gone + S.open ? 'bell' : 'bud', p = handAlong(axis, 0.05 + 0.93 * x), f = handRing(p.dir, spin + i * 2.39996, 1.0 + 0.3 * q());
      const l = between(K.stalk, q()) * (what === 'bud' ? 0.6 + 0.3 * (1 - x) : 1), d1 = _hdUnit(_hdAdd(DOWN, [0.45 * (q() - 0.5) + 0.18 * f.t[0], what === 'cup' ? 0.25 : 0, 0.45 * (q() - 0.5) + 0.18 * f.t[2]])), line = handPath(p.at, _hdUnit(_hdAdd(f.t, [0, 0.1, 0])), d1, l, 4, 0.75), e = handAlong(line, 1);
      handTube(B.pig, line, (k) => 0.00042 + 0.0002 * k, 3, ink(0.8));
      flower(B, e.at, _hdUnit(_hdAdd(e.dir, d1)), what, q, S.late);
    }
  }

  // Short white hairs standing off a line, single ones, half the stem's colour.
  function hairs(B, pts, rad, n, tones, q) {
    if (!B.whole()) return;
    const c = handLit(handMix(three(tones, 0.8), [1, 1, 1], 0.3), 0.6);
    for (let i = 0; i < n; i++) { const p = handAlong(pts, (i + q()) / n), f = handRing(p.dir, i * 2.39996 + q(), 1.35); handSliver(B.pig, _hdAdd(p.at, _hdMul(f.t, rad * 0.9)), f.t, p.dir, T.stem.hair * (0.7 + 0.6 * q()), 0.00022, 0, c, c); }
  }

  // ── the plant ───────────────────────────────────────────────────────────────
  // By stage: how tall (of what it will be); of a bunch's flowers the shares gone
  // by, open and in bud; how many leaves have turned, and dropped; whether the
  // cups are brown.
  const STAGES = {
    leaf:   { tall: 0.3, ground: 1 },
    budded: { tall: 0.78, ground: 1, gone: 0, open: 0, shut: 1, few: 0.7 },
    bud:    { tall: 0.92, ground: 1, gone: 0, open: 0.25, shut: 0.75 },
    flower: { tall: 1, ground: 1, gone: 0.14, open: 0.54, shut: 0.32 },
    late:   { tall: 1, ground: 1, gone: 0.6, open: 0.32, shut: 0.08 },
    seed:   { tall: 1, ground: 0.9, gone: 1, open: 0, shut: 0, turned: 0.3 },
    over:   { tall: 0.96, ground: 0.7, gone: 1, open: 0, shut: 0, late: 1, few: 0.8, turned: 1, fallen: 0.35, sink: 0.35 },
    dry:    { tall: 0.8, dry: 1 },
  };

  function build(B, o) {
    const G = T.grow, E = T.leaf, rnd = o.rnd, H = o.H, W = o.W, v = o.v ? 1 : 0, whole = B.whole(), S = STAGES[o.stage] || STAGES.leaf, unit = Math.min(1, H / 0.8), spin = 6.283 * rnd(), tones = S.dry ? T.stem.dead : S.turned ? T.stem.late : T.stem.live, n = G.stems[v], broad = Math.min(1, W / (0.75 * H));
    if (S.dry) { dead(B, o, spin); return; }
    for (let i = 0; i < n; i++) {
      const q = own(rnd), az = spin + i * 2.39996 + 0.4 * (q() - 0.5), out = Math.sqrt((i + 0.4) / n), lean = broad * (between(G.lean, out) + 0.08 * (q() - 0.5)) + (S.sink || 0) * q() * out, tall = H * S.tall * (1 - 0.2 * q() * (i ? 1 : 0)) * 0.955, tone = 0.92 + 0.16 * q(), foot = [Math.cos(az) * G.foot * out, 0, Math.sin(az) * G.foot * out];
      const pts = handPath(foot, handDir(az, 1.5708 - lean * 0.7), handDir(az, 1.5708 - lean * 1.15), tall, B.n(10, 3), 1), top = handAlong(pts, 1), ink = (k) => handLit(_hdMul(three(tones, 0.1 + 0.85 * k), tone), 0.2);
      handTube(B.pig, pts, (k) => unit * between(G.thick, k), B.n(7, 3), ink);
      if (S.open || S.shut) hairs(B, pts.slice(-4), unit * 0.0015, 46, tones, q);
      const nodes = S.tall < 0.5 ? 5 : G.nodes, turn = 6.283 * q(), arms = Math.round(G.stems.length ? T.branch.many[i % 2] : 0);
      for (let j = 0; j < nodes; j++) {
        const x = j / (nodes - 1), k = 0.09 + 0.885 * Math.pow(x, 0.94), p = handAlong(pts, k), f = handRing(p.dir, turn + j * 2.39996, 0.72 + 0.35 * (1 - x) + 0.2 * q()), t = S.turned && q() < S.turned ? (S.fallen ? 0.45 + 0.55 * q() : 0.1 + 0.4 * q()) : 0, r = q();
        const long = unit * between(E.long, Math.pow(x, 1.6)) * (0.88 + 0.24 * q()) * (j ? 1 : 0.8), st = unit * between(E.stalk, Math.min(1, x * 2.2)), gone = S.fallen && q() < S.fallen;
        if (!gone && (whole || r < 0.75)) {
          const e = _hdAdd(p.at, _hdMul(f.t, st)); if (whole && st > 0.004) handTube(B.pig, [p.at, e], 0.0011 * unit, 4, ink(0.9));
          blade(B, e, f.t, f.n, { long: long, wide: between(E.wide, x) * (0.92 + 0.16 * q()), shape: LANCE, rise: 0.1 + 0.25 * q(), hang: (1.0 + 0.6 * q()) * (1 - 0.4 * x) + (t ? 0.25 : 0), shade: 0.9 + 0.2 * r, tone: turned(t) }, q);
        }
        // A thin branch from the joint, nodding at its end over two small leaves.
        if (j < nodes - 1 && j >= nodes - 1 - arms && S.gone != null) {
          const az2 = turn + j * 2.39996, b = handRing(p.dir, az2 + 0.35, 0.62), l = unit * between(T.branch.long, q()) * (S.few || 1), arm = handPath(p.at, b.t, _hdUnit(_hdAdd(b.t, [0, -0.35, 0])), l, B.n(6, 2), 1.8), e = handAlong(arm, 1);
          handTube(B.pig, arm, (m) => unit * (0.0011 - 0.0003 * m), B.n(5, 3), ink(0.95)); hairs(B, arm, 0.0009, 14, tones, q);
          if (whole) for (const s of [1, -1]) { const g = handRing(e.dir, az2 + s * 1.2, 0.8); if (!S.fallen) blade(B, e.at, _hdUnit(_hdAdd(g.t, [0, 0.5, 0])), square(UP, _hdUnit(_hdAdd(g.t, [0, 0.5, 0]))), { long: unit * (0.026 + 0.016 * q()), wide: 0.27, shape: LANCE, rise: 0.2, hang: 0.6, shade: 1, tone: turned(t) }, q); }
          bunch(B, e.at, _hdUnit(_hdAdd(e.dir, [0, -0.2, 0])), T.bunch.many[1] * (S.few || 1), T.bunch.axis[1], S, tones, q);
        }
      }
      if (S.gone == null) continue;
      // Its top, arched over.
      const da = turn + 1.3 + q(), over = _hdUnit(_hdAdd([Math.cos(da), 0, Math.sin(da)], _hdMul([Math.cos(az), 0, Math.sin(az)], 0.8))), arch = handPath(top.at, top.dir, _hdUnit(_hdAdd(over, [0, -0.55, 0])), unit * 0.05, B.n(6, 2), 1), e = handAlong(arch, 1);
      handTube(B.pig, arch, unit * 0.0013, B.n(6, 3), ink(1)); hairs(B, arch, 0.0012, 16, tones, q);
      if (whole && !S.fallen) for (const j of [1, -1]) { const g = handAlong(arch, j > 0 ? 0.62 : 0.4), d = _hdUnit(_hdAdd(_hdTurn(over, UP, j * (0.35 + 0.4 * q())), [0, 0.75 + 0.4 * q(), 0])); blade(B, g.at, d, square(UP, d), { long: unit * (0.036 + 0.018 * q()), wide: 0.25, shape: LANCE, rise: 0.1, hang: 0.7, shade: 1, tone: null }, q); }
      bunch(B, e.at, e.dir, T.bunch.many[0] * (S.few || 1), T.bunch.axis[0], S, tones, q);
    }
    // The leaves at the ground, on their long stalks.
    const K = T.heart, m = Math.round(G.ground[v] * S.ground);
    for (let i = 0; i < m; i++) {
      const q = own(rnd), az = spin + 0.7 + i * 2.39996, r = q(), small = Math.min(unit, W / 0.6), el = 0.95 - 0.5 * q(), st = small * between(K.stalk, r), t = S.turned && q() < S.turned ? 0.3 + 0.6 * q() : 0, foot = [Math.cos(az) * 0.03, 0.002, Math.sin(az) * 0.03];
      const line = handPath(foot, handDir(az, el + 0.25), handDir(az, el - 0.55), st, B.n(5, 2), 1), e = handAlong(line, 1), d = _hdUnit(_hdAdd(e.dir, [0, -0.15, 0]));
      handTube(B.pig, line, 0.0016 * small, B.n(5, 3), handLit(three(tones, 0.75), 0.25));
      heart(B, e.at, d, square(UP, d), { long: small * between(K.long, q()), wide: K.wide * (0.9 + 0.2 * q()), shape: HEART, heart: 0.15, rise: 0.05 + 0.15 * q(), hang: 0.35 + 0.4 * q(), shade: 0.86 + 0.2 * r, tone: turned(t), lie: true }, q);
    }
  }

  // The winter's: its stems broken over and lying about the crown, a few brown
  // leaves flat among them.
  function dead(B, o, spin) {
    const G = T.grow, rnd = o.rnd, H = o.H, W = o.W, whole = B.whole(), tones = T.stem.dead, brown = (x, b) => handMix(C(T.leaf.dead[0]), C(T.leaf.dead[1]), 0.6 * b + 0.3 * x);
    for (let i = 0; i < 7; i++) {
      const q = own(rnd), stands = i < 2, az = spin + (i < 5 ? 0.9 * (i % 3) + 0.7 * q() : 3.4 + 0.8 * q()), up = stands ? 1.0 + 0.3 * q() : 0.1 + 0.3 * q(), long = Math.min(H * (0.32 + 0.4 * q()), stands ? 9 : W * 0.62), r = 0.012 + 0.035 * q(), a = 6.283 * q(), pts = handPath([Math.cos(a) * r, 0.003, Math.sin(a) * r], handDir(az, up + 0.4), handDir(az + 1.6 * (q() - 0.5), stands ? up - 0.4 - 0.8 * q() : -0.3), long, B.n(8, 3), stands ? 2.4 : 0.6);
      for (const p of pts) p[1] = Math.max(0.004, p[1]);
      handTube(B.pig, pts, (k) => 0.0021 - 0.0011 * k, B.n(5, 3), (k) => handLit(_hdMul(three(tones, k), 0.85 + 0.25 * q()), 0.1));
      if (whole) for (let j = 0; j < 3; j++) { const p = handAlong(pts, 0.35 + 0.22 * j), a = 6.283 * q(), d = _hdUnit([Math.cos(a), -0.5, Math.sin(a)]); blade(B, p.at, d, square(UP, d), { long: 0.045 + 0.03 * q(), wide: 0.26, shape: LANCE, rise: 0, hang: 1.1 + q(), shade: 0.8 + 0.3 * q(), tone: brown, lie: true }, q); }
    }
    if (whole) for (let i = 0; i < 6; i++) { const q = own(rnd), az = spin + 1 + i * 2.39996, d = handDir(az, -0.05), r = 0.03 + 0.07 * q(); blade(B, [Math.cos(az) * r, 0.008, Math.sin(az) * r], d, UP, { long: 0.07 + 0.03 * q(), wide: 0.5, shape: HEART, rise: 0.1, hang: 0.2 + 0.4 * q(), shade: 0.7 + 0.3 * q(), tone: brown, lie: true }, q); }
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

  if (typeof module !== 'undefined') module.exports = { stage, STAGES, KINDS, blade, heart, bell, flower, bunch, LANCE, HEART, name: 'lungwort' };
})();

// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The buttercups, made by hand (V4.85, F369) ──────────────────────────────
//
// Two of one family (KINDS): five yellow petals round a ring of threads, and in
// the middle a bunch of separate small parts that swell when the petals fall, on
// the marigold into a star of pods, on the buttercup into a globe of beads. Built
// on 15j-byhand.js's pen; neither is reviewed by the owner. What each photograph
// (iNaturalist, by id) gave:
//
// ***Caltha palustris***, the marsh marigold:
//
//   324010734  **the plant** in flower: a mound of round leaves wider than tall, no
//              stalk to be seen through it, sixty to seventy flowers in view in
//              bunches of three to six, over it and round its foot; a leaf 1.6 to 1.8
//              times a flower's width, hollowed toward its stalk.
//   133031435, 509005654  small plants, five leaves and ten flowers; many in a wet wood.
//   5897227    **the flower**: 38 mm across; five petals 17 by 12.5 mm, widest at two
//              thirds, round at the end and one in three nicked there, risen into a
//              shallow bowl, a little orange at the foot with fine darker lines from
//              it; forty to fifty threads in a ring 13 mm across, an oblong golden
//              anther on each; six to nine green-gold parts pressed together inside.
//   107525143, 299351226  **the leaf** in summer: 17 to 18 cm; from the stalk's end 1 to
//              its tip, 0.8 to its sides, 0.7 to its ears, the notch shut or 50 degrees
//              open; some seventy small even teeth; nine main veins from the stalk's
//              end, each forked, the blade raised between them; dark and shining.
//   215830176  **in fruit**: stars of eight to eleven pods laid open, each 13 to 18 mm
//              by 4, curved, flat-sided, ribbed, yellow-green, a beak at its end.
//   322673080  late: large leaves alone, yellow, brown and torn at the edge.
//
// ***Ranunculus rhomboideus***, the prairie buttercup:
//
//   667428287  **the plant** from above, a hand beside it: eight to ten stems leaning out
//              all round, each forked into bare stalks 5 to 8 cm long, six flowers and
//              more than ten globes on them at once; the stems' leaves cut to the foot
//              into three to five narrow fingers.
//   667428219, 125642498  **the flower**: 17 to 20 mm across; five petals 8 to 9 mm long,
//              widest at two thirds, narrow at the foot, clear to pale yellow, touching
//              in an early flower and well apart in a later one; a ring of thirty-odd
//              anthers 8 to 9 mm across round a green dome of 4 to 5; a downy stem.
//   280216882, 405935422, 377388266  **the leaf** at the ground: 28 to 34 mm, an egg to a
//              diamond nearly as wide as long, straight-sided at its foot, nine blunt
//              teeth on the outer half only, five or six veins from its foot; grey-green
//              to blue-green, with short hairs, on a hairy stalk.
//   386158430  **in fruit**: globes 8 to 9 mm on bare stalks, thirty round beads or so in
//              sight on each; the last flower's petals bent back.
//
// **Through the year**, from the months recorded for their flowers, for none are
// recorded for their fruit: small leaves and buds, then flowers; in the last month
// of those a third to half the heads have gone over; a month of stars or globes; then
// leaves alone, the marigold's half as large again; a few flat brown ones in winter.
//
// Estimates, stated (P9): the marigold's ten stems (the catalogue's number) of five to
// seven heads and its fifty-four leaves; that its summer leaf is 13 cm, not 18, on a
// plant drawn 0.45 m wide; the buttercup's eight stems (the catalogue's) and ten
// ground leaves; how long pods and globes last, what is left of either in autumn and in
// winter, which no photograph shows. The catalogue records both flowers as a daisy's.
//
// The triangles: the marigold's 56,500 in flower are half in its flowers and over a third
// in its leaves; in pod it is 51,000, and between, with both, 61,000. The buttercup's
// 38,000 are three quarters in eighteen flowers, most of that in the beads of their domes.

(function () {
  const UP = [0, 1, 0];
  // Lengths are metres on a plant of the height recorded (0.3 m and 0.25 m); of a pair
  // of them for a leaf (`rad`, `len`) the second is a share of the width, and the
  // smaller is drawn. Counts are for the plant, its other variant and its light one.
  // `leaf`: how many; the marigold's from its stalk's end to its tip (`rad`), how far
  //   `out` the outermost stand (of the width), how `high` the mound is (of the height),
  //   its teeth and their depth, half its notch's angle, how hollow the least and the
  //   most are; the buttercup's length, width (of it), teeth a side, its stalk.
  // `stems`: how many, how thick at foot and top, how many heads (least, most), how
  //   long a head's stalk is (`arm`); the leaf where it forks, against the others (`own`).
  // `flower`: how often it has a sixth petal; a petal's length, width, where it starts,
  //   its lean off the flower's axis (radians), its bend, hollow, corners across, its width
  //   row by row (`full`), how often it is nicked; the threads: how many, how far the
  //   innermost and outermost lean, their length, the anther (length, half its thickness).
  // `head`: a ripe globe's radius, its beads, half a bead's width.
  const KINDS = {
    'caltha palustris': {
      green: '#4b7a2c', dead: '#6f5638', marsh: true,
      leaf: { n: [54, 50, 22], rad: [0.042, 0.14], out: 0.41, high: 0.85, teeth: 26, bite: 0.012, notch: 0.36, cup: [0.05, 0.34], thick: 0.0017 },
      stems: { n: [10, 9, 5], out: 0.38, thick: [0.0022, 0.0015], heads: [5, 7], arm: [0.032, 0.062], own: 0.7 },
      flower: { six: 0.25, len: 0.0185, wide: 0.0136, foot: 0.0012, lean: 0.98, bend: [0.42, -0.3], cup: 0.42, cols: 4, full: [0.34, 0.55, 0.76, 0.91, 0.99, 1, 0.86, 0.5], nick: 0.2,
                threads: 32, stand: [0.3, 1.05], thread: 0.0045, dot: [0.0024, 0.00072], ring: 0.0016 },
      col: { petal: '#ffd400', foot: '#fbb400', under: '#ecca1e', thread: '#ffc426', dot: '#ffb000', bed: '#dfa31c', heart: '#b3b53a', tip: '#dccb4c', bud: '#c3c53e', bud1: '#8fa63a',
             stem0: '#87974e', stem1: '#7da343', pod0: '#a9b85a', pod1: '#ccd079', seam: '#8f9c45', edge: '#c9a53a', dry: '#8d6a43' } },
    'ranunculus rhomboideus': {
      green: '#5b7a49', dead: '#8a6f4a', skin: 'pubescent',
      leaf: { n: [10, 9, 5], len: [0.036, 0.15], wide: 0.82, teeth: 4, stalk: [0.035, 0.07], thick: 0.0008 },
      stems: { n: [8, 7, 4], thick: [0.0011, 0.0007], heads: [2, 3], arm: [0.042, 0.075] },
      flower: { len: 0.0088, wide: 0.0066, foot: 0.0013, lean: 1.34, bend: [0.24, -0.24], cup: 0.3, cols: 4, full: [0.22, 0.31, 0.46, 0.65, 0.84, 0.97, 1, 0.87, 0.52], nick: 0,
                threads: 34, stand: [0.7, 1.3], thread: 0.0022, dot: [0.0014, 0.00042], ring: 0.0021 },
      head: { rad: 0.0042, n: 50, bead: 0.00102 },
      col: { petal: '#f7df2b', foot: '#ecd23a', under: '#dccf52', thread: '#e8d850', dot: '#eec51f', heart: '#b2c43e', tip: '#dbe06c', bud: '#b7bd66', bud1: '#8b9f5a',
             stem0: '#8a7a5c', stem1: '#7f9a56', hair: '#dfe4cf', bead: '#97c02f', bead1: '#c3dc58', core: '#86ac30', sepal: '#c3c27a', dry: '#9a7d55' } },
  };
  let T = KINDS['caltha palustris'];     // the kind being built
  function colours() {
    if (!T.C) { T.C = {}; for (const k in T.col) T.C[k] = handRgb(T.col[k]); }
    return T.C;
  }
  const lerp = (a, b, t) => a + (b - a) * t;
  // A line from `a` to `b` that leaves `a` along `d`.
  function bow(a, d, b, n) {
    const far = _hdLen(_hdSub(b, a)), c = _hdAdd(a, _hdMul(d, far * 0.55)), pts = [];
    for (let i = 0; i <= n; i++) { const t = i / n; pts.push(_hdLerp(_hdLerp(a, c, t), _hdLerp(c, b, t), t)); }
    return pts;
  }

  // ── the flower ──
  // One facing `ax`, `g` of full size: five petals (`six`: now and then one more),
  // some nicked at the end, a ring of threads, each a sliver with a bar of an anther,
  // and what is in its middle. `shut` 0 to 1: how far it still is.
  function blossom(B, o, ax, g, shut, rnd) {
    const F = T.flower, C = colours(), part = B.pig, spin = rnd() * 6.283, tone = 0.96 + 0.1 * rnd(), n = F.six && rnd() < F.six ? 6 : 5, R = F.full.length - 1, m = F.cols;
    if (!B.whole()) { handStar(part, o, ax, spin, 5, [F.len * g * Math.sin(F.lean), F.len * g * Math.cos(F.lean)], null, handLit(C.dot, 0.4), handLit(C.petal, 0.5)); return; }
    for (let k = 0; k < n; k++) {
      const f = handRing(ax, spin + (k + 0.14 * (rnd() - 0.5)) * 6.2832 / n, F.lean * (1 - 0.7 * shut) + 0.22 * (rnd() - 0.5)), v = tone * (0.95 + 0.1 * rnd()), len = F.len * g * (0.92 + 0.14 * rnd()), tip = 0.5 * (rnd() - 0.5);
      handSheet(part, _hdAdd(o, _hdMul(f.r, F.foot * g)), f.t, f.n, {
        len: len, wid: F.wide * g * (0.92 + 0.16 * rnd()) * (n === 6 ? 0.88 : 1), rows: R, cols: m, profile: (x) => F.full[Math.round(R * x)], bend: (x) => F.bend[0] * x + (F.bend[1] + tip) * x * x + 0.5 * shut * x, cup: F.cup,
        // Deeper at the foot, with fine lines running out from it.
        col: (x, u) => handLit(_hdMul(handMix(C.foot, C.petal, 0.25 + 2.4 * x), v * (Math.round(u * m / 2 + 8) % 2 ? 0.965 : 1.02)), 0.6),
        back: (x) => _hdMul(handMix(C.under, C.petal, 1.2 * x), v) });
      // Its end is round, or nicked in the middle.
      const last = part.pos.length - 3 * (m + 1), nick = rnd() < F.nick;
      for (let c = 1; c < m; c++) for (let j = 0; j < 3; j++) part.pos[last + 3 * c + j] += f.t[j] * len * (nick && 2 * c === m ? -0.035 : 0.07 * (1 - Math.pow(2 * c / m - 1, 2)));
    }
    // (a gold cushion under the threads, or their feet are a dark hole)
    if (!T.head) handLathe(part, o, ax, [[0.0002 * g, 0.0036 * g], [0.0016 * g, 0.0026 * g], [0.0022 * g, 0]], 7, () => handLit(C.bed, 0.35));
    for (let i = 0; i < F.threads; i++) {
      const q = (i + 0.5) / F.threads, h = handRing(ax, i * 2.39996 + spin, (lerp(F.stand[0], F.stand[1], q) + 0.16 * (rnd() - 0.5)) * (1 - 0.6 * shut)), a = _hdAdd(o, _hdMul(h.r, F.ring * g * (0.6 + 0.5 * q)));
      const l = F.thread * g * (0.8 + 0.4 * rnd()), e = _hdAdd(a, _hdMul(h.t, l)), way = _hdUnit(_hdAdd(h.t, _hdMul(_hdCross(h.t, h.n), 0.7 * (rnd() - 0.5))));
      handSliver(part, a, h.t, _hdCross(h.n, h.t), l, 0.0006 * g, 1, handLit(C.thread, 0.5), handLit(C.thread, 0.5));
      const gold = handLit(_hdMul(C.dot, 0.94 + 0.16 * rnd()), 0.65);
      handPod(part, _hdSub(e, _hdMul(way, 0.35 * F.dot[0] * g)), way, 1.15 * F.dot[0] * g, 1.2 * F.dot[1] * g, 0.55, gold, gold, gold);
    }
    if (T.head) knob(B, _hdAdd(o, _hdMul(ax, 0.0008 * g)), ax, 0.0022 * g, 56, 0.0005 * g, C.heart, C.tip, rnd);
    else for (let k = 0; k < 8; k++) {
      const h = handRing(ax, spin + k * 0.9, k ? 0.2 : 0);
      handPod(part, _hdAdd(o, _hdMul(h.r, k ? 0.0013 * g : 0)), h.t, 0.0058 * g * (0.9 + 0.2 * rnd()), 0.0011 * g, 0.55, handLit(C.heart, 0.2), handLit(C.heart, 0.2), handLit(C.tip, 0.3));
    }
  }
  // A ball of beads about its stalk's end, facing `ax`: each a low round cap on it.
  function knob(B, o, ax, r, n, bead, c0, c1, rnd) {
    const part = B.pig, U = _hdPerp(ax), V = _hdCross(ax, U), m = _hdAdd(o, _hdMul(ax, 0.8 * r)), C = colours();
    if (!B.whole()) { handLathe(part, o, ax, handEgg(2 * r, r * 1.05, 3, 1, 0.5), 5, () => handLit(c0, 0.2)); return; }
    handLathe(part, _hdSub(m, _hdMul(ax, 0.9 * r)), ax, handEgg(1.8 * r, 0.9 * r, 4, 1, 0.5), 8, () => handLit(_hdMul(C.core || c0, 0.9), 0.15));
    for (let i = 0; i < n; i++) {
      const y = 1 - 1.86 * (i + 0.5) / n, s = Math.sqrt(1 - y * y), a = i * 2.39996 + 0.2 * rnd(), d = _hdAdd(_hdMul(ax, y), _hdAdd(_hdMul(U, s * Math.cos(a)), _hdMul(V, s * Math.sin(a)))), w = 0.92 + 0.16 * rnd();
      dome(part, _hdAdd(m, _hdMul(d, r * (0.88 + 0.04 * rnd()))), d, bead, rnd() * 6, handLit(_hdMul(c1, w), 0.3), handLit(_hdMul(c0, w), 0.25), handLit(_hdMul(c0, 0.72 * w), 0.15));
    }
  }
  // One bead of it: six-sided, round over the top, `c0` there and `c2` at its foot.
  function dome(part, o, d, r, turn, c0, c1, c2) {
    const U = _hdPerp(d), V = _hdCross(d, U), at = part.pos.length / 3;
    _hdVert(part, _hdAdd(o, _hdMul(d, 1.12 * r)), c0, 9, 0);
    for (const [w, h, c] of [[0.66, 0.84, c1], [1.08, 0, c2]]) for (let j = 0; j < 6; j++) { const a = turn + j * 1.0472; _hdVert(part, _hdAdd(o, _hdAdd(_hdMul(d, h * r), _hdAdd(_hdMul(U, w * r * Math.cos(a)), _hdMul(V, w * r * Math.sin(a))))), c, 9, 0); }
    for (let j = 0; j < 6; j++) { const a = at + 1 + j, b = at + 1 + (j + 1) % 6; part.idx.push(at, a, b, a, a + 6, b, b, a + 6, b + 6); }
  }
  // A bud, facing `ax`: a round one.
  function bud(B, o, ax, r, rnd) {
    const C = colours(), w = 0.92 + 0.16 * rnd();
    handLathe(B.pig, o, ax, handEgg(2.1 * r, r, B.n(5, 3), 0.95, 0.6), B.n(10, 4), (k, a) => handLit(_hdMul(handMix(C.bud1, C.bud, 0.3 + 0.5 * k + 0.25 * Math.cos(5 * a)), w), 0.3));
  }

  // ── the marigold ──
  // Its blade: round, from ear to ear about its stalk's end `at`, its tip toward
  // `dir` and its face to `up`, `L` from there to its tip; small even teeth, nine
  // veins from the stalk's end that fork on the way, the blade raised between them.
  // `worn`: its edge gone yellow and brown.
  function pad(B, at, dir, up, L, o) {
    const G = T.leaf, part = B.leaf, whole = B.whole(), rnd = o.rnd, hue = o.shade, side = _hdUnit(_hdCross(up, dir)), base = part.pos.length / 3;
    const end = 3.1416 - G.notch * (0.3 + 1.1 * rnd()), n = whole ? 2 * Math.round(G.teeth * (L < 0.036 ? 0.7 : 1)) : 9, rings = whole ? [0.33, 0.7, 1] : [1], cup = lerp(G.cup[0], G.cup[1], rnd()), fold = 0.22 * rnd(), flop = 0.12 + 0.2 * rnd(), way = rnd() * 6.283, ruff = whole ? 0.03 + 0.05 * rnd() : 0;
    const lie = (a, t, rim) => {
      const ear = Math.max(0, Math.abs(a) - 2) / (end - 2), r = t * rim * (0.75 + 0.25 * Math.pow(0.5 + 0.5 * Math.cos(a), 1.4)) * (1 - 0.42 * ear * ear), swell = 0.5 - 0.5 * Math.cos(9.67 * a);
      const h = cup * r - flop * r * r * (0.6 + 0.4 * Math.cos(a)) + fold * Math.abs(Math.sin(a)) * r + 0.02 * swell * r + ruff * t * t * Math.sin(3 * a + way);
      const p = _hdAdd(at, _hdMul(_hdAdd(_hdMul(dir, r * Math.cos(a)), _hdAdd(_hdMul(side, r * Math.sin(a)), _hdMul(up, h))), L));
      p[1] = Math.max(0.003, p[1]);
      return p;
    };
    const put = (a, t, rim, k) => {
      const swell = 0.5 - 0.5 * Math.cos(9.67 * a), v = (0.86 + 0.12 * t) * (0.93 + 0.13 * swell * t) * (1 + 0.05 * k), old = (o.worn || 0) * Math.max(0, (t - 0.6) / 0.4) * (0.6 + 0.6 * Math.sin(2 * a + way));
      _hdVert(part, lie(a, t, rim), [hue[0] * v * (1 + 1.6 * old) * (t ? 1 : 1.25), hue[1] * v * (1 + 0.35 * old) * (t ? 1 : 1.15), hue[2] * v * (1 - 0.5 * old)], 9, 0);
    };
    put(0, 0, 1, 0);
    for (const t of rings) for (let c = 0; c <= n; c++) { const tooth = c % 2 ? 1 : -1; put(-end + 2 * end * c / n, t, t === 1 && whole ? 1 + G.bite * tooth : 1, t === 1 ? tooth : 0); }
    for (let c = 0; c < n; c++) {
      part.idx.push(base, base + 1 + c, base + 2 + c);
      for (let i = 1; i < rings.length; i++) { const q = base + 1 + (i - 1) * (n + 1) + c, w = q + n + 1; part.idx.push(q, w, q + 1, q + 1, w, w + 1); }
    }
    if (!whole || L < 0.02) return;
    const ink = [hue[0] * 0.74, hue[1] * 0.78, hue[2] * 0.72], vein = (pts, w0) => {
      const was = part.pos.length / 3;
      pts.forEach((p, i) => {
        const d = _hdUnit(_hdSub(pts[Math.min(i + 1, pts.length - 1)], pts[Math.max(0, i - 1)])), b = _hdMul(_hdUnit(_hdCross(up, d)), w0 * L * (1 - 0.8 * i / (pts.length - 1))), q = _hdAdd(p, _hdMul(up, 0.0004)), last = i === pts.length - 1;
        _hdVert(part, _hdSub(q, b), ink, 9, 0); if (!last) _hdVert(part, _hdAdd(q, b), ink, 9, 0);
        if (i) part.idx.push(was + 2 * i - 2, was + 2 * i, was + 2 * i - 1);
        if (i && !last) part.idx.push(was + 2 * i - 1, was + 2 * i, was + 2 * i + 1);
      });
    };
    for (let k = -4; k <= 4; k++) {
      const a = k * 0.65;
      if (Math.abs(a) > end - 0.1) continue;
      vein([0.03, 0.33, 0.7, 0.93].map((t) => lie(a, t, 1)), 0.0095);
      if (Math.abs(k) < 4) for (const s of [-1, 1]) vein([[0, 0.33 + 0.05 * s], [0.13, 0.62], [0.2, 0.92]].map((q) => lie(a + s * q[0], q[1], 1)), 0.006);
    }
  }

  // A star of pods laid open: each flat-sided, curved, blunt at its foot, a beak at its end.
  function star(B, o, ax, g, dry, rnd) {
    const C = colours(), part = B.pig, n = B.whole() ? 7 + Math.floor(rnd() * 5) : 4, spin = rnd() * 6.283;
    for (let k = 0; k < n; k++) {
      const h = handRing(ax, spin + k * 6.2832 / n + 0.2 * (rnd() - 0.5), 1.02 + 0.3 * (rnd() - 0.5) - (k % 3 ? 0 : 0.35)), l = 0.0152 * g * (0.82 + 0.3 * rnd()), v = 0.92 + 0.16 * rnd(), side = _hdCross(h.t, h.n), c = dry ? C.dry : C.pod1, d = dry ? C.dry : C.pod0;
      if (!B.whole()) { handPod(part, o, h.t, l, 0.002 * g, 0.5, handLit(d, 0.2), handLit(c, 0.3), handLit(c, 0.3)); continue; }
      // Six corners round it, a seam along its upper edge.
      const at = part.pos.length / 3, X = [0, 0.16, 0.45, 0.76, 0.94, 1.12], W = [0.6, 0.94, 1, 0.98, 0.62, 0.06], curl = -0.5 + 0.3 * rnd();
      let p = _hdAdd(o, _hdMul(h.r, 0.0012 * g));
      X.forEach((x, i) => {
        const e = curl * x * x, t = _hdAdd(_hdMul(h.t, Math.cos(e)), _hdMul(h.n, Math.sin(e))), u = _hdSub(_hdMul(h.n, Math.cos(e)), _hdMul(h.t, Math.sin(e)));
        if (i) p = _hdAdd(p, _hdMul(t, l * (x - X[i - 1])));
        for (const [a, b, q] of [[0, 1, 2], [0.8, 0.5, 0], [0.8, -0.5, 1], [0, -1, 0], [-0.8, -0.5, 1], [-0.8, 0.5, 0]]) _hdVert(part, _hdAdd(p, _hdAdd(_hdMul(side, a * W[i] * 0.0021 * g), _hdMul(u, b * W[i] * 0.0025 * g))), handLit(_hdMul(q === 2 ? C.seam : handMix(d, c, q ? 1 : 0.55), v), 0.3), 9, 0);
        if (i) for (let j = 0; j < 6; j++) { const a = at + (i - 1) * 6 + j, b = at + (i - 1) * 6 + (j + 1) % 6; part.idx.push(a, a + 6, b, b, a + 6, b + 6); }
      });
    }
  }

  // By stage: how large its leaves are, how many of the flowers are open (`open`) and
  // how many have gone over to pods or beads (`gone`), how tall it stands; as the marigold's
  // leaves grow they are fewer (`few`), and under its pods they lie lower (`low`).
  const STAGES = {
    leaf:   { big: 0.9 },
    budded: { big: 0.85, tall: 0.72, open: 0, gone: 0 },
    flower: { big: 1, tall: 1, open: 0.84, gone: 0 },
    full:   { big: 1.14, tall: 1, open: 0.92, gone: 0.36 },
    late:   { big: 1.42, tall: 1, open: 1, gone: 1, few: 0.62, low: 0.8 },
    summer: { big: 1.55, few: 0.7 },
    gold:   { big: 1.5, few: 0.6, worn: 1 },
    rest:   { dry: 1, big: 0.7 },
  };

  // The marigold: a mound of round leaves on thick stalks, wider than tall, and
  // stems that come up through it all round, each with a bunch of flowers.
  function marigold(B, o, S) {
    const rnd = o.rnd, H = o.H, W = o.W, C = colours(), G = T.leaf, Q = T.stems, spin = rnd() * 6.283, z = Math.min(1.15, H / 0.3), L = Math.min(G.rad[0] * z, G.rad[1] * W) * S.big, whole = B.whole();
    const mound = (k) => H * G.high * (S.low || (S.tall ? 1 : 1.1)) * (1 - 0.7 * k * k);
    // One leaf in five hangs lower, over the others' feet, in a spiral of its own.
    const nl = Math.round(B.n(G.n[o.v ? 1 : 0], G.n[2]) * (S.dry ? 0.5 : S.few || 1)), nu = S.dry ? 0 : Math.round(0.2 * nl);
    for (let i = 0; i < nl; i++) {
      const low = i < nu, az = spin + i * 2.39996 + 0.2 * (rnd() - 0.5), k = low ? Math.sqrt((i + 0.5) / nu) : Math.pow((i - nu + 0.35) / (nl - nu), 0.42), size = L * (low ? 0.85 : 0.84 + 0.3 * rnd()) * (1 - 0.06 * k), r = W * G.out * (low ? 0.45 + 0.5 * k : k) * (S.dry ? 0.8 : 1), s = 0.86 + 0.24 * rnd(), shade = S.dry ? [s, s, s] : [s * (0.94 + 0.12 * rnd()), s, s];
      const foot = [Math.cos(az) * 0.022 * k, 0, Math.sin(az) * 0.022 * k], at = [Math.cos(az) * r, S.dry ? 0.006 + 0.004 * rnd() : Math.max(0.014, mound(k) * (low ? 0.26 + 0.24 * rnd() : 0.8 + 0.26 * rnd())), Math.sin(az) * r];
      // Each lies along the mound, steeper toward its foot and closer to the next there: lying flat,
      // and spread evenly over the ground, they let the stalks be seen between them.
      const tilt = S.dry ? 0.03 : 0.12 + 0.95 * k + 0.3 * (rnd() - 0.5), lie = az + 0.5 * (rnd() - 0.5), dir = handDir(lie, -tilt), up = _hdTurn(handDir(lie, 1.5708 - tilt), dir, 0.5 * (rnd() - 0.5) * (S.dry ? 0.2 : 1));
      handTube(B.leaf, bow(foot, handDir(az, 1.45 - 0.75 * k), at, B.n(4, 2)), (x) => G.thick * z * (1.15 - 0.45 * x), B.n(5, 3), [s * 1.35, s * 1.1, s * 0.95]);
      pad(B, at, dir, up, size, { shade: shade, rnd: rnd, worn: S.worn });
    }
    if (!S.tall) return;
    const ns = B.n(Q.n[o.v ? 1 : 0], Q.n[2]);
    for (let i = 0; i < ns; i++) {
      const az = spin + 2 + i * 2.39996 + 0.4 * (rnd() - 0.5), k = Math.sqrt((i + 0.2) / ns), r = W * Q.out * k, high = H * S.tall * (1 - 0.54 * k * k) * (0.9 + 0.1 * rnd()), arm = lerp(Q.arm[0], Q.arm[1], 0.5) * z, wood = (x) => handLit(handMix(C.stem0, C.stem1, 0.3 + x), 0.15);
      const top = [Math.cos(az) * r, Math.max(0.05, high - 0.92 * arm), Math.sin(az) * r], line = bow([Math.cos(az) * 0.02 * k, 0, Math.sin(az) * 0.02 * k], handDir(az, 1.5 - 0.5 * k), top, B.n(6, 2)), e = handAlong(line, 1);
      handTube(B.pig, line, (x) => z * lerp(Q.thick[0], Q.thick[1], x), B.n(6, 3), wood);
      // A small round leaf at the fork.
      if (whole) for (let j = 0; j < (i % 2 ? 1 : 2); j++) { const a = az + 1.4 + j * 2.9 + rnd(), d = handDir(a, 0.1 + 0.3 * rnd()); pad(B, _hdAdd(top, _hdMul(d, 0.008 * z)), d, handDir(a, 1.6708), L * (j ? 0.36 : Q.own) * (0.86 + 0.3 * rnd()), { shade: [1, 1, 1], rnd: rnd }); }
      const heads = Q.heads[0] + Math.floor(rnd() * (Q.heads[1] - Q.heads[0] + 0.999));
      for (let j = 0; j < heads; j++) {
        const f = handRing(_hdUnit(_hdLerp(e.dir, UP, 0.4)), spin + j * 2.39996 + i, j ? 0.62 + 0.3 * rnd() : 0.12), l = lerp(Q.arm[0], Q.arm[1], rnd()) * z * (j ? 0.9 : 1), pts = handPath(top, f.t, _hdUnit(_hdLerp(f.t, UP, 0.55)), l, B.n(4, 1), 1), q = handAlong(pts, 1);
        handTube(B.pig, pts, (x) => z * (0.00125 - 0.0003 * x), B.n(5, 3), () => wood(1));
        const face = _hdUnit(_hdAdd(q.dir, _hdAdd(_hdMul(f.r, 0.35 * rnd()), handDir(az, 0.2 - 0.6 * k)).map((x) => x * 0.55))), g = z * (0.88 + 0.2 * rnd());
        if (rnd() < S.gone) star(B, q.at, face, g * (S.gone < 1 ? 0.78 : 1), 0, rnd);
        else if (rnd() > S.open) bud(B, q.at, q.dir, (S.open ? 0.0046 : 0.0036) * g, rnd);
        else blossom(B, q.at, face, g, rnd() < 0.14 ? 0.55 : 0, rnd);
      }
    }
  }

  // ── the buttercup ──
  // Its ground leaf: an egg to a diamond, straight-sided at its foot, a few blunt
  // teeth on the outer half only. The leaf's shader draws its veins as lines from
  // foot to tip, which is how they run.
  function spade(B, at, dir, up, len, o) {
    const G = T.leaf, part = B.leaf, rnd = o.rnd, hue = o.shade, side = _hdUnit(_hdCross(up, dir)), whole = B.whole(), out = handOutline(0.54, 0.14, 0.72, 1.1), base = part.pos.length / 3, hw = 0.5 * len * G.wide * (o.slim || 1) * (0.9 + 0.2 * rnd());
    const X = [0, 0.14, 0.3, 0.44], hang = 0.1 + 0.25 * rnd(), fold = 0.1 + 0.25 * rnd(), us = whole ? [-1, -0.5, 0, 0.5, 1] : [-1, 0, 1];
    if (whole) for (let k = 0; k < G.teeth; k++) X.push(...[0.24, 0.64, 1].map((q) => 0.46 + 0.5 * (k + q) / G.teeth));
    X.push(1);
    X.forEach((x, i) => {
      const tooth = !whole || i < 4 || i === X.length - 1 ? 0 : [0.6, 1, -0.9][(i - 4) % 3], w = i === X.length - 1 ? 0.12 * hw : hw * out(Math.min(0.97, x)) * (1 + 0.04 * tooth);
      for (const u of us) {
        const q = Math.abs(u), along = x + (q === 1 ? 0.012 * tooth : 0) - (i === X.length - 1 ? 0 : 0.03 * q * q), v = (0.9 + 0.14 * x) * (q === 0.5 ? 1.04 : 1);
        const p = _hdAdd(at, _hdAdd(_hdMul(dir, along * len), _hdAdd(_hdMul(side, u * w), _hdMul(up, fold * q * w - 0.35 * q * q * w - hang * len * x * x))));
        p[1] = Math.max(0.002, p[1]);
        _hdVert(part, p, [hue[0] * v, hue[1] * v, hue[2] * v], 0.92 * u, 2 + Math.min(1, x));
      }
    });
    const k = us.length;
    for (let i = 0; i < X.length - 1; i++) for (let j = 0; j < k - 1; j++) { const a = base + i * k + j, e = a + k; part.idx.push(a, e, a + 1, a + 1, e, e + 1); }
  }
  // Its stem's leaf, cut to the foot into three to five narrow fingers.
  function claw(B, at, dir, up, len, n, shade, rnd) {
    const side = _hdUnit(_hdCross(up, dir));
    for (let k = 0; k < n; k++) {
      const a = (k - (n - 1) / 2) * (n > 3 ? 0.5 : 0.62) + 0.15 * (rnd() - 0.5), d = _hdUnit(_hdAdd(_hdMul(dir, Math.cos(a)), _hdMul(side, Math.sin(a)))), s = shade * (0.9 + 0.2 * rnd());
      handSheet(B.leaf, at, d, up, { len: len * (1 - 0.24 * Math.abs(a)) * (0.85 + 0.3 * rnd()), wid: 0.0034 * len / 0.026, rows: B.n(4, 1), cols: B.n(2, 1), profile: handOutline(0.6, 0.45, 0.6, 1), bend: [0.15, -0.5 * rnd()], cup: 0.3, col: () => [s, s, s], uv: 'par' });
    }
  }
  // A stalk with its short hairs, single slivers all round it.
  function downy(B, pts, r0, r1, col, rnd) {
    handTube(B.pig, pts, (x) => lerp(r0, r1, x), B.n(5, 3), col);
    if (!B.whole()) return;
    let far = 0;
    for (let i = 1; i < pts.length; i++) far += _hdLen(_hdSub(pts[i], pts[i - 1]));
    for (let j = 0, n = Math.round(far / 0.0009); j < n; j++) {
      const k = (j + rnd()) / n, q = handAlong(pts, k), f = handRing(q.dir, j * 2.39996, 1.2 + 0.5 * rnd());
      handSliver(B.pig, _hdAdd(q.at, _hdMul(f.r, 0.85 * lerp(r0, r1, k))), f.t, q.dir, 0.0009 + 0.0008 * rnd(), 0.00018, 0, handLit(handMix(col, colours().hair, 0.2), 0.3), handLit(handMix(col, colours().hair, 0.7), 0.5));
    }
  }
  // The buttercup: a few leaves at the ground and loose stems leaning out all round,
  // each forked near its middle into bare stalks, a flower or a globe on each.
  function buttercup(B, o, S) {
    const rnd = o.rnd, H = o.H, W = o.W, C = colours(), G = T.leaf, Q = T.stems, spin = rnd() * 6.283, z = Math.min(1.15, H / 0.25), L = Math.min(G.len[0] * z, G.len[1] * W) * Math.min(1.12, S.big), whole = B.whole();
    const nl = Math.round(B.n(G.n[o.v ? 1 : 0], G.n[2]) * (S.dry ? 0.7 : 1));
    for (let i = 0; i < nl; i++) {
      const az = spin + i * 2.39996 + 0.5 * (rnd() - 0.5), k = Math.sqrt((i + 0.4) / nl), s = 0.88 + 0.22 * rnd(), shade = S.dry ? [s, s, s] : S.worn ? [s * 1.35, s * 1.05, s * 0.7] : [s * (0.95 + 0.1 * rnd()), s, s * (0.95 + 0.12 * rnd())];
      const pts = handPath([Math.cos(az) * 0.006, 0, Math.sin(az) * 0.006], handDir(az, S.dry ? 0.1 : 1.25 - 0.55 * k), handDir(az, S.dry ? 0 : 0.8 - 0.75 * k), lerp(G.stalk[0], G.stalk[1], rnd()) * z, B.n(4, 2), 1), e = handAlong(pts, 1);
      downy(B, pts, G.thick * z, 0.8 * G.thick * z, handLit(S.dry ? C.dry : handMix(C.stem0, C.stem1, 0.4 + 0.5 * rnd()), 0.15), rnd);
      const el = S.dry ? 0 : 0.45 - 0.6 * k + 0.4 * (rnd() - 0.5), to = az + 0.6 * (rnd() - 0.5), dir = handDir(to, el);
      spade(B, e.at, dir, _hdTurn(handDir(to, el + 1.5708), dir, 0.6 * (rnd() - 0.5) * (S.dry ? 0.2 : 1)), L * (0.8 + 0.36 * rnd()), { shade: shade, rnd: rnd, slim: S.dry ? 0.7 : 1 });
    }
    if (!S.tall && !S.dry) return;
    const ns = B.n(Q.n[o.v ? 1 : 0], Q.n[2]) - (S.dry ? 3 : 0), wood = handLit(S.dry ? C.dry : handMix(C.stem0, C.stem1, 0.75), 0.15);
    for (let i = 0; i < ns; i++) {
      const az = spin + 1 + i * 2.39996 + 0.5 * (rnd() - 0.5), k = Math.sqrt((i + 0.1) / ns), el = 1.4 - 0.68 * k, high = H * (S.tall || 0.7) * (1 - 0.54 * k * k), arm = lerp(Q.arm[0], Q.arm[1], 0.5) * z, len = Math.max(0.03, (high - 0.85 * arm) / Math.sin(el)), bend = 0.16 + 0.36 * k;
      const pts = handPath([Math.cos(az) * 0.005, 0, Math.sin(az) * 0.005], handDir(az, el - bend), handDir(az, el + bend), len, B.n(6, 2), 1), top = handAlong(pts, 1);      // (low at its foot and up at its end, the outer ones most)
      downy(B, pts, Q.thick[0] * z, Q.thick[1] * z, wood, rnd);
      if (!S.dry && whole) for (const [x, n, size] of [[0.5, 5, 0.026], [1, 3, 0.03], [1, 3, 0.024]]) {
        const q = handAlong(pts, x), a = az + 1.2 + rnd() * 4, d = handDir(a, 0.55 + 0.3 * rnd());
        claw(B, q.at, d, handDir(a, 2.2), size * z, n, 0.95 + 0.15 * rnd(), rnd);
      }
      const heads = Q.heads[0] + Math.floor(rnd() * (Q.heads[1] - Q.heads[0] + 0.999));
      for (let j = 0; j < heads; j++) {
        const f = handRing(top.dir, spin + j * 2.5 + i, j ? 0.55 + 0.3 * rnd() : 0.14), l = lerp(Q.arm[0], Q.arm[1], rnd()) * z * (S.gone === 1 ? 1.1 : 1), stalk = handPath(top.at, f.t, _hdUnit(_hdLerp(f.t, UP, 0.4)), l, B.n(4, 1), 1), q = handAlong(stalk, 1), g = z * (0.9 + 0.2 * rnd());
        downy(B, stalk, 0.00062 * z, 0.00052 * z, wood, rnd);
        if (S.dry) continue;
        if (rnd() < S.gone) knob(B, q.at, q.dir, T.head.rad * g * (S.gone < 1 ? 0.75 + 0.25 * rnd() : 1), T.head.n, T.head.bead * g, C.bead, C.bead1, rnd);
        else if (rnd() > S.open) bud(B, q.at, q.dir, 0.003 * g, rnd);
        else {
          const face = _hdUnit(_hdAdd(_hdLerp(q.dir, UP, 0.2), _hdMul(handDir(6.283 * rnd(), 0), 0.45 * rnd())));
          blossom(B, q.at, face, g, 0, rnd);
          // Five downy sepals folded down under it.
          if (whole) for (let n = 0; n < 5; n++) { const h = handRing(face, n * 1.2566 + i + j, 1.9); handSheet(B.pig, q.at, h.t, h.n, { len: 0.0055 * g, wid: 0.0027 * g, rows: 2, cols: 2, profile: handOutline(0.45, 0.6, 0.9, 1), cup: 0.4, col: () => handLit(C.sepal, 0.4) }); }
        }
      }
    }
  }

  function build(B, o) {
    const S = STAGES[o.stage] || STAGES.leaf;
    if (T.marsh) return marigold(B, o, S);
    return buttercup(B, o, S);
  }

  // Buds, then flowers, then pods or beads for a month, then leaves alone, for no
  // fruiting months are recorded for either.
  function stage(p, month) {
    if (typeof diedBack === 'function' && diedBack(p, month)) return 'rest';
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    const ph = handPhase(month, p.bloom_start || 5, p.bloom_end || 6);
    if (ph < -1.5) return 'leaf';
    if (ph < 0) return 'budded';
    if (ph < 0.6) return 'flower';
    if (ph <= 1) return 'full';
    if (p.season && p.season.look === 'turning') return 'gold';
    return ph < 2.5 ? 'late' : 'summer';
  }

  for (const key in KINDS) {
    HAND_MODELS[key] = {
      key: key, variants: 2, leaf: KINDS[key].green, skin: KINDS[key].skin, stage: stage,
      build: (B, o) => { T = KINDS[key]; build(B, o); },
      rises: { leaf: true, budded: true }, leafAt: { rest: KINDS[key].dead }, card: { texel: 0.0025 },
    };
  }
  if (typeof module !== 'undefined') module.exports = { stage: stage, STAGES: STAGES };
})();

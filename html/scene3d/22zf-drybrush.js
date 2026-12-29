// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── Rabbitbrush, Broomweed and Winterfat: what stands on them, by hand (V5.19, F402) ─
//
// Three low shrubs of dry banks and badlands. Until now they were a few thick
// sticks with a daisy on each, and the Winterfat had nothing at all. Their
// leaves are rows of 22c-leafrows.js, their stems 22h-habit.js's and
// 22e-woodybark.js's; this is what stands on them (22k-woodyparts.js), from
// photographs by their iNaturalist ids:
//
// **The Rabbitbrush**, *Ericameria nauseosa*: at the end of every shoot a
// rounded cluster 3 to 6 cm across (566538352, 12630). Each head is a narrow
// cup of pale bracts laid in five ranks, 8 mm long, with about five florets in
// it and no rays: a slim golden trumpet, five small lobes, and a style forked
// in two that stands out as far again (239930165, 237524936). They go orange,
// then the whole shrub is cream with fluff out of tan bracts (168562818,
// 168501579, 453609031), and in the snow the bare twigs end in small rusty or
// straw stars (251213566, 618600859, 262345278).
//
// **The Broomweed**, *Gutierrezia sarothrae*: a flat top of 3 to 5 cm on each
// thin stem, of far smaller heads two to four together (417661380, 304973872,
// 615521369): a yellow-green cup 3 mm long under five to eight short oval
// rays, and a few florets in the middle. Then small tan cups of pointed bracts,
// there all winter (747887019, 461174944, 99478639).
//
// **The Winterfat**, *Krascheninnikovia lanata*: its flowers and its seed are
// the top hand's length of the wand itself, among its leaves. Tufts of cream
// and yellow in May and June (305317209, 398513083), here and there rose-red in
// the wool (76914055); from August every one of them a ball of white to pinkish
// cotton, so close that the wand is a white spike 2 to 3 cm thick (478505033,
// 107665272, 311587012); and it wears what is left of that through the winter,
// with its leaves gone tan (243979548).
//
// Estimates, stated (P9): how many heads a cluster has; the share of a shrub's
// shoots that end in one; that a Winterfat carries his flowers and hers on one
// wand (no photograph tells whose shrub is whose); and that all of them have
// lost the old year's heads by the time they are in new leaf.

(function () {
  const rgb = woodyHue, SPIN = 2.39996, span = (r, x) => r[0] + (r[1] - r[0]) * x;
  const over = (o, T) => (T.dry && ['fruit', 'rest', 'held'].indexOf(o.stage) >= 0 ? Object.assign({}, T, T.dry) : T);

  const KINDS = {
    'ericameria nauseosa': {
      build: plate, len: 0.085, wid: 0.08, young: 0.3, tile: 160, back: 0.28,
      rays: [18, 24], few: [17, 22], fork: [0.3, 0.62], thick: 0.0013, ray: 0.00055, dome: 0.016, each: [1, 1], lean: 0.62, head: brushHead,
      cup: [0.0082, 0.0015], floret: 0.0048, style: 0.0040,
      stem: '#adb791', bract: '#aeb35a', keel: '#ddd488', gold: '#f7c60f', deep: '#e3a013', tip: '#ffdf4a', turned: '#c98a2c', fluff: '#f1e9d6', core: '#d3c19a',
      dry: { stem: '#b0aa9b', bract: '#a98a5e', keel: '#d3b98c' }, over: 0.46,
      sit: { flower: [1, 860, 0.24], late: [1, 860, 0.24], fruit: [1, 800, 0.22], rest: [0.9, 560, 0.12] },
    },
    'gutierrezia sarothrae': {
      build: plate, len: 0.062, wid: 0.056, young: 0.3, tile: 128, back: 0.3,
      rays: [10, 14], few: [8, 10], fork: [0.22, 0.6], thick: 0.0009, ray: 0.00045, dome: 0.008, each: [2, 4], lean: 0.5, head: daisyHead,
      cup: [0.0034, 0.00125], rays8: [5, 8], petal: [0.0034, 0.0019],
      stem: '#8f9a5c', bract: '#9dab3c', keel: '#c3c25a', gold: '#f2c414', deep: '#d79a10', tip: '#f8dc52', turned: '#c79a34', fluff: '#d8c79c', core: '#a8925e',
      dry: { stem: '#ab945f', bract: '#b39a62', keel: '#cdb884' },
      sit: { flower: [0.95, 520, 0.7], late: [0.95, 520, 0.7], fruit: [0.95, 520, 0.7], rest: [0.85, 440, 0.5] },
    },
    'krascheninnikovia lanata': {
      build: spike, len: 0.17, wid: 0.064, young: 0.35, tile: 192, back: 0.3, keeps: true,
      nodes: [24, 20], leaf: [0.012, 0.022], blade: 0.0011, stem: '#d3cfbf', leafy: '#a3b0a3', pale: '#cbd3c6', over: 0.6,
      cream: '#eae5b4', anther: '#dcc552', rose: '#c4504a', wool: '#efede4', cotton: '#ffffff', blush: '#f7f1ea',
      dry: { stem: '#d2c6b2', leafy: '#bfa288', pale: '#d6c3ab', cotton: '#f3ebe0', blush: '#e3d2c1' },
      sit: { flower: [1, 520, 0], green: [1, 520, 0], fruit: [1, 520, 0], held: [0.9, 440, 0] },
    },
  };

  // Fluff at `at`: hair every way from `ax`, `long` of it, as so many sheets of it.
  function hair(B, at, ax, long, n, lean, col, q) {
    for (let j = 0; j < n; j++) {
      const f = handRing(ax, j * SPIN + 6 * q(), lean * (0.35 + 0.9 * (j + 0.5) / n));
      handSheet(B.fuzz, at, f.t, _hdUnit(_hdAdd(f.r, _hdMul(_hdCross(ax, f.r), q() - 0.5))), { len: long * (0.85 + 0.3 * q()), wid: long * 1.05, rows: 1, cols: 1, profile: () => 1, uv: HAND_TUFT, col: () => col });
    }
  }

  // ── a head, whose foot is at `at` and which faces `ax` ──

  // The Rabbitbrush's. `as`: 'open', 'over', 'fluff' or 'empty'.
  function brushHead(B, at, ax, s, T, C, q, as) {
    const L = T.cup[0] * s, R = T.cup[1] * s, bract = rgb(C.bract), keel = rgb(C.keel), gold = rgb(as === 'over' ? T.turned : T.gold), deep = rgb(as === 'over' ? T.turned : T.deep), spin = 6.283 * q();
    const top = _hdAdd(at, _hdMul(ax, L)), full = L + (T.floret + 0.6 * T.style) * s;
    if (!B.whole()) {
      const a = _hdPerp(ax), b = _hdCross(ax, a), foot = handLit(handMix(bract, keel, 0.4), 0.3);
      if (as === 'open' || as === 'over') {
        handSliver(B.pig, at, ax, spin < 3 ? a : b, L * 1.12, 0.0034 * s, 1, foot, handLit(handMix(keel, gold, 0.5), 0.4));
        for (let j = 0; j < 6; j++) { const f = handRing(ax, spin + j * 1.0472, 0.3 + 0.24 * q()); handSliver(B.pig, _hdSub(top, _hdMul(ax, 0.0018 * s)), f.t, j % 2 ? _hdCross(f.t, f.n) : f.n, (full - L) * (0.95 + 0.3 * q()), 0.0030 * s, j % 2, handLit(deep, 0.45), handLit(j % 2 ? gold : rgb(T.tip), 0.55)); }
      }
      else if (as === 'fluff') for (const x of [-1, 1]) handKite(B.pig, at, _hdUnit(_hdAdd(ax, _hdMul(b, 0.2 * x))), x > 0 ? a : b, L + 0.0062 * s, 0.0105 * s, 0.66, foot, handLit(rgb(T.fluff), 0.7));
      else for (const x of [-1, 1]) handKite(B.pig, at, _hdUnit(_hdAdd(ax, _hdMul(a, 0.3 * x))), b, L * 1.05, 0.0046 * s, 0.75, foot, handLit(keel, 0.35));
      return;
    }
    if (as === 'open' || as === 'over') {
      handLathe(B.pig, at, ax, [[0, 0.35 * R], [0.35 * L, 0.88 * R], [0.8 * L, R], [L, 0.86 * R]], 5, (k, a) => handLit(handMix(bract, keel, 0.5 + 0.5 * Math.sin(5 * a + 9 * k)), 0.3));
      for (let j = 0; j < 5; j++) {
        const f = handRing(ax, spin + j * 1.2566, 0.1 + 0.26 * q()), foot = _hdAdd(at, _hdAdd(_hdMul(ax, 0.88 * L), _hdMul(f.r, 0.5 * R))), l = T.floret * s * (0.85 + 0.3 * q()), end = _hdAdd(foot, _hdMul(f.t, l));
        handLathe(B.pig, foot, f.t, [[0, 0.00045 * s], [0.6 * l, 0.00075 * s], [l, 0.0011 * s]], 4, (k) => handLit(handMix(deep, gold, 0.3 + 0.7 * k), 0.45));
        handStar(B.pig, end, f.t, 6.283 * q(), 5, [0.0019 * s, 0.0005 * s], [0.0008 * s, 0.0002 * s], handLit(deep, 0.4), handLit(gold, 0.55), 0.3);
        const side = _hdCross(f.t, f.n), tip = handLit(as === 'over' ? gold : rgb(T.tip), 0.55);
        for (const x of [-1, 1]) handSliver(B.pig, end, _hdUnit(_hdAdd(f.t, _hdMul(side, 0.3 * x))), f.n, T.style * s * (as === 'over' ? 0.5 : 1) * (0.8 + 0.4 * q()), 0.0006 * s, 0, tip, tip);
      }
      return;
    }
    // Its bracts dry and spread, and the fluff out of them, or nothing.
    const n = 6, wide = as === 'empty' ? 0.55 : 0.34, base = handLit(_hdMul(bract, 0.75), 0.2);
    for (let j = 0; j < n; j++) {
      const f = handRing(ax, spin + j * 6.2832 / n, wide * (0.7 + 0.6 * q()));
      handKite(B.pig, at, f.t, _hdCross(f.t, f.n), L * (0.75 + 0.3 * q()), 0.0019 * s, 0.55, base, handLit(keel, 0.35));
    }
    if (as === 'fluff') {
      const col = handLit(rgb(T.fluff), 0.8);
      hair(B, _hdAdd(at, _hdMul(ax, 0.5 * L)), ax, 0.0085 * s, 5, 0.75, col, q);
      handStar(B.pig, _hdSub(top, _hdMul(ax, 0.3 * L)), ax, spin, 5, [0.0030 * s, 0.0032 * s], [0.0014 * s, 0.0042 * s], handLit(rgb(T.core), 0.3), col, 0.4);
    }
  }

  // The Broomweed's.
  function daisyHead(B, at, ax, s, T, C, q, as) {
    const L = T.cup[0] * s, R = T.cup[1] * s, bract = rgb(C.bract), keel = rgb(C.keel), spin = 6.283 * q(), top = _hdAdd(at, _hdMul(ax, L)), live = as === 'open' || as === 'over', gold = rgb(as === 'over' ? T.turned : T.gold), deep = rgb(T.deep);
    if (!B.whole()) {
      const a = _hdPerp(ax);
      if (live) {
        handKite(B.pig, at, ax, a, L * 1.25, 0.0030 * s, 0.7, handLit(bract, 0.3), handLit(gold, 0.45));
        handStar(B.pig, top, ax, spin, 5, [T.petal[0] * 0.95 * s, 0.0012 * s], null, handLit(deep, 0.4), handLit(gold, 0.55), 0.35);
      } else handStar(B.pig, at, ax, spin, 5, [0.0026 * s, 0.0040 * s], null, handLit(_hdMul(bract, 0.7), 0.2), handLit(keel, 0.35), 0.3);
      return;
    }
    handLathe(B.pig, at, ax, [[0, 0.4 * R], [0.45 * L, R], [L, (live ? 0.9 : 1.15) * R]], 5, (k, a) => handLit(handMix(bract, keel, 0.45 + 0.45 * Math.sin(5 * a + 6 * k)), 0.3));
    if (!live) {
      for (let j = 0; j < 6; j++) { const f = handRing(ax, spin + j * 1.0472, 0.5 + 0.3 * q()); handKite(B.pig, _hdAdd(at, _hdMul(ax, 0.55 * L)), f.t, _hdCross(f.t, f.n), 0.0027 * s, 0.0011 * s, 0.4, handLit(bract, 0.25), handLit(keel, 0.35)); }
      if (as === 'fluff') hair(B, _hdAdd(at, _hdMul(ax, 0.6 * L)), ax, 0.0032 * s, 3, 0.4, handLit(rgb(T.fluff), 0.6), q);
      return;
    }
    const n = Math.round(span(T.rays8, q()));
    for (let j = 0; j < n; j++) {
      const f = handRing(ax, spin + (j + 0.3 * (q() - 0.5)) * 6.2832 / n, 1.1 + 0.25 * q()), side = _hdCross(f.t, f.n), l = T.petal[0] * s * (0.85 + 0.3 * q()), own = handLit(_hdMul(gold, 0.9 + 0.18 * q()), 0.55);
      handSheet(B.pig, _hdAdd(top, _hdMul(f.r, 0.6 * R)), f.t, f.n, { len: l, wid: T.petal[1] * s, rows: 2, cols: 1, profile: handOutline(0.55, 0.5, 0.5, 0.8), bend: [0.1, as === 'over' ? 0.7 : -0.3], uv: 'par', col: () => own });
    }
    for (let j = 0; j < 4; j++) { const f = handRing(ax, spin + j * 1.5708 + 0.5, 0.25); handSliver(B.pig, _hdAdd(top, _hdMul(f.r, 0.35 * R)), f.t, _hdCross(f.t, f.n), 0.0022 * s, 0.0009 * s, 1, handLit(deep, 0.4), handLit(rgb(T.tip), 0.5)); }
  }

  // ── a cluster: a stem up +y that parts in rays, a head or a few at the end of each, over a low dome ──
  function plate(B, o, T) {
    const own = woodyOwn(o), r0 = own(0), C = over(o, T), st = o.stage, whole = B.whole(), H = o.H, tall = H * (0.9 + 0.08 * r0()), R = 0.5 * o.W * (0.6 + 0.16 * r0()), turn = r0() * 6.283;
    const n = Math.round(span(whole ? T.rays : T.few, r0())), stem = handLit(rgb(C.stem), 0.2), skew = [0.12 * (r0() - 0.5), 0.12 * (r0() - 0.5)];
    const line = handPath([0, 0, 0], [0, 1, 0], _hdUnit([skew[0], 1, skew[1]]), H * T.fork[1], B.n(4, 2), 1), reach = (T.cup[0] + (st === 'rest' ? 0 : 0.004)) * 1.1;
    handTube(B.pig, line, (k) => T.thick * (1 - 0.5 * k), B.n(5, 3), stem);
    for (let i = 0; i < n; i++) {
      const q = own(i + 1), k = (i + 0.4) / n, x = Math.sqrt(k), az = turn + i * SPIN + 0.35 * q(), out = [Math.cos(az), 0, Math.sin(az)];
      // The outer rays leave lowest and stand a little lower, so that the top is a dome.
      const at = handAlong(line, (T.fork[0] + (T.fork[1] - T.fork[0]) * Math.pow(1 - x, 0.8)) / T.fork[1]), low = tall - reach - T.dome * k * (0.8 + 0.5 * q()) - 0.006 * q();
      const end = [at.at[0] + out[0] * R * x, Math.max(at.at[1] + 0.004, low), at.at[2] + out[2] * R * x], mid = _hdAdd(at.at, _hdMul(_hdSub(end, at.at), 0.5)); mid[1] -= 0.0;
      mid[0] += out[0] * R * x * 0.12; mid[2] += out[2] * R * x * 0.12;
      const ax = _hdUnit(_hdAdd([0, 1, 0], _hdMul(out, T.lean * x * (0.7 + 0.5 * q())))), dir = _hdUnit(_hdSub(end, at.at));
      if (whole) handTube(B.pig, [at.at, mid, end], T.ray, 3, stem);
      else handSliver(B.pig, at.at, dir, _hdPerp(dir), _hdLen(_hdSub(end, at.at)), 0.0011, 1, stem, stem);
      const m = Math.round(span(T.each, q()) * (whole ? 1 : 0.75)), late = q();
      for (let j = 0; j < m; j++) {
        const f = handRing(ax, j * 6.2832 / Math.max(1, m) + 6 * q(), m > 1 ? 0.3 + 0.25 * q() : 0.08 * q()), s = 0.85 + 0.3 * q();
        const as = st === 'flower' ? 'open' : st === 'late' ? (late < 0.4 ? 'over' : late < 0.55 ? 'open' : 'fluff') : st === 'fruit' ? (late < 0.85 ? 'fluff' : 'empty') : late < 0.2 ? 'fluff' : 'empty';
        T.head(B, m > 1 ? _hdAdd(end, _hdMul(f.r, 0.0011)) : end, f.t, s, T, C, q, as);
      }
    }
  }

  // ── the Winterfat's: the top of the wand, up +y, a leaf and a tuft at every node ──
  function spike(B, o, T) {
    const own = woodyOwn(o), r0 = own(0), C = over(o, T), st = o.stage, whole = B.whole(), H = o.H, cotton = st === 'fruit' || st === 'held', bare = st === 'held' ? 0.62 : 1;
    const long = H * (0.8 + 0.12 * r0()), turn = r0() * 6.283, n = B.n(T.nodes[0], T.nodes[1]);
    const line = handPath([0, 0, 0], _hdUnit([0.08 * (r0() - 0.5), 1, 0]), _hdUnit([0.16 * (r0() - 0.5), 1, 0.04 + 0.14 * r0()]), long, B.n(6, 3), 1);
    handTube(B.pig, line, (k) => 0.0016 * (1 - 0.55 * k), B.n(5, 3), handLit(rgb(C.stem), 0.15), 1);
    for (let i = 0; i < n; i++) {
      const q = own(i + 1), k = (i + 0.25 + 0.4 * q()) / n, on = handAlong(line, 0.03 + 0.97 * k), az = turn + i * SPIN, f = handRing(on.dir, az, 0.7 + 0.4 * q()), l = span(T.leaf, q()) * (1 - 0.45 * k);
      const leaf = handMix(rgb(C.leafy), rgb(C.pale), 0.6 * q());
      if (st !== 'held' || q() < 0.65) {
        if (whole) handTube(B.pig, handPath(on.at, f.t, _hdUnit(_hdAdd(on.dir, _hdMul(f.r, 0.25 + 0.5 * q()))), l, 3, 1), (x) => T.blade * Math.pow(Math.sin(Math.PI * (0.16 + 0.8 * x)), 0.5), 3, (x) => handLit(_hdMul(leaf, 0.82 + 0.25 * x), 0.2), 1);
        else handKite(B.pig, on.at, f.t, _hdCross(f.t, f.n), l, 0.0030, 0.5, handLit(_hdMul(leaf, 0.85), 0.2), handLit(leaf, 0.25));
      }
      // Fullest a third of the way up, and small at the tip.
      // Cotton comes in lumps, large and small, with the stem or their own shade between them (478505033).
      const swell = (0.6 + 0.4 * Math.sin(Math.PI * Math.min(1, 0.2 + 0.85 * k))) * (0.85 + 0.3 * q()) * (!cotton ? 1 : i % 3 === 1 ? 0.5 : 1.12), m = whole ? 2 : 1;
      for (let j = 0; j < m; j++) {
        if (st === 'held' && q() < 0.3) continue;
        const g = handRing(on.dir, az + 0.5 + j * 2.9 + 0.5 * q(), 0.95 + 0.3 * q());
        if (cotton) puff(B, _hdAdd(on.at, _hdMul(g.r, 0.0042 * swell * bare)), g, 0.0058 * swell * bare, C, q);
        else knot(B, _hdAdd(on.at, _hdMul(g.r, 0.0026)), g, (st === 'green' ? 0.0021 : 0.0025) * swell, T, C, q, st === 'green');
      }
    }
  }
  // Cotton: tufts of it every way out of a small core, none of which shows an edge.
  function puff(B, at, g, r, C, q) {
    const col = handMix(rgb(C.cotton), rgb(C.blush), 0.7 * q()), lit = handLit(_hdMul(col, 0.88 + 0.12 * q()), 0.9), foot = _hdSub(at, _hdMul(g.t, 0.5 * r));
    if (!B.whole()) {
      // A round lump, so that the wand is a knobbly white column from any side, and two tufts to break its edge.
      const w = 0.6 + 0.55 * q();
      handLathe(B.pig, _hdSub(at, _hdMul(g.t, 0.7 * r)), g.t, [[0, 0.15 * r], [0.8 * w * r, 0.85 * w * r], [1.9 * w * r, 0.1 * r]], 4, (k, a) => handLit(_hdMul(col, 0.66 + 0.34 * k), 0.8));
      for (let j = 0; j < 2; j++) { const f = handRing(g.t, j * 3.1416 + 6 * q(), 0.7); handSheet(B.fuzz, foot, f.t, f.n, { len: 2.9 * r, wid: 3.2 * r, rows: 1, cols: 1, profile: () => 1, uv: HAND_TUFT, col: () => lit }); }
      return;
    }
    handLathe(B.pig, _hdSub(at, _hdMul(g.t, 0.7 * r)), g.t, [[0, 0.15 * r], [0.45 * r, 0.62 * r], [1.0 * r, 0.56 * r], [1.4 * r, 0.1 * r]], 4, (k) => handLit(_hdMul(col, 0.66 + 0.34 * k), 0.75));
    hair(B, foot, g.t, 1.75 * r, 10, 1.6, lit, q);
  }
  // Flowers: a knot of small woolly cups with the anthers out of it; or, when they are over, the wool alone.
  function knot(B, at, g, r, T, C, q, shut) {
    const rosy = !shut && q() < 0.14, col = rgb(shut ? T.wool : T.cream), pale = handMix(col, rgb(T.wool), 0.4 * q());
    if (!B.whole()) {
      // A step away a knot of them is a few cream crumbs by the stem; over, a speck of wool.
      const foot = handLit(_hdMul(pale, 0.7), 0.4), tip = handLit(shut ? _hdMul(pale, 0.9) : handMix(pale, rgb(T.anther), 0.55), 0.5);
      for (let j = 0; j < (shut ? 1 : 3); j++) { const f = handRing(g.t, 6.283 * q() + j * 2.0944, 0.7); handKite(B.pig, _hdSub(at, _hdMul(f.t, 0.6 * r)), f.t, j % 2 ? _hdCross(f.t, f.n) : f.n, (shut ? 2.2 : 3.0) * r, 1.7 * r, 0.6, foot, tip); }
      return;
    }
    for (let j = 0; j < 3; j++) {
      const f = handRing(g.t, 6.283 * q() + j * 2.0944, 0.75 + 0.3 * q()), c = _hdAdd(at, _hdMul(f.r, 0.7 * r)), tone = 0.78 + 0.3 * q();
      handLathe(B.pig, _hdSub(c, _hdMul(f.t, 0.8 * r)), f.t, [[0, 0.3 * r], [0.7 * r, 0.8 * r], [1.5 * r, 0.25 * r]], 4, (k) => handLit(_hdMul(pale, tone * (0.72 + 0.3 * k)), 0.45));
      if (!shut) for (let e = 0; e < 2; e++) { const h = handRing(f.t, 3.1 * e + 6 * q(), 0.4); handSliver(B.pig, _hdAdd(c, _hdMul(f.t, 0.4 * r)), h.t, _hdCross(h.t, h.n), 0.9 * r, 0.42 * r, 1, handLit(pale, 0.4), handLit(rgb(rosy ? T.rose : T.anther), 0.5)); }
    }
  }

  // ── their year ──
  const early = (p, T) => { const grown = p.drawn && p.drawn.mature_h; return (p.opacity == null ? 1 : p.opacity) < 0.25 || (grown && p.height_m < T.young * grown); };
  function headYear(T) {
    return (p, month) => {
      const y = woodyYear(p, month), b = y.bloom, f = y.fruit;
      if (early(p, T) || b === null) return '';
      if (b >= 0 && b <= 1) return b < 1 ? 'flower' : 'late';
      if (b > 1 && f !== null && f >= 0 && f <= 1) return 'fruit';
      return b > 1 || b < -4 ? 'rest' : '';                       // dead and still there, until it comes into leaf
    };
  }
  function woolYear(T) {
    return (p, month) => {
      const y = woodyYear(p, month), b = y.bloom, f = y.fruit;
      if (early(p, T) || b === null || f === null) return '';
      if (b >= 0 && b <= 1) return 'flower';
      if (f >= 0 && f <= 1) return 'fruit';
      return f > 1 || b < 0 ? 'held' : 'green';
    };
  }

  for (const key in KINDS) {
    const T = KINDS[key], of = (i) => (s) => (T.sit[s] || [0, 0, 0])[i];
    WOODY_MODELS[key] = {
      key: key, makes: { flowers: true, fruit: true }, over: T.over,
      parts: [{
        name: T.keeps ? 'spike' : 'cluster', keeps: !!T.keeps, len: T.len, wid: T.wid, variants: 5, tile: T.tile, stage: T.keeps ? woolYear(T) : headYear(T),
        sit: { share: of(0), most: of(1), ends: of(2), how: 'along', back: T.back },
        build: (B, o) => T.build(B, o, T),
      }],
    };
  }
})();

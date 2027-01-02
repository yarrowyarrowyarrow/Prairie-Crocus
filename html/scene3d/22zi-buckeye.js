// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// Design principle P13 (a native planting has to be loved to survive: beauty
// is the mechanism) and P5 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The Ohio Buckeye (V5.46, F588) ──────────────────────────────────────────
//
// *Aesculus glabra*, a tree that is planted: big leaves like hands that hang,
// and on the ends of its shoots through the year
//
//   * **its candles, in May and June**: upright, as long as a hand and half
//     as broad, in five to seven loose tiers, the widest at the foot
//     (132447153, 386725928, 511743328, 668423515). A flower is a cream-yellow
//     tube of a centimetre, green at its foot, four petals at its mouth and on
//     the upper two an orange blotch, and out of it seven long pale threads
//     with orange heads (162776579). The top tier opens last and is green buds
//     till then. They flush pink and tan as they go over (538334213);
//   * **its fruit**: a few balls as big as a walnut at the end of what is left
//     of a candle, one or two on most, five or six on some: yellow in July
//     (552787389), then tan, warty with short blunt points (736175098,
//     740038242, 723157136), and a few dark red ones beside them that came to
//     nothing (551612231). They are down when the leaves are.
//
// Estimates, stated (P9): what share of the shoots carry a candle and how many
// of those set fruit, read off five whole trees (30572793, 386725971,
// 283522601, 574409920, 567912725); and that June is the month they go over.

(function () {
  const rgb = woodyHue, span = (r, x) => r[0] + (r[1] - r[0]) * x, clip = (x) => Math.max(0, Math.min(1, x));

  const KINDS = {
    'aesculus glabra': {
      young: 0.2,
      candle: {
        len: 0.255, wid: 0.125, foot: 0.056, long: 0.175, size: [0.86, 1.12], lean: 0.16,
        // Its tiers, from the foot: how many arms each has; how long an arm is and how far it stands off the axis, foot to top; its flowers.
        tiers: [[5, 5, 4, 4, 3, 3], [5, 5, 4, 4, 3], [5, 5, 4, 4, 4, 3, 2], [5, 4, 4, 4, 3], [5, 5, 5, 4, 3, 3]], arm: [0.022, 0.007], off: [1.25, 0.75], each: [3.7, 1.8],
        // By stage: above this share of it, it is in bud; how many of its flowers are down; how far gone the rest are.
        looks: { flower: { shut: 0.78, gone: 0, old: [0, 0.3] }, late: { shut: 1.2, gone: 0.28, old: [0.35, 1] } },
        tube: 0.0135, petal: [0.0092, 0.0068], thread: 0.0165,
        cream: ['#faefa8', '#f6dcb6'], yellow: ['#e9df7c', '#e9c08c'], green: '#b2c462', blotch: ['#f0a13c', '#d9694a'], white: ['#f7f1dc', '#eed9bd'], head: '#cf7630', bud: ['#9fb35f', '#d3d68e'], stem: '#93a65a',
        sit: { share: { flower: 0.62, late: 0.45 }, most: { flower: 340, late: 240 }, ends: { flower: 0.32, late: 0.2 } },
      },
      husks: {
        len: 0.13, wid: 0.19, long: 0.062, many: [2, 1, 4, 1, 3], rad: [0.0185, 0.0235], stalk: [0.008, 0.016], points: 44, point: [0.0046, 0.0019], hang: 0.55,
        looks: { green: { body: ['#b0ac56', '#b9aa59', '#a3b058'], low: '#90a04c', tip: '#8f7a3a', wood: '#98965c', size: 0.86 },
                 fruit: { body: ['#bd9a66', '#b28e5a', '#c5a06c'], low: '#9c7c4c', tip: '#7a5936', wood: '#94795a', size: 1 } },
        lost: '#6f302b',
        sit: { share: { green: 0.28, fruit: 0.28 }, most: { green: 140, fruit: 140 }, ends: { green: 0.1, fruit: 0.1 } },
      },
    },
  };

  // A flower at `p` facing along `d`: a tube, four petals at its mouth with a blotch on the upper two, and its threads. `old`: 0 fresh, 1 over.
  function flower(B, C, p, d, size, old, q) {
    const P = B.pig, tone = 0.95 + 0.09 * q(), pick = (c, lit) => handLit(_hdMul(handMix(rgb(c[0]), rgb(c[1]), old), tone), lit), L = C.tube * size * (0.88 + 0.24 * q());
    const cream = pick(C.cream, 0.62), yellow = pick(C.yellow, 0.5), green = handLit(_hdMul(rgb(C.green), tone), 0.42), white = pick(C.white, 0.6), head = handLit(rgb(C.head), 0.3), spot = pick(C.blotch, 0.45);
    const up = _hdUnit(_hdSub([0, 1, 0], _hdMul(d, d[1]))), side = _hdCross(d, up), mouth = _hdAdd(p, _hdMul(d, 0.86 * L)), round = (a, lean) => _hdUnit(_hdAdd(_hdMul(d, Math.cos(lean)), _hdMul(_hdAdd(_hdMul(up, Math.cos(a)), _hdMul(side, Math.sin(a))), Math.sin(lean))));
    if (!B.whole()) {
      for (const s of [up, side]) handKite(P, p, d, s, 1.75 * L, 0.0105 * size, 0.68, yellow, cream);
      handSliver(P, mouth, round(2.6 + q(), 0.5), side, 0.95 * C.thread, 0.0045, 1, white, head);
      return;
    }
    handLathe(P, p, d, [[0, 0.0013 * size], [0.45 * L, 0.0031 * size], [L, 0.0037 * size]], 5, (k) => (k < 0.3 ? green : k < 0.8 ? yellow : cream));
    for (const a of [0.42, -0.42, 1.55, -1.55]) {
      const upper = Math.abs(a) < 1, t = round(a + 0.2 * (q() - 0.5), upper ? 0.5 : 0.85), n = _hdUnit(_hdSub(d, _hdMul(t, _hdDot(d, t))));
      handSheet(P, _hdAdd(mouth, _hdMul(t, 0.001)), t, n, { len: C.petal[0] * size * (upper ? 1.12 : 0.95), wid: C.petal[1] * size, rows: 2, cols: 2, profile: handOutline(0.62, 0.42, 0.45, 0.9), bend: [0.15, -0.75], cup: -0.35,
                                                              col: (x, u) => (upper && x > 0.3 && x < 0.7 && Math.abs(u) < 0.5 ? spot : x < 0.2 ? yellow : cream) });
    }
    for (let i = 0; i < 6; i++) {
      const t = round(Math.PI + (i - 2.5) * 0.52 + 0.3 * (q() - 0.5), 0.2 + 0.4 * q()), l = C.thread * size * (0.8 + 0.4 * q()), w = _hdUnit(_hdCross(t, up)), end = _hdAdd(mouth, _hdMul(t, l)), turn = _hdUnit(_hdAdd(t, _hdMul(up, 0.55)));
      handSliver(P, mouth, t, w, l, 0.0009, 1, white, white);
      handKite(P, _hdSub(end, _hdMul(turn, 0.0006)), turn, w, 0.0032, 0.0017, 0.5, head, head);
    }
  }
  // A candle: an axis off a bare foot, and round it short arms in tiers, each with its flowers; at its top they are shut.
  function candle(B, o, T) {
    const C = T.candle, K = C.looks[o.stage], P = B.pig, own = woodyOwn(o), r = own(0), size = span(C.size, r()), tiers = C.tiers[o.v % 5], stem = handLit(rgb(C.stem), 0.35), whole = B.whole();
    const line = handPath([0, -0.004, 0], [0, 1, 0], handRing([0, 1, 0], 6.283 * r(), C.lean * r()).t, C.foot + C.long * size, B.n(7, 2), 1), from = C.foot / (C.foot + C.long * size);
    handTube(P, line, (k) => (0.0027 - 0.0017 * k) * size, B.n(6, 3), stem);
    tiers.forEach((m, j) => {
      const turn = own(50 + j)() * 6.283;
      for (let i = 0; i < m; i++) {
        const q = own(10 * (j + 1) + i), k = clip((j + 0.3 * q()) / (tiers.length - 0.55)), at = handAlong(line, from + (0.985 - from) * k), f = handRing(at.dir, turn + i * 6.283 / m + 0.35 * (q() - 0.5), span(C.off, k)), l = span(C.arm, k) * size * (0.85 + 0.3 * q());
        const end = _hdAdd(at.at, _hdMul(f.t, l)), n = Math.max(1, Math.round(span(C.each, k) + 0.9 * (q() - 0.5)));
        if (whole) handTube(P, [at.at, end], 0.0008 * size, 3, stem);
        for (let s = 0; s < n; s++) {
          if (k > 0.3 * q() && q() < K.gone) continue;
          const g = handRing(f.t, s * 2.39996 + 6.283 * q(), s ? 0.55 + 0.35 * q() : 0.15), p = _hdAdd(at.at, _hdMul(f.t, l * (1 - 0.34 * s / n))), d = _hdUnit(_hdAdd(g.t, _hdMul(at.dir, 0.1)));
          if (k > K.shut - 0.12 * q()) {
            const c = handLit(handMix(rgb(C.bud[0]), rgb(C.bud[1]), q()), 0.4), b = 0.0078 * size * (0.8 + 0.4 * q());
            if (whole) woodyBall(P, p, d, b, 0.0029 * size, 5, 2, () => c); else handKite(P, p, d, _hdPerp(d), b, 0.0056 * size, 0.55, c, c);
          } else if (whole || s < 3) flower(B, C, p, d, size, span(K.old, clip(q() * 0.8 + 0.3 * (1 - k))), q);
        }
      }
    });
  }

  // A ball, warty, on `foot` along `d`, its points short and blunt.
  function ball(B, K, L, foot, d, rad, q) {
    const P = B.pig, own = 0.93 + 0.13 * q(), body = _hdMul(rgb(L.body[Math.floor(q() * 3) % 3]), own), low = _hdMul(rgb(L.low), own), tip = handLit(_hdMul(rgb(L.tip), own), 0.15), ph = 6.283 * q(), tall = rad * (1.95 + 0.25 * q());
    const col = (k, a) => handLit(handMix(body, low, 0.35 * (0.5 + 0.5 * Math.sin(3 * a + 7 * k + ph)) + 0.5 * Math.pow(Math.abs(2 * k - 1), 4)), 0.12);
    woodyBall(P, foot, d, tall, rad, B.n(10, 5), B.n(5, 2), col);
    if (!B.whole()) return;
    const mid = _hdAdd(foot, _hdMul(d, tall / 2)), U = _hdPerp(d), V = _hdCross(d, U);
    for (let i = 0; i < K.points; i++) {
      const y = 0.92 - 1.8 * (i + 0.5) / K.points, r = Math.sqrt(1 - y * y), a = i * 2.39996 + ph, n = _hdUnit(_hdAdd(_hdMul(d, y), _hdAdd(_hdMul(U, r * Math.cos(a)), _hdMul(V, r * Math.sin(a)))));
      const at = _hdAdd(mid, _hdAdd(_hdMul(d, 0.47 * tall * y), _hdAdd(_hdMul(U, 0.985 * rad * r * Math.cos(a)), _hdMul(V, 0.985 * rad * r * Math.sin(a))))), c = handLit(body, 0.12);
      handStar(P, _hdAdd(at, _hdMul(n, K.point[0] * (0.7 + 0.6 * q()))), n, a, 3, [K.point[1], -K.point[0]], null, tip, c);
    }
  }
  // What is left of a candle, bent by its weight, with its balls about the end.
  function husks(B, o, T) {
    const K = T.husks, L = K.looks[o.stage], P = B.pig, own = woodyOwn(o), r = own(0), n = K.many[o.v % 5], wood = handLit(rgb(L.wood), 0.15), long = K.long * (n > 1 ? 1 : 0.7) * (0.85 + 0.3 * r());
    const line = handPath([0, -0.004, 0], [0, 1, 0], _hdUnit([0.25 * (r() - 0.5), 1, -K.hang]), long, B.n(4, 2), 1), turn = 6.283 * r();
    handTube(P, line, (k) => 0.0031 - 0.0009 * k, B.n(6, 3), wood);
    for (let i = 0; i < n; i++) {
      const q = own(i + 1), at = handAlong(line, 1 - 0.72 * i / Math.max(2, n)), rad = span(K.rad, q()) * L.size, f = handRing(at.dir, turn + i * 2.39996, i || n > 1 ? 1.05 + 0.3 * q() : 0.3), d = _hdUnit(_hdAdd(f.t, [0, 0, -0.35])), foot = _hdAdd(at.at, _hdMul(d, span(K.stalk, q())));
      handTube(P, [at.at, foot], 0.0021, B.n(5, 3), wood);
      ball(B, K, L, _hdSub(foot, _hdMul(d, 0.001)), d, rad, q);
    }
    if (B.whole()) for (let i = 0; i < 7; i++) {
      const q = own(20 + i), at = handAlong(line, 0.2 + 0.75 * q()), f = handRing(at.dir, i * 2.39996, 1.2), p = _hdAdd(at.at, _hdMul(f.t, 0.006));
      handSliver(P, at.at, f.t, f.n, 0.006, 0.001, 1, wood, wood);
      handStar(P, p, f.t, 6.283 * q(), 5, [0.0042, 0.002], [0.0016, 0], handLit(rgb(K.lost), 0.1), handLit(rgb(K.lost), 0.2), 0.3);
    }
  }

  // In flower in the first of its months and over in the last; its balls yellow till the months recorded for them, and tan in those.
  const stage = (T) => (p, month) => {
    if ((p.opacity == null ? 1 : p.opacity) < 0.25 || (p.drawn && p.drawn.mature_h && p.height_m < T.young * p.drawn.mature_h)) return '';
    const y = woodyYear(p, month), b = y.bloom, f = y.fruit;
    if (b !== null && b >= 0 && b <= 1) return b < 0.6 ? 'flower' : 'late';
    if (f !== null && f >= 0 && f <= 1) return 'fruit';
    return f !== null && f < 0 && b !== null && b > 1 && !y.bare ? 'green' : '';
  };

  for (const key in KINDS) {
    const T = KINDS[key], of = (v) => (s) => v[s] || 0, when = stage(T), only = (names) => (p, month) => { const s = when(p, month); return names.indexOf(s) >= 0 ? s : ''; };
    const part = (name, K, names, build, more) => Object.assign({ name: name, len: K.len, wid: K.wid, variants: 5, far: 'cross', stage: only(names), build: (B, o) => build(B, o, T) }, more,
                                                                { sit: { share: of(K.sit.share), most: of(K.sit.most), ends: of(K.sit.ends), how: more.how, back: 0.02 } });
    WOODY_MODELS[key] = {
      key: key, makes: { flowers: true, fruit: true }, spread: 0.35, over: 0.2,
      parts: [part('candle', T.candle, ['flower', 'late'], candle, { how: 'up', tile: 160 }), part('husks', T.husks, ['green', 'fruit'], husks, { how: 'along', tile: 128 })],
    };
  }
})();

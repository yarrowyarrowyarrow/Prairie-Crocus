// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//

(function () {
  const G = globalThis.handGrass, add = _hdAdd, sub = _hdSub, mul = _hdMul, unit = _hdUnit;

  const STAGES = {
    leaf:   { head: 0, grow: 0.55, open: 0, nod: 0, tone: 0, anth: 0, held: 0, curl: 0, rings: 1, caught: 0, part: 0, out: 0 },
    bud:    { head: 1, grow: 0.8, open: 0.3, nod: 0.3, tone: 0, anth: 0, held: 1, curl: 0, rings: 1, caught: 0, part: 0, out: 0.35 },
    flower: { head: 1, grow: 1, open: 1, nod: 0.8, tone: 0, anth: 1, held: 1, curl: 0, rings: 1, caught: 0, part: 0.1, out: 0.8 },
    late:   { head: 1, grow: 1, open: 0.9, nod: 1, tone: 0.45, anth: 0.1, held: 1, curl: 0.2, rings: 1, caught: 0, part: 0.3, out: 1 },
    seed:   { head: 1, grow: 1, open: 0.8, nod: 1.1, tone: 1, anth: 0, held: 0.85, curl: 1, rings: 0.9, caught: 0, part: 1, out: 1 },
    rest:   { head: 1, grow: 1, open: 0.7, nod: 1, tone: 1, anth: 0, held: 0.08, curl: 1, rings: 2, caught: 3, part: 1.3, out: 1 },
    dry:    { head: 1, grow: 1, open: 0.6, nod: 1.1, tone: 1, anth: 0, held: 0.03, curl: 1, rings: 2, caught: 1, part: 1.3, out: 1, dry: 1 },
  };

  // A glume: a papery scale folded along its keel, from `o` along `d`, its back to `n`; `rows` [how far up it, how wide (of `wid`)], the
  // last its point; `out`: how far its end bends away from the seed; paint(i, edge): its colour by row.
  function husk(B, o, d, n, len, wid, rows, out, paint) {
    const part = B.pig, at = part.pos.length / 3, s = unit(_hdCross(n, d)), last = rows.length - 1;
    rows.forEach(([k, w], i) => {
      const m = add(o, add(mul(d, len * k), mul(n, out * len * k * k))), h = wid * 0.5 * w;
      if (i === last) { _hdVert(part, m, paint(i, 0), 9, 0); return; }
      _hdVert(part, add(m, mul(s, h)), paint(i, 1), 9, 0);
      _hdVert(part, add(m, mul(n, h * 0.95)), paint(i, 0), 9, 0);
      _hdVert(part, add(m, mul(s, -h)), paint(i, 1), 9, 0);
    });
    for (let i = 0; i < last - 1; i++) for (const e of [0, 1]) { const a = at + i * 3 + e; part.idx.push(a, a + 1, a + 3, a + 1, a + 4, a + 3); }
    const a = at + (last - 1) * 3, t = at + last * 3;
    part.idx.push(a, a + 1, t, a + 1, a + 2, t);
  }

  // A line walked from `o` along `d` in legs: [its length, its steps, how far it turns in all, the axis it turns about, how much shorter its last steps are than its
  // first (0 to 1)]. Every corner of a leg is the same, so a ring that closes toward its end stays round to the last.
  function walk(o, d, legs) {
    const pts = [o];
    for (const [len, n, turn, axis, shut] of legs) for (let i = 0; i < n; i++) {
      if (turn) d = unit(_hdTurn(d, axis, turn / n));
      o = add(o, mul(d, len / n * (1 + (shut || 0) * (1 - 2 * (i + 0.5) / n)))); pts.push(o);
    }
    return pts;
  }
  // The steps a turn of `t` radians takes to look round: no corner over 19 degrees.
  const steps = (t) => Math.max(6, Math.ceil(Math.abs(t) / 0.33));

  // An awn or a stalk: a ribbon along `pts` from `w0` wide to `w1`, coloured by paint(how far along, which edge). A straight one turns `turn` radians a step, so that some
  // of it faces every side; one thrown in a ring about `hub` lies askew to the ring's plane, so that it is seen both across it and along it.
  function hair(B, pts, w0, w1, paint, turn, hub) {
    const part = B.pig, base = part.pos.length / 3, n = pts.length;
    let side = null;
    for (let i = 0; i < n; i++) {
      const tg = unit(sub(pts[Math.min(n - 1, i + 1)], pts[Math.max(0, i - 1)])), k = i / (n - 1);
      if (hub) side = unit(add(_hdCross(hub, tg), mul(hub, 0.9)));
      side = side ? unit(sub(side, mul(tg, _hdDot(side, tg)))) : _hdPerp(tg);
      const s = mul(turn ? _hdTurn(side, tg, turn * i) : side, (w0 + (w1 - w0) * k) * 0.5);
      _hdVert(part, add(pts[i], s), paint(k, 0), 9, 0);
      _hdVert(part, sub(pts[i], s), paint(k, 1), 9, 0);
    }
    for (let i = 0; i < n - 1; i++) { const a = base + i * 2; part.idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); }
  }

  // A colour along a list of them, `k` of the way.
  function ramp(list, k) {
    const f = Math.max(0, Math.min(1, k)) * (list.length - 1), i = Math.min(list.length - 2, Math.floor(f));
    return handMix(list[i], list[i + 1], f - i);
  }

  // One spikelet: two glumes round one sharp seed, and the seed's awn. `to`: the way the awns of this head stream.
  function spikelet(B, o, d, to, rnd) {
    const T = G.T, S = G.S, C = G.colours(), g = T.grain, L = g.len * (0.88 + 0.24 * rnd()), s0 = _hdTurn(_hdPerp(d), d, rnd() * 6.283);
    const v = 0.88 + 0.24 * rnd(), held = rnd() < S.held, gape = 0.012 + g.gape * S.part * (0.6 + 0.8 * rnd()), last = g.rows.length - 1;
    // Fresh, a green foot, a gold body and a pale thread of a tip; ripe, paper, the seed's colour coming through it.
    const paint = (i, e) => {
      const k = g.rows[i][0], fresh = handMix(k < 0.15 ? C.foot : k < 0.5 ? handMix(C.body, C.foot, e ? 0 : 0.25) : C.tail, C.tail, e ? 0.35 : 0);
      const ripe = handMix(k < 0.05 ? C.strawLow : k < 0.6 ? C.husk : C.huskTip, C.coat, held && !e && k > 0.05 && k < 0.5 ? 0.3 : 0);
      return handLit(mul(S.dry ? handMix(ripe, C.dry, 0.6) : handMix(fresh, ripe, S.tone), v), 0.55);
    };
    for (const e of [1, -1]) {
      const n = mul(s0, e);
      husk(B, o, unit(add(d, mul(n, gape))), n, L * (e > 0 ? 1 : 0.9), g.wid, g.rows, 0.08 * S.part, paint);
    }
    if (rnd() < g.anthers * S.anth) for (let i = 0; i < 3; i++) G.anther(B, add(o, add(mul(d, L * (0.42 + 0.05 * i)), mul(s0, 0.001))), s0, 0.0046, rnd);
    if (!held) return;
    if (S.tone > 0.3) {
      const coat = handLit(handMix(C.body, C.coat, S.tone), 0.2), tip = handLit(handMix(C.body, C.point, S.tone), 0.2);
      handLathe(B.pig, o, d, [[0, 0], [g.seed * 0.4, g.fat * 0.85], [g.seed * 0.75, g.fat], [g.seed, g.fat * 0.4]], 4, (k) => (k < 0.2 ? tip : coat));
    }
    T.awn(B, add(o, mul(d, g.seed)), d, to, rnd);
  }

  // Needle and thread's awn: fine and long. Fresh, it streams with the rest of its head; ripe, its lower third stays straight and dark, and past a knee its long end is
  // thrown out: some nearly straight, half in an arc or a crook, the rest right round in rings that close toward their tip.
  function thread(B, o, d, to, rnd) {
    const S = G.S, C = G.colours(), L = 0.138 * (0.75 + 0.5 * rnd()), v = 0.85 + 0.3 * rnd();
    const low = handMix(C.awn, C.awnLow, S.tone), end = handMix(C.awnEnd, C.awnTip, S.tone), glint = handMix(C.glint, end, S.tone);
    const paint = (k, e) => handLit(mul(ramp(e ? [low, handMix(low, end, 0.4), end, end] : [handMix(low, glint, 0.45), handMix(low, glint, 0.5), handMix(end, glint, 0.6), glint], k), v), 0.4);
    const way = unit(add(to, [0.9 * (rnd() - 0.5), 0.9 * (rnd() - 0.5), 0.9 * (rnd() - 0.5)])), over = _hdCross(d, way), hang = _hdLen(over) > 1e-3 ? unit(over) : _hdPerp(d);
    if (S.curl < 0.5) {
      hair(B, walk(o, d, [[L * 0.4, 2, 0.1 * rnd(), hang], [L * 0.6, 4, 0.1 + 0.5 * rnd() + S.curl * 2 * rnd(), hang]]), 0.0004, 0.0002, paint, 0.3);
      return;
    }
    const hub = unit(add(_hdTurn(_hdPerp(d), d, rnd() * 6.283), mul(d, 0.5 * (rnd() - 0.5)))), q = rnd() / S.rings, t = q < 0.3 ? 6.3 + 3.2 * rnd() : q < 0.75 ? 2 + 2.6 * rnd() : 0.4 + 0.9 * rnd();
    hair(B, walk(o, d, [[L * 0.3, 2, 0.1, hub], [L * 0.7, steps(t), t, unit(add(hub, mul(d, 0.12))), 0.55]]), 0.0004, 0.0002, paint, 0, hub);
  }

  // A tube whose corners are each their own colour: paint(how far along, which corner). It gives a sheath its ribs.
  function pipe(B, pts, rad, sides, paint) {
    const part = B.pig, base = part.pos.length / 3, n = pts.length;
    let r = null;
    pts.forEach((p, i) => {
      const tg = unit(sub(pts[Math.min(n - 1, i + 1)], pts[Math.max(0, i - 1)]));
      r = r ? unit(sub(r, mul(tg, _hdDot(r, tg)))) : _hdPerp(tg);
      const b = _hdCross(tg, r);
      for (let j = 0; j < sides; j++) {
        const a = j / sides * 6.2832;
        _hdVert(part, add(p, add(mul(r, Math.cos(a) * rad(i)), mul(b, Math.sin(a) * rad(i)))), paint(i / (n - 1), j), 9, 0);
      }
    });
    for (let i = 0; i < n - 1; i++) for (let j = 0; j < sides; j++) {
      const a = base + i * sides + j, b = base + i * sides + (j + 1) % sides;
      part.idx.push(a, b, a + sides, b, b + sides, a + sides);
    }
  }

  // The leaf that a head comes out of: its foot rolled round the culm from `a` to `b` of the way up `cp`, swollen (`fat`, its radius) while it holds the head and standing open once it has
  // dried; and its blade, `long`, which goes on nearly as the culm does.
  function boot(B, cp, a, b, fat, long, rnd) {
    const T = G.T, S = G.S, C = G.colours(), at = (k) => handAlong(cp, a + (b - a) * k), end = at(1), thin = T.thick * 0.85;
    const skin = handMix(C.sheath, S.dry ? C.dry : C.straw, S.tone), pale = handMix(C.collar, skin, S.tone);
    if (S.held > 0.5) {
      const line = [0, 0.3, 0.65, 0.93, 1].map((k) => at(k).at), wide = [1.2 * thin, thin + (fat - thin) * 0.25, fat * 0.85, fat, fat * 0.6];
      pipe(B, line, (i) => wide[i], 8, (k, j) => handLit(j % 2 ? handMix(skin, pale, 0.75) : k > 0.9 ? pale : mul(skin, 0.86), 0.35));
    } else {
      const f = handRing(at(0).dir, rnd() * 6.283, 0);
      handSheet(B.pig, at(0).at, f.t, f.r, { len: _hdLen(sub(end.at, at(0).at)), wid: fat * 2.8, rows: 4, cols: 3, cup: 1.4, bend: [0, 0.12 * (rnd() - 0.5)], twist: (x) => 0.8 * x,
                                            profile: (x) => (x < 0.25 ? 0.4 + 2.4 * x : 1 - 0.3 * x), col: (x, u) => handLit(mul(skin, 0.86 + 0.16 * x + 0.1 * Math.abs(u)), 0.5) });
    }
    if (!long) return;
    const turn = rnd() * 6.283, d = unit(add(end.dir, mul(_hdTurn(_hdPerp(end.dir), end.dir, turn), 0.14 + 0.22 * rnd() + 0.3 * S.tone)));
    handSheet(B.leaf, end.at, d, _hdTurn(_hdPerp(d), d, turn), { len: long * (0.7 + 0.6 * rnd()), wid: 0.0022, rows: 5, cols: 1, bend: [0, -0.15 - 0.4 * rnd() - 0.5 * S.tone], twist: (x) => x, uv: 'par',
                          profile: (x) => (x < 0.45 ? 1 : Math.pow((1 - x) / 0.55, 0.8)), col: (x) => [0.98, 1.02, 0.9 + 0.1 * x] });
  }

  // A bunch of these: the shared body, and what last year left: straw blades standing and curling among the green (`old`), and a grey mat of them flat on the ground (`mat`).
  function bunch(B, o) {
    G.build(B, o);
    const T = G.T, C = G.colours(), rnd = o.rnd, foot = o.W * T.foot, most = Math.min(T.blade.len, o.H * T.blade.most);
    if (!B.whole()) return;
    for (let i = 0; i < T.old; i++) {
      const u = (i + 0.5) / T.old, az = i * 2.39996 + rnd(), r = foot * Math.sqrt(u), el = 1.45 - T.blade.lean * 1.1 * Math.sqrt(u) * (0.6 + 0.6 * rnd()), d = handDir(az, el), l = most * (0.45 + 0.65 * rnd());
      const c = mul(handMix(C.straw, C.thatch, 0.7 * rnd()), 0.72 + 0.3 * rnd()), t = 0.3 + 1.3 * rnd() * rnd();
      hair(B, walk([Math.cos(az) * r, 0.004, Math.sin(az) * r], d, [[l * 0.55, 2, 0.12, handDir(az - 1.5708, 0)], [l * 0.45, 3, t, handDir(az - 1.5708 + rnd() - 0.5, 0)]]), T.blade.wid, T.blade.wid * 0.35, () => handLit(c, 0.3), 0.35);
    }
    // The skirt: they hang off the tuft from a few centimetres up, reach the ground close by it and lie there at every angle across each other, most with a kink; one in twelve strays far out.
    for (let i = 0; i < T.mat; i++) {
      const az = i * 2.39996 + rnd(), l = most * (i % 12 ? 0.25 + 0.5 * rnd() : 0.7 + 0.3 * rnd()), r = foot * (0.6 + 0.55 * rnd()), h = 0.018 + 0.034 * rnd(), off = 2.1 * (rnd() - 0.5);
      const at = 2 + Math.floor(rnd() * 3), kink = (rnd() < 0.5 ? -1 : 1) * (rnd() < 0.65 ? 0.5 + 1.2 * rnd() : 0.2), c = mul(C.thatch, 0.55 + 0.5 * rnd()), pts = [];
      let p = [Math.cos(az) * r, 0, Math.sin(az) * r];
      for (let j = 0; j <= 5; j++) {
        pts.push([p[0], 0.003 + (j < 3 ? h * [1, 0.8, 0.25][j] : 0.009 * rnd()), p[2]]);
        p = add(p, mul(handDir(az + off * Math.min(1, 0.3 + j * 0.3) + (j >= at ? kink : 0), 0), l / 5));
      }
      hair(B, pts, T.blade.wid * 1.15, T.blade.wid * 0.6, () => handLit(c, 0.2), 0.2);
    }
  }

  // The needle and thread's head: a brush of spikelets on threads out of the swollen top sheath, whose blade goes on beside it.
  function brush(B, cp, az, rnd) {
    const T = G.T, S = G.S, C = G.colours(), q = handAlong(cp, 1), len = T.spike * (0.8 + 0.4 * rnd()) * S.out;
    // They lean outward and all somewhat one way, as wind leaves them.
    const to = unit(add(handDir(az + (rnd() - 0.5) * 1.2, -0.2), [0.5, 0, 0.35])), ax = handPath(q.at, q.dir, unit(add(q.dir, mul(to, T.nod * S.nod * (0.3 + 1.1 * rnd())))), len, B.n(6, 2), 1.2);
    const stalk = handMix(C.stalk, C.strawLow, S.tone);
    if (!B.whole()) {
      // What casts its shadow: a line and a few slivers, for light goes through a head.
      hair(B, ax, 0.0012, 0.0008, () => handLit(stalk, 0.3), 0.8);
      for (let j = 0; j < 6; j++) {
        const e = handAlong(ax, (j + 0.5) / 6), f = handRing(e.dir, j * 2.4, 0.25);
        handSliver(B.pig, add(e.at, mul(f.r, 0.008)), f.t, f.r, T.grain.len, 0.0016, 0, handLit(stalk, 0.4), handLit(stalk, 0.4));
        if (S.held > 0.5 && j % 2) hair(B, handPath(add(e.at, mul(f.r, 0.008)), f.t, unit(add(f.t, mul(to, 0.6))), 0.13, 2, 1), 0.0007, 0.0004, () => handLit(stalk, 0.4), 0.6);
      }
      return;
    }
    const fresh = S.tone < 0.4;
    boot(B, cp, fresh ? 0.58 : 0.42, fresh ? 1 : 0.74, (fresh ? 0.0022 : 0.0018) * (0.85 + 0.3 * rnd()), 0.13, rnd);
    // Fallen awns, caught in the sheaths and each other: rings of a centimetre or two.
    for (let i = 0; i < S.caught; i++) {
      if (rnd() < 0.25) continue;
      const e = handAlong(cp, 0.5 + 0.4 * rnd()), out = handRing(e.dir, rnd() * 6.283, 0.9 + 0.5 * rnd()), hub = unit(add(_hdCross(out.t, e.dir), mul(_hdPerp(out.t), rnd() - 0.5))), t = 5 + 6 * rnd(), v = mul(C.awnTip, 0.85 + 0.25 * rnd());
      hair(B, walk(e.at, out.t, [[0.01 + 0.02 * rnd(), 1, 0, hub], [0.05 + 0.045 * rnd(), steps(t), t * (rnd() < 0.5 ? -1 : 1), hub, 0.4]]), 0.0003, 0.0002, () => handLit(v, 0.4), 0, hub);
    }
    handTube(B.pig, ax, (k) => 0.00045 * (1 - 0.6 * k), 3, handLit(stalk, 0.2));
    const n = Math.round(T.count * (0.85 + 0.3 * rnd())), nodes = Math.ceil(n / 2.6), fan = T.fan * S.open * (0.5 + 0.9 * rnd());
    for (let j = 0; j < n; j++) {
      // Two or three thread stalks leave each joint; while it flowers the lowest joints are still in the sheath.
      const m = Math.floor(j / 2.6), k = Math.max(0, (m + 0.4 * rnd()) / nodes * (2 - S.out) - (1 - S.out)), e = handAlong(ax, k);
      const f = handRing(e.dir, j * 2.39996 + rnd() * 0.9, (0.12 + 0.3 * rnd()) * (0.35 + 0.65 * S.open)), s = 0.010 + 0.028 * rnd() * (1 - 0.5 * k);
      const foot = add(add(e.at, mul(f.t, s)), mul(to, 0.004 * S.nod * rnd()));
      const d = unit(add(add(f.t, mul(to, 0.25 * S.nod * rnd())), mul(f.r, fan * (rnd() - 0.3))));
      hair(B, [e.at, add(_hdLerp(e.at, foot, 0.5), mul(f.r, 0.0012)), foot], 0.0003, 0.0003, () => handLit(stalk, 0.3), 0.7);
      spikelet(B, foot, d, to, rnd);
    }
  }

  const KINDS = {
    'hesperostipa comata': {
      green: '#8d8f62', head: brush, stages: STAGES, foot: 0.075, spread: 0.21, tall: [0.62, 0.3], culms: [27, 24, 16], thick: 0.0008,
      blade: { n: 680, far: 80, len: 0.29, most: 0.42, wid: 0.0011, lean: 0.85, arch: 0.35, rows: 4, fat: 3 }, build: bunch, old: 160, mat: 330,
      stem: { n: 2, to: 0.42, len: 0.17, out: 0.3, uneven: 0.2, sheath: 0.14, wrap: 1.25, knee: 1.6 },
      thatch: 0, spike: 0.12, over: 1, fling: 0.4, nod: 0.75, count: 23, fan: 0.6, awn: thread,
      grain: { len: 0.0255, wid: 0.0018, seed: 0.0095, fat: 0.00055, gape: 0.1, anthers: 0.16, rows: [[0, 0.25], [0.1, 0.62], [0.27, 1], [0.45, 0.76], [0.62, 0.27], [1, 0]] },
      col: { culm: '#89944f', seed: '#bfae7a', dry: '#c2b89c', thatch: '#a89e8d', anther: '#e6b63e', sheath: '#9ba75f', collar: '#cdd09a', joint: '#6e6a3c', stalk: '#90963c', straw: '#d8c898',
             foot: '#8f9c26', body: '#d0ba50', tail: '#ebe4b8', awn: '#a3a04a', awnEnd: '#b3ae63', glint: '#dedba6', strawLow: '#c2a86a', husk: '#dcc3a4', huskTip: '#f3e4c8',
             coat: '#b38f3c', point: '#6e4420', awnLow: '#4a3a2c', awnTip: '#d9cda6' } },
  };
  // Through the year: as its kin's, until its seed has dropped; from then to the winter its empty glumes stand on their stems (`rest`).
  function stage(p, month) {
    const s = G.stage(p, month);
    return s === 'seed' && handPhase(month, p.fruit_start || p.bloom_end, p.fruit_end || p.bloom_end) > 1 ? 'rest' : s;
  }
  for (const key in KINDS) KINDS[key].stage = stage;

  HAND_MODELS['hesperostipa comata'] = G.model('hesperostipa comata', KINDS['hesperostipa comata']);
})();

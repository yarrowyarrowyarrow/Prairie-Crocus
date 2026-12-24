// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//

(function () {
  const G = globalThis.handGrass, add = _hdAdd, sub = _hdSub, mul = _hdMul, unit = _hdUnit;

  // What a stage does (15zb-grasses.js: `head`, `grow`, `open`, `nod`, `tone`, `anth`, `dry`), and here also: `out`, how much of the head has left its sheath; `held`, the
  // share of the seeds still in their glumes; `curl`, how far the awns have thrown their ends; `rings`, how many of them go right round (against 1); `caught`, fallen awns
  // held in a culm's sheaths; `part`, how far the two glumes stand open.
  const STAGES = {
    leaf:   { head: 0, grow: 0.55, open: 0, nod: 0, tone: 0, anth: 0, held: 0, curl: 0, rings: 1, caught: 0, part: 0, out: 0 },
    bud:    { head: 1, grow: 0.8, open: 0.3, nod: 0.3, tone: 0, anth: 0, held: 1, curl: 0, rings: 1, caught: 0, part: 0, out: 0.35 },
    flower: { head: 1, grow: 1, open: 1, nod: 0.8, tone: 0, anth: 1, held: 1, curl: 0, rings: 1, caught: 0, part: 0.1, out: 0.8 },
    late:   { head: 1, grow: 1, open: 0.9, nod: 1, tone: 0.45, anth: 0.1, held: 1, curl: 0.2, rings: 1, caught: 0, part: 0.3, out: 1 },
    seed:   { head: 1, grow: 1, open: 0.8, nod: 1.1, tone: 1, anth: 0, held: 0.85, curl: 1, rings: 0.9, caught: 0, part: 1, out: 1 },
    rest:   { head: 1, grow: 1, open: 0.7, nod: 1, tone: 1, anth: 0, held: 0.1, curl: 1, rings: 2, caught: 3, part: 1.3, out: 1 },
    dry:    { head: 1, grow: 1, open: 0.6, nod: 1.1, tone: 1, anth: 0, held: 0.03, curl: 1, rings: 2, caught: 1, part: 1.3, out: 1, dry: 1 },
  };

  // ── the pieces ──────────────────────────────────────────────────────────────
  // A colour along a list of them, `k` of the way.
  function ramp(list, k) {
    const f = Math.max(0, Math.min(1, k)) * (list.length - 1), i = Math.min(list.length - 2, Math.floor(f));
    return handMix(list[i], list[i + 1], f - i);
  }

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
  // The steps a turn of `t` radians takes to look round: no corner over 17 degrees.
  const steps = (t, least) => Math.max(least, Math.ceil(Math.abs(t) / 0.3));

  // An awn, a stalk or a dead blade: a ribbon along `pts` from `w0` wide to `w1`, one colour across, paint(how far along, which point) along it: from two metres it is a fifth of a
  // pixel wide, and two colours across it came out as black and blue specks. A straight one turns `turn` radians a step (or as `turn` says for each point), so that some of it
  // faces every side; one thrown in a ring about `hub` lies askew to the ring's plane, so that it is seen both across it and along it.
  function hair(B, pts, w0, w1, paint, turn, hub) {
    const part = B.pig, base = part.pos.length / 3, n = pts.length;
    let side = null;
    for (let i = 0; i < n; i++) {
      const tg = unit(sub(pts[Math.min(n - 1, i + 1)], pts[Math.max(0, i - 1)])), k = i / (n - 1), a = typeof turn === 'function' ? turn(i) : turn * i;
      if (hub) side = unit(add(_hdCross(hub, tg), mul(hub, 0.9)));
      side = side ? unit(sub(side, mul(tg, _hdDot(side, tg)))) : _hdPerp(tg);
      const s = mul(a ? _hdTurn(side, tg, a) : side, (typeof w1 === 'function' ? w1(k) : w0 + (w1 - w0) * k) * 0.5), c = paint(k, i);
      _hdVert(part, add(pts[i], s), c, 9, 0);
      _hdVert(part, sub(pts[i], s), c, 9, 0);
    }
    for (let i = 0; i < n - 1; i++) { const a = base + i * 2; part.idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); }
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

  // ── the awns ────────────────────────────────────────────────────────────────
  // Each from the seed's top `o` along `d`; `to`: the way this head streams; `out`: away from its axis.

  // Needle and thread's: fine and long. Fresh, it streams with the rest of its head; ripe, its lower third stays straight and dark, and past a knee its long end is thrown
  // out: some nearly straight, half in an arc or a crook, the rest right round in rings that close toward their tip.
  function thread(B, o, d, to, out, rnd) {
    const T = G.T, S = G.S, C = G.colours(), L = T.long * (0.75 + 0.5 * rnd()), v = 0.85 + 0.3 * rnd();
    const low = handMix(C.awn, C.awnLow, S.tone), end = handMix(C.awnEnd, C.awnTip, S.tone), paint = (k) => handLit(mul(ramp([low, handMix(low, end, 0.55), end, end], k), v), 0.4);
    const way = unit(add(to, [0.9 * (rnd() - 0.5), 0.9 * (rnd() - 0.5), 0.9 * (rnd() - 0.5)])), over = _hdCross(d, way), hang = _hdLen(over) > 1e-3 ? unit(over) : _hdPerp(d);
    if (S.curl < 0.5) {
      hair(B, walk(o, d, [[L * 0.4, 2, 0.1 * rnd(), hang], [L * 0.6, 4, 0.1 + 0.5 * rnd() + S.curl * 2 * rnd(), hang]]), 0.0004, 0.0002, paint, 0.3);
      return;
    }
    const hub = unit(add(_hdTurn(_hdPerp(d), d, rnd() * 6.283), mul(d, 0.5 * (rnd() - 0.5)))), q = rnd() / S.rings, t = q < 0.28 ? 6 + 3 * rnd() : q < 0.75 ? 2 + 2.6 * rnd() : 0.4 + 0.9 * rnd();
    hair(B, walk(o, d, [[L * 0.3, 2, 0.1, hub], [L * 0.7, steps(t, 6), t, unit(add(hub, mul(d, 0.12))), 0.65]]), 0.0004, 0.0002, paint, 0, hub);
  }

  // The other two's: stiff, and bent twice when ripe. A twisted foot up beside the head, a bend, a short piece, a sharper bend outward, and from there dead straight. T.long, its length;
  // T.legs, the share of it before, between and after the bends; T.bends, how far each turns; T.rope, how long one turn of its two strands is where they are to be seen.
  function kneed(B, o, d, to, out, rnd) {
    const T = G.T, S = G.S, C = G.colours(), L = T.long * (0.84 + 0.32 * rnd()), v = 0.88 + 0.24 * rnd(), [w0, w1] = T.awnWide;
    const low = handMix(C.awn, C.awnLow, S.tone), pale = handMix(low, handMix(C.awn, C.strand, S.tone), 0.8), end = handMix(C.awnEnd, C.awnTip, S.tone);
    const hub = unit(_hdTurn(_hdCross(d, unit(add(out, mul(to, 0.3)))), d, 1.6 * (rnd() - 0.5))), bent = S.curl > 0.5 && rnd() < 0.88 ? 1 : 0.12 * rnd();
    const b0 = T.bends[0] * bent * (0.7 + 0.6 * rnd()), b1 = T.bends[1] * bent * (0.75 + 0.45 * rnd()), [l0, l1, l2] = T.legs;
    const rope = S.tone > 0.3 && T.rope, n0 = rope ? Math.round(L * l0 / rope * 2) : 2, n1 = rope ? Math.round(L * l1 / rope * 2) : 1, k0 = bent > 0.5 ? steps(b0, 2) : 1, k1 = bent > 0.5 ? steps(b1, 3) : 1;
    const pts = walk(o, d, [[L * l0, n0, 0.08 * rnd(), hub], [L * 0.04, k0, b0, hub], [L * l1, n1, 0, hub], [L * 0.05, k1, b1, hub], [L * l2, 2, 0.04 * rnd(), hub]]), twisted = rope ? n0 + k0 + n1 : 0, all = pts.length - 1;
    // Its strands are seen as light and dark by turns; past the second bend it is one colour.
    hair(B, pts, w0, (k) => (k * all <= twisted ? w0 : w0 + (w1 - w0) * (k * all - twisted) / Math.max(1, all - twisted)),
         (k, i) => handLit(mul(i <= twisted ? (i % 2 ? pale : low) : rope ? handMix(low, end, 0.5 + 0.5 * k) : ramp([low, C.strand && S.tone > 0.3 ? C.strand : low, end], k), v), 0.35),
         (i) => (i <= twisted ? 1.2 * i : 1.2 * twisted + 0.5 * (i - twisted)));
  }

  // ── a spikelet ──────────────────────────────────────────────────────────────
  // Two glumes round one sharp seed, and the seed's awn. T.grain: how long and wide a glume is and its outline by `rows`; `tones`, how far up it is its foot's colour and
  // then its body's, before its tail's; `edge`, how pale its margins are; `seed` how long and `fat` how thick the seed, `body` its outline, `show` how much of it comes
  // through the ripe paper; `gape`, how wide the glumes can stand open; `anthers`, the share of its spikelets that hang them at once, each `anther` long.
  function spikelet(B, o, d, to, out, rnd) {
    const T = G.T, S = G.S, C = G.colours(), g = T.grain, L = g.len * (0.88 + 0.24 * rnd()), s0 = _hdTurn(_hdPerp(d), d, rnd() * 6.283);
    const v = 0.88 + 0.24 * rnd(), held = rnd() < S.held, gape = 0.012 + g.gape * S.part * (0.15 + 1.5 * rnd() * rnd()), body = C.flush ? handMix(C.body, C.flush, 0.8 * rnd()) : C.body;
    const coat = handMix(C.body, C.coat, S.tone), sharp = handMix(C.body, C.point, S.tone);
    // Fresh, a green foot, its body's colour and a pale tail; ripe, paper, the seed's colour coming through it.
    const paint = (i, e) => {
      const k = g.rows[i][0], fresh = handMix(k < g.tones[0] ? C.foot : k < g.tones[1] ? handMix(body, C.foot, e ? 0 : 0.15) : C.tail, C.tail, e ? g.edge : 0);
      const ripe = handMix(k < 0.05 ? C.strawLow : k < 0.6 ? C.husk : C.huskTip, C.coat, held && k > 0.05 && k * L < g.seed ? (e ? 0.3 : 1) * g.show : 0);
      return handLit(mul(S.dry ? handMix(ripe, C.dry, 0.6) : handMix(fresh, ripe, S.tone), v), 0.55);
    };
    for (const e of [1, -1]) {
      const n = mul(s0, e);
      husk(B, o, unit(add(d, mul(n, gape))), n, L * (e > 0 ? 1 : 0.9), g.wid, g.rows, 0.08 * S.part, paint);
    }
    // In flower: three anthers hanging out of it, and two white plumes.
    if (rnd() < g.anthers * S.anth) for (let i = 0; i < 5; i++) {
      const c = i < 3 ? C.anther : C.plume;
      G.scale(B, add(o, add(mul(d, L * (0.4 + 0.03 * i)), mul(s0, 0.0009))), unit([0.8 * (rnd() - 0.5), i < 3 ? -1 : 0.6 * (rnd() - 0.6), 0.8 * (rnd() - 0.5)]), s0, i < 3 ? g.anther : g.anther * 0.55, g.anther * 0.17, c, c, 0, 0.6);
    }
    if (!held) return;
    if (S.tone > 0.3) {
      handLathe(B.pig, o, d, g.body.map(([k, r]) => [g.seed * k, g.fat * r]), g.sides || 4, (k) => handLit(k < 0.2 ? sharp : coat, 0.2));
      // The porcupine's: gold bristles up its lower third.
      for (let i = 0; i < (g.bristles || 0); i++) {
        const f = handRing(d, i * 2.4, 0.25 + 0.2 * rnd());
        handSliver(B.pig, add(add(o, mul(d, g.seed * (0.16 + 0.26 * rnd()))), mul(f.r, g.fat * 0.6)), f.t, _hdCross(f.r, f.t), 0.0026, 0.0005, 0, handLit(C.bristle, 0.5), handLit(C.bristle, 0.6));
      }
    }
    T.awn(B, add(o, mul(d, g.seed)), d, to, out, rnd);
  }

  // Spikelets up one line `ax` (a head's axis, or a branch of it), `n` of them, `per` to a joint, each on a stalk of its own: T.stalk [the shortest, how much longer the longest], T.splay [how
  // far the least and the most of them lean off the axis]. While it flowers the lowest joints are still in the sheath.
  function sprig(B, ax, n, to, rnd) {
    const T = G.T, S = G.S, C = G.colours(), stalk = handMix(C.stalk, C.strawLow, S.tone), joints = Math.ceil(n / T.per), fan = T.fan * S.open * (0.5 + 0.9 * rnd()), spin = rnd() * 6.283;
    handTube(B.pig, ax, (k) => T.axis * (1 - 0.6 * k), 3, handLit(stalk, 0.2));
    for (let j = 0; j < n; j++) {
      const k = Math.max(0, (Math.floor(j / T.per) + 0.4 * rnd()) / joints * (2 - S.out) - (1 - S.out)), e = handAlong(ax, k);
      const f = handRing(e.dir, spin + j * 2.39996 + rnd() * 0.9, (T.splay[0] + (T.splay[1] - T.splay[0]) * rnd()) * (0.35 + 0.65 * S.open)), s = T.stalk[0] + T.stalk[1] * rnd() * (1 - 0.5 * k);
      const foot = add(add(e.at, mul(f.t, s)), mul(to, 0.15 * s * S.nod * rnd()));
      const d = unit(add(add(f.t, mul(to, T.sweep * S.nod * rnd())), mul(f.r, fan * (rnd() - 0.3))));
      hair(B, s > 0.008 ? [e.at, add(_hdLerp(e.at, foot, 0.5), mul(f.r, 0.0012)), foot] : [e.at, foot], 0.0003, 0.0003, () => handLit(stalk, 0.3), 0.7);
      spikelet(B, foot, d, to, f.r, rnd);
    }
  }

  // ── the head and the leaf it comes out of ───────────────────────────────────
  // The top leaf: its foot rolled round the culm from `a` to `b` of the way up `cp`, swollen (`fat`, its radius) while it holds the head and standing open once it has
  // dried; and its blade, `long`, which goes on nearly as the culm does.
  function boot(B, cp, a, b, fat, long, rnd) {
    const T = G.T, S = G.S, C = G.colours(), at = (k) => handAlong(cp, a + (b - a) * k), end = at(1), thin = T.thick * 0.85;
    const skin = handMix(C.sheath, S.dry ? C.dry : C.straw, S.tone), pale = handMix(C.collar, skin, S.tone);
    if (S.held > 0.5) {
      const line = [0, 0.3, 0.65, 0.93, 1].map((k) => at(k).at), wide = [1.2 * thin, thin + (fat - thin) * 0.25, fat * 0.85, fat, fat * 0.6];
      pipe(B, line, (i) => wide[i], 8, (k, j) => handLit(mul(handMix(skin, pale, k > 0.9 ? 0.9 : 0.25), j % 2 ? 1.05 : 0.95), 0.35));
    } else {
      const f = handRing(at(0).dir, rnd() * 6.283, 0);
      handSheet(B.pig, at(0).at, f.t, f.r, { len: _hdLen(sub(end.at, at(0).at)), wid: fat * 2.8, rows: 4, cols: 3, cup: 1.4, bend: [0, 0.12 * (rnd() - 0.5)], twist: (x) => 0.8 * x,
                                            profile: (x) => (x < 0.25 ? 0.4 + 2.4 * x : 1 - 0.3 * x), col: (x, u) => handLit(mul(skin, 0.86 + 0.16 * x + 0.1 * Math.abs(u)), 0.5) });
    }
    const turn = rnd() * 6.283, d = unit(add(end.dir, mul(_hdTurn(_hdPerp(end.dir), end.dir, turn), 0.14 + 0.22 * rnd() + 0.3 * S.tone)));
    handSheet(B.leaf, end.at, d, _hdTurn(_hdPerp(d), d, turn), { len: long * (0.7 + 0.6 * rnd()), wid: 0.0022, rows: 5, cols: 1, bend: [0, -0.15 - 0.4 * rnd() - 0.5 * S.tone], twist: (x) => x, uv: 'par',
                          profile: (x) => (x < 0.45 ? 1 : Math.pow((1 - x) / 0.55, 0.8)), col: (x) => [0.98, 1.02, 0.9 + 0.1 * x] });
  }

  // A head, from its culm `cp`: its axis, leaning over a little; the leaf it comes out of; and its spikelets. All of a plant's lean outward and somewhat one way, as wind leaves them.
  function head(B, cp, az, rnd) {
    const T = G.T, S = G.S, C = G.colours(), q = handAlong(cp, 1), len = T.spike * (0.8 + 0.4 * rnd()) * S.out;
    const to = unit(add(handDir(az + (rnd() - 0.5) * 1.2, -0.2), [0.5, 0, 0.35])), ax = handPath(q.at, q.dir, unit(add(q.dir, mul(to, T.nod * S.nod * (0.3 + 1.1 * rnd())))), len, B.n(6, 2), 1.2);
    if (!B.whole()) {
      // What casts its shadow: a line and a few slivers, for light goes through a head.
      const c = handLit(handMix(C.stalk, C.strawLow, S.tone), 0.4);
      hair(B, ax, 0.0012, 0.0008, () => c, 0.8);
      for (let j = 0; j < 6; j++) {
        const e = handAlong(ax, (j + 0.5) / 6), f = handRing(e.dir, j * 2.4, T.splay[1] * 0.6), at = add(e.at, mul(f.r, T.stalk[0] * 0.8));
        handSliver(B.pig, at, f.t, f.r, T.grain.len, 0.0016, 0, c, c);
        if (S.held > 0.5 && j % 2) hair(B, handPath(at, f.t, unit(add(f.t, mul(to, 0.6 * T.sweep))), T.grain.seed + T.long * 0.9, 2, 1), 0.0007, 0.0004, () => c, 0.6);
      }
      return;
    }
    const fresh = S.tone < 0.4, st = T.boot;
    boot(B, cp, fresh ? st.a : st.a - 0.16, fresh ? 1 : 0.74, st.fat * (fresh ? 1 : 0.82) * (0.85 + 0.3 * rnd()), st.long, rnd);
    // Fallen awns of the needle and thread, caught in the sheaths and each other: rings of a centimetre or two.
    for (let i = 0; i < (T.catches ? S.caught : 0); i++) {
      if (rnd() < 0.25) continue;
      const e = handAlong(cp, 0.5 + 0.4 * rnd()), out = handRing(e.dir, rnd() * 6.283, 0.9 + 0.5 * rnd()), hub = unit(add(_hdCross(out.t, e.dir), mul(_hdPerp(out.t), rnd() - 0.5))), t = 5 + 6 * rnd(), v = mul(C.awnTip, 0.85 + 0.25 * rnd());
      hair(B, walk(e.at, out.t, [[0.01 + 0.02 * rnd(), 1, 0, hub], [0.05 + 0.045 * rnd(), steps(t, 6), t * (rnd() < 0.5 ? -1 : 1), hub, 0.4]]), 0.0003, 0.0002, () => handLit(v, 0.4), 0, hub);
    }
    sprig(B, ax, Math.round(T.count * (0.85 + 0.3 * rnd())), to, rnd);
  }

  // A bunch of these: the shared body, and what last year left: straw blades standing and curling among the green (`old`), and a skirt of grey ones about its foot (`mat`).
  function bunch(B, o) {
    G.build(B, o);
    const T = G.T, C = G.colours(), rnd = o.rnd, foot = o.W * T.foot, most = Math.min(T.blade.len, o.H * T.blade.most);
    if (!B.whole()) return;
    for (let i = 0; i < T.old; i++) {
      const u = (i + 0.5) / T.old, az = i * 2.39996 + rnd(), r = foot * Math.sqrt(u), el = 1.45 - T.blade.lean * 1.1 * Math.sqrt(u) * (0.6 + 0.6 * rnd()), d = handDir(az, el), l = most * (0.45 + 0.65 * rnd());
      const c = mul(handMix(C.straw, C.thatch, 0.7 * rnd()), 0.85 + 0.3 * rnd()), t = 0.2 + 1.2 * rnd() * rnd();
      hair(B, walk([Math.cos(az) * r, 0.004, Math.sin(az) * r], d, [[l * 0.55, 2, 0.12, handDir(az - 1.5708, 0)], [l * 0.45, 4, t, handDir(az - 1.5708 + rnd() - 0.5, 0)]]).map((q) => [q[0], Math.max(0.003, q[1]), q[2]]),
           T.blade.wid, T.blade.wid * 0.35, () => handLit(c, 0.3), 0.35);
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

  // Through the year: as its kin's, but the two that flower in spring (`early`) show no head before it: it is in its sheath, down among the leaves. And once the seed has dropped the
  // empty glumes stand on their stems until the winter (`rest`).
  const year = (early) => (p, month) => {
    const s = G.stage(p, month);
    if (s === 'bud' && early) return 'leaf';
    return s === 'seed' && handPhase(month, p.fruit_start || p.bloom_end, p.fruit_end || p.bloom_end) > 1 ? 'rest' : s;
  };

  const KINDS = {
    'hesperostipa comata': {
      green: '#9a9b7c', head: head, build: bunch, stages: STAGES, stage: year(true), foot: 0.085, spread: 0.21, tall: [0.62, 0.3], culms: [25, 22, 16], thick: 0.00095,
      blade: { n: 640, far: 80, len: 0.29, most: 0.42, wid: 0.0011, lean: 0.85, arch: 0.35, rows: 4, fat: 3 }, old: 270, mat: 330, thatch: 0,
      stem: { n: 2, to: 0.42, len: 0.17, out: 0.3, uneven: 0.2, sheath: 0.14, wrap: 1.25, knee: 1.6 }, boot: { a: 0.58, fat: 0.0022, long: 0.13 },
      spike: 0.12, over: 1, fling: 0.4, nod: 0.75, count: 22, per: 2.6, axis: 0.00045, stalk: [0.01, 0.028], splay: [0.12, 0.42], fan: 0.6, sweep: 0.25, awn: thread, long: 0.138, catches: true,
      grain: { len: 0.0255, wid: 0.0017, rows: [[0, 0.25], [0.1, 0.62], [0.27, 1], [0.45, 0.76], [0.62, 0.27], [1, 0]], tones: [0.15, 0.5], edge: 0.2, seed: 0.0095, fat: 0.00055,
               body: [[0, 0], [0.55, 1], [1, 0.45]], show: 0.2, gape: 0.12, anthers: 0.16, anther: 0.0046 },
      col: { culm: '#939a66', seed: '#bfae7a', dry: '#c2b89c', thatch: '#a39d93', straw: '#d8c898', sheath: '#a3ad72', collar: '#cfd2a4', joint: '#6e6a3c', stalk: '#90963c',
             foot: '#869a1c', body: '#d0ba50', tail: '#ebe4b8', awn: '#b0ad58', awnEnd: '#cfcb8c', anther: '#e6b63e', plume: '#f4f2ea',
             strawLow: '#c4a878', husk: '#e4cfbc', huskTip: '#f6ece0', coat: '#b38f3c', point: '#6e4420', awnLow: '#665344', awnTip: '#d9cda6' } },
    'hesperostipa curtiseta': {
      green: '#a3a273', head: head, build: bunch, stages: STAGES, stage: year(true), foot: 0.1, spread: 0.2, tall: [0.7, 0.25], culms: [19, 16, 14], thick: 0.001,
      blade: { n: 190, far: 60, len: 0.36, most: 0.5, wid: 0.0023, lean: 1, arch: 0.8, rows: 6, fat: 2 }, old: 80, mat: 170, thatch: 0,
      stem: { n: 3, to: 0.5, len: 0.2, out: 0.35, uneven: 0.15, sheath: 0.15, wrap: 1.2, knee: 1.5 }, boot: { a: 0.64, fat: 0.0017, long: 0.12 },
      spike: 0.082, over: 1, fling: 0.4, nod: 0.3, count: 10, per: 1.5, axis: 0.0005, stalk: [0.003, 0.01], splay: [0.03, 0.12], fan: 0.1, sweep: 0.08, awn: kneed, long: 0.072,
      legs: [0.4, 0.1, 0.41], bends: [0.65, 1.65], rope: 0.0018, awnWide: [0.0006, 0.0002],
      grain: { len: 0.029, wid: 0.0033, rows: [[0, 0.2], [0.08, 0.65], [0.24, 1], [0.5, 0.74], [0.76, 0.32], [1, 0]], tones: [0.12, 0.55], edge: 0.35, seed: 0.0145, fat: 0.0008, sides: 5,
               body: [[0, 0], [0.22, 0.35], [0.45, 1], [0.85, 0.95], [1, 0.5]], bristles: 6, show: 0.25, gape: 0.09, anthers: 0.2, anther: 0.0045 },
      col: { culm: '#a3a868', seed: '#d8c999', dry: '#cdc2a2', thatch: '#aca18a', straw: '#dccb94', sheath: '#a9b073', collar: '#d3d3a2', joint: '#7c6a3e', stalk: '#a3a758',
             foot: '#93a34a', body: '#c2c077', tail: '#eae7c6', awn: '#a7a65a', awnEnd: '#c3bd80', anther: '#e6b63e', plume: '#f4f2ea',
             strawLow: '#d9bd98', husk: '#ede0c4', huskTip: '#f3efdf', coat: '#c58443', point: '#5e3f2b', bristle: '#ecc98c', awnLow: '#5c4631', strand: '#c4ae88', awnTip: '#e6d5a6' } },
  };

  HAND_MODELS['hesperostipa comata'] = G.model('hesperostipa comata', KINDS['hesperostipa comata']);
  HAND_MODELS['hesperostipa curtiseta'] = G.model('hesperostipa curtiseta', KINDS['hesperostipa curtiseta']);
})();

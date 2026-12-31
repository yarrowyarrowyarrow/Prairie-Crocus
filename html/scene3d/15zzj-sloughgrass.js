// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── Slough grass and June grass, made by hand (V4.88) ────────────────────────
//
// Two grasses on the shared grass kit (`handGrass`, 15zb-grasses.js), no kin of each other: each has a dense narrow head of
// its own here. The owner has reviewed neither. The numbers are iNaturalist photo ids; what no photograph settles is called an
// estimate.
//
//   * **Slough grass** (*Beckmannia syzigachne*, `coins`): a bunch of stout, soft, leafy culms (288770433, 526478329), ten with
//     a head, blades 8 to 13 mm wide all the way up them. The head is a column of short spikes, each two rows of flat round
//     coins stacked along the outer side of a thread (359424452, 8041561): 13 to 22 coins of 3 mm to a spike, a millimetre apart.
//     A coin is one spikelet, two blown-up husks that meet in a pale line, with a small beak (538171449). Most heads
//     are close columns 12 to 18 cm long (218321307, 701757353), here one in five loose, its spikes apart (319821330). In
//     flower a pale yellow anther hangs from some of the coins (538171449). By August the coins are straw from the top down and
//     two in five of the lower blades are straw beside heads still green (8041561).
//   * **June grass** (*Koeleria macrantha*, `plait`): 22 thin, nearly bare stems (692235555 shows 22 to 24), stood close together
//     and no two of a height, far above a dense tuft of 2 mm blue-green blades that arch to the ground (288271030). Its head is two things in a
//     year. Open, in June, a soft lobed plume 15 to 22 mm through that tapers to one point (354120245, 354120251, 405633514): short
//     straight branches 50 to 60 degrees off the axis, crowded with shining spikelets of 4.5 mm, gold-green with silver edges
//     (410810330), 130 to 220 to a head. Shut, from July, a plait 4 to 7 mm through, straw (488264046, 89484825), and grey-white
//     in December (455733484).
//
// Estimates: slough grass's spring and winter and June grass's spring, which no photograph shows.
//
(function () {
  const G = globalThis.handGrass, add = _hdAdd, sub = _hdSub, mul = _hdMul, unit = _hdUnit;
  const held = (x) => Math.max(0, Math.min(1, x));

  // ── slough grass ──────────────────────────────────────────────────────────
  // One coin: a spikelet, two blown-up husks with a pale line between them, from its foot at `o` out along `d`, lying across `a` (the way the pile rises). `r`: its
  // radius, `h`: half its thickness. Each husk has corners of its own, so that the line between the two stays a line; its corners are [out along d, to its side,
  // up a], the first and last on the line, `in` those of the husk toward the other row, seen broad from in front, `out` those of the one that makes the spike's edge.
  // CAP: only what shows of a coin in a close head, whose back is against the axis. FAN: the whole husk, about its fullest place, for a head that is seen
  // through. `e`: which side the outer husk is on.
  const CAP = { in: [[1.95, 0, 0.55], [1.35, 0.42, 1.04], [1, 0.95, 0.44], [1, 0.95, -0.44], [1.35, 0.42, -1.04], [1.95, 0, -0.55]],
                out: [[1.95, 0, 0.55], [1.42, 0.62, 1.02], [1.28, 1.02, 0.42], [1.28, 1.02, -0.42], [1.42, 0.62, -1.02], [1.95, 0, -0.55]] };
  const FAN = { in: [[1.92, 0, 0.55], [1.4, 0.5, 1.02], [0.5, 0.84, 0.55], [0.5, 0.84, -0.55], [1.4, 0.5, -1.02], [1.92, 0, -0.55], [1.42, 0.97, 0]],
                out: [[1.92, 0, 0.55], [1.5, 0.74, 0.95], [0.45, 0.8, 0.55], [0.45, 0.8, -0.55], [1.5, 0.74, -0.95], [1.92, 0, -0.55], [1.42, 1, 0]] };
  const CAPS = [[0, 1, 2], [0, 2, 3], [0, 3, 5], [5, 3, 4]], FANS = [[6, 0, 1], [6, 1, 2], [6, 2, 3], [6, 3, 4], [6, 4, 5], [6, 5, 0]];
  function coin(B, o, d, a, r, h, c, e, full) {
    const part = B.pig, w = _hdCross(a, d), tint = [c.line, c.top, c.end, c.end, c.under, c.line, c.mid];
    for (const s of [1, -1]) {
      const at = part.pos.length / 3;
      (full ? FAN : CAP)[s === e ? 'out' : 'in'].forEach(([x, y, z], i) => _hdVert(part, add(o, add(mul(d, x * r), add(mul(w, y * s * r), mul(a, z * h)))), tint[i], 9, 0));
      for (const [i, j, k] of full ? FANS : CAPS) part.idx.push(at + i, at + (s > 0 ? k : j), at + (s > 0 ? j : k));
    }
    // The papery point where the husks part: it lies up the line between them and stands out past it, and is turned half to the side so that both ways show it.
    const t = unit(add(mul(d, 0.6), mul(a, 0.8)));
    handSliver(part, add(o, add(mul(d, 1.93 * r), mul(a, -0.5 * h))), t, unit(add(w, mul(_hdCross(t, w), 0.6))), 0.0011, 0.0004, 0, c.tip, c.tip);
  }

  // The coin at a spike's end, which nothing lies over: the whole disc, both its faces, each of two puffed halves. EDGE: a half's outline, from the tip round to the foot.
  const EDGE = [[2, 0, 0.35], [1.72, 0.7, 0], [1, 1, 0], [0.28, 0.7, 0], [0, 0, 0]];
  function disc(B, o, d, a, r, h, c) {
    const part = B.pig, w = _hdCross(a, d), put = (x, y, z, rgb) => _hdVert(part, add(o, add(mul(d, x * r), add(mul(w, y * r), mul(a, z * h)))), rgb, 9, 0);
    for (const f of [1, -1]) for (const s of [1, -1]) {
      const at = part.pos.length / 3;
      put(1.05, 0.5 * s, f, c.mid);
      EDGE.forEach(([x, y, z], i) => put(x, y * s, z * f, i === 0 || i === 4 ? c.line : c.end));
      for (let i = 0; i < 5; i++) { const p = at + 1 + i, q = at + 1 + (i + 1) % 5; part.idx.push(at, s * f > 0 ? q : p, s * f > 0 ? p : q); }
    }
    handSliver(part, add(o, mul(d, 1.9 * r)), d, w, 0.0008, 0.0005, 0, c.tip, c.tip);
  }

  // A spike's coins in their colours: green, then straw from the end of the head down (218321307), `tone` how far gone this spike is.
  function paint(tone, v) {
    const C = G.colours(), S = G.S, of = (fresh, ripe, k, lit) => handLit(mul(S.dry ? handMix(ripe, C.dry, 0.75) : handMix(fresh, ripe, tone), v * k), lit);
    return { mid: of(C.h1, C.seedTop, 1, 0.4), top: of(handMix(C.h0, C.h1, 0.5), C.seedTop, 1, 0.45), under: of(C.h0, C.seed, 0.72, 0.4), end: of(C.h0, C.seed, 1, 0.45),
             line: of(handMix(C.h0, C.h2, 0.35), handMix(C.seed, C.seedTop, 0.6), 1, 0.45), tip: of(C.h2, C.seedTop, 1.08, 0.6) };
  }

  // A spike: a thread from `o` along `d` with `n` pairs of coins in two rows, all on its side toward `out` and leaning up it, and one more, steeper, at its end.
  // `full`: its coins whole.
  function spike(B, o, d, out, n, tone, full, rnd) {
    const S = G.S, C = G.colours(), g = G.T.coin, len = (n + 0.7) * g.pile, s0 = _hdCross(d, out);
    const line = handPath(o, d, unit(add(d, add(mul(out, 0.4 * (rnd() - 0.4)), mul(s0, 0.3 * (rnd() - 0.5))))), len, full ? 3 : 2, 1);
    G.thread(B, line, 0.0005, S.dry ? C.dry : handMix(C.axis, C.seed, tone), 0, s0);
    for (let i = 0; i <= n; i++) for (const e of i < n ? [-1, 1] : [1]) {
      if (rnd() < S.shed) continue;
      const k = (i + (e > 0 && i < n ? 0.5 : 0) + 0.2) / (n + 0.7), q = handAlong(line, k), t = q.dir, u = unit(sub(out, mul(t, _hdDot(out, t)))), s = _hdCross(t, u), last = i === n;
      // Its row's way out, and how far it leans up the spike: more and more toward the end.
      const be = last ? 0.1 : 0.58 + 0.12 * (rnd() - 0.5), up = last ? 0.95 : 0.34 + 0.5 * Math.pow(k, 4) + 0.14 * (rnd() - 0.5), f = add(mul(u, Math.cos(be)), mul(s, e * Math.sin(be)));
      const dd = add(mul(f, Math.cos(up)), mul(t, Math.sin(up))), a = sub(mul(t, Math.cos(up)), mul(f, Math.sin(up)));
      const r = g.r * (0.94 + 0.12 * rnd()) * (1 - 0.12 * Math.pow(k, 3)), c = paint(tone, (last ? 0.84 : 0.92) + 0.16 * rnd());
      if (last) c.tip = c.line = c.mid;                      // (its last coin is a coin like the rest, not a pale cap)
      if (last) disc(B, q.at, dd, a, r, g.h, c); else coin(B, q.at, dd, a, r, g.h * (0.94 + 0.12 * rnd()), c, -e, full);
      if (rnd() < g.anthers * S.anth) {
        // Its anthers, pale yellow, a pair spread from where the husks part.
        const from = add(q.at, mul(dd, 2 * r));
        for (const j of [-1, 1]) handSliver(B.pig, from, unit(add(mul(dd, 0.5), add(mul(s, j * (0.4 + 0.5 * rnd())), [0, -0.9 * rnd(), 0]))), a, 0.0012, 0.0005, 1, handLit(C.anther, 0.5), handLit(C.anther, 0.5));
      }
    }
  }

  // Spikes up a line by turns to its left and right, `wide` round it from the way `face`, from `k0` of the way up to its end; `gap` from one to the next at the foot (m),
  // `gap1` at the top; `lean` off the line.
  function ranks(B, line, len, face, wide, k0, gap, gap1, lean, pairs, tone, full, rnd) {
    let k = k0, j = 0;
    while (k < 0.965) {
      const p = handAlong(line, k), side = face + (j % 2 ? wide : -wide) + (rnd() - 0.5) * (full ? 1 : 0.8), f = handRing(p.dir, side, lean * (1.2 - 0.6 * k) * (0.7 + 0.6 * rnd()));
      spike(B, add(p.at, mul(f.r, 0.0004)), f.t, unit(sub(f.r, mul(f.t, _hdDot(f.r, f.t)))), Math.round(pairs * (1.12 - 0.25 * k) * (0.88 + 0.24 * rnd())), tone(k), full, rnd);
      k += (gap + (gap1 - gap) * k) * (0.8 + 0.4 * rnd()) / len; j++;
    }
    const e = handAlong(line, 0.965), f = handRing(e.dir, face + rnd(), 0);
    spike(B, e.at, e.dir, f.r, Math.round(pairs * 1.1), tone(1), full, rnd);
  }

  // The head. Most are a close ridged column: spikes pressed to the axis in two ranks and over one another, and on its lower half branches that are columns of their own.
  // One in four or so stands open, its spikes off the axis and apart (288770433, 538171449).
  function coins(B, cp, az, rnd) {
    const T = G.T, S = G.S, C = G.colours(), q = handAlong(cp, 1), loose = rnd() < T.loose, len = T.spike * (0.78 + 0.42 * rnd()) * (0.55 + 0.45 * S.grow);
    const line = handPath(q.at, q.dir, unit(add(q.dir, mul(handDir(az + rnd() - 0.5, -0.3), 0.35 * rnd() * S.nod))), len, B.n(12, 3), 1.3), face = rnd() * 6.283;
    if (!B.whole()) {
      handTube(B.pig, line, (k) => (loose ? 0.0012 : 0.0036) * (1 - 0.5 * k), 3, handLit(G.aged(C.h0), 0.3));
      for (let j = 0; j < (loose ? 9 : 0); j++) {
        const p = handAlong(line, 0.06 + 0.1 * j), f = handRing(p.dir, face + j * 3.1416, 0.6);
        handKite(B.pig, p.at, f.t, _hdCross(f.t, f.r), 0.014 - 0.0007 * j, 0.0045, 0.5, handLit(G.aged(C.h0), 0.4), handLit(G.aged(C.h1), 0.4));
      }
      return;
    }
    const v = 0.12 * (rnd() - 0.5), tone = (k) => held(S.tone * (0.35 + 1.05 * k) + (S.tone ? v + 0.16 * (rnd() - 0.5) : 0));
    const green = (k) => handLit(S.dry ? C.dry : handMix(C.axis, C.seed, held(S.tone * (0.3 + 0.7 * k))), 0.2), full = loose || !!S.dry;
    const bent = line.map((p, i) => (i && i < line.length - 1 ? add(p, mul(handRing(q.dir, face + i * 3.1416, 0).r, 0.0005)) : p));
    handTube(B.pig, bent, (k) => 0.00055 - 0.0003 * k, 4, green);
    if (loose) { ranks(B, bent, len, face, 1.57, 0.02, 0.0105, 0.005, 0.2 + 0.18 * S.open, 8, tone, true, rnd); return; }
    const m = 2 + Math.floor(2.6 * rnd() * len / T.spike);
    for (let i = 0; i < m; i++) {
      const p = handAlong(bent, 0.02 + 0.42 * i / m), way = face + i * 2.4 + 0.6 * (rnd() - 0.5), f = handRing(p.dir, way, 0.2 + 0.2 * S.open * rnd()), lb = (0.024 + 0.024 * rnd()) * (1 - 0.4 * i / m);
      const bp = handPath(p.at, f.t, unit(add(p.dir, mul(f.r, 0.1))), lb, 4, 1);
      handTube(B.pig, bp, 0.00028, 3, green(0.3));
      ranks(B, bp, lb, way, 0.95, 0.1, 0.0058, 0.0046, 0.2, 6.6, () => tone(0.3), full, rnd);
    }
    ranks(B, bent, len, face, 1.4, 0.02, 0.0072, 0.0042, 0.17 + 0.1 * S.open, 7.6, tone, full, rnd);
  }

  // What a stage does to a head besides what the shared chunk's do (its comment above STAGES): `shed`, the share of its coins that have dropped.
  const YEAR = {
    leaf:   { head: 0, grow: 0.55, open: 0, nod: 0, tone: 0, anth: 0, shed: 0 },
    bud:    { head: 1, grow: 0.78, open: 0.1, nod: 0.2, tone: 0, anth: 0, shed: 0 },
    flower: { head: 1, grow: 1, open: 1, nod: 0.8, tone: 0, anth: 1, shed: 0 },
    late:   { head: 1, grow: 1, open: 0.5, nod: 1, tone: 0.12, anth: 0.08, shed: 0 },
    seed:   { head: 1, grow: 1, open: 0.25, nod: 1.1, tone: 0.75, anth: 0, shed: 0.02 },
    dry:    { head: 1, grow: 1, open: 0.45, nod: 1.3, tone: 1, anth: 0, shed: 0.55, dry: 1 },
  };

  // ── June grass ────────────────────────────────────────────────────────────
  // A spikelet from `o` along `d`, its round back to `n`: a plump boat with pale margins, drawn to a point, and a second point beside the first, that of the floret
  // within, on the side `e` and parted from it by `gape` (radians). Open, the boat is slimmer. `full` 0: one that others hide, without its keel.
  function spikelet(B, o, d, n, size, gape, e, c, full) {
    const part = B.pig, g = G.T.grain, L = g.len * size, v = G.S.open, w = g.wid * size * (1 - 0.18 * v) / 2, s = unit(_hdCross(n, d)), i = part.pos.length / 3;
    const put = (x, y, z, rgb) => _hdVert(part, add(o, add(mul(d, L * x), add(mul(s, w * y), mul(n, w * z)))), rgb, 9, 0);
    const rim = full ? c.rim : c.inner, blunt = 0.15 + 0.2 * v;
    put(0, 0, 0, c.foot); put(0.2, 0.75, 0, rim); put(0.2, -0.75, 0, rim); put(0.64, 0.9, 0, rim); put(0.64, -0.9, 0, rim); put(1 - 0.04 * v, -blunt * e, 0.1, c.tip);
    if (full) { put(0.5, 0, 0.62, c.keel); part.idx.push(i, i + 1, i + 2, i + 1, i + 3, i + 6, i + 1, i + 6, i + 2, i + 2, i + 6, i + 4, i + 3, i + 5, i + 6, i + 6, i + 5, i + 4); }
    else part.idx.push(i, i + 1, i + 2, i + 1, i + 3, i + 2, i + 2, i + 3, i + 4, i + 3, i + 5, i + 4);
    const a = part.pos.length / 3;
    put(0.45, 0.2 * e, 0.3, c.keel); put(0.6, 1 * e, 0, rim); put(0.5 + (0.44 + 0.03 * v) * Math.cos(gape), (0.6 - 0.1 * v) * e + e * 0.44 * Math.sin(gape) * L / w, 0.05, c.tip);
    part.idx.push(a, a + 1, a + 2);
  }

  // The same in the open head, which is seen from every side: a grain closed all round, three-cornered, its corners not level so that its outline is round.
  function grain(B, o, d, n, size, gape, e, c) {
    const part = B.pig, g = G.T.grain, L = g.len * size, w = g.wid * size * 0.5, s = mul(unit(_hdCross(n, d)), e), i = part.pos.length / 3;
    const put = (x, y, z, rgb) => _hdVert(part, add(o, add(mul(d, L * x), add(mul(s, w * y), mul(n, w * z)))), rgb, 9, 0);
    put(0, 0, 0, c.foot); put(0.55, 0, 0.8, c.keel); put(0.42, -1, -0.4, c.rim); put(0.68, 1, -0.4, c.rim); put(0.95, -0.25, 0, c.tip);
    part.idx.push(i, i + 1, i + 2, i, i + 2, i + 3, i, i + 3, i + 1, i + 4, i + 2, i + 1, i + 4, i + 3, i + 2, i + 4, i + 1, i + 3);
    put(0.45, -0.2, 0.5, c.keel); put(0.55, 0.7, 0.2, c.keel); put(0.5 + 0.43 * Math.cos(gape), 0.6 + 0.43 * Math.sin(gape) * L / w, 0.1, c.tip);
    part.idx.push(i + 5, i + 6, i + 7);
  }

  // A spikelet's colours: green keels and silver margins; then straw, and grey-white in winter. `v`: how light this one is; `dusk`: how violet its points are.
  function sheen(v, dusk) {
    const C = G.colours(), S = G.S, of = (fresh, ripe, k, lit) => handLit(mul(S.dry ? handMix(ripe, C.frost, 0.8) : handMix(fresh, ripe, S.tone), v * k), lit);
    return { foot: of(C.h0, C.seed, 0.8, 0.5), keel: of(C.h0, C.seed2, 1, 0.5), rim: of(C.h2, C.seed, 1, 0.7), inner: of(handMix(C.h0, C.h2, 0.6), C.seed, 0.9, 0.5), tip: of(handMix(C.h1, C.dusk, dusk), C.seed2, 1, 0.6) };
  }

  // The head: a dense column drawn to a point. Two or three short branches at a joint, the longest a quarter of the way up, each set with spikelets to its end.
  // In flower they stand off the axis and are seen apart; before and after they lie against it, and the head is a plait half as wide.
  function plait(B, cp, az, rnd) {
    const T = G.T, S = G.S, C = G.colours(), q = handAlong(cp, 1), size = 0.7 + 0.6 * rnd(), len = T.spike * size * (0.5 + 0.5 * S.grow), arm = T.arm * (0.75 + 0.25 * size);
    const line = handPath(q.at, q.dir, unit(add(q.dir, mul(handDir(az + 2 * (rnd() - 0.5), -0.2), 0.22 * rnd() * S.nod))), len, B.n(8, 3), 1.3);
    // How long the branches are at `k` of the way up.
    const wide = (k) => (k < 0.26 ? 0.6 + 0.4 * k / 0.26 : Math.pow(1 - (k - 0.26) / 0.76, 0.8));
    if (!B.whole()) {
      // Its shadow: a rod as wide as the shut head; for an open one the axis, and a few flakes about it that let the light in between.
      const c = handLit(G.aged(C.h1), 0.4), o = S.open;
      handTube(B.pig, line, (k) => (0.0008 + 0.0015 * wide(Math.min(1, k))) * (1 - 0.86 * o), 3, c);
      for (let j = 0; j < 14 * o; j++) {
        const p = handAlong(line, 0.02 + 0.065 * j), f = handRing(p.dir, j * 2.4, 0.9);
        handSliver(B.pig, add(p.at, mul(f.t, 0.001)), f.t, _hdCross(f.t, f.r), 0.004 + arm * wide(0.065 * j), 0.0035, 1, c, c);
      }
      return;
    }
    const o = S.open, axis = handLit(S.dry ? C.dry : handMix(C.axis, C.seed, S.tone), 0.2);
    // The bare culm keeps its thickness to its head (the shared body's narrows to half, and would be lost against a lawn).
    handTube(B.pig, cp.slice(Math.floor(cp.length / 3)), (k) => T.thick * (0.78 - 0.12 * k), 3, handLit(S.dry ? C.dry : handMix(C.culm, C.seed, S.tone * (1 - T.stays)), 0.15));
    handTube(B.pig, line, (k) => 0.0004 - 0.0002 * k, 4, axis);
    const put = (at, d, out, roll, full) => {
      const f = unit(sub(out, mul(d, _hdDot(out, d)))), n = _hdTurn(f, d, roll), size = (0.88 + 0.24 * rnd()) * (1 - 0.26 * S.tone), v = 0.9 + 0.2 * rnd();
      const e = rnd() < 0.5 ? 1 : -1, gape = 0.02 + 0.14 * o * (0.5 + rnd()), c = sheen(v, rnd() < 0.3 ? 0.5 : 0.08);
      if (o > 0.6) grain(B, at, d, n, size, gape, e, c); else spikelet(B, at, d, n, size, gape, e, c, full);
      if (rnd() < T.anthers * S.anth) {
        // Its anthers: a pair hung out past its points, crossed.
        const from = add(at, mul(d, T.grain.len * size * (0.8 + 0.15 * rnd()))), side = _hdCross(n, d), c = handLit(mul(C.anther, v), 0.6);
        for (const e of [-1, 1]) handSliver(B.pig, from, unit(add(mul(d, 0.6), add(mul(side, e * (0.3 + 0.7 * rnd())), [0, -1.3 * rnd(), 0]))), n, 0.0019, 0.0006, 1, c, c);
      }
    };
    let k = 0.006, turn = rnd() * 6.283;
    for (let j = 0; k < 0.95; j++) {
      const p = handAlong(line, k), n = k < 0.8 ? 3 : 2;
      for (let b = 0; b < n; b++) {
        const lb = arm * wide(k) * (b ? 0.5 + 0.45 * rnd() : 0.9 + 0.25 * rnd()), way = turn + b * 6.283 / n + 0.7 * (rnd() - 0.5);
        const f = handRing(p.dir, way, (0.27 + 0.78 * o) * (0.7 + 0.6 * rnd())), e = add(p.at, mul(f.t, lb)), m = Math.max(1, Math.round(lb / T.pitch * (1 + 0.3 * S.tone)));
        G.thread(B, [add(p.at, mul(f.r, 0.0003)), e], 0.0003, S.dry ? C.dry : handMix(C.axis, C.seed, S.tone), 0, unit(_hdCross(f.t, p.dir)));
        for (let i = 0; i < m; i++) {
          // Shut, every spikelet points up the axis, whatever way its branch goes.
          const u = m > 1 ? i / (m - 1) : 1, g = handRing(f.t, i * 2.4 + b + 3 * rnd(), (1 - 0.7 * u) * 0.8 * (0.6 + 0.8 * rnd())), up = handRing(p.dir, way + 1.6 * (rnd() - 0.5), 0.08 + 0.34 * rnd());
          put(add(p.at, mul(f.t, lb * (0.1 + 0.2 * o + (0.9 - 0.2 * o) * u))), unit(add(_hdLerp(up.t, g.t, Math.min(1, 1.2 * o)), [0, -0.45 * o * rnd(), 0])), f.r, (rnd() - 0.5) * (1.4 + 4 * o), u > (o < 0.3 ? 0.45 : 0.3 * o));
        }
      }
      turn += 2.4; k += T.gap * (j ? 1 - 0.62 * k : 1.3) * (1 - 0.12 * S.tone) * (0.7 + 0.6 * rnd()) / len;
    }
    // Its point: three or four spikelets one over another.
    for (let i = 0; i < 4; i++) {
      const p = handAlong(line, 0.95 + 0.016 * i), f = handRing(p.dir, turn + i * 2.6, (i < 3 ? 0.2 + 0.3 * o : 0.04) * (0.7 + 0.6 * rnd()));
      put(p.at, f.t, f.r, (rnd() - 0.5) * 1.6, 1);
    }
  }

  // The shared body, and round its foot last year's leaves: short and bent, one over another, each arching from the tuft's edge down to the ground.
  function tuft(B, o) {
    G.build(B, o);
    const T = G.T, C = G.colours(), rnd = o.rnd, rim = o.W * T.foot;
    for (let i = 0; i < (B.whole() ? T.litter : 0); i++) {
      const az = i * 2.39996 + 1, way = az + (rnd() - 0.5) * 1.4, len = 0.04 + 0.06 * rnd(), r = rim * (0.3 + 0.7 * rnd()), h = 0.006 + 0.022 * rnd(), side = (rnd() - 0.5) * 0.8;
      const a = [Math.cos(az) * r, h, Math.sin(az) * r], c = add(a, mul(handDir(way, 0.35 + 0.4 * rnd()), len * 0.6)), b = add(a, mul(handDir(way + side, 0), len)), pts = [];
      b[1] = 0.003;
      for (let j = 0; j <= 6; j++) pts.push(_hdLerp(_hdLerp(a, c, j / 6), _hdLerp(c, b, j / 6), j / 6));
      G.thread(B, pts, 0.0011, mul(C.litter, 0.66 + 0.34 * rnd()), 0.2, [Math.sin(way), 0, -Math.cos(way)]);
    }
  }

  // What a stage does to its head: open in June, closed again a month after, straw from then on.
  const JUNE = {
    leaf:   { head: 0, grow: 0.55, open: 0, nod: 0, tone: 0, anth: 0 },
    bud:    { head: 1, grow: 0.72, open: 0.06, nod: 0.3, tone: 0, anth: 0 },
    flower: { head: 1, grow: 1, open: 1, nod: 1, tone: 0, anth: 1 },
    late:   { head: 1, grow: 1, open: 0.45, nod: 1, tone: 0.45, anth: 0.3 },
    seed:   { head: 1, grow: 1, open: 0.05, nod: 1, tone: 1, anth: 0 },
    dry:    { head: 1, grow: 1, open: 0.08, nod: 1.2, tone: 1, anth: 0, dry: 1 },
  };

  const KINDS = {
    'beckmannia syzigachne': {
      green: '#7da248', head: coins, stages: YEAR, foot: 0.13, spread: 0.42, tall: [0.72, 0.28], culms: [10, 9, 5], thick: 0.0021,
      blade: { n: 44, far: 14, hang: true, len: 0.4, most: 0.47, wid: 0.0092, heel: 0.3, lean: 0.6, arch: 1.35, wind: 0.1, cols: 2, fat: 1.4, rows: 7, gone: 0.4 },
      stem: { n: 5, to: 0.94, len: 0.19, out: 0.35, uneven: 0.05, sheath: 0.13, wrap: 1.35, knee: 1.45 }, shoots: 5, thatch: 0, spike: 0.152, over: 1, fling: 0.3, stays: 0.7,
      loose: 0.2, coin: { r: 0.0016, h: 0.00067, pile: 0.00124, anthers: 0.11 },
      col: { culm: '#93b05e', sheath: '#9ab765', joint: '#7f9a4c', axis: '#86a653', h0: '#93b04c', h1: '#b4cb72', h2: '#e3e6c6', seed: '#c4b36e', seedTop: '#dccf98', dry: '#c3b48c', straw: '#c6b27c', anther: '#ebe2a8' } },
    'koeleria macrantha': {
      green: '#8e9e8a', head: plait, stages: JUNE, build: tuft, foot: 0.15, spread: 0.18, tall: [0.86, 0.14], jag: 0.26, culms: [22, 19, 14], thick: 0.001,
      blade: { n: 250, far: 60, hang: true, len: 0.18, most: 0.37, wid: 0.002, lean: 0.75, arch: 1.35, wind: 0.08, rows: 5, fat: 2.6 },
      stem: { n: 1, to: 0.12, len: 0.08 }, thatch: 0, litter: 60, spike: 0.09, over: 1, fling: 0.3, stays: 0.05,
      arm: 0.0061, gap: 0.0049, pitch: 0.0007, anthers: 0.7, grain: { len: 0.0049, wid: 0.0013 },
      col: { culm: '#a3ab69', axis: '#c0bd8c', h0: '#869e57', h1: '#d3deb1', h2: '#c1d498', seed: '#ccaa7e', seed2: '#f2dab6', dry: '#a89a80', frost: '#9c9587', dusk: '#94808f', litter: '#b3a88f', anther: '#c6db7f' } },
  };
  HAND_MODELS['beckmannia syzigachne'] = G.model('beckmannia syzigachne', KINDS['beckmannia syzigachne']);
  HAND_MODELS['koeleria macrantha'] = G.model('koeleria macrantha', KINDS['koeleria macrantha']);
})();

// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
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
      if (last) disc(B, q.at, dd, a, r, g.h, c); else coin(B, q.at, dd, a, r, g.h * (0.94 + 0.12 * rnd()), c, -e, full);
      if (rnd() < g.anthers * S.anth) {
        // Its anthers, white, a pair spread from where the husks part.
        const from = add(q.at, mul(dd, 2 * r));
        for (const j of [-1, 1]) handSliver(B.pig, from, unit(add(mul(dd, 0.5), add(mul(s, j * (0.4 + 0.5 * rnd())), [0, -0.9 * rnd(), 0]))), a, 0.0017, 0.0006, 1, handLit(C.anther, 0.7), handLit(C.anther, 0.7));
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
    if (loose) { ranks(B, bent, len, face, 1.57, 0.02, 0.014, 0.005, 0.3 + 0.5 * S.open, 8, tone, true, rnd); return; }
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

  const KINDS = {
    'beckmannia syzigachne': {
      green: '#7da248', head: coins, stages: YEAR, foot: 0.13, spread: 0.42, tall: [0.72, 0.28], culms: [10, 9, 5], thick: 0.0021,
      blade: { n: 30, far: 14, len: 0.27, most: 0.32, wid: 0.0085, heel: 0.3, lean: 0.7, arch: 0.6, cols: 2, fat: 1.4 },
      stem: { n: 5, to: 0.94, len: 0.19, out: 0.35, uneven: 0.05, sheath: 0.13, wrap: 1.35, knee: 1.45 }, shoots: 5, thatch: 0, spike: 0.152, over: 1, fling: 0.3, stays: 0.7,
      loose: 0.28, coin: { r: 0.0016, h: 0.00067, pile: 0.00124, anthers: 0.3 },
      col: { culm: '#93b05e', sheath: '#9ab765', joint: '#7f9a4c', axis: '#86a653', h0: '#93b04c', h1: '#b4cb72', h2: '#e3e6c6', seed: '#c4b36e', seedTop: '#dccf98', dry: '#c3b48c', anther: '#f3f2e6' } },
  };
  HAND_MODELS['beckmannia syzigachne'] = G.model('beckmannia syzigachne', KINDS['beckmannia syzigachne']);
})();

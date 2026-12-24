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
  // radius, `h`: half its thickness. Each husk is a fan of six about its fullest place, with corners of its own, so that the line between the two stays a line.
  // RIM: a husk's corners, [out along d, to its side, up a], the first and last on the line: one for the husk toward the other row, seen broad from in front, and
  // one for the outer, whose end is what a spike's edge is made of. `e`: which side the outer is on.
  const RIM = [[[1.9, 0, 0.72], [1.2, 0.48, 1], [0.45, 0.82, 0.5], [0.45, 0.82, -0.5], [1.2, 0.48, -1], [1.9, 0, -0.72]],
               [[1.9, 0, 0.72], [1.32, 0.68, 0.94], [0.45, 0.8, 0.55], [0.45, 0.8, -0.55], [1.32, 0.68, -0.94], [1.9, 0, -0.72]]];
  function coin(B, o, d, a, r, h, c, e) {
    const part = B.pig, w = _hdCross(a, d), put = (x, y, z, rgb) => _hdVert(part, add(o, add(mul(d, x * r), add(mul(w, y * r), mul(a, z * h)))), rgb, 9, 0);
    for (const s of [1, -1]) {
      const at = part.pos.length / 3;
      put(1.5, 0.92 * s, 0, c.mid);
      RIM[s === e ? 1 : 0].forEach(([x, y, z], i) => put(x, y * s, z, i === 0 || i === 5 ? c.line : i === 1 ? c.top : i === 4 ? c.under : c.back));
      for (let i = 0; i < 6; i++) { const p = at + 1 + i, q = at + 1 + (i + 1) % 6; part.idx.push(at, s > 0 ? q : p, s > 0 ? p : q); }
    }
    // The papery point where the husks part: it lies up the line between them and stands out past it, and is turned half to the side so that both ways show it.
    const t = unit(add(mul(d, 0.75), mul(a, 0.66)));
    handSliver(part, add(o, add(mul(d, 1.86 * r), mul(a, -0.35 * h))), t, unit(add(w, mul(_hdCross(t, w), 0.9))), 0.0011, 0.00036, 0, c.tip, c.tip);
  }
  // The coin at a spike's end, which stands up and is seen flat on: the whole disc, both faces, each of two husks about its own fullest place.
  function whole(B, o, d, a, r, h, c) {
    const part = B.pig, w = _hdCross(a, d), put = (x, y, z, rgb) => _hdVert(part, add(o, add(mul(d, x * r), add(mul(w, y * r), mul(a, z * h)))), rgb, 9, 0);
    for (const f of [1, -1]) for (const s of [1, -1]) {
      const at = part.pos.length / 3;
      put(1, 0.5 * s, f, c.mid);
      put(2, 0, 0.3 * f, c.line); put(1.72, 0.7 * s, 0, c.top); put(1, s, 0, c.back); put(0.28, 0.7 * s, 0, c.back); put(0, 0, 0, c.line); put(1, 0, 0.6 * f, c.line);
      for (let i = 0; i < 6; i++) { const p = at + 1 + i, q = at + 1 + (i + 1) % 6; part.idx.push(at, s * f > 0 ? q : p, s * f > 0 ? p : q); }
    }
    handSliver(part, add(o, mul(d, 1.9 * r)), d, w, 0.0009, 0.0005, 0, c.line, c.tip);
  }

  // A spike's coins in their colours: green, then straw from the end of the head down (218321307), `tone` how far gone this spike is.
  function paint(tone, v) {
    const C = G.colours(), S = G.S, of = (fresh, ripe, k, lit) => handLit(mul(S.dry ? handMix(ripe, C.dry, 0.75) : handMix(fresh, ripe, tone), v * k), lit);
    return { mid: of(C.h0, C.seed, 1, 0.4), top: of(C.h1, C.seedTop, 1, 0.45), under: of(C.h0, C.seed, 0.78, 0.4), back: of(C.h0, C.seed, 0.86, 0.35),
             line: of(handMix(C.h0, C.h2, 0.45), handMix(C.seed, C.seedTop, 0.6), 1, 0.5), tip: of(C.h2, C.seedTop, 1.08, 0.6) };
  }

  // A spike: a green thread from `o` along `d` with `n` pairs of coins in two rows, all on its side toward `out` and leaning up it, and one more upright at its end.
  function spike(B, o, d, out, n, tone, rnd) {
    const T = G.T, S = G.S, C = G.colours(), g = T.coin, len = (n + 0.7) * g.pile, s0 = _hdCross(d, out);
    const line = handPath(o, d, unit(add(d, add(mul(out, 0.5 * (rnd() - 0.4)), mul(s0, 0.3 * (rnd() - 0.5))))), len, 3, 1);
    G.thread(B, line, 0.0006, S.dry ? C.dry : handMix(C.axis, C.seed, tone), 0, s0);
    for (let i = 0; i < n; i++) for (const e of [-1, 1]) {
      if (rnd() < S.shed) continue;
      const k = (i + (e > 0 ? 0.5 : 0) + 0.25) / (n + 0.7), q = handAlong(line, k), t = q.dir, u = unit(sub(out, mul(t, _hdDot(out, t)))), s = _hdCross(t, u);
      // Its row's way out, and how far it leans up the spike: more and more toward the end.
      const be = 0.58 + 0.12 * (rnd() - 0.5), up = 0.34 + 0.6 * Math.pow(k, 4) + 0.14 * (rnd() - 0.5), f = add(mul(u, Math.cos(be)), mul(s, e * Math.sin(be)));
      const dd = add(mul(f, Math.cos(up)), mul(t, Math.sin(up))), a = sub(mul(t, Math.cos(up)), mul(f, Math.sin(up)));
      const r = g.r * (0.94 + 0.12 * rnd()) * (1 - 0.16 * Math.pow(k, 3)), c = paint(tone, 0.9 + 0.2 * rnd());
      coin(B, q.at, dd, a, r, g.h * (0.92 + 0.14 * rnd()), c, -e);
      if (rnd() < g.anthers * S.anth) {
        // Its anthers, white, a pair crossed at the end of a thread that hangs from the line.
        const from = add(q.at, mul(dd, 1.9 * r)), way = unit(add(mul(dd, 0.8), [0, -0.9 * rnd(), 0])), to = add(from, mul(way, 0.0008));
        for (const j of [-1, 1]) G.scale(B, sub(to, [0, 0, 0]), unit(add(mul(way, 0.5), add(mul(s, j * 0.7), [0, -0.5, 0]))), a, 0.0013, 0.0005, C.anther, C.anther, 0, 0.7);
        handSliver(B.pig, from, way, s, 0.0008, 0.00022, 0, handLit(C.anther, 0.6), handLit(C.anther, 0.6));
      }
    }
    if (rnd() < S.shed) return;
    const e = handAlong(line, 1), u = unit(sub(out, mul(e.dir, _hdDot(out, e.dir))));
    whole(B, sub(e.at, mul(e.dir, g.r * 1.1)), e.dir, u, g.r * 0.98, g.h * 1.25, paint(tone, 1.04));
  }

  // The head: a bent axis with short spikes to its left and right by turns, the lower ones apart and, on the fuller heads, carried several to a branch;
  // the upper ones over one another, and one long spike at the end.
  function coins(B, cp, az, rnd) {
    const T = G.T, S = G.S, C = G.colours(), q = handAlong(cp, 1), len = T.spike * (0.78 + 0.42 * rnd()) * (0.5 + 0.5 * S.grow);
    const line = handPath(q.at, q.dir, unit(add(q.dir, mul(handDir(az + rnd() - 0.5, -0.3), 0.3 * rnd() * S.nod))), len, B.n(12, 3), 1.3);
    const face = rnd() * 6.283, full = rnd(), lean = 0.17 + 0.5 * S.open;
    if (!B.whole()) {
      G.thread(B, line, 0.0022, G.aged(C.h0), 0.8);
      for (let j = 0; j < 9; j++) {
        const p = handAlong(line, 0.06 + 0.1 * j), f = handRing(p.dir, face + j * 3.1416, lean);
        handKite(B.pig, p.at, f.t, _hdCross(f.t, f.r), 0.018 - 0.0007 * j, 0.0045, 0.5, handLit(G.aged(C.h0), 0.4), handLit(G.aged(C.h1), 0.4));
      }
      return;
    }
    const n = Math.round(len * T.joints), at = (x) => 0.94 * (1.5 * x - 0.5 * x * x), toneAt = (k) => held(S.tone * (0.35 + 1.05 * k) + (S.tone ? 0.16 * (rnd() - 0.5) : 0));
    const green = (k) => handLit(S.dry ? C.dry : handMix(C.axis, C.seed, held(S.tone * (0.3 + 0.7 * k))), 0.2);
    const bent = line.map((p, i) => (i && i < line.length - 1 ? add(p, mul(handRing(q.dir, face + i * 3.1416, 0).r, 0.0006)) : p));
    handTube(B.pig, bent, (k) => 0.0007 - 0.0004 * k, 4, green);
    for (let j = 0; j < n; j++) {
      const k = at((j + 0.15) / n), p = handAlong(bent, k), side = face + j * 3.1416 + (rnd() - 0.5) * 1.1, l = lean * (1.3 - 0.75 * k) * (0.75 + 0.5 * rnd());
      const f = handRing(p.dir, side, l), out = unit(sub(f.r, mul(f.t, _hdDot(f.r, f.t)))), pairs = Math.round(6 + 3.5 * (1 - k) * (0.6 + 0.4 * rnd()) + 2 * rnd());
      if (k > 0.46 - 0.1 * (1 - full) || full < 0.4) { spike(B, add(p.at, mul(f.r, 0.0005)), f.t, out, pairs, toneAt(k), rnd); continue; }
      // A branch with three or four spikes on it, up its two sides by turns, and one at its end.
      const m = 2 + Math.floor(rnd() * 2.4 * full), lb = 0.0075 * m + 0.004, way = unit(add(f.t, mul(p.dir, 0.25))), bp = handPath(p.at, f.t, way, lb, 3, 1);
      handTube(B.pig, bp, 0.00035, 3, green(k));
      for (let i = 0; i < m; i++) {
        const b = handAlong(bp, (i + 0.4) / m), g = handRing(b.dir, 0, 0.3), w = _hdCross(b.dir, out), to = unit(add(b.dir, add(mul(w, (i % 2 ? 1 : -1) * 0.42), mul(out, 0.12))));
        const o2 = unit(sub(add(mul(w, i % 2 ? 1 : -1), mul(out, 0.5)), mul(to, _hdDot(add(mul(w, i % 2 ? 1 : -1), mul(out, 0.5)), to))));
        spike(B, b.at, to, o2, 5 + Math.floor(2.6 * rnd()), toneAt(k), rnd);
      }
      const b = handAlong(bp, 1);
      spike(B, b.at, b.dir, unit(sub(out, mul(b.dir, _hdDot(out, b.dir)))), 6 + Math.floor(3 * rnd()), toneAt(k), rnd);
    }
    const e = handAlong(bent, 0.94);
    spike(B, e.at, e.dir, unit(sub(handDir(az, 0), mul(e.dir, _hdDot(handDir(az, 0), e.dir)))), 8 + Math.floor(3 * rnd()), toneAt(1), rnd);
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
      green: '#8db35a', head: coins, stages: YEAR, foot: 0.13, spread: 0.42, tall: [0.72, 0.28], culms: [10, 9, 5], thick: 0.0021,
      blade: { n: 34, far: 14, len: 0.27, most: 0.32, wid: 0.009, lean: 0.7, arch: 0.6, cols: 2, fat: 1.4 },
      stem: { n: 5, to: 0.94, len: 0.2, out: 0.35, uneven: 0.05, sheath: 0.13, wrap: 1.35, knee: 1.45 }, shoots: 5, thatch: 12, spike: 0.2, over: 1, fling: 0.3,
      joints: 88, coin: { r: 0.0015, h: 0.0005, pile: 0.0012, anthers: 0.4 },
      col: { culm: '#93b05e', sheath: '#9ab765', joint: '#7f9a4c', axis: '#86a653', h0: '#86a83e', h1: '#a3bd5a', h2: '#dfe2bd', seed: '#c4b36e', seedTop: '#dccf98', dry: '#c3b48c', anther: '#f3f2e6' } },
  };
  HAND_MODELS['beckmannia syzigachne'] = G.model('beckmannia syzigachne', KINDS['beckmannia syzigachne']);
})();

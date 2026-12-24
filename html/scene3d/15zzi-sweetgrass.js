// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
(function () {
  const G = globalThis.handGrass;

  // A line as fine as thread and never straight: from `o` along `d0`, turning to `d1` by its end,
  // swinging `off` to either side of its way, one swing every seven or eight millimetres.
  function wavy(o, d0, d1, len, n, off, rnd) {
    const x = _hdPerp(_hdUnit(_hdAdd(d0, d1))), y = _hdCross(_hdUnit(_hdAdd(d0, d1)), x), a = rnd() * 6.283, b = rnd() * 6.283, turns = len / 0.0074 * 6.283 * (0.85 + 0.3 * rnd());
    return handPath(o, d0, d1, len, n).map((p, i) => {
      const k = i / n, w = off * Math.min(1, 3 * k);
      return _hdAdd(p, _hdAdd(_hdMul(x, w * Math.sin(a + turns * k)), _hdMul(y, w * Math.sin(b + 0.83 * turns * k))));
    });
  }

  // A line that leaves `o` along `d0` and turns evenly to `d1`, as a stalk arches over under what hangs from it.
  function arch(o, d0, d1, len, n) {
    const ax = _hdLen(_hdCross(d0, d1)) > 1e-4 ? _hdUnit(_hdCross(d0, d1)) : _hdPerp(d0), by = Math.acos(Math.max(-1, Math.min(1, _hdDot(d0, d1)))), pts = [o.slice()];
    for (let i = 0; i < n; i++) pts.push(_hdAdd(pts[i], _hdMul(_hdTurn(d0, ax, by * Math.pow((i + 0.5) / n, 0.8)), len / n)));
    return pts;
  }

  // A glume or a lemma: a pointed scale rolled about its length like half an almond's shell. From `o` along `d`, its back `deep` out
  // toward `s`, its two margins `half` out toward `e` and away from it; `rings`: [how far up, how far out, how far round].
  const GLUME = [[0.12, 0.68, 1.6], [0.42, 1, 1.66], [0.72, 0.62, 1.35]], LEMMA = [[0.1, 0.55, 1.7], [0.38, 1, 2], [0.7, 0.66, 1.8]];
  function shell(B, rings, o, d, s, e, L, deep, half, gape, torn, col) {
    const part = B.pig, base = part.pos.length / 3;
    _hdVert(part, o, col(0, 0), 9, 0);
    for (const [x, r, phi] of rings) {
      for (let j = -2; j <= 2; j++) {
        const a = phi * j / 2;
        _hdVert(part, _hdAdd(_hdAdd(o, _hdMul(d, L * x)), _hdAdd(_hdMul(s, deep * r * Math.cos(a) + gape * L * x * x), _hdMul(e, half * r * Math.sin(a)))), col(x, j / 2), 9, 0);
      }
    }
    for (const g of [-torn, torn]) _hdVert(part, _hdAdd(_hdAdd(o, _hdMul(d, L * (g < 0 ? 0.93 : 1))), _hdAdd(_hdMul(s, gape * L + deep * 0.08), _hdMul(e, g * half))), col(1, 0), 9, 0);
    for (let j = 0; j < 4; j++) {
      const a = base + 1 + j, z = a + 10;
      part.idx.push(base, a + 1, a, z, z + 1, base + (j < 2 ? 16 : 17));
      for (let i = 0; i < 2; i++) { const p = a + 5 * i; part.idx.push(p, p + 1, p + 5, p + 1, p + 6, p + 5); }
    }
  }
  // One spikelet: two glumes about three florets, whose tips stand between theirs. Pale and thin nearly all
  // over; the green or the bronze is at its foot, and shows through as a stripe up its middle.
  function tulip(B, o, d, L, hue, rnd) {
    const T = G.T, S = G.S, C = G.colours(), s = _hdTurn(_hdPerp(d), d, rnd() * 6.283), e = _hdCross(d, s), v = 0.9 + 0.2 * rnd(), R = L * T.plump * 0.5 * (0.92 + 0.16 * rnd());
    const old = S.dry ? 1 : S.tone, body = _hdMul(handMix(handMix(C.h0, C.h1, hue), S.dry ? C.dry : C.seed, old), v), foot = _hdMul(handMix(handMix(C.f0, C.f1, hue), S.dry ? _hdMul(C.dry, 0.8) : C.ripeFoot, old), v);
    const paper = _hdMul(handMix(C.paper, body, 0.12 + 0.12 * old), 0.95 + 0.1 * rnd()), gape = Math.max(S.open, 0.9 * S.tone) * 0.24 * rnd() * rnd() + 0.015 + 0.03 * S.tone;
    const thin = 0.5 + 0.4 * rnd(), flush = handMix(body, C.h2, rnd() < 0.2 + 0.5 * hue ? (0.2 + 0.4 * rnd()) * (1 - old) : 0);
    const col = (x, u) => {
      const a = Math.abs(u);
      if (x < 0.3) return handLit(handMix(foot, body, x < 0.05 ? 0 : 0.3 + 0.3 * a), 0.5);
      if (x < 0.6) return handLit(a === 1 ? handMix(body, paper, 0.55) : a ? flush : handMix(body, foot, 0.55), 0.7);
      return handLit(x < 0.9 ? handMix(body, paper, thin + 0.2 * a) : paper, 0.85);
    };
    shell(B, GLUME, o, d, s, e, L, R * 0.92, R * 1.06, gape, rnd() < 0.4 ? 0.3 : 0, col);
    shell(B, GLUME, o, d, _hdMul(s, -1), e, L * 0.95, R * 0.87, R, gape * 0.8, rnd() < 0.6 ? 0.35 : 0, col);
    // The florets, one toward each gap: bronze low down, a ragged white tip.
    for (const g of [1, -1]) {
      const l = L * (0.62 + 0.14 * rnd());
      G.scale(B, _hdAdd(_hdAdd(o, _hdMul(d, L * 0.3)), _hdMul(e, g * R * 0.7)), _hdUnit(_hdAdd(d, _hdMul(e, g * (0.9 * gape - 0.12)))), _hdMul(e, g), l, R * 1.5, handMix(body, paper, 0.3), paper, 0, 0.7);
    }
    if (rnd() < S.anth * 0.8) {
      const at = _hdAdd(o, _hdMul(d, L * 0.88)), many = 1 + Math.floor(rnd() * 3);
      for (let i = 0; i < many; i++) {
        G.scale(B, at, _hdUnit(_hdAdd(_hdAdd(_hdMul(d, 0.8), _hdMul(_hdTurn(e, d, i * 2.3 + rnd()), 0.9 * rnd())), [0, -0.5 * rnd(), 0])), s, L * (0.34 + 0.14 * rnd()), L * 0.09, C.anther, C.anther, 0, 0.6);
      }
      // and two feathery stigmas, white.
      for (const g of rnd() < 0.6 ? [1, -1] : []) handSliver(B.pig, at, _hdUnit(_hdAdd(d, _hdMul(s, g * (0.3 + 0.5 * rnd())))), e, L * 0.36, L * 0.075, 0, handLit(C.paper, 0.7), handLit(C.paper, 0.7));
    }
  }

  // The head: an open pyramid.
  function tulips(B, cp, az, rnd) {
    const T = G.T, S = G.S, C = G.colours(), q = handAlong(cp, 1), len = T.spike * (0.8 + 0.4 * rnd()) * (0.55 + 0.45 * S.grow), hue = Math.pow(rnd(), 1.8);
    const n = T.nodes, at = (j) => 1 - Math.pow(1 - j / n, 2.1), spread = S.grow < 1 ? 0.35 : 0.6 + 0.4 * S.open, red = S.dry ? C.dry : handMix(C.branch, C.seed, S.tone * 0.25), green = S.dry ? 0 : 1 - 0.6 * S.tone, knot = S.dry ? C.dry : handMix(C.branch, C.seed, 0.35 + 0.4 * S.tone);
    const over = _hdUnit(_hdAdd(q.dir, _hdMul(handDir(az, -0.2), T.nod * S.nod))), ax = [q.at];
    const stalk = S.dry ? C.dry : handMix(C.culm, C.seed, S.tone * (1 - T.stays));
    for (let j = 1; j <= n; j++) {
      const t = _hdLerp(q.dir, over, j / n), side = handDir(az + j * 3.1416 + rnd(), 0);
      ax.push(_hdAdd(ax[j - 1], _hdMul(_hdUnit(_hdAdd(t, _hdMul(side, 0.16 * j / n))), len * (at(j) - at(j - 1)))));
    }
    // The light plant's: a line for the axis and a sliver for each branch, no wider than what they carry, or the head throws a bar on the ground.
    if (!B.whole()) {
      G.thread(B, ax, 0.0012, stalk, 0.6);
      for (let b = 0; b < 9; b++) {
        const j = Math.min(n - 1, b >> 1), f = handRing([0, 1, 0], b * 2.4 + az, 1.3), t = _hdUnit(_hdAdd(f.t, [0, -0.35, 0]));
        handSliver(B.pig, ax[j], t, _hdUnit(_hdCross(t, _hdAdd(f.r, [0, 1, 0]))), len * T.reach * (1 - 0.16 * j) * spread, 0.002, 1, handLit(red, 0.3), handLit(C.h1, 0.4));
      }
      return;
    }
    handTube(B.pig, ax, (k) => T.thick * 0.45 * (1 - 0.72 * k), 4, (k) => handLit(_hdMul(handMix(stalk, red, (k - 0.12) * 2.2), 1.25), 0.35));
    for (let j = 0; j < n; j++) G.scale(B, _hdAdd(ax[j], [0, -0.0009, 0]), [0, 1, 0], handDir(az + j, 0), 0.0021, T.thick * (1.35 - 0.8 * j / n), knot, knot, 0.5, 0.3);
    const sprig = (p, d0, d1, l, m) => {
      const bp = wavy(p, d0, d1, l, Math.max(3, Math.round(l / 0.0026)), 0.0005, rnd);
      const shift = rnd() * 6.283, some = green * (0.3 + 0.7 * rnd());
      handTube(B.pig, bp, (k) => 0.00014 * (1 - 0.3 * k), 3, (k) => handLit(handMix(red, C.twig, some * (0.5 + 0.5 * Math.sin(k * 9 + shift))), 0.3));
      for (let i = 0; i < m; i++) {
        if (S.dry && rnd() < 0.5) continue;
        const k = 1 - 0.5 * i / Math.max(1, m - 1) * (m > 2 ? 1 : 0.5), e = handAlong(bp, k), f = handRing(e.dir, i * 2.6 + rnd(), i ? 0.65 + 0.3 * rnd() : 0.05);
        const aim = _hdUnit(_hdAdd(_hdAdd(_hdMul(e.dir, 1), _hdMul(f.r, i ? 0.35 : 0)), [0, -0.5 * T.droop * (0.5 + rnd()), 0]));
        const st = i ? arch(e.at, f.t, aim, 0.0018 + 0.003 * rnd(), 2) : [e.at];
        if (i) G.thread(B, st, 0.00026, red, 0.9);
        tulip(B, st[st.length - 1], i ? aim : _hdUnit(_hdAdd(e.dir, [0, -0.15 * T.droop, 0])), T.grain * (0.88 + 0.24 * rnd()), Math.max(0, Math.min(1, hue + 0.4 * (rnd() - 0.5))), rnd);
      }
    };
    for (let j = 0; j < n; j++) {
      const k = j / n, w = k < 0.2 ? 2 + (rnd() < 0.4 ? 1 : 0) : k < 0.7 ? 2 : 1 + (rnd() < 0.3 ? 1 : 0), d = _hdUnit(_hdSub(ax[j + 1], ax[j]));
      for (let b = 0; b < w; b++) {
        const f = handRing(d, j * 1.8 + b * 6.283 / w + rnd() * 0.7, (1.15 - 0.4 * k) * spread * (0.75 + 0.45 * rnd()));
        const l = len * T.reach * (1 - 0.78 * k) * (0.7 + 0.5 * rnd());
        sprig(ax[j], f.t, _hdUnit(_hdAdd(_hdMul(f.r, 0.9), [0, 0.5 * k - T.droop * spread * (1.15 - k) * (0.5 + rnd()), 0])), l, Math.max(2, Math.round((6.4 - 4.3 * k) * (0.7 + 0.55 * rnd()))));
      }
    }
    sprig(ax[n], _hdUnit(_hdSub(ax[n], ax[n - 1])), over, len * 0.06, 3);
  }

  // Its leaves come up apart from the stems that flower, on shoots of their own, scattered and leaning every way:
  // a short stem of sheaths, and three or four long blades leaving it one above the other, by turns to either side.
  function stand(B, o) {
    const T = G.T, S = G.S, C = G.colours(), rnd = o.rnd, foot = o.W * T.foot, most = Math.min(T.blade.len, o.H * T.blade.most), n = B.n(T.tufts[0], T.tufts[1]), P = B.leaf.col;
    for (let i = 0; i < n; i++) {
      const u = (i + 0.5) / n, az = i * 2.39996 + rnd() * 0.9, r = foot * Math.sqrt(u) * (0.85 + 0.2 * rnd()), h = (0.05 + 0.08 * rnd()) * (S.dry ? 0.5 : 1), way = rnd() * 6.283, lean = 0.28 * rnd();
      const a = [Math.cos(az) * r, 0, Math.sin(az) * r], t = handDir(rnd() * 6.283, 1.57 - lean), per = B.n(3 + (rnd() < 0.5 ? 1 : 0), 2);
      if (B.whole()) handTube(B.pig, [a, _hdAdd(a, _hdMul(t, h))], (k) => 0.0016 - 0.0006 * k, 3, (k) => handLit(k ? (S.dry ? C.dry : C.sheath) : C.dry, 0.25));
      for (let b = 0; b < per; b++) {
        const k = b / (per - 1), at = _hdAdd(a, _hdMul(t, h * (0.25 + 0.72 * k))), to = (b % 2 ? way + 3.1416 : way) + rnd() - 0.5, len = most * (0.55 + 0.4 * rnd() + 0.15 * k), from = P.length;
        if (S.dry) { if (rnd() < 0.7) G.blade(B, at, to, 0.1 + 0.7 * rnd() * rnd(), len * 0.7, 0.4 * rnd(), rnd, true); continue; }
        G.blade(B, at, to, 1.5 - lean * 0.5 - (0.06 + 0.36 * rnd()) * (1.15 - k), len, T.blade.arch * (0.25 + 1.5 * rnd() * rnd()), rnd);
        // No two the same green: some yellower, a few bluer.
        const y = 0.98 + 0.42 * rnd() * rnd() + 0.08 * rnd();
        for (let q = from; q < P.length; q += 3) { P[q] *= y; P[q + 2] *= 1.75 - y; }
      }
    }
    if (S.head) G.build(B, o);
  }

  // ---- Fringed Brome ----
  // One spikelet, hanging along `d` with its flat side to `e` : two glumes, then six or seven florets left and right by
  // turns, each lapping over the next on its own side. Each floret: a lemma folded along its back, a bristle at its tip,
  // and white silky hair down both its margins, its back bare.
  function brome(B, o, d, s, L, rnd) {
    const T = G.T, S = G.S, C = G.colours(), e = _hdCross(d, s), v = 0.9 + 0.2 * rnd(), old = S.dry ? 1 : S.tone, m = S.dry ? 3 + Math.floor(rnd() * 3) : S.open < 0.5 ? 5 : 6 + (rnd() < 0.5 ? 1 : 0);
    const mix = (a, b, z) => _hdMul(S.dry ? z : handMix(a, b, old), v), back = mix(C.h0, C.seed, C.dry), edge = mix(C.h1, C.husk, C.pale), tip = mix(C.h2, C.husk, C.pale), part = 0.09 + 0.05 * S.open + 0.05 * old;
    for (const g of [1, -1]) G.scale(B, _hdAdd(o, _hdMul(d, g > 0 ? 0 : 0.0008)), _hdUnit(_hdAdd(d, _hdMul(s, g * 0.13))), _hdMul(s, g), L * (g > 0 ? 0.36 : 0.27), L * 0.085, edge, back, 0.45, 0.5);
    for (let i = 0; i < m; i++) {
      const g = i % 2 ? -1 : 1, out = _hdMul(s, g), at = _hdAdd(_hdAdd(o, _hdMul(d, L * (0.045 + 0.092 * i))), _hdMul(out, L * 0.01));
      const l = L * (0.47 - 0.017 * i) * (0.95 + 0.1 * rnd()), t = _hdUnit(_hdAdd(d, _hdMul(out, part * (0.8 + 0.5 * rnd())))), deep = L * (0.07 - 0.003 * i), half = L * (0.043 - 0.003 * i), shade = i > 1 ? 0.72 : 0.9;
      // Each darker where the one below laps over it, its margins pale, its tip dry.
      shell(B, LEMMA, at, t, out, e, l, deep, half, 0.085, 0, (x, u) => {
        const a = Math.abs(u);
        return handLit(x > 0.9 ? tip : _hdMul(handMix(a ? back : _hdMul(back, 0.9), edge, a === 1 ? 0.8 : x > 0.6 ? 0.3 : 0.05), x < 0.2 ? shade * 0.9 : x < 0.5 ? (1 + shade) / 2 : 1), 0.5);
      });
      const end = _hdAdd(_hdAdd(at, _hdMul(t, l * 0.97)), _hdMul(out, l * 0.08));
      handSliver(B.pig, end, _hdUnit(_hdAdd(t, _hdMul(out, 0.06))), e, L * (0.13 + 0.08 * rnd()), 0.0003, 0, handLit(tip, 0.4), handLit(tip, 0.4));
      // Ripe, it opens on its inner side and shows the dark grain.
      if (old > 0.6 && !S.dry && rnd() < 0.6) G.scale(B, _hdAdd(_hdAdd(at, _hdMul(t, l * 0.16)), _hdMul(out, -L * 0.012)), t, e, l * 0.66, L * 0.075, C.grain, C.grain, 0, 0.2);
      for (const f of [1, -1]) {
        const line = LEMMA.map(([x, r, phi]) => _hdAdd(_hdAdd(at, _hdMul(t, l * x)), _hdAdd(_hdMul(out, deep * r * Math.cos(phi) + 0.085 * l * x * x), _hdMul(e, f * half * r * Math.sin(phi)))));
        handFringe(B.fuzz, line, _hdUnit(_hdAdd(_hdMul(e, f * 0.8), _hdMul(out, -0.6))), (k) => L * 0.036 * (1 - 0.3 * k), handLit(handMix(S.dry ? C.pale : C.hair, back, 0.25), 0.6), HAND_COAT, 1.1);
      }
    }
  }
  // The head: its axis carries the culm's own arch over to one side and down, and from each joint threads arch out and hang, each with one to three spikelets.
  function nodding(B, cp, az, rnd) {
    const T = G.T, S = G.S, C = G.colours(), q = handAlong(cp, 1), len = T.spike * (0.85 + 0.3 * rnd()) * (0.55 + 0.45 * S.grow), n = T.nodes, out = handDir(az + 1.1 * (rnd() - 0.5), 0);
    const nod = Math.min(1.2, 0.3 + 0.7 * S.nod), slack = 0.25 + 0.75 * Math.min(1, S.nod), at = (j) => 1 - Math.pow(1 - j / n, 1.45);
    const ax = arch(q.at, q.dir, _hdUnit(_hdAdd(_hdMul(q.dir, 1 - nod), _hdMul(_hdAdd(_hdMul(out, 0.75), [0, -0.62, 0]), nod))), len, 9);
    const stalk = S.dry ? C.dry : handMix(C.culm, C.seed, S.tone), line = S.dry ? C.dry : handMix(C.branch, C.seed, S.tone);
    if (!B.whole()) {
      G.thread(B, ax, 0.0012, stalk, 0.6);
      for (let b = 0; b < 9; b++) {
        const j = handAlong(ax, at(b * 0.6)), f = handRing(j.dir, b * 2.4, 0.9), p = _hdAdd(j.at, _hdMul(_hdUnit(_hdAdd(f.r, _hdMul(out, 0.6))), 0.06 * (1 - b / 14)));
        handSliver(B.pig, j.at, _hdUnit(_hdSub(p, j.at)), f.n, 0.06 * (1 - b / 14), 0.0016, 0, handLit(line, 0.3), handLit(line, 0.3));
        handSliver(B.pig, p, [0, -1, 0], handDir(b * 1.9, 0), T.grain, 0.0032, 1, handLit(C.h0, 0.4), handLit(C.h0, 0.4));
      }
      return;
    }
    handTube(B.pig, ax, (k) => T.thick * 0.42 * (1 - 0.72 * k), 4, handLit(stalk, 0.2));
    const hang = (p, d0, away, l, m) => {
      const d1 = _hdUnit(_hdAdd(_hdMul(d0, 1 - slack), _hdMul(_hdAdd(_hdMul(away, 0.2 + 0.2 * rnd()), [0, -1, 0]), slack))), bp = arch(p, d0, d1, l, 8);
      handTube(B.pig, bp, (k) => 0.00026 * (1 - 0.35 * k), 3, handLit(line, 0.3));
      for (let i = 0; i < m; i++) {
        if (S.dry && rnd() < 0.35) continue;
        const e = handAlong(bp, i ? 0.62 - 0.24 * (i - 1) : 1), st = i ? handPath(e.at, _hdUnit(_hdAdd(e.dir, _hdMul(handRing(e.dir, rnd() * 6.283, 1.5).t, 0.35))), d1, l * (0.26 + 0.2 * rnd()), 4) : [bp[7], bp[8]];
        if (i) G.thread(B, st, 0.00042, line, 0.7);
        const d = _hdUnit(_hdAdd(_hdUnit(_hdSub(st[st.length - 1], st[st.length - 2])), [0, -0.8 * slack, 0]));
        brome(B, st[st.length - 1], d, _hdTurn(_hdPerp(d), d, rnd() * 6.283), T.grain * (0.86 + 0.22 * rnd()) * (S.grow < 1 ? 0.8 : 1), rnd);
      }
    };
    for (let j = 0; j < n; j++) {
      const k = j / n, p = handAlong(ax, at(j)), w = k < 0.2 ? 2 + (rnd() < 0.6 ? 1 : 0) : k < 0.55 ? 2 : 1;
      for (let b = 0; b < w; b++) {
        const f = handRing(p.dir, rnd() * 6.283, 1.57), r = _hdUnit(_hdAdd(f.t, _hdMul(out, 0.9))), d0 = _hdUnit(_hdAdd(_hdMul(p.dir, 0.9), _hdMul(r, 0.35 + 0.45 * S.open * rnd())));
        hang(p.at, d0, r, T.reach * len * (1 - 0.68 * k) * (0.7 + 0.45 * rnd()), k < 0.2 ? 2 + (rnd() < 0.5 ? 1 : 0) : k < 0.6 ? 1 + (rnd() < 0.7 ? 1 : 0) : 1);
      }
    }
    hang(ax[9], _hdUnit(_hdSub(ax[9], ax[8])), out, len * 0.12, 1);
  }

  const KINDS = {
    'anthoxanthum hirtum': {
      green: '#6d922f', head: tulips, build: stand, foot: 0.42, spread: 0.42, tall: [0.72, 0.28], culms: [14, 13, 12], thick: 0.0011, tufts: [54, 28],
      blade: { n: 0, far: 0, len: 0.56, most: 0.6, wid: 0.0046, lean: 0.3, arch: 0.9, rows: 7, cols: 1, fat: 2.2 },
      stem: { n: 3, to: 0.52, len: 0.035, sheath: 0.12, wrap: 1.25, knee: 1.45 }, thatch: 0, spike: 0.06, over: 1, fling: 0.45, stays: 0.88,
      nodes: 6, reach: 0.46, droop: 1.2, nod: 0.12, grain: 0.0058, plump: 0.44,
      col: { culm: '#75893f', sheath: '#8d9d52', joint: '#6d5a3c', f0: '#7b8030', h0: '#c1bd6e', f1: '#76532f', h1: '#b2965a', h2: '#5f2632', paper: '#f3e8c4', branch: '#955550', twig: '#aca762',
             seed: '#cfab62', ripeFoot: '#a67439', dry: '#c0b195', anther: '#efe3a0' } },
    'bromus ciliatus': {
      green: '#7ba45e', head: nodding, say: { skin: 'pubescent' }, foot: 0.3, spread: 0.42, tall: [0.8, 0.2], culms: [9, 8, 7], shoots: 4, apart: 1, thick: 0.0016,
      blade: { n: 18, far: 8, len: 0.32, most: 0.3, wid: 0.0066, lean: 0.55, arch: 1.7, rows: 8, cols: 2, fat: 1.8 },
      stem: { n: 6, to: 0.7, len: 0.25, sheath: 0.11, wrap: 1.3, knee: 1.75, out: 0.5 }, thatch: 8, spike: 0.16, over: 0.4, fling: 0.75,
      nodes: 6, reach: 0.62, grain: 0.0235,
      col: { culm: '#6f8a3a', sheath: '#8ba35c', joint: '#2f241d', branch: '#66803a', h0: '#a2b04c', h1: '#d3d6a4', h2: '#c0b184', hair: '#f6f4ec', seed: '#c9b189', husk: '#e6dac2', grain: '#74502f', dry: '#c2b49c', pale: '#ddd6c9', thatch: '#b9a983' } },
  };
  HAND_MODELS['anthoxanthum hirtum'] = G.model('anthoxanthum hirtum', Object.assign(KINDS['anthoxanthum hirtum'], { say: { skin: 'glossy' } }));
  HAND_MODELS['bromus ciliatus'] = G.model('bromus ciliatus', KINDS['bromus ciliatus']);
})();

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

  // One glume: half of the spikelet's shell. From `o` along `d`, its back to `s` and its two
  // margins toward `e` and away from it: [how far up, how far out, how far round to its margins].
  const SHELL = [[0.12, 0.68, 1.6], [0.42, 1, 1.66], [0.72, 0.62, 1.35]];
  function glume(B, o, d, s, e, L, R, gape, col) {
    const part = B.pig, base = part.pos.length / 3;
    _hdVert(part, o, col(0, 0), 9, 0);
    for (const [x, r, phi] of SHELL) {
      for (let j = -2; j <= 2; j++) {
        const a = phi * j / 2;
        _hdVert(part, _hdAdd(_hdAdd(o, _hdMul(d, L * x)), _hdAdd(_hdMul(s, R * r * 0.92 * Math.cos(a) + gape * L * x * x), _hdMul(e, R * r * 1.06 * Math.sin(a)))), col(x, j / 2), 9, 0);
      }
    }
    _hdVert(part, _hdAdd(_hdAdd(o, _hdMul(d, L)), _hdMul(s, gape * L + R * 0.08)), col(1, 0), 9, 0);
    for (let j = 0; j < 4; j++) {
      const a = base + 1 + j, z = a + 10;
      part.idx.push(base, a + 1, a, z, z + 1, base + 16);
      for (let i = 0; i < 2; i++) { const p = a + 5 * i; part.idx.push(p, p + 1, p + 5, p + 1, p + 6, p + 5); }
    }
  }
  // One spikelet: two glumes about three florets, whose tips stand between theirs.
  function tulip(B, o, d, L, hue, rnd) {
    const T = G.T, S = G.S, C = G.colours(), s = _hdTurn(_hdPerp(d), d, rnd() * 6.283), e = _hdCross(d, s), v = 0.84 + 0.3 * rnd(), R = L * T.plump * 0.5 * (0.92 + 0.16 * rnd());
    const ripe = _hdMul(S.dry ? C.dry : C.seed, v), body = handMix(_hdMul(handMix(C.h0, C.h1, hue), v), ripe, S.tone), dark = handMix(handMix(body, C.h2, 0.25 + 0.5 * hue), ripe, S.tone * 0.5);
    const paper = _hdMul(handMix(C.paper, ripe, S.tone * 0.15), 0.94 + 0.12 * rnd()), gape = S.open * 0.22 * rnd() * rnd() + 0.01;
    const thin = 0.55 + 0.35 * rnd() - 0.2 * S.tone, blush = (rnd() < 0.55 ? 0.3 + 0.4 * rnd() : 0) * (1 - S.tone), flush = handMix(body, C.h2, blush);
    // Its foot dark, its body to the middle, thin and papery above and along its margins.
    const col = (x, u) => {
      const a = Math.abs(u), p = x < 0.3 ? 0 : x < 0.6 ? (a === 1 ? 0.35 : 0) : x < 0.9 ? thin - (a ? 0 : 0.15) : 1;
      return handLit(handMix(x < 0.05 ? dark : x < 0.3 ? handMix(dark, body, 0.6) : _hdMul(a ? flush : body, a === 0.5 ? 1.05 : 0.97), paper, p), 0.4 + 0.4 * p);
    };
    glume(B, o, d, s, e, L, R, gape, col);
    glume(B, o, d, _hdMul(s, -1), e, L * 0.95, R * 0.95, gape * 0.8, col);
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
    const T = G.T, S = G.S, C = G.colours(), q = handAlong(cp, 1), len = T.spike * (0.8 + 0.4 * rnd()) * (0.55 + 0.45 * S.grow), hue = rnd();
    const n = T.nodes, at = (j) => 1 - Math.pow(1 - j / n, 2.1), spread = S.grow < 1 ? 0.35 : 0.6 + 0.4 * S.open, red = S.dry ? C.dry : handMix(C.branch, C.seed, S.tone * 0.25), green = S.dry ? 0 : 1 - 0.6 * S.tone;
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
    const sprig = (p, d0, d1, l, m) => {
      const bp = wavy(p, d0, d1, l, Math.max(3, Math.round(l / 0.0026)), 0.0005, rnd);
      const shift = rnd() * 6.283, some = green * (0.3 + 0.7 * rnd());
      handTube(B.pig, bp, (k) => 0.00014 * (1 - 0.3 * k), 3, (k) => handLit(handMix(red, C.twig, some * (0.5 + 0.5 * Math.sin(k * 9 + shift))), 0.3));
      for (let i = 0; i < m; i++) {
        if (S.dry && rnd() < 0.4) continue;
        const k = 1 - 0.5 * i / Math.max(1, m - 1) * (m > 2 ? 1 : 0.5), e = handAlong(bp, k), f = handRing(e.dir, i * 2.6 + rnd(), i ? 0.65 + 0.3 * rnd() : 0.05);
        const aim = _hdUnit(_hdAdd(_hdAdd(_hdMul(e.dir, 1), _hdMul(f.r, i ? 0.35 : 0)), [0, -0.5 * T.droop * (0.5 + rnd()), 0]));
        const st = i ? handPath(e.at, f.t, aim, 0.0018 + 0.003 * rnd(), 2) : [e.at];
        if (i) G.thread(B, st, 0.00026, red, 0.9);
        tulip(B, st[st.length - 1], i ? aim : _hdUnit(_hdAdd(e.dir, [0, -0.15 * T.droop, 0])), T.grain * (0.88 + 0.24 * rnd()), Math.max(0, Math.min(1, hue + 0.5 * (rnd() - 0.5))), rnd);
      }
    };
    for (let j = 0; j < n; j++) {
      const k = j / n, w = k < 0.2 ? 2 + (rnd() < 0.4 ? 1 : 0) : k < 0.7 ? 2 : 1 + (rnd() < 0.3 ? 1 : 0), d = _hdUnit(_hdSub(ax[j + 1], ax[j]));
      for (let b = 0; b < w; b++) {
        const f = handRing(d, j * 1.8 + b * 6.283 / w + rnd() * 0.7, (1.15 - 0.4 * k) * spread * (0.75 + 0.45 * rnd()));
        const l = len * T.reach * (1 - 0.78 * k) * (0.7 + 0.5 * rnd());
        sprig(ax[j], f.t, _hdUnit(_hdAdd(_hdMul(f.r, 0.9), [0, 0.5 * k - T.droop * spread * (1.15 - k) * (0.5 + rnd()), 0])), l, Math.max(2, Math.round((5.6 - 3.9 * k) * (0.7 + 0.55 * rnd()))));
      }
    }
    sprig(ax[n], _hdUnit(_hdSub(ax[n], ax[n - 1])), over, len * 0.06, 3);
  }

  // Its leaves come up apart from the stems that flower, on shoots of their own: a short stem of
  // sheaths, and three or four long blades leaving it one above the other, by turns to either side.
  function stand(B, o) {
    const T = G.T, S = G.S, C = G.colours(), rnd = o.rnd, foot = o.W * T.foot, most = Math.min(T.blade.len, o.H * T.blade.most), n = B.n(T.tufts[0], T.tufts[1]);
    for (let i = 0; i < n; i++) {
      const u = (i + 0.5) / n, az = i * 2.39996 + rnd() * 0.7, r = foot * Math.sqrt(u), h = (0.05 + 0.08 * rnd()) * (S.dry ? 0.6 : 1), way = rnd() * 6.283, lean = 0.3 * Math.sqrt(u) * rnd();
      const a = [Math.cos(az) * r, 0, Math.sin(az) * r], t = handDir(az, 1.57 - lean), per = B.n(3 + (rnd() < 0.5 ? 1 : 0), 2);
      if (B.whole()) handTube(B.pig, [a, _hdAdd(a, _hdMul(t, h))], (k) => 0.0016 - 0.0006 * k, 3, (k) => handLit(k ? (S.dry ? C.dry : C.sheath) : C.sheathFoot || C.dry, 0.25));
      for (let b = 0; b < per; b++) {
        if (S.dry && rnd() < 0.3) continue;
        const k = b / (per - 1), way2 = (b % 2 ? way + 3.1416 : way) + rnd() - 0.5, el = 1.5 - lean * 0.6 - (0.1 + 0.42 * rnd()) * (1.15 - k);
        G.blade(B, _hdAdd(a, _hdMul(t, h * (0.25 + 0.72 * k))), way2, S.dry ? el * 0.75 : el, most * (0.55 + 0.4 * rnd() + 0.15 * k) * (S.dry ? 0.8 : 1), T.blade.arch * (0.25 + 1.5 * rnd() * rnd()) * (S.dry ? 1.7 : 1), rnd);
      }
    }
    if (S.head) G.build(B, o);
  }

  const KINDS = {
    'anthoxanthum hirtum': {
      green: '#5f8f35', head: tulips, build: stand, foot: 0.4, spread: 0.42, tall: [0.72, 0.28], culms: [14, 13, 12], thick: 0.0011, tufts: [54, 28],
      blade: { n: 0, far: 0, len: 0.56, most: 0.6, wid: 0.0046, lean: 0.3, arch: 0.9, rows: 7, cols: 1, fat: 2.2 },
      stem: { n: 3, to: 0.52, len: 0.035, sheath: 0.12, wrap: 1.25, knee: 1.45 }, thatch: 0, spike: 0.06, over: 1, fling: 0.45, stays: 0.45,
      nodes: 6, reach: 0.46, droop: 1.2, nod: 0.12, grain: 0.0056, plump: 0.43,
      col: { culm: '#6f8440', sheath: '#86984f', joint: '#6d5a3c', h0: '#929b45', h1: '#8a7434', h2: '#5a2230', paper: '#e6dfc4', branch: '#86484a', twig: '#a39d56', seed: '#bd9548', dry: '#bcae92', anther: '#efe3a0' } },
  };
  HAND_MODELS['anthoxanthum hirtum'] = G.model('anthoxanthum hirtum', Object.assign(KINDS['anthoxanthum hirtum'], { say: { skin: 'glossy' } }));
})();

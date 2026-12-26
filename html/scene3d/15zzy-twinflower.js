// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// A plant made by hand (V5.01, F369): TWINFLOWER (Linnaea borealis), 0.1 m tall, a mat 0.45 m across. Read from iNaturalist
// photographs (their ids in brackets). The owner has not reviewed it.
//
// * Thread-thin red-brown runners over the ground (510108802, 564975796), and along them short shoots that stand 1.5 to 4 cm,
//   each with two or three pairs of leaves set crosswise, so that from above the mat is little four-leaved rosettes, edge to
//   edge and over one another (147663097, 43377713, 307393101).
// * A leaf is round to egg-shaped, 1 to 1.7 cm, two or three blunt teeth a side near its tip, shining, its side veins sunk
//   (43377713, 519984065, 508550987). It stays all winter and darkens to bronze (120975603, 331038568).
// * Flower stalks, bare red-brown threads 7 to 10 cm tall, fork into two that arch out like a lamp post, a bell hanging from
//   each (297803382): 1.1 cm, five round lobes, pale pink, deeper toward the top and striped rose within (76108926, 43377713).
//   A mat this size carries about twenty.
// * After: the same forks with a speck of a fruit in two green scales, browning (307393101, 95848989).
//
// Estimate: how many stalks a mat of this size carries.
(function () {
  const add = _hdAdd, sub = _hdSub, mul = _hdMul, unit = _hdUnit, lit = handLit, mix = handMix, TAU = 6.2832, GOLD = 2.39996;
  const C = {}, hex = (h) => C[h] || (C[h] = handRgb(h)), own = (h, through) => lit(hex(h), through == null ? 0.15 : through);

  // One leaf: round-ended, two or three blunt teeth a side toward its tip, little to see on it but the midrib. t: its tint.
  const ROUND = (x) => (x < 0.55 ? 0.24 + 0.76 * Math.pow(Math.sin(1.5708 * x / 0.55), 0.9) : Math.sqrt(Math.max(0, 1 - Math.pow((x - 0.55) / 0.47, 2.3))));
  function leaf(B, at, dir, up, len, t, rnd) {
    const rows = B.n(7, 2), teeth = B.whole() ? 0.045 : 0, arch = 0.26 + 0.2 * rnd();
    const face = handSurface(at, dir, up, { len: len, wid: len * (0.78 + 0.12 * rnd()), cup: 0.16 + 0.2 * rnd(), bend: (x) => 0.12 - arch * x, profile: (x) => ROUND(x) * (x > 0.5 ? 1 + teeth * Math.cos(Math.PI * rows * x) : 1) });
    handSkin(B.leaf, face, rows, B.n(2, 1), (x, u) => mul(t, 0.88 + 0.14 * x + 0.06 * u * u), null, (x, u) => [u, 0.05 + 0.3 * x]);
  }

  function build(B, o) {
    const { rnd, H, W, stage } = o, s = Math.min(1.15, H / 0.1), N = B.n(180, 32), feet = [], cold = stage === 'rest', p1 = rnd() * 6, p2 = rnd() * 6;
    for (let i = 0; i < N; i++) {
      // Shoots stand over the whole mat, and its edge runs in and out.
      const az = i * GOLD + 0.5 * (rnd() - 0.5), r = W * 0.475 * Math.sqrt((i + 0.4) / N) * (0.93 + 0.13 * rnd()) * (1 - 0.2 * Math.max(0, 0.6 * Math.sin(3 * az + p1) + 0.5 * Math.sin(5 * az + p2)));
      feet.push([Math.cos(az) * r, 0.002, Math.sin(az) * r]);
    }
    const bark = own('#7a5a46', 0.15), young = own('#a08056', 0.2);
    for (let i = 0; i < N; i++) {
      // Two in three lie along the ground with their pairs flat to each side; the third turns up its end.
      const lies = i % 3 !== 0, az = rnd() * TAU, h = lies ? (0.021 + 0.014 * rnd()) * s : (0.005 + 0.011 * rnd() * rnd()) * s * (i % 9 ? 1 : 1.5), f = feet[i], from = lies ? add(f, [-Math.cos(az) * h * 0.5, 0.002, -Math.sin(az) * h * 0.5]) : f, pts = lies ? handPath(from, handDir(az, 0.2), handDir(az, 0.1), h, B.n(3, 1), 1) : handPath(f, handDir(az, 1.1), handDir(az, 1.45), h, B.n(3, 1), 1);
      // The runner it stands on, from a neighbour nearer the middle.
      if (i > 12 && (B.whole() || i % 3 === 0)) { const p = feet[i - 13], m = add(mul(add(p, f), 0.5), [0.012 * (rnd() - 0.5), 0.003 + 0.004 * rnd(), 0.012 * (rnd() - 0.5)]); handTube(B.pig, [p, m, f], 0.00055, 3, bark, 0); }
      handTube(B.pig, pts, 0.0005, 3, young, 0);
      const pairs = B.whole() ? (lies ? 3 : 2) : 1, turn = rnd() * TAU, fresh = rnd(), t0 = 0.74 + 0.26 * rnd();
      for (let j = 0; j < pairs; j++) {
        const top = j === pairs - 1, q = handAlong(pts, pairs < 2 ? (lies ? 0.5 : 1) : lies ? [0.1, 0.68, 1][j] : 0.1 + 0.9 * j / (pairs - 1));
        for (let e = 0; e < 2; e++) {
          const crossed = lies && top && B.whole(), len = (lies ? (top ? 0.0128 : 0.0152) : top ? 0.0118 : 0.0158) * (0.8 + 0.4 * rnd()) * s * (B.whole() ? 1 : 1.7), el = crossed ? (e ? 0.75 : 0.35) + 0.25 * rnd() : 0.14 + 0.16 * j + 0.26 * rnd(), side = crossed ? az + (e ? Math.PI : 0) + 0.4 * (rnd() - 0.5) : az + (e ? -1 : 1) * (1.25 + 0.4 * rnd()), g = lies ? { t: handDir(side, el), n: handDir(side, el + 1.5708) } : handRing(q.dir, turn + j * 1.5708 + e * Math.PI + 0.3 * (rnd() - 0.5), (top && B.whole() ? 1.28 : 1.44) + 0.2 * (rnd() - 0.5));
          const st = add(q.at, mul(g.t, 0.0018 * s)); if (B.whole() && !lies) handTube(B.pig, [q.at, st], 0.00045, 3, young, 0);
          // The end pair is this year's, a little yellower; an old leaf here and there is going bronze.
          const old = !top && rnd() < (cold ? 0.8 : stage === 'seed' ? 0.2 : 0.06), v = t0 * (0.92 + 0.16 * rnd());
          leaf(B, st, g.t, g.n, len, old ? [v * 1.5, v * 0.78, v * 0.8] : cold ? [v * 1.08, v * 0.82, v * 0.84] : top && !lies ? [v * (1.05 + 0.22 * fresh), v * (1.02 + 0.1 * fresh), v * (0.96 - 0.1 * fresh)] : [v * 0.95, v * 0.97, v * 0.95], rnd);
        }
      }
    }
    // Runners trail out past its edge into the litter, a pair of small leaves at every joint and a tuft at the end.
    for (let i = 0, m = B.n(8, 3); i < m; i++) {
      const az = i * TAU / m + 0.7 * rnd(), long = Math.min(0.1, W * 0.26) * (0.5 + 0.5 * rnd()), pts = handPath([Math.cos(az) * W * 0.4, 0.003, Math.sin(az) * W * 0.4], handDir(az + 0.5 * (rnd() - 0.5), 0.04), handDir(az + 1.3 * (rnd() - 0.5), 0.01), long, B.n(6, 2), 1), joints = B.n(Math.max(2, Math.round(long / 0.017)), 2);
      handTube(B.pig, pts, 0.0006, 3, bark, 0);
      for (let j = 1; j <= joints; j++) {
        const q = handAlong(pts, j / joints), a = Math.atan2(q.dir[2], q.dir[0]), end = j === joints, v = 0.74 + 0.26 * rnd();
        for (let e = 0; e < (end ? 3 : 2); e++) { const side = a + (e === 2 ? 0 : (e ? -1 : 1) * (1.2 + 0.4 * rnd())), el = 0.12 + 0.3 * rnd(); leaf(B, add(q.at, mul(handDir(side, el), 0.0016 * s)), handDir(side, el), handDir(side, el + 1.5708), (end ? 0.0105 : 0.0125) * (0.8 + 0.4 * rnd()) * s * (B.whole() ? 1 : 1.5), cold ? [v * 1.08, v * 0.82, v * 0.84] : [v, v, v * 0.95], rnd); }
      }
    }
    if (stage === 'leaf' || cold) return;
    const M = B.n(20, 7), old = stage === 'seed', wire = own(old ? '#74503a' : '#9a5a44', 0.2);
    for (let i = 0; i < M; i++) {
      const az = i * GOLD + 1.1, r = W * 0.42 * Math.sqrt((i + 0.35) / M), foot = [Math.cos(az) * r, 0.003, Math.sin(az) * r], lean = rnd() * TAU, tall = H * (0.66 + 0.24 * rnd()), pts = handPath(foot, handDir(lean, 1.35), handDir(lean + 1, 1.5), tall, B.n(5, 2), 1), top = handAlong(pts, 1), out = rnd() * TAU;
      handTube(B.pig, pts, (k) => (0.00058 - 0.00016 * k) * s, B.n(4, 3), wire, 0);
      const bare = old || (stage === 'full' && rnd() < 0.5), shut = stage === 'flower' && i % 3 === 1;      // (one pair in three still in bud)
      for (let e = 0; e < 2; e++) {
        const d = handDir(out + e * Math.PI + 0.3 * (rnd() - 0.5), 0), arm = handPath(top.at, unit(add(mul(d, 0.5), [0, 1, 0])), unit(add(mul(d, 0.42), [0, bare ? -0.2 : -1, 0])), (0.0155 + 0.004 * rnd()) * s, B.n(7, 2), 1.7), end = handAlong(arm, 1), a = unit(add(end.dir, [0, -0.6, 0]));
        handTube(B.pig, arm, 0.0004 * s, B.n(4, 3), wire, 0);
        if (B.whole()) { const b = handRing(top.dir, out + e * Math.PI + 1.57, 0.9); handKite(B.pig, top.at, b.t, _hdCross(b.t, b.n), 0.0035 * s, 0.0009 * s, 0.4, wire, wire); }
        fruit(B, end.at, a, old, bare, s);
        if (shut) { const l = (0.0062 + 0.0022 * rnd()) * s; handLathe(B.pig, add(end.at, mul(a, 0.0014 * s)), a, [[0, l * 0.12], [l * 0.3, l * 0.2], [l * 0.68, l * 0.3], [l * 0.9, l * 0.2], [l, 0]], B.n(9, 4), (k, w) => lit(mul(mix(hex('#c2628a'), hex('#e6a5bd'), k), Math.cos(w * 5) > 0.5 ? 0.9 : 1.04), 0.45)); }
        else if (!bare) bell(B, add(end.at, mul(a, 0.0016 * s)), a, s * (0.92 + 0.2 * rnd()), rnd);
      }
    }
  }
  // What a bell hangs from, and what is left of it after: a speck of a seed vessel between two green scales.
  function fruit(B, c, a, old, bare, s) {
    const r = (bare ? 0.0013 : 0.0009) * s;
    handLathe(B.pig, c, a, handEgg(r * 2.4, r, B.n(4, 2), 0.9, 0.7), B.n(6, 3), () => own(old ? '#6f5a34' : '#7f8a48', 0.2));
    for (let e = 0; e < 2 && B.whole(); e++) { const g = handRing(a, e * Math.PI, 0.35); handKite(B.pig, add(c, mul(g.r, r * 0.7)), g.t, _hdCross(g.t, g.n), 0.0028 * s, 0.0019 * s, 0.45, own(old ? '#77603a' : '#8a7a48'), own(old ? '#8d7346' : '#a06a5a')); }
    if (bare && B.whole()) handSliver(B.pig, add(c, mul(a, r * 2.2)), a, _hdPerp(a), 0.004 * s, 0.0004, 0, own('#8d6a50'), own('#a9886a'));
  }
  // The bell: a funnel that opens at its lower half into five round lobes, a little turned out, striped inside.
  function bell(B, c, a, s, rnd) {
    const P = B.pig, m = B.n(30, 5), rows = B.n(6, 2), u = _hdPerp(a), v = _hdCross(a, u), base = P.pos.length / 3, ph = rnd() * TAU, len = 0.0122 * s, deep = rnd(), whole = B.whole();
    const top = mix(hex('#d07a9c'), hex('#df9bb5'), deep), low = mix(hex('#f0c3d2'), hex('#f8dde6'), deep), inn = hex('#fbe9ee'), rose = hex('#cf6d92'), sun = hex('#eec25a');
    for (let i = 0; i <= rows; i++) {
      const k = i / rows, wide = (0.0009 + 0.0009 * k + 0.0026 * Math.pow(k, 1.7) + 0.0011 * Math.pow(k, 7)) * s;
      for (let j = 0; j < m; j++) {
        const an = j / m * TAU, off = Math.abs(((5 * an / TAU + 0.5) % 1) - 0.5) * 2, lobe = whole ? Math.sqrt(Math.max(0, 1 - off * off)) : 1 - off, z = len * k * (1 - 0.33 * Math.pow(k, 3) * (1 - lobe)), r = wide * (1 + 0.24 * Math.pow(k, 6) * lobe - 0.06 * Math.pow(k, 2) * (1 - lobe));
        const p = add(add(c, mul(a, z)), add(mul(u, Math.cos(an + ph) * r), mul(v, Math.sin(an + ph) * r))), str = Math.cos(5 * an) > 0.8 && k > 0.35 && k < 0.95;
        _hdVert(P, p, lit(mix(top, low, Math.pow(k, 0.7)), 0.7), 9, 0, k < 0.6 && Math.cos(an) > 0.6 ? mix(inn, sun, 0.7) : str ? mix(rose, inn, 0.25 + 0.5 * Math.pow(k, 3)) : inn);
      }
    }
    for (let i = 0; i < rows; i++) for (let j = 0; j < m; j++) { const p = base + i * m + j, q = base + i * m + (j + 1) % m; P.idx.push(p, q, p + m, q, q + m, p + m); }
  }

  HAND_MODELS['linnaea borealis'] = { key: 'linnaea borealis', variants: 2, leaf: '#468332', card: { texel: 0.002 }, build: build,
    stage: (p, month) => {
      if (typeof diedBack === 'function' && diedBack(p, month)) return 'rest';
      if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
      const ph = handPhase(month, p.bloom_start || 6, p.bloom_end || 7);
      return ph < -2.5 || ph > 5.5 ? 'rest' : ph < 0 ? 'leaf' : ph < 0.99 ? 'flower' : ph <= 1 ? 'full' : 'seed';
    } };
})();

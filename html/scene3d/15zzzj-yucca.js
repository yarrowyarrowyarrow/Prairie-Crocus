// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── Soapweed yucca, made by hand (V5.19, F402) ──────────────────────────────
// *Yucca glauca*: one to three crowns close together, each a stiff half-globe of narrow
// blue-green swords from one point, its dead ones laid down under it; out of each, in
// June, a stout stalk packed with hanging cream bells, then fat ribbed pods that stand
// up, split at the top and stay all winter.
//
// Until now 24-succulents.js drew its swords and its stalks by rule (`p.drawn`), a dozen
// flat blades and a spray of small round flowers over them.
//
// What each photograph (iNaturalist, by id) gave:
//   580762882  one crown from above: some hundred and fifty blades every way from one point,
//              straight, blue-white, each with a pale edge; 266310669 and 598272694 the
//              same from the side, two hundred and more, low ones level and a little sagging,
//              tips brown; two white stubbed stalks of other years standing in one.
//   497739950, 280431004  dead blades, tan, a third as many as live ones, hanging to the ground.
//   206993867  a stalk in full flower: bells as close as scales, 45 to 50 mm long and nearly
//              as broad, six broad pointed petals, a keel down each, tips turned out, yellow-green.
//   212731287  the same going over: cream bells flushed rose, those at the foot of the
//              stalk crumpled and tan; 117308596 four stalks, rose-brown, shut at the top.
//   247707270, 43818522  how the stalks stand: from among the blades to half as high again,
//              leaning out from one another.
//   635174546, 45358336  pods, green and grey-white, 5 to 6 by 3 cm, six-ribbed, blunt,
//              a dozen a stalk in threes and fours, upright; curled stubs of the flowers that set none.
//   183483498, 291109885  the same brown and open at the top; 250180552 green out of the snow.
//
// Estimated: how the spear looks as it rises in May, which no photograph shows; that a
// plant under half its height does not flower; how many stalks of the last year stand on.

(function () {
  const GREEN = '#868f80';
  const TONE = { deep: '#69755f', light: '#a0ab9c', edge: '#cdd1bd', foot: '#d0d0b2', tip: '#6e5238', dead: ['#817061', '#d0bd9f'] };
  const STALK = { live: ['#8f9d6c', '#a8a67e'], dry: ['#8a7d6a', '#b0a390'], old: ['#a09888', '#d8d4c6'], stub: ['#a89a6c', '#d6caa2'] };
  const BELL = { long: 0.049, wide: 0.0205, in_: '#ebe5bd', shade: '#cfd092', out: ['#c8cb8a', '#e0dcac'], rose: '#a56d70', shut: ['#cfc79c', '#a2706c'], gone: ['#8e7a5e', '#c8ae76'], heart: '#cfdc9e', dust: '#efe2a6' };
  const POD = { long: 0.052, wide: 0.0148, green: ['#838f72', '#bcc7ad'], dry: ['#74644f', '#ab9a7e'], dark: '#2f2620', husk: '#c2ad84' };
  // By stage: what each stalk carries, how far up it has come, and how many of last year's stand beside it.
  const STAGES = {
    leaf:    {},
    spring:  { old: 1 },
    budded:  { stalks: 1, up: 0.66, bells: 'shut', old: 1 },
    flower:  { stalks: 1, up: 1, bells: 'open', shut: 0.24, old: 1 },
    late:    { stalks: 1, up: 1, bells: 'open', shut: 0.08, gone: 0.52 },
    seed:    { stalks: 1, up: 1, pods: 'green' },
    rest:    { stalks: 1, up: 1, pods: 'dry' },
  };
  const _C = {}, C = (hex) => _C[hex] || (_C[hex] = handRgb(hex)), BASE = C(GREEN), SPIN = 2.39996;
  const own = (rnd) => mulberry32(1 + Math.floor(rnd() * 1e9));     // dice of its own: one part's rolls do not move the next's
  const span = (r, q) => r[0] + (r[1] - r[0]) * q;
  const tinted = (rgb, k) => [rgb[0] / BASE[0] * k, rgb[1] / BASE[1] * k, rgb[2] / BASE[2] * k];
  const table = (t, x) => { const f = Math.max(0, Math.min(1, x)) * (t.length - 1), i = Math.min(t.length - 2, Math.floor(f)); return t[i] + (t[i + 1] - t[i]) * (f - i); };

  // ── a blade ─────────────────────────────────────────────────────────────────
  // From `o` along `t`, straight and stiff: a channel, a pale line down either edge, a
  // broad pale foot and a brown point. [How far along, how wide, how far it has greyed.]
  const ROWS = [[0, 1.35], [0.34, 1], [0.76, 0.8], [0.95, 0.34], [0.972, 0.22], [1, 0.05]], ACROSS = [-1, -0.76, 0, 0.76, 1];
  function sword(B, o, t, up, len, wid, sag, tone, q) {
    const P = B.leaf, n0 = _hdUnit(_hdSub(up, _hdMul(t, _hdDot(up, t)))), n = _hdTurn(n0, t, 0.7 * (q() - 0.5)), s = _hdCross(n, t), at = P.pos.length / 3, m = 0.9 + 0.2 * q();
    const body = tinted(handMix(C(TONE.deep), C(TONE.light), tone), m), edge = tinted(C(TONE.edge), m), foot = tinted(handMix(C(TONE.foot), C(TONE.deep), 0.45), m), tip = tinted(C(TONE.tip), 1), chan = 0.34 + 0.2 * q();
    for (const [x, w] of ROWS) {
      const h = 0.5 * wid * w, c = _hdAdd(o, _hdAdd(_hdMul(t, len * x), [0, -sag * len * x * x, 0]));
      const mid = x > 0.96 ? tip : x < 0.05 ? foot : body, rim = x > 0.96 ? tip : x < 0.05 ? foot : edge;
      for (const u of ACROSS) _hdVert(P, _hdAdd(c, _hdAdd(_hdMul(s, h * u), _hdMul(n, chan * h * u * u))), Math.abs(u) > 0.9 ? rim : mid, u, 2 + x);
    }
    for (let i = 0; i < ROWS.length - 1; i++) for (let j = 0; j < 4; j++) { const a = at + 5 * i + j; P.idx.push(a, a + 5, a + 1, a + 1, a + 5, a + 6); }
  }
  // A dead one: off the crown's foot, down, and out along the ground.
  function fallen(B, o, az, len, wid, q) {
    const P = B.pig, d = handDir(az, 0), s = [-d[2], 0, d[0]], c0 = handMix(C(TONE.dead[0]), C(TONE.dead[1]), q()), kink = 0.5 * (q() - 0.5), at = P.pos.length / 3, lift = 0.004 + 0.016 * q();
    const rows = B.whole() ? [0, 0.22, 0.5, 0.78, 1] : [0, 0.4, 1];
    rows.forEach((x, i) => {
      const y = x < 0.5 ? o[1] + (lift - o[1]) * Math.sin(Math.PI * x) : lift * (1.2 - 0.8 * x), h = 0.5 * wid * (x < 0.05 ? 1.4 : x > 0.95 ? 0.15 : 1 - 0.3 * x);
      const c = [o[0] + d[0] * len * x + s[0] * kink * len * x * x, Math.max(0.003, y), o[2] + d[2] * len * x + s[2] * kink * len * x * x], k = 0.82 + 0.3 * x, col = handLit(_hdMul(c0, k), 0.15), rim = handLit(_hdMul(c0, k * 1.14), 0.15);
      for (const u of [-1, 0, 1]) _hdVert(P, [c[0] + s[0] * h * u, c[1] + (u ? 0.7 * h : 0), c[2] + s[2] * h * u], u ? rim : col, 9, 0);
      if (i) for (let j = 0; j < 2; j++) { const a = at + 3 * (i - 1) + j; P.idx.push(a, a + 3, a + 1, a + 1, a + 3, a + 4); }
    });
  }

  // One crown at `c`, `n` blades up to `L` long, every way from straight up to a little under level.
  function crown(B, c, n, L, q0) {
    const whole = B.whole(), spin = q0() * 6.283, wid = 0.0098 * Math.pow(L / 0.5, 0.5);
    for (let i = 0; i < n; i++) {
      const q = own(q0), k = (i + 0.5) / n, up = 1 - 1.16 * k, el = Math.asin(Math.max(-0.16, Math.min(0.995, up + 0.1 * (q() - 0.5)))), az = spin + i * SPIN + 0.35 * (q() - 0.5), d = handDir(az, el), r = handDir(az, 0);
      const o = [c[0] + 0.016 * r[0] * (0.4 + k), c[1] + 0.045 * (0.7 - k), c[2] + 0.016 * r[2] * (0.4 + k)], len = L * (0.74 + 0.28 * Math.sin(Math.PI * Math.min(1, 0.16 + 0.8 * k))) * (0.84 + 0.2 * q());
      const flat = Math.cos(el), face = _hdUnit(_hdAdd([0, 1, 0], _hdMul(r, -0.6))), sag = 0.05 * flat * flat * (0.4 + q()), tone = 0.12 + 0.75 * q() - 0.2 * k;
      // (A low one's end does not go under the ground: it lies along it.)
      const drop = o[1] + len * d[1] - sag * len, t = drop < 0.012 ? _hdUnit([d[0], d[1] + (0.012 - drop) / len, d[2]]) : d;
      if (whole) sword(B, o, t, face, len, wid * (0.85 + 0.3 * q()), sag, tone, q);
      else { const side = _hdUnit(_hdCross(t, face)), col = tinted(handMix(C(TONE.deep), C(TONE.light), tone), 1); handKite(B.leaf, o, t, side, len, wid, 0.3, col, col); }
    }
    // A third as many dead, laid down under them.
    for (let i = 0, m = Math.round(n * (whole ? 0.36 : 0.12)); i < m; i++) {
      const q = own(q0), az = spin + 1 + i * SPIN + q();
      fallen(B, [c[0] + 0.02 * Math.cos(az), 0.6 * c[1], c[2] + 0.02 * Math.sin(az)], az, L * (0.5 + 0.45 * q()), wid * 0.8, q);
    }
  }

  // ── a bell ──────────────────────────────────────────────────────────────────
  // It hangs along `ax` from `o`: three broad pointed petals over three broader, each a part
  // of one round shape, keeled down its middle, its tip turned out. How far along, how far
  // out, how far round to either side (radians), at six places down it.
  const DOWN = [0, 0.07, 0.3, 0.6, 0.86, 1], OUT = [0.24, 0.64, 0.98, 1, 0.8, 0.74], ROUND = [0.75, 0.95, 1, 0.88, 0.48, 0.05];
  function petal(B, o, ax, az, s, open, inner, look) {
    const P = B.pig, U = _hdPerp(ax), V = _hdCross(ax, U), at = P.pos.length / 3, cols = inner ? 2 : 4, r0 = BELL.wide * s * (inner ? 0.92 : 1), l = BELL.long * s * (inner ? 0.97 : 1);
    DOWN.forEach((x, i) => {
      const flare = i > 3 ? (i - 3) * (0.16 * open - 0.03) : 0, half = ROUND[i] * (inner ? 1.1 : 0.92), z = l * x;
      for (let j = 0; j <= cols; j++) {
        const u = -1 + 2 * j / cols, a = az + u * half, keel = 1.06 - 0.15 * u * u, r = r0 * (OUT[i] + flare) * keel;
        const out = handMix(handMix(look.a, look.b, Math.min(1, 1.5 * x)), look.rose, look.flush * (u ? 0.6 : 1) * (0.3 + 0.7 * x)), face = handMix(look.deep, look.in_, Math.min(1, 0.25 + 1.5 * x));
        _hdVert(P, _hdAdd(o, _hdAdd(_hdMul(ax, z), _hdAdd(_hdMul(U, r * Math.cos(a)), _hdMul(V, r * Math.sin(a))))), handLit(face, 0.75), 9, 0, handLit(out, 0.75));
      }
    });
    for (let i = 0; i < DOWN.length - 1; i++) for (let j = 0; j < cols; j++) { const a = at + (cols + 1) * i + j, e = a + cols + 1; P.idx.push(a, e, a + 1, a + 1, e, e + 1); }
  }
  function bell(B, o, ax, s, open, flush, q) {
    const spin = q() * 6.283, tone = q(), look = { a: _hdMul(C(BELL.out[0]), 0.94 + 0.12 * tone), b: _hdMul(C(BELL.out[1]), 0.95 + 0.1 * tone), rose: C(BELL.rose), flush: flush, in_: C(BELL.in_), deep: C(BELL.shade) };
    if (!B.whole()) {
      const r = BELL.wide * s, l = BELL.long * s;
      handLathe(B.pig, o, ax, [[0, 0.3 * r], [0.3 * l, r], [l, 0.75 * r]], 5, (k) => handLit(handMix(look.a, look.b, k), 0.7));
      return;
    }
    for (let k = 0; k < 3; k++) petal(B, o, ax, spin + 1.0472 + k * 2.0944, s, open, true, look);
    for (let k = 0; k < 3; k++) petal(B, o, ax, spin + k * 2.0944 + 0.12 * (q() - 0.5), s, open * (0.7 + 0.6 * q()), false, look);
    // The pistil, stout and green, and six short stamens leaning from it: what is seen from below.
    const l = BELL.long * s, heart = C(BELL.heart), dust = C(BELL.dust);
    handLathe(B.pig, _hdAdd(o, _hdMul(ax, 0.06 * l)), ax, [[0, 0.0042 * s], [0.4 * l, 0.0046 * s], [0.62 * l, 0.0026 * s]], 5, (k) => handLit(_hdMul(heart, 0.8 + 0.25 * k), 0.4));
    for (let k = 0; k < 6; k++) { const f = handRing(ax, spin + k * 1.0472, 0.3); handKite(B.pig, _hdAdd(o, _hdAdd(_hdMul(ax, 0.1 * l), _hdMul(f.r, 0.0045 * s))), f.t, _hdCross(f.t, f.n), 0.42 * l, 0.0034 * s, 0.8, handLit(dust, 0.5), handLit(dust, 0.5)); }
  }
  // One that is shut: an egg drawn to a point, rose at its end. And one that is over: its petals hung together, crumpled and tan.
  function shut(B, o, ax, len, rad, q) {
    const a = C(BELL.shut[0]), b = C(BELL.shut[1]), k0 = q();
    handLathe(B.pig, o, ax, [[0, 0.35 * rad], [0.3 * len, rad], [0.7 * len, 0.7 * rad], [len, 0.08 * rad]], B.n(6, 4), (k, an) => handLit(handMix(a, b, 0.15 + 0.35 * k0 + 0.6 * k + 0.14 * Math.cos(3 * an)), 0.5));
  }
  function crumpled(B, o, ax, s, q) {
    const l = BELL.long * s * (0.6 + 0.2 * q()), n = B.n(5, 3);
    for (let k = 0; k < n; k++) {
      const f = handRing(ax, k * 6.2832 / n + 0.8 * q(), 0.36 + 0.25 * q()), c = handMix(C(BELL.gone[0]), C(BELL.gone[1]), q());
      handSheet(B.pig, o, f.t, f.n, { len: l * (0.8 + 0.4 * q()), wid: 0.018 * s, rows: B.n(3, 1), cols: B.n(2, 1), profile: (x) => table([0.4, 1, 0.85, 0.25], x), bend: [0, 0.9 + 0.6 * q()], cup: 0.9, twist: 1.2 * (q() - 0.5),
                                      col: (x) => handLit(_hdMul(c, 0.75 + 0.35 * x), 0.35) });
    }
  }

  // ── a pod ───────────────────────────────────────────────────────────────────
  // It stands along `ax`: a barrel of six ribs with a small point. Dry, it is three valves, parted at the top.
  function pod(B, o, ax, s, dry, q) {
    const P = B.pig, L = POD.long * s * (0.88 + 0.24 * q()), R = POD.wide * s, U = _hdPerp(ax), V = _hdCross(ax, U), spin = q() * 6.283, tone = q(), a = C((dry ? POD.dry : POD.green)[0]), b = C((dry ? POD.dry : POD.green)[1]);
    const put = (z, r, an, c, back) => _hdVert(P, _hdAdd(o, _hdAdd(_hdMul(ax, z), _hdAdd(_hdMul(U, r * Math.cos(an)), _hdMul(V, r * Math.sin(an))))), c, 9, 0, back);
    const RINGS = dry ? [[0, 0.3], [0.1, 0.78], [0.34, 1], [0.62, 0.97]] : [[0, 0.3], [0.09, 0.78], [0.34, 1], [0.7, 0.96], [0.93, 0.66], [1, 0.1]];
    const sides = B.whole() ? 12 : 6, at = P.pos.length / 3;
    for (const [x, r] of RINGS) for (let j = 0; j < sides; j++) {
      const rib = j % 2 ? 0 : 1, an = spin + j * 6.2832 / sides, c = _hdMul(handMix(a, b, (0.25 + 0.5 * tone) * (rib ? 1.4 : 0.6) + 0.2 * x), rib ? 1.06 : 0.84);
      put(L * x, R * r * (sides > 6 ? (rib ? 1.06 : 0.9) : 1), an, handLit(c, 0.15));
    }
    for (let i = 0; i < RINGS.length - 1; i++) for (let j = 0; j < sides; j++) { const e = at + i * sides + j, f = at + i * sides + (j + 1) % sides; P.idx.push(e, f, e + sides, f, f + sides, e + sides); }
    if (!dry) { handSliver(P, _hdAdd(o, _hdMul(ax, 0.96 * L)), ax, U, 0.12 * L, 0.0026 * s, 1, handLit(b, 0.2), handLit(a, 0.2)); }
    else {
      const dark = handLit(C(POD.dark), 0.05);
      for (let k = 0; k < 3; k++) {
        // A valve, from where the pod is still whole up and out to its own point; dark inside, where the seeds were.
        const m = spin + k * 2.0944, base = P.pos.length / 3, c = _hdMul(handMix(a, b, 0.35 + 0.5 * tone), 0.95);
        [[0.6, 0.96, 0.98], [0.86, 0.92, 0.62], [1.06, 1.1, 0.08]].forEach(([z, r, w]) => { for (const u of [-1, 0, 1]) put(L * z, R * r * (u ? 0.94 : 1.05), m + u * w, handLit(_hdMul(c, 0.42), 0.1), handLit(_hdMul(c, 0.9 + 0.2 * z), 0.15)); });
        for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) { const e = base + 3 * i + j; P.idx.push(e, e + 3, e + 1, e + 1, e + 3, e + 4); }
      }
      handLathe(P, _hdAdd(o, _hdMul(ax, 0.5 * L)), ax, [[0, 0.7 * R], [0.24 * L, 0.42 * R], [0.34 * L, 0]], B.n(6, 3), () => dark);
    }
    // What is left of the flower, papery, at its foot.
    for (let k = 0; B.whole() && k < 4; k++) { const f = handRing(ax, spin + 0.5 + k * 1.5708, 1.0 + 0.5 * q()); handKite(P, o, f.t, _hdCross(f.t, f.n), 0.014 * s, 0.006 * s, 0.6, handLit(C(POD.husk), 0.3), handLit(C(BELL.gone[0]), 0.3)); }
  }

  // ── a stalk ─────────────────────────────────────────────────────────────────
  // From a crown at `c` to `top` high, leaning `lean` toward `az`; `S` what it carries, `old` one of another year's.
  function stalk(B, c, top, az, lean, S, old, g, q) {
    const whole = B.whole(), dry = old || S.pods === 'dry', hue = dry ? (old ? STALK.old : STALK.dry) : STALK.live, c0 = C(hue[0]), c1 = C(hue[1]), long = (top - c[1]) / Math.cos(0.8 * lean);
    const line = handPath(c, handDir(az, 1.571 - lean), handDir(az + 0.5 * (q() - 0.5), 1.571 - 0.55 * lean), long, whole ? 9 : 3, 1), thick = 0.0072 * g;
    handTube(B.pig, line, (k) => thick * (1 - 0.52 * k) * (k > 0.97 ? 0.45 : 1), whole ? 7 : 3, (k) => handLit(_hdMul(handMix(c0, c1, k), 0.92 + 0.1 * Math.sin(40 * k)), 0.12), 1);
    const from = 0.3, n = Math.round((S.pods || old ? 30 : 42) * Math.pow(S.up || 1, 0.4)), spin = q() * 6.283, flush = 0.15 + 0.6 * q();
    // Which of them set a pod: a few together, more toward the top.
    const set = new Set(); if (S.pods || old) for (let i = 0, m = old ? 1 : 4; i < m; i++) { const j = Math.floor(n * (0.1 + 0.8 * Math.pow((i + 0.2 + 0.6 * q()) / m, 0.8))); for (let e = 0, w = old ? 2 : 2 + Math.round(1.6 * q()); e < w; e++) set.add(j + e); }
    for (let i = 0; i < n; i++) {
      const r = own(q), k = (i + 0.5) / n, p = handAlong(line, from + (0.99 - from) * (S.pods || old ? k : 1 - Math.pow(1 - k, 1.35))), a = spin + i * SPIN, f = handRing(p.dir, a, 0.95 + 0.3 * r()), side = _hdCross(f.t, f.n), s = g * (0.88 + 0.2 * r());
      const on = _hdAdd(p.at, _hdMul(f.r, thick * 0.4)), stem = handLit(handMix(c0, c1, 0.5 + 0.5 * k), 0.2);
      // A small dry bract under each.
      if (whole) handKite(B.pig, on, _hdUnit(_hdAdd(f.t, _hdMul(p.dir, 0.5))), side, (0.012 + 0.012 * (1 - k)) * g, 0.006 * g, 0.35, handLit(C(STALK.stub[0]), 0.4), handLit(C(STALK.stub[1]), 0.4));
      if (S.pods || old) {
        if (set.has(i)) {
          const bent = handPath(on, f.t, _hdUnit(_hdAdd([0, 1, 0], _hdMul(f.r, 0.35 + 0.3 * r()))), 0.022 * g, whole ? 3 : 1, 0.6), e = bent[bent.length - 1];
          handTube(B.pig, bent, 0.0026 * g, whole ? 4 : 3, stem);
          pod(B, e, _hdUnit(_hdAdd([0, 1, 0], _hdMul(f.r, 0.2 + 0.5 * r()))), s, dry, r);
        } else if (whole && r() < 0.8) {
          const bent = handPath(on, f.t, _hdUnit(_hdAdd(_hdMul(f.r, 0.3), [0, -0.9, 0])), (0.008 + 0.01 * r()) * g, 2, 1), pale = handLit(handMix(C(STALK.stub[0]), C(STALK.stub[1]), r()), 0.2);
          handTube(B.pig, bent, 0.0014 * g, 3, pale, 1);
        }
        continue;
      }
      const late = k > 1 - (S.bells === 'shut' ? 1 : S.shut), over = k < (S.gone || 0) * (0.75 + 0.5 * r());
      if (late) {
        // Shut, the smaller the nearer the tip, and the topmost still turned up.
        const x = S.bells === 'shut' ? 0.25 + 0.6 * k : (k - 1 + S.shut) / S.shut, len = (0.032 - 0.021 * x) * g, ax = _hdUnit(_hdAdd(f.t, [0, S.bells === 'shut' ? 0.9 : 0.9 * x - 0.7, 0]));
        const e = _hdAdd(on, _hdMul(f.t, 0.009 * g)); handSliver(B.pig, on, f.t, side, 0.011 * g, 0.003 * g, 0, stem, stem);
        shut(B, e, ax, len, len * (0.33 - 0.06 * x), r);
        continue;
      }
      const down = _hdUnit(_hdAdd([0, -1, 0], _hdMul(f.r, 0.18 + 0.5 * r() * r()))), bent = handPath(on, f.t, down, (0.018 + 0.008 * r()) * g, whole ? 4 : 1, 0.8), e = bent[bent.length - 1];
      if (whole) handTube(B.pig, bent, 0.0016 * g, 4, stem);
      if (over) crumpled(B, e, down, s, r); else bell(B, e, down, s, 0.25 + 0.75 * r() * (1 - 0.7 * k), flush * (0.6 + 0.8 * r()), r);
    }
  }

  // ── the plant ───────────────────────────────────────────────────────────────
  function build(B, o) {
    const rnd = o.rnd, H = o.H, W = o.W, S = STAGES[o.stage] || STAGES.leaf, L = Math.min(0.42 * W, 0.56 * H), g = Math.min(1.1, Math.sqrt(H / 0.9)), spin = rnd() * 6.283, few = B.n(1, 0.62);
    // Its crowns: the oldest in the middle, the others beside it, smaller, as far out as the plant is recorded to reach.
    const many = o.v ? [180, 116, 100, 74] : [200, 130, 96], out = Math.max(0.16 * L, Math.min(0.72 * L, 0.46 * W - L)), at = many.map((n, i) => {
      const a = spin + i * (o.v ? 2.1 : 2.75), r = i ? out * (0.72 + 0.4 * rnd()) : 0.07 * L;
      return { c: [Math.cos(a) * r, (i ? 0.13 : 0.17) * L, Math.sin(a) * r], n: Math.round(n * few), l: L * (i ? 0.9 - 0.06 * i : 1), a: a };
    });
    for (const k of at) crown(B, k.c, k.n, k.l, own(rnd));
    // Three stalks, the tallest out of the middle, each leaning its own way.
    const m = S.stalks ? 3 : 0;
    for (let i = 0; i < m; i++) {
      const q = own(rnd), k = at[i % at.length], a = i ? spin + 1.2 + i * 2.1 + 0.6 * q() : 6.283 * q(), top = H * (i ? 0.88 - 0.1 * i + 0.06 * q() : 0.97) * S.up;
      stalk(B, [k.c[0], k.c[1], k.c[2]], Math.max(top, k.c[1] + 0.3 * H), a, (i ? 0.2 + 0.16 * q() : 0.05 + 0.06 * q()), S, false, g, q);
    }
    if (S.old) { const q = own(rnd), k = at[1]; stalk(B, [k.c[0], k.c[1], k.c[2]], H * (0.7 + 0.1 * q()), spin + 4.4, 0.16 + 0.1 * q(), {}, true, g, q); }
  }

  function stage(p, month) {
    const grown = +p.mature_height_m;
    if ((p.opacity == null ? 1 : p.opacity) < 0.25 || (grown && p.height_m < 0.5 * grown)) return 'leaf';
    const start = p.bloom_start || 6, end = p.bloom_end || start, k = handPhase(month, start, end);
    if (k < 0) return k >= -1 ? 'budded' : k >= -3 ? 'spring' : 'rest';      // (its pods stand the winter through)
    if (k <= 1) return k === 1 && end !== start ? 'late' : 'flower';
    return k <= 3 ? 'seed' : 'rest';
  }

  HAND_MODELS['yucca glauca'] = {
    key: 'yucca glauca', variants: 2, leaf: GREEN, skin: 'glaucous', wind: 0.02, stage: stage, card: { texel: 0.0025 }, build: build };

  if (typeof module !== 'undefined') module.exports = { stage, STAGES };
})();

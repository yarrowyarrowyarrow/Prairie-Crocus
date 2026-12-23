// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The Hooded Ladies' Tresses, made by hand (V4.75, F369) ──────────────────
//
// *Spiranthes romanzoffiana*, an orchid. The owner left no note on the
// reference page, and ticked as most wrong: count, cluster, place, leaves,
// petals.
//
// What the photographs show (iNaturalist, each the owner's own pick):
//
//   * **the spike** (146606775, 141338340, 717431165): four times as long as
//     it is wide, and packed. Its flowers stand in three rows that wind up it
//     like a braid: eight to a row can be counted in the first, a dozen with
//     the buds in the second. A row makes a tenth of a turn in one photograph
//     and half a turn in another. The top quarter to third is still bracts and
//     buds, pale and pointed;
//   * **a flower** (410754713 and 141338340 from the side, 146606775 face on):
//     a white tube as long as 10 mm where the spike is 80, green at its foot,
//     rising from the stem and then arching out and over like a goose's head.
//     The hood reaches past a lip that bends down under it with a crimped
//     edge. Face on it is a round white rim about a green-yellow throat. The
//     oldest, lowest ones go tan from the tip (312015599, 553511371);
//   * **its bract** (146606775, 717431165): green, pointed, as long as the
//     flower, wrapped round its foot and standing up to one side of it, so
//     that green shows between the rows in slanting lines;
//   * **the plant** (45548406 from above, 553511371): one stiff stem, or two or
//     three near one another; five narrow leaves at its foot, the longest half
//     as long as the plant is tall and nine times as long as wide, standing up
//     and out; two or three small leaves wrapped round the stem above them.
//
// Estimates: how many stems a plant has (the photographs show one and two),
// and everything after the flower, for which there is no photograph: small
// upright pods under the withered flowers, brown and open by winter.

(function () {
  // Sizes in metres, but for the tube's, which are in millimetres: [out from
  // the stem, up, half its width, half its height, how steeply it rises].
  const KINDS = {
    'spiranthes romanzoffiana': {
      green: '#66803a', under: ['#b4c290', 0.55], dry: '#7d7060', dead: '#766a5c',
      stems: [4, 3], apart: 0.2, short: 0.42, lean: 0.1, thick: [0.0021, 0.0015], stem: ['#7f9446', '#93a85a'],
      leaves: { n: 5, len: [0.5, 0.3], wide: 0.105, set: [1.12, 0.7], droop: [0.25, 0.75] },
      wraps: { n: 2, from: 0.3, to: 0.62, len: 0.095 },
      spike: { long: 0.215, n: 46, rows: 3, twist: [2.2, 4.4] },
      tube: [[0.8, -0.6, 1, 1, 0.75], [2.7, 0.9, 2.05, 2.15, 0.66], [4.8, 2.1, 2.5, 2.7, 0.42], [7, 2.9, 2.3, 2.25, 0.08], [8.9, 2.8, 1.95, 1.7, -0.2], [9.9, 2.6, 2.6, 2.1, -0.24]],
      hood: 1.05, mm: 0.001,
      lip: { len: 0.0044, wide: 0.0037, from: [6.8, 1.0], turn: [0.05, 1.15] },
      white: ['#a4b556', '#e4e8bf', '#f9faf3'], throat: ['#7f9040', '#dbe2b4'], tan: '#9a7a44',
      bract: { len: 0.0142, wide: 0.0088, col: ['#8ba150', '#a9ba6c', '#d6e0b0'], aside: 0.68, off: 0.42 },
      bud: ['#aebd66', '#e6ebc6'],
      pod: { len: 0.0072, rad: 0.0021, col: ['#8b9a4e', '#9a7f58', '#75624c'] },
    },
  };
  let T = KINDS['spiranthes romanzoffiana'];
  const _C = {};
  const C = (hex) => _C[hex] || (_C[hex] = handRgb(hex));
  const _UP = [0, 1, 0];
  const mix3 = (c, k) => (k < 0.5 ? handMix(C(c[0]), C(c[1]), k * 2) : handMix(C(c[1]), C(c[2]), k * 2 - 1));

  // ── one flower ──────────────────────────────────────────────────────────────
  // From the stem's skin at `o`, out along `r` from a stem that rises along
  // `up`: `s` its size, `pitch` how much further it is tipped up, `shut` 1 a
  // bud, `old` how far it has withered.
  function flower(B, o, r, up, s, pitch, shut, old, rnd) {
    const P = B.pig, b = _hdCross(r, up), q = s * T.mm, cp = Math.cos(pitch), sp = Math.sin(pitch), tube = T.tube, m = tube.length;
    const at = (x, y, w) => _hdAdd(o, _hdMul(_hdAdd(_hdMul(r, x * cp - y * sp), _hdAdd(_hdMul(up, x * sp + y * cp), _hdMul(b, w))), q));
    const way = (a) => _hdAdd(_hdMul(r, Math.cos(a + pitch)), _hdMul(up, Math.sin(a + pitch)));
    const tan = C(T.tan), white = (k) => { const c = shut ? handMix(C(T.bud[0]), C(T.bud[1]), k) : k < 0.42 ? handMix(C(T.white[0]), C(T.white[1]), k / 0.42) : handMix(C(T.white[1]), C(T.white[2]), (k - 0.42) / 0.4); return old ? handMix(c, tan, old * (0.15 + 0.95 * k * k)) : c; };
    if (!B.whole()) {
      const a = at(1, 0, 0), d = _hdUnit(_hdSub(at(9, shut ? 6 : 3.6, 0), a));
      handPod(P, a, d, 0.0098 * s * (shut ? 0.8 : 1), 0.0022 * s, 0.6, handLit(white(0.1), 0.4), handLit(white(0.7), 0.5), handLit(white(1), 0.5));
      return;
    }
    const n = 8, base = P.pos.length / 3, rag = rnd() * 6.283, dry = 1 - 0.3 * old;
    tube.forEach(([x, y, w, h, th], i) => {
      const k = i / (m - 1), last = i === m - 1, c = white(k), in_ = handMix(C(T.throat[0]), C(T.throat[1]), k), close = shut ? 1 - 0.8 * k * k : dry;
      for (let j = 0; j < n; j++) {
        const a = j / n * 6.2832, ca = Math.cos(a), hh = ca * h * close;
        let X = x - Math.sin(th) * hh, Y = y + Math.cos(th) * hh;
        // The hood reaches past the lower side of the mouth; its edge is ragged.
        if (i >= m - 2) { const e = T.hood * (0.9 * ca + (last && !shut ? 0.45 * Math.cos(3 * a) + 0.18 * Math.sin(5 * a + rag) : 0)); X += Math.cos(th) * e; Y += Math.sin(th) * e; }
        // Every other line along it a little greener: its petals' veins.
        const v = 0.95 + 0.05 * ca, g = j % 2 && !last ? 0.13 * (1 - k * 0.6) : 0;
        _hdVert(P, at(X, Y, Math.sin(a) * w * close), handLit([c[0] * v * (1 - g), c[1] * v * (1 - 0.4 * g), c[2] * v * (1 - 1.5 * g)], 0.55), 9, 0, last ? c : in_);
      }
    });
    for (let i = 0; i < m - 1; i++) for (let j = 0; j < n; j++) { const a = base + i * n + j, e = base + i * n + (j + 1) % n; P.idx.push(a, e, a + n, e, e + n, a + n); }
    if (shut) { handStar(P, at(10.8, 2.7, 0), way(-0.1), 0, 4, [0.0007 * s, -0.0008 * s], null, handLit(white(1), 0.5), handLit(white(1), 0.5)); return; }
    // The lip: out from under the hood and down, waisted, its end wide and crimped.
    const L = T.lip, ph = rnd() * 6.283, g = C(T.throat[1]), w1 = white(1);
    handSheet(P, at(L.from[0], L.from[1], 0), way(0), way(1.57), {
      len: L.len * s, wid: L.wide * s * dry, rows: 5, cols: 4, profile: (x) => (x < 0.55 ? 1 - 0.38 * Math.sin(Math.PI * x / 1.1) : 0.62 + 0.38 * Math.sin((x - 0.55) / 0.45 * 2.1)),
      bend: (x) => -(L.turn[0] + (L.turn[1] - L.turn[0]) * x * x), cup: (x) => 0.9 - 1.2 * x, wave: { amp: 0.4, k: 2.6, ph: ph },
      col: (x, u) => handLit(handMix(handMix(g, w1, Math.min(1, x * 1.3 + 0.5 * Math.abs(u))), tan, old * x), 0.55) });
  }
  // The bract beside it, `b` the way it leans: wrapped round the stem, its belly out, its point free and up.
  function bract(B, o, r, up, b, s, rise, pale, old, rnd) {
    const K = T.bract, P = B.pig, d = _hdAdd(r, _hdMul(b, K.off)), t = _hdUnit(_hdAdd(_hdMul(d, Math.cos(rise)), _hdMul(up, Math.sin(rise)))), n = _hdSub(_hdMul(up, Math.cos(rise)), _hdMul(r, Math.sin(rise)));
    const shade = 0.86 + 0.26 * rnd(), col = (x, u) => _hdMul(handMix(mix3(K.col, pale + 0.12 + 0.42 * x * x + 0.3 * u * u), C(T.tan), old * (0.3 + 0.7 * x)), shade * (0.86 + 0.16 * x));
    if (!B.whole()) { handKite(P, o, t, _hdUnit(_hdCross(n, t)), K.len * s, K.wide * 0.85 * s, 0.4, handLit(col(0.2, 0), 0.3), handLit(col(1, 0), 0.3)); return; }
    handSheet(P, o, t, n, { len: K.len * s * (0.9 + 0.2 * rnd()), wid: K.wide * s, rows: 6, cols: 4, profile: handOutline(0.4, 0.55, 1.15, 1), bend: (x) => (old ? 0.2 : 0.75 * Math.sin(2.4 * x)), cup: (x) => 1.25 - 0.7 * x,
                            wave: { amp: 0.1, k: 1.6, ph: rnd() * 6.283 }, col: (x, u) => handLit(col(x, u), 0.4) });
  }
  // A pod: small, upright, the withered flower still at its end until winter.
  function pod(B, o, r, up, s, dry, rnd) {
    const K = T.pod, P = B.pig, c = dry ? C(K.col[2]) : handMix(C(K.col[0]), C(K.col[1]), 0.2 + 0.7 * rnd()), t = _hdUnit(_hdAdd(_hdMul(r, 0.75), up)), L = K.len * s;
    handLathe(P, o, t, [[0, 0.25 * K.rad * s], [L * 0.35, K.rad * s], [L * 0.7, K.rad * 0.85 * s], [L, K.rad * (dry ? 0.65 : 0.4) * s]], B.n(6, 3), (k, a) => handLit(_hdMul(c, (0.8 + 0.3 * k) * (1 + 0.14 * Math.cos(3 * a))), 0.2));
    if (!dry) handPod(P, _hdAdd(o, _hdMul(t, L * 0.92)), _hdUnit(_hdAdd(t, _hdMul(r, 0.9))), 0.0052 * s, 0.0011 * s, 0.5, handLit(C(T.tan), 0.3), handLit(C(T.tan), 0.3), handLit(_hdMul(C(T.tan), 0.6), 0.3));
  }

  // ── the spike ───────────────────────────────────────────────────────────────
  // Three rows winding up `L` metres of stem from `o` along `up`. `say(k)`, k 0
  // at its foot and 1 at its point, is what is there and how big:
  // [what, size, how withered].
  function spike(B, o, up, L, many, say, rnd) {
    const S = T.spike, n = Math.max(6, Math.round(S.n * many)), hand = rnd() < 0.5 ? -1 : 1, twist = hand * (S.twist[0] + (S.twist[1] - S.twist[0]) * rnd()), spin = rnd() * 6.283;
    for (let i = 0; i < n; i++) {
      const k = i / (n - 1), [what, s, old] = say(k, rnd), az = spin + (i % S.rows) * 6.2832 / S.rows + twist * k + 0.16 * (rnd() - 0.5);
      const p = _hdAdd(o, _hdMul(up, L * (1.16 * k - 0.16 * k * k))), r = handRing(up, az, 1.5708).r, side = handRing(up, az - hand * T.bract.aside, 1.5708).r, lean = _hdMul(_hdCross(up, side), -hand), skin = 0.0012 * (1 - 0.5 * k);
      if (what === 'pod' || what === 'dry') {
        pod(B, _hdAdd(p, _hdMul(r, skin)), r, up, s, what === 'dry', rnd);
        if (what === 'pod') bract(B, _hdAdd(_hdAdd(p, _hdMul(side, skin)), _hdMul(up, -0.002 * s)), side, up, lean, s * 0.8, 0.9, 0, 0.55, rnd);
        continue;
      }
      const shut = what === 'bud';
      flower(B, _hdAdd(p, _hdMul(r, skin)), r, up, s, shut ? 0.42 + 0.5 * k * k : 0.12 + 0.45 * (rnd() - 0.45), shut, old || 0, rnd);
      bract(B, _hdAdd(_hdAdd(p, _hdMul(side, skin)), _hdMul(up, -0.0032 * s)), side, up, lean, 0.3 + 0.7 * s, shut ? 0.86 + 0.32 * k * k : 0.7 + 0.4 * k * k, 0.42 * k * k, 0, rnd);
    }
  }

  // ── the plant, by stage ─────────────────────────────────────────────────────
  // `tall`: of its height; `long`: of its spike's; `say` as spike() asks it.
  const STAGES = {
    leaf:   {},
    budded: { tall: 0.74, long: 0.75, say: (k) => ['bud', 0.8 - 0.36 * k] },
    flower: { tall: 1, long: 1, say: (k, q) => (k < 0.7 ? ['open', 1 - 0.1 * k, Math.max(0, 0.55 - 5 * k) * q()] : ['bud', 1.05 - 0.45 * (k - 0.7) / 0.3]) },
    late:   { tall: 1, long: 1.05, say: (k, q) => (k < 0.4 ? ['open', 0.95, Math.min(1, 1.15 - 2.2 * k + 0.3 * q())] : k < 0.9 ? ['open', 1 - 0.2 * k] : ['bud', 0.5]) },
    seed:   { tall: 1, long: 1.05, say: (k) => ['pod', 1 - 0.35 * k] },
    dry:    { tall: 0.94, long: 1.05, lie: 1, say: (k) => ['dry', 1 - 0.35 * k] },
  };

  // The narrow leaves at a stem's foot, longest first.
  function tuft(B, o, foot, H, spin, dry) {
    const rnd = o.rnd, E = T.leaves, n = dry ? B.n(2, 1) : B.n(E.n, 3);
    for (let j = 0; j < n; j++) {
      const k = j / Math.max(1, E.n - 1), az = spin + j * 2.39996 + 0.5 * (rnd() - 0.5), len = H * (E.len[0] + (E.len[1] - E.len[0]) * k) * (0.85 + 0.3 * rnd()), set = E.set[1] + (E.set[0] - E.set[1]) * rnd(), hang = E.droop[0] + (E.droop[1] - E.droop[0]) * rnd();
      const wid = Math.max(0.006, len * E.wide * (0.9 + 0.3 * rnd())), at = _hdAdd(foot, [Math.cos(az) * 0.002, dry ? 0.012 : 0.002, Math.sin(az) * 0.002]), dir = handDir(az, dry ? 0.1 + 0.25 * rnd() : set), tw = 0.5 * (rnd() - 0.5), dead = C(T.dry), g = 0.86 + 0.24 * rnd(), y = 0.12 * rnd();
      const face = _hdUnit(_hdSub(_UP, _hdMul(dir, dir[1]))), sp = { len: dry ? len * 0.62 : len, wid: wid * (dry ? 0.42 : 1), rows: B.n(9, 4), cols: B.n(4, 2), profile: handOutline(0.6, 0.42, 0.75, 1), bend: (x) => (dry ? -0.6 * x : 0.1 - hang * x * x), cup: (x) => (dry ? 0.9 : 0.85 - 0.45 * x), twist: (x) => tw * x * (dry ? 5 : 1), uv: 'par' };
      if (dry) handSheet(B.pig, at, dir, face, Object.assign(sp, { col: (x, u) => handLit(_hdMul(dead, 0.75 + 0.3 * x + 0.12 * Math.abs(u)), 0.3) }));
      else handSheet(B.leaf, at, dir, face, Object.assign(sp, { col: (x, u) => { const v = g * (0.84 + 0.22 * x + 0.06 * Math.abs(u)); return [v * (0.98 + y), v, v * (0.92 - y)]; } }));
    }
  }

  function build(B, o) {
    const rnd = o.rnd, H = o.H, W = o.W, S = STAGES[o.stage] || STAGES.leaf, dry = !!S.lie, n = B.n(T.stems[o.v ? 1 : 0], T.stems[1]), whole = B.whole();
    for (let i = 0; i < n; i++) {
      const az = i * 2.39996 + 0.6 * rnd(), r = W * T.apart * Math.sqrt((i + 0.15) / n), foot = [Math.cos(az) * r, 0, Math.sin(az) * r], share = 1 - T.short * (i / n) * (0.7 + 0.5 * rnd()), spin = rnd() * 6.283;
      tuft(B, o, foot, H * (0.75 + 0.25 * share), spin, dry);
      if (!S.say) continue;
      const long = H * T.spike.long * S.long * (0.72 + 0.28 * share), top = Math.max(long * 1.35, H * S.tall * share), lean = T.lean * (0.4 + rnd()), d1 = handDir(az + 1.4 * (rnd() - 0.5), 1.5708 - lean), dead = C(T.dead);
      // The stem to the foot of the spike, and on through it.
      const line = handPath(foot, handDir(az + rnd(), 1.52), d1, top - long, B.n(6, 2), 1), e = line[line.length - 1], col = (k) => handLit(dry ? dead : handMix(C(T.stem[0]), C(T.stem[1]), k), 0.2);
      handTube(B.pig, line, (k) => T.thick[0] + (T.thick[1] - T.thick[0]) * k, B.n(7, 3), col);
      handTube(B.pig, [e, _hdAdd(e, _hdMul(d1, long * 0.5)), _hdAdd(e, _hdMul(d1, long * 0.97))], (k) => T.thick[1] * (1 - 0.65 * k), B.n(6, 3), col(1));
      // Small leaves wrapped round it.
      for (let k = 0; k < (whole && !dry ? T.wraps.n + (i % 2) : 0); k++) {
        const g = handAlong(line, T.wraps.from + (T.wraps.to - T.wraps.from) * k / T.wraps.n), a = spin + 2 + k * 2.6, f = handRing(g.dir, a, 0.16), v = 0.92 + 0.16 * rnd();
        handSheet(B.leaf, _hdAdd(g.at, _hdMul(f.r, T.thick[0] * 0.75)), f.t, f.n, { len: H * T.wraps.len * (1.1 - 0.25 * k), wid: 0.0072, rows: 6, cols: 4, profile: handOutline(0.25, 0.8, 1, 1), bend: (x) => -0.35 * x * x, cup: (x) => 1.5 - 1.1 * x, uv: 'par', col: (x) => [v * (1.08 + 0.1 * x), v * (1.05 + 0.06 * x), v * 0.94] });
      }
      spike(B, e, d1, long, (whole ? 1 : 0.8) * (0.72 + 0.28 * share), S.say, rnd);
    }
  }

  function stage(p, month) {
    if (typeof diedBack === 'function' && diedBack(p, month)) return 'dry';
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    const ph = handPhase(month, p.bloom_start || 7, p.bloom_end || 8);
    if (ph < -1.5) return 'leaf';
    if (ph < 0) return 'budded';
    if (ph < 0.75) return 'flower';
    return ph <= 1 ? 'late' : 'seed';
  }

  for (const key in KINDS) {
    HAND_MODELS[key] = {
      key: key, variants: 2, leaf: KINDS[key].green, under: KINDS[key].under, stage: stage,
      rises: { leaf: true }, build: (B, o) => { T = KINDS[key]; build(B, o); },
    };
  }
  if (typeof module !== 'undefined') module.exports = { stage: stage, STAGES: STAGES };
})();

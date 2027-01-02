// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// Design principle P13 (a native planting has to be loved to survive: beauty
// is the mechanism) and P5 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The Littleleaf Linden (V5.39, F585) ─────────────────────────────────────
//
// *Tilia cordata*, a tree that is planted: one in thirty of those on
// Edmonton's streets. What hangs from its shoots in summer is like nothing
// else there:
//
//   * **in flower, in July** (43472948, 97962373, 46931082): a strap-shaped
//     bract, five to eight centimetres long and as pale as butter, and from
//     the middle of it a stalk that forks into five to eleven cream stars of a
//     centimetre, each more stamens than petals. There are so many that the
//     whole tree is paler for a fortnight. The month before, the same with
//     round green beads;
//   * **in fruit** (7259814, 2437310): two to five round nutlets the size of a
//     pea under the same bract, grey-green and then tan, and a few of them hung
//     on the bare tree until spring.
//
// The bract is grown to the stalk for its lower half, which is why the flowers
// seem to come out of the leaf's face. Its own leaf is 22c-leafrows.js's.
//
// Estimates, stated (P9): what share of the shoots carry any, and how many are
// left in winter.

(function () {
  const rgb = woodyHue, span = (r, x) => r[0] + (r[1] - r[0]) * x;

  const KINDS = {
    'tilia cordata': {
      young: 0.3, len: 0.15, wid: 0.19,
      // Where along a shoot's end they hang, one from each leaf: [out along it, down].
      from: [[[-0.052, 0.006], [0.0, 0.001], [0.05, -0.006]], [[-0.03, 0.004], [0.03, -0.003]], [[-0.055, 0.007], [-0.012, 0.002], [0.045, -0.005]], [[-0.04, 0.005], [0.012, 0], [0.056, -0.007]], [[-0.026, 0.003], [0.036, -0.004]]],
      // The stalk to where the bract lets go of it, and on to where it forks; the bract; the forks, and the last stalk of each star.
      stem: [0.026, 0.038], on: [0.016, 0.026], strap: { len: [0.056, 0.078], wid: [0.011, 0.0145] }, fork: [0.007, 0.013], last: [0.006, 0.01],
      many: { bud: [8, 10, 6, 9, 11], flower: [8, 10, 6, 9, 11], green: [4, 3, 5, 2, 4], fruit: [4, 3, 5, 2, 4], late: [3, 4, 2, 5, 3], held: [2, 3, 2, 1, 3] },
      star: 0.0062, bead: 0.0021, nut: 0.0034,
      looks: {
        bud: { strap: '#c3cf86', rib: '#a5b766', back: '#cdd79a', stem: '#a3b562', end: '#b3c176' },
        flower: { strap: '#d3d795', rib: '#b6c070', back: '#dbdda8', stem: '#b3bd6c', end: '#f3eccb', heart: '#dcd58e', dot: '#e9cd63' },
        green: { strap: '#c4cd88', rib: '#a5b066', back: '#cdd59b', stem: '#a1ad60', end: '#a6b286' },
        fruit: { strap: '#c9c486', rib: '#aba664', back: '#d0cb97', stem: '#a2a05e', end: '#a8ab82' },
        late: { strap: '#c5ab74', rib: '#a28756', back: '#cdb78a', stem: '#957c4d', end: '#a08f69' },
        held: { strap: '#a68a61', rib: '#846a46', back: '#ad9672', stem: '#6f5a40', end: '#75624a' },
      },
      sit: { share: { bud: 0.55, flower: 0.62, green: 0.5, fruit: 0.48, late: 0.42, held: 0.1 }, most: { bud: 800, flower: 900, green: 720, fruit: 700, late: 620, held: 150 },
             ends: { bud: 0.6, flower: 0.78, green: 0.55, fruit: 0.52, late: 0.46, held: 0.12 } },
    },
  };

  // One star at `p` facing along `d`: five sepals and five petals, narrow and much alike, under a
  // brush of some thirty stamens as long as they are. The lighter build is one pale star.
  function star(B, p, d, r, L, q) {
    const turn = q() * 6.283, own = 0.94 + 0.12 * q(), hue = (h, k) => handLit(_hdMul(rgb(h), own * (k || 1)), 0.7);
    if (!B.whole()) { handStar(B.pig, p, d, turn, 6, [r * 1.1, 0.3 * r], [0.5 * r, 0.1 * r], hue(L.heart, 1), hue(L.end, 1)); return; }
    handStar(B.pig, p, d, turn, 5, [r * 0.86, 0.1 * r], [0.24 * r, 0.02 * r], hue(L.heart, 0.95), hue(L.end, 0.92), 0.15);
    handStar(B.pig, _hdAdd(p, _hdMul(d, 0.0004)), d, turn + 0.6283, 5, [r, 0.3 * r], [0.2 * r, 0.05 * r], hue(L.heart), hue(L.end), 0.15);
    for (let j = 0; j < 20; j++) {
      const f = handRing(d, turn + j * 2.39996, 0.25 + 0.95 * Math.sqrt((j + 0.5) / 20)), len = r * (0.8 + 0.35 * q()), side = _hdCross(d, f.r);
      handSliver(B.pig, p, f.t, side, len, 0.00028, 1, hue(L.end, 0.96), hue(L.end));
      handKite(B.pig, _hdAdd(p, _hdMul(f.t, len)), f.t, side, 0.0009, 0.0008, 0.5, hue(L.dot), hue(L.dot, 1.08));
    }
    handLathe(B.pig, p, d, handEgg(0.0032, 0.0009, 2, 1, 0.8), 4, () => hue(L.heart, 0.9));
  }

  // A bead: a flower still shut, or a nutlet, downy and round, its five faint ribs and the point its style leaves.
  function bead(B, p, d, r, col, ribbed, q) {
    const own = 0.9 + 0.2 * q(), c = _hdMul(col, own);
    handLathe(B.pig, p, d, handEgg(2 * r, r, B.n(5, 2), 1, 0.62), B.n(8, 4), (k, a) => handLit(_hdMul(c, (ribbed ? 0.94 + 0.08 * Math.cos(5 * a) : 1) * (0.86 + 0.2 * k)), 0.3));
    if (ribbed && B.whole()) handSliver(B.pig, _hdAdd(p, _hdMul(d, 1.9 * r)), d, _hdPerp(d), 0.0012, 0.0006, 0, handLit(c, 0.2), handLit(c, 0.2));
  }

  // The end of a shoot with what hangs from it (+y is down, +z the way out from the tree): a bract from each of its last leaves'
  // feet. On the bare tree one is left.
  function hung(B, o, T) {
    const own = woodyOwn(o), st = o.stage, from = st === 'held' ? [[0, 0]] : T.from[o.v % 5], wood = handLit(rgb(T.looks[st].stem), 0.3);
    if (from.length > 1) handTube(B.pig, [from[0], from[from.length - 1]].map((q) => [0, q[1], q[0]]), 0.0009, B.n(5, 3), wood, 0.5);
    from.forEach((q, i) => bract(B, [0, q[1], q[0]], o, T, (j) => own(1000 * i + j), o.v + 2 * i));
  }

  // One of them, from `foot`.
  function bract(B, foot, o, T, own, v) {
    const st = o.stage, L = T.looks[st], r = own(0), n = T.many[st][v % 5], a = r() * 6.283, whole = B.whole();
    const aside = [Math.cos(a), 0, Math.sin(a)], wood = handLit(rgb(L.stem), 0.35), dry = st === 'held' ? 1 : st === 'late' ? 0.5 : 0;
    const line = handPath(foot, _hdUnit(_hdAdd([0, 1, 0], _hdMul(aside, 0.5))), [0, 1, 0], span(T.stem, r()), B.n(4, 1), 0.7), leave = handAlong(line, 1);
    handTube(B.pig, line, (k) => 0.00075 - 0.0001 * k, B.n(4, 3), wood);
    // The bract: one with the stalk for its lower half, and on past where the stalk leaves it.
    const S = T.strap, len = span(S.len, r()), wid = span(S.wid, r()), at = handAlong(line, 0.18), face = handRing(at.dir, a + 1.2 + r(), 1.5708).r, strap = rgb(L.strap), rib = rgb(L.rib), back = rgb(L.back), tone = 0.94 + 0.12 * r();
    handSheet(B.pig, at.at, at.dir, face, { len: len, wid: wid, rows: B.n(10, 2), cols: B.n(4, 1), profile: handOutline(0.5, 0.42, 0.36, 0.7), cup: 0.3 + 0.9 * dry, bend: [0.05, 0.25 + 0.5 * (r() - 0.5) + 0.7 * dry],
      twist: (x) => (0.5 + 1.2 * dry) * (tone - 1) * 8 * x, wave: whole ? { amp: 0.08 + 0.1 * dry, k: 1.5, ph: a } : undefined,
      col: (x, u) => handLit(_hdMul(handMix(rib, strap, whole ? Math.min(1, Math.abs(u) * 2.4 + 0.25) : 0.9), tone * (0.95 + 0.06 * Math.sin(40 * x))), 0.6), back: () => _hdMul(back, tone) });
    // Where it forks, out on a stalk of its own that swings clear of the bract.
    const out = _hdUnit(_hdAdd([0, 1, 0], _hdMul(face, 0.55))), on = handPath(leave.at, leave.dir, out, span(T.on, r()), B.n(4, 1), 0.8), end = handAlong(on, 1);
    if (whole) handTube(B.pig, on, 0.0005, 3, wood);
    else handSliver(B.pig, leave.at, _hdUnit(_hdSub(end.at, leave.at)), _hdPerp(end.dir), _hdLen(_hdSub(end.at, leave.at)), 0.0012, 1, wood, wood);
    const arms = Math.min(n, 3), tips = [];
    for (let j = 0; j < arms; j++) {
      const q = own(j + 1), f = handRing(end.dir, j * 2.0944 + q(), n > 1 ? 0.55 + 0.25 * q() : 0.1), l = span(T.fork, q()), to = _hdAdd(end.at, _hdMul(f.t, l));
      if (whole) handTube(B.pig, [end.at, to], 0.0004, 3, wood);
      tips.push([to, f.t]);
    }
    for (let j = 0; j < n; j++) {
      const q = own(20 + j), tip = tips[j % arms], f = handRing(tip[1], j * 2.39996 + q(), n > arms ? 0.35 + 0.6 * Math.sqrt((j + 0.5) / n) : 0.1), l = span(T.last, q());
      const d = _hdUnit(_hdAdd(f.t, [0, st === 'flower' || st === 'bud' ? 0.12 : 0.6, 0])), p = _hdAdd(tip[0], _hdMul(d, l));
      if (whole) handTube(B.pig, [tip[0], p], 0.00032, 3, wood);
      else handSliver(B.pig, end.at, _hdUnit(_hdSub(p, end.at)), _hdPerp(d), _hdLen(_hdSub(p, end.at)), 0.0009, 1, wood, wood);
      if (st === 'flower') star(B, p, d, T.star * (0.9 + 0.2 * q()), L, q);
      else bead(B, p, d, (st === 'bud' ? T.bead : T.nut) * (0.9 + 0.2 * q()), rgb(L.end), st !== 'bud', q);
    }
  }

  // Shut the month before it flowers, if it is in leaf by then; its fruit pale in the months recorded for it, tan
  // in the last of them, and a few on the bare tree until it is in leaf again (`keeps`).
  const stage = (T) => (p, month) => {
    if ((p.opacity == null ? 1 : p.opacity) < 0.25 || (p.drawn && p.drawn.mature_h && p.height_m < T.young * p.drawn.mature_h)) return '';
    const y = woodyYear(p, month), b = y.bloom, f = y.fruit;
    if (b !== null && b >= 0 && b <= 1) return 'flower';
    if (b !== null && b < 0 && b > -1.5 && !y.bare) return 'bud';
    if (f !== null && f >= 0 && f <= 1) return f === 1 ? 'late' : 'fruit';
    if (f !== null && f < 0 && b !== null && b > 1) return 'green';
    return y.bare && (f === null || f > 1 || (b !== null && b < 0)) ? 'held' : '';
  };

  for (const key in KINDS) {
    const T = KINDS[key], of = (v) => (s) => v[s] || 0;
    WOODY_MODELS[key] = {
      key: key, makes: { flowers: true, fruit: true }, spread: 1,
      parts: [{ name: 'bracts', keeps: true, len: T.len, wid: T.wid, variants: 5, tile: 176, stage: stage(T), build: (B, o) => hung(B, o, T),
                sit: { share: of(T.sit.share), most: of(T.sit.most), ends: of(T.sit.ends), how: 'hang', back: 0.3 } }],
    };
  }
})();

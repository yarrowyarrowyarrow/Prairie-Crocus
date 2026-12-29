// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// Design principle P13 (a native planting has to be loved to survive: beauty
// is the mechanism) and P5 — see docs/DESIGN_PHILOSOPHY.md
//
// ── Three shrubs of the wood's floor: the Thimbleberry, the Fragrant Sumac and
//    the Creeping Oregon Grape (V5.18, F402) ─────────────────────────────────
//
// The owner, 28 December 2026: *"Do the wild landscapes and the other crude
// trees"*. What stands on these three through the year:
//
//   * **the Thimbleberry's flowers**, two to five together on a stalk that
//     lifts them just clear of the top leaves: five broad white petals as
//     crumpled as paper round a pale dome, a ring of some seventy stamens with
//     tan ends, and behind them five felted green sepals, each drawn out into a
//     tail. Beside an open one stand pointed buds and flowers that are over, a
//     brown brush in a green cup. In its fruit month, soft domes of very many
//     small beads, tan-green, pink and red in one bunch, over the same five
//     tails, dry and tinged pink;
//   * **the Fragrant Sumac's flowers**, on the bare twigs before its leaves:
//     one to five short spikes at a twig's end, each packed with small yellow
//     cups and the red-brown scales they came out from under. All winter the
//     same spikes wait there, shut, scaly and brown;
//   * **its berries**, eight to eighteen fuzzy globes pressed into a cluster no
//     longer than a thumb's end, green with a blush, then orange-red;
//   * **the Creeping Oregon Grape's flowers**, two or three stout spikes at the
//     top of a stem, crowded with round deep-yellow globes on short green
//     stalks, the topmost still in bud;
//   * **its berries**, powder blue with a dark round scar at the end of each,
//     the bloom rubbed off in places.
//
// Read off (iNaturalist, by number): the Thimbleberry's flowers 20875271,
// 252018209, 132211198, 21369926 (the buds, and those gone over), its fruit
// 289001079, 615772797, 690217437; the Sumac's flowers 380097378, 24898749,
// 475405335, 117627269, its berries 172993934, 310253516, 628268074,
// 519294741, its winter spikes 31703355; the Oregon Grape's flowers 22787,
// 141256123, its berries 349762019, 548650522, 431364054.
//
// Estimates, stated (P9): the share of the shoots that carry any of these;
// that each month of a season is one stage of it; how many of a Thimbleberry's
// bunch are open, shut or over at once; how the Sumac's spikes look in the
// second month of their two, for the one photograph of them among young leaves
// (638368804) is of a plant still in full flower; and the Oregon Grape's berries
// while they are green, which no photograph here shows.

(function () {
  const rgb = woodyHue, span = (r, x) => r[0] + (r[1] - r[0]) * x, clip = (x) => Math.max(0, Math.min(1, x));
  // Nearly gone, or too young to bear any.
  const none = (p, young) => (p.opacity == null ? 1 : p.opacity) < 0.25 || !!(p.drawn && p.drawn.mature_h && p.height_m < young * p.drawn.mature_h);

  // A stalk along `line`, a rod near the eye and one sliver further off.
  function stalk(B, line, rad, c0, c1, sides) {
    if (B.whole()) { handTube(B.pig, line, rad, sides || 4, (k) => handLit(handMix(c0, c1, k), 0.25)); return; }
    const a = line[0], b = line[line.length - 1], d = _hdSub(b, a), r = typeof rad === 'function' ? rad(0.5) : rad;
    handSliver(B.pig, a, _hdUnit(d), _hdPerp(_hdUnit(d)), _hdLen(d), r * 3, 1, handLit(c0, 0.25), handLit(c1, 0.25));
  }

  // ── the Thimbleberry ──────────────────────────────────────────────────────
  const THIMBLE = {
    young: 0.3, len: 0.15, wid: 0.17,
    // By variant, what a bunch carries, its topmost first: F open, b in bud, s gone over, r p g a red, a pink and a green fruit.
    bunch: { flower: ['Fbsb', 'FbF', 'bFbb', 'FFbb', 'Fsb'], late: ['sFsg', 'gsF', 'sgbg', 'Fgs', 'gsgs'], fruit: ['rprg', 'prr', 'rrpgp', 'rgr', 'pr'] },
    stem: [0.042, 0.062], stalk: [0.026, 0.046], rad: 0.0013,
    petal: { long: 0.0235, wid: [0.8, 0.98], wedge: 0.36, torn: 0.06, rows: 6, cols: 14 },
    dome: [0.0066, 0.0036], ring: { many: 88, long: [0.0016, 0.0058], foot: 0.0064 },
    sepal: { long: 0.0195, wid: 0.0078 }, bud: { long: 0.0165, rad: 0.0046 },
    berry: { rad: 0.0069, high: 0.0092, beads: 78 },
    white: '#fbfcfb', shade: '#cdd5d3', foot: '#e6e9c2', pistil: '#dcd87e', pistil2: '#b3b04e', thread: '#eceabf', head: ['#c9a262', '#d6b478', '#ac8248'],
    green: '#9cad62', felt: '#c3cba0', tail: '#a97c4c', spent: '#8f623c', spent2: '#b4854f', wood: '#93984f', joint: '#9a6b48',
    husk: '#c0a07a', husk2: '#cf9c94', husktail: '#8a6a48',
    ripe: { r: ['#c23a4c', '#8a2036'], p: ['#d07f7a', '#a9585c'], g: ['#b9ad72', '#8d8048'] }, down: '#eab9b4',
  };

  // A broad petal crumpled like paper: a fan from its foot at `o` along `f.t`, its
  // face to `f.n`, `L` long and `W` (by its length) to each side; `seed`, its own creases.
  function crepe(P, o, f, L, W, K, rows, cols, seed, tone, C) {
    const side = _hdCross(f.n, f.t), at = P.pos.length / 3, a1 = seed * 6.283, a2 = seed * 17.3, a3 = seed * 41.7, foot = rgb(C.foot), white = rgb(C.white), shade = rgb(C.shade);
    _hdVert(P, o, handLit(_hdMul(foot, tone), 0.7), 9, 0);
    for (let i = 1; i <= rows; i++) {
      for (let j = 0; j <= cols; j++) {
        const a = -1 + 2 * j / cols, th = a * 1.5, s = i / rows, rim = i === rows ? 1 + K.torn * (Math.sin(a * 7 + a1) + 0.6 * Math.sin(a * 15 + a2)) : 1;
        const y = s * Math.pow(Math.cos(th), K.wedge) * rim, x = y * Math.sin(th) * W;
        // Its creases run out from the foot and wander; its rim ruffles.
        const fold = Math.sin(a * 11 + a1 + 2.2 * y) * 0.5 + Math.sin(a * 5.3 + a2 - 3 * y) * 0.5, fine = Math.sin(y * 13 + a * 6 + a3);
        const lift = 0.16 * y * y + 0.046 * fold * Math.sqrt(y) + 0.02 * fine * y + 0.06 * y * y * y * Math.sin(a * 4.2 + a3);
        const c = _hdMul(handMix(handMix(foot, white, clip(y * 3.4 - 0.15)), shade, clip(0.42 - 0.42 * fold - 0.16 * fine)), tone);
        _hdVert(P, _hdAdd(o, _hdAdd(_hdAdd(_hdMul(f.t, L * y), _hdMul(side, L * x)), _hdMul(f.n, L * lift))), handLit(c, 0.8), 9, 0);
      }
    }
    for (let j = 0; j < cols; j++) P.idx.push(at, at + 1 + j, at + 2 + j);
    for (let i = 1; i < rows; i++) for (let j = 0; j < cols; j++) {
      const a = at + 1 + (i - 1) * (cols + 1) + j, e = a + cols + 1;
      P.idx.push(a, e, a + 1, a + 1, e, e + 1);
    }
  }

  // Its five sepals round `ax` from `o`, `lean` off it, each an egg drawn out into a tail.
  function tails(B, o, ax, turn, lean, K, face, back, tip, q) {
    const shape = (x) => (x < 0.46 ? Math.max(0.15, 1 - Math.pow(x / 0.46, 1.9)) : 0.15 - 0.09 * (x - 0.46));
    for (let k = 0; k < 5; k++) {
      const f = handRing(ax, turn + k * 1.2566 + 0.2 * (q() - 0.5), lean + 0.3 * (q() - 0.5)), len = K.long * (0.85 + 0.3 * q()), bow = 0.7 * (q() - 0.35);
      if (!B.whole()) { handKite(B.pig, o, f.t, _hdCross(ax, f.r), len, K.wid * 0.8, 0.25, handLit(back, 0.3), handLit(tip, 0.3)); continue; }
      handSheet(B.pig, _hdAdd(o, _hdMul(f.r, 0.0012)), f.t, f.n, { len: len, wid: K.wid, rows: 6, cols: 2, profile: shape, cup: 0.7, bend: [0.25, -bow], twist: (x) => 0.8 * bow * x * x,
        col: (x) => handLit(handMix(face, tip, clip(x * 1.9 - 0.9)), 0.4), back: (x) => handMix(back, tip, clip(x * 1.9 - 0.9)) });
    }
  }

  // The dome at a flower's middle, a grain of pistils all over it.
  function dome(B, o, ax, rad, high, c, dark) {
    handLathe(B.pig, o, ax, B.whole() ? [[0, rad], [high * 0.36, rad * 0.95], [high * 0.68, rad * 0.74], [high * 0.9, rad * 0.42], [high, 0]] : [[0, rad], [high * 0.7, rad * 0.66], [high, 0]], B.n(12, 5),
              (k, a) => handLit(handMix(c, dark, 0.5 + 0.5 * Math.sin(a * 6 + k * 21)), 0.35));
    if (!B.whole()) return;
    // The pistils themselves, a blunt point each, pale over the dark between them.
    const U = _hdPerp(ax), V = _hdCross(ax, U), P = B.pig, n = 84, r = 0.95 * rad / Math.sqrt(n);
    for (let i = 0; i < n; i++) {
      const s = Math.sqrt((i + 0.4) / n), a = i * 2.39996, out = _hdAdd(_hdMul(U, Math.cos(a)), _hdMul(V, Math.sin(a))), up = high * Math.pow(1 - Math.pow(s, 2.4), 0.6);
      const nrm = _hdUnit(_hdAdd(ax, _hdMul(out, 1.1 * s * s))), at = _hdAdd(o, _hdAdd(_hdMul(ax, up), _hdMul(out, rad * 0.97 * s))), u = _hdPerp(nrm), v = _hdCross(nrm, u), b = P.pos.length / 3, lit = 0.94 + 0.16 * ((i * 0.618) % 1);
      _hdVert(P, _hdAdd(at, _hdMul(nrm, 0.0009)), handLit(_hdMul(handMix(c, [1, 1, 1], 0.12), lit), 0.4), 9, 0);
      for (let j = 0; j < 3; j++) _hdVert(P, _hdAdd(at, _hdAdd(_hdMul(nrm, -0.0002), _hdAdd(_hdMul(u, r * Math.cos(j * 2.0944 + i)), _hdMul(v, r * Math.sin(j * 2.0944 + i))))), handLit(_hdMul(dark, lit), 0.35), 9, 0);
      for (let j = 0; j < 3; j++) P.idx.push(b, b + 1 + j, b + 1 + (j + 1) % 3);
    }
  }

  function openFlower(B, o, ax, T, q) {
    const P = B.pig, K = T.petal, turn = q() * 6.283, size = 0.92 + 0.14 * q(), W = span(K.wid, q()), flat = 1.22 + 0.2 * q();
    tails(B, _hdSub(o, _hdMul(ax, 0.001)), ax, turn + 0.63, 1.6 + 0.3 * q(), T.sepal, rgb(T.felt), rgb(T.green), rgb(T.tail), q);
    for (let k = 0; k < 5; k++) {
      const f = handRing(ax, turn + k * 1.2566 + 0.16 * (q() - 0.5), flat + 0.22 * (q() - 0.5));
      crepe(P, _hdAdd(o, _hdMul(f.r, 0.0026)), f, K.long * size * (0.93 + 0.14 * q()), W, K, B.n(K.rows, 1), B.n(K.cols, 4), q(), 0.94 + 0.08 * q(), T);
    }
    if (!B.whole()) { handLathe(P, _hdAdd(o, _hdMul(ax, 0.002)), ax, [[0, 0.0088], [0.0026, 0.0052], [0.004, 0]], 6, (k) => handLit(k < 0.4 ? rgb(T.head[0]) : rgb(T.pistil), 0.35)); return; }
    dome(B, _hdAdd(o, _hdMul(ax, 0.0012)), ax, T.dome[0] * size, T.dome[1] * size, rgb(T.pistil), rgb(T.pistil2));
    // The stamens, all round it in a broad ring, their ends tan.
    for (let i = 0; i < T.ring.many; i++) {
      const out = ((i * 0.618) % 1), f = handRing(ax, turn + i * 2.39996, 0.5 + 0.62 * out + 0.2 * (q() - 0.5)), side = _hdCross(ax, f.r), long = span(T.ring.long, q());
      const foot = _hdAdd(o, _hdAdd(_hdMul(f.r, T.ring.foot * (0.9 + 0.16 * out)), _hdMul(ax, 0.0016)));
      handSliver(P, foot, f.t, i % 2 ? side : f.n, long, 0.00042, 0, handLit(rgb(T.thread), 0.5), handLit(rgb(T.thread), 0.5));
      const c = rgb(T.head[i % 3]), end = _hdAdd(foot, _hdMul(f.t, long)), way = _hdUnit(_hdAdd(f.t, _hdMul(side, 1.4 * (q() - 0.5))));
      handKite(P, end, way, side, 0.0017, 0.00125, 0.5, handLit(_hdMul(c, 0.86), 0.4), handLit(c, 0.4));
      handKite(P, end, way, f.n, 0.0017, 0.0011, 0.5, handLit(_hdMul(c, 0.8), 0.4), handLit(_hdMul(c, 1.1), 0.4));
    }
  }

  // Shut: a felted green egg drawn out into a tail.
  function shutFlower(B, o, ax, T, q) {
    const K = T.bud, s = 0.72 + 0.4 * q(), r = K.rad * s, L = K.long * s, turn = q() * 6.283, green = rgb(T.green), felt = rgb(T.felt), tail = rgb(T.tail);
    if (!B.whole()) { woodyBall(B.pig, o, ax, L * 0.72, r, 4, 1, (k) => handLit(handMix(green, felt, k), 0.3)); return; }
    handLathe(B.pig, o, ax, [[0, r * 0.45], [L * 0.1, r * 0.92], [L * 0.24, r], [L * 0.4, r * 0.84], [L * 0.56, r * 0.42], [L * 0.7, r * 0.16], [L, 0]], 10,
              (k, a) => handLit(handMix(handMix(green, felt, 0.5 + 0.5 * Math.cos(a * 5 + turn)), tail, clip(k * 2 - 1)), 0.25));
  }

  // Over: the cup of its sepals, and in it the brush its stamens have dried to.
  function spentFlower(B, o, ax, T, q) {
    const P = B.pig, turn = q() * 6.283, dry = rgb(T.spent), dry2 = rgb(T.spent2);
    tails(B, o, ax, turn, 0.95 + 0.3 * q(), T.sepal, rgb(T.felt), rgb(T.green), rgb(T.tail), q);
    dome(B, _hdAdd(o, _hdMul(ax, 0.001)), ax, 0.0045, 0.0042, handMix(rgb(T.pistil2), dry, 0.2), rgb(T.green));
    for (let i = 0; i < B.n(46, 6); i++) {
      const f = handRing(ax, turn + i * 2.39996, 0.75 + 0.55 * q()), side = _hdCross(ax, f.r), long = 0.0034 + 0.0028 * q(), foot = _hdAdd(o, _hdMul(f.r, 0.0044));
      handSliver(P, foot, f.t, i % 2 ? side : f.n, long, B.n(0.0006, 0.002), 1, handLit(dry, 0.2), handLit(dry2, 0.2));
      if (B.whole()) handKite(P, _hdAdd(foot, _hdMul(f.t, long * 0.86)), f.t, side, 0.0013, 0.001, 0.5, handLit(dry, 0.2), handLit(dry2, 0.2));
    }
  }

  // A fruit: a soft dome of small beads over the dry star of its sepals.
  function thimble(B, o, ax, T, what, q) {
    const P = B.pig, K = T.berry, C = T.ripe[what], small = what === 'g' ? 0.74 : what === 'p' ? 0.92 : 1, R = K.rad * small * (0.93 + 0.14 * q()), H = K.high * small, turn = q() * 6.283;
    const top = rgb(C[0]), low = rgb(C[1]), husk = handMix(rgb(T.husk), rgb(T.husk2), what === 'g' ? 0.15 : 0.35 + 0.4 * q());
    tails(B, o, ax, turn, 1.45 + 0.35 * q(), T.sepal, handMix(husk, rgb(T.felt), 0.3), husk, rgb(T.husktail), q);
    handLathe(P, o, ax, [[-0.0004, R * 0.6], [H * 0.22, R * 0.94], [H * 0.55, R * 0.86], [H * 0.86, R * 0.5], [H * 0.97, 0]], B.n(9, 6), (k) => handLit(B.whole() ? low : handMix(low, top, 0.55 + 0.35 * k), 0.25));
    if (!B.whole()) return;
    const U = _hdPerp(ax), V = _hdCross(ax, U), n = Math.round(K.beads * small * small), r = 1.62 * R / Math.sqrt(n);
    for (let i = 0; i < n; i++) {
      const up = 1 - (i + 0.5) / n * 1.06, s = Math.sqrt(Math.max(0, 1 - up * up)), a = turn + i * 2.39996, out = _hdAdd(_hdMul(U, Math.cos(a)), _hdMul(V, Math.sin(a)));
      const nrm = _hdUnit(_hdAdd(_hdMul(ax, up / H), _hdMul(out, s / R))), at = _hdAdd(o, _hdAdd(_hdMul(ax, H * (0.06 + 0.92 * up)), _hdMul(out, R * Math.pow(s, 0.85)))), u = _hdPerp(nrm), v = _hdCross(nrm, u), b = P.pos.length / 3, lit = 0.86 + 0.28 * q();
      _hdVert(P, _hdAdd(at, _hdMul(nrm, r * 0.62)), handLit(_hdMul(handMix(top, rgb(T.down), what === 'g' ? 0.06 : 0.14), lit), 0.3), 9, 0);
      for (let j = 0; j < 5; j++) _hdVert(P, _hdAdd(at, _hdAdd(_hdMul(nrm, -r * 0.28), _hdAdd(_hdMul(u, r * Math.cos(j * 1.2566 + i)), _hdMul(v, r * Math.sin(j * 1.2566 + i))))), handLit(_hdMul(low, lit), 0.25), 9, 0);
      for (let j = 0; j < 5; j++) P.idx.push(b, b + 1 + j, b + 1 + (j + 1) % 5);
    }
  }

  // The bunch, stood up at its shoot's end (+y is up, +z out from the plant): a stalk, and one of its own to each.
  function bunch(B, o, T) {
    const own = woodyOwn(o), r = own(0), list = T.bunch[o.stage][o.v % 5], n = list.length, wood = rgb(T.wood), joint = rgb(T.joint), turn = r() * 6.283;
    const main = handPath([0, 0, 0], _hdUnit([0.3 * (r() - 0.5), 1, 0.1]), _hdUnit([0.4 * (r() - 0.5), 1, 0.15]), span(T.stem, r()), B.n(4, 1), 1);
    stalk(B, main, (k) => T.rad * (1.15 - 0.3 * k), joint, wood, 5);
    for (let i = 0; i < n; i++) {
      const q = own(i + 1), what = list[i], heavy = 'rpg'.indexOf(what) >= 0, foot = handAlong(main, i ? 1 - 0.18 * i : 1).at, az = turn + i * 2.39996 + 0.4 * (q() - 0.5);
      const out = [Math.cos(az), 0, Math.sin(az)], lean = i ? 0.55 + 0.35 * q() : 0.18 + 0.2 * q(), d0 = _hdUnit(_hdAdd(_hdMul(out, Math.sin(lean)), [0, Math.cos(lean), 0]));
      // Open ones turn their faces out from the plant and up; the rest look on along their stalks.
      const face = _hdUnit(what === 'F' ? _hdAdd(_hdMul(out, 0.62), [0.3 * (q() - 0.5), 0.72, 0.55]) : _hdAdd(_hdMul(d0, 1), [0, heavy ? 0.1 : 0.6, heavy ? 0.35 : 0.1]));
      const line = handPath(foot, d0, face, span(T.stalk, q()) * (what === 'F' ? 1 : 0.92), B.n(4, 1), 1.6), end = handAlong(line, 1), dir = B.whole() ? end.dir : face;
      stalk(B, line, (k) => T.rad * (0.72 - 0.1 * k), handMix(wood, joint, 0.25), wood);
      if (what === 'F') openFlower(B, end.at, dir, T, q);
      else if (what === 'b') shutFlower(B, end.at, dir, T, q);
      else if (what === 's') spentFlower(B, end.at, dir, T, q);
      else thimble(B, end.at, dir, T, what, q);
    }
  }

  // Flowers in the first of its months, half of them over in the last, and then its fruit.
  function bunchYear(p, month) {
    if (none(p, THIMBLE.young)) return '';
    const y = woodyYear(p, month);
    if (y.bloom !== null && y.bloom >= 0 && y.bloom <= 1) return y.bloom < 0.6 ? 'flower' : 'late';
    return y.fruit !== null && y.fruit >= 0 && y.fruit <= 1 ? 'fruit' : '';
  }

  // ── the Fragrant Sumac ────────────────────────────────────────────────────
  const SUMAC = {
    young: 0.3, len: 0.056, wid: 0.052,
    twig: { rad: [0.0018, 0.0015], hue: ['#97877a', '#7c675a', '#8d7a6c'], scar: '#c9b49e' },
    // By variant, what stands along a twig's end: [how far up it, how many spikes].
    nodes: [[[0.68, 1], [1, 2]], [[1, 3]], [[0.42, 1], [0.76, 1], [1, 2]], [[1, 1]], [[0.6, 1], [1, 2]]],
    shut: { len: 0.0078, rad: 0.0019, scales: 34, few: 9, skew: 0.75, blunt: 0.42, plate: [1.7, 1.5] },
    looks: { rest: { open: 0.16, foot: '#3f241c', face: '#7f4a37', edge: '#b58a72' } },
    spike: { flower: { len: [0.0105, 0.0165], cups: 30, open: 0.72 }, late: { len: [0.013, 0.019], cups: 26, open: 0.5 } }, cup: [0.00195, 0.0021], rad: 0.0031,
    petal: ['#efe795', '#e6db78', '#f3eeb0'], throat: '#c3a63c', shutcup: '#d9d177', bract: '#8a4a34', core: '#8f7b3c', set: '#a3ad4e',
    berries: { len: 0.036, wid: 0.031, many: [13, 9, 17, 7, 11], rad: 0.0033, long: 1.22 },
    ripe: { green: { top: ['#b4bb6c', '#bdbf7c', '#c79b7c'], low: '#7f8a45' }, fruit: { top: ['#cd4129', '#be3022', '#d45a38'], low: '#781c15' }, late: { top: ['#ad3a27', '#98301f', '#b85338'], low: '#5c1c17' } },
    dry: '#6b4a34', stem: '#8a6a50',
  };

  // One of its spikes from `at` along `dir`: shut and scaly, or crowded with yellow cups.
  function spike(B, at, dir, T, stage, q) {
    const P = B.pig, turn = q() * 6.283;
    if (stage === 'rest') { woodyCone(B, at, dir, T.shut, T.looks.rest, turn, 0.8 + 0.4 * q()); return; }
    const S = T.spike[stage], len = span(S.len, q()), n = B.n(S.cups, 0), R = T.rad;
    const line = handPath(at, dir, _hdUnit(_hdAdd(dir, [0.5 * (q() - 0.5), 0, 0.5 * (q() - 0.5)])), len, 4, 1), fat = (k) => R * Math.pow(Math.max(0, Math.sin(Math.PI * (0.14 + 0.8 * k))), 0.5);
    if (!B.whole()) { woodyCob(P, line, (k) => fat(k) * 1.55, 6, 5, 0.3, (k, up) => handLit(up ? rgb(T.petal[Math.floor(k * 7) % 3]) : handMix(rgb(T.throat), rgb(T.bract), 0.35), 0.5)); return; }
    handTube(P, line, 0.0009, 4, handLit(rgb(T.core), 0.2));
    for (let i = 0; i < n; i++) {
      const k = (i + 0.5) / n, a = handAlong(line, k), f = handRing(a.dir, turn + i * 2.39996, span([1.45, 0.35], Math.pow(k, 2.2)) + 0.3 * (q() - 0.5));
      const foot = _hdAdd(a.at, _hdMul(f.t, fat(k) * (0.55 + 0.25 * q()))), way = _hdUnit(_hdAdd(f.t, [0.3 * (q() - 0.5), 0.3 * (q() - 0.5), 0.3 * (q() - 0.5)])), own = 0.88 + 0.22 * q(), z = 0.86 + 0.26 * q();
      const hue = _hdMul(rgb(T.petal[Math.floor(q() * 3) % 3]), own);
      // The scale it came out from under, red-brown, at its foot.
      if (i % 2) { const g = handRing(a.dir, turn + i * 2.39996 + 0.5, 0.9); handKite(P, _hdAdd(a.at, _hdMul(g.r, 0.0009)), g.t, _hdCross(a.dir, g.r), R * 0.95, 0.0016, 0.5, handLit(rgb(T.bract), 0.2), handLit(_hdMul(rgb(T.bract), 1.35), 0.2)); }
      if (stage === 'late' && q() < 0.4) { woodyBall(P, foot, way, 0.0026 * z, 0.00125 * z, 5, 1, (t) => handLit(_hdMul(rgb(T.set), own * (0.8 + 0.3 * t)), 0.4)); continue; }
      if (q() > S.open || k > 0.93) { woodyBall(P, foot, way, 0.0032 * z, 0.0014 * z, 5, 2, (t, r) => handLit(_hdMul(handMix(rgb(T.shutcup), hue, t), 0.86 + 0.16 * Math.cos(r * 2.5)), 0.5)); continue; }
      // A cup of five blunt petals, darker in its throat, their tips turned out.
      const c = _hdAdd(foot, _hdMul(way, 0.0006 * z)), spin = q() * 6.283;
      handStar(P, c, way, spin, 5, [T.cup[0] * z, T.cup[1] * z], [T.cup[0] * 0.78 * z, T.cup[1] * 0.62 * z], handLit(_hdMul(rgb(T.throat), own), 0.4), handLit(hue, 0.6), 0.2);
      for (let j = 0; j < 5; j++) { const g = handRing(way, spin + j * 1.2566, 1.15); handKite(P, _hdAdd(c, _hdAdd(_hdMul(g.r, T.cup[0] * 0.62 * z), _hdMul(way, T.cup[1] * 0.72 * z))), g.t, _hdCross(way, g.r), 0.0017 * z, 0.0015 * z, 0.55, handLit(_hdMul(hue, 0.94), 0.6), handLit(_hdMul(hue, 1.04), 0.6)); }
    }
  }

  // The end of a twig (+y along it) with its spikes, at its tip and at the nodes below.
  function spikes(B, o, T) {
    const own = woodyOwn(o), r = own(0), L = Math.min(0.98 * o.H, 0.0345 * o.H / T.len + 0.0005), turn = r() * 6.283, hue = rgb(T.twig.hue[o.v % 3]);
    const pts = [0, 0.33, 0.66, 1].map((k) => [0.0011 * Math.sin(5 * k + turn), L * k, 0.001 * Math.cos(4 * k + turn)]);
    handTube(B.pig, pts, (k) => span(T.twig.rad, k), B.n(7, 3), () => handLit(hue, 0.08), 0.35);
    T.nodes[o.v % 5].forEach(([k, many], i) => {
      const at = handAlong(pts, k), last = k > 0.95;
      if (B.whole() && !last) woodyBall(B.pig, _hdAdd(at.at, [0, -0.0012, 0]), at.dir, 0.0024, span(T.twig.rad, k) * 1.32, 7, 1, () => handLit(handMix(hue, rgb(T.twig.scar), 0.35), 0.08));
      for (let j = 0; j < many; j++) {
        const q = own(10 * i + j + 1), f = handRing(at.dir, turn + i * 2.39996 + j * 6.2832 / many + 0.4 * (q() - 0.5), last ? (many > 1 ? 0.5 + 0.35 * q() : 0.12) : o.stage === 'rest' ? 0.5 + 0.2 * q() : 0.95 + 0.3 * q());
        spike(B, _hdAdd(at.at, _hdMul(f.r, last ? 0.0004 : 0.0015)), f.t, T, o.stage, q);
      }
    });
  }

  // A cluster of its berries, pressed together over a short stem, dusty with short hair: they
  // stand a golden angle apart over an egg as large as so many of them need.
  function cluster(B, o, T) {
    const own = woodyOwn(o), r = own(0), K = T.berries, P = B.pig, C = T.ripe[o.stage] || T.ripe.fruit, n = Math.max(3, Math.round(K.many[o.v % 5] * (o.stage === 'late' ? 0.72 : 1))), size = o.stage === 'green' ? 0.92 : 1, rad = K.rad * size;
    const R = rad * Math.sqrt(n / 2.75), up = R * K.long, mid = [0, 0.0035 + up + rad, 0], turn = r() * 6.283, stem = rgb(T.stem);
    stalk(B, [[0, 0, 0], [0.0006, mid[1] * 0.6, 0.0004], [0, mid[1] + up * 0.5, 0]], 0.0009, stem, stem);
    for (let i = 0; i < n; i++) {
      const q = own(i + 1), y = 1 - 2 * (i + 0.5) / n, s = Math.sqrt(1 - y * y), a = turn + i * 2.39996, out = _hdUnit([Math.cos(a) * s, y * 0.9 + 0.12, Math.sin(a) * s]);
      const c = _hdAdd(mid, [Math.cos(a) * s * R, y * up, Math.sin(a) * s * R]), z = rad * (0.9 + 0.2 * q()), foot = _hdSub(c, _hdMul(out, z)), own1 = 0.86 + 0.26 * q();
      const top = rgb(C.top[Math.floor(q() * 3) % 3]), low = rgb(C.low), ph = q() * 6.283;
      // (Further off a ball's dark foot is most of what is seen of it, and a bunch was one red flower: there it is lit nearly to the foot, and rounder.)
      woodyBall(P, foot, out, 2 * z, z, B.n(8, 6), B.n(4, 2), (k, b) => handLit(_hdMul(handMix(low, top, clip(B.n(0.12, 0.45) + 1.35 * k)), own1 * (0.93 + 0.1 * Math.sin(b * 3 + k * 9 + ph))), 0.2));
      if (!B.whole()) continue;
      // The dry stub of its flower at its end, and here and there the stalk of one that has dropped.
      handKite(P, _hdAdd(c, _hdMul(out, z * 0.98)), _hdUnit(_hdAdd(out, [0.5 * (q() - 0.5), 0, 0.5 * (q() - 0.5)])), _hdPerp(out), 0.0011, 0.0009, 0.4, handLit(rgb(T.dry), 0.1), handLit(rgb(T.dry), 0.1));
      if (i % 4 === 1) { const d = _hdUnit([Math.cos(a + 0.8), 0.9 * y + 0.25, Math.sin(a + 0.8)]); woodyBall(P, _hdAdd(mid, _hdMul(d, R + 0.2 * rad)), d, 0.0024, 0.0011, 4, 1, () => handLit(_hdMul(rgb(T.dry), own1), 0.1)); }
    }
  }

  // Spikes: shut on the bare twig until its months, open in the first of them, going over in the last.
  function spikeYear(p, month) {
    if (none(p, SUMAC.young)) return '';
    const y = woodyYear(p, month);
    if (y.bloom !== null && y.bloom >= 0 && y.bloom <= 1) return y.bloom < 0.6 ? 'flower' : 'late';
    return y.bare ? 'rest' : '';
  }
  // Berries, green from when its flowers are over; fewer of them left in the last of their months.
  function berryYear(young) {
    return (p, month) => {
      if (none(p, young)) return '';
      const y = woodyYear(p, month), f = y.fruit, b = y.bloom;
      if (f === null || (b !== null && b >= 0 && b <= 1)) return '';
      if (f >= 0 && f <= 1) return f === 1 && p.fruit_end !== p.fruit_start ? 'late' : 'fruit';
      return f < 0 && b > 1 && !y.bare ? 'green' : '';
    };
  }

  // ── the Creeping Oregon Grape ─────────────────────────────────────────────
  const GRAPE = {
    len: 0.062, wid: 0.078, young: 0.3,
    // By variant, its spikes: [how long (m), which way they lean, how far].
    spikes: [[[0.046, 0.4, 0.22], [0.036, 3.4, 0.6]], [[0.048, 2.0, 0.12], [0.034, 4.4, 0.62], [0.030, 0.2, 0.68]], [[0.05, 1.0, 0.2]], [[0.042, 5.2, 0.3], [0.04, 2.2, 0.46]], [[0.046, 3.0, 0.16], [0.032, 0.7, 0.66], [0.033, 5.1, 0.6]]],
    gap: 0.0021, stalk: [0.0088, 0.0036], globe: 0.0033, sepal: [0.0047, 0.0046],
    yellow: '#f6d21c', deep: '#ebb714', amber: '#dfa613', shut: '#f0c91c', greenbud: '#b7bd42', stem: '#9fb04c', stem2: '#b7b95c', bract: '#a8b45c', blush: '#b0603c',
    berries: { len: 0.055, wid: 0.082, axis: [0.026, 0.036], many: [14, 10, 19, 8, 16], stalk: [0.0075, 0.0125], rad: 0.0043 },
    ripe: { green: { hue: '#8fae5c', rub: '#7a9448', bloom: '#a9bf80' }, fruit: { hue: '#6a8db6', rub: '#465b82', bloom: '#93b1d3' }, late: { hue: '#62809f', rub: '#3e4c6a', bloom: '#86a0bf' } }, scar: '#2c2a38', scargreen: '#6a5a34',
  };

  // One flower at `o`, facing `ax`: three round sepals laid open, and in them a globe of cupped ones, darker down in it.
  function globe(B, o, ax, T, open, q) {
    const P = B.pig, turn = q() * 6.283, own = 0.92 + 0.14 * q(), yellow = _hdMul(rgb(T.yellow), own), deep = _hdMul(rgb(T.deep), own), g = T.globe * (0.92 + 0.16 * q());
    if (!open) {                                        // a bud: round sepals laid one over the next
      woodyBall(P, o, ax, g * 1.9, g * 0.86, B.n(8, 4), B.n(3, 1), (k, a) => handLit(_hdMul(handMix(_hdMul(rgb(T.shut), own), deep, 0.35 - 0.3 * Math.cos(a * 3 + turn + k * 2)), 1), 0.4));
      return;
    }
    if (!B.whole()) { woodyBall(P, o, ax, g * 1.7, g * 1.3, 5, 1, (k) => handLit(k > 0.8 ? deep : yellow, 0.5)); return; }
    const S = T.sepal;
    for (let j = 0; j < 3; j++) {
      const f = handRing(ax, turn + j * 2.0944 + 0.3 * (q() - 0.5), 1.35 + 0.45 * q());
      handSheet(P, _hdAdd(o, _hdMul(f.r, g * 0.3)), f.t, f.n, { len: S[0] * (0.88 + 0.24 * q()), wid: S[1], rows: 3, cols: 2, profile: handOutline(0.55, 0.42, 0.42, 0.9), cup: 0.5, bend: [0.15, 0.5 * (q() - 0.3)],
        col: (x, u) => handLit(handMix(yellow, deep, 0.35 * (1 - x) + 0.1 * Math.abs(u)), 0.6) });
    }
    // Six more, cupped into a globe that is open at the top.
    for (let j = 0; j < 6; j++) {
      const f = handRing(ax, turn + 0.5236 + j * 1.0472, j % 2 ? 0.95 : 0.78);
      handSheet(P, _hdAdd(o, _hdMul(f.r, g * 0.22)), f.t, f.n, { len: g * 1.75, wid: g * 1.42, rows: 3, cols: 2, profile: handOutline(0.6, 0.5, 0.4, 0.9), cup: 0.75, bend: [-0.1, 1.25],
        col: (x, u) => handLit(handMix(yellow, deep, 0.3 * Math.abs(u) + 0.35 * (1 - x) + (j % 2 ? 0.12 : 0)), 0.55), back: (x) => handMix(yellow, deep, 0.25 * (1 - x)) });
    }
    woodyBall(P, _hdAdd(o, _hdMul(ax, g * 0.25)), ax, g * 1.0, g * 0.55, 6, 1, () => handLit(_hdMul(rgb(T.amber), own), 0.4));
  }

  // The spikes at the end of a stem (+y up, +z out from the plant).
  function racemes(B, o, T) {
    const own = woodyOwn(o), late = o.stage === 'flower';
    T.spikes[o.v % 5].forEach(([long, az, lean], s) => {
      const q0 = own(100 * s), out = [Math.cos(az), 0, Math.sin(az)], d0 = _hdUnit(_hdAdd(_hdMul(out, Math.sin(lean)), [0, Math.cos(lean), 0])), line = handPath([0, 0, 0], d0, _hdUnit(_hdLerp(d0, [0, 1, 0], 0.4)), long, 5, 1);
      stalk(B, line, (k) => 0.0013 - 0.0008 * k, rgb(T.stem), rgb(T.stem2), 5);
      const n = Math.round(0.86 * long / T.gap), near = B.whole(), turn = q0() * 6.283;
      for (let i = 0; i < n; i++) {
        const q = own(100 * s + i + 1), k = 0.14 + 0.86 * (i + 0.5) / n, a = handAlong(line, k), f = handRing(a.dir, turn + i * 2.39996 + 0.3 * (q() - 0.5), span([1.35, 0.4], Math.pow(k, 1.8)) + 0.2 * (q() - 0.5));
        // They open from the foot up: the topmost are small, green and shut.
        const age = clip((late ? 1.22 : 0.62) - k + 0.12 * (q() - 0.5)), ped = span([T.stalk[1], T.stalk[0]], clip(age * 2.4)) * (near ? 1 : 0.82), end = _hdAdd(a.at, _hdMul(f.t, ped));
        const hang = _hdUnit(_hdAdd(f.t, [0, -0.55 * clip(age * 2), 0]));
        // Further off every flower is still there, held a little closer: half of them, and no stalks, was a cloud of loose beads.
        if (near) { stalk(B, [a.at, end], 0.00042, rgb(T.stem2), rgb(T.stem2), 3); handKite(B.pig, a.at, _hdUnit(_hdAdd(f.t, a.dir)), _hdCross(a.dir, f.r), 0.0024, 0.0014, 0.4, handLit(rgb(T.bract), 0.3), handLit(rgb(T.bract), 0.3)); }
        if (age > 0.3) globe(B, end, hang, T, true, q);
        else if (age > 0.1) globe(B, end, hang, T, false, q);
        else woodyBall(B.pig, end, f.t, 0.0042, 0.0019, B.n(6, 4), B.n(2, 1), (t) => handLit(handMix(rgb(T.greenbud), rgb(T.shut), 0.3 + 0.6 * t), 0.4));
      }
    });
  }

  // Its berries, bowed over on the same stem: a grey-blue bloom, rubbed off dark in places, and a round scar at the end.
  function grapes(B, o, T) {
    const own = woodyOwn(o), r = own(0), K = T.berries, C = T.ripe[o.stage] || T.ripe.fruit, P = B.pig, az = 1.57 + 1.6 * (r() - 0.5), n = Math.max(3, Math.round(K.many[o.v % 5] * (o.stage === 'late' ? 0.6 : 1))), z0 = o.stage === 'green' ? 0.72 : 1;
    const out = [Math.cos(az), 0, Math.sin(az)], line = handPath([0, 0, 0], _hdUnit([0.35 * out[0], 1, 0.35 * out[2]]), _hdUnit([out[0], 0.15, out[2]]), span(K.axis, r()), 5, 1), turn = r() * 6.283;
    stalk(B, line, (k) => 0.0012 - 0.0006 * k, rgb(T.stem), rgb(T.stem2), 5);
    const hue = rgb(C.hue), rub = rgb(C.rub), bloom = rgb(C.bloom), took = [];
    for (let i = 0; i < n; i++) {
      const q = own(i + 1), a = handAlong(line, 0.22 + 0.78 * (i + 0.5) / n), f = handRing(a.dir, turn + i * 2.39996, 1.25 - 0.55 * Math.pow(i / n, 3));
      took.push({ q: q, from: a.at, at: _hdAdd(a.at, _hdMul(_hdUnit(_hdAdd(f.t, [0, -0.2, 0])), span(K.stalk, q()))) });
    }
    // They press each other aside until no two are in one place.
    for (let t = 0; t < 12; t++) for (let i = 1; i < n; i++) for (let j = 0; j < i; j++) {
      const way = _hdSub(took[i].at, took[j].at), d = _hdLen(way), gap = 1.86 * K.rad * z0;
      if (d < gap && d > 1e-7) { const push = _hdMul(way, (gap - d) / d * 0.5); took[i].at = _hdAdd(took[i].at, push); took[j].at = _hdSub(took[j].at, push); }
    }
    for (const b of took) {
      const q = b.q, d = _hdUnit(_hdSub(b.at, b.from)), rad = K.rad * z0 * (0.88 + 0.22 * q()), foot = _hdSub(b.at, _hdMul(d, rad)), a1 = q() * 6.283, a2 = q() * 6.283, worn = 0.3 + 0.7 * q();
      stalk(B, [b.from, foot], 0.0004, rgb(T.stem2), rgb(T.stem2), 3);
      woodyBall(P, foot, d, 2.06 * rad, rad, B.n(10, 6), B.n(6, 2), (k, a) => {
        const patch = clip(2.2 * (Math.sin(a * 2 + a1 + 5 * k) * Math.sin(k * 7 + a2) - 0.62 + 0.25 * worn));
        return handLit(handMix(handMix(hue, bloom, 0.2 + 0.5 * Math.max(0, Math.sin(a + a2 + 3 * k))), rub, B.whole() ? 0.75 * patch : 0), 0.18);
      });
      if (!B.whole()) continue;
      const tip = _hdAdd(foot, _hdMul(d, 2.06 * rad));
      handLathe(P, tip, d, [[-0.0003, 0.0013], [0.00035, 0.0011], [0.0001, 0]], 7, () => handLit(rgb(o.stage === 'green' ? T.scargreen : T.scar), 0.1));
    }
  }

  // Mostly shut in the first of its months, open in the last.
  function racemeYear(p, month) {
    if (none(p, GRAPE.young)) return '';
    const b = woodyYear(p, month).bloom;
    return b !== null && b >= 0 && b <= 1 ? (b < 0.5 && p.bloom_end !== p.bloom_start ? 'bud' : 'flower') : '';
  }

  // Each kind's model: its parts, dealt over all of its shoots (`spread`).
  const model = (key, parts) => ({ key: key, makes: { flowers: true, fruit: true }, spread: 1, parts: parts });
  WOODY_MODELS['rubus parviflorus'] = model('rubus parviflorus', [
    { name: 'bunch', len: THIMBLE.len, wid: THIMBLE.wid, variants: 5, tile: 176, stage: bunchYear, build: (B, o) => bunch(B, o, THIMBLE),
      sit: { share: 0.6, most: 240, ends: 0.6, how: 'up', back: 0 } }]);
  WOODY_MODELS['rhus aromatica'] = model('rhus aromatica', [
    { name: 'spikes', len: SUMAC.len, wid: SUMAC.wid, variants: 5, tile: 144, stage: spikeYear, build: (B, o) => spikes(B, o, SUMAC),
      sit: { share: (s) => (s === 'rest' ? 0.5 : 0.6), most: (s) => (s === 'rest' ? 600 : 800), ends: (s) => (s === 'rest' ? 0.5 : 0.62), how: 'along', back: 1, twig: (s) => (s === 'late' ? 'beside' : 'whole') } },
    { name: 'berries', len: SUMAC.berries.len, wid: SUMAC.berries.wid, variants: 5, tile: 112, stage: berryYear(SUMAC.young), build: (B, o) => cluster(B, o, SUMAC),
      sit: { share: (s) => (s === 'late' ? 0.2 : 0.28), most: 420, ends: (s) => (s === 'late' ? 0.22 : 0.3), how: 'along', back: 0.35 } }]);
  WOODY_MODELS['mahonia repens'] = model('mahonia repens', [
    { name: 'racemes', len: GRAPE.len, wid: GRAPE.wid, variants: 5, tile: 144, stage: racemeYear, build: (B, o) => racemes(B, o, GRAPE),
      sit: { share: 0.5, most: 80, ends: 0.5, how: 'up', back: 0 } },
    { name: 'grapes', len: GRAPE.berries.len, wid: GRAPE.berries.wid, variants: 5, tile: 128, stage: berryYear(GRAPE.young), build: (B, o) => grapes(B, o, GRAPE),
      sit: { share: (s) => (s === 'late' ? 0.25 : 0.42), most: 70, ends: (s) => (s === 'late' ? 0.25 : 0.42), how: 'up', back: 0 } }]);
})();

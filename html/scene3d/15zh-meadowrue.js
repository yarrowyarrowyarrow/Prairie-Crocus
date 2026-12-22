// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The meadow-rues, made by hand (V4.60, F369) ────────────────────────────
//
// *Thalictrum venulosum* and *Thalictrum dasycarpum*: two of one habit, leaves
// divided in threes and in threes again into small blunt-lobed leaflets, and
// above them a branched head of flowers that have no petals at all. One model,
// two rows (KINDS), built on 15j-byhand.js's pen from photographs (iNaturalist
// photo ids): the first kind's are the owner's own picks, the second's have
// not been before the owner.
//
// **Male and female are on separate plants**, and are the model's two
// variants (as the field pussytoes' are, 15s-flattops.js): variant 0 a male,
// variant 1 a female, so a planting holds both. Nothing records a plant's sex;
// which one a planted one is follows from where it stands. From a distance
// every plant is its variant 0's picture: a male.
//
// **Veiny meadow-rue.** The owner, on the reference page, 21 December 2026:
// *"The flower is distinct with the center drooping down. The leaves are not
// far off but should be fuller and represent the uniqueness."* (Ticked as most
// wrong: leaves, size, petals.)
//
//   * **the flower** (509445530, 41886503, 201700853): the drooping centre is
//     a male's stamens. From a stalk bent over like a crook hang four small
//     pale green sepals, a cap three and a half millimetres long; out of it a
//     score of fine purplish threads, and at the end of each a yellow rod four
//     millimetres long, side by side like a skirt. Eleven millimetres from cap
//     to hem. Seventy to ninety-five to a stem, in a narrow head on short side
//     arms; with age the cap goes cream and the rods tan (201700853);
//   * **the female** (47584467, in fruit): stars of five to eight pointed
//     grains, yellow-green, one in three flushed with maroon, a hook at each tip;
//   * **the leaf** (86176896, 208340487): a level spray of thirty-six leaflets
//     or more in threes, each two centimetres across and as round as it is
//     long, cut into three lobes and those into round teeth, seven in all; on
//     stalks like wire, the leaflets just touching;
//   * **the plant** (393529164): a cloud of such leaves in the lower half, and
//     straight stems through it that carry the heads clear above.
//
// **Tall meadow rue**, three times as tall:
//
//   * **the flower** (404145716, 295805632): white. The male's threads are
//     stiff and thick and stand as one brush, cream at the hem and brown when
//     old, under four small white sepals; seven to nine millimetres, in
//     bunches of five to twelve at the ends of the arms of an open pyramid;
//     round cream buds among them. The stem maroon toward the top;
//   * **the female** (405606244, 85648125): bursts a centimetre across of
//     eight to fourteen green spindles, each with a curled brown thread;
//   * **the leaf** (505495529, 295805632): leaflets twice the size, longer
//     than wide, with three blunt points at the far end and no teeth between
//     them; a greyer green; up the whole stem, arching over.
//
// **Through the year**, from the months recorded (both in flower June and
// July; fruit August and September for the tall one, none recorded for the
// other): leaves from May with the buds hanging in them, the first flowers in
// June with a third still in bud, the old flowers and young fruit in July.
// Then a male's stalks stand empty and a female's carry its grains, until the
// frost; in winter dry stems, a few leaves hanging.
//
// Estimates, stated (P9): the stems (five of each; the catalogue records five
// and twelve, and twelve of the tall one's heads would be the whole budget of
// a yard), a female's flowers (no photograph shows one: the young fruit with
// longer, paler threads, and half as many to a stem), that a plant is as
// likely male as female, that old flowers stay on through July, what stands in
// winter, and every colour, read off the photographs by eye and by the
// owner's clicks.

(function () {
  const UP = [0, 1, 0], DOWN = [0, -1, 0];
  // Half a leaflet's edge, from its foot to its tip: [forward, out to the side,
  // tone], in leaflet lengths. `round`: three lobes, each cut again into round
  // teeth, seven in all (208340487). `three`: three blunt points at the far end
  // and nothing between (505495529).
  const EDGE = {
    round: [[-0.07, 0.16, 1.04], [0.05, 0.4, 1.02], [0.3, 0.54, 1.04], [0.49, 0.56, 1.06], [0.57, 0.48, 1.04], [0.54, 0.42, 0.95], [0.66, 0.43, 1.06],
            [0.74, 0.34, 1.04], [0.54, 0.2, 0.86], [0.8, 0.24, 1.06], [0.885, 0.16, 1.04], [0.86, 0.09, 0.95], [0.98, 0.075, 1.06]],
    three: [[0.01, 0.14, 1.04], [0.2, 0.32, 1.02], [0.52, 0.39, 1.04], [0.8, 0.36, 1.08], [0.72, 0.16, 0.88], [0.89, 0.12, 1.04], [0.99, 0.03, 1.08]],
  };
  // Where the threes of leaflets stand on a whole leaf, laid flat (86176896):
  // [to the side, forward, which way they head (degrees off forward), the fork
  // they hang from], in leaflet lengths. The first five are a small leaf.
  const FORK = [[0, 0], [0, 2], [-1.5, 0.95], [1.5, 0.95]];
  const SIT = [[0, 3.75, 0, 1], [-1.3, 2.95, -55, 1], [1.3, 2.95, 55, 1], [-2.75, 1.6, -62, 2], [2.75, 1.6, 62, 3], [-2.45, 0.1, -118, 2],
               [2.45, 0.1, 118, 3], [-1.35, 1.45, -12, 2], [1.35, 1.45, 12, 3], [0.1, 2.05, 8, 1], [-1.2, 0.25, -165, 2], [1.2, 0.25, 165, 3]];

  // What differs from one kind to the other, each read off its own photographs;
  // a pair of numbers is a length in metres and as a share of the plant's
  // height, and the smaller is drawn (but `n`, `arms`, `stamens`: whole plant,
  // light plant). The stems: how many, how far apart their feet stand (of the
  // width), how far the outermost leans, how much shorter the shortest is, how
  // thick at foot and tip (m).
  // `leaf`: a leaflet's length and edge; how far the side ones of a three turn
  //   out, how long the middle one's stalk is, how close the threes stand, how
  //   far the spray arches, its wires' thickness (m) and tone.
  // `ground`: leaves from the ground, how many, of how many threes, on what
  //   stalk. `up`: a stem's leaves, how far up each stands, its threes, stalk
  //   (m on a full-grown plant) and size; `slope`: how they are held, the
  //   least and how much more (radians up).
  // `head`: where it starts, its side arms, their length, the top one's share of
  //   it, how far they stand off; the places along an arm that carry flowers
  //   and how many at each, a female's share of them (`few`), how many stems
  //   are drawn fine (`near`); a side twig's length, a flower's own stalk, the
  //   arms that have a small leaf.
  // `male`: a sepal's length and breadth and how far it stands off; the
  //   stamens, their thread's length and thickness, their rod's, how far they
  //   flare; `brush`: drawn as one bell of so many sides. `female`: its grains,
  //   a sepal, a grain in flower, its thread, a ripe grain, how fat.
  const KINDS = {
    'thalictrum venulosum': {
      green: '#608c3d',
      stems: [5, 5], foot: 0.2, lean: 0.14, short: 0.28, thick: [0.0016, 0.0004],
      leaf: { L: [0.022, 0.0367], edge: 'round', turn: 1.22, end: 0.32, open: 0.88, dome: 0.045, wire: 0.0005, stalk: [1.05, 0.6, 0.9] },
      ground: { n: [9, 5], sits: 12, stalk: [0.2, 0.333] },
      up: { at: [0.24, 0.42, 0.58], sits: [12, 9, 5], stalk: [0.06, 0.035, 0.014], size: [1, 0.95, 0.8], slope: [-0.35, 0.65] },
      head: { from: 0.69, arms: [14, 5], arm: [0.036, 0.06], narrow: 0.3, rise: 1, sites: 5, bunch: 1.7, few: 0.5, near: 1, fork: 0, crook: [0.0125, 0.0208], bracts: 2 },
      male: { cap: [0.0034, 0.0057], wide: 0.7, spread: 0.92, stamens: [15, 9], thread: [0.0042, 0.007], fine: 0.00028, rod: [0.0037, 0.0062], thick: 0.0008, flare: 0.48 },
      female: { n: 7, sepal: 0.0026, pistil: 0.0024, stigma: 0.0026, grain: [0.0056, 0.0093], fat: 0.2 },
      col: { stem0: '#a99a6a', stem1: '#a9bd6c', cap: '#a9cc58', rim: '#dfeeaa', capOld: '#d9c49c', thread: '#a87464', rod: '#d8ca2a', rodEnd: '#9a9420',
             rodOld: '#a08a26', bud: '#cfe0a0', pistil: '#a9c767', stigma: '#ece0d6', grain: '#c3cc72', flush: '#8c5a4a', dry: '#a48c64' } },
    'thalictrum dasycarpum': {
      green: '#5f8660',
      stems: [5, 5], foot: 0.1, lean: 0.12, short: 0.24, thick: [0.0032, 0.0004],
      leaf: { L: [0.042, 0.0233], edge: 'three', turn: 0.95, end: 0.3, open: 0.9, dome: 0.05, wire: 0.0007, stalk: [1.05, 0.85, 0.75] },
      ground: { n: [0, 0] },
      up: { at: [0.14, 0.26, 0.38, 0.5, 0.61, 0.71], sits: [12, 12, 12, 12, 9, 7], stalk: [0.12, 0.11, 0.1, 0.07, 0.04, 0.02],
            size: [1, 1, 1.04, 1, 0.92, 0.8], slope: [-0.6, 0.65] },
      head: { from: 0.77, arms: [13, 5], arm: [0.135, 0.075], narrow: 0.25, rise: 1.05, sites: 4, bunch: 7, few: 0.37, near: 0, fork: 0.026, crook: [0.0095, 0.0053], bracts: 3 },
      male: { cap: [0.0034, 0.0019], wide: 0.6, spread: 1.3, stamens: [6, 7], thread: [0.0061, 0.0034], fine: 0.0007, rod: [0.0022, 0.00122], thick: 0.0012, flare: 0.52, brush: 6 },
      female: { n: 11, sepal: 0.0024, pistil: 0.0024, stigma: 0.003, grain: [0.0052, 0.0029], fat: 0.17 },
      col: { stem0: '#7f9058', stem1: '#87605a', cap: '#f0f2e2', rim: '#fbfbf4', capOld: '#efeadb', thread: '#f4f5ec', rod: '#d9d35e', rodEnd: '#cfc75a',
             rodOld: '#a87038', bud: '#dfe29c', pistil: '#a5c766', stigma: '#e6dcd2', grain: '#a6c65c', flush: '#6c5038', dry: '#a08a68' } },
  };
  let T = KINDS['thalictrum venulosum'];       // the kind being built
  function colours() {
    if (!T.C) { T.C = {}; for (const k in T.col) T.C[k] = handRgb(T.col[k]); }
    return T.C;
  }
  const sz = (v, m) => Math.min(v[0], m * v[1]);
  const lit = (c, t, k) => [c[0] * k, c[1] * k, c[2] * k, t];

  // ── the leaf ──
  // One leaflet `L` long, from `at` (where its stalk ends) heading `dir`, its
  // face to `up`: a fan round a point inside it, its edges a little down. No
  // vein is asked of the leaf shader (its first number 9): on a leaflet this
  // small they come out as pleats. Paler teeth and darker clefts do it.
  function leaflet(B, at, dir, up, L, shade) {
    const part = B.leaf, side = _hdUnit(_hdCross(up, dir)), E = EDGE[T.leaf.edge], b = part.pos.length / 3;
    const put = (a, s, z, v) => _hdVert(part, _hdAdd(at, _hdAdd(_hdMul(dir, a * L), _hdAdd(_hdMul(side, s * L), _hdMul(up, z * L)))), [v, v, v], 9, 0);
    put(0.2, 0, 0.04, shade * 0.92); put(0, 0, 0, shade * 1.12);
    for (const [a, s, v] of E) put(a, s, -0.16 * s * s, shade * v);
    for (let i = E.length - 1; i >= 0; i--) put(E[i][0], -E[i][1], -0.16 * E[i][1] * E[i][1], shade * E[i][2]);
    const m = 2 * E.length + 1;
    for (let i = 0; i < m; i++) part.idx.push(b, b + 1 + (i + 1) % m, b + 1 + i);
  }
  // A thread: one flat ribbon along a line, turned any way.
  function ribbon(part, pts, w, ca, cb, rnd) {
    const n = pts.length, d = _hdUnit(_hdSub(pts[n - 1], pts[0])), s = _hdMul(_hdTurn(_hdPerp(d), d, rnd() * 3.14), w * 0.5), b = part.pos.length / 3;
    pts.forEach((p, i) => { const c = i < (n - 1) / 2 ? ca : cb; _hdVert(part, _hdSub(p, s), c, 9, 0); _hdVert(part, _hdAdd(p, s), c, 9, 0); });
    for (let i = 0; i + 1 < n; i++) { const a = b + i * 2; part.idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
  }
  // A leaf's blade: `n` threes of leaflets (SIT) on their wires, in one arched
  // plane, each leaflet turned a little its own way. A small one stands closer.
  function spray(B, at, dir, up, L, n, shade, rnd) {
    const K = T.leaf, side = _hdUnit(_hdCross(up, dir)), k = K.open * (n > 8 ? 1 : n > 3 ? 0.8 : 0.72), y0 = n > 3 ? 0 : n > 1 ? 2 : 3.75, w = K.wire;
    const lift = (x, y) => 0.12 - K.dome * (x * x + (y - 1.5) * (y - 1.5));
    const on = (x, y, z) => _hdAdd(at, _hdAdd(_hdMul(side, x * L), _hdAdd(_hdMul(dir, y * L), _hdMul(up, z * L))));
    const c = K.stalk.map((v) => v * shade), whole = B.whole();
    if (whole && n > 3) for (let i = 1; i < 4; i++) ribbon(B.leaf, [at, on(FORK[i][0] * k, FORK[i][1] * k, lift(FORK[i][0] * k, FORK[i][1] * k))], w * 1.6, c, c, rnd);
    for (let i = 0; i < n; i++) {
      const [sx, sy, sh, sf] = SIT[i], x = (sx + 0.35 * (rnd() - 0.5)) * k, y = (sy - y0 + 0.35 * (rnd() - 0.5)) * k, h = sh * 0.01745 + 0.4 * (rnd() - 0.5);
      const z = lift(x, y) + 0.3 * (rnd() - 0.5), p = on(x, y, z), u = _hdUnit(_hdAdd(up, _hdAdd(_hdMul(side, 2 * K.dome * x), _hdMul(dir, 2 * K.dome * (y - 1.5)))));
      const d = _hdUnit(_hdAdd(_hdMul(dir, Math.cos(h)), _hdMul(side, Math.sin(h)))), f = _hdUnit(_hdSub(d, _hdMul(u, _hdDot(u, d))));
      if (!whole) {
        // The light plant is the shadow: a flat patch where each three is.
        const b = B.leaf.pos.length / 3, v = shade * 0.95, m = _hdAdd(p, _hdMul(f, 0.5 * L));
        for (let j = 0; j < 5; j++) _hdVert(B.leaf, _hdAdd(m, _hdMul(_hdTurn(f, u, j * 1.2566), 0.98 * L)), [v, v, v], 9, 0);
        B.leaf.idx.push(b, b + 1, b + 2, b, b + 2, b + 3, b, b + 3, b + 4);
        continue;
      }
      const from = on(FORK[sf][0] * k, (FORK[sf][1] - y0) * k, lift(FORK[sf][0] * k, FORK[sf][1] * k));
      if (n > 1) ribbon(B.leaf, [from, p], w * 1.2, c, c, rnd);
      for (let j = -1; j <= 1; j++) {
        const g = _hdTurn(f, u, j * K.turn + 0.25 * (rnd() - 0.5)), len = (j ? 0.1 : K.end) * (0.8 + 0.4 * rnd()) * L, e = _hdAdd(p, _hdMul(g, len));
        if (!j) ribbon(B.leaf, [p, e], w, c, c, rnd);
        leaflet(B, e, _hdTurn(g, _hdUnit(_hdCross(u, g)), 0.3 * (rnd() - 0.5)), _hdTurn(u, g, 1.05 * (rnd() - 0.5)),
                L * (j ? 0.87 : 1) * (0.9 + 0.2 * rnd()), shade * (0.74 + 0.42 * rnd()));
      }
    }
  }
  // A leaf on its stalk, `len` long: from `o`, leaving along `d0`, heading `az`
  // and `el` radians up by its end (`late` over 1: it rises first and bends last).
  function frond(B, o, d0, az, el, len, L, n, shade, rnd, late) {
    const out = handDir(az, el), pts = handPath(o, d0, out, len, B.n(4, 2), late || 1), c = T.leaf.stalk.map((v) => v * shade);
    if (B.whole() && len > L) handTube(B.leaf, pts, (k) => T.leaf.wire * (1.5 - 0.5 * k), 3, c);
    else ribbon(B.leaf, pts, T.leaf.wire * 2, c, c, rnd);
    spray(B, pts[pts.length - 1], out, _hdTurn(handDir(az, el + 1.571), out, (rnd() - 0.5) * 1.1), L, n, shade, rnd);
  }

  // ── the flowers ──
  // A small spindle, a rod's or a grain's: a foot, a ring a share `mid` of the way along, a tip.
  function grain(part, o, ax, len, wid, sides, mid, ca, cb) {
    const U0 = _hdPerp(ax), V0 = _hdCross(ax, U0), b = part.pos.length / 3, m = _hdAdd(o, _hdMul(ax, len * mid));
    _hdVert(part, o, ca, 9, 0); _hdVert(part, _hdAdd(o, _hdMul(ax, len)), cb, 9, 0);
    for (let j = 0; j < sides; j++) {
      const an = j * 6.2832 / sides;
      _hdVert(part, _hdAdd(m, _hdAdd(_hdMul(U0, Math.cos(an) * wid), _hdMul(V0, Math.sin(an) * wid))), ca, 9, 0);
    }
    for (let j = 0; j < sides; j++) { const p = b + 2 + j, q = b + 2 + (j + 1) % sides; part.idx.push(b, q, p, p, q, b + 1); }
  }
  // Four small sepals at `o` round `ax`, standing `spread` off it, arched away from it.
  function cap(B, o, ax, len, wid, spread, mid, rim, tint, rnd, fine) {
    const spin = rnd() * 6.283;
    for (let k = 0; k < 4; k++) {
      const f = handRing(ax, spin + k * 1.5708 + 0.3 * (rnd() - 0.5), spread + 0.3 * (rnd() - 0.5)), s = _hdCross(f.n, f.t);
      const l = len * (0.9 + 0.2 * rnd()), b = B.pig.pos.length / 3;
      const put = (a, w, z, c) => _hdVert(B.pig, _hdAdd(o, _hdAdd(_hdMul(f.t, a * l), _hdAdd(_hdMul(s, w * l), _hdMul(f.n, -z * l)))), lit(c, 0.55, tint), 9, 0);
      put(0, 0, 0, mid); put(0.6, -0.5 * wid, 0, rim); put(1, 0, -0.05, rim); put(0.6, 0.5 * wid, 0, rim);
      if (fine) { put(0.5, 0, 0.16, mid); B.pig.idx.push(b, b + 4, b + 1, b + 1, b + 4, b + 2, b + 2, b + 4, b + 3, b + 3, b + 4, b); }
      else B.pig.idx.push(b, b + 2, b + 1, b, b + 3, b + 2);
    }
  }
  // A male flower hanging along `ax`: its cap, and out of it the stamens, thread and rod.
  function tassel(B, o, ax, H, old, fine, rnd) {
    const M = T.male, C = colours(), n = M.stamens[fine ? 0 : 1], tl = sz(M.thread, H), rl = sz(M.rod, H), tint = 0.92 + 0.16 * rnd(), spin = rnd() * 6.283, k = tl / M.thread[0];
    cap(B, o, ax, sz(M.cap, H), M.wide, M.spread + (old ? 0.25 : 0), old ? C.capOld : C.cap, old ? handMix(C.capOld, C.rim, 0.4) : C.rim, tint, rnd, fine);
    const rod = old ? C.rodOld : C.rod, end = old ? handMix(C.rodOld, C.flush, 0.15) : C.rodEnd;
    if (M.brush) {
      // So many stiff threads that they stand as one: a bell with a notched edge, and threads out past it.
      const m = M.brush, b = B.pig.pos.length / 3, w = lit(C.thread, 0.5, tint), g = lit(handMix(C.thread, rod, old ? 0.45 : 0.8), 0.5, tint);
      for (let j = 0; j < 2 * m; j++) {
        const d = handRing(ax, spin + (j % m) * 6.2832 / m, j < m ? 1 : M.flare * 0.85).t;
        _hdVert(B.pig, _hdAdd(o, _hdMul(d, tl * (j < m ? 0.14 : 1 + 0.22 * (j % 2)))), j < m ? w : g, 9, 0);
      }
      for (let j = 0; j < m; j++) { const p = b + j, q = b + (j + 1) % m; B.pig.idx.push(p, q, p + m, q, q + m, p + m); }
      for (let j = 0; j < n; j++) {
        const d = handRing(ax, spin + 0.4 + j * 2.39996, M.flare * (0.35 + 0.75 * Math.sqrt((j + 0.5) / n))).t, v = tint * (0.9 + 0.2 * rnd());
        ribbon(B.pig, [_hdAdd(o, _hdMul(d, tl * 0.45)), _hdAdd(o, _hdMul(d, (tl + rl) * (0.9 + 0.2 * rnd())))], M.thick * k, lit(C.thread, 0.4, v), lit(rod, 0.4, v), rnd);
      }
      return;
    }
    for (let j = 0; j < n; j++) {
      const d = handRing(ax, spin + j * 2.39996, M.flare * Math.sqrt((j + 0.6) / n) * (old ? 1.25 : 1)).t, a = _hdAdd(o, _hdMul(d, tl * (0.88 + 0.24 * rnd())));
      const g = _hdUnit(_hdLerp(d, ax, 0.55)), v = tint * (0.88 + 0.24 * rnd());
      ribbon(B.pig, [o, a], M.fine * k, lit(C.thread, 0.4, tint), lit(C.thread, 0.4, tint), rnd);
      if (fine) grain(B.pig, a, g, rl * (0.9 + 0.2 * rnd()), M.thick * k * 0.5, 3, 0.55, lit(rod, 0.35, v), lit(end, 0.35, v));
      else ribbon(B.pig, [a, _hdAdd(a, _hdMul(g, rl))], M.thick * k * 1.15, lit(rod, 0.35, v), lit(end, 0.35, v), rnd);
    }
  }
  // A female flower, or its fruit (`ripe` 0 to 1): a burst of green grains, each with its stigma.
  function burst(B, o, ax, H, ripe, fine, rnd, n0) {
    const F = T.female, C = colours(), k = sz(F.grain, H) / F.grain[0], tint = 0.9 + 0.2 * rnd(), spin = rnd() * 6.283, n = n0 || F.n;
    const len = (F.pistil + (F.grain[0] - F.pistil) * ripe) * k, body = handMix(C.pistil, C.grain, ripe), red = ripe && rnd() < 0.35 ? 0.55 : 0.1 * ripe;
    if (!ripe) cap(B, o, ax, F.sepal * k, 0.6, 1.75, C.cap, C.rim, tint, rnd, false);
    for (let j = 0; j < n; j++) {
      const d = handRing(ax, spin + j * 2.39996, 0.25 + 1.35 * Math.sqrt((j + 0.4) / n)).t, c = handMix(body, C.flush, red * (0.5 + rnd()));
      const e = _hdAdd(o, _hdMul(d, len * 0.12)), t = _hdAdd(e, _hdMul(d, len));
      grain(B.pig, e, d, len, len * F.fat, fine ? 4 : 3, 0.42, lit(c, 0.35, tint), lit(handMix(c, C.flush, 0.3 * ripe), 0.3, tint));
      const s = ripe ? handMix(C.stigma, C.flush, 0.4 + 0.6 * ripe) : C.stigma, w = handRing(d, rnd() * 6.283, 0.6).t;
      ribbon(B.pig, [_hdSub(t, _hdMul(d, len * 0.08)), _hdAdd(t, _hdMul(w, F.stigma * k * (ripe ? 0.6 : 1)))], 0.0004 * k, lit(s, 0.4, tint), lit(s, 0.4, tint), rnd);
    }
  }

  // One flower's stalk from `o` along `d`, and what it carries.
  function hung(B, o, d, what, male, H, fine, rnd) {
    const C = colours(), P = T.head, nod = what === 'bud' || (male && what !== 'bare'), l = sz(P.crook, H) * (0.65 + 0.7 * rnd()) * (what === 'bud' ? 0.7 : 1);
    const pts = handPath(o, d, nod ? _hdUnit(_hdLerp(DOWN, d, 0.12)) : _hdUnit(_hdLerp(d, UP, 0.45)), l, fine && nod ? 4 : 2, 0.75);
    const c = lit(what === 'dry' ? C.dry : C.stem1, 0.25, 1);
    if (fine) handTube(B.pig, pts, 0.00017, 3, c); else ribbon(B.pig, pts, 0.0004, c, c, rnd);
    const e = handAlong(pts, 1), ax = nod ? _hdUnit(_hdLerp(e.dir, DOWN, 0.5)) : e.dir;
    if (what === 'bud') grain(B.pig, e.at, ax, sz(T.male.cap, H) * 0.95, sz(T.male.cap, H) * 0.36, fine ? 5 : 4, 0.5, lit(C.bud, 0.4, 0.9 + 0.2 * rnd()), lit(C.rim, 0.4, 0.95));
    else if (what === 'open' || what === 'old') { if (male) tassel(B, e.at, ax, H, what === 'old', fine, rnd); else burst(B, e.at, ax, H, what === 'old' ? 0.45 : 0, fine, rnd); }
    else if (!male && what === 'seed') burst(B, e.at, ax, H, 1, fine, rnd);
    else if (!male && what === 'dry' && rnd() < 0.3) burst(B, e.at, ax, H, 1, false, rnd, 3);
  }

  // The head: side arms up the top of a stem, the lowest the longest, flowers along each.
  function head(B, pts, S, male, H, L, shade, fine, rnd) {
    const P = T.head, C = colours(), n = B.n(P.arms[0], P.arms[1]), far = sz(P.arm, H) * (S.head === 'bud' ? 0.7 : 1);
    const spin = rnd() * 6.283, c = lit(S.dry ? C.dry : C.stem1, 0.2, 1);
    const k = far / P.arm[0], r = T.thick[1] * 0.6 * Math.min(1, k + 0.2);
    for (let i = 0; i <= n; i++) {
      const x = i / n, q = handAlong(pts, P.from + (1 - P.from) * x), len = far * (1 - (1 - P.narrow) * x) * (0.8 + 0.4 * rnd()) * (i === n ? 0.5 : 1);
      const f = handRing(q.dir, spin + i * 2.39996, i === n ? 0.1 : P.rise * (1 - 0.25 * x)), arm = handPath(q.at, f.t, _hdUnit(_hdLerp(f.t, UP, 0.3)), len, B.n(3, 1), 1);
      if (!B.whole()) {
        ribbon(B.pig, arm, r * 3, c, c, rnd);
        if (S.head !== 'dry' && !(male && S.head === 'seed')) for (const g of [1, 0.55]) {
          grain(B.pig, handAlong(arm, g).at, DOWN, 0.012 * k, 0.006 * k, 3, 0.6, lit(C.cap, 0.3, 1), lit(C.rod, 0.3, 1));
        }
        continue;
      }
      handTube(B.pig, arm, (y) => r * (1 - 0.4 * y), 3, c);
      if (i < P.bracts && S.leaves > 0.5) frond(B, q.at, f.t, Math.atan2(f.t[2], f.t[0]), 0.2, L * 0.4, L * 0.62, 1, shade, rnd);
      const m = Math.max(1, Math.round(P.sites * len / far)), some = male ? 1 : P.few;
      for (let j = 0; j < m; j++) {
        const s = handAlong(arm, 1 - 0.78 * j / P.sites), az = j * 2.6 + rnd() * 1.5;
        let o = s.at, dir = s.dir;
        if (P.fork && j) {
          const g = handRing(s.dir, az, 0.8);
          o = _hdAdd(s.at, _hdMul(g.t, P.fork * k * (0.7 + 0.6 * rnd()))); dir = g.t;
          ribbon(B.pig, [s.at, o], r * 1.3, c, c, rnd);
        }
        const b = Math.max(1, Math.floor(P.bunch + rnd()));
        for (let y = 0; y < b; y++) {
          if (rnd() > some) continue;
          let what = S.head;
          if (what === 'open' && rnd() < S.buds * (0.4 + 1.2 * x)) what = 'bud';
          if (what === 'seed' && male) { if (rnd() < 0.5) continue; what = 'bare'; }
          const d = handRing(dir, az + y * 2.39996, b > 1 ? 0.45 + 0.75 * rnd() : 0.8).t;
          hung(B, o, _hdUnit(_hdLerp(d, UP, 0.2)), what, male, H, fine, rnd);
        }
      }
    }
  }

  // By stage: the share of the leaves, how tall the stems stand, what the heads
  // carry, and the share of the flowers still in bud (more toward the top).
  const STAGES = {
    leaf:   { leaves: 1, tall: 0.62 },
    budded: { leaves: 1, tall: 0.88, head: 'bud' },
    flower: { leaves: 1, tall: 1, head: 'open', buds: 0.35 },
    full:   { leaves: 1, tall: 1, head: 'open', buds: 0.12 },
    late:   { leaves: 1, tall: 1, head: 'old' },
    seed:   { leaves: 1, tall: 1, head: 'seed' },
    dry:    { leaves: 0.45, tall: 1, head: 'dry', dry: 1 },
  };

  function build(B, o) {
    const rnd = o.rnd, H = o.H, W = o.W, S = STAGES[o.stage] || STAGES.leaf, C = colours(), male = !o.v, L = sz(T.leaf.L, H) * (S.dry ? 0.7 : 1), G = T.ground, Q = T.up;
    const ng = S.dry ? 0 : B.n(G.n[0], G.n[1]);
    for (let i = 0; i < ng; i++) {
      const az = i * 2.39996 + 0.8 * rnd(), out = W * T.foot * Math.sqrt((i + 0.3) / ng) * 0.8, len = sz(G.stalk, H) * (0.45 + 0.6 * rnd());
      frond(B, [Math.cos(az) * out, 0, Math.sin(az) * out], handDir(az, 1.4), az + 0.9 * (rnd() - 0.5), -0.25 + 0.6 * rnd(), len,
            L * (0.92 + 0.2 * rnd()), G.sits, 0.8 + 0.3 * rnd(), rnd, 2.4);
    }
    // The first stem stands in the middle and is the tallest.
    const ns = Math.max(1, Math.round(B.n(T.stems[0], T.stems[1]) * (S.dry ? 0.7 : 1)));
    for (let i = 0; i < ns; i++) {
      const az = i * 2.39996 + 0.7 + rnd() * 0.5, out = Math.sqrt(i / ns), d0 = handDir(az, 1.571 - 0.02 - T.lean * out), shade = 0.82 + 0.24 * rnd();
      const tall = H * (1 - T.short * (i / Math.max(1, ns - 1))) * (0.96 + 0.04 * rnd()) * S.tall;
      const pts = handPath([Math.cos(az) * W * T.foot * out, 0, Math.sin(az) * W * T.foot * out], d0, _hdUnit(_hdLerp(d0, UP, 0.6)), tall, B.n(9, 3), 1);
      handTube(B.pig, pts, (k) => T.thick[0] + (T.thick[1] - T.thick[0]) * k, B.n(5, 3), (k) => lit(S.dry ? C.dry : handMix(C.stem0, C.stem1, 2.2 * k * k), 0.12, 1));
      Q.at.forEach((k0, j) => {
        if (rnd() > S.leaves + 0.01) return;
        const q = handAlong(pts, (k0 + 0.03 * (rnd() - 0.5)) * (S.head ? 1 : 1.5)), a2 = az + j * 2.39996 + 0.6 * (rnd() - 0.5);
        const el = S.dry ? -1.1 : Q.slope[0] + Q.slope[1] * rnd();
        frond(B, q.at, _hdUnit(_hdLerp(q.dir, handDir(a2, 0), 0.6)), a2, el, Math.max(0.006, Q.stalk[j] * H / (T.leaf.L[0] / T.leaf.L[1])), L * Q.size[j],
              S.dry ? Math.min(3, Q.sits[j]) : Q.sits[j], shade * (0.94 + 0.12 * rnd()), rnd);
      });
      if (S.head) head(B, pts, S, male, H, L, shade, i < T.head.near, rnd);
    }
  }

  function stage(p, month) {
    if (typeof diedBack === 'function' && diedBack(p, month)) return 'dry';
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    const ph = handPhase(month, p.bloom_start || 6, p.bloom_end || 7);
    if (ph < -1.5) return 'leaf';
    if (ph < 0) return 'budded';
    if (ph < 0.34) return 'flower';
    if (ph < 0.84) return 'full';
    if (ph <= 1) return 'late';
    return 'seed';
  }

  for (const key in KINDS) {
    HAND_MODELS[key] = {
      key: key, variants: 2, leaf: KINDS[key].green, stage: stage,
      build: (B, o) => { T = KINDS[key]; build(B, o); },
      // Coming up in spring it is the summer's plant, shorter.
      rises: { leaf: true, budded: true }, leafAt: { dry: '#857c66' },
      card: { texel: 0.0025, each: true },       // from a distance too, a female is a female (15ia-handcards.js)
    };
  }
  if (typeof module !== 'undefined') module.exports = { stage: stage, STAGES: STAGES };
})();

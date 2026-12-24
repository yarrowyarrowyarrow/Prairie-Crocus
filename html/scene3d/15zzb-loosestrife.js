// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The loosestrifes, made by hand: the Fringed Loosestrife (V4.84, F369) ───
//
// *Lysimachia ciliata* (not reviewed): leaves in pairs up a stem, each pair a
// quarter turn on from the last, and from their feet yellow flowers on thin
// stalks that nod. Built on 15j-byhand.js's pen. What each photograph
// (iNaturalist, by id) gave, with a flower taken as 24 mm across:
//
//   83474552   the top of a stem from the side: nodes 30 to 48 mm apart, five
//              flowers open and three buds on the top three; a flower's stalk 30 to
//              45 mm, up and out from the leaf's foot and bent over at its end, so
//              that the flower looks out and down. **The flower**: five petals
//              11.5 mm long and 9.5 wide, widest at two thirds, the outer edge ragged
//              with one thin point in its middle; a rough red-brown ring 3 mm out from
//              the middle; five curled tan anthers and a green pistil; five green
//              points showing between the petals.
//   281055829  one flower from the front, more golden; the leaves' short stalks
//              fringed with white hairs.
//   9698229    a stem top to bottom: **the leaf** 2.2 times as long as wide, its foot
//              round, widest at a third, its end drawn out and hanging, six veins a
//              side; from the upper six nodes short shoots with a pair of small leaves
//              and two to four flowers; some forty green stars to three open flowers.
//   46997961   a stem in grass, four flowers open at once under their leaves.
//   424220900, 233399675  **the capsule**: a ball 5 mm across in a star of five
//              points on the same thin stalk; in autumn tan, the points red-tipped,
//              the leaves bronze and purple over their green.
//   68732692, 71285257  **spring**: shoots of eight to ten broad leaves close
//              together, the lowest a dark grey green and flat, the next purple-brown,
//              the top ones coppery and upright.
//
// **Through the year**, from its own months: the bronze shoots come up two months
// before the first flower and are green, leafy stems a month later; flowering
// climbs a stem, stars of green capsules below the open flowers and buds above
// them; the capsules tan by autumn, over bronze leaves; bare tan stems with their
// stars in winter.
//
// Estimates, stated (P9): the stems (twelve, the catalogue's), the pairs on each
// (eleven, by 9698229's seven in the top third of a metre), how far apart the
// stems stand, which no photograph shows, and all of the winter.
// Its triangles: a third to the leaves, a third and more to the flowers (some
// seventy open at once in the second month, six to a stem where the photographs
// show four and five; two hundred and sixty to each), the rest to buds, capsules
// and stalks.

(function () {
  // Lengths in metres on a plant 1 m tall. `stems` (whole, the other variant,
  // light); how far out the outermost stands (of the width) and leans; how short
  // the shortest is; `nodes` (whole, light) and how many of the top ones flower.
  // `leaf`: the longest, its width and stalk as shares of it, its outline
  // (handOutline), and how long the leaves are up a stem, [how far up, share].
  // `petal`: how long and wide; `ring` the red-brown one's radius; `stalk` a
  // flower's, least and most.
  const KINDS = {
    'lysimachia ciliata': {
      green: '#64883f', tall: 1.0,
      stems: [12, 11, 6], out: 0.3, lean: 0.13, short: 0.3, thick: [0.0021, 0.0012], nodes: [11, 5], bloom: 6,
      leaf: { most: 0.1, wide: 0.45, stalk: 0.12, peak: 0.32, foot: 0.4, tip: 1.25, up: [[0, 0.55], [0.25, 0.95], [0.5, 1], [0.7, 0.78], [0.85, 0.54], [0.95, 0.38], [1, 0.26]] },
      petal: [0.012, 0.0101], ring: 0.0031, sepal: 0.0072, stalk: [0.026, 0.044], bud: [0.0088, 0.002], ball: 0.0022,
      col: { petal: '#f8da0c', deep: '#e8bd0a', ring: '#8a3a1a', anther: ['#e2c069', '#a8802f'], pistil: '#6f8a34', sepal: '#86a552', bud: ['#7d9c44', '#c3c04a'],
             stem: ['#6e5236', '#6a7a3e'], hair: '#eef0e2', green: '#8fa94e', ripe: ['#c39a4e', '#9a4a30'], dry: '#957a55', shoot: '#7a4230' },
    },
  };
  let T = KINDS['lysimachia ciliata'];
  function colours() {
    if (!T.C) { T.C = {}; for (const k in T.col) T.C[k] = Array.isArray(T.col[k]) ? T.col[k].map(handRgb) : handRgb(T.col[k]); }
    return T.C;
  }
  // The value at `x` of a line through points [x, y].
  function along(line, x) {
    let i = 1;
    while (i < line.length - 1 && x > line[i][0]) i++;
    const [a, p] = line[i - 1], [b, q] = line[i];
    return p + (q - p) * Math.max(0, Math.min(1, (x - a) / (b - a)));
  }

  // ── a leaf ────────────────────────────────────────────────────────────────
  // From the joint `at` out along `t`, its face to `n`: a short stalk fringed with
  // white hairs, and a blade that arches over and hangs at its end. `tint` its
  // colour over the leaf's own; `o`: {droop, broad (wider in spring), hairs}.
  function leaf(B, at, t, n, len, tint, o, rnd) {
    const L = T.leaf, whole = B.whole(), C = colours(), long = len * (o.stalk || L.stalk), v = 0.88 + 0.24 * rnd();
    const stem = o.red || [tint[0] * 1.05 * v, tint[1] * 0.98 * v, tint[2] * 0.7 * v];
    const q = handSheet(B.leaf, at, t, n, { len: long, wid: Math.max(0.0013, len * 0.026), rows: 1, cols: 1, profile: () => 1, uv: 'par', col: () => stem });
    if (whole && o.hairs) {
      const s = _hdUnit(_hdCross(n, t));
      for (let j = 0; j < o.hairs; j++) {
        const k = (j + rnd()) / o.hairs, side = j % 2 ? 1 : -1;
        handSliver(B.pig, _hdAdd(_hdLerp(at, q.at, k), _hdMul(s, side * 0.0006)), _hdUnit(_hdAdd(_hdMul(s, side), _hdMul(t, 0.6 * rnd()))), t, 0.0011 + 0.001 * rnd(), 0.00022, 0, handLit(handMix(C.stem[1], C.hair, 0.45), 0.4), handLit(C.hair, 0.6));
      }
    }
    const uv = B.leaf.uv, b = uv.length;
    handSheet(B.leaf, q.at, q.dir, q.up, {
      len: len, wid: len * L.wide * (o.broad || 1), rows: B.n(o.small ? 5 : 8, 2), cols: B.n(o.small ? 2 : 4, 1), profile: handOutline(L.peak, L.foot, L.tip, 0.75),
      bend: [0.12, -(o.droop == null ? 0.55 + 0.35 * rnd() : o.droop)], cup: o.fold == null ? 0.2 + 0.2 * rnd() : o.fold, twist: ((k) => (x) => k * x)((rnd() - 0.5) * 0.5), wave: { amp: 0.03, k: 2, ph: 6 * rnd() },
      col: (x, u) => { const k = v * (0.9 + 0.14 * x) * (1 - 0.06 * Math.abs(u)); return [tint[0] * k * (o.rim && Math.abs(u) > 0.9 ? 1.35 : 1), tint[1] * k, tint[2] * k * 0.92]; } });
    // The viewer's leaf relief paints side veins as pale stripes, least far out from
    // the rib; 9698229's are thin and sunk. So the blade is said to be far out from
    // half way to its edge, each vein where it was, and the rib comes out a thin line.
    for (let i = b; i < uv.length; i += 2) {
      const u = Math.abs(uv[i]), far = u < 0.01 ? 0 : 1.08 + 0.34 * u;
      uv[i + 1] += 0.38 * (far - u); uv[i] = far * Math.sign(uv[i]);
    }
  }

  // ── a flower ──────────────────────────────────────────────────────────────
  // A petal from the flower's middle `o` out along `d`, its face to `n`: three
  // rows, and an edge of nine points, ragged, the middle one drawn out.
  const EDGE = [-1, -0.7, -0.4, -0.12, 0, 0.12, 0.4, 0.7, 1];
  function petal(B, o, d, n, size, rnd) {
    const P = B.pig, C = colours(), s = _hdUnit(_hdCross(n, d)), at = P.pos.length / 3, L = T.petal[0] * size, W = T.petal[1] * size * 0.5;
    const cup = 0.05 + 0.2 * rnd(), fall = 0.22 * (rnd() - 0.3), tilt = 0.3 * (rnd() - 0.5), v = 0.95 + 0.08 * rnd(), ph = 6.28 * rnd();
    const put = (x, w, half, c) => _hdVert(P, _hdAdd(o, _hdAdd(_hdMul(d, x * L), _hdAdd(_hdMul(s, w * half * W),
      _hdMul(n, L * (cup * w * w * x + tilt * w * half * 0.4 - fall * x * x + 0.03 * Math.sin(ph + 4 * w) * x))))), handLit(_hdMul(c, v), 0.8), 9, 0);
    for (const [x, half, k] of [[0.1, 0.2, 1], [0.42, 0.7, 0.3], [0.74, 1.02, 0]]) for (let j = -2; j <= 2; j++) {
      const w = j / 2;
      put(x * (1 - 0.1 * w * w), w, half, k === 1 ? handMix(C.deep, C.ring, 0.6) : handMix(C.petal, C.deep, k * (1 - 0.6 * Math.abs(w)) + 0.1));
    }
    EDGE.forEach((w, i) => put(i === 4 ? 1.1 + 0.05 * rnd() : 0.68 + 0.3 * Math.sqrt(1 - 0.92 * w * w) + (i % 2 ? 0.02 : -0.03) + 0.05 * (rnd() - 0.5), w, 0.97, handMix(C.petal, C.deep, 0.12)));
    for (let i = 0; i < 2; i++) for (let j = 0; j < 4; j++) { const a = at + i * 5 + j; P.idx.push(a, a + 1, a + 5, a + 1, a + 6, a + 5); }
    for (let j = 0; j < 4; j++) { const a = at + 10 + j, e = at + 15 + 2 * j; P.idx.push(a, e + 1, e, a, a + 1, e + 1, a + 1, e + 2, e + 1); }
  }
  // A green point: a sepal, folded along its middle.
  function point(P, o, d, n, len, wid, c0, c1) {
    const s = _hdUnit(_hdCross(n, d)), at = P.pos.length / 3, on = (x, w, h) => _hdAdd(o, _hdAdd(_hdMul(d, x * len), _hdAdd(_hdMul(s, w * wid), _hdMul(n, h * wid))));
    _hdVert(P, o, c0, 9, 0); _hdVert(P, on(0.36, -0.5, 0.2), c0, 9, 0); _hdVert(P, on(0.4, 0, -0.1), c0, 9, 0); _hdVert(P, on(0.36, 0.5, 0.2), c0, 9, 0); _hdVert(P, on(1, 0, 0.1), c1, 9, 0);
    P.idx.push(at, at + 2, at + 1, at, at + 3, at + 2, at + 1, at + 2, at + 4, at + 2, at + 3, at + 4);
  }
  // What a stalk's end `o` carries, facing `ax`: `as` 'open', 'bud' (`k`: how near
  // to opening), 'green' (a capsule in its star), 'ripe' or 'dry'.
  function head(B, o, ax, as, k, rnd) {
    const C = colours(), P = B.pig, size = 0.92 + 0.16 * rnd(), spin = rnd() * 6.283, v = 0.9 + 0.2 * rnd();
    if (as === 'bud') {
      const l = T.bud[0] * (0.55 + 0.45 * k), r = T.bud[1] * (0.6 + 0.4 * k);
      handLathe(P, _hdSub(o, _hdMul(ax, 0.0004)), ax, [[0, r * 0.45], [l * 0.3, r], [l * 0.62, r * 0.78], [l, 0]], 7, (x, a) => handLit(_hdMul(handMix(C.bud[0], C.bud[1], x * x * k), v * (1 + 0.1 * Math.cos(5 * a + spin))), 0.35));
      return;
    }
    if (as === 'open') {
      for (let p = 0; p < 5; p++) {
        const a = spin + p * 1.25664 + 0.16 * (rnd() - 0.5), f = handRing(ax, a, 1.18 + 0.2 * rnd()), g = handRing(ax, a + 0.628, 1.2);
        petal(B, _hdAdd(o, _hdMul(ax, 0.0012)), f.t, f.n, size, rnd);
        point(P, o, g.t, g.n, T.sepal * size, 0.0021 * size, handLit(_hdMul(C.sepal, v), 0.35), handLit(_hdMul(C.sepal, 1.1), 0.4));
      }
      const mid = _hdAdd(o, _hdMul(ax, 0.0016 * size)), r = T.ring * size;
      handStar(P, mid, ax, spin, 7, [r, 0.0009], [r * 0.72, 0.0004], handLit(_hdMul(C.ring, 0.75), 0.2), handLit(_hdMul(C.ring, 1.05), 0.3), 0.25);
      // Its stamens, curled all ways round the pistil, over it.
      for (let j = 0; j < 5; j++) {
        const f = handRing(ax, spin + 0.6 + j * 1.25664 + 0.5 * rnd(), 0.35 + 0.35 * rnd()), e = handRing(ax, spin + j * 1.25664 + 2 * rnd(), 1.0 + 0.7 * rnd());
        handTube(P, handPath(_hdAdd(mid, _hdMul(f.r, r * 0.35)), f.t, e.t, (0.0046 + 0.0014 * rnd()) * size, 2, 1.2), (x) => 0.00022 + 0.00036 * Math.min(1, 3 * x) * (1 - 0.4 * x), 3, (x) => handLit(handMix(C.pistil, C.anther[x > 0.9 ? 1 : 0], Math.min(1, 0.4 + 2 * x)), 0.3));
      }
      handTube(P, [mid, _hdAdd(mid, _hdMul(ax, 0.0055 * size))], (x) => 0.0007 * (1 - 0.75 * x), 3, handLit(C.pistil, 0.3));
      return;
    }
    // A capsule in its star of five points: spread while it is green, drawn up round it when ripe.
    const green = as === 'green', c0 = green ? C.green : as === 'dry' ? C.dry : C.ripe[0], c1 = green ? C.sepal : as === 'dry' ? _hdMul(C.dry, 0.75) : C.ripe[1], r = T.ball * size * (green ? 0.8 : 1);
    for (let p = 0; p < 5; p++) {
      const f = handRing(ax, spin + p * 1.25664, (green ? 1.15 : 0.92) + 0.25 * (rnd() - 0.5));
      point(P, o, f.t, f.n, T.sepal * size * (0.82 + 0.2 * rnd()), 0.0021 * size, handLit(_hdMul(green ? C.sepal : c0, v), 0.35), handLit(_hdMul(c1, v), 0.35));
    }
    handLathe(P, _hdAdd(o, _hdMul(ax, 0.0002)), ax, handEgg(r * 1.9, r, 3, 0.9, 0.9), 7, (x) => handLit(_hdMul(green ? handMix(C.green, C.bud[1], 0.4) : handMix(c0, c1, 0.25 * x), v * (0.9 + 0.2 * x)), 0.3));
    handSliver(P, _hdAdd(o, _hdMul(ax, r * 1.9)), ax, _hdPerp(ax), 0.003, 0.0004, 0, handLit(c1, 0.2), handLit(c1, 0.2));
  }
  // A thin stalk from `at`, out along `d0`, and what it carries: a flower nods, a
  // capsule stands up and out.
  function hung(B, at, d0, out, as, k, rnd) {
    const C = colours(), nod = as === 'open' ? 0.35 + 0.5 * rnd() : as === 'bud' ? 0.2 + 0.4 * rnd() : -0.55 - 0.5 * rnd(), len = (T.stalk[0] + (T.stalk[1] - T.stalk[0]) * rnd()) * (as === 'bud' ? 0.45 + 0.4 * k : 1);
    const pts = handPath(at, d0, _hdUnit(_hdAdd(out, [0, -nod, 0])), len, B.n(4, 2), as === 'open' ? 1.5 : 1), e = handAlong(pts, 1);
    const hue = as === 'ripe' ? handMix(C.ripe[0], C.stem[0], 0.5) : as === 'dry' ? C.dry : C.stem[1];
    handTube(B.pig, pts, 0.00042, 3, handLit(hue, 0.25));
    head(B, e.at, e.dir, as, k, rnd);
  }

  // ── a stem ────────────────────────────────────────────────────────────────
  // The joints of a stem: which way it runs at each and which way one leaf of the
  // pair looks. The other looks the opposite way, and the next pair is a quarter turn on.
  function joints(pts, ref, ks, rnd) {
    const n = pts.length, turned = [];
    let u = ref;
    for (let i = 0; i < n; i++) {
      const t = _hdUnit(_hdSub(pts[Math.min(n - 1, i + 1)], pts[Math.max(0, i - 1)]));
      u = _hdUnit(_hdSub(u, _hdMul(t, _hdDot(u, t))));
      turned.push([t, u]);
    }
    return ks.map((k, j) => {
      const q = handAlong(pts, k), [t, s] = turned[Math.round(k * (n - 1))];
      return { at: q.at, ax: t, side: _hdTurn(j % 2 ? _hdCross(t, s) : s, t, (rnd() - 0.5) * 0.3), k: k };
    });
  }
  // Out from a joint, `lean` radians off the stem toward `r`: [the way, its upper face].
  function off(ax, r, lean) {
    return [_hdAdd(_hdMul(ax, Math.cos(lean)), _hdMul(r, Math.sin(lean))), _hdSub(_hdMul(ax, Math.sin(lean)), _hdMul(r, Math.cos(lean)))];
  }
  const GREENS = [[1, 1, 1], [0.94, 0.97, 0.98], [1.06, 1.05, 0.9]];
  // In autumn: still green, bronze, purple-brown, yellow.
  const BRONZE = [[0.72, 1.05, 0.9], [0.8, 1.0, 0.8], [1.0, 0.82, 0.8], [0.72, 0.46, 0.9], [1.3, 1.2, 0.6]];

  // One stem. S: {at, d0, d1, len, fat, spin, wave (the nodes, 0 the lowest that
  // flowers to 1 the top, under the first number in capsule, over the second in
  // bud; null: none flower), done ('green', 'ripe', 'dry'), bare, tints, z}.
  function shoot(B, S, rnd) {
    const C = colours(), whole = B.whole(), L = T.leaf, n = B.n(T.nodes[0], T.nodes[1]), pts = handPath(S.at, S.d0, S.d1, S.len, B.n(9, 3), 1);
    handTube(B.pig, pts, (k) => (T.thick[0] + (T.thick[1] - T.thick[0]) * k) * S.fat * (k > 0.86 ? 1 - 4.6 * (k - 0.86) : 1), B.n(6, 3), (k) => handLit(S.bare ? C.dry : handMix(C.stem[0], C.stem[1], Math.min(1, k * 2.2) * (S.done === 'ripe' ? 0.35 : 1)), 0.12));
    const ks = [], first = n - B.n(T.bloom, 2), tip = handAlong(pts, 1);
    if (whole && !S.bare) tuft(B, _hdSub(tip.at, _hdMul(tip.dir, 0.004)), tip.dir, S.spin + 1, S.z, S.fresh ? [0.95, 0.68, 0.7] : S.done === 'ripe' ? BRONZE[2] : [1.12, 1.12, 0.85], S.wave && S.done === 'green', rnd);
    for (let j = 0; j < n; j++) ks.push(0.08 + 0.89 * (1 - Math.pow(1 - j / (n - 1), 1.35)));
    const ref = handRing(_hdUnit(_hdSub(pts[1], pts[0])), S.spin, 1.571).r;
    joints(pts, ref, ks, rnd).forEach((q, j) => {
      const top = Math.max(0, (q.k - 0.7) / 0.3), len = L.most * S.z * along(L.up, q.k) * (0.9 + 0.2 * rnd()), u = (j - first) / Math.max(1, n - 1 - first);
      for (const s of [1, -1]) {
        const r = _hdMul(q.side, s), tint = S.fresh && q.k > 0.7 ? [0.95, 0.68, 0.7] : S.tints[Math.floor(rnd() * S.tints.length)];
        if (!S.bare) {
          const [t, f] = off(q.ax, r, 1.15 - 0.55 * top * top + 0.2 * (rnd() - 0.5));
          leaf(B, q.at, t, _hdUnit(_hdTurn(f, t, 0.5 * (rnd() - 0.5))), len, tint, { hairs: 10, droop: top > 0.6 ? 0.25 : null }, rnd);
        } else if (whole && q.k < 0.75 && rnd() < 0.2) {
          // In winter a leaf in five hangs on, withered.
          leaf(B, q.at, _hdUnit(_hdAdd(r, [0, -2.2, 0])), r, len * 0.7, [0.7, 0.62, 0.6], { droop: -0.8, fold: 1.1, broad: 0.7 }, rnd);
        }
        if (!S.wave || j < first) continue;
        if (!whole) {
          const e = _hdAdd(q.at, _hdMul(_hdUnit(_hdAdd(r, q.ax)), 0.03 * S.z)), as = u < S.wave[0] ? 0 : u > S.wave[1] ? 1 : 2;
          if (s > 0 || as === 2) handLathe(B.pig, e, r, [[0, 0.001], [0.003, as === 2 ? 0.01 : 0.004], [0.007, 0]], 4, () => handLit(as === 2 ? C.petal : S.done === 'green' ? C.sepal : C.ripe[0], 0.4));
          continue;
        }
        // Its flowers: straight from the leaf's foot, or from the end of a short shoot with a pair of small leaves.
        let at = q.at, ax = q.ax, m = 1 + (rnd() < 0.25 ? 1 : 0);
        if (u < 0.85 && rnd() < 0.3) {
          const [d] = off(q.ax, r, 0.75), p = handPath(at, d, _hdUnit(_hdLerp(d, [0, 1, 0], 0.4)), (0.025 + 0.04 * rnd()) * S.z, 3, 1), e = handAlong(p, 1);
          handTube(B.pig, p, 0.0007, 3, handLit(S.bare ? C.dry : C.stem[1], 0.15));
          at = e.at; ax = e.dir; m = 2 + (rnd() < 0.3 ? 1 : 0);
          if (!S.bare) for (const w of [1, -1]) {
            const [t, f] = off(ax, handRing(ax, rnd() + (w > 0 ? 0 : 3.14), 1.571).r, 1.1);
            leaf(B, at, t, f, L.most * S.z * (0.26 + 0.14 * rnd()), tint, { small: true }, rnd);
          }
        }
        for (let i = 0; i < m; i++) {
          const x = u + 0.28 * i + 0.3 * (rnd() - 0.5), as = x < S.wave[0] ? S.done : x > S.wave[1] ? 'bud' : 'open', a = (rnd() - 0.5) * 1.5 + (m > 1 ? (i - (m - 1) / 2) * 1.1 : 0);
          const way = _hdUnit(_hdTurn(r, q.ax, a)), out = _hdUnit([way[0], 0, way[2]]), [d] = off(ax, way, as === 'open' ? 0.7 + 0.3 * rnd() : 0.5 + 0.4 * rnd());
          hung(B, at, d, out, as, Math.max(0.1, Math.min(1, 1.2 - 1.3 * (x - S.wave[1]))), rnd);
        }
      }
    });
  }
  // The tip of a stem: two pairs of small leaves, upright, still half shut round
  // each other, and while it flowers a bud among them.
  function tuft(B, at, ax, spin, z, tint, bud, rnd) {
    for (let j = 0; j < 2; j++) for (const s of [0, 3.1416]) {
      const [t, f] = off(ax, handRing(ax, spin + s + j * 1.5708, 1.571).r, 0.72 - 0.4 * j + 0.2 * rnd());
      leaf(B, at, t, f, T.leaf.most * z * (0.26 - 0.07 * j + 0.06 * rnd()), tint, { droop: 0.05, fold: 0.6, stalk: 0.05, small: true }, rnd);
      if (bud && j && !s) head(B, _hdAdd(at, _hdMul(ax, 0.007 * z)), ax, 'bud', 0.35, rnd);
    }
  }
  // A shoot in spring from `at`: broad leaves in crossed pairs close together, the lowest flat, the top ones upright.
  const COPPER = [[0.28, 0.5, 1.0], [0.3, 0.42, 0.9], [0.32, 0.24, 0.62], [0.46, 0.36, 0.6], [0.8, 0.86, 0.75]];
  function sprout(B, at, lean, spin, z, rnd) {
    const C = colours(), up = _hdUnit(_hdAdd([0, 1, 0], _hdMul(lean, 0.2))), tall = 0.07 * z, pts = [at, _hdAdd(at, _hdMul(up, tall))], n = B.n(5, 3), red = [0.42, 0.17, 0.3];
    handTube(B.pig, pts, 0.0021, B.n(5, 3), handLit(C.shoot, 0.12));
    for (let j = 0; j < n; j++) {
      const k = n > 1 ? j / (n - 1) : 1, r = handRing(up, spin + j * 1.5708 + 0.3 * (rnd() - 0.5), 1.571).r, c = COPPER[Math.round(k * 4)];
      for (const s of [1, -1]) {
        const [t, f] = off(up, _hdMul(r, s), 1.3 - 1.05 * k + 0.2 * (rnd() - 0.5));
        leaf(B, _hdAdd(at, _hdMul(up, tall * (0.15 + 0.85 * k))), t, f, z * (0.046 + 0.016 * Math.sin(3.14 * k) + 0.008 * rnd()), c, { stalk: 0.55 - 0.35 * k, broad: 1.3, droop: 0.4 - 0.5 * k, fold: 0.25 + 0.6 * k, hairs: 12, red: red, rim: true }, rnd);
      }
    }
  }

  // ── the plant ─────────────────────────────────────────────────────────────
  const STAGES = { shoot: {}, leaf: { wave: null }, flower: { wave: [-0.3, 0.4] }, full: { wave: [0.4, 0.82] }, late: { wave: [0.74, 1.08] }, seed: { wave: [3, 4], done: 'ripe' }, dry: { wave: [3, 4], done: 'dry', bare: true } };
  function build(B, o) {
    const rnd = o.rnd, H = o.H, W = o.W, S = STAGES[o.stage] || STAGES.leaf, z = Math.min(1.1, H / T.tall), ns = B.n(T.stems[o.v ? 1 : 0], T.stems[2]);
    for (let i = 0; i < ns; i++) {
      if (S.bare && i % 4 === 3) continue;
      const az = i * 2.39996 + 0.6 * rnd(), out = Math.sqrt((i + 0.3) / ns), at = [Math.cos(az) * W * T.out * out, 0, Math.sin(az) * W * T.out * out];
      if (o.stage === 'shoot') { sprout(B, at, [Math.cos(az), 0, Math.sin(az)], az, z * (0.75 + 0.35 * rnd()), rnd); continue; }
      const d0 = handDir(az, 1.571 - T.lean * out - 0.04 * rnd()), tall = H * (1 - T.short * ((i * 0.618034 + 0.05) % 1)) * 0.97;
      shoot(B, { at: at, d0: d0, d1: _hdUnit(_hdLerp(d0, [Math.cos(az + 2) * 0.1, 1, Math.sin(az + 2) * 0.1], 0.6)), len: tall, fat: B.whole() ? 0.85 + 0.3 * rnd() : 1.5, spin: az + rnd() * 3, wave: S.wave, done: S.done || 'green', bare: S.bare,
                 tints: S.done === 'ripe' ? BRONZE : GREENS, fresh: o.stage === 'leaf', z: z }, rnd);
    }
  }

  function stage(p, month) {
    if (typeof diedBack === 'function' && diedBack(p, month)) return 'dry';
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    const start = p.bloom_start || 6, end = p.bloom_end || 8, ph = handPhase(month, start, end);
    // The shoots are bronze two months before its flowers, and leafy stems a month after.
    if (ph < 0) return (start - month + 12) % 12 > 1 ? 'shoot' : 'leaf';
    if (ph < 0.34) return 'flower';
    if (ph < 0.84) return 'full';
    if (ph <= 1) return 'late';
    return 'seed';
  }

  for (const key in KINDS) {
    HAND_MODELS[key] = {
      key: key, variants: 2, leaf: KINDS[key].green, under: ['#9db07e', 0.4], leafAt: { shoot: '#a0522d', seed: '#6e7f3c', dry: '#8a7350' }, stage: stage,
      build: (B, o) => { T = KINDS[key]; build(B, o); },
      rises: { leaf: true }, card: { texel: 0.0025 },
    };
  }
  if (typeof module !== 'undefined') module.exports = { stage: stage, STAGES: STAGES };
})();

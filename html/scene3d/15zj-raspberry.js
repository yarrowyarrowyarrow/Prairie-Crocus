// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13, P4 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The Wild Raspberry, made by hand, whole (V4.70, F369) ───────────────────
//
// *Rubus idaeus*. The owner, on the reference page, 21 December 2026: *"These
// appear smaller in the pictures than in the graphic."* Ticked as most wrong:
// habit, leaves, bark, cluster. Asked whether the flowers and fruit or the
// plant were too large, *"not sure"*: so the plant is the size the catalogue
// records (1.2 m by 0.9 m) and everything on it is the size it has in life.
//
// It is the one shrub made whole in the herbs' kit and not as parts on the
// body the app grows (docs/plans/woody-by-hand/design.md says why the others
// are not): a patch of a score of canes carries a few hundred large leaves,
// where a bush of its size carries ten thousand.
//
// From the photographs (iNaturalist photo ids; the first ten are the owner's
// picks, the rest candidates the reference page offers):
//
//   * **the patch** (298342059, 415639096, 44296934, 169310354): single canes
//     a hand's width apart, not a sheaf from one foot. A cane lives two years.
//     **This year's** comes up straight, unbranched, leafy from the ground,
//     and does not flower. **Last year's** is brown, arches over, and carries
//     short leafy shoots from its upper two thirds, each ending in a loose
//     bunch. So the two stand side by side in one patch and are unlike;
//   * **the leaf** (705280151, 306919869, 415934796, 416102306): on this
//     year's canes five leaflets, on the flowering shoots three; the end one
//     largest, on a stalk of its own, the side ones on none; egg-shaped, drawn
//     out to a point, toothed like a saw; seven or eight straight veins a side
//     sunk in the blade, which stands up between them. Bright yellow-green at
//     a cane's tip, deeper and bluer down it, one here and there yellowed.
//     **White-felted beneath** (358785151);
//   * **the cane** (81983727, 262059181, 116565006): green, turning pink and
//     purple where the sun is on it, thick with red bristles; in winter
//     chestnut-red with pale prickles. The one that has fruited is grey-brown;
//   * **the flower** (44299574, 405494830): a centimetre and a half across,
//     nodding. Five green-white sepals drawn out to long points, a flush of
//     pink at the foot; five narrow white petals between them, shorter; a
//     brush of flat white stamens with tan ends round a green-cream middle;
//   * **the fruit** (358785151, 415639096, 416102306, 415938134): a thimble of
//     some forty small round beads, downy and dull, the dried sepals turned
//     back over it. Green-white, orange, pink and red in one bunch at once,
//     and where one has dropped, the white cone it sat on;
//   * **winter** (452926344, 340751779): the old bunches dried nearly black,
//     and a withered leaf or two still hanging.
//
// **Through the year**, from its recorded months (flowering June and July, in
// fruit July and August): in May last year's canes break into short shoots and
// this year's stand a hand or two high; they are waist-high in flower and as
// tall as they will be by the time the fruit is ripe. A cane is the same cane
// in every month.
//
// Estimates, stated (P9): how the recorded eighteen stems divide (half of each
// year); leaves to a cane (one to seven centimetres of it) and to a shoot
// (three or four); shoots to a cane (seven, counted from 415639096 and
// 44296934); flowers and fruit to a bunch (four or five) and how many are open
// or ripe at once; and every colour, read off the photographs by eye and by
// the owner's clicks (fruit #af1828, leaf #768c62, cane #bf608a).

(function () {
  const T = {
    // The patch: canes, in each of its two forms, and how far out their feet
    // stand, as a share of the plant's width.
    canes: [18, 17], reach: 0.3,
    // A cane's radius at its foot (m), and what is left of it at its end.
    cane: 0.0042, end: 0.36,
    // This year's: how tall (of the plant's height: at least, and how much
    // more), the same of the one in four that came up late, and a leaf to
    // every so many metres.
    young: [0.72, 0.26], late: [0.2, 0.3], gap: 0.062,
    // Last year's: how long (so), how many shoots, from how far up it.
    old: [0.86, 0.2], shoots: 8, from: 0.2, shoot: [0.06, 0.12],
    // The end leaflet's length on a full leaf (m), and the side ones' share.
    // Leaves under so many metres up are among the rest and are built plainer.
    long: 0.1, beside: 0.78, under: 0.3,
    leaflet: { veins: 7, wide: 0.62, peak: 0.32, foot: 0.34, tip: 1.4, bite: 0.08, slant: 0.42, pleat: 0.08,
               hang: [0.18, 0.34], asym: 0.14, edge: [1.04, 1, 0.92] },
    // A bunch: how many it carries, and how long their stalks are (m).
    bunch: 3, stalk: [0.013, 0.016],
    petal: 0.0062, sepal: 0.0082, fruit: 0.0056, beads: 36,
  };
  // A small leaflet has fewer veins, and costs less.
  const SMALL = Object.assign({}, T.leaflet, { veins: 5 }), LEAST = Object.assign({}, T.leaflet, { veins: 4, bite: 0.11 });
  let C = null;
  function tones() {
    if (C) return C;
    const t = { pink: '#b3587d', green: '#9caf62', brown: '#8a624c', grey: '#9d8b79', chestnut: '#7c4337', ash: '#a39282',
                bristle: '#b8566a', pale: '#c6a888', shoot: '#9aa35e', stalk: '#aa8f62', blush: '#b8776c',
                petal: '#f6faf3', sepal: '#dfe8c6', back: '#b4c78a', flush: '#e2ab92', thread: '#f0f2e0', anther: '#b99f72', heart: '#cbd69a',
                unripe: '#c9d1a2', amber: '#e7a45e', rose: '#dd6f62', red: '#cb2a3e', deep: '#9f1428', cone: '#eee7cf',
                hull: '#aca56c', dry: '#8d7752', dark: '#3f2f28', dead: '#8a6f4b' };
    C = {};
    for (const k in t) C[k] = handRgb(t[k]);
    return C;
  }

  // What the year does. `grow`: how tall this year's canes are, of all they
  // will be. `leaf`: a leaf's size. `shoot`: how long last year's shoots are.
  // `what`: what the j-th stalk of the i-th bunch carries. `spent`: last
  // year's canes are dying, and have lost so much of their leaves.
  const STAGES = {
    spring: { grow: 0.3, leaf: 0.62, shoot: 0.45, spent: 0, what: () => '' },
    flower: { grow: 0.6, leaf: 0.95, shoot: 0.9, spent: 0,
              what: (i, j) => ['open', 'bud', 'open', 'bud', 'spent', 'bud', 'open', 'spent'][(i * 3 + j) % 8] },
    late:   { grow: 0.84, leaf: 1, shoot: 1, spent: 0,
              what: (i, j) => ['green', 'red', 'open', 'amber', 'green', 'rose', 'spent', 'green', 'red'][(i * 4 + j) % 9] },
    fruit:  { grow: 1, leaf: 1, shoot: 1, spent: 0.12,
              what: (i, j) => ['red', 'amber', 'red', 'green', 'gone', 'rose', 'red', 'green'][(i * 3 + j) % 8] },
    leaf:   { grow: 1, leaf: 1, shoot: 1, spent: 0.45, what: (i, j) => (j < 3 ? 'gone' : '') },
    rest:   { grow: 1, leaf: 0, shoot: 1, spent: 1, what: (i, j) => (j < 3 ? 'dry' : '') },
  };

  // ── the leaf ────────────────────────────────────────────────────────────────
  // From `at` on its cane or shoot, its stalk setting off along `dir`: `n`
  // leaflets (3 or 5) on one axis, the blade leaning outward and hanging toward
  // its end. `tint`: [r, g, b] over the plant's green.
  function leaf(B, at, dir, size, n, tint, q) {
    const L = T.long * size, az = Math.atan2(dir[2], dir[0]), el = Math.asin(Math.max(-1, Math.min(1, dir[1])));
    // The blade leans out and hangs, as every photograph shows it, and so is seen
    // from the side (one lying level is a line from there).
    const lift = Math.max(at[1] < 0.16 ? 0.12 : at[1] < 0.26 ? -0.3 : -1, Math.min(0.7, 0.6 * el - 0.8 + 0.6 * (q() - 0.5)));
    const stalk = handPath(at, dir, handDir(az, lift + 0.2), L * (0.34 + 0.26 * q()), B.n(2, 1), 1), foot = stalk[stalk.length - 1];
    const ax = handDir(az + 0.3 * (q() - 0.5), lift), up = _hdTurn(handDir(az, lift + 1.571), ax, 0.7 * (q() - 0.5));
    const first = _hdAdd(foot, _hdMul(ax, n > 3 ? L * 0.34 : 0)), last = _hdAdd(first, _hdMul(ax, L * (0.2 + 0.1 * q())));
    if (B.whole()) {
      handTube(B.pig, stalk.concat(n > 3 ? [first, last] : [last]), (k) => 0.0009 * size * (1.25 - 0.5 * k), 3,
               (k) => handLit(handMix(tones().blush, tones().stalk, k), 0.12));
    }
    const one = (from, d, len, side) => handPleat(B, from, d, up, at[1] < T.under ? LEAST : len > 0.086 ? T.leaflet : len > 0.05 ? SMALL : LEAST, {
      len: len, side: side, shade: tint.map((c) => c * (0.94 + 0.12 * q())), rnd: q, fine: 2, light: 2 });
    for (const side of [-1, 1]) {
      if (n > 3) one(foot, _hdTurn(ax, up, side * (1.2 + 0.15 * q())), L * T.beside * 0.86 * (0.92 + 0.16 * q()), side);
      one(first, _hdTurn(ax, up, side * (n > 3 ? 0.86 : 1.05) + 0.12 * (q() - 0.5)), L * T.beside * (0.92 + 0.16 * q()), side);
    }
    one(last, ax, L * (0.95 + 0.1 * q()), 0);
  }
  // The green of a leaf `k` of the way up its cane: bright and yellow at the
  // tip, deeper and bluer below; now and then one at the foot turned yellow.
  function green(k, q) {
    const s = 0.8 + 0.2 * q(), y = Math.max(0, (k - 0.62) / 0.38);
    if (k < 0.3 && q() < 0.09) return [1.5, 1.12, 0.5];
    return [s * (0.86 + 0.5 * y), s * (0.92 + 0.26 * y), s * (1.02 - 0.2 * y)];
  }
  // A withered leaf still hanging from its stalk in winter.
  function husk(B, at, az, q) {
    const c = handLit(tones().dead, 0.35), pts = handPath(at, handDir(az, 0.2), [0, -1, 0], 0.035 + 0.02 * q(), 3, 0.7), e = handAlong(pts, 1);
    handTube(B.pig, pts, 0.0006, 3, c);
    for (let k = -1; k <= 1; k++) {
      const f = handRing(e.dir, az + k * 1.4 + q(), 0.35);
      handSheet(B.pig, e.at, f.t, f.n, { len: 0.045 * (0.8 + 0.4 * q()), wid: 0.02, rows: B.n(3, 1), cols: B.n(2, 1), cup: 1.5,
                                         bend: [0.1, -0.7], twist: (x) => k * x, profile: handOutline(0.4, 0.3, 1, 0.9), col: () => c });
    }
  }

  // ── the flower ──────────────────────────────────────────────────────────────
  // Its star of sepals at `o`, facing `ax`: `lean` how far they are laid back.
  function star(B, o, ax, len, lean, face, back, tip, q) {
    const spin = q() * 6.283, open = lean < 1.6;
    for (let k = 0; k < (B.whole() ? 5 : 0); k++) {
      const f = handRing(ax, spin + k * 1.2566, lean + 0.25 * (q() - 0.5));
      handSheet(B.pig, o, f.t, f.n, { len: len * (0.9 + 0.2 * q()), wid: len * 0.46, rows: open ? 3 : 2, cols: 1,
                                      bend: [0.1, 0.1 - 0.3 * q()], profile: handOutline(0.18, 0.75, 1.9, 1),
                                      col: (x) => handLit(handMix(face, tip, x * x), 0.55), back: (x) => handMix(back, tip, x * x) });
    }
    return spin;
  }
  function flower(B, o, ax, q) {
    const t = tones(), P = T.petal, spin = star(B, o, ax, T.sepal, 1.35, t.sepal, handMix(t.back, t.flush, 0.4), t.back, q);
    const out = handOutline(0.66, 0.3, 0.42, 1.1);
    for (let k = 0; k < 5; k++) {
      const f = handRing(ax, spin + (k + 0.5) * 1.2566 + 0.2 * (q() - 0.5), 1.0 + 0.5 * q());
      handSheet(B.pig, _hdAdd(o, _hdMul(f.r, P * 0.22)), f.t, f.n, {
        len: P * (0.9 + 0.2 * q()), wid: P * 0.46, rows: B.n(3, 1), cols: 1, bend: [-0.15, -0.35], profile: (x) => out(x * 0.92),
        col: (x) => handLit(handMix(t.thread, t.petal, Math.min(1, x * 3)), 0.8) });
    }
    handLathe(B.pig, o, ax, [[0, P * 0.24], [P * 0.3, P * 0.27], [P * 0.52, P * 0.12], [P * 0.58, 0]], B.n(6, 3), () => handLit(t.heart, 0.4));
    if (!B.whole()) return;
    // The stamens: flat white threads standing in a ring, their ends tan.
    for (let i = 0; i < 18; i++) {
      const f = handRing(ax, i * 2.39996, 0.22 + 0.4 * (i / 18) + 0.15 * q());
      handSheet(B.pig, _hdAdd(o, _hdMul(f.r, P * 0.2)), f.t, f.n, { len: P * (0.62 + 0.16 * q()), wid: P * 0.085, rows: 2, cols: 1,
                                                                    profile: (x) => (x > 0.9 ? 1.7 : 1), col: (x) => handLit(x > 0.8 ? t.anther : t.thread, 0.5) });
    }
  }
  function bud(B, o, ax, q) {
    const t = tones(), r = 0.002 + 0.0006 * q();
    handLathe(B.pig, o, ax, [[0, r * 0.6], [r * 0.8, r], [r * 1.9, r * 0.8], [r * 3, r * 0.3], [r * 4.6, 0]], B.n(6, 3),
              (k) => handLit(k < 0.3 ? handMix(t.flush, t.back, k * 2.5) : handMix(t.back, t.sepal, k * k * 0.7), 0.35));
  }

  // ── the fruit ───────────────────────────────────────────────────────────────
  // At `o`, hanging along `ax`: beads over a thimble, each a low dome of six
  // triangles that its own normals round off, paler on top (the down) and dark
  // in the gaps. `size` of a ripe one, `n` beads, `top` and `low` their colours.
  function berry(B, o, ax, size, n, top, low, q) {
    const R = T.fruit * size * (0.9 + 0.2 * q()), long = R * 1.5, U = _hdPerp(ax), V = _hdCross(ax, U), mid = _hdAdd(o, _hdMul(ax, long * 0.34));
    handLathe(B.pig, o, ax, [[0, R * 0.55], [long * 0.34, R * 0.94], [long * 0.95, R * 0.72], [long * 1.3, 0]], B.n(6, 3), () => handLit(B.whole() ? low : handMix(low, top, 0.6), 0.2));
    if (!B.whole()) return;
    const r = 2.05 * R / Math.sqrt(n), spin = q() * 6.283, P = B.pig;
    for (let i = 0; i < n; i++) {
      const c = 1 - 1.3 * (i + 0.5) / n, s = Math.sqrt(Math.max(0, 1 - c * c)), a = spin + i * 2.39996;
      const out = _hdAdd(_hdMul(U, Math.cos(a)), _hdMul(V, Math.sin(a)));
      const at = _hdAdd(mid, _hdAdd(_hdMul(ax, long * c), _hdMul(out, R * s))), nrm = _hdUnit(_hdAdd(_hdMul(ax, c / long), _hdMul(out, s / R)));
      const u = _hdPerp(nrm), v = _hdCross(nrm, u), base = P.pos.length / 3, lit = 0.86 + 0.28 * q();
      _hdVert(P, _hdAdd(at, _hdMul(nrm, r * 0.5)), handLit(_hdMul(top, lit), 0.25), 9, 0);
      for (let j = 0; j < 6; j++) {
        const b = j * 1.0472 + i;
        _hdVert(P, _hdAdd(at, _hdAdd(_hdMul(nrm, -r * 0.3), _hdAdd(_hdMul(u, r * Math.cos(b)), _hdMul(v, r * Math.sin(b))))), handLit(_hdMul(low, lit), 0.25), 9, 0);
        P.idx.push(base, base + 1 + j, base + 1 + (j + 1) % 6);
      }
    }
  }
  function fruit(B, o, ax, what, q) {
    const t = tones();
    if (what === 'gone' || what === 'dry') {
      const dry = what === 'dry';
      star(B, o, ax, T.sepal * 0.8, 1.9, dry ? t.dark : t.hull, dry ? t.dark : t.dry, dry ? t.dark : t.dry, q);
      handLathe(B.pig, o, ax, [[0, 0.0022], [0.003, 0.002], [0.0062, 0]], B.n(5, 3), () => handLit(dry ? t.dark : t.cone, 0.2));
      return;
    }
    star(B, o, ax, T.sepal * 0.85, 2.05, t.hull, t.back, t.dry, q);
    if (what === 'spent' || what === 'green') berry(B, o, ax, what === 'spent' ? 0.45 : 0.7, 13, t.unripe, handMix(t.unripe, t.dry, 0.6), q);
    else if (what === 'amber') berry(B, o, ax, 0.86, 28, t.amber, handMix(t.amber, t.red, 0.45), q);
    else if (what === 'rose') berry(B, o, ax, 0.95, T.beads, t.rose, handMix(t.red, t.deep, 0.3), q);
    else berry(B, o, ax, 1, T.beads, handMix(t.red, t.rose, 0.35), t.deep, q);
  }

  // A bunch at the end of a shoot: a few stalks leaving it one above another,
  // each bent over by what it carries. `i`: which bunch of the plant's.
  function bunch(B, tip, i, S, q) {
    const t = tones();
    for (let j = 0; j < T.bunch - 1 + (i % 3); j++) {
      const what = S.what(i, j), len = T.stalk[0] + T.stalk[1] * q(), a = j * 2.4 + 6.283 * q(), lean = 0.5 + 0.5 * q();
      if (!what || (!B.whole() && (j || i % 2))) continue;
      const from = _hdSub(tip.at, _hdMul(tip.dir, 0.006 * j)), f = handRing(tip.dir, a, lean), dry = what === 'dry';
      const bend = what === 'bud' ? 0.2 : what === 'open' ? 0.9 : 1.8;
      const pts = handPath(from, f.t, _hdUnit([f.t[0], f.t[1] - bend, f.t[2]]), len, B.n(3, 1), 1.2), e = handAlong(pts, 1);
      handTube(B.pig, pts, 0.0005, 3, handLit(dry ? t.dark : t.stalk, 0.15));
      if (what === 'open') flower(B, e.at, e.dir, q);
      else if (what === 'bud') bud(B, e.at, e.dir, q);
      else fruit(B, e.at, e.dir, what, q);
    }
  }

  // Bristles down a cane: three combs of hair a third of a turn apart, so that
  // whichever way it is seen two of them are its edges.
  function bristles(B, pts, rad, len, col) {
    if (!B.whole()) return;
    const n = Math.round(pts.length * 2.2), line = [];
    for (let i = 0; i <= n; i++) line.push(handAlong(pts, 0.02 + 0.97 * i / n).at);
    for (let j = 0; j < 3; j++) {
      const out = (k) => handRing(handAlong(pts, k).dir, j * 2.0944, 1.5708).t;
      handFringe(B.fuzz, line, out, (k) => rad(k) + len, handLit(col, 0.5), HAND_COAT, 0.1);
    }
  }

  // A line made a little crooked, as a cane is from one leaf to the next.
  function crooked(pts, by, q) {
    return pts.map((p, i) => (i && i < pts.length - 1 ? [p[0] + by * (q() - 0.5), p[1], p[2] + by * (q() - 0.5)] : p));
  }

  // ── the canes ───────────────────────────────────────────────────────────────
  // This year's: straight, unbranched, a leaf to every few centimetres turned
  // two fifths round from the last; the topmost folded upright round its tip.
  function young(B, foot, az, H, s, S, i, q) {
    const tall = i % 8 === 5 ? T.late : T.young;
    const t = tones(), full = H * (tall[0] + tall[1] * q()), to = az + 3 * (q() - 0.5), lean = 0.03 + 0.11 * q(), nod = 0.1 + 0.3 * q();
    const len = full * S.grow, bare = !S.leaf, rad = (k) => T.cane * (0.6 + 0.4 * S.grow) * (1 - (1 - T.end) * k);
    const pts = crooked(handPath(foot, handDir(to, 1.571 - lean), handDir(to, 1.571 - lean - nod * S.grow), len, B.n(8, 3), 2), 0.009, q);
    const sun = 0.45 + 0.5 * q();
    handTube(B.pig, pts, rad, B.n(6, 3), (k) => handLit(bare ? handMix(t.chestnut, t.pink, 0.12 * k) : handMix(t.pink, t.green, Math.min(1, Math.abs(k - 0.4) * 1.6 + 1 - sun)), 0.12), 1.2);
    bristles(B, pts, rad, 0.0034, bare ? t.pale : t.bristle);
    if (bare) return;
    const n = Math.max(3, Math.round(len / (T.gap * s))), a0 = q() * 6.283;
    for (let j = 0; j < n; j++) {
      const k = 0.08 + 0.92 * (j + 0.6 * q()) / n, e = Math.min(1, (1 - k) * len / (0.24 * s));
      const qj = mulberry32(Math.floor(q() * 1e9));
      if (!B.whole() && j % 3) continue;
      const at = handAlong(pts, k), size = s * S.leaf * (0.34 + 0.66 * Math.sin(1.571 * e)) * (k < 0.14 ? 0.75 : 1) * B.n(1, 1.35);
      leaf(B, at.at, handRing(at.dir, a0 + j * 2.513 + 0.4 * (qj() - 0.5), 0.35 + 0.65 * e).t, size, B.whole() && size > 0.6 * s && k > 0.12 ? 5 : 3, green(k, qj), qj);
    }
  }

  // Last year's: brown, arched over, with short leafy shoots from its upper two
  // thirds, each ending in a bunch. After the fruit it dies, from its leaves on.
  function old(B, foot, az, H, s, S, count, q) {
    // It arches out from the middle of the patch, and along the edge of it at its edge.
    const out = Math.min(1, Math.hypot(foot[0], foot[2]) / (0.13 * s)), to = az + (q() < 0.5 ? -1 : 1) * out * (1.1 + 1.1 * q());
    const t = tones(), lean = 0.04 + 0.1 * q(), over = 0.3 + 0.55 * q(), len = H * (T.old[0] + T.old[1] * q());
    const pts = crooked(handPath(foot, handDir(to, 1.571 - lean), handDir(to, 1.571 - lean - over), len, B.n(8, 3), 2.2), 0.014, q);
    const rad = (k) => T.cane * (1 - (1 - T.end) * k), wood = handMix(t.brown, t.grey, q()), done = S.spent >= 1;
    handTube(B.pig, pts, rad, B.n(6, 3), (k) => handLit(done ? handMix(t.ash, wood, 0.35) : handMix(wood, t.blush, 0.3 * k), 0.1));
    bristles(B, pts, rad, 0.0022, done ? t.ash : t.pale);
    const a0 = q() * 6.283;
    for (let j = 0; j < T.shoots; j++) {
      const k = T.from + (1 - T.from) * (j + 0.5 * q()) / (T.shoots - 0.5), at = handAlong(pts, Math.min(1, k));
      const qj = mulberry32(Math.floor(q() * 1e9));
      const f = handRing(at.dir, a0 + j * 2.513, 0.85), long = s * S.shoot * (T.shoot[0] + T.shoot[1] * Math.sin(Math.PI * Math.min(1, (j + 1.2) / T.shoots)) * (0.7 + 0.6 * qj()));
      const side = handPath(at.at, f.t, _hdUnit(_hdLerp(f.t, [0, 1, 0], 0.55)), long, B.n(4, 2), 1), tip = handAlong(side, 1);
      handTube(B.pig, side, (x) => 0.0013 * (1 - 0.4 * x), B.n(4, 3), handLit(done ? t.ash : handMix(t.blush, t.shoot, 0.6), 0.15));
      const n = B.n(j > 3 ? 4 : 3, 1), a1 = qj() * 6.283;
      for (let i = 0; i < n; i++) {
        const qi = mulberry32(Math.floor(qj() * 1e9)), x = 0.2 + 0.8 * i / Math.max(1, n - 1), b = handAlong(side, x);
        if (qi() < S.spent) { if (done && i === 1 && j % 3 === 0) husk(B, b.at, a1 + i * 2.5, qi); continue; }
        if (S.leaf) leaf(B, b.at, handRing(b.dir, a1 + i * 2.513, 0.95 - 0.35 * x).t, s * S.leaf * (0.94 - 0.3 * x + 0.12 * qi()) * B.n(1, 1.3), 3, green(0.35 + 0.4 * x, qi), qi);
      }
      if (j > 2) bunch(B, tip, count + j, S, qj);         // the lowest shoots are all leaves
    }
  }

  function build(B, o) {
    const S = STAGES[o.stage] || STAGES.leaf, H = o.H, W = o.W, N = T.canes[o.v ? 1 : 0], s = Math.max(0.45, Math.min(1, H / 1.2));
    let bunches = 0;
    for (let i = 0; i < N; i++) {
      const az = i * 2.39996 + 0.6 * (o.rnd() - 0.5), r = W * T.reach * Math.sqrt((i + 0.4) / N), foot = [Math.cos(az) * r, -0.004, Math.sin(az) * r];
      const q = mulberry32(Math.floor(o.rnd() * 1e9));          // a cane's own: the same cane whatever the month
      if (i % 2) young(B, foot, az, H, s, S, i, q);
      else { old(B, foot, az, H, s, S, bunches, q); bunches += T.shoots; }
    }
  }

  function stage(p, month) {
    if ((typeof diedBack === 'function' && diedBack(p, month)) || (typeof leafless === 'function' && leafless(p, month))) return 'rest';
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    const ph = handPhase(month, p.bloom_start || 6, p.bloom_end || 7);
    if (ph < 0) return 'spring';
    if (ph <= 1) return ph < 0.6 ? 'flower' : 'late';
    const fr = p.fruit_start ? handPhase(month, p.fruit_start, p.fruit_end) : -1;
    return fr >= 0 && fr <= 1 ? 'fruit' : 'leaf';
  }

  HAND_MODELS['rubus idaeus'] = {
    key: 'rubus idaeus', variants: 2, leaf: '#628e4b', woody: true, wind: 0.06, under: ['#e0e8d4', 0.62], stage: stage, build: build,
  };
  if (typeof module !== 'undefined') module.exports = { stage: stage, STAGES: STAGES };
})();

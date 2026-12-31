// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The Roadside Agrimony, made by hand (V4.84, F369) ───────────────────────
//
// *Agrimonia striata* (not reviewed): a few hairy stems out of a clump of feather
// leaves, each ending in a narrow spike of small yellow flowers that turn, from
// the foot up, into hanging burs. Built on 15j-byhand.js's pen. What each
// photograph (iNaturalist, by id) gave, with a flower taken as 8 mm across:
//
//   700411698  the upper half of a plant: a spike 9 cm long, its lower two thirds
//              all open, some forty-five flowers in a column 19 mm across, thirty
//              green buds over them tapering to the tip; a stem shaggy with pale hair;
//              small side spikes still in bud from the feet of its two top leaves.
//   304595072  a flower: five oval petals 4 mm long, apart at their feet, and eight
//              or ten stamens with orange heads; the buds green eggs in fringed cups.
//   509271032, 719198838  **the leaf** from above: seven large leaflets, the three at
//              its end close together like a hand, the next pair half way down, the
//              lowest half as long near the foot, and a tiny pair between each two;
//              each with seven or eight teeth a side pointing forward, a sunk vein
//              straight to every tooth, the blade puffed between; its foot a wedge.
//   50809802   the under side, paler.
//   308885740, 50809764  **the bur**: a grooved cone 4.6 mm across and as long, and
//              round its brim rows of hooked bristles, the outermost straight out; it
//              hangs from the wand like a small top. 469516381: burs crowded, green.
//   432067202  autumn: leaves plum over their green, stems red-brown, the wand bent
//              over with its burs.
//
// **Through the year**, from its own months: leaves; a spike in bud the month
// before it flowers; in the first month open from its foot two thirds of the way
// up; in the last, longer, green burs below and the last flowers above; burs
// alone in autumn over plum leaves; brown stems with some of the burs in winter.
//
// Estimates, stated (P9): the stems (four, where the catalogue has three), the
// leaves on each (eleven: the ones 700411698 shows stand 4 to 5 cm apart) and at the
// ground (eight), as no photograph shows a whole plant; that a third of the burs
// last the winter; and the winter's colours.
// Not far from half its triangles are its leaves' in July, near eighty to a large
// leaflet, and a quarter the two hundred flowers open at once; a bur has ninety.

(function () {
  // Lengths in metres on a plant 1 m tall. `stems` (whole, the other variant,
  // light), how far out they stand (of the width) and lean, how short the
  // shortest is, how thick (at the foot, under the spike, at the tip); `ground` the
  // leaves at the ground, `nodes` those of a stem (whole, light), `leafy` where they
  // begin and how far under the spike they end. `end`: a leaf's end leaflet, the longest;
  // `large`: the others by pairs, [how far along its rib, how long as a share of
  // the end one, how far round], and `tiny`. `blade`: quilt()'s numbers, below.
  // `spike` by stage: how long, how many flowers, and which are over (under the
  // first share of the way up) and still in bud (over the second).
  const KINDS = {
    'agrimonia striata': {
      skin: 'pubescent', green: '#51834b', tall: 1.0,
      stems: [4, 4, 3], out: 0.12, lean: 0.2, short: 0.26, thick: [0.0025, 0.0015, 0.0006], hairs: 460,
      ground: [8, 7, 4], nodes: [11, 5], leafy: [0.08, 0.035], end: 0.071,
      large: [[0.97, 0.9, 0.92], [0.56, 0.78, 1.16], [0.2, 0.5, 1.28]], tiny: [[0.79, 0.27, 1.05], [0.4, 0.22, 1.2]],
      blade: { teeth: 7, wide: 0.42, peak: 0.47, foot: 0.12, tip: 1.05, first: 0.17, last: 0.86, bite: 0.2, slant: 0.8, puff: 0.32 },
      spike: { budded: [0.08, 44, -1, -1], flower: [0.12, 78, -0.02, 0.64], full: [0.19, 80, 0.3, 0.8], late: [0.27, 64, 0.66, 0.86], seed: [0.3, 48, 2, 3], dry: [0.3, 24, 2, 3] },
      petal: [0.0043, 0.0027], bur: [0.0046, 0.0022, 0.003],
      col: { petal: '#f8d313', deep: '#e9a90e', head: '#dd9420', cup: '#a4bf62', bud: ['#76963c', '#a9bf62'], bristle: ['#8cab48', '#cdd684'], bur: ['#5f8a3c', '#a9c06a'], brown: ['#6e5238', '#b8986a'],
             left: '#9c4f30', stem: ['#8b9850', '#97b457'], red: ['#a8705a', '#a8935f'], hair: '#eef1e2', dry: '#8b6f50' },
    },
  };
  let T = KINDS['agrimonia striata'];
  function colours() {
    if (!T.C) { T.C = {}; for (const k in T.col) T.C[k] = Array.isArray(T.col[k]) ? T.col[k].map(handRgb) : handRgb(T.col[k]); }
    return T.C;
  }

  // ── a leaflet ─────────────────────────────────────────────────────────────
  // A blade puffed between its sunk veins. Each vein runs straight to a tooth, and
  // what lies between two of them is a cushion with corners of its own and a middle
  // that is raised: where two cushions share a corner the light on them is evened
  // out and the vein is lost. From `at` along `dir`, its face to `up`, `len` long.
  // Q: {teeth (a side), wide, peak, foot, tip (its outline, handOutline), first and
  // last (how far along its first and last tooth stand), bite (a tooth's depth),
  // slant (how far a vein leans forward), puff}.
  function quilt(B, at, dir, up, len, Q, tint, droop, fold) {
    const P = B.leaf, side = _hdUnit(_hdCross(up, dir)), out = handOutline(Q.peak, Q.foot, Q.tip, 0.85), hw = len * Q.wide * 0.5;
    const put = (x, w, h, v, net) => _hdVert(P, _hdAdd(at, _hdAdd(_hdMul(dir, x * len), _hdAdd(_hdMul(side, w), _hdMul(up, h + fold * Math.abs(w) + len * (0.08 * x - droop * x * x))))),
                                             [tint[0] * v, tint[1] * v, tint[2] * v], net == null ? 9 : 1.42, net == null ? 0 : Math.max(0, Math.min(1.45, net)));
    if (!B.whole()) {
      const b = P.pos.length / 3;
      put(0, 0, 0, 0.95); put(Q.peak, -hw, 0, 1); put(Q.peak, hw, 0, 1); put(1, 0, 0, 1);
      P.idx.push(b, b + 1, b + 2, b + 1, b + 3, b + 2);
      return;
    }
    // Each vein: where it leaves the rib, and its tooth's place and half width.
    const n = len < 0.6 * T.end ? Q.teeth - 3 : Q.teeth, V = [{ m: 0, t: 0.01, w: hw * Q.foot }];
    for (let i = 0; i < n; i++) {
      const t = Q.first + (Q.last - Q.first) * i / (n - 1), w = hw * out(t) * (1 + 0.4 * Q.bite);
      V.push({ m: Math.max(0.03 + 0.02 * i, t - Q.slant * w / len), t: t, w: w });
    }
    // The veins are the darkest of it, a tooth's end and the cushions the palest.
    for (const s of [-1, 1]) for (let i = 0; i <= n; i++) {
      const a = V[i], z = V[i + 1], b = P.pos.length / 3, t = a.t + (z ? (i ? 0.26 : 0.5) * (z.t - a.t) : 0.35 * (1 - a.t)), nw = hw * out(t) * (i ? 1 - Q.bite : 1);
      // The net of small veins across a cushion is the viewer's leaf relief's
      // (01c-leaves.js), which reads it from `uv`: y along the vein, x still.
      const far = z || { m: 1, t: 1, w: 0 }, run = _hdUnit([(i ? a.t - a.m : 0.5) * len, i ? a.w : hw * 0.5, 0]), net = (x, w) => 0.1 + 3.6 * ((x - a.m) * run[0] + w / len * run[1]);
      put((a.m + far.m + a.t + far.t) / 4, s * (z ? 0.27 * (a.w + far.w) : 0.42 * a.w), Q.puff * (far.t - a.t) * len * (i ? (z ? 1 : 0.5) : 0.5), 1.09, net((a.m + far.m + a.t + far.t) / 4, z ? 0.27 * (a.w + far.w) : 0.42 * a.w));
      put(a.m, 0, 0, 0.74, net(a.m, 0)); put(a.t, s * a.w, 0, i ? 0.93 : 0.82, net(a.t, a.w)); put(t, s * nw, 0, 1.03, net(t, nw));
      if (z) put(z.t, s * z.w, 0, 0.93, net(z.t, z.w));
      put(far.m, 0, 0, z ? 0.74 : 0.98, net(far.m, 0));
      const m = z ? 5 : 4;
      for (let j = 0; j < m; j++) { const p = b + 1 + j, q = b + 1 + (j + 1) % m; if (s > 0) P.idx.push(b, q, p); else P.idx.push(b, p, q); }
    }
  }
  // A tiny leaflet, folded along its middle, two teeth a side.
  function tiny(B, at, dir, up, len, tint) {
    const P = B.leaf, side = _hdUnit(_hdCross(up, dir)), b = P.pos.length / 3, w = len * 0.34;
    for (const [x, u, h, v] of [[0, 0, 0, 0.85], [0.5, 0, -0.06, 0.8], [1, 0, 0, 1], [0.36, 1, 0.08, 0.95], [0.46, 0.72, 0.06, 1.03], [0.68, 0.8, 0.06, 0.95], [0.76, 0.46, 0.04, 1.03]]) {
      for (const s of u ? [-1, 1] : [1]) _hdVert(P, _hdAdd(at, _hdAdd(_hdMul(dir, x * len), _hdAdd(_hdMul(side, s * u * w), _hdMul(up, h * len)))), [tint[0] * v, tint[1] * v, tint[2] * v], 9, 0);
    }
    const rim = [0, 3, 5, 7, 9, 2];
    for (let j = 0; j < 5; j++) P.idx.push(b + 1, b + rim[j + 1] + (j < 4 ? 1 : 0), b + rim[j] + (j ? 1 : 0), b + 1, b + rim[j], b + rim[j + 1]);
  }

  // A feather leaf from `at`: its stalk sets out along `d0` and levels toward `az`.
  // `E` its end leaflet's length, `pairs` how many of the large pairs it has.
  function feather(B, at, d0, az, E, stalk, pairs, tint, o, rnd) {
    const whole = B.whole(), rib = E * 0.85, all = stalk + rib, t = [tint[0] * 1.7, tint[1] * 1.3, tint[2] * 1.2];
    const pts = handPath(at, d0, handDir(az, o.flat ? -0.05 : -0.02 - 0.42 * rnd()), all, B.n(6, 2), 0.8), e = handAlong(pts, 1);
    handTube(B.leaf, pts, (k) => 0.0014 - 0.0006 * k, 3, t);
    const face = (d) => _hdUnit(_hdSub([0, 1, 0], _hdMul(d, d[1])));
    const lay = (k, turn, len, small) => {
      const q = handAlong(pts, k), u0 = face(q.dir), d = _hdTurn(q.dir, u0, turn), u = _hdTurn(face(d), d, o.flat ? 0 : (rnd() - 0.5) * 0.55), v = 0.9 + 0.2 * rnd(), c = [tint[0] * v, tint[1] * v, tint[2] * v];
      if (small) tiny(B, q.at, d, u, len, c);
      else quilt(B, turn && !small && Math.abs(turn) < 0.3 ? _hdAdd(q.at, _hdMul(u0, 0.0016)) : q.at, d, u, len, T.blade, c, o.flat ? 0.02 : 0.1 + 0.3 * rnd(), o.flat ? 0.05 : 0.12 + 0.2 * rnd());
    };
    lay(1, 0.02 + 0.12 * rnd(), E);
    for (let j = 0; j < (whole ? pairs : 1); j++) {
      const [r, l, turn] = T.large[j], k = (stalk + r * rib) / all;
      for (const s of [-1, 1]) lay(k + 0.03 * (rnd() - 0.5), s * (turn + 0.16 * (rnd() - 0.5)), E * l * (0.92 + 0.16 * rnd()) * (whole ? 1 : 1.2));
    }
    if (whole) for (let j = 0; j < Math.min(pairs, 2); j++) for (const s of [-1, 1]) lay((stalk + T.tiny[j][0] * rib) / all, s * T.tiny[j][2], E * T.tiny[j][1] * (0.8 + 0.4 * rnd()), true);
    return e;
  }

  // ── the spike ─────────────────────────────────────────────────────────────
  // A flower at the end of its cup, `o` its middle, facing `ax`.
  function flower(B, o, ax, rnd) {
    const P = B.pig, C = colours(), spin = rnd() * 6.283, v = 0.95 + 0.08 * rnd(), L = T.petal[0] * (0.92 + 0.16 * rnd()), W = T.petal[1] * 0.5, y = handLit(_hdMul(C.petal, v), 0.75), g = handLit(_hdMul(handMix(C.petal, C.deep, 0.45), v), 0.6);
    for (let p = 0; p < 5; p++) {
      const f = handRing(ax, spin + p * 1.25664 + 0.15 * (rnd() - 0.5), 1.15 + 0.35 * rnd()), s = _hdCross(f.n, f.t), b = P.pos.length / 3;
      for (const [x, w, h, c] of [[0.05, 0, 0, g], [0.55, 0, 0, y], [0.32, -0.62, 0.08, g], [0.32, 0.62, 0.08, g], [0.66, -1, 0.12, y], [0.66, 1, 0.12, y], [0.91, -0.6, 0.06, y], [0.91, 0.6, 0.06, y], [1, 0, 0.03, y]]) {
        _hdVert(P, _hdAdd(o, _hdAdd(_hdMul(f.t, x * L), _hdAdd(_hdMul(s, w * W), _hdMul(f.n, h * L)))), c, 9, 0);
      }
      P.idx.push(b, b + 1, b + 2, b, b + 3, b + 1, b + 2, b + 1, b + 4, b + 1, b + 3, b + 5, b + 4, b + 1, b + 6, b + 1, b + 5, b + 7, b + 6, b + 1, b + 8, b + 1, b + 7, b + 8);
    }
    handStar(P, _hdAdd(o, _hdMul(ax, 0.0003)), ax, spin, 5, [0.0009, 0], null, handLit(C.cup, 0.3), handLit(C.deep, 0.4));
    for (let j = 0; j < 7; j++) {
      const f = handRing(ax, spin + j * 0.8976 + 0.4 * rnd(), 0.35 + 0.5 * rnd()), l = L * (0.5 + 0.25 * rnd()), w = _hdPerp(f.t);
      handSliver(P, o, f.t, w, l, 0.0002, 0, g, g);
      handKite(P, _hdAdd(o, _hdMul(f.t, l * 0.88)), f.t, w, 0.0006, 0.00055, 0.5, handLit(C.head, 0.3), handLit(C.head, 0.3));
    }
  }
  // A bud, `k` its size: a green egg in a cup with a fringe.
  function bud(B, o, ax, k, rnd) {
    const P = B.pig, C = colours(), v = 0.88 + 0.24 * rnd(), l = 0.0038 * k, r = 0.0015 * k;
    handLathe(P, o, ax, k > 0.86 ? [[0, 0.0005], [l * 0.2, r * 0.86], [l * 0.45, r], [l * 0.76, r * 0.68], [l, r * 0.12]] : [[0, 0.0005], [l * 0.34, r], [l * 0.74, r * 0.72], [l, r * 0.12]], k > 0.86 ? 7 : 6,
      (x) => handLit(_hdMul(x < 0.3 ? C.cup : handMix(C.bud[0], C.bud[1], x > 0.9 ? 1 : 0), v), 0.3));
    for (let j = 0; j < 9; j++) {
      const f = handRing(ax, j * 0.6981 + 0.5 * rnd(), 0.95 + 0.4 * rnd());
      handSliver(P, _hdAdd(o, _hdAdd(_hdMul(ax, l * 0.36), _hdMul(f.r, r * 0.95))), f.t, _hdCross(f.r, ax), 0.0014 * k, 0.00036, 0, handLit(C.bristle[0], 0.4), handLit(C.bristle[1], 0.5));
    }
  }
  // A bur hanging along `ax` from `o`: a grooved cone, and round its brim the bristles.
  // `dry`: 0 green, 1 brown.
  function bur(B, o, ax, k, dry, rnd) {
    const P = B.pig, C = colours(), l = T.bur[0] * k, r = T.bur[1] * k, v = 0.88 + 0.24 * rnd(), spin = rnd() * 6.283;
    const c0 = handMix(C.bur[0], C.brown[0], dry), c1 = handMix(C.bur[1], C.brown[1], dry), b0 = handMix(C.bristle[0], C.brown[0], dry), b1 = handMix(C.bristle[1], C.brown[1], dry);
    handLathe(P, o, ax, [[0, r * 0.16], [l * 0.96, r], [l * 1.08, r * 0.35]], 10, (x, a) => handLit(_hdMul(handMix(c0, c1, 0.5 + 0.5 * Math.cos(5 * a)), v), 0.25));
    const brim = _hdAdd(o, _hdMul(ax, l * 0.98));
    for (const [n, lean, on] of [[14, 1.5, 1], [12, 1.1, 0.88], [10, 0.7, 0.7], [7, 0.3, 0.45]]) for (let j = 0; j < n; j++) {
      const f = handRing(ax, spin + (j + 0.7 * rnd()) * 6.283 / n, lean + 0.2 * (rnd() - 0.5));
      handSliver(P, _hdAdd(brim, _hdMul(f.r, r * on)), f.t, _hdCross(f.r, ax), T.bur[2] * k * (0.85 + 0.25 * rnd()), 0.00042, 0, handLit(_hdMul(b0, v), 0.4), handLit(b1, 0.5));
    }
    handKite(P, brim, ax, _hdPerp(ax), r * 1.1, r * 0.7, 0.4, handLit(C.left, 0.2), handLit(handMix(C.left, C.brown[0], dry), 0.2));
  }
  // What a stem's end carries, along `pts` from `k0` of the way: `U` its row of `spike`,
  // `dry` how brown its burs are, `few` a side spike's share of the flowers.
  function spike(B, pts, k0, U, dry, few, radius, rnd) {
    const C = colours(), n = Math.round(U[1] * few), spin = rnd() * 6.283, down = [0, -1, 0];
    if (!B.whole()) {
      const a = handAlong(pts, k0), z = handAlong(pts, k0 + (1 - k0) * Math.max(0.1, Math.min(1, U[3])));
      if (U[3] > 0 && U[2] < 1) handLathe(B.pig, a.at, _hdUnit(_hdSub(z.at, a.at)), [[0, 0.002], [0.02, 0.008], [_hdLen(_hdSub(z.at, a.at)), 0.003]], 5, () => handLit(C.petal, 0.4));
      else for (let i = 0; i < 5; i++) { const q = handAlong(pts, k0 + (1 - k0) * (i + 0.5) / 5); handLathe(B.pig, q.at, down, [[0, 0.001], [0.006, 0.004], [0.009, 0]], 4, () => handLit(handMix(C.bur[0], C.brown[0], dry), 0.3)); }
      return;
    }
    for (let i = 0; i < n; i++) {
      const x = (i + 0.5) / n, k = k0 + (1 - k0) * (1 - Math.pow(1 - x, 1.35)), q = handAlong(pts, k), u = x + 0.06 * (rnd() - 0.5), f = handRing(q.dir, spin + i * 2.39996, u > U[3] ? 0.85 + 0.35 * rnd() : 1.2 + 0.2 * rnd());
      const at = _hdAdd(q.at, _hdMul(f.r, radius * 0.7));
      // Under each a bract of three thin points, longer than the bud.
      const side = _hdUnit(_hdCross(q.dir, f.r)), long = (u > U[3] ? 0.0062 : 0.0042) * (few < 1 ? 0.75 : 1);
      for (const e of [-1, 0, 1]) handSliver(B.pig, at, _hdUnit(_hdAdd(f.r, _hdAdd(_hdMul(side, 0.55 * e), _hdMul(q.dir, 0.25)))), side, e ? long * 0.7 : long, 0.0009, 0, handLit(dry ? C.brown[0] : C.cup, 0.3), handLit(dry ? C.brown[1] : C.bristle[1], 0.4));
      if (u > U[3]) { bud(B, _hdAdd(at, _hdMul(f.t, few < 1 ? 0.0012 : 0.0019)), f.t, (few < 1 ? 0.8 : 1) * (1.1 - 0.5 * Math.max(0, (x - Math.max(0, U[3])) / Math.max(0.05, 1 - Math.max(0, U[3])))), rnd); continue; }
      if (u > U[2]) {
        const l = 0.0042, e = _hdAdd(at, _hdMul(f.t, l));
        handStar(B.pig, at, _hdMul(f.t, -1), i, 5, [0.0013, -l], null, handLit(C.cup, 0.3), handLit(C.bud[1], 0.3));
        flower(B, e, _hdUnit(_hdLerp(f.t, f.r, 0.3)), rnd);
        continue;
      }
      const young = Math.max(0, 1 - (U[2] - u) * 3), h = _hdUnit(_hdAdd(_hdMul(f.r, 0.75 + 0.8 * young), _hdMul(down, (0.95 + 0.4 * rnd()) * (1 - 0.8 * young))));
      const e = _hdAdd(at, _hdAdd(_hdMul(f.r, 0.0012), _hdMul(down, 0.0006)));
      handSliver(B.pig, at, _hdUnit(_hdSub(e, at)), q.dir, 0.002, 0.0008, 0, handLit(dry ? C.brown[0] : C.cup, 0.2), handLit(dry ? C.brown[0] : C.cup, 0.2));
      bur(B, e, h, 1 - 0.4 * young, Math.min(1, dry * (0.7 + 0.6 * rnd())), rnd);
    }
    // And one at the very end, on the axis.
    const q = handAlong(pts, 1);
    if (U[2] < 1) bud(B, _hdSub(q.at, _hdMul(q.dir, 0.0005)), q.dir, 0.6, rnd); else bur(B, q.at, _hdUnit(_hdAdd(q.dir, [0, -0.6, 0])), 0.7, dry, rnd);
  }

  // ── the plant ─────────────────────────────────────────────────────────────
  // How tall by stage, its spike's row, the side spikes', how far the wand bends
  // (radians), how brown its burs, how many of a stem's lowest leaves are gone.
  const STAGES = {
    leaf: { tall: 0.7 }, budded: { tall: 0.86, spike: 'budded', bend: 0.05 }, flower: { tall: 0.94, spike: 'flower', side: 'budded', bend: 0.1 },
    full: { tall: 1, spike: 'full', side: 'flower', bend: 0.2 }, late: { tall: 1.03, spike: 'late', side: 'flower', bend: 0.4, shed: 2 },
    seed: { tall: 1.06, spike: 'seed', side: 'seed', bend: 0.95, dry: 0.6, shed: 3 }, dry: { tall: 1.02, spike: 'dry', bend: 0.6, dry: 1, bare: true },
  };
  const GREENS = [[1, 1, 1], [0.95, 0.97, 0.98], [1.08, 1.04, 0.88]];
  // Autumn: plum, plum, plum over green, green still, a yellower green.
  const PLUM = [[0.95, 0.6, 1.1], [1.3, 0.84, 1.3], [1.15, 0.96, 1.15], [0.74, 1.22, 0.58], [1.35, 1.4, 0.85]];

  function build(B, o) {
    const rnd = o.rnd, H = o.H, W = o.W, S = STAGES[o.stage] || STAGES.leaf, C = colours(), z = Math.min(1.1, H / T.tall), whole = B.whole();
    const tints = S.dry && !S.bare ? PLUM : GREENS, pick = () => tints[Math.floor(rnd() * tints.length)].map((c) => c * (0.88 + 0.22 * rnd()));
    // The leaves at the ground, on long stalks.
    const ng = Math.round(B.n(T.ground[o.v ? 1 : 0], T.ground[2]) * (S.bare ? 0.45 : 1));
    for (let i = 0; i < ng; i++) {
      const az = i * 2.39996 + 0.7 * rnd(), rr = Math.sqrt((i + 0.6) / ng), far = Math.min(0.13 * z, W * 0.24) * (0.55 + 0.6 * rr);
      feather(B, [Math.cos(az) * 0.012, 0.003, Math.sin(az) * 0.012], handDir(az, S.bare ? 0.05 : 1.35 - 0.6 * rr), az, T.end * z * (0.75 + 0.35 * rnd()) * (S.bare ? 0.8 : 1), far, 3, S.bare ? [0.8, 0.75, 0.75] : pick(), { flat: S.bare }, rnd);
    }
    const ns = Math.max(1, Math.round(B.n(T.stems[o.v ? 1 : 0], T.stems[2]) * (S.bare ? 0.8 : 1)));
    for (let i = 0; i < ns; i++) {
      const az = i * 2.39996 + 0.9 + 0.7 * rnd(), out = Math.sqrt((i + 0.2) / ns), d0 = handDir(az, 1.571 - T.lean * out - 0.05 * rnd());
      const tall = H * (1 - T.short * ((i * 0.618034 + 0.02) % 1)) * S.tall * 0.97, U = S.spike && T.spike[S.spike], up = Math.max(0.15, 1 - (U ? U[0] * z / tall : 0.02)), leafy = up - (U ? T.leafy[1] : 0);
      // The stem, and past its last leaf the wand, which bends over as the burs fill.
      const way = az + 0.8 + rnd(), d1 = _hdUnit(_hdLerp(d0, [0, 1, 0], 0.5)), lower = handPath([Math.cos(az) * W * T.out * out, 0, Math.sin(az) * W * T.out * out], d0, d1, tall * leafy, B.n(7, 2), 1);
      const bent = S.bend ? _hdUnit(_hdAdd(_hdMul(d1, Math.cos(S.bend)), _hdMul(handDir(way, 0), Math.sin(S.bend)))) : d1, upper = handPath(lower[lower.length - 1], d1, bent, tall * (1 - leafy), B.n(9, 3), 1.3);
      const at = (k) => (k < leafy ? handAlong(lower, k / leafy) : handAlong(upper, (k - leafy) / (1 - leafy)));
      const radius = (k) => (k < up ? T.thick[0] + (T.thick[1] - T.thick[0]) * k / up : T.thick[1] + (T.thick[2] - T.thick[1]) * (k - up) / (1 - up)) * (0.9 + 0.2 * ((i * 0.37) % 1)) * (whole ? 1 : 1.4);
      const hue = (k) => (S.bare ? C.dry : S.dry ? handMix(C.red[0], C.red[1], k) : handMix(C.stem[0], C.stem[1], k));
      handTube(B.pig, lower, (k) => radius(k * leafy), B.n(6, 3), (k) => handLit(hue(k * leafy), 0.15));
      handTube(B.pig, upper, (k) => radius(leafy + k * (1 - leafy)), B.n(6, 3), (k) => handLit(hue(leafy + k * (1 - leafy)), 0.15));
      // Shaggy with pale hair, each a sliver half the stem's own colour.
      if (whole) for (let j = 0; j < T.hairs * (S.bare ? 0.4 : 1); j++) {
        const k = (j + rnd()) / T.hairs * (S.bare ? 2.5 : 1) * up, q = at(k), f = handRing(q.dir, j * 2.39996, 1.25 + 0.5 * rnd()), c = hue(k);
        handSliver(B.pig, _hdAdd(q.at, _hdMul(f.r, radius(k) * 0.9)), f.t, q.dir, 0.0014 + 0.0013 * rnd(), 0.00036, 0, handLit(handMix(c, C.hair, 0.35), 0.4), handLit(handMix(c, C.hair, 0.85), 0.6));
      }
      // Its leaves, one to a joint, a golden angle on; the longest a third of the way up.
      const nn = B.n(T.nodes[0], T.nodes[1]), spin = rnd() * 6.283;
      for (let j = 0; j < nn; j++) {
        const x = j / (nn - 1), k = T.leafy[0] + (leafy - T.leafy[0]) * Math.pow(x, 0.78), q = at(k), a = spin + j * 2.39996, f = handRing(q.dir, a, S.bare ? 2.4 : 0.85 + 0.25 * x), out2 = Math.atan2(f.r[2], f.r[0]);
        const size = T.end * z * (x > 0.7 ? 1 - 0.5 * (x - 0.7) / 0.3 : 0.86 + 0.2 * x) * (0.9 + 0.2 * rnd());
        if ((S.bare && (rnd() < 0.7 || !whole)) || (whole && j < (S.shed || 0))) continue;
        if (S.bare) { feather(B, q.at, f.t, out2, size * 0.7, 0.02 * z, 1, [0.72, 0.62, 0.6], { flat: false }, rnd); continue; }
        feather(B, q.at, f.t, out2, size, (0.03 - 0.022 * x) * z, x > 0.75 ? 2 : 3, pick(), {}, rnd);
        // Two small leafy ears where its stalk joins.
        if (whole) for (const s of [-1, 1]) tiny(B, q.at, _hdUnit(_hdAdd(_hdTurn(f.r, q.dir, s * 0.9), _hdMul(q.dir, 0.5))), q.dir, 0.013 * z, GREENS[0]);
        // From the feet of the top two, a side spike, a month behind.
        if (S.side && x > 0.8 && whole && rnd() < 0.8) {
          const g = handRing(q.dir, a + 0.4, 0.6), sl = (0.1 + 0.05 * rnd()) * z, sp = handPath(q.at, g.t, _hdUnit(_hdLerp(g.t, [0, 1, 0], 0.55)), sl, 6, 1);
          handTube(B.pig, sp, (v) => T.thick[1] * (0.85 - 0.35 * v), 4, (v) => handLit(hue(1), 0.15));
          const Q = T.spike[S.side], long = Math.min(0.6, Q[0] * 0.45 * z / sl);
          spike(B, sp, 1 - long, Q, S.dry || 0, S.dry ? 0.3 : 0.38, T.thick[1] * 0.6, rnd);
        }
      }
      if (U) spike(B, upper, Math.max(0, (up - leafy) / (1 - leafy)), U, S.dry || 0, 1, radius((1 + up) / 2), rnd);
    }
  }

  function stage(p, month) {
    if (typeof diedBack === 'function' && diedBack(p, month)) return 'dry';
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    const start = p.bloom_start || 7, ph = handPhase(month, start, p.bloom_end || 8);
    if (ph < 0) return (start - month + 12) % 12 > 1 ? 'leaf' : 'budded';
    if (ph < 0.34) return 'flower';
    if (ph < 0.84) return 'full';
    if (ph <= 1) return 'late';
    return 'seed';
  }

  for (const key in KINDS) {
    HAND_MODELS[key] = {
      key: key, variants: 2, leaf: KINDS[key].green, skin: KINDS[key].skin, under: ['#a3bd8c', 0.45], leafAt: { seed: '#6c6c4f', dry: '#7d6448' }, stage: stage,
      build: (B, o) => { T = KINDS[key]; build(B, o); },
      rises: { leaf: true, budded: true }, card: { texel: 0.0025 },
    };
  }
  if (typeof module !== 'undefined') module.exports = { stage: stage, STAGES: STAGES };
})();

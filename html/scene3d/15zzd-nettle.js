// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The Stinging Nettle, made by hand (V4.84, F369) ─────────────────────────
//
// *Urtica gracilis* (not reviewed): a patch of upright square stems, a pair of
// saw-toothed leaves at every joint, and from each leaf's foot forked strings of
// tiny green beads that by late summer hang together as one tassel. Built on
// 15j-byhand.js's pen. What each photograph (iNaturalist, by id) gave:
//
//   188390113  a shoot in spring, its stem taken as 6 mm: **the leaf**. The lowest a
//              heart as wide as long, those above half as wide; two strong veins a
//              side from its foot and three from its rib, dark and sunk, the blade
//              pebbled between; twelve blunt teeth a side. A stalk half as long goes
//              up and out and the blade hangs from its end. The stem is square, green
//              along its ridges and purple-brown between; four upright leaves at its top.
//   382379730  early summer: leafy from the ground, the middle leaves the largest.
//   136152034  **the strings** in flower: four at a joint, one each side of each leaf's
//              stalk, 3 to 4.6 cm, standing out, forked three or four times, with
//              nearly fifty pale beads 1.3 mm across in lumps; bristles on the stem.
//   48639932   in fruit: strings 8 to 10 cm long, hanging, set with flat oval green
//              seeds; the stem red-brown, the upper leaves narrow and arched over.
//   176337997  **late summer**: the top of the stem one tassel, nine to fifteen times as
//              long as it is wide, narrowing up: ropes of seed hanging side by side, each a
//              fifth as thick as the tassel is wide, dark inside and pale at its edge, so
//              that 75 to 85% of the width is seed; a line of bare stem here and there.
//   308590723  later still: strings brown, leaves dry at their edges. 139835106: habit.
//
// **Through the year**, from its own months: shoots with broad leaves close
// together; leafy stems the month before it flowers; in its first month short
// strings at the top five joints, then longer ones at seven; in its last month and
// after it the tassel, green and then tan over yellowing leaves; bare grey stems in winter.
//
// Estimates, stated (P9): how many stems (six) and joints (sixteen), both the
// catalogue's, as no photograph shows a whole patch; winter, all of it. A bead here
// is a lump of two: twenty-six to a string, not fifty, and one string in three is
// left out. In seed a string is some 150 tufts of three corners, not whole seeds.
// In the month of most flowers two fifths of its triangles are its leaves' (a
// hundred and sixteen to a large blade) and half are its beads'.

(function () {
  // Lengths in metres on a plant 1.5 m tall. `stems` (whole, the other variant,
  // light), how far out they stand (of the width), how they lean, how short the
  // shortest is, how thick (at the foot, at the top), how many bristles; `nodes` the
  // joints (whole, light) and where the lowest is. `leaf` by height: [how far up,
  // the blade's length, its half width and its stalk as shares of that, how far it
  // hangs below level (radians)]. `bead` and `seed`: their sizes.
  const KINDS = {
    'urtica gracilis': {
      green: '#528746', tall: 1.5,
      stems: [6, 6, 4], out: 0.27, lean: 0.11, short: 0.3, thick: [0.003, 0.0012], hairs: 230, nodes: [16, 6], low: 0.08,
      leaf: [[0, 0.08, 0.44, 0.6, 0.9], [0.25, 0.108, 0.36, 0.52, 0.85], [0.5, 0.122, 0.29, 0.42, 0.7], [0.75, 0.115, 0.22, 0.34, 0.45], [0.92, 0.088, 0.18, 0.25, 0.2], [1, 0.046, 0.2, 0.15, 0.1]],
      puff: 0.024, bead: [0.0012, 0.002], seed: [0.0041, 0.003],
      col: { bead: ['#92aa46', '#bfd26c'], seed: ['#78a046', '#a2c866'], ripe: ['#8f8048', '#b9a56a'], dry: ['#8b7a5c', '#a8977a'], line: '#7c964a',
             ridge: ['#7f9a55', '#a0bb6e'], groove: ['#643e32', '#84a158'], late: ['#74503c', '#94885a'], bare: ['#a89f8d', '#94897a'], hair: '#edf1dd' },
    },
  };
  let T = KINDS['urtica gracilis'];
  function colours() {
    if (!T.C) { T.C = {}; for (const k in T.col) T.C[k] = Array.isArray(T.col[k]) ? T.col[k].map(handRgb) : handRgb(T.col[k]); }
    return T.C;
  }
  // The row of `leaf` at height `k`, read between its neighbours.
  function by(k) {
    const L = T.leaf;
    let i = 1;
    while (i < L.length - 1 && k > L[i][0]) i++;
    const x = Math.max(0, Math.min(1, (k - L[i - 1][0]) / (L[i][0] - L[i - 1][0])));
    return L[i - 1].map((v, j) => v + (L[i][j] - v) * x);
  }

  // ── a leaf ────────────────────────────────────────────────────────────────
  // The edge of a blade from its foot round: where each tooth stands, [along the
  // rib, out from it (of the half width)]; the last is its tip.
  const TEETH = [[-0.08, 0.3], [-0.06, 0.62], [0.02, 0.87], [0.13, 0.99], [0.25, 0.98], [0.37, 0.87], [0.49, 0.72], [0.61, 0.55], [0.72, 0.38], [0.82, 0.24], [0.91, 0.12], [1, 0]];
  // Its side veins: [where each leaves the rib, the tooth it runs to].
  const VEINS = [[0, 1], [0, 3], [0.05, 5], [0.26, 7], [0.48, 9]];
  // A blade from `at` along `dir`, its face to `up`. What lies between two veins is
  // two cushions, each with corners of its own, so that a vein is a crease and not a
  // slope the light evens out. `half` its half width (a share of `len`); `droop` how
  // far it bends over by its tip (radians), `fold` its sides up (over 0) or down;
  // `small`: one cushion where a large one has two.
  // Across each cushion the viewer's leaf relief (01c-leaves.js) shades the net of
  // small veins, rungs between the large ones: it reads a place on the leaf from
  // `uv`, so here y runs along the vein, and x stands still, far out, where the relief
  // draws its pale lines faintest (at the rib they made a zebra of it).
  function blade(B, at, dir, up, len, half, tint, o) {
    const P = B.leaf, side = _hdUnit(_hdCross(up, dir)), W = half * len, D = o.droop || 0.001, ph = o.ph || 0;
    const put = (x, w, h, v, net) => {
      const a = D * Math.max(0, x), n = _hdAdd(_hdMul(up, Math.cos(a)), _hdMul(dir, Math.sin(a))), g = x > 0 ? len * Math.sin(a) / D : len * x;
      const lift = h * len + (o.fold || 0) * Math.abs(w) * W + 0.02 * len * w * Math.sin(8 * x + ph);
      _hdVert(P, _hdAdd(at, _hdAdd(_hdAdd(_hdMul(dir, g), _hdMul(up, -len * (1 - Math.cos(a)) / D)), _hdAdd(_hdMul(side, w * W), _hdMul(n, lift)))), [tint[0] * v, tint[1] * v, tint[2] * v], net == null ? 9 : 1.42, net == null ? 0 : Math.max(0, Math.min(1.45, net)));
    };
    if (!B.whole()) {
      const b = P.pos.length / 3;
      put(0, 0, 0, 0.95); put(0.2, -1, 0, 1); put(0.2, 1, 0, 1); put(1, 0, 0, 1);
      P.idx.push(b, b + 1, b + 2, b + 1, b + 3, b + 2);
      return;
    }
    // Between two teeth the edge comes in, nearer the lower of them.
    const notch = (a, z) => [(a[0] + 0.36 * (z[0] - a[0])) * 0.885 + 0.115 * 0.35, (a[1] + 0.36 * (z[1] - a[1])) * 0.885, 1.05], rib = (m) => [m, 0, 0.5], tooth = (i, v) => [TEETH[i][0], TEETH[i][1], v];
    const half2 = (a, z) => [(a[0] + z[0]) * 0.52, (a[1] + z[1]) * 0.52, 0.6];
    for (const s of [-1, 1]) {
      const cell = (C, puff, from, to) => {
        const b = P.pos.length / 3, m = C.length, c = [0, 0], run = _hdUnit([to[0] - from, to[1] * half, 0]), net = (q) => 0.1 + 2.3 * ((q[0] - from) * run[0] + q[1] * half * run[1]);
        for (const q of C) { c[0] += q[0] / m; c[1] += q[1] / m; }
        put(c[0], s * c[1], puff, 1.14, net(c));
        for (const q of C) put(q[0], s * q[1], 0, q[2], net(q));
        for (let j = 0; j < m; j++) { const p = b + 1 + j, q = b + 1 + (j + 1) % m; if (s > 0) P.idx.push(b, q, p); else P.idx.push(b, p, q); }
      };
      cell([rib(0), tooth(0, 0.95), notch(TEETH[0], TEETH[1]), tooth(1, 0.85)], T.puff * 0.7, 0, TEETH[1]);
      VEINS.forEach(([m, i], v) => {
        const z = VEINS[v + 1], a = rib(m), A = tooth(i, 0.85), edge = [A, notch(TEETH[i], TEETH[i + 1]), tooth(i + 1, 1), notch(TEETH[i + 1], TEETH[i + 2]), tooth(i + 2, z ? 0.85 : 1)];
        if (o.small) { cell([a].concat(edge, z && z[0] > m ? [rib(z[0])] : []), T.puff * 1.2, m, TEETH[i + 1]); return; }
        const pa = half2(a, A), pz = z ? half2(rib(z[0]), TEETH[i + 2]) : rib(0.75);
        cell(z && z[0] > m ? [a, pa, pz, rib(z[0])] : [a, pa, pz], T.puff * 0.8, m, TEETH[i + 1]);
        cell([pa].concat(edge, [pz]), T.puff, m, TEETH[i + 1]);
      });
    }
  }
  // A leaf from the joint `at`: its stalk sets out along `t`, and from its end the
  // blade hangs toward `az`. `L`: a row of T.leaf; `z` the plant's scale.
  function leaf(B, at, t, az, L, z, tint, o, rnd) {
    const C = colours(), whole = B.whole(), v = 0.88 + 0.24 * rnd(), len = L[1] * z * (0.9 + 0.2 * rnd()), long = len * L[3], c = [tint[0] * v, tint[1] * v, tint[2] * v];
    const pts = handPath(at, t, handDir(az, 0.1), long, B.n(2, 1), 1), e = handAlong(pts, 1), r = Math.max(0.0007, 0.011 * len);
    handTube(B.leaf, pts, (k) => r * (1.1 - 0.3 * k), 3, [c[0] * 1.45, c[1] * 1.12, c[2] * 0.95]);
    if (whole && !o.small) for (let j = 0; j < 3; j++) {
      const q = handAlong(pts, (j + rnd()) / 3), f = handRing(q.dir, j * 2.4, 1.3);
      handSliver(B.pig, _hdAdd(q.at, _hdMul(f.r, r * 0.8)), f.t, q.dir, 0.0013 + 0.0009 * rnd(), 0.0003, 0, handLit(handMix(C.ridge[1], C.hair, 0.4), 0.4), handLit(C.hair, 0.6));
    }
    const dir = handDir(az + 0.3 * (rnd() - 0.5), -(L[4] + 0.5 * (rnd() - 0.5) * Math.min(1, 2 * L[4]))), up = _hdTurn(_hdUnit(_hdSub([0, 1, 0], _hdMul(dir, dir[1]))), dir, 0.7 * (rnd() - 0.5));
    blade(B, e.at, dir, up, len, L[2] * (0.92 + 0.16 * rnd()), c, { droop: o.droop == null ? 0.35 + 0.6 * rnd() : o.droop, fold: o.fold == null ? 0.25 * (rnd() - 0.75) : o.fold, ph: 6 * rnd(), small: o.small });
  }

  // ── a string ──────────────────────────────────────────────────────────────
  // A bead: an octahedron turned any way, `f` a frame to turn it by.
  function bead(P, c, r, f, col) {
    const at = P.pos.length / 3, w = _hdCross(f.t, f.n), k = handLit(col, 0.7), k0 = handLit(_hdMul(col, 0.9), 0.7);
    for (const [d, m, e] of [[f.t, 1, k], [f.n, 1, k], [w, 1, k], [f.n, -1, k], [w, -1, k], [f.t, -1, k0]]) _hdVert(P, _hdAdd(c, _hdMul(d, m * r)), e, 9, 0);
    for (let i = 0; i < 4; i++) { const p = at + 1 + i, q = at + 1 + (i + 1) % 4; P.idx.push(at, p, q, at + 5, q, p); }
  }
  // A forked string from `at`, out along `d0`, `len` long. `hang` 0 stands out, 1
  // hangs straight down; `as` what is set along it: 'bead', 'seed', 'ripe' or 'dry'.
  function string(B, at, d0, len, hang, as, rnd) {
    const P = B.pig, C = colours(), way = _hdUnit([d0[0], 0, d0[2]]), hue = C[as], rope = as === 'seed' || as === 'ripe', fall = _hdUnit(_hdAdd(_hdMul(way, 0.1 + 0.9 * (1 - hang)), [0, 0.3 - 1.5 * hang, 0])), thread = rope ? handLit(_hdMul(handMix(hue[0], hue[1], 0.4), 0.78), 0.35) : handLit(as === 'dry' ? hue[0] : C.line, 0.3), soon = rope ? 0.2 : 0.95 - 0.6 * hang;
    // Its thread, a flat one. In seed it is the dark inside of a rope: 4 mm broad, and turning.
    const line = (a, d, e, l, n) => {
      const pts = handPath(a, d, e, l, n, soon), s = _hdUnit(_hdCross(d, [0.3, 1, 0.2])), b = P.pos.length / 3, turn = rope ? 6 * rnd() : 0;
      pts.forEach((q, i) => {
        const w = _hdMul(rope ? _hdTurn(s, d, turn + 1.1 * i) : s, rope ? [0.0008, 0.0021, 0.0021, 0.0012][Math.round(3 * i / n)] : 0.00028);
        _hdVert(P, _hdAdd(q, w), thread, 9, 0); _hdVert(P, _hdSub(q, w), thread, 9, 0);
      });
      for (let i = 0; i < n; i++) { const p = b + 2 * i; P.idx.push(p, p + 1, p + 2, p + 1, p + 3, p + 2); }
      return pts;
    };
    const main = line(at, d0, fall, len, 3), arms = [[main, len, 0.16]], forks = as === 'dry' ? 1 : 3;
    for (let j = 0; j < forks; j++) {
      const q = handAlong(main, 0.16 + 0.55 * (j + 0.5 * rnd()) / forks), d = _hdUnit(_hdTurn(q.dir, _hdTurn(_hdPerp(q.dir), q.dir, j * 2.6 + 2 * rnd()), 0.55 + 0.45 * rnd())), l = len * (as === 'bead' ? 0.42 - 0.18 * j / forks : 0.52 - 0.3 * j / forks) * (0.8 + 0.4 * rnd());
      arms.push([line(q.at, d, _hdUnit(_hdLerp(d, fall, rope ? 0.92 : 0.35 + 0.4 * hang)), l, 2), l, 0.1]);
    }
    for (const [pts, l, k0] of arms) {
      const m = Math.max(1, Math.round(l * (1 - k0) / (as === 'bead' ? 0.0025 : as === 'dry' ? 0.016 : 0.0033)));
      for (let i = 0; i < m; i++) {
        const q = handAlong(pts, k0 + (1 - k0) * (i + 0.5 + 0.7 * (rnd() - 0.5)) / m), f = handRing(q.dir, i * 2.4 + 2 * rnd(), 1.2), c = handMix(hue[0], hue[1], rnd());
        if (as === 'bead') { const r = T.bead[0] + (T.bead[1] - T.bead[0]) * rnd(); bead(P, _hdAdd(q.at, _hdMul(f.r, 0.001)), r, handRing(f.t, 6 * rnd(), 0.8), c); continue; }
        for (let e = 0; e < (rope ? 3 : 2); e++) {
          const g = handRing(q.dir, e * 2.1 + i * 1.3 + rnd(), 0.7 + (rope ? 0.85 : 0.7) * rnd()), s = _hdUnit(_hdCross(g.t, q.dir)), z = T.seed[0] * (0.8 + 0.45 * rnd());
          if (!rope) { handKite(P, q.at, g.t, s, z, T.seed[1], 0.55, handLit(_hdMul(c, 0.85), 0.45), handLit(_hdMul(c, 1.08), 0.5)); continue; }
          // In seed a string is a rope of them (176337997): tufts of three corners all
          // round it, turned any way (square to the string they would all be seen edge
          // on), dark where they meet and pale at their ends.
          const w = _hdMul(_hdTurn(s, g.t, 3.1416 * rnd()), T.seed[1] * (0.45 + 0.25 * rnd())), b = P.pos.length / 3;
          _hdVert(P, q.at, handLit(_hdMul(c, 0.66), 0.35), 9, 0);
          _hdVert(P, _hdAdd(q.at, _hdAdd(_hdMul(g.t, z), w)), handLit(_hdMul(c, 1.12), 0.5), 9, 0);
          _hdVert(P, _hdAdd(q.at, _hdSub(_hdMul(g.t, z * 0.75), w)), handLit(_hdMul(c, 1.02), 0.45), 9, 0);
          P.idx.push(b, b + 1, b + 2);
        }
      }
    }
  }

  // ── a stem ────────────────────────────────────────────────────────────────
  // Square: each face a strip with a groove of its own colour down its middle, so
  // that its edges are edges. `r` from its middle to a face, `ref` the way its first
  // face looks. Returns where its four edges run, for the bristles.
  function square(part, pts, ref, r, ridge, groove) {
    const n = pts.length, at = part.pos.length / 3;
    let u = ref;
    for (let i = 0; i < n; i++) {
      const t = _hdUnit(_hdSub(pts[Math.min(n - 1, i + 1)], pts[Math.max(0, i - 1)])), k = i / (n - 1), c = ridge(k), d = groove(k), rr = r(k);
      u = _hdUnit(_hdSub(u, _hdMul(t, _hdDot(u, t))));
      const v = _hdCross(t, u), q = (a, b) => _hdAdd(pts[i], _hdAdd(_hdMul(u, a * rr), _hdMul(v, b * rr)));
      for (const [a, b, g, h] of [[1, 1, -1, 1], [-1, 1, -1, -1], [-1, -1, 1, -1], [1, -1, 1, 1]]) {
        _hdVert(part, q(a, b), c, 9, 0); _hdVert(part, q((a + g) * 0.42, (b + h) * 0.42), d, 9, 0); _hdVert(part, q(g, h), c, 9, 0);
      }
    }
    for (let i = 0; i < n - 1; i++) for (let f = 0; f < 4; f++) for (let e = 0; e < 2; e++) { const a = at + i * 12 + f * 3 + e; part.idx.push(a, a + 1, a + 12, a + 1, a + 13, a + 12); }
    return [0, 1, 2, 3].map((f) => {
      const p = pts.map((c, i) => part.pos.slice((at + i * 12 + f * 3) * 3, (at + i * 12 + f * 3) * 3 + 3));
      return { pts: p, out: p.map((q, i) => _hdUnit(_hdSub(q, pts[i]))) };
    });
  }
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
      return { at: q.at, ax: t, side: _hdTurn(j % 2 ? _hdCross(t, s) : s, t, (rnd() - 0.5) * 0.24), k: k };
    });
  }
  // Out from a joint, `lean` radians off the stem toward `r`.
  function off(ax, r, lean) { return _hdAdd(_hdMul(ax, Math.cos(lean)), _hdMul(r, Math.sin(lean))); }

  const GREENS = [[1, 1, 1], [0.92, 0.96, 0.96], [1.08, 1.05, 0.92]];
  const YOUNG = [1.5, 1.32, 0.95];
  // After the tassel: green still, yellow-green, yellow, and brown at last.
  const FADED = [[0.8, 1.0, 0.8], [0.95, 1.08, 0.75], [1.3, 1.22, 0.62], [0.95, 0.8, 0.62]];

  // In spring the viewer turns every leaf a pale lime: a nettle's is deep and greyish
  // then (188390113), so these take that back.
  const SPRING = [[0.56, 0.63, 1.38], [0.5, 0.59, 1.26], [0.64, 0.69, 1.32]];

  // One stem. S: a row of STAGES; O: {at, d0, d1, len, fat, spin, z}.
  function shoot(B, S, O, rnd) {
    const C = colours(), whole = B.whole(), z = O.z, n = Math.round(B.n(S.nodes || T.nodes[0], T.nodes[1])), pts = handPath(O.at, O.d0, O.d1, O.len, B.n(12, 3), 1);
    const ref = handRing(_hdUnit(_hdSub(pts[1], pts[0])), O.spin, 1.571).r, two = (c, k) => handLit(handMix(c[0], c[1], Math.min(1, k * 1.7)), 0.12);
    const c0 = S.bare ? C.bare : S.late ? C.late : C.ridge, c1 = S.bare ? C.bare : S.late ? C.late : C.groove, r = (k) => (T.thick[0] + (T.thick[1] - T.thick[0]) * k) * O.fat * (k > 0.9 ? 1 - 8 * (k - 0.9) : 1);
    if (!whole) handTube(B.pig, pts, r, 3, (k) => two(c0, k));
    else {
      const edges = square(B.pig, pts, ref, r, (k) => two(c0, k), (k) => (S.bare ? handLit(_hdMul(handMix(c1[0], c1[1], k), 0.8), 0.1) : two(c1, k * 0.8)));
      for (let j = 0; j < T.hairs * (S.bare ? 0 : 1); j++) {
        const e = edges[j % 4], k = (j + rnd()) / T.hairs, q = handAlong(e.pts, k), w = e.out[Math.round(k * (e.out.length - 1))];
        handSliver(B.pig, q.at, _hdUnit(_hdAdd(w, _hdMul(q.dir, 0.5 * (rnd() - 0.6)))), q.dir, 0.0016 + 0.0013 * rnd(), 0.00058, 0, handLit(handMix(C.ridge[1], C.hair, 0.4), 0.4), handLit(C.hair, 0.6));
      }
    }
    const ks = [], [many, long, hang, as] = S.strings || [0], first = n - (whole ? many : 0);
    for (let j = 0; j < n; j++) ks.push(T.low + (0.955 - T.low) * (1 - Math.pow(1 - j / (n - 1), S.strings ? 1.35 : 1.2)));
    if (!whole && many && !S.bare) {
      const a = handAlong(pts, 0.66), h = O.len * 0.34, wide = 0.012 + 0.2 * long * hang;
      handLathe(B.pig, a.at, a.dir, [[0, 0.004], [h * 0.2, wide], [h * 0.8, wide * 0.6], [h, 0.002]], 4, () => handLit(handMix(C[as][0], C[as][1], 0.5), 0.4));
    }
    joints(pts, ref, ks, rnd).forEach((q, j) => {
      const u = (j - first) / Math.max(1, n - 1 - first), L = by(q.k).slice();
      if (S.fine && u > 0) { L[1] *= 0.85 - 0.45 * u; L[4] += 0.35; }
      for (const s of [1, -1]) {
        const w = _hdMul(q.side, s), az = Math.atan2(w[2], w[0]);
        if (!S.bare && j >= (whole ? S.shed || 0 : 0)) {
          const tint = S.tints ? S.tints[Math.floor(rnd() * S.tints.length)] : _hdLerp((S.spring ? SPRING : GREENS)[Math.floor(rnd() * 3)], S.spring ? [1, 0.92, 0.9] : YOUNG, Math.max(0, (q.k - 0.72) / 0.28) * (S.fine ? 1.1 : 0.9));
          leaf(B, q.at, off(q.ax, w, 0.95 - 0.2 * q.k), az, L, z, tint, { small: L[1] < 0.08 }, rnd);
          // Here and there a small leaf in the angle of a large one.
          if (whole && q.k > 0.12 && q.k < 0.72 && rnd() < 0.1) leaf(B, q.at, off(q.ax, _hdTurn(w, q.ax, 0.5), 0.6), az + 0.5, [0, 0.036, 0.28, 0.3, 0.1], z, S.tints ? tint : [1.2, 1.15, 0.9], { small: true, droop: 0.3 }, rnd);
        }
        if (u < 0 || !whole || !many) continue;
        // A string each side of the leaf's stalk, some wanting, shorter toward the top.
        for (const e of [-1, 1]) {
          if (rnd() < (as === 'dry' ? 0.45 : as === 'bead' ? 0.36 : 0.1)) continue;
          const way = _hdTurn(w, q.ax, e * (0.5 + 0.5 * rnd()));
          string(B, _hdAdd(q.at, _hdMul(way, r(q.k) * 0.8)), off(q.ax, way, as === 'bead' ? 0.8 + 0.4 * rnd() : 0.5 + 1.2 * rnd()), long * z * (1 - (as === 'bead' ? 0.35 : 0.4) * u) * (0.75 + 0.45 * rnd()), Math.max(0, Math.min(1, hang + 0.35 * (rnd() - 0.5))), as, rnd);
        }
      }
    });
    // Its tip: small leaves half open, upright, and short strings among them.
    if (!whole || S.bare) return;
    for (let j = 0; j < 2; j++) {
      const tip = handAlong(pts, 0.984 + 0.014 * j);
      for (const s of [0, 3.1416]) {
        const g = handRing(tip.dir, O.spin + 0.8 + s + j * 1.5708, 0.75 - 0.42 * j), k = (S.fine ? 0.6 : 1) * (S.strings ? 1 : 1.5);
        blade(B, tip.at, g.t, g.n, (0.044 - 0.014 * j) * z * k * (0.9 + 0.3 * rnd()), 0.22, S.tints ? S.tints[1] : S.spring ? [1, 0.92, 0.9] : [2.0, 1.75, 1.05], { droop: 0.3, fold: 0.4, small: true });
        if (many) string(B, tip.at, handRing(tip.dir, O.spin + s + j * 1.5708, S.fine ? 1.9 : 1.0).t, long * z * (S.fine ? 0.66 - 0.2 * j : 0.42 - 0.16 * j), hang * (S.fine ? 0.96 : 0.7), as, rnd);
      }
    }
  }
  // A shoot in spring: broad leaves in crossed pairs, close, the top ones upright.
  function sprout(B, at, lean, spin, z, rnd) {
    const C = colours(), up = _hdUnit(_hdAdd([0, 1, 0], _hdMul(lean, 0.15))), tall = 0.15 * z, pts = [at, _hdAdd(at, _hdMul(up, tall))], n = B.n(5, 3);
    handTube(B.pig, pts, 0.0026, B.n(5, 3), handLit(handMix(C.groove[0], C.ridge[0], 0.4), 0.12));
    for (let j = 0; j < n; j++) {
      const k = j / (n - 1), w = handRing(up, spin + j * 1.5708 + 0.3 * (rnd() - 0.5), 1.571).r;
      for (const s of [1, -1]) {
        const d = _hdMul(w, s), tint = _hdLerp([0.6, 0.5, 0.95], [0.95, 0.86, 0.9], k);
        leaf(B, _hdAdd(at, _hdMul(up, tall * (0.2 + 0.8 * k))), off(up, d, 1.0 - 0.7 * k), Math.atan2(d[2], d[0]), [0, 0.036 + 0.026 * Math.sin(3.14 * Math.min(1, k + 0.2)), 0.44 - 0.12 * k, 0.5 - 0.3 * k, 0.35 - 1.3 * k], z, tint, { droop: 0.5 - 0.2 * k, fold: 0.1 + 0.4 * k, small: k > 0.7 }, rnd);
      }
    }
  }

  // ── the plant ─────────────────────────────────────────────────────────────
  // How tall by stage, how many joints; `strings`: at how many joints from the top,
  // how long the lowest, how far they hang, what they carry. `fine`: small arched
  // leaves among them; `shed`: how many of the lowest pairs are gone.
  const STAGES = {
    shoot: {}, leaf: { tall: 0.85, nodes: 10, spring: true }, flower: { tall: 0.92, nodes: 14, strings: [5, 0.034, 0.25, 'bead'] }, full: { tall: 1, strings: [7, 0.05, 0.5, 'bead'], shed: 1 },
    late: { tall: 1.03, strings: [8, 0.11, 0.95, 'seed'], fine: true, shed: 1, late: true }, seed: { tall: 1.03, strings: [8, 0.11, 1, 'ripe'], fine: true, shed: 3, late: true, tints: FADED },
    dry: { tall: 0.98, strings: [4, 0.05, 1, 'dry'], bare: true },
  };
  function build(B, o) {
    const rnd = o.rnd, H = o.H, W = o.W, S = STAGES[o.stage] || STAGES.leaf, z = Math.min(1.1, H / T.tall), ns = B.n(T.stems[o.v ? 1 : 0], T.stems[2]);
    for (let i = 0; i < ns; i++) {
      const az = i * 2.39996 + 0.6 * rnd(), out = Math.sqrt((i + 0.25) / ns), at = [Math.cos(az) * W * T.out * out, 0, Math.sin(az) * W * T.out * out];
      if (o.stage === 'shoot') { sprout(B, at, [Math.cos(az), 0, Math.sin(az)], az, z * (0.75 + 0.4 * rnd()), rnd); continue; }
      const d0 = handDir(az, 1.571 - T.lean * out - 0.03 * rnd()), tall = H * (S.tall || 1) * (1 - T.short * ((i * 0.618034 + 0.05) % 1)) * 0.97;
      shoot(B, S, { at: at, d0: d0, d1: _hdUnit(_hdLerp(d0, [Math.cos(az + 2) * 0.08, 1, Math.sin(az + 2) * 0.08], 0.6)), len: tall, fat: B.whole() ? 0.85 + 0.3 * rnd() : 1.4, spin: az + rnd() * 3, z: z }, rnd);
    }
  }

  function stage(p, month) {
    if (typeof diedBack === 'function' && diedBack(p, month)) return 'dry';
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    const start = p.bloom_start || 6, ph = handPhase(month, start, p.bloom_end || 8);
    if (ph < 0) return (start - month + 12) % 12 > 1 ? 'shoot' : 'leaf';
    if (ph < 0.34) return 'flower';
    if (ph < 0.84) return 'full';
    if (ph <= 1) return 'late';
    return 'seed';
  }

  for (const key in KINDS) {
    HAND_MODELS[key] = {
      key: key, variants: 2, leaf: KINDS[key].green, under: ['#8fb07c', 0.4], leafAt: { shoot: '#3f7040', leaf: '#3a7144', seed: '#667f3c', dry: '#8a7a5c' }, stage: stage,
      build: (B, o) => { T = KINDS[key]; build(B, o); },
      rises: { leaf: true }, card: { texel: 0.0025 },
    };
  }
  if (typeof module !== 'undefined') module.exports = { stage: stage, STAGES: STAGES };
})();

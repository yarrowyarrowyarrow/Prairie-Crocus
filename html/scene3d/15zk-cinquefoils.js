// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The cinquefoils and the avens, made by hand (V4.75, F369) ───────────────
//
// The rose family's small five-petalled herbs: one model, a row each (KINDS),
// built on 15j-byhand.js's pen from photographs (iNaturalist photo ids; those
// of a reviewed plant are the owner's own picks).
//
// **Marsh Cinquefoil**, *Comarum palustre*. The owner, on the reference page,
// 21 December 2026: *"The leaves resemble a strawberries but with 5 leaves
// per. The flower needs a lot of work as this is a unique flower."*
//
//   * **the flower** (413535487 the closest, 304969383, 98107768 from the
//     side): the star is its calyx: five or six sepals (413535487 has seven)
//     drawn out to long points, 26 mm from tip to tip, crimson-pink at the
//     foot and paling to a dusty grey-pink at the tip (the owner's clicks
//     #cc5b72 and #d1aeac). Between them as many small dark crimson petals,
//     two thirds as long, each a strap with a blunt end. In the middle a dome
//     of styles, red with a near-black rim (#71212a), and round it twenty
//     crimson stamens, each ending in a black anther. Old ones are laid back
//     past flat;
//   * **the head** (300979340, 409758966): loose, on red-brown forking stalks:
//     five open and seven closed in one, five open and an old one in the
//     other. A closed one, bud or fruit, is a five-ribbed mauve ball, a pale
//     hairy ridge where two sepals meet and five small bractlets standing out
//     at its foot (98107768). In winter five or six of them, grey, on a dark
//     stem (109736113);
//   * **the leaf** (327263462, 232228073, 409758966): five leaflets, now and
//     then seven, spread like fingers from nearly one point (the lower pair a
//     fifth of a leaflet down the stalk), each four or five centimetres long,
//     two fifths as wide, widest past its middle, blunt, toothed from a
//     quarter of the way up; blue-green above and pale beneath;
//   * **the plant**: its stems lie along the ground, red-brown, and turn up.

(function () {
  // What differs between the kinds, each read off its own photographs. Lengths
  // are metres unless a line says "of" something.
  //
  // `leaflet`: teeth a side, how far up they begin (`from`), its width (of its
  // length), where it is widest, its foot, how it closes, how much of its
  // outline is used (`cut`: under 1 leaves a broad end), how deep it is cut
  // between two teeth (of its half width), how far a vein leans forward and a
  // tooth's point leads, how deep it is folded along each vein, how far its
  // halves rise, how far it hangs, how lopsided a side one is.
  const KINDS = {
    'comarum palustre': {
      green: '#5a8a58', under: ['#b9cdb8', 0.5], dry: '#5d5147', stray: 5,
      leaflet: { teeth: 7, from: 0.18, wide: 0.4, peak: 0.6, foot: 0.12, tip: 0.6, cut: 0.95, bite: 0.13, slant: 0.35, lead: 0.3,
                 pleat: 0.03, plain: 1, fold: 0.22, rise: 0.12, hang: [0.05, 0.3], asym: 0.08, edge: [1.12, 0.94, 0.9] },
      // Side leaflets of a leaf, in the order they are added: which way (radians off its middle one), how far back down the stalk
      // and how long (both of the middle one's length).
      fingers: [[0.86, 0.02, 0.96], [-0.86, 0.02, 0.96], [1.82, 0.2, 0.8], [-1.82, 0.2, 0.8], [2.15, 0.44, 0.6], [-2.15, 0.44, 0.6]],
      // Its stems: how many flower and how many do not (whole, its other variant, light), how far out their tops stand (of its width),
      // how much shorter the shortest is, the way they set off (radians above level) and end, how late they turn, how thick.
      stems: [7, 6, 5], shoots: [6, 7, 3], reach: 0.37, short: 0.34, set: 0.1, up: 1.5, turn: 0.36, thick: [0.0019, 0.001], creep: 3,
      // Up a stem: how many leaves, from where to where, the end leaflet's length at the foot and at the top, their stalks' likewise.
      up_: { n: 8, from: 0.12, to: 0.94, len: [0.058, 0.036], stalk: [0.06, 0.012], lean: 0.95 },
      head: { n: [9, 7], wide: 0.052, deep: 0.03, lift: 0.045, forks: 3, bract: 0.019 },
      flower: { R: 0.0135, tilt: 0.75 },
      stem: ['#7d5443', '#979050'], stalk: ['#8d9550', '#a5784e'],
      husk: { rad: 0.0047, bud: 0.55, tall: 1.55, face: '#84485a', ridge: '#b88c96', tip: '#6a2430', bract: '#8a5a4e',
              ripe: ['#6b4a3e', '#a08a78'], dry: ['#5f5854', '#8f8880'] },
    },
  };
  let T = KINDS['comarum palustre'];         // the kind being built
  const _C = {};
  const C = (hex) => _C[hex] || (_C[hex] = handRgb(hex));
  const _W = [1, 1, 1];
  const VEINS = typeof LEAF_VEINS !== 'undefined' ? LEAF_VEINS : 6.5;

  // A line from `a`, setting off along `da`, to `b`: a stalk to where its end is wanted.
  function arc(a, da, b, n) {
    const m = _hdAdd(a, _hdMul(da, _hdLen(_hdSub(b, a)) * 0.5)), out = [];
    for (let i = 0; i <= n; i++) { const t = i / n; out.push(_hdLerp(_hdLerp(a, m, t), _hdLerp(m, b, t), t)); }
    return out;
  }
  // A stem that ends at `to`, having set off from the ground along `d0` and heading `d1` by then.
  function stemTo(to, d0, d1, steps, ease) {
    const p = handPath([0, 0, 0], d0, d1, 1, steps, ease), e = p[steps], len = to[1] / Math.max(0.05, e[1]);
    return p.map((q) => [to[0] + (q[0] - e[0]) * len, q[1] * len + 0.002, to[2] + (q[2] - e[2]) * len]);
  }
  function square(up, d) { return _hdUnit(_hdSub(up, _hdMul(d, _hdDot(up, d)))); }

  // A leaf's own green, `k` of the way up its stem: deeper and bluer low down,
  // fresher and yellower at the top, and no two alike.
  function green(k, q) {
    const s = 0.8 + 0.12 * k + 0.2 * q(), y = 0.1 * (k - 0.5) + 0.14 * (q() - 0.5);
    return [s * (1 + 1.2 * y), s * (1 + 0.2 * y), s * (1 - y)];
  }

  // ── the leaf ────────────────────────────────────────────────────────────────
  // A leaflet, toothed or cut: from `at` along `dir`, its face to `up`. Its
  // rows are its teeth and the notches between them, each tooth at the end of
  // a vein, the blade folded along the veins; 01c-leaves.js draws the veins,
  // by where each vertex says it is on the blade, and each falls in its fold.
  // o: {side (-1 and 1 for a side one), shade (a number or a tint), flat, dead (its colour, withered), rnd}.
  function leaflet(B, at, dir, up, len, o) {
    const L = o.L || T.leaflet, dead = o.dead && C(o.dead), part = dead ? B.pig : B.leaf, side = _hdUnit(_hdCross(up, dir)), base = part.pos.length / 3, whole = B.whole();
    const n = whole ? o.teeth || L.teeth : 1, rows = 2 * n + 1, hw = len * L.wide * (dead ? 0.3 : 0.5), out = handOutline(L.peak, L.foot, L.tip, 0.9), rnd = o.rnd;
    const hang = o.flat ? 0 : (L.hang[0] + L.hang[1] * rnd()) * (dead ? 2 : 1), fold = dead ? 0.9 : L.fold * (o.flat ? 0.3 : 0.6 + 0.8 * rnd()), per = (n > 7 ? 4 : 2) * VEINS;
    const hue = Array.isArray(o.shade) ? o.shade : [o.shade, o.shade, o.shade];
    for (let i = 0; i <= rows; i++) {
      const x = i / rows, end = i === rows, tooth = i % 2, at0 = whole ? Math.max(0, Math.min(1, (x - L.from) / 0.12)) : 0;
      const w0 = end ? 0 : hw * out(x * L.cut) * (tooth ? 1 : 1 - L.bite * at0), fan = whole && !end ? (tooth ? -1 : 1) : 0;
      const v = (0.9 + 0.12 * x) * (1 + 1.6 * L.pleat * fan);
      for (let j = end ? 0 : -1; j <= (end ? 0 : 1); j++) {
        const a = Math.abs(j), w = w0 * (1 + L.asym * (o.side || 0) * j);
        const X = Math.min(len * 1.03, x * len + a * (L.slant * w + at0 * (tooth ? 1 : -0.4) * L.lead * len / n)), xn = X / len;
        const Z = (fold + fan * L.pleat) * a * w + len * ((o.flat ? 0.05 : L.rise) * xn - hang * xn * xn);
        const p = _hdAdd(at, _hdAdd(_hdMul(dir, X), _hdAdd(_hdMul(side, j * w), _hdMul(up, Z)))), e = a && L.edge ? L.edge : _W;
        p[1] = Math.max(0.002, p[1]);
        if (dead) { _hdVert(part, p, handLit(_hdMul(dead, v * hue[1] * (a ? 0.85 : 1.15)), 0.25), 9, 0); continue; }
        _hdVert(part, p, [hue[0] * v * 0.97 * e[0], hue[1] * v * e[1], hue[2] * v * 0.9 * e[2]], j, L.plain ? 0.38 * a : Math.min(1.48, (whole ? i / per : x * 0.8) + 0.38 * a));
      }
    }
    for (let i = 0; i < rows; i++) {
      const a = base + i * 3, e = a + 3;
      if (i === rows - 1) { part.idx.push(a, e, a + 1, a + 1, e, a + 2); continue; }
      for (let j = 0; j < 2; j++) part.idx.push(a + j, e + j, a + j + 1, a + j + 1, e + j, e + j + 1);
    }
  }

  // A leaf whose leaflets spread like fingers: its stalk from `at` along
  // `dir`, `many` leaflets round its end, the blade facing up and out.
  // o: {len, stalk, many, be (how far above level the blade is held), shade, flat, rnd}.
  function fingers(B, at, dir, o) {
    const rnd = o.rnd, az = Math.atan2(dir[2], dir[0]) + (rnd() - 0.5) * 0.6, ax = handDir(az, o.be);
    const pts = handPath(at, dir, ax, o.stalk, B.n(3, 1), 1.1), e = pts[pts.length - 1];
    handTube(B.pig, pts, T.stalkThick || 0.00075, B.n(4, 3), (k) => handLit(o.dead ? C(o.dead) : handMix(C(T.stalk[1]), C(T.stalk[0]), k), 0.15));
    const up = _hdTurn(handDir(az, o.be + 1.571), ax, (rnd() - 0.5) * 0.7);
    leaflet(B, e, ax, up, o.len, { side: 0, shade: o.shade, teeth: o.teeth, flat: o.flat, dead: o.dead, rnd: rnd });
    for (let k = 0; k < o.many - 1; k++) {
      const F = T.fingers[k], tilt = o.flat ? 0 : (rnd() - 0.35) * 0.35;
      const d = _hdUnit(_hdAdd(_hdTurn(ax, up, F[0] * (0.92 + 0.16 * rnd())), _hdMul(up, tilt)));
      leaflet(B, _hdSub(e, _hdMul(ax, F[1] * o.len)), d, square(up, d), o.len * F[2] * (0.92 + 0.16 * rnd()),
              { side: F[0] > 0 ? -1 : 1, shade: _hdMul(o.shade, 0.94 + 0.12 * rnd()), teeth: o.teeth, flat: o.flat, dead: o.dead, rnd: rnd });
    }
  }

  // ── the flower ──────────────────────────────────────────────────────────────
  // Two triangles from `a` to `b`, `wa` and `wb` wide: a thread too fine to be round.
  function strip(part, a, b, side, wa, wb, ca, cb) {
    const at = part.pos.length / 3;
    for (const [p, w, c] of [[a, wa, ca], [b, wb, cb]]) for (const e of [-0.5, 0.5]) _hdVert(part, _hdAdd(p, _hdMul(side, w * e)), c, 9, 0);
    part.idx.push(at, at + 2, at + 1, at + 1, at + 2, at + 3);
  }
  // The marsh cinquefoil's at `o`, facing `ax`, `R` from its middle to a tip.
  // `old` 0 to 1: how far its star is laid back.
  function star(B, o, ax, R, old, rnd) {
    const q = rnd(), n = q < 0.1 ? 7 : q < 0.42 ? 6 : 5, spin = rnd() * 6.283, step = 6.2832 / n, P = B.pig, whole = B.whole();
    const foot = C('#8f2a42'), mid = C('#b34a63'), tip = C('#c2838a'), hair = C('#d0aaa8'), b0 = C('#7c464a'), b1 = C('#a68a80');
    const sepal = handOutline(0.38, 0.72, 1.05, 1), pale = 0.3 + 0.7 * rnd();
    for (let k = 0; k < n; k++) {
      const lean = 1.32 + 0.75 * old + 0.3 * (rnd() - 0.5), f = handRing(ax, spin + k * step + 0.16 * (rnd() - 0.5), lean), tw = (rnd() - 0.5) * 1.3;
      const turn = (rnd() - 0.45) * 1.0, m0 = rnd() * 6.283, m1 = rnd() * 6.283;
      handSheet(P, _hdAdd(o, _hdMul(f.r, R * 0.14)), f.t, f.n, {
        len: R * (0.86 + 0.12 * rnd()), wid: R * (n > 5 ? 0.4 : 0.46), rows: B.n(6, 2), cols: B.n(4, 1), profile: sepal,
        bend: (x) => 0.12 * (1 - x) - turn * x * x, cup: 0.5, twist: (x) => tw * x * x,
        // Dusty and mottled: rose at the foot, a grey bloom of hair over the tip and along the edges.
        col: (x, u) => {
          const c = x < 0.3 ? handMix(foot, mid, x / 0.3) : handMix(mid, tip, pale * (x - 0.3) / 0.6), a = Math.abs(u);
          const v = 1 + 0.16 * Math.sin(9 * x + 4 * u + m0) + 0.12 * Math.sin(19 * x - 6 * u + m1);
          return handLit(_hdMul(handMix(c, hair, pale * a * a * Math.min(0.8, x * 1.2)), v), 0.5);
        },
        back: (x, u) => handMix(b0, b1, Math.min(1, x + 0.35 * Math.abs(u))) });
      if (!whole) continue;
      // A petal between each two, a small strap with a blunt end; and under it a bractlet.
      const g = handRing(ax, spin + (k + 0.5) * step + 0.12 * (rnd() - 0.5), 1.15 + 0.3 * rnd()), wide = handOutline(0.66, 0.4, 0.6, 1.2);
      handSheet(P, _hdAdd(o, _hdAdd(_hdMul(g.r, R * 0.2), _hdMul(ax, R * 0.03))), g.t, g.n, {
        len: R * (0.4 + 0.1 * rnd()), wid: R * 0.2, rows: 4, cols: 1, profile: (x) => wide(x * 0.95), bend: [0.15, -0.6 - 0.5 * rnd()], cup: 0.4,
        col: (x) => handLit(handMix(C('#6d1a33'), C('#a02f4c'), x), 0.6) });
      const h = handRing(ax, spin + (k + 0.5) * step, 1.75);
      handSheet(P, o, h.t, h.n, { len: R * 0.36, wid: R * 0.09, rows: 2, cols: 1, profile: handOutline(0.3, 0.7, 1.4, 1), bend: [0, 0.4],
                                  col: () => handLit(C('#8a5a4e'), 0.3) });
    }
    // The dome of styles: near black between them and at its rim, each a small point, redder toward the middle.
    const r = R * 0.27, h = R * 0.2, rim = C('#2f0d14'), red = C('#a8364a');
    handLathe(P, _hdAdd(o, _hdMul(ax, R * 0.02)), ax, [[0, r], [h * 0.6, r * 0.8], [h, 0]], B.n(8, 5), () => handLit(whole ? rim : handMix(rim, red, 0.35), 0.1));
    if (!whole) return;
    for (let i = 0; i < 34; i++) {
      const v = Math.sqrt((i + 0.4) / 34), f = handRing(ax, i * 2.39996, v * 1.25);
      const at = _hdAdd(o, _hdAdd(_hdMul(ax, R * 0.02 + h * (1 - 0.75 * v * v) + R * 0.055), _hdMul(f.r, r * v * 1.04)));
      handStar(P, at, f.t, i, 4, [R * 0.04, -R * 0.09], null, handLit(handMix(red, C('#5c1524'), v * v), 0.2), handLit(rim, 0.1));
    }
    // Twenty stamens: crimson threads out over the petals and up a little, each with its black anther.
    for (let i = 0; i < 20; i++) {
      const f = handRing(ax, spin + i * 0.31416 + 0.14 * (rnd() - 0.5), (i % 2 ? 0.8 : 1.15) + 0.3 * rnd()), l = R * (0.3 + 0.2 * rnd());
      const a = _hdAdd(o, _hdAdd(_hdMul(f.r, R * 0.25), _hdMul(ax, R * 0.05))), e = _hdAdd(a, _hdMul(f.t, l)), side = _hdUnit(_hdCross(f.t, ax));
      strip(P, a, e, side, R * 0.046, R * 0.032, handLit(C('#7a1b34'), 0.25), handLit(C('#a2314f'), 0.25));
      handPod(P, _hdSub(e, _hdMul(f.r, R * 0.02)), _hdUnit(_hdAdd(f.r, _hdMul(ax, 0.35))), R * 0.085, R * 0.03, 0.5, handLit(C('#2a1b22'), 0.05), handLit(C('#33232a'), 0.05), handLit(C('#5d4a44'), 0.05));
    }
  }

  // A calyx closed over what is in it, from `o` along `ax`, `rad` through:
  // five sepals edge to edge, a pale ridge where two meet, their points
  // together above; five bractlets standing out at its foot. `c`: [its faces,
  // its ridges]; `open`: its points come apart (dry, in winter).
  function husk(B, o, ax, rad, c, open, rnd) {
    const K = T.husk, P = B.pig, n = B.n(10, 5), U = _hdPerp(ax), V = _hdCross(ax, U), spin = rnd() * 6.283, base = P.pos.length / 3;
    const prof = open ? [[0, 0.3], [0.2, 0.82], [0.48, 1], [0.76, 0.86], [0.94, 0.62]] : [[0, 0.3], [0.17, 0.8], [0.42, 1], [0.68, 0.86], [0.88, 0.42], [1.08, 0]];
    prof.forEach((q, i) => {
      for (let j = 0; j < n; j++) {
        const a = spin + j / n * 6.2832, edge = n > 5 ? 1 - j % 2 : 0.5, r = rad * q[1] * (0.89 + 0.18 * edge), k = i / (prof.length - 1);
        const col = handMix(handMix(c[0], c[1], edge * 0.8), C(K.tip), n > 5 ? (1 - edge) * Math.max(0, k - 0.6) * 1.2 : 0);
        _hdVert(P, _hdAdd(o, _hdAdd(_hdMul(ax, rad * K.tall * q[0]), _hdAdd(_hdMul(U, Math.cos(a) * r), _hdMul(V, Math.sin(a) * r)))), handLit(col, 0.2), 9, 0);
      }
    });
    for (let i = 0; i < prof.length - 1; i++) {
      for (let j = 0; j < n; j++) {
        const a = base + i * n + j, b = base + i * n + (j + 1) % n;
        P.idx.push(a, b, a + n, b, b + n, a + n);
      }
    }
    if (!B.whole()) return;
    for (let k = 0; k < 5; k++) {
      const f = handRing(ax, spin + k * 1.2566, 0.95 + 0.5 * rnd());
      handSheet(P, _hdAdd(o, _hdMul(f.r, rad * 0.4)), f.t, f.n, { len: rad * (0.85 + 0.3 * rnd()), wid: rad * 0.24, rows: 2, cols: 1, profile: handOutline(0.3, 0.7, 1.4, 1),
        bend: [0, 0.5], col: (x) => handLit(open ? c[0] : handMix(C(K.bract), C(K.tip), x), 0.3) });
      if (!open) continue;
      const g = handRing(ax, spin + (k + 0.5) * 1.2566, 0.35 + 0.8 * rnd());
      handSheet(P, _hdAdd(o, _hdAdd(_hdMul(ax, rad * K.tall * 0.9), _hdMul(g.r, rad * 0.62))), g.t, g.n, { len: rad * 0.7, wid: rad * 0.5, rows: 2, cols: 1,
        profile: (x) => 1 - 0.95 * x, bend: [0, -0.8], col: () => handLit(c[1], 0.3) });
    }
  }

  // ── a head ──────────────────────────────────────────────────────────────────
  // `n` flowers over the end of a stem, each set where it stands and its stalk
  // run back to one of a few forks. The first is the middle one and the oldest.
  function spray(B, pts, n, S, i, dry, rnd) {
    const D = T.head, end = handAlong(pts, 1), up = _hdUnit(_hdLerp(end.dir, [0, 1, 0], 0.6)), U = _hdPerp(up), V = _hdCross(up, U);
    const spin = rnd() * 6.283, forks = [], tall = S.tall < 1 ? 0.6 : 1;
    const way = (a) => _hdAdd(_hdMul(U, Math.cos(a)), _hdMul(V, Math.sin(a)));
    const col = (k) => handLit(dry ? C('#5b4a40') : handMix(C(T.stem[1]), C(T.stalk[1]), k), 0.15);
    for (let j = 0; j < D.forks; j++) {
      const w = way(spin + (j + 0.5) * 6.2832 / D.forks), at = _hdAdd(end.at, _hdMul(_hdAdd(_hdMul(up, D.lift * (0.35 + 0.25 * rnd())), _hdMul(w, D.wide * 0.4)), tall));
      const line = arc(end.at, _hdUnit(_hdAdd(up, _hdMul(w, 0.5))), at, B.n(3, 1));
      handTube(B.pig, line, T.thick[1] * 0.75, B.n(4, 3), col(0.3), 1);
      forks.push([at, _hdUnit(_hdSub(at, line[line.length - 2]))]);
      if (!dry && B.whole() && D.bract) fingers(B, at, _hdUnit(_hdAdd(w, _hdMul(up, 0.5))), { len: D.bract * (0.8 + 0.5 * rnd()), stalk: 0.003, many: 3, be: 0.35, shade: green(1, rnd), teeth: 4, rnd: rnd });
    }
    for (let k = 0; k < n; k++) {
      const what = S.what(k / Math.max(1, n - 1), i, k);
      if (!what) continue;
      const r = D.wide * Math.sqrt((k + 0.25) / n), a = spin + k * 2.39996, w = way(a), part = ((a - spin) % 6.2832) / 6.2832;
      const p = _hdAdd(end.at, _hdMul(_hdAdd(_hdMul(w, r), _hdMul(up, D.lift + D.deep * (0.6 - 1.2 * (r / D.wide) * (r / D.wide) + 0.7 * (rnd() - 0.5)))), tall));
      const from = k ? forks[Math.floor(part * D.forks)] : [end.at, up];
      const line = arc(from[0], from[1], p, B.n(4, 1)), g = _hdUnit(_hdSub(p, line[line.length - 2]));
      handTube(B.pig, line, T.thick[1] * 0.55, B.n(4, 3), col);
      const face = _hdUnit(_hdAdd(_hdMul(g, 0.35), _hdAdd(_hdMul(w, T.flower.tilt * (0.7 + 0.8 * rnd())), _hdMul(up, 0.5))));
      hold(B, what, p, g, face, rnd);
    }
  }
  // What a stalk carries at its end `p`, having come along `g`; an open flower turns to `face`.
  function hold(B, what, p, g, face, rnd) {
    const K = T.husk;
    if (what === 'open' || what === 'old') return star(B, p, face, T.flower.R * (0.9 + 0.2 * rnd()) * B.n(1, 1.15), what === 'old' ? 0.6 + 0.4 * rnd() : 0.25 * rnd(), rnd);
    const size = what === 'bud' ? K.bud + 0.2 * rnd() : 0.88 + 0.24 * rnd(), ripe = what === 'ripe' ? K.ripe : what === 'dry' ? K.dry : [K.face, K.ridge];
    husk(B, p, what === 'bud' ? g : _hdUnit(_hdLerp(g, face, 0.5)), K.rad * size, [C(ripe[0]), C(ripe[1])], what === 'dry', rnd);
  }

  // ── the plant, by stage ─────────────────────────────────────────────────────
  // `tall`: how tall its stems stand, of what they will; `what`: what a head
  // carries at a place, 0 its oldest flower and 1 its youngest.
  const STAGES = {
    leaf:   { tall: 0.8, leaves: 1 },
    budded: { tall: 0.9, leaves: 1, what: () => 'bud' },
    flower: { tall: 1, leaves: 1, what: (a, i, k) => (k === 0 ? (i % 2 ? 'old' : 'shut') : a > 0.8 ? 'bud' : k % 3 === 2 ? 'shut' : 'open') },
    late:   { tall: 1, leaves: 1, what: (a, i, k) => (a > 0.75 ? 'open' : k % 4 === 1 ? 'old' : 'shut') },
    seed:   { tall: 1, leaves: 1, what: () => 'ripe' },
    dry:    { tall: 0.92, leaves: 0.3, lie: 1, what: (a, i, k) => ((i + k) % 3 === 1 ? '' : 'dry') },
  };

  function build(B, o) {
    const rnd = o.rnd, H = o.H, W = o.W, S = STAGES[o.stage] || STAGES.leaf, dry = !!S.lie, v = o.v ? 1 : 0;
    const flowering = B.n(T.stems[v], T.stems[2]), total = flowering + B.n(T.shoots[v], T.shoots[2]), scale = Math.min(1.15, W / 0.6), feet = [];
    for (let i = 0; i < total; i++) {
      const bears = i < flowering, az = i * 2.39996 + 0.4 * rnd(), r = W * T.reach * Math.sqrt((i + 0.35) / total);
      const tall = H * S.tall * (bears ? 1 - T.short * (i / total) * (0.6 + 0.6 * rnd()) : 0.45 + 0.22 * rnd()) - (bears ? T.head.lift + T.head.deep * 0.6 : 0);
      if (dry && !bears) continue;
      const to = [Math.cos(az) * r, Math.max(0.05, tall), Math.sin(az) * r], run = az + (rnd() - 0.5) * T.stray;
      const pts = stemTo(to, handDir(run, T.set + 0.2 * rnd()), handDir(run, T.up), B.n(9, 4), T.turn);
      feet.push(pts[0]);
      handTube(B.pig, pts, (k) => T.thick[0] + (T.thick[1] - T.thick[0]) * k, B.n(5, 3),
               (k) => handLit(dry ? C('#5b4a40') : handMix(C(T.stem[0]), C(T.stem[1]), Math.min(1, k * 1.4)), 0.12));
      const U = T.up_, nl = dry ? 2 : B.n(U.n, 3), a0 = rnd() * 6.283;
      for (let j = 0; j < nl; j++) {
        const last = !bears && j >= nl - 2 ? 1 : 0, k = last ? 1 : U.from + (U.to - U.from) * (nl > 1 ? j / (nl - 1) : 0.5), q = handAlong(pts, k), qj = mulberry32(Math.floor(rnd() * 1e9));
        const len = (U.len[0] + (U.len[1] - U.len[0]) * k) * scale * (0.86 + 0.28 * qj()) * B.n(1, 1.25) * (last ? (j === nl - 1 ? 0.6 : 0.85) : 1), out = handDir(a0 + j * 2.39996, 0.55);
        const f = _hdUnit(_hdAdd(_hdMul(out, Math.sin(U.lean)), _hdMul(q.dir, Math.cos(U.lean) * 0.6)));
        fingers(B, q.at, f, { len: len * (dry ? 0.75 : 1), stalk: (U.stalk[0] + (U.stalk[1] - U.stalk[0]) * k) * scale * (0.8 + 0.4 * qj()), many: k > 0.85 && !last ? 3 : qj() < 0.22 ? 7 : 5,
                              be: dry ? -0.9 : last ? 0.75 : 0.35 - 0.45 * qj(), shade: green(k, qj), teeth: k < 0.5 ? 5 : 0, dead: dry ? T.dry : '', rnd: qj });
      }
      if (i && B.whole() && i <= (T.creep || 0)) {
        // A creeping stem over the ground from this one's foot to an earlier one's.
        const to = feet[Math.floor(i / 2)], a = pts[0], w = [0.02 * (rnd() - 0.5), 0.006, 0.02 * (rnd() - 0.5)];
        handTube(B.pig, [[a[0], 0.003, a[2]], _hdAdd(_hdLerp(a, to, 0.33), w), _hdSub(_hdLerp(a, to, 0.67), [w[0], -0.004, w[2]]), [to[0], 0.003, to[2]]], T.thick[0], 4, handLit(dry ? C('#5b4a40') : C(T.stem[0]), 0.1));
      }
      if (bears && S.what) spray(B, pts, Math.max(3, Math.round((T.head.n[v] - 2 + 4 * rnd()) * (dry ? 0.75 : 1) * B.n(1, 0.6))), S, i, dry, rnd);
    }
  }

  function stage(p, month) {
    if (typeof diedBack === 'function' && diedBack(p, month)) return 'dry';
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    const ph = handPhase(month, p.bloom_start || 6, p.bloom_end || 8);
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

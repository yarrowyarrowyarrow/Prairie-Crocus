// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── Ticklegrass, fowl manna grass and drooping wood-reed, made by hand (V4.88) ──
//
// Three grasses with loose, branching sprays of very small spikelets, on the shared grass kit (`handGrass`, 15zb-grasses.js).
// What tells them apart is the spray, and each has a function of its own. The owner has reviewed none of them. The numbers are
// iNaturalist photo ids; what no photograph settles is called an estimate.
//
//   * **Ticklegrass** (*Agrostis scabra*, `haze`): a tuft of hair-fine blades a fifth of its height under a fan of 66 hair-fine
//     culms that dissolve into one cloud (154761048, 158290209: 35 to 90 of them). A head is about 22 cm by 17 (329026150): at
//     each of eight joints a whorl of long and short hairs, bare for their first half, that fork, fork again, and carry pointed
//     spikelets of 2.2 to 2.7 mm at their very ends only (329026195, 329026276). A hair is 0.15 to 0.3 mm thick. Wine-red
//     in flower with pale points (706478353), the hairs at 25 to 45 degrees; ripe, gold (421399) and spread level.
//   * **Fowl manna grass** (*Glyceria striata*, `strings`): slender culms bent over at the top under a head of 15 to 20 cm
//     (129824, 292415702). One to three threads at each of seven joints, bare for their first half, arch out and hang plumb,
//     each a string of green beads, 12 to 30 to a thread, by twos and threes. A bead is plump, ribbed and blunt, 2.4 to 4 mm
//     long (702575129): round-bodied is what the plant is known by, never a flat diamond. Purple-black by August (688179038,
//     134376158).
//   * **Drooping wood-reed** (*Cinna latifolia*, `tails`): the tall one, with broad thin blades, 11 to 14 mm wide, set level
//     from the culm and hanging from their middle (526660750), each with a torn papery collar at its foot (183561). Its whole
//     soft head hangs over like a hook (301392998, 305095004): threads bare in their inner half, their outer half a silver-green
//     rope of narrow pointed spikelets, 3.5 to 3.8 mm by 0.9, that lie along it one over the next (163043523, 148662324).
//     Buff when ripe (92343378), pale straw in winter (588226065).
//
// Estimates: how many culms the manna grass and the wood-reed have; the ticklegrass's and the manna grass's winter; what share of
// a ripe wood-reed's spikelets has dropped by then.
//
(function () {
  const G = globalThis.handGrass;

  // ── what the three share ──────────────────────────────────────────────────
  // A hair: a ribbon along `pts`, `w0` wide at its foot and `w1` at its end, from colour `c0` to `c1`. It turns `turn`
  // radians a step, so that some of it always faces the eye.
  function hair(B, pts, w0, w1, c0, c1, turn, side) {
    const part = B.pig, at = part.pos.length / 3, n = pts.length;
    for (let i = 0; i < n; i++) {
      const tg = _hdUnit(_hdSub(pts[Math.min(n - 1, i + 1)], pts[Math.max(0, i - 1)])), k = i / (n - 1);
      side = side ? _hdUnit(_hdSub(side, _hdMul(tg, _hdDot(side, tg)))) : _hdPerp(tg);
      const s = _hdMul(turn ? _hdTurn(side, tg, turn * i) : side, (w0 + (w1 - w0) * k) * 0.5), c = handLit(handMix(c0, c1, k), 0.3);
      _hdVert(part, _hdAdd(pts[i], s), c, 9, 0); _hdVert(part, _hdSub(pts[i], s), c, 9, 0);
    }
    for (let i = 0; i < n - 1; i++) { const a = at + i * 2; part.idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); }
  }
  // A glume or a floret's scale, folded along its back: from `o` along `d`, its back to `n`, its edges drawn in behind it by
  // `fold` of its half width. Two triangles, a point at both ends; `round` 1: four, a spindle. `c0` at its foot and `c1` at its
  // tip, which is its back as well; `ce` its edges.
  function husk(part, o, d, n, len, wid, fold, c0, ce, c1, belly, round) {
    const at = part.pos.length / 3, s = _hdUnit(_hdCross(n, d));
    const edge = (k, w, e) => _hdAdd(_hdAdd(o, _hdMul(d, len * k)), _hdSub(_hdMul(s, e * w * wid / 2), _hdMul(n, w * wid / 2 * fold)));
    _hdVert(part, o, c0, 9, 0); _hdVert(part, _hdAdd(o, _hdMul(d, len)), c1, 9, 0);
    for (const e of [1, -1]) {
      const a = part.pos.length / 3;
      if (round) {
        _hdVert(part, edge(belly * 0.5, 0.82, e), ce, 9, 0); _hdVert(part, edge(belly * 1.35, 0.92, e), ce, 9, 0);
        if (e > 0) part.idx.push(at, a + 1, a, at, at + 1, a + 1); else part.idx.push(at, a, a + 1, at, a + 1, at + 1);
      } else {
        _hdVert(part, edge(belly, 1, e), ce, 9, 0);
        if (e > 0) part.idx.push(at, at + 1, a); else part.idx.push(at, a, at + 1);
      }
    }
  }
  const lean = (d, r, a) => _hdUnit(_hdAdd(_hdMul(d, Math.cos(a)), _hdMul(r, Math.sin(a))));

  // The head of the light plant, which nobody sees: it is there to throw the shadow. A head one can see through throws next
  // to none, so this is its axis `ax` and `n` of its branches `reach` long, each a millimetre or so wide, and never a sheet.
  function wisp(B, ax, n, reach, up, rgb, down) {
    G.thread(B, ax, 0.0014, rgb, 0.6);
    for (let b = 0; b < n; b++) {
      const p = handAlong(ax, 0.05 + 0.85 * b / n), t = down || handRing(p.dir, b * 2.39996, up).t;
      G.thread(B, [p.at, _hdAdd(p.at, _hdMul(t, reach * (1 - 0.6 * b / n)))], 0.0011, rgb, 0);
    }
  }

  // ── ticklegrass ───────────────────────────────────────────────────────────
  // The end of a hair, `a` to `a + d * len`: a narrow brush of `n` spikelets lying forward along it, each a lance whose point
  // reaches the foot of the next, and the last at its tip in two glumes. `c`: [foot, edges, tip] of a spikelet; `cc`: the hair.
  function brush(B, a, d, len, n, c, cc, rnd, bare) {
    const T = G.T, S = G.S, part = B.pig, spin = rnd() * 6.283, out = 0.13 + 0.2 * S.open, gap = T.grain.len * 0.95, w0 = T.hair;
    if (!bare) hair(B, [a, _hdAdd(a, _hdMul(d, len))], w0 * 0.8, w0 * 0.6, cc[0], cc[1], 1.1, _hdTurn(_hdPerp(d), d, spin));
    for (let i = 0; i < n; i++) {
      const L = T.grain.len * (0.86 + 0.3 * rnd()), w = T.grain.wid * (0.85 + 0.3 * rnd()) * (1 + 0.2 * S.gape);       // ripe, it gapes a little
      if (!i) {
        const m = _hdTurn(_hdPerp(d), d, spin), g = 0.012 + 0.3 * S.gape * rnd(), o = _hdAdd(a, _hdMul(d, len));
        for (const e of n > 1 ? [1, -1] : [1]) { const q = _hdMul(m, e); husk(part, o, lean(d, q, g), q, L * (e > 0 ? 1 : 0.9), w, 0.6, c[0], c[1], c[2], 0.34); }
        continue;
      }
      const back = len - gap * (i * 0.84 - 0.12 + 0.24 * rnd()), f = handRing(d, spin + i * 2.6, out * (0.5 + rnd()));
      let o = _hdAdd(a, _hdMul(d, Math.max(len * 0.1, back)));
      if (i % 2) {                       // a stalk one can see, a little thicker at its end
        const st = 0.001 + 0.0026 * rnd();
        handSliver(part, _hdSub(o, _hdMul(d, st * 0.6)), f.t, f.n, st, w0 * 0.8, 1, cc[2], cc[2]);
        o = _hdAdd(_hdSub(o, _hdMul(d, st * 0.6)), _hdMul(f.t, st));
      }
      husk(part, o, f.t, _hdTurn(f.n, f.t, rnd() * 6.283), L, w, 0.6, c[0], c[1], c[2], 0.34);
    }
  }
  // The panicle: whorls of straight bare hairs up a fine axis, the longest lowest, each forking past its middle and again
  // near its end.
  function cloud(B, cp, az, rnd, rich, stem) {
    const T = G.T, S = G.S, C = G.colours(), q = handAlong(cp, 1), aged = G.aged, unlike = rnd(), nodes = rich ? T.nodes : 7;
    const len = T.spike * (0.85 + 0.3 * rnd()) * (0.55 + 0.45 * S.grow) * (rich ? 1 : 0.8), many = rich ? 0.8 + 0.4 * rnd() : 0.95;
    const ax = handPath(q.at, q.dir, _hdUnit(_hdAdd(q.dir, _hdMul(handDir(az, -0.2), 0.35 * S.nod * rnd()))), len, 6, 1.3);
    if (!B.whole()) { wisp(B, ax, 6, len * 0.42, 0.15 + S.open, aged(C.h1)); return; }
    // No two heads are quite one colour: some stay purple and some are green-gold from the start. Pale only at the point and,
    // faintly, along the edges.
    const own = handMix(C.h0, C.h1, unlike * unlike * unlike), foot = aged(own), pale = aged(C.h2), side = handMix(foot, pale, 0.3), tip = handMix(foot, pale, 0.75);
    const thin = handMix(C.hair, C.h1, 0.5 * unlike * unlike), thread = S.dry ? C.dry : handMix(thin, C.wire, S.tone);
    const c = [handLit(foot, 0.3), handLit(side, 0.35), handLit(tip, 0.5)], cc = [thread, S.dry ? C.dry : handMix(thread, C.straw, S.tone * 0.4), handLit(foot, 0.3)];
    hair(B, ax, T.thick * 1.7, T.hair, stem, thread, 0.7);
    for (let j = 0; j <= nodes; j++) {
      const k = 1 - Math.pow(1 - j / nodes, 1.6), p = handAlong(ax, k), last = j === nodes, spin = rnd() * 6.283;
      const w = last ? 1 : Math.max(rich ? 2 : 1, Math.round((T.whorl[0] + T.whorl[1] * rnd()) * (1 - 0.45 * k) * many));
      for (let b = 0; b < w; b++) {
        const wide = last ? 0 : 0.1 + (1.35 - 0.6 * k - 0.1 + 0.45 * (rnd() - 0.5)) * S.open;
        const f = handRing(p.dir, spin + b * 6.2832 / w + (rnd() - 0.5) * 0.7, wide);
        const lb = len * (0.46 * Math.pow(1 - k, 0.8) + 0.1) * (b % 2 ? 0.45 + 0.3 * rnd() : 0.8 + 0.35 * rnd());
        const s1 = 0.4 + 0.14 * rnd(), s2 = s1 + 0.17 + 0.08 * rnd(), fork = 0.2 + 0.5 * S.open;
        // The hair itself, turning a little at each fork.
        const t2 = lean(f.t, _hdTurn(_hdPerp(f.t), f.t, rnd() * 6.283), 0.16 * rnd()), p0 = p.at, p1 = _hdAdd(p0, _hdMul(f.t, lb * s1));
        if (!rich) {                     // a poor head: as many hairs, a short string at the end of each and single spikelets at its forks
          const p2 = _hdAdd(p1, _hdMul(t2, lb * (1 - s1)));
          hair(B, [p0, p1, p2], T.hair * 1.1, T.hair * 0.7, cc[0], cc[1], 1, f.n);
          brush(B, p1, t2, lb * (1 - s1), lb > 0.03 ? 3 : 2, c, cc, rnd, true);
          for (let i = 0; i < 3; i++) {
            const at = _hdAdd(p1, _hdMul(t2, lb * 0.2 * i)), g = handRing(t2, spin + b + i * 2.4 + rnd(), fork * (0.7 + 0.6 * rnd()));
            brush(B, at, g.t, lb * (0.3 + 0.14 * rnd() - 0.05 * i), 1, c, cc, rnd);
          }
          continue;
        }
        const p2 = _hdAdd(p1, _hdMul(t2, lb * (s2 - s1))), t3 = lean(t2, _hdTurn(_hdPerp(t2), t2, rnd() * 6.283), 0.2 * rnd()), p3 = _hdAdd(p2, _hdMul(t3, lb * (1 - s2)));
        hair(B, [p0, p1, p2, p3], T.hair * 1.2, T.hair * 0.6, cc[0], cc[1], 0.9, f.n);
        const strung = (l) => Math.max(2, Math.min(5, Math.round(l / T.grain.len * 1.1)));
        brush(B, p2, t3, lb * (1 - s2), strung(lb * (1 - s2)), c, cc, rnd, true);
        const turn = rnd() * 6.283, small = lb < 0.035;
        for (let i = 0; i < (small || rnd() < 0.4 ? 1 : 2); i++) {
          const g = handRing(f.t, turn + i * 3.1416 + (rnd() - 0.5), fork * (0.7 + 0.6 * rnd())), l = lb * (0.3 + 0.16 * rnd());
          brush(B, p1, g.t, l, strung(l), c, cc, rnd);
        }
        if (!small) {
          const l = lb * (0.24 + 0.12 * rnd());
          brush(B, p2, handRing(t2, turn + 1.6 + rnd(), fork * (0.6 + 0.6 * rnd())).t, l, strung(l), c, cc, rnd);
        }
      }
    }
  }
  // The whole plant: a low tuft of hair-fine blades, and straight fine culms fanned out of it, every one about as long as
  // the plant is tall, so that their heads run together into one cloud.
  function haze(B, o) {
    const T = G.T, S = G.S, C = G.colours(), rnd = o.rnd, H = o.H, W = o.W, bl = T.blade, foot = W * T.foot, low = !!S.dry;
    const nb = Math.round(B.n(bl.n, bl.far) * (low ? 0.7 : 1));
    for (let i = 0; i < nb; i++) {
      const u = (i + 0.5) / nb, az = i * 2.39996 + rnd() * 0.5, r = foot * Math.sqrt(u);
      G.blade(B, [Math.cos(az) * r, 0.004, Math.sin(az) * r], az + (rnd() - 0.5) * 0.9, 1.5 - bl.lean * Math.sqrt(u) * (0.5 + 0.7 * rnd()),
              Math.min(bl.len, H * bl.most) * (0.5 + 0.7 * rnd()), bl.arch * (0.4 + rnd()), rnd);
    }
    for (let i = 0; i < (B.whole() ? T.thatch : 0); i++) {
      const az = i * 2.39996 + 2, r = foot * (0.4 + 0.6 * rnd());
      G.blade(B, [Math.cos(az) * r, 0.004, Math.sin(az) * r], az + (rnd() - 0.5), 0.1 + 0.5 * rnd(), bl.len * (0.6 + 0.6 * rnd()), 0.4 * rnd(), rnd, true);
    }
    if (!S.head) return;
    // Every second culm carries a poor head, a third of the hairs: what one sees first is the stems, and there are many.
    const n = B.n(o.v ? T.culms[1] : T.culms[0], T.culms[2]);
    for (let i = 0; i < n; i++) {
      const u = (i + 0.5) / n, az = i * 2.39996 + 1 + rnd() * 0.4, out = T.fan * Math.sqrt(u) * (0.85 + 0.3 * rnd()), rich = i % 2 === 0;
      const long = Math.min(H * (0.8 + 0.2 * rnd()), 0.6 * W / Math.sin(Math.max(0.1, out))) * S.grow, r0 = foot * 0.8 * Math.sqrt(u);
      const way = az + (rnd() - 0.5) * 1.3, dir = handDir(way, 1.5708 - out), a = [Math.cos(az) * r0, 0, Math.sin(az) * r0];
      const gone = low && rnd() < 0.5, snapped = gone ? 0.8 + 0.3 * rnd() : 1;       // the whole head breaks off and blows away
      const cp = handPath(a, handDir(way + (rnd() - 0.5) * 0.4, 1.5708 - out * 0.7), dir, Math.max(0.08, long - T.spike * (rich ? 1 : 0.8)) * snapped, B.n(5, 2), 1);
      // Olive, straw or half and half, on a purple-brown sheath, and one width as far as its first whorl.
      const own = Math.max(0, Math.min(1, S.tone * 1.2 + (rnd() - 0.5) * 1.5)), red = rnd() * rnd();
      const cc = low ? handMix(C.dry, C.sheath, red * 0.4) : handMix(handMix(C.culm, C.straw, own), C.sheath, red), base = handMix(cc, C.sheath, 0.7 * rnd());
      handTube(B.pig, cp, (k) => T.thick * (k < 0.45 ? 1.25 : 1), 3, (k) => handLit(handMix(base, cc, Math.min(1, k * 2.2)), 0.2));
      const from = B.pig.pos.length;
      for (let j = 0; j < (B.whole() ? 2 : 0); j++) {
        const p = handAlong(cp, 0.12 + 0.35 * j + 0.2 * rnd());
        G.blade(B, p.at, az + rnd() * 6.283, Math.asin(Math.min(1, p.dir[1])) - 0.15 - 0.4 * rnd(), H * (0.1 + 0.1 * rnd()), 0.3 + 0.4 * rnd(), rnd);
      }
      if (!gone) cloud(B, cp, az, rnd, rich && !low, cc);
      G.pull(B.pig, from, cp[cp.length - 1], W * 0.77);
    }
  }

  // ── the two that hang over ────────────────────────────────────────────────
  // Their body: a loose clump of leafy stems, each leaning out from its foot and then bowed over, most in its last third, by the
  // weight of its own head. `fan`: how far the outermost leans at its foot (radians); `bend`: how much further its end does.
  function clump(B, o) {
    const T = G.T, S = G.S, C = G.colours(), rnd = o.rnd, H = o.H, W = o.W, bl = T.blade, st = T.stem, foot = W * T.foot, low = !!S.dry, most = Math.min(bl.len, H * bl.most);
    const nb = Math.round(B.n(bl.n, bl.far) * (low ? 0.6 : 1));
    for (let i = 0; i < nb; i++) {
      const u = (i + 0.5) / nb, az = i * 2.39996 + rnd() * 0.5, r = foot * Math.sqrt(u);
      (T.leaf || G.blade)(B, [Math.cos(az) * r, 0.004, Math.sin(az) * r], az + (rnd() - 0.5) * 0.9, (1.5 - bl.lean * Math.sqrt(u) * (0.6 + 0.6 * rnd())) * (low ? 0.75 : 1),
              most * (0.5 + 0.6 * rnd()), bl.arch * (0.4 + rnd()) * (low ? 1.5 : 1), rnd);
    }
    for (let i = 0; i < (B.whole() ? T.thatch : 0); i++) {
      const az = i * 2.39996 + 2, r = foot * (0.4 + 0.6 * rnd());
      if (T.leaf) T.leaf(B, [Math.cos(az) * r, 0.02 + 0.04 * rnd(), Math.sin(az) * r], az + 2 * (rnd() - 0.5), 0.1 + 0.8 * rnd(), most * (0.35 + 0.35 * rnd()), 1 + 1.4 * rnd(), rnd, true);
      else G.blade(B, [Math.cos(az) * r, 0.004, Math.sin(az) * r], az + (rnd() - 0.5), 0.12 + 0.5 * rnd(), most * (0.35 + 0.4 * rnd()), 0.5 * rnd(), rnd, true);
    }
    const heads = S.head ? B.n(o.v ? T.culms[1] : T.culms[0], T.culms[2]) : 0, bare = S.head ? B.n(T.shoots, Math.ceil(T.shoots / 3)) : B.n(T.culms[0], T.culms[2]), n = heads + bare;
    for (let i = 0; i < n; i++) {
      const u = (i + 0.5) / n, az = i * 2.39996 + 1 + (rnd() - 0.5) * 0.7, shoot = Math.floor((i + 1) * bare / n) > Math.floor(i * bare / n);
      const r0 = foot * 0.85 * Math.sqrt(u), a = [Math.cos(az) * r0, 0, Math.sin(az) * r0], way = az + (rnd() - 0.5) * 0.9, bent = T.bend * (0.75 + 0.5 * rnd()) * (shoot ? 0.5 : 0.35 + 0.65 * S.nod);
      // As long as brings its end up to its own height, less where that would carry its head out of the plant's width.
      const up = (H * (T.tall[0] + T.tall[1] * (1 - u) * (0.6 + 0.4 * rnd())) - T.over * T.spike) * (shoot ? 0.5 + 0.2 * rnd() : S.grow);
      let cp = null;
      for (let t = 0, out = T.fan * Math.sqrt(u) * (0.75 + 0.5 * rnd()); t < 6; t++, out *= 0.8) {
        const one = handPath(a, handDir(az, 1.5708 - out), handDir(way, 1.5708 - out - bent), 1, B.n(9, 4), 2.2), end = one[one.length - 1], k = up / Math.max(0.3, end[1]);
        cp = one.map((q) => _hdAdd(a, _hdMul(_hdSub(q, a), k)));
        const e = cp[cp.length - 1];
        if (Math.hypot(e[0], e[2]) < W * 0.76 - T.fling * T.spike) break;
      }
      const cc = S.dry ? C.dry : handMix(C.culm, C.seed, (shoot ? 0.4 : 1) * S.tone * (1 - (T.stays || 0)));
      handTube(B.pig, cp, (k) => T.thick * B.n(1, 2) * (1 - 0.38 * k), B.n(4, 3), handLit(cc, 0.15));
      const nl = B.n(st.n, 2), spin = rnd() * 6.283;
      for (let j = 0; j < nl; j++) {
        const k = 0.1 + (st.to - 0.1) * j / Math.max(1, nl - 1) + st.uneven * (rnd() - 0.5), p = handAlong(cp, k);
        if (B.whole() && (j < 3 || !shoot)) G.jacket(B, cp, Math.max(0.01, k - st.sheath), k, cc);
        if (low && rnd() < 0.4) continue;
        const from = spin + j * 3.1416 + (rnd() - 0.5) * 0.9;
        if (st.paper && B.whole()) for (const e of [0.6, -0.5]) {                          // the papery shreds where the blade leaves
          const f = handRing(p.dir, from + e, 0.1 + 0.25 * rnd());
          handSliver(B.pig, _hdAdd(p.at, _hdMul(f.r, T.thick * 0.8)), f.t, f.n, st.paper * (0.7 + 0.5 * rnd()), 0.0018, 0, handLit(C.margin, 0.5), handLit(C.h2, 0.5));
        }
        (T.leaf || G.blade)(B, p.at, from, Math.asin(Math.max(-1, Math.min(1, p.dir[1]))) - st.out - 0.4 * rnd(),
                Math.min(st.len, H * 0.5) * (1 - 0.35 * k) * (0.7 + 0.5 * rnd()), bl.arch * (0.5 + 0.9 * rnd()) * (low ? 1.6 : 1), rnd);
      }
      if (shoot) continue;
      const from = B.pig.pos.length;
      T.hang(B, cp, way, rnd);
      G.pull(B.pig, from, cp[cp.length - 1], W * 0.77);
    }
  }

  // ── fowl manna grass ──────────────────────────────────────────────────────
  // A bead: a spikelet, one closed egg `L` long from `o` along `d`: a point where it is held, three corners round its belly, three more set
  // between those nearer its end, and a small blunt end. Ten triangles, whose shared corners shade it round. `c`: [foot, belly, the pale
  // edge of a scale, end]; `edges`: how many of its belly's three corners show such an edge. (Three corners are as wide as a round thing,
  // on the whole, when they stand 1.2 of its radius out.)
  function bead(B, o, d, n, L, wid, c, edges) {
    const part = B.pig, s = _hdUnit(_hdCross(n, d)), r = wid * 0.6, at = part.pos.length / 3;
    const pt = (h, a, w, k) => _hdVert(part, _hdAdd(_hdAdd(o, _hdMul(d, L * h)), _hdAdd(_hdMul(n, Math.cos(a) * r * w), _hdMul(s, Math.sin(a) * r * w))), k, 9, 0);
    pt(0, 0, 0, c[0]);
    for (let j = 0; j < 3; j++) pt(0.38, j * 2.0944, 1, j < edges ? c[2] : c[1]);
    for (let j = 0; j < 3; j++) pt(0.86, j * 2.0944 + 1.0472, 0.72, c[3]);
    for (let j = 1; j < 4; j++) { const q = j % 3 + 1; part.idx.push(at, at + j, at + q, at + j, at + j + 3, at + q, at + q, at + j + 3, at + q + 3); }
    part.idx.push(at + 4, at + 6, at + 5);
  }
  // The beads along a string `bp`, `lb` long, from `bare` of the way to its end: left and right by turns, one to every `gap`, each
  // lying a little off the string and reaching well past the foot of the next, so that a string is two or three beads across.
  function beads(B, bp, lb, bare, c, rnd) {
    const g = G.T.grain, S = G.S, n = Math.max(2, Math.round(lb * (1 - bare) / g.gap)), spin = rnd() * 6.283, size = (0.6 + 0.4 * S.grow) * (1 + 0.12 * S.tone);
    for (let i = 0; i < n; i++) {
      if (S.dry && rnd() < 0.7) continue;                    // by winter most have dropped
      const last = i === n - 1, p = handAlong(bp, bare + (1 - bare) * (i + 0.6) / n), f = handRing(p.dir, spin + i * 2.6 + (rnd() - 0.5), last ? 0 : 0.24 + 0.34 * rnd());
      const L = g.len * (0.84 + 0.3 * rnd()) * size, o = _hdAdd(p.at, _hdMul(f.r, last ? 0 : 0.0004 + 0.0007 * rnd()));
      bead(B, o, f.t, _hdTurn(f.n, f.t, rnd() * 6.283), L, L * g.fat * (0.92 + 0.16 * rnd()), c, rnd() < 0.5 ? 1 : 2);
    }
  }
  // The head: the culm's end arches on over, and at every joint one to four threads arch out of it, bare for their first third,
  // and then hang plumb, strung with beads to their ends. The longest are below the middle (129824).
  function strings(B, cp, az, rnd) {
    const T = G.T, S = G.S, C = G.colours(), q = handAlong(cp, 1), unlike = rnd();
    const len = T.spike * (0.85 + 0.3 * rnd()) * (0.5 + 0.5 * S.grow), down = [0.12 * (rnd() - 0.5), -1, 0.12 * (rnd() - 0.5)];
    const el = Math.asin(Math.max(-1, Math.min(1, q.dir[1]))), ax = handPath(q.at, q.dir, handDir(az + (rnd() - 0.5) * 0.5, el - (0.9 + 0.5 * rnd()) * S.nod), len, B.n(8, 4), 1.3);
    // Green, each scale pale at its edge and its tip; ripe, some heads purple-brown and some pinkish cream, their tips white.
    const ripe = handMix(C.h3, C.h4, 0.6 * Math.pow(unlike, 5)), body = S.dry ? C.dry : handMix(handMix(C.h0, C.h1, 0.3 + 0.7 * unlike), ripe, S.tone);
    const pale = S.dry ? _hdMul(C.dry, 1.15) : handMix(C.h2, C.margin, S.tone), stem = S.dry ? C.dry : handMix(C.culm, C.stalk, 0.4 * S.tone);
    const c = [_hdMul(body, 0.7), _hdMul(body, 0.86), handMix(body, pale, 0.34 - 0.08 * S.tone), handMix(body, pale, 0.24 - 0.12 * S.tone)].map((k) => handLit(k, 0.35));
    if (!B.whole()) { wisp(B, ax, 6, len * 0.4, 0, body, down); return; }
    handTube(B.pig, ax, (k) => T.thick * 0.62 * (1 - 0.68 * k), 3, handLit(stem, 0.2));
    const open = 0.15 + 0.85 * S.open, rich = 0.62 + 0.45 * rnd();       // (129824 has some 380 beads, 292415702 300, others 100)
    for (let j = 0; j < T.nodes; j++) {
      const k = j / (T.nodes - 1), last = j === T.nodes - 1, p = handAlong(ax, T.neck + (0.97 - T.neck) * k), w = last ? 1 : Math.max(1, Math.round((k > 0.6 ? 1.4 : 2.1) * rich + rnd() - 0.5));
      const spin = rnd() * 6.283, long = 0.24 + 0.22 * Math.sin(3.1416 * Math.pow(Math.min(1, 0.15 + k * 0.85), 0.75));
      for (let b = 0; b < w; b++) {
        const f = handRing(p.dir, spin + b * 6.2832 / w + (rnd() - 0.5) * 0.8, last ? 0.1 : 0.15 + (0.55 + 0.35 * rnd()) * open);
        const lb = len * long * (b % 2 ? 0.55 + 0.3 * rnd() : 0.8 + 0.35 * rnd()), bare = last ? 0.1 : 0.34 + 0.12 * rnd();
        const fall = _hdAdd(_hdLerp(p.dir, down, S.open), _hdMul(f.r, (0.05 + 0.95 * rnd()) * (0.3 + 0.7 * k) * S.open));      // the upper ones stand out in arcs, only their ends falling (702575129)
        const bp = handPath(p.at, f.t, _hdUnit(fall), lb, 8, 0.7);
        hair(B, bp, 0.0007, 0.0004, stem, stem, 0.45, f.n);
        beads(B, bp, lb, bare, c, rnd);
        // Side strings, two or three beads each, where the beads begin.
        for (let t = 0; t < (lb > 0.045 ? 3 : lb > 0.025 ? 2 : 0); t++) {
          const u = handAlong(bp, bare - 0.05 + 0.4 * (t + rnd()) / 3), g = handRing(u.dir, spin + t * 2.6 + rnd(), 0.4 + 0.3 * rnd()), lt = T.grain.gap * (2.4 + 2.6 * rnd());
          const tp = [u.at, _hdAdd(u.at, _hdMul(_hdUnit(_hdLerp(g.t, u.dir, 0.3)), lt))];
          hair(B, tp, 0.0004, 0.0003, stem, stem, 0.9);
          beads(B, tp, lt, 0.1, c, rnd);
        }
      }
    }
  }

  // ── drooping wood-reed ────────────────────────────────────────────────────
  // Its blade: broad, thin and flat, lance-shaped. It leaves the stem rising, is level by its first third and hangs from its middle on;
  // shorter where it would leave the plant's width, less bent where it would end in the ground. The viewer draws a pale line down a
  // leaf's middle, a third of a blade across from a few metres: its middle is darker by as much, and so it stays one green. `dead`: one of
  // last year's at the foot, narrow, rolled and tan.
  function flag(B, o, az, el, len, arch, rnd, dead) {
    const bl = G.T.blade, C = G.colours(), roll = (rnd() - 0.5) * 0.7, tw = (rnd() - 0.5) * bl.curl, sh = 0.84 + 0.28 * rnd(), wave = { amp: 0.12, k: 2 + rnd(), ph: rnd() * 6.283 };
    for (let t = 0; t < 7; t++) {
      let y = o[1], low = 1, run = 0;
      for (let i = 0; i < 8; i++) { const e = el - arch * Math.pow((i + 0.5) / 8, 1.4); y += len / 8 * Math.sin(e); run += len / 8 * Math.cos(e); low = Math.min(low, y); }
      const far = Math.hypot(o[0] + Math.cos(az) * run, o[2] + Math.sin(az) * run);
      if (low > 0.004 && far < G.LIM) break;
      if (low <= 0.004) arch *= 0.7;
      if (far >= G.LIM) len *= 0.86;
    }
    handSheet(dead ? B.pig : B.leaf, o, handDir(az, el), handDir(az, el + 1.5708), {
      len: len, wid: bl.wid * B.n(1, bl.fat) * Math.min(1, 0.55 + 2.4 * len) * (dead ? 0.55 : 1), rows: B.n(dead ? 6 : bl.rows, 3), cols: B.n(2, 1), cup: dead ? 1.1 : 0.2, wave: wave, uv: 'par',
      profile: (x) => (x < 0.16 ? bl.heel + (1 - bl.heel) * Math.sin(x / 0.16 * 1.5708) : x < 0.45 ? 1 : Math.pow(Math.max(0, (1 - x) / 0.55), 0.8)),
      bend: (x) => -arch * Math.pow(x, 1.4), twist: (x) => roll + tw * x,
      col: dead ? (x, u) => handLit(_hdMul(C.thatch, sh * (u ? 1 : 0.75)), 0.3) : (x, u) => { const v = sh * (0.88 + 0.16 * x) * (Math.abs(u) < 0.5 ? 0.7 : 1.05); return [v * 0.97, v, v * 0.95]; } });
  }
  // The outer part of a branch `bp`, `lb` long, from `bare` of the way to its end: a tail of narrow pointed spikelets, three or four
  // abreast, so close that no thread shows between them. The single spikelets make it (148662330: every one is seen by itself, slim,
  // lying along the branch with its point a little out). Under them runs a thin core of three sides in their shade, so that nothing is
  // seen through it and it stays one line of colour from across a bed. (A thick knobbly core in place of most of them was a string of beads.)
  // `c`: three shades of [foot, edges, tip], then the shade; `wide`: how thick, 1 a branch's own tail and less a side thread's.
  function tail(B, bp, lb, bare, c, rnd, wide) {
    const g = G.T.grain, S = G.S, part = B.pig, size = 0.72 + 0.28 * S.grow, L = lb * (1 - bare);
    const girth = (k) => g.girth * wide * size * (k < 0.12 ? 0.35 + 5.4 * k : k < 0.45 ? 1 : 1 - 0.95 * (k - 0.45));
    if (!S.dry) {
      const core = [], n = Math.max(2, Math.round(L / g.step));
      for (let i = 0; i <= n; i++) core.push(handAlong(bp, bare + (1 - bare) * i / n).at);
      handTube(part, core, (k) => girth(k) * 0.5, 3, c[3]);
    }
    const m = Math.max(2, Math.round(L * g.per * (S.dry ? 0.75 : 0.35 + 0.65 * wide))), spin = rnd() * 6.283;          // (by winter many have dropped, and the thread shows)
    for (let i = 0; i < m; i++) {
      const k = (i + rnd()) / m, p = handAlong(bp, bare + (1 - bare) * 0.97 * k), f = handRing(p.dir, spin + i * 2.39996 + (rnd() - 0.5) * 0.8, 0.06 + (0.14 + 0.08 * S.tone) * rnd());
      const l = g.len * (0.85 + 0.3 * rnd()) * size, h = c[Math.floor(rnd() * 3)];
      husk(part, _hdAdd(p.at, _hdMul(f.r, S.dry ? 0.0003 : girth(k) * 0.55)), f.t, _hdMul(f.n, -1), l, l * g.fat * (0.9 + 0.25 * rnd()), 0.5, h[0], h[1], h[2], 0.4, 1);
    }
  }
  // The head: the culm's end arches right over, and at every joint two to five threads leave it, bare for nearly half their length, then
  // hidden in a narrow tail of spikelets that hangs to the side it leans to. The longest are the lowest.
  function tails(B, cp, az, rnd) {
    const T = G.T, S = G.S, C = G.colours(), q = handAlong(cp, 1), unlike = rnd(), way = az + (rnd() - 0.5) * 0.6, side = handDir(way, 0);
    const len = T.spike * (0.85 + 0.35 * rnd()) * (0.5 + 0.5 * S.grow), el = Math.asin(Math.max(-1, Math.min(1, q.dir[1])));
    const ax = handPath(q.at, q.dir, handDir(way, el - (1.4 + 0.7 * rnd()) * S.nod), len, B.n(9, 4), 1.25);
    // Silver-green, some heads paler; olive with a little violet as it goes over; tan, then straw.
    const ripe = handMix(C.seed, C.h3, 0.6 * unlike * unlike), body = S.dry ? C.dry : handMix(handMix(C.h0, C.h1, unlike), ripe, S.tone);
    const pale = S.dry ? _hdMul(C.dry, 1.2) : handMix(C.h2, C.margin, S.tone), stem = S.dry ? C.dry : handMix(C.culm, C.stalk, S.tone);
    if (!B.whole()) { wisp(B, ax, 6, len * 0.34, 0, body, _hdUnit(_hdAdd([0, -1, 0], _hdMul(side, 0.3)))); return; }
    const c = [0, 1, 2].map((i) => { const v = _hdMul(body, 0.88 + 0.12 * i); return [_hdMul(v, 0.85), handMix(v, pale, 0.1 + 0.1 * i), handMix(v, pale, 0.45)].map((x) => handLit(x, 0.4)); });
    c.push(handLit(S.dry ? _hdMul(body, 0.7) : handMix(_hdMul(body, 0.66), C.shade, 0.6 * (1 - S.tone)), 0.35));
    handTube(B.pig, ax, (k) => T.thick * 0.6 * (1 - 0.6 * k), 3, handLit(stem, 0.2));
    const rich = 0.8 + 0.4 * rnd();
    for (let j = 0; j < T.nodes; j++) {
      const k = j / (T.nodes - 1), last = j === T.nodes - 1, p = handAlong(ax, T.neck + (0.97 - T.neck) * (1 - Math.pow(1 - k, 1.25)));
      const w = last ? 1 : Math.max(1, Math.round((T.whorl[0] + (T.whorl[1] - T.whorl[0]) * k) * rich + rnd() - 0.5)), spin = rnd() * 6.283;
      for (let b = 0; b < w; b++) {
        const f = handRing(p.dir, spin + b * 6.2832 / w + (rnd() - 0.5) * 0.8, last ? 0.05 : 0.08 + (0.35 + 0.45 * rnd()) * S.open);
        const lb = len * (0.31 - 0.13 * k) * (b % 2 ? 0.5 + 0.3 * rnd() : 0.85 + 0.35 * rnd()) * (last ? 1.2 : 1), bare = last ? 0.05 : (b % 2 ? 0.26 : 0.38) + 0.12 * rnd();
        const hang = _hdUnit(_hdAdd([(rnd() - 0.5) * 0.3, -1, (rnd() - 0.5) * 0.3], _hdMul(side, S.sway * (0.5 + rnd()))));
        const bp = handPath(p.at, f.t, _hdUnit(_hdLerp(p.dir, hang, S.open)), lb, 8, 1.05);
        hair(B, bp, 0.00055, 0.0003, stem, stem, 0.45, f.n);
        tail(B, bp, lb, bare, c, rnd, 1);
        // Short side threads that lie along it, each with a tail of its own: they are what makes it lumpy.
        for (let t = 0; t < (lb > 0.075 ? 2 : lb > 0.035 ? 1 : 0); t++) {
          const u = handAlong(bp, bare * 0.85 + (0.8 - bare) * (t + rnd()) / 3), g = handRing(u.dir, spin + t * 2.4 + rnd(), 0.16 + 0.22 * rnd() * S.open), lt = 0.008 + lb * 0.1 * rnd();
          const tp = [u.at, _hdAdd(u.at, _hdMul(g.t, lt))];
          hair(B, tp, 0.0004, 0.0003, stem, stem, 0.9);
          tail(B, tp, lt, 0.15, c, rnd, 0.75);
        }
      }
    }
  }

  // A year in which no head shows before its own month: until then it is in its sheath, down among the leaves.
  const later = (p, month) => { const s = G.stage(p, month); return s === 'bud' ? 'leaf' : s; };

  const KINDS = {
    'agrostis scabra': {
      green: '#73863f', build: haze, foot: 0.12, fan: 0.66, stage: later, culms: [66, 62, 16], thick: 0.0007, hair: 0.00031,
      blade: { n: 260, far: 60, hang: true, len: 0.105, most: 0.2, wid: 0.0011, lean: 1.25, arch: 0.5, rows: 4, fat: 3 },
      thatch: 40, spike: 0.21, nodes: 8, whorl: [3, 2], grain: { len: 0.0029, wid: 0.00062 },
      col: { culm: '#96944c', straw: '#dcbe80', sheath: '#94654a', hair: '#a05f76', wire: '#c9a064', h0: '#9d5a70', h1: '#a59c4e', h2: '#f2dadb', seed: '#d8b073', dry: '#c0a068', anther: '#e2d58a' },
      stages: {
        leaf:   { head: 0, grow: 0.55, open: 0, nod: 0, tone: 0, anth: 0, gape: 0 },
        bud:    { head: 1, grow: 0.8, open: 0.12, nod: 0.3, tone: 0, anth: 0, gape: 0 },
        flower: { head: 1, grow: 1, open: 0.6, nod: 0.6, tone: 0, anth: 1, gape: 0.15 },
        late:   { head: 1, grow: 1, open: 0.95, nod: 0.8, tone: 0.4, anth: 0, gape: 0.6 },
        seed:   { head: 1, grow: 1, open: 1, nod: 1, tone: 0.75, anth: 0, gape: 1 },
        dry:    { head: 1, grow: 1, open: 1, nod: 1.2, tone: 1, anth: 0, gape: 1, dry: 1 },
      } },
    'glyceria striata': {
      green: '#789a3e', build: clump, hang: strings, foot: 0.16, fan: 0.42, bend: 0.7, tall: [0.7, 0.3], culms: [18, 16, 5], thick: 0.0016, stays: 0.75,
      blade: { n: 100, far: 24, hang: true, len: 0.32, most: 0.32, wid: 0.0042, lean: 0.95, arch: 1.1, rows: 5, cols: 2, fat: 2 },
      stem: { n: 4, to: 0.7, len: 0.24, out: 0.4, uneven: 0.1, sheath: 0.13, wrap: 1.3, knee: 1.6 }, shoots: 6, thatch: 14,
      spike: 0.22, neck: 0.08, over: 0.25, fling: 0.85, nodes: 7, grain: { len: 0.0037, fat: 0.4, gap: 0.0017 },
      col: { culm: '#a6ba62', stalk: '#a8a662', sheath: '#a6bd72', joint: '#8b8a42', h0: '#9ab238', h1: '#c6c95c', h2: '#eef2cf', h3: '#3b2630', h4: '#a8866a', margin: '#cdb6b0', seed: '#a8926a', dry: '#c9ab78', anther: '#d9cf86' },
      stages: {
        leaf:   { head: 0, grow: 0.55, open: 0, nod: 0, tone: 0, anth: 0 },
        bud:    { head: 1, grow: 0.8, open: 0.12, nod: 0.45, tone: 0, anth: 0 },
        flower: { head: 1, grow: 1, open: 1, nod: 1, tone: 0, anth: 1 },
        late:   { head: 1, grow: 1, open: 1, nod: 1.05, tone: 0.45, anth: 0 },
        seed:   { head: 1, grow: 1, open: 1, nod: 1.15, tone: 1, anth: 0 },
        dry:    { head: 1, grow: 1, open: 1, nod: 1.2, tone: 1, anth: 0, dry: 1 },
      } },
    'cinna latifolia': {
      green: '#6c945f', build: clump, hang: tails, leaf: flag, foot: 0.14, fan: 0.3, bend: 0.75, tall: [0.74, 0.26], culms: [11, 10, 4], thick: 0.0015, stays: 0.45,
      blade: { n: 14, far: 8, hang: true, len: 0.27, most: 0.23, wid: 0.0135, heel: 0.3, lean: 0.9, arch: 1.0, rows: 9, cols: 2, fat: 1.3, curl: 0.7 },
      stem: { n: 6, to: 0.86, len: 0.27, out: 0.75, uneven: 0.06, sheath: 0.12, wrap: 1.3, knee: 1.4, paper: 0.005 }, shoots: 6, thatch: 14,
      spike: 0.29, neck: 0.06, over: 0.3, fling: 0.7, nodes: 7, whorl: [4.4, 2.1], grain: { len: 0.0044, fat: 0.25, per: 960, girth: 0.0014, step: 0.008 },
      col: { culm: '#94ad62', stalk: '#b0a570', sheath: '#8fae72', joint: '#8a9048', shade: '#6f9a3c', h0: '#a0c56c', h1: '#bcd89e', h2: '#f4f9ea', h3: '#94807a', margin: '#efebdc', seed: '#c6bd96', dry: '#c4b890', anther: '#d9cf86', thatch: '#a38c66' },
      stages: {
        leaf:   { head: 0, grow: 0.55, open: 0, sway: 0, nod: 0, tone: 0, anth: 0 },
        bud:    { head: 1, grow: 0.8, open: 0.06, sway: 0.9, nod: 0.75, tone: 0, anth: 0 },
        flower: { head: 1, grow: 1, open: 0.8, sway: 2.1, nod: 0.95, tone: 0, anth: 1 },
        late:   { head: 1, grow: 1, open: 1, sway: 1.5, nod: 1, tone: 0.35, anth: 0 },
        seed:   { head: 1, grow: 1, open: 1, sway: 1, nod: 1.1, tone: 0.9, anth: 0 },
        dry:    { head: 1, grow: 1, open: 1, sway: 0.7, nod: 1.2, tone: 1, anth: 0, dry: 1 },
      } },
  };
  HAND_MODELS['agrostis scabra'] = G.model('agrostis scabra', KINDS['agrostis scabra']);
  HAND_MODELS['glyceria striata'] = G.model('glyceria striata', KINDS['glyceria striata']);
  HAND_MODELS['cinna latifolia'] = G.model('cinna latifolia', KINDS['cinna latifolia']);
})();

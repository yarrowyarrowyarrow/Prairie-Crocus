// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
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
      const L = T.grain.len * (0.86 + 0.3 * rnd()), w = T.grain.wid * (0.85 + 0.3 * rnd()) * (1 + 0.6 * S.gape);       // ripe, it gapes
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
    const own = handMix(C.h0, C.h1, unlike), foot = aged(own), pale = aged(C.h2), side = handMix(foot, pale, 0.3), tip = handMix(foot, pale, 0.75);
    const thin = handMix(C.hair, C.h1, 0.5 * unlike * unlike), thread = S.dry ? C.dry : handMix(thin, C.sheath, S.tone * 0.55);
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
      G.blade(B, [Math.cos(az) * r, 0.004, Math.sin(az) * r], az + (rnd() - 0.5) * 0.9, (1.5 - bl.lean * Math.sqrt(u) * (0.6 + 0.6 * rnd())) * (low ? 0.75 : 1),
              most * (0.5 + 0.6 * rnd()), bl.arch * (0.4 + rnd()) * (low ? 1.5 : 1), rnd);
    }
    for (let i = 0; i < (B.whole() ? T.thatch : 0); i++) {
      const az = i * 2.39996 + 2, r = foot * (0.4 + 0.6 * rnd());
      G.blade(B, [Math.cos(az) * r, 0.004, Math.sin(az) * r], az + (rnd() - 0.5), 0.12 + 0.5 * rnd(), most * (0.35 + 0.4 * rnd()), 0.5 * rnd(), rnd, true);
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
      handTube(B.pig, cp, (k) => T.thick * B.n(1, 2) * (1 - 0.5 * k), B.n(4, 3), handLit(cc, 0.15));
      const nl = B.n(st.n, 2), spin = rnd() * 6.283;
      for (let j = 0; j < nl; j++) {
        const k = 0.1 + (st.to - 0.1) * j / Math.max(1, nl - 1) + st.uneven * (rnd() - 0.5), p = handAlong(cp, k);
        if (B.whole()) G.jacket(B, cp, Math.max(0.01, k - st.sheath), k, cc);
        if (low && rnd() < 0.4) continue;
        G.blade(B, p.at, spin + j * 3.1416 + (rnd() - 0.5) * 0.9, Math.asin(Math.max(-1, Math.min(1, p.dir[1]))) - st.out - 0.4 * rnd(),
                Math.min(st.len, H * 0.5) * (1 - 0.35 * k) * (0.7 + 0.5 * rnd()), bl.arch * (0.5 + 0.9 * rnd()) * (low ? 1.6 : 1), rnd);
      }
      if (shoot) continue;
      const from = B.pig.pos.length;
      T.hang(B, cp, way, rnd);
      G.pull(B.pig, from, cp[cp.length - 1], W * 0.77);
    }
  }

  // ── fowl manna grass ──────────────────────────────────────────────────────
  // A bead: a spikelet, one closed egg `L` long from `o` along `d`, widest just below its middle, of three sides and three rings, whose
  // corners are shared so that it shades as round. `loose` (0: shut) splits two corners of its middle ring, each into the pale
  // point of the scale above, raised, and the shaded foot of the one coming out from under it. Eighteen triangles, either way.
  // `c`: [foot, shoulder, body, a scale's point, under it, above, tip].
  function bead(B, o, d, n, L, wid, c, loose) {
    const part = B.pig, s = _hdUnit(_hdCross(n, d)), r = wid / 2, up = [], dn = [], lo = [], hi = [];
    const pt = (h, j, w, k) => {
      const a = j * 2.0944;
      _hdVert(part, _hdAdd(_hdAdd(o, _hdMul(d, L * h)), _hdAdd(_hdMul(n, Math.cos(a) * r * w), _hdMul(s, Math.sin(a) * r * w))), k, 9, 0);
      return part.pos.length / 3 - 1;
    };
    const foot = pt(0, 0, 0, c[0]);
    for (let j = 0; j < 3; j++) lo.push(pt(0.18, j, 0.74, c[1]));
    for (let j = 0; j < 3; j++) {
      const h = 0.46 + (loose && j < 2 ? (j ? 0.09 : -0.07) : 0);
      if (loose && j < 2) { up.push(pt(h + 0.05, j, 0.98 + loose, c[3])); dn.push(pt(h - 0.04, j, 0.97, c[4])); }
      else { up.push(pt(h, j, 1, c[2])); dn.push(up[j]); }
    }
    for (let j = 0; j < 3; j++) hi.push(pt(0.77, j, 0.68, c[5]));
    const tip = pt(1, 0, 0, c[6]);
    for (let j = 0; j < 3; j++) {
      const q = (j + 1) % 3;
      part.idx.push(foot, lo[j], lo[q], lo[j], up[j], lo[q], lo[q], up[j], up[q], dn[j], hi[j], dn[q], dn[q], hi[j], hi[q], hi[j], tip, hi[q]);
    }
  }
  // The beads along a string `bp`, `lb` long, from `bare` of the way to its end: left and right by turns, one to every `gap`, each
  // lying along the string and reaching past the foot of the next.
  function beads(B, bp, lb, bare, c, rnd) {
    const g = G.T.grain, S = G.S, n = Math.max(2, Math.round(lb * (1 - bare) / g.gap)), spin = rnd() * 6.283, size = 0.6 + 0.4 * S.grow;
    for (let i = 0; i < n; i++) {
      if (S.dry && rnd() < 0.7) continue;                    // by winter most have dropped
      const last = i === n - 1, p = handAlong(bp, bare + (1 - bare) * (i + 0.6) / n), f = handRing(p.dir, spin + i * 3.1416 + (rnd() - 0.5), last ? 0 : 0.1 + 0.2 * rnd());
      const L = g.len * (0.84 + 0.3 * rnd()) * size, o = _hdAdd(p.at, _hdMul(f.r, last ? 0 : 0.0003 + 0.0004 * rnd()));
      bead(B, o, f.t, _hdTurn(f.n, f.t, rnd() * 6.283), L, L * g.fat * (0.92 + 0.16 * rnd()), c, rnd() < 0.45 + 0.4 * S.tone ? 0.06 + 0.12 * S.tone : 0);
    }
  }
  // The head: the culm's end arches on over, and at every joint one to four threads arch out of it, bare for their first third,
  // and then hang plumb, strung with beads to their ends. The longest are below the middle (129824).
  function strings(B, cp, az, rnd) {
    const T = G.T, S = G.S, C = G.colours(), q = handAlong(cp, 1), unlike = rnd();
    const len = T.spike * (0.85 + 0.3 * rnd()) * (0.5 + 0.5 * S.grow), down = [0.12 * (rnd() - 0.5), -1, 0.12 * (rnd() - 0.5)];
    const el = Math.asin(Math.max(-1, Math.min(1, q.dir[1]))), ax = handPath(q.at, q.dir, handDir(az + (rnd() - 0.5) * 0.5, el - (0.9 + 0.5 * rnd()) * S.nod), len, B.n(8, 4), 1.3);
    // Green, each scale pale at its edge and its tip; ripe, some heads purple-brown and some pinkish cream, their tips white.
    const ripe = handMix(C.h3, C.h4, unlike * unlike), body = S.dry ? C.dry : handMix(handMix(C.h0, C.h1, 0.5 * unlike), ripe, S.tone);
    const pale = S.dry ? _hdMul(C.dry, 1.15) : handMix(C.h2, C.margin, S.tone), stem = S.dry ? C.dry : handMix(C.culm, C.stalk, 0.6 * S.tone);
    const c = [handMix(body, pale, 0.2), _hdMul(body, 0.92), body, handMix(body, pale, 0.45), _hdMul(body, 0.82), handMix(body, pale, 0.12), handMix(body, pale, 0.85)].map((k) => handLit(k, 0.35));
    if (!B.whole()) { wisp(B, ax, 6, len * 0.4, 0, body, down); return; }
    handTube(B.pig, ax, (k) => T.thick * 0.5 * (1 - 0.65 * k), 3, handLit(stem, 0.2));
    const open = 0.15 + 0.85 * S.open, rich = 0.62 + 0.45 * rnd();       // (129824 has some 380 beads, 292415702 300, others 100)
    for (let j = 0; j < T.nodes; j++) {
      const k = j / (T.nodes - 1), last = j === T.nodes - 1, p = handAlong(ax, T.neck + (0.97 - T.neck) * k), w = last ? 1 : Math.max(1, Math.round((k > 0.6 ? 1.4 : 2.1) * rich + rnd() - 0.5));
      const spin = rnd() * 6.283, long = 0.24 + 0.22 * Math.sin(3.1416 * Math.pow(Math.min(1, 0.15 + k * 0.85), 0.75));
      for (let b = 0; b < w; b++) {
        const f = handRing(p.dir, spin + b * 6.2832 / w + (rnd() - 0.5) * 0.8, last ? 0.1 : 0.15 + (0.55 + 0.35 * rnd()) * open);
        const lb = len * long * (b % 2 ? 0.55 + 0.3 * rnd() : 0.8 + 0.35 * rnd()), bare = last ? 0.1 : 0.34 + 0.12 * rnd();
        const bp = handPath(p.at, f.t, _hdUnit(_hdLerp(p.dir, down, S.open)), lb, 6, 0.55);
        hair(B, bp, 0.0005, 0.00026, stem, stem, 0.7, f.n);
        beads(B, bp, lb, bare, c, rnd);
        // Side strings, two or three beads each, where the beads begin.
        for (let t = 0; t < (lb > 0.05 ? 2 : lb > 0.03 ? 1 : 0); t++) {
          const u = handAlong(bp, bare - 0.05 + 0.4 * (t + rnd()) / 3), g = handRing(u.dir, spin + t * 2.6 + rnd(), 0.35 + 0.2 * rnd()), lt = T.grain.gap * (1.6 + 1.6 * rnd());
          const tp = [u.at, _hdAdd(u.at, _hdMul(_hdUnit(_hdLerp(g.t, u.dir, 0.3)), lt))];
          hair(B, tp, 0.0003, 0.00022, stem, stem, 0.9);
          beads(B, tp, lt, 0.1, c, rnd);
        }
      }
    }
  }

  const KINDS = {
    'agrostis scabra': {
      green: '#73863f', build: haze, foot: 0.12, fan: 0.66, culms: [58, 54, 16], thick: 0.0007, hair: 0.00027,
      blade: { n: 260, far: 60, len: 0.105, most: 0.2, wid: 0.0011, lean: 1.25, arch: 0.5, rows: 4, fat: 3 },
      thatch: 40, spike: 0.21, nodes: 8, whorl: [3, 2], grain: { len: 0.0026, wid: 0.0006 },
      col: { culm: '#96944c', straw: '#dcbe80', sheath: '#94654a', hair: '#b08c90', h0: '#a2747c', h1: '#a59c4e', h2: '#ead0bc', seed: '#c39c68', dry: '#b3935c', anther: '#e2d58a' },
      stages: {
        leaf:   { head: 0, grow: 0.55, open: 0, nod: 0, tone: 0, anth: 0, gape: 0 },
        bud:    { head: 1, grow: 0.8, open: 0.12, nod: 0.3, tone: 0, anth: 0, gape: 0 },
        flower: { head: 1, grow: 1, open: 0.6, nod: 0.6, tone: 0, anth: 1, gape: 0.15 },
        late:   { head: 1, grow: 1, open: 0.95, nod: 0.8, tone: 0.4, anth: 0, gape: 0.6 },
        seed:   { head: 1, grow: 1, open: 1, nod: 1, tone: 0.75, anth: 0, gape: 1 },
        dry:    { head: 1, grow: 1, open: 1, nod: 1.2, tone: 1, anth: 0, gape: 1, dry: 1 },
      } },
    'glyceria striata': {
      green: '#789a3e', build: clump, hang: strings, foot: 0.16, fan: 0.42, bend: 0.7, tall: [0.7, 0.3], culms: [14, 12, 5], thick: 0.0015,
      blade: { n: 100, far: 24, len: 0.32, most: 0.32, wid: 0.0042, lean: 0.95, arch: 1.1, rows: 5, cols: 2, fat: 2 },
      stem: { n: 4, to: 0.7, len: 0.24, out: 0.4, uneven: 0.1, sheath: 0.13, wrap: 1.3, knee: 1.6 }, shoots: 6, thatch: 14,
      spike: 0.22, neck: 0.08, over: 0.25, fling: 0.85, nodes: 7, grain: { len: 0.0035, fat: 0.5, gap: 0.0031 },
      col: { culm: '#9ab05a', stalk: '#a8a662', sheath: '#a6bd72', joint: '#8b8a42', h0: '#8fae34', h1: '#a8b850', h2: '#eef2cf', h3: '#4c3134', h4: '#a8866a', margin: '#e2cdbf', seed: '#a8926a', dry: '#c9ab78', anther: '#d9cf86' },
      stages: {
        leaf:   { head: 0, grow: 0.55, open: 0, nod: 0, tone: 0, anth: 0 },
        bud:    { head: 1, grow: 0.8, open: 0.12, nod: 0.45, tone: 0, anth: 0 },
        flower: { head: 1, grow: 1, open: 1, nod: 1, tone: 0, anth: 1 },
        late:   { head: 1, grow: 1, open: 1, nod: 1.05, tone: 0.45, anth: 0 },
        seed:   { head: 1, grow: 1, open: 1, nod: 1.15, tone: 1, anth: 0 },
        dry:    { head: 1, grow: 1, open: 1, nod: 1.2, tone: 1, anth: 0, dry: 1 },
      } },
  };
  HAND_MODELS['agrostis scabra'] = G.model('agrostis scabra', KINDS['agrostis scabra']);
  HAND_MODELS['glyceria striata'] = G.model('glyceria striata', KINDS['glyceria striata']);
})();

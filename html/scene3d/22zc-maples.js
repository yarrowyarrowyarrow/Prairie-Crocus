// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// Design principle P13 (a native planting has to be loved to survive: beauty
// is the mechanism) and P5 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The Manitoba Maple and the Douglas Maple (V5.17, F402) ──────────────────
//
// The owner, 28 December 2026: *"Do the wild landscapes and the other crude
// trees"*. What stands on these two through the year:
//
//   * **the Manitoba Maple's flowers**, a male's and a female's on trees of
//     their own (the owner, of the willows: *"get both sexes made and mix
//     them"*). A male's: from each of a pair of buds a tight bunch of dark red
//     anthers on the bare twig, and the month after threads four to six
//     centimetres long, pink going to tan, hung under the opening leaves, the
//     anthers at their ends going black. A female's is an ESTIMATE, no
//     photograph here shows one: shorter threads, each with a key begun and
//     two rose-coloured stigmas;
//   * **her keys**: a string of them hanging, each a pair of long narrow wings
//     nearly side by side. Green and rose by June, yellowing in their recorded
//     months, tan in the last of them, and brown on the bare tree all winter;
//   * **the Douglas Maple's flowers**, small hanging bunches of yellow-green
//     stars from between the first two leaves of a shoot, the rose-red scales
//     of its bud still round their foot;
//   * **its keys**, four to seven pairs in a bunch, smaller and wider apart,
//     gold when they are ripe, a few of them kept into winter.
//
// The flowers hang plumb from a length of their twig whatever way it runs, as
// a hazel's do (22x-catkins.js: woodySlopes, woodyTwig).
//
// Read off (iNaturalist, by number): the Manitoba's flowers 375486663,
// 494767079, 353461945, 510028647; its keys 281704202, 426551311, 2369793,
// 602401119, 618201824; its twig 621186559, 604317932; the Douglas's flowers
// 196532140, 372155739; its keys 596335556, 466253723, 261072909.
//
// Estimates, stated (P9): the female's flower; the share of the twigs that
// carry any; how small a tree bears none (`young`, a share of its grown
// height); that a Douglas Maple, which often has its two sexes on two shrubs,
// carries flowers and keys alike on every one (no photograph tells them
// apart); and that its keys are green and rose in the first of their months.

(function () {
  const rgb = woodyHue, RISE = woodySlopes(), SLOPES = RISE.length, span = (r, x) => r[0] + (r[1] - r[0]) * x;

  const KINDS = {
    'acer negundo': {
      young: 0.3, sexes: true,
      twig: { len: 0.17, wid: 0.15, at: [0.3, 0.63, 0.97], rad: [0.0027, 0.0021], a: '#9a9199', b: '#8b9759', tone: [0.25, 0.85, 0.55, 0.1], ring: '#b39c8e', scale: '#7a4440', rim: '#c09a88', scales: [3, 0.0062] },
      male: {
        bud: { many: [11, 14, 9, 12], len: [0.004, 0.0095], open: [0.1, 1.25], hang: 0.15, size: 1 },
        flower: { many: [12, 14, 10, 13], len: [0.03, 0.054], open: [0.15, 0.95], hang: 1, size: 1.05 },
        thread: ['#dcb9a4', '#c58f7e'], cup: '#a99a62', anther: ['#8e1f2b', '#a83238', '#6f1a24'], spent: ['#3a2623', '#57332c'], old: { bud: 0, flower: 0.5 },
      },
      female: {
        bud: { many: [7, 9, 6, 8], len: [0.004, 0.009], open: [0.1, 1.0], hang: 0.3, size: 0.45 },
        flower: { many: [8, 9, 7, 9], len: [0.02, 0.036], open: [0.15, 0.8], hang: 1, size: 1 },
        thread: ['#c9cf90', '#b4bf6e'], ovary: '#9db257', wing: '#b9c777', stigma: '#c9808a',
      },
      leaf: { len: [0.022, 0.036], stem: 0.55, wide: 0.42, lobes: [[0, 1, 1], [0.95, 0.42, 0.74], [-0.95, 0.42, 0.74]], from: 'flower', face: '#b3bd5c', rib: '#d3d592', back: '#c3c97c', blush: '#b98a5a' },
      sit: { share: 0.6, most: 800, ends: 0.7 },
      keys: {
        len: 0.15, wid: 0.092, axis: [0.042, 0.072], many: [9, 11, 8, 10, 7], stalk: [0.013, 0.025], part: 0.3, nut: [0.0115, 0.0022], wing: [0.0275, 0.0096],
        looks: {
          green: { share: 1, stem: '#a9b569', nut: '#9fb058', wing: '#bcc67c', edge: '#a9b567', blush: '#d98f7c', rose: 0.75 },
          fruit: { share: 1, stem: '#b2ad69', nut: '#a9a75a', wing: '#cdc883', edge: '#b3ab63', blush: '#d2a072', rose: 0.35 },
          late: { share: 0.9, stem: '#a88a58', nut: '#a98c56', wing: '#cfb27c', edge: '#a3834e', blush: '#c19a62', rose: 0.3 },
          held: { share: 0.75, stem: '#7f6243', nut: '#80623f', wing: '#a88659', edge: '#6e5234', blush: '#8d6a43', rose: 0.4 },
        },
        sit: { share: { green: 0.26, fruit: 0.26, late: 0.26, held: 0.24 }, most: 460, ends: { green: 0.3, fruit: 0.3, late: 0.3, held: 0.4 } },
      },
    },
    'acer glabrum': {
      young: 0.35,
      twig: { len: 0.15, wid: 0.13, at: [0.36, 0.95], rad: [0.0017, 0.0014], a: '#5f2728', b: '#8c3438', tone: [0.3, 0.8, 0.5], ring: '#a86a5c', scale: '#a83a48', rim: '#e6c9a0', scales: [5, 0.0125] },
      stars: { many: [8, 11, 7, 10], len: [0.010, 0.021], open: [0.1, 1.2], hang: 0.6, size: 0.0046, thread: ['#b9c566', '#aebc5a'], sepal: '#c6cf57', petal: '#d8dc6f', heart: '#97a53c', anther: '#d9c95a' },
      leaf: { len: [0.018, 0.03], stem: 0.35, wide: 0.52, lobes: [[0, 1, 1], [0.8, 1, 0.82], [-0.8, 1, 0.82]], from: 'flower', face: '#a9bf4e', rib: '#d0d98a', back: '#c0cd80', blush: '#b0a04e' },
      sit: { share: 0.55, most: 700, ends: 0.6 },
      keys: {
        len: 0.088, wid: 0.078, axis: [0.010, 0.022], many: [5, 6, 4, 7, 5], stalk: [0.012, 0.024], part: 0.42, nut: [0.0068, 0.0027], wing: [0.0205, 0.0092],
        looks: {
          green: { share: 1, stem: '#a9a55c', nut: '#a7b757', wing: '#c6cf7c', edge: '#b4bd63', blush: '#cf7d70', rose: 0.8 },
          fruit: { share: 1, stem: '#a98f56', nut: '#b3a04c', wing: '#d6bd76', edge: '#b9984e', blush: '#cf8f62', rose: 0.45 },
          late: { share: 0.95, stem: '#8f5a40', nut: '#b17f38', wing: '#d8ab5e', edge: '#ad7c36', blush: '#c98f4a', rose: 0.3 },
          held: { share: 0.7, stem: '#7d4a3a', nut: '#9c7440', wing: '#c9a165', edge: '#93693a', blush: '#a87c4c', rose: 0.35 },
        },
        sit: { share: { green: 0.2, fruit: 0.2, late: 0.2, held: 0.07 }, most: 320, ends: { green: 0.26, fruit: 0.26, late: 0.26, held: 0.1 } },
      },
    },
  };

  // Nearly gone, or too young to bear any.
  const none = (p, T) => (p.opacity == null ? 1 : p.opacity) < 0.25 || !!(p.drawn && p.drawn.mature_h && p.height_m < T.young * p.drawn.mature_h);

  // The length of last year's twig that a bunch stands on, its buds in pairs, one
  // pair crosswise to the next. {dn: straight down, on: whether a pair of a twig cut
  // to a shoot's length (`woodyTwig`) is there, nodes: [{at, out, end, i}] two to a pair}.
  // It stops short of the part's end by a `leaf`, where its first ones stand up off its tip.
  function twig(B, o, S, own, long, leaf) {
    const L = Math.min(woodyTwig(o.v, o.H, long, S.len), Math.max(0.3 * o.H, 1.07 * o.H - leaf)), dn = woodyPlumb(o.v), r = own(0), n = S.at.length, spin = 0.5 + 0.6 * r(), room = Math.min(1, 1.06 * L / S.len), turn = r() * 6.283;
    const hue = _hdMul(handMix(rgb(S.a), rgb(S.b), S.tone[o.v % S.tone.length]), 0.92 + 0.16 * r());
    const pts = [0, 0.33, 0.66, 1].map((k) => [0.0018 * Math.sin(4 * k + turn), L * k, 0.0015 * Math.cos(3 * k + turn)]);
    handTube(B.pig, pts, (k) => span(S.rad, k), B.n(7, 3), () => handLit(hue, 0.06), 0.4);
    const nodes = [];
    S.at.forEach((k, i) => {
      if (i < n - 1 && Math.floor((i + 1) * room + 1e-6) <= Math.floor(i * room + 1e-6)) return;
      const q = handAlong(pts, k), rad = span(S.rad, k), last = i === n - 1;
      if (woodyPast(o.v, o.H, q.at[1], long)) return;
      // The scar of its leaves, a ring round it.
      if (B.whole()) handLathe(B.pig, _hdAdd(q.at, _hdMul(q.dir, -0.0008)), q.dir, [[0, rad * 1.02], [0.0008, rad * 1.24], [0.0017, rad * 1.02]], 7, () => handLit(rgb(S.ring), 0.06));
      for (const s of [0, 1]) {
        const a = spin + (i % 2) * 1.5708 + s * 3.1416 + 0.3 * (r() - 0.5), ring = handRing(q.dir, a, last ? 0.62 : 0.95);
        nodes.push({ at: _hdAdd(q.at, _hdMul(ring.r, rad * 0.8)), out: ring.t, up: ring.n, last: last, i: 10 * (i + 1) + s });
      }
    });
    return { nodes: nodes, dn: dn };
  }

  // The scales of the bud it all came out of, standing off round its foot.
  function husk(B, S, at, out, r) {
    const n = B.n(S.scales[0], 2);
    for (let j = 0; j < n; j++) {
      const f = handRing(out, j * 6.2832 / n + 1.1 * r(), 0.4 + 0.35 * r()), len = S.scales[1] * (0.75 + 0.45 * r());
      if (!B.whole()) { handKite(B.pig, at, f.t, _hdCross(out, f.r), len, len * 0.6, 0.5, handLit(rgb(S.scale), 0.2), handLit(rgb(S.rim), 0.3)); continue; }
      handSheet(B.pig, at, f.t, f.n, { len: len, wid: len * 0.62, rows: 3, cols: 2, profile: handOutline(0.5, 0.6, 0.75, 0.8), cup: 1.0, bend: [0.1, -0.35],
                                       col: (x) => handLit(handMix(rgb(S.scale), rgb(S.rim), Math.pow(x, 1.4)), 0.3) });
    }
  }

  // The threads of a bunch, all out of one bud: some along `out`, the most of them
  // off it, and then as far over toward straight down as `hang` says. Each is
  // handed to `put` with where it ends and the way it is going there.
  function threads(B, own, N, G, C, dn, v, put) {
    const many = G.many[(v * 3 + N.i) % G.many.length], c0 = rgb(C[0]), c1 = rgb(C[1]), foot = _hdAdd(N.at, _hdMul(N.out, 0.0018));
    for (let j = 0; j < many; j++) {
      const q = own(100 * N.i + j), f = handRing(N.out, j * 2.39996 + 0.5 * q(), span(G.open, Math.sqrt((j + 0.5) / many))), long = span(G.len, q()), wild = 0.34 * G.hang;
      const to = _hdUnit(_hdAdd(_hdAdd(_hdMul(f.t, 1 - 0.85 * G.hang), _hdMul(dn, G.hang)), [wild * (q() - 0.5), wild * (q() - 0.5), wild * (q() - 0.5)]));
      const line = handPath(foot, f.t, to, long, B.n(G.hang > 0.5 ? 4 : 2, 1), 0.6), end = handAlong(line, 1);
      if (B.whole()) handTube(B.pig, line, 0.00024, 3, (k) => handLit(handMix(c0, c1, k), 0.5));
      else handSliver(B.pig, foot, _hdUnit(_hdSub(end.at, foot)), _hdPerp(end.dir), _hdLen(_hdSub(end.at, foot)), 0.0007, 1, handLit(c0, 0.5), handLit(c1, 0.5));
      put(end.at, B.whole() ? end.dir : to, q, G.size);
    }
  }

  // A male's end: a cup the size of a pin's head, and four or five anthers three
  // millimetres long out of it, blood red, and black once they have shed.
  function anthers(B, M, stage) {
    return (p, d, q, z) => {
      const old = q() < M.old[stage], hue = rgb(old ? M.spent[Math.floor(q() * 2) % 2] : M.anther[Math.floor(q() * 3) % 3]), turn = q() * 6.283, own = 0.85 + 0.3 * q();
      if (!B.whole()) { handKite(B.pig, _hdAdd(p, _hdMul(d, -0.0006)), d, _hdPerp(d), 0.0048 * z, 0.0036 * z, 0.6, handLit(_hdMul(hue, 0.8 * own), 0.3), handLit(_hdMul(hue, 1.15 * own), 0.3)); return; }
      handStar(B.pig, p, _hdMul(d, -1), turn, 4, [0.0011, -0.0012], null, handLit(rgb(M.cup), 0.4), handLit(rgb(M.cup), 0.4));
      const n = q() < 0.5 ? 4 : 5;
      for (let j = 0; j < n; j++) {
        const f = handRing(d, turn + j * 6.2832 / n + 0.5 * q(), 0.18 + 0.4 * q()), len = 0.0034 * z * (0.8 + 0.4 * q()), side = _hdCross(d, f.r), c = _hdMul(hue, own * (0.82 + 0.36 * q()));
        handKite(B.pig, _hdAdd(p, _hdMul(f.t, 0.0007)), f.t, side, len, 0.0012 * z, 0.45, handLit(_hdMul(c, 0.72), 0.25), handLit(c, 0.35));
        handKite(B.pig, _hdAdd(p, _hdMul(f.t, 0.0007)), f.t, f.n, len, 0.0011 * z, 0.45, handLit(_hdMul(c, 0.62), 0.25), handLit(_hdMul(c, 1.12), 0.35));
      }
    };
  }

  // A female's: a key begun, two small wings, and two long stigmas curling off it.
  function begun(B, M) {
    return (p, d, q, z) => {
      const side = handRing(d, q() * 6.283, 1.5708).r, ovary = rgb(M.ovary), wing = rgb(M.wing), own = 0.88 + 0.24 * q();
      for (const s of [-1, 1]) {
        const w = _hdUnit(_hdAdd(d, _hdMul(side, 0.42 * s)));
        handKite(B.pig, p, w, side, 0.0072 * z, 0.0026 * z, 0.55, handLit(_hdMul(ovary, own), 0.5), handLit(_hdMul(wing, own), 0.6));
        if (B.whole()) { const g = _hdUnit(_hdAdd(d, _hdMul(side, 1.1 * s))); handSliver(B.pig, _hdAdd(p, _hdMul(d, 0.0008)), g, _hdCross(d, side), 0.0062 * z, 0.0007, 0, handLit(rgb(M.stigma), 0.5), handLit(rgb(M.stigma), 0.5)); }
      }
      if (B.whole()) handLathe(B.pig, p, d, handEgg(0.0026 * z, 0.0012 * z, 3, 0.8, 0.8), 5, () => handLit(_hdMul(ovary, 0.9 * own), 0.4));
    };
  }

  // A Douglas Maple's star: five sepals and five petals, straps all of one length,
  // a green heart that shines, and eight short stamens.
  function star(B, S) {
    return (p, d, q, z) => {
      const turn = q() * 6.283, own = 0.88 + 0.24 * q(), hue = (h, k) => handLit(_hdMul(rgb(h), own * k), 0.55);
      if (!B.whole()) { handStar(B.pig, p, d, turn, 5, [z * 1.05, 0.35 * z], [0.42 * z, 0.05 * z], hue(S.heart, 1), hue(S.petal, 1)); return; }
      handStar(B.pig, p, d, turn, 5, [z, 0.3 * z], [0.24 * z, 0.06 * z], hue(S.heart, 1), hue(S.sepal, 1), 0.2);
      handStar(B.pig, _hdAdd(p, _hdMul(d, 0.0005)), d, turn + 0.6283, 5, [0.96 * z, 0.62 * z], [0.22 * z, 0.08 * z], hue(S.heart, 1.05), hue(S.petal, 1), 0.2);
      handStar(B.pig, _hdAdd(p, _hdMul(d, 0.0007)), d, turn, 6, [0.3 * z, -0.0002], null, hue(S.heart, 1.15), hue(S.heart, 0.9));
      for (let j = 0; j < 8; j++) {
        const f = handRing(d, turn + j * 0.7854, 0.35 + 0.3 * q()), len = 0.62 * z * (0.8 + 0.4 * q()), side = _hdCross(d, f.r);
        handSliver(B.pig, p, f.t, side, len, 0.00035, 1, hue(S.petal, 1), hue(S.petal, 1));
        handKite(B.pig, _hdAdd(p, _hdMul(f.t, len)), f.t, side, 0.0009, 0.0007, 0.5, hue(S.anther, 1), hue(S.anther, 1.05));
      }
    };
  }

  // A leaf just out: three leaflets or three lobes, folded along their ribs and toothed.
  function young(B, at, dir, up, S, q, big) {
    const len = span(S.len, q()) * big, side = _hdUnit(_hdCross(dir, up)), stem = S.stem * len, c = 0.88 + 0.24 * q(), blush = 0.5 * q();
    const face = _hdMul(handMix(rgb(S.face), rgb(S.blush), blush), c), rib = _hdMul(rgb(S.rib), c), back = _hdMul(rgb(S.back), c);
    if (stem > 0) handSliver(B.pig, at, dir, side, stem * 1.05, 0.0013, 1, handLit(rib, 0.4), handLit(rib, 0.4));
    for (const [ang, far, size] of S.lobes) {
      const d = _hdUnit(_hdAdd(_hdMul(dir, Math.cos(ang)), _hdMul(side, Math.sin(ang)))), from = _hdAdd(at, _hdMul(dir, stem * far)), long = len * size, out = handOutline(0.42, 0.16, 1.05, 0.9);
      if (!B.whole()) { handKite(B.pig, from, d, _hdCross(d, up), long, long * S.wide * 0.8, 0.42, handLit(face, 0.6), handLit(back, 0.6)); continue; }
      handSheet(B.pig, from, d, up, { len: long, wid: long * S.wide, rows: 7, cols: 2, cup: 0.75 + 0.4 * q(), bend: [0.25, -0.35 - 0.7 * q()], twist: (x) => 0.6 * (c - 1) * x,
        profile: (x) => out(x) * (x > 0.25 && x < 0.95 ? 1 - 0.3 * ((x * 5.5) % 1) : 1), col: (x, u) => handLit(handMix(rib, face, Math.min(1, Math.abs(u) * 1.5)), 0.6), back: () => back });
    }
  }

  function flowers(B, o, T) {
    const own = woodyOwn(o), M = T.sexes ? T[o.kind === 'male' ? 'male' : 'female'] : T.stars, G = T.sexes ? M[o.stage] : M;
    const leafy = o.stage === T.leaf.from, W = twig(B, o, T.twig, own, G.len[1] + 0.008, leafy ? 0.95 * T.leaf.len[1] * (1 + T.leaf.stem) : 0), put = !T.sexes ? star(B, M) : o.kind === 'male' ? anthers(B, M, o.stage) : begun(B, M);
    for (const N of W.nodes) {
      const r = own(N.i);
      husk(B, T.twig, N.at, N.out, r);
      threads(B, own, N, G, M.thread, W.dn, o.v, put);
      if (!leafy) continue;
      // Its first leaves stand up out of the same bud, two of them, the end pair's the larger.
      const sky = _hdMul(W.dn, -1);
      for (let j = 0; j < 2; j++) {
        const q = own(100 * N.i + 60 + j), f = handRing(_hdUnit(_hdAdd(N.out, _hdMul(sky, 0.7))), j * 3.1416 + 0.8 * q(), 0.3 + 0.35 * q());
        young(B, N.at, f.t, f.n, T.leaf, q, N.last ? 1 : 0.8);
      }
    }
  }

  // One pair of keys hung from `p` along `d`: two seeds side by side and a wing
  // from each, thick and straight along its outer edge, thin and round within.
  function pair(B, p, d, S, L, q) {
    const z = 0.86 + 0.28 * q(), side = handRing(d, q() * 6.283, 1.5708).r, face = _hdCross(side, d), half = S.part * (0.75 + 0.5 * q()), own = 0.86 + 0.28 * q(), rose = L.rose * (0.5 + q());
    const nut = _hdMul(rgb(L.nut), own), wing = _hdMul(rgb(L.wing), own), edge = _hdMul(rgb(L.edge), own), blush = _hdMul(rgb(L.blush), own);
    for (const s of [-1, 1]) {
      const w = _hdUnit(_hdAdd(_hdMul(d, Math.cos(half)), _hdMul(side, s * Math.sin(half)))), out = _hdUnit(_hdAdd(_hdMul(side, s * Math.cos(half)), _hdMul(d, -Math.sin(half))));
      const from = _hdAdd(p, _hdMul(side, s * S.nut[1] * 0.45 * z)), len = S.wing[0] * z, wid = S.wing[1] * z, long = S.nut[0] * z;
      if (!B.whole()) { handKite(B.pig, from, w, out, long * 0.8 + len, wid * 1.15, 0.66, handLit(nut, 0.4), handLit(handMix(wing, blush, 0.5 * rose), 0.6)); continue; }
      handLathe(B.pig, from, w, handEgg(long, S.nut[1] * z, 4, 0.95, 0.8), 6, (k, a) => handLit(_hdMul(nut, 0.86 + 0.2 * Math.abs(Math.sin(a * 2 + k))), 0.25));
      // (Its midline a little within the seed's own line, so that the outer edge runs straight on from the seed.)
      const foot = _hdAdd(_hdAdd(from, _hdMul(w, long * 0.7)), _hdMul(out, -0.12 * wid)), sign = Math.sign(_hdDot(_hdCross(face, w), out)) || 1, bow = 0.7 * (q() - 0.5);
      handSheet(B.pig, foot, w, face, { len: len, wid: wid, rows: 6, cols: 3, uv: 'par', profile: handOutline(0.66, 0.4, 0.52, 0.85), bend: [0, bow], twist: (x) => 0.5 * s * (own - 1) * x,
        col: (x, u) => handLit(handMix(handMix(wing, edge, Math.max(0, u * sign)), blush, Math.min(1, rose * Math.max(0, 1.5 * x - 0.35))), 0.62) });
      handSliver(B.pig, _hdAdd(foot, _hdMul(out, 0.26 * wid)), _hdUnit(_hdAdd(w, _hdMul(out, 0.1))), face, len * 0.8, 0.0009, 0, handLit(edge, 0.3), handLit(edge, 0.4));
    }
  }

  // A bunch of them on its stem, hung (+y is down).
  function keys(B, o, T) {
    const own = woodyOwn(o), S = T.keys, L = S.looks[o.stage] || S.looks.fruit, r = own(0), n = Math.max(2, Math.round(S.many[o.v % S.many.length] * L.share)), a = r() * 6.283, stem = handLit(rgb(L.stem), 0.3);
    const line = handPath([0, 0, 0], _hdUnit([0.4 * Math.cos(a), 1, 0.4 * Math.sin(a)]), [0, 1, 0], span(S.axis, r()), B.n(5, 2), 0.6);
    handTube(B.pig, line, (k) => 0.0010 - 0.0004 * k, B.n(5, 3), stem);
    for (let j = 0; j < n; j++) {
      const q = own(j + 1), at = handAlong(line, 0.22 + 0.78 * (j + 0.6) / n), f = handRing(at.dir, j * 2.39996 + 0.6 * q(), 0.75 + 0.45 * q()), jit = () => 0.3 * (q() - 0.5);
      const ped = handPath(at.at, f.t, _hdUnit(_hdAdd(_hdMul(f.t, 0.22), [jit(), 1, jit()])), span(S.stalk, q()), B.n(4, 1), 0.65), end = handAlong(ped, 1);
      if (B.whole()) handTube(B.pig, ped, 0.0004, 3, stem);
      else handSliver(B.pig, at.at, _hdUnit(_hdSub(end.at, at.at)), _hdPerp(end.dir), _hdLen(_hdSub(end.at, at.at)), 0.0009, 1, stem, stem);
      pair(B, end.at, B.whole() ? end.dir : _hdUnit(_hdAdd(end.dir, [0, 0.6, 0])), S, L, q);
    }
  }

  // ── their year ──

  // The Manitoba's in tight bunches in the first of its months and hung in the last; the Douglas's stars in both.
  const flowering = (T) => (p, month) => {
    const b = none(p, T) ? null : woodyYear(p, month).bloom;
    return b === null || b < 0 || b > 1 ? '' : T.sexes && b < 0.5 ? 'bud' : 'flower';
  };
  // Keys from when the flowers are over: green, yellowing in the months recorded for them,
  // tan in the last of those, and brown on the bare tree until it flowers again (`keeps`).
  const keyed = (T) => (p, month, kind) => {
    if (kind === 'male' || none(p, T)) return '';
    const y = woodyYear(p, month), f = y.fruit, b = y.bloom;
    if (f === null || (b !== null && b >= 0 && b <= 1)) return '';
    if (f >= 0 && f <= 1) return f === 1 ? 'late' : 'fruit';
    return f > 1 || y.bare ? 'held' : 'green';
  };

  const of = (v) => (typeof v === 'object' ? (s) => v[s] || 0 : v);
  for (const key in KINDS) {
    const T = KINDS[key], K = T.keys;
    WOODY_MODELS[key] = {
      key: key, makes: { flowers: true, fruit: true }, spread: 1,
      parts: [
        { name: 'flowers', len: T.twig.len, wid: T.twig.wid, variants: 2 * SLOPES, slopes: RISE, tile: 192, stage: flowering(T), build: (B, o) => flowers(B, o, T),
          sit: { share: T.sit.share, most: T.sit.most, ends: T.sit.ends, how: 'along', back: 1, twig: (s) => (s === 'bud' ? 'whole' : 'beside') } },
        { name: 'keys', keeps: true, len: K.len, wid: K.wid, variants: 5, tile: 160, stage: keyed(T), build: (B, o) => keys(B, o, T),
          sit: { share: of(K.sit.share), most: K.sit.most, ends: of(K.sit.ends), how: 'hang', back: 0 } },
      ],
    };
    if (T.sexes) WOODY_MODELS[key].kinds = ['female', 'male'];
  }
})();

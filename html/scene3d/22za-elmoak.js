// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// Design principle P13 (a native planting has to be loved to survive: beauty
// is the mechanism) and P5 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The American Elm and the Bur Oak (V5.02, F402) ──────────────────────────
//
// The owner, 26 December 2026: *"Rebuild elms and oak"*. What stands on them
// through the year:
//
//   * an elm's **flowers**, weeks before its leaves: from every fat bud along
//     last year's twig a bunch of a dozen small bells on threads, rust and
//     crimson, white silk and purple-black anthers out of their mouths. A tree
//     of them across a street is a red-brown haze and no more;
//   * an elm's **seeds**, a month later on the same twigs and as many: flat
//     green coins edged in white hair, a dozen to a bunch, which make a bare
//     elm look as if it had come into leaf, pale; then straw, and on the ground;
//   * an oak's **catkins**, as its first leaves open: a bunch at each bud near
//     a twig's end, loose strings of small yellow-green beads;
//   * an oak's **acorns**: the cup is what says Bur Oak from any other, grey
//     and scaly with a fringe of curling threads round its mouth. Until August
//     the cup is all there is; then the nut fills it and stands out of it.
//
// The first three hang plumb from a length of their twig whatever way it runs,
// as a hazel's do (22x-catkins.js: woodySlopes, woodyTwig).
//
// Read off (iNaturalist, by number): the elm's flowers 260412410, 468496327,
// 615044150, 617918584; its seeds 123069857, 258924442, 276869050, 261953088;
// the oak's catkins 65685410, 39748785, 278299048; acorns 166701087, 18731303,
// 422118444, 425051826, 13891639, 2757702.
//
// Estimates, stated (P9): what share of the twigs carry any, and how many a
// twig has; how small a tree bears none (`young`, a share of its grown height:
// an elm flowers from some fifteen years, an oak from thirty-five); and the
// size of an acorn. Those photographed, most of them far south of here, are
// four and five centimetres across with their fringe. The oak's northern ones
// are smaller, and these are three.

(function () {
  const rgb = woodyHue, RISE = woodySlopes(), SLOPES = RISE.length, span = (r, x) => r[0] + (r[1] - r[0]) * x;

  const KINDS = {
    'ulmus americana': {
      young: 0.35,
      twig: { len: 0.15, wid: 0.11, at: [0.08, 0.23, 0.38, 0.52, 0.66, 0.8, 0.91], zig: 0.0014, rad: [0.0014, 0.0009], a: '#756657', b: '#865c45',
              end: [0.0062, 0.0021], scale: '#3c2a26', rim: '#7d4a37' },
      flowers: {
        many: [[11, 13, 8, 12, 14, 11], [12, 9, 13, 11, 13, 10], [11, 14, 12, 8, 12, 13], [9, 12, 13, 14, 11, 12]], stalk: [0.0055, 0.013],
        thread: '#a89a58', foot: '#a5803f', bell: ['#a05c31', '#8c3236', '#9c472e'], lip: '#69262a', silk: '#cfccb8', anther: ['#61283f', '#4a332d'], style: '#c3cc9e',
        sit: { share: 0.9, most: 900, ends: 1 },
      },
      seeds: {
        many: [[11, 12, 0, 10, 13, 9], [12, 0, 11, 12, 10, 9], [9, 12, 11, 0, 12, 11], [0, 12, 10, 13, 11, 9]], stalk: [0.009, 0.0165], size: 0.0112, wide: 0.0086,
        looks: { fruit: { share: 1, thread: '#b9b86a', wing: '#c4cf70', edge: '#d5dc8e', seed: '#9db04b', tip: '#8f7147', hair: '#f3f2e6', cup: '#955434' },
                 late: { share: 0.45, thread: '#b7a26c', wing: '#cfbb84', edge: '#ddcd9e', seed: '#a08a50', tip: '#7c5e3c', hair: '#efe7cf', cup: '#7a4a30' } },
        sit: { share: { fruit: 0.7, late: 0.35 }, most: { fruit: 900, late: 420 }, ends: { fruit: 0.6, late: 0.25 } },
      },
    },
    'quercus macrocarpa': {
      young: 0.35,
      twig: { len: 0.15, wid: 0.15, at: [0.3, 0.55, 0.76, 0.93], zig: 0.0008, rad: [0.0026, 0.0021], a: '#7d766c', b: '#8d7f6c',
              end: [0.0046, 0.0019], scale: '#5f4634', rim: '#93745a' },
      catkins: {
        many: [[0, 2, 3, 3], [2, 0, 3, 4], [0, 3, 2, 4], [1, 2, 4, 3]], len: [0.034, 0.056], beads: 17, bead: 0.0025,
        axis: '#a9b565', green: '#7f9636', gold: '#b9b446', dry: '#a98f4c',
        leaf: { len: [0.012, 0.021], wide: 0.3, face: '#8fa455', rib: '#b9c288', back: '#a9b485' },
        sit: { share: 0.75, most: 800, ends: 0.65 },
      },
      acorns: {
        len: 0.062, wid: 0.084, each: [1, 2, 1, 1, 2], stalk: [0.007, 0.015], cup: 0.0112, deep: 0.0125, nut: [0.0205, 0.0092], fringe: [0.0045, 0.0085],
        looks: { green: { size: 0.78, out: 0.1, wood: '#8b8b68', foot: '#7f8468', face: '#a9ad8f', edge: '#c8c9ae', thread: '#bfc193', nut: '#8da05a', cap: '#b6bb82', point: '#6b5a3c' },
                 fruit: { size: 1, out: 0.56, wood: '#7b6b58', foot: '#6d6151', face: '#998d79', edge: '#bdb29b', thread: '#a4977c', nut: '#86613c', cap: '#b09371', point: '#4a3524' } },
        sit: { share: { green: 0.14, fruit: 0.14 }, most: { green: 260, fruit: 260 }, ends: { green: 0.12, fruit: 0.12 } },
      },
    },
  };

  // Nearly gone, or too young to bear any.
  const none = (p, T) => (p.opacity == null ? 1 : p.opacity) < 0.25 || !!(p.drawn && p.drawn.mature_h && p.height_m < T.young * p.drawn.mature_h);

  // The length of last year's twig that what hangs is on: bent a little at each
  // bud, and shut at its end by one that is a leaf's. {at: where each bud is,
  // out: the way each looks, dn: straight down, on: whether a bunch is there at all}.
  // `long`: how far what hangs reaches. On a twig cut to a shoot (`woodyTwig`) there
  // are fewer bunches, as far apart as on a whole one, and always one near its end.
  function twig(B, o, S, own, long, bunch) {
    const L = woodyTwig(o.v, o.H, long, S.len) - S.end[0], dn = woodyPlumb(o.v), r = own(0), side = o.v % 2 ? 1 : -1, n = S.at.length, room = Math.min(1, 1.06 * L / S.len);
    const pts = [[0, 0, 0]].concat(S.at.map((k, i) => [(i % 2 ? 1 : -1) * side * S.zig, L * k, 1.4 * S.zig * (r() - 0.5)]), [[0, L, 0]]);
    handTube(B.pig, pts, (k) => span(S.rad, k), B.n(6, 3), (k) => handLit(handMix(rgb(S.a), rgb(S.b), k * k), 0.06), 0.4);
    const bud = (at, ax, len, rad) => handLathe(B.pig, at, ax, handEgg(len, rad, B.n(5, 2), 0.7, 0.8), B.n(6, 3), (k, a) => handLit(handMix(rgb(S.scale), rgb(S.rim), 0.2 + 0.4 * k + 0.4 * Math.max(0, Math.sin(3 * a + 7 * k))), 0.08));
    bud(pts[n + 1], _hdUnit([0.14 * side, 1, 0]), S.end[0], S.end[1]);
    return { n: n, dn: dn, at: pts.slice(1, n + 1), bud: bud,
             on: (i) => Math.floor((i + 1) * room + 1e-6) > Math.floor(i * room + 1e-6) && !woodyPast(o.v, o.H, pts[i + 1][1], long),
             out: S.at.map((_, i) => { const a = bunch ? i * 2.39996 : 0.7 * (own(500 + i)() - 0.5), x = (i % 2 ? 1 : -1) * side; return _hdUnit(bunch ? [Math.sin(a), 0.75, Math.cos(a)] : [x * Math.cos(a), 0.55, Math.sin(a)]); }) };
  }

  // The threads of a bunch, all from one bud: out round `out` and then over, to
  // hang. Each is handed to `put` with where it ends and the way it is going there.
  function threads(B, own, i, many, at, out, dn, len, col, put) {
    const c = handLit(rgb(col), 0.45), foot = _hdAdd(at, _hdMul(out, 0.0024));
    for (let j = 0; j < many; j++) {
      const q = own(100 * (i + 1) + j), f = handRing(_hdUnit(_hdAdd(out, _hdMul(dn, 0.35))), j * 2.39996 + 0.5 * q(), 0.35 + 0.75 * Math.sqrt((j + 0.5) / many)), long = span(len, q());
      const to = _hdUnit(_hdAdd(dn, _hdAdd(_hdMul(f.t, 0.4), [0.3 * (q() - 0.5), 0.3 * (q() - 0.5), 0.3 * (q() - 0.5)])));
      const line = handPath(foot, f.t, to, long, B.n(3, 1), 0.7), end = handAlong(line, 1);
      if (B.whole()) handTube(B.pig, line, (k) => 0.00024 + 0.00012 * k, 3, c);
      else handSliver(B.pig, foot, _hdUnit(_hdSub(end.at, foot)), _hdPerp(end.dir), _hdLen(_hdSub(end.at, foot)), 0.0006, 1, c, c);
      put(end.at, B.whole() ? end.dir : _hdUnit(_hdAdd(end.dir, to)), q, j);
    }
  }

  // What a bunch came out of: the bud's scales, dark and dry-edged, standing off round its foot.
  function husk(B, S, at, out, r, n, len) {
    for (let j = 0; j < n; j++) {
      const f = handRing(out, j * 6.2832 / n + 1.2 * r(), 0.42 + 0.3 * r());
      handSheet(B.pig, at, f.t, f.n, { len: len * (0.8 + 0.4 * r()), wid: len * 0.85, rows: B.n(3, 1), cols: B.n(2, 1), profile: handOutline(0.45, 0.6, 0.9, 0.8), cup: 1.1, bend: [0.1, -0.25],
                                       col: (x) => handLit(handMix(rgb(S.scale), rgb(S.rim), 0.1 + 0.8 * x), 0.12) });
    }
  }

  // ── the elm's ──

  function elmFlowers(B, o, T) {
    const own = woodyOwn(o), S = T.flowers, W = twig(B, o, T.twig, own, S.stalk[1] + 0.008), many = S.many[(o.v * 3) % S.many.length], foot = rgb(S.foot), lip = rgb(S.lip);
    W.at.forEach((at, i) => {
      const r = own(i + 1), n = i < many.length && W.on(i) ? many[i] : 0;
      if (!n) { if (i < many.length) W.bud(at, W.out[i], 0.0042, 0.0016); return; }
      husk(B, T.twig, at, W.out[i], r, B.n(5, 2), 0.0056);
      threads(B, own, i, n, at, W.out[i], W.dn, S.stalk, S.thread, (p, d, q) => {
        const big = 0.86 + 0.3 * q(), bell = rgb(S.bell[Math.floor(q() * S.bell.length) % S.bell.length]), shade = 0.82 + 0.34 * q(), turn = q() * 6.283;
        const hue = (k) => handLit(_hdMul(k < 0.55 ? handMix(foot, bell, k * 1.8) : handMix(bell, lip, (k - 0.55) * 1.5), shade), 0.4);
        if (!B.whole()) {
          // (Its mouth is as wide as its anthers are out, so what is seen of both across a garden is there.)
          handStar(B.pig, _hdAdd(p, _hdMul(d, -0.0004)), _hdMul(d, -1), turn, 4, [0.0021 * big, -0.0036 * big], null, hue(0.25), handLit(handMix(lip, rgb(S.anther[0]), 0.45), 0.3));
          const f = handRing(d, turn, 0.5);
          handKite(B.pig, _hdAdd(p, _hdMul(d, 0.0032 * big)), f.t, _hdCross(d, f.r), 0.0032, 0.0021, 0.5, handLit(rgb(S.silk), 0.45), handLit(rgb(S.anther[1]), 0.2));
          return;
        }
        handLathe(B.pig, p, d, [[-0.0003, 0.0003], [0.0010, 0.0010], [0.0024, 0.0013], [0.0034 * big, 0.0017 * big]], 6, hue);
        const mouth = _hdAdd(p, _hdMul(d, 0.0029 * big)), silk = handLit(rgb(S.silk), 0.6), dark = rgb(S.anther[q() < 0.6 ? 0 : 1]);
        for (let j = 0; j < 7; j++) {
          const f = handRing(d, turn + j * 0.8976 + 0.4 * q(), 0.12 + 0.5 * q()), out = 0.0022 + 0.0015 * q(), end = _hdAdd(mouth, _hdMul(f.t, out)), side = _hdCross(d, f.r);
          handSliver(B.pig, mouth, f.t, side, out, 0.0002, 1, silk, silk);
          handStar(B.pig, _hdAdd(end, _hdMul(f.t, 0.0006)), f.t, turn + j, 3, [0.0006, -0.0005], null, handLit(_hdMul(dark, 1.25), 0.2), handLit(dark, 0.15));
        }
        for (const s of [-1, 1]) {
          const f = handRing(d, turn + 0.9, 0.3 * s);
          handKite(B.pig, mouth, f.t, _hdCross(d, f.r), 0.0024, 0.0012, 0.6, handLit(rgb(S.style), 0.6), handLit(rgb(S.style), 0.6));
        }
      });
    });
  }

  function elmSeeds(B, o, T) {
    const own = woodyOwn(o), S = T.seeds, L = S.looks[o.stage] || S.looks.fruit, W = twig(B, o, T.twig, own, S.stalk[1] + S.size), many = S.many[(o.v * 3) % S.many.length];
    const wing = rgb(L.wing), edge = rgb(L.edge), seed = rgb(L.seed), hair = handLit(rgb(L.hair), 0.8);
    W.at.forEach((at, i) => {
      const r = own(i + 1), n = i < many.length && W.on(i) ? Math.round(many[i] * L.share * (L.share < 1 ? 0.5 + r() : 1)) : 0;
      if (!n) { if (i < many.length) W.bud(at, W.out[i], 0.0042, 0.0016); return; }
      if (B.whole()) husk(B, T.twig, at, W.out[i], r, 3, 0.004);
      threads(B, own, i, n, at, W.out[i], W.dn, S.stalk, L.thread, (p, d, q) => {
        // A flat oval on its thread's end, broadest at its middle, where the seed is, and hair all round.
        const len = S.size * (0.82 + 0.32 * q()), wid = len * S.wide / S.size, f = handRing(d, q() * 6.283, 1.5708), up = f.r, side = _hdCross(up, d), shade = 0.86 + 0.26 * q(), out = handOutline(0.5, 0.2, 0.62, 0.66), curl = 0.5 * (q() - 0.5);
        const hue = (x, u) => { const m = Math.hypot((x - 0.5) / 0.27, u / 0.62); return handLit(_hdMul(m < 1 ? handMix(seed, wing, 0.55 * m * m) : handMix(wing, edge, Math.min(1, m - 1)), shade), 0.75); };
        handSheet(B.pig, p, d, up, { len: len, wid: wid, rows: B.n(6, 3), cols: B.n(2, 1), profile: out, cup: 0.4 * (q() - 0.5), bend: [0, curl], col: B.whole() ? hue : (x) => handLit(_hdMul(x > 0.2 && x < 0.8 ? handMix(seed, wing, 0.55) : edge, shade), 0.75) });
        if (!B.whole()) return;
        handStar(B.pig, _hdAdd(p, _hdMul(d, -0.0008)), _hdMul(d, -1), 0, 4, [0.0011, -0.0019], null, handLit(rgb(L.cup), 0.2), handLit(rgb(L.cup), 0.3));
        // The bulge of the seed, on the face it shows most, and the two points of its notch.
        const mid = _hdAdd(_hdAdd(p, _hdMul(d, 0.5 * len)), _hdMul(up, 0.12 * len * curl));
        handStar(B.pig, _hdAdd(mid, _hdMul(up, 0.0008)), up, 0.4, 5, [0.24 * len, -0.0006], null, handLit(_hdMul(handMix(seed, edge, 0.25), shade), 0.6), handLit(_hdMul(seed, shade), 0.6));
        for (const s of [-1, 1]) {
          const rim = [];
          for (let j = 0; j <= 7; j++) { const x = 0.05 + 0.93 * j / 7, a = curl * x * 0.5; rim.push(_hdAdd(_hdAdd(p, _hdMul(d, len * x * Math.cos(a))), _hdAdd(_hdMul(up, len * x * Math.sin(a)), _hdMul(side, 0.46 * wid * out(x) * s)))); }
          handFringe(B.fuzz, rim, (k) => _hdUnit(_hdAdd(_hdMul(side, s * Math.max(0.15, 1 - 1.1 * Math.pow(Math.abs(k - 0.5) * 2, 2))), _hdMul(d, 1.3 * (k - 0.4)))), 0.0015, hair, handRun(HAND_SILK, 0.6, q()), 0);
          handSliver(B.pig, _hdAdd(p, _hdMul(d, 0.97 * len)), _hdUnit(_hdAdd(d, _hdMul(side, 0.35 * s))), side, 0.0014, 0.0009, 0, handLit(rgb(L.tip), 0.4), handLit(rgb(L.tip), 0.4));
        }
      });
    });
  }

  // ── the oak's ──

  // One loose string of beads: small clusters of flowers standing off a thread all round it.
  function beads(B, line, S, q) {
    const green = rgb(S.green), gold = rgb(S.gold), dry = rgb(S.dry);
    if (!B.whole()) {
      woodyCob(B.pig, line, (k) => S.bead * (1.75 - 0.5 * k), 4, 5, 0.5, (k, up) => handLit(up ? handMix(gold, green, 0.3) : _hdMul(green, 0.62), 0.45));
      return;
    }
    handTube(B.pig, line, 0.00035, 3, handLit(rgb(S.axis), 0.4));
    // (Eight blunt lumps round a middle, a flower or two each: a ball of the same size was a bead on a string.)
    for (let i = 0; i < S.beads; i++) {
      const k = 0.07 + 0.92 * (i + 0.5) / S.beads, a = handAlong(line, k), f = handRing(a.dir, i * 2.39996 + 0.7 * q(), 1.35), r = S.bead * (0.78 + 0.4 * q()) * (1 - 0.32 * k), mid = _hdAdd(a.at, _hdMul(f.t, 0.62 * r)), own = 0.86 + 0.28 * q(), old = q() > 0.88;
      for (let j = 0; j < 8; j++) {
        const g = handRing(f.t, i + j * 2.39996, Math.acos(1 - 1.75 * (j + 0.5) / 8)), out = r * (0.78 + 0.4 * q()), c = _hdMul(old ? dry : handMix(green, gold, 0.15 + 0.95 * q()), own);
        handStar(B.pig, _hdAdd(mid, _hdMul(g.t, out)), g.t, i + j, 3, [0.62 * r, -0.62 * out], null, handLit(_hdMul(c, 1.14), 0.5), handLit(_hdMul(c, 0.62), 0.35));
      }
    }
  }

  // A leaf just out: folded up along its rib, grey with down, its lobes already there.
  function young(B, at, dir, up, len, S, q) {
    const lobes = 3.5, out = handOutline(0.6, 0.14, 0.75, 0.9), face = rgb(S.face), rib = rgb(S.rib), back = rgb(S.back), c = 0.9 + 0.2 * q();
    handSheet(B.pig, at, dir, up, { len: len, wid: len * S.wide * 2, rows: B.n(12, 2), cols: 2, cup: 1.15 + 0.35 * q(), bend: [0.15, 0.1 - 0.75 * q()], twist: (x) => 0.5 * (c - 1) * x,
      profile: B.whole() ? (x) => out(x) * (1 - 0.5 * Math.pow(0.5 + 0.5 * Math.cos(6.2832 * lobes * x + 0.6), 1.6) * Math.min(1, 6 * x)) : out,
      col: (x, u) => handLit(_hdMul(handMix(rib, face, Math.min(1, Math.abs(u) * 1.6)), c), 0.6), back: () => _hdMul(back, c) });
  }

  function oakCatkins(B, o, T) {
    const own = woodyOwn(o), S = T.catkins, W = twig(B, o, T.twig, own, S.len[1], true), many = S.many[(o.v * 3) % S.many.length];
    W.at.forEach((at, i) => {
      const r = own(i + 1), n = W.on(i) ? many[i] : 0, out = W.out[i];
      if (!n) { W.bud(at, out, 0.0042, 0.0018); return; }
      husk(B, T.twig, at, out, r, B.n(4, 1), 0.0048);
      for (let j = 0; j < n; j++) {
        const q = own(100 * (i + 1) + j), f = handRing(_hdUnit(_hdAdd(out, _hdMul(W.dn, 0.2))), j * 6.2832 / n + 1.1 * q(), 0.75 + 0.35 * q()), sway = () => 0.34 * (q() - 0.5);
        beads(B, handPath(_hdAdd(at, _hdMul(out, 0.002)), f.t, _hdUnit(_hdAdd(W.dn, [sway(), sway(), sway()])), span(S.len, q()), B.n(9, 5), 0.38), S, q);
      }
      for (let j = 0, m = i > W.n - 3 ? B.n(3, 2) : 1; j < m; j++) {
        const q = own(100 * (i + 1) + 50 + j), f = handRing(_hdUnit(_hdAdd(out, [0, 0.7, 0])), j * 2.2 + i, 0.2 + 0.4 * q());
        young(B, _hdAdd(at, _hdMul(out, 0.0025)), f.t, f.n, span(S.leaf.len, q()) * Math.min(1, (o.H - at[1]) / 0.03 + 0.55), S.leaf, q);
      }
    });
  }

  // One acorn from `at` along `d`: a cup of overlapping scales, those at its
  // mouth drawn out into threads that curl back, and the nut in it. Green, the
  // threads close over the nut and there is little to see of it.
  function acorn(B, at, d, S, L, q) {
    const z = L.size * (0.88 + 0.24 * q()), R = S.cup * z, D = S.deep * z, shut = L.out < 0.3, whole = B.whole(), turn = q() * 6.283, foot = rgb(L.foot), face = rgb(L.face), edge = rgb(L.edge), thread = rgb(L.thread);
    const bowl = (k) => R * Math.pow(Math.sin(1.5708 * Math.min(1, 0.12 + 0.95 * k)), 0.62) * (shut && k > 0.7 ? 1 - 0.75 * (k - 0.7) : 1), mouth = shut ? 0.62 * R : 0.93 * R;
    // The nut first: its foot is in the cup, and what stands out of it is an egg with a small point.
    const long = S.nut[0] * z, wide = S.nut[1] * z, from = _hdAdd(at, _hdMul(d, D + (L.out - 1) * long)), nut = rgb(L.nut), cap = rgb(L.cap);
    handLathe(B.pig, from, d, handEgg(long, wide, whole ? 9 : 4, 1.05, 0.62), whole ? 14 : 6, (k, a) => handLit(k > 0.985 ? rgb(L.point) : _hdMul(handMix(nut, cap, 0.12 + 0.75 * Math.pow(k, 5) + 0.14 * Math.sin(a * 9 + turn)), 0.88 + 0.14 * Math.sin(a * 5 + 2 * k)), 0.12));
    if (whole && !shut) handLathe(B.pig, _hdAdd(from, _hdMul(d, 0.985 * long)), d, [[0, 0.0011 * z], [0.0009 * z, 0.0006 * z], [0.0022 * z, 0]], 5, () => handLit(rgb(L.point), 0.1));
    // The cup.
    const rings = whole ? 6 : 3, prof = [[0, 0]];
    for (let i = 0; i <= rings; i++) prof.push([D * i / rings, bowl(i / rings) * (i === rings ? mouth / bowl(1) : 1) * 0.97]);
    handLathe(B.pig, at, d, prof, whole ? 14 : 7, (k) => handLit(handMix(foot, face, whole ? 0.25 * k : 0.35 + 0.4 * k), 0.08));
    if (whole) {
      for (let i = 0; i < 74; i++) {
        const k = Math.sqrt((i + 0.5) / 74), f = handRing(d, turn + i * 2.39996, 0.35 + 0.95 * (1 - k)), side = _hdCross(d, f.r), len = D * (0.27 + 0.16 * k), own = 0.82 + 0.34 * ((i * 0.618) % 1);
        const o1 = _hdAdd(_hdAdd(at, _hdMul(d, D * k - 0.5 * len)), _hdMul(f.r, bowl(k) * 0.98)), b = B.pig.pos.length / 3, w = 0.5 * R * (0.2 + 0.18 * k);
        const put = (y, x, lift, c) => _hdVert(B.pig, _hdAdd(_hdAdd(o1, _hdMul(f.t, len * y)), _hdAdd(_hdMul(side, w * x), _hdMul(f.r, 0.0007 * z * lift))), handLit(_hdMul(c, own), 0.12), 9, 0);
        put(0, 0, 0, foot); put(0.55, 1, 0.2, face); put(1, 0, 0.9, edge); put(0.55, -1, 0.2, face); put(0.55, 0, 1.2, face);
        for (let e = 0; e < 4; e++) B.pig.idx.push(b + 4, b + e, b + (e + 1) % 4);
      }
    }
    // The fringe: shut over the mouth while it is green, out and back when the nut fills it.
    const n = whole ? 78 : 13;
    for (let i = 0; i < n; i++) {
      const row = i % 3, f = handRing(d, turn + i * 6.2832 * (whole ? 3 : 1) / n + 0.25 * q(), shut ? 0.1 - 0.5 * q() : 0.5 + 0.3 * row + 0.35 * q()), len = span(S.fringe, q()) * z * (whole ? 1 : 1.15), c = _hdMul(thread, 0.8 + 0.4 * q());
      const root = _hdAdd(_hdAdd(at, _hdMul(d, D * (1 - 0.1 * row))), _hdMul(f.r, (row ? bowl(1 - 0.1 * row) : mouth) * 0.97));
      if (whole) handSheet(B.pig, root, f.t, f.n, { len: len, wid: 0.0011 * z, rows: 3, cols: 1, profile: (x) => 1 - 0.6 * x, bend: shut ? [0.2, 0.9 + 0.9 * q()] : [0.5, -1.1 - 1.3 * q()], twist: 1.6 * (q() - 0.5), col: (x) => handLit(_hdMul(c, 0.72 + 0.38 * x), 0.3) });
      else handSliver(B.pig, root, f.t, _hdCross(d, f.r), len, 0.0052 * z, 0, handLit(_hdMul(c, 0.8), 0.25), handLit(c, 0.3));
    }
  }

  function acorns(B, o, T) {
    const own = woodyOwn(o), S = T.acorns, L = S.looks[o.stage] || S.looks.fruit, r0 = own(0), n = S.each[o.v % S.each.length], a0 = 0.6 * (r0() - 0.5);
    for (let j = 0; j < n; j++) {
      const q = own(j + 1), a = a0 + (n > 1 ? (j ? 0.95 : -0.95) : 0), out = [Math.sin(a), 0, Math.cos(a)], low = 0.75 + 0.45 * q();
      const line = handPath([0, 0, 0], _hdUnit(_hdAdd(out, [0, 0.5, 0])), _hdUnit(_hdAdd(_hdMul(out, 0.75), [0, low, 0])), span(S.stalk, q()) * L.size, B.n(4, 2), 0.8), end = handAlong(line, 1);
      handTube(B.pig, line, (k) => 0.0013 + 0.0007 * k * k, B.n(6, 3), handLit(rgb(L.wood), 0.1));
      acorn(B, _hdAdd(end.at, _hdMul(end.dir, -0.0005)), end.dir, S, L, q);
    }
  }

  // ── their year ──

  const flowering = (T) => (p, month) => { const b = none(p, T) ? null : woodyYear(p, month).bloom; return b !== null && b >= 0 && b <= 1 ? 'flower' : ''; };
  // An elm's seeds are ripe before its leaves are grown: green in the first of their months, straw in the last.
  const seeding = (T) => (p, month) => { const f = none(p, T) ? null : woodyYear(p, month).fruit; return f === null || f < 0 || f > 1 ? '' : f === 1 ? 'late' : 'fruit'; };
  // An oak's are there in their cups two months before they are ripe.
  const nutting = (T) => (p, month) => { const f = none(p, T) ? null : woodyYear(p, month).fruit; return f === null || f < -2 || f > 1 ? '' : f < 0 ? 'green' : 'fruit'; };

  const of = (v) => (typeof v === 'object' ? (s) => v[s] || 0 : v);
  const along = (T, S, name, stage, tile, twigs, build) => ({ name: name, len: T.twig.len, wid: T.twig.wid, variants: 2 * SLOPES, slopes: RISE, tile: tile, stage: stage(T), build: (B, o) => build(B, o, T),
                                                              sit: { share: of(S.share), most: of(S.most), ends: of(S.ends), how: 'along', back: 1, twig: twigs } });
  for (const key in KINDS) {
    const T = KINDS[key], parts = [];
    if (T.flowers) parts.push(along(T, T.flowers.sit, 'flowers', flowering, 192, 'whole', elmFlowers));
    if (T.seeds) parts.push(along(T, T.seeds.sit, 'seeds', seeding, 192, 'beside', elmSeeds));
    if (T.catkins) parts.push(along(T, T.catkins.sit, 'catkins', flowering, 192, 'beside', oakCatkins));
    if (T.acorns) parts.push({ name: 'acorns', len: T.acorns.len, wid: T.acorns.wid, variants: 5, tile: 128, stage: nutting(T), build: (B, o) => acorns(B, o, T),
                               sit: { share: of(T.acorns.sit.share), most: of(T.acorns.sit.most), ends: of(T.acorns.sit.ends), how: 'hang', back: 0 } });
    WOODY_MODELS[key] = { key: key, makes: { flowers: true, fruit: true }, spread: 1, parts: parts };
  }
})();

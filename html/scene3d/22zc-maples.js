// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// Design principle P13 (a native planting has to be loved to survive: beauty
// is the mechanism) and P5 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The Manitoba Maple and the Douglas Maple (V5.17, F402); the Green Ash (V5.39, F585); and
//    the Amur Maple of a yard (V5.46, F588) ──────────────────────────────────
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
// **The Green Ash** is no maple, and is a row here because what it carries stands
// as theirs does: out of paired buds on a bare twig, a male's and a female's on
// trees of their own. His are tight golden-brown balls and then loose brown
// tassels (72545776, 10455959, 10455964); hers, an ESTIMATE, looser and greener.
// Her keys hang by the dozen, each one seed with its wing on beyond it like a
// paddle's blade (`one`: 140307032, 85870746), light green all summer, tan in
// September and straw-brown on the bare tree until spring (112736793, 111747773,
// 61578750). Most ashes on a street are garden kinds chosen for having none:
// `females`, about one in three, an ESTIMATE.
//
// **The Amur Maple** flowers when its leaves are out: at the end of every shoot an
// upright head as broad as a child's fist, thirty or forty round yellow-green buds
// on thread stalks off red ones, opening cream, each with a halo of curling white
// stamens (675109031, 509443992). Then it is the red of its keys that one knows it
// by, from July till its leaves are as red themselves: four to ten pairs in a
// bunch on red stalks, their broad wings hanging side by side (90450166, 570747976;
// scarlet on the Tatarian of a street, 702458053, 153407304). They have faded to a
// dusty rose and tan in September (10874650, 159020213), are brown by October, and
// most of them are still on the bare tree when it has snowed (754838142).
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
      twig: { len: 0.17, wid: 0.15, at: [0.3, 0.63, 0.97], rad: [0.0027, 0.0021], a: '#a19ba0', b: '#969a76', tone: [0.35, 0.85, 0.6, 0.2], ring: '#b39c8e', scale: '#7a4440', rim: '#c09a88', scales: [3, 0.0062] },
      male: {
        bud: { many: [18, 21, 15, 19], len: [0.004, 0.019], open: [0.1, 1.2], hang: 0.8, size: 1.15 },
        flower: { many: [17, 20, 15, 18], len: [0.028, 0.056], open: [0.1, 0.8], hang: 1, size: 1.05 },
        thread: ['#e0bda8', '#c9958a'], cup: '#a99a62', anther: ['#8c3532', '#a1483a', '#73282b'], spent: ['#3a2623', '#5c3630'], old: { bud: 0, flower: 0.5 },
      },
      female: {
        bud: { many: [7, 9, 6, 8], len: [0.004, 0.009], open: [0.1, 1.0], hang: 0.3, size: 0.45 },
        flower: { many: [8, 9, 7, 9], len: [0.02, 0.036], open: [0.15, 0.8], hang: 1, size: 1 },
        thread: ['#c9cf90', '#b4bf6e'], ovary: '#9db257', wing: '#b9c777', stigma: '#c9808a',
      },
      leaf: { len: [0.020, 0.034], stem: 0.55, wide: 0.36, lobes: [[0, 1, 1], [0.8, 0.42, 0.78], [-0.8, 0.42, 0.78]], from: 'flower', face: '#93aa42', rib: '#b9c46c', back: '#a9b662', blush: '#a88a4c' },
      sit: { share: 0.6, most: 800, ends: 0.7 },
      keys: {
        len: 0.17, wid: 0.096, axis: [0.06, 0.092], many: [9, 11, 8, 10, 7], stalk: [0.014, 0.027], part: 0.34, nut: [0.0125, 0.0021], wing: [0.027, 0.0118],
        looks: {
          green: { share: 1, stem: '#a9b569', nut: '#93a852', wing: '#b9c57c', edge: '#a3b264', blush: '#d6a08a', rose: 0.55 },
          fruit: { share: 1, stem: '#b0ad6c', nut: '#a3a358', wing: '#cbc88c', edge: '#b0aa6a', blush: '#cfb284', rose: 0.4 },
          late: { share: 0.9, stem: '#a08560', nut: '#a2835a', wing: '#cdb78e', edge: '#a3875c', blush: '#bd9f74', rose: 0.35 },
          held: { share: 0.8, stem: '#7f6243', nut: '#85592f', wing: '#b09a78', edge: '#83623d', blush: '#8e744f', rose: 0.45 },
        },
        sit: { share: { green: 0.26, fruit: 0.26, late: 0.26, held: 0.24 }, most: 460, ends: { green: 0.3, fruit: 0.3, late: 0.3, held: 0.4 } },
      },
    },
    'acer glabrum': {
      young: 0.35,
      twig: { len: 0.15, wid: 0.13, at: [0.36, 0.95], rad: [0.0017, 0.0014], a: '#5e3030', b: '#84403f', tone: [0.3, 0.8, 0.5], ring: '#a86a5c', scale: '#b0404a', rim: '#d9d59a', scales: [5, 0.0165] },
      stars: { many: [11, 14, 9, 12], len: [0.009, 0.023], open: [0.1, 1.15], hang: 0.72, size: 0.0048, thread: ['#b4c256', '#b9c34c'], sepal: '#c3cc42', petal: '#d9da55', heart: '#9fae34', anther: '#dccb4c' },
      leaf: { len: [0.018, 0.03], stem: 0.35, wide: 0.5, lobes: [[0, 1, 1], [0.7, 1, 0.84], [-0.7, 1, 0.84]], from: 'flower', face: '#8db040', rib: '#b9cb66', back: '#a6bf60', blush: '#9fa040' },
      sit: { share: 0.55, most: 700, ends: 0.6 },
      keys: {
        len: 0.088, wid: 0.078, axis: [0.010, 0.022], many: [5, 6, 4, 7, 5], stalk: [0.012, 0.024], part: 0.4, nut: [0.0072, 0.0024], wing: [0.0205, 0.0108],
        looks: {
          green: { share: 1, stem: '#a9905c', nut: '#9fb058', wing: '#c3cc80', edge: '#adb868', blush: '#cf8a7c', rose: 0.7 },
          fruit: { share: 1, stem: '#a06a50', nut: '#aaa460', wing: '#cfc890', edge: '#b3a868', blush: '#cc9f86', rose: 0.6 },
          late: { share: 0.95, stem: '#8f5a40', nut: '#a98a54', wing: '#d2b581', edge: '#a98650', blush: '#c29a66', rose: 0.35 },
          held: { share: 0.7, stem: '#7d4a3a', nut: '#93733f', wing: '#c3a573', edge: '#8f6d42', blush: '#a5845a', rose: 0.35 },
        },
        sit: { share: { green: 0.2, fruit: 0.2, late: 0.2, held: 0.07 }, most: 320, ends: { green: 0.26, fruit: 0.26, late: 0.26, held: 0.1 } },
      },
    },
    'acer ginnala': {
      young: 0.25,
      heads: { len: 0.1, wid: 0.1, stem: 0.048, thick: 0.00075, rays: [9, 8, 10, 8], ray: [0.026, 0.014], lean: [1.12, 0.3], many: [48, 40, 54, 36], stalk: [0.0075, 0.0125], open: [0.74, 0.6, 0.84, 0.66],
               wood: '#a8605a', thread: '#c3c27c', bud: ['#b6c05c', '#e0dfa0'], petal: '#f8f4dc', eye: '#cdcf78', stamen: '#fbf9ec', head: '#ecdf94', size: 0.0031,
               ovary: '#a9a65a', wing: '#cf8f86', stigma: '#b56a6a' },
      sit: { share: 0.8, most: 640, ends: 0.66 },
      keys: {
        len: 0.118, wid: 0.125, axis: [0.022, 0.038], many: [14, 17, 11, 18, 15], stalk: [0.024, 0.044], part: 0.22, broad: true, nut: [0.0078, 0.0024], wing: [0.0212, 0.0122],
        looks: {
          green: { share: 1, stem: '#a65a5c', nut: '#a3965a', wing: '#cf9792', edge: '#c07c7c', blush: '#bb5368', rose: 0.85 },
          fruit: { share: 1, stem: '#99474a', nut: '#98634e', wing: '#c96c78', edge: '#ab4654', blush: '#ab3046', rose: 0.75 },
          late: { share: 1, stem: '#8d5f4c', nut: '#94694b', wing: '#c9a088', edge: '#a87a62', blush: '#bd7070', rose: 0.45 },
          held: { share: 0.8, stem: '#58403a', nut: '#654a3c', wing: '#8d6e5a', edge: '#6d5244', blush: '#764e42', rose: 0.45 },
        },
        sit: { share: { green: 0.74, fruit: 0.84, late: 0.84, held: 0.55 }, most: 860, ends: { green: 0.68, fruit: 0.82, late: 0.82, held: 0.48 } },
      },
    },
    'fraxinus pennsylvanica': {
      young: 0.3, sexes: true, females: 0.34, one: true,
      twig: { len: 0.16, wid: 0.14, at: [0.27, 0.58, 0.88], rad: [0.0034, 0.0029], a: '#928b7e', b: '#8a8474', tone: [0.35, 0.85, 0.6, 0.2], ring: '#a89f8f', scale: '#5a3d2c', rim: '#8f6c4a', scales: [4, 0.0075] },
      male: {
        bud: { many: [22, 25, 19, 23], len: [0.003, 0.0105], open: [0.1, 1.45], hang: 0.08, size: 0.95 },
        flower: { many: [25, 28, 22, 26], len: [0.008, 0.027], open: [0.1, 1.3], hang: 0.5, size: 0.9 },
        thread: ['#a9a35e', '#98894f'], cup: '#8f7f48', anther: ['#96733a', '#7f4f3a', '#a5853f'], spent: ['#4d3527', '#6d4c35'], old: { bud: 0.08, flower: 0.5 },
      },
      female: {
        bud: { many: [14, 17, 12, 16], len: [0.005, 0.017], open: [0.1, 1.1], hang: 0.1, size: 0.5 },
        flower: { many: [16, 19, 13, 17], len: [0.016, 0.042], open: [0.12, 0.8], hang: 0.75, size: 0.78 },
        thread: ['#abb067', '#a3a95e'], ovary: '#8fa04c', wing: '#a9b860', stigma: '#8f4f50',
      },
      leaf: { len: [0.018, 0.03], stem: 0.9, wide: 0.34, lobes: [[0, 1, 1], [0.75, 0.72, 0.85], [-0.75, 0.72, 0.85], [0.85, 0.36, 0.7], [-0.85, 0.36, 0.7]], from: 'flower', face: '#93a856', rib: '#b6bd78', back: '#a9b66e', blush: '#9a8a52' },
      sit: { share: 0.55, most: 760, ends: 0.6 },
      keys: {
        len: 0.175, wid: 0.15, axis: [0.055, 0.09], many: [22, 25, 18, 27, 21], stalk: [0.012, 0.03], part: 0, nut: [0.0165, 0.0013], wing: [0.0335, 0.0066],
        looks: {
          green: { share: 1, stem: '#9fae60', nut: '#8fa84e', wing: '#a9bf66', edge: '#98ae58', blush: '#b7bf74', rose: 0.3 },
          fruit: { share: 1, stem: '#a3ab64', nut: '#9aa957', wing: '#b6c272', edge: '#a5b162', blush: '#c2bd78', rose: 0.35 },
          late: { share: 0.95, stem: '#9a8556', nut: '#a08650', wing: '#c6af77', edge: '#ab9159', blush: '#b99a62', rose: 0.35 },
          held: { share: 0.8, stem: '#78644c', nut: '#7f6647', wing: '#b39f80', edge: '#8f795a', blush: '#97836a', rose: 0.4 },
        },
        sit: { share: { green: 0.5, fruit: 0.5, late: 0.48, held: 0.36 }, most: 640, ends: { green: 0.5, fruit: 0.5, late: 0.48, held: 0.46 } },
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
        const f = handRing(d, turn + j * 6.2832 / n + 0.5 * q(), 0.1 + 0.3 * q()), len = 0.0042 * z * (0.8 + 0.4 * q()), side = _hdCross(d, f.r), c = _hdMul(hue, own * (0.82 + 0.36 * q()));
        handKite(B.pig, _hdAdd(p, _hdMul(f.t, 0.0007)), f.t, side, len, 0.0014 * z, 0.74, handLit(_hdMul(c, 0.72), 0.25), handLit(c, 0.35));
        handKite(B.pig, _hdAdd(p, _hdMul(f.t, 0.0007)), f.t, f.n, len, 0.0013 * z, 0.74, handLit(_hdMul(c, 0.62), 0.25), handLit(_hdMul(c, 1.12), 0.35));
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

  // An Amur Maple's head, upright on the end of a shoot among its grown leaves: rays off a red stem, the lowest the longest and the
  // furthest out, and at the end of each a handful of flowers, some shut. In the last of their months most have a key begun.
  function head(B, o, T) {
    const own = woodyOwn(o), r = own(0), H = T.heads, v = o.v % 4, late = o.stage === 'late', n = H.rays[v], turn = r() * 6.283, wood = rgb(H.wood), pale = rgb(H.thread), key = begun(B, H);
    const line = handPath([0, 0, 0], [0, 1, 0], _hdUnit([0.35 * (r() - 0.5), 1, 0.35 * (r() - 0.5)]), H.stem, 4, 1), P = B.pig;
    handTube(P, line, (k) => H.thick * (1 - 0.3 * k), B.n(5, 3), (k) => handLit(handMix(wood, pale, 0.4 * k), 0.2));
    for (let i = 0; i < n; i++) {
      const q = own(i + 1), k = i / (n - 1), at = handAlong(line, 0.42 + 0.58 * k), f = handRing(at.dir, turn + i * 2.39996 + 0.4 * (q() - 0.5), i === n - 1 ? 0.1 : span(H.lean, k)), long = span(H.ray, k) * (0.88 + 0.24 * q());
      const end = _hdAdd(at.at, _hdMul(f.t, long)), many = Math.round(H.many[v] / n + 0.6 * (q() - 0.5));
      if (B.whole()) handTube(P, [at.at, end], H.thick * 0.6, 3, (c) => handLit(handMix(wood, pale, 0.3 + 0.5 * c), 0.25));
      else handSliver(P, at.at, f.t, f.n, long, H.thick * 2, 1, handLit(wood, 0.25), handLit(pale, 0.3));
      for (let j = 0; j < many; j++) {
        const g = handRing(f.t, turn + j * 2.39996 + 0.5 * q(), 0.15 + 0.95 * Math.sqrt(j / many)), tip = _hdAdd(end, _hdMul(g.t, span(H.stalk, q()))), d = _hdUnit(_hdAdd(g.t, [0, 0.35, 0])), z = H.size * (0.88 + 0.24 * q()), c = 0.92 + 0.16 * q();
        if (B.whole()) handSliver(P, end, g.t, _hdPerp(g.t), _hdLen(_hdSub(tip, end)), 0.0005, 1, handLit(pale, 0.35), handLit(pale, 0.35));
        if (late && q() < 0.66) { key(tip, d, q, 0.8 + 0.35 * q()); continue; }
        if (!late && q() > H.open[v]) { woodyBall(P, _hdSub(tip, _hdMul(d, z * 0.4)), d, z * 1.35, z * 0.62, B.n(6, 3), B.n(3, 1), (y) => handLit(_hdMul(handMix(rgb(H.bud[0]), rgb(H.bud[1]), y), c), 0.45)); continue; }
        const white = handLit(_hdMul(rgb(H.petal), c), 0.65), eye = handLit(rgb(H.eye), 0.5), spin = q() * 6.283;
        handStar(P, tip, d, spin, 5, [z * B.n(1, 1.75), z * 0.25], [z * B.n(0.45, 1.0), z * 0.05], eye, white, B.n(0.2, 0));
        if (!B.whole()) continue;
        handStar(P, _hdAdd(tip, _hdMul(d, z * 0.12)), d, spin, 5, [z * 0.42, -z * 0.05], null, eye, eye);
        // Its stamens stand out past its petals, each bowed over to its yellow head.
        for (let m = 0; m < 8; m++) {
          const s = handRing(d, spin + m * 0.7854, 0.45 + 0.5 * q()), far = z * (1.7 + 0.6 * q()), side = _hdCross(d, s.r), up = handLit(rgb(H.stamen), 0.6), tipAt = _hdAdd(tip, _hdMul(s.t, far));
          handSliver(P, tip, s.t, m % 2 ? side : s.n, far, 0.0003, 1, up, up);
          handKite(P, _hdSub(tipAt, _hdMul(s.r, z * 0.16)), s.r, side, z * 0.34, z * 0.26, 0.5, handLit(rgb(H.head), 0.4), handLit(rgb(H.head), 0.4));
        }
      }
    }
  }

  // A leaf just out: three leaflets or three lobes, folded along their ribs and toothed.
  function young(B, at, dir, up, S, q, big) {
    const len = span(S.len, q()) * big, side = _hdUnit(_hdCross(dir, up)), stem = S.stem * len, c = 0.88 + 0.24 * q(), blush = 0.5 * q();
    const face = _hdMul(handMix(rgb(S.face), rgb(S.blush), blush), c), rib = _hdMul(rgb(S.rib), c), back = _hdMul(rgb(S.back), c);
    if (stem > 0) handSliver(B.pig, at, dir, side, stem * 1.05, 0.0013, 1, handLit(rib, 0.4), handLit(rib, 0.4));
    for (const [ang, far, size] of S.lobes) {
      const d = _hdUnit(_hdAdd(_hdMul(dir, Math.cos(ang)), _hdMul(side, Math.sin(ang)))), from = _hdAdd(at, _hdMul(dir, stem * far)), long = len * size, out = handOutline(0.42, 0.16, 1.05, 0.9);
      if (!B.whole()) { handKite(B.pig, from, d, _hdCross(d, up), long, long * S.wide * 0.8, 0.42, handLit(face, 0.6), handLit(back, 0.6)); continue; }
      handSheet(B.pig, from, d, up, { len: long, wid: long * S.wide, rows: 9, cols: 2, uv: 'leaf', cup: 0.75 + 0.4 * q(), bend: [0.25, -0.35 - 0.7 * q()], twist: (x) => 0.6 * (c - 1) * x,
        profile: (x) => out(x) * (x > 0.2 && x < 0.95 && Math.round(9 * x) % 2 ? 0.74 : 1.06), col: (x, u) => handLit(_hdMul(handMix(rib, face, Math.min(1, Math.abs(u) * 1.5)), Math.round(9 * x) % 2 ? 0.86 : 1.06), 0.6), back: () => back });
    }
  }

  function flowers(B, o, T) {
    const own = woodyOwn(o), M = T.sexes ? T[o.kind === 'male' ? 'male' : 'female'] : T.stars, G = T.sexes ? M[o.stage] : M;
    const leafy = o.stage === T.leaf.from, W = twig(B, o, T.twig, own, G.len[1] + 0.008, leafy ? 0.95 * T.leaf.len[1] * (1 + T.leaf.stem) : 0), put = !T.sexes ? star(B, M) : o.kind === 'male' ? anthers(B, M, o.stage) : begun(B, M);
    for (const N of W.nodes) {
      const r = own(N.i);
      husk(B, T.twig, N.at, N.out, r);
      threads(B, own, N, G, M.thread, W.dn, o.v, put);
      if (!leafy) {
        // (Out of the end buds of the first month's, still folded: 375486663.)
        if (T.sexes && N.last) for (let j = 0; j < 2; j++) { const q = own(100 * N.i + 60 + j), f = handRing(_hdUnit(_hdAdd(N.out, [0, 0.8, 0])), j * 3.1416, 0.16); young(B, N.at, f.t, f.n, T.leaf, q, 0.55); }
        continue;
      }
      // Its first leaves stand up out of the same bud, two of them, the end pair's the larger.
      const sky = _hdMul(W.dn, -1);
      for (let j = 0; j < 2; j++) {
        const q = own(100 * N.i + 60 + j), f = handRing(_hdUnit(_hdAdd(N.out, _hdMul(sky, 0.7))), j * 3.1416 + 0.8 * q(), 0.3 + 0.35 * q());
        young(B, N.at, f.t, f.n, T.leaf, q, N.last ? 1 : 0.8);
      }
    }
  }

  // A key's wing from its foot along `w`: its outer edge runs on straight from the
  // seed, its inner one bellies out, and it is as round as a paddle at its end.
  // [how far along, the outer edge, the inner one], in its length and its width.
  const VANE = [[0, 0.1, -0.12], [0.16, 0.14, -0.27], [0.36, 0.17, -0.5], [0.57, 0.19, -0.7], [0.75, 0.18, -0.8], [0.88, 0.12, -0.74], [0.96, 0.0, -0.56], [1, -0.22, -0.34]];
  const SHORT = [[0, 0.16, -0.2], [0.45, 0.18, -0.62], [0.86, 0.13, -0.76], [1, -0.18, -0.38]];
  function vane(part, foot, w, out, face, len, wid, bow, col, lines) {
    const at = part.pos.length / 3;
    if (lines) {                                             // (two corners across, where the whole one has three)
      lines.forEach(([x, a, b], i) => {
        for (const u of [a, b]) _hdVert(part, _hdAdd(_hdAdd(foot, _hdMul(w, len * x)), _hdMul(out, wid * u)), col(x), 9, 0);
        if (i) part.idx.push(at + 2 * i - 2, at + 2 * i, at + 2 * i - 1, at + 2 * i - 1, at + 2 * i, at + 2 * i + 1);
      });
      return;
    }
    VANE.forEach(([x, a, b], i) => {
      const mid = _hdAdd(_hdAdd(foot, _hdMul(w, len * x)), _hdMul(face, 0.5 * bow * len * x * x));
      for (const u of [1, 0, -1]) _hdVert(part, _hdAdd(mid, _hdMul(out, wid * (u > 0 ? a : u < 0 ? b : 0.5 * (a + b)))), col(x, u), 9, 0);
      if (i) for (const j of [0, 1]) { const c = at + 3 * (i - 1) + j; part.idx.push(c, c + 3, c + 1, c + 1, c + 3, c + 4); }
    });
  }

  // One pair of keys hung from `p` along `d`: two seeds side by side and a wing
  // from each, thick and straight along its outer edge, thin and round within.
  function pair(B, p, d, S, L, q) {
    const z = 0.86 + 0.28 * q(), side = handRing(d, q() * 6.283, 1.5708).r, face = _hdCross(side, d), half = S.part * (0.75 + 0.5 * q()), own = 0.86 + 0.28 * q(), rose = L.rose * (0.5 + q());
    const nut = _hdMul(rgb(L.nut), own), wing = _hdMul(rgb(L.wing), own), edge = _hdMul(rgb(L.edge), own), blush = _hdMul(rgb(L.blush), own);
    for (const s of [-1, 1]) {
      const w = _hdUnit(_hdAdd(_hdMul(d, Math.cos(half)), _hdMul(side, s * Math.sin(half)))), out = _hdUnit(_hdAdd(_hdMul(side, s * Math.cos(half)), _hdMul(d, -Math.sin(half))));
      const from = _hdAdd(p, _hdMul(side, s * S.nut[1] * 0.45 * z)), len = S.wing[0] * z, wid = S.wing[1] * z, long = S.nut[0] * z;
      if (!B.whole() && S.broad) {                            // (a bunch of them is what one sees of an Amur Maple at arm's length)
        vane(B.pig, _hdAdd(from, _hdMul(w, long * 0.45)), w, out, face, len + long * 0.3, wid, 0, (x) => handLit(x < 0.1 ? nut : handMix(wing, blush, Math.min(1, rose * (0.3 + 0.7 * x))), 0.6), SHORT);
        continue;
      }
      if (!B.whole()) { handKite(B.pig, from, w, out, long * 0.8 + len, wid * 1.15, 0.66, handLit(nut, 0.4), handLit(handMix(wing, blush, 0.5 * rose), 0.6)); continue; }
      handLathe(B.pig, from, w, handEgg(long, S.nut[1] * z, 4, 0.95, 0.8), 6, (k, a) => handLit(_hdMul(nut, 0.86 + 0.2 * Math.abs(Math.sin(a * 2 + k))), 0.25));
      // (Its midline a little within the seed's own line, so that the outer edge runs straight on from the seed.)
      const foot = _hdAdd(from, _hdMul(w, long * 0.7)), bow = 0.7 * (q() - 0.5);
      vane(B.pig, foot, w, out, face, len, wid, bow, (x, u) => handLit(handMix(handMix(wing, edge, Math.max(0, u)), blush, Math.min(1, rose * Math.max(0, 1.5 * x - 0.35))), 0.62));
      handSliver(B.pig, _hdAdd(foot, _hdMul(out, 0.14 * wid)), w, face, len * 0.8, 0.0009, 0, handLit(edge, 0.3), handLit(edge, 0.4));
    }
  }

  // An ash's key: one seed, long and thin, and its wing on from half way up it, widest near its round end.
  const PADDLE = handOutline(0.66, 0.24, 0.5, 0.85);
  function paddle(B, p, d, S, L, q) {
    const z = 0.86 + 0.28 * q(), side = handRing(d, q() * 6.283, 1.5708).r, face = _hdCross(side, d), own = 0.86 + 0.28 * q(), rose = L.rose * (0.5 + q());
    const nut = _hdMul(rgb(L.nut), own), wing = _hdMul(rgb(L.wing), own), edge = _hdMul(rgb(L.edge), own), blush = _hdMul(rgb(L.blush), own), from = _hdAdd(p, _hdMul(d, S.nut[0] * 0.45 * z));
    if (!B.whole()) { handKite(B.pig, p, d, side, (S.nut[0] * 0.45 + S.wing[0]) * z, S.wing[1] * 1.2 * z, 0.7, handLit(handMix(nut, wing, 0.5), 0.45), handLit(handMix(wing, blush, 0.5 * rose), 0.6)); return; }
    handLathe(B.pig, p, d, handEgg(S.nut[0] * z, S.nut[1] * z, 4, 0.9, 0.7), 5, (k, a) => handLit(_hdMul(nut, 0.86 + 0.2 * Math.abs(Math.sin(a * 2 + k))), 0.25));
    handSheet(B.pig, from, d, face, { len: S.wing[0] * z, wid: S.wing[1] * z, rows: 7, cols: 2, profile: PADDLE, bend: [0, 0.5 * (q() - 0.5)], cup: 0.25, twist: (x) => 0.7 * (own - 1) * 5 * x,
      col: (x, u) => handLit(handMix(handMix(wing, edge, 0.25 + 0.6 * (1 - Math.min(1, Math.abs(u) * 2))), blush, Math.min(1, rose * Math.max(0, 1.5 * x - 0.35))), 0.6) });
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
      (T.one ? paddle : pair)(B, end.at, B.whole() ? end.dir : _hdUnit(_hdAdd(end.dir, [0, 0.6, 0])), S, L, q);
    }
  }

  // ── their year ──

  // The Manitoba's in tight bunches in the first of its months and hung in the last; the Douglas's stars in both.
  const flowering = (T) => (p, month) => {
    const b = none(p, T) ? null : woodyYear(p, month).bloom;
    return b === null || b < 0 || b > 1 ? '' : T.sexes && b < 0.5 ? 'bud' : 'flower';
  };
  // An Amur Maple's heads open in the first of theirs, and set their keys in the last.
  const heading = (T) => (p, month) => {
    const b = none(p, T) ? null : woodyYear(p, month).bloom;
    return b === null || b < 0 || b > 1 ? '' : b > 0.6 ? 'late' : 'flower';
  };
  // Keys from when the flowers are over: green, yellowing in the months recorded for them,
  // tan in the last of those, and brown on the bare tree until it flowers again (`keeps`).
  const keyed = (T) => (p, month, kind) => {
    if (kind === 'male' || none(p, T)) return '';
    const y = woodyYear(p, month), f = y.fruit, b = y.bloom;
    if (f === null || (b !== null && b >= 0 && b <= 1)) return '';
    if (f >= 0 && f <= 1) return f === 1 ? 'late' : 'fruit';
    return f > 1 || (b !== null && b < 0) ? 'held' : 'green';         // (by its own months: whether its leaves are down says nothing)
  };

  const of = (v) => (typeof v === 'object' ? (s) => v[s] || 0 : v);
  for (const key in KINDS) {
    const T = KINDS[key], K = T.keys;
    WOODY_MODELS[key] = {
      key: key, makes: { flowers: true, fruit: true }, spread: 1,
      parts: [
        T.heads ? { name: 'heads', len: T.heads.len, wid: T.heads.wid, variants: 4, far: 'plate', tile: 128, stage: heading(T), build: (B, o) => head(B, o, T),
          sit: { share: T.sit.share, most: T.sit.most, ends: T.sit.ends, how: 'up', back: 0 } } :
        { name: 'flowers', len: T.twig.len, wid: T.twig.wid, variants: 2 * SLOPES, slopes: RISE, tile: 192, stage: flowering(T), build: (B, o) => flowers(B, o, T),
          sit: { share: T.sit.share, most: T.sit.most, ends: T.sit.ends, how: 'along', back: 1, twig: (s) => (s === 'bud' ? 'whole' : 'beside') } },
        { name: 'keys', keeps: true, len: K.len, wid: K.wid, variants: 5, tile: 160, stage: keyed(T), build: (B, o) => keys(B, o, T),
          sit: { share: of(K.sit.share), most: K.sit.most, ends: of(K.sit.ends), how: 'hang', back: 0 } },
      ],
    };
    if (T.sexes) WOODY_MODELS[key].kinds = ['female', 'male'];
    if (T.females) WOODY_MODELS[key].kindOf = (p, h) => (h < T.females ? 'female' : 'male');
  }
})();

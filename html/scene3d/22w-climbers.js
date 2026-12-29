// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The woody vines' flowers and fruit, made by hand: the Twining Honeysuckle,
//    the Blue Clematis (V4.69, F369) and the Wild Clematis (V5.19, F402) ──────
//
// A vine here is the stems and the leafy shoots 22j-twining.js lays on what it
// climbs. These are the parts its model sets on the ends of those shoots
// (22k-woodyparts.js), through its year. Built on 15j-byhand.js's pen from
// photographs (iNaturalist photo ids).
//
// **The Twining Honeysuckle**, *Lonicera dioica* (the owner: *"This whole plant
// but especially the flowers need work. Aaron Carlson's photo is a good
// representation"*, which is 711842). One part, **the dish**: the last pair of
// leaves on a shoot, grown together round the stem into one blade, and what
// stands in it:
//   * in flower (711842, 398851917, 512310046, 181601975): a knot 4 to 5 cm
//     across of eight to fifteen, the shut ones upright in the middle, the open
//     ones leaning out round them. One is a slim tube 13 mm long, swollen on one
//     side at its foot and dull red there, cream to orange above; two lips, a
//     broad one turned back over the knot and a strap curled under; five cream
//     threads a centimetre clear of the mouth with a yellow anther lying across
//     each; a longer style with a green knob. Shut, a ribbed club, red over
//     yellow. In one knot are yellow, orange and red ones, by their age;
//   * in fruit (307197154, 233235155): three to six berries of 9 mm sit where the
//     flowers did on a short thick stalk, green, then brown-red, then clear red,
//     each with a small brown crown at its far end, and the dish is still round
//     them;
//   * in winter (341676603, 256178609): the dish dries where it is, tan paper with
//     four or five blunt corners, its rim up, a dark knot at the middle or a few
//     shrunken berries.
//
// **The Blue Clematis**, *Clematis occidentalis* (the owner: *"The leaves are
// more pointy as are the flowers. The flowers should be more open and have a
// greenish tan centre. The flowers turn into these beautiful pillowy seed
// heads"*). One part, a stalk that stands up from a pair of leaves:
//   * in flower (139657102, 204995081, 662838741): the stalk hooks over at its top
//     and one flower nods from it: four mauve-violet sepals 4 to 5 cm long and a
//     third as wide, each drawn to a long point, veined darker, their edges pale
//     with down, open from half to nearly flat; in the middle a blunt brush 12 mm
//     long of cream and green-tan straps;
//   * in seed (47313381): the stalk stands straight, dark purple-brown, and carries
//     a ball 5 cm across of some fifty long silky tails, each a plume, that sweep
//     round one way like a mop: greenish silver in July, silver-white after;
//   * in winter (64409328, under snow): the same, cream going to tan, looser,
//     hanging, with the brown seeds showing where they meet.
//
// **The Wild Clematis**, *Clematis ligusticifolia*, male and female on separate plants.
// One part, a stalk from a leaf joint that forks in threes twice and once more:
//   * in flower (707780611, 106791785, 49378720): eight to a dozen open and half as many
//     shut, 2 cm across: four narrow blunt sepals, downy white, flat and then turned down,
//     and out of the middle a burst of threads as long as they are, cream-tipped, thirty of
//     them round a pale yellow heart on a male; a female's are fewer, round a brush of
//     silky styles. Shut, a cream-green club of 5 mm;
//   * in seed (97085901), hers alone: a head to each flower that set, 4 to 5 cm of white
//     plumes from a tawny heart, four or five so close that they make one cloud;
//   * all winter (61757810, 359406263, 618579755): the same, cream and denser, a rusty
//     star of seeds at each heart, on bare tan stems.
//
// Estimates, stated (P9): the shares of shoots that flower and fruit, how many of
// the dry dishes and seed heads last into winter (the catalogue records none held, and of
// the Wild Clematis no month of fruit at all: its seed follows its flowers), which of a
// knot is open when, and a female Wild Clematis's flower, which no photograph here shows close.

(function () {
  // Per stage: [the share of its shoots that carry one, at most how many].
  const KINDS = {
    'lonicera dioica': {
      name: 'dish', len: 0.1, wid: 0.14, far: 'cross', how: 'up', back: 0, early: true,   // `early`: it is in leaf the month before it flowers
      carry: { bud: [0.3, 130], flower: [0.34, 150], late: [0.32, 140], fruit: [0.22, 90], rest: [0.12, 40] },
      leaf: [0.037, 0.044],                   // each half of the dish: how long, how wide
      stem: [0.05, 0.036, 0.06], face: [0.95, 0.6, 0.78],     // its stalk, and how far the dish leans out from the sky
      open: [9, 7, 11], shut: [5, 7, 4], hue: [0.55, 0.1, 0.85],   // of each build: how many open, how many shut, how old
      tube: 0.0132, club: 0.0168, berry: 0.0046, set: [4, 3, 6], ripe: [1, 0.35, 0.9],
    },
    'clematis occidentalis': {
      name: 'stalk', len: 0.115, wid: 0.16, far: 'cross', how: 'up', back: 0.3,
      carry: { flower: [0.4, 150], late: [0.36, 140], green: [0.3, 110], fruit: [0.3, 110], rest: [0.16, 60] },
      stem: [0.078, 0.068, 0.085], nod: [0.25, 0.6, 1.05], spread: [1.15, 0.98, 0.62],   // how far its flower looks down; how open it is
      sepal: [0.045, 0.0158], ball: 0.0315, tails: 56,
    },
    // forks, by build: how high its two joints stand and how high it ends, how long a joint's two arms are, how many flowers
    // each arm and its end carry; set: which of its flowers' places a seed head stands on.
    'clematis ligusticifolia': {
      name: 'spray', len: 0.135, wid: 0.17, far: 'cross', how: 'up', back: 0.1, tile: 176, kinds: ['female', 'male'], keeps: true,
      carry: { flower: [0.95, 460], late: [0.9, 420], fruit: [0.9, 420], held: [0.75, 340] },
      forks: [[0.042, 0.066, 0.088, 0.034, 3, 3], [0.034, 0.058, 0.082, 0.038, 3, 2], [0.05, 0.072, 0.092, 0.03, 2, 3]], leans: [0.3, 0.55, 0.12],
      sepal: [0.0105, 0.0042], threads: [30, 14], reach: 0.0098, shut: 0.0052, ball: 0.0182, tails: 25, heads: [5, 4, 5], few: [11, 3], ends: { flower: 0.6, late: 0.5, fruit: 0.5 },
    },
  };

  let _C = null;
  const colours = () => _C || (_C = {
    // the honeysuckle (711842's petals, tubes and clubs; 398851917's yellow ones; 512310046's threads)
    foot: handRgb('#a4484c'), tube: handRgb('#dba274'), tubeRed: handRgb('#c4574a'), yellow: handRgb('#f0c24a'), orange: handRgb('#ea8a3c'),
    red: handRgb('#cf4f33'), inner: handRgb('#f4b36a'), club: handRgb('#d2603c'), rib: handRgb('#efb27c'), young: handRgb('#c9bd72'),
    thread: handRgb('#f1dd9c'), anther: handRgb('#f2cb3e'), knob: handRgb('#8fbf35'), ovary: handRgb('#86a04c'),
    unripe: handRgb('#6f8c3f'), turning: handRgb('#8f4438'), ripe: handRgb('#c62d24'), deep: handRgb('#8e1f1c'), crown: handRgb('#5b3c28'), glint: handRgb('#fff2e4'),
    paper: handRgb('#a98c64'), paper1: handRgb('#84633f'), paper2: handRgb('#bca27b'), boss: handRgb('#43342a'), shrunk: handRgb('#7a3a1e'),
    stalk: handRgb('#8c9a58'), dry: handRgb('#a4917a'),
    // the clematis (139657102's sepals and brush; 47313381's and 64409328's tails)
    violet: handRgb('#9d83ce'), vein: handRgb('#7a5fb0'), pale: handRgb('#b9a5e0'), edge: handRgb('#cfc3e8'), tip: handRgb('#83699f'), back: handRgb('#8e78bd'),
    cream: handRgb('#ece8cf'), tan: handRgb('#a59b62'), hook: handRgb('#83764e'), wine: handRgb('#4c2f35'),
    silk: handRgb('#f3f5f1'), silk0: handRgb('#b4ab8c'), green: handRgb('#c6d2b2'), green0: handRgb('#87954e'), old: handRgb('#c8b78f'), old0: handRgb('#8c6b48'), seed: handRgb('#74543a'),
    // the wild one (106791785's and 49378720's sepals and threads; 97085901's and 61757810's plumes)
    star: handRgb('#fbfbf4'), starUnder: handRgb('#eceedd'), pollen: handRgb('#f1ecc4'), eye: handRgb('#d9d487'), budding: handRgb('#dfe3b8'), budFoot: handRgb('#a9b76c'), pedicel: handRgb('#93a05c'), pedicel0: handRgb('#8d8a58'),
    cloud: handRgb('#f6f6f2'), cloud0: handRgb('#cdb786'), fleece: handRgb('#e6e0cd'), fleece0: handRgb('#ab8a62'), straw: handRgb('#a58a66'),
  });
  let T = null;                                              // the kind being built

  const bead = (P, o, ax, len, rad, c0, c1) => handLathe(P, o, ax, [[0, rad * 0.4], [len * 0.35, rad], [len * 0.75, rad * 0.8], [len, 0]], 5, (k) => (k < 0.3 ? c0 : c1 || c0));
  // A flat sliver from `o` along `d`, `wide` across at its foot and nothing at its end.
  function dart(P, o, d, side, len, wide, c, c1) {
    const at = P.pos.length / 3;
    _hdVert(P, _hdAdd(o, _hdMul(side, wide / 2)), c, 9, 0); _hdVert(P, _hdSub(o, _hdMul(side, wide / 2)), c, 9, 0); _hdVert(P, _hdAdd(o, _hdMul(d, len)), c1 || c, 9, 0);
    P.idx.push(at, at + 1, at + 2);
  }

  // The turn round `ax` at which handRing's way out is level.
  function across(ax) {
    const U = _hdPerp(ax), V = _hdCross(ax, U);
    return Math.atan2(-U[1], V[1]);
  }

  // ── the honeysuckle ───────────────────────────────────────────────────────
  // The dish: two leaves in one blade round the stem at `o`, facing `ax`. It is set
  // plumb, a shoot's last joint turning up to the light whichever way the shoot runs.
  function dish(B, o, ax, turn, k, dry, rnd) {
    const C = colours(), whole = B.whole(), [len, wid] = T.leaf;
    for (let i = 0; i < 2; i++) {
      const f = handRing(ax, turn + i * Math.PI, 1.5708), a = rnd() - 0.5, b = rnd();
      const rim = (x) => (x < 0.42 ? 0.86 + 0.14 * Math.sin(1.5708 * x / 0.42) : Math.pow(Math.max(0, Math.cos(1.5708 * (x - 0.42) / 0.58)), dry ? 0.42 : 0.68));
      const sp = {
        len: len * k * (0.94 + 0.12 * b), wid: wid * k, rows: whole ? 8 : 4, cols: whole ? 6 : 2, profile: rim,
        bend: dry ? [0.5, 0.75 + 0.5 * a] : [0.34, -0.12 - 0.3 * b], cup: dry ? 0.6 : 0.32, twist: (x) => 0.25 * a * x,
        wave: { amp: dry ? 0.24 : 0.07, k: dry ? 1.7 : 1.2, ph: turn + i * 2 },
      };
      if (dry) {
        sp.col = (x, u) => handLit(handMix(handMix(C.paper, C.paper2, 0.5 + 0.5 * Math.sin(u * 5 + x * 7)), C.paper1, Math.max(0, 0.55 * Math.abs(u) + 0.7 * x - 0.45)), 0.3);
        sp.back = () => C.paper1;
        handSheet(B.pig, o, f.t, ax, sp);
      } else {
        sp.uv = 'leaf';
        sp.col = (x, u) => { const v = 0.84 + 0.1 * x + 0.5 * Math.max(0, 0.2 - x) * (1 - Math.abs(u)) + (Math.abs(u) > 0.9 ? 0.12 : 0); return [v * 0.96, v, v * 1.06]; };
        const at = B.leaf.uv.length;
        handSheet(B.leaf, o, f.t, ax, sp);
        for (let q = at + 1; q < B.leaf.uv.length; q += 2) B.leaf.uv[q] *= 0.6;          // four pairs of veins to a half, not seven
      }
    }
  }

  // One open flower: its foot at `o`, leaning out along `d0` and turning up to `d1`
  // by its mouth, its broad lip toward `up`. `age` 0 yellow, 0.5 orange, 1 red.
  function trumpet(B, o, d0, d1, up, age, rnd) {
    const C = colours(), P = B.pig, whole = B.whole(), L = T.tube * (0.92 + 0.16 * rnd());
    const face = age < 0.5 ? handMix(C.yellow, C.orange, age * 2) : handMix(C.orange, C.red, age * 2 - 1), body = handMix(C.tube, C.tubeRed, 0.15 + 0.6 * age);
    const pts = handPath(o, d0, d1, L, whole ? 5 : 1, 1), m = pts[pts.length - 1], ax = _hdUnit(_hdSub(m, pts[pts.length - 2]));
    let n = _hdSub(up, _hdMul(ax, _hdDot(up, ax)));
    n = _hdLen(n) < 1e-4 ? _hdPerp(ax) : _hdUnit(n);
    const s = _hdCross(ax, n);
    // Its foot swells to one side; the mouth is twice as wide as its waist.
    handTube(P, pts, whole ? (k) => (k < 0.1 ? 0.0011 : k < 0.3 ? 0.00165 : k < 0.5 ? 0.0013 : 0.0013 + 0.0011 * (k - 0.5) * 2) : (k) => 0.0012 + 0.0008 * k, whole ? 6 : 3,
             (k) => handLit(!whole ? handMix(body, face, k) : k < 0.25 ? handMix(C.foot, body, k * 2) : handMix(body, face, (k - 0.25) * 1.1), 0.5));
    const lip = (dir, to, len, wid, bend, rows, cols, tone) => handSheet(P, _hdAdd(m, _hdMul(to, 0.0011)), dir, _hdMul(to, -1), {
      len: len, wid: wid, rows: rows, cols: cols, profile: (x) => (x < 0.5 ? 0.42 + 0.58 * Math.sin(3.1416 * x) : Math.pow(Math.max(0, Math.cos(1.5708 * (x - 0.5) / 0.5)), 0.4)),
      bend: [0, bend], cup: 0.35, wave: whole ? { amp: 0.14, k: 1.1, ph: age * 9 } : null,
      col: (x) => handLit(handMix(handMix(C.inner, face, 0.45 + 0.8 * x), C.red, 0.25 * age * x), 0.75), back: (x) => handMix(face, C.red, 0.35 * (1 - x)) });
    const j = rnd() - 0.5;
    if (!whole) {
      lip(_hdUnit(_hdAdd(ax, _hdMul(n, 0.8))), n, 0.0105, 0.0098, -1.5, 2, 1, 0);
      lip(_hdUnit(_hdAdd(ax, _hdMul(n, -0.9))), _hdMul(n, -1), 0.0085, 0.0038, -1.2, 1, 1, 0);
      for (let i = 0; i < 2; i++) dart(P, _hdAdd(m, _hdMul(_hdUnit(_hdAdd(ax, _hdMul(s, (i - 0.5) * 0.6))), 0.0125)), _hdUnit(_hdAdd(_hdMul(ax, -1), _hdMul(s, (0.5 - i) * 0.6))), s, 0.0125, 0.0018, handLit(C.anther, 0.4), handLit(C.thread, 0.5));
      return;
    }
    lip(_hdUnit(_hdAdd(ax, _hdMul(n, 0.55))), n, 0.0098, 0.0078, -1.9 - 0.5 * j, 6, 4, 0);
    lip(_hdUnit(_hdAdd(ax, _hdMul(n, -0.7))), _hdMul(n, -1), 0.0086, 0.0028, -2.3 + 0.6 * j, 5, 2, 0);
    // Five threads fan out of the mouth and lift; an anther lies across the end of each.
    for (let i = 0; i < 5; i++) {
      const a = (i - 2) * 0.17 + 0.1 * (rnd() - 0.5), rise = 0.1 + 0.16 * rnd() - 0.05 * Math.abs(i - 2);
      const out = _hdUnit(_hdAdd(ax, _hdAdd(_hdMul(s, a), _hdMul(n, rise - 0.12)))), on = _hdUnit(_hdAdd(ax, _hdAdd(_hdMul(s, a * 2), _hdMul(n, rise + 0.3))));
      const t = handPath(_hdSub(m, _hdMul(ax, 0.001)), out, on, 0.0105 + 0.0025 * rnd(), 3, 1), e = t[3];
      handTube(P, t, 0.00022, 3, handLit(C.thread, 0.6));
      const lie = _hdUnit(_hdAdd(_hdMul(_hdTurn(s, ax, (rnd() - 0.5) * 2), 1), _hdMul(ax, 0.35 * (rnd() - 0.3))));
      handLathe(P, _hdSub(e, _hdMul(lie, 0.0015)), lie, [[0, 0.0002], [0.0006, 0.00056], [0.0024, 0.00052], [0.0031, 0]], 4, () => handLit(C.anther, 0.4));
    }
    const y = handPath(_hdSub(m, _hdMul(ax, 0.001)), _hdUnit(_hdAdd(ax, _hdMul(n, -0.1))), _hdUnit(_hdAdd(ax, _hdMul(n, 0.4))), 0.0145, 3, 1);
    handTube(P, y, 0.00026, 3, handLit(handMix(C.thread, C.knob, 0.35), 0.5));
    bead(P, _hdSub(y[3], _hdMul(ax, 0.0004)), _hdUnit(_hdSub(y[3], y[2])), 0.0012, 0.0008, handLit(C.knob, 0.3));
  }

  // A shut one: a club, ribbed, on a waist as slim as an open one's tube.
  function club(B, o, d, len, age) {
    const C = colours(), skin = handMix(C.young, C.club, Math.min(1, 0.25 + age)), rib = handMix(C.young, C.rib, 0.7), r = len / T.club;
    handLathe(B.pig, o, d, B.whole()
      ? [[0, 0.0009], [len * 0.12, 0.00125 * r], [len * 0.42, 0.0011 * r], [len * 0.62, 0.0018 * r], [len * 0.82, 0.0021 * r], [len * 0.95, 0.0014 * r], [len, 0]]
      : [[0, 0.0009], [len * 0.75, 0.0022 * r], [len, 0]], B.n(8, 3),
              (k, a) => handLit(k < 0.15 ? C.foot : handMix(skin, rib, B.whole() ? Math.max(0, Math.cos(a * 4)) * 0.75 : 0.25), 0.4));
  }

  // A berry at `o` along `ax`, `r` its radius, its small brown crown at the far end.
  function berry(B, o, ax, r, col, foot, sun) {
    const C = colours(), U = _hdPerp(ax), V = _hdCross(ax, U), whole = B.whole();
    handLathe(B.pig, o, ax, handEgg(r * 2.05, r, B.n(7, 3), 1, 0.6), B.n(10, 5), (k, a) => {
      const t = 2 * k - 1, q = Math.sqrt(Math.max(0, 1 - t * t));
      const d = _hdDot(_hdAdd(_hdMul(ax, t), _hdAdd(_hdMul(U, Math.cos(a) * q), _hdMul(V, Math.sin(a) * q))), sun);
      return handLit(handMix(handMix(foot, col, 0.3 + k * 1.6), C.glint, whole ? 0.5 * Math.max(0, Math.min(1, (d - 0.8) / 0.18)) : 0), 0.3);
    });
    const end = _hdAdd(o, _hdMul(ax, r * 2));
    if (whole) handLathe(B.pig, end, ax, [[-r * 0.04, r * 0.24], [r * 0.16, r * 0.16], [r * 0.1, 0]], 5, () => handLit(C.crown, 0.05));
    else dart(B.pig, _hdAdd(end, _hdMul(ax, r * 0.16)), _hdMul(ax, -1), U, r * 0.3, r * 0.5, handLit(C.crown, 0.05));
  }

  function knot(B, o) {
    const C = colours(), rnd = o.rnd, st = o.stage, v = o.v % 3, dry = st === 'rest';
    const to = _hdUnit([0.3 * Math.sin(v * 2.4 + 0.6), Math.cos(T.face[v]), Math.sin(T.face[v])]);
    const stem = handPath([0, 0, 0], [0, 1, 0.12], to, T.stem[v], B.n(5, 2), 1.4), at = stem[stem.length - 1];
    handTube(B.pig, stem, (k) => 0.00095 - 0.0002 * k, B.n(5, 3), handLit(dry ? C.dry : C.stalk, 0.2));
    // The two leaves lie more across the shoot than up and down it, so the dish stands like a boat.
    dish(B, at, to, across(to) + 0.9 * (rnd() - 0.5), (st === 'bud' ? 0.8 : dry ? 0.82 : 1) * (0.94 + 0.12 * rnd()), dry, rnd);
    const U = _hdPerp(to), V = _hdCross(to, U), away = (az) => _hdAdd(_hdMul(U, Math.cos(az)), _hdMul(V, Math.sin(az)));
    const on = (az, out, high) => _hdAdd(at, _hdAdd(_hdMul(away(az), out), _hdMul(to, high))), sun = _hdUnit([0.3, 0.55, 0.75]);
    const post = (h, c) => handTube(B.pig, [at, _hdAdd(at, _hdMul(to, h))], 0.0014, B.n(5, 3), handLit(c, 0.2), 1);
    if (dry) {
      const n = v === 1 ? 4 : 0;
      if (B.whole() || !n) bead(B.pig, at, to, 0.005, 0.0026, handLit(C.boss, 0.05));
      for (let i = 0; i < n; i++) { const az = i * 1.7 + 6 * rnd(); berry(B, on(az, 0.0022, 0.002), _hdUnit(_hdAdd(away(az), _hdMul(to, 0.6))), T.berry * (0.5 + 0.2 * rnd()), C.shrunk, C.boss, sun); }
      return;
    }
    if (st === 'fruit' || st === 'green') {
      const n = T.set[v], spin = 6.283 * rnd(), high = 0.0035 + 0.0015 * (n > 4 ? 1 : 0);
      post(high + 0.002, C.stalk);
      for (let i = 0; i < n; i++) {
        const top = n > 4 && i >= 4, az = spin + i * (n > 4 ? 1.5708 : 6.2832 / n) + (top ? 0.78 : 0), x = rnd();
        const lean = top ? 0.5 : 1.05 + 0.2 * (x - 0.5), dir = _hdUnit(_hdAdd(_hdMul(to, Math.cos(lean)), _hdMul(away(az), Math.sin(lean))));
        const ripe = st === 'fruit' && x < T.ripe[v], some = st === 'fruit' && !ripe, y = rnd();
        berry(B, on(az, 0.0012, high + (top ? 0.004 : 0)), dir, T.berry * (0.9 + 0.2 * y) * (ripe ? 1 : 0.86), ripe ? handMix(C.ripe, C.deep, 0.35 * y) : some ? handMix(C.turning, C.unripe, 0.6 * y) : C.unripe, ripe ? C.deep : C.unripe, sun);
      }
      return;
    }
    // In flower: the shut ones upright in the middle, the open ones leaning out round them.
    const young = st === 'bud', late = st === 'late', open = young ? 0 : Math.max(2, T.open[v] - (late ? 2 : 0)), shut = young ? 9 : late ? Math.round(T.shut[v] * 0.4) : T.shut[v], spin = 6.283 * rnd();
    post(0.0075, C.ovary);
    for (let i = 0; i < shut; i++) {
      const az = spin + i * 2.39996, k = Math.sqrt((i + 0.4) / shut), lean = (young ? 0.75 : 0.5) * k + 0.08 * (rnd() - 0.5), len = T.club * (young ? 0.45 : 0.8 + 0.25 * k) * (0.92 + 0.16 * rnd());
      club(B, on(az, 0.0016 * k, 0.0062 - 0.002 * k), _hdUnit(_hdAdd(_hdMul(to, Math.cos(lean)), _hdMul(away(az), Math.sin(lean)))), len, young ? 0.1 : T.hue[v] + 0.3 * (rnd() - 0.4));
    }
    for (let i = 0; i < open; i++) {
      const az = spin + 0.5 + (i + 0.35 * (rnd() - 0.5)) * 6.2832 / open, low = i % 2, lean = (low ? 1.2 : 0.85) + 0.2 * (rnd() - 0.5), h = low ? 0.0022 : 0.0045;
      const d0 = _hdUnit(_hdAdd(_hdMul(to, Math.cos(lean)), _hdMul(away(az), Math.sin(lean)))), d1 = _hdUnit(_hdAdd(d0, _hdMul(to, 0.35)));
      const foot = on(az, 0.0016, h);
      if (B.whole()) bead(B.pig, foot, d0, 0.003, 0.0013, handLit(C.ovary, 0.3));
      trumpet(B, _hdAdd(foot, _hdMul(d0, 0.0022)), d0, d1, to, Math.max(0, Math.min(1, T.hue[v] + (late ? 0.25 : 0) + 0.7 * (rnd() - 0.5))), rnd);
    }
    // Gone over, a few of the first have set.
    for (let i = 0; late && i < 3; i++) { const az = spin + 1.2 + i * 2.1; berry(B, on(az, 0.0014, 0.0015), _hdUnit(_hdAdd(away(az), _hdMul(to, 0.4))), T.berry * 0.5, C.unripe, C.unripe, sun); }
  }

  // ── the clematis ──────────────────────────────────────────────────────────
  // One flower at `o`, looking along `ax`, its sepals `open` radians off it at their tips.
  function nodding(B, o, ax, open, rnd) {
    const C = colours(), P = B.pig, whole = B.whole(), [len, wid] = T.sepal, turn = 0.785 + 0.5 * (rnd() - 0.5);
    for (let i = 0; i < 4; i++) {
      const a = rnd() - 0.5, b = rnd() - 0.5, f = handRing(ax, turn + i * 1.5708 + 0.16 * a, open * 0.62);
      const t = _hdUnit(_hdAdd(f.t, [0, -0.16, 0])), long = len * (1 + 0.14 * b);
      handSheet(P, _hdAdd(o, _hdMul(f.r, 0.0022)), t, f.n, {
        len: long, wid: wid * (1 + 0.12 * a), rows: whole ? 9 : 3, cols: whole ? 6 : 1, profile: handOutline(0.36, 0.3, 1.2, 0.8),
        bend: (x) => -open * 0.62 * x - 0.3 * b * x * x, cup: (x) => 0.5 - 0.75 * x, twist: (x) => 0.8 * a * x, wave: whole ? { amp: 0.16, k: 1.6, ph: i * 2 + 6 * b } : null,
        col: whole ? (x, u) => {
          const dark = Math.pow(Math.abs(Math.cos(4.7124 * u)), 2) * (1 - 0.35 * x), far = Math.max(0, x - 0.72) * 2.2;
          const c = handMix(handMix(C.pale, C.vein, 0.62 * dark), C.edge, Math.abs(u) > 0.9 ? 0.75 : 0);
          return handLit(handMix(c, C.tip, far), 0.85);
        } : (x) => handLit(handMix(C.violet, C.tip, Math.max(0, x - 0.7)), 0.85),
        back: (x) => handMix(C.back, C.tip, 0.5 * x) });
    }
    // The brush: straps standing close together, cream at their edges and green-tan down their backs.
    const L = 0.0125, R = 0.0040;
    handLathe(P, o, ax, whole ? [[0, R * 0.5], [L * 0.3, R * 0.95], [L * 0.62, R], [L * 0.86, R * 0.72], [L * 0.94, R * 0.3], [L * 0.86, 0]] : [[0, R * 0.6], [L * 0.6, R * 1.05], [L, 0]], whole ? 14 : 4,
              (k, a) => handLit(handMix(C.cream, C.tan, whole ? (Math.cos(a * 7) > 0 ? 0.12 : 0.85) * (1 - 0.3 * k) + (k > 0.85 ? 0.4 : 0) : 0.4), 0.5));
    for (let i = 0; whole && i < 9; i++) {
      const f = handRing(ax, i * 0.698 + 0.2 * rnd(), 0.3 + 0.35 * rnd());
      handSheet(P, _hdAdd(o, _hdMul(f.r, R * 0.8)), f.t, f.n, { len: L * (0.95 + 0.3 * rnd()), wid: 0.0019, rows: 3, cols: 1, profile: (x) => 0.7 + 0.5 * x - 0.5 * x * x, bend: [0, 0.7],
        col: (x) => handLit(handMix(C.tan, C.cream, 0.35 + 0.8 * x), 0.6) });
    }
  }

  // The ball of tails at `o` on its stalk along `ax`: `size` its radius, `fall` how far they
  // hang (0 sweeping round, 1 straight down), from the colour `c0` at the seed to `c1`.
  function plumes(B, o, ax, size, n, fall, c0, c1, rnd, light) {
    const whole = B.whole(), C = colours(), spin = rnd() * 6.283, all = whole ? n * 2 : T.few ? light || T.few[0] : fall > 0.3 ? 30 : 50;
    if (whole || !T.few) bead(B.pig, _hdSub(o, _hdMul(ax, 0.0025)), ax, 0.0075, 0.0036, handLit(handMix(C.seed, c0, 0.4), 0.2), handLit(handMix(C.seed, c0, 0.65), 0.2));
    // A step back it has a third of its tails, and what was seen between them was more of them, in their own shade.
    const few = !whole && T.few;
    if (few) {
      // The wild one's are half as large, five together, and read as fluff: soft hair every way out of a small tan heart, and a few
      // of its tails swept round over it. Its tails alone, eleven were a crab and eighteen a star; round a solid heart they were a burr.
      const lit = handLit(c1, 0.92), tufts = light ? 4 : 10;
      if (!light) handLathe(B.pig, _hdSub(o, _hdMul(ax, size * 0.3)), ax, [[0, 0.1 * size], [0.35 * size, 0.4 * size], [0.7 * size, 0]], 5, (k) => handLit(handMix(c0, c1, 0.5 + 0.6 * k), 0.6));
      for (let j = 0; j < tufts; j++) {
        const f = handRing(ax, spin + j * 2.39996, Math.acos(1 - (j + 0.5) / tufts * 1.8));
        handSheet(B.fuzz, o, f.t, _hdTurn(f.n, f.t, rnd() * 3.1416), { len: size * (1.05 + 0.35 * rnd()), wid: size * 1.2, rows: 1, cols: 1, profile: () => 1, uv: HAND_TUFT, col: () => lit });
      }
    } else if (fall < 0.3 && !whole) handLathe(B.pig, _hdSub(o, _hdMul(ax, size * 0.45)), ax, handEgg(size * 0.92, size * 0.46, 3, 1, 0.7), 5, (k) => handLit(handMix(handMix(c0, c1, 0.5), c1, k - 0.5), 0.5));
    // Each tail leaves its seed straight out, then sweeps round, all to one side, and keeps to the ball. Every other one
    // is as fine as the hairs along them, which is what makes it a cushion and not a star.
    for (let i = 0; i < all; i++) {
      const y = 1 - (i + 0.5) / all * 1.8, f = handRing(ax, spin + i * 2.39996 + 0.3 * rnd(), Math.acos(Math.max(-1, Math.min(1, y)))), a = rnd(), b = rnd(), fine = whole && i % 2;
      const t = _hdUnit(_hdAdd(f.t, [0, -0.9 * fall, 0])), round = _hdUnit(_hdAdd(_hdCross(ax, f.r), _hdMul(f.n, 0.9 * (rnd() - 0.45))));
      handSheet(B.pig, o, t, round, {
        len: size * (few ? 1.15 + 0.4 * a : fine ? 1.2 + 0.35 * a : 1.35 + 0.4 * a), wid: fine ? 0.0008 : whole ? 0.0016 : few ? 0.0019 : 0.0023, rows: whole ? (fine ? 6 : 8) : T.few ? T.few[1] : 3, cols: 1,
        profile: (x) => (0.55 + 0.65 * Math.min(1, x * 3)) * Math.pow(1 - x * x, 0.4), twist: (x) => (b - 0.5) * 1.8 * x,
        bend: (x) => (1 - 0.75 * fall) * (0.12 + (2.1 + 0.7 * b) * Math.max(0, x - 0.22) * 1.28), col: (x) => handLit(handMix(c0, c1, x * 3), 0.95) });
    }
  }

  function stalked(B, o) {
    const C = colours(), rnd = o.rnd, st = o.stage, v = o.v % 3, side = Math.sin(v * 2.1 + 0.4);
    const flower = st === 'flower' || (st === 'late' && v !== 2), long = T.stem[v];
    if (flower) {
      const e = T.nod[v], face = _hdUnit([0.45 * side, -Math.sin(e), Math.cos(e)]);
      const pts = handPath([0, 0, 0], _hdUnit([0.18 * side, 1, 0.12]), _hdUnit(_hdAdd(face, [0, -0.35, 0])), long, B.n(9, 3), 3.4), at = pts[pts.length - 1];
      handTube(B.pig, pts, (k) => 0.00075 + 0.0004 * Math.max(0, k - 0.85) * 6, B.n(5, 3), (k) => handLit(handMix(C.hook, C.wine, 0.35 + 0.4 * k), 0.15));
      nodding(B, at, face, T.spread[v] * (st === 'late' ? 1.12 : 1), rnd);
      return;
    }
    const dry = st === 'rest', green = st === 'green' || st === 'late', lean = _hdUnit([0.2 * side, 1, 0.16]);
    const pts = handPath([0, 0, 0], _hdUnit([-0.1 * side, 1, 0]), dry ? _hdUnit([0.5 * side, 0.7, 0.5]) : lean, long * 0.95, B.n(5, 2), 1), at = pts[pts.length - 1];
    handTube(B.pig, pts, 0.0008, B.n(5, 3), handLit(dry ? C.dry : C.wine, 0.12));
    plumes(B, at, _hdUnit(_hdSub(at, pts[pts.length - 2])), T.ball * (green ? 0.78 : dry ? 0.9 : 1) * [1, 0.92, 1.06][v], dry ? Math.round(T.tails * 0.6) : T.tails, dry ? 0.65 : 0.05,
           green ? C.green0 : dry ? C.old0 : C.silk0, green ? C.green : dry ? C.old : C.silk, rnd);
  }

  // ── the wild clematis ─────────────────────────────────────────────────────
  // One open flower at `o`, looking along `ax`: four sepals `open` radians off it and turned down at their tips, and its threads.
  function star(B, o, ax, open, male, rnd) {
    const C = colours(), P = B.pig, whole = B.whole(), [len, wid] = T.sepal, turn = rnd() * 1.57, n = whole ? T.threads[male ? 0 : 1] : male ? 7 : 5, L = T.reach * (male ? 1 : 0.8);
    for (let i = 0; i < 4; i++) {
      const a = rnd() - 0.5, f = handRing(ax, turn + (i + 0.12 * a) * 1.5708, open + 0.2 * a), at = _hdAdd(o, _hdMul(f.r, 0.0009)), long = len * (0.92 + 0.16 * rnd());
      if (!whole) { handKite(P, at, f.t, _hdCross(f.t, f.n), long, wid * 1.1, 0.55, handLit(C.star, 0.85), handLit(C.star, 0.85)); continue; }
      handSheet(P, at, f.t, f.n, { len: long, wid: wid, rows: 5, cols: 2, profile: handOutline(0.6, 0.35, 0.6, 0.8), bend: [-0.15, -0.8 - 0.7 * rnd()], cup: 0.35, twist: 0.5 * a,
        col: (x, u) => handLit(handMix(C.star, C.starUnder, 0.35 * (1 - x) + 0.2 * Math.abs(u)), 0.85), back: () => handLit(C.starUnder, 0.85) });
    }
    // Its threads: the outer ones lean furthest, and all swell to a cream tip.
    for (let i = 0; i < n; i++) {
      const s = Math.sqrt((i + 0.5) / n), f = handRing(ax, turn + i * 2.39996, (0.12 + 0.95 * s) * (0.9 + 0.2 * rnd())), long = L * (0.72 + 0.3 * s + 0.12 * rnd()), root = _hdAdd(o, _hdMul(f.r, 0.0008 * s));
      if (!whole) { dart(P, _hdAdd(root, _hdMul(f.t, long)), _hdMul(f.t, -1), _hdCross(f.t, f.n), long, 0.0016, handLit(C.pollen, 0.75), handLit(C.eye, 0.6)); continue; }
      for (const side of [f.n, _hdCross(f.t, f.n)]) dart(P, _hdAdd(root, _hdMul(f.t, long)), _hdMul(f.t, -1), side, long, 0.0007, handLit(C.star, 0.8), handLit(handMix(C.eye, C.star, s), 0.6));
      dart(P, _hdAdd(root, _hdMul(f.t, long * 0.78)), f.t, f.n, long * 0.3, 0.0009, handLit(C.pollen, 0.75));
    }
    // From a step back its threads are one cream brush: without it a cluster was four thin crosses and gone at four metres.
    if (!whole) handLathe(P, o, ax, [[0, 0.0014], [L * 0.8, 0.0056], [L, 0]], 5, (k) => handLit(handMix(C.eye, C.pollen, 0.4 + k), 0.75));
    else handLathe(P, o, ax, male ? [[0, 0.0011], [0.003, 0.0014], [0.0052, 0.0007], [0.0056, 0]] : [[0, 0.0012], [0.004, 0.0017], [0.0078, 0.0011], [0.0086, 0]], 6, (k) => handLit(handMix(C.eye, C.pollen, male ? k : 1.2 * k), 0.6));
  }
  function spray(B, o) {
    const C = colours(), rnd = o.rnd, P = B.pig, v = o.v % 3, st = o.stage, held = st === 'held', seed = held || st === 'fruit', male = o.kind === 'male', late = st === 'late', [y1, y2, y3, arm, many, end] = T.forks[v];
    const tone = seed ? C.straw : C.pedicel, tone0 = seed ? C.straw : C.pedicel0, up = _hdUnit([0.3 * Math.sin(v * 2.1), 1, T.leans[v]]), line = handPath([0, 0, 0], [0, 1, 0], up, y3, B.n(5, 2), 1), at = (y) => handAlong(line, y / y3);
    const stick = (pts, r) => handTube(P, pts, r, B.n(4, 3), (k) => handLit(handMix(tone0, tone, k), 0.25));
    stick(line, (k) => 0.0009 - 0.0004 * k);
    // Where each flower stands: [its foot, the way it looks], the topmost first.
    const heads = [];
    const three = (from, way, n, long) => {
      for (let i = 0; i < n; i++) {
        const mid = i === 0, f = handRing(way, 2.2 * v + i * 3.1416 + 0.5 * (rnd() - 0.5), mid ? 0.15 * rnd() : 0.75 + 0.25 * rnd()), d = _hdUnit(_hdAdd(f.t, [0, 0.25, 0])), run = long * (mid ? 1 : 0.85 + 0.3 * rnd()), to = _hdAdd(from, _hdMul(d, run));
        heads.push({ from: from, at: to, dir: _hdUnit(_hdAdd(d, [0, 0.1, 0.35])), mid: mid });
      }
    };
    three(line[line.length - 1], up, end, 0.015);
    [[y2, 0.72], [y1, 1]].forEach(([y, k], j) => {
      for (let s = 0; s < 2; s++) {
        const q = at(y), f = handRing(q.dir, v * 1.1 + 0.4 + j * 1.5708 + s * 3.1416, 0.85 + 0.2 * (rnd() - 0.5)), way = _hdUnit(_hdAdd(f.t, [0, 0.2, 0.1])), tip = _hdAdd(q.at, _hdMul(f.t, arm * k));
        if (!seed || s + 2 * j < 3) stick([q.at, _hdAdd(tip, [0, 0.002, 0])], 0.0005);
        three(_hdAdd(tip, [0, 0.002, 0]), way, many, 0.0155);
      }
    });
    if (seed) {
      // Seed heads on the ends of its arms: close enough that they are one cloud.
      const n = T.heads[v], on = heads.filter((h) => h.mid).slice(0, n);
      on.forEach((h) => { const size = T.ball * (0.88 + 0.24 * rnd()) * (held ? 0.92 : 1), to = _hdAdd(h.from, _hdMul(_hdSub(h.at, h.from), 0.55));
        stick([h.from, to], 0.0004);
        plumes(B, to, _hdUnit(_hdAdd(h.dir, [0, 0.4, 0])), size, held ? Math.round(T.tails * 0.9) : T.tails, held ? 0.12 : 0.04, held ? C.fleece0 : C.cloud0, held ? C.fleece : C.cloud, rnd); });
      return;
    }
    // The middle one of each three opens first; of the last, half are over in the second month and a female's have begun to plume.
    heads.forEach((h, i) => {
      const x = rnd(), open = h.mid ? x < 0.92 : x < (late ? 0.75 : 0.62), over = late && h.mid && x < 0.6;
      stick([h.from, h.at], 0.00035);
      if (over && !male) plumes(B, h.at, h.dir, T.ball * 0.5, 9, 0.02, C.green0, C.green, rnd, 3);
      else if (over) { for (let k = 0; k < B.n(7, 3); k++) { const f = handRing(h.dir, k * 2.4, 0.5 + 0.5 * rnd()); dart(P, h.at, f.t, f.n, 0.0055, 0.0007, handLit(C.pedicel, 0.3), handLit(C.straw, 0.3)); } }
      else if (open) star(B, h.at, h.dir, 1.35 + 0.2 * (rnd() - 0.5), male, rnd);
      else handLathe(P, _hdSub(h.at, _hdMul(h.dir, 0.0006)), h.dir, [[0, 0.0008], [T.shut * 0.45, 0.0021], [T.shut * 0.8, 0.0017], [T.shut, 0]].map(([y, r]) => [y * (0.8 + 0.4 * x), r * (0.8 + 0.4 * x)]), B.n(7, 3), (k) => handLit(handMix(C.budFoot, C.budding, 0.2 + k), 0.5));
    });
  }

  // Their year, from the plant's own months (22k-woodyparts.js woodyYear). Out of leaf, what
  // is left on the stems: dry dishes, and seed heads gone to tan.
  function stage(K, p, month, kind) {
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return '';       // nearly gone, it carries none
    const y = woodyYear(p, month), within = (x) => x !== null && x >= 0 && x <= 1;
    if (within(y.bloom)) return y.bloom < 1 ? 'flower' : 'late';
    // No month of fruit on record: her seed follows her flowers, and stays on the bare stems until the next leaves.
    if (K.keeps) return kind === 'male' || y.bloom === null ? '' : y.bloom > 1 && (!y.bare || y.bloom <= 2) ? 'fruit' : y.bare ? 'held' : '';
    if (within(y.fruit)) return 'fruit';
    if (y.bare) return 'rest';
    if (y.bloom !== null && y.bloom > 1 && y.fruit !== null && y.fruit < 0) return 'green';
    if (K.early && y.bloom !== null && y.bloom < 0 && y.bloom > -1.5) return 'bud';
    return '';
  }

  for (const key in KINDS) {
    const K = KINDS[key], own = { dish: knot, stalk: stalked, spray: spray }[K.name];
    WOODY_MODELS[key] = {
      key: key, makes: { flowers: true, fruit: true }, spread: 1, kinds: K.kinds,
      parts: [{
        name: K.name, len: K.len, wid: K.wid, variants: 3, far: K.far, tile: K.tile || 128, keeps: !!K.keeps, stage: (p, month, kind) => stage(K, p, month, kind),
        sit: { share: (s) => (K.carry[s] || [0, 0])[0], most: (s) => (K.carry[s] || [0, 0])[1], ends: (s) => (K.ends && K.ends[s]) || 0, how: K.how, back: K.back },
        build: (B, o) => { T = K; own(B, o); },
      }],
    };
  }
  if (typeof module !== 'undefined') module.exports = { stage: stage, KINDS: KINDS };
})();

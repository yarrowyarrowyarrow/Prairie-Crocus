// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── Three-flowered avens, made by hand (V4.48, F369) ────────────────────────
//
// *Geum triflorum*: prairie smoke, old man's whiskers. The owner, on the
// reference page, 21 December 2026: *"The flower is distinct, a closed bulb
// shape with a star of petals radiating from it. The leaves need work as
// well. The distinctive pattern of the seed head is also important as this
// give the flower its name."* Drawn until now as pink paper bells on wires
// over a few fern fronds.
//
// Built on 15j-byhand.js's pen, from the photographs the owner picked
// (iNaturalist photo ids):
//
//   * **the flower** (79050230, 206462082, 395540041, 8865089): three to a
//     stem, each hanging from a hooked stalk. A closed urn of five rose-red
//     sepals about 1.2 cm long, cream petals barely showing at its mouth,
//     and between the sepals five narrow bractlets standing straight out and
//     curving back: the star. Stem, stalks and flowers are all red and
//     finely hairy; where the stem forks there is a small collar of cut
//     bracts;
//   * **the seed head** (12188, 84980038): the flower turns to face up, the
//     sepals open, and each seed's style grows to a 4 cm feather, rose at
//     the foot and silver beyond, all swept the same way: the smoke;
//   * **the leaf** (363054303, 653596914, 261317189): all from the ground,
//     10 to 18 cm long, a stalk carrying pairs of wedge-shaped leaflets that
//     grow larger toward the tip, each cut at its end into pointed teeth; a
//     soft ferny mound a hand high.
//
// **Through the year**, from the months recorded for it (flowering May and
// June, in seed to July): the mound with short budded stems in April; the
// hanging urns; in June half the stems in smoke; all smoke in July; then
// the leaves alone, flat and dry in winter.
//
// Estimates, stated (P9): the flowering stems on a grown plant (six, three
// flowers each: the catalogue records nine clusters), the leaves in the
// mound, the styles drawn on a seed head (44), and every colour here, read
// off the photographs by eye and by the owner's clicks.
//
// ── Its kin (V4.85): the purple avens ───────────────────────────────────────
//
// *Geum rivale* (not reviewed by the owner), further down in a drawing of its
// own (`rivale`): it shares its cousin's hooked stalk and little else, for its
// bell is open and its seed head a brush, not smoke.
//
//   * **the flower** (404891057, 206972588): two to four to a stem, each hung
//     from a stalk of 25 to 45 mm that hooks over in its last centimetre. As wide
//     as it is long, 12 to 13 mm: five pointed sepals, plum to dusky crimson under
//     a grey down, two thirds to four fifths of its length; inside them and longer,
//     five broad blunt petals with their edges lapped, flesh pink with darker
//     veins; at the mouth a tuft of cream-yellow threads, 5 mm out of it in an
//     older one. The stem is red-brown, 2.5 mm, with a short pale down, and has
//     small cut bracts where it forks;
//   * **the seed head** (406663683, 206972588, 301640607): the flower turns to face
//     up and its sepals shut round it; then a ball of 45 to 50 dark red threads 15
//     mm long, 30 to 35 mm across, each kinked near a feathered tip, white and pink
//     silk up their lower halves, the sepals brown and hanging back below;
//   * **the leaf** (597150500, 429185390): eight at the ground on 6 to 12 cm stalks,
//     lying nearly flat, each ending in one leaflet 5 to 8 cm across, a round fan
//     with a heart foot or a broad egg, in three shallow lobes with blunt teeth of
//     two sizes; below it one to three unequal pairs of small leaflets, at times
//     the first of them nearly as large.
//
// The app's own photograph (226893183) is a stream bank with a circle drawn round
// something in its corner, and gave nothing. The catalogue records the flower
// violet and a star.
//
// Through its year: bells from its first month in flower, the first heads up in
// the middle of it, half of them by its end; no fruiting months are recorded, so
// the brushes stand until the plant dies back, and a few on dry stems after.
//
// Estimates for it: seven stems (the catalogue has eight) of three flowers, thirteen
// leaves at the ground, how long the brushes stand, its winter. Of its 56,000
// triangles at its fullest, half are in 19 bells, a tenth in three brushes and a
// third in its leaves; all in seed it is 59,000, three fifths of them brushes.

(function () {
  let K = null;
  function colours() {
    if (!K) {
      K = {
        out0: handRgb('#db8896'), out1: handRgb('#b24e60'), in0: handRgb('#e7c9b8'),
        star: handRgb('#93303f'), cream: handRgb('#efe2c4'), core: handRgb('#7a2a36'),
        stem0: handRgb('#6d4a44'), stem1: handRgb('#9a4350'), hair: handRgb('#f0e3e3'),
        plume0: handRgb('#c2617f'), plume1: handRgb('#efe6e6'), dryCup: handRgb('#d7b9a3'),
        bract: handRgb('#7f8f55'),
      };
    }
    return K;
  }

  // The urn at the end of its stalk: `o` where it joins, `ax` the way it
  // points (down, while it hangs). `size` 1 is a full flower, less a bud.
  function urn(B, o, ax, L, size, rnd) {
    const C = colours(), l = L * size, spin = rnd() * 6.283;
    // What is inside it, so no light shows between the sepals.
    handLathe(B.pig, o, ax, handEgg(l * 0.92, l * 0.4, B.n(5, 3), 0.75, 0.8), B.n(8, 5),
              (k) => handLit(handMix(C.core, C.cream, Math.pow(k, 5)), 0.15));
    for (let k = 0; k < 5; k++) {
      const f = handRing(ax, spin + k * 1.2566, 1.02);
      handSheet(B.pig, _hdAdd(o, _hdMul(f.r, l * 0.05)), f.t, f.n, {
        len: l * 1.12, wid: l * 0.76, rows: B.n(6, 3), cols: B.n(3, 2),
        profile: handOutline(0.42, 0.7, 1.15, 0.9),
        // Out from the stalk, round the bulge, in to the mouth, and its very tip out again.
        bend: (x) => 1.32 * Math.sin(Math.min(1, x / 0.72) * 1.571) - 0.5 * Math.pow(Math.max(0, x - 0.8) / 0.2, 2),
        cup: 0.75,
        col: (x) => handLit(handMix(C.in0, C.cream, x), 0.6),
        back: (x, u) => {
          const c = handMix(C.out0, C.out1, Math.pow(x, 1.4)), v = 1 - 0.12 * Math.abs(u);
          return [c[0] * v, c[1] * v, c[2] * v];
        } });
      // The star: a bractlet between each two sepals, straight out and curving back.
      const g = handRing(ax, spin + (k + 0.5) * 1.2566, 1.45 + 0.2 * rnd());
      handSheet(B.pig, _hdAdd(o, _hdMul(g.r, l * 0.1)), g.t, g.n, {
        len: l * (1.05 + 0.3 * rnd()) * (0.5 + 0.5 * size), wid: l * 0.12, rows: B.n(4, 2), cols: 1,
        profile: handOutline(0.25, 0.7, 1.4, 1), bend: [0, -0.75],
        col: () => handLit(C.star, 0.4) });
    }
  }

  // The smoke: the sepals opened into a cup, and every style a feather, all
  // swept toward `sweep`. `ripe` 0 to 1: how long they have grown.
  function smoke(B, o, ax, L, ripe, sweep, rnd) {
    const C = colours(), spin = rnd() * 6.283;
    for (let k = 0; k < 5; k++) {
      const f = handRing(ax, spin + k * 1.2566, 1.0);
      handSheet(B.pig, o, f.t, f.n, {
        len: L * 0.95, wid: L * 0.5, rows: B.n(3, 2), cols: B.n(2, 1), profile: handOutline(0.4, 0.6, 1.2, 0.9),
        bend: [0, 0.45], cup: 0.4,
        col: (x) => handLit(handMix(C.dryCup, C.cream, x), 0.6), back: (x) => handMix(C.out0, C.dryCup, 0.35 + 0.4 * x) });
    }
    const n = B.n(44, 16), len = 0.02 + 0.027 * ripe;
    for (let i = 0; i < n; i++) {
      const d0 = handRing(ax, i * 2.39996 + rnd(), 0.12 + 0.75 * Math.sqrt((i + 0.5) / n)).t;
      const d = _hdUnit(_hdAdd(d0, _hdMul(sweep, 0.3 * ripe)));
      const l = len * (0.7 + 0.5 * rnd()), tw = (rnd() - 0.5) * 2.6, sway = (rnd() - 0.5) * 1.6;
      handSheet(B.fuzz, _hdAdd(o, _hdMul(d, L * 0.15)), d, _hdUnit(_hdCross(d, _hdAdd(sweep, [0.01, 0.3, 0.02]))), {
        len: l, wid: Math.max(0.004, l * 0.11) * B.n(1, 1.8), rows: B.n(4, 2), cols: 1, profile: () => 1,
        bend: (x) => sway * x + 0.3 * Math.sin(x * 6 + i), twist: (x) => tw * x, uv: HAND_PLUME,
        col: (x) => handLit(handMix(C.plume0, C.plume1, Math.pow(x, 0.9 + 0.6 * ripe)), 0.95) });
    }
  }

  // A stem, red and hairy.
  function stalk(B, pts, r0, r1, rnd) {
    const C = colours();
    handTube(B.pig, pts, (k) => r0 + (r1 - r0) * k, B.n(5, 3), (k) => {
      const c = handMix(C.stem0, C.stem1, Math.min(1, k * 2.2));
      return [c[0], c[1], c[2], 0.15];
    });
    if (!B.whole()) return;
    handHairs(B.pig, pts, (k) => r0 + (r1 - r0) * k, { per: 1500, len: 0.0019, wid: 0.00036, lean: 1.15, spin: rnd() + rnd() + rnd() + rnd(),
      c0: handLit(handMix(C.stem1, C.hair, 0.3), 0.3), c1: handLit(handMix(C.stem1, C.hair, 0.8), 0.6) });
  }

  // A leaflet: a wedge cut at its end into `n` pointed teeth.
  function leaflet(B, at, dir, up, len, n, shade, rnd) {
    for (let k = 0; k < n; k++) {
      const a = (k - (n - 1) / 2) * (0.62 / Math.max(1, n - 1)) * 2;
      handSheet(B.leaf, at, _hdTurn(dir, up, a), up, {
        len: len * (1 - 0.18 * Math.abs(a)) * (0.92 + 0.16 * rnd()), wid: len * 0.42 * B.n(1, 1.7), rows: B.n(3, 1), cols: 1,
        profile: handOutline(0.62, 0.45, 1.5, 1.3), bend: [0.05, -0.3], cup: 0.4, uv: 'par',
        col: (x) => { const v = shade * (0.88 + 0.16 * x); return [v * 0.96, v, v * 0.88]; } });
    }
  }
  // One leaf from the crown: its stalk arching out, leaflets in pairs growing
  // toward the tip, the last ones a fan. `rank` 0 held up, 1 at the rim;
  // `lie` 1 flat (last year's).
  function leaf(B, c0, az, len, rank, lie, rnd) {
    const shade = 0.8 + 0.28 * rnd();
    const pts = handPath(c0, handDir(az, (1.3 - 0.5 * rank) * (1 - 0.7 * lie)),
                         handDir(az + (rnd() - 0.5) * 0.6, (0.3 - 0.4 * rank) * (1 - lie)), len, B.n(6, 3), 1);
    handTube(B.leaf, pts, (k) => 0.0013 - 0.0006 * k, B.n(4, 3),
             (k) => { const v = shade * (0.62 + 0.3 * Math.min(1, k * 3)); return [v * 1.02, v, v * 0.84]; });
    const pairs = B.n(7, 4);
    for (let j = 0; j < pairs; j++) {
      const k = 0.2 + 0.72 * (j / (pairs - 1)), q = handAlong(pts, k);
      const side = _hdUnit(_hdCross([0, 1, 0], q.dir)), up = _hdCross(q.dir, side);
      const l = len * (0.09 + 0.16 * Math.pow(k, 1.3)) * (j % 2 && j < pairs - 2 ? 0.6 : 1);   // small ones between
      for (let s = -1; s <= 1; s += 2) {
        const d = _hdTurn(_hdTurn(q.dir, up, s * (1.05 - 0.3 * k)), q.dir, s * 0.3);
        leaflet(B, q.at, d, up, l, k > 0.6 ? 3 : 2, shade, rnd);
      }
    }
    const end = handAlong(pts, 1), side = _hdUnit(_hdCross([0, 1, 0], end.dir));
    leaflet(B, end.at, end.dir, _hdCross(end.dir, side), len * 0.25, B.n(5, 3), shade, rnd);
  }

  // What each stage holds: what the stems carry, how tall they stand (a share
  // of the plant's height), and the leaves.
  const STAGES = {
    budded: { stems: (i, j) => 'bud', tall: 0.5, leaves: 13, lie: 0 },
    flower: { stems: (i, j) => (j === 2 && i % 2 ? 'bud' : 'urn'), tall: 0.82, leaves: 15, lie: 0 },
    late:   { stems: (i, j) => (i % 2 ? 'smoke0' : 'urn'), tall: 0.95, leaves: 16, lie: 0 },
    seed:   { stems: (i, j) => 'smoke1', tall: 1.0, leaves: 16, lie: 0 },
    leaf:   { stems: null, tall: 0, leaves: 17, lie: 0 },
    rest:   { stems: null, tall: 0, leaves: 9, lie: 1 },
  };

  function build(B, o) {
    const rnd = o.rnd, H = o.H, W = o.W, S = STAGES[o.stage] || STAGES.leaf, C = colours();
    const L = Math.max(0.013, Math.min(0.018, H * 0.057)) * B.n(1, 1.25);    // a sepal: 1.7 cm
    const leaves = B.n(S.leaves, Math.ceil(S.leaves * 0.7));
    for (let i = 0; i < leaves; i++) {
      const az = i * 2.39996 + rnd() * 0.6, rank = Math.sqrt((i + 0.5) / leaves);
      leaf(B, [Math.cos(az) * 0.012 * rank, 0, Math.sin(az) * 0.012 * rank], az,
           W * (0.24 + 0.14 * rank) * (0.85 + 0.3 * rnd()), rank, S.lie, rnd);
    }
    if (!S.stems) return;
    const stems = o.v ? 5 : 6, sweep = handDir(0.7, 0.1);
    for (let i = 0; i < stems; i++) {
      const az = i * 2.39996 + 2 + rnd() * 0.6, out = 0.35 + 0.65 * Math.sqrt((i + 0.5) / stems);
      const len = H * S.tall * (0.6 + 0.4 * rnd());
      const pts = handPath([Math.cos(az) * 0.02 * out, 0, Math.sin(az) * 0.02 * out],
                           handDir(az, 1.571 - 0.42 * out), handDir(az, 1.571 - 0.1 * out), len * 0.72, B.n(5, 3), 1);
      stalk(B, pts, 0.0017, 0.0013, rnd);
      const fork = handAlong(pts, 1);
      // The collar where it forks.
      for (let k = 0; k < B.n(5, 3); k++) {
        const f = handRing(fork.dir, k * 1.2566 + rnd(), 0.9 + 0.3 * rnd());
        handSheet(B.pig, fork.at, f.t, f.n, {
          len: L * 1.1, wid: L * 0.16, rows: 2, cols: 1, profile: handOutline(0.3, 0.6, 1.4, 1), bend: [0, 0.3],
          col: () => handLit(handMix(C.bract, C.stem1, 0.3), 0.4) });
      }
      for (let j = 0; j < 3; j++) {
        const what = S.stems(i, j), up = what.indexOf('smoke') === 0;
        const f = handRing(fork.dir, j * 2.094 + rnd() * 0.8, j ? 0.5 + 0.25 * rnd() : 0.12);
        // A hanging flower's stalk hooks over; in seed it has straightened.
        const end = up ? _hdUnit(_hdLerp(f.t, [0, 1, 0], 0.6)) : _hdUnit(_hdAdd(_hdMul(f.r, 0.35), [0, -1, 0]));
        const pl = len * (0.24 + 0.14 * rnd()) * (what === 'bud' ? 0.6 : 1);
        const pp = handPath(fork.at, f.t, end, pl, B.n(6, 3), up ? 1 : 1.7);
        stalk(B, pp, 0.0012, 0.001, rnd);
        const tip = handAlong(pp, 1);
        if (up) smoke(B, tip.at, tip.dir, L, what === 'smoke1' ? 1 : 0.35, sweep, rnd);
        else urn(B, tip.at, tip.dir, L, what === 'bud' ? 0.62 : 1, rnd);
      }
    }
  }

  function stage(p, month) {
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    const ph = handPhase(month, p.bloom_start || 5, p.bloom_end || 6);
    if (ph >= -1.5 && ph < 0) return 'budded';
    if (ph >= 0 && ph < 0.6) return 'flower';
    if (ph >= 0.6 && ph <= 1) return 'late';
    if (ph > 1 && ph < 2.5) return 'seed';
    return typeof diedBack === 'function' && diedBack(p, month) ? 'rest' : 'leaf';
  }

  HAND_MODELS['geum triflorum'] = {
    key: 'geum triflorum', variants: 2, leaf: '#6a9646', skin: 'pubescent', stage: stage, build: build,
  };

  // ── the purple avens ────────────────────────────────────────────────────────
  // Lengths are metres on a plant half a metre tall. `fan`: the round leaflet at
  // a leaf's end, one side of it, a lobe at a time: [how far off the middle, half
  // its own angle (radians), how far it reaches, its teeth], then how deep the
  // lobes are parted and the teeth cut, and how the blade is folded along its
  // veins, hangs at its end and rolls down at its sides. `egg`: the longer end
  // leaflet two leaves in five have. `cut`: a stem's leaf.
  const RIVALE = {
    stems: [7, 6, 4], leaves: [13, 12, 6], stalk: 0.115, blade: 0.046, bell: 0.0152,
    fan: { lobes: [[0, 0.52, 1, 7], [0.95, 0.44, 0.93, 6], [1.8, 0.42, 0.84, 5], [2.52, 0.32, 0.62, 3]], sinus: 0.84, bite: 0.025, sharp: 0.5, fold: 0.07, droop: 0.3, side: 0.18 },
    egg: { lobes: [[0, 0.5, 1.08, 7], [0.86, 0.4, 0.74, 6], [1.62, 0.38, 0.42, 4]], sinus: 0.88, bite: 0.028, sharp: 0.62, fold: 0.08, droop: 0.3, side: 0.14 },
    cut: { lobes: [[0, 0.42, 1, 3], [0.86, 0.4, 0.78, 3], [1.6, 0.3, 0.4, 1]], sinus: 0.5, bite: 0.06, sharp: 0.9, fold: 0.1, droop: 0.3, side: 0.1 },
    col: { stem0: '#6f4a45', stem1: '#7d4149', hair: '#e6d6d2', cup0: '#7c3a4c', cup1: '#93465a', cup2: '#5c2a3e', down: '#b898a6', petal0: '#e3a394', petal1: '#c9767e', vein: '#9d4458', thread: '#e6d98e', green: '#aebb6c',
           style: '#6d2434', style1: '#431b26', silk: '#dccdcb', tip: '#c3aaa4', husk: '#a98a64', husk1: '#6d4c38', dry: '#6d5542' } };
  function hues() {
    if (!RIVALE.C) { RIVALE.C = {}; for (const k in RIVALE.col) RIVALE.C[k] = handRgb(RIVALE.col[k]); }
    return RIVALE.C;
  }

  // A stem or a stalk of it: red-brown, with a short pale down.
  function limb(B, pts, r0, r1, rnd) {
    const C = hues();
    handTube(B.pig, pts, (k) => r0 + (r1 - r0) * k, B.n(5, 3), (k) => handLit(handMix(C.stem0, C.stem1, Math.min(1, 1.6 * k)), 0.12));
    if (!B.whole()) return;
    let far = 0;
    for (let i = 1; i < pts.length; i++) far += _hdLen(_hdSub(pts[i], pts[i - 1]));
    for (let j = 0, n = Math.round(far / 0.0012); j < n; j++) {
      const k = (j + rnd()) / n, q = handAlong(pts, k), f = handRing(q.dir, j * 2.39996, 1.2 + 0.5 * rnd()), c = handMix(C.stem0, C.stem1, 1.6 * k);
      handSliver(B.pig, _hdAdd(q.at, _hdMul(f.r, 0.85 * (r0 + (r1 - r0) * k))), f.t, q.dir, 0.0009 + 0.0009 * rnd(), 0.0002, 0, handLit(handMix(c, C.hair, 0.2), 0.3), handLit(handMix(c, C.hair, 0.75), 0.5));
    }
  }

  // One of its bells, from its stalk's end `o` facing `ax`, `g` of full size. The
  // wall (`far`, how far from its axis at `x` of its length) sets off sideways,
  // rounds the shoulder and hangs straight down to the mouth: five broad blunt
  // petals, edges lapped, inside five pointed downy sepals; at the mouth a tuft of
  // cream threads, hanging further out the older it is (`old`, 0 to 1). `shut`: a bud,
  // all sepal.
  function bell(B, o, ax, g, old, shut, rnd) {
    const C = hues(), l = RIVALE.bell * g, spin = rnd() * 6.283, tone = 0.9 + 0.22 * rnd(), open = shut ? 0 : 0.1 * rnd() + 0.08 * old, lean = 1.5, X0 = shut ? 0.8 : 0.6;
    if (!B.whole()) { handLathe(B.pig, o, ax, handEgg(l * 0.92, l * 0.42, 3, 0.75, 0.8), 5, (k) => handLit(handMix(C.cup1, C.petal1, k * k), 0.2)); return; }
    const turn = (x) => lean * Math.min(1, x / X0) + (shut ? 0.5 * Math.max(0, x - X0) : -open * x), far = (x) => l * X0 / lean * (Math.cos(lean * (1 - Math.min(1, x / X0))) - Math.cos(lean));
    // A sheet of that wall, `off` metres outside it.
    const sheet = (az, off, len, wid, rows, cols, full, col, back, flare) => {
      const f = handRing(ax, az, lean);
      handSheet(B.pig, _hdAdd(o, _hdMul(f.r, off)), f.t, f.n, { len: len, wid: wid, rows: rows, cols: cols, profile: full, bend: (x) => turn(x * len / l) - (flare || 0) * Math.pow(Math.max(0, x - 0.78) / 0.22, 2), cup: (x) => Math.min(1.3, 0.5 * wid * full(x) / (far(x * len / l) + off)), col: col, back: back });
      return f;
    };
    if (!shut) for (let k = 0; k < 5; k++) {
      const w = tone * (0.95 + 0.12 * rnd()), full = [0.6, 0.7, 0.82, 0.92, 1, 1, 0.94, 0.8, 0.5];
      sheet(spin + (k + 0.5 + 0.12 * (rnd() - 0.5)) * 1.2566, 0.0002 + 0.0001 * k + 0.0004 * (k % 2), l * (0.95 + 0.09 * rnd()), l * 0.68, 8, 6, (x) => full[Math.round(8 * x)],
        (x, u) => handLit(_hdMul(handMix(C.petal1, C.petal0, x), w), 0.5),
        // Its veins, a shade deeper, run out over its back; at the stalk it is the sepals' own red.
        (x, u) => _hdMul(handMix(handMix(handMix(C.petal1, C.petal0, x), C.vein, Math.round(3 * u + 3) % 2 ? 0.4 - 0.15 * x : 0.05), C.cup0, Math.max(0, 1 - 5 * x)), w), 0.25 * rnd());
    }
    const sepal = (x) => (x < 0.36 ? 0.55 + 0.45 * Math.sin(1.5708 * x / 0.36) : 1 - Math.pow((x - 0.36) / 0.64, 1.15) * 0.98), deep = (x) => { let d = 0; for (let y = 0; y < x; y += 0.02) d += Math.cos(lean - turn(y)) * l * 0.02; return d; };
    for (let k = 0; k < 5; k++) {
      const az = spin + k * 1.2566, long = shut ? 1 : 0.76 + 0.12 * rnd(), wide = l * (shut ? 0.62 : 0.52), over = shut ? 0.001 : 0.0019, w = tone * (0.92 + 0.16 * rnd()), pale = 0.12 + 0.2 * rnd();
      sheet(az, over, l * long, wide, 8, 4, sepal,      // (clear of the petals, or they show through it)
        () => handLit(_hdMul(C.cup1, w), 0.35),
        // Dusky, a grey down over it, darkest along its ribs.
        (x, u) => _hdMul(handMix(handMix(C.cup0, C.cup2, Math.abs(u) < 0.1 || Math.abs(u) > 0.9 ? 0.55 : 0), C.down, Math.abs(u) < 0.1 ? 0.05 : pale), w), shut ? 0 : 0.5 * rnd() * rnd());
      // Its down, a hair at a time: a ribbon of them came out as a row of white dots.
      const own = mulberry32(1 + Math.floor(rnd() * 1e9)), many = 24;
      for (let j = 0; j < many; j++) {
        const y = 0.05 + 0.9 * (j + own()) / many, x = y * long, r = far(x) + over, q = handRing(ax, az + (own() - 0.5) * 0.92 * wide * sepal(y) / r, lean), c = handMix(C.cup1, C.down, 0.3 + 0.7 * own());
        handSliver(B.pig, _hdAdd(o, _hdAdd(_hdMul(q.r, r), _hdMul(ax, deep(x)))), _hdUnit(_hdAdd(q.r, _hdMul(ax, 0.3 + own()))), ax, (0.0008 + 0.0008 * own()) * g, 0.00018, 0, handLit(c, 0.4), handLit(handMix(c, C.silk, 0.6), 0.6));
      }
      // And a small dark bract between each two sepals.
      const h = handRing(ax, az + 0.6283, 0.9);
      handSliver(B.pig, _hdAdd(o, _hdMul(h.r, l * 0.12)), h.t, _hdCross(ax, h.r), l * 0.3, l * 0.08, 0, handLit(C.cup2, 0.2), handLit(C.cup0, 0.3));
    }
    if (shut) return;
    handLathe(B.pig, _hdAdd(o, _hdMul(ax, 0.12 * l)), ax, handEgg(l * 0.5, l * 0.2, 3, 0.8, 0.7), 6, (k) => handLit(handMix(C.cup2, C.green, k), 0.2));
    // The tuft: threads with a yellow bead of an anther each, close together.
    for (let i = 0; i < 30; i++) {
      const f = handRing(ax, i * 2.39996 + spin, 0.34 * Math.sqrt((i + 0.5) / 30)), a = _hdAdd(o, _hdMul(f.t, l * 0.5)), e = _hdAdd(o, _hdMul(f.t, l * (0.8 + 0.34 * old + 0.14 * rnd()))), c = handLit(i < 9 ? handMix(C.thread, C.green, 0.5) : _hdMul(C.thread, 0.9 + 0.2 * rnd()), 0.45);
      handTube(B.pig, [a, e, _hdAdd(e, _hdMul(f.t, 0.0011 * g))], (x) => g * (x ? 0.00032 : 0.00012), 3, c, 1);
    }
  }

  // The head a bell turns into, facing `ax` (up): a ball of dark red threads, each
  // kinked near a feathered tip, white silk about their feet. The sepals stand up
  // round it at first (`ripe` 0), and hang below it, dry, at last (1).
  function brush(B, o, ax, g, ripe, rnd) {
    const C = hues(), spin = rnd() * 6.283, z = 0.001 * g, whole = B.whole(), tone = 0.85 + 0.3 * rnd();
    if (!whole) { handLathe(B.pig, _hdAdd(o, _hdMul(ax, 2 * z)), ax, handEgg(20 * z, (8 + 2 * ripe) * z, 3, 1, 0.5), 5, () => handLit(C.style, 0.3)); return; }
    const old = ripe > 0.5, m = _hdAdd(o, _hdMul(ax, (old ? 5 : 6) * z));
    for (let k = 0; k < 5; k++) {
      const f = handRing(ax, spin + k * 1.2566 + 0.2 * rnd(), old ? 1.7 + 0.5 * rnd() : 1.25), w = 0.85 + 0.3 * rnd(), c = old ? handMix(C.husk, C.husk1, rnd()) : handMix(C.cup1, C.green, 0.25), crook = 0.8 * (rnd() - 0.5), curl = -0.9 * rnd();
      handSheet(B.pig, o, f.t, f.n, { len: (old ? 11 : 10.5) * z, wid: (old ? 5 : 7.4) * z, rows: 5, cols: 2, profile: handOutline(0.4, 0.7, 1.1, 0.8), bend: old ? [0, curl] : (x) => 1.25 * Math.sin(1.5708 * Math.min(1, x / 0.6)), cup: old ? -0.5 : 0.8,
        twist: old ? (x) => crook * x : null, col: (x) => handLit(_hdMul(handMix(c, C.green, old ? 0 : 0.4 * x), w), 0.35), back: (x) => _hdMul(old ? c : handMix(C.cup0, C.green, 0.15 + 0.5 * x), w) });
    }
    handLathe(B.pig, _hdSub(m, _hdMul(ax, 3.5 * z)), ax, handEgg(7 * z, 3.4 * z, 4, 1, 0.5), 7, (k) => handLit(handMix(C.green, C.silk, 0.35 + 0.4 * k), 0.3));
    const n = 43, over = old ? 1.42 : 0.72;
    for (let i = 0; i < n; i++) {
      const lean = Math.acos(1 - over * (i + 0.5) / n), f = handRing(ax, i * 2.39996 + spin + 0.3 * (rnd() - 0.5), lean + 0.16 * (rnd() - 0.5)), long = (8.5 + 6 * ripe) * z * (0.8 + 0.36 * rnd()) * (old && lean > 1.2 ? 0.85 : 1);
      const a = _hdAdd(m, _hdMul(f.t, 2.6 * z)), side = _hdTurn(_hdPerp(f.t), f.t, rnd() * 6.283), bow = 0.1 * long * (rnd() - 0.3);
      const b = _hdAdd(a, _hdAdd(_hdMul(f.t, 0.55 * long), _hdMul(side, bow))), c = _hdAdd(b, _hdAdd(_hdMul(f.t, 0.42 * long), _hdMul(side, -0.6 * bow))), k1 = _hdAdd(c, _hdAdd(_hdMul(side, 0.8 * z), _hdMul(f.t, 0.3 * z))), e = _hdAdd(k1, _hdAdd(_hdMul(f.t, 2.4 * z), _hdMul(side, 0.9 * z * (rnd() - 0.8))));
      handTube(B.pig, [a, b, k1, e], (x) => z * (0.21 - 0.09 * x), 3, (x) => handLit(_hdMul(handMix(C.style, C.style1, x * (old ? 0.5 : 1)), tone), 0.35), 1);
      // Silk to more than half way up it and a feather at its tip, each hair a sliver:
      // a ribbon of them comes out as white dots from half a metre.
      for (let j = 0; j < 14; j++) {
        const tip = j > 11, q = tip ? _hdLerp(k1, e, 0.2 + 0.6 * (j - 12)) : _hdLerp(a, c, (j + rnd()) * 0.055), h = handRing(f.t, j * 2.39996 + 6.283 * rnd(), tip ? 0.7 : 0.25 + 0.45 * rnd());
        handSliver(B.pig, q, h.t, _hdCross(h.t, h.n), (tip ? 1.5 : 3.6 + 2 * rnd()) * z, (tip ? 0.24 : 0.4) * z, 0, handLit(handMix(C.style, C.silk, tip ? 0.3 : 0.7), 0.6), handLit(tip ? C.tip : C.silk, 0.8));
      }
    }
  }

  // A round blade in shallow lobes, `L` from its stalk's end `at` to its far edge,
  // heading `dir`, its face to `up`: one sheet from ear to ear, a toothed rim, and
  // its sunk veins drawn dark along the lobes and out to the teeth.
  function plate(B, at, dir, up, L, E, o) {
    const part = B.leaf, side = _hdUnit(_hdCross(up, dir)), whole = B.whole(), rnd = o.rnd, hue = o.shade, base = part.pos.length / 3, last = E.lobes.length - 1, rings = whole ? [0.4, 0.76, 1] : [1];
    const droop = E.droop * (0.5 + rnd()), fold = E.fold * (0.7 + 0.6 * rnd()), meet = E.lobes.map((l, k) => (k < last ? E.sinus * (l[2] + E.lobes[k + 1][2]) / 2 : l[2] * 0.8)), cols = [];
    for (let w = -last; w <= last; w++) {
      const k = Math.abs(w), s = w < 0 ? -1 : 1, l = E.lobes[k], n = whole ? 3 * l[3] : 2, tilt = 0.09 * (rnd() - 0.5), inner = k ? meet[k - 1] : meet[0], outer = meet[k];
      for (let c = w > -last ? 1 : 0; c <= n; c++) {
        const at = c % 3, no = Math.floor(c / 3), u = !whole ? c - 1 : 2 * (no + [0, 0.24, 0.8][at]) / l[3] - 1, e = 0.5 + 0.5 * u * s, low = k ? inner + (outer - inner) * e : inner;
        cols.push([s * l[0] + u * l[1], low + (l[2] - (inner + outer) / 2) * Math.pow(Math.max(0, Math.cos(1.5708 * u)), E.sharp), Math.abs(u), l[1], tilt, !whole ? 1 : at ? 1 + E.bite * (no % 2 ? 0.4 : 1.2) * (at === 1 ? 0.8 : 1) : 1 - E.bite]);
      }
    }
    const lie = (q, t) => {
      const r = q[1] * t * (t === 1 ? q[5] : 1), X = r * Math.cos(q[0]), Y = r * Math.sin(q[0]), h = fold * Math.sin(1.5708 * q[2]) * r * q[3] * 2 + q[4] * t * t * (1 - q[2]) - droop * Math.max(0, X) * X - E.side * Y * Y;
      const p = _hdAdd(at, _hdAdd(_hdMul(dir, X * L), _hdAdd(_hdMul(side, Y * L), _hdMul(up, h * L))));
      p[1] = Math.max(0.002, p[1]);
      return p;
    };
    const put = (q, t) => { const v = (0.86 + 0.14 * t) * (0.9 + 0.18 * Math.sin(1.5708 * q[2])) * (t > 0.9 ? 1.05 : 1); _hdVert(part, lie(q, t), [hue[0] * v * 0.98, hue[1] * v, hue[2] * v * 0.92], 9, 0); };
    put(cols[cols.length >> 1], 0);
    for (const t of rings) for (const q of cols) put(q, t);
    const m = cols.length;
    for (let c = 0; c < m - 1; c++) {
      part.idx.push(base, base + 1 + c, base + 2 + c);
      for (let r = 1; r < rings.length; r++) { const q = base + 1 + (r - 1) * m + c, w = q + m; part.idx.push(q, w, q + 1, q + 1, w, w + 1); }
    }
    if (!whole) return;
    const ink = [hue[0] * 0.6, hue[1] * 0.64, hue[2] * 0.62], on = (c, t) => _hdAdd(lie(cols[Math.max(0, Math.min(m - 1, Math.round(c)))], t), _hdMul(up, 0.0005));
    const vein = (pts, w0) => {
      for (let i = 0, was = part.pos.length / 3; i < pts.length; i++) {
        const d = _hdUnit(_hdSub(pts[Math.min(i + 1, pts.length - 1)], pts[Math.max(0, i - 1)])), b = _hdMul(_hdUnit(_hdCross(up, d)), w0 * L * (1 - 0.85 * i / (pts.length - 1)));
        _hdVert(part, _hdSub(pts[i], b), ink, 9, 0); if (i < pts.length - 1) _hdVert(part, _hdAdd(pts[i], b), ink, 9, 0);
        if (i) part.idx.push(was + 2 * i - 2, was + 2 * i, was + 2 * i - 1);
        if (i && i < pts.length - 1) part.idx.push(was + 2 * i - 1, was + 2 * i, was + 2 * i + 1);
      }
    };
    let mid = -1;
    for (let w = -last; w <= last; w++) {
      const l = E.lobes[Math.abs(w)], half = 1.5 * l[3], c = (mid += half) + (w === -last ? 1 : 0);
      vein([0.02, 0.4, 0.76, 0.95].map((t) => on(c, t)), 0.012 * (0.6 + 0.4 * l[2]));
      for (let k = 0; k < (L > 0.035 ? 2 : 0); k++) for (const s of [-1, 1]) {
        const from = 0.26 + 0.27 * k + (s > 0 ? 0.07 : 0), wide = s * half * (0.84 - 0.34 * k);
        vein([on(c, from), on(c + wide * 0.9 / (from + 0.93), (from + 0.93) / 2), on(c + wide, 0.93)], 0.007);
      }
      mid += half;
    }
  }

  // The purple avens itself: a rosette of leaves, each a round fan at the end of
  // its stalk with a few small leaflets below it, and stems forked at the top.
  const HELD = {
    leaf:   { leaves: 1 },
    budded: { leaves: 1, tall: 0.8, head: () => 'bud' },
    flower: { leaves: 1, tall: 1, head: (i, j) => (j === 2 ? 'bud' : 'bell') },
    full:   { leaves: 1, tall: 1, head: (i, j) => (j === 0 && i % 2 ? 'young' : 'bell') },
    late:   { leaves: 1, tall: 1, head: (i, j) => (j === 0 ? 'brush' : j === 1 ? 'young' : 'bell') },
    seed:   { leaves: 1, tall: 1, head: () => 'brush' },
    rest:   { leaves: 0.6, tall: 1, lie: 1, head: (i, j) => (j === 1 || (i + j) % 2 ? '' : 'brush') },
  };
  function rivale(B, o) {
    const rnd = o.rnd, H = o.H, W = o.W, S = HELD[o.stage] || HELD.leaf, C = hues(), R = RIVALE, z = Math.min(1, H / 0.5), lie = S.lie || 0, spin = rnd() * 6.283, zl = Math.min(z, W / 0.42);
    const nl = Math.round(B.n(R.leaves[o.v ? 1 : 0], R.leaves[2]) * S.leaves);
    for (let i = 0; i < nl; i++) {
      const az = spin + i * 2.39996 + 0.5 * (rnd() - 0.5), rank = Math.sqrt((i + 0.5) / nl), g = 0.74 + 0.4 * rnd(), wedge = i % 5 > 2, s = (0.86 + 0.2 * rnd()) * (lie ? 0.8 : 1), y = 0.12 * (rnd() - 0.4), shade = lie ? [s * 1.15, s * 0.92, s * 0.8] : [s * (1 + y), s, s * (1 - y)];
      const pts = handPath([Math.cos(az) * 0.01, 0.002, Math.sin(az) * 0.01], handDir(az, (1.35 - 0.6 * rank) * (1 - 0.85 * lie)), handDir(az + 0.4 * (rnd() - 0.5), (0.75 - 0.75 * rank) * (1 - lie)), R.stalk * zl * g * (0.8 + 0.36 * rank), B.n(6, 3), 1), e = handAlong(pts, 1);
      handTube(B.leaf, pts, (k) => (0.0015 - 0.0006 * k) * z, B.n(4, 3), [s * 0.98, s * 0.86, s * 0.7]);
      const level = lie ? 0.02 : 0.32 - 0.42 * rank + 0.3 * (rnd() - 0.5), dir = handDir(az + 0.5 * (rnd() - 0.5), level), up = _hdTurn(handDir(Math.atan2(dir[2], dir[0]), level + 1.5708), dir, (lie ? 0.1 : 0.6) * (rnd() - 0.5));
      // Two leaves in five end in an egg, not a fan, with two more nearly as large below it.
      plate(B, e.at, dir, up, R.blade * zl * g * (wedge ? 1.02 : 1), wedge ? R.egg : R.fan, { shade: shade, rnd: rnd });
      for (const [k, size] of B.whole() ? [[wedge ? 0.94 : 0.86, wedge ? 0.8 : 0.42], [0.7, 0.15], [0.54, 0.28], [0.36, 0.11]] : [[0.84, 0.5]]) {
        const q = handAlong(pts, k), f = _hdUnit(_hdSub(UP_, _hdMul(q.dir, q.dir[1]))), across = _hdCross(f, q.dir);
        for (const sd of [-1, 1]) {
          const d = _hdUnit(_hdAdd(_hdMul(q.dir, 0.42), _hdAdd(_hdMul(across, sd), _hdMul(f, 0.2 * rnd()))));
          if (size > 0.5) plate(B, q.at, d, _hdUnit(_hdSub(f, _hdMul(d, _hdDot(f, d)))), R.blade * zl * g * size * (0.86 + 0.2 * rnd()), R.egg, { shade: shade, rnd: rnd });
          else tab(B, q.at, d, _hdUnit(_hdSub(f, _hdMul(d, _hdDot(f, d)))), R.blade * zl * g * size * (0.8 + 0.4 * rnd()), size > 0.3 ? 4 : 3, shade);
        }
      }
    }
    if (!S.head) return;
    const ns = B.n(R.stems[o.v ? 1 : 0], R.stems[2]) - (lie ? 2 : 0);
    for (let i = 0; i < ns; i++) {
      const az = spin + 1 + i * 2.39996 + 0.4 * rnd(), out = Math.sqrt((i + 0.2) / ns), tall = H * S.tall * (1 - 0.3 * ((i * 0.618) % 1));
      const pts = handPath([Math.cos(az) * 0.03 * out, 0, Math.sin(az) * 0.03 * out], handDir(az, 1.5 - 0.42 * out), handDir(az + 0.5 * (rnd() - 0.5), 1.5 - 0.16 * out), tall * 0.76, B.n(7, 3), 1), fork = handAlong(pts, 1);
      if (lie) handTube(B.pig, pts, (k) => (0.0014 - 0.0004 * k) * z, B.n(5, 3), handLit(C.dry, 0.1)); else limb(B, pts, 0.0014 * z, 0.001 * z, rnd);
      // Two leaves on the way up, and small cut bracts where it forks.
      if (!lie) for (const [k, size] of [[0.3, 0.034], [0.62, 0.024], [1, 0.013], [0.995, 0.01]]) {
        const q = handAlong(pts, k), a = az + 2.4 * (k > 0.9 ? 9 * k : 1 + 3 * k) + rnd(), d = handDir(a, 0.5 - 0.3 * rnd()), s = 0.9 + 0.2 * rnd(), b = _hdAdd(q.at, _hdMul(d, size * z * 0.35));
        if (B.whole() && k < 0.9) handTube(B.leaf, [q.at, b], 0.0006 * z, 3, [s, s * 0.9, s * 0.7]);
        if (B.whole() || k < 0.9) plate(B, k < 0.9 ? b : q.at, d, handDir(a, 0.5 + 1.2), size * z, R.cut, { shade: [s * 1.02, s, s * 0.94], rnd: rnd });
      }
      const heads = i % 4 === 3 ? 4 : 3;
      for (let j = 0; j < heads; j++) {
        const what = S.head(i, j), hang = what === 'bell' || what === 'bud', len = tall * (j === 0 ? 0.2 : 0.11 + 0.07 * rnd()) * (what === 'bud' ? 0.6 : 1), f = handRing(fork.dir, spin + j * 2.2 + i, j ? 0.55 + 0.25 * rnd() : 0.16);
        // A flower's stalk goes up and hooks over close to its end; a head's stands straight.
        const top = handPath(fork.at, f.t, _hdUnit(_hdLerp(f.t, UP_, hang ? 0.35 : 0.6)), len, B.n(4, 2), 1), e = handAlong(top, 1), over = _hdUnit([e.dir[0] + 0.3 * f.r[0], 0, e.dir[2] + 0.3 * f.r[2]]);
        const hook = !hang ? [] : (B.whole() ? [0.5, 1.2, 1.9, 2.5, 2.9] : [1.6, 2.9]).map((a) => _hdAdd(e.at, _hdMul(_hdAdd(_hdMul(over, 1 - Math.cos(a)), _hdMul(UP_, Math.sin(a) * 1.1)), 0.0062 * z)));
        const line = top.concat(hook);
        if (lie) handTube(B.pig, line, 0.0007 * z, B.n(4, 3), handLit(C.dry, 0.1)); else limb(B, line, 0.00095 * z, 0.00075 * z, rnd);
        const p = line[line.length - 1], way = hang ? _hdUnit(_hdAdd([0, -1, 0], _hdMul(over, 0.25 - 0.5 * rnd()))) : _hdUnit(_hdLerp(e.dir, f.r, 0.25 * rnd()));
        if (what === 'bell') bell(B, p, way, z * (0.92 + 0.14 * rnd()), rnd() * rnd(), 0, rnd);
        else if (what === 'bud') bell(B, p, way, z * (0.5 + 0.2 * rnd()), 0, 1, rnd);
        else if (what === 'young') brush(B, p, way, z * 0.95, 0.25, rnd);
        else if (what === 'brush') brush(B, p, way, z * (0.92 + 0.16 * rnd()), 1, rnd);
      }
    }
  }
  const UP_ = [0, 1, 0];
  // A small leaflet with a few blunt teeth round its end.
  function tab(B, at, dir, up, len, teeth, hue) {
    const part = B.leaf, s = _hdUnit(_hdCross(up, dir)), n = B.whole() ? 2 * teeth + 2 : 4, b = part.pos.length / 3;
    const put = (x, y, k) => _hdVert(part, _hdAdd(at, _hdAdd(_hdMul(dir, x * len), _hdAdd(_hdMul(s, y * len), _hdMul(up, len * (0.22 * Math.abs(y) - 0.2 * x * x))))), [hue[0] * k, hue[1] * k, hue[2] * k * 0.94], 9, 0);
    put(0.42, 0, 0.9);
    for (let j = 0; j <= n; j++) { const a = -3.1416 + 6.2832 * j / n, r = (j % 2 ? 1.08 : 0.92) * (Math.abs(a) > 3 ? 0.88 : 1); put(0.46 + 0.52 * r * Math.cos(a), 0.43 * r * Math.sin(a), 1.02); }
    for (let j = 0; j < n; j++) part.idx.push(b, b + 1 + j, b + 2 + j);
  }
  function turning(p, month) {
    const s = stage(p, month), ph = handPhase(month, p.bloom_start || 5, p.bloom_end || 7);
    if (s === 'rest' || ph < -1.5 || (p.opacity == null ? 1 : p.opacity) < 0.25) return s;
    return ph > 1 ? 'seed' : ph < 0 ? 'budded' : ph < 0.34 ? 'flower' : ph < 0.84 ? 'full' : 'late';
  }
  HAND_MODELS['geum rivale'] = {
    key: 'geum rivale', variants: 2, leaf: '#467f36', skin: 'pubescent', stage: turning, build: rivale, rises: { leaf: true, budded: true },
  };
  if (typeof module !== 'undefined') module.exports = { stage: stage, STAGES: STAGES };
})();

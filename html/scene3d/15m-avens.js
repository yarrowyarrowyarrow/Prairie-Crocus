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
    const d = handAlong(pts, 0.5).dir, a = _hdPerp(d);
    for (let j = 0; j < 2; j++) {
      handFringe(B.fuzz, pts, _hdTurn(a, d, j * 3.1416 + rnd()), r0 * 2.6, handLit(C.hair, 0.9),
                 handRun(HAND_COAT, 0.45, rnd()), 0.3);
    }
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
  if (typeof module !== 'undefined') module.exports = { stage: stage, STAGES: STAGES };
})();

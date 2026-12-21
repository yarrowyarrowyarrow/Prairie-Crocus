// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The strawberries, made by hand (V4.49, F369) ────────────────────────────
//
// *Fragaria virginiana* and *F. vesca*. The owner, on the reference page, 21
// December 2026. Of the woodland strawberry: *"The leaves need their serated
// edges reflected. The flowers are more sparse and sit closer to the ground.
// The flower shape needs work as the petals are separate and the yellow
// centre is more round and pronounced."* Of the wild strawberry: *"The plant
// ought to be more along the ground, similar to the other strawberry. It
// ought to have red runners"*. Both were a posy of white flowers on tall
// stalks over a few plain diamonds.
//
// One model with two sets of numbers (KINDS), built on 15j-byhand.js's pen
// from the photographs the owner picked (iNaturalist photo ids):
//
//   * **the leaf** (virginiana 321256554, 210874959; vesca 47851000,
//     516796244): three leaflets at the end of a long hairy stalk, each
//     toothed like a saw from its middle to its end, the veins straight to
//     the teeth. The wild one's are blue-green, blunt, the end tooth short;
//     the woodland one's bright green, thin, more pointed and pleated;
//   * **the flower** (72029783, 197429433; 501245730, 327262355): five round
//     white petals narrowed at the foot, so green shows between them; a round
//     yellow middle in a ring of yellow stamens; green sepals behind. A few
//     to a stalk, among or under the leaves;
//   * **the fruit** (47850761, 9042713; 689264326, 461803005): hanging, red:
//     round with the seeds sunk in on the wild one, longer with the seeds
//     standing on it on the woodland one; white before it reddens;
//   * **the runners** (197429433, 600014255): thin, red, out over the ground,
//     a small plant at the end.
//
// **Through the year**, from the months recorded for them (flowering May and
// June; in fruit to July, the woodland one to August): the leaves; flowers;
// the last flowers and the first green and white fruit; red fruit, and the
// runners out; then the leaves and runners, and last year's leaves flat in
// winter.
//
// Estimates, stated (P9): the leaves of a grown plant (twelve), its flower
// stalks (three and two: the owner asks for fewer than the six recorded),
// the runners (four and three), and every colour here, read off the
// photographs by eye and by the owner's clicks.

(function () {
  // `leaflet`: its length as a share of the plant's width, its width as a
  // share of that, where it is widest, how blunt its end (under 1 blunter),
  // its teeth a side. `flower`: a petal's length (m). `berry`: length and
  // width as shares of 1 cm, and whether the seeds stand out.
  const KINDS = {
    'fragaria virginiana': {
      green: '#5d8a58', leaflet: { len: 0.095, wide: 0.74, peak: 0.6, tip: 0.5, teeth: 7 },
      stalks: 3, flowers: 3, petal: 0.0095, berry: [1.0, 0.92, false], runners: 4, runner: '#b23a48' },
    'fragaria vesca': {
      green: '#5f9a3c', leaflet: { len: 0.105, wide: 0.7, peak: 0.5, tip: 0.8, teeth: 9 },
      stalks: 2, flowers: 2, petal: 0.007, berry: [1.3, 0.78, true], runners: 3, runner: '#93405c' },
  };
  let T = KINDS['fragaria virginiana'];
  let K = null;
  function colours() {
    if (!K) {
      K = {
        white: handRgb('#fbfbf6'), foot: handRgb('#eef0da'), mid0: handRgb('#c9b72e'), mid1: handRgb('#ecd94a'),
        anther: handRgb('#e3b92c'), sepal: handRgb('#6f9a4a'), stalk: handRgb('#8a8a58'), hair: handRgb('#eef0e6'),
        red0: handRgb('#c4202a'), red1: handRgb('#e24a3c'), unripe: handRgb('#e9e6c2'), seed: handRgb('#e0c65a'),
      };
    }
    return K;
  }

  // A leaf: three toothed leaflets at the end of its stalk. `lie` 1 is flat.
  function leaf(B, c0, az, W, size, rank, lie, rnd) {
    const C = colours(), shade = 0.8 + 0.26 * rnd(), Lf = T.leaflet;
    const pts = handPath(c0, handDir(az, (1.25 - 0.45 * rank) * (1 - 0.8 * lie)),
                         handDir(az + (rnd() - 0.5) * 0.6, (0.55 - 0.45 * rank) * (1 - lie)),
                         W * (0.1 + 0.1 * rank + 0.05 * rnd()) * size, B.n(4, 2), 1);
    handTube(B.leaf, pts, 0.0009, B.n(4, 3), [shade * 0.75, shade * 0.72, shade * 0.6]);
    if (B.whole()) {
      const d = handAlong(pts, 0.5).dir;
      handFringe(B.fuzz, pts, _hdPerp(d), 0.0028, handLit(C.hair, 0.9), handRun(HAND_COAT, 0.4, rnd()), 0.2);
    }
    const end = handAlong(pts, 1), el = (0.18 - 0.3 * rank) * (1 - lie);
    const dir = handDir(az, el), up = handDir(az, el + 1.571), len = W * Lf.len * size;
    for (let k = -1; k <= 1; k++) {
      handLeaf(B, end.at, _hdTurn(dir, up, k * 1.25), up, {
        len: len * (k ? 0.92 : 1) * (0.92 + 0.16 * rnd()), wid: len * Lf.wide, stalk: len * 0.05, peak: Lf.peak,
        foot: 0.2, tip: Lf.tip, teeth: Lf.teeth, rise: 0.12, droop: 0.25 + 0.3 * rnd(), fold: 0.45,
        shade: shade, rows: 8, cols: 2 });
    }
  }

  // A flower: five round petals narrow at the foot, the sepals between them,
  // a round yellow middle in its ring of stamens.
  function flower(B, o, ax, P, rnd) {
    const C = colours(), spin = rnd() * 6.283;
    for (let k = 0; k < 5; k++) {
      const f = handRing(ax, spin + k * 1.2566 + (rnd() - 0.5) * 0.12, 1.3 + 0.12 * rnd());
      handSheet(B.pig, _hdAdd(o, _hdMul(f.r, P * 0.3)), f.t, f.n, {
        len: P, wid: P * 0.98, rows: B.n(4, 2), cols: B.n(3, 1), profile: handOutline(0.6, 0.16, 0.5, 1.5),
        bend: [0.05, 0.25], cup: 0.3,
        col: (x) => handLit(handMix(C.foot, C.white, Math.min(1, x * 4)), 0.8) });
      const g = handRing(ax, spin + (k + 0.5) * 1.2566, 1.42);
      handSheet(B.pig, o, g.t, g.n, { len: P * 0.95, wid: P * 0.34, rows: B.n(2, 1), cols: 1,
                                      profile: handOutline(0.35, 0.6, 1.3, 1), col: () => handLit(C.sepal, 0.4) });
    }
    const R = P * 0.36 * B.n(1, 1.3);
    handLathe(B.pig, o, ax, [[0, R * 0.8], [R * 0.45, R], [R * 0.95, R * 0.7], [R * 1.2, 0]], B.n(8, 5),
              (k) => handLit(handMix(C.mid0, C.mid1, k), 0.2));
    if (!B.whole()) return;
    for (let i = 0; i < 18; i++) {
      const d = handRing(ax, i * 0.349 + rnd() * 0.1, 1.0 + 0.3 * rnd()).t;
      handLathe(B.pig, _hdAdd(o, _hdMul(d, P * (0.42 + 0.08 * rnd()))), d, [[0, 0], [P * 0.05, P * 0.045], [P * 0.1, 0]], 3,
                () => handLit(C.anther, 0.3));
    }
  }

  // A berry hanging at `o` along `ax`: `ripe` 0 white, 1 red.
  function berry(B, o, ax, ripe, rnd) {
    const C = colours(), len = 0.01 * T.berry[0] * (0.8 + 0.3 * rnd()), rad = 0.005 * T.berry[1] * (0.85 + 0.3 * rnd());
    const c0 = handMix(C.unripe, C.red0, ripe), c1 = handMix(C.unripe, C.red1, ripe);
    // The hull: its sepals turned back over the fruit's shoulder.
    for (let k = 0; k < B.n(5, 3); k++) {
      const f = handRing(ax, k * 1.2566, 1.35);
      handSheet(B.pig, o, f.t, f.n, { len: rad * 1.5, wid: rad * 0.6, rows: 1, cols: 1,
                                      profile: handOutline(0.3, 0.7, 1.3, 1), col: () => handLit(C.sepal, 0.4) });
    }
    handLathe(B.pig, o, ax, handEgg(len, rad, B.n(6, 3), T.berry[2] ? 0.62 : 0.8, T.berry[2] ? 0.8 : 0.62), B.n(8, 5),
              (k) => handLit(handMix(c0, c1, k), 0.25));
    if (!B.whole() || ripe < 0.5) return;
    for (let i = 0; i < 22; i++) {
      const v = 0.14 + 0.72 * ((i + 0.5) / 22), an = i * 2.39996;
      const rr = rad * Math.pow(Math.sin(Math.PI * Math.pow(v, T.berry[2] ? 0.62 : 0.8)), T.berry[2] ? 0.8 : 0.62);
      const r = handRing(ax, an, 1.571).t;
      handLathe(B.pig, _hdAdd(o, _hdAdd(_hdMul(ax, len * v), _hdMul(r, rr * (T.berry[2] ? 1.0 : 0.93)))), r,
                [[0, rad * 0.07], [rad * 0.12, 0]], 3, () => handLit(C.seed, 0.2));
    }
  }

  // What the flower stalks carry by stage ('' none), and the runners' reach.
  const STAGES = {
    leaf:   { what: () => '', leaves: 1, lie: 0, run: 1 },
    spring: { what: () => '', leaves: 0.7, lie: 0, run: 0 },
    flower: { what: () => 'flower', leaves: 1, lie: 0, run: 0.3 },
    late:   { what: (i) => (i % 3 === 0 ? 'flower' : i % 3 === 1 ? 'white' : 'red'), leaves: 1, lie: 0, run: 0.6 },
    fruit:  { what: (i) => (i % 4 === 3 ? 'white' : 'red'), leaves: 1, lie: 0, run: 1 },
    rest:   { what: () => '', leaves: 0.5, lie: 1, run: 0 },
  };

  function build(B, o) {
    const rnd = o.rnd, H = o.H, W = o.W, S = STAGES[o.stage] || STAGES.leaf, C = colours();
    const leaves = Math.round(B.n(12, 8) * S.leaves);
    for (let i = 0; i < leaves; i++) {
      const az = i * 2.39996 + rnd() * 0.6, rank = Math.sqrt((i + 0.5) / leaves);
      leaf(B, [Math.cos(az) * 0.008 * rank, 0, Math.sin(az) * 0.008 * rank], az, W, 0.8 + 0.4 * rnd(), rank, S.lie, rnd);
    }
    // The flower stalks: short, leaning out, forking into a few stalks.
    let n = 0;
    for (let i = 0; i < T.stalks; i++) {
      const what0 = S.what(0);
      if (!what0) break;
      const az = i * 2.39996 + 1.2 + rnd(), fruiting = o.stage === 'fruit';
      const pts = handPath([Math.cos(az) * 0.006, 0, Math.sin(az) * 0.006], handDir(az, 1.15),
                           handDir(az, fruiting ? 0.25 : 0.7), Math.min(0.13, H * (0.4 + 0.2 * rnd()) * (fruiting ? 1.7 : 1)), B.n(4, 2), 1);
      handTube(B.pig, pts, 0.0008, B.n(4, 3), handLit(C.stalk, 0.15));
      const fork = handAlong(pts, 1);
      for (let j = 0; j < T.flowers; j++) {
        const what = S.what(n++), hang = what !== 'flower';
        const f = handRing(fork.dir, j * 2.4 + rnd(), 0.5 + 0.3 * rnd());
        const pp = handPath(fork.at, f.t, hang ? _hdUnit(_hdAdd(_hdMul(f.r, 0.4), [0, -1, 0])) : _hdUnit(_hdLerp(f.t, [0, 1, 0], 0.55)),
                            0.012 + 0.012 * rnd(), B.n(3, 2), hang ? 1.5 : 1);
        handTube(B.pig, pp, 0.0006, 3, handLit(C.stalk, 0.15));
        const tip = handAlong(pp, 1);
        if (what === 'flower') flower(B, tip.at, tip.dir, T.petal * (0.9 + 0.2 * rnd()), rnd);
        else berry(B, tip.at, tip.dir, what === 'red' ? 1 : 0.08, rnd);
      }
    }
    // The runners: red, out over the ground, a small plant at the end of each.
    const reach = W * 0.62 * S.run, red = handRgb(T.runner);
    for (let i = 0; i < (S.run ? T.runners : 0); i++) {
      const az = i * (6.283 / T.runners) + 0.5 + rnd() * 0.8, len = reach * (0.7 + 0.3 * rnd());
      const pts = [[0, 0.004, 0]];
      for (let k = 1; k <= B.n(6, 3); k++) {
        const x = k / B.n(6, 3), a = az + 0.35 * Math.sin(x * 3 + i);
        pts.push([Math.cos(a) * len * x, 0.004 + 0.012 * Math.sin(Math.PI * x) * (1 - x * 0.6), Math.sin(a) * len * x]);
      }
      handTube(B.pig, pts, 0.0007, 3, handLit(red, 0.15));
      const end = pts[pts.length - 1];
      for (let k = 0; k < B.n(3, 1); k++) leaf(B, end, az + k * 2.1, W, 0.4, 0.3 + 0.3 * k, 0, rnd);
    }
  }

  function stage(p, month) {
    if (typeof diedBack === 'function' && diedBack(p, month)) return 'rest';
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    const ph = handPhase(month, p.bloom_start || 5, p.bloom_end || 6);
    if (ph >= 0 && ph < 0.6) return 'flower';
    if (ph >= 0.6 && ph <= 1) return 'late';
    // In fruit for as long as its own record says.
    if (ph > 1 && p.fruit_start && handPhase(month, p.fruit_start, p.fruit_end) >= 0
        && handPhase(month, p.fruit_start, p.fruit_end) <= 1) return 'fruit';
    return ph < 0 ? 'spring' : 'leaf';
  }

  for (const key in KINDS) {
    HAND_MODELS[key] = {
      key: key, variants: 2, leaf: KINDS[key].green, stage: stage,
      build: (B, o) => { T = KINDS[key]; build(B, o); },
    };
  }
  if (typeof module !== 'undefined') module.exports = { stage: stage, STAGES: STAGES };
})();

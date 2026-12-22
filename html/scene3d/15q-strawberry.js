// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The strawberries (V4.49) and two low brambles (V4.58), made by hand, F369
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
//
// **The dwarf raspberry and the dewberry** (*Rubus arcticus*, *R. pubescens*,
// V4.58) are kin with three leaflets too, and are not rosettes: their leaves
// stand up short shoots that come up over a patch (`shoots`), and each has a
// leaflet, a flower and a fruit of its own (`pleated`, `bloom`, `bead`).
//
// Of the dwarf raspberry the owner wrote: *"petals ought to be more separate
// of eachother than the model reflects, more wrinkly. Leaves are okay but
// could use the texture/colour better. Fruit and flower should be seperate."*
// From its picks:
//
//   * **the flower** (395271102, 566334037, 207009058): five to seven narrow
//     petals with air between them, each a strap widening to a blunt end, its
//     edges crinkled and no two lying alike; magenta at the foot, paler pink
//     toward the end; narrow sepals turned back between them; in the middle
//     the stamens standing together in a small pale cone;
//   * **the fruit** (685473723, 699219261): on a stalk of its own and never
//     with a flower: a dozen or so round shining red beads on a dome, the
//     hull spread behind it, nodding;
//   * **the leaf** (412873449, 207009058): three leaflets, the end one a
//     blunt diamond, the two beside it broader on their outer halves; blunt
//     teeth, a vein sunk straight to each, the blade raised between the veins
//     so it is ribbed like a fan; green, bronze toward the edge;
//   * **the plant** (394196442, 412873449): upright shoots a hand high, a few
//     leaves up each and one flower at its end, standing over a patch.
//
// Of the dewberry: *"Leaves shape is okay but striation is necessary for the
// full effect. Foliage should be a bit bit more dense."* From its picks:
//
//   * **the leaf** (54088241, 450807468, 3674707): three leaflets drawn out
//     to sharp points, the end one a diamond; sharp teeth, a small one
//     between each two; seven veins a side, each straight to a tooth and sunk
//     in the blade. That is the striation, and it is modelled, not drawn: the
//     blade is folded along every vein, so the light falls on it in stripes;
//   * **the flower** (3674707, 41887885, 606775633): small and white, five
//     narrow petals half upright and often twisted, the sepals turned back,
//     the stamens a pale tuft; one to three at a shoot's end, over the leaves;
//   * **the fruit** (406724669, 529268004): a dark red raspberry of a score
//     of beads, held up on its stalk in its hull;
//   * **the plant** (606775633, 550122477, 175470879): it trails. Slim
//     red-brown stems run out over the ground, and short leafy shoots stand
//     up along them, their leaves held level and overlapping.
//
// Their year, from their months (the dwarf raspberry flowering June and July
// and in fruit July and August; the dewberry flowering in June and in fruit
// July and August): shoots coming up (the leafy plant, which the scene raises
// in spring); flowers; for the raspberry a month of flowers on some shoots
// and green and red fruit on others; fruit (the stage 'seed', where the
// strawberries keep their own 'fruit'); leaves; in winter a few withered
// leaves flat on the ground, and the dewberry's runners.
//
// Estimates, stated (P9), for the two: the shoots of a patch (twenty-two, and
// fifteen with five runners: counted from 412873449 and 606775633, a score of
// leaves in a hand and a half's width, and the owner asks the dewberry for
// more), the leaves of a shoot (three), the shoots that flower (five in
// eight, and half of them with one to three flowers: fourteen and about
// fifteen flowers, where the catalogue has six stalks for each; 412873449
// shows seven spent flowers in a third of such a patch), a fruit's beads
// (fourteen and eighteen), and every colour, read off the photographs by eye
// and by the owner's clicks. A leaflet has five and seven veins a side; the
// dewberry's has up to ten. Neither is drawn with its hair.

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
    // The brambles (V4.58) are patches of shoots. `shoots`: how many (whole
    // plant, its other variant, light), how far out they stand (`reach`, of
    // the plant's width), how tall (`tall`, of its height), the leaves up
    // each and its leaves' stalks (of the width), the share that flower and
    // how many flowers each carries (`cyme`: at least, and how many more).
    // `leaflet` as above, with its veins a side, how deep its teeth (`bite`),
    // how far a vein leans forward (`slant`), how deep the blade folds along
    // it (`pleat`), how far the side leaflets stand from the end one and how
    // lopsided they are, and its edge's tint. The flower: its petals (at
    // least, and how many more), their length (m), breadth, how far they
    // lean from upright, how crinkled, their colours from foot to end and
    // beneath, the stamens' (`heart`). The fruit: its radius (m), its beads
    // and their size, its two reds, whether it nods. `trail`: runners.
    'rubus arcticus': {
      green: '#6c9550', shoots: [22, 20, 8], reach: 0.36, tall: [0.2, 0.5], per: 3, stalk: [0.05, 0.085],
      flowering: 0.62, cyme: [1, 0], stem: '#96895c',
      leaflet: { len: 0.072, most: 0.034, wide: 0.86, peak: 0.42, foot: 0.22, tip: 0.6, veins: 5, bite: 0.09, slant: 0.3,
                 pleat: 0.08, hang: [0.08, 0.2], spread: 1.3, asym: 0.16, edge: [1.16, 0.93, 0.83] },
      petals: [5, 3], petal: 0.0095, broad: 0.46, lean: 1.3, crinkle: 0.6, p0: '#a3307f', p1: '#c873c4', pb: '#d39acf',
      heart: ['#e9cfe8', '#c79bc6'], fruit: 0.0048, drupes: 14, drupe: 0.42, reds: ['#b01d2a', '#dd3d38'], nod: true },
    'rubus pubescens': {
      green: '#5a9140', shoots: [15, 14, 6], reach: 0.34, tall: [0.15, 0.6], per: 3, stalk: [0.09, 0.14],
      flowering: 0.5, cyme: [1, 3], stem: '#8f9660', trail: 5, runner: '#8d5f45',
      leaflet: { len: 0.105, most: 0.05, wide: 0.7, peak: 0.32, foot: 0.14, tip: 1.2, veins: 7, bite: 0.1, slant: 0.35,
                 pleat: 0.075, hang: [0.12, 0.25], spread: 1.35, asym: 0.2, edge: [1, 1, 1] },
      petals: [5, 0], petal: 0.0072, broad: 0.4, lean: 0.95, crinkle: 0.3, p0: '#eef2e2', p1: '#fafaf5', pb: '#f0f1e6',
      heart: ['#f1eedc', '#d9d2b0'], fruit: 0.005, drupes: 18, drupe: 0.36, reds: ['#8f1830', '#c22d48'], nod: false },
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

  // ── the brambles' own parts ────────────────────────────────────────────────
  function tones() {
    if (!T.C) {
      T.C = { p0: handRgb(T.p0), p1: handRgb(T.p1), pb: handRgb(T.pb), h0: handRgb(T.heart[0]), h1: handRgb(T.heart[1]),
              f0: handRgb(T.reds[0]), f1: handRgb(T.reds[1]), green: handRgb('#a9b86a'), sepal: handRgb('#6f9a4a'),
              stem: handRgb(T.stem), stalk: handRgb('#8a9a5c'), runner: handRgb(T.runner || T.stem) };
    }
    return T.C;
  }

  // A leaflet, from `at` along `dir`, its face to `up`: a vein straight to
  // each main tooth and a small tooth between; the blade folded along every
  // vein, a valley on the vein and a ridge between two (the striation: 01c's
  // drawn veins are set on the valleys by where each row says it is on the
  // leaf). `k`: -1 and 1 the side leaflets, broader on their outer halves.
  function pleated(B, at, dir, up, len, k, shade, flat, rnd) {
    const L = T.leaflet, part = B.leaf, side = _hdUnit(_hdCross(up, dir)), base = part.pos.length / 3;
    const rows = B.n(4 * L.veins, 3), out = handOutline(L.peak, L.foot, L.tip, 0.9), hw = len * L.wide * 0.5;
    const droop = flat ? 0 : L.hang[0] + L.hang[1] * rnd(), fold = flat ? 0.05 : 0.12 + 0.13 * rnd(), rise = flat ? 0.1 : 0.14;
    for (let i = 0; i <= rows; i++) {
      // 2: a vein and its tooth; 0: half way to the next; 1 and 3: the notches.
      const x = i / rows, ph = B.whole() ? i % 4 : 1;
      const tooth = !B.whole() || !i || i === rows ? 1 : ph === 2 ? 1 + L.bite : ph === 0 ? 1 + L.bite * 0.3 : 1 - L.bite * 0.7;
      const fan = ph === 2 ? -1 : ph === 0 ? 1 : 0, v = shade * (0.9 + 0.12 * x) * (1 + 0.07 * fan);
      for (let j = -1; j <= 1; j++) {
        const a = Math.abs(j), w = hw * out(x) * tooth * (1 + L.asym * k * j), X = x * len + L.slant * a * w, xn = X / len;
        const Z = (fold + fan * L.pleat) * a * w + len * (rise * xn - droop * xn * xn);
        const tint = a ? L.edge : [1, 1, 1];
        _hdVert(part, _hdAdd(at, _hdAdd(_hdMul(dir, X), _hdAdd(_hdMul(side, j * w), _hdMul(up, Z)))),
                [v * 0.97 * tint[0], v * tint[1], v * 0.9 * tint[2]], j, (B.whole() ? i / 26 : x * 0.8) + 0.38 * a);
      }
    }
    for (let i = 0; i < rows; i++) {
      for (let j = 0; j < 2; j++) {
        const a = base + i * 3 + j, b = a + 1, e = a + 3, f = e + 1;
        part.idx.push(a, e, b, b, e, f);
      }
    }
  }
  // A leaf: three leaflets at the end of a slim stalk, from `at` heading `az`
  // and `el` above level; the blades held level. `flat`: withered, on the ground.
  function trefoil(B, at, az, el, stalk, len, flat, rnd) {
    const shade = 0.8 + 0.26 * rnd();
    const pts = handPath(at, handDir(az, el), handDir(az, el * 0.45), stalk, B.n(3, 2), 1);
    handTube(B.leaf, pts, 0.0006, 3, [shade * 0.8, shade * 0.72, shade * 0.6]);
    const end = handAlong(pts, 1), be = flat ? 0.02 : -0.05 + 0.3 * rnd();
    const dir = handDir(az, be), up = handDir(az, be + 1.571);
    for (let k = -1; k <= 1; k++) {
      pleated(B, end.at, _hdTurn(dir, up, k * T.leaflet.spread), up, len * (k ? 0.88 : 1) * (0.94 + 0.12 * rnd()), k, shade, flat, rnd);
    }
  }

  // A flower at `o` facing `ax`: narrow petals that do not touch, each a strap
  // widening to a blunt end with a crinkled edge; the sepals turned back
  // between them; the stamens standing together in the middle.
  function bloom(B, o, ax, P, rnd) {
    const C = tones(), n = T.petals[0] + Math.floor(rnd() * T.petals[1]), spin = rnd() * 6.283;
    const out = handOutline(0.7, 0.24, 0.5, 1.2);
    for (let k = 0; k < n; k++) {
      const a = spin + (k + (rnd() - 0.5) * 0.4) * 6.2832 / n, f = handRing(ax, a, T.lean + 0.3 * (rnd() - 0.5));
      const tw = (rnd() - 0.5) * 1.1, ph = rnd() * 6.283, deep = 0.9 + 0.2 * rnd();
      handSheet(B.pig, _hdAdd(o, _hdMul(f.r, P * 0.18)), f.t, f.n, {
        len: P * (0.86 + 0.28 * rnd()), wid: P * T.broad, rows: B.n(6, 2), cols: B.n(4, 1), profile: (x) => out(x * 0.9),
        bend: [0.1, -0.3 - 0.4 * rnd()], cup: 0.2, twist: (x) => tw * x, wave: B.whole() ? { amp: T.crinkle, k: 2.2, ph: ph } : null,
        col: (x, u) => { const c = handMix(C.p0, C.p1, Math.min(1, x * 0.95)), s = deep * (1 - 0.1 * (1 - u * u)); return [c[0] * s, c[1] * s, c[2] * s, 0.7]; },
        back: () => C.pb });
      const g = handRing(ax, a + 3.1416 / n, 1.95);
      handSheet(B.pig, o, g.t, g.n, { len: P * 0.6, wid: P * 0.2, rows: B.n(2, 1), cols: 1, profile: handOutline(0.3, 0.7, 1.4, 1),
                                      col: () => handLit(C.sepal, 0.4) });
    }
    handLathe(B.pig, o, ax, [[0, P * 0.17], [P * 0.18, P * 0.16], [P * 0.36, P * 0.09], [P * 0.43, 0]], B.n(7, 4),
              (k) => handLit(handMix(C.h0, C.h1, k), 0.4));
    if (!B.whole()) return;
    for (let i = 0; i < 12; i++) {
      const d = handRing(ax, i * 2.39996, 0.2 + 0.5 * Math.sqrt(i / 12)).t;
      handLathe(B.pig, _hdAdd(o, _hdAdd(_hdMul(ax, P * 0.27), _hdMul(d, P * 0.1))), d, [[0, 0], [P * 0.06, P * 0.035], [P * 0.12, 0]], 3,
                () => handLit(C.h1, 0.3));
    }
  }

  // A fruit at `o` along `ax`: round shining beads on a dome, the hull spread
  // behind it. `ripe` 0 small and green, 1 red.
  function bead(B, o, ax, ripe, rnd) {
    const C = tones(), R = T.fruit * (0.85 + 0.3 * rnd()) * (0.55 + 0.45 * ripe), r = R * T.drupe;
    const c0 = handMix(C.green, C.f0, ripe), c1 = handMix(C.green, C.f1, ripe);
    for (let k = 0; k < B.n(5, 3); k++) {
      const f = handRing(ax, k * 1.2566, 1.75);
      handSheet(B.pig, o, f.t, f.n, { len: T.fruit * 1.5, wid: T.fruit * 0.55, rows: 1, cols: 1, profile: handOutline(0.3, 0.7, 1.3, 1),
                                      col: () => handLit(C.sepal, 0.4) });
    }
    handLathe(B.pig, o, ax, handEgg(R * 1.6, R * 0.85, B.n(5, 3), 0.8, 0.7), B.n(7, 4), () => handLit(c0, 0.25));
    if (!B.whole()) return;
    for (let i = 0; i < T.drupes; i++) {
      const v = (i + 0.7) / (T.drupes + 0.2), d = handRing(ax, i * 2.39996, 1.571 * (1 - Math.pow(v, 1.3))).t;
      const c = _hdAdd(o, _hdAdd(_hdMul(ax, R * 0.55), _hdMul(d, R * 0.72)));
      handLathe(B.pig, _hdSub(c, _hdMul(d, r * 0.6)), d, handEgg(r * 2, r, 4, 1, 0.6), 6, (q) => handLit(handMix(c0, c1, q), 0.3));
    }
  }

  // A patch of shoots: each a slim stem with a few leaves up it and, on some,
  // a flower or a fruit at its end on a stalk of its own. A fruit is never on
  // the shoot a flower is on. Where a kind trails, runners lie out to the
  // outermost shoots and a little past them.
  function shoots(B, o, S) {
    const rnd = o.rnd, H = o.H, W = o.W, C = tones(), L = T.leaflet;
    const n = Math.max(3, Math.round(B.n(T.shoots[o.v ? 1 : 0], T.shoots[2]) * (S.lie ? 0.5 : 1)));
    const len = Math.min(L.most, W * L.len) * B.n(1, 1.2), feet = [];
    let f = 0;
    for (let i = 0; i < n; i++) {
      const az = i * 2.39996 + 0.5 * rnd(), r = W * T.reach * Math.sqrt((i + 0.5) / n), foot = [Math.cos(az) * r, 0.003, Math.sin(az) * r];
      feet.push([r, az]);
      if (S.lie) {
        // Winter: where a shoot stood, a withered leaf flat on the ground.
        trefoil(B, [foot[0], 0.012, foot[2]], az + rnd() * 6, 0.12, W * T.stalk[0] * 0.6, len * 0.8, true, rnd);
        continue;
      }
      const flowers = (i * 0.618034 + 0.3) % 1 < T.flowering;             // a shoot that flowers is among the tallest
      const lean = rnd() * 6.283, tall = H * (T.tall[0] + (T.tall[1] - T.tall[0]) * (flowers ? 0.6 + 0.4 * rnd() : rnd())) * (0.6 + 0.4 * S.leaves);
      const pts = handPath(foot, handDir(lean, 1.571 - 0.1 - 0.25 * rnd()), [0, 1, 0], tall, B.n(4, 2), 1);
      handTube(B.pig, pts, 0.0007, B.n(4, 3), handLit(C.stem, 0.15));
      // Its leaves from near the ground to its end, the lowest held out level on the longest stalk.
      const per = S.leaves < 1 ? T.per - 1 : T.per;
      for (let j = 0; j < per; j++) {
        const k = j / (per - 1);
        trefoil(B, handAlong(pts, 0.15 + 0.85 * k).at, lean + 1.2 + j * 2.39996 + i, 0.4 + 0.4 * k + 0.25 * rnd(),
                W * (T.stalk[0] + (T.stalk[1] - T.stalk[0]) * rnd()) * (1.15 - 0.35 * k), len * (0.8 + 0.2 * k), false, rnd);
      }
      if (!flowers) continue;
      const tip = handAlong(pts, 1), many = T.cyme[0] + Math.floor(rnd() * T.cyme[1]);
      for (let j = 0; j < many; j++) {
        const what = S.what(f++);
        if (!what) continue;
        const hang = what !== 'flower' && T.nod, g = handRing(tip.dir, j * 2.4 + rnd() * 6, many > 1 ? 0.55 : 0.25);
        const pp = handPath(tip.at, g.t, hang ? _hdUnit(_hdAdd(_hdMul(g.r, 0.5), [0, -1, 0])) : _hdUnit(_hdLerp(g.t, [0, 1, 0], 0.5)),
                            Math.min(0.055, H * (0.2 + 0.12 * rnd())), B.n(3, 2), hang ? 1.6 : 1);
        handTube(B.pig, pp, 0.0005, 3, handLit(C.stalk, 0.15));
        const e = handAlong(pp, 1);
        if (what === 'flower') bloom(B, e.at, e.dir, T.petal * (0.9 + 0.2 * rnd()), rnd);
        else bead(B, e.at, e.dir, what === 'red' ? 1 : 0.1, rnd);
      }
    }
    // The runners: out along the ground from the middle to the outermost
    // shoots and a hand's width past them, a small leaf at each end.
    for (let i = 0; i < (T.trail || 0) && i < n; i++) {
      const to = feet[n - 1 - i], reach = to[0] * (1.05 + 0.2 * rnd()) * (0.7 + 0.3 * S.run), pts = [[0, 0.004, 0]], steps = B.n(7, 3);
      for (let k = 1; k <= steps; k++) {
        const x = k / steps, a = to[1] + 0.3 * Math.sin(x * 3.5 + i) * (1 - x);
        pts.push([Math.cos(a) * reach * x, 0.011 + 0.012 * Math.sin(Math.PI * x * 2.5) * Math.sin(Math.PI * x * 2.5), Math.sin(a) * reach * x]);
      }
      handTube(B.pig, pts, 0.0008, 3, handLit(C.runner, 0.15));
      // A runner's own leaves: low, on short stalks, to either side of it and at its end.
      for (let k = 0; !S.lie && k < B.n(3, 1); k++) {
        const q = handAlong(pts, 1 - 0.28 * k);
        trefoil(B, q.at, to[1] + (k % 2 ? 1.3 : -1.1) + 0.5 * rnd(), 0.75, W * T.stalk[0] * (0.45 + 0.2 * k), len * (0.55 + 0.12 * k), false, rnd);
      }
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
    const rnd = o.rnd, H = o.H, W = o.W, S = STAGES[T.shoots && o.stage === 'seed' ? 'fruit' : o.stage] || STAGES.leaf, C = colours();
    if (T.shoots) return shoots(B, o, S);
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

  // The brambles' year, in the stages every model names: their fruit is
  // 'seed', and before they flower they are the leafy plant, which the scene
  // brings up in spring (`rises`): their shoots are new each year.
  function stageOfShoots(p, month) {
    const s = stage(p, month);
    return s === 'spring' ? 'leaf' : s === 'fruit' ? 'seed' : s;
  }

  for (const key in KINDS) {
    const shooting = !!KINDS[key].shoots;
    HAND_MODELS[key] = {
      key: key, variants: 2, leaf: KINDS[key].green, stage: shooting ? stageOfShoots : stage,
      build: (B, o) => { T = KINDS[key]; build(B, o); },
    };
    if (shooting) HAND_MODELS[key].rises = { leaf: true };
  }
  if (typeof module !== 'undefined') module.exports = { stage: stage, STAGES: STAGES };
})();

// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── Yellow daisies, made by hand: two large (V4.51), two bushy (V4.74), F369 ─
//
// Stiff sunflower (*Helianthus pauciflorus*) and blanketflower (*Gaillardia
// aristata*): one large head to a stem, broad rays round a disc that is most
// of what the flower is. The owner, on the reference page, 21 December 2026,
// of the sunflower: *"Petal shape should be oval not triangle. Foliage is
// more modest in real life than represented with individual leaves coming
// off the stem."* The blanketflower has no note; colour, habit and leaves are
// ticked as wrong.
//
// One model with two sets of numbers (KINDS), built on 15j-byhand.js's pen
// from the photographs the owner picked (iNaturalist photo ids):
//
//   * **stiff sunflower** (416803063, 546742628, 231268119, 443435308): a
//     dozen to sixteen golden rays, each a broad oval drawn to a short point
//     and lined along its length; a dark red-brown disc, its outer florets
//     open and dusted yellow; a tight cup of dark-edged scales under it, a
//     scaled ball in bud and in seed (444717484). One head on a long bare
//     red stem; the leaves (526866852, 233173681) are in opposite pairs, grey
//     green and stiff, and all in the stem's lower half;
//   * **blanketflower** (47584005, 468044913, 250498658): the wild form, its
//     rays yellow to the foot with only a touch of red there (not the
//     garden's red-banded one), each a wedge with three teeth at its end; a
//     large domed disc, red at the rim and yellow-green in the middle while
//     young, all red later; the rays fall and the dome becomes a grey fuzzy
//     ball (567201304, 702912120). A clump of leaning hairy stems over long
//     grey-green leaves at the ground (541614305).
//
// **Two bushy ones** (V4.74), in 38% and 30% of the plans, which the owner has
// not reviewed. Each stem forks into leafy branches with a head at the end of
// each (`boughs`), so a plant carries fifty to eighty:
//
//   * **gumweed** (*Grindelia squarrosa*; 88114065, 427329952, 24795860,
//     298683840): what makes it itself is under the flower and in the bud, a
//     ball of narrow green scales, each curled back at its tip like a hook and
//     shining with gum (`hooks`); over it two dozen or more narrow rays round a
//     flat disc. The leaves are blunt, toothed all round and clasp the stem;
//     the stems pale, or red. In winter (104052476) the brown heads stand on
//     stiff forked stems with their hooks still on;
//   * **hairy golden aster** (*Heterotheca villosa*), to which the owner came
//     back (V4.77): *"FLowers should be lower to the ground in terms of
//     structure"*, and ticked its petals, centre, cluster, place, leaves and
//     habit. From the photographs they picked (292201739, 46564626, 327161455,
//     575326130, 300264681): stems that lie out and turn up at their ends, in a
//     low sprawling mound, crowded with small grey leaves, soft with hair; a
//     head just over the leaves at the end of every short side branch, so that
//     they stand at every height from the ground to the top and never on bare
//     stalks above it (`reach`); eleven to fourteen strap rays, clear of each
//     other and round at the end, round a small orange disc; in seed a tan ball
//     of down (327161455), and once that has blown a pale star (`star`): the
//     empty cup's bracts, spread flat.
//
// **Through the year**, each from the months recorded for it: the leaves;
// buds; the heads opening over weeks, so buds, open heads and spent ones
// stand together; seed; the dry stems holding their heads through the winter.
//
// Estimates, stated (P9): the stems (the catalogue's: five and eight), the
// florets drawn on a disc (40 of several hundred), how far a ray droops, and
// every colour here, read off the photographs by eye and by the owner's
// clicks: the catalogue's orange for the blanketflower is the garden form's.
// For the two of V4.74: gumweed's stems (five) and branches (eight to a stem,
// which make the catalogue's forty, each with a side shoot), the hooks drawn
// on a head (about forty, of a hundred), the golden aster's stems (two dozen)
// and branches (four to each), how many of its seed heads have blown (half),
// and their colours.

(function () {
  // `ray`: its length (m), its width as a share of that, where it is widest,
  // how blunt its end, its teeth; `blunt`, how wide it still is at its very end,
  // where that is round and not drawn to a point. `disc`: radius (m) and how far it domes.
  // `leaves`: nodes (whole, light), from and to up the stem, leaves a node,
  // a leaf's length as a share of the height, its width as a share of that.
  // `low`: how much shorter its outermost stems are, for a plant that is a mound.
  // `deep`: how tall the cup under a head is, in radii of its disc. `down`: how
  // long the down of a head in seed.
  // `boughs`: a stem's branches (whole, light), where on it they leave, how far
  // they lean, their leaves, and their own side `twigs` (whole, light); `reach`,
  // how much of the way to the stem's top each climbs (nearly all of it, unsaid).
  // `star`: the colour of a head whose seed has blown.
  // `hooks`: rows of curled scales on an open head's cup and on a bud, how many
  // to a row, their length in disc radii.
  const KINDS = {
    'helianthus pauciflorus': {
      green: '#6f9066', stems: [5, 4, 3], out: 0.3, lean: 0.06, thick: 0.0034, stemA: '#7c4848', stemB: '#86975e',
      rays: [12, 5], ray: { len: 0.033, wide: 0.36, peak: 0.5, tip: 0.95, teeth: 0 }, ray0: '#efb012', ray1: '#f7d23a', foot: '',
      disc: { rad: 0.0095, dome: 0.55 }, disc0: '#d7a01e', disc1: '#2c100e', cup: '#4c5236', ball: '#5a3c34',
      leaves: { n: [5, 3], from: 0.08, to: 0.52, per: 2, len: 0.085, wide: 0.24, teeth: 0 }, basal: 0, seed: '#3b2b22', fuzzy: false },
    'gaillardia aristata': {
      green: '#8fa582', stems: [8, 7, 5], out: 0.16, lean: 0.3, thick: 0.002, stemA: '#8d9a76', stemB: '#9aa784',
      rays: [12, 5], ray: { len: 0.022, wide: 0.5, peak: 0.84, tip: 0.3, teeth: 3 }, ray0: '#f2b616', ray1: '#f6d430', foot: '#b5381c',
      disc: { rad: 0.012, dome: 0.9 }, disc0: '#b1341c', disc1: '#c8b53c', cup: '#8a9a72', ball: '#8c9a70',
      leaves: { n: [3, 2], from: 0.1, to: 0.5, per: 1, len: 0.11, wide: 0.2, teeth: 2 }, basal: 9, seed: '#b9b5a8', fuzzy: true, back: true },
    'grindelia squarrosa': {
      green: '#7fa066', stems: [5, 5, 3], out: 0.13, lean: 0.27, thick: 0.0026, stemA: '#8b5b4b', stemB: '#b9b184',
      rays: [24, 10], ray: { len: 0.0105, wide: 0.24, peak: 0.6, tip: 0.5, teeth: 0, rows: 3 }, ray0: '#efb000', ray1: '#f8d00c', foot: '',
      disc: { rad: 0.0062, dome: 0.3, florets: 24 }, disc0: '#dca01a', disc1: '#c8a92c', cup: '#93b04e', ball: '#a9c65c',
      deep: 1.25, hooks: { rows: [3, 5], per: 13, len: 1 },
      boughs: { n: [8, 3], from: 0.3, to: 0.93, lean: 0.64, leaves: [10, 2], twigs: [1, 0], shoot: 5 },
      leaves: { n: [26, 6], from: 0.03, to: 0.95, per: 1, len: 0.075, most: 0.046, wide: 0.36, teeth: 8, peak: 0.55, foot: 0.75, tip: 0.8, stalk: 0 },
      basal: 0, seed: '#7a5636', dry: '#6b5644', fuzzy: false },
    'heterotheca villosa': {
      green: '#8a9d7b', stems: [21, 20, 7], out: 0.18, lean: 0.95, low: 0.36, thick: 0.0015, stemA: '#8b775b', stemB: '#a8b194',
      rays: [11, 4], ray: { len: 0.0104, wide: 0.27, peak: 0.66, tip: 0.42, teeth: 0, rows: 3, blunt: 0.62 }, ray0: '#f1b400', ray1: '#f9d40a', foot: '',
      disc: { rad: 0.0036, dome: 0.6, florets: 14, tall: 1.9 }, disc0: '#e6a51c', disc1: '#cd9320', cup: '#9caa82', ball: '#a4b189',
      deep: 1.7, down: 2.3, star: '#e3dac8', dry: '#8f7a5c', boughs: { n: [4, 2], from: 0.26, to: 0.92, lean: 0.6, reach: 0.42, leaves: [9, 2] },
      leaves: { n: [42, 8], from: 0.02, to: 0.985, per: 1, len: 0.075, most: 0.033, wide: 0.4, teeth: 0, peak: 0.55, foot: 0.4, tip: 0.9, stalk: 0.05 },
      basal: 0, seed: '#dac9a8', fuzzy: true },
  };
  let T = KINDS['helianthus pauciflorus'];
  function colours() {
    if (!T.C) {
      T.C = { ray0: handRgb(T.ray0), ray1: handRgb(T.ray1), foot: T.foot ? handRgb(T.foot) : null,
              disc0: handRgb(T.disc0), disc1: handRgb(T.disc1), cup: handRgb(T.cup), ball: handRgb(T.ball),
              stemA: handRgb(T.stemA), stemB: handRgb(T.stemB), seed: handRgb(T.seed), star: T.star ? handRgb(T.star) : null, dry: handRgb(T.dry || '#5c4a3c'),
              spent: handRgb('#b08a3a'), hair: handRgb('#eeeee6') };
    }
    return T.C;
  }

  // Gumweed's cup: a ball of narrow scales in rows, each standing off it and
  // curled back at its tip. In bud they close over the top.
  function hooks(B, o, ax, R, bud, dry, rnd) {
    const C = colours(), Q = T.hooks, deep = R * T.deep, rows = Q.rows[bud ? 1 : 0], ball = R * 1.18;
    handLathe(B.pig, o, ax, bud ? [[0, R * 0.4], [deep * 0.5, ball * 0.95], [deep * 1.05, ball * 0.85], [deep * 1.5, 0]]
      : [[0, R * 0.4], [deep * 0.5, ball], [deep + R * 0.2, R]], B.n(8, 5),
              (k) => handLit(dry ? handMix(C.dry, C.stemB, 0.15) : handMix(C.cup, C.ball, 0.5 * k).map((v) => v * (0.72 + 0.2 * k)), 0.2));
    for (let r = 0; B.whole() && r < rows; r++) {
      // Low scales lie out and back, high ones stand up; each row between the last.
      const x = (r + 0.5) / rows, lean = bud ? 1.75 - 1.6 * x : 1.7 - 0.75 * x, n = bud && r === rows - 1 ? 5 : Q.per;
      for (let j = 0; j < n; j++) {
        const f = handRing(ax, (j + 0.5 * (r % 2) + 0.3 * rnd()) / n * 6.2832, lean + 0.15 * rnd()), up = deep * (bud ? 0.15 + 1.45 * x : 0.12 + 0.8 * x);
        const wide = bud ? ball * Math.sqrt(Math.max(0.05, 1 - Math.pow((x - 0.35) / 0.68, 2))) : ball * (0.86 + 0.1 * x);
        handSheet(B.pig, _hdAdd(o, _hdAdd(_hdMul(ax, up), _hdMul(f.r, wide * 0.9))), f.t, f.n, {
          len: R * Q.len * (0.8 + 0.4 * rnd()), wid: R * 0.33, rows: 2, cols: 1, profile: (y) => 1 - 0.6 * y,
          bend: (y) => 0.3 - 1.9 * y * y, col: (y) => handLit(dry ? handMix(C.dry, C.seed, 0.4) : handMix(C.cup, C.ball, 0.3 + 0.9 * y), 0.4) });
      }
    }
  }

  // A head at `o` facing `ax`. `state`: 'bud', 'open', 'spent' (the rays
  // shrivelled and hanging) or 'seed'. `old` 0 to 1: how much of the disc has
  // opened and darkened.
  function head(B, o, ax, state, old, dry, rnd) {
    const C = colours(), R = T.disc.rad * B.n(1, 1.15), whole = B.whole();
    if (T.star && state === 'seed' && rnd() < 0.5) {
      // Its seed blown: the cup's bracts spread flat, pale and shining, round what bore them.
      const at = _hdAdd(o, _hdMul(ax, R * 0.4)), n = B.n(15, 7);
      handLathe(B.pig, o, ax, [[0, R * 0.4], [R * 0.45, R * 0.75], [R * 0.75, 0]], B.n(6, 4), () => handLit(dry ? handMix(C.dry, C.star, 0.6) : C.star, 0.3));
      for (let j = 0; j < n; j++) {
        const f = handRing(ax, (j + 0.4 * rnd()) / n * 6.2832, 1.45 + 0.35 * rnd());
        handSheet(B.pig, _hdAdd(at, _hdMul(f.r, R * 0.4)), f.t, f.n, { len: R * (1.7 + 0.7 * rnd()), wid: R * B.n(0.42, 0.7), rows: 1, cols: 1, profile: (x) => 1 - 0.85 * x,
                                                                         col: (x) => handLit(handMix(C.star, C.dry, dry ? 0.35 : 0.25 * (1 - x)), 0.7) });
      }
      return;
    }
    if (T.hooks) hooks(B, o, ax, R, state === 'bud', dry, rnd);
    if (state === 'bud' && T.hooks) return;
    if (state === 'bud') {
      // A ball of scales, the rays' colour showing at its tip.
      handLathe(B.pig, o, ax, handEgg(R * 1.9, R * 0.95, B.n(5, 3), 0.8, 0.7), B.n(8, 5),
                (k, an) => handLit(dry ? C.dry : handMix(C.ball, C.ray0, Math.max(0, k - 0.75) * 3)
                  .map((v) => v * (0.85 + 0.15 * Math.sin(an * 5 + k * 14))), 0.2));
      return;
    }
    // The cup: a row of bracts under the head, turned back on the blanketflower;
    // a tall narrow one of the golden aster's, its bracts pressed to it.
    const nb = T.hooks ? 0 : B.n(12, 6), deep = T.deep || 0;
    if (deep && !T.hooks) {
      handLathe(B.pig, o, ax, [[0, R * 0.35], [R * deep * 0.5, R * 0.92], [R * (deep + 0.2), R]], B.n(8, 5),
                (k) => handLit(dry ? C.dry : handMix(C.cup, C.stemB, 0.3 * k), 0.2));
    }
    for (let j = 0; j < nb; j++) {
      const f = handRing(ax, j / nb * 6.2832, T.back ? 2.0 : deep ? 0.22 : 1.25), at = deep ? _hdAdd(o, _hdAdd(_hdMul(ax, R * deep * (j % 2 ? 0.2 : 0.42)), _hdMul(f.r, R * 0.86))) : o;
      handSheet(B.pig, at, f.t, f.n, { len: R * (T.back ? 1.3 : deep ? 1.25 : 1.15), wid: R * (T.back || deep ? 0.3 : 0.6), rows: B.n(2, 1), cols: 1,
                                       profile: handOutline(0.4, 0.7, T.back || deep ? 1.3 : 0.7, 1), bend: [0, T.back ? -0.5 : deep ? -0.25 : 0.5],
                                       col: (x) => handLit(dry ? C.dry : handMix(C.cup, C.disc1, T.back || deep ? 0 : 0.35 * x), 0.3) });
    }
    const seed = state === 'seed', spent = state === 'spent', top = _hdAdd(o, _hdMul(ax, R * (0.15 + deep)));
    // The disc: a dome of florets, opening from the rim.
    const dome = R * T.disc.dome * (seed || spent ? 1.25 : 1), rr = R * (seed && T.down ? 0.85 : seed && T.fuzzy ? 1.15 : 1);
    handLathe(B.pig, top, ax, [[0, rr], [dome * 0.45, rr * 0.9], [dome * 0.85, rr * 0.5], [dome, 0]], B.n(10, 6), (k) => {
      if (dry) return handLit(T.down ? handMix(C.dry, C.seed, 0.5) : C.dry, 0.15);
      if (seed) return handLit(C.seed, 0.2);
      // Rim to middle: open florets, then those still shut.
      return handLit(handMix(C.disc0, C.disc1, Math.min(1, Math.max(0, (k - old * 0.8) * 3))), 0.2);
    });
    if (whole) {
      const nf = seed && T.down ? 32 : T.disc.florets || 40, tall = T.disc.tall || 1;
      for (let i = 0; i < nf; i++) {
        const k = Math.sqrt((i + 0.5) / nf), d = handRing(ax, i * 2.39996, (seed && T.down ? 2 : 1.45) * k).t;
        const at = _hdAdd(top, _hdAdd(_hdMul(handRing(ax, i * 2.39996, 1.571).t, rr * 0.92 * k), _hdMul(ax, dome * (1 - k * k) * 0.95)));
        if (seed && T.fuzzy) {
          const fl = T.down || 1;
          handSheet(B.fuzz, at, d, _hdPerp(d), { len: R * 0.55 * fl, wid: R * 0.5 * fl, rows: 1, cols: 1, profile: () => 1, uv: HAND_TUFT,
                                                 col: () => handLit(dry ? (T.down ? handMix(C.dry, C.seed, 0.75) : C.dry) : C.seed, 0.9) });
        } else {
          const open = !seed && (1 - k) < old, hue = handLit(dry ? C.dry : seed ? C.seed : open ? C.disc0 : C.disc1, 0.25);
          if (T.boughs) handStar(B.pig, _hdAdd(at, _hdMul(d, R * (open ? 0.24 : 0.17) * tall)), d, i, 3, [R * 0.09 * tall, -R * 0.24 * tall], null, hue, hue);
          else handLathe(B.pig, at, d, [[0, R * 0.07 * tall], [R * 0.12 * tall, R * 0.075 * tall], [R * (open ? 0.24 : 0.17) * tall, 0]], 3, () => hue);
        }
      }
    }
    if (seed) return;
    // The rays.
    const n = B.n(T.rays[0] + Math.floor(rnd() * T.rays[1]), 9), Y = T.ray;
    for (let k = 0; k < n; k++) {
      const f = handRing(ax, (k + (rnd() - 0.5) * 0.4) / n * 6.2832, spent ? 2.2 : 1.42 + 0.14 * rnd());
      const len = Y.len * (0.9 + 0.2 * rnd()) * (spent ? 0.7 : 1), tw = (rnd() - 0.5) * 0.5;
      const e = handSheet(B.pig, _hdAdd(top, _hdMul(f.r, rr * 0.85)), f.t, f.n, {
        len: len, wid: len * Y.wide * B.n(1, 1.3) * (spent ? 0.6 : 1), rows: B.n(Y.rows || 5, 2), cols: B.n(Y.rows ? 1 : 2, 1),
        // A wedge that ends square, for its teeth; else an oval drawn to its point.
        profile: Y.teeth && !spent ? (x) => 0.3 + 0.7 * Math.pow(x, 0.8) : Y.blunt && !spent ? (x) => Math.max(x > Y.peak ? Y.blunt : 0, handOutline(Y.peak, 0.32, Y.tip, 1)(x)) : handOutline(Y.peak, 0.32, Y.tip, 1),
        bend: spent ? [0, -1.2] : [0.12, -0.3 - 0.25 * rnd()],
        cup: spent ? 1.2 : -0.25, twist: (x) => tw * x,
        col: (x, u) => {
          let c = spent ? handMix(C.ray0, C.spent, 0.7) : handMix(C.ray0, C.ray1, x);
          if (C.foot && !spent) c = handMix(C.foot, c, Math.min(1, x / 0.16));
          const v = 1 - 0.07 * (0.5 + 0.5 * Math.cos(u * 11)) * (1 - 0.4 * x);       // lined along its length
          return [c[0] * v, c[1] * v, c[2] * v, 0.7];
        },
        back: (x) => (spent ? C.spent : handMix(C.ray0, C.ray1, 0.4 + 0.5 * x)) });
      if (whole && Y.teeth && !spent) {
        // Three teeth at its end.
        for (let j = -1; j <= 1; j++) {
          handSheet(B.pig, _hdAdd(e.at, _hdMul(_hdCross(e.up, e.dir), j * len * Y.wide * 0.33)), _hdTurn(e.dir, e.up, j * 0.12), e.up, {
            len: len * 0.14, wid: len * Y.wide * 0.34, rows: 1, cols: 1, profile: (x) => 1 - 0.9 * x,
            col: () => handLit(C.ray1, 0.7) });
        }
      }
    }
  }

  // The share of heads in each state, by stage: [bud, open, spent, seed].
  const STAGES = {
    leaf: null,
    budded: [1, 0, 0, 0],
    flower: [0.4, 0.6, 0, 0],
    full: [0.15, 0.65, 0.2, 0],
    late: [0, 0.4, 0.25, 0.35],
    seed: [0, 0, 0.1, 0.9],
    dry: [0, 0, 0, 1],
  };
  const STATES = ['bud', 'open', 'spent', 'seed'];

  function build(B, o) {
    const rnd = o.rnd, H = o.H, W = o.W, st = o.stage in STAGES ? o.stage : 'leaf', C = colours();
    const mix = STAGES[st], dry = st === 'dry', L = T.leaves;
    let h = 0;
    const put = (at, dir) => {
      if (!mix) return;
      const u = (h++ * 0.618034 + 0.3) % 1;
      let acc = 0, state = 'seed';
      for (let s = 0; s < 4; s++) { acc += mix[s]; if (u < acc) { state = STATES[s]; break; } }
      head(B, at, dir, state, 0.25 + 0.75 * rnd(), dry, rnd);
    };
    const leaf = (len, k) => ({ len: len, wid: len * L.wide * B.n(1, 1.3), stalk: len * (L.stalk == null ? 0.08 : L.stalk), peak: L.peak || 0.36,
                                foot: L.foot || 0.3, tip: L.tip || 1.3, teeth: L.most && len < 0.027 ? 0 : L.teeth, rise: 0.2, droop: 0.2 + 0.3 * rnd(), fold: 0.35,
                                shade: (0.8 + 0.25 * rnd()) * (0.8 + 0.2 * k), rows: L.most ? 4 : 6, cols: 2 });
    // The leaves at the ground, where a kind keeps a clump of them.
    for (let i = 0; i < (dry ? 0 : B.n(T.basal, Math.ceil(T.basal * 0.6))); i++) {
      const az = i * 2.39996 + 0.5, el = 0.5 + 0.5 * rnd(), len = Math.min(0.13, H * 0.2) * (0.7 + 0.5 * rnd());
      handLeaf(B, [Math.cos(az) * 0.012, 0.004, Math.sin(az) * 0.012], handDir(az, el), handDir(az, el + 1.571),
               Object.assign(leaf(len, 1), { stalk: len * 0.3, droop: 0.6 + 0.3 * rnd(), teeth: i % 2 ? L.teeth : 0 }));
    }
    const stems = B.n(o.v ? T.stems[1] : T.stems[0], T.stems[2]);
    for (let i = 0; i < stems; i++) {
      const az = i * 2.39996 + rnd() * 0.5, out = Math.sqrt((i + 0.5) / stems);
      const c0 = [Math.cos(az) * W * T.out * out, 0, Math.sin(az) * W * T.out * out];
      const d0 = handDir(az, 1.571 - 0.04 - T.lean * out);
      const len = H * (T.low ? (0.8 + 0.15 * rnd()) * (1.02 - T.low * out * out) : T.fuzzy ? 0.72 + 0.26 * rnd() : 0.82 + 0.17 * rnd());
      const pts = handPath(c0, d0, _hdUnit(_hdLerp(d0, [0, 1, 0], 0.75)), len, B.n(8, 4), 1);
      handTube(B.pig, pts, (k) => T.thick * (1 - 0.5 * k), B.n(5, 3), (k) => {
        const c = dry ? C.dry : handMix(C.stemA, C.stemB, Math.min(1, k * 1.3)), v = 0.66 + 0.34 * Math.min(1, k * 4);
        return [c[0] * v, c[1] * v, c[2] * v, 0.1];
      });
      if (B.whole() && !dry && T.fuzzy) {
        handFringe(B.fuzz, pts, _hdPerp(handAlong(pts, 0.5).dir), T.thick * 2.4, handLit(C.hair, 0.9), handRun(HAND_COAT, 0.5, rnd()), 0.2);
      }
      if (!dry) {
        handLeaves(B, pts, { n: B.n(L.n[0], L.n[1]), from: L.from, to: L.to, per: L.per, lean: 0.75,
                             leaf: (k) => leaf(Math.min(L.most || 0.15, H * L.len) * (1 - 0.4 * k) * (0.9 + 0.2 * rnd()), k) }, rnd);
      }
      const top = handAlong(pts, 1);
      put(top.at, _hdUnit(_hdLerp(top.dir, handDir(az, 0.6), 0.25)));
      // The bushy ones: leafy branches from the stem's upper part, each rising
      // near to its level with a head at its end. In leaf they are short shoots.
      for (let b = 0; T.boughs && b < B.n(T.boughs.n[0], T.boughs.n[1]); b++) {
        const Q = T.boughs, k = Q.from + (Q.to - Q.from) * (b + rnd() * 0.5) / B.n(Q.n[0], Q.n[1]), q = handAlong(pts, k);
        const f = handRing(q.dir, b * 2.39996 + i * 1.3, Q.lean + 0.25 * rnd()), bl = len * ((1 - k) * (Q.reach || 1) * (0.75 + 0.3 * rnd()) + 0.05) * (mix || dry ? 1 : 0.6);
        const sp = handPath(q.at, f.t, _hdUnit(_hdLerp(f.t, [0, 1, 0], 0.55)), bl, B.n(4, 2), 1);
        handTube(B.pig, sp, (x) => T.thick * (0.5 - 0.15 * x), B.n(4, 3), handLit(dry ? C.dry : handMix(C.stemA, C.stemB, 0.6), 0.1));
        if (!dry) {
          handLeaves(B, sp, { n: B.n(Q.leaves[0], Q.leaves[1]), from: 0.1, to: 0.94, lean: 0.75,
                              leaf: (x) => leaf(Math.min(L.most, H * L.len) * (0.62 - 0.25 * x) * (0.85 + 0.3 * rnd()), 1) }, rnd);
        }
        const e = handAlong(sp, 1);
        put(e.at, _hdUnit(_hdLerp(e.dir, [0, 1, 0], 0.2)));
        // Its own twigs, a few leaves and a head to each.
        for (let t = 0; (mix || dry) && Q.twigs && t < B.n(Q.twigs[0], Q.twigs[1]); t++) {
          const q2 = handAlong(sp, 0.42 + 0.3 * t + 0.12 * rnd()), f2 = handRing(q2.dir, t * 2.6 + b, 0.6 + 0.2 * rnd());
          const tp = handPath(q2.at, f2.t, _hdUnit(_hdLerp(f2.t, [0, 1, 0], 0.5)), Math.max(0.03, bl * (0.38 - 0.14 * t) * (0.8 + 0.4 * rnd())), 3, 1);
          handTube(B.pig, tp, T.thick * 0.33, 3, handLit(dry ? C.dry : handMix(C.stemA, C.stemB, 0.7), 0.1));
          if (!dry) handLeaves(B, tp, { n: Q.shoot, from: 0.1, to: 0.92, lean: 0.75, leaf: () => leaf(Math.min(L.most, H * L.len) * 0.4 * (0.8 + 0.4 * rnd()), 1) }, rnd);
          const e2 = handAlong(tp, 1);
          put(e2.at, _hdUnit(_hdLerp(e2.dir, [0, 1, 0], 0.2)));
        }
      }
      // The sunflower: one stem in three carries a second head, from its top pair of leaves.
      if (!T.fuzzy && !T.boughs && mix && i % 3 === 1) {
        const q = handAlong(pts, L.to), f = handRing(q.dir, i, 0.4);
        const sp = handPath(q.at, f.t, _hdUnit(_hdLerp(f.t, [0, 1, 0], 0.7)), len * (1 - L.to) * 0.7, B.n(4, 2), 1);
        handTube(B.pig, sp, T.thick * 0.5, B.n(4, 3), handLit(dry ? C.dry : C.stemA, 0.1));
        const e = handAlong(sp, 1);
        put(e.at, e.dir);
      }
    }
  }

  function stage(p, month) {
    if (typeof diedBack === 'function' && diedBack(p, month)) return 'dry';
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    const ph = handPhase(month, p.bloom_start || 7, p.bloom_end || 9);
    if (ph < -1.5) return 'leaf';
    if (ph < 0) return 'budded';
    if (ph < 0.3) return 'flower';
    if (ph < 0.8) return 'full';
    if (ph <= 1) return 'late';
    return 'seed';
  }

  for (const key in KINDS) {
    HAND_MODELS[key] = {
      key: key, variants: 2, leaf: KINDS[key].green, stage: stage,
      build: (B, o) => { T = KINDS[key]; build(B, o); },
      rises: { leaf: true, budded: true },
    };
  }
  if (typeof module !== 'undefined') module.exports = { stage: stage, STAGES: STAGES };
})();

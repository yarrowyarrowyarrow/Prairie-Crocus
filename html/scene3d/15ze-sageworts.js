// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The sageworts, made by hand (V4.55, F369) ───────────────────────────────
//
// Three *Artemisia* from one model with three sets of numbers (KINDS). What
// they share: grey or silver foliage, and narrow leafy spires of many small
// nodding heads, each a cup of bracts with a tuft of florets at its mouth and
// no rays at all.
//
// **Prairie sagewort** (*A. frigida*), in 15% of Plan My Yard's test plans.
// The owner, on the reference page, 21 December 2026: *"Leaves are much
// smaller. The flowers are subtle though larger than the current graphic
// (best shown by the Division 3 photo). The centre of the flower, the yellow
// poking through the silvery green, is the most distinct aspect of the flower
// visually."* (Ticked as most wrong: leaves, habit, size, centre.) From the
// photographs the owner picked (iNaturalist photo ids):
//
//   * **the head** (49104813, the Division 3 photograph): a ball of
//     silver-woolly bracts half a centimetre across, hanging or facing out on
//     a stalk shorter than itself, its mouth filled with yellow florets that
//     stand out of it. The yellow is what a head shows, so a head's mouth is
//     turned away from its stem, to whoever looks. Fifty and more to every
//     ten centimetres of spire, crowded against the stem in twos and threes
//     on twigs under a centimetre long, a small cut leaf among them;
//   * **the leaf** (352101376, 237450299): a centimetre long, cut into
//     threads half a millimetre wide, silver with wool, crowded up short
//     shoots like a bottle brush. Here each is one small sheet with a cut
//     outline, a lobe to each side and a narrower end: threads that fine, in
//     the number a mat holds, are more than a plant's triangles, and from
//     where a mat is looked at they cannot be told apart;
//   * **the plant** (237450299, 235255189, 20982883): a low mat of leafy
//     tufts, upright in its middle and lying outward at its edge, and from it
//     fourteen to sixteen slender stems that lean out and rise, leafy below
//     and set with heads for their upper three fifths;
//   * **in winter** (173329889): the stems tan and standing with what is
//     left of their dry heads, the tufts still grey at the ground.
//
// **Prairie sage** (*A. ludoviciana*) and **plains wormwood** (*A.
// campestris*) the owner has not reviewed, so each is read from the first
// photographs the reference page offers for it:
//
//   * **prairie sage** (48229986, 148655565, 43279130; in seed 50486278,
//     429456040; the clump 143385205): a leafy clump, as a colony's patch
//     is: upright white-woolly stems standing a little apart, and among them
//     shorter leafy shoots that do not flower; lance leaves six centimetres
//     long and over a centimetre wide, without teeth, grey-green and felted,
//     spreading and hanging at their tips, crowded up the stem; the top two
//     fifths a narrow spire of short rising twigs, each with a leaf under it
//     and crowded with small woolly bells, their florets tan-yellow, the
//     whole going rust-brown in seed;
//   * **plains wormwood** (531280024, 62121020, 311311309; the leaves
//     354610291, 484936271; in seed 581312532, 254999202): a rosette of
//     leaves cut twice into threads; wiry red-purple stems that lean out and
//     rise, their leaves cut into a few long threads, into more of them low
//     down; the upper half an open panicle of long rising branches, each
//     lined along its length with small smooth yellow-green eggs, four or
//     five to the centimetre, yellow at the mouth in flower and dark brown
//     in seed.
//
// **Through the year**, each from the months recorded for it: the mat alone,
// at its thickest (prairie sagewort), or the leafy stems coming up; the heads
// shut, as beads; in flower, the florets showing; then some gone brown; in
// seed; and the dry stems holding three in four of their heads through the
// winter.
//
// Estimates, stated (P9): each kind's stems (KINDS: the catalogue records 14,
// 6 and 6; the photographs show more of the sage's), the heads on a stem
// (about 85, 135 and 270, counted along a few centimetres of a photograph
// and carried up the spire), the mat's tufts (80 under the stems, 256 while
// it stands alone), and every colour here, read off the photographs by eye
// and, for prairie sagewort, by the owner's clicks (the head in seed as
// clicked; the cup and the florets a little lighter than their clicks, the
// leaf a little greyer than its click, which drew bluer than the
// photographs). A felted leaf draws paler than its colour here: prairie
// sage's is set darker than the photographs so that it does not draw white.

(function () {
  // What differs between the three, each read off its own photographs:
  //   `green`  the foliage's colour;
  //   `stems`  how many flower (whole, its other variant, light), `short` how
  //            many leafy shoots stand among them that do not (whole, light),
  //            and `thick`, a stem's radius at its foot (m);
  //   `out`, `dome`, `tall`  where the tips stand: how far from the middle
  //            the outermost is (a share of the width), how much lower the
  //            outer ones are, and how high (shares of the height);
  //   `crown`, `bow`  where a stem starts (a share of its tip's distance from
  //            the middle: all from one crown, or apart as a colony's) and how
  //            it bows on the way (across, up);
  //   `mat`, `lone`, `basal`  leafy tufts in a mat at the ground (whole,
  //            light), how many times as many while the mat stands alone, and
  //            cut leaves in a rosette there (whole, light);
  //   `leaf`, `leaves`, `blade`, `fine`  the stem's leaves: cut into a fan of
  //            threads, a lance blade, or a few long threads; how many under
  //            the spire (whole, light); one's length and a thread's width (m);
  //   `spire`  where on the stem it begins, its twigs, the longest's length
  //            (m), how much shorter the top ones are, how far they lean off
  //            the stem and turn level, the heads to a metre of twig (`dense`)
  //            and the share of a twig without any (`bare`), how far under
  //            level a head faces and how much that varies (radians), how much
  //            a head follows its twig (`along`), and a thread leaf at every
  //            how many heads (`bract`);
  //   `head`   its width (m), its length (in widths), its mouth's share of
  //            that width, the steps round it, and how it is made: a `cup` of
  //            bracts with the florets standing out of it in their own colour,
  //            a `bell` or an `egg` of one skin that shades into them;
  //   the colours of the cup, the florets fresh and spent, a bud, the head in
  //   seed and dry, and the stem.
  const KINDS = {
    'artemisia frigida': {
      green: '#9ab0ae', silver: '#a2b3b0', stems: [16, 14, 6], short: [0, 0], thick: 0.0011, out: 0.36, dome: 0.3, tall: [0.84, 1.0],
      crown: 0.3, bow: [0.75, 0.25], mat: [220, 12], lone: 1.7, basal: [0, 0], leaf: 'cut', leaves: [22, 3], blade: 0.011, fine: 0.0009,
      spire: { from: 0.4, twigs: 34, len: 0.007, taper: 0.2, lean: 0.9, arch: 0.3, dense: 380, bare: 0.15, off: 0.1, nod: 0, toss: 0.9,
               along: 0, bract: 0, leafy: 1, solid: 0.8, small: 0.12 },
      head: { size: 0.0052, long: 0.8, mouth: 0.86, sides: 5, make: 'cup', soft: 0.6 },
      wool: '#a6b2ac', mid: '#b3a24e', spent: '#a08a50', bud: '#b4bdb0', seed: '#91867c', dry: '#8a7b68', stem: '#b0b9ad' },
    'artemisia ludoviciana': {
      green: '#82988a', stems: [11, 10, 5], short: [8, 2], thick: 0.0019, out: 0.42, dome: 0.12, tall: [0.8, 1.0], crown: 0.45,
      bow: [0.4, 0.5], mat: [0, 0], lone: 1, basal: [0, 0], leaf: 'lance', leaves: [36, 6], blade: 0.065, fine: 0.001,
      spire: { from: 0.58, twigs: 20, len: 0.02, taper: 0.5, lean: 0.45, arch: 0.3, dense: 440, bare: 0.2, off: 0.35, nod: 0.5, toss: 0.8,
               along: 0, bract: 0, leafy: 1, solid: 0.6, small: 0.15 },
      head: { size: 0.0041, long: 0.95, mouth: 0.7, sides: 4, make: 'bell', soft: 0.5 },
      wool: '#a9b1a2', mid: '#a8975c', spent: '#9c8052', bud: '#b6beb0', seed: '#a47c5a', dry: '#7d6650', stem: '#b3bbae' },
    'artemisia campestris': {
      green: '#628c70', stems: [11, 10, 5], short: [0, 0], thick: 0.0016, out: 0.42, dome: 0.3, tall: [0.82, 1.0], crown: 0.12,
      bow: [0.5, 0.4], mat: [0, 0], lone: 1.6, basal: [40, 6], leaf: 'thread', leaves: [40, 5], blade: 0.045, fine: 0.002,
      spire: { from: 0.42, twigs: 11, len: 0.08, taper: 0.65, lean: 0.5, arch: 0.2, dense: 370, bare: 0.12, off: 0.4, nod: 0.2, toss: 0.8,
               along: 0.55, bract: 3, leafy: 1, solid: 0.35, small: 0.1 },
      head: { size: 0.0033, long: 1.2, mouth: 0.5, sides: 4, make: 'egg', soft: 0.3 },
      wool: '#aab662', mid: '#dcc23c', spent: '#b08a4a', bud: '#9fae62', seed: '#8a6650', dry: '#4e3c30', stem: '#7e3a44' },
  };
  let T = KINDS['artemisia frigida'];       // the kind being built
  function colours() {
    if (!T.C) {
      T.C = { wool: handRgb(T.wool), mid: handRgb(T.mid), spent: handRgb(T.spent), bud: handRgb(T.bud), seed: handRgb(T.seed),
              dry: handRgb(T.dry), stem: handRgb(T.stem), deep: handRgb('#8f9c88'), core: handRgb('#6a5a48'),
              grey: handRgb('#a4aca2'), silver: handRgb(T.silver || T.green), thatch: handRgb('#5a6259') };
    }
    return T.C;
  }

  // A line from `a` to `b` that bows toward `c`, in `n` steps.
  function arc(a, c, b, n) {
    const pts = [];
    for (let i = 0; i <= n; i++) { const x = i / n; pts.push(_hdLerp(_hdLerp(a, c, x), _hdLerp(c, b, x), x)); }
    return pts;
  }
  // A direction that heads under the ground, turned back to level.
  function level(d) { return d[1] < 0.08 ? _hdUnit([d[0], 0.08, d[2]]) : d; }
  // A leaf's shade, as the colour a vertex of the pen's `leaf` carries.
  function green(sh) { return () => [sh * 0.97, sh, sh * 0.95]; }
  // Foliage in a silver of its own, which no month tints: the colour a vertex
  // of the pen's `pig` carries, by a shade (grey once the plant has dried).
  function silver(sh, dry) {
    const c = dry ? colours().grey : colours().silver;
    return () => [c[0] * sh, c[1] * sh, c[2] * sh, 0.3];
  }

  // A leaf cut into threads: a stalk, and `n` narrow lobes fanning from its
  // end and its sides, every other one lifted a little.
  function cut(part, at, dir, up, len, n, spread, wid, col) {
    const side = _hdUnit(_hdCross(up, dir));
    const e = handSheet(part, at, dir, up, { len: len * 0.45, wid: wid, rows: 1, cols: 1, profile: () => 1, uv: 'par', col: col });
    for (let j = 0; j < n; j++) {
      const a = n > 1 ? spread * (2 * j / (n - 1) - 1) : 0, off = Math.abs(a) / (spread || 1);
      const d = _hdUnit(_hdAdd(_hdAdd(_hdMul(dir, Math.cos(a)), _hdMul(side, Math.sin(a))), _hdMul(up, 0.3 * (j % 2))));
      handSheet(part, _hdLerp(e.at, at, 0.5 * off), d, up, { len: len * (0.55 - 0.15 * off), wid: wid, rows: 1, cols: 1,
                                                           profile: (x) => 1 - 0.45 * x, uv: 'par', col: col });
    }
  }

  // A sagewort's leaf from further off than its threads can be told apart:
  // the outline of its fan, narrow at the foot and widest across its cut end.
  // One flat sheet of two triangles, so that a mat can hold thousands.
  function feather(part, at, dir, up, len, col) {
    handSheet(part, at, dir, up, { len: len, wid: len * 0.7, rows: 1, cols: 1, profile: (x) => 0.2 + 0.8 * x, uv: 'par', col: col });
  }

  // A wormwood's leaf at the ground: a long stalk, then pairs of side pieces
  // along it, each cut into threads, and one more at its end.
  function fern(B, at, dir, up, len, sh) {
    const col = green(sh), n = B.n(4, 2), wide = T.fine * 1.25, rib = (l, bend) => ({ len: l, wid: wide, rows: 1, cols: 1, profile: () => 1,
                                                                                    bend: bend, uv: 'par', col: col });
    let e = handSheet(B.leaf, at, dir, up, rib(len * 0.45, [0.15, 0]));
    for (let j = 0; j < n; j++) {
      const side = _hdUnit(_hdCross(e.up, e.dir));
      for (let s = -1; s <= 1; s += 2) {
        cut(B.leaf, e.at, _hdUnit(_hdAdd(_hdMul(side, s), _hdMul(e.dir, 0.9))), e.up, len * 0.3 * (1 - 0.4 * j / n), B.n(3, 2), 0.55,
            wide, col);
      }
      e = handSheet(B.leaf, e.at, e.dir, e.up, rib(len * 0.55 / n, [0, -0.12]));
    }
    cut(B.leaf, e.at, e.dir, e.up, len * 0.22, B.n(3, 2), 0.5, wide, col);
  }

  // What is at the ground: prairie sagewort's mat of leafy tufts, grey of its
  // own through the winter and thickest while it stands alone (`lone`); a
  // wormwood's rosette.
  function ground(B, H, W, dry, lone, rnd) {
    const C = colours(), tufts = B.n(Math.round(T.mat[0] * (lone ? T.lone : 1)), T.mat[1]), R = W * 0.34;
    // Under the tufts the mat's thatch, its older leaves and lying stems, as
    // flat grey flakes at the ground: what is seen between the silver.
    const flakes = tufts ? B.n(120, 16) : 0;
    for (let i = 0; i < flakes; i++) {
      const az = i * 2.39996 + rnd(), rr = R * 0.92 * Math.sqrt((i + 0.5) / flakes), sh = 0.8 + 0.35 * rnd();
      const t = handDir(az + (rnd() - 0.5) * 2.4, 0.04 + 0.2 * rnd()), l = R * B.n(0.3, 0.62) * (0.7 + 0.6 * rnd());
      handSheet(B.pig, [Math.cos(az) * rr - t[0] * l * 0.5, 0.004 + 0.006 * rnd(), Math.sin(az) * rr - t[2] * l * 0.5], t, [0, 1, 0], {
        len: l, wid: l * 0.8, rows: 1, cols: 1, profile: (x) => 0.55 + 0.45 * x,
        col: () => [C.thatch[0] * sh, C.thatch[1] * sh, C.thatch[2] * sh, 0.1] });
    }
    for (let i = 0; i < tufts; i++) {
      // A tuft: a short shoot, upright in the middle of the mat and lying
      // outward at its edge, its small leaves all round it, the lower ones
      // in the shade of the rest.
      const az = i * 2.39996 + rnd(), share = Math.sqrt((i + 0.5) / tufts), rr = R * share;
      const d = handDir(az + (rnd() - 0.5) * 1.6, 1.3 - 0.75 * share + 0.3 * (rnd() - 0.5));
      const tall = Math.min(0.06, H * 0.2) * (0.5 + 0.6 * rnd());
      const c = [Math.cos(az) * rr, 0.004, Math.sin(az) * rr], per = B.n(dry ? 8 : lone ? 14 : 12, 3);
      for (let j = 0; j < per; j++) {
        const k = (j + 0.5) / per, f = handRing(d, j * 2.39996 + i, 1.2 - 0.7 * k), sh = (0.74 + 0.3 * k) * (0.9 + 0.22 * rnd());
        feather(B.pig, _hdAdd(c, _hdMul(d, tall * k)), level(f.t), f.n, T.blade * (0.8 + 0.5 * rnd()), silver(sh, dry));
      }
    }
    for (let i = 0; i < (dry ? 0 : B.n(Math.round(T.basal[0] * (lone ? T.lone : 1)), T.basal[1])); i++) {
      const az = i * 2.39996 + 0.5, el = 0.3 + 0.85 * rnd();
      fern(B, [Math.cos(az) * 0.012, 0.004, Math.sin(az) * 0.012], handDir(az, el), handDir(az, el + 1.571),
           Math.min(0.1, H * 0.17) * (0.7 + 0.45 * rnd()), 0.82 + 0.26 * rnd());
    }
  }

  // The leaves up one stem, as far as `to` (where its spire begins); `few`
  // on a shoot that does not flower.
  function leaves(B, pts, H, to, rnd, few) {
    const n = Math.round(B.n(T.leaves[0], T.leaves[1]) * (few ? 0.7 : to > 0.9 ? 1.5 : 1)), sh = () => 0.84 + 0.24 * rnd();
    if (T.leaf === 'lance') {
      // Prairie sage: felted lance blades, some turned to show their other face.
      handLeaves(B, pts, { n: n, from: 0.08, to: to, lean: (k) => 1.2 - 0.4 * k, leaf: (k) => {
        const l = Math.min(T.blade, H * 0.11) * (1 - 0.4 * k) * (0.85 + 0.3 * rnd());
        return { len: l, wid: l * 0.22 * B.n(1, 1.5), stalk: 0, peak: 0.42, foot: 0.3, tip: 1.5, rise: 0.2, droop: 0.35 + 0.35 * rnd(),
                 fold: 0.2, twist: (rnd() - 0.5) * 0.6, shade: sh(), rows: 5, cols: 2 };
      } }, rnd);
      return;
    }
    // Cut leaves: a sagewort's small fans, three to a node; a wormwood's few long threads.
    const fan = T.leaf === 'cut';
    const run = (count, from, upTo) => handLeaves(B, pts, { n: count, from: from, to: upTo, per: fan ? 3 : 1, lean: (k) => 1.0 - 0.3 * k,
                                                          draw: (b, at, d, up, k) => {
      const l = T.blade * (1 - 0.35 * k) * (0.8 + 0.4 * rnd());
      if (fan) feather(b.pig, at, d, up, l, silver(sh()));
      else cut(b.leaf, at, d, up, l * (k < 0.2 ? 1.3 : 1), b.n(k < 0.2 ? 6 : 4, 2), k < 0.2 ? 0.6 : 0.4, T.fine, green(sh()));
    } }, rnd);
    run(n, 0.05, to);
    // A wormwood is leafy among its branches too, more thinly.
    if (!fan && to < 0.9) run(Math.round(n * 0.4), to + 0.04, 0.94);
  }

  // One head `s` across at `o`, its mouth to `ax`. `state`: 'bud' (shut, a
  // bead), 'open', 'spent' (the florets gone brown) or 'seed'.
  function head(B, o, ax, s, state, dry) {
    const C = colours(), D = T.head, R = s * 0.5, L = s * D.long, m = R * D.mouth, shut = state === 'bud';
    const cup = dry ? C.dry : state === 'seed' ? C.seed : shut ? C.bud : C.wool, foot = handMix(cup, C.deep, 0.4);
    const mid = shut ? cup : dry || state === 'seed' ? C.core : state === 'spent' ? C.spent : C.mid;
    if (D.make === 'cup') {
      // A woolly ball of bracts, drawn from its mouth back to its foot, and
      // the florets standing out of the mouth in their own colour: what
      // shows of the head.
      handTube(B.pig, [_hdAdd(o, _hdMul(ax, L * 0.95)), _hdAdd(o, _hdMul(ax, L * 0.45))], (k) => (k < 0.5 ? m : R), D.sides,
               (k) => handLit(k < 0.5 ? cup : handMix(cup, foot, 0.5), D.soft), 0.45 * L / R);
      handLathe(B.pig, _hdAdd(o, _hdMul(ax, L * 0.93)), ax, [[0, m * 0.97], [m * (state === 'open' ? 0.5 : 0.3), 0]], D.sides,
                () => handLit(mid, 0.45));
      return;
    }
    // One skin, closed to a point: the cup shading into the florets at its mouth.
    const egg = D.make === 'egg', run = [o, _hdAdd(o, _hdMul(ax, L * 0.5))];
    if (!egg) run.push(_hdAdd(o, _hdMul(ax, L * 0.92)));
    const end = handMix(cup, mid, egg ? 0.6 : 0.85);
    handTube(B.pig, run, (k) => (k < 0.25 ? R * 0.35 : k < 0.75 || egg ? R : shut ? m * 0.7 : m), D.sides,
             (k) => handLit(k < 0.25 ? foot : k < 0.75 && !egg ? cup : end, D.soft), egg ? L / s : 0.5);
  }

  // The spire: twigs all round the stem's upper part, the longest lowest,
  // each with a small leaf under it and crowded with heads that hang or face
  // out, their mouths turned away from the stem; three more at the stem's
  // very end.
  function spire(B, pts, H, what, dry, rnd, i) {
    const C = colours(), S = T.spire, sz = T.head.size * (dry ? 0.85 : 1), long = Math.min(S.len, H * 0.2);
    if (!B.whole()) {
      // The light plant: the spire's outline, in the heads' colour.
      const run = [];
      for (let k = 0; k <= 3; k++) run.push(handAlong(pts, S.from + (1 - S.from) * k / 3).at);
      handTube(B.pig, run, (k) => (long * Math.sin(S.lean) * 0.7 + sz) * S.solid * (1 - S.taper * k), 4,
               handLit(dry ? C.dry : what(1) === 'seed' ? C.seed : C.wool, 0.3), 1);
      return;
    }
    const twig = handLit(dry ? C.dry : C.stem, 0.15);
    let h = 0;
    const put = (at, out, away, along, t) => {
      const state = what(h++);
      if (!state) return;
      const d = _hdAdd(_hdMul(away, 0.8), _hdMul(out, 0.6));
      let ax = handDir(Math.atan2(d[2], d[0]), -S.nod + S.toss * (rnd() - 0.5));
      if (S.along) ax = _hdUnit(_hdAdd(_hdMul(ax, 1 - S.along), _hdMul(along, S.along)));
      head(B, _hdAdd(at, _hdMul(out, sz * S.off)), ax, sz * (1 - S.small * t) * (0.85 + 0.3 * rnd()), state, dry);
    };
    for (let b = 0; b < S.twigs; b++) {
      const t = (b + 0.5) / S.twigs, q = handAlong(pts, S.from + (1 - S.from) * t * 0.97);
      const f = handRing(q.dir, b * 2.39996 + i, S.lean - 0.2 * t), len = long * (1 - S.taper * t) * (0.8 + 0.4 * rnd());
      const tp = handPath(q.at, f.t, _hdUnit(_hdLerp(f.t, f.r, S.arch)), len, len > 0.03 ? 3 : len > 0.012 ? 2 : 1, 1.2);
      // A twig shorter than a head is wide is all but hidden: a ribbon.
      if (tp.length > 2) handTube(B.pig, tp, Math.max(0.00028, T.thick * 0.3), 3, twig);
      else handSheet(B.pig, tp[0], _hdSub(tp[1], tp[0]), f.n, { len: len, wid: 0.0009, rows: 1, cols: 1, profile: () => 1, col: () => twig });
      if (!dry && b % S.leafy === 0) {
        const g = handRing(q.dir, b * 2.39996 + i, 1.15), sh = 0.86 + 0.2 * rnd();
        if (T.leaf === 'lance') {
          handLeaf(B, q.at, g.t, g.n, { len: T.blade * (0.6 - 0.4 * t), wid: T.blade * 0.08 * (1 - 0.4 * t), stalk: 0, peak: 0.42, foot: 0.3,
                                        tip: 1.5, droop: 0.4, fold: 0.4, shade: sh, rows: 3, cols: 1 });
        } else if (T.leaf === 'cut') feather(B.pig, q.at, g.t, g.n, T.blade * (0.85 - 0.3 * t), silver(sh));
        else cut(B.leaf, q.at, g.t, g.n, T.blade * (0.9 - 0.3 * t), 3, 0.35, T.fine, green(sh));
      }
      const per = Math.max(1, Math.round(len * S.dense));
      for (let j = 0; j < per; j++) {
        const at = handAlong(tp, per > 1 ? S.bare + (1 - S.bare) * j / (per - 1) : 1), out = handRing(at.dir, j * 2.39996 + b, 1.5708).r;
        put(at.at, out, f.r, at.dir, t);
        if (S.bract && !dry && j % S.bract === 1) {
          handSheet(B.leaf, at.at, _hdUnit(_hdAdd(at.dir, _hdMul(out, -0.8))), f.r, { len: T.blade * 0.36, wid: T.fine * 0.8, rows: 1, cols: 1,
                                                                                    profile: (x) => 1 - 0.5 * x, uv: 'par', col: green(0.95) });
        }
      }
    }
    for (let j = 0; j < 3; j++) {
      const at = handAlong(pts, 1 - 0.012 * j), out = handRing(at.dir, j * 2.0944 + i, 1.5708).r;
      put(at.at, out, out, at.dir, 1);
    }
  }

  // What the heads of a spire are doing, by stage: the head's number in. Not
  // every head is still on the stem by the winter.
  const STAGES = {
    leaf:   null,
    budded: () => 'bud',
    flower: (i) => (i % 6 === 0 ? 'bud' : 'open'),
    late:   (i) => (i % 5 < 2 ? 'open' : 'spent'),
    seed:   () => 'seed',
    dry:    (i) => (i % 4 ? 'seed' : ''),
  };

  function build(B, o) {
    const rnd = o.rnd, H = o.H, W = o.W, st = o.stage in STAGES ? o.stage : 'leaf', C = colours();
    const what = STAGES[st], dry = st === 'dry';
    ground(B, H, W, dry, !what, rnd);
    // Prairie sagewort is its mat alone until its stems rise; the others are leafy stems from the spring.
    if (!what && T.mat[0]) return;
    const flowering = B.n(o.v ? T.stems[1] : T.stems[0], T.stems[2]), short = dry ? 0 : B.n(T.short[0], T.short[1]);
    const stems = flowering + short, every = short ? Math.round(stems / short) : 0;
    for (let i = 0; i < stems; i++) {
      // Placed by where a stem's tip stands, in a sunflower's order, and run
      // back to its foot. Among a colony's flowering stems, every few, a
      // shorter leafy shoot that does not flower this year.
      const low = every > 0 && i % every === every - 1;
      const az = i * 2.39996 + rnd() * 0.5, share = Math.sqrt((i + 0.5) / stems), rr = W * T.out * share;
      const top = H * (T.tall[0] + (T.tall[1] - T.tall[0]) * rnd()) * (1 - T.dome * share * share) * (low ? 0.45 + 0.25 * rnd() : 1);
      const tip = [Math.cos(az) * rr, top, Math.sin(az) * rr], foot = [tip[0] * T.crown, 0, tip[2] * T.crown];
      const pts = arc(foot, [foot[0] + (tip[0] - foot[0]) * T.bow[0], top * T.bow[1], foot[2] + (tip[2] - foot[2]) * T.bow[0]], tip, B.n(8, 3));
      handTube(B.pig, pts, (k) => T.thick * (low ? 0.7 : 1) * (1 - 0.5 * k), B.n(4, 3), handLit(dry ? C.dry : C.stem, 0.12));
      if (!dry) leaves(B, pts, H, what && !low ? T.spire.from + 0.03 : 0.97, rnd, low);
      if (what && !low) spire(B, pts, H, what, dry, rnd, i);
    }
  }

  function stage(p, month) {
    if (typeof diedBack === 'function' && diedBack(p, month)) return 'dry';
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    const ph = handPhase(month, p.bloom_start || 7, p.bloom_end || 8);
    if (ph < -1.5) return 'leaf';
    if (ph < 0) return 'budded';
    if (ph < 0.75) return 'flower';
    if (ph <= 1) return 'late';
    return 'seed';
  }

  for (const key in KINDS) {
    HAND_MODELS[key] = {
      key: key, variants: 2, leaf: KINDS[key].green, stage: stage,
      build: (B, o) => { T = KINDS[key]; build(B, o); },
      // The leafy ones come up with the spring; a mat is at the ground all year.
      rises: KINDS[key].mat[0] ? {} : { leaf: true, budded: true },
      // Leaves cut to threads and heads a few millimetres across: its far pictures are taken finer (V4.56).
      card: { texel: 0.0025 },
    };
  }
  if (typeof module !== 'undefined') module.exports = { stage: stage, STAGES: STAGES };
})();

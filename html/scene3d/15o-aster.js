// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The asters, made by hand: smooth (V4.48), Lindley's (V4.49), swamp
//    (V4.52), greater northern and showy (V4.58), many-flowered (V4.74), F369 ─
//
// *Symphyotrichum laeve*. The owner, on the reference page, 21 December 2026:
// *"The centre ought to be smaller relative to the petals. The part of the
// plant that was the bud, that sits below the flower, is distinct and should
// be represented. Some of the flowers leave a little room metween the petals
// where as the current graphic looks more dense. The center often has a
// little purple/red element in addition to the yellow."* The owner's notes on
// Lindley's, the Showy and the Greater Northern aster ask for the same head
// (rays that are oblong ovals, not triangles, and do not touch), so this is
// the one the others will be made from.
//
// Built on 15j-byhand.js's pen, from the photographs the owner picked
// (iNaturalist photo ids):
//
//   * **the head** (24796260, 90163268, 24563179, 580863129): about twenty
//     rays, each a narrow strap a centimetre long with a blunt end, lavender
//     blue, a little unevenly spaced so the green shows between them, some
//     turned on their edge; a small disc, yellow where its florets have just
//     opened and red-purple where they are older;
//   * **what sits under it** (246600934, the side view): a bell of small
//     bracts lying over one another in rows, pale with a green diamond at
//     each tip. Shut, it is the bud;
//   * **the plant** (174402823, 49456819): a few upright stems, bare and
//     often red below, branching in their upper half into an open spray, a
//     head at each tip; leaves thick, smooth and blue-green, lance-shaped
//     with no teeth, clasping the stem, smaller upward until they are scales
//     on the branches (24309025, 202264901);
//   * **in seed** (324516676): the rays gone, each head a small tan brush.
//
// **Lindley's aster** (*S. ciliolatum*, V4.49) is the same head with its own
// numbers (KINDS). The owner: *"The petals are more sparse/do not touch. They
// are oblong ovals rather than triangular. The centre is sometimes yellow,
// sometimes red and sometimes a mix of the 2. Ian Whyte's photo shows this.
// The leaves have pointed tips rather than being totally round."* From its
// picks (352541696, 439281619, 229411227): a dozen to eighteen pale
// lavender-blue rays with air between them, most discs already rose-red, on
// a few leaning red-brown stems; and its leaves (434654074, 535664799):
// heart-shaped and pointed at the ground, toothed, on winged stalks.
//
// **The greater northern aster** (*Canadanthus modestus*, V4.58). The owner:
// *"The flower petals should be oblong ovals not triangles. They are curl in
// at the tip of the petal, slightly. "* From its picks:
//
//   * **the head** (303751898, 106668651, 310817099): three and a half
//     centimetres across; thirty to forty narrow violet rays, each a strap as
//     wide at three quarters of its length as at one quarter and blunt at the
//     end (`strap`), its last quarter curling up and in (`curl`); a wide disc,
//     cream and tan, going red-brown; under it a shaggy bell of narrow purple
//     bracts that stand off it (`shag`), so a bud is a purple bristle;
//   * **the plant** (545598801, 428325948, 307182391): leafy purple-red stems,
//     unbranched below; lance leaves a hand long, clasping, with a few small
//     teeth, all the way up and along the branches; the upper half a
//     flat-topped spray, every branch reaching the top (`flat`), a dozen
//     heads to a stem.
//
// **The showy aster** (*Eurybia conspicua*, V4.58). The owner: *"Leaves are a
// bit longer and less wide than the graphic shows. Flowers petals are long
// oblong ovals not trianlges and petals appear a bit more sparse than solidly
// filled."* From its picks:
//
//   * **the head** (407471108, 415571289): thirteen to eighteen long lilac
//     straps with as much air as ray between them, blunt at the end and
//     hanging a little; a yellow disc; a broad pale bell, green at the bracts'
//     tips;
//   * **the leaf** (290068289, 580652724, 446314831): large and firm, twelve
//     centimetres by four and a half (two and a half times as long as wide,
//     where the drawing before was rounder), widest near the middle, sharply
//     toothed, on a short winged stalk; a few up each stiff stem, smaller
//     upward, and a rosette of them at the ground;
//   * **the plant** (446314831, 148727974): a few stiff stems, and at the
//     very top a small flat-topped spray.
//
// **The many-flowered aster** (*Symphyotrichum ericoides*, V4.74), in 73% of
// the plans, is the family's other habit: not a few large heads but hundreds a
// centimetre across, along wands. From its photographs (none is the owner's
// pick; the owner has not reviewed it):
//
//   * **the head** (465858231, 157957733): twelve to seventeen short white
//     rays with blunt ends round a small yellow disc that goes red-brown, on a
//     green cup whose bracts' tips stand off it;
//   * **the wand** (`wand`; 465858231, 10707257): a branch's last half set with
//     heads on short stalks, most of them turned to its upper side and pressed
//     so close they touch;
//   * **the plant** (10707257, 165155292, 492472745): many wiry stems, brown
//     and bare at the foot, branched from a third of the way up into a bush, every
//     stem and branch crowded with stiff leaves a centimetre or two long and two
//     millimetres wide;
//   * **in seed** (276230362): the wands still there, brown, each head a small
//     tan tuft.
//
// **Through the year**, from the months recorded for it (flowering August to
// October): leafy stems; green buds in July; the first heads; full flower in
// September; in October heads still open among the brushes; brown stems
// holding the brushes in the snow. The two of V4.58 flower July to September
// and go through the same year a month earlier.
//
// Estimates, stated (P9): the stems of a grown plant (six), the heads a stem
// carries (about nine), the rays of a head (16 to 22; the flora says 15 to
// 30), and every colour here, read off the photographs by eye and by the
// owner's clicks. For the two of V4.58: the greater northern aster's stems
// (five), leaves to a stem (thirty: the catalogue has twenty joints) and
// heads to a stem (thirteen), the showy aster's stems (four), leaves to a
// stem (seven: the catalogue has six joints) and heads to a stem (eleven),
// and their colours the same way. For the many-flowered: its stems (a dozen;
// the catalogue's 48 are its flowering branches, of which there are seventy
// here), the heads of a wand (about twenty-five, nineteen hundred to a plant), and
// its colours. A head this small is drawn in thirty triangles: its rays are
// flat slivers and its disc one star (`tinyHead`, `handStar`).

(function () {
  // What differs between the asters made so far, each read off its own
  // photographs: the rays' colours (inside at foot and tip, and beneath), how
  // many (`rays`: at least, and how many more), how long (`reach`, in bell
  // radii) and how broad; how old a disc is before it has gone red (`old`: the
  // lower, the more red discs); the stems (whole plant, its other variant,
  // light), how far they stand apart and lean; a head's bell (m); the stem
  // leaves; leaves at the ground; the branches of the spray; how red the stems
  // stay; the green.
  const KINDS = {
    'symphyotrichum laeve': {
      ray0: '#ab96ea', ray1: '#7b63d4', rayB: '#a291de', rays: [16, 7], reach: [2.9, 0.8], broad: 0.6, old: 0.55,
      stems: [7, 6, 4], out: 0.2, lean: 0.1, head: 0.0037, leaves: [26, 12],
      leaf: { len: 0.115, most: 0.12, wide: 0.25, foot: 0.5, stalk: 0, teeth: 0, fade: 0.5 },
      basal: 0, branches: [6, 3], red: 0, green: '#6f9068' },
    // Lindley's: paler, fewer and longer rays; most discs gone rose; a few
    // leaning red stems; toothed leaves on winged stalks, heart-shaped and
    // pointed at the ground (434654074, 535664799).
    'symphyotrichum ciliolatum': {
      ray0: '#c7c8f3', ray1: '#9d9de4', rayB: '#b9baea', rays: [12, 6], reach: [3.3, 1.0], broad: 0.5, old: 0.3,
      stems: [4, 3, 3], out: 0.14, lean: 0.14, head: 0.0038, leaves: [14, 8],
      leaf: { len: 0.15, most: 0.125, wide: 0.44, foot: 0.3, stalk: 0.28, teeth: 6, fade: 0.55 },
      basal: 7, branches: [7, 4], red: 0.4, green: '#659443' },
    // The swamp aster (V4.52): tall, on a few stout purple stems (`thick`,
    // `stem0`); thirty to forty narrow rays, blue-violet, round a yellow disc;
    // long lance leaves with no stalk, broad where they clasp the stem, all
    // the way up it and along its branches (`leafy`: 160511919, 413960090; the
    // flower 160701207, 236832779). `lite`: a head of so many rays is drawn
    // with fewer steps along each and fewer florets.
    'symphyotrichum puniceum': {
      ray0: '#9297db', ray1: '#7e84cf', rayB: '#8e93d6', rays: [30, 12], reach: [3.3, 0.7], broad: 0.36, old: 0.8,
      stems: [5, 4, 3], out: 0.16, lean: 0.15, head: 0.0043, leaves: [40, 14],
      leaf: { len: 0.105, most: 0.19, wide: 0.22, foot: 0.8, stalk: 0, teeth: 0, fade: 0.5 },
      basal: 0, branches: [9, 6], red: 0.6, green: '#5f9a4e', thick: 2.2, stem0: '#8a3560', lite: true, leafy: true },
    // The greater northern aster (V4.58): many narrow rays that are straps to
    // their blunt ends (`strap`) and curl up and in at the tip (`curl`,
    // radians); a wide disc (`eye`, of the others') in its own colours; a
    // shaggy purple bell (`shag`, `cup0`, `cup1`); leafy to the top, its spray
    // from half way up (`from`: where the branches start, and how far up they
    // go on), every branch reaching the top so the heads stand at one level
    // (`flat`), one or two heads beside each branch's own (`side`).
    'canadanthus modestus': {
      ray0: '#b9a0f2', ray1: '#8c6ace', rayB: '#a590e2', rays: [30, 12], reach: [3.2, 0.7], broad: 0.34, old: 0.5,
      stems: [5, 4, 3], out: 0.3, lean: 0.2, head: 0.005, leaves: [30, 10],
      leaf: { len: 0.12, most: 0.13, wide: 0.24, foot: 0.7, stalk: 0, teeth: 3, fade: 0.45 },
      basal: 0, branches: [4, 3], red: 0.5, green: '#4f8a2e', thick: 1.7, stem0: '#7a3b55', leafy: true, side: 2,
      strap: true, curl: 0.9, eye: 1.5, disc: ['#e0cf8a', '#8a4038', '#a98a4a'], shag: true, cup0: '#9aa37a', cup1: '#6a4a6a',
      flat: true, from: [0.55, 0.35] },
    // The showy aster (V4.58): few rays, long, with air between them, hanging
    // a little (`droop`); big toothed leaves widest near the middle (`peak`),
    // a few to a stiff stem and a rosette at the ground (`ground`: a ground
    // leaf's length in metres and of the height, breadth, stalk and outline);
    // a small spray at the very top.
    'eurybia conspicua': {
      ray0: '#c4aaec', ray1: '#a383dc', rayB: '#b69fe2', rays: [13, 6], reach: [3.3, 0.9], broad: 0.5, old: 0.7,
      stems: [4, 3, 2], out: 0.2, lean: 0.12, head: 0.0045, leaves: [7, 5],
      leaf: { len: 0.2, most: 0.13, wide: 0.4, foot: 0.3, stalk: 0.1, teeth: 7, fade: 0.55, peak: 0.45, droop: 0.1 },
      basal: 6, ground: { most: 0.13, len: 0.2, wide: 0.4, stalk: 0.22, peak: 0.45, foot: 0.25 },
      branches: [5, 3], red: 0.3, green: '#5f8a4c', thick: 1.8, side: 1, strap: true, droop: 0.55, eye: 1.2,
      cup0: '#cfd8b0', cup1: '#5f8a44', flat: true, from: [0.72, 0.2] },
    // The many-flowered aster (V4.74): heads a centimetre across, built small
    // (`tiny`), set along the ends of leafy wands (`wand`: the heads of one,
    // whole and light, the share of it that is bare of them, its longest as a
    // share of the stem, its leaves and their length in metres, and a head's
    // stalk by the head's own radius). `mix`: its own share of heads in bud,
    // open, spent and in seed where STAGES' is not its: it has two months to
    // flower in, so August is already the height of it.
    'symphyotrichum ericoides': {
      ray0: '#fbfbf7', ray1: '#ffffff', rayB: '#eceae2', rays: [12, 6], reach: [2.5, 0.6], broad: 0.84, old: 0.62,
      stems: [11, 10, 5], out: 0.24, lean: 0.3, head: 0.0021, leaves: [90, 12],
      leaf: { len: 0.034, most: 0.027, wide: 0.17, foot: 0.7, stalk: 0, teeth: 0, fade: 0.3, droop: 0.05 },
      basal: 0, branches: [6, 3], red: 0.55, green: '#7d9757', thick: 0.48, stem0: '#6d4c3a',
      disc: ['#ecc23a', '#a4532f', '#b98a26'], cup0: '#b9c98c', cup1: '#5d7f3c', tiny: true,
      wand: { heads: [28, 3], bare: 0.56, long: 0.32, from: 0.3, leaves: [36, 4], leaf: 0.0165, stalk: [2, 6.5] },
      mix: { flower: [0.2, 0.76, 0.04, 0] } },
  };
  let T = KINDS['symphyotrichum laeve'];       // the kind being built
  function colours() {
    if (!T.C) {
      T.C = {
        ray0: handRgb(T.ray0), ray1: handRgb(T.ray1), rayB: handRgb(T.rayB),
        disc: handRgb(T.disc ? T.disc[0] : '#e3c540'), discOld: handRgb(T.disc ? T.disc[1] : '#8e3a58'),
        discDeep: handRgb(T.disc ? T.disc[2] : '#9a7a1e'),
        cup0: handRgb(T.cup0 || '#c6d2aa'), cup1: handRgb(T.cup1 || '#4f7b3a'),
        stem0: handRgb(T.stem0 || '#7a4a52'), stem1: handRgb('#7f9a66'), dry: handRgb('#7d6a55'),
        pappus: handRgb('#e9dcc4'), spent: handRgb('#9a8d86'),
      };
    }
    return T.C;
  }

  // The bell under a head, of bracts in rows: `open` 0 a shut bud, 1 under an
  // open head.
  function bell(B, o, ax, R, open, dry) {
    const C = colours(), h = R * 1.5, w = R * (0.78 + 0.3 * open);
    handLathe(B.pig, o, ax, B.whole()
      ? [[0, R * 0.3], [h * 0.3, w * 0.85], [h * 0.75, w], [h, w * (0.55 + 0.45 * open)], [h * (open ? 1 : 1.25), open ? w * 0.5 : 0]]
      : [[0, R * 0.3], [h * 0.7, w], [h * (open ? 1 : 1.25), open ? w * 0.5 : 0]],
              B.n(6, 4), (k) => handLit(dry ? C.dry : handMix(C.cup0, C.cup1, 0.15 + 0.3 * k), 0.2));
    if (!B.whole() || dry) return h;
    for (let j = 0; T.shag && j < 10; j++) {
      // Narrow bracts that stand off the bell, their tips turned out.
      const f = handRing(ax, j * 0.6283 + 0.2, 0.55 + 0.25 * (j % 2));
      handSheet(B.pig, _hdAdd(o, _hdAdd(_hdMul(ax, h * 0.25), _hdMul(f.r, w * 0.85))), f.t, _hdMul(f.n, 1), {
        len: h * 0.95, wid: R * 0.2, rows: 2, cols: 1, profile: (x) => 1 - x * 0.9, bend: [0, -0.7],
        col: (x) => handLit(handMix(C.cup0, C.cup1, 0.3 + 0.7 * x), 0.2) });
    }
    for (let row = 0; row < (T.lite ? 1 : 2); row++) {
      for (let j = 0; j < 8; j++) {
        const f = handRing(ax, j * 0.7854 + row * 0.39, 0.12 + 0.1 * row);
        const at = _hdAdd(o, _hdAdd(_hdMul(ax, h * (0.2 + 0.36 * row)), _hdMul(f.r, w * (0.9 + 0.08 * row))));
        handSheet(B.pig, at, f.t, _hdMul(f.n, 1), {
          len: h * 0.36, wid: R * 0.42, rows: 1, cols: 1, profile: (x) => 1 - x * 0.95,
          col: (x) => handLit(handMix(C.cup0, C.cup1, 0.35 + 0.65 * x), 0.2) });
      }
    }
    return h;
  }

  // A head a centimetre across, of which a plant carries more than a thousand: a
  // cup with a bract or two standing off it, a disc with a few florets up, and
  // each ray one piece, narrow at its foot. Thirty triangles; a bud is twelve.
  function tinyHead(B, o, ax, R, state, dry, rnd) {
    // (In seed the cup has opened out flat under its brush.)
    const C = colours(), whole = B.whole(), h = R * (state === 'seed' ? 1.1 : 1.9), open = state !== 'bud', top = _hdAdd(o, _hdMul(ax, h));
    const green = (k) => handLit(dry ? handMix(C.dry, C.pappus, 0.3) : handMix(C.cup0, C.cup1, 0.3 + 0.5 * k), 0.2);
    handLathe(B.pig, o, ax, open ? [[0, R * 0.3], [h, R * 0.95]] : [[0, R * 0.35], [h * 0.75, R * 0.85]], whole ? 4 : 3, green);
    if (!open) {
      // The rays rolled up, white, in the mouth of a bud soon to open.
      const tip = handLit(dry ? C.dry : handMix(C.cup1, C.ray1, 0.35 + 0.65 * rnd()), 0.5);
      handStar(B.pig, _hdAdd(o, _hdMul(ax, h * 1.45)), ax, 0, 4, [R * 0.85, -h * 0.7], null, tip, green(1));
      return;
    }
    for (let j = 0; whole && j < 2; j++) {
      const f = handRing(ax, j * 2.6 + o[1] * 900, 0.75);
      handSliver(B.pig, _hdAdd(o, _hdAdd(_hdMul(ax, h * 0.45), _hdMul(f.r, R * 0.75))), f.t, _hdCross(f.t, f.n), h * 0.6, R * 0.5, 0, green(0), green(1));
    }
    if (state === 'seed') {
      for (let j = 0; j < (whole ? 3 : 1); j++) {
        handSheet(B.fuzz, _hdAdd(o, _hdMul(ax, h * 0.5)), ax, _hdTurn(_hdPerp(ax), ax, j * 1.0472 + o[0] * 90), {
          len: R * 3.6, wid: R * 4.4, rows: 1, cols: 1, profile: () => 1, uv: HAND_TUFT,
          col: () => handLit(dry ? handMix(C.pappus, C.dry, 0.35) : C.pappus, 0.95) });
      }
      return;
    }
    const old = state === 'spent' ? 1 : rnd(), eye = old > T.old ? C.discOld : C.disc, spent = state === 'spent';
    handStar(B.pig, _hdAdd(top, _hdMul(ax, R * 0.7)), ax, old * 6, whole ? 6 : 4, [R * 0.98, -R * 0.7], null, handLit(eye, 0.25), handLit(handMix(C.discDeep, eye, 0.4), 0.25));
    for (let j = 0; whole && j < 3; j++) {
      const d = handRing(ax, j * 2.0944 + old * 6, 0.35 + 0.12 * j).t;
      handSliver(B.pig, _hdAdd(top, _hdMul(d, R * 0.5)), d, _hdPerp(d), R * 0.75, R * 0.3, 1, handLit(C.disc, 0.4), handLit(j % 2 ? eye : C.disc, 0.4));
    }
    const n = whole ? T.rays[0] + Math.floor(rnd() * T.rays[1]) : 7;
    for (let k = 0; k < n; k++) {
      const f = handRing(ax, (k + (rnd() - 0.5) * 0.5) / n * 6.2832, (spent ? 1.9 : 1.2) + 0.35 * rnd());
      if (whole && !spent) {
        handSliver(B.pig, _hdAdd(top, _hdMul(f.r, R * 0.6)), f.t, _hdCross(f.t, f.n), R * (T.reach[0] + T.reach[1] * rnd()), R * T.broad * 1.25, 1, handLit(C.ray0, 0.6), handLit(C.ray1, 0.6));
        continue;
      }
      handSheet(B.pig, _hdAdd(top, _hdMul(f.r, R * 0.7)), f.t, f.n, {
        len: R * (T.reach[0] + T.reach[1] * rnd()) * (spent ? 0.7 : 1), wid: R * T.broad * (whole ? 1 : 1.9), rows: 1, cols: 1,
        profile: (x) => 0.5 + 0.5 * x, bend: spent ? [0.1, 1.6] : [0.1, -0.25 - 0.3 * rnd()],
        col: (x) => handLit(spent ? handMix(C.ray0, C.spent, 0.5) : handMix(C.ray0, C.ray1, x), 0.6) });
    }
  }

  // A head at `o` facing `ax`. `state`: 'bud', 'open', 'spent' (the rays
  // curled and grey) or 'seed' (the brush).
  function head(B, o, ax, R, state, dry, rnd) {
    if (T.tiny) { tinyHead(B, o, ax, R, state, dry, rnd); return; }
    const C = colours();
    if (state === 'bud') {
      const h = bell(B, o, ax, R * 0.8, 0, dry);
      handLathe(B.pig, _hdAdd(o, _hdMul(ax, h * 0.9)), ax, [[0, R * 0.4], [R * 0.5, R * 0.3], [R * 0.9, 0]], B.n(6, 4),
                () => handLit(C.ray1, 0.5));
      return;
    }
    const h = bell(B, o, ax, R, 1, dry), top = _hdAdd(o, _hdMul(ax, h));
    if (state === 'seed') {
      const n = B.n(9, 4);
      for (let j = 0; j < n; j++) {
        const f = handRing(ax, j * 2.39996, 0.15 + 0.5 * (j / n));
        handSheet(B.fuzz, _hdAdd(o, _hdMul(ax, h * 0.6)), f.t, f.n, {
          len: R * 3.2, wid: R * 2.6, rows: 1, cols: 1, profile: () => 1, uv: HAND_TUFT,
          col: () => handLit(dry ? handMix(C.pappus, C.dry, 0.3) : C.pappus, 0.95) });
      }
      return;
    }
    // The disc: small, yellow where it has just opened, red-purple where older.
    const old = state === 'spent' ? 1 : rnd(), e = T.eye || 1;
    handLathe(B.pig, top, ax, B.whole() ? [[-R * 0.15, R * 0.62 * e], [R * 0.12, R * 0.6 * e], [R * 0.34, R * 0.36 * e], [R * 0.42, 0]]
      : [[-R * 0.15, R * 0.62 * e], [R * 0.42, 0]], B.n(T.eye ? 10 : 6, 4),
              (k, an) => handLit(handMix(C.discDeep, old > T.old ? C.discOld : C.disc, 0.4 + 0.6 * k), 0.2));
    if (B.whole()) {
      const per = T.eye ? Math.round(11 * T.eye) : 10;   // a wide disc shows more of its florets
      for (let i = 0; i < (T.eye ? per : T.lite ? 6 : 10); i++) {
        const d = handRing(ax, i * 2.39996, 0.1 + 0.85 * Math.sqrt((i + 0.5) / per)).t;
        const red = old > 0.25 && (i * 7 + Math.floor(old * 10)) % 10 < old * 9 && i < per * (0.3 + old);
        handLathe(B.pig, _hdAdd(top, _hdMul(d, R * 0.3 * e)), _hdUnit(_hdAdd(d, _hdMul(ax, 1.2))),
                  [[0, R * 0.11], [R * 0.3, R * 0.12], [R * 0.42, 0]], 3,
                  () => handLit(red ? C.discOld : C.disc, 0.3));
      }
    }
    // The rays: straps with blunt ends, unevenly spaced, some on edge.
    const n = B.n(T.rays[0] + Math.floor(rnd() * T.rays[1]), Math.max(9, Math.round(T.rays[0] * 0.4))), spent = state === 'spent';
    for (let k = 0; k < n; k++) {
      const f = handRing(ax, (k + (rnd() - 0.5) * 0.55) / n * 6.2832, 1.42 + 0.22 * rnd());
      const l = R * (T.reach[0] + T.reach[1] * rnd()) * (spent ? 0.75 : 1), tw = (rnd() - 0.5) * (rnd() < 0.2 ? 2.2 : 0.5);
      // A fresh ray hangs a little along its length; a kind's may curl up and in over its last quarter.
      const hang = spent ? 0 : (T.droop || 0.3) + 0.3 * rnd();
      handSheet(B.pig, _hdAdd(top, _hdMul(f.r, R * 0.5 * e)), f.t, f.n, {
        len: l, wid: R * T.broad * B.n(1, 2.3), rows: B.n(T.strap ? (T.rays[0] > 24 ? 3 : 4) : T.lite ? 2 : 3, 1), cols: 1,
        // A strap; where a head has so many (`lite`), each ends blunt at half its width. An oblong
        // one (`strap`) is as wide at three quarters of its length as at one, and blunt.
        profile: T.strap ? (x) => (x < 0.25 ? 0.55 + 0.45 * Math.sin(6.2832 * x) : x < 0.75 ? 1 : 1 - 0.5 * Math.pow((x - 0.75) / 0.25, 2))
          : T.lite ? (x) => (x < 0.5 ? 0.6 + 0.4 * Math.sin(3.1416 * x) : 1 - 0.55 * Math.pow((x - 0.5) / 0.5, 2))
            : handOutline(0.55, 0.5, 0.42, 0.7),
        bend: spent ? [0.2, 1.9 + rnd()] : T.curl ? (x) => 0.12 - (0.12 + hang) * x + (x > 0.7 ? T.curl * (x - 0.7) / 0.3 : 0) : [0.12, -hang],
        cup: spent ? 1 : -0.4, twist: (x) => tw * x,
        col: (x, u) => {
          const c = spent ? handMix(C.ray1, C.spent, 0.55) : handMix(C.ray0, C.ray1, 0.2 + 0.8 * x);
          const v = 1 + 0.06 * Math.cos(u * 3.1);
          return [c[0] * v, c[1] * v, c[2] * v, T.lite ? 0.4 : 0.55];
        },
        back: () => (spent ? C.spent : C.rayB) });
    }
  }

  // The wands of one stem: its own end, and branches from a third of the way
  // up, the long ones low, each rising, then leaning out; leafy, and set with
  // heads along its last half, close together and turned to its upper side. A
  // young plant's are leafy shoots.
  function wands(B, pts, len, i, mix, dry, put, rnd) {
    const Q = T.wand, n = B.n(T.branches[0], T.branches[1]);
    for (let b = 0; b <= n; b++) {
      let bp, bl;
      if (b === n) { bp = pts; bl = len; } else {
        const x = b / n, k = Q.from + (0.94 - Q.from) * x + 0.03 * rnd(), q = handAlong(pts, k), f = handRing(q.dir, b * 2.39996 + i * 2, 0.52 + 0.25 * rnd());
        bl = len * (Q.long * (1 - 0.72 * x)) * (0.8 + 0.4 * rnd()) * (mix ? 1 : 0.6);
        bp = handPath(q.at, f.t, _hdUnit(_hdAdd(_hdLerp(f.t, [0, 1, 0], 0.4), _hdMul(f.r, 0.3))), bl, B.n(5, 2), 1.6);
        handTube(B.pig, bp, (x) => 0.0008 - 0.0003 * x, 3, handLit(dry ? colours().dry : handMix(colours().stem0, colours().stem1, 0.55), 0.1));
        const nl = B.n(Math.round(Q.leaves[0] * (1.15 - 0.6 * x)), Q.leaves[1]);
        for (let l = 0; !dry && l < nl; l++) {
          const e = handAlong(bp, 0.03 + 0.95 * (l + 0.5) / nl), g = handRing(e.dir, l * 2.39996 + b, 0.85 + 0.3 * rnd());
          const sh = 0.8 + 0.3 * rnd();
          handSheet(B.leaf, e.at, g.t, g.n, { len: Q.leaf * (0.75 + 0.5 * rnd()), wid: Q.leaf * T.leaf.wide * B.n(1.15, 1.8), rows: 1, cols: 1,
                                              profile: (y) => 1 - 0.8 * y, bend: 0.05, uv: 'par', col: () => [sh * 0.97, sh, sh * 0.9] });
        }
      }
      if (!mix) continue;
      // The stem's own end carries a hand's breadth of them.
      const bare = b === n ? 1 - 0.13 / Math.max(0.2, bl / 0.8) : Q.bare, hs = B.n(b === n ? Q.heads[0] + 8 : Math.max(4, Math.round(Q.heads[0] * (0.5 + 0.55 * (1 - b / n)))), Q.heads[1]);
      for (let h = 0; h < hs; h++) {
        const e = handAlong(bp, bare + (1 - bare) * (h + 0.6) / hs), up = _hdUnit(_hdSub([0, 1, 0], _hdMul(e.dir, e.dir[1])));
        // Round the wand by turns, most of the way to its upper side; the last looks along it.
        const g = handRing(e.dir, h * 2.39996 + b, 1.2).r, face = h === hs - 1 ? e.dir : _hdUnit(_hdAdd(_hdAdd(g, _hdMul(up, 0.9)), _hdMul(e.dir, 0.55)));
        const at = _hdAdd(e.at, _hdMul(face, T.head * (Q.stalk[0] + Q.stalk[1] * rnd())));
        if (B.whole()) {
          const c = handLit(dry ? colours().dry : colours().cup1, 0.2);
          handKite(B.pig, e.at, face, _hdPerp(face), _hdLen(_hdSub(at, e.at)) * 1.1, 0.0009, 0.5, c, c);
        }
        put(at, face);
      }
    }
  }

  // The share of heads in each state, by stage: [bud, open, spent, seed].
  const STAGES = {
    leaf: null,
    budded: [1, 0, 0, 0],
    flower: [0.42, 0.58, 0, 0],
    full: [0.12, 0.76, 0.12, 0],
    late: [0, 0.38, 0.2, 0.42],
    seed: [0, 0, 0.1, 0.9],
    dry: [0, 0, 0, 1],
  };
  const STATES = ['bud', 'open', 'spent', 'seed'];

  function build(B, o) {
    const rnd = o.rnd, H = o.H, W = o.W, st = o.stage in STAGES ? o.stage : 'leaf', C = colours();
    const mix = (T.mix && T.mix[st]) || STAGES[st], dry = st === 'dry', R = T.head * B.n(1, 1.35);   // the bell's radius: a head 2.7 cm across
    const stems = B.n(o.v ? T.stems[1] : T.stems[0], T.stems[2]), L = T.leaf, th = T.thick || 1;
    let h = 0;
    const put = (at, dir) => {
      if (!mix) return;
      // Spread the states evenly over the heads, in a fixed scramble.
      const u = ((h++ * 0.618034) % 1);
      let acc = 0, state = 'seed';
      for (let s = 0; s < 4; s++) { acc += mix[s]; if (u < acc) { state = STATES[s]; break; } }
      head(B, at, dir, R, state, dry, rnd);
    };
    const leafOn = (q, az, lean, len, wide) => {
      const f = handRing(q.dir, az, lean);
      handLeaf(B, q.at, f.t, f.n, { len: len, wid: len * wide, stalk: len * L.stalk, peak: L.peak || 0.3, foot: L.foot, tip: 1.3,
                                    teeth: len > 0.035 ? L.teeth : 0, rise: 0.25, droop: (L.droop || 0.25) + 0.3 * rnd(), fold: 0.3,
                                    shade: 0.82 + 0.22 * rnd(), rows: T.tiny ? 2 : 5, cols: T.tiny ? 1 : 2 });
    };
    // Leaves at the ground, where a kind keeps them: heart-shaped, pointed,
    // toothed, on long stalks (Lindley's), or the kind's own (`ground`).
    const G = T.ground || { most: 0.11, len: 0.13, wide: 0.62, stalk: 0.6, peak: 0.27, foot: 0.6 };
    for (let i = 0; i < (dry ? 0 : B.n(T.basal, Math.ceil(T.basal * 0.6))); i++) {
      const az = i * 2.39996 + 0.7, el = 0.35 + 0.4 * rnd(), len = Math.min(G.most, H * G.len) * (0.75 + 0.4 * rnd());
      handLeaf(B, [Math.cos(az) * 0.01, 0.004, Math.sin(az) * 0.01], handDir(az, el), handDir(az, el + 1.571), {
        len: len, wid: len * G.wide, stalk: len * G.stalk, peak: G.peak, foot: G.foot, tip: 1.25, teeth: 7, rise: 0.1,
        droop: 0.5 + 0.3 * rnd(), fold: 0.25, shade: 0.8 + 0.25 * rnd(), rows: 6, cols: 2 });
    }
    const tube = (pts, r0, r1, red) => handTube(B.pig, pts, (k) => r0 + (r1 - r0) * k, B.n(5, 3), (k) => {
      const c = dry ? C.dry : handMix(C.stem0, C.stem1, Math.min(1 - T.red, red + k * (1 - red) * 1.4));
      return [c[0], c[1], c[2], 0.1];
    });
    for (let i = 0; i < stems; i++) {
      const az = i * 2.39996 + rnd() * 0.5, out = Math.sqrt((i + 0.5) / stems);
      const c0 = [Math.cos(az) * W * T.out * out, 0, Math.sin(az) * W * T.out * out];
      const len = H * (0.78 + 0.2 * rnd()), d0 = handDir(az, 1.571 - 0.04 - T.lean * out);
      const pts = handPath(c0, d0, _hdUnit(_hdLerp(d0, [0, 1, 0], 0.6)), len, B.n(8, 4), 1);
      tube(pts, 0.0028 * th, 0.0012 * Math.sqrt(th), 0);
      if (!dry) {
        const n = B.n(T.leaves[0], T.leaves[1]);
        for (let j = 0; j < n; j++) {
          const k = 0.07 + 0.7 * (j / (n - 1));
          leafOn(handAlong(pts, k), j * 2.39996 + i, 0.85 + 0.3 * rnd(),
                 Math.min(L.most, H * L.len) * (1 - L.fade * k) * (0.85 + 0.3 * rnd()), L.wide * B.n(1, 1.3));
        }
      }
      if (T.wand) { wands(B, pts, len, i, mix, dry, put, rnd); continue; }
      put(handAlong(pts, 1).at, handAlong(pts, 1).dir);
      // The spray: branches from the upper half, each with a head at its tip and on side stalks.
      const branches = mix ? B.n(T.branches[0], T.branches[1]) : 0;
      for (let b = 0; b < branches; b++) {
        const k = (T.from ? T.from[0] + T.from[1] * (b / branches) : 0.5 + 0.42 * (b / branches)) + 0.03 * rnd(), q = handAlong(pts, k);
        const f = handRing(q.dir, b * 2.39996 + i * 2, 0.7 + 0.2 * rnd());
        // A branch a share of the stem long; in a flat-topped spray (`flat`) each reaches the top.
        const bl = T.flat ? len * (1 - k) * (0.8 + 0.25 * rnd()) : len * (0.22 - 0.13 * (b / branches)) * (0.8 + 0.4 * rnd());
        const bp = handPath(q.at, f.t, _hdUnit(_hdLerp(f.t, [0, 1, 0], 0.55)), bl, B.n(4, 2), 1);
        tube(bp, 0.0012 * Math.sqrt(th), 0.0008, 0.5);
        if (!dry && T.leafy) {
          // A tall kind's branches are leafy along their length.
          const nl = B.n(Math.max(2, Math.round(bl / 0.05)), 2);
          for (let l = 0; l < nl; l++) {
            leafOn(handAlong(bp, 0.08 + 0.8 * l / nl), l * 2.4 + b, 0.9 + 0.2 * rnd(), Math.min(0.08, bl * 0.3) * (1 - 0.5 * l / nl), L.wide);
          }
        } else if (!dry) { leafOn(handAlong(bp, 0.05), rnd() * 6, 1.0, 0.04, 0.22); leafOn(handAlong(bp, 0.45), rnd() * 6, 0.9, 0.025, 0.22); }
        const bt = handAlong(bp, 1);
        put(bt.at, bt.dir);
        const sides = T.side ? B.n(T.side, 1) : T.leafy ? B.n(Math.min(6, Math.max(2, Math.round(bl / 0.06))), 2) : !B.whole() ? 1 : bl > 0.1 ? 3 : 2;
        for (let s = 0; s < sides; s++) {
          const q2 = handAlong(bp, T.flat ? 0.55 + 0.35 * s / sides : T.leafy ? 0.3 + 0.62 * s / sides : 0.35 + 0.22 * s), f2 = handRing(q2.dir, s * 2.6 + b, 0.6 + 0.3 * rnd());
          const sp = handPath(q2.at, f2.t, _hdUnit(_hdLerp(f2.t, [0, 1, 0], 0.5)),
                              T.flat ? bl * (0.2 + 0.15 * rnd()) : (0.02 + 0.025 * rnd()) * (T.leafy ? 1.6 : 1), 2, 1);
          tube(sp, 0.0008, 0.0007, 0.6);
          if (!dry && B.whole()) leafOn(handAlong(sp, 0.3), rnd() * 6, 0.9, 0.012, 0.22);
          const stp = handAlong(sp, 1);
          put(stp.at, stp.dir);
        }
      }
    }
  }

  function stage(p, month) {
    if (typeof diedBack === 'function' && diedBack(p, month)) return 'dry';
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    const ph = handPhase(month, p.bloom_start || 8, p.bloom_end || 10);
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

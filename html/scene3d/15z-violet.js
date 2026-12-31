// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The violets, made by hand: early blue (V4.52), marsh and Western Canada
//    (V4.58), F369 ───────────────────────────────────────────────────────────
//
// *Viola adunca*, in 31% of Plan My Yard's test plans. The owner, on the
// reference page, 21 December 2026: *"The centre lower petal has stripes.
// Leaves are that distinct violet shape."*
//
// Built on 15j-byhand.js's pen, from the photographs the owner picked
// (iNaturalist photo ids):
//
//   * **the flower** (731013063, 76175368, 75451378): five violet petals and
//     not alike. Two stand up and lean back; two reach to the sides, each
//     with a white beard at its foot; the lowest is the broadest, white from
//     its foot to its middle and drawn over with dark lines that fan out from
//     the throat. A short blunt spur behind; a speck of orange in the throat;
//   * **the leaf** (163260984, 134796509): a heart on a stalk: the blade
//     notched where the stalk joins, a round lobe either side of the notch,
//     blunt at the tip, its edge in low round teeth. The kit's leaf has no
//     notch, so this one is drawn here, round its stalk's end;
//   * **the plant** (655361989, 313416743): a low tuft; each flower on its own
//     bare stalk that hooks over at the top, so it faces out just over the
//     leaves.
//
// **Through the year**, from the months recorded for it (flowering May and
// June): the tuft; flowers and a few nodding buds; the last flowers among
// small green seed cases; the cases; the tuft again, and a few small leaves
// through the winter.
//
// Estimates, stated (P9): the leaves of a grown tuft (18) and its flowers
// (eight, the catalogue's), and every colour here, read off the photographs
// by eye and by the owner's clicks.
//
// **Marsh violet** (*Viola palustris*, V4.58) is that flower and that leaf
// with its own numbers (KINDS), on another plant. The owner: *"Flower has 4
// petals in symmetry that are plain in design and the 5th lower central petal
// is multicolored and striped."* From its picks:
//
//   * **the flower** (677166065): the palest lilac. The two upper petals and
//     the two at the sides are one plain colour, with no beard and no white;
//     the lowest is white, lilac only at its tip, orange in the throat, and
//     drawn over most of its length with dark purple lines. A short thick
//     spur;
//   * **the leaf** (319997937, 398771555): round and wider than long, a
//     kidney: no point at all, a deep narrow notch, the edge in many low
//     round teeth;
//   * **the plant** (210156189, 388617405): no tuft. It has no stem, and its
//     leaves and flowers come up in threes and fours from a thread that runs
//     under the moss, so a plant is a loose patch (`patch`); six flowers in a
//     hand's width, each on a bare stalk taller than the leaves;
//   * **in seed** (422054429): the case splits into three tan boats that
//     spread level on a stalk grown straight.
//
// Its year, from its months (flowering May and June, in fruit July and
// August): the patch; the flowers; the last of them among green cases; cases
// and open boats through both months of its fruit; the patch; a few withered
// leaves in winter.
//
// **Western Canada violet** (*Viola rugulosa*, V4.58) is the same flower in
// white on a plant with stems (`stems`). The owner: *"Flower ought to be white
// with that similar pattern of the center petal having stripes coming out
// from the centre. Leaves have that distinct violet shape and climb the stem
// toward the flower as well"*. From its picks:
//
//   * **the flower** (559577639, 520469500, 39976100): white, two centimetres
//     across, its petals broad and round; yellow at the foot of every petal;
//     purple-brown lines from the throat down the lowest and, shorter, at the
//     feet of the two beside it; the backs flushed violet, so a bud is purple;
//   * **the leaf** (125678, 670805328): the violet's heart drawn out to a
//     long point and sharply toothed, on a stalk; those at the ground broader
//     than long with a short point, on long stalks;
//   * **the plant** (125678, 520469500, 559577639): a few upright stems, dark
//     at the foot, leaves up each of them, smaller and narrower toward the
//     top; the flowers on their own stalks from the angles of the uppermost
//     leaves, so they stand among those leaves and face out.
//
// Its year, from its months (flowering May to July): the leafy stems coming
// up; flowers and purple buds; in July flowers among green cases; cases and
// open boats; the leafy stems; in winter nothing but a few withered leaves.
//
// Estimates, stated (P9), for both: a marsh violet's patch (eleven knots of
// three or four leaves and fifteen flowering stalks, counted from 388617405's
// six flowers and twenty leaves in a hand's width; the catalogue says four
// stalks), a Western Canada violet's clump (six stems of six leaves, nine
// leaves at the ground, two flowers a stem), the size of a leaf where the
// catalogue's one number is its largest, and every colour, read off the
// photographs by eye and by the owner's clicks. The catalogue had the
// Western Canada violet's flower pink until V5.08, and has the marsh violet's
// the early blue violet's purple (#8e6fc4); the photographs and the owner say
// white and the palest lilac, and the models follow those.

(function () {
  // What differs between the violets made so far, each read off its own
  // photographs. The flower: a petal's colour from foot to tip (`v0`, `v1`)
  // and beneath (`under`), the ground of the lowest (`white`, as far as
  // `pale`) and its lines (`vein`, between `lines`), the colour at the feet
  // of the two side petals and how soon it gives way (`foot`, `fade`), and of
  // the upper two and the throat where a kind has it (`upFoot`, `throat`);
  // lines on the side petals (`sideLines`), and finer lines, seven to a petal
  // (`strips`); a beard; a round end to a petal (`blunt`); where the upper
  // and the side petals stand, how they tilt, how long and broad (`up`,
  // `side`: of a petal's length), the lowest (`low`), their outline (`round`),
  // the spur (`spurs`), which way a flower faces (`face`). The leaf (`blade`,
  // in blade lengths from where the stalk joins): how far to the tip and to
  // either side, a drawn-out point (`point`, `sharp`), the notch and its
  // lobes, the teeth, how far its edges lift and its tip hangs. The plant
  // (`habit`): a tuft where it does not say; and what each habit counts.
  const KINDS = {
    'viola adunca': {
      skin: 'pubescent', green: '#5f9440', v0: '#7a61d4', v1: '#6549c2', under: '#9384da', white: '#f4f1fa', vein: '#34207e',
      spur: '#9d8fdc', eye: '#d98a2b', foot: '#f4f1fa', fade: 3.2, pale: 0.62, lines: [0.03, 0.74], beard: true,
      up: [0.42, -0.35, 1, 0.62], side: [1.75, 0.15, 0.95, 0.5], low: [1.1, 0.88], round: [0.66, 0.3, 0.55, 1],
      spurs: [0.75, 0.17],
      blade: { ahead: 0.72, half: 0.48, point: 0.05, sharp: 8, notch: 3.2, lobe: 0.22, teeth: 11, bite: 0.035,
               steps: 36, cup: 0.9, droop: 0.15, uv: [0.52, 0.34, 1.1] } },
    // The marsh violet: plain pale petals, the lowest white and lined nearly
    // to its tip (677166065); a kidney of a leaf (319997937); a patch.
    'viola palustris': {
      green: '#568c36', v0: '#e0c4ea', v1: '#d9c8ee', under: '#cfb8e0', white: '#f6f1fa', vein: '#451c5c',
      spur: '#d3c0e2', eye: '#c8742a', foot: '#e0c4ea', fade: 3.2, pale: 0.8, lines: [0.05, 0.82], throat: 0.1,
      up: [0.45, -0.35, 1, 0.68], side: [1.7, 0.15, 0.95, 0.56], low: [1.1, 0.86], round: [0.62, 0.35, 0.45, 1],
      spurs: [0.5, 0.2], blunt: 0.9, strips: 21, habit: 'patch', split: true, P: 0.0065, L: 0.0275, knots: [11, 10, 6],
      blade: { ahead: 0.62, half: 0.6, point: 0.03, sharp: 8, notch: 7, lobe: 0.06, teeth: 18, bite: 0.022,
               steps: 72, cup: 0.4, droop: 0.12, uv: [0.64, 0.5, 1.12] } },
    // The Western Canada violet: white, yellow at every petal's foot, lined
    // on the lower three, violet beneath (559577639, 39976100); a heart drawn
    // out to a point (125678), broader at the ground (`basal`); stems.
    'viola rugulosa': {
      green: '#4d8a2c', v0: '#fbfbf6', v1: '#f1f3ec', under: '#e3d8ee', white: '#fdfdf8', vein: '#4b2a5c',
      spur: '#e4dcea', eye: '#e2a22c', foot: '#efcf38', fade: 5, pale: 0.62, lines: [0.06, 0.52], throat: 0.24,
      upFoot: 9, sideLines: [0.08, 0.34], beard: true, bud: '#a889cf',
      up: [0.5, -0.3, 1, 0.74], side: [1.68, 0.12, 0.96, 0.64], low: [1.05, 0.92], round: [0.6, 0.36, 0.4, 1],
      spurs: [0.36, 0.2], blunt: 0.88, strips: 21, habit: 'stems', split: true, rises: { leaf: true }, P: 0.0105, L: 0.042,
      stems: [6, 5, 3], ground: [9, 8, 4], stem0: '#5d5a3c', stalkW: 0.0018, face: 0.12,
      blade: { ahead: 0.8, half: 0.56, point: 0.24, sharp: 14, notch: 2.8, lobe: 0.3, teeth: 24, bite: 0.03,
               steps: 72, cup: 0.45, droop: 0.28, uv: [0.62, 0.42, 1.42] },
      basal: { ahead: 0.66, half: 0.62, point: 0.1, sharp: 12, notch: 4, lobe: 0.2, teeth: 24, bite: 0.028,
               steps: 72, cup: 0.45, droop: 0.2, uv: [0.68, 0.48, 1.2] } },
  };
  let T = KINDS['viola adunca'];       // the kind being built
  function colours() {
    if (!T.C) {
      T.C = { v0: handRgb(T.v0), v1: handRgb(T.v1), under: handRgb(T.under), white: handRgb(T.white),
              vein: handRgb(T.vein), spur: handRgb(T.spur), eye: handRgb(T.eye), calyx: handRgb('#6f9450'),
              stalk: handRgb('#8a9c6a'), cap: handRgb('#93aa62'), foot: handRgb(T.foot), bud: handRgb(T.bud || T.v1),
              stem0: handRgb(T.stem0 || '#8a9c6a'), husk: handRgb('#c9b184') };
    }
    return T.C;
  }

  // How far the blade's edge is from where the stalk joins, by the angle from
  // the tip (in blade lengths): an oval ahead, a round lobe to either side
  // behind, and next to nothing straight back, which is the notch.
  function edge(th, E) {
    const a = Math.abs(th), c = Math.cos(a), s = Math.sin(a);
    if (a <= 1.5708) {                // `sharp` is even: at a quarter turn `c` is a hair under nothing
      return (1 + E.point * Math.pow(c, E.sharp)) / Math.sqrt((c / E.ahead) * (c / E.ahead) + (s / E.half) * (s / E.half));
    }
    const t = (a - 1.5708) / 1.5708;
    return E.half * (1 - Math.pow(t, E.notch)) * (1 + E.lobe * Math.sin(Math.PI * t)) + 0.03 * t;
  }
  // The heart, `L` long, from `at` (where its stalk ends) heading `dir`, its
  // face to `up`: a fan round the stalk's end. `E`: its outline, the kind's
  // own where it does not say.
  function heart(B, at, dir, up, L, shade, E) {
    E = E || T.blade;
    const part = B.leaf, side = _hdUnit(_hdCross(up, dir)), n = B.n(E.steps, 10), rings = B.n(2, 1), base = part.pos.length / 3;
    const put = (th, share) => {
      const r = edge(th, E) * share * (B.whole() && share === 1 ? 1 + E.bite * Math.cos(th * E.teeth) * Math.min(1, (3.1416 - Math.abs(th)) * 2) : 1);
      const a = r * Math.cos(th), b = r * Math.sin(th);
      // The edges lifted a little, the tip let down, the lobes behind raised.
      const lift = E.cup * b * b - E.droop * Math.max(0, a) * Math.max(0, a) + 0.35 * Math.min(0, a) * Math.min(0, a);
      const v = shade * (0.88 + 0.14 * Math.max(0, a));
      _hdVert(part, _hdAdd(at, _hdAdd(_hdMul(dir, a * L), _hdAdd(_hdMul(side, b * L), _hdMul(up, lift * L)))),
              [v * 0.97, v, v * 0.9], Math.max(-1, Math.min(1, b / E.uv[0])), Math.max(0, Math.min(1, (a + E.uv[1]) / E.uv[2])));
    };
    put(0, 0);
    for (let g = 1; g <= rings; g++) for (let k = 0; k <= n; k++) put(-3.1416 + 6.2832 * k / n, g / rings);
    for (let k = 0; k < n; k++) {
      const i0 = base + 1 + k;
      part.idx.push(base, i0, i0 + 1);
      if (rings > 1) part.idx.push(i0, i0 + n + 1, i0 + 1, i0 + 1, i0 + n + 1, i0 + n + 2);
    }
  }
  // A leaf on its stalk: from `foot`, heading `az` round the plant and `el`
  // above level, the stalk `len` long; the blade is held at `be` above level.
  function stalked(B, foot, az, el, len, be, L, shade, E) {
    const e = handSheet(B.leaf, foot, handDir(az, el), handDir(az, el + 1.571), {
      len: len, wid: (T.stalkW || 0.0013) * B.n(1, 1.6), rows: B.n(3, 1), cols: 1, profile: () => 1,
      bend: [0, -0.25], uv: 'par', col: () => [0.72, 0.76, 0.64] });
    heart(B, e.at, handDir(az, be), handDir(az, be + 1.571), L, shade, E);
  }

  // A flower at `o`, its face to `ax`; `P` is a petal's length.
  function flower(B, o, ax, P, rnd) {
    const C = colours(), side = _hdUnit(_hdCross(ax, [0, 1, 0])), up = _hdCross(side, ax);
    // A petal `ang` round the face from straight up, tilted `tilt` toward the eye.
    // Where a kind's petals end round (`blunt`), the outline stops short of its point.
    const out = handOutline(T.round[0], T.round[1], T.round[2], T.round[3]);
    const petal = (ang, tilt, len, wid, bend, cols, col) => {
      const d = _hdAdd(_hdMul(up, Math.cos(ang)), _hdMul(side, Math.sin(ang)));
      handSheet(B.pig, _hdAdd(o, _hdMul(d, P * 0.06)), _hdAdd(_hdMul(d, Math.cos(tilt)), _hdMul(ax, Math.sin(tilt))), ax, {
        len: len, wid: wid, rows: B.n(T.blunt ? 5 : cols > 4 ? 5 : 4, 2), cols: cols, profile: T.blunt ? (x) => out(x * T.blunt) : out,
        bend: bend, cup: 0.25, col: col, back: () => C.under });
      return d;
    };
    const violet = (x) => handLit(handMix(C.v0, C.v1, x), 0.6);
    // A dark line down every other strip of a petal `cols` strips wide (every third, for finer
    // lines), between two shares of its length.
    const lined = (x, u, cols, run, every) => B.whole() && Math.round((u + 1) * cols / 2) % every === 1 && x > run[0] && x < run[1];
    for (let s = -1; s <= 1; s += 2) {
      petal(s * T.up[0], T.up[1], P * T.up[2], P * T.up[3], [0, -0.5], B.n(2, 1), T.upFoot
        ? (x) => handLit(handMix(C.foot, handMix(C.v0, C.v1, x), Math.min(1, x * T.upFoot)), 0.6) : violet);
      const sc = B.n(T.sideLines ? 9 : 2, 1);
      const d = petal(s * T.side[0], T.side[1], P * T.side[2], P * T.side[3], [0.2, -0.3], sc, (x, u) => {
        const body = handMix(C.foot, handMix(C.v0, C.v1, x), Math.min(1, x * T.fade));
        return handLit(T.sideLines && lined(x, u, sc, T.sideLines, 3) ? handMix(body, C.vein, 0.7) : body, 0.6);
      });
      if (B.whole() && T.beard) {
        // The beard at a side petal's foot.
        handSheet(B.fuzz, _hdAdd(o, _hdAdd(_hdMul(d, P * 0.1), _hdMul(ax, P * 0.03))), _hdUnit(_hdAdd(d, _hdMul(ax, 0.8))), ax, {
          len: P * 0.2, wid: P * 0.24, rows: 1, cols: 1, profile: () => 1, uv: HAND_TUFT, col: () => handLit(C.white, 0.9) });
      }
    }
    // The lowest: white from its foot to its middle, lined with dark from the throat.
    const cols = B.n(T.strips || 12, 2);
    petal(3.1416, 0.2, P * T.low[0], P * T.low[1], [0.3, -0.4], cols, (x, u) => {
      let body = handMix(handMix(C.v0, C.v1, x), C.white, Math.min(1, Math.max(0, 1 - x / T.pale) * 1.7) * (1 - 0.45 * u * u));
      if (T.throat) body = handMix(T.upFoot ? C.foot : C.eye, body, Math.min(1, x / T.throat));
      return handLit(lined(x, u, cols, T.lines, T.strips ? 3 : 2) ? handMix(body, C.vein, 0.85) : body, 0.6);
    });
    // The spur behind, a speck of orange in the throat, and five sepals.
    handLathe(B.pig, o, _hdUnit(_hdAdd(_hdMul(ax, -1), _hdMul(up, 0.25))), handEgg(P * T.spurs[0], P * T.spurs[1], B.n(4, 2), 0.6, 0.7), B.n(5, 3),
              () => handLit(C.spur, 0.5));
    if (!B.whole()) return;
    handLathe(B.pig, _hdAdd(o, _hdMul(ax, P * 0.02)), ax, [[0, P * 0.07], [P * 0.07, P * 0.06], [P * 0.12, 0]], 4, () => handLit(C.eye, 0.3));
    for (let k = 0; k < 5; k++) {
      const ang = k * 1.2566 + 0.63, d = _hdAdd(_hdMul(up, Math.cos(ang)), _hdMul(side, Math.sin(ang)));
      handSheet(B.pig, _hdAdd(o, _hdMul(ax, -P * 0.04)), _hdUnit(_hdAdd(d, _hdMul(ax, -0.45))), ax, {
        len: P * 0.45, wid: P * 0.17, rows: 1, cols: 1, profile: (x) => 1 - 0.85 * x, col: () => handLit(C.calyx, 0.3) });
    }
  }

  // What a flowering stalk carries (`w`): a bare stalk from `foot` along `d0`,
  // nearly straight, that hooks over in its last centimetre.
  function nodding(B, foot, d0, az, len, w, P, rnd) {
    const C = colours();
    const up = handPath(foot, d0, _hdUnit(_hdLerp(d0, [0, 1, 0], 0.4)), len, B.n(4, 2), 1);
    const top = handAlong(up, 1), hook = handPath(top.at, top.dir, w === 'split' ? [0, 1, 0] : handDir(az, -0.6), 0.008, B.n(3, 2), 1);
    handTube(B.pig, up.concat(hook.slice(1)), 0.0005, 3, handLit(C.stalk, 0.2));
    const e = handAlong(hook, 1);
    if (w === 'open') flower(B, e.at, handDir(az + (rnd() - 0.5) * 0.8, (T.face || -0.12) + 0.3 * rnd()), P * (0.9 + 0.2 * rnd()), rnd);
    else if (w === 'split') {
      // The case open on a stalk grown straight: three tan boats, spread level (422054429).
      for (let k = 0; k < 3; k++) {
        const f = handRing(e.dir, k * 2.0944 + az, 1.3);
        handSheet(B.pig, e.at, f.t, f.n, { len: P * 1.1, wid: P * 0.42, rows: B.n(3, 1), cols: B.n(2, 1), profile: handOutline(0.45, 0.5, 1.1, 0.8),
                                           bend: [0, 0.3], cup: 1.0, col: () => handLit(C.husk, 0.3) });
      }
    } else {
      // A bud, violet at its tip; or the seed case, a small green egg. Both nod.
      handLathe(B.pig, e.at, e.dir, handEgg(P * (w === 'bud' ? 0.75 : 0.8), P * (w === 'bud' ? 0.2 : 0.3), B.n(4, 2), 0.85, 0.8),
                B.n(5, 3), (k) => handLit(w === 'bud' ? handMix(C.calyx, C.bud, Math.max(0, k - 0.35) * 1.6) : C.cap, 0.3));
    }
  }

  // `tuft`: the share of its leaves it holds. `what`: what flowering stalk `i` carries.
  const STAGES = {
    leaf:   { tuft: 1 },
    flower: { tuft: 1, what: (i) => (i % 5 === 4 ? 'bud' : 'open') },
    late:   { tuft: 1, what: (i) => (i % 2 ? 'cap' : 'open') },
    seed:   { tuft: 1, what: (i) => (i % 2 ? 'cap' : '') },
    rest:   { tuft: 0.4 },
  };

  // The marsh violet has no stem and makes no tuft: its leaves and flowers
  // come up in threes and fours from knots on a thread that creeps under the
  // moss. The knots are set out over the patch; a flower's stalk is half as
  // long again as a leaf's.
  function patch(B, o, S) {
    const rnd = o.rnd, H = o.H, W = o.W, low = S.tuft < 1;                // in winter what is left lies withered
    const P = Math.max(0.005, Math.min(T.P, H * 0.045)) * B.n(1, 1.4), L = Math.min(T.L, W * 0.1) * B.n(1, 1.25);
    const knots = B.n(T.knots[o.v ? 1 : 0], T.knots[2]);
    let f = 0;
    for (let c = 0; c < knots; c++) {
      const ca = c * 2.39996 + 0.4, cr = W * 0.35 * Math.sqrt((c + 0.3) / knots), cx = Math.cos(ca) * cr, cz = Math.sin(ca) * cr;
      const nl = Math.max(1, Math.round((3 + c % 2) * S.tuft * B.n(1, 0.6)));
      for (let i = 0; i < nl; i++) {
        const az = ca * 3 + i * 2.39996 + rnd() * 0.6, k = (i + 0.5) / nl, el = (low ? 0.35 : 1.3 - 0.5 * k) + (rnd() - 0.5) * 0.2;
        stalked(B, [cx + Math.cos(az) * 0.004, 0.003, cz + Math.sin(az) * 0.004], az, el,
                Math.min(H * 0.42, W * 0.2) * (0.45 + 0.55 * k) * (0.8 + 0.4 * rnd()) * (low ? 0.5 : 1), Math.max(0.1, el - 0.75 - 0.25 * rnd()),
                L * (0.72 + 0.4 * rnd()) * (low ? 0.75 : 1), 0.78 + 0.26 * rnd());
      }
      for (let j = 0; S.what && j < (c % 3 ? 1 : 2); j++) {
        const w = S.what(f++) || 'split';
        const az = ca * 5 + j * 2.6 + rnd() * 0.8, len = Math.min(H * 0.72, W * 0.38) * (0.7 + 0.3 * rnd());
        nodding(B, [cx + Math.cos(az) * 0.005, 0.003, cz + Math.sin(az) * 0.005], handDir(az, 1.38 - 0.25 * rnd()), az, len, w, P, rnd);
      }
    }
  }

  // The Western Canada violet has stems: a few upright ones from a creeping
  // root, a heart on a stalk at each joint, smaller and narrower upward, and
  // the flowers on stalks of their own from the angles of the upper leaves.
  function stems(B, o, S) {
    const rnd = o.rnd, H = o.H, W = o.W, C = colours(), low = S.tuft < 1;
    const P = Math.max(0.006, Math.min(T.P, H * 0.036)) * B.n(1, 1.4), L = Math.min(T.L, H * 0.14, W * 0.14) * B.n(1, 1.2);
    // Broad hearts on long stalks at the ground, round the stems' feet. They are what winter leaves, withered and lying.
    const nb = Math.round(B.n(T.ground[o.v ? 1 : 0], T.ground[2]) * S.tuft);
    for (let i = 0; i < nb; i++) {
      const az = i * 2.39996 + 0.3 + rnd() * 0.5, el = (low ? 0.3 : 0.95) + 0.3 * rnd();
      stalked(B, [Math.cos(az) * W * 0.06, 0.003, Math.sin(az) * W * 0.06], az, el,
              Math.min(H * 0.42, W * 0.42) * (0.6 + 0.4 * rnd()) * (low ? 0.5 : 1), Math.max(0.08, el - 0.7 - 0.2 * rnd()),
              L * 1.4 * (0.8 + 0.3 * rnd()) * (low ? 0.6 : 1), 0.76 + 0.26 * rnd(), T.basal);
    }
    if (low) return;
    const ns = B.n(T.stems[o.v ? 1 : 0], T.stems[2]);
    let f = 0;
    for (let s = 0; s < ns; s++) {
      const az = s * 2.39996 + rnd() * 0.5, out = Math.sqrt((s + 0.5) / ns), d0 = handDir(az, 1.571 - 0.08 - 0.34 * out);
      const pts = handPath([Math.cos(az) * W * 0.15 * out, 0, Math.sin(az) * W * 0.15 * out], d0, _hdUnit(_hdLerp(d0, [0, 1, 0], 0.5)),
                           H * (0.66 + 0.2 * rnd()), B.n(6, 3), 1);
      handTube(B.pig, pts, (k) => 0.0012 - 0.0005 * k, B.n(5, 3), (k) => handLit(handMix(C.stem0, C.stalk, k), 0.15));
      const n = B.n(6, 3);
      for (let j = 0; j < n; j++) {
        const k = j / (n - 1), q = handAlong(pts, 0.2 + 0.8 * Math.pow(k, 0.8)), la = az + 0.8 + j * 2.39996 + (rnd() - 0.5) * 0.5;
        const el = 0.62 - 0.2 * k + 0.2 * rnd();
        stalked(B, q.at, la, el, L * (1.0 - 0.7 * k) * (0.8 + 0.4 * rnd()), el - 0.5 - 0.25 * rnd(),
                L * (1 - 0.34 * k) * (0.88 + 0.24 * rnd()), 0.76 + 0.26 * rnd(),
                Object.assign({}, T.blade, { half: T.blade.half * (1 - 0.16 * k) }));
        if (!S.what || j < n - 2) continue;
        const w = S.what(f++) || 'split', fa = la + 0.6 + (rnd() - 0.5) * 0.6;
        nodding(B, q.at, handDir(fa, 1.0 + 0.3 * rnd()), fa, Math.min(H * 0.12, W * 0.12) * (0.75 + 0.35 * rnd()), w, P, rnd);
      }
    }
  }

  function build(B, o) {
    const rnd = o.rnd, H = o.H, W = o.W, S = STAGES[o.stage] || STAGES.leaf;
    if (T.habit === 'patch') return patch(B, o, S);
    if (T.habit === 'stems') return stems(B, o, S);
    const P = Math.max(0.006, Math.min(0.0085, H * 0.085)) * B.n(1, 1.4), L = Math.min(0.022, W * 0.1) * B.n(1, 1.25);
    const nl = Math.round(B.n(o.v ? 18 : 20, 9) * S.tuft), reach = Math.min(H * 0.6, W * 0.26);
    for (let i = 0; i < nl; i++) {
      // The first leaves stand in the middle on short stalks; the last lie out on long ones.
      // The blade is held flatter than its stalk.
      const az = i * 2.39996 + rnd() * 0.5, k = (i + 0.5) / nl, el = 1.25 - 0.65 * k + (rnd() - 0.5) * 0.2;
      stalked(B, [Math.cos(az) * 0.004, 0.003, Math.sin(az) * 0.004], az, el, reach * (0.35 + 0.65 * k) * (0.8 + 0.4 * rnd()),
              Math.max(0.15, el - 0.45 - 0.25 * rnd()), L * (0.7 + 0.45 * rnd()), 0.78 + 0.26 * rnd());
    }
    if (!S.what) return;
    for (let i = 0; i < B.n(o.v ? 7 : 8, 4); i++) {
      const w = S.what(i);
      if (!w) continue;
      const az = i * 2.39996 + 0.9 + rnd() * 0.5, len = Math.min(H * 0.8, W * 0.36) * (0.65 + 0.35 * rnd());
      nodding(B, [Math.cos(az) * 0.005, 0.003, Math.sin(az) * 0.005], handDir(az, 1.3 - 0.3 * rnd()), az, len, w, P, rnd);
    }
  }

  function stage(p, month) {
    if (typeof diedBack === 'function' && diedBack(p, month)) return 'rest';
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    const ph = handPhase(month, p.bloom_start || 5, p.bloom_end || 6);
    if (ph >= 0 && ph < 0.75) return 'flower';
    if (ph >= 0.75 && ph <= 1) return 'late';
    if (ph > 1 && ph < 2.5) return 'seed';
    // Where the months of its fruit are recorded, the cases last them out.
    const fr = p.fruit_start ? handPhase(month, p.fruit_start, p.fruit_end || p.fruit_start) : -1;
    return fr >= 0 && fr <= 1 ? 'seed' : 'leaf';
  }

  for (const key in KINDS) {
    HAND_MODELS[key] = {
      key: key, variants: 2, leaf: KINDS[key].green, skin: KINDS[key].skin, stage: stage,
      build: (B, o) => { T = KINDS[key]; build(B, o); },
    };
    if (KINDS[key].rises) HAND_MODELS[key].rises = KINDS[key].rises;
  }
  if (typeof module !== 'undefined') module.exports = { stage: stage, STAGES: STAGES };
})();

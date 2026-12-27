// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The alumroots and the bishop's caps, made by hand (V4.60, F369) ─────────
//
// *Heuchera richardsonii* and *Mitella nuda*: two of one family and of one
// habit, a crown of round, lobed leaves on long stalks at the ground and bare
// wands of small flowers above them. One model, two rows (KINDS), built on
// 15j-byhand.js's pen from the photographs the owner picked (iNaturalist
// photo ids).
//
// **Common alumroot.** The owner, on the reference page, 21 December 2026:
// *"The flowers are generally more yellow/green with the tip appearing red.
// The whole thing is not red. Leaves are less pokey and more round."*
//
//   * **the flower** (20073995, 395602527, 398504967): a yellow-green bell
//     seven millimetres long, widest two thirds of the way along and drawn in
//     a little at the mouth, five small blunt lobes round the mouth, the upper
//     ones the longer; five orange-red anthers standing just out of it, which
//     is the red tip the owner names. The bells nod out and down, three to
//     five together on a short side branch, a dozen such branches up the top
//     two fifths of a wand;
//   * **the leaf** (21821448, 25752132, 379879353): round, as wide as long,
//     a narrow notch where the stalk joins; seven shallow round lobes, each
//     with three round teeth; the veins fan from the stalk's end. The kit's
//     leaf has neither notch nor lobes, so this one is drawn here, as the
//     violets' is, round its stalk's end;
//   * **the plant** (83191413, 478232128): a low mound of leaves a quarter of
//     the plant's height; six bare wands from its middle, straight, leaning
//     out a little, the shortest two thirds of the tallest;
//   * **in seed** (83145251): the bells turn up along the wand and stay, tan
//     flushed with pink.
//
// **Bishop's cap.** The owner, on the reference page, 21 December 2026:
// *"Leaf shape could be more accurate, less blocky with more lobes than a
// solid shape. The flower is more delicate and intricate. The picture I
// selected for one flower really shows this well. There is a green centre and
// a gradient on the petal. There are also these hairs that surround the
// flower (pictured in the flower pic) which are quite distinctive."*
//
//   * **the flower** (405150829, the picture the owner names): a flat saucer
//     seven millimetres across. A green disc in its middle, darkest at the
//     centre; five broad round sepals, grey at the foot paling to greenish
//     white at the tip (the gradient: the owner's two clicks are its ends);
//     ten cream anthers round the disc; and between the sepals the five
//     petals, which are the hairs: each a thread with four pairs of side
//     threads, a comb, yellow-green, arching out past the sepals and up;
//   * **the wand** (509011667): a stalk as thin as thread, seven flowers a
//     centimetre apart up its top half, each held out sideways on a short
//     stalk of its own; round green buds at the top;
//   * **the leaf** (21381221, 677189805, 272655457): a round kidney two to
//     four centimetres across, a deep closed notch, its edge in nine or
//     eleven shallow round scallops; held flat, just off the moss;
//   * **the plant** (21381221, 175519268, 305599217): no clump. The leaves
//     come up singly from threads that creep under the moss, so a plant is a
//     loose patch (`patch`) and its wands stand here and there in it;
//   * **in seed** (305599217): each flower becomes an open cup, pale, facing
//     up, holding a few shining black seeds.
//
// **Through the year**, each from the months recorded for it (the alumroot
// flowering June and July; the bishop's cap May and June, in fruit July and
// August): the leaves; the wands coming up in tight buds; flowers below and
// buds above; the last flowers above the first green fruit; fruit. The
// alumroot's wands stand in their capsules until winter and through it, over
// leaves gone flat; the bishop's cap drops its wands after its fruit and
// winters as a few flat leaves.
//
// Estimates, stated (P9): an alumroot's leaves (22) and wands (six; the
// catalogue records four) and the bells of a wand (38, counted from 20073995's
// seven clusters in ten centimetres); a bishop's cap's leaves (64, from
// 21381221's thirty in a foot's width), wands (eight; the catalogue records
// two) and the flowers of a wand (seven); that an alumroot's wands outlast
// the autumn; the width of a petal's threads (a sixth of a millimetre); and
// every colour, read off the photographs by eye and by the owner's clicks.
// The catalogue had the alumroot's flower red until V5.08, and has the
// bishop's cap's white (#f2f2ea); the photographs and the owner say yellow-green with
// a red tip, and grey-green with a green centre, and the models follow those.
// Neither is drawn with the hairs its stalks carry.

(function () {
  // What differs between the two, each read off its own photographs. The leaf
  // (`E`, in blade lengths from where the stalk joins): how far forward of the
  // stalk's end the round blade sits, how wide its notch, its lobes (one leaf
  // in three has `more`), how deep they are cut, the teeth of a lobe and how
  // deep, how far the blade cups, its tip hangs and its lobes ripple; `faint`:
  // its veins hardly show (the shader's raised ones read as pleats on a blade
  // three centimetres wide), a paler line to each lobe is all. `blade`:
  // a blade's width (m, and of the plant's); `leaves`: how many (whole, its
  // other variant, light); `reach`: how far out they stand (of the width);
  // `mound`: how high the middle leaves are held (of the height); `patch`:
  // leaves each on a stalk of its own from the ground, this high (of the
  // height, and m). The wands: how many, how far they lean, how much shorter
  // the shortest (`short`), their thickness foot and tip (m), the share that
  // carries flowers (`span`), the places up it (`nodes`: whole, light) and the
  // flower's size (m, and of the height). `flower`: a bell, three to five to a
  // side branch, or a saucer, one to a place. `stands`: the wands stand dry.
  const KINDS = {
    'heuchera richardsonii': {
      skin: 'pubescent', green: '#568c47', flower: 'bell', stands: true,
      E: { off: 0.17, notch: 0.22, lobes: 7, more: 0, lobe: 0.15, teeth: 3, bite: 0.08, cup: 0.3, droop: 0.22, wave: 0.03 },
      blade: [0.06, 0.135], leaves: [28, 26, 9], reach: 0.26, mound: 0.3, stalk: 0.001,
      wands: [6, 5, 6], lean: 0.2, short: 0.36, thick: [0.0011, 0.0006], span: 0.4, nodes: [12, 5], size: [0.0072, 0.019],
      col: { bell: '#b3c456', foot: '#8aa644', tip: '#a8481f', anther: '#e2552c', bud: '#a3b752', cap0: '#aab85c', cap1: '#c99a78',
             stem0: '#8fa25c', stem1: '#b3bf6c', dry: '#86704c' } },
    'mitella nuda': {
      green: '#62993a', flower: 'saucer',
      E: { off: 0.14, notch: 0.15, lobes: 9, more: 2, lobe: 0.13, teeth: 0, bite: 0, cup: 0.2, droop: 0.12, wave: 0.006, faint: 1 },
      blade: [0.032, 0.07], leaves: [84, 78, 24], reach: 0.42, patch: [0.2, 0.03], stalk: 0.0005,
      wands: [8, 7, 5], lean: 0.12, short: 0.28, thick: [0.00045, 0.0003], span: 0.55, nodes: [7, 3], size: [0.0072, 0.048],
      col: { sep0: '#8d8679', sep1: '#b6c6ad', back: '#aab88e', disc: '#5d6a0c', rim: '#8c9a3a', thread: '#a9bd4e', anther: '#ece4bc',
             bud: '#93a860', cap0: '#b5c28a', cap1: '#dde4c2', seed: '#17140f', stem0: '#6f7a3e', stem1: '#93a35a', dry: '#86704c' } },
  };
  let T = KINDS['heuchera richardsonii'];      // the kind being built
  function colours() {
    if (!T.C) { T.C = {}; for (const k in T.col) T.C[k] = handRgb(T.col[k]); }
    return T.C;
  }

  // How far a blade's edge is from where its stalk joins, by the angle from
  // its tip (in blade lengths): a circle set forward of the stalk's end, a
  // narrow notch straight back, round lobes with a sharp fold between them
  // and round teeth on each. `plain`: the circle and the notch alone (inside
  // the blade, and far off).
  function edge(th, E, lobes, plain) {
    const a = Math.abs(th), s = Math.sin(a);
    const r = (E.off * Math.cos(a) + Math.sqrt(0.25 - E.off * E.off * s * s)) * (1 - Math.exp(-Math.pow((3.1416 - a) / E.notch, 2)));
    if (plain) return r;
    return r * (1 - E.lobe * (1 - Math.pow(Math.abs(Math.cos(a * lobes / 2)), 0.7)))
             * (1 - E.bite * (1 - Math.abs(Math.cos(a * lobes * E.teeth / 2))));
  }
  // The blade, `L` across, from `at` (where its stalk ends) heading `dir`,
  // its face to `up`: a fan round the stalk's end. The leaf shader draws a
  // vein to each lobe: its lines run where the first number it is handed is
  // 0.2, 0.6 and 1, and that number is here the angle round the stalk's end.
  function blade(B, at, dir, up, L, shade, lobes) {
    const E = T.E, part = B.leaf, side = _hdUnit(_hdCross(up, dir)), whole = B.whole();
    const n = whole ? lobes * (E.teeth ? 4 * E.teeth : 6) : 10, rings = whole ? [0.3, 1] : [1], base = part.pos.length / 3;
    const put = (th, share) => {
      const r = edge(th, E, lobes, !whole || share < 1) * share, a = r * Math.cos(th), b = r * Math.sin(th);
      const lift = E.cup * r * r - E.droop * Math.max(0, a) * Math.max(0, a) - (whole ? E.wave * r * r * Math.cos(th * lobes) : 0);
      const p = _hdAdd(at, _hdAdd(_hdMul(dir, a * L), _hdAdd(_hdMul(side, b * L), _hdMul(up, lift * L))));
      const x = Math.abs(th) * lobes / 6.2832, v = shade * (0.86 + 0.2 * r) * (E.faint ? 0.97 + 0.07 * Math.pow(Math.abs(Math.cos(Math.PI * x)), 6) : 1);
      p[1] = Math.max(0.002, p[1]);
      _hdVert(part, p, [v * 0.97, v, v * 0.9], E.faint ? 9 : Math.sign(th) * Math.min(1.45, x < 1 ? 0.2 * x : 0.4 * x - 0.2), 2 + Math.min(1, r / 0.67));
    };
    put(0, 0);
    for (const share of rings) for (let k = 0; k <= n; k++) put(-3.1416 + 6.2832 * k / n, share);
    for (let k = 0; k < n; k++) {
      const i0 = base + 1 + k;
      part.idx.push(base, i0, i0 + 1);
      if (rings.length > 1) part.idx.push(i0, i0 + n + 1, i0 + 1, i0 + 1, i0 + n + 1, i0 + n + 2);
    }
  }
  // A leaf: its stalk from `foot`, arching to where the blade starts (`to`);
  // the blade heads `az` round the plant, held `be` above level.
  function leafOn(B, foot, to, az, be, L, shade, lobes, rnd) {
    const mid = _hdLerp(foot, to, 0.5), n = B.n(6, 2), pts = [];
    mid[1] += _hdLen(_hdSub(to, foot)) * 0.14;
    for (let i = 0; i <= n; i++) pts.push(_hdLerp(_hdLerp(foot, mid, i / n), _hdLerp(mid, to, i / n), i / n));
    handTube(B.leaf, pts, T.stalk * B.n(1, 1.5), B.n(4, 3), [shade * 0.8, shade * 0.84, shade * 0.7]);
    const dir = handDir(az, be);
    blade(B, to, dir, _hdTurn(handDir(az, be + 1.571), dir, (rnd() - 0.5) * 0.5), L, shade, lobes);
  }

  // The alumroot's bell from `o`, opening along `ax`, `P` long: yellow-green,
  // its lobes touched with rust, its orange-red anthers just out of the mouth.
  function bell(B, o, ax, P, rnd) {
    const C = colours(), spin = rnd() * 6.283;
    handLathe(B.pig, o, ax, [[0, P * 0.07], [P * 0.14, P * 0.2], [P * 0.4, P * 0.29], [P * 0.66, P * 0.32], [P * 0.84, P * 0.28]], B.n(7, 4),
              (k) => handLit(k < 0.4 ? handMix(C.foot, C.bell, k * 2.5) : C.bell, 0.3));
    if (!B.whole()) return;
    const mouth = _hdAdd(o, _hdMul(ax, P * 0.84));
    for (let k = 0; k < 5; k++) {
      // The lobes on the upper side of the mouth are the longer: the bell is cut aslant.
      const f = handRing(ax, spin + k * 1.2566, 0.3), high = 0.5 + 0.5 * f.r[1];
      handSheet(B.pig, _hdAdd(mouth, _hdMul(f.r, P * 0.27)), f.t, f.n, {
        len: P * (0.18 + 0.18 * high), wid: P * 0.32, rows: 2, cols: 1, profile: (x) => 1 - 0.55 * x * x, bend: [0, 0.3],
        col: (x) => handLit(handMix(C.bell, C.tip, 0.7 * x * x), 0.3) });
      const g = handRing(ax, spin + k * 1.2566 + 0.63, 0.2);
      handLathe(B.pig, _hdAdd(mouth, _hdAdd(_hdMul(g.r, P * 0.16), _hdMul(ax, P * 0.2))), g.t, [[0, P * 0.07], [P * 0.2, 0]], 3,
                () => handLit(C.anther, 0.3));
    }
  }

  // The bishop's cap's flower at `o`, facing `ax`, `F` across its sepals.
  function saucer(B, o, ax, F, rnd) {
    const C = colours(), spin = rnd() * 6.283, c = _hdAdd(o, _hdMul(ax, F * 0.085));
    // The green disc: a shallow saucer, darkest in its middle, a pale knob at the very centre.
    handLathe(B.pig, o, ax, [[0, F * 0.03], [F * 0.06, F * 0.16], [F * 0.09, F * 0.27], [F * 0.085, F * 0.2], [F * 0.075, F * 0.13], [F * 0.07, F * 0.05],
                             [F * 0.095, 0]], B.n(7, 4), (k) => handLit(k < 0.3 ? C.back : k < 0.6 || k > 0.9 ? C.rim : C.disc, 0.2));
    for (let k = 0; k < 5; k++) {
      // A sepal: broad and round, grey at its foot, greenish white at its tip.
      const f = handRing(ax, spin + k * 1.2566, 1.42);
      handSheet(B.pig, _hdAdd(c, _hdMul(f.r, F * 0.235)), f.t, f.n, {
        len: F * 0.27, wid: F * 0.33, rows: B.n(3, 1), cols: B.n(2, 1), profile: (x) => handOutline(0.4, 0.8, 0.5, 1)(x * 0.9),
        bend: [0.1, -0.4], cup: 0.3, col: (x) => handLit(handMix(C.sep0, C.sep1, Math.pow(x, 0.8)), 0.75), back: () => C.back });
    }
    if (!B.whole()) return;
    for (let k = 0; k < 10; k++) {
      const r = handRing(ax, spin + k * 0.6283, 1.571).t;
      handLathe(B.pig, _hdAdd(c, _hdMul(r, F * (k % 2 ? 0.24 : 0.19))), ax, [[0, F * 0.026], [F * 0.055, 0]], 3, () => handLit(C.anther, 0.3));
    }
    for (let k = 0; k < 5; k++) {
      // A petal, which is the hair round the flower: a thread out between two
      // sepals, and four pairs of side threads off it, each along its own
      // ring round the flower, so the five together are a cage of arcs.
      const r = handRing(ax, spin + (k + 0.5) * 1.2566, 1.571).t, side = _hdCross(r, ax);
      const rib = handPath(_hdAdd(c, _hdMul(r, F * 0.26)), _hdUnit(_hdAdd(r, _hdMul(ax, -0.1))), _hdUnit(_hdAdd(r, _hdMul(ax, 0.45))), F * 0.5, 3, 1.3);
      handTube(B.pig, rib, F * 0.015, 3, handLit(C.thread, 0.4));
      for (let j = 0; j < 4; j++) {
        const q = handAlong(rib, 0.14 + 0.24 * j), l = F * (0.36 - 0.05 * j), far = 0.33 + 0.12 * j, turn = l / F / far / 2;
        for (let s = -1; s <= 1; s += 2) {
          const d = _hdUnit(_hdAdd(_hdAdd(_hdMul(side, s * Math.cos(turn)), _hdMul(r, -Math.sin(turn))), _hdMul(ax, 0.12)));
          handTube(B.pig, [q.at, _hdAdd(q.at, _hdMul(d, l))], F * 0.0125, 3, handLit(C.thread, 0.4));
        }
      }
    }
  }
  // Its fruit: the open cup, facing up, a few shining black seeds in it.
  function cup(B, o, ax, F, ripe) {
    const C = colours(), body = ripe ? C.cap1 : C.cap0;
    handLathe(B.pig, o, ax, [[0, F * 0.03], [F * 0.06, F * 0.16], [F * 0.15, F * 0.25], [F * 0.2, F * 0.27]], B.n(7, 4), () => handLit(body, 0.4));
    for (let k = 0; ripe && B.whole() && k < 6; k++) {
      const r = handRing(ax, k * 2.39996, 1.571).t;
      handLathe(B.pig, _hdAdd(o, _hdAdd(_hdMul(ax, F * 0.09), _hdMul(r, F * 0.1 * Math.sqrt(k / 5)))), ax, handEgg(F * 0.11, F * 0.045, 2, 1, 0.8), 4,
                () => handLit(C.seed, 0.05));
    }
  }

  // By stage: the share of its leaves it holds, whether they lie flat, how
  // tall its wands stand (of their full height), and what stands at a place
  // `frac` of the way up a wand's flowering part (wand `i`, place `j`).
  const STAGES = {
    leaf:   { leaves: 1 },
    budded: { leaves: 1, tall: 0.6, what: () => 'bud' },
    flower: { leaves: 1, tall: 1, what: (frac) => (frac > 0.74 ? 'bud' : 'open') },
    late:   { leaves: 1, tall: 1, what: (frac) => (frac < 0.45 ? 'cap0' : 'open') },
    seed:   { leaves: 1, tall: 1, what: () => 'cap1' },
    dry:    { leaves: 0.45, lie: 1, tall: 1, what: (frac, i, j) => ((i + j) % 3 ? 'dry' : '') },
  };

  // One thing at the end of its stalk `pe` (which came along `g`), on a wand
  // heading `up` there; `out` is the level way out from the wand.
  function hang(B, what, pe, g, up, out, P, rnd) {
    const C = colours();
    if (T.flower === 'saucer') {
      if (what === 'open') saucer(B, pe, _hdUnit(_hdAdd(out, [0, 0.25 + 0.3 * rnd(), 0])), P * (0.9 + 0.2 * rnd()), rnd);
      else if (what === 'bud') handLathe(B.pig, pe, g, handEgg(P * 0.42, P * 0.2, B.n(3, 2), 0.9, 0.7), B.n(6, 4), (k) => handLit(handMix(C.bud, C.sep1, k * k * 0.6), 0.3));
      else cup(B, pe, _hdUnit(_hdAdd(_hdMul(out, 0.45), [0, 1, 0])), P * (what === 'cap0' ? 0.75 : 0.95), what !== 'cap0');
      return;
    }
    if (what === 'open') bell(B, pe, _hdUnit(_hdAdd(_hdAdd(_hdMul(g, 0.5), _hdMul(out, 0.6)), [0, -0.5 - 0.45 * rnd(), 0])), P * (0.9 + 0.2 * rnd()), rnd);
    else if (what === 'bud') handLathe(B.pig, pe, g, handEgg(P * 0.55, P * 0.22, B.n(3, 2), 0.8, 0.8), B.n(5, 4), (k) => handLit(handMix(C.foot, C.bud, k), 0.3));
    else {
      // The capsule in its bell, turned up along the wand; two short beaks at its tip.
      const ax = _hdUnit(_hdAdd(_hdMul(g, 0.45), up)), body = what === 'cap0' ? C.cap0 : what === 'cap1' ? C.cap1 : C.dry;
      handLathe(B.pig, pe, ax, handEgg(P * 1.1, P * 0.34, B.n(4, 2), 0.8, 0.7), B.n(6, 4), (k) => handLit(handMix(body, C.tip, what === 'cap0' ? 0 : 0.25 * k), 0.3));
      for (let s = -1; B.whole() && s <= 1; s += 2) {
        const f = handRing(ax, s * 1.571 + 1, 0.35);
        handSheet(B.pig, _hdAdd(pe, _hdMul(ax, P * 1.0)), f.t, f.n, { len: P * 0.28, wid: P * 0.1, rows: 1, cols: 1, profile: (x) => 1 - 0.9 * x,
                                                                   col: () => handLit(handMix(body, C.tip, 0.4), 0.3) });
      }
    }
  }

  // A wand along `pts`: bare below, and up its last `span` a thing at each
  // place: for the alumroot a short side branch and its few bells, for the
  // bishop's cap one flower held out on a stalk of its own.
  function wand(B, pts, S, i, P, rnd, dry) {
    const C = colours(), nodes = B.n(T.nodes[0], T.nodes[1]), bells = T.flower === 'bell';
    const sc = (k) => handLit(dry ? C.dry : handMix(C.stem0, C.stem1, k), 0.15);
    handTube(B.pig, pts, (k) => T.thick[0] + (T.thick[1] - T.thick[0]) * k, B.n(5, 3), sc);
    if (!B.whole()) {
      // The light plant is the shadow: a bead at each place, on this side of
      // the wand and on that (one spindle for them all fell as a dark leaf).
      for (let j = 0; j < nodes; j++) {
        const frac = (j + 0.5) / nodes, q = handAlong(pts, 1 - T.span + T.span * frac), wide = P * (bells ? 1 - 0.5 * frac : 0.42);
        const at = _hdAdd(q.at, _hdMul(handRing(q.dir, j * 2.39996 + i, 1.571).t, wide * 0.8));
        handLathe(B.pig, at, q.dir, [[-wide, 0], [0, wide], [wide, 0]], 3, () => handLit(dry ? C.dry : bells ? C.bell : C.sep1, 0.3));
      }
      return;
    }
    for (let j = 0; j <= nodes; j++) {
      const frac = Math.min(1, (j + 0.5) / nodes), q = handAlong(pts, 1 - T.span + T.span * frac), what = S.what(frac, i, j);
      if (!what) continue;
      const f = handRing(q.dir, j * 2.39996 + i, j === nodes ? 0.1 : bells ? 0.85 : 1.15), out = _hdUnit([f.r[0], 0, f.r[2]]);
      if (!bells || j === nodes) {
        // One flower on its own short stalk (and the one that ends an alumroot's wand).
        const sp = handPath(q.at, f.t, _hdUnit(_hdAdd(out, [0, 0.3, 0])), P * (bells ? 0.3 : 0.5 + 0.3 * rnd()), 2, 1);
        handTube(B.pig, sp, T.thick[1] * 0.6, 3, sc(1));
        hang(B, what, sp[2], _hdUnit(_hdSub(sp[2], sp[1])), q.dir, out, P, rnd);
        continue;
      }
      const end = _hdAdd(q.at, _hdMul(f.t, P * (1.5 - 0.8 * frac) * (0.8 + 0.4 * rnd()))), many = frac < 0.34 ? 5 : frac < 0.75 ? 4 : 2;
      handTube(B.pig, [q.at, end], 0.0003, 3, sc(1));
      for (let u = 0; u < many; u++) {
        const g = handRing(f.t, u * 6.2832 / many + rnd() * 2, 0.75 + 0.3 * rnd()).t, pe = _hdAdd(end, _hdMul(g, P * (0.42 + 0.34 * rnd())));
        handTube(B.pig, [end, pe], 0.0002, 3, sc(1));
        hang(B, what, pe, g, q.dir, _hdUnit([pe[0] - q.at[0], 0, pe[2] - q.at[2]]), P, rnd);
      }
    }
  }

  function build(B, o) {
    const rnd = o.rnd, H = o.H, W = o.W, S = STAGES[o.stage] || STAGES.leaf, E = T.E;
    const P = Math.min(T.size[0], H * T.size[1]) * B.n(1, 1.3), lie = S.lie || 0;
    // The leaves, set out by where their blades are, in a sunflower's order: from one crown for
    // the alumroot (a mound, highest in its middle), each from its own foot for the bishop's cap.
    const nl = Math.max(3, Math.round(B.n(T.leaves[o.v ? 1 : 0], T.leaves[2]) * S.leaves));
    for (let i = 0; i < nl; i++) {
      const az = i * 2.39996 + rnd() * 0.5, rr = Math.sqrt((i + 0.5) / nl), shade = 0.78 + 0.26 * rnd();
      const L = Math.min(T.blade[0], W * T.blade[1]) * (0.7 + 0.42 * rnd()) * B.n(1, 1.3) * (lie ? 0.8 : 1);
      const lobes = E.lobes + (E.more && i % 3 === 0 ? E.more : 0);
      const c = [Math.cos(az) * W * T.reach * rr, 0, Math.sin(az) * W * T.reach * rr];
      if (T.patch) {
        const hy = Math.min(H * T.patch[0], T.patch[1]) * (0.5 + 0.5 * rnd()) * (lie ? 0.3 : 1), la = rnd() * 6.283;
        leafOn(B, [c[0] - Math.cos(la) * hy * 0.7, 0.003, c[2] - Math.sin(la) * hy * 0.7], [c[0], hy + 0.004, c[2]], la, (rnd() - 0.5) * 0.3,
               L, shade, lobes, rnd);
      } else {
        const hy = Math.min(H * T.mound, W * 0.3) * (1 - 0.6 * rr * rr) * (0.8 + 0.35 * rnd()) * (lie ? 0.15 : 1);
        leafOn(B, [Math.cos(az) * 0.006, 0.003, Math.sin(az) * 0.006], [c[0], hy + 0.006, c[2]], az,
               lie ? -0.05 : 0.45 - 0.55 * rr + (rnd() - 0.5) * 0.3, L, shade, lobes, rnd);
      }
    }
    if (!S.what || (lie && !T.stands)) return;
    const dry = !!lie, nw = Math.max(1, Math.round(B.n(T.wands[o.v ? 1 : 0], T.wands[2]) * (dry ? 0.7 : 1)));
    for (let i = 0; i < nw; i++) {
      // The first wand stands in the middle and is the tallest.
      const az = i * 2.39996 + 1 + rnd() * 0.5, out = Math.sqrt(i / nw), far = T.patch ? W * 0.34 * out : 0.008 * out;
      const d0 = handDir(az, 1.571 - 0.03 - T.lean * (T.patch ? 0.5 + rnd() : out));
      const tall = H * (1 - T.short * (i / Math.max(1, nw - 1))) * (0.97 + 0.05 * rnd()) * S.tall;
      wand(B, handPath([Math.cos(az) * far, 0, Math.sin(az) * far], d0, _hdUnit(_hdLerp(d0, [0, 1, 0], 0.6)), tall, B.n(7, 3), 1),
           S, i, P, rnd, dry);
    }
  }

  function stage(p, month) {
    if (typeof diedBack === 'function' && diedBack(p, month)) return 'dry';
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    const ph = handPhase(month, p.bloom_start || 6, p.bloom_end || 7);
    if (ph < -1.5) return 'leaf';
    if (ph < 0) return 'budded';
    if (ph < 0.75) return 'flower';
    if (ph <= 1) return 'late';
    // In fruit for the months recorded for it (the bishop's cap); where none
    // are, until it dies back (the alumroot's wands stand in their capsules).
    if (!p.fruit_start) return 'seed';
    const fr = handPhase(month, p.fruit_start, p.fruit_end || p.fruit_start);
    return fr >= 0 && fr <= 1 ? 'seed' : 'leaf';
  }

  for (const key in KINDS) {
    HAND_MODELS[key] = {
      key: key, variants: 2, leaf: KINDS[key].green, skin: KINDS[key].skin, stage: stage,
      build: (B, o) => { T = KINDS[key]; build(B, o); },
    };
  }
  if (typeof module !== 'undefined') module.exports = { stage: stage, STAGES: STAGES };
})();

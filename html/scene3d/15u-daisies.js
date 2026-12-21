// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── Two large daisies, made by hand (V4.51, F369) ───────────────────────────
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
// **Through the year**, each from the months recorded for it: the leaves;
// buds; the heads opening over weeks, so buds, open heads and spent ones
// stand together; seed; the dry stems holding their heads through the winter.
//
// Estimates, stated (P9): the stems (the catalogue's: five and eight), the
// florets drawn on a disc (40 of several hundred), how far a ray droops, and
// every colour here, read off the photographs by eye and by the owner's
// clicks: the catalogue's orange for the blanketflower is the garden form's.

(function () {
  // `ray`: its length (m), its width as a share of that, where it is widest,
  // how blunt its end, its teeth. `disc`: radius (m) and how far it domes.
  // `leaves`: nodes (whole, light), from and to up the stem, leaves a node,
  // a leaf's length as a share of the height, its width as a share of that.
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
      leaves: { n: [3, 2], from: 0.1, to: 0.5, per: 1, len: 0.11, wide: 0.2, teeth: 2 }, basal: 9, seed: '#b9b5a8', fuzzy: true },
  };
  let T = KINDS['helianthus pauciflorus'];
  function colours() {
    if (!T.C) {
      T.C = { ray0: handRgb(T.ray0), ray1: handRgb(T.ray1), foot: T.foot ? handRgb(T.foot) : null,
              disc0: handRgb(T.disc0), disc1: handRgb(T.disc1), cup: handRgb(T.cup), ball: handRgb(T.ball),
              stemA: handRgb(T.stemA), stemB: handRgb(T.stemB), seed: handRgb(T.seed), dry: handRgb('#5c4a3c'),
              spent: handRgb('#b08a3a'), hair: handRgb('#eeeee6') };
    }
    return T.C;
  }

  // A head at `o` facing `ax`. `state`: 'bud', 'open', 'spent' (the rays
  // shrivelled and hanging) or 'seed'. `old` 0 to 1: how much of the disc has
  // opened and darkened.
  function head(B, o, ax, state, old, dry, rnd) {
    const C = colours(), R = T.disc.rad * B.n(1, 1.15), whole = B.whole();
    if (state === 'bud') {
      // A ball of scales, the rays' colour showing at its tip.
      handLathe(B.pig, o, ax, handEgg(R * 1.9, R * 0.95, B.n(5, 3), 0.8, 0.7), B.n(8, 5),
                (k, an) => handLit(dry ? C.dry : handMix(C.ball, C.ray0, Math.max(0, k - 0.75) * 3)
                  .map((v) => v * (0.85 + 0.15 * Math.sin(an * 5 + k * 14))), 0.2));
      return;
    }
    // The cup: a row of bracts under the head, turned back on the blanketflower.
    const nb = B.n(12, 6);
    for (let j = 0; j < nb; j++) {
      const f = handRing(ax, j / nb * 6.2832, T.fuzzy ? 2.0 : 1.25);
      handSheet(B.pig, o, f.t, f.n, { len: R * (T.fuzzy ? 1.3 : 1.15), wid: R * (T.fuzzy ? 0.3 : 0.6), rows: B.n(2, 1), cols: 1,
                                      profile: handOutline(0.4, 0.7, T.fuzzy ? 1.3 : 0.7, 1), bend: [0, T.fuzzy ? -0.5 : 0.5],
                                      col: (x) => handLit(dry ? C.dry : handMix(C.cup, C.disc1, T.fuzzy ? 0 : 0.35 * x), 0.3) });
    }
    const seed = state === 'seed', spent = state === 'spent', top = _hdAdd(o, _hdMul(ax, R * 0.15));
    // The disc: a dome of florets, opening from the rim.
    const dome = R * T.disc.dome * (seed || spent ? 1.25 : 1), rr = R * (seed && T.fuzzy ? 1.15 : 1);
    handLathe(B.pig, top, ax, [[0, rr], [dome * 0.45, rr * 0.9], [dome * 0.85, rr * 0.5], [dome, 0]], B.n(10, 6), (k) => {
      if (dry) return handLit(C.dry, 0.15);
      if (seed) return handLit(C.seed, 0.2);
      // Rim to middle: open florets, then those still shut.
      return handLit(handMix(C.disc0, C.disc1, Math.min(1, Math.max(0, (k - old * 0.8) * 3))), 0.2);
    });
    if (whole) {
      for (let i = 0; i < 40; i++) {
        const k = Math.sqrt((i + 0.5) / 40), d = handRing(ax, i * 2.39996, 1.45 * k).t;
        const at = _hdAdd(top, _hdAdd(_hdMul(handRing(ax, i * 2.39996, 1.571).t, rr * 0.92 * k), _hdMul(ax, dome * (1 - k * k) * 0.95)));
        if (seed && T.fuzzy) {
          handSheet(B.fuzz, at, d, _hdPerp(d), { len: R * 0.55, wid: R * 0.5, rows: 1, cols: 1, profile: () => 1, uv: HAND_TUFT,
                                                 col: () => handLit(dry ? C.dry : C.seed, 0.9) });
        } else {
          const open = !seed && (1 - k) < old;
          handLathe(B.pig, at, d, [[0, R * 0.07], [R * 0.12, R * 0.075], [R * (open ? 0.24 : 0.17), 0]], 3,
                    () => handLit(dry ? C.dry : seed ? C.seed : open ? C.disc0 : C.disc1, 0.25));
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
        len: len, wid: len * Y.wide * B.n(1, 1.3) * (spent ? 0.6 : 1), rows: B.n(5, 2), cols: B.n(2, 1),
        // A wedge that ends square, for its teeth; else an oval drawn to its point.
        profile: Y.teeth && !spent ? (x) => 0.3 + 0.7 * Math.pow(x, 0.8) : handOutline(Y.peak, 0.32, Y.tip, 1),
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
    const leaf = (len, k) => ({ len: len, wid: len * L.wide * B.n(1, 1.3), stalk: len * 0.08, peak: 0.36, foot: 0.3, tip: 1.3,
                                teeth: L.teeth, rise: 0.2, droop: 0.2 + 0.3 * rnd(), fold: 0.35,
                                shade: (0.8 + 0.25 * rnd()) * (0.8 + 0.2 * k), rows: 6, cols: 2 });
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
      const len = H * (T.fuzzy ? 0.72 + 0.26 * rnd() : 0.82 + 0.17 * rnd());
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
                             leaf: (k) => leaf(Math.min(0.15, H * L.len) * (1 - 0.4 * k) * (0.9 + 0.2 * rnd()), k) }, rnd);
      }
      const top = handAlong(pts, 1);
      put(top.at, _hdUnit(_hdLerp(top.dir, handDir(az, 0.6), 0.25)));
      // The sunflower: one stem in three carries a second head, from its top pair of leaves.
      if (!T.fuzzy && mix && i % 3 === 1) {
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

// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── Evening primrose, made by hand (V4.51, F369) ────────────────────────────
//
// *Oenothera biennis*. The owner, on the reference page, 21 December 2026:
// *"The flowers appear as a series of buds in a cluster that open from the
// bottom"*; habit, place, petals, count, cluster and leaves all ticked.
//
// Built on 15j-byhand.js's pen, from the photographs the owner picked
// (iNaturalist photo ids):
//
//   * **the spire** (149646914, 298191576, 23120525): the top of the stem is
//     a crowd of upright pointed green buds among narrow leaves. A few
//     flowers are open at a time, at the foot of the buds; under them
//     yesterday's hang shut and orange, and under those the seed cases stand
//     against the stem;
//   * **the flower** (18474153, 269283243, 51364334): four broad lemon-yellow
//     petals, each as wide as long with a shallow notch, overlapping into a
//     bowl 4 cm across, on a slender tube; four narrow sepals turned straight
//     back down it; eight stamens, and a green style ending in a cross;
//   * **the plant** (203609342, 675542473, 107211885): one stout stem, red
//     below, crowded with lance leaves that have a pale midrib, with a few
//     branches from its middle doing the same;
//   * **in seed** (648709796, 103173590, 475908975): the cases turn tan,
//     split at the top into four points that flare, and stand all winter.
//
// **Through the year**, from the months recorded for it (flowering July to
// September, in seed to October): the leafy stem; the crowd of buds in June;
// the first flowers; flowers above seed cases; the cases; the tan stalk
// through the winter.
//
// Estimates, stated (P9): the stems (two, the catalogue's, each with two
// branches), the flowers open on a spire at once (three), the leaves drawn
// up a stem (40), and every colour here, read off the photographs by eye
// and by the owner's clicks. It lives two years, the first as a rosette; the
// catalogue plants it grown, and so is it drawn.

(function () {
  let K = null;
  function colours() {
    if (!K) {
      K = { pet0: handRgb('#e9d84a'), pet1: handRgb('#f1da16'), spent: handRgb('#d99a2a'), tube: handRgb('#b9c25a'),
            sepal: handRgb('#93a85a'), bud0: handRgb('#7f9a50'), bud1: handRgb('#a8b060'), anther: handRgb('#f0dc5a'),
            style: handRgb('#b4c24a'), case0: handRgb('#7c9650'), case1: handRgb('#b39468'), dry: handRgb('#8a6f50'),
            stem0: handRgb('#8a5450'), stem1: handRgb('#83995a') };
    }
    return K;
  }

  // An open flower: `o` where its tube leaves the stem, `d` the way the tube runs.
  function flower(B, o, d, up, P, rnd) {
    const C = colours();
    const tube = handPath(o, d, _hdUnit(_hdLerp(d, up, 0.3)), P * 1.5, B.n(3, 2), 1);
    handTube(B.pig, tube, P * 0.05, B.n(4, 3), handLit(C.tube, 0.3));
    const end = handAlong(tube, 1), ax = end.dir, spin = rnd() * 6.283;
    for (let k = 0; k < 4; k++) {
      const f = handRing(ax, spin + k * 1.571, 1.0 + 0.15 * rnd());
      handSheet(B.pig, end.at, f.t, f.n, {
        len: P, wid: P * 1.12, rows: B.n(5, 2), cols: B.n(3, 1), profile: handOutline(0.74, 0.18, 0.32, 1.4),
        bend: [0, 0.35], cup: 0.4, wave: { amp: 0.07, k: 1, ph: k * 2 },
        col: (x, u) => handLit(handMix(C.pet0, C.pet1, Math.min(1, 0.2 + x)).map((v) => v * (1 - 0.05 * Math.abs(u) * (1 - x))), 0.8) });
      // The sepals: turned straight back down the tube.
      const g = handRing(ax, spin + k * 1.571 + 0.785, 2.75);
      handSheet(B.pig, end.at, g.t, g.n, { len: P * 0.9, wid: P * 0.13, rows: B.n(2, 1), cols: 1, profile: handOutline(0.3, 0.7, 1.3, 1),
                                           col: () => handLit(C.sepal, 0.4) });
    }
    if (!B.whole()) return;
    for (let i = 0; i < 8; i++) {
      const s = handRing(ax, i * 0.785 + spin, 0.45 + 0.15 * rnd());
      const e = handSheet(B.pig, end.at, s.t, s.n, { len: P * 0.6, wid: P * 0.025, rows: 1, cols: 1, profile: () => 1,
                                                     col: () => handLit(C.anther, 0.5) });
      handLathe(B.pig, e.at, _hdTurn(e.dir, e.up, 1.2), [[0, 0], [P * 0.12, P * 0.035], [P * 0.24, 0]], 3, () => handLit(C.anther, 0.4));
    }
    const top = _hdAdd(end.at, _hdMul(ax, P * 0.75));
    handTube(B.pig, [end.at, top], P * 0.02, 3, handLit(C.style, 0.4));
    for (let i = 0; i < 4; i++) {
      const s = handRing(ax, i * 1.571, 1.3);
      handSheet(B.pig, top, s.t, s.n, { len: P * 0.22, wid: P * 0.05, rows: 1, cols: 1, profile: () => 1, col: () => handLit(C.style, 0.4) });
    }
  }

  // What stands on the spire from its foot (0) to its tip (1): seed cases to
  // `cases`, yesterday's flowers to `shut`, open ones to `open`, buds above.
  const STAGES = {
    leaf:   null,
    budded: { cases: 0, shut: 0, open: 0, ripe: 0 },
    flower: { cases: 0.1, shut: 0.18, open: 0.34, ripe: 0 },
    full:   { cases: 0.5, shut: 0.57, open: 0.72, ripe: 0 },
    late:   { cases: 0.72, shut: 0.78, open: 0.86, ripe: 0.5 },
    seed:   { cases: 1, shut: 1, open: 1, ripe: 1 },
    dry:    { cases: 1, shut: 1, open: 1, ripe: 1 },
  };

  // One stem and its spire.
  function stem(B, c0, d0, len, S, dry, twigs, rnd, H) {
    const C = colours(), P = 0.02;
    const pts = handPath(c0, d0, _hdUnit(_hdLerp(d0, [0, 1, 0], 0.75)), len, B.n(8, 4), 1);
    handTube(B.pig, pts, (k) => Math.max(0.0016, len * 0.0036) * (1 - 0.55 * k), B.n(6, 3), (k) => {
      const c = dry ? C.dry : handMix(C.stem0, C.stem1, Math.min(1, k * 1.6)), v = 0.66 + 0.34 * Math.min(1, k * 4);
      return [c[0] * v, c[1] * v, c[2] * v, 0.1];
    });
    const foot = S ? 0.62 : 0.96;
    if (!dry) {
      handLeaves(B, pts, { n: B.n(Math.round(40 * len / H), Math.round(18 * len / H)), from: 0.04, to: S ? 0.97 : foot,
                           lean: (k) => 1.15 - 0.45 * k, leaf: (k) => {
        const l = Math.min(0.13, H * 0.085) * (k > foot ? 0.35 : 0.5 + 0.5 * Math.sin(Math.PI * Math.min(1, 0.2 + k * 1.1))) * (0.85 + 0.3 * rnd());
        return { len: l, wid: l * 0.2 * B.n(1, 1.7), stalk: 0, peak: 0.42, foot: 0.3, tip: 1.5, rise: 0.15, droop: 0.4 + 0.4 * rnd(),
                 fold: 0.3, shade: 0.8 + 0.25 * rnd(), rows: 5, cols: 2 };
      } }, rnd);
    }
    if (S) {
      const n = B.n(Math.max(8, Math.round(34 * len / H)), Math.max(5, Math.round(14 * len / H)));
      for (let j = 0; j < n; j++) {
        const t = (j + 0.5) / n, q = handAlong(pts, foot + (1 - foot) * t * 0.99), az = j * 2.39996;
        if (t < S.cases) {
          // A seed case, standing against the stem; ripe, tan and split into four points.
          const ripe = dry || S.ripe > t / Math.max(0.01, S.cases) * 0.9;
          const f = handRing(q.dir, az, 0.32), c = dry ? C.dry : ripe ? C.case1 : C.case0, l = P * (1.1 + 0.3 * rnd());
          handLathe(B.pig, q.at, f.t, [[0, P * 0.1], [l * 0.3, P * 0.15], [l * 0.9, P * 0.1], [l, P * 0.08]], B.n(5, 3), () => handLit(c, 0.2));
          if (ripe && B.whole()) {
            const e = _hdAdd(q.at, _hdMul(f.t, l));
            for (let k = 0; k < 4; k++) {
              const g = handRing(f.t, k * 1.571, 0.7);
              handSheet(B.pig, e, g.t, g.n, { len: P * 0.3, wid: P * 0.1, rows: 1, cols: 1, profile: handOutline(0.2, 1, 1.2, 1),
                                              col: () => handLit(c, 0.3) });
            }
          }
        } else if (t < S.shut) {
          // Yesterday's flower: shut, orange, hanging.
          const f = handRing(q.dir, az, 1.5);
          const sp = handPath(q.at, f.t, [0, -1, 0], P * 1.6, B.n(3, 2), 1.4);
          handTube(B.pig, sp, P * 0.045, 3, handLit(C.tube, 0.3));
          const e = handAlong(sp, 1);
          handLathe(B.pig, e.at, e.dir, handEgg(P * 0.9, P * 0.2, B.n(4, 2), 0.7, 0.9), B.n(5, 3), (k) => handLit(handMix(C.pet1, C.spent, 0.4 + 0.6 * k), 0.5));
        } else if (t < S.open) {
          const f = handRing(q.dir, az, 1.0);
          flower(B, q.at, f.t, q.dir, P * (0.9 + 0.2 * rnd()), rnd);
        } else {
          // A bud: narrow, pointed, upright; smaller toward the tip.
          const high = (t - S.open) / Math.max(0.01, 1 - S.open), f = handRing(q.dir, az, 0.45 - 0.2 * high);
          handLathe(B.pig, q.at, f.t, handEgg(P * (1.9 - 1.1 * high), P * (0.2 - 0.07 * high), B.n(4, 2), 0.55, 0.9), B.n(5, 3),
                    (k) => handLit(handMix(C.bud0, C.bud1, k), 0.3));
        }
      }
    }
    // Branches from its middle, each a smaller stem with its own spire.
    for (let b = 0; b < twigs; b++) {
      const q = handAlong(pts, 0.35 + 0.14 * b), f = handRing(q.dir, b * 2.6 + rnd() * 2, 0.75);
      stem(B, q.at, f.t, len * (0.4 - 0.06 * b), S, dry, 0, rnd, H);
    }
  }

  function build(B, o) {
    const rnd = o.rnd, H = o.H, W = o.W, st = o.stage in STAGES ? o.stage : 'leaf';
    const S = STAGES[st], dry = st === 'dry', stems = o.v ? 1 : 2;
    for (let i = 0; i < stems; i++) {
      const az = i * 2.9 + rnd() * 3, c0 = i ? [Math.cos(az) * W * 0.18, 0, Math.sin(az) * W * 0.18] : [0, 0, 0];
      stem(B, c0, handDir(az, 1.571 - 0.05 - 0.08 * i), H * (i ? 0.72 + 0.14 * rnd() : 0.9 + 0.08 * rnd()), S, dry,
           B.n(2, i ? 0 : 1), rnd, H);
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

  HAND_MODELS['oenothera biennis'] = {
    key: 'oenothera biennis', variants: 2, leaf: '#5f9048', stage: stage, build: build,
    rises: { leaf: true, budded: true },
  };
  if (typeof module !== 'undefined') module.exports = { stage: stage, STAGES: STAGES };
})();

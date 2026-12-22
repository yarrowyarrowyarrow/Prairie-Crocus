// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── Harebell, made by hand (V4.52, F369) ────────────────────────────────────
//
// *Campanula rotundifolia*, in 42% of Plan My Yard's test plans. The owner,
// on the reference page, 21 December 2026: *"The bell shape of the flower
// ought to be more closed. Its leaves are more round on the bottom and thinner
// up the stem."*
//
// Built on 15j-byhand.js's pen, from the photographs the owner picked
// (iNaturalist photo ids):
//
//   * **the flower** (741814252, 22710688): a nodding bell about 1.8 cm long,
//     pale blue-violet, its sides nearly straight and its five short pointed
//     lobes turned out only a little; a pale style inside; a small green cup
//     behind it with five thread-like sepals standing off it; the buds
//     narrow, pointed and upright, on stalks as fine as thread;
//   * **the leaves** (291136704, 358313449, 212838958): at the ground, round
//     to heart-shaped blades with a few coarse teeth, on long stalks; up the
//     stem, narrow as grass, the longest low down;
//   * **the plant** (310806218, 298296442): a few wiry stems from one tuft,
//     two to four bells near the top of each.
//
// **Through the year**, from the months recorded for it (flowering July and
// August): the tuft and the rising stems; upright buds; bells; the last bells
// over the first nodding seed cups; the cups on tan stems, through the winter.
//
// Estimates, stated (P9): the stems of a grown clump (twelve, two or three
// bells to each; the catalogue records 24 flowers), and every colour here,
// read off the photographs by eye and by the owner's clicks.

(function () {
  let K = null;
  function colours() {
    if (!K) {
      K = { in0: handRgb('#b0aadf'), in1: handRgb('#9a93d2'), out0: handRgb('#a29bd6'), out1: handRgb('#8b84c6'),
            style: handRgb('#dcd6ee'), mouth: handRgb('#8c6d99'), calyx: handRgb('#7f9a66'), stem: handRgb('#8a9a70'),
            bud0: handRgb('#93a878'), cap: handRgb('#b39a6c'), dry: handRgb('#a08a62') };
    }
    return K;
  }

  // The cup behind a bell, a bud or a seed case, and its five thread sepals.
  function cup(B, o, ax, P, col, spread) {
    handLathe(B.pig, o, ax, [[0, P * 0.04], [P * 0.1, P * 0.12], [P * 0.17, P * 0.1]], B.n(5, 3), () => handLit(col, 0.2));
    if (!B.whole()) return;
    for (let k = 0; k < 5; k++) {
      const f = handRing(ax, k * 1.2566 + 0.6, spread);
      handSheet(B.pig, _hdAdd(o, _hdAdd(_hdMul(ax, P * 0.14), _hdMul(f.r, P * 0.09))), f.t, f.n, {
        len: P * 0.36, wid: P * 0.055, rows: 1, cols: 1, profile: (x) => 1 - 0.9 * x, col: () => handLit(col, 0.2) });
    }
  }

  // A bell at `o`, opening along `ax`, `P` long.
  function bell(B, o, ax, P, rnd) {
    const C = colours(), R = P * 0.36, spin = rnd() * 6.283;
    cup(B, o, ax, P, C.calyx, 0.95);
    // Wide soon after the cup, then nearly straight to where the lobes part.
    handLathe(B.pig, o, ax, B.whole()
      ? [[P * 0.15, P * 0.09], [P * 0.23, R * 0.66], [P * 0.36, R * 0.92], [P * 0.52, R], [P * 0.68, R * 1.03]]
      : [[P * 0.15, P * 0.09], [P * 0.3, R * 0.85], [P * 0.68, R * 1.03]],
              B.n(10, 5), (k) => handLit(handMix(C.out0, C.out1, k), 0.75));
    const foot = _hdAdd(o, _hdMul(ax, P * 0.68));
    for (let k = 0; k < 5; k++) {
      const f = handRing(ax, spin + k * 1.2566, 0);
      handSheet(B.pig, _hdAdd(foot, _hdMul(f.r, R * 1.03)), ax, f.n, {
        len: P * 0.34, wid: R * 1.3, rows: B.n(3, 1), cols: B.n(4, 1), profile: (x) => Math.pow(1 - x, 0.8),
        // Out a little at the tip, never flat open.
        bend: [-0.04, -0.5], cup: (x) => 0.63 * (1 - 0.55 * x),
        col: (x) => handLit(handMix(C.in0, C.in1, x), 0.75), back: (x) => handMix(C.out1, C.out0, x * 0.5) });
    }
    if (!B.whole()) return;
    const tip = _hdAdd(o, _hdMul(ax, P * 0.8));
    handTube(B.pig, [_hdAdd(o, _hdMul(ax, P * 0.16)), _hdAdd(o, _hdMul(ax, P * 0.5)), tip], P * 0.03, 4,
             (k) => handLit(handMix(C.mouth, C.style, Math.min(1, k * 2)), 0.4));
    for (let k = 0; k < 3; k++) {
      const f = handRing(ax, k * 2.0944, 0.5);
      handSheet(B.pig, tip, f.t, f.n, { len: P * 0.1, wid: P * 0.035, rows: 2, cols: 1, profile: () => 1, bend: [0, -1.6],
                                        col: () => handLit(C.style, 0.5) });
    }
  }

  // What stands at a stem's `j`th place (0 its tip) on stem `i`, by stage.
  const STAGES = {
    leaf:   null,
    budded: () => 'bud',
    flower: (j, i) => ((j + i) % 3 === 2 ? 'bud' : 'open'),
    late:   (j) => (j === 0 ? 'cap' : 'open'),
    seed:   () => 'cap',
    dry:    () => 'cap',
  };

  function build(B, o) {
    const rnd = o.rnd, H = o.H, W = o.W, st = o.stage in STAGES ? o.stage : 'leaf', C = colours();
    const what = STAGES[st], dry = st === 'dry', P = Math.min(0.019, H * 0.05) * B.n(1, 1.35);
    // At the ground: round blades with a few coarse teeth, on long stalks.
    for (let i = 0; i < (dry ? 0 : B.n(st === 'seed' ? 6 : 11, 5)); i++) {
      const az = i * 2.39996 + 0.4, el = 0.25 + 0.55 * rnd(), l = Math.min(0.02, W * 0.07) * (0.75 + 0.5 * rnd());
      handLeaf(B, [Math.cos(az) * 0.006, 0.004, Math.sin(az) * 0.006], handDir(az, el), handDir(az, el + 1.571), {
        len: l, wid: l * 1.02 * B.n(1, 1.3), stalk: l * (1.2 + rnd()), peak: 0.38, foot: 0.75, tip: 0.55, teeth: 4, rise: 0.15,
        droop: 0.5, fold: 0.2, shade: 0.8 + 0.25 * rnd(), rows: 6, cols: 2 });
    }
    const stems = B.n(o.v ? 10 : 12, 5);
    for (let i = 0; i < stems; i++) {
      const az = i * 2.39996 + rnd() * 0.6, out = Math.sqrt((i + 0.5) / stems);
      const c0 = [Math.cos(az) * W * 0.12 * out, 0, Math.sin(az) * W * 0.12 * out];
      const d0 = handDir(az, 1.571 - 0.06 - 0.24 * out), len = H * (0.68 + 0.24 * rnd());
      const pts = handPath(c0, d0, _hdUnit(_hdLerp(d0, [0, 1, 0], 0.5)), len, B.n(7, 3), 1);
      const sc = dry ? C.dry : C.stem;
      handTube(B.pig, pts, (k) => 0.00095 * (1 - 0.5 * k), 3, handLit(sc, 0.15));
      if (!dry) {
        // Up the stem: as narrow as grass, the longest low down.
        handLeaves(B, pts, { n: B.n(12, 5), from: 0.07, to: 0.74, lean: (k) => 1.0 - 0.35 * k, leaf: (k) => {
          const l = Math.min(0.045, H * 0.11) * (1 - 0.6 * k) * (0.8 + 0.4 * rnd());
          return { len: l, wid: Math.max(0.0016, l * 0.06) * B.n(1, 2), stalk: 0, peak: 0.45, foot: 0.5, tip: 1.4, rise: 0.1,
                   droop: 0.5 + 0.5 * rnd(), fold: 0.3, veins: 'par', shade: 0.85 + 0.22 * rnd(), rows: 4, cols: 1 };
        } }, rnd);
      }
      if (!what) continue;
      const nf = B.n(2 + (i % 3), 1 + (i % 2));
      for (let j = 0; j < nf; j++) {
        const w = what(j, i), q = handAlong(pts, j ? 1 - 0.13 * j : 1);
        // A bud stands; a bell and a seed cup hang, on a stalk as fine as thread.
        const from = j ? handRing(q.dir, j * 2.2 + i + rnd(), 0.6).t : q.dir, wa = Math.atan2(from[2], from[0]) + (j ? 0 : rnd() * 6);
        const to = w === 'bud' ? handDir(wa, 1.25) : handDir(wa, -0.75 - 0.4 * rnd());
        const sp = handPath(q.at, from, to, (w === 'bud' ? 0.012 : 0.02) + 0.014 * rnd(), B.n(5, 2), 1.5);
        handTube(B.pig, sp, 0.00035, 3, handLit(sc, 0.15));
        const e = handAlong(sp, 1);
        if (w === 'open') bell(B, e.at, e.dir, P * (0.9 + 0.2 * rnd()), rnd);
        else if (w === 'bud') {
          cup(B, e.at, e.dir, P * 0.8, C.calyx, 0.5);
          handLathe(B.pig, _hdAdd(e.at, _hdMul(e.dir, P * 0.1)), e.dir, handEgg(P * 0.7, P * 0.13, 4, 0.75, 0.9), B.n(5, 4),
                    (k) => handLit(handMix(C.bud0, C.out1, Math.min(1, k * 1.6)), 0.4));
        } else {
          // The seed cup: a small top hanging mouth down, the sepals still on it.
          const c = dry ? C.dry : C.cap;
          cup(B, e.at, e.dir, P * 0.8, c, 1.1);
          handLathe(B.pig, e.at, e.dir, [[P * 0.04, P * 0.05], [P * 0.16, P * 0.16], [P * 0.3, P * 0.17], [P * 0.36, P * 0.08]],
                    B.n(6, 4), () => handLit(c, 0.25));
        }
      }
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

  HAND_MODELS['campanula rotundifolia'] = {
    key: 'campanula rotundifolia', variants: 2, leaf: '#7fa26c', stage: stage, build: build,
    rises: { leaf: true, budded: true },
  };
  if (typeof module !== 'undefined') module.exports = { stage: stage, STAGES: STAGES };
})();

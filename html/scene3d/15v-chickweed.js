// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── Field chickweed, made by hand (V4.51, F369) ─────────────────────────────
//
// *Cerastium arvense*, the reviewed plant Plan My Yard places most often
// (73% of its test plans). The owner, on the reference page, 21 December
// 2026: *"The flowers are lower to the ground. The flowers are more closed
// than the graphic, ie. they ought to have a bit more of a trumpet shape."*
//
// Built on 15j-byhand.js's pen, from the photographs the owner picked
// (iNaturalist photo ids):
//
//   * **the flower** (285336133, 200896006, 387995388, 205060596): five white
//     petals, each cut nearly half way into two round lobes, rising together
//     from a green hairy cup and only then turning out: a small trumpet,
//     about 1.5 cm across. Grey lines at the foot of each petal; ten pale
//     anthers round a green-yellow middle;
//   * **the plant** (661079525, 486842229, 22812006, 515492373): a loose mat
//     of thin trailing stems with narrow grey-green leaves in pairs, a tuft
//     of smaller leaves where each pair sits; the flowering stems rise a few
//     centimetres above it, two or three flowers to each;
//   * **the fruit** (393935400, 260322757): a narrow tan cylinder standing
//     out of the cup, longer than it.
//
// **Through the year**, from the months recorded for it (flowering May to
// July, in fruit to August): the mat; flowers and buds; the last flowers
// among the first seed cases; seed; the mat again, low in winter.
//
// Estimates, stated (P9): the flowering stems of a grown mat (fourteen, the
// catalogue's 24 flowers being two to a stem), its trailing shoots (44), and
// every colour here, read off the photographs by eye and by the owner's
// clicks.

(function () {
  let K = null;
  function colours() {
    if (!K) {
      K = { white: handRgb('#fafaf4'), foot: handRgb('#dfe2cc'), cup: handRgb('#86a064'), mid: handRgb('#b9c256'),
            anther: handRgb('#eee2a0'), stem: handRgb('#93a37a'), case0: handRgb('#b9c08a'), case1: handRgb('#c9b78c') };
    }
    return K;
  }

  // The flower at `o` facing `ax`: a cup, and five petals each in two lobes
  // that rise together and then turn out.
  function flower(B, o, ax, P, rnd) {
    const C = colours(), spin = rnd() * 6.283;
    handLathe(B.pig, o, ax, [[0, P * 0.1], [P * 0.2, P * 0.24], [P * 0.55, P * 0.26]], B.n(6, 4), (k) => handLit(C.cup, 0.3));
    for (let k = 0; k < 5; k++) {
      const f = handRing(ax, spin + k * 1.2566, 0.42);
      for (let s = -1; s <= (B.whole() ? 1 : -1); s += 2) {
        const side = B.whole() ? s : 0;
        handSheet(B.pig, _hdAdd(o, _hdAdd(_hdMul(ax, P * 0.25), _hdMul(f.r, P * 0.12))), _hdTurn(f.t, f.n, side * 0.2), f.n, {
          len: P, wid: P * (B.whole() ? 0.36 : 0.62), rows: B.n(4, 2), cols: 1, profile: handOutline(0.7, 0.45, 0.5, 1),
          // Up out of the cup, then out.
          bend: (x) => -1.0 * Math.pow(Math.max(0, x - 0.35) / 0.65, 1.3),
          col: (x) => handLit(handMix(C.foot, C.white, Math.min(1, x * 2.5)), 0.8) });
      }
    }
    if (!B.whole()) return;
    handLathe(B.pig, _hdAdd(o, _hdMul(ax, P * 0.3)), ax, [[0, P * 0.12], [P * 0.14, P * 0.1], [P * 0.22, 0]], 5, () => handLit(C.mid, 0.3));
    for (let i = 0; i < 10; i++) {
      const d = handRing(ax, i * 0.6283, 0.5).t;
      handLathe(B.pig, _hdAdd(o, _hdAdd(_hdMul(ax, P * 0.3), _hdMul(d, P * 0.34))), d, [[0, 0], [P * 0.035, P * 0.03], [P * 0.07, 0]], 3,
                () => handLit(C.anther, 0.4));
    }
  }

  // A leafy shoot along `pts`: narrow leaves in pairs.
  function shoot(B, pts, pairs, len, rnd) {
    const C = colours();
    handTube(B.pig, pts, 0.0006, 3, handLit(C.stem, 0.2));
    handLeaves(B, pts, { n: pairs, from: 0.12, to: 0.95, per: 2, turn: 1.571, lean: 0.95, leaf: () => ({
      len: len * (0.8 + 0.4 * rnd()), wid: Math.max(0.0028, len * 0.2) * B.n(1, 1.5), stalk: 0, peak: 0.4, foot: 0.6, tip: 1.3,
      rise: 0.1, droop: 0.2, fold: 0.35, veins: 'par', shade: 0.8 + 0.26 * rnd(), rows: 3, cols: 1 }) }, rnd);
  }

  // What the flowering stems carry by stage: '' nothing, or the flower's state.
  const STAGES = {
    leaf:   { what: () => '', mat: 1 },
    flower: { what: (i) => (i % 4 === 3 ? 'bud' : 'open'), mat: 1 },
    late:   { what: (i) => (i % 2 ? 'case0' : 'open'), mat: 1 },
    seed:   { what: () => 'case1', mat: 1 },
    rest:   { what: () => '', mat: 0.6 },
  };

  function build(B, o) {
    const rnd = o.rnd, H = o.H, W = o.W, S = STAGES[o.stage] || STAGES.leaf, C = colours();
    const P = Math.max(0.006, Math.min(0.0085, H * 0.05)), leafLen = Math.min(0.024, W * 0.055);
    // The mat: thin shoots trailing out from the middle and turning up at their ends.
    const shoots = Math.round(B.n(44, 20) * S.mat);
    for (let i = 0; i < shoots; i++) {
      const az = i * 2.39996 + rnd(), from = W * 0.36 * rnd(), len = W * (0.1 + 0.1 * rnd());
      const c0 = [Math.cos(az) * from, 0.004, Math.sin(az) * from], a2 = az + (rnd() - 0.5) * 2.4;
      shoot(B, handPath(c0, handDir(a2, 0.15), handDir(a2, 0.85), len, B.n(4, 2), 1.6), B.n(7, 3), leafLen, rnd);
    }
    // The flowering stems: a few centimetres over the mat.
    let n = 0;
    for (let i = 0; i < B.n(o.v ? 12 : 14, 8); i++) {
      const what0 = S.what(0);
      if (!what0) break;
      const az = i * 2.39996 + 1 + rnd() * 0.5, from = W * 0.34 * Math.sqrt((i + 0.5) / 14);
      const pts = handPath([Math.cos(az) * from, 0.003, Math.sin(az) * from], handDir(az, 0.9), handDir(az, 1.45),
                           H * (0.3 + 0.22 * rnd()), B.n(4, 2), 0.7);
      shoot(B, pts, B.n(3, 2), leafLen * 0.9, rnd);
      const fork = handAlong(pts, 1);
      for (let j = 0; j < 2; j++) {
        const what = S.what(n++), f = handRing(fork.dir, j * 3.1416 + rnd(), j ? 0.6 : 0.2);
        const sp = handPath(fork.at, f.t, _hdUnit(_hdLerp(f.t, [0, 1, 0], 0.5)), 0.012 + 0.014 * rnd(), 2, 1);
        handTube(B.pig, sp, 0.0005, 3, handLit(C.stem, 0.2));
        const tip = handAlong(sp, 1);
        if (what === 'open') flower(B, tip.at, tip.dir, P * (0.9 + 0.2 * rnd()), rnd);
        else if (what === 'bud') {
          handLathe(B.pig, tip.at, tip.dir, handEgg(P * 0.75, P * 0.26, 3, 0.8, 0.8), B.n(5, 4), (k) => handLit(handMix(C.cup, C.white, Math.max(0, k - 0.6) * 2), 0.3));
        } else {
          // The seed case: a narrow cylinder standing out of the cup.
          const c = what === 'case1' ? C.case1 : C.case0;
          handLathe(B.pig, tip.at, tip.dir, [[0, P * 0.1], [P * 0.2, P * 0.22], [P * 0.5, P * 0.2], [P * 1.3, P * 0.15], [P * 1.4, P * 0.1]],
                    B.n(6, 4), (k) => handLit(handMix(C.cup, c, Math.min(1, k * 2.2)), 0.3));
        }
      }
    }
  }

  function stage(p, month) {
    if (typeof diedBack === 'function' && diedBack(p, month)) return 'rest';
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    const ph = handPhase(month, p.bloom_start || 5, p.bloom_end || 7);
    if (ph >= 0 && ph < 0.75) return 'flower';
    if (ph >= 0.75 && ph <= 1) return 'late';
    if (ph > 1 && ph < 2.5) return 'seed';
    return 'leaf';
  }

  HAND_MODELS['cerastium arvense'] = {
    key: 'cerastium arvense', variants: 2, leaf: '#6f8a58', skin: 'pubescent', stage: stage, build: build,
  };
  if (typeof module !== 'undefined') module.exports = { stage: stage, STAGES: STAGES };
})();

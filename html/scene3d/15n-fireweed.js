// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── Fireweed, made by hand (V4.48, F369) ────────────────────────────────────
//
// *Chamaenerion angustifolium*. The owner, on the reference page, 21 December
// 2026: *"The flower needs the most work here to approach it's distinctive
// layout. The yellowhead county photo is your best bet for capturing the true
// detail. The seed is very distinct and pithy"*. Drawn until now as a spike
// of round pink discs.
//
// Built on 15j-byhand.js's pen, from the photographs the owner picked
// (iNaturalist photo ids; 298707644 is the Yellowhead County one):
//
//   * **the flower** (580637725, 219098963, 298707644): four magenta petals,
//     narrow at the foot and round at the end, the upper two spread like
//     wings and the lower two hanging; between them four narrow dark sepals,
//     a cross behind the petals; eight stamens hanging forward with large
//     reddish anthers; a white style that curves down and up to four curled
//     lobes. It stands out from the stem on what looks like a long red stalk
//     and is the ovary, the pod to be;
//   * **the spire** (709949866, 298707644): one unbranched stem, flowers
//     opening from the foot of the spire upward: slender red pods held
//     upward below, a band of open flowers, pointed buds above, the topmost
//     hanging;
//   * **in seed** (751355062, 574105373): each pod splits into four strips
//     that curl back and lets go a mass of white silk, so the spire is fluff;
//   * **the leaf** (556061720, 296173225): like a willow's, 8 to 14 cm long
//     and narrow, a pale midrib, crowded all round the stem and held out
//     level.
//
// **Through the year**, from the months recorded for it (flowering July and
// August, in seed to September): leafy shoots coming up; a spire of buds in
// June; flowers; in August pods below, flowers above; all silk in September
// over leaves gone red (its autumn colour, which the catalogue does not
// record: read off 574105373); bare stems with the curled pods in winter.
//
// Estimates, stated (P9): the stems in a patch (seven: the catalogue records six),
// the flowers open on a stem at once (about 25 drawn), the leaves up a stem (52
// drawn), and every colour here, read off the photographs by eye and by the
// owner's clicks.

(function () {
  let K = null;
  function colours() {
    if (!K) {
      K = {
        pet0: handRgb('#dcaadf'), pet1: handRgb('#b84fc6'), sepal: handRgb('#8c2f6a'),
        ovary: handRgb('#9a4466'), pod: handRgb('#a2625c'), valve: handRgb('#b99676'),
        bud0: handRgb('#a03c7c'), bud1: handRgb('#c860c0'),
        fil: handRgb('#f0dcea'), anther: handRgb('#a4546c'), style: handRgb('#f5f0f2'),
        silk: handRgb('#f7f5f0'), stem0: handRgb('#7f5a55'), stem1: handRgb('#a55a72'),
        dry: handRgb('#8f7a62'),
      };
    }
    return K;
  }
  // Round a flower's axis `fa`, measured from its own up `upv`.
  const around = (fa, upv, a, lean) => {
    const sd = _hdCross(fa, upv), r = _hdAdd(_hdMul(upv, Math.cos(a)), _hdMul(sd, Math.sin(a)));
    return { r: r, t: _hdAdd(_hdMul(fa, Math.cos(lean)), _hdMul(r, Math.sin(lean))),
             n: _hdSub(_hdMul(fa, Math.sin(lean)), _hdMul(r, Math.cos(lean))) };
  };

  // One open flower at `o`, facing `fa`, the stem's way `up`.
  function flower(B, o, fa, up, L, rnd) {
    const C = colours();
    let upv = _hdSub(up, _hdMul(fa, _hdDot(up, fa)));
    upv = _hdLen(upv) < 1e-4 ? _hdPerp(fa) : _hdUnit(upv);
    const whole = B.whole();
    [0.9, -0.9, 2.2, -2.2].forEach((a, k) => {
      const f = around(fa, upv, a + (rnd() - 0.5) * 0.15, 1.3 + (rnd() - 0.5) * 0.15);
      const l = L * (k < 2 ? 1 : 0.86) * (0.92 + 0.16 * rnd());
      handSheet(B.pig, o, f.t, f.n, {
        len: l, wid: l * 0.72, rows: B.n(4, 2), cols: B.n(3, 1), profile: handOutline(0.7, 0.16, 0.55, 1.5),
        bend: [0.1, -0.35], cup: 0.25, wave: whole ? { amp: 0.1, k: 1.2, ph: k * 2 } : null,
        col: (x, u) => {
          const c = handMix(C.pet0, C.pet1, Math.min(1, 0.25 + x * 1.1));
          const v = 1 - 0.1 * (0.5 + 0.5 * Math.cos(u * 12.6)) * (1 - x);
          return [c[0] * v, c[1] * v, c[2] * v, 0.85];
        } });
    });
    if (whole) [0, 1.571, 3.1416, -1.571].forEach((a) => {
      const f = around(fa, upv, a, 1.42);
      handSheet(B.pig, o, f.t, f.n, {
        len: L * 0.95, wid: L * 0.16, rows: B.n(3, 1), cols: 1, profile: handOutline(0.35, 0.6, 1.4, 1),
        bend: [0, -0.2], col: () => handLit(C.sepal, 0.5) });
    });
    if (!whole) return;
    // The stamens hang forward and down; the style curves down and up past them.
    for (let i = 0; i < 8; i++) {
      const d = _hdUnit(_hdAdd(_hdAdd(_hdMul(fa, 0.85), _hdMul(upv, -0.45 - 0.3 * rnd())),
                               _hdMul(_hdCross(fa, upv), (i - 3.5) * 0.16)));
      const e = handSheet(B.pig, o, d, upv, {
        len: L * (0.5 + 0.2 * rnd()), wid: L * 0.035, rows: 2, cols: 1, profile: () => 1, bend: [0, -0.5],
        col: () => handLit(C.fil, 0.6) });
      handLathe(B.pig, e.at, e.dir, [[0, 0], [L * 0.1, L * 0.05], [L * 0.2, 0]], 3, () => handLit(C.anther, 0.2));
    }
    const sp = handPath(o, _hdUnit(_hdAdd(fa, _hdMul(upv, -0.7))), _hdUnit(_hdAdd(fa, _hdMul(upv, 0.6))), L * 1.05, 4, 1.2);
    handTube(B.pig, sp, L * 0.022, 3, handLit(C.style, 0.4));
    const tip = handAlong(sp, 1);
    for (let j = 0; j < 4; j++) {
      const f = handRing(tip.dir, j * 1.571, 0.9);
      handSheet(B.pig, tip.at, f.t, f.n, { len: L * 0.2, wid: L * 0.06, rows: 2, cols: 1, profile: () => 1,
                                           bend: [0, -1.6], col: () => handLit(C.style, 0.4) });
    }
  }

  // A bud: narrow, pointed, hanging at the spire's tip.
  function bud(B, o, d, len) {
    const C = colours();
    handLathe(B.pig, o, d, handEgg(len, len * 0.17, B.n(4, 2), 0.7, 0.9), B.n(5, 3),
              (k) => handLit(handMix(C.bud0, C.bud1, k), 0.3));
  }

  // A pod, and what it becomes: `open` 0 shut, 1 split into four curled
  // strips and its silk let go.
  function pod(B, o, d, len, open, dry, rnd) {
    const C = colours(), c = dry ? C.dry : C.pod;
    if (!open) {
      handTube(B.pig, [o, _hdAdd(o, _hdMul(d, len * 0.5)), _hdAdd(o, _hdMul(d, len))],
               (k) => len * (0.02 - 0.008 * k), B.n(4, 3), (k) => handLit(handMix(C.ovary, c, k * 0.6), 0.15), 1.5);
      return;
    }
    for (let j = 0; j < B.n(4, 2); j++) {
      const f = handRing(d, j * 1.571 + rnd(), 0.12);
      handSheet(B.pig, o, f.t, f.n, {
        len: len, wid: len * 0.03, rows: B.n(5, 2), cols: 1, profile: () => 1,
        bend: (x) => -2.6 * x * x * (0.6 + 0.4 * rnd()), col: () => handLit(dry ? C.dry : C.valve, 0.3) });
    }
    if (dry) return;
    for (let j = 0; j < B.n(5, 2); j++) {
      const at = _hdAdd(o, _hdMul(d, len * (0.25 + 0.6 * rnd())));
      const f = handRing(d, rnd() * 6.283, 0.5 + 1.2 * rnd());
      handSheet(B.fuzz, at, f.t, f.n, {
        len: len * (0.32 + 0.2 * rnd()) * B.n(1, 1.5), wid: len * 0.3 * B.n(1, 1.5), rows: 1, cols: 1, profile: () => 1,
        uv: HAND_TUFT, col: () => handLit(C.silk, 0.95) });
    }
  }

  // What stands on the spire, from its foot (0) to its tip (1), in each
  // stage: the shares that are pods, flowers and buds, and how far the pods
  // have opened.
  const STAGES = {
    leaf:   { spire: 0 },
    budded: { spire: 0.5, pods: 0, flowers: 0, open: 0 },
    flower: { spire: 1, pods: 0.14, flowers: 0.62, open: 0 },
    late:   { spire: 1, pods: 0.58, flowers: 0.84, open: 0.5 },
    seed:   { spire: 1, pods: 1, flowers: 1, open: 1 },
    dry:    { spire: 1, pods: 1, flowers: 1, open: 1, dry: true },
  };

  function build(B, o) {
    const rnd = o.rnd, H = o.H, W = o.W, S = STAGES[o.stage] || STAGES.leaf, C = colours();
    const stems = B.n(o.v ? 6 : 7, 5), L = 0.015 * B.n(1, 1.4);    // a petal: 1.5 cm
    for (let i = 0; i < stems; i++) {
      const az = i * 2.39996 + rnd() * 0.6, out = Math.sqrt((i + 0.5) / stems);
      const c0 = [Math.cos(az) * W * 0.36 * out, 0, Math.sin(az) * W * 0.36 * out];
      const len = H * (0.78 + 0.22 * rnd());
      const lean = handDir(az, 1.571 - 0.03 - 0.07 * out);
      const pts = handPath(c0, lean, _hdUnit(_hdLerp(lean, handDir(az + 1, 1.2), 0.25)), len, B.n(9, 4), 2.5);
      handTube(B.pig, pts, (k) => 0.0042 - 0.003 * k, B.n(5, 3), (k) => {
        const c = S.dry ? C.dry : handMix(C.stem0, C.stem1, k), v = 0.65 + 0.35 * Math.min(1, k * 5);
        return [c[0] * v, c[1] * v, c[2] * v, 0.1];
      });
      // The spire takes the stem's top; the leaves the rest.
      const foot = 1 - 0.36 * S.spire;
      if (!S.dry) {
        const n = B.n(52, 26);
        for (let j = 0; j < n; j++) {
          const k = 0.08 + (foot - 0.1) * (j / (n - 1)), q = handAlong(pts, k);
          const f = handRing(q.dir, j * 2.39996 + i, 1.5 - 0.45 * k + (rnd() - 0.5) * 0.2);
          const l = Math.min(0.13, H * 0.085) * (0.55 + 0.45 * Math.sin(Math.PI * Math.min(1, 0.15 + k * 1.05))) * (0.85 + 0.3 * rnd());
          handLeaf(B, q.at, f.t, f.n, { len: l, wid: l * 0.18 * B.n(1, 2), stalk: l * 0.03, peak: 0.36, foot: 0.2, tip: 1.6,
                                        rise: 0.15, droop: 0.5 + 0.4 * rnd(), fold: 0.3, shade: 0.8 + 0.25 * rnd(),
                                        rows: 5, cols: 2, twist: (rnd() - 0.5) * 0.6 });
        }
      }
      if (!S.spire) continue;
      const n = Math.round(B.n(54, 22) * S.spire);
      for (let j = 0; j < n; j++) {
        const t = (j + 0.5) / n, k = foot + (1 - foot) * t * 0.98, q = handAlong(pts, k);
        const az2 = j * 2.39996 + i * 1.3;
        if (t < S.pods) {
          const f = handRing(q.dir, az2, 0.5 + 0.2 * rnd());
          const ripe = S.open * (1 - t / Math.max(0.01, S.pods)) * 1.6 > 0.45 || S.open >= 1;
          pod(B, q.at, f.t, 0.045 + 0.025 * rnd(), ripe, S.dry, rnd);
        } else if (t < S.flowers) {
          const f = handRing(q.dir, az2, 1.15 + 0.2 * rnd());
          const tip = _hdAdd(q.at, _hdMul(f.t, 0.017));
          handTube(B.pig, [q.at, tip], 0.0011, B.n(4, 3), handLit(C.ovary, 0.15));
          flower(B, tip, _hdUnit(_hdLerp(f.t, f.r, 0.55)), q.dir, L * (0.9 + 0.2 * rnd()), rnd);
        } else {
          // Buds stand out lower down and hang at the tip.
          const high = (t - S.flowers) / Math.max(0.01, 1 - S.flowers);
          const f = handRing(q.dir, az2, 1.2 + 1.1 * high);
          const tip = _hdAdd(q.at, _hdMul(f.t, 0.012 * (1 - 0.5 * high)));
          handTube(B.pig, [q.at, tip], 0.0009, 3, handLit(C.ovary, 0.15));
          bud(B, tip, f.t, 0.014 * (1 - 0.6 * high) * (S.flowers ? 1 : 0.7));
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

  HAND_MODELS['chamaenerion angustifolium'] = {
    key: 'chamaenerion angustifolium', variants: 2, leaf: '#6c9650', stage: stage, build: build,
    rises: { leaf: true, budded: true },
    // Its leaves go red as the silk flies.
    leafAt: { seed: '#b3523a' },
  };
  if (typeof module !== 'undefined') module.exports = { stage: stage, STAGES: STAGES };
})();

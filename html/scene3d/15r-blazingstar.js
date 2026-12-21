// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── Meadow blazingstar, made by hand (V4.49, F369) ──────────────────────────
//
// *Liatris ligulistylis*. The owner, on the reference page, 21 December 2026:
// *"The flower is quite intricate. Celina Waldrens is the best
// representation. THe body of the plant is really a single stalk with leaves
// coming off"*. Drawn until now as a green plume of fern with no flower to
// speak of.
//
// Built on 15j-byhand.js's pen, from the photographs the owner picked
// (iNaturalist photo ids):
//
//   * **the head** (418567551, 415207196, 544162146): a button 3 cm across.
//     It opens from its rim inward: at the rim pale lilac tubes, each letting
//     out two long thread-like style branches, bright purple, curling every
//     way, a shaggy fringe; at the middle the florets still shut, dark
//     maroon beads in a spiral. Under it a round cup of broad blunt bracts,
//     green with dark red ragged edges; shut, the head is a maroon ball;
//   * **the spire** (463464304, 415192197): the heads stand off the top
//     third of the stem on short thick stalks, the topmost the largest and
//     the first to open, the ones below it following;
//   * **the plant** (26394767, 152259635, 158435147): one stout stem, red
//     and hairy, crowded all round with narrow leaves that are long at the
//     ground and shorter and shorter upward;
//   * **in seed** (324602683, 415200711): each head a tan puff.
//
// **Through the year**, from the months recorded for it (flowering August and
// September): the leafy stem coming up; maroon buds in July; the upper heads
// open in August; in September the upper heads in seed and the lower open;
// all puffs in October; the bare stem holding them in winter.
//
// Estimates, stated (P9): the stems of a grown plant (two, or one: the owner
// says a single stalk, the catalogue records three), the heads on a stem
// (nine), the florets drawn open on a head (36), and every colour here, read
// off the photographs by eye and by the owner's clicks.

(function () {
  let K = null;
  function colours() {
    if (!K) {
      K = {
        style0: handRgb('#a556e0'), style1: handRgb('#c88cf0'), tube: handRgb('#e2d0f0'),
        shut0: handRgb('#34102c'), shut1: handRgb('#7c3aa8'),
        bract0: handRgb('#748c50'), bract1: handRgb('#6a2244'), ball: handRgb('#7a2c4a'),
        stem0: handRgb('#7c4658'), stem1: handRgb('#8b9a68'), hair: handRgb('#f0ede8'),
        puff: handRgb('#d9c7a6'), spent: handRgb('#8f6f7c'), dry: handRgb('#6f5f50'),
      };
    }
    return K;
  }

  // The cup of bracts under a head: broad, blunt, green with dark red edges.
  function cup(B, o, ax, R, dry) {
    const C = colours();
    handLathe(B.pig, o, ax, [[0, R * 0.35], [R * 0.35, R * 0.88], [R * 0.8, R], [R * 1.05, R * 0.86]], B.n(8, 5),
              (k) => handLit(dry ? C.dry : handMix(C.bract0, C.bract1, 0.2 + 0.5 * k), 0.15));
    if (!B.whole() || dry) return;
    for (let row = 0; row < 3; row++) {
      for (let j = 0; j < 7; j++) {
        const f = handRing(ax, j * 0.898 + row * 0.45, 0.5 - 0.12 * row);
        const at = _hdAdd(o, _hdAdd(_hdMul(ax, R * (0.12 + 0.3 * row)), _hdMul(f.r, R * (0.72 + 0.12 * row))));
        handSheet(B.pig, at, f.t, f.n, {
          len: R * 0.62, wid: R * 0.62, rows: 2, cols: 2, profile: handOutline(0.62, 0.75, 0.45, 1), bend: [0, -0.5],
          col: (x, u) => handLit(handMix(C.bract0, C.bract1, Math.min(1, Math.pow(x, 1.6) + 0.5 * u * u * x)), 0.3) });
      }
    }
  }

  // A head at `o` facing `ax`. `state`: 'bud' (a maroon ball), 'open' with
  // `share` of its florets out (from the rim inward), 'spent', or 'seed'.
  function head(B, o, ax, R, state, share, dry, rnd) {
    const C = colours();
    if (state === 'bud') {
      handLathe(B.pig, o, ax, handEgg(R * 1.7, R * 0.82, B.n(5, 3), 0.85, 0.7), B.n(8, 5),
                (k, an) => handLit(handMix(C.bract0, C.ball, Math.min(1, 0.35 + 0.8 * k + 0.15 * Math.sin(an * 4 + k * 9))), 0.15));
      return;
    }
    cup(B, o, ax, R, dry);
    const top = _hdAdd(o, _hdMul(ax, R * 1.0));
    if (state === 'seed') {
      for (let j = 0; j < B.n(10, 4); j++) {
        const f = handRing(ax, j * 2.39996, 0.1 + 0.9 * (j / 10));
        handSheet(B.fuzz, top, f.t, f.n, { len: R * 1.5, wid: R * 1.8, rows: 1, cols: 1, profile: () => 1, uv: HAND_TUFT,
                                           col: () => handLit(dry ? handMix(C.puff, C.dry, 0.35) : C.puff, 0.95) });
      }
      return;
    }
    const spent = state === 'spent';
    // The middle: florets still shut, dark, beaded.
    handLathe(B.pig, top, ax, [[-R * 0.1, R * 0.86], [R * 0.2, R * 0.74], [R * 0.36, R * 0.4], [R * 0.42, 0]], B.n(8, 5),
              (k) => handLit(spent ? C.spent : handMix(C.shut0, C.shut1, 0.15 * k), 0.15));
    const shut = spent ? 0 : Math.round(16 * (1 - share));
    if (B.whole()) {
      for (let i = 0; i < shut; i++) {
        const d = handRing(ax, i * 2.39996, 0.08 + 0.8 * Math.sqrt((i + 0.5) / 16)).t;
        handLathe(B.pig, _hdAdd(top, _hdMul(d, R * 0.36)), _hdUnit(_hdAdd(d, ax)), [[0, R * 0.07], [R * 0.09, R * 0.085], [R * 0.2, 0]], 4,
                  () => handLit(C.shut1, 0.2));
      }
    }
    // The open florets, from the rim in: a pale tube and its two curling threads.
    const n = Math.max(4, Math.round(B.n(36, 12) * (spent ? 0.8 : share)));
    for (let i = 0; i < n; i++) {
      const th = 1.25 - 0.95 * (i / n) * (spent ? 1 : share), d = handRing(ax, i * 2.39996 + rnd() * 0.4, th).t;
      const from = _hdAdd(top, _hdMul(d, R * 0.5));
      if (B.whole()) {
        handTube(B.pig, [from, _hdAdd(from, _hdMul(d, R * 0.45))], R * 0.045, 3, handLit(spent ? C.spent : C.tube, 0.6));
      }
      const c0 = spent ? C.spent : C.style0, c1 = spent ? handMix(C.spent, C.puff, 0.4) : C.style1;
      for (let j = 0; j < B.n(2, 1); j++) {
        const curl = (rnd() - 0.5) * (spent ? 5 : 3.2), tw = (rnd() - 0.5) * 5;
        handSheet(B.pig, _hdAdd(from, _hdMul(d, R * 0.4)), _hdUnit(_hdAdd(d, _hdMul(handRing(d, rnd() * 6.283, 1.571).t, 0.35))),
                  handRing(d, rnd() * 6.283, 1.571).t, {
          len: R * (spent ? 0.8 : 1.3 + 0.7 * rnd()), wid: R * 0.06 * B.n(1, 3.2), rows: B.n(5, 2), cols: 1, profile: () => 1,
          bend: (x) => curl * x * x, twist: (x) => tw * x,
          col: (x) => handLit(handMix(c0, c1, B.whole() ? x : 0.25 * x), B.whole() ? 0.7 : 0.4) });
      }
    }
  }

  // What the heads are doing by stage, from the top one (0) down: the topmost
  // opens first.
  const STAGES = {
    leaf:   null,
    budded: () => ['bud', 0],
    flower: (t) => (t < 0.25 ? ['open', 1] : t < 0.6 ? ['open', 0.55] : ['bud', 0]),
    late:   (t) => (t < 0.3 ? ['seed', 0] : t < 0.5 ? ['spent', 0] : ['open', 0.9]),
    seed:   () => ['seed', 0],
    dry:    () => ['seed', 0],
  };

  function build(B, o) {
    const rnd = o.rnd, H = o.H, W = o.W, st = o.stage in STAGES ? o.stage : 'leaf', C = colours();
    const what = STAGES[st], dry = st === 'dry', R = 0.0105 * B.n(1, 1.25);     // the cup's radius
    const stems = o.v ? 1 : 2;
    for (let i = 0; i < stems; i++) {
      const az = i * 2.6 + rnd() * 3, c0 = i ? [Math.cos(az) * W * 0.12, 0, Math.sin(az) * W * 0.12] : [0, 0, 0];
      const len = H * (i ? 0.72 + 0.12 * rnd() : 0.92 + 0.06 * rnd()) - R * 2;
      const d0 = handDir(az, 1.571 - 0.05 - 0.1 * i);
      const pts = handPath(c0, d0, _hdUnit(_hdLerp(d0, [0, 1, 0], 0.7)), len, B.n(9, 4), 1);
      handTube(B.pig, pts, (k) => 0.004 - 0.0018 * k, B.n(6, 3), (k) => {
        const c = dry ? C.dry : handMix(C.stem0, C.stem1, 0.25 + 0.5 * k), v = 0.65 + 0.35 * Math.min(1, k * 5);
        return [c[0] * v, c[1] * v, c[2] * v, 0.1];
      });
      if (B.whole() && !dry) {
        const d = handAlong(pts, 0.5).dir, a = _hdPerp(d);
        for (let j = 0; j < 3; j++) {
          handFringe(B.fuzz, pts, _hdTurn(a, d, j * 2.094), 0.006, handLit(C.hair, 0.9), handRun(HAND_COAT, 0.5, rnd()), 0.3);
        }
      }
      // The leaves: long at the ground, shorter and shorter up the stem.
      const foot = what ? 0.64 : 0.94;
      if (!dry) {
        const n = B.n(60, 24);
        for (let j = 0; j < n; j++) {
          const t = j / (n - 1), k = 0.015 + foot * Math.pow(t, 1.05), q = handAlong(pts, k);
          const f = handRing(q.dir, j * 2.39996 + i, 0.75 + 0.5 * rnd() + (t < 0.15 ? 0.25 : 0));
          const l = Math.min(0.18, H * 0.2) * (0.36 + 0.64 * Math.pow(1 - t, 1.1)) * (0.85 + 0.3 * rnd());
          handLeaf(B, q.at, f.t, f.n, { len: l, wid: Math.max(0.007, l * 0.11) * B.n(1, 1.8), stalk: 0, peak: 0.45, foot: 0.5,
                                        tip: 1.4, rise: 0.25, droop: 0.3 + 0.35 * rnd(), fold: 0.35, veins: 'par',
                                        shade: 0.8 + 0.25 * rnd(), rows: 5, cols: 2 });
        }
      }
      if (!what) continue;
      // The heads: the topmost at the tip, the rest down the top third on short stalks.
      const heads = i ? 5 : 9;
      for (let h = 0; h < heads; h++) {
        const t = h / heads, s = what(t);
        if (!h) { const tip = handAlong(pts, 1); head(B, tip.at, tip.dir, R * 1.15, s[0], s[1], dry, rnd); continue; }
        const q = handAlong(pts, 1 - 0.34 * t - 0.02), f = handRing(q.dir, h * 2.39996 + i, 0.85 + 0.2 * rnd());
        const sp = handPath(q.at, f.t, _hdUnit(_hdLerp(f.t, [0, 1, 0], 0.45)), 0.012 + 0.02 * rnd(), 2, 1);
        handTube(B.pig, sp, 0.0016, B.n(4, 3), handLit(dry ? C.dry : handMix(C.stem0, C.stem1, 0.4), 0.1));
        const e = handAlong(sp, 1);
        head(B, e.at, e.dir, R * (0.82 + 0.2 * rnd()), s[0], s[1], dry, rnd);
        if (!dry && B.whole()) {
          const g = handRing(q.dir, h * 2.39996 + i + 0.2, 1.0);
          handLeaf(B, q.at, g.t, g.n, { len: 0.03, wid: 0.004, stalk: 0, peak: 0.4, foot: 0.5, tip: 1.4, droop: 0.4,
                                        veins: 'par', shade: 0.9, rows: 3, cols: 1 });
        }
      }
    }
  }

  function stage(p, month) {
    if (typeof diedBack === 'function' && diedBack(p, month)) return 'dry';
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    const ph = handPhase(month, p.bloom_start || 8, p.bloom_end || 9);
    if (ph < -1.5) return 'leaf';
    if (ph < 0) return 'budded';
    if (ph < 0.75) return 'flower';
    if (ph <= 1) return 'late';
    return 'seed';
  }

  HAND_MODELS['liatris ligulistylis'] = {
    key: 'liatris ligulistylis', variants: 2, leaf: '#728f52', stage: stage, build: build,
    rises: { leaf: true, budded: true },
  };
  if (typeof module !== 'undefined') module.exports = { stage: stage, STAGES: STAGES };
})();

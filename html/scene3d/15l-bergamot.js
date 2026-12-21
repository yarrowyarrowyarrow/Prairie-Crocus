// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── Wild bergamot, made by hand (V4.48, F369) ───────────────────────────────
//
// *Monarda fistulosa*. The owner, on the reference page, 21 December 2026:
// *"This flower is unique as it has a head and individual bit coming off it.
// The petals coming off the centre are thin and delicate. Very distinct"*.
// Drawn until now as a pink ball with two flat petals on a wire.
//
// Built on 15j-byhand.js's pen, from the photographs the owner picked
// (iNaturalist photo ids):
//
//   * **the head** (1107694, 417515071, 696958650): a pincushion of narrow
//     calyx tubes, dark purple at their mouths, at the tip of every stem and
//     branch. Out of it come the flowers, each a slender lavender tube about
//     2.5 cm long that leaves the head, arches up, and opens into two lips:
//     the upper a narrow strip with a tuft of hair at its tip and the stamens
//     reaching past it, the lower broader and hanging. A ring of them is open
//     at a time, so the head is a shaggy mop round a dark middle. Under the
//     head, a ruff of leafy bracts, flushed pink;
//   * **the plant** (411221914, 37983419, 202057697): a clump of straight
//     square stems, branching in pairs in their upper third; leaves in
//     opposite pairs, each pair square to the last, lance-shaped, toothed,
//     6 to 8 cm long on short stalks, greyish green;
//   * **after flowering** (232168957, 436357978, 466407015): the tubes fall
//     and the head is a brown globe of calyx tubes, a honeycomb ball, which
//     stands on its dark stem through the winter.
//
// **Through the year**, from the months recorded for it (flowering July and
// August): leafy stems coming up; buds at the tips in June; full flower; in
// August half the heads still in flower and half gone to seed; then the
// brown globes over turning leaves, and the bare dark stems holding them in
// the snow.
//
// Estimates, stated (P9): the stems in a grown clump (eight, the catalogue's
// 28 heads being an old clump's), the flowers open on a head at once (26
// drawn), the calyx tubes drawn on a head (70 of about 200), and every colour
// here, read off the photographs by eye and by the owner's clicks.

(function () {
  let K = null;
  function colours() {
    if (!K) {
      K = {
        tube0: handRgb('#e0c8ea'), tube1: handRgb('#c391da'), lip: handRgb('#b87fd0'),
        anther: handRgb('#4d2f5a'), hair: handRgb('#f1eaf4'),
        calyx0: handRgb('#73875a'), calyx1: handRgb('#5a2f4b'), dome: handRgb('#3f2a3a'),
        bract0: handRgb('#86a062'), bract1: handRgb('#b79aa8'),
        stem0: handRgb('#6f7a55'), stem1: handRgb('#86995f'), stemRed: handRgb('#7d5a63'),
        seed0: handRgb('#6b5443'), seed1: handRgb('#8f7558'), dry: handRgb('#4b4038'),
        budG: handRgb('#8ea86a'),
      };
    }
    return K;
  }

  // One flower leaving the head at `at` along `d`: its tube, its two lips, its
  // stamens. `ax` is the head's own axis, the flower's up.
  function corolla(B, at, d, ax, len, rnd) {
    const C = colours();
    const pts = handPath(at, d, _hdUnit(_hdLerp(d, ax, 0.55 + 0.25 * rnd())), len * 0.6, B.n(4, 2), 0.8);
    const end = handAlong(pts, 1), e = end.dir;
    let up = _hdSub(ax, _hdMul(e, _hdDot(ax, e)));
    up = _hdLen(up) < 1e-4 ? _hdPerp(e) : _hdUnit(up);
    if (!B.whole()) {
      // Far off: one ribbon the tube's length and the lips', hanging at its end.
      handSheet(B.pig, at, d, up, {
        len: len, wid: len * 0.3, rows: 3, cols: 1, profile: (x) => 0.55 + 0.45 * x,
        bend: (x) => 0.5 * Math.sin(Math.min(1, x / 0.6) * 1.571) - 1.1 * Math.pow(Math.max(0, x - 0.6) / 0.4, 2),
        col: (x) => handLit(handMix(C.tube1, C.lip, x), 0.6) });
      return;
    }
    handTube(B.pig, pts, (k) => len * (0.024 + 0.026 * k), 3,
             (k) => handLit(handMix(C.tube0, C.tube1, k), 0.75));
    // The upper lip: a narrow hooded strip, a tuft at its tip.
    const top = handSheet(B.pig, end.at, e, up, {
      len: len * 0.38, wid: len * 0.085, rows: 2, cols: 1, profile: handOutline(0.4, 0.8, 0.9, 1),
      bend: [0.12, -0.6], cup: -0.6, col: (x) => handLit(handMix(C.tube1, C.lip, x), 0.8) });
    handSheet(B.fuzz, top.at, top.dir, top.up, {
      len: len * 0.08, wid: len * 0.09, rows: 1, cols: 1, profile: () => 1, uv: HAND_TUFT,
      col: () => handLit(C.hair, 0.9) });
    // The stamens and the style, past the lip.
    for (let j = 0; j < 1; j++) {
      const out = handSheet(B.pig, _hdAdd(end.at, _hdMul(up, len * 0.012)), e, up, {
        len: len * 0.5, wid: len * 0.012, rows: 2, cols: 1, profile: () => 1, bend: [0.1, -0.5],
        col: () => handLit(C.tube1, 0.5) });
      handLathe(B.pig, out.at, out.dir, [[0, 0], [len * 0.02, len * 0.012], [len * 0.045, 0]], 3,
                () => handLit(C.anther, 0.1));
    }
    // The lower lip: broader, hanging, its tip in three.
    const down = _hdSub(_hdMul(e, Math.cos(0.75)), _hdMul(up, Math.sin(0.75)));
    handSheet(B.pig, end.at, down, _hdAdd(_hdMul(up, Math.cos(0.75)), _hdMul(e, Math.sin(0.75))), {
      len: len * 0.4, wid: len * 0.17, rows: 3, cols: 2, profile: handOutline(0.6, 0.55, 0.7, 1),
      bend: [0, -1.2], cup: 0.4, wave: { amp: 0.12, k: 1, ph: rnd() * 6 },
      col: (x, u) => handLit(handMix(C.tube1, C.lip, 0.4 + 0.6 * x), 0.85) });
  }

  // A head at `o`, facing `ax`. `state`: 'bud' (green, shut), 'open' with
  // `share` of its flowers out, or 'seed' (the globe of calyx tubes).
  function head(B, o, ax, R, state, share, dry, rnd) {
    const C = colours(), seed = state === 'seed', bud = state === 'bud';
    const c0 = seed ? (dry ? C.dry : C.seed0) : bud ? C.budG : C.calyx0;
    const c1 = seed ? (dry ? C.seed0 : C.seed1) : bud ? C.calyx0 : C.calyx1;
    const rr = bud ? R * 0.62 : R;
    // The dome the tubes stand on.
    handLathe(B.pig, o, ax, B.whole()
      ? [[0, rr * 0.35], [rr * 0.25, rr * 0.8], [rr * 0.7, rr * 0.9], [rr * 1.15, rr * 0.6], [rr * 1.35, 0]]
      : [[0, rr * 0.5], [rr * 0.6, rr * 0.95], [rr * 1.35, 0]],
              B.n(10, 5), (k) => handLit(handMix(c0, seed || bud ? c1 : C.dome, 0.3 + 0.7 * k), 0.15));
    const mid = _hdAdd(o, _hdMul(ax, rr * 0.55));
    if (B.whole()) {
      const n = bud ? 36 : seed ? 64 : 48, reach = seed ? 2.1 : 1.75;
      for (let i = 0; i < n; i++) {
        const d = handRing(ax, i * 2.39996 + rnd() * 0.3, 0.1 + reach * Math.sqrt((i + 0.5) / n)).t;
        handTube(B.pig, [_hdAdd(mid, _hdMul(d, rr * 0.55)), _hdAdd(mid, _hdMul(d, rr * (1.05 + 0.12 * rnd())))],
                 (k) => rr * (0.095 - 0.02 * k), 3, (k) => handLit(handMix(c0, c1, k), 0.2), seed ? 0 : 0.8);
      }
    }
    if (state === 'open') {
      const n = Math.max(3, Math.round(B.n(34, 9) * share)), len = R * 2.7;
      for (let i = 0; i < n; i++) {
        // A ring round the dome's shoulder, a few higher.
        const th = 0.55 + 1.05 * Math.pow((i + 0.5) / n, 0.8) + (rnd() - 0.5) * 0.2;
        const d = handRing(ax, i * 2.39996 + rnd() * 0.5, th).t;
        corolla(B, _hdAdd(mid, _hdMul(d, rr * 0.95)), d, ax, len * (0.85 + 0.3 * rnd()), rnd);
      }
    }
    if (seed && dry) return;
    // The ruff of bracts under it.
    const nb = B.n(6, 4), spin = rnd() * 6.283;
    for (let k = 0; k < nb; k++) {
      const f = handRing(ax, spin + k / nb * 6.2832, (seed ? 1.9 : 1.35) + 0.35 * rnd());
      const l = R * (bud ? 1.5 : seed ? 1.5 : 2.6) * (0.8 + 0.4 * rnd());
      handSheet(B.pig, o, f.t, f.n, {
        len: l, wid: l * 0.3, rows: B.n(4, 2), cols: B.n(2, 1), profile: handOutline(0.35, 0.3, 1.2, 0.9),
        bend: [0, -0.5], cup: 0.3,
        col: (x) => handLit(seed ? handMix(C.seed1, C.seed0, x) : handMix(C.bract0, C.bract1, bud ? 0.05 : 0.45 * (1 - x)), 0.5) });
    }
  }

  // A stem: square, its leaves in opposite pairs each square to the last.
  // Returns the line it follows.
  function stem(B, c0, d0, len, pairs, leafLen, o, rnd, first) {
    const C = colours(), dry = o.dry;
    const pts = handPath(c0, d0, _hdUnit(_hdLerp(d0, [0, 1, 0], 0.7)), len, B.n(6, 3), 1);
    handTube(B.pig, pts, (k) => 0.0026 - 0.0011 * k, 4, (k) => {
      const c = dry ? C.dry : handMix(handMix(C.stem0, C.stemRed, 0.35 * (1 - k)), C.stem1, k);
      const v = 0.6 + 0.4 * Math.min(1, k * 4);
      return [c[0] * v, c[1] * v, c[2] * v, 0.1];
    });
    if (dry) return pts;
    const turn0 = rnd() * 3;
    for (let j = first || 0; j < pairs; j++) {
      const k = 0.1 + 0.84 * (j / Math.max(1, pairs - 1)), q = handAlong(pts, k);
      const size = leafLen * (j < 2 ? 0.7 : 1 - 0.45 * Math.pow(Math.max(0, k - 0.45) / 0.55, 1.5));
      for (let side = 0; side < 2; side++) {
        const f = handRing(q.dir, turn0 + j * 1.571 + side * 3.1416 + (rnd() - 0.5) * 0.25, 0.95 + 0.3 * rnd());
        handLeaf(B, q.at, f.t, f.n, {
          len: size * (0.88 + 0.24 * rnd()), wid: size * 0.4 * B.n(1, 1.5), stalk: size * 0.13, peak: 0.3, foot: 0.25, tip: 1.3,
          teeth: 6, rise: 0.1, droop: 0.45 + 0.4 * rnd(), fold: 0.4, shade: (0.8 + 0.25 * rnd()) * (0.75 + 0.25 * k),
          rows: 8, cols: 2 });
      }
    }
    return pts;
  }

  // What the heads are doing in each stage: [state, share of flowers out].
  const STAGES = {
    leaf:   () => null,
    budded: () => ['bud', 0],
    flower: (i) => (i % 5 === 3 ? ['bud', 0] : ['open', 0.6 + 0.4 * ((i * 7) % 5) / 4]),
    late:   (i) => (i % 2 ? ['seed', 0] : ['open', 0.35 + 0.3 * ((i * 3) % 4) / 3]),
    seed:   () => ['seed', 0],
    dry:    () => ['seed', 0],
  };
  // Heads to a stem, round the clump: its own, and one or two pairs of branches.
  const BRANCHES = [1, 0, 1, 2, 0, 1, 1, 0, 2, 1];

  function build(B, o) {
    const rnd = o.rnd, H = o.H, W = o.W, st = STAGES[o.stage] ? o.stage : 'leaf';
    const dry = st === 'dry', R = Math.max(0.008, Math.min(0.011, H * 0.0125));
    const stems = B.n(o.v ? 9 : 10, 7), leafLen = Math.min(0.09, H * 0.105);
    let h = 0;
    const put = (at, dir) => {
      const s = STAGES[st](h++);
      if (s) head(B, at, dir, R, s[0], s[1], dry, rnd);
    };
    for (let i = 0; i < stems; i++) {
      const az = i * 2.39996 + rnd() * 0.5, out = Math.sqrt((i + 0.5) / stems);
      const c0 = [Math.cos(az) * W * 0.3 * out, 0, Math.sin(az) * W * 0.3 * out];
      const len = H * (0.82 + 0.15 * rnd()) - R * 2;
      const pts = stem(B, c0, handDir(az, 1.571 - 0.04 - 0.1 * out), len, 10, leafLen, { dry: dry }, rnd, 1);
      const top = handAlong(pts, 1);
      put(top.at, top.dir);
      const pairs = BRANCHES[i % BRANCHES.length];
      for (let b = 0; b < pairs; b++) {
        const k = 0.6 + 0.16 * b + 0.05 * rnd(), q = handAlong(pts, k), turn = rnd() * 3 + b * 1.571;
        for (let side = 0; side < 2; side++) {
          const f = handRing(q.dir, turn + side * 3.1416, 0.42 + 0.14 * rnd());
          const bp = stem(B, q.at, f.t, len * (1 - k) * (0.7 + 0.25 * rnd()), 3, leafLen * 0.75, { dry: dry }, rnd, 0);
          const bt = handAlong(bp, 1);
          put(bt.at, bt.dir);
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

  HAND_MODELS['monarda fistulosa'] = {
    key: 'monarda fistulosa', variants: 2, leaf: '#7a9a5a', stage: stage, build: build,
    // Coming up in spring it is the summer's plant, shorter (01d-season.js seasonUp).
    rises: { leaf: true, budded: true },
  };
  if (typeof module !== 'undefined') module.exports = { stage: stage, STAGES: STAGES };
})();

// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── Smooth aster, made by hand (V4.48, F369) ────────────────────────────────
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
// **Through the year**, from the months recorded for it (flowering August to
// October): leafy stems; green buds in July; the first heads; full flower in
// September; in October heads still open among the brushes; brown stems
// holding the brushes in the snow.
//
// Estimates, stated (P9): the stems of a grown plant (six), the heads a stem
// carries (about nine), the rays of a head (16 to 22; the flora says 15 to
// 30), and every colour here, read off the photographs by eye and by the
// owner's clicks.

(function () {
  let K = null;
  function colours() {
    if (!K) {
      K = {
        ray0: handRgb('#ab96ea'), ray1: handRgb('#7b63d4'), rayB: handRgb('#a291de'),
        disc: handRgb('#e3c540'), discOld: handRgb('#8e3a58'), discDeep: handRgb('#9a7a1e'),
        cup0: handRgb('#c6d2aa'), cup1: handRgb('#4f7b3a'),
        stem0: handRgb('#7a4a52'), stem1: handRgb('#7f9a66'), dry: handRgb('#7d6a55'),
        pappus: handRgb('#e9dcc4'), spent: handRgb('#9a8d86'),
      };
    }
    return K;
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
    for (let row = 0; row < 2; row++) {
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

  // A head at `o` facing `ax`. `state`: 'bud', 'open', 'spent' (the rays
  // curled and grey) or 'seed' (the brush).
  function head(B, o, ax, R, state, dry, rnd) {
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
    const old = state === 'spent' ? 1 : rnd();
    handLathe(B.pig, top, ax, B.whole() ? [[-R * 0.15, R * 0.62], [R * 0.12, R * 0.6], [R * 0.34, R * 0.36], [R * 0.42, 0]]
      : [[-R * 0.15, R * 0.62], [R * 0.42, 0]], B.n(6, 4),
              (k, an) => handLit(handMix(C.discDeep, old > 0.55 ? C.discOld : C.disc, 0.4 + 0.6 * k), 0.2));
    if (B.whole()) {
      for (let i = 0; i < 10; i++) {
        const d = handRing(ax, i * 2.39996, 0.1 + 0.85 * Math.sqrt((i + 0.5) / 10)).t;
        const red = old > 0.25 && (i * 7 + Math.floor(old * 10)) % 10 < old * 9 && i < 10 * (0.3 + old);
        handLathe(B.pig, _hdAdd(top, _hdMul(d, R * 0.3)), _hdUnit(_hdAdd(d, _hdMul(ax, 1.2))),
                  [[0, R * 0.11], [R * 0.3, R * 0.12], [R * 0.42, 0]], 3,
                  () => handLit(red ? C.discOld : C.disc, 0.3));
      }
    }
    // The rays: straps with blunt ends, unevenly spaced, some on edge.
    const n = B.n(16 + Math.floor(rnd() * 7), 9), spent = state === 'spent';
    for (let k = 0; k < n; k++) {
      const f = handRing(ax, (k + (rnd() - 0.5) * 0.55) / n * 6.2832, 1.42 + 0.22 * rnd());
      const l = R * (2.9 + 0.8 * rnd()) * (spent ? 0.75 : 1), tw = (rnd() - 0.5) * (rnd() < 0.2 ? 2.2 : 0.5);
      handSheet(B.pig, _hdAdd(top, _hdMul(f.r, R * 0.5)), f.t, f.n, {
        len: l, wid: R * 0.6 * B.n(1, 2.3), rows: B.n(3, 1), cols: 1,
        profile: handOutline(0.55, 0.5, 0.42, 0.7),
        bend: spent ? [0.2, 1.9 + rnd()] : [0.12, -0.3 - 0.3 * rnd()], cup: spent ? 1 : -0.4, twist: (x) => tw * x,
        col: (x, u) => {
          const c = spent ? handMix(C.ray1, C.spent, 0.55) : handMix(C.ray0, C.ray1, 0.2 + 0.8 * x);
          const v = 1 + 0.06 * Math.cos(u * 3.1);
          return [c[0] * v, c[1] * v, c[2] * v, 0.55];
        },
        back: () => (spent ? C.spent : C.rayB) });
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
    const mix = STAGES[st], dry = st === 'dry', R = 0.0037 * B.n(1, 1.35);   // the bell's radius: a head 2.7 cm across
    const stems = B.n(o.v ? 6 : 7, 4);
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
      handLeaf(B, q.at, f.t, f.n, { len: len, wid: len * wide, stalk: 0, peak: 0.3, foot: 0.5, tip: 1.3,
                                    rise: 0.25, droop: 0.25 + 0.3 * rnd(), fold: 0.3, shade: 0.82 + 0.22 * rnd(),
                                    rows: 5, cols: 2 });
    };
    const tube = (pts, r0, r1, red) => handTube(B.pig, pts, (k) => r0 + (r1 - r0) * k, B.n(5, 3), (k) => {
      const c = dry ? C.dry : handMix(C.stem0, C.stem1, Math.min(1, red + k * (1 - red) * 1.4));
      return [c[0], c[1], c[2], 0.1];
    });
    for (let i = 0; i < stems; i++) {
      const az = i * 2.39996 + rnd() * 0.5, out = Math.sqrt((i + 0.5) / stems);
      const c0 = [Math.cos(az) * W * 0.2 * out, 0, Math.sin(az) * W * 0.2 * out];
      const len = H * (0.78 + 0.2 * rnd()), d0 = handDir(az, 1.571 - 0.04 - 0.1 * out);
      const pts = handPath(c0, d0, _hdUnit(_hdLerp(d0, [0, 1, 0], 0.6)), len, B.n(8, 4), 1);
      tube(pts, 0.0028, 0.0012, 0);
      if (!dry) {
        const n = B.n(26, 12);
        for (let j = 0; j < n; j++) {
          const k = 0.07 + 0.7 * (j / (n - 1));
          leafOn(handAlong(pts, k), j * 2.39996 + i, 0.85 + 0.3 * rnd(),
                 Math.min(0.12, H * 0.115) * (1 - 0.5 * k) * (0.85 + 0.3 * rnd()), 0.25 * B.n(1, 1.3));
        }
      }
      put(handAlong(pts, 1).at, handAlong(pts, 1).dir);
      // The spray: branches from the upper half, each with a head at its tip and on side stalks.
      const branches = mix ? B.n(6, 3) : 0;
      for (let b = 0; b < branches; b++) {
        const k = 0.5 + 0.42 * (b / branches) + 0.03 * rnd(), q = handAlong(pts, k);
        const f = handRing(q.dir, b * 2.39996 + i * 2, 0.7 + 0.2 * rnd());
        const bl = len * (0.22 - 0.13 * (b / branches)) * (0.8 + 0.4 * rnd());
        const bp = handPath(q.at, f.t, _hdUnit(_hdLerp(f.t, [0, 1, 0], 0.55)), bl, B.n(4, 2), 1);
        tube(bp, 0.0012, 0.0008, 0.5);
        if (!dry) { leafOn(handAlong(bp, 0.05), rnd() * 6, 1.0, 0.04, 0.22); leafOn(handAlong(bp, 0.45), rnd() * 6, 0.9, 0.025, 0.22); }
        const bt = handAlong(bp, 1);
        put(bt.at, bt.dir);
        const sides = B.whole() ? (bl > 0.1 ? 3 : 2) : 1;
        for (let s = 0; s < sides; s++) {
          const q2 = handAlong(bp, 0.35 + 0.22 * s), f2 = handRing(q2.dir, s * 2.6 + b, 0.6 + 0.3 * rnd());
          const sp = handPath(q2.at, f2.t, _hdUnit(_hdLerp(f2.t, [0, 1, 0], 0.5)), 0.02 + 0.025 * rnd(), 2, 1);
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

  HAND_MODELS['symphyotrichum laeve'] = {
    key: 'symphyotrichum laeve', variants: 2, leaf: '#6f9068', stage: stage, build: build,
    rises: { leaf: true, budded: true },
  };
  if (typeof module !== 'undefined') module.exports = { stage: stage, STAGES: STAGES };
})();

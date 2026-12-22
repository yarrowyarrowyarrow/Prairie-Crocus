// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── Wild blue flax, made by hand (V4.55, F369) ──────────────────────────────
//
// *Linum lewisii*, in 28% of Plan My Yard's test plans. The owner, on the
// reference page, 21 December 2026: *"Wild flax often doesn't have as many
// flowers. Petals ought to be more round."* (Ticked as most wrong: habit,
// place, cluster, count, petals.)
//
// Built on 15j-byhand.js's pen, from the photographs the owner picked
// (iNaturalist photo ids):
//
//   * **the flower** (49107303, 516779906): a shallow bowl two and a half
//     centimetres across, facing out of the plant and up. Five petals, each a
//     wedge from a narrow foot to a broad round end, over three quarters as
//     wide as long, lying over one another for their lower half; blue-violet,
//     deeper at the foot, lined with darker veins that fade before the edge;
//     a pale ring round a small yellow throat, five pale anthers standing in
//     it;
//   * **the bud and the seed case** (85077472, 463227819; 417498316,
//     301976198, 255316570): the buds small green eggs, blue at the tip,
//     hanging from the arched end of each flowering branch; below the flower
//     of the day, round seed cases the size of a pea held out on thread
//     stalks, green and then straw;
//   * **the leaf** (301976198, 85077472): narrow as a grass blade and two
//     centimetres long, without a stalk, held up along the stem and crowded
//     all the way up it, smaller toward the top;
//   * **the plant** (49107299, 463227819): a vase of wiry stems from one
//     crown, close at the ground and leaning apart in straight lines, each
//     forking near its top into two or three flowering branches. A branch
//     opens one flower at a time, and not every branch has one open: that is
//     the owner's note, and about sixteen are open on a grown plant here
//     where the general layers drew a dome of a hundred.
//
// **Through the year**, from the months recorded for it (flowering June to
// August): leafy stems with nodding tips; hanging buds in May; a flower or
// none to a branch in June and July, buds above it and the first green seed
// cases below; in August mostly seed cases and the last few flowers; the
// cases straw-coloured on the stems; and the stems holding them, leafless,
// through the winter.
//
// Estimates, stated (P9): the stems of a grown plant (eighteen; the catalogue
// records 48 flowering stems, which is its branches), the leaves on one
// (46, of sixty or more in the photographs), the flowers open at once, and
// every colour here, read off the photographs by eye and by the owner's
// clicks (the petal's foot and tip, the throat, the seed case, the leaf).

(function () {
  let K = null;
  function colours() {
    if (!K) {
      K = { p0: handRgb('#565cb5'), p1: handRgb('#7b86d5'), vein: handRgb('#3d4494'), under: handRgb('#8f97d8'),
            eye: handRgb('#d6cf62'), pale: handRgb('#c4c9ea'), anther: handRgb('#f1efe2'), sepal: handRgb('#7d9a58'), stem: handRgb('#869a62'),
            green: handRgb('#8ea458'), tan: handRgb('#b0ad8c'), dry: handRgb('#a39068') };
    }
    return K;
  }

  // A petal's width along it: a wedge from a narrow foot to its widest past
  // the middle, then the arc of a circle to a broad round end.
  const PETAL = (x) => (x < 0.6 ? 0.14 + 0.86 * Math.pow(Math.sin(1.5708 * x / 0.6), 1.25)
    : Math.max(0.12, Math.sqrt(Math.max(0, 1 - Math.pow((x - 0.6) / 0.4, 2)))));

  // A flower at `o`, its face to `ax`; `P` is a petal's length.
  function flower(B, o, ax, P, rnd) {
    const C = colours(), spin = rnd() * 6.283, lean = 0.92 + 0.2 * rnd();     // a saucer, not a funnel
    if (!B.whole()) {
      // The light plant is a shadow and a handle: five tabs.
      for (let k = 0; k < 5; k++) {
        const f = handRing(ax, spin + k * 1.2566, 1.15);
        handSheet(B.pig, o, f.t, f.n, { len: P, wid: P * 0.9, rows: 1, cols: 1, profile: (x) => 0.3 + 0.7 * x,
                                        col: () => handLit(C.p1, 0.7) });
      }
      return;
    }
    // Deeper at the foot, lined with veins that fade before the edge, yellow in the throat.
    const tint = (x0, x1) => (x, u) => {
      const X = x0 + (x1 - x0) * x;
      let c = handMix(C.p0, C.p1, Math.pow(X, 0.8));
      if (Math.round((u + 1) * 4) % 2 === 1) c = handMix(c, C.vein, 0.75 * Math.max(0, 1 - X * 1.05));
      c = handMix(c, C.pale, 0.55 * Math.max(0, 1 - Math.abs(X - 0.19) / 0.17));
      return handLit(X < 0.1 ? handMix(C.eye, c, X / 0.1) : c, 0.7);
    };
    for (let k = 0; k < 5; k++) {
      // A petal is two sheets end to end, so its round end has rows of its
      // own: one sheet's rows are evenly spaced and its last closes to a point.
      const f = handRing(ax, spin + k * 1.2566 + (rnd() - 0.5) * 0.12, lean), ph = k * 2.1;
      const a = handSheet(B.pig, _hdAdd(o, _hdMul(f.r, P * 0.05)), f.t, f.n, {
        len: P * 0.74, wid: P * 0.84, rows: 4, cols: 8, profile: (x) => PETAL(0.74 * x), bend: [0, -0.45], cup: 0.32,
        wave: { amp: 0.12, k: 0.4, ph: ph }, col: tint(0, 0.74), back: () => C.under });
      handSheet(B.pig, a.at, a.dir, a.up, {
        len: P * 0.26, wid: P * 0.84, rows: 3, cols: 8, profile: (x) => PETAL(0.74 + 0.26 * x), bend: [0, -0.12], cup: 0.32,
        wave: { amp: 0.12, k: 0.14, ph: ph + 2.513 }, col: tint(0.74, 1), back: () => C.under });
    }
    // Five sepals behind; in the throat the seed case to be, a style, and five stamens with pale anthers.
    for (let k = 0; k < 5; k++) {
      const s = handRing(ax, spin + k * 1.2566 + 0.63, 1.0);
      handSheet(B.pig, _hdAdd(o, _hdMul(ax, -P * 0.02)), s.t, s.n, {
        len: P * 0.36, wid: P * 0.2, rows: 1, cols: 1, profile: (x) => 1 - 0.7 * x, col: () => handLit(C.sepal, 0.25) });
      const f = handRing(ax, spin + k * 1.2566 + 0.63, 0.4), tip = _hdAdd(o, _hdMul(f.t, P * 0.36));
      handTube(B.pig, [_hdAdd(o, _hdMul(ax, P * 0.05)), tip], P * 0.012, 3, handLit(C.anther, 0.5));
      handLathe(B.pig, tip, f.t, handEgg(P * 0.1, P * 0.036, 2, 1, 0.8), 4, () => handLit(C.anther, 0.4));
    }
    handLathe(B.pig, o, ax, [[0, P * 0.05], [P * 0.09, P * 0.075], [P * 0.19, 0]], 5, () => handLit(C.eye, 0.3));
    handTube(B.pig, [_hdAdd(o, _hdMul(ax, P * 0.15)), _hdAdd(o, _hdMul(ax, P * 0.42))], P * 0.014, 3, handLit(C.anther, 0.5));
  }

  // A bud, `s` long: an egg of sepals, the rolled petals blue at its tip.
  function bud(B, o, ax, s) {
    const C = colours();
    handLathe(B.pig, o, ax, handEgg(s, s * 0.3, B.n(4, 2), 0.8, 0.85), B.n(5, 3),
              (k) => handLit(handMix(C.sepal, C.p1, Math.max(0, k - 0.5) * 2), 0.3));
  }

  // A seed case `D` across: a globe with a small beak, five sepals clasping its foot.
  function capsule(B, o, ax, D, c) {
    const C = colours();
    handLathe(B.pig, o, ax, handEgg(D, D * 0.5, B.n(5, 2), 1, 0.55), B.n(6, 4),
              (k, an) => handLit(handMix(c, C.dry, (k > 0.9 ? 0.5 : 0) + 0.18 * (0.5 + 0.5 * Math.cos(an * 5))), 0.25));
    if (!B.whole()) return;
    for (let k = 0; k < 5; k++) {
      const f = handRing(ax, k * 1.2566, 1.0);
      handSheet(B.pig, o, f.t, f.n, { len: D * 0.5, wid: D * 0.3, rows: 1, cols: 1, profile: (x) => 1 - 0.75 * x,
                                      bend: [0.5, 0.5], col: () => handLit(handMix(c, C.sepal, 0.4), 0.25) });
    }
  }

  // A line from `a` to `b` that bows toward `c`, in `n` steps.
  function arc(a, c, b, n) {
    const pts = [];
    for (let i = 0; i <= n; i++) { const x = i / n; pts.push(_hdLerp(_hdLerp(a, c, x), _hdLerp(c, b, x), x)); }
    return pts;
  }

  // What stands at the `j`th place of `m` up a flowering branch (0 the
  // lowest), by stage. `r` is the branch's own number and `b` which branch of
  // its stem (0 the stem's own end). A branch flowers from the bottom up, one
  // flower at a time, and not every branch has one open: the stem's own end
  // on three days in five, a side branch on one.
  const STAGES = {
    leaf:   null,
    bud:    (j, m) => (j >= m - 4 ? 'bud' : ''),
    flower: (j, m, r, b) => {
      const at = r % 3;
      return j < at ? 'green' : j > at ? 'bud' : r % 5 < (b ? 1 : 3) ? 'open' : 'bud';
    },
    late:   (j, m, r) => (j < m - 4 ? 'ripe' : j < m - 2 ? 'green' : j > m - 2 ? 'bud' : r % 5 === 0 ? 'open' : 'green'),
    seed:   () => 'ripe',
    dry:    () => 'ripe',
  };

  function build(B, o) {
    const rnd = o.rnd, H = o.H, W = o.W, st = o.stage in STAGES ? o.stage : 'leaf', C = colours();
    const what = STAGES[st], dry = st === 'dry', nods = st === 'bud' || st === 'flower' || st === 'late';
    const P = Math.min(0.0145, H * 0.029), sc = handLit(dry ? C.dry : C.stem, 0.15);
    const stems = B.n(o.v ? 16 : 18, 6);
    for (let i = 0; i < stems; i++) {
      // Placed by where a stem forks into its flowering branches, in a
      // sunflower's order over the plant's top, and run back to the crown: a
      // vase, close at the ground.
      const az = i * 2.39996 + rnd() * 0.5, share = Math.sqrt((i + 0.5) / stems), rr = W * 0.33 * share;
      const top = H * (0.62 + 0.2 * rnd()) * (1 - 0.14 * share * share);
      const fork = [Math.cos(az) * rr, top, Math.sin(az) * rr];
      let pts = arc([fork[0] * 0.2, 0, fork[2] * 0.2], [fork[0] * 0.6, top * 0.5, fork[2] * 0.6], fork, B.n(8, 3));
      if (!what) {
        // Before its buds a shoot's tip hangs over.
        const e = handAlong(pts, 1);
        pts = pts.concat(handPath(e.at, e.dir, handDir(az + rnd() * 3, -0.4), Math.min(0.06, H * 0.12), B.n(4, 2), 1.4).slice(1));
      }
      handTube(B.pig, pts, (k) => 0.0011 * (1 - 0.45 * k), 3, sc);
      if (!dry) {
        // Narrow leaves held up along the stem, crowded all the way, smaller toward the top.
        handLeaves(B, pts, { n: B.n(st === 'seed' ? 32 : 46, 7), from: 0.07, to: 0.98, lean: (k) => 0.58 - 0.16 * k, leaf: (k) => {
          const l = Math.min(0.022, H * 0.044) * (1 - 0.45 * k) * (0.8 + 0.4 * rnd());
          return { len: l, wid: Math.max(0.0018, l * 0.11) * B.n(1, 2), stalk: 0, peak: 0.4, foot: 0.55, tip: 1.5, rise: 0.05,
                   droop: 0.1 + 0.25 * rnd(), fold: 0.25, veins: 'par', shade: 0.82 + 0.24 * rnd(), rows: 3, cols: 1 };
        } }, rnd);
      }
      // The flowering branches: the stem's own end, and one or two from just under it.
      const branches = what ? B.n(i % 3 === 2 ? 3 : 2, 1) : 0;
      for (let b = 0; b < branches; b++) {
        const r = i * 7 + b * 3, q = handAlong(pts, 1 - 0.13 * b);
        const d0 = b ? handRing(q.dir, b * 2.6 + i, 0.5 + 0.2 * rnd()).t : q.dir;
        const wa = b ? Math.atan2(d0[2], d0[0]) : az + (rnd() - 0.5) * 2;
        const len = Math.min(0.11, H * 0.21) * (b ? 0.75 : 1) * (0.75 + 0.4 * rnd()) * (st === 'bud' ? 0.6 : 1);
        // Its end arches over while buds hang from it, and straightens in seed.
        const rp = handPath(q.at, d0, nods ? handDir(wa, st === 'late' ? -0.2 : -0.8) : _hdUnit(_hdLerp(d0, [0, 1, 0], 0.4)),
                            len, B.n(6, 2), 2.2);
        handTube(B.pig, rp, 0.00045, 3, sc);
        const m = B.n(5 + r % 3, 2);
        for (let j = 0; j < m; j++) {
          const w = what(j, m, r, b);
          if (!w) continue;
          const q2 = handAlong(rp, 0.16 + 0.8 * j / (m - 1)), f = handRing(q2.dir, j * 2.39996 + r, w === 'bud' ? 0.6 : 0.95);
          const wa2 = Math.atan2(f.r[2], f.r[0]);
          if (B.whole() && !dry) {
            const g = handRing(q2.dir, j * 2.39996 + r, 0.7);
            handLeaf(B, q2.at, g.t, g.n, { len: 0.008, wid: 0.0016, stalk: 0, peak: 0.4, foot: 0.5, tip: 1.5, droop: 0.2,
                                           fold: 0.2, veins: 'par', shade: 0.9, rows: 2, cols: 1 });
          }
          // A flower's stalk stands; a bud's hangs; a seed case is held out on a long one.
          const to = w === 'open' ? handDir(wa2, 1.0) : w === 'bud' ? handDir(wa2, -1.1) : handDir(wa2, -0.25);
          const sp = handPath(q2.at, f.t, to, (w === 'open' ? 0.019 : w === 'bud' ? 0.009 : 0.021) * (0.8 + 0.4 * rnd()),
                              B.n(3, 1), 1.2);
          handTube(B.pig, sp, 0.0003, 3, sc);
          const e = handAlong(sp, 1);
          if (w === 'open') flower(B, e.at, handDir(Math.atan2(e.at[2], e.at[0]) + (rnd() - 0.5) * 1.4, 0.45 + 0.6 * rnd()), P * (0.92 + 0.16 * rnd()), rnd);
          else if (w === 'bud') bud(B, e.at, e.dir, 0.0065);
          else capsule(B, e.at, e.dir, 0.0065, dry ? C.dry : w === 'ripe' ? C.tan : C.green);
        }
      }
    }
  }

  function stage(p, month) {
    if (typeof diedBack === 'function' && diedBack(p, month)) return 'dry';
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    const ph = handPhase(month, p.bloom_start || 6, p.bloom_end || 8);
    if (ph < -1.5) return 'leaf';
    if (ph < 0) return 'bud';
    if (ph < 0.75) return 'flower';
    if (ph <= 1) return 'late';
    return 'seed';
  }

  HAND_MODELS['linum lewisii'] = {
    key: 'linum lewisii', variants: 2, leaf: '#7c9a58', stage: stage, build: build,
    rises: { leaf: true, bud: true },
    // Wiry stems and leaves a millimetre or two wide: its far pictures are taken finer (V4.56).
    card: { texel: 0.0025 },
  };
  if (typeof module !== 'undefined') module.exports = { stage: stage, STAGES: STAGES };
})();

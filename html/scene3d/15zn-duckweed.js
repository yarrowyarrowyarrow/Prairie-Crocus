// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The Ivy-leaved Duckweed, made by hand (V4.75, F369) ─────────────────────
//
// *Lemna trisulca*. The owner, on the reference page, 21 December 2026:
// *"Plant should be a little more dense"*. It was some hundred fronds on open
// water; it is some two thousand.
//
// What the photographs show (iNaturalist, each the owner's own pick), sizes
// scaled from the finger in 519072879:
//
//   * **a frond** (519072879): a thin pointed oval 7 to 10 mm long and 3 or 4
//     wide, on a pale stalk of its own. Two young ones, still joined to its
//     sides near the foot, make a star of three points: the ivy leaf of its
//     name. Bright green, olive and near-black brown lie side by side, all wet;
//   * **a chain** (502166385): star, thread, and the next star at a right angle
//     to it;
//   * **the drift** (449080189 from above, 455527915 lifted out): a tangle that
//     all but closes over the water in its middle and trails off in single
//     chains at its edge, the fronds pointing every way, those near the surface
//     pale and those under them dark.
//
// It floats a little under the surface. A pond here is an opaque sheet, so all
// of it is laid in the few millimetres above that, and what lies lowest is
// coloured as if seen through water. `afloat` (15j-byhand.js): at a distance it
// is its light mat and not a picture on a card, half of which would be under.
//
// Its flower is a fraction of a millimetre across, no flowering is recorded for
// it, and none is drawn. How many fronds a plant 15 cm across has is an
// estimate.

(function () {
  // Metres, but where a share is said.
  const FROND = { len: [0.0068, 0.0102], wide: 0.38, stalk: [0.45, 1.6], thread: 0.00045, deep: 0.0066 };
  // Its colours over the leaf's green, and how many are of each.
  const HUES = [[0.16, [1.3, 1.24, 1.35]], [0.42, [0.98, 1.02, 0.88]], [0.66, [0.72, 0.9, 0.7]], [0.84, [0.6, 0.54, 0.4]], [1, [0.2, 0.12, 0.14]]];
  const STAGES = { leaf: { cover: 0.6 }, mat: { cover: 1 }, rest: { cover: 0.25 } };
  // The light one's hues, of the whole one's: what shows of that from above, where its lower fronds are in the shade of the rest.
  const SEEN = [0.58, 0.655, 0.74];
  const flat = (az) => [Math.cos(az), 0, Math.sin(az)];

  // One frond from the end of its stalk at `at` toward `az`, `L` long, its two
  // halves folded a little on the midrib.
  function blade(B, at, az, L, tint, rnd) {
    const P = B.leaf, tilt = 0.3 * (rnd() - 0.5), roll = 0.5 * (rnd() - 0.5), T = _hdUnit(_hdAdd(flat(az), [0, tilt, 0])), S = _hdUnit(_hdAdd(flat(az + 1.5708), [0, roll, 0]));
    const w = L * FROND.wide * 0.5 * (0.85 + 0.3 * rnd()), curl = 0.24 * (rnd() - 0.4), fold = 0.3 * (rnd() - 0.3), skew = 0.18 * (rnd() - 0.5), base = P.pos.length / 3;
    const put = (x, u, half) => {
      const q = _hdAdd(at, _hdAdd(_hdMul(T, L * x), _hdMul(S, w * (half * u + skew * Math.sin(3 * x)))));
      q[1] = Math.max(0.0006, q[1] + L * curl * x * x + w * half * fold * Math.abs(u));
      const v = (u ? 0.94 : 1.14) * (1.1 - 0.16 * x);
      _hdVert(P, q, _hdMul(tint, v), 9, 0);
    };
    put(0, 0, 0);
    for (const [x, half] of [[0.2, 0.74], [0.46, 1], [0.76, 0.66]]) for (const u of [-1, 0, 1]) put(x, u, half);
    put(1, 0, 0);
    P.idx.push(base, base + 2, base + 1, base, base + 3, base + 2);
    for (let i = 0; i < 2; i++) {
      const a = base + 1 + i * 3;
      for (const j of [a, a + 1]) P.idx.push(j, j + 1, j + 3, j + 1, j + 4, j + 3);
    }
    P.idx.push(base + 7, base + 8, base + 10, base + 8, base + 9, base + 10);
  }

  // A star and what grows from it: a frond on its thread from `at` toward `az`,
  // and at each side of it a young one, or the thread of the next star.
  // Returns how many fronds that made.
  function chain(B, at, az, L, young, more, low, rnd) {
    const y = low + 0.0012 * (rnd() - 0.5), long = young ? 0.12 : FROND.stalk[0] + (FROND.stalk[1] - FROND.stalk[0]) * rnd() * rnd(), T = flat(az), foot = _hdAdd(at, _hdMul(T, L * long));
    foot[1] = Math.max(0.0008, y);
    // Lower is darker, and bluer: seen through the water over it.
    const h = rnd(), hue = HUES.find((q) => h <= q[0])[1], d = Math.max(hue[0] < 0.3 ? 0.55 : 0, 0.14 + 0.92 * Math.pow(Math.min(1, y / FROND.deep), 2)), v = 0.8 + 0.4 * rnd(), tint = [hue[0] * d * (0.6 + 0.4 * d) * v, hue[1] * d * v, hue[2] * (0.12 + 0.88 * d) * v];
    if (!young) {
      const s = _hdMul(flat(az + 1.5708), FROND.thread / 2), P = B.leaf, b = P.pos.length / 3, c = [tint[0] * 1.5, tint[1] * 1.35, tint[2] * 1.5];
      for (const [p, u] of [[at, -1], [at, 1], [foot, 1], [foot, -1]]) _hdVert(P, _hdAdd(p, _hdMul(s, u)), c, 9, 0);
      P.idx.push(b, b + 1, b + 2, b, b + 2, b + 3);
    }
    blade(B, foot, az, L, tint, rnd);
    let made = 1;
    if (young) return made;
    const node = _hdAdd(foot, _hdMul(T, L * 0.26));
    for (const s of [1, -1]) {
      const k = rnd(), turn = az + s * (1.05 + 0.5 * rnd());
      if (k < 0.56) made += chain(B, node, turn, L * (0.6 + 0.24 * rnd()), true, 0, y, rnd);
      else if (k < 0.93 && more > 0) made += chain(B, node, turn, L * (0.86 + 0.24 * rnd()), false, more - 1, y, rnd);
    }
    return made;
  }

  function build(B, o) {
    const rnd = o.rnd, R = o.W / 2, S = STAGES[o.stage] || STAGES.mat, whole = B.whole(), a = rnd() * 6.283, b = rnd() * 6.283, c = rnd() * 6.283;
    // The drift's own edge: in and out, never a circle.
    const edge = (az) => R * (0.84 + 0.13 * Math.sin(2 * az + a) + 0.09 * Math.sin(3 * az + b) + 0.06 * Math.sin(7 * az + c));
    const want = Math.min(whole ? 2600 : 560, (whole ? 2100 : 250) * S.cover * Math.pow(o.W / 0.15, 2)), len = () => FROND.len[0] + (FROND.len[1] - FROND.len[0]) * rnd();
    for (let made = 0; made < want;) {
      // Thickest in the middle; the lowest first, so that what is on top is the last of all.
      const az = rnd() * 6.283, r = edge(az) * Math.pow(rnd(), 0.56) * (whole ? 1 : 1.12), p = _hdMul(flat(az), r), low = 0.001 + (FROND.deep - 0.001) * Math.pow(made / want, 0.8) * (0.75 + 0.25 * rnd());
      if (whole) { p[1] = low; made += chain(B, p, rnd() * 6.283, len(), false, 2, low, rnd); continue; }
      const h = rnd(), hue = HUES.find((q) => h <= q[0])[1].map((c, i) => c * SEEN[i]), L = len() * 1.5;
      p[1] = low;
      handStar(B.leaf, p, [0, 1, 0], rnd() * 6.283, 3, [L, 0], [L * 0.26, 0.0004], hue, _hdMul(hue, 0.9), 0.2);
      made++;
    }
  }

  function stage(p, month) {
    if (typeof diedBack === 'function' && diedBack(p, month)) return 'rest';
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    const ph = handPhase(month, p.bloom_start || 6, p.bloom_end || 9);
    return ph >= 0 && ph <= 1 ? 'mat' : 'leaf';
  }

  HAND_MODELS['lemna trisulca'] = {
    key: 'lemna trisulca', variants: 2, leaf: '#66803c', under: ['#8fa56c', 0.35], skin: 'glossy', stage: stage, flowerless: true, afloat: true,
    build: build,
  };
  if (typeof module !== 'undefined') module.exports = { stage: stage, STAGES: STAGES };
})();

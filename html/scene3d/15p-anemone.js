// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── Canada anemone, made by hand (V4.49, F369) ──────────────────────────────
//
// *Anemonastrum canadense*. The owner, on the reference page, 21 December
// 2026: *"The leaves are more intricate and unique in shape than is currently
// reflected. The lobes of the flowers ought to be more round than pointy."*
// Drawn until now as flat stars of leaf with a small pointed flower on a wire.
//
// Built on 15j-byhand.js's pen, from the photographs the owner picked
// (iNaturalist photo ids):
//
//   * **the flower** (162600164, 409722310, 615312558): five white sepals,
//     broad and round at the end, a little unequal, opening to a shallow
//     bowl; at the middle a green dome of pistils in a ring of yellow
//     stamens. It stands alone on a long thin stalk;
//   * **the leaf** (416823327, 509262183, 479264148, 426058643): cut to its
//     foot into five wedges, each wedge cut again into pointed, sharply
//     toothed lobes, the veins pressed in; held level on a straight stalk,
//     so a patch is a floor of them at one height;
//   * **the stem** (162600164, 651863520): one whorl of three stalkless
//     leaves like the others but longer in the finger, and the flower's
//     stalk rising from its middle; often a second, later flower beside it;
//   * **the fruit** (45660363): a round bur of flat green seeds, each with a
//     beak, browning.
//
// **Through the year**, from the months recorded for it (flowering May to
// July, in seed to August): the leaves coming up; buds and the first
// flowers; full flower; the last flowers among green burs; brown burs; the
// leaves alone; last year's flat in winter.
//
// Estimates, stated (P9): the flowering stems in a grown patch (nine, or
// eight: the catalogue records six), the leaves from the ground (34), the
// stamens drawn (36), and every colour here, read off the photographs by eye
// and by the owner's clicks.

(function () {
  let K = null;
  function colours() {
    if (!K) {
      K = {
        white: handRgb('#f8f8f1'), foot: handRgb('#e6ecc8'), under: handRgb('#ecefe0'),
        dome0: handRgb('#93ad3e'), dome1: handRgb('#c6cf58'), anther: handRgb('#ecd23c'), fil: handRgb('#eef1d2'),
        stem: handRgb('#7b9a55'), bud: handRgb('#dfe6c8'),
        bur0: handRgb('#a3ad42'), bur1: handRgb('#8a6c46'),
      };
    }
    return K;
  }

  // One wedge of a leaf: a toothed point, and a shorter one each side of it.
  function wedge(B, at, d, up, len, shade, rnd) {
    handLeaf(B, at, d, up, { len: len, wid: len * 0.5 * B.n(1, 1.3), stalk: 0, peak: 0.62, foot: 0.2, tip: 1.3, teeth: 3,
                             rise: 0.06, droop: 0.3 + 0.25 * rnd(), fold: 0.3, shade: shade, rows: 6, cols: 2 });
    const from = _hdAdd(at, _hdMul(d, len * 0.4));
    for (let s = -1; s <= 1; s += 2) {
      handLeaf(B, from, _hdTurn(d, up, s * (0.5 + 0.12 * rnd())), up, {
        len: len * 0.6, wid: len * 0.32, stalk: 0, peak: 0.45, foot: 0.55, tip: 1.3, teeth: 2,
        droop: 0.35 + 0.25 * rnd(), fold: 0.3, shade: shade * 0.97, rows: 4, cols: 2 });
    }
  }
  // A blade at `at`: `parts` wedges fanned over `fan` radians about `dir`.
  function blade(B, at, dir, up, len, parts, fan, shade, rnd) {
    for (let k = 0; k < parts; k++) {
      const a = (k / (parts - 1) - 0.5) * fan + (rnd() - 0.5) * 0.12;
      wedge(B, at, _hdTurn(dir, up, a), up, len * (1 - 0.14 * Math.abs(a)) * (0.92 + 0.16 * rnd()), shade, rnd);
    }
  }

  // The flower on the top of its stalk: `open` 0.3 a bowl, 1 nearly flat.
  function flower(B, o, ax, L, open, rnd) {
    const C = colours(), n = rnd() < 0.15 ? 6 : 5, spin = rnd() * 6.283;
    for (let k = 0; k < n; k++) {
      const f = handRing(ax, spin + k / n * 6.2832 + (rnd() - 0.5) * 0.15, 0.85 + 0.42 * open);
      const len = L * (k % 2 ? 0.86 : 1) * (0.94 + 0.12 * rnd());
      handSheet(B.pig, _hdAdd(o, _hdMul(f.r, L * 0.07)), f.t, f.n, {
        len: len, wid: len * 0.82, rows: B.n(5, 2), cols: B.n(3, 1),
        profile: handOutline(0.58, 0.3, 0.5, 1.1),             // round at the end, as the owner asks
        bend: [0.1, 0.38 - 0.3 * open], cup: 0.32, wave: { amp: 0.06, k: 1.1, ph: k * 1.7 },
        col: (x, u) => {
          const c = handMix(C.foot, C.white, Math.min(1, x * 3.2));
          const v = 1 - 0.035 * (0.5 + 0.5 * Math.cos(u * 14)) * (1 - x * 0.6);
          return [c[0] * v, c[1] * v, c[2] * v, 0.8];
        },
        back: () => C.under });
    }
    // The green dome of pistils, in its ring of stamens.
    const R = L * 0.17 * B.n(1, 1.5);
    handLathe(B.pig, o, ax, [[0, R * 0.6], [R * 0.5, R], [R * 1.1, R * 0.75], [R * 1.45, 0]], B.n(8, 5),
              (k) => handLit(handMix(C.dome0, B.whole() ? C.dome1 : C.anther, k), 0.2));
    if (!B.whole()) return;
    for (let i = 0; i < 36; i++) {
      const d = handRing(ax, i * 2.39996 + rnd() * 0.3, 0.85 + 0.6 * rnd()).t;
      const e = handSheet(B.pig, _hdAdd(o, _hdMul(ax, R * 0.3)), d, ax, {
        len: L * (0.3 + 0.14 * rnd()), wid: L * 0.014, rows: 1, cols: 1, profile: () => 1,
        col: () => handLit(C.fil, 0.5) });
      handLathe(B.pig, e.at, e.dir, [[0, 0], [L * 0.035, L * 0.026], [L * 0.07, 0]], 3, () => handLit(C.anther, 0.3));
    }
  }

  // The bur: a ball of flat seeds, each with its beak. `ripe` 0 green, 1 brown.
  function bur(B, o, ax, r, ripe, rnd) {
    const C = colours(), c = handMix(C.bur0, C.bur1, ripe);
    handLathe(B.pig, o, ax, handEgg(r * 2, r, B.n(5, 3), 1, 0.75), B.n(8, 5), (k) => handLit(handMix(c, C.bur0, 0.2 * k), 0.15));
    if (!B.whole()) return;
    const mid = _hdAdd(o, _hdMul(ax, r));
    for (let i = 0; i < 30; i++) {
      const d = handRing(ax, i * 2.39996, 0.2 + 2.5 * Math.sqrt((i + 0.5) / 30)).t;
      handLathe(B.pig, _hdAdd(mid, _hdMul(d, r * 0.8)), d, [[0, r * 0.22], [r * 0.3, r * 0.12], [r * 0.75, 0]], 3,
                () => handLit(c, 0.15));
    }
  }

  // What each flowering stem carries, by stage: nothing ('' is the whorl of
  // leaves alone), a bud, a flower, or a bur and how ripe.
  const STAGES = {
    leaf:   { stems: () => '', share: 0.35, leaves: 1, lie: 0 },
    bud:    { stems: (i) => (i % 3 === 0 ? 'open' : 'bud'), share: 1, leaves: 0.8, lie: 0 },
    flower: { stems: (i) => (i % 6 === 5 ? 'bud' : 'open'), share: 1, leaves: 1, lie: 0, second: true },
    late:   { stems: (i) => (i % 5 < 2 ? 'open' : 'bur0'), share: 1, leaves: 1, lie: 0 },
    seed:   { stems: () => 'bur1', share: 1, leaves: 1, lie: 0 },
    rest:   { stems: () => '', share: 0, leaves: 0.25, lie: 1 },
  };

  function build(B, o) {
    const rnd = o.rnd, H = o.H, W = o.W, S = STAGES[o.stage] || STAGES.leaf, C = colours();
    const L = Math.max(0.014, Math.min(0.02, H * 0.042));          // a sepal: 1.9 cm
    const part = Math.min(0.07, Math.max(0.03, W * 0.085));        // a leaf's wedge: 6 cm
    // The leaves from the ground: a floor of them at one height.
    const leaves = Math.round(B.n(34, 16) * S.leaves);
    for (let i = 0; i < leaves; i++) {
      const az = i * 2.39996 + rnd(), out = Math.sqrt((i + 0.5) / leaves), shade = 0.8 + 0.26 * rnd();
      const c0 = [Math.cos(az) * W * 0.44 * out, 0, Math.sin(az) * W * 0.44 * out];
      const tall = H * (0.36 + 0.16 * rnd()) * (1 - 0.85 * S.lie);
      const pts = handPath(c0, handDir(az, 1.45 - 1.2 * S.lie), handDir(az + rnd() - 0.5, 1.1 - 1.0 * S.lie),
                           Math.max(0.02, tall), B.n(3, 2), 1);
      handTube(B.leaf, pts, 0.0011, B.n(4, 3), [shade * 0.72, shade * 0.76, shade * 0.62]);
      const top = handAlong(pts, 1), el = 0.12 * (1 - S.lie);
      blade(B, top.at, handDir(az, el), handDir(az, el + 1.571), part * (0.85 + 0.3 * rnd()), 5, 4.3, shade, rnd);
    }
    // The flowering stems: a whorl of three leaves, the flower's stalk from its middle.
    const stems = Math.round(B.n(o.v ? 8 : 9, 6) * S.share);
    for (let i = 0; i < stems; i++) {
      const what = S.stems(i), az = i * 2.39996 + 2 + rnd() * 0.5, out = Math.sqrt((i + 0.5) / Math.max(1, stems));
      const c0 = [Math.cos(az) * W * 0.36 * out, 0, Math.sin(az) * W * 0.36 * out];
      const pts = handPath(c0, handDir(az, 1.5), handDir(az + 1, 1.35), H * (0.46 + 0.16 * rnd()), B.n(4, 2), 1);
      handTube(B.pig, pts, (k) => 0.0016 - 0.0004 * k, B.n(5, 3), (k) => handLit(C.stem.map((v) => v * (0.7 + 0.3 * k)), 0.15));
      const top = handAlong(pts, 1), shade = 0.85 + 0.2 * rnd(), turn = rnd() * 6;
      for (let w = 0; w < 3; w++) {
        const f = handRing(top.dir, turn + w * 2.094, 1.32 + 0.15 * rnd());
        blade(B, top.at, f.t, f.n, part * 1.25, 3, 1.5, shade, rnd);
      }
      if (!what) continue;
      const sp = handPath(top.at, top.dir, _hdUnit(_hdLerp(top.dir, handDir(az + 2, 1.2), 0.35)),
                          H * (what === 'bud' ? 0.12 : 0.2 + 0.1 * rnd()), B.n(4, 2), what === 'bud' ? 2.2 : 1);
      handTube(B.pig, sp, 0.0009, B.n(4, 3), handLit(C.stem, 0.15));
      const tip = handAlong(sp, 1);
      if (what === 'open') flower(B, tip.at, tip.dir, L, 0.35 + 0.65 * rnd(), rnd);
      else if (what === 'bud') {
        handLathe(B.pig, tip.at, tip.dir, handEgg(L * 0.6, L * 0.24, B.n(4, 2), 0.8, 0.85), B.n(6, 4),
                  (k) => handLit(handMix(C.stem, C.bud, 0.3 + 0.7 * k), 0.3));
      } else bur(B, tip.at, tip.dir, L * 0.36, what === 'bur1' ? 0.75 : 0.1, rnd);
      // A second, later flower beside the first, in bud, with its own pair of leaves.
      if (S.second && i % 3 === 1) {
        const f = handRing(top.dir, turn + 1, 0.5);
        const s2 = handPath(top.at, f.t, _hdUnit(_hdLerp(f.t, [0, 1, 0], 0.5)), H * 0.14, B.n(3, 2), 1);
        handTube(B.pig, s2, 0.0008, B.n(4, 3), handLit(C.stem, 0.15));
        const mid = handAlong(s2, 0.5), t2 = handAlong(s2, 1);
        for (let w = 0; w < 2; w++) {
          const g = handRing(mid.dir, w * 3.1416 + 1, 1.2);
          wedge(B, mid.at, g.t, g.n, part * 0.6, shade, rnd);
        }
        handLathe(B.pig, t2.at, t2.dir, handEgg(L * 0.5, L * 0.2, B.n(4, 2), 0.8, 0.85), B.n(6, 4),
                  (k) => handLit(handMix(C.stem, C.bud, 0.3 + 0.7 * k), 0.3));
      }
    }
  }

  function stage(p, month) {
    if (typeof diedBack === 'function' && diedBack(p, month)) return 'rest';
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    const ph = handPhase(month, p.bloom_start || 5, p.bloom_end || 7);
    if (ph >= 0 && ph < 0.34) return 'bud';
    if (ph >= 0.34 && ph < 0.84) return 'flower';
    if (ph >= 0.84 && ph <= 1) return 'late';
    if (ph > 1 && ph < 2.5) return 'seed';
    return 'leaf';
  }

  HAND_MODELS['anemonastrum canadense'] = {
    key: 'anemonastrum canadense', variants: 2, leaf: '#4f7d33', stage: stage, build: build,
    // Coming up in spring, and the stems with their whorls after the seed has gone.
    rises: { leaf: true },
  };
  if (typeof module !== 'undefined') module.exports = { stage: stage, STAGES: STAGES };
})();

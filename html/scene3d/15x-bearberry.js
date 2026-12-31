// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── Bearberry, made by hand (V4.52, F369) ───────────────────────────────────
//
// *Arctostaphylos uva-ursi*, in 45% of Plan My Yard's test plans. The owner,
// on the reference page, 21 December 2026: *"Right now the green part of the
// plant lies flat while the flowers and fruits rise. The flat part is
// relatively flat but the parts that rise a little do still have some green
// leaves."*
//
// Built on 15j-byhand.js's pen, from the photographs the owner picked
// (iNaturalist photo ids):
//
//   * **the plant** (580638553, 199225832, 389310281): a mat of woody stems
//     lying on the ground, each turning up at its end into a leafy shoot a few
//     centimetres tall. Nothing rises bare: the flowers and the berries sit
//     at the tips of those leafy shoots, among the leaves;
//   * **the leaves** (218597635, 328607484, 721621048, 328083175): thick and
//     glossy, a spoon widest past its middle with a round end, crowded toward
//     each shoot's tip; dark green, the newest paler; red-brown stems;
//   * **the flowers** (395123757): three to five small urns hanging in a
//     cluster from a shoot's tip, white with a pink mouth, on red stalks;
//   * **the berries** (249649192, 302025925): bright red, glossy, 8 mm, with a
//     dark point at the far end, hanging where the urns were.
//
// **Through the year**, from the months recorded for it (flowering May and
// June, in fruit August and September) and its evergreen leaves: the mat; the
// urns; small green berries in July; red berries from August, some still on
// it under the snow.
//
// Estimates, stated (P9): the shoots of a grown mat (120 drawn, of several
// hundred), the share of them that flower (two in five), and every colour
// here, read off the photographs by eye and by the owner's clicks.

(function () {
  let K = null;
  function colours() {
    if (!K) {
      K = { bark: handRgb('#6a4737'), twig: handRgb('#a2543e'), urn0: handRgb('#f6ebe6'), urn1: handRgb('#e88aa6'),
            calyx: handRgb('#c0756c'), berry: handRgb('#d01118'), deep: handRgb('#93151a'), green: handRgb('#a3b052'),
            eye: handRgb('#2c1612') };
    }
    return K;
  }

  // An urn hanging along `ax` from `o`, `s` long: round, pinched at the mouth,
  // its five lobes a small rim turned out.
  function urn(B, o, ax, s) {
    const C = colours();
    handLathe(B.pig, o, ax, B.whole()
      ? [[0, s * 0.15], [s * 0.12, s * 0.32], [s * 0.4, s * 0.47], [s * 0.68, s * 0.43], [s * 0.9, s * 0.24], [s, s * 0.36]]
      : [[0, s * 0.2], [s * 0.45, s * 0.5], [s, s * 0.3]],
              B.n(6, 4), (k) => handLit(k < 0.12 ? C.calyx
                : handMix(C.urn0, C.urn1, Math.pow(Math.max(0, (k - 0.5) / 0.5), 1.4)), 0.7));
  }
  // A berry hanging along `ax` from `o`, of radius `r`.
  function berry(B, o, ax, r, green) {
    const C = colours();
    handLathe(B.pig, o, ax, handEgg(r * 2, r, B.n(6, 3), 1, 0.5), B.n(8, 5),
              (k) => handLit(green ? C.green : k > 0.95 ? C.eye : handMix(C.deep, C.berry, Math.min(1, 0.3 + k * 1.3)), 0.12));
  }

  // A leaf from `at` heading `dir`: never into the ground, its face up. A
  // spoon: a narrow foot, widest past the middle, and a round end (the sheet
  // stops at half its width, which at this size reads as round).
  const SPOON = (x) => (x < 0.72 ? 0.16 + 0.84 * Math.pow(Math.sin(1.5708 * x / 0.72), 1.3)
    : 0.5 + 0.5 * Math.sqrt(Math.max(0, 1 - Math.pow((x - 0.72) / 0.28, 2))));
  function leaf(B, at, dir, len, rnd, young, cols) {
    const d = dir[1] < 0.12 ? _hdUnit([dir[0], 0.12 + 0.3 * rnd(), dir[2]]) : dir;
    const side = _hdUnit(_hdCross(d, [0, 1, 0])), sh = (young ? 1.1 : 0.74) + 0.26 * rnd();
    handSheet(B.leaf, at, d, _hdCross(side, d), {
      len: len, wid: len * 0.5 * B.n(1, 1.5), rows: B.n(4, 2), cols: B.n(cols, 1), profile: SPOON, bend: [0.05, -0.15],
      cup: 0.25, uv: 'leaf', col: (x) => { const v = sh * (0.9 + 0.12 * x); return [v * 0.97, v, v * 0.9]; } });
  }

  // What a shoot's tip carries by stage: the shoot's number in.
  const STAGES = {
    leaf:   { what: () => '' },
    flower: { what: (i) => (i % 5 < 2 ? 'urn' : '') },
    green:  { what: (i) => (i % 5 < 2 ? 'green' : '') },
    fruit:  { what: (i) => (i % 5 < 2 ? 'berry' : '') },
    rest:   { what: (i) => (i % 5 === 0 ? 'berry' : '') },
  };

  function build(B, o) {
    const rnd = o.rnd, H = o.H, W = o.W, C = colours(), S = STAGES[o.stage] || STAGES.leaf;
    const N = B.n(o.v ? 110 : 120, 36), leafLen = Math.min(0.021, W * 0.03) * B.n(1, 1.35);
    const reach = Math.min(H * 0.95, W * 0.2);
    for (let i = 0; i < N; i++) {
      // Where the shoot's tip stands, in a sunflower's order so the mat has no
      // hole. Its stem lies along the ground to there and turns up: built from
      // nothing, then moved so its end is over that place.
      const az = i * 2.39996 + rnd() * 0.5, rr = W * 0.46 * Math.sqrt((i + 0.5) / N);
      const h = az + (rnd() - 0.5) * 2.6, len = reach * (0.65 + 0.5 * rnd());
      const raw = handPath([0, 0.005, 0], handDir(h, 0.04), handDir(h, 1.3), len, B.n(5, 3), 2), e = raw[raw.length - 1];
      const pts = raw.map((p) => [p[0] + Math.cos(az) * rr - e[0], p[1], p[2] + Math.sin(az) * rr - e[2]]);
      handTube(B.pig, pts, (k) => 0.001 * (1 - 0.4 * k), 3, (k) => handLit(handMix(C.bark, C.twig, k), 0.1));
      // A few leaves where it lies, a crowd of them where it stands.
      handLeaves(B, pts, { n: B.n(3, 1), from: 0.2, to: 0.6, lean: 1.1,
                           draw: (b, at, d) => leaf(b, at, d, leafLen * (0.75 + 0.3 * rnd()), rnd, false, 1) }, rnd);
      handLeaves(B, pts, { n: B.n(8, 4), from: 0.66, to: 1, lean: (k) => 1.25 - 0.65 * (k - 0.66) / 0.34,
                           draw: (b, at, d, up, k) => leaf(b, at, d, leafLen * (0.8 + 0.35 * rnd()), rnd, k > 0.93, 2) }, rnd);
      const what = S.what(i);
      if (!what) continue;
      // The cluster: a short stalk bent over from the tip, what it carries hanging.
      const tip = handAlong(pts, 1), over = handDir(h + (rnd() - 0.5) * 2, -0.9);
      const ax = handPath(tip.at, tip.dir, over, 0.012 + 0.006 * rnd(), 3, 0.8);
      handTube(B.pig, ax, 0.0005, 3, handLit(C.twig, 0.15));
      const n = what === 'urn' ? B.n(3 + (i % 3), 2) : B.n(1 + (i % 3), 1);
      for (let j = 0; j < n; j++) {
        const q = handAlong(ax, 0.45 + 0.55 * (j / Math.max(1, n - 1))), f = handRing(q.dir, j * 2.4 + i, 1.0);
        const d = _hdUnit(_hdAdd(f.t, [0, -1.4, 0])), end = _hdAdd(q.at, _hdMul(d, 0.003));
        handTube(B.pig, [q.at, end], 0.0003, 3, handLit(C.calyx, 0.15));
        if (what === 'urn') urn(B, end, d, 0.0058 * B.n(1, 1.6));
        else berry(B, end, d, (what === 'green' ? 0.0026 : 0.0042) * B.n(1, 1.4), what === 'green');
      }
    }
  }

  function stage(p, month) {
    if (typeof diedBack === 'function' && diedBack(p, month)) return 'rest';
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    const ph = handPhase(month, p.bloom_start || 5, p.bloom_end || 6);
    if (ph >= 0 && ph <= 1) return 'flower';
    const fr = handPhase(month, p.fruit_start || 8, p.fruit_end || 9);
    if (fr >= 0 && fr <= 2) return 'fruit';            // the berries hang on into October
    if (fr > 2 || ph < -1.5) return 'rest';            // and some under the snow, until a month before it flowers
    return ph > 1 ? 'green' : 'leaf';
  }

  HAND_MODELS['arctostaphylos uva-ursi'] = {
    key: 'arctostaphylos uva-ursi', variants: 2, leaf: '#3f7028', stage: stage, build: build,
  };
  if (typeof module !== 'undefined') module.exports = { stage: stage, STAGES: STAGES };
})();

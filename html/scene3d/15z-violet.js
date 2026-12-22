// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── Early blue violet, made by hand (V4.52, F369) ───────────────────────────
//
// *Viola adunca*, in 31% of Plan My Yard's test plans. The owner, on the
// reference page, 21 December 2026: *"The centre lower petal has stripes.
// Leaves are that distinct violet shape."*
//
// Built on 15j-byhand.js's pen, from the photographs the owner picked
// (iNaturalist photo ids):
//
//   * **the flower** (731013063, 76175368, 75451378): five violet petals and
//     not alike. Two stand up and lean back; two reach to the sides, each
//     with a white beard at its foot; the lowest is the broadest, white from
//     its foot to its middle and drawn over with dark lines that fan out from
//     the throat. A short blunt spur behind; a speck of orange in the throat;
//   * **the leaf** (163260984, 134796509): a heart on a stalk: the blade
//     notched where the stalk joins, a round lobe either side of the notch,
//     blunt at the tip, its edge in low round teeth. The kit's leaf has no
//     notch, so this one is drawn here, round its stalk's end;
//   * **the plant** (655361989, 313416743): a low tuft; each flower on its own
//     bare stalk that hooks over at the top, so it faces out just over the
//     leaves.
//
// **Through the year**, from the months recorded for it (flowering May and
// June): the tuft; flowers and a few nodding buds; the last flowers among
// small green seed cases; the cases; the tuft again, and a few small leaves
// through the winter.
//
// Estimates, stated (P9): the leaves of a grown tuft (18) and its flowers
// (eight, the catalogue's), and every colour here, read off the photographs
// by eye and by the owner's clicks.

(function () {
  let K = null;
  function colours() {
    if (!K) {
      K = { v0: handRgb('#7a61d4'), v1: handRgb('#6549c2'), under: handRgb('#9384da'), white: handRgb('#f4f1fa'),
            vein: handRgb('#34207e'), spur: handRgb('#9d8fdc'), eye: handRgb('#d98a2b'), calyx: handRgb('#6f9450'),
            stalk: handRgb('#8a9c6a'), cap: handRgb('#93aa62') };
    }
    return K;
  }

  // How far the blade's edge is from where the stalk joins, by the angle from
  // the tip (in blade lengths): an oval ahead, a round lobe to either side
  // behind, and next to nothing straight back, which is the notch.
  function edge(th) {
    const a = Math.abs(th), c = Math.cos(a), s = Math.sin(a);
    if (a <= 1.5708) return (1 + 0.05 * Math.pow(c, 8)) / Math.sqrt((c / 0.72) * (c / 0.72) + (s / 0.48) * (s / 0.48));
    const t = (a - 1.5708) / 1.5708;
    return 0.48 * (1 - Math.pow(t, 3.2)) * (1 + 0.22 * Math.sin(Math.PI * t)) + 0.03 * t;
  }
  // The heart, `L` long, from `at` (where its stalk ends) heading `dir`, its
  // face to `up`: a fan round the stalk's end.
  function heart(B, at, dir, up, L, shade) {
    const part = B.leaf, side = _hdUnit(_hdCross(up, dir)), n = B.n(36, 10), rings = B.n(2, 1), base = part.pos.length / 3;
    const put = (th, share) => {
      const r = edge(th) * share * (B.whole() && share === 1 ? 1 + 0.035 * Math.cos(th * 11) * Math.min(1, (3.1416 - Math.abs(th)) * 2) : 1);
      const a = r * Math.cos(th), b = r * Math.sin(th);
      // The edges lifted a little, the tip let down, the lobes behind raised.
      const lift = 0.9 * b * b - 0.15 * Math.max(0, a) * Math.max(0, a) + 0.35 * Math.min(0, a) * Math.min(0, a);
      const v = shade * (0.88 + 0.14 * Math.max(0, a));
      _hdVert(part, _hdAdd(at, _hdAdd(_hdMul(dir, a * L), _hdAdd(_hdMul(side, b * L), _hdMul(up, lift * L)))),
              [v * 0.97, v, v * 0.9], Math.max(-1, Math.min(1, b / 0.52)), Math.max(0, Math.min(1, (a + 0.34) / 1.1)));
    };
    put(0, 0);
    for (let g = 1; g <= rings; g++) for (let k = 0; k <= n; k++) put(-3.1416 + 6.2832 * k / n, g / rings);
    for (let k = 0; k < n; k++) {
      const i0 = base + 1 + k;
      part.idx.push(base, i0, i0 + 1);
      if (rings > 1) part.idx.push(i0, i0 + n + 1, i0 + 1, i0 + 1, i0 + n + 1, i0 + n + 2);
    }
  }

  // A flower at `o`, its face to `ax`; `P` is a petal's length.
  function flower(B, o, ax, P, rnd) {
    const C = colours(), side = _hdUnit(_hdCross(ax, [0, 1, 0])), up = _hdCross(side, ax);
    // A petal `ang` round the face from straight up, tilted `tilt` toward the eye.
    const petal = (ang, tilt, len, wid, bend, cols, col) => {
      const d = _hdAdd(_hdMul(up, Math.cos(ang)), _hdMul(side, Math.sin(ang)));
      handSheet(B.pig, _hdAdd(o, _hdMul(d, P * 0.06)), _hdAdd(_hdMul(d, Math.cos(tilt)), _hdMul(ax, Math.sin(tilt))), ax, {
        len: len, wid: wid, rows: B.n(cols > 4 ? 5 : 4, 2), cols: cols, profile: handOutline(0.66, 0.3, 0.55, 1), bend: bend,
        cup: 0.25, col: col, back: () => C.under });
      return d;
    };
    const violet = (x) => handLit(handMix(C.v0, C.v1, x), 0.6);
    for (let s = -1; s <= 1; s += 2) {
      petal(s * 0.42, -0.35, P, P * 0.62, [0, -0.5], B.n(2, 1), violet);
      const d = petal(s * 1.75, 0.15, P * 0.95, P * 0.5, [0.2, -0.3], B.n(2, 1),
                      (x) => handLit(handMix(C.white, handMix(C.v0, C.v1, x), Math.min(1, x * 3.2)), 0.6));
      if (B.whole()) {
        // The beard at a side petal's foot.
        handSheet(B.fuzz, _hdAdd(o, _hdAdd(_hdMul(d, P * 0.1), _hdMul(ax, P * 0.03))), _hdUnit(_hdAdd(d, _hdMul(ax, 0.8))), ax, {
          len: P * 0.2, wid: P * 0.24, rows: 1, cols: 1, profile: () => 1, uv: HAND_TUFT, col: () => handLit(C.white, 0.9) });
      }
    }
    // The lowest: white from its foot to its middle, lined with dark from the throat.
    const cols = B.n(12, 2);
    petal(3.1416, 0.2, P * 1.1, P * 0.88, [0.3, -0.4], cols, (x, u) => {
      const body = handMix(handMix(C.v0, C.v1, x), C.white, Math.min(1, Math.max(0, 1 - x / 0.62) * 1.7) * (1 - 0.45 * u * u));
      const lined = B.whole() && Math.round((u + 1) * cols / 2) % 2 === 1 && x > 0.03 && x < 0.74;
      return handLit(lined ? handMix(body, C.vein, 0.85) : body, 0.6);
    });
    // The spur behind, a speck of orange in the throat, and five sepals.
    handLathe(B.pig, o, _hdUnit(_hdAdd(_hdMul(ax, -1), _hdMul(up, 0.25))), handEgg(P * 0.75, P * 0.17, B.n(4, 2), 0.6, 0.7), B.n(5, 3),
              () => handLit(C.spur, 0.5));
    if (!B.whole()) return;
    handLathe(B.pig, _hdAdd(o, _hdMul(ax, P * 0.02)), ax, [[0, P * 0.07], [P * 0.07, P * 0.06], [P * 0.12, 0]], 4, () => handLit(C.eye, 0.3));
    for (let k = 0; k < 5; k++) {
      const ang = k * 1.2566 + 0.63, d = _hdAdd(_hdMul(up, Math.cos(ang)), _hdMul(side, Math.sin(ang)));
      handSheet(B.pig, _hdAdd(o, _hdMul(ax, -P * 0.04)), _hdUnit(_hdAdd(d, _hdMul(ax, -0.45))), ax, {
        len: P * 0.45, wid: P * 0.17, rows: 1, cols: 1, profile: (x) => 1 - 0.85 * x, col: () => handLit(C.calyx, 0.3) });
    }
  }

  // `tuft`: the share of its leaves it holds. `what`: what flowering stalk `i` carries.
  const STAGES = {
    leaf:   { tuft: 1 },
    flower: { tuft: 1, what: (i) => (i % 5 === 4 ? 'bud' : 'open') },
    late:   { tuft: 1, what: (i) => (i % 2 ? 'cap' : 'open') },
    seed:   { tuft: 1, what: (i) => (i % 2 ? 'cap' : '') },
    rest:   { tuft: 0.4 },
  };

  function build(B, o) {
    const rnd = o.rnd, H = o.H, W = o.W, S = STAGES[o.stage] || STAGES.leaf, C = colours();
    const P = Math.max(0.006, Math.min(0.0085, H * 0.085)) * B.n(1, 1.4), L = Math.min(0.022, W * 0.1) * B.n(1, 1.25);
    const nl = Math.round(B.n(o.v ? 18 : 20, 9) * S.tuft), reach = Math.min(H * 0.6, W * 0.26);
    for (let i = 0; i < nl; i++) {
      // The first leaves stand in the middle on short stalks; the last lie out on long ones.
      const az = i * 2.39996 + rnd() * 0.5, k = (i + 0.5) / nl, el = 1.25 - 0.65 * k + (rnd() - 0.5) * 0.2;
      const e = handSheet(B.leaf, [Math.cos(az) * 0.004, 0.003, Math.sin(az) * 0.004], handDir(az, el), handDir(az, el + 1.571), {
        len: reach * (0.35 + 0.65 * k) * (0.8 + 0.4 * rnd()), wid: 0.0013 * B.n(1, 1.6), rows: B.n(3, 1), cols: 1, profile: () => 1,
        bend: [0, -0.25], uv: 'par', col: () => [0.72, 0.76, 0.64] });
      const be = Math.max(0.15, el - 0.45 - 0.25 * rnd());       // the blade is held flatter than its stalk
      heart(B, e.at, handDir(az, be), handDir(az, be + 1.571), L * (0.7 + 0.45 * rnd()), 0.78 + 0.26 * rnd());
    }
    if (!S.what) return;
    for (let i = 0; i < B.n(o.v ? 7 : 8, 4); i++) {
      const w = S.what(i);
      if (!w) continue;
      // A bare stalk, nearly straight, that hooks over in its last centimetre.
      const az = i * 2.39996 + 0.9 + rnd() * 0.5, len = Math.min(H * 0.8, W * 0.36) * (0.65 + 0.35 * rnd());
      const d0 = handDir(az, 1.3 - 0.3 * rnd());
      const up = handPath([Math.cos(az) * 0.005, 0.003, Math.sin(az) * 0.005], d0, _hdUnit(_hdLerp(d0, [0, 1, 0], 0.4)), len, B.n(4, 2), 1);
      const top = handAlong(up, 1), hook = handPath(top.at, top.dir, handDir(az, -0.6), 0.008, B.n(3, 2), 1);
      handTube(B.pig, up.concat(hook.slice(1)), 0.0005, 3, handLit(C.stalk, 0.2));
      const e = handAlong(hook, 1);
      if (w === 'open') flower(B, e.at, handDir(az + (rnd() - 0.5) * 0.8, -0.12 + 0.3 * rnd()), P * (0.9 + 0.2 * rnd()), rnd);
      else {
        // A bud, violet at its tip; or the seed case, a small green egg. Both nod.
        handLathe(B.pig, e.at, e.dir, handEgg(P * (w === 'bud' ? 0.75 : 0.8), P * (w === 'bud' ? 0.2 : 0.3), B.n(4, 2), 0.85, 0.8),
                  B.n(5, 3), (k) => handLit(w === 'bud' ? handMix(C.calyx, C.v1, Math.max(0, k - 0.35) * 1.6) : C.cap, 0.3));
      }
    }
  }

  function stage(p, month) {
    if (typeof diedBack === 'function' && diedBack(p, month)) return 'rest';
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    const ph = handPhase(month, p.bloom_start || 5, p.bloom_end || 6);
    if (ph >= 0 && ph < 0.75) return 'flower';
    if (ph >= 0.75 && ph <= 1) return 'late';
    if (ph > 1 && ph < 2.5) return 'seed';
    return 'leaf';
  }

  HAND_MODELS['viola adunca'] = {
    key: 'viola adunca', variants: 2, leaf: '#5f9440', stage: stage, build: build,
  };
  if (typeof module !== 'undefined') module.exports = { stage: stage, STAGES: STAGES };
})();

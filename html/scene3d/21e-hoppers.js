// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// ── Grasshoppers, dragonflies, lacewings and aphids, built (V5.30, F173) ────
//
// The fewest in a yard, and each with a plan of its own: a hopper's long hind legs folded
// high beside it, a dragonfly's wings that never fold, a lacewing under a green roof, and
// aphids, which nobody sees one of. The kit is 21b-insects.js; the colours are `app.look`.

// A dragonfly, a damselfly and a lacewing are 21c-insectforms.js's plan, drawn long.
const _ODONATE = _inLike(_WASP, { stand: 0.13, head: [0.06, 0.05, 0.045, 0.004, -0.165], eye: [0.05, 0.05, 0.046, 0.04, 0.012, -0.172], feel: ['stub', 0.05, 0.004], tho: [0.058, 0.075, 0.115], waist: [0, 0.04],
  ab: { w: 0.03, h: 0.03, len: 0.7, up: 0.004, droop: 0, line: [[0, 1.35], [0.08, 1.2], [0.2, 0.72], [0.45, 0.78], [0.8, 1.05], [0.95, 0.9], [1, 0.6]], ends: [0.02, 0.03], plates: 10 }, leg: [0.62, 0.0065, 1.1],
  wing: { fore: [0.74, 0.16], hind: [0.7, 0.2], root: [0.03, 0.07, -0.03], rest: 'spread', sheet: 'glass', sweep: 0.04, apart: [0.09, 0.12] }, fur: null });
Object.assign(IN_FORMS, {
  dragonfly: _ODONATE,
  damselfly: _inLike(_ODONATE, { stand: 0.1, head: [0.058, 0.03, 0.022, 0.006, -0.108], eye: [0.024, 0.026, 0.024, 0.052, 0.008, -0.11], tho: [0.033, 0.045, 0.085], ab: { w: 0.0165, h: 0.0165, len: 0.79, line: [[0, 1.3], [0.06, 1], [0.5, 0.9], [0.9, 1.15], [1, 0.8]] }, leg: [0.42, 0.0045, 1.1],
    wing: { fore: [0.58, 0.105], hind: [0.55, 0.105], root: [0.02, 0.045, 0], rest: 'shut', apart: [0.055, 0.1] } }),
  lacewing: _inLike(_WASP, { stand: 0.19, head: [0.07, 0.055, 0.045, 0, -0.18], eye: [0.032, 0.036, 0.034, 0.062, 0.008, -0.184], feel: ['thread', 1, 0.006], tho: [0.055, 0.058, 0.14], waist: [0, 0.05], ab: { w: 0.05, h: 0.055, len: 0.64, line: 'tube', droop: 0.06, ends: [0.05, 0.12], plates: 8 }, leg: [0.85, 0.0065, 1.15],
    wing: { fore: [1.2, 0.4], hind: [1.05, 0.34], root: [0.045, 0.05, -0.05], rest: 'roof', sheet: 'lace', sweep: 0.28, apart: [0.08, 0.2] }, fur: null }),
  // ── hoppers: `wing` how far its covers reach past the tail and how tall they are, `thigh` [length, thickness], `shin` its length
  grasshopper: { of: 'hopper', stand: 0.15, head: [0.072, 0.105, 0.062], slant: 0.35, pron: [0.084, 0.1, 0.13], body: [0.07, 0.08, 0.66], wing: [0.02, 0.066], thigh: [0.44, 0.034], shin: 0.4, leg: [0.62, 0.0105], feel: ['thread', 0.26, 0.0095], eye: [0.03, 0.042, 0.034] },
  meadowkatydid: { of: 'hopper', stand: 0.15, head: [0.066, 0.09, 0.075], slant: 0.85, pron: [0.074, 0.088, 0.12], body: [0.064, 0.072, 0.66], wing: [0.06, 0.056], thigh: [0.5, 0.027], shin: 0.5, leg: [0.72, 0.0085], feel: ['thread', 1.5, 0.006], eye: [0.026, 0.032, 0.028] },
  katydid: { of: 'hopper', stand: 0.2, head: [0.058, 0.08, 0.05], slant: 0.4, pron: [0.066, 0.08, 0.1], body: [0.058, 0.068, 0.5], wing: [0.3, 0.115], thigh: [0.52, 0.018], shin: 0.56, leg: [0.9, 0.007], feel: ['thread', 1.3, 0.0045], eye: [0.02, 0.026, 0.022] },
  treecricket: { of: 'hopper', stand: 0.12, head: [0.062, 0.058, 0.075], slant: 1.2, pron: [0.066, 0.06, 0.1], body: [0.062, 0.05, 0.6], flat: [0.74, 0.17], thigh: [0.46, 0.02], shin: 0.42, leg: [0.75, 0.0075], feel: ['thread', 1.5, 0.0055], eye: [0.022, 0.026, 0.024] },
  // ── those that sit in a crowd: `many` of them over `over` of their own lengths
  aphids: { of: 'crowd', one: 'aphid', many: 9, over: [1.5, 2.7] }, woollyaphids: { of: 'crowd', one: 'wool', many: 7, over: [0.9, 2.2] }, scales: { of: 'crowd', one: 'scale', many: 12, over: [1.1, 3] },
});

function makeHopper(app, F) {
  const g = new THREE.Group(), L = inLook(app), P = inPen(), S = F.stand, [bw, bh, bl] = F.body, [pw, ph, pl] = F.pron, [hw, hh, hl] = F.head;
  const body = inRgb(L.abdomen || L.body), pron = inRgb(L.pron || L.body), cover = inRgb(L.cover || L.body), leg = inRgb(L.legs || L.body), belly = inRgb(L.belly || L.abdomen || L.body), thigh = inRgb(L.thigh || L.legs || L.body), shin = inRgb(L.shin || L.legs || L.body), pale = L.stripe && inRgb(L.stripe);
  const zn = -0.5 + hl * 1.2, zp = zn + hl * 0.5, z0 = zp + pl * 1.1, line = inEnds(inCurve([[0, 0.9], [0.3, 1], [0.7, 0.78], [1, 0.34]]), 0.04, 0.08);
  const ab = { t: inRings(0.04, 0.08, [0.12, 0.24, 0.27, 0.38, 0.41, 0.52, 0.55, 0.66, 0.69, 0.8, 0.83]), seg: 14, shine: IN_SILK, at: (t) => [0, S + 0.004 - 0.02 * t, zp + pl * 0.7 + bl * t], girth: (t) => { const q = line(t); return [bw * q, bh * q]; }, colour: (t, a) => inShade(Math.sin(a) < -0.2 ? belly : body, (t * 7) % 1 < 0.1 ? 0.7 : 1) };
  inSolid(P, ab);
  const saddle = inEnds(inCurve([[0, 0.82], [0.4, 0.96], [1, 1]]), 0.12, 0.08);
  const neck = { t: inRings(0.12, 0.08, [0.3, 0.45, 0.48, 0.7]), seg: 16, box: 0.85, shine: IN_SILK, at: (t) => [0, S + 0.012, zp - pl * 0.6 + pl * 2 * t], girth: (t) => { const q = saddle(t); return [pw * q, ph * q]; }, colour: (t, a) => { const x = Math.abs(Math.cos(a)), up = Math.sin(a); return up < -0.4 ? belly : pale && up > 0.2 && x > 0.5 && x < 0.78 ? pale : inShade(pron, t > 0.45 && t < 0.48 ? 0.7 : 1); } };
  inSolid(P, neck);
  const c = [0, S + 0.03 - hh * 0.28 * (1 - F.slant), zn - 0.01];
  inSolid(P, Object.assign(inEgg(c, [hw, hh, hl], 0, 9), { seg: 14, box: 0.9, shine: IN_SILK, colour: (t, a) => inRgb(L.head || L.pron || L.body), at: (t) => { const s = -Math.cos(Math.PI * t) * hl; return [0, c[1], c[2] + s, -F.slant * 0.7]; } }));
  for (const s of [-1, 1]) inBall(P, [s * hw * 0.78, c[1] + hh * 0.42, c[2] - hl * 0.25], F.eye, inRgb(L.eyes || '#3a2a1c'), IN_EYE, 0, 9);
  inFeelers(P, F.feel, [hw, hh * 1.1, hl * 0.9], c, L);
  if (F.wing) {                                                               // its leathery fore wings, a ridge along its back
    const [past, tall] = F.wing, zt = zp + pl * 0.7 + bl * (1 + past), from = zp + pl * 0.9, roof = inEnds(inCurve([[0, 0.8], [0.25, 1], [0.7, 0.92], [1, 0.5]]), 0.06, 0.14);
    inSolid(P, { t: inRings(0.06, 0.14, [0.25, 0.4, 0.55, 0.7]), seg: 14, box: 1.25, shine: IN_SILK, at: (t) => [0, S + 0.02 + tall * 0.1, from + (zt - from) * t], girth: (t) => { const q = roof(t); return [(bw + 0.006) * (1 - 0.45 * t) * q, (tall + 0.02) * q, tall * 0.75 * q]; }, colour: (t, a) => (pale && Math.sin(a) > 0.1 && Math.abs(Math.cos(a)) > 0.3 && Math.abs(Math.cos(a)) < 0.62 ? pale : inShade(cover, L.fleck && Math.sin(t * 41 + Math.cos(a) * 11) > 0.55 ? 0.6 : 1)) });
  }
  let flat = null;
  if (F.flat) {                                                               // a tree cricket's, laid flat and clear
    const Q = inWingPen();
    for (const s of [-1, 1]) inWing(Q, s, { root: [0.02, S + bh + 0.012 + (s > 0 ? 0.006 : 0), z0 - 0.02], len: F.flat[0], wid: F.flat[1], yaw: 1.5, roll: 0.06, rise: -0.05, cup: 0 });
    flat = inWingMesh(Q, inSheet('lace', L.wing || 'green')); g.add(flat);
  }
  const [tl, tr] = F.thigh, [k, r] = F.leg;
  for (const s of [-1, 1]) {
    const hip = [s * pw * 0.8, S - ph * 0.25, z0 + 0.03], knee = [s * (pw + tl * 0.22), S + tl * 0.42, z0 + tl * 0.82], ankle = [s * (pw + tl * 0.34), 0.014, z0 + tl * 0.82 - F.shin * 0.1 + F.shin * 0.34];
    const at = (u) => [hip[0] + (knee[0] - hip[0]) * u, hip[1] + (knee[1] - hip[1]) * u, hip[2] + (knee[2] - hip[2]) * u];
    const bar = L.bars ? inRgb(L.bars) : thigh;
    inLimb(P, [hip, at(0.12), at(0.3), at(0.42), at(0.52), at(0.64), at(0.74), at(0.9), knee], [tr * 0.5, tr * 0.92, tr, tr * 0.95, tr * 0.84, tr * 0.66, tr * 0.5, tr * 0.36, tr * 0.42], 7, [thigh, thigh, bar, thigh, bar, thigh, thigh, L.bars ? inRgb(L.bars) : thigh]);
    inLimb(P, [knee, ankle, [ankle[0] + s * 0.02, 0.005, ankle[2] + 0.08]], [tr * 0.34, tr * 0.24, tr * 0.14], 5, shin);
    for (const [z, out, along] of [[zp - pl * 0.1, 0.17, -0.16], [zp + pl * 0.75, 0.2, 0.05]]) {
      const a = [s * pw * 0.6, S - ph * 0.5, z], b = [a[0] + s * out * 0.62 * k, a[1] + 0.05 * k, z + along * 0.5 * k], e = [a[0] + s * out * 1.05 * k, 0.014, z + along * 1.05 * k];
      inLimb(P, [a, b, e, [e[0] + s * 0.03, 0.004, e[2] + along * 0.3 * k]], [r * 1.3, r, r * 0.7, r * 0.4], 5, leg);
    }
  }
  g.add(inMesh(P, 'body'));
  g.userData.long = { z: zp + pl * 0.7 + bl * (1 + (F.wing ? Math.max(0, F.wing[0]) : 0)) - (zn - hl), x: pw * 2 };
  g.userData.anim = 'crawl';
  inAirWings(g, [pw * 0.5, S + bh * 0.9, z0], 0.72, 0.3, L.wing);
  if (flat) g.userData.folds.push(flat);
  return g;
}

// ── a crowd of them ─────────────────────────────────────────────────────────
// Aphids on a stem, woolly ones under their white wax, scales on a twig: each an animal of
// the length the record says, and all of them one drawing.
function makeCrowd(app, F) {
  const g = new THREE.Group(), L = inLook(app), P = inPen(), roll = inDice(19), body = inRgb(L.body), dark = inRgb(L.legs || L.body), at = [[0, 0]];
  for (let tries = 0; at.length < F.many && tries < 400; tries++) {
    const a = roll() * Math.PI * 2, q = Math.sqrt(roll()), x = Math.cos(a) * q * F.over[0], z = Math.sin(a) * q * F.over[1];
    if (at.every(([u, v]) => Math.hypot(u - x, v - z) > (F.one === 'wool' ? 0.62 : 0.72))) at.push([x, z]);
  }
  for (const [x, z] of at) {
    const k = x || z ? 0.6 + 0.45 * roll() : 1, turn = (roll() - 0.5) * 1.6 + (roll() < 0.5 ? Math.PI : 0) * (x || z ? 1 : 0), cs = Math.cos(turn), sn = Math.sin(turn), from = P.pos.length;
    if (F.one === 'scale') {                                                  // a white shell like an oyster's, its old skin at the narrow end
      inSolid(P, { t: inRings(0.1, 0.3, [0.24, 0.27, 0.5]), seg: 10, shine: IN_MATT, at: (t) => [0, 0, -0.5 + t], girth: (t) => { const q = inEnds(inCurve([[0, 0.3], [0.5, 0.8], [0.85, 1], [1, 0.9]]), 0.1, 0.3)(t); return [0.24 * q, 0.1 * q, 0.01]; }, colour: (t) => (t < 0.26 ? dark : inShade(body, 0.9 + 0.1 * t)) });
    } else {
      const pear = { t: inRings(0.12, 0.16, [0.35, 0.6]), seg: 9, shine: L.shine === 'matt' ? IN_MATT : IN_SILK, at: (t) => [0, 0.27 + 0.05 * t, -0.34 + 0.84 * t], girth: (t) => { const q = inEnds(inCurve([[0, 0.42], [0.35, 0.72], [0.68, 1], [1, 0.72]]), 0.12, 0.16)(t); return [0.29 * q, 0.25 * q]; }, colour: (t, a) => inShade(body, Math.sin(a) > 0 ? 1 - 0.14 * ((t * 6) % 1 < 0.2) : 0.82) };
      inSolid(P, pear);
      inBall(P, [0, 0.27, -0.4], [0.14, 0.11, 0.1], inRgb(L.head || L.body), IN_SILK, 0, 6);
      for (const s of [-1, 1]) {
        inBall(P, [s * 0.12, 0.3, -0.42], [0.032, 0.038, 0.04], inRgb('#3a1612'), IN_EYE, 0, 4);
        inLimb(P, [[s * 0.05, 0.31, -0.48], [s * 0.2, 0.44, -0.56], [s * 0.42, 0.4, -0.2], [s * 0.5, 0.36, 0.2]], [0.016, 0.014, 0.011, 0.006], 3, dark);
        if (F.one === 'aphid') inLimb(P, [[s * 0.15, 0.44, 0.3], [s * 0.22, 0.55, 0.5]], [0.028, 0.018], 4, dark);          // the two little pipes on its back
        for (const [z, along] of [[-0.24, -0.26], [-0.06, 0.04], [0.14, 0.36]]) inLimb(P, [[s * 0.14, 0.18, z], [s * 0.36, 0.34, z + along * 0.5], [s * 0.5, 0.02, z + along]], [0.018, 0.016, 0.008], 3, dark);
      }
      if (F.one === 'wool') {                                                 // its wax, in loose white tufts with a fringe of threads
        const white = inRgb('#f1f2ee');
        for (let i = 0; i < 6; i++) { const u = i / 5, w = 0.17 + 0.08 * roll(); inBall(P, [(roll() - 0.5) * 0.3, 0.44 + 0.1 * Math.sin(u * 3), -0.24 + 0.72 * u], [w * 1.15, w * 0.85, w], inShade(white, 0.9 + 0.1 * roll()), IN_MATT, 0, 6); }
        inFur(P, pear, 130, 0.3, 0.02, (t, a) => (Math.sin(a) < -0.2 ? null : white), 3 + from, 0.45);
      }
    }
    for (let i = from; i < P.pos.length; i += 3) for (const list of [P.pos, P.nor]) {
      const m = list === P.pos ? k : 1, a = list[i] * m, b = list[i + 2] * m;
      list[i] = a * cs + b * sn + (list === P.pos ? x : 0); list[i + 1] *= m; list[i + 2] = b * cs - a * sn + (list === P.pos ? z : 0);
    }
  }
  g.add(inMesh(P, 'body'));
  g.userData.long = { z: 1, x: 0.58 };
  g.userData.anim = 'still';
  return g;
}
Object.assign(IN_MAKERS, { hopper: makeHopper, crowd: makeCrowd });
Object.assign(IN_PLAIN, { grasshopper: 'grasshopper' });

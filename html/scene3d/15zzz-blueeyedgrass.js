// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// A plant made by hand (V5.01, F369): BLUE-EYED GRASS (Sisyrinchium montanum), 0.2 m tall, 0.15 m across. Read from
// iNaturalist photographs (their ids in brackets). The owner has not reviewed it.
//
// * No grass but a small iris: a stiff tuft of flat blades 2 to 3 mm wide, half to two thirds as tall as the stems, in fans
//   (284580748, 303157823, 681090376).
// * Its stems are flat too, winged on both edges, unbranched, a pale grey-green (680712002, 43574557). At the top two green
//   scales hold the flowers; the outer goes on past them to a point for 4 to 6 cm, so that the flowers seem to come out of
//   the stem's side (595871917, 43574557, 398851529).
// * One or two flowers open on a stem, on threads: six petals 2.4 to 2.7 cm across (against a ruler in 43574557), blue-violet
//   with darker lines, blunt with a hair of a point, yellow at the heart with a purple edge, a yellow column with three
//   anthers (682541369, 105390, 284580641).
// * Then two to four round seed vessels the size of a peppercorn on the same threads, green with dark seams (595871917),
//   straw by September (569894024).
//
// Estimates: how many stems and blades a tuft this wide has.
(function () {
  const add = _hdAdd, sub = _hdSub, mul = _hdMul, unit = _hdUnit, lit = handLit, mix = handMix, TAU = 6.2832, GOLD = 2.39996;
  const C = {}, hex = (h) => C[h] || (C[h] = handRgb(h)), own = (h, through) => lit(hex(h), through == null ? 0.15 : through);

  function build(B, o) {
    const { rnd, H, W, stage } = o, s = Math.min(1.15, H / 0.2), dead = stage === 'dry', fans = 8;
    for (let c = 0; c < fans; c++) {
      // A fan: its blades stand in one plane, the middle ones tallest.
      const a0 = c * GOLD + 0.4 * rnd(), R = W * 0.19 * Math.sqrt((c + 0.2) / fans), foot = [Math.cos(a0) * R, 0, Math.sin(a0) * R], plane = a0 + 0.9 * (rnd() - 0.5), side = handDir(plane, 0), face = handDir(plane + 1.5708, 0), n = B.n(5, 2), lean = mul(handDir(a0, 0), 0.05 + 0.24 * R / (W * 0.19));
      for (let i = 0; i < n; i++) {
        const e = n > 1 ? i / (n - 1) * 2 - 1 : 0, len = H * (0.62 - 0.2 * Math.abs(e)) * (0.82 + 0.3 * rnd()) * (stage === 'leaf' ? 0.86 : 1), dir = unit(add(add([0, 1, 0], mul(side, 0.36 * e + 0.1 * (rnd() - 0.5))), add(lean, mul(face, 0.12 * (rnd() - 0.5))))), t = 0.86 + 0.26 * rnd(), old = !dead && rnd() < 0.08, up = mul(face, _hdDot(face, dir) > 0 ? -1 : 1);      // (its face is the side that looks up)
        handSheet(B.leaf, add(foot, mul(side, 0.0022 * e)), dir, up, { len: len, wid: 0.0033 * s * (0.8 + 0.35 * rnd()), rows: B.n(8, 2), cols: B.n(2, 1), uv: 'par', cup: 0.35, profile: (x) => (x < 0.72 ? 0.86 + 0.14 * x / 0.72 : Math.pow(Math.max(0, 1 - (x - 0.72) / 0.28), 0.7)), bend: (x) => -(dead ? 1.3 : 0.12 + 0.12 * (i % 4)) * x * x,
          twist: (x) => 0.3 * e * x, col: (x) => { const v = t * (0.82 + 0.24 * x); return old ? [v * 1.9, v * 1.25, v * 0.9] : [v * (x < 0.12 ? 1.2 : 1), v, v]; } });
      }
      if (stage === 'leaf') continue;
      for (let e = 0, m = B.n(c < 5 ? 2 : 1, 1); e < m; e++) stem(B, foot, a0 + 0.8 * (rnd() - 0.5) + e * 2.7, plane + (rnd() - 0.5), H * (0.74 + 0.16 * rnd()) * (e ? 0.9 : 1), W, stage, s, rnd);
    }
  }
  // A flat winged stem, its two scales, and what comes out between them. `tall` to where the scales part.
  function stem(B, foot, az, turn, tall, W, stage, s, rnd) {
    const dead = stage === 'dry', ripe = stage === 'seed' || dead, reach = 0.18 + 0.16 * rnd(), pts = handPath(foot, unit(add([0, 1, 0], mul(handDir(az, 0), reach))), unit(add([0, 1, 0], mul(handDir(az, 0), reach * 0.5))), tall * 0.8, B.n(6, 2), 1), top = handAlong(pts, 1), t = 0.98 + 0.16 * rnd(), flat0 = handDir(turn + 1.5708, 0), flat = mul(flat0, _hdDot(flat0, top.dir) > 0 ? -1 : 1);
    const skin = (x) => { const v = t * (0.9 + 0.12 * x); return [v * 1.02, v * 1.03, v * 1.1]; };
    // Its two wings and its rib.
    const P = B.leaf, base = P.pos.length / 3, sd = unit(_hdCross(flat, top.dir)), w = 0.00135 * s;
    pts.forEach((p, i) => { const k = i / (pts.length - 1); for (const j of [-1, 0, 1]) _hdVert(P, add(add(p, mul(sd, j * w * (k > 0.99 ? 0.6 : 1))), mul(flat, j ? 0 : 0.0005 * s)), mul(skin(k), j ? 1.06 : 0.94), j, 2 + k); });
    for (let i = 0; i < pts.length - 1; i++) for (let j = 0; j < 2; j++) { const a = base + i * 3 + j; P.idx.push(a, a + 3, a + 1, a + 1, a + 3, a + 4); }
    if (B.whole()) handTube(B.leaf, pts, 0.0006 * s, 4, skin(0.5), 0);
    // The outer scale: the stem going on, to a point. The inner: half as long.
    const long = (0.045 + 0.018 * rnd()) * s, fold = { rows: B.n(6, 2), cols: 2, uv: 'par', cup: 1.5 };
    const blush = (x, u) => { const v = t * 1.0; return Math.abs(u) > 0.7 && x < 0.55 ? [v * 1.25, v * 0.86, v * 1.0] : [v, v * 1.02, v]; };
    handSheet(B.leaf, top.at, unit(add(top.dir, mul(sd, 0.05))), sd, Object.assign({ len: long, wid: 0.0052 * s, profile: (x) => (x < 0.26 ? 0.4 + 0.6 * Math.sin(1.5708 * x / 0.26) : Math.pow(1 - (x - 0.26) / 0.74, 0.95)), col: blush }, fold));
    handSheet(B.leaf, top.at, unit(add(top.dir, mul(sd, 0.12))), mul(sd, -1), Object.assign({ len: 0.024 * s, wid: 0.0052 * s, profile: handOutline(0.42, 0.42, 1.0, 0.9), col: blush }, fold));
    const n = B.n(3 + (rnd() < 0.4 ? 1 : 0), 1), mouth = add(top.at, mul(top.dir, 0.013 * s));
    for (let i = 0; i < n; i++) {
      const open = stage === 'flower' ? i === 0 || (i === 1 && rnd() < 0.42) : stage === 'full' ? i === 0 && rnd() < 0.34 : false, bud = !open && stage === 'flower' && i === n - 1;
      const g = add(mul(sd, 1), mul(flat, 1.3 * (rnd() - 0.5) + (i % 2 ? 0.35 : -0.35))), d1 = open ? unit(add(mul(g, 0.62), [0, 0.8, 0])) : bud ? unit(add(mul(g, 0.2), [0, 1, 0])) : unit(add(g, [0, ripe ? -0.1 : 0.42 - 0.3 * i, 0]));
      const ped = handPath(mouth, unit(add(top.dir, mul(g, 0.35))), d1, (open ? 0.014 : bud ? 0.006 : 0.0085 + 0.0028 * i) * s, B.n(4, 1), 1.1), end = handAlong(ped, 1);
      handTube(B.pig, ped, 0.00036 * s, 3, own(ripe ? '#a08a58' : '#8a9a58', 0.2), 0);
      if (open) star(B, end.at, unit(add(end.dir, mul(g, 0.55))), s * (0.92 + 0.18 * rnd()), rnd);
      else if (bud) handLathe(B.pig, end.at, end.dir, handEgg(0.0085 * s, 0.0016 * s, B.n(5, 2), 0.95, 0.8), B.n(6, 3), (k) => lit(mix(hex('#8fa058'), hex('#6a5cb4'), k * 1.5), 0.3));
      else ball(B, end.at, end.dir, (0.0034 - 0.0003 * i) * s, dead ? 2 : ripe ? 1 : 0, rnd);
    }
  }
  function star(B, c, a, s, rnd) {
    const turn = rnd() * TAU, tone = rnd(), main = mix(hex('#6455be'), hex('#7e6ecb'), tone), dark = mix(hex('#392d8c'), hex('#483b9e'), tone), sun = hex('#f0d02c');
    handLathe(B.pig, sub(c, mul(a, 0.0028 * s)), a, handEgg(0.0034 * s, 0.0013 * s, 3, 1, 0.8), B.n(6, 3), () => own('#8a9c56', 0.2));
    for (let j = 0; j < 6; j++) {
      const inner = j % 2, r = handRing(a, turn + j / 6 * TAU, 1.16 + 0.16 * (rnd() - 0.5)), len = 0.0099 * s * (0.95 + 0.1 * rnd()), wid = (inner ? 0.0032 : 0.0039) * s;
      handSheet(B.pig, add(c, mul(r.r, 0.0006 * s)), r.t, r.n, { len: len, wid: wid, rows: B.n(10, 2), cols: B.n(6, 1), profile: (x) => (x < 0.62 ? 0.34 + 0.66 * Math.pow(Math.sin(1.5708 * x / 0.62), 1.15) : Math.pow(Math.max(0, 1 - Math.pow((x - 0.62) / 0.39, 2.6)), 0.6)), cup: 0.4, bend: (x) => 0.32 - 0.5 * x,
        col: (x, u) => { const f = Math.abs(u), vein = f < 0.1 || (f > 0.5 && f < 0.8) ? 1 : 0; return lit(mix(main, dark, Math.min(1, (x < 0.22 ? 0.7 : 0) + vein * (0.22 + 0.8 * Math.max(0, Math.min(1, (0.5 - x) * 5))))), 0.7); }, back: (x, u) => mul(mix(main, hex('#a79dd8'), 0.3 + 0.2 * Math.abs(u)), 0.96) });
      if (B.whole()) handSliver(B.pig, add(add(c, mul(r.r, 0.0006 * s)), mul(unit(add(r.t, mul(r.n, 0.09))), len * 0.985)), r.t, _hdCross(r.t, r.n), 0.0017 * s, 0.0005 * s, 0, lit(dark, 0.4), lit(dark, 0.4));
    }
    // Its eye: hard-edged yellow, the violet lines starting from it.
    handStar(B.pig, add(c, mul(a, 0.0004 * s)), a, turn, B.n(12, 5), [0.002 * s, 0.0017 * s], B.whole() ? [0.0016 * s, 0.0014 * s] : null, lit(sun, 0.5), lit(sun, 0.5));
    handLathe(B.pig, c, a, [[0, 0.0013 * s], [0.0012 * s, 0.0011 * s], [0.0036 * s, 0.00055 * s], [0.0042 * s, 0.0005 * s]], B.n(6, 3), (k) => lit(mix(hex('#c9a01e'), sun, k * 2), 0.3));
    for (let j = 0; j < 3; j++) { const g = handRing(a, turn + (j + 0.5) / 3 * TAU, 0.5); handPod(B.pig, add(c, mul(a, 0.0034 * s)), g.t, 0.0032 * s, 0.0007 * s, 0.6, own('#e2b81f', 0.3), own('#f7dc3c', 0.3), own('#f3d02c', 0.3)); }
  }
  // A round seed vessel, three seams down it, the brown stub of the flower on its end.
  function ball(B, c, d, r, age, rnd) {
    const h = [['#94a552', '#b0ba66'], ['#a3926a', '#bcab82'], ['#8d7a56', '#ad9a72']][age], n = B.n(6, 3);
    handLathe(B.pig, c, d, handEgg(r * 2, r, n, 0.98, 0.52), B.n(12, 5), (k, w) => lit(mul(mix(hex(h[0]), hex(h[1]), 0.5 + 0.5 * Math.cos(w * 6)), Math.abs(Math.sin(w * 1.5)) < 0.12 ? 0.62 : 1), 0.2).map((v, i) => (!age && i < 3 && k > 0.45 && Math.sin(w * 6 + 1) > 0.25 ? v * [0.95, 0.5, 0.75][i] : v)));      // (maroon streaks run down a green one from its top)
    if (B.whole() && age) handStar(B.pig, add(c, mul(d, r * 1.96)), d, rnd() * 6, 5, [r * 0.42, r * 0.3], [r * 0.2, 0], own('#5a4634'), own('#7a6248'));
  }

  HAND_MODELS['sisyrinchium montanum'] = { key: 'sisyrinchium montanum', variants: 2, leaf: '#8fb27c', rises: { leaf: true }, card: { texel: 0.002 }, build: build,
    stage: (p, month) => {
      if (typeof diedBack === 'function' && diedBack(p, month)) return 'dry';
      if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
      const ph = handPhase(month, p.bloom_start || 6, p.bloom_end || 7);
      return ph < -2.5 || ph > 4.5 ? 'dry' : ph < 0 ? 'leaf' : ph < 0.99 ? 'flower' : ph <= 1 ? 'full' : 'seed';
    } };
})();

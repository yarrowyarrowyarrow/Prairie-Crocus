// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// Plants made by hand (V5.01, F369): the two showiest flowers of the list. Read from iNaturalist photographs (their ids in
// brackets). The owner has reviewed neither.
//
// WESTERN WOOD LILY (Lilium philadelphicum), 0.5 m.
// * Straight unbranched stems, a few to a clump, narrow leaves 5 to 9 cm long, single below and in one or two whorls of five
//   to seven at the top (199215187, 558522976, 171641851).
// * One flower, sometimes two or three, held straight up: six petals, each on a narrow claw with a gap between it and the
//   next, the blade 5 to 6 cm long, arching out, drawn to a point; vermilion, yellow at the foot with some two dozen maroon
//   spots; six red-orange threads with dark anthers and a stout style (704147067, 401186060, 185275506). From the side a
//   chalice (212940067). Most of the photographs of the whole plant are of the rare yellow form; it is not made.
// * Then an upright seed vessel 4 to 5 cm long, broadest a third of the way down, six-ribbed, green, then straw, split in
//   three by winter (171641851, 558522976, 445510543, 66225379).
//
// YELLOW LADY'S SLIPPER (Cypripedium parviflorum), 0.5 m.
// * A clump of stems, each with three to five broad leaves, 11 to 17 cm, ribbed from end to end, clasping it and arching out
//   (200351545, 23898174, 286653187); in April a sheaf of folded points (71452640).
// * At the top a leafy bract stands up behind the flower (144561338, 185277630). The flower: a yellow pouch as big as a
//   thumb, faintly ribbed, its mouth above with the rim rolled in and red specks (591355633, 200351603); over it a hood, and
//   to each side a narrow petal twisted like a ribbon, all tawny to purple-brown (517178847, 250321422).
// * Then the flower withers on a ribbed green seed vessel (2067904, 117178538).
//
// Estimates: how many stems a clump has; that the slipper's side petals are tawny in one plant and purple-brown in the next
// (both grow here, and no photograph says how often).
(function () {
  const add = _hdAdd, sub = _hdSub, mul = _hdMul, unit = _hdUnit, lit = handLit, mix = handMix, TAU = 6.2832, GOLD = 2.39996;
  const C = {}, hex = (h) => C[h] || (C[h] = handRgb(h)), own = (h, through) => lit(hex(h), through == null ? 0.15 : through);
  const near = (c, by, rnd) => mul(c, 1 - by + 2 * by * rnd());
  const line = (part, pts, r0, r1, sides, c) => handTube(part, pts, (k) => r0 + (r1 - r0) * k, sides, c, 0);
  const yellowed = (t, much) => [t * (1 + 0.9 * much), t * (1 + 0.22 * much), t * (1 - 0.35 * much)];

  // ── Western Wood Lily ──────────────────────────────────────────────────────
  const CLAW = (x) => (x < 0.2 ? 0.1 + 0.05 * x / 0.2 : x < 0.56 ? 0.15 + 0.85 * Math.pow(Math.sin(1.5708 * (x - 0.2) / 0.36), 1.15) : Math.pow(Math.max(0, Math.cos(1.5708 * (x - 0.56) / 0.44)), 0.92));
  function blade(B, at, az, el, len, wid, t, old, dead, rnd) {
    const dir = handDir(az, el), arch = 0.1 + 0.24 * rnd();
    handSheet(B.leaf, at, dir, handDir(az, el + 1.5708), { len: len, wid: wid, rows: B.n(8, 2), cols: B.n(4, 1), uv: [9, 9], cup: 0.22, profile: handOutline(0.42, 0.4, 1.0, 0.9), bend: (x) => -(dead ? 1.5 : arch) * x * x, twist: (x) => (rnd() - 0.5) * 0.02 + (dead ? 1.4 : 0.16) * x, col: (x) => yellowed(t * (0.9 + 0.12 * x), old) });
  }
  function woodlily(B, o) {
    const { rnd, H, W, stage } = o, stems = B.n(4, 3), s = Math.min(1.1, H / 0.5), dead = stage === 'dry';
    for (let c = 0; c < stems; c++) {
      const a0 = c * GOLD + 0.7 * rnd(), R = W * 0.2 * Math.sqrt((c + 0.15) / stems), foot = [Math.cos(a0) * R, 0, Math.sin(a0) * R], bloom = stage !== 'leaf', tall = H * (0.66 + 0.12 * rnd()) * (c === 3 ? 0.82 : 1) * (bloom ? 1 : 0.92), pts = handPath(foot, handDir(a0, 1.42), handDir(a0 + 1.5, 1.5), tall, B.n(8, 3), 1);
      handTube(B.leaf, pts, (k) => (0.0021 - 0.0006 * k) * s, B.n(6, 3), (k) => (k > 0.5 ? [1.02, 0.98, 1.05] : [1.1, 0.95, 0.95]), 0);
      const single = B.n(9, 3), old = stage === 'seed' ? 0.5 : 0;
      for (let i = 0; i < single; i++) { const k = 0.12 + 0.44 * i / single, q = handAlong(pts, k); if (dead) continue; blade(B, q.at, a0 + i * 2.2 + 0.4 * rnd(), 0.62 + 0.25 * rnd(), (0.054 + 0.036 * Math.sin(k * 3)) * (0.85 + 0.3 * rnd()) * s, 0.0092 * s, 0.72 + 0.26 * rnd(), old * (1.3 - k) * rnd() * 1.6, dead, rnd); }
      for (const [k, m] of [[0.6, 5], [0.8, 6], [1, 7]]) { const q = handAlong(pts, k), n = B.n(m, 3), turn = rnd() * TAU; for (let i = 0; i < n; i++) if (!dead || (i === 0 && k > 0.7)) blade(B, q.at, turn + i / n * TAU + 0.3 * (rnd() - 0.5), dead ? -0.7 : 0.42 + 0.4 * rnd(), (0.074 + 0.022 * rnd()) * s * (dead ? 0.7 : 1), (dead ? 0.004 : 0.0104) * s, 0.72 + 0.24 * rnd(), old * rnd(), dead, rnd); }      // (by winter a shred or two is left of them)
      if (!bloom) continue;
      const top = handAlong(pts, 1), heads = c === 0 ? 2 : 1;
      for (let i = 0; i < heads; i++) {
        const open = stage === 'flower' ? true : stage === 'full' ? c % 2 === 0 && i === 0 : false, lean = heads > 1 ? (i ? 0.42 : 0.2) : 0.1 * rnd(), g = handRing(top.dir, a0 + i * 3 + 1, lean), l = (open || stage === 'full' ? 0.045 : 0.05) * s * (0.8 + 0.5 * rnd()), ped = handPath(top.at, g.t, unit(add(g.t, [0, 1.4, 0])), l, B.n(4, 1), 1), e = handAlong(ped, 1), stalk = own(dead ? '#8d7b66' : stage === 'seed' ? '#8f8f5a' : '#7c9a5c', 0.2);
        line(B.pig, ped, 0.0015 * s, 0.0014 * s, B.n(6, 3), stalk);
        if (open) lily(B, e.at, unit(add(e.dir, [0.1 * (rnd() - 0.5), 0.3, 0.1 * (rnd() - 0.5)])), s * (0.94 + 0.14 * rnd()), rnd);
        else vessel(B, e.at, e.dir, (stage === 'full' ? 0.03 : 0.048) * s, (stage === 'full' ? 0.0042 : 0.0069) * s, stage === 'full' ? 0 : dead ? 2 : 1, rnd);
      }
    }
  }
  // The flower, from the end of its stalk `c`, looking along `a`.
  function lily(B, c, a, s, rnd) {
    const turn = rnd() * TAU, whole = B.whole(), red = mix(hex('#e8451f'), hex('#ee5a26'), rnd()), deep = mul(red, 0.86), sun = hex('#f8c026'), dark = own('#4a1420', 0.2), rib = hex('#e8602c');
    for (let j = 0; j < 6; j++) {
      const inner = j % 2, r = handRing(a, turn + j / 6 * TAU, 0.48), len = (inner ? 0.062 : 0.066) * s * (0.95 + 0.1 * rnd()), wid = (inner ? 0.0245 : 0.0205) * s, open = 0.86 + 0.24 * rnd();
      const at = handSurface(add(c, mul(r.r, 0.0022 * s)), r.t, r.n, { len: len, wid: wid, profile: CLAW, bend: (x) => -open * Math.pow(x, 0.75) - 0.35 * Math.max(0, x - 0.72) * 3, cup: (x) => (x < 0.24 ? 1.5 : 0.72 - 0.3 * x), relief: (x, u) => 0.1 * Math.exp(-u * u * 40) * (x < 0.6 ? 1 : 0.4) });
      handSkin(B.pig, at, B.n(13, 3), B.n(6, 2), (x, u) => { const y = Math.max(0, Math.min(1, (0.44 - x - 0.06 * Math.abs(u)) * 7)); return lit(mix(mul(mix(red, deep, x * 0.5), (1 - 0.09 * (Math.abs(u) < 0.2 ? 1 : 0)) * (0.98 + 0.045 * Math.cos(u * 9.4))), x < 0.12 ? hex('#8aa04a') : sun, y), 0.62); }, (x, u) => mul(mix(red, hex('#d98a4a'), (x < 0.3 ? 0.6 : 0.14) + 0.2 * (1 - Math.abs(u))), 0.92));
      if (whole) for (let i = 0; i < 24; i++) { const x = 0.2 + 0.23 * Math.pow((i + 0.5) / 24, 0.8) + 0.012 * rnd(), u = (((i * 0.618 + 0.13 * j) % 1) * 2 - 1) * (0.56 + 0.9 * (x - 0.2)), h = 0.015 + 0.02 * rnd(), w = (0.085 + 0.06 * rnd()) * (x < 0.28 ? 1.8 : 1), P = B.pig, b = P.pos.length / 3;
        for (const [dx, du] of [[-h, 0], [-h * 0.55, 0.8], [h * 0.4, 1], [h, 0.1], [h * 0.45, -0.85], [-h * 0.5, -1]]) _hdVert(P, at(x + dx, u + du * w, 0.0004), dark, 9, 0); for (let q = 1; q < 5; q++) P.idx.push(b, b + q + 1, b + q); }
      // Its stamen, in front of it: a red-orange thread and a dark swinging anther.
      const st = handRing(a, turn + j / 6 * TAU, 0.2 + 0.06 * rnd()), pts = handPath(c, st.t, handRing(a, turn + j / 6 * TAU, 0.34).t, 0.041 * s * (0.94 + 0.12 * rnd()), B.n(4, 1), 1), e = handAlong(pts, 1), q = unit(add(mul(a, 0.75), mul(st.r, 0.6)));
      line(B.pig, pts, 0.0008 * s, 0.00045 * s, B.n(5, 3), lit(rib, 0.6));
      handLathe(B.pig, sub(e.at, mul(q, 0.0032 * s)), q, handEgg(0.0078 * s, 0.0012 * s, B.n(5, 2), 1, 0.5), B.n(6, 3), () => own('#3d1218', 0.1));
    }
    const pis = handPath(c, a, a, 0.044 * s, B.n(4, 1), 1);
    handTube(B.pig, pis, (k) => (k < 0.3 ? 0.0017 : 0.001 + 0.0004 * k) * s, B.n(6, 3), (k) => lit(k < 0.35 ? hex('#8fa552') : rib, 0.5), 0);
    handLathe(B.pig, add(c, mul(a, 0.0435 * s)), a, [[0, 0.0014 * s], [0.0012 * s, 0.0022 * s], [0.0024 * s, 0.0016 * s], [0.003 * s, 0]], B.n(9, 4), () => own('#5a1c1c', 0.15));
  }
  // The seed vessel: blunt, six-ribbed. age 0 young, 1 ripening, 2 straw, split in three from the top.
  function vessel(B, c, d, len, rad, age, rnd) {
    const [a, b] = [['#7f9c4f', '#94ac5e'], ['#8da646', '#b0c45e'], ['#b3a37c', '#d6c9a6']][age].map(hex), u = _hdPerp(d), w = _hdCross(d, u), split = age === 2, cols = B.n(18, 6);
    // Widest a third of the way down, drawn in to its stalk and at its round shoulders, six ribs along it; in winter its top
    // quarter parts in three.
    const wide = (x) => rad * (x < 0.66 ? 0.3 + 0.7 * Math.pow(Math.sin(1.5708 * x / 0.66), 1.15) : split ? 1 - 0.8 * (x - 0.66) * (x - 0.66) : (0.4 + 0.6 * Math.pow(Math.max(0, Math.cos(1.5708 * (x - 0.66) / 0.32)), 0.75)) * (x > 0.97 ? (1 - x) / 0.03 : 1));
    const at = (x, q) => { const an = -q * Math.PI, r = wide(x) * (1 + 0.1 * Math.cos(6 * an) * Math.min(1, x * 3)), h = len * (x - (split ? 0.75 * Math.max(0, x - 0.76) * (0.5 + 0.5 * Math.cos(3 * an + 0.6)) : 0)); return add(c, add(mul(d, h), add(mul(u, Math.cos(an) * r), mul(w, Math.sin(an) * r)))); };
    handSkin(B.pig, at, B.n(14, 4), cols, (x, q) => lit(near(mix(a, b, 0.5 + 0.5 * Math.cos(6 * q * Math.PI)), 0.04, rnd), 0.2), split ? () => mul(a, 0.55) : null);
  }

  // ── Yellow Lady's Slipper ──────────────────────────────────────────────────
  const groove = (u) => Math.pow(Math.max(0, Math.cos(8 * Math.PI * u)), 3);
  function slipper(B, o) {
    const { rnd, H, W, stage, v } = o, stems = B.n(8, 4), s = Math.min(1.1, H / 0.5), dead = stage === 'dry', shut = stage === 'leaf';
    const brown = v ? ['#6b2f26', '#8c4a32'] : ['#a3702c', '#bb8f42'];
    for (let c = 0; c < stems; c++) {
      const a0 = c * GOLD + 0.5 * rnd(), R = W * 0.23 * Math.sqrt((c + 0.2) / stems), foot = [Math.cos(a0) * R, 0, Math.sin(a0) * R], tall = H * (0.62 + 0.14 * rnd()) * (c > 5 ? 0.86 : 1), blooms = c < B.n(7, 3), pts = handPath(foot, handDir(a0, 1.36), handDir(a0, 1.45), tall, B.n(8, 3), 1), az0 = rnd() * TAU;
      handTube(B.leaf, pts, (k) => (0.003 - 0.0012 * k) * s, B.n(6, 3), [0.98, 1.0, 0.95], 0);
      const n = B.n(4, 3);
      for (let i = 0; i < n; i++) {
        // The leaves stand round the stem, the lowest nearest the ground, each clasping it at the foot.
        const k = 0.08 + 0.5 * i / (n - 1), q = handAlong(pts, k), az = az0 + i * 2.6 + 0.4 * rnd(), el = (shut ? 1.15 : 0.62 + 0.3 * k) + 0.2 * rnd() - (dead ? 0.25 : 0), big = [0.84, 1.06, 1, 0.82][i % 4], len = 0.142 * big * (0.88 + 0.26 * rnd()) * s * (shut ? 0.8 : 1), t = 0.72 + 0.24 * rnd(), old = stage === 'seed' ? 0.3 + 0.7 * rnd() : 0;
        const swell = rnd() * 6, lobe = handOutline(0.43, 0.3, 0.98, 0.85), fall = dead ? 0.95 + 1.6 * k : 0.85 + 0.35 * rnd(), wide = len * (shut ? 0.3 : 0.56 + 0.08 * rnd());
        // Seven thin grooves from end to end, and one even green between them.
        handSkin(B.leaf, handSurface(sub(q.at, mul(handDir(az, 0), 0.002 * s)), handDir(az, el), handDir(az, el + 1.5708), { len: len, wid: wide, profile: lobe, cup: (x) => (x < 0.14 ? 2.1 - 9 * x : shut ? 1.1 : 0.5), bend: (x) => -fall * x * x, relief: (x, u) => (B.whole() ? -0.03 * groove(u) * Math.sin(3.14 * Math.min(1, x + 0.05)) : 0) + 0.06 * Math.sin(swell + x * 5 + (u > 0 ? 1.5 : 0)) * Math.abs(u) }), B.n(10, 3), B.n(32, 2), (x, u) => yellowed(t * (0.94 + 0.06 * x) * (1 - 0.2 * groove(u)), old));
      }
      if (shut || !blooms) continue;
      const top = handAlong(pts, 1), az = a0 + 0.7 * (rnd() - 0.5), out = handDir(az, 0), done = stage === 'seed' || dead || (stage === 'full' && c % 3 === 2);
      // The leafy bract behind the flower.
      handSheet(B.leaf, top.at, unit(add([0, 1, 0], mul(out, -0.12))), out, { len: 0.066 * s * (0.9 + 0.3 * rnd()), wid: 0.021 * s, rows: B.n(8, 2), cols: B.n(4, 2), uv: 'par', profile: handOutline(0.36, 0.5, 1.15, 0.9), cup: (x) => 1.3 - 0.9 * x, bend: (x) => (dead ? 1.6 : 0.5) * x * x, col: (x) => yellowed(1.02, stage === 'seed' ? 0.6 : 0) });
      const nod = handPath(top.at, unit(add([0, 1, 0], mul(out, 0.18))), unit(add(out, [0, done ? 0.35 : -0.05, 0])), (done ? 0.026 : 0.034) * s, B.n(5, 2), 1.3), e = handAlong(nod, 1);
      if (done) { pod(B, nod, e, out, s, dead, stage === 'full', brown, rnd); continue; }
      line(B.pig, nod, 0.0017 * s, 0.0021 * s, B.n(6, 3), own('#8fa758', 0.25));
      shoe(B, e.at, out, s * (0.92 + 0.18 * rnd()), brown, rnd);
    }
  }
  // The flower: `c` where its parts meet, `f` (level) the way it looks.
  function shoe(B, c, f, s, brown, rnd) {
    const up = [0, 1, 0], side = _hdCross(up, f), P = B.pig, whole = B.whole(), Y = hex('#fbd93c'), Y2 = hex('#f0bf26'), a = hex(brown[0]), b = hex(brown[1]), gold = hex('#f9d65a');
    // The pouch is a bag on a bent line: its rings run from the mouth, which looks up and forward, down round to the toe. The
    // first ones turn in over the rim and go down inside it, darker, so that one looks into it.
    const up1 = unit(add(mul(f, 0.58), [0, 0.82, 0])), toe = unit(add(mul(f, 0.93), [0, -0.42, 0])), spine = handPath(add(add(c, mul(f, 0.0086 * s)), [0, -0.0035 * s, 0]), mul(up1, -1), toe, 0.0318 * s, 16, 0.62), wide = 0.0134 * s, n = B.n(24, 6), base = P.pos.length / 3;
    const rings = whole ? [[0.34, 0.4, 2], [0.18, 0.41, 2], [0.06, 0.43, 1], [0.01, 0.47, 0], [0.0, 0.54, 0], [0.02, 0.62, 0], [0.08, 0.76, 0], [0.18, 0.89, 0], [0.32, 0.98, 0], [0.47, 1.02, 0], [0.62, 1.0, 0], [0.76, 0.89, 0], [0.88, 0.68, 0], [0.965, 0.38, 0], [1, 0, 0]] : [[0.02, 0.45, 1], [0.22, 0.95, 0], [0.62, 0.97, 0], [1, 0, 0]], blood = hex('#a5281c'), deepIn = hex('#c07a12');
    for (let i = 0; i < rings.length; i++) {
      const [k, r, inside] = rings[i], q = handAlong(spine, Math.min(1, k)), t1 = k > 0.99 ? toe : q.dir, y1 = unit(_hdCross(t1, side)), y = _hdDot(y1, f) > 0 ? y1 : mul(y1, -1);
      for (let j = 0; j <= n; j++) {
        // j starts at the back, where no one sees the seam. The mouth is narrower than it is long.
        const an = Math.PI + j / n * TAU, co = Math.cos(an), si = Math.sin(an), rib = 1 + 0.035 * Math.cos(an * 8) * Math.sin(3.14 * Math.pow(k, 0.7)) * (inside ? 0 : 1), rr = wide * r * rib;
        _hdVert(P, add(q.at, add(mul(y, co * rr * (inside || k < 0.03 ? 1.12 : 1)), mul(side, si * rr * (inside || k < 0.03 ? 0.88 : 1)))), lit(inside > 1 ? mix(deepIn, blood, 0.25 + 0.75 * Math.pow(Math.abs(Math.sin(j * 2.9 + i * 1.7)), 2)) : inside ? mix(Y2, blood, Math.sin(j * 4.1) > 0.35 ? 0.75 : 0.1) : mix(mix(mix(Y2, Y, 0.55 + 0.45 * Math.cos(an * 8)), Y2, 0.35 * Math.max(0, k - 0.6)), blood, k < 0.05 && Math.sin(j * 2.3 + i * 0.9) > 0.5 ? 0.62 : 0), inside ? 0.25 : 0.55), 9, 0);
      }
    }
    for (let i = 0; i + 1 < rings.length; i++) for (let j = 0; j < n; j++) { const p = base + i * (n + 1) + j; P.idx.push(p, p + n + 1, p + 1, p + 1, p + n + 1, p + n + 2); }
    const streak = (x, u) => lit(mul(mix(b, a, 0.3 + 0.5 * x), 0.92 + 0.26 * Math.cos(u * 12.5)), 0.5), tw = 0.6 * (rnd() - 0.5), ph = rnd() * 6;
    // The hood: in two flowers of three it arches forward over the mouth, in the third it still stands. And the one behind and under it.
    const hooded = rnd() < 0.68, over = hooded ? 1.05 + 0.4 * rnd() : 0.35;
    handSkin(P, handSurface(add(c, [0, 0.001 * s, 0]), unit(add(up, mul(f, hooded ? 0.22 : 0.04))), f, { len: 0.043 * s, wid: 0.0205 * s, profile: handOutline(0.4, 0.42, 1.25, 0.9), bend: (x) => 0.05 + over * x, cup: (x) => 0.85 - 0.35 * x, twist: (x) => 0.5 * tw * x * x, relief: (x, u) => 0.15 * Math.sin(ph + x * 11 + (u > 0 ? 1.4 : 0)) * u * u }), B.n(12, 2), B.n(8, 2), streak);
    handSkin(P, handSurface(sub(c, mul(f, 0.0015 * s)), unit(add([0, -1, 0], mul(f, -0.1))), f, { len: 0.034 * s, wid: 0.0125 * s, profile: handOutline(0.4, 0.4, 1.1, 0.9), bend: (x) => 0.3 * x, cup: 0.6 }), B.n(7, 2), B.n(4, 2), streak);
    // The two side petals: ribbons, two or three turns to each, hanging out and down.
    for (const e of [-1, 1]) {
      const turns = 2.2 + 0.8 * rnd(), sd = unit(add(add(mul(side, e), mul(f, 0.3)), [0, 0.05, 0]));
      handSkin(P, handSurface(c, sd, up, { len: (0.061 + 0.01 * rnd()) * s, wid: 0.0084 * s, profile: (x) => (0.8 + 0.2 * Math.sin(3 * x)) * Math.pow(1 - x, 0.4), bend: (x) => -0.5 - 0.42 * x, twist: (x) => e * turns * TAU / 2 * Math.pow(x, 1.1), cup: 0.4 }), B.n(24, 4), 2, streak);
    }
    if (!whole) return;
    // In the mouth: a yellow tongue with red specks.
    const tg = add(add(c, mul(f, 0.003 * s)), [0, 0.0012 * s, 0]), at = handSurface(tg, unit(add(f, [0, -0.62, 0])), unit(add(up, mul(f, 0.7))), { len: 0.0085 * s, wid: 0.0058 * s, profile: handOutline(0.55, 0.4, 0.6, 0.9), cup: -0.5, bend: -0.1 });
    handSkin(P, at, 5, 4, (x) => lit(mix(gold, Y, x), 0.5));
    for (let i = 0; i < 7; i++) { const b0 = P.pos.length / 3, x = 0.3 + 0.09 * i, u = ((i * 0.618) % 1) * 1.4 - 0.7; for (const [dx, du] of [[-0.05, 0], [0, 0.13], [0.05, 0], [0, -0.13]]) _hdVert(P, at(x + dx, u + du, 0.0003), own('#a3201c', 0.2), 9, 0); P.idx.push(b0, b0 + 2, b0 + 1, b0, b0 + 3, b0 + 2); }
  }
  // The seed vessel, ribbed, with the withered flower on its end the first weeks.
  function pod(B, nod, e, out, s, dead, fresh, brown, rnd) {
    const c0 = hex(dead ? '#7a5a38' : '#7f9a50'), c1 = hex(dead ? '#a5825a' : '#a3b76c'), d = unit(add(out, [0, fresh ? 0.1 : 0.75, 0]));
    line(B.pig, nod, 0.0016 * s, 0.0018 * s, B.n(6, 3), lit(c0, 0.2));
    handLathe(B.pig, e.at, d, handEgg(0.031 * s, 0.0052 * s, B.n(8, 3), 0.96, 0.75).map(([h, w], i) => [h, i ? w : 0.0018 * s]), B.n(12, 5), (k, w) => lit(mix(c0, c1, Math.pow(Math.abs(Math.cos(w * 3)), 2)), 0.2));
    const end = add(e.at, mul(d, 0.03 * s));
    if (B.whole()) for (let j = 0; j < (dead ? 3 : 5); j++) { const g = handRing(d, j * 1.3, 0.55 + 0.5 * rnd()), t = unit(add(g.t, [0, -0.7, 0])); handSheet(B.pig, end, t, g.n, { len: (0.02 + 0.01 * rnd()) * s, wid: 0.007 * s, rows: 5, cols: 2, profile: handOutline(0.4, 0.4, 0.8, 0.9), cup: 1, twist: (x) => 2 * x, bend: (x) => -0.8 * x, wave: { amp: 0.4, k: 1.3, ph: j }, col: () => lit(near(hex('#7a5230'), 0.15, rnd), 0.2) }); }
  }

  const died = (p, month) => typeof diedBack === 'function' && diedBack(p, month), young = (p) => (p.opacity == null ? 1 : p.opacity) < 0.25;
  const year = (start, end) => (p, month) => { if (died(p, month)) return 'dry'; if (young(p)) return 'leaf'; const ph = handPhase(month, p.bloom_start || start, p.bloom_end || end); return ph < -2.5 || ph > 5 ? 'dry' : ph < 0 ? 'leaf' : ph < 0.99 ? 'flower' : ph <= 1 ? 'full' : 'seed'; };
  { const stage = year(6, 7);
    HAND_MODELS['lilium philadelphicum'] = { key: 'lilium philadelphicum', variants: 2, leaf: '#4b8440', skin: 'glaucous', stage: stage, rises: { leaf: true }, card: { texel: 0.0025 }, build: woodlily }; }
  { const stage = year(5, 6);
    HAND_MODELS['cypripedium parviflorum'] = { key: 'cypripedium parviflorum', variants: 2, leaf: '#598b3c', skin: 'pubescent', stage: stage, rises: { leaf: true }, card: { texel: 0.0025 }, build: slipper }; }
})();

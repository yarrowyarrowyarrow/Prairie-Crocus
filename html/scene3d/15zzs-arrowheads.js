// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// Plants made by hand (V4.96, F369): two of the water-plantain family that stand in the shallows, leaves from the root and
// white flowers of three petals. Read from iNaturalist photographs (their ids in brackets). The owner has reviewed neither.
//
// ARUM-LEAVED ARROWHEAD (Sagittaria cuneata), 0.6 m tall, 0.75 m across.
// * The leaf is an arrowhead: a blade half again as long as broad, two pointed lobes behind that run back past the stalk for
//   two thirds of its length, creased down the middle with the two halves up (88484025), veins that all start at the stalk
//   (603621724, 689383507). The first ones lie low and narrow on the water (22895558, 461551071); the later stand on stout
//   stalks, broader (721808555, 61582012).
// * The flower: three round white petals, 2.7 cm across, a yellow button of some twenty stamens (308576687), in threes one
//   above another, open from below (411216943); then green balls of seed (721808555), brown by September.
//
// BROAD-LEAVED WATER-PLANTAIN (Alisma triviale), 0.9 m.
// * A tuft of upright spoon-shaped leaves on stalks as long as themselves, red-brown at the foot, five or seven veins from end
//   to end (283539502).
// * Over it a wide airy top, tier on tier of whorled branches that branch in whorls again (531786091, 176038399), each thread
//   with a flower 1 cm across (301397101, 176038410; to scale in 176038417) or, soon, a flat wheel of seeds set on edge
//   round a dimple: green, then gold (415190533), then red-brown (91248090).
//
// Through the year: both die down to limp brown rags; the plantain's top stands dry into the winter.
// Estimates: how many leaves a plant has, how many flowers are open at once (few; most of the top is buds and fruit).
(function () {
  const add = _hdAdd, sub = _hdSub, mul = _hdMul, unit = _hdUnit, lit = handLit, mix = handMix, TAU = 6.2832, GOLD = 2.39996;
  const C = {}, hex = (h) => C[h] || (C[h] = handRgb(h)), own = (h, through) => lit(hex(h), through == null ? 0.15 : through);
  const near = (c, by, rnd) => mul(c, 1 - by + 2 * by * rnd());

  // An arrow of a leaf, its stalk at `at`, its point along `dir`, its face to `n`: one smooth sheet of rays from the stalk's
  // end out to its edge, and on it the pale veins, which start there too: a few bow forward to the point, a few back into the
  // two barbs. q: {len (stalk to point), wid (half its width at the stalk), lobe (how long the barbs are), splay (how far
  // their points stand from the middle line), fold, nod}.
  function arrow(B, at, dir, n, q, tint, rnd) {
    const y = unit(dir), x = unit(_hdCross(n, y)), z = _hdCross(y, x), P = B.leaf, ph = rnd() * 6, whole = B.whole(), rings = B.n(4, 1);
    // Half its outline, from the point back to the notch.
    const edge = [];
    for (const e of whole ? [1, 0.985, 0.93, 0.8, 0.62, 0.42, 0.22, 0.06] : [1, 0.75, 0.2]) edge.push([q.wid * Math.pow(1 - Math.pow(e, 1.8), 0.76), q.len * e]);
    for (const e of whole ? [0.14, 0.32, 0.52, 0.72, 0.88, 0.97] : [0.5]) edge.push([q.wid + (q.splay - q.wid) * e + 0.16 * q.wid * Math.sin(Math.PI * Math.pow(e, 0.8)), -q.lobe * Math.pow(e, 1.05)]);
    edge.push([q.splay, -q.lobe]); if (whole) edge.push([q.splay * 0.9, -q.lobe * 1.02]);      // (as blunt as a thumb)
    for (const t of whole ? [0.9, 0.7, 0.45, 0.22] : [0.45]) edge.push([q.splay * (0.26 * t + 0.6 * t * t * t), -q.lobe * (0.06 * t + 0.94 * Math.pow(t, 1.25))]);
    const put = (px, py, s, lift) => {
      const k = py > 0 ? py / q.len : 0, e = py < 0 ? -py / q.lobe : 0, h = px * q.fold - q.nod * q.len * k * k - 0.2 * q.lobe * e * e + px * (0.07 * Math.sin(ph + py / q.len * 6 + 2 * s) + 0.05 * Math.sin(2.3 * ph + py / q.len * 14 + s)) + (lift || 0);
      return add(add(add(at, mul(x, px * s)), mul(y, py)), mul(z, h));
    };
    const root = P.pos.length / 3; _hdVert(P, at, tint(0, 0), 9, 0);
    for (const s of [1, -1]) {
      const base = P.pos.length / 3, m = edge.length;
      edge.forEach(([ex, ey], j) => { for (let i = 1; i <= rings; i++) { const f = Math.pow(i / rings, 0.9); _hdVert(P, put(ex * f, ey * f, s), tint(f, Math.min(1, ex * f / q.wid)), 9, 0); } });
      const tri = (c, d, e) => { if (s < 0) P.idx.push(c, d, e); else P.idx.push(c, e, d); };
      for (let j = 0; j < m - 1; j++) {
        const a = base + j * rings, b = a + rings;
        tri(root, b, a);
        for (let i = 0; i < rings - 1; i++) { tri(a + i, b + i, a + i + 1); tri(b + i, b + i + 1, a + i + 1); }
      }
      if (whole) for (const [j, bow, w] of [[0, 0, 1.5], [1, 0.22, 1.1], [2, 0.21, 0.9], [4, 0.15, 0.8], [8, -0.1, 0.8], [11, -0.13, 0.9], [13, -0.14, 1.15], [16, -0.05, 0.9]]) {
        // A vein: a hair-thin ribbon a little over the blade, from the stalk to near the edge.
        if (j === 0 && s < 0) continue;
        const v0 = P.pos.length / 3, [ex, ey] = edge[j], l = Math.hypot(ex, ey), nx = ey / l, ny = -ex / l, c = mul(tint(0, 0), 1.24);
        for (let i = 0; i <= 5; i++) {
          const t = 0.02 + 0.92 * i / 5, b = bow * l * Math.sin(Math.PI * Math.pow(t, 0.8)), px = ex * t + nx * b, py = ey * t + ny * b, half = 0.0008 * w * (1 - 0.72 * t);
          for (const d of [-1, 1]) _hdVert(P, put(px + d * half * nx, py + d * half * ny, s, 0.0007), c, 9, 0);
        }
        for (let i = 0; i < 5; i++) { const e = v0 + i * 2; tri(e, e + 2, e + 1); tri(e + 1, e + 2, e + 3); }
      }
    }
  }
  // A flower of three round white petals. q: {rad, petal (how wide one is, of its length), core [colour, colour], n (threads), eye, stain (how far
  // up a petal the eye's colour runs), heart (how wide its middle is, of its radius), torn (its petals end blunt and ragged)}.
  function three(B, c, d, q, rnd) {
    const turn = rnd() * TAU, W = hex('#fbfbf7'), base = hex(q.eye);
    for (let j = 0; j < 3; j++) {
      const r = handRing(d, turn + j / 3 * TAU, 1.18 + 0.2 * rnd()), len = q.rad * (0.92 + 0.16 * rnd());
      handSheet(B.pig, add(c, mul(r.t, q.rad * 0.06)), r.t, r.n, { len: len, wid: len * q.petal, rows: B.n(q.rad > 0.01 ? 6 : 4, 2), cols: B.n(4, 2), profile: (x) => (x < 0.6 ? 0.2 + 0.8 * Math.pow(Math.sin(1.5708 * x / 0.6), 0.8) : Math.sqrt(Math.max(q.torn ? 0.42 : 0.07, 1 - (x - 0.6) * (x - 0.6) / 0.16))), bend: [0.15, -0.35], cup: 0.35,
        wave: { amp: q.torn ? 0.3 : 0.09, k: 1.6, ph: rnd() * 6 }, col: (x) => lit(mix(base, W, Math.min(1, Math.max(0, x - (q.stain || 0)) * 4.2)), 0.75) });
      const g = handRing(d, turn + (j + 0.5) / 3 * TAU, 1.75);
      if (B.whole()) handKite(B.pig, sub(c, mul(d, q.rad * 0.03)), g.t, g.n, q.rad * 0.5, q.rad * 0.3, 0.5, own('#7f9a4c'), own('#93a85c'));
    }
    handLathe(B.pig, sub(c, mul(d, q.rad * 0.02)), d, handEgg(q.rad * (q.heart ? 0.34 : 0.3), q.rad * (q.heart || 0.17), B.n(4, 2), 0.8, 0.6), B.n(7, 4), () => lit(near(hex(q.core[0]), 0.12, rnd), 0.2));
    for (let i = 0, m = B.n(q.n, 0); i < m; i++) { const t = handRing(d, i * GOLD, 0.15 + 0.95 * Math.sqrt((i + 0.5) / m)); handSliver(B.pig, add(c, mul(d, q.rad * 0.05)), t.t, t.n, q.rad * (0.27 + 0.1 * rnd()), q.rad * 0.085, 1, own(q.core[0], 0.3), own(q.core[1], 0.4)); }
  }
  // A closed bud, or a round head of seed: a small ball with a rough face.
  function ball(B, c, d, r, a, b, rough, rnd) {
    const tiny = r < 0.0022, n = B.n(tiny ? 4 : 6, 3), sides = B.n(tiny ? 5 : 9, 4), prof = handEgg(r * 1.9, r, n, 1, 0.5);
    handLathe(B.pig, sub(c, mul(d, r * 0.4)), d, prof.map(([h, w]) => [h, w * (1 + rough * (rnd() - 0.5))]), sides, () => lit(mix(hex(a), hex(b), rnd()), 0.2));
  }
  const line = (part, pts, r0, r1, sides, c) => handTube(part, pts, (k) => r0 + (r1 - r0) * k, sides, c, 0);

  // ── Arum-leaved Arrowhead ──────────────────────────────────────────────────
  function arrowhead(B, o) {
    const { rnd, H, W, stage } = o, dead = stage === 'rest', crowns = 5, small = stage === 'leaf' ? 0.85 : 1, s = Math.min(1, H / 0.5);
    for (let c = 0; c < crowns; c++) {
      const a0 = c * GOLD + 0.5 * rnd(), foot = [Math.cos(a0) * W * 0.26 * Math.sqrt((c + 0.2) / crowns), 0, Math.sin(a0) * W * 0.26 * Math.sqrt((c + 0.2) / crowns)], n = B.n(7, 4);
      if (dead) { collapsed(B, foot, 5, H, W, rnd); continue; }
      for (let i = 0; i < n; i++) {
        // The first leaves lie out low, narrow, on weak stalks; the later stand up and are broader.
        const k = i / (n - 1), az = a0 + i * GOLD + 0.2 * rnd(), tall = H * (0.2 + 0.4 * k) * (0.85 + 0.3 * rnd()) * small, lean = 0.62 - 0.42 * k + 0.12 * rnd(), pts = handPath(foot, handDir(az, 1.5708 - lean * 0.45), handDir(az, 1.5708 - lean * 1.5), tall, B.n(5, 2), 1), tip = pts[pts.length - 1];
        line(B.leaf, pts, 0.0042 * s, 0.0023 * s, B.n(5, 3), [1.12, 1.06, 0.95]);
        const l = (0.09 + 0.03 * k) * (0.85 + 0.3 * rnd()) * s, broad = 0.25 + 0.1 * k + 0.1 * rnd(), el = i % 3 !== 2 ? 0.18 + 0.45 * rnd() : 0.8 + 0.35 * rnd(), roll = 0.7 * (rnd() - 0.5), t = 0.88 + 0.26 * rnd();
        const dir = handDir(az + 0.4 * (rnd() - 0.5), el), face = _hdTurn(handDir(az, el + 1.5708), dir, roll);
        arrow(B, tip, dir, face, { len: l, wid: l * broad, lobe: l * (0.58 + 0.24 * rnd()), splay: l * (broad * 0.98 + 0.07 * rnd()), fold: 0.12 + 0.2 * rnd(), nod: 0.08 + 0.12 * rnd() }, (y, u) => [t * (0.96 + 0.05 * u), t * (0.98 + 0.03 * u), t * 0.97], rnd);
      }
      if (stage === 'leaf' || c === 4) continue;
      // The flower stalk: threes, one above another; the lowest set seed first, the top is still in bud.
      const az = a0 + 2, len = H * (0.94 + 0.16 * rnd()), pts = handPath(foot, handDir(az, 1.42), handDir(az + 1, 1.35), len, B.n(6, 2), 1), tiers = 5;
      line(B.pig, pts, 0.0036 * s, 0.002 * s, B.n(6, 3), own('#8fae58', 0.25));
      for (let i = 0; i < tiers; i++) {
        const k = 0.62 + 0.38 * i / (tiers - 1), at = handAlong(pts, k), open = stage === 'flower' ? (i > 0 && i < 4 ? 1 : 0) : stage === 'full' ? (i > 1 ? 1 : 0) : 0, seed = stage === 'seed' ? i < 4 : stage === 'full' ? i < 2 : i === 0;
        for (let j = 0; j < 3; j++) {
          const q = handRing(at.dir, i * 1.05 + j / 3 * TAU, 0.95 + 0.25 * rnd()), l = (0.026 - 0.0032 * i) * s * (0.85 + 0.3 * rnd()), end = add(at.at, mul(q.t, l));
          line(B.pig, [at.at, end], 0.0011 * s, 0.0009 * s, B.n(4, 3), own('#93b05c', 0.25));
          if (open) three(B, end, unit(add(q.t, [0, 0.5, 0])), { rad: 0.0138 * s * (0.9 + 0.2 * rnd()), petal: 1.12, eye: '#f3efb8', core: ['#dccb45', '#f8ec7a'], n: 26 }, rnd);
          else if (seed) ball(B, end, q.t, (stage === 'seed' ? 0.0062 : 0.0048) * s, stage === 'seed' ? '#7d7a3a' : '#7f9a45', stage === 'seed' ? '#a8974e' : '#a9bb63', 0.12, rnd);
          else if (rnd() < 0.9) ball(B, end, q.t, 0.0028 * s, '#9bb35f', '#e4e8cf', 0, rnd);
        }
      }
    }
  }
  // What the frost leaves of either: limp brown stalks and the rags of leaves, lying.
  function collapsed(B, foot, n, H, W, rnd) {
    for (let i = 0, m = B.n(n, 3); i < m; i++) {
      const az = rnd() * TAU, len = Math.min(0.3 * W, 0.2) * (0.6 + 0.6 * rnd()), c = own(['#5a4632', '#7a6446', '#8f7a55'][i % 3], 0.1), pts = [add(foot, [0, 0.004, 0])];
      for (let j = 1; j <= 4; j++) pts.push(add(foot, [Math.cos(az + 0.3 * j * (rnd() - 0.5)) * len * j / 4, 0.004 + 0.014 * Math.sin(j / 4 * Math.PI) * rnd(), Math.sin(az + 0.3 * j * (rnd() - 0.5)) * len * j / 4]));
      line(B.pig, pts, 0.002, 0.0012, B.n(4, 3), c);
      handSheet(B.pig, add(pts[4], [0, 0.003, 0]), handDir(az + 0.8 * (rnd() - 0.5), 0.05), [0, 1, 0], { len: 0.055, wid: 0.026, rows: B.n(4, 2), cols: 2, cup: 0.9, wave: { amp: 0.4, k: 1.3, ph: rnd() * 6 }, col: () => lit(near(hex('#6b5438'), 0.15, rnd), 0.15) });
    }
  }

  // ── Broad-leaved Water-plantain ────────────────────────────────────────────
  function plantain(B, o) {
    const { rnd, H, W, stage } = o, dead = stage === 'dry', s = Math.min(1, H / 0.7), crowns = 3;
    for (let c = 0; c < crowns; c++) {
      const a0 = c * 2.1 + 0.6 * rnd(), R = W * 0.17, foot = [Math.cos(a0) * R, 0, Math.sin(a0) * R], n = B.n(dead ? 3 : 8, 4);
      for (let i = 0; !dead && i < n; i++) {
        const k = i / (n - 1), az = a0 + i * GOLD, yellow = stage === 'seed' ? rnd() < 0.55 : rnd() < 0.08, stalk = (0.13 + 0.13 * k) * s * (0.85 + 0.3 * rnd()), lean = 0.75 - 0.5 * k + 0.12 * rnd(), pts = handPath(foot, handDir(az, 1.5708 - lean * 0.5), handDir(az, 1.5708 - lean), stalk, B.n(4, 2), 1), tip = pts[pts.length - 1];
        line(B.pig, pts, 0.0044 * s, 0.0022 * s, B.n(5, 3), own(i % 3 ? '#8aa060' : '#94705a', 0.25));
        const l = (0.105 + 0.05 * k) * s * (0.85 + 0.25 * rnd()), t = 0.88 + 0.24 * rnd(), tint = yellow ? [1.75 * t, 1.12 * t, 0.62 * t] : [t, t, t];
        const v0 = B.leaf.uv.length;
        handSheet(B.leaf, tip, handDir(az + 0.3 * (rnd() - 0.5), 1.5708 - lean - 0.1), handDir(az, 3.1416 - lean - 0.1), { len: l, wid: l * (0.44 + 0.1 * rnd()), rows: B.n(9, 3), cols: B.n(8, 2), uv: 'par', cup: 0.42, bend: (x) => -0.75 * x * x,
          profile: (x) => x < 0.34 ? Math.pow(Math.sin(1.5708 * (0.1 + 0.9 * x / 0.34)), 0.62) : Math.pow(Math.max(0, Math.cos(1.5708 * (x - 0.34) / 0.66)), 0.86), wave: { amp: 0.05, k: 1.4, ph: rnd() * 6 }, col: (x, u) => tint.map((v) => v * (Math.round(4 * Math.abs(u)) % 2 ? 0.88 : 1.05)) });
        for (let j = v0; j < B.leaf.uv.length; j += 2) B.leaf.uv[j] = 9;
      }
      if (stage === 'leaf') continue;
      // Its top: a stalk with tier on tier of branches, each branching in whorls again.
      const az = a0 + 1.3, len = H * (0.86 + 0.12 * rnd()) * (c ? 0.86 : 1), pts = handPath(foot, handDir(az, 1.5), handDir(az + 0.8, 1.46), len, B.n(6, 3), 1), stem = own(dead ? '#7d5b3b' : stage === 'seed' ? '#a3a663' : '#86a055', 0.2), tiers = 5;
      line(B.pig, pts, 0.0036 * s, 0.0012 * s, B.n(5, 3), stem);
      for (let i = 0; i < tiers; i++) {
        const k = [0.5, 0.68, 0.82, 0.918, 0.977][i], at = handAlong(pts, k), m = B.n([6, 5, 5, 4, 3][i], 3), long = Math.min(0.42 * W, [0.115, 0.09, 0.064, 0.04, 0.02][i]) * s;
        for (let j = 0; j < m; j++) {
          const q = handRing(at.dir, i * 0.7 + (j + 0.25 * rnd()) / m * TAU, 1.2 + 0.12 * rnd()), l = long * (0.82 + 0.26 * rnd()), arm = handPath(at.at, q.t, unit(add(q.t, [0, 0.35, 0])), l, B.n(3, 1), 1), knots = i < 3 ? 2 : 1;
          line(B.pig, arm, 0.0016 * s, 0.001 * s, 3, stem);
          for (let e = 0; e < knots; e++) umbel(B, handAlong(arm, e === knots - 1 ? 1 : 0.6), e === knots - 1 ? 7 - (i >> 1) : 4, i, stage, stem, s, rnd);
        }
      }
    }
  }
  // Four to seven threads from one point, each with a flower, a bud or a small flat wheel of seed.
  function umbel(B, at, n, tier, stage, stem, s, rnd) {
    for (let j = 0, m = B.n(n, 1); j < m; j++) {
      const q = handRing(at.dir, (j + 0.4 * rnd()) / m * TAU, 0.62 + 0.36 * rnd()), l = (0.012 + 0.009 * rnd()) * s, end = add(at.at, mul(q.t, l)), r = rnd();
      handSliver(B.pig, at.at, q.t, q.n, l, 0.0014 * s, 0, stem, stem); handSliver(B.pig, at.at, q.t, _hdCross(q.t, q.n), l, 0.0014 * s, 1, stem, stem);
      const bloom = stage === 'flower' ? 0.17 : stage === 'bud' ? 0.06 : stage === 'full' ? 0.09 : 0, fruit = stage === 'bud' ? 0.02 : stage === 'flower' ? 0.46 - 0.07 * tier : stage === 'full' ? 0.7 : 1;
      if (r < bloom && B.whole()) three(B, end, unit(add(q.t, [0, 0.35, 0])), { rad: 0.0048 * s, petal: 1.05, eye: '#e6dc5e', core: ['#a5b53e', '#e6dc62'], n: 7, stain: 0.34, heart: 0.34, torn: true }, rnd);
      else if (r < bloom + fruit) wheel(B, end, q.t, 0.0039 * s, stage === 'dry' ? ['#5f3f2a', '#8a6242'] : stage === 'seed' ? ['#57343a', '#93645a'] : ['#7f9c3f', '#a9bd62'], rnd);
      else ball(B, end, q.t, 0.0021 * s, '#9db35c', '#d3dcaa', 0, rnd);
    }
  }
  // The fruit: a ring of flat seeds on edge about a dimple, its rim ribbed by them.
  function wheel(B, c, d, r, h, rnd) {
    const P = B.pig, n = B.n(14, 4), base = P.pos.length / 3, u = _hdPerp(d), v = _hdCross(d, u), a = hex(h[0]), b = hex(h[1]);
    _hdVert(P, add(c, mul(d, r * 0.15)), lit(mul(a, 0.7), 0.2), 9, 0); _hdVert(P, sub(c, mul(d, r * 0.45)), lit(a, 0.2), 9, 0);
    for (let j = 0; j < n; j++) { const e = j / n * TAU, rib = j % 2 || !B.whole(), w = r * (rib ? 1.06 : 0.84), o = add(mul(u, Math.cos(e) * w), mul(v, Math.sin(e) * w)); _hdVert(P, add(add(c, mul(o, 0.72)), mul(d, r * 0.5)), lit(mul(b, rib ? 1.1 : 0.7), 0.25), 9, 0); _hdVert(P, add(c, o), lit(mul(a, rib ? 1.25 : 0.7), 0.2), 9, 0); }
    for (let j = 0; j < n; j++) { const p = base + 2 + j * 2, q = base + 2 + (j + 1) % n * 2; P.idx.push(base, p, q, p, p + 1, q, q, p + 1, q + 1, base + 1, q + 1, p + 1); }
  }

  function stages(start, end, buds, stands) {
    return (p, month) => {
      if (typeof diedBack === 'function' && diedBack(p, month)) return stands ? 'dry' : 'rest';
      if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
      const ph = handPhase(month, p.bloom_start || start, p.bloom_end || end);
      return ph < 0 ? 'leaf' : ph < 0.01 && buds ? 'bud' : ph < 0.99 ? 'flower' : ph <= 1 ? 'full' : 'seed';
    };
  }
  HAND_MODELS['sagittaria cuneata'] = { key: 'sagittaria cuneata', variants: 2, leaf: '#5f9054', stage: stages(7, 8, false, false), rises: { leaf: true }, card: { texel: 0.0022 }, build: arrowhead };
  HAND_MODELS['alisma triviale'] = { key: 'alisma triviale', variants: 2, leaf: '#74a553', skin: 'matte', stage: stages(6, 8, true, true), rises: { leaf: true }, card: { texel: 0.0022 }, build: plantain };
})();

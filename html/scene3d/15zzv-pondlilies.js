// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// Plants made by hand (V4.96, F369): two whose leaves lie on the water. One leaf (`pad`) serves both, a round one cleft to
// its stalk, and stiff: it lies level, or tipped on the rims of the leaves under it. Read from iNaturalist photographs (their
// ids in brackets). The owner has reviewed neither. Both are `afloat`: whole near the eye and their own light build beyond,
// never a picture on a card.
//
// YELLOW POND-LILY (Nuphar variegata), 1.5 m across on the water.
// * The leaves: 13 to 25 cm, longer than broad, flat, a narrow cleft between two round lobes, a midrib and fine veins that sweep
//   from it to the rim, a sheen (201089597); wine-red beneath (the one turned over there). They lie over one another in a patch
//   (319068377, 312027383), some yellowing from an edge; where they are crowded one lies on the rims of others (30625563).
// * The flower: a globe 4.7 cm across on a stout stalk (to scale in 397167), three outer sepals dark green outside to
//   past half way up and three broad golden ones, dark red inside at the foot (154809816); in the middle, nearly level with
//   the rim, a flat yellow disc with lines on it like a clock's, and round it a ring of curled maroon stamens (397167, 209565795).
//   It never opens flat.
// * The fruit: a ribbed green flask with the disc for a lid (318722982).
//
// FLOATING MARSH-MARIGOLD (Caltha natans), 0.45 m across.
// * Kidney-shaped leaves 2.5 to 5 cm wide with a scalloped edge, along stems that trail under the water, single ones far out and
//   a bay or two left open (32608873, 529041260, 162909396). In a thick mat some stand up off the water (169563184).
// * The flower: five white spoons that do not touch, about a green pincushion, two or three to a brown stalk a few
//   centimetres tall (297093572, 415214124); then a green bur of some thirty clubs. It is drawn 1.2 cm across, as the
//   photographs show it beside a finger (415214124). The catalogue says 3 cm; the plan has that for the owner.
//
// Estimates: how many leaves a patch has, how many are raised, how many are turning yellow by September.
(function () {
  const add = _hdAdd, sub = _hdSub, mul = _hdMul, unit = _hdUnit, lit = handLit, mix = handMix, TAU = 6.2832, GOLD = 2.39996;
  const own = (h, through) => lit(handRgb(h), through == null ? 0.15 : through);
  const line = (part, pts, r0, r1, sides, c) => handTube(part, pts, (k) => r0 + (r1 - r0) * k, sides, c, 0);
  // Broadest past its middle, round at the end, narrowed to its foot.
  const SPOON = (x) => (x < 0.58 ? 0.34 + 0.66 * Math.sin(1.5708 * x / 0.58) : Math.sqrt(Math.max(0.035, 1 - Math.pow((x - 0.58) / 0.42, 2))));

  // A sepal of the pond-lily's: as broad as it is long, its top one shallow arc.
  const SEPAL = (x) => (x < 0.62 ? 0.36 + 0.64 * Math.sin(1.5708 * x / 0.62) : Math.sqrt(Math.max(0.14, 1 - Math.pow((x - 0.62) / 0.38, 2.6))));

  // What already lies on the water, as a table of heights. A leaf is stiff: laid after others it comes to rest on the highest of what is
  // under it, tipped so that its middle lies as low as it can, and it neither drapes over them nor cuts through one.
  function mat(R, step) {
    const M = 128, c = 2 * R / M, up = new Float32Array(M * M), cell = (v) => Math.max(0, Math.min(M - 1, Math.floor((v + R) / c)));
    const each = (x, z, r, fn) => { for (let j = cell(z - r); j <= cell(z + r); j++) for (let i = cell(x - r); i <= cell(x + r); i++) fn(j * M + i, (i + 0.5) * c - R, (j + 0.5) * c - R); };
    const low = (x, z) => { let h = 0; each(x, z, c, (k) => { h = Math.max(h, up[k]); }); return h; };
    const taken = (x, z, r) => { let n = 0; each(x, z, r, (k, u, v) => { if (up[k] && Math.hypot(u - x, v - z) < r) n++; }); return n; };      // how much of the water about a place
    // `top(x, z)`: how high a new leaf would be there, or null where it is not. Hands back how far it goes up, and its slope along x and
    // along z. `held`: it stands on a stalk of its own, goes straight up, and is lain on by none.
    const rest = (at, reach, top, held) => {
      const put = []; let best = null, least = 1e9, mx = 0, mz = 0;
      each(at[0], at[2], reach, (k, x, z) => { const h = top(x, z); if (h != null) { put.push([k, x - at[0], z - at[2], h]); mx += x - at[0]; mz += z - at[2]; } });
      for (let s = 0; s < (held ? 1 : 4); s++) for (let a = 0; a < (s ? 10 : 1); a++) {
        const gx = 0.045 * s * Math.cos(a * 0.6283), gz = 0.045 * s * Math.sin(a * 0.6283); let rise = 0;
        for (const [k, x, z, h] of put) rise = Math.max(rise, Math.max(0.0018, up[k]) - h - gx * x - gz * z);
        const mean = rise + (gx * mx + gz * mz) / (put.length || 1);
        if (mean < least - 1e-6) { least = mean; best = [rise, gx, gz]; }
      }
      if (!held) for (const [k, x, z, h] of put) up[k] = h + best[0] + best[1] * x + best[2] * z + step;
      return best;
    };
    // Where a stalk can come up: the open water nearest to a place, for none grows through a leaf.
    const gap = (x, z, far, tries) => { for (let j = 0; j < (tries || 420); j++) { const r = 0.011 * Math.sqrt(j), u = x + Math.cos(j * GOLD) * r, v = z + Math.sin(j * GOLD) * r; if (Math.hypot(u, v) < far && !low(u, v)) return [u, 0, v]; } return [x, 0, z]; };
    return { low: low, taken: taken, rest: rest, gap: gap };
  }
  // A round leaf cleft from behind to its stalk's end: rings from there to the rim, spokes from one lobe round to the other,
  // and its rim finer than its middle. `N` is its face, `T` the way to its tip; `q`: its half length and half width as shares
  // of `L`, how far forward of the stalk its middle is, the angle the cleft's sides stand at, how round its lobes are, `teeth`
  // (how deep its rim is scalloped, a scallop to a spoke), `sweep` (how far its veins bow forward from the midrib before they
  // turn out; none where they spread from the stalk's end), `vein` [how much paler, how wide, one on every so many spokes],
  // `crease` (how far every other spoke is sunk), `odd` (how far its outline is from even), `edge` (how much paler its rim).
  // The shader is asked for no veins: it folds a leaf along its midrib, and these lie flat.
  // `on`: the mat it is laid on, or null for one held clear; `held`: one that rises off the mat.
  function pad(B, at, T, N, L, q, tint, on, rnd, held) {
    const P = B.leaf, S = _hdCross(T, N), whole = B.whole(), rings = B.n(q.rings, q.sweep ? 2 : 1), side = B.n(q.side, q.sweep ? 6 : 5), n = 2 * side, fine = B.n(3, 1), b0 = P.pos.length / 3, ph = rnd() * 6, ph2 = rnd() * 6, sick = q.sick * rnd() * rnd(), spot = rnd() * TAU;
    const relief = (r, th) => { const e = r / L; return L * (q.dish * e * e + q.wave * e * e * Math.sin(3 * th + ph) + (q.crease || 0) * e * Math.cos(Math.PI * side * th / q.shut)); };
    const rimAt = (th) => { const cs = Math.cos(th), sn = Math.sin(th), A = cs * cs / (q.a * q.a) + sn * sn / (q.b * q.b), K = cs * q.c / (q.a * q.a), C = q.c * q.c / (q.a * q.a) - 1, k = Math.max(0, (Math.abs(th) - q.shut * 0.78) / (q.shut * 0.22)); return (K + Math.sqrt(K * K - A * C)) / A * (1 - q.round * Math.pow(k, 2.6)) * (1 + (q.odd || 0) * (Math.sin(2 * th + ph2) + 0.6 * Math.sin(5 * th + ph))); };
    // (A little past its rim, so that two whose edges only touch know of each other; and not across its cleft.)
    const lie = on ? on.rest(at, L * 0.75, (x, z) => { const dx = x - at[0], dz = z - at[2], u = dx * T[0] + dz * T[2], v = dx * S[0] + dz * S[2], r = Math.hypot(u, v), th = Math.atan2(v, u); return Math.abs(th) > q.shut + 0.08 || r > 1.05 * L * rimAt(Math.max(-q.shut, Math.min(q.shut, th))) ? null : at[1] + T[1] * u + S[1] * v + N[1] * relief(r, th); }, held) : [0, 0, 0];
    // The place `e` of the way out along the spoke that ends at `th`.
    const where = (e, end, cut) => {
      const th = end * (1 - q.sweep * (1 - e) * Math.max(0, Math.cos(end / 2))), r = L * rimAt(end) * (1 - (cut || 0)) * e, p = add(at, add(add(mul(T, r * Math.cos(th)), mul(S, r * Math.sin(th))), mul(N, relief(r, th))));
      return [p[0], p[1] + lie[0] + lie[1] * (p[0] - at[0]) + lie[2] * (p[2] - at[2]), p[2]];
    };
    const shade = (e, th) => {                               // yellow, and brown at the rim, from one side as it ages
      const old = Math.max(0, Math.min(1, sick * (0.2 + 1.0 * e) * (0.6 + 0.6 * Math.cos(th - spot) + 0.3 * Math.sin(5 * th + ph2))));
      const f = e > 0.99 ? 1 + (q.edge || 0) : 1; return [f * tint[0] * (1 + 1.1 * old), f * tint[1] * (1 + 0.12 * old), f * tint[2] * (1 - 0.35 * old)];
    };
    const out = (i) => Math.pow(i / rings, 0.85), spoke = (j) => q.shut * (j - side) / side;
    _hdVert(P, where(0, 0), shade(0, 0), 9, 0);
    for (let i = 1; i <= rings; i++) for (let j = 0, m = i === rings ? n * fine : n; j <= m; j++) { const th = q.shut * (2 * j / m - 1), e = out(i); _hdVert(P, where(e, th, i === rings && whole && j % 3 === 0 ? q.teeth : 0), shade(e, th), 9, 0); }
    const ring = (i, j) => b0 + 1 + (i - 1) * (n + 1) + j, f = rings > 1 ? fine : 1;
    if (rings > 1) for (let j = 0; j < n; j++) P.idx.push(b0, ring(1, j + 1), ring(1, j));
    else for (let j = 0; j < n * fine; j++) P.idx.push(b0, ring(1, j + 1), ring(1, j));
    for (let i = 1; i < rings; i++) { const k = i === rings - 1 ? f : 1; for (let j = 0; j < n; j++) { for (let g = 0; g < k; g++) P.idx.push(ring(i, j), ring(i + 1, j * k + g + 1), ring(i + 1, j * k + g)); P.idx.push(ring(i, j), ring(i, j + 1), ring(i + 1, (j + 1) * k)); } }
    if (whole && q.vein) for (let j = q.vein[2]; j < n; j += q.vein[2]) {
      // A vein: a ribbon that lies along a spoke of the blade, the middle one the widest.
      const th = spoke(j), mid = j === side, v0 = P.pos.length / 3, w = q.vein[1] * L * (mid ? 2.6 : 1), pale = 1 + q.vein[0] * (mid ? 1.8 : 1), last = rings;
      for (let i = 1; i <= last; i++) { const e = i === last ? 0.95 : out(i), p = where(e, th), a = where(Math.max(0, e - 0.1), th), d = unit(sub(p, a)), x = mul(_hdCross(d, [0, 1, 0]), w * (1 - 0.7 * e)), c = mul(shade(e, th), pale), y = [0, 0.0005, 0]; _hdVert(P, add(add(p, x), y), c, 9, 0); _hdVert(P, add(sub(p, x), y), c, 9, 0); }
      for (let i = 0; i < last - 1; i++) { const o = v0 + i * 2; P.idx.push(o, o + 2, o + 1, o + 1, o + 2, o + 3); }
    }
  }
  // Laid on the water at height `y`, its tip toward `az`; or lifted off it, leaning back from the way it faces.
  const flat = (az) => [Math.cos(az), 0, Math.sin(az)];
  function lifted(az, tip, roll) { const T = unit(add(flat(az), [0, Math.tan(tip), 0])), s = _hdCross(T, [0, 1, 0]); return [T, unit(add(_hdCross(unit(s), T), mul(unit(s), roll)))]; }

  // ── The pond-lily ────────────────────────────────────────────────────────
  const LILY = { a: 0.5, b: 0.42, c: 0.15, shut: 3.1, round: 0.46, rings: 5, side: 15, teeth: 0, sweep: 0.42, vein: [0.13, 0.0034, 1], dish: 0.03, wave: 0.018, sick: 0.35, odd: 0.018, edge: 0.22 };
  // Its flower: a deep cup of thick sepals, three smaller and dark green outside to half way up, three broad and yellow; red within at
  // the foot; in the middle, nearly level with the rim, a flat disc with lines on it like a clock's; and between the two a thick ring
  // of stamens, three deep, straps that arch out and curl back: gold in one flower (209565795), maroon with gold sides in the next (397167).
  function cup(B, c, d, r, open, rnd) {
    const turn = rnd() * TAU, Y = handRgb('#f0a206'), Y2 = handRgb('#f9b914'), G = handRgb('#3f6420'), R = handRgb('#6e1712');
    for (let i = 0; i < 6; i++) {
      const outer = i % 2 === 0, q = handRing(d, turn + i / 6 * TAU, 1.5), len = r * (outer ? 1.5 : 1.74), curl = (outer ? 1.62 : 2.0) - open;
      handSheet(B.pig, add(c, add(mul(q.r, r * (outer ? 0.13 : 0.1)), mul(d, outer ? 0 : r * 0.04))), q.t, q.n, { len: len, wid: len * (outer ? 0.92 : 1.02), rows: B.n(12, 3), cols: B.n(8, 2), profile: SEPAL, bend: (x) => curl * Math.pow(x, 0.8), cup: (x) => 1.3 - 0.75 * x * x, wave: { amp: 0.02, k: 0.8, ph: rnd() * 6 },
        col: (x, u) => lit(mix(R, mix(Y, Y2, x), Math.min(1, Math.max(0, (x - 0.4 + 0.12 * Math.abs(u)) * 5))), 0.45), back: (x, u) => mix(G, mix(Y, Y2, x), Math.max(0, Math.min(1, ((x - (outer ? 0.72 : 0.2)) + 0.24 * Math.abs(u)) * 4.5))) });
    }
    if (!B.whole()) { handLathe(B.pig, c, d, [[r * 0.1, r * 0.55], [r * 0.6, r * 0.5], [r * 0.66, 0.0004]], 6, () => own('#eeb322', 0.3)); return; }
    const gold = rnd() < 0.5;
    for (let ring = 0; ring < 3; ring++) for (let i = 0, m = 27 - 3 * ring; i < m; i++) {
      const q = handRing(d, (i + 0.33 * ring) / m * TAU + 0.1 * (rnd() - 0.5), 1.18 - 0.32 * ring), t = 0.8 + 0.4 * rnd();
      handSheet(B.pig, add(add(c, mul(q.r, r * (0.4 - 0.02 * ring))), mul(d, r * (0.5 + 0.12 * ring))), q.t, q.n, { len: r * (0.36 - 0.02 * ring) * (0.88 + 0.24 * rnd()), wid: r * 0.13, rows: 4, cols: 2, cup: 0.7, profile: (x) => 0.9 + 0.1 * x, bend: (x) => -(1.35 + 0.4 * ring) * Math.pow(x, 1.3),
        col: (x, u) => lit(mul(gold ? mix(handRgb('#c98a1f'), handRgb('#f0b840'), 0.35 + 0.65 * x * (1 - 0.5 * Math.abs(u))) : mix(handRgb(Math.abs(u) > 0.5 ? '#c8791f' : '#6a2616'), handRgb('#3d1711'), Math.min(1, 1.3 * x)), t), 0.3) });
    }
    const face = handRgb('#f6b91c'), ray = handRgb('#d79a1c');
    handLathe(B.pig, c, d, [[0.05, 0.1], [0.5, 0.33], [0.78, 0.37], [0.92, 0.46], [0.98, 0.45], [0.985, 0.35], [0.965, 0.18], [0.94, 0.02]].map((q) => [q[0] * r, q[1] * r]), 30, (k, a) => lit(mix(face, ray, k > 0.6 && Math.round(a / TAU * 30) % 2 ? 0.75 : k < 0.45 ? 0.5 : 0.08), 0.3));
  }
  // Shut: a ball green at its foot and yellow above, a dark seam where each of the three outer sepals laps the next.
  function ball(B, c, d, r, ripe) {
    const G = handRgb('#748f34'), Y = handRgb('#e9b92a'), foot = handRgb('#4a6625'), seam = handRgb('#55601f');
    handLathe(B.pig, c, d, handEgg(r * 1.75, r * 0.9, B.n(11, 4), 1.05, 0.52), B.n(24, 6), (k, a) => { const e = Math.abs(Math.sin(1.5 * a)); return lit(mix(mix(mix(G, Y, Math.min(1, ripe * (0.05 + 0.85 * k + 0.5 * Math.pow(e, 5)))), foot, Math.max(0, 1 - k * 4.5)), seam, B.whole() && e > 0.99 ? 0.85 - 0.6 * k : 0), 0.2); });
  }
  // The fruit: a ribbed green flask with the flower's disc still on it as a lid, and rags of the flower at its foot.
  function flask(B, c, d, r, rnd) {
    const a = handRgb('#5f7a35'), b = handRgb('#8f9f4c'), lid = handRgb('#a08a3e'), n = B.n(26, 6);
    handLathe(B.pig, c, d, [[0, 0.3], [0.16, 0.62], [0.5, 0.84], [0.9, 0.78], [1.25, 0.55], [1.45, 0.47], [1.6, 0.56], [1.68, 0.6], [1.66, 0.42], [1.58, 0.05]].filter((q, i) => B.whole() || i % 2 === 0 || i === 9).map((q) => [q[0] * r, q[1] * r]), n, (k, an) => lit(k > 0.72 ? mul(lid, Math.round(an / TAU * n) % 2 ? 0.75 : 1.1) : mix(a, b, Math.round(an / TAU * n) % 2 ? 0.1 : 0.85), 0.15));
    if (B.whole()) for (let i = 0; i < 5; i++) { const q = handRing(d, i / 5 * TAU + rnd(), 1.3 + 0.5 * rnd()); handSheet(B.pig, c, q.t, q.n, { len: r * (0.6 + 0.4 * rnd()), wid: r * 0.5, rows: 3, cols: 2, bend: [0.3, 1.1], cup: 0.6, profile: SPOON, col: () => own(i % 2 ? '#7a3d26' : '#5e3a22', 0.15) }); }
  }
  // It creeps on the bottom, so its leaves come up anywhere in its patch and lie over one another.
  function lily(B, o) {
    const { rnd, W, H, stage } = o, s = Math.min(1, W / 1.35), rest = stage === 'rest', old = stage === 'seed' || rest, n = rest ? 9 : stage === 'leaf' ? 28 : 38, R = W * 0.43, on = mat(W * 0.62, 0.0034);
    // (Laid in no order of place, so that here an inner one is uppermost and there an outer.)
    for (const i of Array.from({ length: n }, (x, k) => k).sort((a, b) => (a * 0.618) % 1 - (b * 0.618) % 1)) {
      const r = R * Math.pow((i + 0.5) / n, 0.56) * (0.88 + 0.24 * rnd()), a = i * GOLD + 0.5 * rnd(), L = s * (0.13 + 0.115 * Math.pow(rnd(), 0.7)) * (rest ? 0.8 : 1), az = a + 2.6 * (rnd() - 0.5);
      const t = 0.84 + 0.3 * rnd(), warm = old && rnd() < 0.55 ? 0.9 : rnd() < 0.12 ? 0.6 : 0, tint = rest ? [1.0, 0.62, 0.5] : [t * (0.95 + 0.85 * warm), t * (1 + 0.16 * warm), t * (0.92 - 0.2 * warm)], y = 0.003, q = Object.assign({}, LILY, { sick: old ? 1.1 : 0.45, b: LILY.b + 0.03 * (rnd() - 0.5) });
      pad(B, [Math.cos(a) * r - Math.cos(az) * L * 0.15, y, Math.sin(a) * r - Math.sin(az) * L * 0.15], ...lifted(az, 0.03 * (rnd() - 0.4), 0.06 * (rnd() - 0.5)), L, q, tint, on, rnd);
    }
    if (rest || stage === 'leaf') return;
    const kinds = { flower: ['cup', 'cup', 'ball', 'cup', 'ball', 'ball'], full: ['cup', 'cup', 'cup', 'ball', 'cup', 'ball', 'cup'], late: ['cup', 'flask', 'cup', 'flask', 'ball', 'flask'], seed: ['flask', 'flask', 'flask', 'flask', 'flask'] }[stage] || ['cup'];
    kinds.forEach((kind, i) => {
      const a = i * 2.399 * 1.7 + 0.9 + 0.4 * rnd(), r = R * (0.24 + 0.56 * ((i * 0.7549 + 0.15) % 1)), lean = kind === 'flask' ? 0.5 + 0.7 * rnd() : 0.12 + 0.3 * rnd(), foot = on.gap(Math.cos(a) * r, Math.sin(a) * r, W * 0.44), tall = Math.min(H * 0.62, s * (kind === 'flask' ? 0.035 + 0.02 * rnd() : 0.065 + 0.055 * rnd())), az = a + 2 * rnd();
      const pts = handPath(foot, handDir(az, 1.5708 - lean * 0.3), handDir(az, 1.5708 - lean), tall, B.n(6, 2), 1), e = handAlong(pts, 1);
      line(B.pig, pts, 0.0046 * s, 0.0036 * s, B.n(10, 4), own('#87a048', 0.2));
      if (kind === 'cup') cup(B, e.at, e.dir, 0.0235 * s * (0.92 + 0.16 * rnd()), 0.04 + 0.3 * rnd(), rnd); else if (kind === 'ball') ball(B, e.at, e.dir, 0.0145 * s * (0.8 + 0.4 * rnd()), 0.35 + 0.65 * rnd()); else flask(B, e.at, e.dir, 0.0185 * s, rnd);
    });
  }

  // ── The floating marsh-marigold ──────────────────────────────────────────
  const KIDNEY = { a: 0.44, b: 0.5, c: 0.09, shut: 2.74, round: 0.3, rings: 3, side: 13, teeth: 0.024, sweep: 0, vein: [0.3, 0.008, 2], dish: 0.035, wave: 0.03, sick: 0.35, crease: 0.013, odd: 0.04, edge: 0.3 };
  // A flower a centimetre across: five white spoons that do not touch, a green pincushion, a ring of yellow anthers.
  function white(B, c, d, r, rnd) {
    const turn = rnd() * TAU, W = handRgb('#fbfbf5'), G = handRgb('#dfe8bc');
    for (let i = 0; i < 5; i++) {
      const q = handRing(d, turn + i / 5 * TAU, 1.12 + 0.2 * rnd()), len = r * (0.9 + 0.2 * rnd());
      handSheet(B.pig, add(c, mul(q.r, r * 0.1)), q.t, q.n, { len: len, wid: len * 0.62, rows: B.n(5, 2), cols: B.n(3, 1), profile: SPOON, cup: 0.45, bend: [0.2, -0.25], col: (x) => lit(mix(G, W, 0.3 + 3 * x), 0.65), back: (x) => mix(G, W, 0.3 + 0.6 * x) });
    }
    const green = handRgb('#a3c832');
    if (!B.whole()) { handStar(B.pig, add(c, mul(d, r * 0.05)), d, 0, 5, [r * 0.34, r * 0.16], null, own('#8fb52e', 0.3), own('#a9c23a', 0.3)); return; }
    handLathe(B.pig, c, d, [[0, r * 0.26], [r * 0.18, r * 0.34], [r * 0.36, r * 0.24], [r * 0.45, 0]], 9, () => lit(mul(green, 0.8), 0.25));
    for (let i = 0; i < 36; i++) { const k = (i + 0.5) / 36, q = handRing(d, i * GOLD, 1.4 * Math.sqrt(k)); handPod(B.pig, add(c, add(mul(d, r * 0.14), mul(q.t, r * 0.22))), q.t, r * 0.24, r * 0.062, 0.6, lit(green, 0.3), lit(mul(green, 1.15), 0.3), own('#c6cf52', 0.4)); }
    for (let i = 0; i < 16; i++) { const q = handRing(d, (i + 0.4 * rnd()) / 16 * TAU, 0.95 + 0.25 * rnd()), l = r * (0.5 + 0.08 * rnd()); handSliver(B.pig, add(c, mul(q.r, r * 0.12)), q.t, q.n, l, r * 0.03, 0, own('#e9edcf', 0.5), own('#e9edcf', 0.5)); handKite(B.pig, add(c, add(mul(q.r, r * 0.12), mul(q.t, l * 0.92))), q.t, _hdCross(q.t, q.n), r * 0.12, r * 0.07, 0.5, own('#e6cf4a', 0.4), own('#e6cf4a', 0.4)); }
  }
  // What it leaves: a green bur of some thirty little clubs, each with a beak.
  function bur(B, c, d, r, ripe, rnd) {
    const m = B.n(30, 0), a = handRgb(ripe ? '#8a8a3e' : '#7ea52c'), b = handRgb(ripe ? '#a3904a' : '#a5c544');
    handLathe(B.pig, c, d, handEgg(r * (B.whole() ? 1.0 : 1.5), r * (B.whole() ? 0.5 : 0.8), 4, 1, 0.5), B.n(8, 5), () => lit(mul(a, 0.8), 0.2));
    for (let i = 0; i < m; i++) { const k = (i + 0.5) / m, q = handRing(d, i * GOLD, 0.12 + 1.95 * Math.sqrt(k)), t = 0.88 + 0.24 * rnd(); handPod(B.pig, add(c, add(mul(d, r * 0.5), mul(q.t, r * 0.32))), q.t, r * (0.68 + 0.14 * rnd()), r * 0.135, 0.62, lit(mul(a, t), 0.25), lit(mul(b, t), 0.25), lit(mul(b, 1.15), 0.3)); }
  }
  function marigold(B, o) {
    const { rnd, W, H, stage } = o, s = Math.min(1, W / 0.42), rest = stage === 'rest', R = W * 0.44, n = rest ? 26 : stage === 'leaf' ? 104 : 130, old = stage === 'seed' || rest, on = mat(W * 0.62, 0.0011), raised = (i) => !rest && i % 9 === 3;
    // Its stems creep on the water, some four millimetres thick: they show wherever the leaves part, a single leaf
    // stands at the end of each far out, and every flower stalk rises from one of them. In the cold months what is left of
    // them lies on the water, brown. The patch is not round: it has a bay or two of open water.
    const ends = Array.from({ length: 7 }, (x, k) => [R * (1.1 + 0.2 * rnd()), k * 0.8976 + 0.5 * rnd(), k % 2 ? 1 : -1, 6 * rnd()]);
    const runs = ends.concat(ends).map(([r, a, side, ph], k) => Array.from({ length: 21 }, (x, j) => { const t = j / 20, fork = k > 6, e = a + (fork ? side * (0.32 - 0.95 * t) : side * 0.6 * (1 - t)) + 0.07 * Math.sin(8 * t + ph), q = r * (fork ? 0.42 + 0.46 * t : 0.06 + 0.94 * t); return [Math.cos(e) * q, 0.0008, Math.sin(e) * q]; }));
    for (const run of rest ? [] : runs) line(B.pig, run.filter((p, j) => B.whole() || j % 5 === 0), 0.0019 * s, 0.0012 * s, B.n(6, 3), own('#84934a', 0.15));
    const bays = [0, 1].map((k) => { const a = k * 2.7 + 1.5 * rnd(); return [Math.cos(a) * R * 0.68, Math.sin(a) * R * 0.68, R * (0.27 - 0.06 * k)]; });
    for (let i = 0; rest && i < 8; i++) {
      const a = i / 8 * TAU + 0.5 * rnd(), pts = handPath([Math.cos(a) * 0.012, 0.0022, Math.sin(a) * 0.012], handDir(a, 0), handDir(a + 1.1 * (rnd() - 0.5), 0), R * (0.8 + 0.25 * rnd()), 8, 1);
      line(B.pig, pts, 0.0019 * s, 0.0012 * s, B.n(6, 3), own('#5b4a35', 0.15));
    }
    for (const i of Array.from({ length: n }, (x, k) => k).sort((a, b) => raised(a) - raised(b) || (a * 0.618) % 1 - (b * 0.618) % 1)) {
      const lone = !rest && i > n - 15, end = runs[(n - 1 - i) % 14][20], r = lone ? Math.hypot(end[0], end[2]) : R * Math.pow((i + 0.4) / n, 0.54) * (0.9 + 0.2 * rnd()), a = lone ? Math.atan2(end[2], end[0]) : i * GOLD + 0.4 * rnd(), L = s * (0.026 + 0.022 * rnd()) * (rest ? 0.8 : 1), az = a + 2.4 * (rnd() - 0.5), up = raised(i) && r < R * 0.85, t = 0.84 + 0.32 * rnd(), warm = old && rnd() < 0.5 ? 0.9 : rnd() < 0.08 ? 0.7 : 0;
      const tint = rest ? [1.0, 0.6, 0.5] : [t * (stage === 'leaf' ? 0.78 : 0.96 + 0.75 * warm), t * (1 + 0.14 * warm), t * (0.9 - 0.2 * warm)], tall = up ? Math.min(H * 0.5, s * (0.008 + 0.012 * rnd())) : 0.0036;
      // Each finds the openest water near its place: they lie side by side, and only their edges lap.
      let at = [Math.cos(a) * r, tall, Math.sin(a) * r], least = lone ? 0 : 1e9;
      for (let j = 0, x0 = at[0], z0 = at[2]; !lone && j < 14; j++) {
        const x = x0 + (j ? 0.1 * s * (rnd() - 0.5) : 0), z = z0 + (j ? 0.1 * s * (rnd() - 0.5) : 0), full = Math.hypot(x, z) > R * 1.03 || !rest && bays.some((b) => Math.hypot(x - b[0], z - b[1]) < b[2]) ? 1e9 : on.taken(x + Math.cos(az) * L * KIDNEY.c, z + Math.sin(az) * L * KIDNEY.c, L * 0.44);
        if (full < least) { least = full; at = [x, tall, z]; }
      }
      if (least > 1e8) continue;
      pad(B, at, ...(up ? lifted(az, -0.12 + 0.3 * rnd(), 0.4 * (rnd() - 0.5)) : lifted(az, 0.05 * (rnd() - 0.5), 0.1 * (rnd() - 0.5))), L, Object.assign({}, KIDNEY, up ? { dish: 0.12, wave: 0.05 } : null, old ? { sick: 1 } : null), tint, on, rnd, up);
    }
    if (rest || stage === 'leaf') return;
    // Its flowers stand a few centimetres clear, two or three to a stalk, a small leaf where each parts from it.
    const bare = [].concat(...runs).filter((p) => !on.low(p[0], p[2]) && Math.hypot(p[0], p[2]) < R * 1.05), stalks = stage === 'seed' ? 13 : 16, mostly = { flower: ['white', 'bud', 'white'], full: ['white', 'bur', 'white'], seed: ['bur', 'bur', 'bur'] }[stage] || ['white', 'bur', 'bur'];
    for (let i = 0; i < stalks; i++) {
      const a = i * GOLD + 0.5 + 0.4 * rnd(), r = R * (0.12 + 0.8 * Math.sqrt((i + 0.4) / stalks)), root = bare[(i * (bare.length % 7 ? 7 : 1) + 3) % bare.length], foot = root ? [root[0], 0.001, root[2]] : on.gap(Math.cos(a) * r, Math.sin(a) * r, R * 1.1, 30), az = a + 3 * rnd(), tall = Math.min(H * 0.85, s * (0.026 + 0.02 * rnd())), pts = handPath(foot, handDir(az, 1.25), handDir(az + 1, 1.45), tall, B.n(5, 2), 1), green = own(i % 3 ? '#8d9a50' : '#8a7f48', 0.2), knee = handAlong(pts, 0.6), e = handAlong(pts, 1);
      line(B.pig, pts, 0.0014 * s, 0.001 * s, B.n(5, 3), green);
      const tips = [[e.at, unit(add(e.dir, mul(flat(az + 2), 0.35 * rnd()))), mostly[0]]];
      for (let j = 1; j < (i % 3 ? 3 : 2); j++) { const v = handRing(knee.dir, az + j * 2.6 + rnd(), 0.75), l = tall * (0.32 + 0.2 * rnd()), q = handPath(knee.at, v.t, unit(add(v.t, [0, 1.2, 0])), l, B.n(4, 1), 1), w = handAlong(q, 1); line(B.pig, q, 0.001 * s, 0.0008 * s, B.n(4, 3), green); tips.push([w.at, unit(add(w.dir, [0, 0.4, 0])), mostly[j]]); }
      if (B.whole()) pad(B, knee.at, ...lifted(az + 1.4, 0.5, 0.2), 0.011 * s, Object.assign({}, KIDNEY, { rings: 2, side: 6, dish: 0.2 }), [1, 1.05, 0.9], null, rnd);
      for (const [at, d, kind] of tips) {
        if (kind === 'white') white(B, at, d, 0.0068 * s * (0.88 + 0.24 * rnd()), rnd);
        else if (kind === 'bur') bur(B, at, d, 0.0036 * s * (0.85 + 0.3 * rnd()), old && rnd() < 0.5, rnd);
        else handLathe(B.pig, at, d, handEgg(0.0044 * s, 0.0019 * s, B.n(6, 3), 1, 0.5), B.n(8, 4), (k) => lit(mix(handRgb('#c9d59a'), handRgb('#f6eeea'), k), 0.4));
      }
    }
  }
  const stage = (start, end, late) => (p, month) => {
    if (typeof diedBack === 'function' && diedBack(p, month)) return 'rest';
    if ((p.opacity == null ? 1 : p.opacity) < 0.25) return 'leaf';
    const ph = handPhase(month, p.bloom_start || start, p.bloom_end || end);
    return ph < 0 ? 'leaf' : ph < 0.3 ? 'flower' : ph < 0.9 || (ph <= 1 && !late) ? 'full' : ph <= 1 ? 'late' : 'seed';
  };
  HAND_MODELS['nuphar variegata'] = { key: 'nuphar variegata', variants: 2, leaf: '#4a7337', under: ['#8b6a4c', 0.55], skin: 'glossy', stage: stage(6, 8, true), afloat: true, build: lily };
  HAND_MODELS['caltha natans'] = { key: 'caltha natans', variants: 2, leaf: '#5b8834', under: ['#93a86a', 0.5], skin: 'glossy', stage: stage(6, 7, false), afloat: true, build: marigold };
})();

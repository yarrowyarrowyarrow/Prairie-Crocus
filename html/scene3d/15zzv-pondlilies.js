// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// Plants made by hand (V4.96, F369): two whose leaves lie on the water. One leaf (`pad`) serves both, a round one cleft to
// its stalk. Read from iNaturalist photographs (their ids in brackets). The owner has reviewed neither. Both are `afloat`:
// whole near the eye and their own light build beyond, never a picture on a card.
//
// YELLOW POND-LILY (Nuphar variegata), 1.5 m across on the water.
// * The leaves: 13 to 25 cm, longer than broad, a narrow cleft, a midrib with veins to either side, a sheen (201089597);
//   wine-red beneath (the one turned over there). They lie over one another in a patch (319068377, 312027383), some yellowing
//   from an edge, and where they are crowded a few stand clear of the water (30625563).
// * The flower: a globe 4.7 cm across on a stout stalk (to scale in 397167), three outer sepals green on the back and three
//   broad golden ones, dark red inside at the foot (154809816), a crowd of yellow straps with maroon among them, and in the
//   middle a flat yellow disc with lines on it like a clock's (209565795). It never opens flat.
// * The fruit: a ribbed green flask with the disc for a lid (318722982).
//
// FLOATING MARSH-MARIGOLD (Caltha natans), 0.45 m across.
// * Kidney-shaped leaves 2.5 to 5 cm wide with a scalloped edge, along stems that trail and root (32608873, 529041260,
//   162909396). In a thick mat some stand up off the water (169563184).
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

  // A round leaf cleft from behind to its stalk's end: rings from there to the rim, spokes from one lobe round to the
  // other. `N` is its face, `T` the way to its tip; `q`: its half length and half width as shares of `L`, how far forward of the stalk its middle is, the
  // angle the cleft's sides stand at, how round its lobes' corners are, `teeth` a side, `palm` for veins that spread from the stalk's end.
  function pad(B, at, T, N, L, q, tint, low, rnd) {
    const P = B.leaf, S = _hdCross(T, N), rings = B.n(q.rings, q.palm ? 1 : 2), side = B.n(q.side, q.palm ? 5 : 6), n = 2 * side, b0 = P.pos.length / 3, ph = rnd() * 6, ph2 = rnd() * 6, sick = q.sick * rnd() * rnd(), spot = rnd() * TAU;
    const put = (r, th, j) => {
      const x = r * Math.cos(th), y = r * Math.sin(th), e = r / L, p = add(at, add(add(mul(T, x), mul(S, y)), mul(N, L * (q.dish * e * e + q.wave * e * e * Math.sin(3 * th + ph) - 0.012 * Math.exp(-60 * (y / L) * (y / L)) * (e > 0 ? 1 : 0)))));
      if (low != null) p[1] = Math.max(low, p[1]);
      // Yellow, and brown at the rim, from one side as it ages.
      const old = Math.max(0, Math.min(1, sick * (0.2 + 1.9 * e) * (0.6 + 0.6 * Math.cos(th - spot) + 0.3 * Math.sin(5 * th + ph2)))), vein = q.palm && r > 0 ? (j % 3 === 0 ? 1.1 : 0.97) : 1;
      const c = [tint[0] * vein * (1 + 1.1 * old), tint[1] * vein * (1 + 0.12 * old), tint[2] * vein * (1 - 0.35 * old)];
      _hdVert(P, p, c, q.palm ? 9 : Math.max(-1, Math.min(1, y / (q.b * L))), q.palm ? 0 : Math.max(0, Math.min(1, (x / L + q.a - q.c) / (2 * q.a))));
    };
    put(0, 0, 0);
    for (let i = 1; i <= rings; i++) for (let j = 0; j <= n; j++) {
      const th = q.shut * (j - side) / side, cs = Math.cos(th), sn = Math.sin(th), A = cs * cs / (q.a * q.a) + sn * sn / (q.b * q.b), K = cs * q.c / (q.a * q.a), C = q.c * q.c / (q.a * q.a) - 1;
      const k = Math.max(0, (Math.abs(th) - q.shut * 0.8) / (q.shut * 0.2)), rim = (K + Math.sqrt(K * K - A * C)) / A * (1 - q.round * Math.pow(k, 2.2)) * (q.teeth && B.whole() ? 1 - q.teeth * (j % 2) : 1);
      put(L * rim * Math.pow(i / rings, 0.85), th, j);
    }
    for (let j = 0; j < n; j++) P.idx.push(b0, b0 + 2 + j, b0 + 1 + j);
    for (let i = 0; i < rings - 1; i++) for (let j = 0; j < n; j++) {
      const a = b0 + 1 + i * (n + 1) + j, b = a + n + 1;
      P.idx.push(a, b + 1, b, a, a + 1, b + 1);
    }
  }
  // Laid on the water at height `y`, its tip toward `az`; or lifted off it, leaning back from the way it faces.
  const flat = (az) => [Math.cos(az), 0, Math.sin(az)];
  function lifted(az, tip, roll) { const T = unit(add(flat(az), [0, Math.tan(tip), 0])), s = _hdCross(T, [0, 1, 0]); return [T, unit(add(_hdCross(unit(s), T), mul(unit(s), roll)))]; }

  // ── The pond-lily ────────────────────────────────────────────────────────
  const LILY = { a: 0.5, b: 0.42, c: 0.15, shut: 3.07, round: 0.3, rings: 6, side: 15, teeth: 0, palm: false, dish: 0.03, wave: 0.02, sick: 0.35 };
  // Its flower: a deep cup of thick sepals, three small and green outside, three broad and yellow; red within at the foot; a crowd
  // of yellow straps; and in the middle a flat disc with lines on it like a clock's.
  function cup(B, c, d, r, open, rnd) {
    const turn = rnd() * TAU, Y = handRgb('#fbb604'), Y2 = handRgb('#ffc91c'), G = handRgb('#6d8f2a'), R = handRgb('#6e1712');
    for (let i = 0; i < 6; i++) {
      const outer = i % 2 === 0, q = handRing(d, turn + i / 6 * TAU, 1.5), len = r * (outer ? 1.5 : 1.74), curl = (outer ? 1.62 : 2.0) - open;
      handSheet(B.pig, add(c, add(mul(q.r, r * (outer ? 0.13 : 0.1)), mul(d, outer ? 0 : r * 0.04))), q.t, q.n, { len: len, wid: len * (outer ? 0.8 : 0.94), rows: B.n(12, 3), cols: B.n(8, 2), profile: SPOON, bend: (x) => curl * Math.pow(x, 0.8), cup: 0.95, wave: { amp: 0.02, k: 0.8, ph: rnd() * 6 },
        col: (x, u) => lit(mix(R, mix(Y, Y2, x), Math.min(1, Math.max(0, (x - 0.4 + 0.12 * Math.abs(u)) * 5))), 0.45), back: (x, u) => mix(G, mix(Y, Y2, x), Math.max(0, Math.min(1, (outer ? -0.35 : 0.1) + 1.5 * x * x + 0.35 * Math.abs(u)))) });
    }
    if (!B.whole()) { handLathe(B.pig, c, d, [[r * 0.1, r * 0.55], [r * 0.6, r * 0.5], [r * 0.66, 0.0004]], 6, () => own('#eeb322', 0.3)); return; }
    for (let ring = 0; ring < 3; ring++) for (let i = 0, m = 19 - 2 * ring; i < m; i++) {
      const q = handRing(d, (i + 0.33 * ring) / m * TAU + 0.12 * (rnd() - 0.5), 0.5 - 0.16 * ring), out = (0.75 - 0.25 * ring) * (0.8 + 0.4 * rnd()), t = 0.9 + 0.16 * rnd(), dark = ring === 0 && i % 3 !== 0;
      handSheet(B.pig, add(add(c, mul(q.r, r * (0.37 - 0.02 * ring))), mul(d, r * 0.32)), q.t, q.n, { len: r * (0.46 - 0.03 * ring), wid: r * 0.125, rows: 4, cols: 1, profile: (x) => 0.8 + 0.2 * x, bend: (x) => -out * Math.pow(x, 1.4),
        col: (x) => lit(mul(mix(handRgb('#8c3f1c'), handRgb(dark ? '#5d2c1c' : '#f6b326'), Math.min(1, 0.1 + 1.7 * x)), t), 0.35) });
    }
    const face = handRgb('#fbc820'), ray = handRgb('#cf8a12');
    handLathe(B.pig, c, d, [[0.05, 0.1], [0.3, 0.33], [0.46, 0.43], [0.54, 0.475], [0.585, 0.46], [0.585, 0.36], [0.57, 0.2], [0.55, 0.02]].map((q) => [q[0] * r, q[1] * r]), 30, (k, a) => lit(mix(face, ray, k > 0.6 && Math.round(a / TAU * 30) % 2 ? 0.75 : k < 0.45 ? 0.5 : 0.08), 0.3));
  }
  // Shut: a ball of green and yellow, the outer sepals' edges showing.
  function ball(B, c, d, r, ripe) {
    const G = handRgb('#849a3c'), Y = handRgb('#e9b92a');
    handLathe(B.pig, c, d, handEgg(r * 1.75, r * 0.9, B.n(9, 4), 1.05, 0.52), B.n(18, 6), (k, a) => lit(mix(G, Y, Math.min(1, ripe * (0.15 + 0.7 * k + 0.55 * Math.pow(Math.abs(Math.sin(1.5 * a)), 6)))), 0.2));
  }
  // The fruit: a ribbed green flask with the flower's disc still on it as a lid, and rags of the flower at its foot.
  function flask(B, c, d, r, rnd) {
    const a = handRgb('#5f7a35'), b = handRgb('#8f9f4c'), lid = handRgb('#a08a3e'), n = B.n(26, 6);
    handLathe(B.pig, c, d, [[0, 0.3], [0.16, 0.62], [0.5, 0.84], [0.9, 0.78], [1.25, 0.55], [1.45, 0.47], [1.6, 0.56], [1.68, 0.6], [1.66, 0.42], [1.58, 0.05]].filter((q, i) => B.whole() || i % 2 === 0 || i === 9).map((q) => [q[0] * r, q[1] * r]), n, (k, an) => lit(k > 0.72 ? mul(lid, Math.round(an / TAU * n) % 2 ? 0.75 : 1.1) : mix(a, b, Math.round(an / TAU * n) % 2 ? 0.1 : 0.85), 0.15));
    if (B.whole()) for (let i = 0; i < 5; i++) { const q = handRing(d, i / 5 * TAU + rnd(), 1.3 + 0.5 * rnd()); handSheet(B.pig, c, q.t, q.n, { len: r * (0.6 + 0.4 * rnd()), wid: r * 0.5, rows: 3, cols: 2, bend: [0.3, 1.1], cup: 0.6, profile: SPOON, col: () => own(i % 2 ? '#7a3d26' : '#5e3a22', 0.15) }); }
  }
  // It creeps on the bottom, so its leaves come up anywhere in its patch and lie over one another.
  function lily(B, o) {
    const { rnd, W, H, stage } = o, s = Math.min(1, W / 1.35), rest = stage === 'rest', old = stage === 'seed' || rest, n = rest ? 9 : stage === 'leaf' ? 30 : 42, R = W * 0.43;
    for (let i = 0; i < n; i++) {
      const r = R * Math.pow((i + 0.5) / n, 0.56) * (0.88 + 0.24 * rnd()), a = i * GOLD + 0.5 * rnd(), L = s * (0.13 + 0.115 * Math.pow(rnd(), 0.7)) * (rest ? 0.8 : 1), az = a + 2.6 * (rnd() - 0.5), up = !rest && i % 9 === 2 && r < R * 0.7;
      const t = 0.84 + 0.3 * rnd(), warm = old && rnd() < 0.55 ? 0.9 : rnd() < 0.12 ? 0.6 : 0, tint = rest ? [1.0, 0.62, 0.5] : [t * (0.95 + 0.85 * warm), t * (1 + 0.16 * warm), t * (0.92 - 0.2 * warm)], y = 0.0025 + 0.02 * ((i * 0.618) % 1), q = Object.assign({}, LILY, { sick: old ? 1.1 : 0.45, b: LILY.b + 0.03 * (rnd() - 0.5), wave: up ? 0.06 : 0.018, dish: up ? 0.13 : 0.03 });
      if (!up) { pad(B, [Math.cos(a) * r - Math.cos(az) * L * 0.15, y, Math.sin(a) * r - Math.sin(az) * L * 0.15], ...lifted(az, 0.03 * (rnd() - 0.4), 0.06 * (rnd() - 0.5)), L, q, tint, 0.0018, rnd); continue; }
      // Where they are crowded one stands clear of the water on its stout stalk.
      const tall = Math.min(H * 0.6, s * (0.045 + 0.06 * rnd())), foot = [Math.cos(a) * r, 0, Math.sin(a) * r], top = add(foot, [Math.cos(az) * tall * 0.4, tall, Math.sin(az) * tall * 0.4]);
      line(B.pig, [foot, add(foot, [Math.cos(az) * tall * 0.1, tall * 0.55, Math.sin(az) * tall * 0.1]), top], 0.0042 * s, 0.0034 * s, B.n(8, 3), own('#7f9a45', 0.2));
      pad(B, top, ...lifted(az, -0.12 - 0.3 * rnd(), 0.45 * (rnd() - 0.5)), L * 0.9, q, tint, null, rnd);
    }
    if (rest || stage === 'leaf') return;
    const kinds = { flower: ['cup', 'cup', 'ball', 'cup', 'ball', 'ball'], full: ['cup', 'cup', 'cup', 'ball', 'cup', 'ball', 'cup'], late: ['cup', 'flask', 'cup', 'flask', 'ball', 'flask'], seed: ['flask', 'flask', 'flask', 'flask', 'flask'] }[stage] || ['cup'];
    kinds.forEach((kind, i) => {
      const a = i * 2.399 * 1.7 + 0.9 + 0.4 * rnd(), r = R * (0.24 + 0.56 * ((i * 0.7549 + 0.15) % 1)), lean = kind === 'flask' ? 0.5 + 0.7 * rnd() : 0.12 + 0.3 * rnd(), foot = [Math.cos(a) * r, 0, Math.sin(a) * r], tall = Math.min(H * 0.62, s * (kind === 'flask' ? 0.035 + 0.02 * rnd() : 0.065 + 0.055 * rnd())), az = a + 2 * rnd();
      const pts = handPath(foot, handDir(az, 1.5708 - lean * 0.3), handDir(az, 1.5708 - lean), tall, B.n(6, 2), 1), e = handAlong(pts, 1);
      line(B.pig, pts, 0.0046 * s, 0.0036 * s, B.n(10, 4), own('#87a048', 0.2));
      if (kind === 'cup') cup(B, e.at, e.dir, 0.0235 * s * (0.92 + 0.16 * rnd()), 0.1 + 0.45 * rnd(), rnd); else if (kind === 'ball') ball(B, e.at, e.dir, 0.0145 * s * (0.8 + 0.4 * rnd()), 0.35 + 0.65 * rnd()); else flask(B, e.at, e.dir, 0.0185 * s, rnd);
    });
  }

  // ── The floating marsh-marigold ──────────────────────────────────────────
  const KIDNEY = { a: 0.44, b: 0.5, c: 0.17, shut: 2.98, round: 0.24, rings: 3, side: 13, teeth: 0.055, palm: true, dish: 0.05, wave: 0.03, sick: 0.35 };
  // A flower a centimetre across: five white spoons that do not touch, a green pincushion, a ring of yellow anthers.
  function white(B, c, d, r, rnd) {
    const turn = rnd() * TAU, W = handRgb('#fbfbf5'), G = handRgb('#dfe8bc');
    for (let i = 0; i < 5; i++) {
      const q = handRing(d, turn + i / 5 * TAU, 1.12 + 0.2 * rnd()), len = r * (0.9 + 0.2 * rnd());
      handSheet(B.pig, add(c, mul(q.r, r * 0.1)), q.t, q.n, { len: len, wid: len * 0.62, rows: B.n(5, 2), cols: B.n(3, 1), profile: SPOON, cup: 0.45, bend: [0.2, -0.25], col: (x) => lit(mix(G, W, 0.3 + 3 * x), 0.65), back: (x) => mix(G, W, 0.3 + 0.6 * x) });
    }
    const green = handRgb('#8fb52e');
    if (!B.whole()) { handStar(B.pig, add(c, mul(d, r * 0.05)), d, 0, 5, [r * 0.34, r * 0.16], null, own('#8fb52e', 0.3), own('#a9c23a', 0.3)); return; }
    handLathe(B.pig, c, d, [[0, r * 0.2], [r * 0.16, r * 0.24], [r * 0.34, r * 0.12], [r * 0.38, 0]], 8, () => lit(mul(green, 0.75), 0.25));
    for (let i = 0; i < 24; i++) { const k = (i + 0.5) / 24, q = handRing(d, i * GOLD, 1.35 * Math.sqrt(k)); handPod(B.pig, add(c, add(mul(d, r * 0.12), mul(q.t, r * 0.14))), q.t, r * 0.24, r * 0.045, 0.5, lit(green, 0.3), lit(mul(green, 1.15), 0.3), own('#c6cf52', 0.4)); }
    for (let i = 0; i < 16; i++) { const q = handRing(d, (i + 0.4 * rnd()) / 16 * TAU, 0.95 + 0.25 * rnd()), l = r * (0.4 + 0.08 * rnd()); handSliver(B.pig, add(c, mul(q.r, r * 0.12)), q.t, q.n, l, r * 0.03, 0, own('#e9edcf', 0.5), own('#e9edcf', 0.5)); handKite(B.pig, add(c, add(mul(q.r, r * 0.12), mul(q.t, l * 0.92))), q.t, _hdCross(q.t, q.n), r * 0.12, r * 0.07, 0.5, own('#e6cf4a', 0.4), own('#e6cf4a', 0.4)); }
  }
  // What it leaves: a green bur of some thirty little clubs, each with a beak.
  function bur(B, c, d, r, ripe, rnd) {
    const m = B.n(30, 0), a = handRgb(ripe ? '#8a8a3e' : '#7ea52c'), b = handRgb(ripe ? '#a3904a' : '#a5c544');
    handLathe(B.pig, c, d, handEgg(r * (B.whole() ? 1.0 : 1.5), r * (B.whole() ? 0.5 : 0.8), 4, 1, 0.5), B.n(8, 5), () => lit(mul(a, 0.8), 0.2));
    for (let i = 0; i < m; i++) { const k = (i + 0.5) / m, q = handRing(d, i * GOLD, 0.12 + 1.95 * Math.sqrt(k)), t = 0.88 + 0.24 * rnd(); handPod(B.pig, add(c, add(mul(d, r * 0.5), mul(q.t, r * 0.32))), q.t, r * (0.68 + 0.14 * rnd()), r * 0.135, 0.62, lit(mul(a, t), 0.25), lit(mul(b, t), 0.25), lit(mul(b, 1.15), 0.3)); }
  }
  function marigold(B, o) {
    const { rnd, W, H, stage } = o, s = Math.min(1, W / 0.42), rest = stage === 'rest', R = W * 0.44, n = rest ? 26 : stage === 'leaf' ? 110 : 142, arms = [], old = stage === 'seed' || rest;
    // Stems trail from the middle over the water, and root as they go.
    for (let i = 0; i < 8; i++) {
      const a = i / 8 * TAU + 0.5 * rnd(), pts = handPath([Math.cos(a) * 0.012, 0.0022, Math.sin(a) * 0.012], handDir(a, 0), handDir(a + 1.1 * (rnd() - 0.5), 0), R * (0.8 + 0.25 * rnd()), 8, 1);
      arms.push(pts); line(B.pig, pts, 0.0019 * s, 0.0012 * s, B.n(6, 3), own(rest ? '#5b4a35' : i % 3 ? '#7d7a45' : '#6b5a3a', 0.15));
    }
    const near = (p) => { let best = null, far = 1e9; for (const pts of arms) for (const q of pts) { const l = _hdLen(sub(q, p)); if (l < far) { far = l; best = q; } } return best; };
    for (let i = 0; i < n; i++) {
      const r = R * Math.pow((i + 0.4) / n, 0.54) * (0.9 + 0.2 * rnd()), a = i * GOLD + 0.4 * rnd(), L = s * (0.026 + 0.022 * rnd()) * (rest ? 0.8 : 1), az = a + 2.4 * (rnd() - 0.5), up = !rest && i % 5 === 3 && r < R * 0.85, t = 0.84 + 0.32 * rnd(), warm = old && rnd() < 0.5 ? 0.9 : rnd() < 0.08 ? 0.7 : 0;
      const tint = rest ? [1.0, 0.6, 0.5] : [t * (0.96 + 0.75 * warm), t * (1 + 0.14 * warm), t * (0.9 - 0.2 * warm)], tall = up ? Math.min(H * 0.5, s * (0.008 + 0.018 * rnd())) : 0.002 + 0.008 * ((i * 0.618) % 1), at = [Math.cos(a) * r, tall, Math.sin(a) * r];
      pad(B, at, ...(up ? lifted(az, -0.25 + 0.5 * rnd(), 0.7 * (rnd() - 0.5)) : lifted(az, 0.05 * (rnd() - 0.5), 0.12 * (rnd() - 0.5))), L, Object.assign({}, KIDNEY, up ? { dish: 0.16, wave: 0.06 } : null, old ? { sick: 1 } : null), tint, up ? 0.0015 : 0.0012, rnd);
      const from = near(at), way = sub(at, from);
      if (B.whole() && !rest && _hdLen(way) > 0.004) line(B.pig, [from, add(from, add(mul(way, 0.55), [0, up ? 0.001 : -tall * 0.3, 0])), sub(at, [0, 0.0006, 0])], 0.001 * s, 0.0008 * s, 4, own('#94a552', 0.25));
    }
    if (rest || stage === 'leaf') return;
    // Its flowers stand a few centimetres clear, two or three to a stalk, a small leaf where each parts from it.
    const stalks = stage === 'seed' ? 13 : 16, mostly = { flower: ['white', 'bud', 'white'], full: ['white', 'bur', 'white'], seed: ['bur', 'bur', 'bur'] }[stage] || ['white', 'bur', 'bur'];
    for (let i = 0; i < stalks; i++) {
      const a = i * GOLD + 0.5 + 0.4 * rnd(), r = R * (0.12 + 0.8 * Math.sqrt((i + 0.4) / stalks)), foot = near([Math.cos(a) * r, 0, Math.sin(a) * r]), az = a + 3 * rnd(), tall = Math.min(H * 0.85, s * (0.026 + 0.02 * rnd())), pts = handPath(foot, handDir(az, 1.25), handDir(az + 1, 1.45), tall, B.n(5, 2), 1), brown = own(i % 3 ? '#6f6b3f' : '#5e5138', 0.2), knee = handAlong(pts, 0.6), e = handAlong(pts, 1);
      line(B.pig, pts, 0.0011 * s, 0.0009 * s, B.n(5, 3), brown);
      const tips = [[e.at, unit(add(e.dir, mul(flat(az + 2), 0.35 * rnd()))), mostly[0]]];
      for (let j = 1; j < (i % 3 ? 3 : 2); j++) { const v = handRing(knee.dir, az + j * 2.6 + rnd(), 0.75), l = tall * (0.32 + 0.2 * rnd()), q = handPath(knee.at, v.t, unit(add(v.t, [0, 1.2, 0])), l, B.n(4, 1), 1), w = handAlong(q, 1); line(B.pig, q, 0.0008 * s, 0.0007 * s, B.n(4, 3), brown); tips.push([w.at, unit(add(w.dir, [0, 0.4, 0])), mostly[j]]); }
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
  HAND_MODELS['nuphar variegata'] = { key: 'nuphar variegata', variants: 2, leaf: '#6b8d48', under: ['#8b6a4c', 0.55], skin: 'glossy', afloat: true, stage: stage(6, 8, true), build: lily };
  HAND_MODELS['caltha natans'] = { key: 'caltha natans', variants: 2, leaf: '#5b8c3a', under: ['#93a86a', 0.5], skin: 'glossy', afloat: true, stage: stage(6, 7, false), build: marigold };
})();

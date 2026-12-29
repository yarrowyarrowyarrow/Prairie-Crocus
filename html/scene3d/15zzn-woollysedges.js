// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// Three sedges of wet ground that stand as shoots set apart on creeping roots, each a stem with leaves all the way up it, one to three slim male
// spikes at its tip and two or three upright female ones well below them. Everything that could differ between them is in their rows (KINDS).
//
// Carex atherodes, Awned Sedge: 1.2 m tall, 0.75 m across, bright green, soft and leafy, its sacs long flasks with two long teeth, set upward like
// a braid (V4.91). In brackets, the photograph each part was read from.
//   The body: steep blades 35 to 45 cm long that turn over in their last third (206467018); in a stand, as high as the heads, with several leafy
//     shoots to each flowering stem (513831559); a blade's foot folded in an M, 10 to 13 mm wide, its sheath's mouth red-brown (559700487: the
//     sheath's white hairs are not drawn, being thinner than anything seen from a step away).
//   How a head is set out: four female spikes 45 to 86 mm long down 32 cm of stem, each in the arm of a leaf that ends above the male (206467012);
//     two, close together or 1 to 3 cm apart (206652061, 677658065, 42831601).
//   The female spike: about eight upright rows, 15 or 16 sacs down one edge of 58 mm (530845769, 529038638), each sac 8 to 9 mm to its fork and 3
//     wide, standing out 30 to 45 degrees; its teeth 2 mm, a pale narrow scale beside it, dark dried threads on its tip (206653356).
//   The male: 60 by 5 to 7 mm, tan and shaggy, a shorter one or two against its foot (677658065, 206467012).
//   Through the year: leaves in April; in May white curling threads all over slim green cylinders (677658065); in June thicker, golden, the threads
//     dried tan (516454746); in July full and yellow-green (530845769); in August gold, going over to straw (297110817, 690992514); from September
//     tan-brown, some sacs lost (750053292), and so on straw stems through the winter.
//   Estimates: how many shoots stand in the width and how many of them flower (nine); how far up the stem the leaves go on; how many sacs are lost
//     by winter; the size of a sac where no hand is in the picture; and that August is the month it turns, no photograph being dated.
//
// Carex lacustris, Lakeshore Sedge: the big one of a shore, 1.2 m by 0.9 m, a stand of wide blades with few flowering stems among them (V5.15, F501).
//   Leaves 11 to 16 mm wide, their midrib a deep fold, dark green with a grey bloom beneath (208407808, 295706096); in the cold months a thicket
//     of grey straw, many blades broken over (446395671).
//   Two or three female spikes well apart up the stem, erect, 45 to 75 mm long by 11 to 13, each in the arm of a leaf that curls away over it
//     (11434990, 381516662, 208407808); a sac 7 mm long, plump, its beak short and its two teeth under a millimetre, a brown bristle beside it.
//   Two to four male spikes above them, dark red-brown, the end one the longest (11434990, 381516662).
//   Estimates: seven flowering stems of twenty-eight; everything between July, when it is in seed, and the winter thicket.
(function () {
  const Q = globalThis.handSedge, add = _hdAdd, sub = _hdSub, mul = _hdMul, unit = _hdUnit, lit = handLit, mix = handMix, TAU = 6.2832;
  const soft = (x) => { const t = Math.max(0, Math.min(1, x)); return t * t * (3 - 2 * t); };
  // A number read along a list of [how far, how much].
  const read = (list, x) => {
    let i = 1;
    while (i < list.length - 1 && x > list[i][0]) i++;
    const [a, p] = list[i - 1], [b, q] = list[i];
    return p + (q - p) * Math.max(0, Math.min(1, (x - a) / (b - a)));
  };
  const span = (pair, x) => pair[0] + (pair[1] - pair[0]) * x;
  // A line cut into `n` even steps: where each is (`p`), the way it runs (`t`) and two ways square to that which do not spin along it.
  function rail(pts, n) {
    const at = [], out = [];
    for (let i = 0; i <= n; i++) at.push(handAlong(pts, i / n).at);
    for (let i = 0, u = null; i <= n; i++) {
      const t = unit(sub(at[Math.min(n, i + 1)], at[Math.max(0, i - 1)]));
      u = u ? unit(sub(u, mul(t, _hdDot(u, t)))) : _hdPerp(t);
      out.push({ p: at[i], t: t, u: u, w: _hdCross(t, u) });
    }
    return out;
  }
  // The point `d` metres back along a line from its end, and the way it runs there.
  function backFrom(pts, d) {
    for (let i = pts.length - 1; ; i--) {
      const v = sub(pts[i], pts[i - 1]), l = _hdLen(v);
      if (d <= l || i === 1) return { at: sub(pts[i], mul(v, Math.min(1, d / l))), dir: mul(v, 1 / l) };
      d -= l;
    }
  }

  // One seed sac from `o` along `d`, its back to `n`, open beneath, where the spike hides it. `rings`: [how far along, how wide, how far its back
  // stands out (both of half its width), how far it has gone to the beak's colour (under 0: the foot's), corners across (3 or 4)], each knit to the next from its foot on;
  // the last, of three, forks into its two long teeth, which end `teeth` metres past `len` and part by `gape`. `paint`: [foot, sides, back, beak, teeth].
  // With `lid` it is closed above too, but for its foot, by a face that shares its sides' corners, so that light rolls over its edge as over an egg's.
  function sac(B, o, d, n, len, wid, rings, paint, teeth, gape, lid) {
    const part = B.pig, s = _hdCross(n, d), h = wid / 2;
    let a = part.pos.length / 3, m = 1;
    _hdVert(part, o, lit(paint[0], 0.3), 9, 0);
    for (const [k, w, up, b, across] of rings) {
      const c = add(o, mul(d, len * k)), to = paint[b < 0 ? 0 : 3], side = lit(mix(paint[1], to, Math.abs(b)), 0.65), back = lit(mix(paint[2], to, Math.abs(b)), 0.65), z = a + m;
      for (let j = 0; j < across; j++) {
        const u = 1 - 2 * j / (across - 1), mid = j && j < across - 1;
        _hdVert(part, add(c, add(mul(s, h * w * (mid ? u * 1.6 : u)), mul(n, mid ? h * up : 0))), mid ? back : side, 9, 0);
      }
      for (let i = 0, j = 0; i < m - 1 || j < across - 1;) {
        if (i < m - 1 && (i + 1) * (across - 1) <= (j + 1) * (m - 1)) part.idx.push(a + i, a + ++i, z + j); else part.idx.push(a + i, z + j + 1, z + j++);
      }
      if (z - a > 1 && lid && across + m > lid) part.idx.push(a, z, a + m - 1, a + m - 1, z, z + across - 1);
      a = z; m = across;
    }
    const end = add(o, mul(d, len + teeth * Math.cos(gape))), g = mul(s, teeth * Math.sin(gape) + h * 0.1), t = lit(paint[4], 0.5);
    _hdVert(part, add(end, g), t, 9, 0); _hdVert(part, sub(end, g), t, 9, 0);
    part.idx.push(a, a + 1, a + 3, a + 1, a + 2, a + 4);
  }

  // A thread from `p` along `d`, `n` pieces long, hooked: each piece turned `bend` further about `ax`, along which its width lies.
  function thread(B, p, d, ax, len, wid, n, bend, c) {
    const part = B.pig, at = part.pos.length / 3;
    for (let i = 0; i <= n; i++) {
      const w = mul(ax, wid * (i < n ? 0.5 : 0.3));
      _hdVert(part, add(p, w), c, 9, 0); _hdVert(part, sub(p, w), c, 9, 0);
      if (i < n) { const a = at + 2 * i; part.idx.push(a, a + 1, a + 2, a + 2, a + 1, a + 3); p = add(p, mul(d, len / n)); d = _hdTurn(d, ax, bend); }
    }
  }

  // A female spike along `line`, `long` metres of it: its sacs in `q.ranks` upright rows, each row `q.turn` of a step above its neighbour, so that
  // they overlap upward like a braid, standing out most at its foot and drawn together at its tip.
  function braid(B, line, long, q, S, C, r) {
    const M = 36, rl = rail(line, M), n = Math.max(4, Math.round(long / q.step)), L = q.len * S.size, W = q.wid * S.wide, rings = S.plain ? q.plain : q.rings;
    const [t0, t1, turn] = S.tone, thin = S.gaps > 0.05, core = mix(mix(C[t0][0], C[t0][1], thin ? 0.1 : q.core === undefined ? 0.7 : q.core), C[t1][0], turn);
    handTube(B.pig, [0, 0.06, 0.5, 0.92, 1].map((k) => handAlong(line, k).at), (k) => q.axis * (k > 0.8 ? 0.8 : thin ? 1 : 1.3), 6, lit(core, 0.2), 1);
    for (let c = 0; c < q.ranks; c++) for (let i = 0; i < n; i++) {
      const v = Math.pow(Math.max(0.004, Math.min(1, (i + (c * q.turn) % 1 + 0.24 * (r() - 0.5)) / n)), q.loose), f = rl[Math.round(v * M)];
      const az = c / q.ranks * TAU + q.wind * v + 0.36 * (r() - 0.5), x = r(), g = 0.86 + 0.28 * r();
      if (x < S.gaps) continue;
      const a = read(q.stand, v) * S.stand + 0.2 * (r() - 0.5), ca = Math.cos(a), sa = Math.sin(a), out = add(mul(f.u, Math.cos(az)), mul(f.w, Math.sin(az)));
      const end = v > 0.86 ? 1 - 1.7 * (v - 0.86) : v < 0.1 ? 0.86 + 1.4 * v : 1, l = L * end * (0.93 + 0.14 * r());
      // The way it points, its outer face (rolled a little to either side), and its side.
      const d = add(mul(f.t, ca), mul(out, sa)), nn = _hdTurn(sub(mul(out, ca), mul(f.t, sa)), d, 0.9 * (r() - 0.5)), s = _hdCross(nn, d);
      const at = add(handAlong(line, v).at, mul(out, q.axis * 0.7)), tip = add(at, mul(d, l)), old = Math.max(0, Math.min(1, turn + S.mixed * (r() - 0.5)));
      const paint = C[t0].map((p, j) => mul(mix(p, C[t1][j], old), g));
      sac(B, at, d, nn, l, W * (0.75 + 0.25 * end), rings, paint, S.teeth * q.teeth * (0.75 + 0.5 * r()), q.gape * (0.5 + r()), q.lid);
      // Beside some of them, the awned scale it sits on.
      if (r() < S.husk) {
        const o = add(at, add(mul(s, (r() < 0.5 ? 0.42 : -0.42) * W), mul(nn, 0.15 * W))), long = q.husk[0] * (0.5 + 0.5 * S.size) * (0.8 + 0.4 * r()), c = C.scale ? mul(C.scale, g) : paint[4];
        handSliver(B.pig, o, unit(add(d, mul(nn, 0.12))), unit(add(s, mul(nn, 0.5))), long, q.husk[1], 0, lit(mul(c, 0.8), 0.45), lit(c, 0.5));
      }
      // Its stigmas: white and curling in flower, tan threads the month after, then a dark shred on its beak.
      const [many, share, bends, size, what] = S.threads;
      for (let e = 0; e < many; e++) if (r() < share) {
        const ax = unit(add(mul(s, r() - 0.5), add(mul(nn, r() - 0.5), mul(f.t, 0.5 * (r() - 0.5))))), go = add(mul(d, 0.7), add(mul(s, (e ? -1 : 1) * r()), mul(nn, 0.8 * r())));
        const bend = (r() < 0.5 ? 1 : -1) * (0.5 + 0.9 * r());
        thread(B, tip, unit(sub(go, mul(ax, _hdDot(go, ax)))), ax, q.curl[0] * size * (0.7 + 0.6 * r()), q.curl[1], bends, bend, lit(mul(C[what], g), 0.55));
      }
    }
  }

  // A male spike along `line`, `long` metres of it: a slim spindle shingled with narrow papery scales, tangled over with what its anthers hung on;
  // and in flower the anthers.
  function mace(B, line, long, q, S, C, r) {
    const M = 18, rl = rail(line, M), n = Math.round(long * q.dense), rad = (v) => q.rad * Math.min(1, 0.45 + 4 * v, 0.25 + 2.2 * (1 - v));
    const [low, mid, tip] = S.dry ? C.maleDry : [0, 1, 2].map((j) => mix(C.maleNew[j], C.male[j], S.old));
    handTube(B.pig, rl.filter((f, i) => i % 3 === 0).map((f) => f.p), (k) => rad(k) * 0.6, 5, lit(mul(low, 0.6), 0.2), 1);
    for (let i = 0; i < n; i++) {
      const v = Math.min(0.97, (i + r()) / n), f = rl[Math.floor(v * M)], az = i * 2.39996 + 0.9 * (r() - 0.5), shag = r() < q.shag * S.old, a = shag ? 0.3 + 0.5 * r() : 0.12 + 0.24 * r();
      const out = add(mul(f.u, Math.cos(az)), mul(f.w, Math.sin(az))), d = add(mul(f.t, Math.cos(a)), mul(out, Math.sin(a))), s = _hdCross(d, out);
      const at = add(handAlong(line, v).at, mul(out, rad(v) * 0.62)), g = 0.76 + 0.48 * r();
      const body = mul(mix(low, mid, Math.min(1, 0.25 + 1.2 * r())), g), side = unit(add(s, mul(out, 0.8 * (r() - 0.5))));
      handKite(B.pig, at, d, side, q.scale[0] * (0.65 + 0.6 * r()), q.scale[1] * (shag ? 0.7 : 1), 0.35, lit(mul(body, 0.74), 0.45), lit(mix(body, tip, 0.35 + 0.5 * r()), 0.6));
      if (S.old > 0.5 && r() < q.tangle) {
        const go = unit(add(d, add(mul(out, 0.4 + r()), mul(s, 1.4 * (r() - 0.5)))));
        thread(B, add(at, mul(d, 0.003)), go, s, 0.0026 + 0.002 * r(), 0.0004, 2, 2.4 * (r() - 0.5), lit(mul(mix(mid, tip, r()), g), 0.5));
      }
    }
    if (S.anth) for (let i = 0; i < long * q.anthers; i++) {
      const v = 0.08 + 0.9 * r(), f = rl[Math.floor(v * M)], az = i * 2.39996, out = add(mul(f.u, Math.cos(az)), mul(f.w, Math.sin(az))), c = lit(C.anther, 0.6);
      const d = unit(add(mul(out, 0.8), [0.5 * (r() - 0.5), -(q.hang || 0.5) * r(), 0.5 * (r() - 0.5)]));
      handSliver(B.pig, add(handAlong(line, v).at, mul(out, rad(v) * 0.7)), d, f.t, 0.0025 + 0.002 * r(), 0.0006, 1, c, c);
    }
  }

  // ── the kinds, and their year ──────────────────────────────────────────────
  // `up`: how much of their height the stems have; `long` the spikes; `size` and `wide` the sacs, and `plain` where a simpler one will do; `stand`: how far
  // out they stand (a share of the row's); `tone`: these colours, going to those, how far; `mixed`: how unlike one another they are; `husk`: the share
  // with a scale beside them; `threads`: how many to a sac, the share of them there, their pieces, length and colour; `gaps`: the share of sacs lost.
  const YEAR = {
    leaf:   { up: 0 },
    bud:    { up: 0.72, long: 0.6, size: 0.45, wide: 0.5, plain: true, stand: 0.45, teeth: 0, tone: ['young', 'late', 0.1], mixed: 0.2, husk: 0,
              threads: [0, 0, 0, 0, 'stigma'], anth: 0, old: 0, gaps: 0 },
    flower: { up: 1, long: 0.82, size: 0.66, wide: 0.86, plain: true, stand: 0.85, teeth: 0, tone: ['young', 'late', 0.2], mixed: 0.3, husk: 0.3,
              threads: [3, 0.9, 2, 0.8, 'stigma'], anth: 1, old: 0.35, gaps: 0 },
    late:   { up: 1, long: 1, size: 0.84, wide: 0.6, plain: true, stand: 0.74, teeth: 0.6, tone: ['late', 'green', 0.15], mixed: 0.4, husk: 0.7,
              threads: [2, 0.8, 2, 0.66, 'withered'], anth: 0, old: 1, gaps: 0 },
    seed:   { up: 1, long: 1, size: 1, wide: 1, stand: 1.08, teeth: 1, tone: ['green', 'gold', 0.1], mixed: 0.4, husk: 0.25,
              threads: [1, 0.5, 1, 0.36, 'shrunk'], anth: 0, old: 1, gaps: 0 },
    ripe:   { up: 1, long: 1, size: 1, wide: 1.06, stand: 1.26, teeth: 1, tone: ['gold', 'tan', 0.2], mixed: 0.8, husk: 0.3,
              threads: [1, 0.4, 1, 0.36, 'shrunk'], anth: 0, old: 1, gaps: 0.02 },
    rest:   { up: 1, long: 1, size: 1, wide: 1.06, stand: 1.34, teeth: 1.1, tone: ['tan', 'gold', 0.03], mixed: 0.2, husk: 0.3,
              threads: [1, 0.4, 1, 0.34, 'shrunk'], anth: 0, old: 1, gaps: 0.06 },
    dry:    { up: 0.97, long: 1, size: 0.98, wide: 1, stand: 1.4, teeth: 1.1, tone: ['old', 'tan', 0.12], mixed: 0.3, husk: 0.3,
              threads: [1, 0.3, 1, 0.34, 'shrunk'], anth: 0, old: 1, gaps: 0.14, tan: true, dry: true },
  };
  // The woolly one's: its sacs are full grown in the month its stigmas dry, and brown a month sooner. `burnt`: the share of the upper bracts gone tan.
  const FELT = {
    bud:    { tone: ['young', 'green', 0.1], husk: 0.6 },
    flower: { size: 0.9, wide: 1, long: 0.86, stand: 0.8, tone: ['young', 'green', 0.15], husk: 0.3, threads: [3, 0.95, 3, 1, 'stigma'] },
    late:   { size: 0.92, wide: 0.95, plain: false, stand: 0.95, teeth: 1, tone: ['green', 'gold', 0.12], husk: 0.55, threads: [1, 0.8, 2, 0.7, 'withered'], burnt: 0.2 },
    seed:   { tone: ['tan', 'gold', 0.24], mixed: 0.6, husk: 0.5, teeth: 1.6, stand: 1.16, burnt: 0.5 },
    ripe:   { tone: ['tan', 'gold', 0.05], mixed: 0.3, husk: 0.5, teeth: 2, burnt: 0.8 },
    rest:   { tone: ['tan', 'old', 0.5], mixed: 0.6, husk: 0.45, teeth: 2 },
    dry:    { tone: ['old', 'tan', 0.15], husk: 0.4, teeth: 2 },
  };
  for (const k in YEAR) FELT[k] = Object.assign({}, YEAR[k], FELT[k]);
  // The lakeshore one's: a brown scale's bristle beside every sac, longer than it, and its males dark from the day they dry.
  const LAKE = {};
  for (const k in YEAR) LAKE[k] = Object.assign({}, YEAR[k], { bud: {}, flower: { husk: 0.7 }, late: { husk: 0.9 }, seed: { husk: 0.8 }, ripe: { husk: 0.7 }, rest: { husk: 0.6 }, dry: { husk: 0.5, gaps: 0.3 } }[k] || {});
  // The shared year, its months of fruit cut in two: green at first, then ripe.
  function stage(p, month) {
    const s = Q.stage(p, month);
    return s === 'seed' && p.fruit_start && handPhase(month, p.fruit_start, p.fruit_end || p.fruit_start) > 0.6 ? 'ripe' : s;
  }

  // A row, where a name does not say it. [whole, light] or [one variant, the other]: `shoots`, `stems` (how many of them flower), and in `leaf.n` [on a
  // flowering stem, on a leafy one, light]. Shares of the height: `top` and `low` (how tall flowering and leafy shoots are), `leaf.len`, `bract.len`; of
  // the width: `foot`. `hop`: the shoots take their places by so many at a time (no factor in common with their number). `rad`: a stem's, at the ground
  // and at its end. In `fem` and `bract`, one entry a spike from the top down: `len` (m), `gap` (m, bare stem above it). `sac.step`: from one sac to the
  // next in its row; `loose` under 1 sets them wider at the foot; `wind`: how far round a row goes over the spike; `stand`: [how far up, radians off it].
  const KINDS = {
    'carex atherodes': {
      green: '#587a3b', stages: YEAR, stage: stage, tall: 1.1,
      shoots: [31, 12], hop: 12, foot: 0.36, stems: [9, 8], top: [0.76, 0.9], low: [0.36, 0.68], lean: 0.1, rad: [0.0036, 0.0012], thatch: 14,
      leaf: { n: [6, 7, 3], from: 0.07, to: [0.7, 0.98], len: [[0, 0.22], [0.5, 0.42], [1, 0.4]], wid: [0.0092, 0.0124],
              out: [0.08, 0.3], arch: [0.8, 2.5], knee: [0.64, 0.84], tight: 0.3, fold: [0.3, 0.1], steps: 9, sheath: 0.09 },
      fem: { n: [3, 2, 3, 2, 2, 3, 2, 2, 2], len: [[0.03, 0.046], [0.044, 0.068], [0.055, 0.085]], gap: [0.012, 0.012, 0.028], lean: [0.08, 0.16], off: 0.0035 },
      bract: { len: [0.17, 0.26, 0.4], wid: [0.0054, 0.0068, 0.009], out: [0.12, 0.35], arch: [0.7, 2.2] },
      sac: { len: 0.0099, wid: 0.0035, ranks: 8, turn: 3 / 8, step: 0.0044, axis: 0.0012, loose: 0.95, wind: 1.1, teeth: 0.002, gape: 0.5,
             rings: [[0.28, 1, 0.8, 0, 4], [0.55, 0.84, 0.74, 0.12, 3], [0.75, 0.22, 0.28, 0.85, 3]], plain: [[0.34, 1, 1, 0, 3], [0.74, 0.34, 0.42, 0.5, 3]],
             stand: [[0, 0.95], [0.14, 0.78], [0.5, 0.62], [0.85, 0.46], [1, 0.1]], husk: [0.0085, 0.0009], curl: [0.0042, 0.00026] },
      male: { n: [2, 1, 2, 3, 2, 1, 2, 2, 3], len: [0.044, 0.062], less: [0.4, 0.75], rad: 0.0025, dense: 3200, scale: [0.006, 0.0023], shag: 0.6, tangle: 0.5,
              stalk: [0.006, 0.02], anthers: 1100 },
      col: { young: ['#6d8a2c', '#8bab3c', '#a9c64a', '#c0d468', '#d5dd98'],
             late: ['#8f8a1e', '#b8ae2c', '#ddcf42', '#e6d75c', '#d9c27c'], green: ['#60791b', '#759623', '#a1bf35', '#b2c74a', '#bfb478'],
             gold: ['#7a6f18', '#ada426', '#d3c83c', '#dccf5e', '#d0b984'], tan: ['#5a4430', '#ac8a66', '#d2b088', '#dcc29e', '#e4d2b6'], old: ['#6e5743', '#a78d6e', '#c8b18e', '#d6c4a5', '#e0d4be'],
             stigma: '#dfe0ba', withered: '#bfa06a', shrunk: '#94754f', anther: '#efe2a0', straw: '#c2ad84', husk: '#94785a',
             maleNew: ['#94783e', '#c2a262', '#dfca92'], male: ['#8f6a3e', '#c89a62', '#ecd6aa'], maleDry: ['#7a6048', '#b89a78', '#dfccb4'] } },
    'carex lacustris': {
      green: '#5d8450', stages: LAKE, stage: stage, tall: 1.1,
      shoots: [32, 13], hop: 13, foot: 0.36, stems: [7, 6], top: [0.72, 0.9], low: [0.3, 0.7], lean: 0.1, rad: [0.0036, 0.0014], thatch: 20,
      leaf: { n: [5, 6, 3], from: 0.05, to: [0.62, 0.9], len: [[0, 0.34], [0.4, 0.56], [1, 0.5]], wid: [0.0105, 0.0155],
              out: [0.08, 0.36], arch: [0.9, 2.5], knee: [0.56, 0.8], tight: 0.3, fold: [0.34, 0.1], steps: 9, sheath: 0.1 },
      fem: { n: [3, 2, 3, 2, 3, 2, 2], len: [[0.03, 0.045], [0.045, 0.066], [0.05, 0.078]], gap: [0.014, 0.034, 0.055], lean: [0.05, 0.14], off: 0.004 },
      bract: { len: [0.14, 0.32, 0.48], wid: [0.005, 0.009, 0.0125], out: [0.15, 0.4], arch: [0.8, 2.3] },
      sac: { len: 0.0068, wid: 0.0029, ranks: 9, turn: 4 / 9, step: 0.0042, axis: 0.0014, loose: 0.95, wind: 0.8, teeth: 0.0007, gape: 0.35,
             rings: [[0.3, 1, 0.86, 0, 4], [0.62, 0.84, 0.74, 0.15, 3], [0.84, 0.28, 0.32, 0.8, 3]], plain: [[0.34, 1, 1, 0, 3], [0.74, 0.34, 0.42, 0.5, 3]],
             stand: [[0, 1.1], [0.14, 0.95], [0.5, 0.8], [0.85, 0.6], [1, 0.12]], husk: [0.0074, 0.0011], curl: [0.0034, 0.00028] },
      male: { n: [3, 2, 3, 4, 2, 3, 3], len: [0.046, 0.07], less: [0.35, 0.8], rad: 0.0023, dense: 3000, scale: [0.0056, 0.0016], shag: 0.25, tangle: 0.25,
              stalk: [0.008, 0.034], anthers: 1000 },
      col: { young: ['#6f7f34', '#94a648', '#b2bf5e', '#c6cf7e', '#dadda4'],
             late: ['#7d7d28', '#a5a63c', '#c3c352', '#d3d072', '#cdb97e'], green: ['#59681f', '#7f9236', '#a3b14c', '#b8c264', '#b6a274'],
             gold: ['#625424', '#968740', '#b9aa5c', '#c8ba76', '#b0966a'], tan: ['#46331f', '#84694a', '#a88b66', '#ba9e7a', '#c9b190'], old: ['#5a4836', '#8d7759', '#ae9878', '#bfab8d', '#cdbda2'],
             scale: '#6a4436', stigma: '#e4e0c4', withered: '#8a6a50', shrunk: '#6c5140', anther: '#e6d68e', straw: '#c5b48a', husk: '#937a58',
             maleNew: ['#4e3226', '#7c5440', '#b58f62'], male: ['#3c241d', '#694335', '#a47c5c'], maleDry: ['#4a3528', '#7a5f48', '#a98d6e'] } },
    'carex pellita': {
      green: '#5f7043', stages: FELT, stage: stage, tall: 0.7, drift: 0.5,
      shoots: [53, 20], hop: 20, foot: 0.36, stems: [13, 11], top: [0.7, 0.94], low: [0.14, 0.36], lean: 0.16, rad: [0.0015, 0.0007], thatch: 18,
      leaf: { n: [4, 6, 3], from: 0.04, to: [0.5, 0.97], len: [[0, 0.3], [0.4, 0.58], [1, 0.62]], wid: [0.0036, 0.0056], out: [0.05, 0.42], arch: [0.5, 2.5],
              knee: [0.54, 0.8], tight: 0.36, fold: [0, 0.24], cols: 2, steps: 10, sheath: 0.05, sides: 3, uneven: 0.7, gone: 0.07, wilt: 0.6, cap: 0.92 },
      fem: { n: [2, 2, 3, 2, 1, 2, 2, 3, 2, 2, 1, 2, 2], len: [[0.014, 0.021], [0.017, 0.026], [0.02, 0.03]], gap: [0.024, 0.034, 0.04], lean: [0.08, 0.2], off: 0.0026 },
      bract: { len: [0.08, 0.13, 0.28], wid: [0.0016, 0.0026, 0.0036], out: [0.25, 0.7], arch: [0.3, 1.8], low: true },
      sac: { len: 0.0046, wid: 0.0029, ranks: 8, turn: 3 / 8, step: 0.003, axis: 0.0012, loose: 0.95, wind: 0.9, teeth: 0.0005, gape: 0.5, core: 0.1,
             lid: 7, rings: [[0.13, 0.62, 0.7, -0.85, 3], [0.38, 1, 1.05, -0.15, 4], [0.62, 0.86, 0.94, 0, 4], [0.81, 0.28, 0.36, 0.7, 3]], plain: [[0.34, 1, 1, 0, 3], [0.74, 0.34, 0.42, 0.5, 3]],
             stand: [[0, 0.95], [0.14, 0.8], [0.5, 0.7], [0.85, 0.56], [1, 0.15]], husk: [0.0046, 0.0009], curl: [0.0025, 0.0003] },
      male: { n: [2, 1, 2, 1, 3, 2, 1, 2, 1, 2], len: [0.026, 0.042], less: [0.35, 0.65], rad: 0.0012, dense: 2500, scale: [0.0038, 0.0011], shag: 0.12, tangle: 0.15,
              stalk: [0.004, 0.012], anthers: 900, hang: 1.6 },
      col: { young: ['#767d40', '#a9b068', '#99a356', '#b3bb74', '#c9cc98'], green: ['#3f4a17', '#a9b45c', '#8d9b3b', '#a8a45c', '#b09763'],
             gold: ['#4f3a18', '#c9ae60', '#b0913c', '#c8ac66', '#bd9a62'], tan: ['#39281a', '#ab9074', '#8a6c4e', '#a08262', '#b89a76'],
             old: ['#372a20', '#9b8774', '#7d6855', '#927c66', '#ab9377'], scale: '#5e4434',
             stigma: '#b7b680', withered: '#a98a5e', shrunk: '#8d7152', anther: '#c9a874', straw: '#c0a970', husk: '#927a5c',
             maleNew: ['#41352a', '#75603f', '#b39c70'], male: ['#3a2f22', '#69553a', '#a8906a'], maleDry: ['#453527', '#74604a', '#a8927a'] } },
  };
  function colours(T) {
    if (!T.C) { T.C = {}; for (const k in T.col) T.C[k] = Array.isArray(T.col[k]) ? T.col[k].map(handRgb) : handRgb(T.col[k]); }
    return T.C;
  }

  // ── the body: shoots set apart on a creeping root, each a stem in its leaves' sheaths with blades in three ranks all the way up it ──
  function build(B, o) {
    const T = Q.T, S = T.stages[o.stage] || T.stages.leaf, C = colours(T), H = o.H, W = o.W, whole = B.whole(), rnd = o.rnd;
    const F = T.leaf, N = T.shoots[0], few = Math.min(1, 0.4 + 0.6 * H / T.tall);
    // Each shoot's numbers are its own, whichever of the two builds asks: the light plant's heads stand where the whole one's do.
    const seeds = []; for (let i = 0; i < 64; i++) seeds.push(Math.floor(rnd() * 1e9));
    const own = (i, k) => mulberry32(seeds[i % 64] + 7919 * k);
    // The way the whole stand leans, and a direction drawn round toward it (`drift`, how far).
    const way = T.drift ? TAU * own(63, 9)() : 0, swing = (az) => az - (T.drift || 0) * Math.sin(az - way);

    // A blade from `at`, rising at `el` toward `az` and turned over by `arch` radians about `knee` of its length. In section an M: a groove along its
    // middle, a ridge half way out on each side (`F.fold`, how high each stands). Stood up and shortened until it keeps within the plant's width and
    // off the ground. `skin`: its tint by how far along; `part` where it is not a leaf's green.
    const blade = (at, az, el, len, wid, arch, knee, r, skin, part, steps) => {
      const tight = F.tight * (0.85 + 0.35 * r()), turn = (x) => soft((x - knee + tight) / (2 * tight));
      for (let k = 0; k < 12; k++) {
        let run = 0, out = 0, y = at[1], low = 1, top = y;
        for (let i = 0; i < 12; i++) {
          const a = el - arch * turn((i + 0.5) / 12);
          run += Math.cos(a) * len / 12; y += Math.sin(a) * len / 12; out = Math.max(out, run); if (i > 3) low = Math.min(low, y); top = Math.max(top, y);
        }
        if (low > 0.006 && top < (F.cap || 9) * H && Math.hypot(at[0] + Math.cos(az) * out, at[2] + Math.sin(az) * out) < Q.LIM * W) break;
        if (low <= 0.006) arch *= 0.9; else { len *= 0.94; if (top < (F.cap || 9) * H) el += (1.5 - el) * 0.16; }
      }
      const rows = B.n(steps || F.steps, 3), cols = B.n(F.cols || 4, 1), P = part || B.leaf, base = P.pos.length / 3, sway = (r() - 0.5) * 0.7, roll = (r() - 0.5) * 0.9, tw = (r() - 0.5) * 1.4;
      let c = at;
      for (let i = 0; i <= rows; i++) {
        // The steps are closer together where it turns over.
        const g = (t) => t - 0.09 * (Math.sin(TAU * (t - knee)) + Math.sin(TAU * knee)), x = g(i / rows), dirAt = (z) => handDir(az + sway * z * z, el - arch * turn(z));
        if (i) c = add(c, mul(dirAt((x + g((i - 1) / rows)) / 2), len * (x - g((i - 1) / rows))));
        const t = dirAt(x), s0 = [Math.sin(az + sway * x * x), 0, -Math.cos(az + sway * x * x)], s = _hdTurn(s0, t, roll * soft(x * 4) + tw * x), up = _hdCross(t, s);
        const w = wid * 0.5 * B.n(1, 1.6) * (x < 0.14 ? 0.32 + 4.86 * x : x < 0.55 ? 1 : Math.pow(Math.max(0, (1 - x) / 0.45), 0.64)), col = skin(x);
        for (let j = 0; j <= cols; j++) {
          const u = -1 + 2 * j / cols, rise = cols > 1 && 2 * j !== cols ? F.fold[j % cols ? 0 : 1] : 0;
          _hdVert(P, add(c, add(mul(s, u * w), mul(up, rise * w))), col, u, 2 + x);
        }
      }
      for (let i = 0; i < rows; i++) for (let j = 0; j < cols; j++) { const a = base + i * (cols + 1) + j, e = a + cols + 1; P.idx.push(a, e, a + 1, a + 1, e, e + 1); }
    };
    const green = (r, shade) => {
      const v = (shade || 1) * (0.84 + 0.28 * r()), burnt = r() < 0.25 ? 0.88 : 1.2;
      return (x) => { const g = v * (0.84 + 0.22 * x), q = Math.max(0, Math.min(1, (x - burnt) * 12)); return [g * (0.97 + 0.5 * q), g * (1 - 0.08 * q), g * (0.9 + 0.1 * q)]; };
    };
    const dead = (r) => { const c = lit(mul(mix(C.straw, C.husk, r()), 0.8 + 0.25 * r()), 0.35); return () => c; };

    const many = S.up ? T.stems[o.v ? 1 : 0] : 0, wire = lit(C.straw, 0.2);
    for (let i = 0; i < B.n(N, T.shoots[1]); i++) {
      const r = own(i, 1), p = (i * T.hop + (o.v ? 5 : 0)) % N, t = Math.sqrt((p + 0.5) / N), az = p * 2.39996 + 0.6 * r(), flowers = i < many, kind = flowers ? 0 : 1;
      const foot = [Math.cos(az) * T.foot * W * t, 0, Math.sin(az) * T.foot * W * t], high = H * (flowers ? S.up * span(T.top, r()) : span(T.low, r()));
      const to = swing(az + 2.4 * (r() - 0.5)), lean = high * T.lean * (0.3 + r()) * (0.4 + t), rad = (k) => span(T.rad, Math.pow(k, 0.8));
      const stem = Q.arc(foot, [foot[0] + Math.cos(to) * lean, high, foot[2] + Math.sin(to) * lean], 0.55, B.n(flowers ? 9 : 5, 2));
      handTube(S.tan ? B.pig : B.leaf, stem, rad, B.n(5, 3), S.tan ? wire : (k) => [1.02, 0.94 + 0.04 * k, 0.8 + 0.1 * k]);
      // Its blades, a third of the way round from one to the next, the middle ones longest; below each, its sheath, a little wider than the stem and browned at its mouth.
      const nl = B.n(F.n[kind], F.n[2]), spin = TAU * r(), l = own(i, 2);
      for (let j = 0; j < nl; j++) {
        const k = (j + 0.3 + 0.4 * l()) / nl, up = F.from + (F.to[kind] - F.from) * k, q = handAlong(stem, up), low = 1 - k, gone = l() < (j ? F.gone || 0.03 : 0.4);
        const el = Math.asin(Math.min(1, q.dir[1])) - span(F.out, l()) * (0.6 + 0.6 * low), long = H * read(F.len, k) * (1 + (F.uneven || 0.36) * (l() - 0.5)) * (S.dry ? 0.9 : 1) * (gone && F.wilt || 1);
        const wid = span(F.wid, l()) * (j ? 1 : 0.8), arch = span(F.arch, Math.min(1, 0.35 * low + 0.75 * l())) * (S.dry || gone ? 1.35 : 1), knee = span(F.knee, l()) - (gone ? 0.15 : 0);
        blade(q.at, swing(spin + j * 2.0944 + 0.6 * (l() - 0.5)), el, long, wid, arch, knee, l, gone ? dead(l) : green(l), gone ? B.pig : null);
        if (!whole) continue;
        const straw = S.tan || gone, mouth = (x) => (x ? [1.18, 0.92, 0.78] : [0.95, 0.98, 0.82]);
        handTube(straw ? B.pig : B.leaf, [handAlong(stem, Math.max(0.01, up - F.sheath)).at, q.at], (x) => rad(up) * (1.12 + 0.3 * x), F.sides || 5, straw ? wire : mouth);
      }
      if (!flowers) continue;
      // The head, from the stem's end down: the males carry it on; the females below, each on its own stretch of the stem, in the arm of a bract.
      const h = own(i, 3), end = backFrom(stem, 0), A = T.fem, Z = T.male, side = TAU * h(), nf = A.n[i % A.n.length], nm = Z.n[i % Z.n.length], fem = [], male = [];
      const out = (z) => { const v = handDir(z, 0); return unit(sub(v, mul(end.dir, _hdDot(v, end.dir)))); };
      for (let j = 0, d = span(Z.stalk, h()) * few; j < nf; j++) {
        const long = span(A.len[Math.min(2, j + 3 - A.len.length)], h()) * few * S.long, z = side + j * 2.3 + 0.5 * h(), ln = span(A.lean, h());
        d += A.gap[j] * few * (0.4 + 1.2 * h()) + long;
        const q = backFrom(stem, d), o0 = add(q.at, add(mul(out(z), A.off), mul(q.dir, 0.006 * few))), b = T.bract, e = b.low ? j + 3 - nf : j, blen = b.len[e] * H * (0.85 + 0.35 * h());
        if (whole) handTube(S.tan ? B.pig : B.leaf, [q.at, o0], T.rad[1] * 0.75, 3, S.tan ? wire : [0.9, 0.94, 0.8]);
        fem.push([handPath(o0, unit(add(q.dir, mul(out(z), ln * 1.8))), unit(add(q.dir, mul(out(z), ln * 0.3))), long, 6, 1), long]);
        const tan = S.burnt && e < 2 && h() < S.burnt;
        blade(q.at, z + 0.3 * (h() - 0.5), Math.asin(Math.min(1, q.dir[1])) - span(b.out, h()), blen, b.wid[e] * (0.85 + 0.3 * h()), span(b.arch, h()), 0.6 + 0.15 * h(), h,
          tan ? dead(h) : green(h), tan ? B.pig : null);
      }
      for (let j = 0; j < nm; j++) {
        const long = span(Z.len, h()) * few * (0.5 + 0.5 * S.long) * (j ? span(Z.less, h()) : 1), q = backFrom(stem, j ? j * (0.002 + 0.007 * h()) : 0), v = out(side + 1 + j * 2.6);
        male.push([handPath(q.at, unit(add(q.dir, mul(v, j ? 0.3 : 0))), unit(add(q.dir, mul(v, j ? 0.1 : 0.06))), long, 6, 1), long]);
      }
      const c = own(i, 4);
      for (const [line, long] of fem) if (whole) braid(B, line, long, T.sac, S, C, c);
      else handTube(B.pig, [line[0], line[3], line[6]], T.sac.len * S.size * 0.52, 3, lit(C[S.tone[0]][1], 0.3));
      for (const [line, long] of male) if (whole) mace(B, line, long, Z, S, C, c); else handTube(B.pig, [line[0], line[6]], Z.rad, 3, lit(C.male[1], 0.3));
    }
    // Last year's leaves, bleached and fallen over one another round the feet.
    if (whole) for (let i = 0; i < T.thatch; i++) {
      const az = i * 2.39996 + 0.9 * rnd(), q = T.foot * W * Math.sqrt(rnd()), at = [Math.cos(az) * q, 0.02 + 0.04 * rnd(), Math.sin(az) * q], long = H * (0.12 + 0.16 * rnd());
      blade(at, az + 3 * (rnd() - 0.5), 0.5 + 0.6 * rnd(), long, F.wid[0] * (0.6 + 0.4 * rnd()), 1.2 + 1.2 * rnd(), 0.3 + 0.35 * rnd(), rnd, dead(rnd), B.pig, 7);
    }
  }
  for (const key in KINDS) KINDS[key].build = build;

  HAND_MODELS['carex atherodes'] = Q.model('carex atherodes', KINDS['carex atherodes']);
  HAND_MODELS['carex lacustris'] = Q.model('carex lacustris', KINDS['carex lacustris']);
  HAND_MODELS['carex pellita'] = Q.model('carex pellita', KINDS['carex pellita']);
})();

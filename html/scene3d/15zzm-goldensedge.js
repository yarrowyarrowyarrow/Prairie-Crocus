// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// Carex sartwellii, Sartwell's Sedge (0.7 m tall, 0.6 m across), from sixteen photographs; the numbers in brackets are theirs.
// - A loose stand: shoots 2 to 7 cm apart on creeping roots, the soil showing between them (94134231, 94134220, 94134207, 205740040). Leaves upright, folded,
//   2.9 to 4.3 mm wide, parting from a short stem of their own one above another, their tips a little under the heads or among them. Stems thin and straight, 28 with a
//   head (94134231: some 55 in a frame about 0.8 m wide), 1.2 mm thick just under it (563978096: 1.2 to 1.5).
// - The head: ONE dense upright cylinder, lobed, 33 to 50 mm long by 8 to 12 (393030810: 38 by 11 to 14; 408766536: 45 by 9; 167683801: 33 to 40 by 11 to 15),
//   narrower and paler at its end; in six of ten the lowest one or two spikes a little apart (404357908, 408766536, 44285102, 44284993); under some a leaf no wider
//   than a thread, out to one side (563978096).
// - Its small spikes: stars 6 to 7 mm across, 20 sacs in three whorls, each a swollen egg with low dark edges and a dark sharp point (393030781, 393030810). On one side
//   of a head 10 to 16 spikes are seen (393030781, 408766536, 393030810); one here has 23 to 33 in all, the most that allows, so that nothing shows between them.
// - Through the year: in May slender, its spikes shut, olive with pale edges, two white threads out of each flower all over it and a few cream anthers (7765644);
//   in June fuller and olive brown, the threads withered to straw curls (395604534); in July and August wide open and ripe, golden to pink-tan (167683801, 94134231);
//   from September dark brown (44284993, 44285102), and so it stands over the straw into the winter. In April only short new leaves.
// - Estimates, no photograph showing them: how many leaves a shoot has (six) and how high its bare stem goes, the winter plant and the spring one, and how many sacs
//   have dropped by then.

(function () {
  const Q = globalThis.handSedge, add = _hdAdd, sub = _hdSub, mul = _hdMul, unit = _hdUnit, lit = handLit, mix = handMix, TAU = 6.2832, GOLD = 2.39996;
  const soft = (x) => { const t = Math.max(0, Math.min(1, x)); return t * t * (3 - 2 * t); };
  // `d` leaning `a` radians off its own way toward `r` (square to it).
  const lean = (d, r, a) => unit(add(mul(d, Math.cos(a)), mul(r, Math.sin(a))));
  // The way out from an axis `d` at `az` radians round it.
  const ring = (d, az) => { const u = _hdPerp(d), v = _hdCross(d, u); return add(mul(u, Math.cos(az)), mul(v, Math.sin(az))); };
  // A colour along a list of them, `k` (0 to 1) of the way.
  const ramp = (list, k) => { const f = Math.max(0, Math.min(1, k)) * (list.length - 1), i = Math.min(list.length - 2, Math.floor(f)); return mix(list[i], list[i + 1], f - i); };

  // A thread: a ribbon along `pts`, `w0` wide at its foot and `w1` at its end, turning `turn` radians a step so that some of it faces every side.
  function thread(B, pts, w0, w1, c0, c1, turn) {
    const part = B.pig, at = part.pos.length / 3, n = pts.length;
    let s = null;
    for (let i = 0; i < n; i++) {
      const tg = unit(sub(pts[Math.min(n - 1, i + 1)], pts[Math.max(0, i - 1)])), k = i / (n - 1);
      s = s ? unit(sub(s, mul(tg, _hdDot(s, tg)))) : _hdPerp(tg);
      const e = mul(_hdTurn(s, tg, turn * i), (w0 + (w1 - w0) * k) * 0.5), c = mix(c0, c1, k);
      _hdVert(part, add(pts[i], e), lit(c, 0.35), 9, 0); _hdVert(part, sub(pts[i], e), lit(c, 0.35), 9, 0);
    }
    for (let i = 0; i < n - 1; i++) { const a = at + i * 2; part.idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); }
  }

  // A scale: a boat with a point at both ends, from `o` along `d`, its keel out toward `n`: widest `belly` of the way along, its edges `wid`
  // apart and its keel `deep` outside them. `c`: [foot, edges, keel, point].
  function boat(B, o, d, n, len, wid, deep, belly, c) {
    const part = B.pig, at = part.pos.length / 3, s = mul(_hdCross(n, d), wid / 2), m = add(o, mul(d, len * belly));
    _hdVert(part, o, c[0], 9, 0); _hdVert(part, add(m, s), c[1], 9, 0); _hdVert(part, add(m, mul(n, deep)), c[2], 9, 0); _hdVert(part, sub(m, s), c[1], 9, 0);
    _hdVert(part, add(o, mul(d, len)), c[3], 9, 0);
    part.idx.push(at, at + 1, at + 2, at, at + 2, at + 3, at + 1, at + 4, at + 2, at + 2, at + 4, at + 3);
  }

  // ── Golden Sedge ───────────────────────────────────────────────────────────
  // One fruit, from `o` along `d`: a plump egg with a small drawn point at its free end, open at its foot, where it sits on its stalk.
  // `c`: its colour at each ring and at the point; `sky`: how much of the pale bloom lies on what faces up. The face that looks most toward `sun` has a gleam in its middle.
  const EGG = [[0.02, 0.4, -1.2], [0.24, 0.89, -0.5], [0.56, 1, 0.15], [0.86, 0.64, 0.9]];
  function bead(B, o, d, len, wid, sides, c, bloom, sky, sun) {
    const part = B.pig, at = part.pos.length / 3, u = _hdPerp(d), v = _hdCross(d, u), way = (a, i) => unit(add(add(mul(u, Math.cos(a)), mul(v, Math.sin(a))), mul(d, EGG[i][2])));
    const spot = (a, k, w) => add(o, add(mul(d, len * k), mul(add(mul(u, Math.cos(a)), mul(v, Math.sin(a))), wid * 0.5 * w)));
    EGG.forEach(([k, w], i) => {
      for (let j = 0; j < sides; j++) { const a = (j + 0.5 * (i % 2)) / sides * TAU; _hdVert(part, spot(a, k, w), lit(mix(c[i], bloom, sky * Math.max(0, way(a, i)[1])), 0.55), 9, 0); }
    });
    _hdVert(part, add(o, mul(d, len * 1.03)), lit(c[4], 0.3), 9, 0);
    let best = -2, gi = 0, gj = 0;
    for (let i = 1; i < 3; i++) for (let j = 0; j < sides; j++) { const q = _hdDot(way((j + 0.75) / sides * TAU, i), sun) + _hdDot(way((j + 0.75) / sides * TAU, i + 1), sun); if (q > best) { best = q; gi = i; gj = j; } }
    for (let i = 0; i < 3; i++) for (let j = 0; j < sides; j++) {
      const a = at + i * sides + j, b = at + i * sides + (j + 1) % sides, e = a + sides, f = b + sides;
      if (i === gi && j === gj) {
        const m = at + 4 * sides + 1;
        _hdVert(part, spot((j + 0.75) / sides * TAU, (EGG[i][0] + EGG[i + 1][0]) / 2, (EGG[i][1] + EGG[i + 1][1]) / 2 * 1.05), lit(mix(c[i], bloom, 0.9), 0.5), 9, 0);
        part.idx.push(a, b, m, b, f, m, f, e, m, e, a, m);
      } else if (i % 2) part.idx.push(a, b, f, a, f, e); else part.idx.push(a, b, e, b, f, e);
    }
    for (let j = 0; j < sides; j++) part.idx.push(at + 3 * sides + j, at + 3 * sides + (j + 1) % sides, at + 4 * sides);
  }

  // The scale under a bead: a boat about its outer side, from its foot, `n` the way from the bead's middle to the boat's keel; it lies close against the bead, and
  // only its drawn-out point stands off it, by `off`. `c`: [foot, edges, keel, point].
  function cup(B, o, d, n, len, wid, rad, off, c) {
    const part = B.pig, at = part.pos.length / 3, s = _hdCross(n, d), m = add(o, mul(d, len * 0.52)), e = Math.sqrt(Math.max(0, rad * rad - wid * wid / 4)) * 1.03;
    _hdVert(part, add(o, mul(n, rad * 0.2)), c[0], 9, 0);
    _hdVert(part, add(m, add(mul(n, e), mul(s, wid / 2))), c[1], 9, 0); _hdVert(part, add(m, mul(n, rad * 1.07)), c[2], 9, 0); _hdVert(part, add(m, sub(mul(n, e), mul(s, wid / 2))), c[1], 9, 0);
    _hdVert(part, add(o, add(mul(d, len), mul(n, rad * 0.9 + off))), c[3], 9, 0);
    part.idx.push(at, at + 1, at + 2, at, at + 2, at + 3, at + 1, at + 4, at + 2, at + 2, at + 4, at + 3);
  }

  // A string of them up the axis `ax`: in three loose ranks, each standing out from it with its point up and out, and under each a dark
  // pointed scale with a straw keel, which holds it from below.
  function string(B, ax, n, S, C, r) {
    const h = Q.T.h, L = h.bead[0] * S.size, W = h.bead[1] * S.size, spin = r() * TAU, own = r(), sun = unit([r() - 0.5, 1.1, r() - 0.5]);
    for (let i = 0; i < n; i++) {
      const v = (i + 0.35 + 0.3 * r()) / n, q = handAlong(ax, 0.04 + 0.94 * v), out = ring(q.dir, spin + i * 2.18 + 0.5 * (r() - 0.5));
      const a = (1.05 - 0.55 * v * v) * S.open + 0.3 * (r() - 0.5), d = lean(q.dir, out, a), k = 0.86 + 0.26 * r(), o = add(q.at, mul(d, h.stipe * S.size));
      const under = unit(sub(mul(out, Math.cos(a)), mul(q.dir, Math.sin(a)))), held = r() < S.held, g = 0.92 + 0.14 * r();
      const dark = mul(mix(C.scale, C.husk, S.fade * (0.4 + 0.9 * r())), 0.75 + 0.5 * r()), keel = mix(C.keel, C.straw, S.fade), far = r();
      cup(B, o, d, under, h.scale[0] * (0.8 + 0.3 * r() + 0.4 * far ** 6) * S.scale, h.scale[1] * S.scale, W * 0.5, W * 0.3 * far * far, [lit(dark, 0.1), lit(dark, 0.12), lit(mix(dark, keel, 0.3), 0.12), lit(dark, 0.12)]);
      if (S.stig) {
        // Two white threads out of each while it is in flower.
        for (let e = -1; e <= 1; e += 2) if (r() < 0.7) handSliver(B.pig, add(o, mul(d, L * 0.95)), lean(d, _hdTurn(out, d, e), 0.7), _hdCross(d, out), 0.0012 * S.stig * (0.6 + 0.8 * r()), 0.00026, 0, lit(C.stigma, 0.5), lit(C.stigma, 0.5));
      }
      if (!held) continue;
      const t = S.tone - S.mixed * Math.pow(r(), 4) + 0.3 * (own - 0.5) * S.mixed, body = mul(mix(ramp([C.green, C.lime, C.gold, C.orange, C.apricot], t), C.white, S.pale * r()), g), deep = mix(body, C.deep, S.tone > 0.5 ? 0.5 : 0.1);
      bead(B, o, d, L * k, W * (0.93 + 0.14 * r()), h.sides, [mul(deep, 0.8), deep, body, body, mix(body, C.scale, 0.5)], S.tone > 0.5 ? C.bloom : mix(body, C.bloom, 0.5), h.sky, sun);
      if (r() < h.style) handSliver(B.pig, add(o, mul(d, L * k)), lean(d, out, 0.9 * (r() - 0.5)), under, 0.0011, 0.0003, 0, lit(C.husk, 0.3), lit(C.husk, 0.3));
    }
  }

  // The male spike at `o` along `d`: a slender club shingled with close-pressed blunt scales, dark with pale papery edges, and in flower a knob of cream anthers at its end.
  function mace(B, o, d, len, S, C, r) {
    const h = Q.T.h, rad = h.male[1], old = S.gone, body = mix(C.scale, C.faded, old), edge = mix(C.edge, C.straw, old), n = 26, wide = (v) => rad * (0.5 + 0.62 * soft(v * 1.5) - 0.5 * soft((v - 0.72) * 3.4));
    handLathe(B.pig, o, d, [0, 0.35, 0.8, 1].map((v) => [len * v, wide(v) * 0.8]), 5, () => lit(mul(body, 0.8), 0.2));
    for (let i = 0; i < n; i++) {
      const v = 0.8 * (i + 0.3) / n, out = ring(d, i * GOLD), g = 0.8 + 0.4 * r(), long = len * (0.24 + 0.08 * r()), c = lit(mul(mix(body, edge, 0.8), g), 0.45);
      boat(B, add(o, add(mul(d, len * v), mul(out, wide(v) * 0.72))), lean(d, out, (wide(v + 0.12) - wide(v)) / (0.12 * len) + 0.07), out, long, rad * 1.7, rad * 0.24, 0.6, [lit(mul(body, g), 0.3), c, lit(mul(body, g), 0.3), c]);
    }
    if (S.anth) {
      handLathe(B.pig, add(o, mul(d, len * 0.82)), d, [[0, rad * 1.1], [len * 0.12, rad * 1.7], [len * 0.23, rad * 1.5], [len * 0.29, rad * 0.4]], 6, (k, a) => lit(mul(C.anther, 0.86 + 0.14 * Math.cos(a * 3 + k * 9)), 0.5));
      for (let i = 0; i < 9; i++) {
        const out = ring(d, i * GOLD + r()), v = 0.35 + 0.62 * Math.sqrt((i + 0.5) / 9);
        handKite(B.pig, add(o, add(mul(d, len * v), mul(out, rad * 1.2))), lean(d, out, 0.5 + 0.9 * r()), ring(d, i * GOLD + 1.5708), 0.0014 + 0.0008 * r(), 0.0004, 0.5, lit(C.anther, 0.5), lit(C.anther, 0.5));
      }
    }
  }

  // The Golden Sedge's stem: one or two strings close under the male spike, and one or two from lower down on stalks of their own; a leaf from
  // under the topmost goes on past them all.
  function strung(B, T, S, stem, high, r, leaf) {
    const C = Q.colours();
    if (!B.whole()) { for (const k of [1, 0.55]) { const q = handAlong(stem, k); handTube(B.pig, [q.at, add(q.at, mul(q.dir, 0.014))], 0.0022, 3, lit(C.straw, 0.3)); } return; }
    const h = T.h, tip = handAlong(stem, 1), n = h.n[Math.floor(r() * h.n.length)], az = r() * TAU, wire = mix(C.wire, C.straw, S.tan ? 1 : 0.35 * S.fade), len = high / Math.max(0.3, handAlong(stem, 0.5).dir[1]);
    const back = (m) => handAlong(stem, 1 - m / len);
    for (let j = 0; j < n; j++) {
      const low = j > 1 || (j === 1 && n === 2 && r() < 0.6), q = j ? back(low ? len * (0.2 + 0.28 * r() + 0.12 * (j - 1)) : 0.006 + 0.005 * r()) : back(0.001), out = ring(q.dir, az + j * 2.3);
      const stalk = (low ? h.stalk[0] + (h.stalk[1] - h.stalk[0]) * r() : 0.003 + 0.005 * r() + 0.003 * j) * S.long, d0 = lean(q.dir, out, low ? 0.25 : 0.3), m = Math.round((h.fruit[0] + (h.fruit[1] - h.fruit[0]) * r()) * (low ? 0.9 : 1));
      const flat = unit([d0[0] + out[0], 0, d0[2] + out[2]]), d1 = unit(add(mul(d0, 1 - S.nod * (low ? 1 : 0.5)), add(mul(flat, 0.7 * S.nod), [0, -0.35 * S.nod * (low ? 1 : 0), 0])));
      const sp = handPath(q.at, d0, d1, stalk + (m * h.pitch + 0.001) * S.size, low ? 7 : 4, 1.2), cut = stalk / (stalk + (m * h.pitch + 0.001) * S.size);
      thread(B, sp, 0.0006, 0.0004, wire, wire, 0.9);
      const ax = [0, 0.33, 0.67, 1].map((k) => handAlong(sp, cut + (1 - cut) * k).at);
      string(B, ax, m, S, C, r);
      if (j === 0 || low) {
        const b = Math.atan2(q.dir[2], q.dir[0]) + (r() - 0.5) * 1.4;
        leaf(q.at, b, Math.asin(q.dir[1]) - 0.12 - 0.25 * r(), (low ? 0.24 : 0.3) * (0.75 + 0.6 * r()), 0.72, 0.7 + 0.7 * r());
      }
    }
    const up = handPath(tip.at, tip.dir, lean(tip.dir, ring(tip.dir, az + 4), 0.2), (0.007 + 0.007 * r()) * S.long, 2, 1), e = handAlong(up, 1);
    thread(B, up, 0.0005, 0.0005, wire, wire, 0.9);
    mace(B, e.at, e.dir, h.male[0] * (0.8 + 0.4 * r()) * S.long, S, C, r);
  }

  // What a stage does to it: how high the stems stand (`up`), how long its stalks are (`long`) and how large its fruits (`size`) of full size, how far
  // they stand out (`open`) and nod (`nod`); how ripe (`tone`: 0 green, 1 apricot; `mixed`, some behind the rest), how many are left (`held`) and how whitened
  // (`pale`); its scales' size (`scale`) and how faded (`fade`), and the male spike (`gone`); the threads and anthers of its flowers (`stig`, `anth`); dead stems (`tan`), and leaves (`dry`).
  const FRUIT = {
    leaf:   { up: 0 },
    bud:    { up: 0.66, long: 0.6, size: 0.42, open: 0.6, nod: 0, tone: 0.1, mixed: 0.1, held: 1, pale: 0, scale: 0.7, fade: 0, gone: 0, stig: 0.4, anth: 0 },
    flower: { up: 0.95, long: 1, size: 0.6, open: 0.85, nod: 0.1, tone: 0.24, mixed: 0.15, held: 1, pale: 0.16, scale: 0.75, fade: 0, gone: 0, stig: 1, anth: 1 },
    late:   { up: 1, long: 1, size: 0.86, open: 1, nod: 0.25, tone: 0.02, mixed: 0.1, held: 1, pale: 0.08, scale: 1, fade: 0, gone: 0.45, stig: 0, anth: 0 },
    seed:   { up: 1, long: 1, size: 1, open: 1.05, nod: 0.6, tone: 0.84, mixed: 0.42, held: 1, pale: 0.08, scale: 1, fade: 0.12, gone: 0.75, stig: 0, anth: 0 },
    rest:   { up: 1, long: 1, size: 0.94, open: 1.05, nod: 0.8, tone: 0.95, mixed: 0.3, held: 0.3, pale: 0.6, scale: 1, fade: 0.6, gone: 0.9, stig: 0, anth: 0 },
    dry:    { up: 0.92, long: 1, size: 0.8, open: 1.1, nod: 1, tone: 1, mixed: 0, held: 0.05, pale: 0.9, scale: 0.95, fade: 1, gone: 1, stig: 0, anth: 0, tan: true, dry: true },
  };

  // ── Meadow Sedge ───────────────────────────────────────────────────────────
  // How wide a spike is `u` of the way along it: a wedge for its foot, where its male flowers are, and an egg above that.
  const FAT = [[0, 0.16], [0.2, 0.36], [0.42, 0.84], [0.6, 1], [0.82, 0.78], [1, 0.26], [1.3, 0.1]];
  const fat = (u) => { let i = 1; while (i < FAT.length - 1 && u > FAT[i][0]) i++; const [a, p] = FAT[i - 1], [b, q] = FAT[i]; return p + (q - p) * Math.max(0, Math.min(1, (u - a) / (b - a))); };

  // One spike from `o` along `d`, `L` long and `W` wide: flat lance-shaped sacs, each behind a papery scale and drawn here as one with it, green or brown down its
  // middle and pale at its edges; they lie over one another in five rows, round-backed, only their points free.
  function spike(B, o, d, L, W, S, C, r) {
    const part = B.pig, h = Q.T.h, n = h.scales, spin = r() * TAU, u0 = _hdPerp(d), v0 = _hdCross(d, u0), tint = 0.9 + 0.2 * r(), late = Math.max(0, Math.min(1, S.tone + S.mixed * (r() - 0.5)));
    const out = (a) => add(mul(u0, Math.cos(a)), mul(v0, Math.sin(a))), mid = mul(mix(C.mid0, C.mid1, late), tint), edge = mix(C.edge0, C.edge1, late), foot = mix(C.foot0, C.foot1, late);
    const body = S.spent ? mix(mid, C.spent, S.spent) : mid, rim = S.spent ? mix(edge, C.pale, S.spent) : edge;
    handLathe(part, o, d, [[0, W * 0.09], [L * 0.25, W * 0.15], [L * 0.5, W * 0.13], [L * 0.75, W * 0.03]], 5, () => lit(mul(body, 0.6), 0.2));
    for (let i = 0; i < n; i++) {
      const v = ((i + 0.4 * r()) / n) ** 0.84, a = spin + i * GOLD, e = out(a), s = _hdCross(e, d), len = h.scale[0] * (0.88 + 0.24 * r()) * (0.86 + 0.14 * S.size) / L, from = 0.01 + (1.01 - len) * v, male = soft((0.3 - v) * 6);
      const w = h.scale[1] * (0.85 + 0.3 * r()) * (1 - 0.35 * male) * 0.5, g = 0.84 + 0.3 * r(), at = part.pos.length / 3;
      // The later ones stand within the earlier and shut its end.
      const c = mul(mix(r() < 0.35 ? mix(body, C.moss, 0.5 * (1 - (S.spent || 0))) : body, foot, male), g), p = mul(mix(mix(c, rim, 0.55), foot, 0.5 * male), 0.92 + 0.14 * r()), inner = 1 - 0.9 * v ** 3, free = S.free * W * (0.3 + 1.2 * r() * r());
      const put = (k, side, rad, col, th) => { const u = from + len * k; _hdVert(part, add(o, add(mul(d, u * L), add(mul(e, fat(u) * W * 0.5 * rad * inner + (k === 1 ? free : 0)), mul(s, side * w)))), lit(col, th), 9, 0); };
      put(0, 0, 0.5, mul(c, 0.45), 0.2);
      put(0.3, 1, 0.8, p, 0.45); put(0.3, 0, 0.98, c, 0.35); put(0.3, -1, 0.8, p, 0.45);
      put(0.62, 0.72, 0.92, p, 0.45); put(0.62, 0, 1.06, mix(c, p, 0.1), 0.35); put(0.62, -0.72, 0.92, p, 0.45);
      put(1, 0, 1.02, mix(c, p, 0.5), 0.4);
      part.idx.push(at, at + 1, at + 2, at, at + 2, at + 3, at + 1, at + 4, at + 5, at + 1, at + 5, at + 2, at + 2, at + 5, at + 6, at + 2, at + 6, at + 3, at + 4, at + 7, at + 5, at + 5, at + 7, at + 6);
    }
    // The threads its flowers held out: white and fresh, then withered to a brown curl about its end.
    for (let i = 0, m = Math.round(h.curls * S.stig); i < m; i++) {
      const u = 0.84 + 0.16 * r(), e = out(r() * TAU), p = add(o, add(mul(d, L * u), mul(e, fat(u) * W * 0.4))), long = 0.0016 + 0.0022 * r(), c = mix(C.stigma, C.curl, late);
      thread(B, handPath(p, lean(d, e, 0.2 + 0.4 * r()), lean(d, out(r() * TAU), 1 + 0.9 * r()), long, 3, 1), 0.00017, 0.0001, c, c, 0.3);
    }
  }

  // The Meadow Sedge's head: from three to seven spikes, one above another on a thread that turns a little at each of them and bends over with them, the lowest well apart and often upright yet.
  function drooping(B, T, S, stem, high, r, leaf) {
    const C = Q.colours(), h = T.h, tip = handAlong(stem, 1), n = h.n[Math.floor(r() * h.n.length)], own = r(), wire = mix(C.wire, C.straw, S.tan ? 1 : 0.5 * S.tone);
    const flat = unit([tip.dir[0] + 0.5 * (r() - 0.5), 0, tip.dir[2] + 0.5 * (r() - 0.5)]), pivot = unit(_hdCross(tip.dir, flat)), over = S.nod * (0.35 + 1.1 * own), ranks = _hdTurn(flat, tip.dir, r() * TAU);
    const line = [tip.at], stand = [];
    let p = tip.at, d = tip.dir;
    for (let i = 0; i < n; i++) {
      const s = mul(unit(sub(ranks, mul(d, _hdDot(ranks, d)))), i % 2 ? -1 : 1), last = i === n - 1;
      stand.push({ at: p, dir: last ? d : lean(d, i ? s : unit(sub([0, 1, 0], mul(d, d[1] - 0.01))), i ? 0.3 + 0.16 * r() : 0.12 + 0.2 * r()) });
      if (last) break;
      // The gaps close toward the end; each piece of the thread leans away from the spike at its foot.
      const gap = (h.gap[0] + (h.gap[1] - h.gap[0]) * i / Math.max(1, n - 2)) * (0.8 + 0.4 * r()) * S.long, bend = over / (n - 1) * (0.7 + 0.6 * r());
      for (let k = 0; k < 2; k++) { d = _hdTurn(d, pivot, bend / 2); p = add(p, mul(lean(d, s, k ? -0.06 : -0.16), gap / 2)); line.push(p); }
    }
    if (!B.whole()) { handTube(B.pig, line.filter((q, i) => i % 2 === 0), 0.0017, 3, lit(mix(C.mid0, C.mid1, S.tone), 0.3)); return; }
    handTube(B.pig, line, (k) => 0.00034 - 0.00012 * k, 3, lit(wire, 0.3));
    stand.forEach((q, i) => spike(B, q.at, q.dir, h.long * (0.88 + 0.24 * r()) * (i === n - 1 ? 1.08 : 1) * S.size, h.wide * (0.9 + 0.2 * r()) * S.size, S, C, r));
    if (r() < 0.25) leaf(tip.at, Math.atan2(flat[2], flat[0]) + 2 * (r() - 0.5), 1.2 - 0.5 * r(), 0.05 + 0.05 * r(), 0.35, 0.4 + 0.6 * r());
  }

  // Its stages: how high the stems stand (`up`), its spikes' size (`size`) and spacing (`long`) of full growth, how far the head bends over (`nod`, radians), how ripe (`tone`: 0 silver green, 1 brown; `mixed`,
  // some behind the rest), how far the scales' points stand free (`free`), the threads (`stig`), and how bleached when the seed is gone (`spent`).
  const MEADOW = {
    leaf:   { up: 0 },
    flower: { up: 0.92, size: 0.84, long: 0.85, nod: 0.6, tone: 0.04, mixed: 0.1, free: 0.03, stig: 1 },
    late:   { up: 1, size: 0.96, long: 1, nod: 1, tone: 0.3, mixed: 0.3, free: 0.04, stig: 0.8 },
    seed:   { up: 1, size: 1, long: 1, nod: 1.4, tone: 0.92, mixed: 0.3, free: 0.06, stig: 0.8 },
    rest:   { up: 1, size: 0.98, long: 1, nod: 1.6, tone: 1, mixed: 0, free: 0.12, stig: 0.5, spent: 0.6 },
    dry:    { up: 0.97, size: 0.94, long: 1, nod: 1.8, tone: 1, mixed: 0, free: 0.2, stig: 0.5, spent: 0.85, tan: true, dry: true },
  };

  // ── Sartwell's Sedge ───────────────────────────────────────────────────────
  // A papery scale that stands free of its spike: from `p`, `len` long along `d`, its back toward `n` and `deep` high; `c`: its colour, `end`: its point's.
  function flake(B, p, d, n, len, wid, deep, c, end) {
    const part = B.pig, at = part.pos.length / 3, s = mul(_hdCross(n, d), wid / 2), m = add(p, add(mul(d, len * 0.5), mul(n, deep * 0.4))), e = mul(s, 0.66);
    for (const q of [add(p, s), add(p, add(mul(d, len * 0.12), mul(n, deep))), sub(p, s), add(m, e), sub(m, e)]) _hdVert(part, q, lit(c, 0.4), 9, 0);
    _hdVert(part, add(p, mul(d, len)), lit(end, 0.35), 9, 0);
    part.idx.push(at, at + 3, at + 1, at + 1, at + 3, at + 4, at + 1, at + 4, at + 2, at + 3, at + 5, at + 4);
  }

  // A thread as fine as a hair, from `p` along `d0` and round toward `d1`; its face is set slantwise to its own curl, so that it is never quite edge-on.
  function wisp(B, p, d0, d1, len, wid, c) {
    const part = B.pig, at = part.pos.length / 3, w = _hdCross(d0, d1), m = add(p, mul(d0, len * 0.5)), s = mul(unit(add(unit(w), unit(_hdCross(w, d0)))), wid / 2);
    for (const q of [add(p, s), sub(p, s), add(m, s), sub(m, s), add(m, mul(d1, len * 0.5))]) _hdVert(part, q, c, 9, 0);
    part.idx.push(at, at + 2, at + 1, at + 1, at + 2, at + 3, at + 2, at + 4, at + 3);
  }

  // One whorl of a small spike: `n` sacs side by side round the way `d`, in one closed piece, so that nothing shows between them: each has a swollen middle, low edges
  // it shares with its neighbours, and a point that stands free. They start `R` out from `c` and lean `out` from `d`; those that would stand against the head's own middle
  // (`back`: the way to it) are left out. `each()` gives a sac's own [length, shift, tilt, edge, middle, point].
  function whorl(B, c, d, ways, n, R, out, len, deep, back, each) {
    const part = B.pig, spin = ways.spin + n, way = (a) => add(mul(ways.u, Math.cos(a)), mul(ways.v, Math.sin(a)));
    const put = (p, col) => { _hdVert(part, p, lit(col, 0.35), 9, 0); return part.pos.length / 3 - 1; };
    const low = (j, col) => { const f = way(spin + j / n * TAU); return put(add(c, add(mul(f, R), mul(lean(d, f, out), len * 0.25))), col); };
    for (let j = 0, last = -1; j < n; j++) {
      const [long, shift, tilt, edge, middle, point] = each(), e = way(spin + (j + shift) / n * TAU);
      if (_hdDot(e, back) > 0.42) { last = -1; continue; }
      if (last < 0) last = low(j - 0.5, edge);
      // The side that shows is swollen: the inner one of a sac that stands wide, the back of one that stands up.
      const t = lean(d, e, out + tilt), foot = add(c, mul(e, R)), face = mul(sub(mul(e, Math.cos(out)), mul(d, Math.sin(out))), out > 0.72 ? -deep : deep);
      const k = put(add(foot, add(mul(t, len * 0.47), face)), middle), p = put(add(foot, mul(t, len * long)), point), next = low(j + 0.5, edge);
      part.idx.push(last, p, k, p, next, k, next, last, k); last = next;
    }
  }

  // One small spike from `o` along `d`, `k` its size: three such whorls, the outermost wide open as a star and the inmost all but shut, and a pale scale standing free.
  // `male` (0 to 1): how far it is of the upper sort, slender, papery and close.
  function star(B, o, d, back, k, male, tone, S, C, r) {
    const h = Q.T.h, u = _hdPerp(d), v = _hdCross(d, u), spin = r() * TAU, ways = { u: u, v: v, spin: spin }, L = h.egg[0] * k * S.long, R = h.egg[1] * k * (1 - 0.34 * male) * S.fat;
    const len = h.sac[0] * (0.55 + 0.45 * k) * S.len, wide = S.flare * (1 - 0.45 * male), g = 0.88 + 0.24 * r(), col = (q) => ramp([C[q + '0'], C[q + '1'], C[q + '2'], C[q + '3']], tone);
    const paper = mul(col('husk'), g), body = mul(mix(col('body'), col('husk'), 0.4 * male), g), edge = mul(col('edge'), g), point = col('point');
    const base = (q) => add(o, mul(d, L * q)), way = (a) => add(mul(u, Math.cos(a)), mul(v, Math.sin(a)));
    // Light at the heart of the star and darker toward its outer sacs: what sets one spike off from the next.
    const each = (i) => {
      const dry = r() < S.paper + 0.55 * male, w = (0.86 + 0.26 * r()) * (0.8 + 0.17 * i), c = mul(dry ? mix(body, paper, 0.7) : body, w), lost = r() < S.shed;
      const long = lost ? 0.3 : (0.84 + 0.32 * r()) * (dry ? 1.08 : 1), shift = 0.3 * (r() - 0.5), tilt = 0.24 * (r() - 0.5);
      return [long, shift, tilt, mul(mix(edge, c, dry ? 0.5 : 0.2), 0.8 + 0.17 * i), mul(c, lost ? 0.6 : 1.06), mix(c, point, dry ? 0.3 : 0.85)];
    };
    // What is seen between the whorls: the spike's own body.
    handLathe(B.pig, base(0.34), d, [[0, R * 1.5], [L * 0.62, R * 0.7]], 4, () => lit(mul(body, 0.72), 0.25));
    h.ring.forEach(([n, less, q, far, out], i) => {
      whorl(B, base(q), d, ways, Math.max(3, Math.round((n - less * male) * S.many)), R * far, out * wide + 0.08 * i * (1 - S.flare), len, h.sac[2] * k, back, () => each(i));
    });
    for (let i = 0; i < h.free; i++) {
      const f = (i + r()) / h.free, e = way(spin + i * GOLD + r()), out = (1.15 - 0.8 * f) * wide + 0.12, c = mul(paper, 0.86 + 0.28 * r());
      const at = add(base(0.45 + 0.4 * f), mul(e, R * (1.1 - 0.6 * f)));
      flake(B, at, lean(d, e, out), sub(mul(e, Math.cos(out)), mul(d, Math.sin(out))), len * (1.06 + 0.24 * r()), h.sac[1] * 0.8 * (0.6 + 0.4 * k), h.sac[2] * 0.6, c, mix(c, point, 0.25));
    }
    // The threads of its flowers, two out of each: white, then withered to a straw curl.
    for (let i = 0, m = Math.round(h.pairs * S.stig * (1 - 0.6 * male)); i < m; i++) {
      const f = (i + r()) / m, e = way(spin + i * GOLD), out = (1.2 - 0.95 * f) * wide + 0.1, t = lean(d, e, out), outer = sub(mul(e, Math.cos(out)), mul(d, Math.sin(out)));
      const from = add(base(0.42 + 0.5 * f), add(mul(e, R * (1 - 0.7 * f)), mul(t, len * 0.86)));
      for (let j = -1; j <= 1; j += 2) {
        const d0 = lean(t, _hdTurn(outer, t, j * (0.5 + 0.9 * r())), 0.6 + 0.6 * r()), d1 = lean(d0, _hdTurn(outer, t, j * 2.4 * r()), 0.45 + 0.7 * r());
        wisp(B, from, d0, d1, h.thread * (0.7 + 0.6 * r()) * S.curl, h.hair, lit(mix(C.stigma, C.withered, S.brown), 0.5));
      }
    }
    if (S.anth) for (let i = 0; i < 3; i++) {
      const e = way(spin + i * 2.1), c = lit(C.anther, 0.5);
      handKite(B.pig, add(base(0.9 + 0.3 * r()), mul(e, R * 0.5)), lean(d, e, 0.4 + 0.8 * r()), _hdCross(d, e), 0.0021 + 0.0009 * r(), 0.0005, 0.5, c, c);
    }
  }

  // Sartwell's Sedge's head: from 23 to 33 such spikes close round the stem's end and standing out from it, so that its outline is lobed; the lowest one or two often
  // a little apart, the upper ones smaller, narrower and paler; and now and then a leaf no wider than a thread, from its foot out to one side.
  function lobed(B, T, S, stem, high, r, leaf) {
    const C = Q.colours(), h = T.h, tip = handAlong(stem, 1), n = h.n[Math.floor(r() * h.n.length)], long = h.long * (0.8 + 0.42 * r()) * S.long, spin = r() * TAU;
    const tone = Math.max(0, Math.min(1, S.tone + S.mixed * (r() - 0.5))), body = ramp([C.body0, C.body1, C.body2, C.body3], tone), rows = [0];
    const axis = handPath(tip.at, tip.dir, lean(tip.dir, ring(tip.dir, spin), 0.3 * r()), long, 6, 1), loose = r() < 0.6 ? 1 + Math.floor(1.6 * r()) : 0;
    if (!B.whole()) { handTube(B.pig, axis.filter((q, i) => i % 2 === 0), (k) => h.half * (k < 0.1 ? 0.6 : k < 0.6 ? 0.8 : k < 0.9 ? 0.55 : 0.2), 4, lit(body, 0.3)); return; }
    for (let j = 1; j < n; j++) rows.push(rows[j - 1] + (j <= loose ? 2.6 + 1.8 * r() : (0.75 + 0.5 * r()) * (1.15 - 0.45 * j / n)));
    // Its middle, filled: a dark rod where the spikes stand close, the bare stem below that; it ends within the last spike.
    const from = loose ? 0.88 * (rows[loose] - 1) / rows[n - 1] : -1, stalk = lit(mul(mix(C.wire, C.straw, S.tan ? 1 : 0.4 * tone), 0.9), 0.2), dark = lit(mul(body, 0.42), 0.1), line = [];
    for (let i = 0; i < 6; i++) line.push(handAlong(axis, 0.168 * i).at);
    handTube(B.pig, line, (k) => k * 0.84 < from ? 0.0006 : h.core * S.fat * Math.min(1, 1.36 - 1.12 * k), 5, (k) => k * 0.84 < from ? stalk : dark);
    for (let j = 0; j < n; j++) {
      const f = rows[j] / rows[n - 1], q = handAlong(axis, 0.88 * f), out = ring(q.dir, spin + j * GOLD + 0.6 * (r() - 0.5));
      const a = j === n - 1 ? 0.05 : S.out * (1.12 - 0.68 * f) * (0.84 + 0.32 * r()), k = (1 - 0.32 * soft((f - 0.35) * 1.5)) * (0.86 + 0.28 * r()) * (j < loose ? 0.88 : 1);
      star(B, add(q.at, mul(out, 0.0006)), lean(q.dir, out, a), mul(out, -1), k, soft((f - 0.5) * 2.1), tone, S, C, r);
    }
    if (r() < h.bract) leaf(tip.at, spin, 1.15 - 0.7 * r(), 0.03 + 0.06 * r() * r(), 0.24, 0.6 + 1.2 * r());
  }

  // Its stages: how high the stems stand (`up`); of a head, its length (`long`), its spikes' girth (`fat`), how far they stand out (`out`) and how far the sacs do
  // (`flare`), the sacs' number (`many`) and length (`len`); how ripe (`tone`: 0 olive with pale edges, a third olive brown, two thirds gold, 1 dark; `mixed`, some behind
  // the rest); how many of its scales are papery and pale (`paper`) and how many sacs have dropped (`shed`); the threads of its flowers (`stig` how many, `curl` how long,
  // `brown` how withered) and its anthers (`anth`).
  const CROWD = {
    leaf:   { up: 0 },
    flower: { up: 0.93, long: 0.94, many: 0.72, fat: 0.72, out: 0.56, flare: 0.4, len: 1.1, tone: 0, mixed: 0.12, paper: 0.3, shed: 0, stig: 0.8, curl: 1, brown: 0, anth: 1 },
    late:   { up: 1, long: 1, many: 0.9, fat: 0.86, out: 0.8, flare: 0.74, len: 0.95, tone: 0.33, mixed: 0.16, paper: 0.24, shed: 0, stig: 0.45, curl: 0.85, brown: 0.75 },
    seed:   { up: 1, long: 1, many: 1, fat: 1, out: 1, flare: 1, len: 1, tone: 0.64, mixed: 0.26, paper: 0.1, shed: 0, stig: 0.12, curl: 0.7, brown: 1 },
    rest:   { up: 1, long: 1, many: 1, fat: 0.98, out: 1, flare: 1.04, len: 1, tone: 0.93, mixed: 0.14, paper: 0.12, shed: 0.1, stig: 0.06, curl: 0.7, brown: 1 },
    dry:    { up: 0.97, long: 1, many: 1, fat: 0.92, out: 1, flare: 1.08, len: 0.96, tone: 1, mixed: 0, paper: 0.1, shed: 0.28, stig: 0, curl: 0, brown: 1, tan: true, dry: true },
  };

  const KINDS = {
    'carex aurea': {
      green: '#62923c', stages: FRUIT, foot: 0.29, runs: [2, 9], step: 0.011, uneven: 0.4, shoots: [74, 28], per: [4, 2], len: [0.62, 1.3], wid: 0.0026, el: [1.52, 0.95], arch: [0.45, 2.1], knee: [0.62, 0.42], fold: 0.42, rows: [5, 2.6], thatch: 30,
      stems: [28, 26, 11], rad: 0.0005, top: [0.88, 0.62], low: 0.5, short: [0.18, 0.54], reach: [0.02, 0.24], rise: 0.7, head: strung,
      h: { n: [3, 2, 3, 4, 3, 2], fruit: [6, 13], bead: [0.0031, 0.00238], stipe: 0.0003, pitch: 0.00098, sides: 7, sky: 0.12, style: 0.3, scale: [0.0022, 0.0013], stalk: [0.014, 0.04], male: [0.0125, 0.0006] },
      col: { green: '#8ccc48', lime: '#c6cc66', gold: '#fcc52a', orange: '#ffb524', apricot: '#ffa93c', deep: '#f39a18', bloom: '#fff0cc', white: '#e9e3cf', scale: '#6a3a1e', keel: '#c08a48', edge: '#d8bd8c',
             straw: '#d3bd8c', husk: '#7a5a3c', faded: '#cdb283', stigma: '#f2f0e2', anther: '#e8dc9c', wire: '#a9b05a' } },
    'carex praticola': {
      green: '#5c8438', stages: MEADOW, slim: true, stalk: [1.5, 1.2, 1], hang: 0.045, foot: 0.09, uneven: 0.3, shoots: [58, 24], per: [3, 2], len: [0.42, 0.82], wid: 0.0025, el: [1.52, 1.16], arch: [0.3, 1.5], knee: [0.66, 0.5], fold: 0.4, rows: [5, 2.6], thatch: 26,
      stems: [32, 29, 13], rad: 0.0006, top: [0.95, 0.78], low: 0.22, short: [0.5, 0.72], reach: [0.04, 0.4], rise: 0.82, clad: { n: 2, from: 0.05, to: 0.3, len: [0.28, 0.5] }, head: drooping,
      h: { n: [5, 4, 6, 5, 7, 4, 5, 3], gap: [0.0132, 0.0072], long: 0.0172, wide: 0.0064, scales: 30, scale: [0.0074, 0.0018], curls: 6 },
      col: { mid0: '#93a840', mid1: '#6a4614', edge0: '#eef0c0', edge1: '#dcc492', moss: '#6f6c18', foot0: '#d6d68e', foot1: '#b98a48', spent: '#a08058', pale: '#dec79c', stigma: '#e6e2c4', curl: '#a98455', wire: '#a9b05a', straw: '#c6ab78', husk: '#7f6243' } },
    'carex sartwellii': {
      green: '#5d9612', stages: CROWD, slim: true, stalk: [1.2, 1.15, 1], hang: 0.04, foot: 0.5, runs: [1, 4], step: 0.05, uneven: 0.3, shoots: [64, 26], per: [6, 2], climb: [0.12, 0.34],
      len: [0.48, 0.86], wid: 0.0036, el: [1.55, 1.38], arch: [0.1, 0.85], knee: [0.72, 0.5], fold: 0.42, rows: [5, 2.6], thatch: 26, outward: 0.3,
      stems: [28, 26, 14], rad: 0.00095, top: [0.92, 0.8], low: 0.12, short: [0.62, 0.78], reach: [0, 0.08], rise: 0.6, clad: { n: 3, from: 0.06, to: 0.42, len: [0.3, 0.5] }, head: lobed,
      // `ring`, a spike's whorls: [sacs, how many fewer on an upper spike, how far up the spike, how far out they start, how far they lean out].
      h: { n: [28, 31, 25, 29, 33, 26, 23], long: 0.041, half: 0.0056, core: 0.0014, egg: [0.0037, 0.0013], ring: [[9, 3, 0.46, 1, 1.3], [7, 2, 0.66, 0.8, 0.88], [4, 1, 0.86, 0.4, 0.4]],
           sac: [0.003, 0.0013, 0.0004], free: 1, pairs: 6, thread: 0.0034, hair: 0.00036, bract: 0.4 },
      col: { body0: '#878058', body1: '#83703a', body2: '#cf9a4c', body3: '#80603f', edge0: '#d9d2ac', edge1: '#5e4a1e', edge2: '#7c4e20', edge3: '#4d3522',
             point0: '#5a4422', point1: '#40290f', point2: '#5e3818', point3: '#33231a', husk0: '#c2b78a', husk1: '#c9b283', husk2: '#f2d0ae', husk3: '#ae9068',
             stigma: '#f2f7fb', withered: '#e2d0a0', anther: '#efe2a0', wire: '#7f9148', straw: '#c6ab78', husk: '#7f6243' } },
  };

  // ── the body ───────────────────────────────────────────────────────────────
  // A blade from `at`, rising at `el` toward `az` and turned over by `arch` radians about `knee` of its length; folded in a V down its middle, which opens
  // toward its point. It is stood up and shortened until it keeps within the plant's width and off the ground. `skin`: its colour by how far along.
  function blade(B, part, T, W, at, az, el, len, wid, arch, knee, r, skin, rows) {
    const turn = (x) => soft((x - knee + 0.45) / 0.9);
    for (let k = 0; k < 24; k++) {
      let run = 0, out = 0, y = at[1], low = 1;
      for (let i = 0; i < 10; i++) {
        const a = el - arch * turn((i + 0.5) / 10);
        run += Math.cos(a) * len / 10; y += Math.sin(a) * len / 10; out = Math.max(out, run); if (i > 2) low = Math.min(low, y);
      }
      if (low > 0.005 && Math.hypot(at[0] + Math.cos(az) * out, at[2] + Math.sin(az) * out) < T.within * W) break;
      if (low <= 0.005) { arch *= 0.86; el += (1.5 - el) * 0.05; } else { len *= 0.95; el += (1.5 - el) * 0.14; }
    }
    const cols = B.n(2, 1), base = part.pos.length / 3, sway = (r() - 0.5) * 0.6, roll = (r() - 0.5) * 1.1, tw = (r() - 0.5) * 1.4;
    rows = B.n(Math.round(rows[0] + rows[1] * arch), 3);
    let c = at;
    for (let i = 0; i <= rows; i++) {
      const x = i / rows, dirAt = (z) => handDir(az + sway * z * z, el - arch * turn(z));
      if (i) c = add(c, mul(dirAt(x - 0.5 / rows), len / rows));
      const t = dirAt(x), a = az + sway * x * x, s = _hdTurn([Math.sin(a), 0, -Math.cos(a)], t, roll * soft(x * 4) + tw * x), up = _hdCross(t, s);
      const w = wid * 0.5 * B.n(1, 2.4) * (x < 0.12 ? 0.6 + 3.3 * x : x < 0.5 ? 1 : Math.pow(Math.max(0, (1 - x) / 0.5), 0.72)), col = skin(x);
      for (let j = 0; j <= cols; j++) {
        const u = -1 + 2 * j / cols;
        _hdVert(part, add(c, add(mul(s, u * w), mul(up, Math.abs(u) * T.fold * (1 - 0.7 * x) * w))), col, u, 2 + x);
      }
    }
    for (let i = 0; i < rows; i++) for (let j = 0; j < cols; j++) { const a = base + i * (cols + 1) + j, e = a + cols + 1; part.idx.push(a, e, a + 1, a + 1, e, e + 1); }
  }

  // Where `n` shoots come up. A tussock's stand close together over its foot. On a creeping root (`T.runs`: how few and how many shoots a length of it has) they stand
  // `T.step` apart along short crooked lengths, some of them side by side and some alone, so that the soil shows between.
  function feet(T, W, n, rnd) {
    const out = [], R = T.foot * W;
    for (let k = 0; out.length < n; k++) {
      const a = k * (T.climb ? 4.7431 : GOLD) + 0.8 * rnd(), q = R * (T.climb ? Math.sqrt((0.12 + k * 0.56984 + 0.1 * rnd()) % 1) : T.runs ? Math.sqrt(rnd()) : Math.sqrt((k + 0.5) / n));
      let x = Math.cos(a) * q, z = Math.sin(a) * q, way = rnd() * TAU;
      for (let j = T.runs ? Math.floor(T.runs[0] + (T.runs[1] - T.runs[0]) * rnd()) : 1; j > 0 && out.length < n; j--) {
        out.push([x, z]); way += 1.3 * (rnd() - 0.5);
        const step = (T.step || 0) * (0.5 + rnd());
        x += Math.cos(way) * step; z += Math.sin(way) * step;
        if (Math.hypot(x, z) > R * 1.12) way = Math.atan2(-z, -x) + rnd() - 0.5;
      }
    }
    return out;
  }

  function build(B, o) {
    const T = Q.T, S = T.stages[o.stage] || T.stages.leaf, C = Q.colours(), H = o.H, W = o.W, U = Math.min(H, T.slim ? H : 1.2 * W), whole = B.whole(), rnd = o.rnd;
    // Each stem's numbers are its own, whichever of the two builds asks: the light plant's stems stand where the whole one's do.
    const seeds = []; for (let i = 0; i < 80; i++) seeds.push(Math.floor(rnd() * 1e9));
    const own = (i) => mulberry32(seeds[i % 80] + i);
    // A leaf's tint: lighter toward its end, no two quite alike, some with an end gone yellow or brown, a few yellow all along.
    const green = (r) => {
      const v = 0.82 + 0.32 * r(), warm = 0.12 * (r() - 0.35), gone = r(), from = gone < 0.05 ? 0.1 : gone < 0.32 ? 0.8 + 0.15 * r() : 2, end = r() < 0.6 ? [1.75, 1.12, 0.6] : [1.6, 0.72, 0.85];
      return (x) => { const g = v * (0.84 + 0.22 * x), q = soft((x - from) * 7); return [0, 1, 2].map((i) => g * ([0.97 + warm, 1, 0.9 - warm][i] * (1 - q) + end[i] * q)); };
    };
    const dead = (r) => { const c = mul(mix(C.straw, C.husk, r() * 0.8), 0.7 + 0.3 * r()); return () => lit(c, 0.3); };

    const roots = feet(T, W, T.shoots[0], rnd), ns = B.n(T.shoots[0], T.shoots[1]), per = B.n(T.per[0], T.per[1]);
    for (let i = 0; i < ns; i++) {
      const [x, z] = roots[Math.floor((i + 0.5) * roots.length / ns)], t = Math.min(1, Math.hypot(x, z) / (T.foot * W)), az = Math.atan2(z, x), foot = [x, 0.003, z], turn = rnd() * TAU, size = 1 - T.uneven * rnd();
      // Where shoots stand apart (`T.climb`) each has a short stem of its own, and its leaves part from it one above another, the longest reaching the heads.
      const climb = T.climb ? H * size * (T.climb[0] + (T.climb[1] - T.climb[0]) * rnd()) : 0, shaft = climb && handDir(az + 2 * (rnd() - 0.5), 1.5 - 0.14 * t);
      const part = (j) => climb ? add(foot, mul(shaft, climb * j / Math.max(1, per - 1))) : foot;
      if (climb) handTube(B.leaf, [foot, part(per - 1)], T.rad * 1.1, 3, T.stalk);
      for (let j = 0; j < per; j++) {
        // Three ranks, and more of them outward than in.
        const a0 = turn + j * 2.0944 + 0.8 * (rnd() - 0.5), a1 = az + ((a0 - az + 9.42478) % TAU - 3.14159) * (1 - T.outward * t), k = Math.min(1, 0.6 * t + 0.55 * rnd());
        const from = part(j), el = T.el[0] + (T.el[1] - T.el[0]) * k + 0.14 * (rnd() - 0.5), long = U * size * (T.len[0] + (T.len[1] - T.len[0]) * rnd()) * (S.dry ? 0.88 : 1);
        blade(B, B.leaf, T, W, from, a1, el, climb ? Math.min(long, 0.98 * H - from[1]) : long, T.wid * (0.8 + 0.4 * rnd()),
              (T.arch[0] + (T.arch[1] - T.arch[0]) * k) * (0.75 + 0.5 * rnd()) * (S.dry ? 1.3 : climb && !S.up ? 0.3 : 1), T.knee[0] + (T.knee[1] - T.knee[0]) * rnd(), rnd, green(rnd), T.rows);
      }
    }
    // Last year's leaves, curled down among the shoots' feet.
    if (whole) for (let i = 0; i < T.thatch; i++) {
      const az = i * GOLD + rnd(), q = T.foot * W * (0.3 + 0.8 * rnd());
      blade(B, B.pig, T, W, [Math.cos(az) * q, 0.004 + T.hang * rnd(), Math.sin(az) * q], az + 3.4 * (rnd() - 0.5), 0.3 + 0.8 * rnd(), 0.045 + 0.07 * rnd(), T.wid * (0.6 + 0.3 * rnd()), 1.3 + 1.6 * rnd(), 0.25 + 0.35 * rnd(), rnd, dead(rnd), [3, 2]);
    }
    if (!S.up) return;
    const many = o.v ? T.stems[1] : T.stems[0];
    for (let i = 0; i < many; i++) {
      // Each stem stands beside a shoot; `T.low` of them are short, their heads among the leaves or near the ground.
      const r = own(i), [x, z] = roots[Math.floor(((i * 0.618034 + 0.31) % 1) * roots.length)], t = Math.min(1, Math.hypot(x, z) / (T.foot * W)), az = Math.atan2(z, x) + 1.1 * (r() - 0.5), small = r() < T.low, lift = r();
      const high = H * S.up * (small ? T.short[0] + (T.short[1] - T.short[0]) * lift : (T.top[0] + (T.top[1] - T.top[0]) * t) * (0.84 + 0.22 * lift)), foot = [x, 0, z];
      const out = W * (T.reach[0] + (T.reach[1] - T.reach[0]) * (0.35 * t + 0.65 * r())) * (small ? 0.7 : 1) * (0.6 + 0.4 * S.up), stem = Q.arc(foot, [x + Math.cos(az) * out, high, z + Math.sin(az) * out], T.rise, whole ? 9 : 3);
      handTube(S.tan ? B.pig : B.leaf, stem, (k) => T.rad * (1 - 0.35 * k), 3, S.tan ? lit(C.straw, 0.2) : T.stalk);
      const put = (at, a, el, len, wide, arch) => blade(B, S.tan ? B.pig : B.leaf, T, W, at, a, el, U * len, T.wid * wide, arch * (S.dry ? 1.3 : 1), 0.55, r, S.tan ? dead(r) : green(r), T.rows);
      T.head(B, T, S, stem, high, r, put);
      // The few leaves a stem has of its own, low on it.
      if (whole && T.clad) for (let j = 0, a = r() * TAU; j < T.clad.n; j++, a += 2.0944 + 0.5 * r()) {
        const q = handAlong(stem, T.clad.from + (T.clad.to - T.clad.from) * (j + 0.6 * r()) / T.clad.n);
        put(q.at, a, 1.38 - 0.25 * r(), T.clad.len[0] + (T.clad.len[1] - T.clad.len[0]) * r(), 0.8 + 0.3 * r(), 0.5 + 0.9 * r());
      }
    }
  }
  // The heads come up in May with the flowers: the month before, it is leaves only.
  const stage = (p, month) => { const s = Q.stage(p, month); return s === 'bud' ? 'leaf' : s; };
  const BODY = { build: build, stage: stage, within: 0.62, outward: 0.45, hang: 0.012, stalk: [1.3, 1.2, 1.15] };
  for (const key in KINDS) KINDS[key] = Object.assign({}, BODY, KINDS[key]);

  HAND_MODELS['carex aurea'] = Q.model('carex aurea', KINDS['carex aurea']);
  HAND_MODELS['carex praticola'] = Q.model('carex praticola', KINDS['carex praticola']);
  HAND_MODELS['carex sartwellii'] = Q.model('carex sartwellii', KINDS['carex sartwellii']);
})();

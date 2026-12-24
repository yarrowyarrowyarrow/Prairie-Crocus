// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//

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
      for (let j = 0; j < sides; j++) { const a = (j + 0.5 * (i % 2)) / sides * TAU; _hdVert(part, spot(a, k, w), lit(mix(c[i], bloom, sky * Math.max(0, way(a, i)[1])), 0.4), 9, 0); }
    });
    _hdVert(part, add(o, mul(d, len * 1.03)), lit(c[4], 0.3), 9, 0);
    let best = -2, gi = 0, gj = 0;
    for (let i = 1; i < 3; i++) for (let j = 0; j < sides; j++) { const q = _hdDot(way((j + 0.75) / sides * TAU, i), sun) + _hdDot(way((j + 0.75) / sides * TAU, i + 1), sun); if (q > best) { best = q; gi = i; gj = j; } }
    for (let i = 0; i < 3; i++) for (let j = 0; j < sides; j++) {
      const a = at + i * sides + j, b = at + i * sides + (j + 1) % sides, e = a + sides, f = b + sides;
      if (i === gi && j === gj) {
        const m = at + 4 * sides + 1;
        _hdVert(part, spot((j + 0.75) / sides * TAU, (EGG[i][0] + EGG[i + 1][0]) / 2, (EGG[i][1] + EGG[i + 1][1]) / 2 * 1.05), lit(mix(c[i], bloom, 0.8), 0.4), 9, 0);
        part.idx.push(a, b, m, b, f, m, f, e, m, e, a, m);
      } else if (i % 2) part.idx.push(a, b, f, a, f, e); else part.idx.push(a, b, e, b, f, e);
    }
    for (let j = 0; j < sides; j++) part.idx.push(at + 3 * sides + j, at + 3 * sides + (j + 1) % sides, at + 4 * sides);
  }

  // The scale under a bead: a boat about its outer side, from its foot, `n` the way from the bead's middle to the boat's keel; it lies on the bead at its
  // widest and stands off it by `off` at its drawn-out point. `c`: [foot, edges, keel, point].
  function cup(B, o, d, n, len, wid, rad, off, c) {
    const part = B.pig, at = part.pos.length / 3, s = _hdCross(n, d), m = add(o, mul(d, len * 0.5)), e = Math.sqrt(Math.max(0, rad * rad - wid * wid / 4)) * 1.06;
    _hdVert(part, add(o, mul(n, rad * 0.2)), c[0], 9, 0);
    _hdVert(part, add(m, add(mul(n, e), mul(s, wid / 2))), c[1], 9, 0); _hdVert(part, add(m, mul(n, rad * 1.2)), c[2], 9, 0); _hdVert(part, add(m, sub(mul(n, e), mul(s, wid / 2))), c[1], 9, 0);
    _hdVert(part, add(o, add(mul(d, len), mul(n, rad + off))), c[3], 9, 0);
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
      const dark = mul(mix(C.scale, C.husk, S.fade * (0.4 + 0.9 * r())), 0.75 + 0.5 * r()), keel = mix(C.keel, C.straw, S.fade);
      cup(B, o, d, under, h.scale[0] * (0.75 + 0.5 * r()) * S.scale, h.scale[1] * S.scale, W * 0.5, W * (0.1 + 0.5 * r()), [lit(dark, 0.25), lit(dark, 0.35), lit(mix(dark, keel, 0.7), 0.35), lit(dark, 0.35)]);
      if (S.stig) {
        // Two white threads out of each while it is in flower.
        for (let e = -1; e <= 1; e += 2) handSliver(B.pig, add(o, mul(d, L * 0.95)), lean(d, _hdTurn(out, d, e), 0.5), _hdCross(d, out), 0.0016 * S.stig * (0.7 + 0.6 * r()), 0.00028, 0, lit(C.stigma, 0.7), lit(C.stigma, 0.7));
      }
      if (!held) continue;
      const t = S.tone - S.mixed * Math.pow(r(), 4) + 0.3 * (own - 0.5) * S.mixed, body = mul(mix(ramp([C.green, C.lime, C.gold, C.orange, C.apricot], t), C.white, S.pale * r()), g), deep = mix(body, C.deep, S.tone > 0.5 ? 0.5 : 0.1);
      bead(B, o, d, L * k, W * (0.93 + 0.14 * r()), h.sides, [mul(deep, 0.8), deep, body, body, mix(body, C.scale, 0.5)], C.bloom, h.sky, sun);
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
      handLathe(B.pig, add(o, mul(d, len * 0.9)), d, [[0, rad * 0.7], [len * 0.1, rad * 1.05], [len * 0.2, rad * 0.5]], 6, () => lit(C.anther, 0.6));
      for (let i = 0; i < 12; i++) {
        const out = ring(d, i * GOLD + r()), v = 0.5 + 0.5 * Math.sqrt((i + 0.5) / 12);
        handKite(B.pig, add(o, add(mul(d, len * v), mul(out, rad * 0.8))), lean(d, out, 0.3 + 0.9 * r()), ring(d, i * GOLD + 1.5708), 0.0022 + 0.001 * r(), 0.0007, 0.5, lit(C.anther, 0.6), lit(C.anther, 0.6));
      }
    }
  }

  // The Golden Sedge's stem: one or two strings close under the male spike, and one or two from lower down on stalks of their own; a leaf from
  // under the topmost goes on past them all.
  function strung(B, T, S, stem, high, r, leaf) {
    const C = Q.colours(), h = T.h, tip = handAlong(stem, 1), n = h.n[Math.floor(r() * h.n.length)], az = r() * TAU, wire = mix(C.wire, C.straw, S.tan ? 1 : 0.35 * S.fade), len = high / Math.max(0.3, handAlong(stem, 0.5).dir[1]);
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
    flower: { up: 0.95, long: 1, size: 0.6, open: 0.85, nod: 0.1, tone: 0.16, mixed: 0.15, held: 1, pale: 0.15, scale: 0.75, fade: 0, gone: 0, stig: 1, anth: 1 },
    late:   { up: 1, long: 1, size: 0.86, open: 1, nod: 0.25, tone: 0.02, mixed: 0.1, held: 1, pale: 0.1, scale: 0.9, fade: 0, gone: 0.45, stig: 0, anth: 0 },
    seed:   { up: 1, long: 1, size: 1, open: 1.05, nod: 0.6, tone: 0.86, mixed: 0.75, held: 1, pale: 0.08, scale: 1, fade: 0.12, gone: 0.75, stig: 0, anth: 0 },
    rest:   { up: 1, long: 1, size: 0.94, open: 1.05, nod: 0.8, tone: 0.95, mixed: 0.3, held: 0.3, pale: 0.6, scale: 1, fade: 0.6, gone: 0.9, stig: 0, anth: 0 },
    dry:    { up: 0.92, long: 1, size: 0.8, open: 1.1, nod: 1, tone: 1, mixed: 0, held: 0.05, pale: 0.9, scale: 0.95, fade: 1, gone: 1, stig: 0, anth: 0, tan: true, dry: true },
  };

  const KINDS = {
    'carex aurea': {
      green: '#84b556', stages: FRUIT, foot: 0.2, shoots: [112, 34], per: [4, 2], len: [0.55, 1.12], wid: 0.003, el: [1.46, 0.98], arch: [0.8, 2.0], knee: [0.62, 0.45], fold: 0.42, rows: [4, 2.8], thatch: 26,
      stems: [24, 22, 10], rad: 0.0005, top: [0.94, 0.5], reach: [0.03, 0.42], rise: 0.7, head: strung,
      h: { n: [3, 2, 3, 4, 3, 2], fruit: [6, 13], bead: [0.0028, 0.0024], stipe: 0.0003, pitch: 0.00096, sides: 8, sky: 0.1, style: 0.3, scale: [0.0026, 0.0017], stalk: [0.014, 0.04], male: [0.0125, 0.0008] },
      col: { green: '#93bf55', lime: '#b9bf5c', gold: '#eab41c', orange: '#fba312', apricot: '#fb9426', deep: '#ea8306', bloom: '#ffedc4', white: '#e9e3cf', scale: '#5a2c18', keel: '#c79a50', edge: '#d8bd8c',
             straw: '#cdb684', husk: '#8a6a48', faded: '#b9925a', stigma: '#f2f0e2', anther: '#ebe5b4', wire: '#a9b05a' } },
  };

  // ── the body ───────────────────────────────────────────────────────────────
  // A blade from `at`, rising at `el` toward `az` and turned over by `arch` radians about `knee` of its length; folded in a V down its middle, which opens
  // toward its point. It is stood up and shortened until it keeps within the plant's width and off the ground. `skin`: its colour by how far along.
  function blade(B, part, T, W, at, az, el, len, wid, arch, knee, r, skin, rows) {
    const turn = (x) => soft((x - knee + 0.45) / 0.9);
    for (let k = 0; k < 12; k++) {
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

    const ns = B.n(T.shoots[0], T.shoots[1]), per = B.n(T.per[0], T.per[1]);
    for (let i = 0; i < ns; i++) {
      const t = Math.sqrt((i + 0.5) / ns), az = i * GOLD + rnd() * 0.8, foot = [Math.cos(az) * T.foot * W * t, 0.003, Math.sin(az) * T.foot * W * t], turn = rnd() * TAU;
      for (let j = 0; j < per; j++) {
        // Three ranks, and more of them outward than in.
        const a0 = turn + j * 2.0944 + 0.8 * (rnd() - 0.5), a1 = az + ((a0 - az + 9.42478) % TAU - 3.14159) * (1 - T.outward * t), k = Math.min(1, 0.6 * t + 0.55 * rnd());
        blade(B, B.leaf, T, W, foot, a1, T.el[0] + (T.el[1] - T.el[0]) * k + 0.14 * (rnd() - 0.5), U * (T.len[0] + (T.len[1] - T.len[0]) * rnd()) * (S.dry ? 0.88 : 1), T.wid * (0.75 + 0.45 * rnd()),
              (T.arch[0] + (T.arch[1] - T.arch[0]) * k) * (0.75 + 0.5 * rnd()) * (S.dry ? 1.3 : 1), T.knee[0] + (T.knee[1] - T.knee[0]) * rnd(), rnd, green(rnd), T.rows);
      }
    }
    // Last year's leaves, curled down among the shoots' feet.
    if (whole) for (let i = 0; i < T.thatch; i++) {
      const az = i * GOLD + rnd(), q = T.foot * W * (0.3 + 0.8 * rnd());
      blade(B, B.pig, T, W, [Math.cos(az) * q, 0.004, Math.sin(az) * q], az + 2.4 * (rnd() - 0.5), 0.5 + 0.7 * rnd(), U * (0.2 + 0.35 * rnd()), T.wid * (0.6 + 0.3 * rnd()), 1.2 + 1.4 * rnd(), 0.3 + 0.35 * rnd(), rnd, dead(rnd), [3, 2]);
    }
    if (!S.up) return;
    const many = o.v ? T.stems[1] : T.stems[0];
    for (let i = 0; i < many; i++) {
      const r = own(i), t = Math.sqrt((i + 0.5) / many), az = i * GOLD + 0.8 + 0.6 * r(), f = T.foot * W * t * 0.75, foot = [Math.cos(az) * f, 0, Math.sin(az) * f];
      const out = W * (T.reach[0] + (T.reach[1] - T.reach[0]) * t) * (0.6 + 0.4 * S.up), high = H * S.up * (T.top[0] + (T.top[1] - T.top[0]) * t) * (0.86 + 0.24 * r());
      const stem = Q.arc(foot, [Math.cos(az) * out, high, Math.sin(az) * out], T.rise, whole ? 9 : 3);
      handTube(S.tan ? B.pig : B.leaf, stem, (k) => T.rad * (1 - 0.35 * k), 3, S.tan ? lit(C.straw, 0.2) : [0.9, 0.94, 0.8]);
      if (!whole) { const q = handAlong(stem, 1), e = handAlong(stem, 0.55); for (const p of [q, e]) handTube(B.pig, [p.at, add(p.at, mul(p.dir, 0.014))], 0.0022, 3, lit(C.straw, 0.3)); continue; }
      T.head(B, T, S, stem, high, r, (at, a, el, len, wide, arch) => blade(B, S.tan ? B.pig : B.leaf, T, W, at, a, el, U * len, T.wid * wide, arch * (S.dry ? 1.3 : 1), 0.55, r, S.tan ? dead(r) : green(r), T.rows));
    }
  }
  const BODY = { build: build, within: 0.62, outward: 0.45 };
  for (const key in KINDS) KINDS[key] = Object.assign({}, BODY, KINDS[key]);

  HAND_MODELS['carex aurea'] = Q.model('carex aurea', KINDS['carex aurea']);
})();

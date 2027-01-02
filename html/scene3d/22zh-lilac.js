// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// Design principle P13 (a native planting has to be loved to survive: beauty
// is the mechanism) and P5 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The Japanese Tree Lilac (V5.46, F588) ───────────────────────────────────
//
// *Syringa reticulata*, a tree that is planted: one in fifty of those the City
// of Edmonton keeps, and the one street tree that flowers when summer has
// begun. What stands on the ends of its shoots through the year:
//
//   * **its plumes, in June and July**: off the end of a shoot two cones, three
//     or four, leaning apart, each longer than a hand and half as broad at its
//     foot, so that from across a street the tree is hung with pale stars a
//     foot and more wide (518537968, 135340177, 401786481). A cone is an axis
//     with side arms, long at its foot and short at its top, and each arm is
//     heaped with flowers of eight millimetres: four blunt cream petals rolled
//     back, and two long stamens with yellow heads (526404845, 543232408,
//     82625142). Those at the top are shut still, greenish yellow (527424605,
//     526880637). They go from cream to honey as they pass (523549948, 549199112);
//   * **its seed**: on the same arms blunt pods of two centimetres, a few dozen
//     to a cone, yellow-green until the end of September (303653957, 544438311,
//     740603325, 741911825), then tan (742973575), and then each split in two
//     like an open beak, orange-brown on the bare tree all winter (184794726,
//     585865133, 467739592, 372475758).
//
// Estimates, stated (P9): that July is the month they go over, what share of
// the shoots carry any, how many pods a cone sets, and how many cones are left
// by January (half of those the tree set).

(function () {
  const rgb = woodyHue, span = (r, x) => r[0] + (r[1] - r[0]) * x, clip = (x) => Math.max(0, Math.min(1, x));

  const KINDS = {
    'syringa reticulata': {
      young: 0.25, len: 0.36, wid: 0.58,
      // The cones of one shoot's end, by variant: [how far it leans from the shoot, which way round (turns), how long, its share of full size].
      cones: [[[0.8, 0, 0.255, 1.16], [0.76, 0.36, 0.235, 1.12], [0.82, 0.68, 0.245, 1.14]], [[0.3, 0, 0.265, 1.18], [0.96, 0.3, 0.225, 1.06], [0.9, 0.78, 0.22, 1.04]], [[0.74, 0.02, 0.27, 1.26], [0.76, 0.5, 0.275, 1.26]],
              [[0.24, 0, 0.255, 1.16], [1.0, 0.16, 0.21, 1.02], [0.94, 0.5, 0.225, 1.06], [0.98, 0.82, 0.2, 1]], [[0.68, 0, 0.255, 1.16], [0.86, 0.42, 0.235, 1.1], [1.02, 0.72, 0.19, 0.96]]],
      foot: 0.07, bare: 0.12, arms: [13, 13, 19, 10, 13], arm: [0.058, 0.011], lean: [1.2, 0.6], heap: [0.0158, 0.0085],
      flower: 0.0062, stamen: 0.0086, each: 9.6,
      // By stage: how much of a cone is shut still (from its top), and from cream to honey how far gone it may be.
      gone: { flower: [0.16, 0, 0.18], late: [0.03, 0.3, 0.95] },
      petal: '#fdfaec', shade: '#eee6c4', honey: ['#ecce88', '#d3a558', '#a97c40'], under: '#c59a58', heart: '#d9cf7e', thread: '#fbf8ea', head: '#e9cf5e', bud: ['#aab458', '#ebe3a8'], stem: '#8b9a4e', stem2: '#b3b96a',
      // Its pods: how many a cone holds, by stage; how long, how thick; their colours [body, tip, its inside] and its wood's.
      pods: { many: { green: 29, fruit: 29, held: 29 }, len: [0.0165, 0.021], rad: 0.0032, stalk: [0.005, 0.010],
              looks: { green: { body: ['#93a851', '#a5b560', '#b3b65c'], tip: '#c0bf72', wood: '#8f9c52' },
                       fruit: { body: ['#bf9650', '#b08245', '#a9a154'], tip: '#8c6232', wood: '#8d7845' },
                       held: { body: ['#98663d', '#885a35', '#a3744a'], tip: '#67432a', wood: '#67503a', inside: '#b0814f' } } },
      sit: { share: { flower: 0.42, late: 0.42, green: 0.32, fruit: 0.32, held: 0.18 }, most: { flower: 360, late: 360, green: 260, fruit: 260, held: 130 },
             ends: { flower: 0.26, late: 0.26, green: 0.2, fruit: 0.2, held: 0.14 } },
    },
  };

  // Where one cone's arms are: its axis from `foot` along `d`, and round it arms the longer the lower. Back come the arms:
  // {line, k: how far up the cone (0 to 1), l: how long}, the last the cone's own top; the wood is drawn.
  function cone(B, T, foot, d, long, size, n, r, wood) {
    const P = B.pig, line = handPath(foot, _hdUnit(_hdAdd(_hdMul(d, 0.8), [0, 0.35, 0])), d, long, B.n(6, 2), 0.8), turn = r() * 6.283, c0 = handLit(rgb(wood[0]), 0.25), c1 = handLit(rgb(wood[1]), 0.3), out = [];
    handTube(P, line, (k) => (0.0021 - 0.0013 * k) * size, B.n(5, 3), (k) => (k < 0.5 ? c0 : c1));
    for (let i = 0; i < n; i++) {
      const k = i / n, at = handAlong(line, T.bare + (1 - T.bare) * 0.86 * Math.pow(k, 0.92)), f = handRing(at.dir, turn + i * 2.39996 + 0.4 * (r() - 0.5), span(T.lean, k)), l = span(T.arm, Math.pow(k, 0.8)) * size * (0.86 + 0.28 * r());
      const way = _hdUnit(_hdAdd(f.t, _hdMul(at.dir, 0.12)));
      out.push({ at: at.at, way: way, l: l, k: k, up: f.n });
    }
    const top = handAlong(line, 0.8);
    out.push({ at: top.at, way: d, l: 0.2 * long, k: 1, up: _hdPerp(d) });
    return { line: line, arms: out };
  }
  // The cones of one shoot's end, each handed to `make` with its arms and a run of chance to each thing on them.
  function cones(B, o, T, wood, few, make) {
    const own = woodyOwn(o), v = o.v % 5, r = own(0), spin = r() * 6.283, stem = handLit(rgb(wood[0]), 0.25);
    const base = [0, T.foot, 0];
    handTube(B.pig, [[0, -0.004, 0], base], 0.0023, B.n(5, 3), stem);                 // (off the last of its leaves)
    T.cones[v].forEach(([lean, round, long, size], i) => {
      const q = own(i + 1), d = handRing([0, 1, 0], spin + round * 6.283 + 0.2 * (q() - 0.5), lean).t;
      make(cone(B, T, base, d, long, size, few || T.arms[v], q, wood), size, (j) => own(1000 * (i + 1) + j), long, d);
    });
  }

  // A flower at `p` facing along `d`: four petals rolled back, and two stamens out of it. `old`: 0 cream, 1 honey and over.
  const aged = (T, old, q) => (old < 0.5 ? handMix(rgb(T.petal), rgb(T.honey[0]), old * 2) : handMix(rgb(T.honey[0]), rgb(T.honey[q < 0.3 ? 2 : 1]), old * 2 - 1));
  function flower(B, T, p, d, old, q) {
    const P = B.pig, R = T.flower * (0.88 + 0.28 * q()), turn = q() * 6.283, own = 0.94 + 0.1 * q(), heart = handLit(_hdMul(handMix(rgb(T.heart), rgb(T.honey[1]), old), own), 0.5), face = handLit(_hdMul(aged(T, old, q()), own), 0.74);
    handStar(P, p, d, turn, 4, [R, -0.24 * R], [0.58 * R, 0.08 * R], heart, face, 0.12);
    const thread = handLit(handMix(rgb(T.thread), rgb(T.honey[1]), old), 0.6), head = handLit(handMix(rgb(T.head), rgb(T.honey[2]), old), 0.4);
    for (const s of [0, 1]) {
      const f = handRing(d, turn + 0.8 + s * 3.1416, 0.5 + 0.35 * q());
      handSliver(P, p, f.t, _hdCross(d, f.r), T.stamen * (0.8 + 0.35 * q()), 0.0011, 1, thread, head);
    }
  }
  // The plumes: flowers about every arm, as many as it is long, those further in plainer and in the deeper cream of what is in
  // their shade; at the top of a cone they are shut. The lighter build has diamonds only.
  function plumes(B, o, T) {
    const G = T.gone[o.stage] || T.gone.flower, P = B.pig, whole = B.whole();
    cones(B, o, T, [T.stem, T.stem2], 0, (C, size, own) => {
      const c0 = own(0), past = clip(span([G[1], G[2]], c0())), reach = (a) => a.l + 0.7 * span(T.heap, a.k) * size, all = C.arms.reduce((s, a) => s + reach(a), 0);
      C.arms.forEach((a, i) => {
        const q = own(i + 1), R = span(T.heap, a.k) * size, shut = a.k > 1 - G[0] - 0.1 * q(), share = T.each * C.arms.length * reach(a) / all;
        const out = Math.max(2, Math.round(share * (whole ? 1 : 0.5))), n = out + Math.round(share * (whole ? 0.75 : 0.12));
        for (let j = 0; j < n; j++) {
          // (Round the arm by turns of the golden angle, from near its foot to past its end.)
          const inside = j >= out, k = 0.16 + 0.84 * ((j % out) + q()) / out, end = clip((k - 0.72) / 0.28), f = handRing(a.way, i + j * 2.39996 + 0.6 * q(), 1.25 - 0.95 * end * q());
          const at = _hdAdd(_hdAdd(a.at, _hdMul(a.way, (a.l + 0.25 * R) * k)), _hdMul(f.t, R * (inside ? 0.25 + 0.5 * q() : 0.8 + 0.32 * q()) * (1 - 0.35 * end))), old = clip(past + 0.4 * (q() - 0.5));
          if (shut) {
            const c = handLit(_hdMul(handMix(rgb(T.bud[0]), rgb(T.bud[1]), q()), 0.95 + 0.1 * q()), 0.45);
            if (inside) continue;
            if (whole) woodyBall(P, _hdSub(at, _hdMul(f.t, 0.3 * R)), f.t, 0.0046, 0.0018, 4, 1, () => c); else handKite(P, _hdSub(at, _hdMul(a.way, 0.004)), a.way, f.n, 0.0085, 0.006, 0.5, c, c);
          } else if (whole && !inside) flower(B, T, at, f.t, old, q);
          else {
            const t = handRing(f.t, 6.283 * q(), 1.35).t, c = inside ? _hdMul(handMix(rgb(T.shade), rgb(T.under), past), 0.84 + 0.22 * q()) : _hdMul(handMix(aged(T, old, q()), rgb(T.shade), 0.4 * (1 - old)), 0.94 + 0.12 * q()), lit = handLit(c, inside ? 0.55 : 0.74), L = 2.5 * T.flower;
            if (whole) handStar(P, at, f.t, 6.283 * q(), 4, [T.flower, -0.35 * T.flower], null, lit, lit);
            else handKite(P, _hdSub(at, _hdMul(t, L / 2)), t, _hdCross(t, f.t), L, L * 0.9, 0.5, lit, lit);
          }
        }
      });
    });
  }

  // A pod along `d` from `p`: shut, a blunt spindle; or open in two halves like a beak, paler within.
  function pod(B, T, L, p, d, open, q) {
    const K = T.pods, P = B.pig, len = span(K.len, q()), rad = K.rad * (0.88 + 0.24 * q()), own = 0.88 + 0.24 * q(), body = _hdMul(rgb(L.body[Math.floor(q() * 3) % 3]), own), tip = _hdMul(rgb(L.tip), own), side = handRing(d, q() * 6.283, 1.5708).r;
    if (!B.whole()) {
      const off = open ? 0.3 : 0;                             // (two halves of a beak, from the side they are seen)
      for (const s of open ? [-1, 1] : [0]) handKite(P, p, _hdUnit(_hdAdd(d, _hdMul(side, s * off))), side, len, rad * (open ? 1.5 : 2.3), 0.5, handLit(body, 0.3), handLit(handMix(body, tip, 0.4), 0.3));
      return;
    }
    if (!open) {
      handLathe(P, p, d, [[0, rad * 0.3], [len * 0.28, rad * 0.9], [len * 0.62, rad], [len * 0.92, rad * 0.5], [len, 0]], 5, (k, a) => handLit(_hdMul(handMix(body, tip, Math.pow(k, 3)), 0.9 + 0.16 * Math.cos(2 * a)), 0.3));
      return;
    }
    const inside = _hdMul(rgb(L.inside || L.tip), own);
    for (const s of [-1, 1]) {
      const away = 0.3 + 0.25 * q(), t = _hdUnit(_hdAdd(d, _hdMul(side, s * away))), n = _hdUnit(_hdSub(_hdMul(side, -s), _hdMul(d, -away)));
      handSheet(P, p, t, n, { len: len, wid: rad * 1.9, rows: 4, cols: 2, profile: handOutline(0.5, 0.3, 1.1, 0.9), cup: 1.2, bend: [0.05, -0.4], col: (x) => handLit(handMix(inside, tip, 0.5 * x), 0.3), back: (x) => handMix(body, tip, 0.6 * x) });
    }
  }
  // The cones in seed: the same wood with its pods, standing off it every way.
  function seeds(B, o, T) {
    const K = T.pods, L = K.looks[o.stage], open = o.stage === 'held', wood = [L.wood, L.wood], stem = handLit(rgb(L.wood), 0.25);
    cones(B, o, T, wood, 8, (C, size, own) => {
      const turn = 6.283 * own(0)(), many = Math.round(K.many[o.stage] * size * size), total = C.arms.reduce((s, a) => s + a.l, 0);
      C.arms.forEach((a, i) => {
        if (i < 6) { if (B.whole()) handTube(B.pig, [a.at, _hdAdd(a.at, _hdMul(a.way, a.l))], 0.0008 * size, 3, stem); else handSliver(B.pig, a.at, a.way, a.up, a.l, 0.0024, 0, stem, stem); }
        for (let j = 0, m = Math.max(2, Math.round(many * a.l / total)); j < m; j++) {
          if (!B.whole() && open && j % 6 === 4) continue;      // (two halves to each, and the lighter build has no room for them all)
          const s = own(20 * (i + 1) + j), k = 1 - 0.72 * j / m, from = _hdAdd(a.at, _hdMul(a.way, a.l * k)), f = handRing(a.way, j * 2.39996 + turn, j ? 0.55 + 0.6 * s() : 0.15), l = span(K.stalk, s()), d = _hdUnit(_hdAdd(f.t, [0, o.stage === 'green' ? 0.05 : 0.2, 0])), p = _hdAdd(from, _hdMul(f.t, l));
          if (B.whole()) handSliver(B.pig, from, f.t, f.n, l, 0.0012, 1, stem, stem);
          pod(B, T, L, p, d, open, s);
        }
      });
    });
  }

  // Cream in the first of its months, honey in the last; its pods green till the months recorded for them, tan in those, and
  // split on the bare tree as long as they are held.
  const stage = (T) => (p, month) => {
    if ((p.opacity == null ? 1 : p.opacity) < 0.25 || (p.drawn && p.drawn.mature_h && p.height_m < T.young * p.drawn.mature_h)) return '';
    const y = woodyYear(p, month), b = y.bloom, f = y.fruit;
    if (b !== null && b >= 0 && b <= 1) return b < 0.6 ? 'flower' : 'late';
    if (f === null) return '';
    if (f >= 0 && f <= 1) return 'fruit';
    if (y.held) return 'held';
    return f < 0 && b !== null && b > 1 && !y.bare ? 'green' : '';
  };

  for (const key in KINDS) {
    const T = KINDS[key], of = (v) => (s) => v[s] || 0;
    WOODY_MODELS[key] = {
      key: key, makes: { flowers: true, fruit: true }, spread: 0.45, over: 0.3,
      parts: [{ name: 'plumes', len: T.len, wid: T.wid, variants: 5, far: 'cross', tile: 176, stage: stage(T), build: (B, o) => (o.stage === 'flower' || o.stage === 'late' ? plumes : seeds)(B, o, T),
                sit: { share: of(T.sit.share), most: of(T.sit.most), ends: of(T.sit.ends), how: 'along', back: 0.04 } }],
    };
  }
})();

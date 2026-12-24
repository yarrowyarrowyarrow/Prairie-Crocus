// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
(function () {
  const G = globalThis.handGrass;                    // the grasses' shared body and pieces (15zb-grasses.js)

  // A ribbon along `pts`, drawn to a point: `wid(k)` across at `k` of its way, lying along `side` at its foot
  // and turned `turn` radians about itself by its end.
  function strip(part, pts, side, wid, col, turn) {
    const n = pts.length, base = part.pos.length / 3;
    let s = side;
    for (let i = 0; i < n; i++) {
      const k = i / (n - 1), tg = _hdUnit(_hdSub(pts[Math.min(n - 1, i + 1)], pts[Math.max(0, i - 1)]));
      s = _hdUnit(_hdSub(s, _hdMul(tg, _hdDot(s, tg))));
      if (i === n - 1) { _hdVert(part, pts[i], col(1), 0, 3); break; }
      const w = _hdMul(turn ? _hdTurn(s, tg, turn * k) : s, wid(k) / 2), c = col(k);
      _hdVert(part, _hdSub(pts[i], w), c, -1, 2 + k); _hdVert(part, _hdAdd(pts[i], w), c, 1, 2 + k);
    }
    for (let i = 0; i < n - 2; i++) { const a = base + i * 2; part.idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); }
    const a = base + 2 * (n - 2);
    part.idx.push(a, a + 2, a + 1);
  }
  // A withered blade's line: from `o` along `d`, curling `arc` radians about `ax` by its end, and lying down where it meets the ground.
  function curl(o, d, ax, arc, len, n) {
    const pts = [o];
    for (let i = 0; i < n; i++) {
      const q = _hdAdd(pts[i], _hdMul(_hdTurn(d, ax, arc * Math.pow((i + 0.5) / n, 1.3)), len / n));
      pts.push([q[0], Math.max(0.003, q[1]), q[2]]);
    }
    return pts;
  }

  // What was drawn since `marks` (the lengths of the pen's leaf and pig lists then) drawn in level toward `c`, until none
  // of it stands further than `lim` from the plant's middle.
  function rein(B, marks, c, lim) {
    let f = 1;
    const parts = [B.leaf, B.pig], cc = c[0] * c[0] + c[2] * c[2] - lim * lim;
    parts.map((part, q) => {
      for (let i = marks[q]; i < part.pos.length; i += 3) {
        const x = part.pos[i], z = part.pos[i + 2];
        if (x * x + z * z <= lim * lim) continue;
        const dx = x - c[0], dz = z - c[2], a = dx * dx + dz * dz, b = c[0] * dx + c[2] * dz;
        f = Math.min(f, (Math.sqrt(Math.max(0, b * b - a * cc)) - b) / a);
      }
    });
    if (f < 1) {
      parts.map((part, q) => {
        for (let i = marks[q]; i < part.pos.length; i += 3) {
          part.pos[i] = c[0] + (part.pos[i] - c[0]) * f; part.pos[i + 2] = c[2] + (part.pos[i + 2] - c[2]) * f;
        }
      });
    }
  }

  // ── Plains Muhly ───────────────────────────────────────────────────────────

  // Its year: `gold`, how far it has turned from green to the autumn's orange; `grey`, and from that to the winter's
  // grey; `shed`, the share of its spikelets that have dropped and left their two papery glumes.
  const YEAR = {
    leaf:   { head: 0, grow: 0.62, open: 0, gold: 0, grey: 0, shed: 0, anth: 0, up: 0.55 },
    bud:    { head: 1, grow: 0.86, open: 0, gold: 0, grey: 0, shed: 0, anth: 0, small: 0.75 },
    flower: { head: 1, grow: 1, open: 0.4, gold: 0, grey: 0, shed: 0, anth: 1 },
    late:   { head: 1, grow: 1, open: 0.55, gold: 0.25, grey: 0, shed: 0, anth: 0.25 },
    seed:   { head: 1, grow: 1, open: 1, gold: 1, grey: 0, shed: 0.1, anth: 0 },
    dry:    { head: 1, grow: 1, open: 1, gold: 1, grey: 0.45, shed: 0.5, anth: 0 },
    rest:   { head: 1, grow: 1, open: 1.3, gold: 1, grey: 1, shed: 0.92, anth: 0 },
  };
  // The first two months it stands dead it is still the autumn's colour, going; after them the winter's grey.
  function year(p, month) {
    const s = G.stage(p, month), ph = handPhase(month, p.bloom_start || 7, p.bloom_end || 8);
    return s === 'dry' && !(ph > 1 && ph < 4.5) ? 'rest' : s;
  }

  // One spikelet, 3 mm long: a narrow spindle, its back to `n`, pale along its two margins and dark down its middle.
  function spindle(part, o, d, n, len, wid, foot, edge, back, tip) {
    const at = part.pos.length / 3, s = _hdMul(_hdUnit(_hdCross(n, d)), wid * 0.5), m = _hdAdd(o, _hdMul(d, len * 0.36));
    _hdVert(part, o, foot, 9, 0); _hdVert(part, _hdAdd(m, s), edge, 9, 0); _hdVert(part, _hdAdd(m, _hdMul(n, wid * 0.42)), back, 9, 0);
    _hdVert(part, _hdSub(m, s), edge, 9, 0); _hdVert(part, _hdAdd(o, _hdMul(d, len)), tip, 9, 0);
    part.idx.push(at, at + 1, at + 2, at, at + 2, at + 3, at + 1, at + 4, at + 2, at + 2, at + 4, at + 3);
  }

  // A head along its axis `sp`, `hl` long: a cord of short branches pressed to it, to one side and the other by turns, each of
  // one to five spikelets; a few millimetres of bare axis between them low down, run together above.
  function cord(B, sp, hl, rnd) {
    const S = G.S, C = G.colours(), part = B.pig, spin = rnd() * 6.283, shade = 0.85 + 0.3 * rnd();
    if (!B.whole()) return;
    let x = 0;
    for (let j = 0; x < hl * 0.98; j++) {
      const f = x / hl, q = handAlong(sp, f), br = handRing(q.dir, spin + j * 2.8 + 0.8 * (rnd() - 0.5), 0.07 + 0.08 * S.open);
      const bl = (0.0088 - 0.0056 * f) * (0.8 + 0.4 * rnd()), ns = Math.max(1, Math.round(4.6 - 3.6 * f + rnd() - 0.5));
      for (let s = 0; s < ns; s++) {
        const at = _hdAdd(_hdAdd(q.at, _hdMul(br.r, 0.0003)), _hdMul(br.t, bl * s / ns));
        const g = handRing(br.t, (s % 2 ? 1 : -1) * 1.1 + j + 0.9 * (rnd() - 0.5), 0.06 + (0.1 + 0.22 * S.open) * rnd());
        const n = _hdUnit(_hdAdd(br.r, _hdMul(g.r, 0.6))), v = shade * (0.8 + 0.45 * rnd());
        if (rnd() < S.shed) {
          // Its grain is gone: the two papery glumes, standing apart.
          for (let e = -1; e <= 1; e += 2) {
            const w = handRing(br.t, spin + j + s + e * 1.5, 0.3 + 0.35 * rnd()), gl = 0.0014 * (0.8 + 0.4 * rnd());
            handKite(part, at, w.t, _hdUnit(_hdCross(w.t, w.r)), gl, 0.0005, 0.35, handLit(_hdMul(C.glume, v), 0.5), handLit(_hdMul(C.glume, v * 1.1), 0.6));
          }
          continue;
        }
        const ripe = S.gold, body = handMix(rnd() < 0.5 ? C.h0 : C.h1, rnd() < 0.16 ? C.h0 : C.seed, ripe), pale = handMix(C.h2, C.husk, ripe);
        spindle(part, at, g.t, n, 0.0031 * (0.86 + 0.3 * rnd()), 0.00082, handLit(_hdMul(pale, v), 0.4), handLit(_hdMul(handMix(body, pale, 0.45), v), 0.45),
                handLit(_hdMul(body, v), 0.3), handLit(_hdMul(handMix(body, C.h0, 0.4), v), 0.3));
      }
      // Its anthers: here and there a tuft of a few, cream.
      if (rnd() < 0.17 * S.anth) {
        const at = _hdAdd(q.at, _hdMul(br.t, bl * 0.8));
        for (let i = 0; i < 4; i++) {
          const w = handRing(q.dir, spin + j * 2.8 + 1.6 * (rnd() - 0.5), 0.7 + 1.1 * rnd());
          handKite(part, _hdAdd(at, _hdMul(w.t, 0.0005)), w.t, _hdUnit(_hdCross(w.t, q.dir)), 0.0019, 0.00045, 0.6, handLit(C.anther, 0.6), handLit(C.anther, 0.6));
        }
      }
      x += (0.0104 - 0.0066 * f) * (0.85 + 0.3 * rnd());
    }
  }

  // The whole plant: a fan of a hundred and seventy wiry stems out of a small foot, the middle ones upright and tallest, each leafy
  // from a quarter of the way up with short narrow blades that stand up along it, and at nearly every stem's end a head.
  function brush(B, o) {
    const T = G.T, S = G.S, C = G.colours(), rnd = o.rnd, H = o.H, W = o.W, whole = B.whole(), foot = W * T.foot, big = H / 0.5;
    const n = B.n(o.v ? T.stems[1] : T.stems[0], T.stems[2]), fresh = S.gold < 1, part = fresh ? B.leaf : B.pig;
    // What a stem is coloured `k` of the way up it: brown sheaths at its foot, then green, orange or grey.
    const tone = (k, v, warm) => {
      const live = handMix(C.low, C.culm, (k - 0.12) * 3.2), gold = handMix(C.lowgold, warm < 0.5 ? C.gold : C.straw, k * 2.4);
      return _hdMul(handMix(handMix(live, gold, S.gold >= 1 ? 1 : S.gold * (1.9 - 1.7 * k)), handMix(C.lowgrey, C.grey, k * 2.2), S.grey), v);
    };
    for (let i = 0; i < n; i++) {
      const u = (i + 0.5) / n, az = i * 2.39996 + 0.7 * rnd(), r0 = foot * Math.sqrt(u) * (0.8 + 0.3 * rnd()), shoot = !S.head || rnd() < T.shoots;
      const v = 0.8 + 0.4 * rnd(), warm = rnd(), hl = shoot ? 0 : T.spike * (0.72 + 0.56 * rnd()) * (S.small || 1) * Math.min(1.15, big);
      const len = Math.max(H * 0.25, H * (1.03 - 0.12 * u) * (0.7 + 0.3 * Math.pow(rnd(), 1.4)) * S.grow * (shoot && S.head ? 0.8 : 1));
      const sway = 0.5 * (rnd() - 0.5), bend = 0.5 + 0.35 * rnd(), kink = [rnd(), rnd(), rnd(), rnd(), rnd(), rnd(), rnd(), rnd()];
      const steps = B.n(7, 2), marks = [B.leaf.pos.length, B.pig.pos.length], from = [Math.cos(az) * r0, 0, Math.sin(az) * r0];
      let lean = T.lean * Math.pow(u, 0.7) * (0.6 + 0.55 * rnd()) * (S.up || 1), cp = null;
      for (let t = 0; t < 8; t++) {
        cp = [from];
        for (let j = 0; j < steps; j++) {
          const k = (j + 0.5) / steps, th = lean * (0.7 + bend * k) + (0.03 + 0.05 * S.grey) * (kink[j] - 0.5), a = az + sway * k;
          cp.push(_hdAdd(cp[j], _hdMul([Math.cos(a) * Math.sin(th), Math.cos(th), Math.sin(a) * Math.sin(th)], len / steps)));
        }
        const e = cp[steps];
        if (Math.hypot(e[0], e[2]) < W * 0.74) break;
        lean *= 0.86;
      }
      const neck = 1 - hl / len;                     // where the head begins
      if (!whole) {
        strip(B.pig, cp, _hdPerp(handDir(az, 1)), (k) => 0.0021 - 0.0008 * k, (k) => handLit(tone(k, v, warm), 0.2), 1.6);
        for (let j = 0; j < 4; j++) {
          const q = handAlong(cp, 0.25 + 0.16 * j), f = handRing(q.dir, az + j * 3.1 + rnd(), 0.3);
          handSliver(B.pig, q.at, f.t, _hdUnit(_hdCross(f.r, q.dir)), 0.09 * big, 0.0036, 0, handLit(tone(0.6, v, warm), 0.3), handLit(tone(0.6, v, warm), 0.3));
        }
        rein(B, marks, from, W * 0.78);
        continue;
      }
      handTube(B.pig, cp, (k) => (k < 0.72 ? 0.00062 - 0.00022 * k : 0.0004 - 0.00095 * (k - 0.72)), 3, (k) => handLit(tone(k, v, warm), 0.2));
      // Its blades, left and right by turns, standing up along it; one in seven is dead and has curled.
      const nl = T.leaves + (rnd() < 0.5 ? 1 : 0), spin = rnd() * 6.283, top = shoot ? 0.97 : Math.min(0.84, neck);
      for (let j = 0; j < nl; j++) {
        const k = 0.2 + (top - 0.2) * (j + 0.35 * (rnd() - 0.5)) / (nl - 1), q = handAlong(cp, k), last = shoot && j === nl - 1;
        const f = handRing(q.dir, spin + j * 3.1416 + 0.7 * (rnd() - 0.5), last ? 0.05 : 0.16 + 0.26 * rnd()), bl = (0.058 + 0.062 * rnd()) * big * (k > 0.7 ? 0.8 : 1);
        const at = _hdAdd(q.at, _hdMul(f.r, 0.0004));
        if (!last && rnd() < (S.grey ? 0.75 : S.gold >= 1 ? 0.3 : 0.15)) {
          const ax = _hdUnit(_hdAdd(_hdCross(f.t, f.r), _hdMul(q.dir, 0.9 * (rnd() - 0.5)))), dead = _hdMul(S.grey >= 1 ? C.grey : C.dead, 0.8 + 0.35 * rnd());
          strip(B.pig, curl(at, handRing(q.dir, spin + j * 3.1416, 0.3 + 0.5 * rnd()).t, ax, -(0.9 + 1.7 * rnd()), bl * 0.95, 6), _hdCross(f.n, f.t), (x) => 0.0013 * (1 - 0.6 * x), () => handLit(dead, 0.35), 2.2 * (rnd() - 0.5));
          continue;
        }
        const s = f.n[1] < 0 ? -1 : 1, arch = 0.12 + 0.4 * rnd(), end = _hdUnit(_hdAdd(f.t, _hdAdd(_hdMul(f.r, arch), [0, -0.5 * arch, 0]))), bv = v * (0.85 + 0.3 * rnd());
        const side = _hdMul(_hdUnit(_hdCross(f.n, f.t)), s), c = tone(k, bv, rnd());
        strip(part, handPath(at, f.t, end, bl, 3, 1.5), _hdTurn(side, f.t, 0.9 * (rnd() - 0.5)), (x) => T.wid * (x < 0.1 ? 0.75 : 1.12 - 0.62 * x),
              fresh ? (x) => { const t = handMix([1, 1, 1], C.tip, S.gold * 2 * x); return [bv * t[0], bv * t[1], bv * t[2]]; } : () => handLit(c, 0.4), 0.8 * (rnd() - 0.5));
      }
      if (shoot) { rein(B, marks, from, W * 0.78); continue; }
      const sp = [];
      for (let j = 0; j <= 6; j++) sp.push(handAlong(cp, neck + (1 - neck) * j / 6).at);
      cord(B, sp, hl, rnd);
      // One stem in four carries a second, small head from its highest leaf, close beside the first; in winter it stands off as a fork.
      if (rnd() < T.fork) {
        const q = handAlong(cp, Math.min(neck, 0.8) - 0.12 * rnd()), f = handRing(q.dir, spin, 0.07 + 0.22 * S.grey), l2 = len * (0.16 + 0.12 * rnd());
        const side = handPath(q.at, f.t, _hdUnit(_hdLerp(f.t, q.dir, 0.5)), l2, 4, 1), h2 = Math.min(l2 * 0.7, hl * 0.6), k2 = 1 - h2 / l2;
        handTube(B.pig, side, (k) => 0.00034 - 0.0002 * k, 3, (k) => handLit(tone(0.7, v, warm), 0.2));
        cord(B, [0, 1, 2, 3].map((j) => handAlong(side, k2 + (1 - k2) * j / 3).at), h2, rnd);
      }
      rein(B, marks, from, W * 0.78);
    }
    if (!whole) return;
    // Last year's blades about the foot: pale, narrow, arched over and curled.
    for (let i = 0; i < T.thatch; i++) {
      const az = i * 2.39996 + rnd(), r = foot * (0.35 + 0.8 * rnd()), d = handDir(az + 1.2 * (rnd() - 0.5), 0.25 + 0.95 * rnd()), v = 0.75 + 0.45 * rnd();
      const ax = _hdUnit(_hdAdd(_hdCross(d, [0, 1, 0]), [0, 1.3 * (rnd() - 0.5), 0])), c = _hdMul(C.thatch, v);
      strip(B.pig, curl([Math.cos(az) * r, 0.004 + 0.02 * rnd(), Math.sin(az) * r], d, ax, -(1 + 1.6 * rnd()), (0.05 + 0.08 * rnd()) * big, 6),
            _hdCross([0, 1, 0], d), (x) => 0.0016 * (1 - 0.55 * x), () => handLit(c, 0.3), 2 * (rnd() - 0.5));
    }
  }

  const KINDS = {
    // `foot`, how wide its foot is, and `lean`, how far off upright its outermost stems stand (radians); `shoots`, the share of its
    // stems with no head; `spike`, a head's length (m); `fork`, the share with a second; `wid`, a blade's width (m).
    'muhlenbergia cuspidata': {
      green: '#7c8449', build: brush, stages: YEAR, stage: year, foot: 0.15, lean: 0.92, stems: [172, 158, 64], shoots: 0.12, leaves: 4, spike: 0.076, fork: 0.25, thatch: 110, wid: 0.0019,
      col: { culm: '#7d8547', low: '#7d6650', h0: '#4a4333', h1: '#7b7752', h2: '#b3a981', anther: '#efe6bd', tip: '#ffc890', dead: '#cdbb9c', thatch: '#b9ab95',
             gold: '#cf8d52', straw: '#dcb079', lowgold: '#7d5a3c', seed: '#b39a66', husk: '#d6c093', grey: '#b5aaa2', lowgrey: '#857870', glume: '#cfc7b4' } },
  };
  HAND_MODELS['muhlenbergia cuspidata'] = G.model('muhlenbergia cuspidata', KINDS['muhlenbergia cuspidata']);
})();

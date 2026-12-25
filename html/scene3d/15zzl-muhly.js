// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── Plains muhly and white-grained mountain rice grass, made by hand (V4.88) ──
//
// Two grasses that are no kin of each other and stand on no shared body: a stiff fan of very many stems (`brush`), and a low
// broad-leaved plant of the forest floor (`tuft`). The owner has reviewed neither. The numbers are iNaturalist photo ids; what
// no photograph settles is called an estimate.
//
//   * **Plains muhly** (*Muhlenbergia cuspidata*): made by its number of stems, 172 here (168877979 shows 150 to 200), 0.5 mm thick, fanned
//     from a foot 15 to 20 cm through, their lower third bare and brown, thread-thin blades of 5 to 12 cm up the rest (61188703,
//     61188711), one in seven of them dead and curled. A head is a braided cord 5 to 8 cm long and 2 mm through at the end
//     of nearly every stem (4739025, 230580747), of narrow pointed spikelets of 3 mm pressed to the axis: olive-green, then
//     slate-brown on stems turned a dull orange (566937097); in winter a pale thread with pairs of empty papery husks
//     (636338292) on grey-tan stems that still stand (168877979).
//     The round yellow balls on some stems in 636338292, 251772091, 255840827, 4739025 and 382744742 look like galls,
//     which an insect or a fungus makes, and are not modelled.
//   * **White-grained mountain rice grass** (*Oryzopsis asperifolia*): some 45 dark, stiff blades, 5 to 9 mm wide and up to 35 cm long,
//     lie out all round and arch to the ground, twisted at the foot so that the grey under side is up (373036942, 504627064),
//     some with a withered tip behind a rust-coloured line; they stay green through the winter (561263245). Seven thin culms lean
//     among them, bare but for small pale joints. A head is 5 to 7 cm of plump, closed, yellow-green eggs, 6 to 6.5 mm by 2,
//     left and right by turns, each papery white at its tip with a hair of a bristle (510628884, 661916992, 664712004); ripe, the
//     husks spread and stand empty (561256051, 516044841).
//
// Estimates: the muhly's spring; how many young shoots the rice grass has in May, and both plants' stems in the depth of winter.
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
    seed:   { head: 1, grow: 1, open: 0.45, gold: 1, grey: 0, shed: 0.03, anth: 0 },
    dry:    { head: 1, grow: 1, open: 0.8, gold: 1, grey: 0.45, shed: 0.4, anth: 0 },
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
      const f = x / hl, q = handAlong(sp, f), br = handRing(q.dir, spin + j * 2.8 + 0.8 * (rnd() - 0.5), 0.06 + 0.05 * S.open);
      const bl = (0.0088 - 0.0056 * f) * (0.8 + 0.4 * rnd()), ns = Math.max(2, Math.round(5.4 - 3.4 * f + rnd() - 0.5));
      for (let s = 0; s < ns; s++) {
        const at = _hdAdd(_hdAdd(q.at, _hdMul(br.r, 0.0003)), _hdMul(br.t, bl * s / ns));
        const g = handRing(br.t, (s % 2 ? 1 : -1) * 1.1 + j + 0.9 * (rnd() - 0.5), 0.05 + (0.08 + 0.16 * S.open) * rnd());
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
        spindle(part, at, g.t, n, 0.0031 * (0.86 + 0.3 * rnd()), 0.00082, handLit(_hdMul(pale, v), 0.4), handLit(_hdMul(handMix(body, pale, 0.4), v), 0.45),
                handLit(_hdMul(body, v), 0.3), handLit(_hdMul(handMix(body, C.h0, 0.4), v), 0.3));
      }
      // Its anthers: here and there a tuft of a few, cream.
      if (rnd() < 0.17 * S.anth) {
        const at = _hdAdd(q.at, _hdMul(br.t, bl * 0.8));
        for (let i = 0; i < 4; i++) {
          const w = handRing(q.dir, spin + j * 2.8 + 1.6 * (rnd() - 0.5), 0.7 + 1.1 * rnd());
          handKite(part, _hdAdd(at, _hdMul(w.t, 0.0005)), w.t, _hdUnit(_hdCross(w.t, q.dir)), 0.0015, 0.00038, 0.6, handLit(C.anther, 0.6), handLit(C.anther, 0.6));
        }
      }
      x += (0.0076 - 0.0046 * f) * (j === 1 ? 1.5 : 1) * (0.85 + 0.3 * rnd());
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
          cp.push(_hdAdd(cp[j], _hdMul(_hdUnit([Math.cos(a) * Math.sin(th) + 0.22 * k, Math.cos(th), Math.sin(a) * Math.sin(th) + 0.12 * k]), len / steps)));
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
      const az = i * 2.39996 + rnd(), r = foot * (0.3 + 0.65 * rnd()), d = handDir(az + 2.4 * (rnd() - 0.5), 0.75 + 0.6 * rnd()), v = 0.75 + 0.45 * rnd();
      const ax = _hdUnit(_hdAdd(_hdCross(d, [0, 1, 0]), [0, 1.3 * (rnd() - 0.5), 0])), c = _hdMul(C.thatch, v);
      strip(B.pig, curl([Math.cos(az) * r, 0.004 + 0.02 * rnd(), Math.sin(az) * r], d, ax, -(0.4 + 1.3 * rnd()), (0.05 + 0.07 * rnd()) * big, 6),
            _hdCross([0, 1, 0], d), (x) => 0.0016 * (1 - 0.55 * x), () => handLit(c, 0.3), 2 * (rnd() - 0.5));
    }
  }

  // ── White-grained Mountain Rice Grass ──────────────────────────────────────

  // How far `x` has gone from `a` to `b`, 0 to 1, starting and ending gently.
  const ease = (a, b, x) => { const t = Math.max(0, Math.min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

  // Its year. `old`, the share of last year's blades still lying about it, and `young`, how long this spring's are (m); `fresh`, how bright those
  // are still, and `stand`, how upright; `flat`, how far the snow has pressed everything down. Its culms: `stems`, the share of them there, `grow`,
  // `lie`, how much further they lean, `nod`; their eggs: `anth`, `ripe`, `gone`, the share fallen, `lost`, the share of what they leave gone too.
  const RICE = {
    leaf:   { old: 1, young: 0 },
    bud:    { old: 1, young: 0.05, fresh: 1, stand: 1, head: 1, stems: 1, grow: 0.3, lie: 0, nod: 0.1, anth: 0, ripe: 0, gone: 0, lost: 0, tan: 0 },
    flower: { old: 0.92, young: 0.125, fresh: 1, stand: 1, head: 1, stems: 1, grow: 1, lie: 0, nod: 0.12, anth: 1, ripe: 0, gone: 0, lost: 0, tan: 0 },
    late:   { old: 0.8, young: 0.21, fresh: 0.6, stand: 0.8, head: 1, stems: 1, grow: 1, lie: 0.05, nod: 0.2, anth: 0.12, ripe: 0.25, gone: 0, lost: 0, tan: 0 },
    seed:   { old: 0.6, young: 0.29, fresh: 0.15, stand: 0.45, head: 1, stems: 1, grow: 1, lie: 0.12, nod: 0.35, anth: 0, ripe: 0.8, gone: 0.72, lost: 0, tan: 0 },
    shed:   { old: 0.5, young: 0.31, fresh: 0, stand: 0.2, head: 1, stems: 0.9, grow: 1, lie: 0.2, nod: 0.45, anth: 0, ripe: 1, gone: 0.9, lost: 0.12, tan: 0.3 },
    dry:    { old: 0.5, young: 0.31, fresh: 0, stand: 0.3, flat: 0.1, head: 1, stems: 0.7, grow: 0.97, lie: 0.26, nod: 0.5, anth: 0, ripe: 1, gone: 1, lost: 0.35, tan: 1 },
  };
  // Its grain is ripe the month after its last in flower and most of it has fallen by the next.
  function riceYear(p, month) {
    const s = G.stage(p, month);
    return s === 'seed' && handPhase(month, p.bloom_start || 5, p.bloom_end || 6) > 2.5 ? 'shed' : s;
  }

  // Across a blade: [where, how light]. Its fine ribs, the paler line down its middle, its darker edges. And its outline.
  const ACROSS = [[-1, 0.88], [-0.78, 1.07], [-0.56, 0.95], [-0.34, 1.07], [-0.11, 0.95], [0, 1.3], [0.11, 0.95], [0.34, 1.07], [0.56, 0.95], [0.78, 1.07], [1, 0.88]];
  const BLADE = handOutline(0.4, 0.32, 0.86, 1.3);

  // One blade from `o`: up out of its sheath, then at `g.el` round `g.az`, arching over until it points `g.fall` under the level at its tip, and
  // drifting `g.drift` to one side; where it meets the ground it lies along it. `g.turn`: a half turn about itself close above its foot,
  // which leaves its under side up. `g.top`, `g.under`: its two faces. `g.wither`: from there on it is dead. `g.kink`: how sharply it is folded over.
  function blade(B, o, g, lim) {
    const rows = B.n(g.rows || 18, 5), U = B.whole() ? g.few ? [ACROSS[0], ACROSS[3], ACROSS[5], ACROSS[7], ACROSS[10]] : ACROSS : [[-1, 1], [1, 1]], part = B.pig, base = part.pos.length / 3, C = G.colours();
    let pts, ks, len = g.len;
    for (let t = 0; t < 12; t++, len *= 0.94) {
      pts = [o]; ks = [0];
      for (let i = 1; i <= rows; i++) {
        const k = Math.pow(i / rows, 1.45), m = (k + ks[i - 1]) / 2, ds = len * (k - ks[i - 1]), q = pts[i - 1], bent = g.kink ? ease(0.3, 0.55, m) : 0;
        const e = _hdLerp([1.32, 0, 0], [g.el - (g.el + g.fall) * Math.pow(m, g.late), 0, 0], ease(0, 0.13, m))[0] - 0.7 * bent, a = g.az + g.drift * m * m + bent * (g.kink || 0);
        const y = q[1] + Math.sin(e) * ds, low = y < g.floor, h = (low ? 1 : Math.cos(e)) * ds;
        pts.push([q[0] + Math.cos(a) * h, Math.max(g.floor, y), q[2] + Math.sin(a) * h]); ks.push(k);
      }
      if (Math.hypot(pts[rows][0], pts[rows][2]) < lim) break;
    }
    const cc = Math.cos(g.cup), sc = Math.sin(g.cup);
    for (let i = 0; i <= rows; i++) {
      const k = ks[i], tg = _hdUnit(_hdSub(pts[Math.min(rows, i + 1)], pts[Math.max(0, i - 1)])), s0 = _hdUnit(_hdCross([0, 1, 0], tg)), u0 = _hdCross(tg, s0);
      const r = g.turn * ease(0.03, 0.24, k) + g.sway * k, s = _hdAdd(_hdMul(s0, Math.cos(r)), _hdMul(u0, Math.sin(r))), up = _hdSub(_hdMul(u0, Math.cos(r)), _hdMul(s0, Math.sin(r)));
      const w = g.wid / 2 * BLADE(k), dead = g.wither ? ease(g.wither - 0.03, g.wither + 0.03, k) : 0, rust = g.wither ? Math.max(0, 1 - Math.abs(k - g.wither) / 0.045) : 0;
      const foot = 1 - ease(0.02, 0.14, k);
      for (const [x, lit] of U) {
        const v = g.v * lit, grey = g.streak ? 0.45 + 0.45 * Math.sin(x * 11 + k * 6) * Math.sin(k * 17 + x * 5) : 0;
        const say = (c) => handLit(_hdMul(handMix(handMix(handMix(handMix(c, C.sheath, 0.7 * foot), C.thatch, grey), C.tan, dead), C.rust, 0.75 * rust), v), 0.4);
        const at = _hdAdd(pts[i], _hdAdd(_hdMul(s, w * x * cc), _hdMul(up, w * Math.abs(x) * sc)));
        _hdVert(part, [at[0], Math.max(0.002, at[1]), at[2]], say(g.top), 9, 0, say(g.under));
      }
    }
    const m = U.length;
    for (let i = 0; i < rows; i++) for (let j = 0; j < m - 1; j++) { const a = base + i * m + j, e = a + m; part.idx.push(a, e, a + 1, a + 1, e, e + 1); }
  }

  // An egg's outline: [how far along, how wide]. A narrow foot, widest a third of the way up, drawn out to a point.
  const EGG = [[0, 0.26], [0.07, 0.52], [0.18, 0.83], [0.31, 1], [0.45, 0.95], [0.6, 0.76], [0.76, 0.48], [0.9, 0.21], [1, 0.05]];

  // One spikelet closed on its grain, from `o` along `d`, its belly to `n`: smooth, ribbed as faintly as it is, two seams where one scale lies over
  // the other, and its top quarter papery white, on some flushed mauve.
  function egg(B, o, d, n, len, rad, rnd) {
    const C = G.colours(), S = G.S, m = 10, part = B.pig, base = part.pos.length / 3, w = _hdCross(d, n), seam = Math.floor(rnd() * m), warm = rnd();
    const body = handMix(handMix(C.h0, C.h1, rnd()), C.seed, S.ripe * (0.6 + 0.4 * rnd())), v0 = 0.88 + 0.24 * rnd(), slant = 6.283 * rnd(), flush = warm < 0.35 ? 0.55 : warm < 0.6 ? 0.2 : 0;
    const paper = handMix(C.paper, C.husk, S.ripe);
    for (const [k, r] of EGG) {
      const c = _hdAdd(o, _hdAdd(_hdMul(d, len * k), _hdMul(n, rad * 0.3 * Math.sin(3.1416 * k))));
      for (let j = 0; j < m; j++) {
        const a = j / m * 6.2832, x = Math.cos(a) * r * rad, y = Math.sin(a) * r * rad, near = (j - seam + m) % m, edge = near === 0 || near === 4 ? 0.3 * ease(0.3, 0.65, k) : 0;
        const tip = ease(0.68 + 0.08 * Math.cos(a - slant) - 0.1 * S.ripe, 0.95, k), blush = flush * Math.max(0, 1 - Math.abs(k - 0.77) / 0.15);
        const c0 = _hdMul(body, v0 * (j % 2 ? 0.84 : 1.07) * (0.86 + 0.2 * ease(0, 0.3, k)));
        _hdVert(part, _hdAdd(c, _hdAdd(_hdMul(n, x), _hdMul(w, y))), handLit(handMix(handMix(c0, paper, Math.max(tip * 0.85, edge)), C.mauve, blush), 0.55), 9, 0);
      }
    }
    for (let i = 0; i < EGG.length - 1; i++) for (let j = 0; j < m; j++) {
      const a = base + i * m + j, b = base + i * m + (j + 1) % m;
      part.idx.push(a, b, a + m, b, b + m, a + m);
    }
    // The two scales' own tips, a little apart, torn and papery.
    const end = _hdAdd(o, _hdMul(d, len * 0.86));
    for (let i = 0; i < 2; i++) {
      const g = handRing(d, slant + i * 3 + rnd(), 0.12 + 0.3 * rnd() * (1 + S.ripe));
      handKite(part, end, g.t, _hdUnit(_hdCross(g.t, g.r)), 0.0013 + 0.0006 * rnd() + 0.0008 * S.ripe, 0.0005 + 0.0003 * S.ripe, 0.35, handLit(paper, 0.6), handLit(paper, 0.6));
    }
  }

  // What hangs out of an open spikelet at `at`: pale yellow anthers on hair-fine threads, and its two short feathery stigmas.
  function dust(B, at, d, rnd) {
    const C = G.colours(), S = G.S, part = B.pig, n = rnd() < S.anth * 0.45 ? 1 + Math.floor(rnd() * 1.6) : 0;
    for (let i = 0; i < n; i++) {
      const g = handRing(d, rnd() * 6.283, 0.5 + 1.3 * rnd()), l = 0.0026 + 0.0009 * rnd(), a = _hdAdd(at, _hdMul(g.t, 0.0004 + 0.0009 * rnd())), v = 0.88 + 0.2 * rnd();
      const pts = handPath(a, g.t, _hdUnit(_hdAdd(_hdMul(g.r, 0.6 * (rnd() - 0.3)), [0, -1.1 * rnd(), 0])), l, 3, 1);
      handTube(part, pts, (k) => 0.00019 * (0.75 + Math.sin(3.1416 * k) * 0.4), 3, handLit(_hdMul(C.anther, v), 0.5), 1);
    }
    for (let i = 0; i < 2 * S.anth; i++) {
      if (rnd() < 0.7) continue;
      const g = handRing(d, rnd() * 6.283, 0.4 + 0.5 * rnd()), pts = handPath(at, g.t, _hdUnit(_hdAdd(g.r, _hdMul(d, 0.5 - rnd()))), 0.0028 + 0.0012 * rnd(), 4, 1);
      strip(part, pts, _hdUnit(_hdCross(g.t, g.r)), (k) => 0.0005 * (0.6 + 0.8 * Math.sin(3.1416 * Math.min(1, k + 0.15))), () => handLit(C.stigma, 0.6), 1.2);
    }
  }

  // What is left when the grain has dropped: its two scales, narrow papery boats with a green rib, standing apart as a V from `o` about `t`.
  function vee(B, o, t, r, rnd) {
    const C = G.colours(), S = G.S, wide = 0.25 + 0.25 * rnd(), off = 0.08 + 0.2 * rnd(), v = 0.88 + 0.24 * rnd();
    for (let e = -1; e <= 1; e += 2) {
      if (rnd() < 0.22 * S.lie * 5) continue;                                                       // (one of the two is often gone as well)
      const a = off + e * wide, d = _hdAdd(_hdMul(t, Math.cos(a)), _hdMul(r, Math.sin(a))), into = _hdMul(_hdSub(_hdMul(r, Math.cos(a)), _hdMul(t, Math.sin(a))), -e);
      handSheet(B.pig, o, d, into, { len: 0.0068 + 0.0012 * rnd(), wid: 0.00118, rows: 5, cols: 2, cup: 1.1, bend: [0, -0.06], profile: handOutline(0.36, 0.4, 1.15, 0.8),
        col: (x, u) => handLit(_hdMul(handMix(handMix(C.glume, C.rib, u ? 0.12 : 0.7 * (1 - x)), C.dry, 0.45 * S.tan), v), 0.5) });
    }
  }

  // A head, the last `hl` metres of the culm's line `cp` (from `neck` of the way along it): eight to sixteen spikelets, one to the left and one to the right by turns, each
  // on a short stalk that thickens to its top, the axis winding between them. The lowest stand on longer stalks; the last ends the head alone.
  function string(B, cp, neck, hl, eggs, rnd) {
    const S = G.S, T = G.T, C = G.colours(), part = B.pig, n = Math.max(2, Math.round(eggs)), spin = rnd() * 6.283, turn = 1.8 * (rnd() - 0.5);
    const at = (x) => handAlong(cp, neck + (1 - neck) * Math.max(0, x)), size = S.grow < 0.6 ? 0.72 : 1, room = 1 - T.egg * size * 0.96 / hl, green = handMix(handMix(C.axis, C.old, 0.7 * S.ripe), C.dry, S.tan);
    const line = [at(0).at];
    for (let j = 0; j < n; j++) {
      const f = room * Math.pow(j / (n - 1), 0.95), p = at(f), last = j === n - 1, v = 0.9 + 0.2 * rnd();
      const g = handRing(p.dir, spin + (j % 2 ? 1.15 : -1.15) + turn * f + 0.6 * (rnd() - 0.5), last ? 0.03 : 0.04 + 0.1 * rnd() + S.ripe * (0.12 + 0.5 * rnd()));
      const len = T.egg * size * (0.93 + 0.14 * rnd()), rad = T.fat / 2 * size * (0.93 + 0.14 * rnd()) * (1 + 0.1 * S.ripe), o = _hdAdd(p.at, _hdMul(g.r, last ? 0 : 0.0007));
      line.push(_hdSub(p.at, _hdMul(g.r, last ? 0 : 0.00028)));
      if (!last) line.push(at(f + room * 0.5 / (n - 1)).at);
      const from = at(f - (last ? 0.002 : j < 3 ? 0.007 + 0.006 * rnd() : 0.0025 + 0.002 * rnd()) / hl);
      handTube(part, [from.at, _hdAdd(_hdLerp(from.at, o, 0.55), _hdMul(g.r, 0.0003)), o], (k) => 0.00015 + 0.0002 * k * k, 3, (k) => handLit(_hdMul(handMix(green, C.paper, k > 0.9 ? 0.5 : 0), v), 0.3));
      if (rnd() < S.gone * (0.45 + 1.1 * f)) {
        if (rnd() >= S.lost) vee(B, o, g.t, g.r, rnd);
        continue;
      }
      egg(B, o, g.t, g.r, len, rad, rnd);
      const tip = _hdAdd(o, _hdMul(g.t, len * 0.93)), sway = 0.02 + 0.22 * rnd(), out = _hdUnit(_hdAdd(g.t, _hdMul(g.r, sway)));
      strip(part, handPath(tip, g.t, _hdUnit(_hdAdd(out, _hdMul(handRing(p.dir, rnd() * 6.283, 1).r, 0.2))), (last ? 0.011 : 0.0062 + 0.0036 * rnd()) * size, 4, 1), _hdPerp(out), () => 0.00017, () => handLit(C.awn, 0.3), 1.4);
      if (S.anth) dust(B, _hdAdd(o, _hdMul(g.t, len * 0.86)), g.t, rnd);
    }
    handTube(part, line, (k) => T.thick * (0.62 - 0.36 * k), 3, handLit(green, 0.25));
  }

  // The whole plant: some forty-five broad blades lying out all round it and arched to the ground, this spring's upright in the middle,
  // and over them a few slender culms, all but leafless, each ending in a string of eggs.
  function tuft(B, o) {
    const T = G.T, S = G.S, C = G.colours(), rnd = o.rnd, H = o.H, W = o.W, whole = B.whole(), foot = W * T.foot, big = W / 0.45, lim = W * 0.755, flat = S.flat || 0;
    const some = (n) => { const q = []; for (let i = 0; i < n; i++) q.push(rnd()); return q; };          // (drawn whether used or not: a blade is where it was last month)
    // Its shoots: where each comes up.
    const feet = [];
    for (let i = 0; i < 9; i++) { const a = i * 2.39996 + 0.6 * rnd(), r = foot * Math.sqrt((i + 0.4) / 9); feet.push([Math.cos(a) * r, 0.002, Math.sin(a) * r, a]); }
    const n = B.n(o.v ? T.blades[1] : T.blades[0], T.blades[2]);
    for (let i = 0; i < n; i++) {
      const q = some(14), f = feet[(i * 4) % 9], az = f[3] + 1.7 * (q[0] - 0.5) + (q[13] < 0.2 ? 3.1416 : 0), spring = (i * 7) % n >= Math.round(n * S.old);
      if (spring && !S.head) continue;
      const wide = (0.0066 + 0.0024 * q[4]) * (spring ? 0.36 + 0.58 * Math.min(1, S.young / 0.29) : 1), high = spring ? S.stand : 0, v = 0.82 + 0.36 * q[11], spent = !spring && q[13] > 0.86;
      const g = { az: az, len: (spring ? S.young * (0.85 + 0.3 * q[1]) : 0.2 + 0.165 * Math.pow(q[1], 0.75)) * big, wid: wide, el: (q[2] < 0.35 ? 0.76 + 0.8 * q[2] : 0.16 + 0.66 * q[2]) * (1 - 0.6 * flat) + 0.4 * high, fall: 0.2 + 0.5 * q[3], late: 0.7 + 0.6 * q[5],
                  drift: 2.3 * (q[6] - 0.5), turn: (q[7] < 0.5 ? 1 : -1) * (2.9 + 0.5 * q[8]), sway: 0.6 * (q[9] - 0.5), cup: 0.17, floor: 0.005 + 0.012 * q[12], v: v,
                  wither: !spring && q[10] < 0.14 ? 0.7 + q[10] : 0, top: spent ? C.dead : C.grey, under: spent ? C.dead : C.blade };
      if (spring) { const y = S.fresh * 0.8; g.top = handMix(C.grey, C.young, y); g.under = handMix(C.blade, C.young, y); }
      blade(B, f, g, lim);
    }
    // This spring's shoots: narrow, folded, bright, upright in the middle of it all, until they are blades like the others.
    const m = S.head && S.young < 0.25 ? B.n(T.shoots, 3) : 0;
    for (let i = 0; i < m; i++) {
      const q = some(8), f = feet[(i * 5 + 2) % 9], y = 0.9 * S.fresh, len = S.young * (0.7 + 0.6 * q[0]) * big;
      blade(B, _hdAdd(f, [0.006 * (q[1] - 0.5), 0, 0.006 * (q[2] - 0.5)]), { az: i * 2.39996 + 2 * q[3], len: len, wid: 0.0036 + 0.0014 * q[4], el: 1.2 + 0.25 * q[5], fall: -0.75 + 0.4 * q[6], late: 1.5, drift: q[7] - 0.5,
        turn: 0.8 * (q[1] - 0.5), sway: q[2] - 0.5, cup: 0.75, floor: 0.005, v: 0.86 + 0.28 * q[3], top: handMix(C.grey, C.young, y), under: handMix(C.blade, C.young, y), rows: 12, few: 1 }, lim);
    }
    if (whole) {
      for (const f of feet) {
        const l = 0.012 + 0.016 * rnd(), a = rnd() * 6.283;
        handTube(B.pig, handPath([f[0], 0, f[2]], [0, 1, 0], [0.3 * Math.cos(a), 1, 0.3 * Math.sin(a)], l, 2, 1), (k) => 0.0018 * (1 - 0.7 * k), 5, (k) => handLit(handMix(C.low, C.sheath, k * 1.3), 0.25), 2);
      }
      for (let i = 0; i < T.thatch; i++) {
        const f = feet[i % 9], a = rnd() * 6.283, d = handDir(a, 0.15 + 0.9 * rnd()), v = 0.75 + 0.45 * rnd(), ax = _hdUnit(_hdAdd(_hdCross(d, [0, 1, 0]), [0, 1.2 * (rnd() - 0.5), 0]));
        strip(B.pig, curl([f[0], 0.003 + 0.012 * rnd(), f[2]], d, ax, -(0.7 + 1.5 * rnd()), 0.025 + 0.045 * rnd(), 6), _hdCross([0, 1, 0], d), (x) => 0.0026 * (1 - 0.6 * x), () => handLit(_hdMul(C.thatch, v), 0.3), 1.6 * (rnd() - 0.5));
      }
    }
    if (!S.head) return;
    // Its culms, from nearly upright to leaning well out.
    const stems = B.n(o.v ? T.culms[1] : T.culms[0], T.culms[2]);
    for (let i = 0; i < stems; i++) {
      const q = some(12), u = (i + 0.5) / stems;
      if (q[11] > S.stems) continue;
      const az = 1.1 + i * 2.39996 + 0.9 * (q[0] - 0.5), len = Math.max(H * 0.16, H * (i ? 0.6 + 0.37 * q[1] : 0.97) * S.grow), steps = B.n(18, 4), from = feet[(i * 2 + 1) % 9];
      const hl = Math.min(len * 0.45, T.spike * (0.82 + 0.38 * q[8]) * (S.grow < 0.6 ? 0.6 : 1)), neck = 1 - hl / len, marks = [B.leaf.pos.length, B.pig.pos.length];
      let lean = 0.07 + 0.58 * Math.pow(u, 1.15) * (0.65 + 0.6 * q[2]) + S.lie * (0.5 + 1.1 * q[3]), cp = null;
      for (let t = 0; t < 10; t++, lean *= 0.9) {
        cp = [from];
        for (let j = 0; j < steps; j++) {
          const k = (j + 0.5) / steps, th = lean * (0.55 + 0.7 * k) + (k > 0.25 ? 0.2 * (q[4] - 0.5) : 0) + (k > 0.52 ? 0.18 * (q[5] - 0.5) : 0) + S.nod * (0.4 + 1.2 * q[6]) * ease(0.55, 1, k), a = az + 0.6 * (q[7] - 0.5) * k;
          const e = _hdAdd(cp[j], _hdMul([Math.cos(a) * Math.sin(th), Math.cos(th), Math.sin(a) * Math.sin(th)], len / steps));
          cp.push([e[0], Math.max(0.004, e[1]), e[2]]);
        }
        const e = cp[steps];
        if (Math.hypot(e[0], e[2]) < W * 0.73) break;
      }
      const skin = handMix(handMix(C.culm, C.old, 0.75 * S.ripe), C.dry, S.tan), v = 0.88 + 0.24 * q[9];
      if (!whole) {
        const stalk = [0, 0.33, 0.66, 1].map((x) => handAlong(cp, neck * x).at);
        handTube(B.pig, stalk, T.thick * 1.2, 3, handLit(_hdMul(skin, v), 0.2));
        handTube(B.pig, [0, 0.3, 0.65, 1].map((x) => handAlong(cp, neck + (1 - neck) * x).at), (k) => 0.0019 * (S.gone > 0.8 ? 0.5 : 1) * (1 - 0.75 * k), 4, handLit(_hdMul(S.gone > 0.8 ? C.glume : C.h1, v), 0.3), 1);
        rein(B, marks, from, W * 0.78);
        continue;
      }
      const stalk = [];
      for (let j = 0; j <= 13; j++) stalk.push(handAlong(cp, neck * j / 13).at);
      handTube(B.pig, stalk, (k) => T.thick * (1 - 0.25 * k), 6, (k) => handLit(_hdMul(handMix(C.low, skin, k * 5), v), 0.22));
      // Two sheaths, each from a joint up to a pale swollen mouth with a papery rim, and the stub of a blade there.
      for (let j = 0; j < 2 && S.grow > 0.6; j++) {
        const a = (j ? 0.5 : 0.2) + 0.08 * q[4 + j], b = a + 0.14 + 0.08 * q[2 + j], L = len, mm = 0.001 / L, up = [a - mm, a + mm, a + 5 * mm, b - 5 * mm, b - 1.6 * mm, b, b + 0.9 * mm], out = [0.9, 1.75, 1.36, 1.3, 1.75, 1.6, 1];
        const wrap = _hdMul(handMix(skin, C.axis, 0.35), v), pale = _hdMul(handMix(C.joint, C.dry, S.tan), v), rim = handLit(_hdMul(C.paper, 0.72), 0.4), is = (k) => Math.round(k * 6);
        handTube(B.pig, up.map((x) => handAlong(cp, x).at), (k) => T.thick * (1 - 0.25 * up[is(k)]) * out[is(k)], 6, (k) => (is(k) >= 5 ? rim : handLit(is(k) === 1 || is(k) === 4 ? pale : wrap, 0.25)));
        const p = handAlong(cp, b), g = handRing(p.dir, q[6 + j] * 6.283, 0.2 + 0.35 * q[3 + j]);
        handSheet(B.pig, _hdAdd(p.at, _hdMul(g.r, T.thick)), g.t, g.n, { len: 0.005 + 0.007 * q[8 + j], wid: 0.0014, rows: 3, cols: 2, cup: 0.9, profile: handOutline(0.2, 0.7, 0.9, 1), col: () => handLit(wrap, 0.35) });
      }
      const eggs = Math.max(T.eggs[0], Math.min(T.eggs[1], hl / T.pace + 2.4 * (q[10] - 0.5)));
      string(B, cp, neck, hl, eggs, rnd);
      // On one in three a small second branch from the head's foot, of two or three more.
      if (q[9] < 0.34 && S.grow > 0.6) {
        const p = handAlong(cp, neck - 0.006 / len), g = handRing(p.dir, q[3] * 6.283, 0.2), l = 0.021 + 0.008 * q[5];
        const side = handPath(p.at, g.t, _hdUnit(_hdAdd(p.dir, _hdMul(g.r, 0.08))), l, 5, 1);
        handTube(B.pig, side.slice(0, 4), 0.00028, 4, handLit(_hdMul(handMix(C.axis, C.dry, S.tan), v), 0.25));
        string(B, side, 0.45, l * 0.55, 2.4 + q[5], rnd);
      }
      rein(B, marks, from, W * 0.78);
    }
  }

  const KINDS = {
    // `foot`, how wide its foot is, and `lean`, how far off upright its outermost stems stand (radians); `shoots`, the share of its
    // stems with no head; `spike`, a head's length (m); `fork`, the share with a second; `wid`, a blade's width (m).
    'muhlenbergia cuspidata': {
      green: '#7c8449', build: brush, stages: YEAR, stage: year, foot: 0.15, lean: 0.92, stems: [172, 158, 64], shoots: 0.12, leaves: 7, spike: 0.07, fork: 0.25, thatch: 130, wid: 0.0011,
      col: { culm: '#7d8547', low: '#7d6650', h0: '#4a4333', h1: '#7b7752', h2: '#b3a981', anther: '#d9d3a8', tip: '#ffc890', dead: '#cdbb9c', thatch: '#b9ab95',
             gold: '#bb8557', straw: '#d2ab7c', lowgold: '#7d5b40', seed: '#54443d', husk: '#94806f', grey: '#b5aaa2', lowgrey: '#857870', glume: '#cfc7b4' } },
    // `blades` and `culms`: whole, the other variant, light; `shoots`, this spring's; `spike`, a head's length, `eggs`, the fewest and most
    // spikelets on one, `egg` and `fat`, how long and how wide each is; `thick`, a culm's radius (m).
    'oryzopsis asperifolia': {
      green: '#4c6b3a', build: tuft, stages: RICE, stage: riceYear, say: { rises: {} }, foot: 0.09, blades: [45, 42, 24], shoots: 10, thatch: 16, culms: [7, 6, 5],
      spike: 0.061, eggs: [8, 16], pace: 0.0042, egg: 0.0076, fat: 0.0021, thick: 0.0006,
      col: { blade: '#566c48', grey: '#74866b', young: '#7f9c30', sheath: '#94985f', low: '#857350', tan: '#a98c62', rust: '#a5622c', dead: '#b7a588', thatch: '#8f7d5f',
             culm: '#86993a', old: '#4c6834', dry: '#a18c63', axis: '#7ba046', joint: '#aeb56a', h0: '#aad628', h1: '#8ec22a', seed: '#96a84a', paper: '#dbe5bb', husk: '#c8a987', mauve: '#a79bb4',
             anther: '#dcd470', stigma: '#c6d195', awn: '#8f9747', glume: '#d3ddc4', rib: '#8aa273' } },
  };
  HAND_MODELS['muhlenbergia cuspidata'] = G.model('muhlenbergia cuspidata', KINDS['muhlenbergia cuspidata']);
  HAND_MODELS['oryzopsis asperifolia'] = G.model('oryzopsis asperifolia', KINDS['oryzopsis asperifolia']);
})();

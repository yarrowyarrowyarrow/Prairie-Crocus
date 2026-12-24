// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//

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

  // One seed sac from `o` along `d`, its back to `n`: what is seen of it in a full spike, which is its outer end and its back. Rings
  // of three corners (one on its back, two low on its sides) at `rings` [how far along, how wide], and the two teeth of its beak.
  // `paint`: a colour for each ring's sides and for its back, and the teeth's.
  function sac(B, o, d, n, len, wid, q, paint) {
    const part = B.pig, s = _hdCross(n, d), at = part.pos.length / 3, h = wid / 2, R = q.rings;
    let m = o;
    for (let i = 0; i < R.length; i++) {
      const k = R[i][0], w = R[i][1] * h, x = Math.max(0, k - 0.4), side = paint[2 * i];
      m = add(o, add(mul(d, len * k), mul(n, -q.bow * len * x * x)));
      const low = add(m, mul(n, -0.62 * w));
      _hdVert(part, add(low, mul(s, -0.95 * w)), side, 9, 0);
      _hdVert(part, add(m, mul(n, w)), paint[2 * i + 1], 9, 0);
      _hdVert(part, add(low, mul(s, 0.95 * w)), side, 9, 0);
    }
    for (let i = 0; i < R.length - 1; i++) {
      const a = at + 3 * i;
      part.idx.push(a, a + 3, a + 1, a + 1, a + 3, a + 4, a + 1, a + 4, a + 2, a + 2, a + 4, a + 5);
    }
    const last = R.length - 1, a = at + 3 * last, end = add(o, add(mul(d, len), mul(n, -q.bow * len * 0.36))), tooth = paint[2 * last + 2];
    for (const e of [-1, 1]) _hdVert(part, add(end, mul(s, e * q.gape)), tooth, 9, 0);
    part.idx.push(a, a + 3, a + 1, a + 1, a + 4, a + 2);
  }

  // A spike of seed sacs along `line`, its foot first: `ranks` columns of them, every other column half a step on.
  function brush(B, line, n, q, S, C, r) {
    const rl = rail(line, 2 * n), up = [0, 1, 0], L = q.len * S.size, W = q.wid * S.size * S.fat, core = [];
    for (let i = 0; i <= 8; i++) {
      const v = i / 8, f = rl[Math.round(v * 2 * n)], full = v < 1 - S.shed ? 1 : 0;
      core.push([f.p, q.axis + full * L * 0.3 * Math.sin(read(q.stand, v)) * soft(Math.min(v, 1 - S.shed - v) * 9)]);
    }
    handTube(B.pig, core.map((c) => c[0]), (k) => core[Math.round(k * 8)][1], 6, lit(C.crack, 0.2), 1);
    for (let c = 0; c < q.ranks; c++) {
      for (let i = 0; i < n; i++) {
        const j = 2 * i + (c % 2), v = (j + 0.5) / (2 * n), f = rl[j];
        const bare = v > 1 - S.shed, x = r();
        if (bare ? x < 0.88 : x < S.gaps) continue;
        const az = c / q.ranks * TAU + q.wind * v + 0.12 * (r() - 0.5), a = read(q.stand, v) * S.stand + 0.2 * (r() - 0.5);
        const out = add(mul(f.u, Math.cos(az)), mul(f.w, Math.sin(az))), d = add(mul(f.t, Math.cos(a)), mul(out, Math.sin(a)));
        const back = add(mul(up, 1 - Math.abs(d[1])), mul(out, 0.05 + Math.abs(d[1]))), nn = unit(sub(back, mul(d, _hdDot(back, d))));
        const g = 0.86 + 0.28 * r(), end = v > 0.92 ? 1 - 2.4 * (v - 0.92) : 1, old = bare ? 1 : Math.max(0, S.rust + S.streak * (r() - 0.6));
        const body = mix(mix(C.sac, C.gold, S.ripe), C.rust, old), neck = mix(mix(C.neck, C.gold2, S.ripe), C.rust2, old), crack = mix(C.crack, C.crack2, Math.max(S.ripe * 0.6, old));
        sac(B, add(f.p, mul(out, q.axis * 0.6)), d, nn, L * end * (0.93 + 0.14 * r()), W * end, q,
            [lit(mul(crack, g), 0.3), lit(mul(body, g), 0.45), lit(mul(neck, g), 0.45), lit(mul(neck, g * 1.06), 0.5), lit(mix(C.tooth, C.tooth2, old), 0.6)]);
      }
    }
  }

  // A male spike along `line`: a spindle shingled with narrow pointed scales, and its anthers while it is in flower.
  function mace(B, line, q, S, C, r) {
    const rl = rail(line, 24), len = _hdLen(sub(rl[24].p, rl[0].p)), rad = (v) => q.rad * Math.min(1, 0.35 + 3.2 * v, 0.25 + 2.2 * (1 - v));
    const body = mix(C.male, C.male2, S.old), tip = mix(C.maleTip, C.male2, S.old * 0.6);
    handTube(B.pig, rl.filter((f, i) => i % 4 === 0).map((f) => f.p), (k) => rad(k) * 0.72, 5, lit(mul(body, 0.7), 0.2), 2);
    for (let i = 0; i < q.n; i++) {
      const v = (i + 0.5) / q.n, f = rl[Math.floor(v * 24)], az = i * 2.39996, a = 0.2 + 0.22 * r();
      const out = add(mul(f.u, Math.cos(az)), mul(f.w, Math.sin(az))), d = add(mul(f.t, Math.cos(a)), mul(out, Math.sin(a))), g = 0.82 + 0.36 * r();
      handKite(B.pig, add(f.p, mul(out, rad(v) * 0.62)), d, _hdCross(d, out), q.scale[0] * (0.8 + 0.4 * r()), q.scale[1], 0.4, lit(mul(body, g), 0.35), lit(mul(tip, g), 0.5));
    }
    if (S.anth) Q.anthers(B, rl[0].p, rl[12].t, len, q.anthers, C.anther, r);
  }

  // ── the heads: each says where its spikes run ──────────────────────────────
  // The cyperus-like sedge's: from the arched end of the stem its spikes hang on threads, the lowest on the longest, so that all end at
  // about one height; the male carries the stem on.
  function hung(T, S, stem, r) {
    const out = { fem: [], male: [], thread: [], bract: [] }, long = handLenOf(stem), n = 3 + (r() < 0.75 ? 1 : 0) + (r() < 0.3 ? 1 : 0), h = T.h;
    const tip = handAlong(stem, 1), az0 = Math.atan2(tip.dir[2], tip.dir[0]);
    const gaps = [0.012, 0.018, 0.03, 0.055, 0.08];
    for (let j = 0; j < n; j++) {
      const back = gaps[j] * (0.85 + 0.3 * r()), q = handAlong(stem, 1 - back / long), side = (j % 2 ? 1 : -1) * (0.5 + 0.8 * r());
      const reach = (0.008 + 0.36 * back) * (0.85 + 0.4 * r()) * S.long, d0 = unit(add(q.dir, add(mul([Math.cos(az0 + side), 0, Math.sin(az0 + side)], 0.7), [0, 0.35, 0])));
      const drop = [0.16 * (r() - 0.5), -1, 0.16 * (r() - 0.5)], th = handPath(q.at, d0, drop, reach, B8, 0.55);
      const len = h.len[0] + (h.len[1] - h.len[0]) * r(), e = handAlong(th, 1), sway = [drop[0] + 0.3 * (r() - 0.5), -1, drop[2] + 0.3 * (r() - 0.5)];
      out.thread.push(th);
      out.fem.push({ line: handPath(e.at, e.dir, unit(sway), len * S.long, 6, 1), n: Math.round(len / T.sac.step) });
      out.bract.push({ at: q.at, dir: q.dir, az: az0 + side * 0.9, k: j / (n - 1) });
    }
    const ml = h.male[0] + (h.male[1] - h.male[0]) * r();
    out.male.push({ line: handPath(tip.at, tip.dir, unit(add(tip.dir, [0, -0.9, 0])), ml * S.long, 6, 1) });
    return out;
  }
  const B8 = 8;
  function handLenOf(pts) { let l = 0; for (let i = 1; i < pts.length; i++) l += _hdLen(sub(pts[i], pts[i - 1])); return Math.max(0.01, l); }

  // What a stage does: how high the stems stand (`up`), how long the spikes are of their full length (`long`), how large their sacs (`size`),
  // how plump (`fat`) and how far off the axis they stand (`stand`, a share); gone gold (`ripe`), then rust (`rust`, `streak` some before
  // others); the share of a spike bare from its tip (`shed`) and of the rest dropped here and there (`gaps`); the male's anthers (`anth`)
  // and how withered it is (`old`); the stems and their bracts dead (`tan`), and the whole plant (`dry`).
  const YEAR = {
    leaf:   { up: 0 },
    bud:    { up: 0.72, long: 0.6, size: 0.5, fat: 0.7, stand: 0.55, ripe: 0, rust: 0, streak: 0, shed: 0, gaps: 0, anth: 0, old: 0 },
    flower: { up: 1, long: 1, size: 0.8, fat: 0.75, stand: 0.8, ripe: 0, rust: 0, streak: 0, shed: 0, gaps: 0, anth: 1, old: 0 },
    late:   { up: 1, long: 1, size: 1, fat: 1, stand: 1, ripe: 0, rust: 0, streak: 0, shed: 0, gaps: 0, anth: 0, old: 0.5 },
    seed:   { up: 1, long: 1, size: 1, fat: 1, stand: 1, ripe: 0.9, rust: 0, streak: 1, shed: 0.12, gaps: 0.02, anth: 0, old: 0.9 },
    rest:   { up: 1, long: 1, size: 1, fat: 0.9, stand: 1, ripe: 1, rust: 0.8, streak: 0.6, shed: 0.35, gaps: 0.1, anth: 0, old: 1, tan: true },
    dry:    { up: 0.97, long: 1, size: 0.95, fat: 0.8, stand: 1, ripe: 1, rust: 1, streak: 0.2, shed: 0.6, gaps: 0.25, anth: 0, old: 1, tan: true, dry: true },
  };

  const KINDS = {
    'carex pseudocyperus': {
      green: '#8cae3c', stages: YEAR, shoots: [15, 8], foot: 0.08, per: [6, 3], len: [0.55, 1.0], wid: 0.0098, el: [1.48, 1.15], arch: [1.4, 2.5], knee: [0.6, 0.42], fold: [0.34, 0.12],
      stems: [8, 7], rad: 0.0015, top: [0.98, 0.74], reach: [0.1, 0.36], nod: 1.9, culm: 3, head: hung, bracts: [0.4, 0.14, 0.0092, 0.004],
      h: { len: [0.034, 0.055], male: [0.05, 0.07] },
      sac: { len: 0.0057, wid: 0.0017, step: 0.00175, ranks: 12, axis: 0.0005, wind: 0.5, bow: 0, gape: 0.00016, rings: [[0.36, 1], [0.74, 0.28]],
             stand: [[0, 2.25], [0.12, 1.68], [0.5, 1.56], [0.8, 1.4], [1, 0.3]] },
      mace: { rad: 0.002, n: 90, scale: [0.0062, 0.0013], anthers: 40 },
      col: { crack: '#4c5410', crack2: '#6b4a1a', sac: '#8c9a1c', neck: '#b9c238', tooth: '#dcd59a', gold: '#c9a428', gold2: '#dcb93c', rust: '#a9662f', rust2: '#c08347', tooth2: '#d9b98a',
             male: '#c9b46a', male2: '#b0793a', maleTip: '#e6dba6', anther: '#ece2a8', thread: '#a9b84a', stem: '#8fa844' } },
  };

  function colours(T) {
    if (!T.C) { T.C = { straw: handRgb('#c2ad7c'), tan: handRgb('#a08a5e') }; for (const k in T.col) T.C[k] = handRgb(T.col[k]); }
    return T.C;
  }

  // ── the body ───────────────────────────────────────────────────────────────
  function build(B, o) {
    const T = Q.T, S = T.stages[o.stage] || T.stages.leaf, C = colours(T), H = o.H, W = o.W, U = Math.min(H, 1.25 * W), whole = B.whole(), rnd = o.rnd;
    // Each stem's numbers are its own, whichever of the two builds asks: the light plant's heads stand where the whole one's do.
    const seeds = []; for (let i = 0; i < 60; i++) seeds.push(Math.floor(rnd() * 1e9));
    const own = (i) => mulberry32(seeds[i % 60] + i);

    // A blade from `at`, rising at `el` toward `az` and turned over by `arch` radians about `knee` of its length. In section an M: a groove
    // along its middle, a ridge half way out on each side (`T.fold`, how high each stands). It is stood up and shortened until it
    // keeps within the plant's width and off the ground. `skin`: its tint by how far along, `part` where it is not a leaf's green.
    const blade = (at, az, el, len, wid, arch, knee, r, skin, part) => {
      const turn = (x) => soft((x - knee + 0.42) / 0.84);
      for (let k = 0; k < 12; k++) {
        let run = 0, out = 0, y = at[1], low = 1;
        for (let i = 0; i < 12; i++) {
          const a = el - arch * turn((i + 0.5) / 12);
          run += Math.cos(a) * len / 12; y += Math.sin(a) * len / 12; out = Math.max(out, run); if (i > 3) low = Math.min(low, y);
        }
        if (low > 0.006 && Math.hypot(at[0] + Math.cos(az) * out, at[2] + Math.sin(az) * out) < Q.LIM * W) break;
        if (low <= 0.006) arch *= 0.9; else { len *= 0.94; el += (1.5 - el) * 0.16; }
      }
      const rows = B.n(10, 3), cols = B.n(4, 1), P = part || B.leaf, base = P.pos.length / 3, sway = (r() - 0.5) * 0.5, roll = (r() - 0.5) * 0.9, tw = (r() - 0.5) * 1.2;
      let c = at;
      for (let i = 0; i <= rows; i++) {
        // The steps are closer together where it turns over.
        const g = (t) => t - 0.09 * (Math.sin(TAU * (t - knee)) + Math.sin(TAU * knee)), x = g(i / rows), dirAt = (z) => handDir(az + sway * z * z, el - arch * turn(z));
        if (i) c = add(c, mul(dirAt((x + g((i - 1) / rows)) / 2), len * (x - g((i - 1) / rows))));
        const t = dirAt(x), s0 = [Math.sin(az + sway * x * x), 0, -Math.cos(az + sway * x * x)], s = _hdTurn(s0, t, roll * soft(x * 4) + tw * x), up = _hdCross(t, s);
        const w = wid * 0.5 * B.n(1, 1.6) * (x < 0.12 ? 0.6 + 3.3 * x : x < 0.55 ? 1 : Math.pow(Math.max(0, (1 - x) / 0.45), 0.72)), col = skin(x);
        for (let j = 0; j <= cols; j++) {
          const u = -1 + 2 * j / cols, rise = cols > 1 ? T.fold[Math.abs(u) > 0.75 ? 1 : 0] * (Math.abs(u) > 0.1 ? 1 : 0) : 0;
          _hdVert(P, add(c, add(mul(s, u * w), mul(up, rise * w))), col, u, 2 + x);
        }
      }
      for (let i = 0; i < rows; i++) for (let j = 0; j < cols; j++) { const a = base + i * (cols + 1) + j, e = a + cols + 1; P.idx.push(a, e, a + 1, a + 1, e, e + 1); }
    };
    const green = (r, shade) => {
      const v = (shade || 1) * (0.82 + 0.3 * r()), burnt = r() < 0.3 ? 0.86 : 1.2;
      return (x) => { const g = v * (0.82 + 0.24 * x), q = Math.max(0, Math.min(1, (x - burnt) * 12)); return [g * (0.97 + 0.5 * q), g * (1 - 0.08 * q), g * (0.9 + 0.1 * q)]; };
    };
    const dead = (r) => { const c = lit(mix(C.straw, C.tan, r()), 0.35); return () => c; };

    // The shoots: each a fan of blades from one foot, the outer ones leaning and falling over further.
    const ns = B.n(T.shoots[0], T.shoots[1]), per = B.n(T.per[0], T.per[1]);
    for (let i = 0; i < ns; i++) {
      const t = Math.sqrt((i + 0.5) / ns), az = i * 2.39996 + rnd(), foot = [Math.cos(az) * T.foot * W * t, 0.004, Math.sin(az) * T.foot * W * t], turn = rnd() * TAU;
      for (let j = 0; j < per; j++) {
        // Three ranks, and more of them outward than in.
        const a0 = turn + j * 2.0944 + 0.7 * (rnd() - 0.5), a1 = az + ((a0 - az + 9.42478) % TAU - 3.14159) * (1 - 0.45 * t), k = Math.min(1, 0.55 * t + 0.6 * rnd());
        blade(foot, a1, T.el[0] + (T.el[1] - T.el[0]) * k + 0.12 * (rnd() - 0.5), U * (T.len[0] + (T.len[1] - T.len[0]) * rnd()) * (S.dry ? 0.85 : 1), T.wid * (0.8 + 0.35 * rnd()),
              (T.arch[0] + (T.arch[1] - T.arch[0]) * k) * (0.8 + 0.4 * rnd()) * (S.dry ? 1.25 : 1), T.knee[0] + (T.knee[1] - T.knee[0]) * rnd(), rnd, green(rnd));
      }
    }
    if (!S.up) return;
    const many = o.v ? T.stems[1] : T.stems[0];
    for (let i = 0; i < many; i++) {
      const r = own(i), t = Math.sqrt((i + 0.5) / many), az = i * 2.39996 + 0.8 + 0.5 * r(), foot = [Math.cos(az) * T.foot * W * t * 0.7, 0, Math.sin(az) * T.foot * W * t * 0.7];
      // Upright from its foot, and over toward `az` in its last third; then drawn out to the height it is to stand at.
      const high = H * S.up * (T.top[0] + (T.top[1] - T.top[0]) * t) * (0.95 + 0.08 * r()), lean = 0.06 + 0.16 * t, el = 1.5708 - lean;
      const shape = handPath([0, 0, 0], handDir(az, el), handDir(az + 0.4 * (r() - 0.5), 1.5708 - T.nod), 1, 16, 3.4), peak = Math.max(...shape.map((p) => p[1]));
      const stem = shape.map((p) => add(foot, mul(p, high / peak))), dry = S.tan;
      const wire = dry ? lit(C.straw, 0.2) : null;
      handTube(dry ? B.pig : B.leaf, whole ? stem : [0, 5, 10, 13, 16].map((k) => stem[k]), (k) => T.rad * (1 - 0.45 * k), 3, dry ? wire : [0.86, 0.92, 0.78]);
      const head = T.head(T, S, stem, r);
      for (const b of head.bract) {
        const [l0, l1, w0, w1] = T.bracts, k = b.k, el0 = Math.asin(Math.max(-1, Math.min(1, b.dir[1])));
        blade(b.at, b.az, Math.max(el0, 0.1) + 0.25 + 0.2 * r(), U * (l1 + (l0 - l1) * k) * (0.8 + 0.4 * r()), w1 + (w0 - w1) * k, 1.0 + 0.8 * r(), 0.5, r, dry ? dead(r) : green(r), dry ? B.pig : null);
      }
      if (!whole) {
        for (const f of head.fem) handTube(B.pig, [f.line[0], f.line[3], f.line[6]], T.sac.len * 0.8, 3, lit(C.sac, 0.3));
        for (const m of head.male) handTube(B.pig, [m.line[0], m.line[6]], T.mace.rad, 3, lit(C.male, 0.3));
        continue;
      }
      for (const th of head.thread) handTube(B.pig, th, 0.00024, 3, dry ? wire : lit(C.thread, 0.3));
      for (const f of head.fem) brush(B, f.line, f.n, T.sac, S, C, r);
      for (const m of head.male) mace(B, m.line, T.mace, S, C, r);
    }
  }
  for (const key in KINDS) KINDS[key].build = build;

  HAND_MODELS['carex pseudocyperus'] = Q.model('carex pseudocyperus', KINDS['carex pseudocyperus']);
})();

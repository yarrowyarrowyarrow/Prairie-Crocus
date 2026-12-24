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

  // One seed sac from `o` along `d`, its upper side to `n`. A body closed all round, of `q.sides` corners to a ring: `q.rings` [how far
  // along, how wide], drawn in to a point at `q.close`; and out of that its beak, folded along its back, at `q.beak` [how far along, how wide], and cut into two teeth. `foot`: it is
  // seen from behind too, and narrows to where it is held (1), or shows its round shoulder over the one below (how high that stands). `q.bow` bends the whole of it away from `n`; in flower
  // (`open`) what parts at its tip is longer, spread and white: the stigmas. `paint`: a colour for each ring, the point, the beak's foot and its teeth.
  function sac(B, o, d, n, len, wid, q, open, foot, paint) {
    const part = B.pig, s = _hdCross(n, d), at = part.pos.length / 3, h = wid / 2, m = q.sides, R = q.rings;
    const put = (k, up, side, c) => { const x = Math.max(0, k - 0.3); _hdVert(part, add(o, add(mul(d, len * k), add(mul(n, up * h - q.bow * len * x * x), mul(s, side * h)))), c, 9, 0); };
    for (let i = 0; i < R.length; i++) for (let j = 0; j < m; j++) { const a = j / m * TAU; put(R[i][0], Math.cos(a) * R[i][1] * q.tall, Math.sin(a) * R[i][1], paint[i]); }
    const last = at + (R.length - 1) * m, shut = at + R.length * m;
    put(q.close, 0, 0, paint[R.length]);
    const base = paint[R.length + 1], tooth = paint[R.length + 2], slim = 1 - 0.7 * open, K = q.beak.length;
    for (const [k, w] of q.beak) { put(k, -0.3 * w * slim, -w * slim, base); put(k, w * slim, 0, base); put(k, -0.3 * w * slim, w * slim, base); }
    put(1 + 0.12 * open, 0, -q.gape - q.part * open, tooth); put(1 + 0.12 * open, 0, q.gape + q.part * open, tooth);
    if (foot) put(foot === 1 ? 0 : 0.05, foot === 1 ? 0 : foot, 0, paint[0]);
    for (let j = 0; j < m; j++) {
      const k = (j + 1) % m;
      for (let a = at; a < last; a += m) part.idx.push(a + j, a + j + m, a + k, a + k, a + j + m, a + k + m);
      part.idx.push(last + j, shut, last + k);
      if (foot) part.idx.push(at + j, at + k, shut + 3 * K + 3);
    }
    for (let i = 1; i < K; i++) { const a = shut + 3 * i - 2; part.idx.push(a, a + 3, a + 1, a + 1, a + 3, a + 4, a + 1, a + 4, a + 2, a + 2, a + 4, a + 5); }
    const e = shut + 3 * K - 2;
    part.idx.push(e, e + 3, e + 1, e + 1, e + 4, e + 2);
  }

  // A spike of seed sacs along `line`, its foot first, in `ranks` columns, each `q.step2` of a step on from the last so that the columns meet.
  // Ripe, they fall from its free end: what is left there is the thin crooked axis, and a few pale sacs holding on at its tip.
  function brush(B, line, n, q, S, C, r) {
    const M = 40, rl = rail(line, M), up = [0, 1, 0], L = q.len * S.size, W = q.wid * S.size * S.fat, shed = Math.min(0.92, S.shed * (0.25 + 1.5 * r())), full = 1 - shed, dark = mix(C.crack, C.crack0, S.young);
    if (S.gaps < 0.1) handTube(B.pig, [0, 0.07, 0.4, 0.75, 0.97].map((k) => handAlong(line, k * full).at), (k) => q.axis + L * q.rings[0][0] * 0.85 * (k ? k < 1 ? 1 : 0.5 : 0.3), 6, lit(mix(dark, C.crack2, S.ripe), 0.2), 1);
    if (shed) {
      const from = S.gaps < 0.1 ? full * 0.96 : 0, k = Math.max(3, Math.round((1 - from) * 12));
      const pts = []; for (let i = 0; i <= k; i++) { const v = from + (1 - from) * i / k, f = rl[Math.round(v * M)]; pts.push(add(handAlong(line, v).at, mul(f.u, (i % 2 ? 1 : -1) * 0.0003))); }
      handTube(B.pig, pts, q.axis * 0.75, 3, lit(C.bare, 0.3), 1);
    }
    for (let c = 0; c < q.ranks; c++) {
      const on = (c * q.step2) % 1;
      for (let i = 0; i < n; i++) {
        const v = Math.min(1, (i + on + 0.02) / n), f = rl[Math.round(v * M)], bare = v > full, x = r();
        if (bare ? x < (v > 0.86 ? 0.7 : 0.96) : x < S.gaps) continue;
        const az = c / q.ranks * TAU + q.wind * v + 0.1 * (r() - 0.5), a = read(q.stand, v) * S.stand * (bare ? 0.65 : 1) + (bare ? 0.5 : 0.16) * (r() - 0.5);
        const out = add(mul(f.u, Math.cos(az)), mul(f.w, Math.sin(az))), d = add(mul(f.t, Math.cos(a)), mul(out, Math.sin(a)));
        // Its upper side: the sky's where it stands out level, away from the axis where it points up or down; where it bends, the side toward the spike's tip.
        const back = add(mul(up, 1 - Math.abs(d[1])), mul(out, 0.05 + Math.abs(d[1]))), nn = q.bow ? sub(mul(f.t, Math.sin(a)), mul(out, Math.cos(a))) : unit(sub(back, mul(d, _hdDot(back, d))));
        const g = 0.88 + 0.24 * r(), end = v > 0.9 ? 1 - 2 * (v - 0.9) : 1, old = bare ? 1 : Math.min(1, Math.max(0, S.rust + S.streak * (r() - 0.7 + 0.5 * v * v))), pale = bare ? 0.75 : S.pale * Math.pow(r(), 4);
        const tint = (young, green, gold, rust, straw) => mul(mix(mix(mix(mix(green, young, S.young), gold, S.ripe), rust, old), straw, pale), g);
        const body = tint(C.lime, C.sac, C.gold, C.rust, C.husk1), neck = tint(C.lime2, C.neck, C.gold2, C.rust2, C.husk2), crack = tint(C.crack0, C.crack, C.crack2, C.crack2, C.husk1), beak = tint(C.lime2, C.beak, C.beak2, C.rust2, C.husk2);
        const tooth = mix(mix(C.tooth, C.stigma, S.white), C.tooth2, Math.max(old, S.ripe * 0.7));
        sac(B, add(handAlong(line, v).at, mul(out, q.axis * 0.6)), d, nn, L * end * (0.93 + 0.14 * r()), W * end, q, S.white, bare || S.gaps > 0.1 ? 1 : a > q.behind ? 0.65 : 0,
            q.tone.map(([k, thin]) => lit(k < 1 ? mix(crack, body, k) : k < 2 ? mix(body, neck, k - 1) : k < 4 ? mix(neck, beak, Math.min(1, k - 2)) : tooth, thin)));
      }
    }
  }

  // A male spike along `line` (`share`: how much of the full number of scales it has): a spindle shingled with narrow pointed scales, close at its foot (`q.foot` of the way still green) and shaggy
  // beyond with the threads its anthers hung on; and the anthers themselves while it is in flower.
  function mace(B, line, share, q, S, C, r) {
    const M = 24, rl = rail(line, M), count = q.n * share, rad = (v) => q.rad * (0.6 + 0.4 * share) * Math.min(1, 0.4 + 3 * v, 0.2 + 2 * (1 - v));
    const wan = (c) => (S.dry ? mix(c, C.husk1, 0.45) : c), body = wan(mix(C.male, C.male2, S.old)), tip = wan(mix(C.maleTip, C.male3, S.old)), dark = wan(mix(C.maleLow, C.male4, S.old));
    handTube(B.pig, rl.filter((f, i) => i % 4 === 0).map((f) => f.p), (k) => rad(k) * 0.7, 6, lit(dark, 0.2), 2);
    for (let i = 0; i < count; i++) {
      const v = Math.min(0.97, (i + 0.5) / count), f = rl[Math.floor(v * M)], az = i * 2.39996, thread = r() < q.shag * Math.min(1, 2.5 * v) * (S.anth ? 0.3 : 1), a = thread ? 0.25 + 0.4 * r() : 0.1 + 0.14 * r();
      const out = add(mul(f.u, Math.cos(az)), mul(f.w, Math.sin(az))), d = add(mul(f.t, Math.cos(a)), mul(out, Math.sin(a))), g = 0.8 + 0.4 * r(), o = add(handAlong(line, v).at, mul(out, rad(v) * 0.6));
      const c = mix(body, C.maleFoot, S.dry ? 0 : soft(1.4 - v / q.foot) * (1 - 0.5 * r())), l = q.scale[0] * (0.75 + 0.5 * r());
      if (thread) handSliver(B.pig, o, d, _hdCross(d, out), l, q.scale[1] * 0.45, 0, lit(mul(dark, g), 0.3), lit(mul(tip, g), 0.5));
      else handKite(B.pig, o, d, _hdCross(d, out), l, q.scale[1], 0.4, lit(mul(r() < 0.35 ? dark : c, g), 0.35), lit(mul(tip, g), 0.5));
    }
    for (let i = 0; i < q.anthers * S.anth * share; i++) {
      const v = 0.08 + 0.9 * r(), f = rl[Math.floor(v * M)], az = i * 2.39996 + r(), out = add(mul(f.u, Math.cos(az)), mul(f.w, Math.sin(az))), d = unit(add(mul(out, 0.8), [0.5 * (r() - 0.5), -0.55 * r(), 0.5 * (r() - 0.5)]));
      handSliver(B.pig, add(handAlong(line, v).at, mul(out, rad(v) * 0.7)), d, unit(_hdCross(d, f.t)), 0.0026 + 0.0022 * r(), 0.0005, 1, lit(C.maleTip, 0.6), lit(C.anther, 0.6));
    }
  }

  // A stem from `o` toward `az`, `len` long: it leaves the ground at `e0` (radians above the level) and from `from` of its length on turns
  // over until it ends at `e1`. A third as many of its `n` steps lie below the turn as in it.
  function cane(o, az, len, e0, e1, from, n, sway) {
    const pts = [o], low = Math.round(n / 4), at = (i) => (i <= low ? from * i / low : from + (1 - from) * (i - low) / (n - low));
    for (let i = 0; i < n; i++) { const x = (at(i) + at(i + 1)) / 2; pts.push(add(pts[i], mul(handDir(az + sway * x, e0 + (e1 - e0) * soft((x - from) / (1 - from))), len * (at(i + 1) - at(i))))); }
    return pts;
  }
  // The point `d` metres back along a line from its end, and the way it runs there.
  function backFrom(pts, d) {
    for (let i = pts.length - 1; ; i--) {
      const v = sub(pts[i], pts[i - 1]), l = _hdLen(v);
      if (d <= l || i === 1) return { at: sub(pts[i], mul(v, Math.min(1, d / l))), dir: mul(v, 1 / l) };
      d -= l;
    }
  }

  // ── the heads: each says where its spikes run ──────────────────────────────
  // The cyperus-like sedge's: from the stem's level end its spikes hang on threads, the lowest on the longest, so that all end at about
  // one height; the male carries the stem on and droops. `h.off`: how far each is from the stem's end, and `h.thread` how long its thread (m).
  function hung(T, S, stem, i, r) {
    const out = { fem: [], male: [], thread: [], bract: [], crown: [] }, h = T.h, n = h.n[i % h.n.length], tip = backFrom(stem, 0), az0 = Math.atan2(tip.dir[2], tip.dir[0]);
    const each = h.len[0] + (h.len[1] - h.len[0]) * r(), first = r() < 0.5 ? 1 : -1;
    for (let j = 0; j < n; j++) {
      const back = h.off[j] * (0.85 + 0.3 * r()), q = backFrom(stem, back * S.long), side = first * (j % 2 ? -1 : 1) * (0.35 + 0.7 * r());
      const stalk = h.thread[j] * (0.85 + 0.3 * r()) * S.long, away = [Math.cos(az0 + side), 0, Math.sin(az0 + side)], d0 = unit(add(q.dir, add(mul(away, 0.7), [0, 0.5 * S.hang, 0])));
      const drop = unit(add(mul(away, j ? 0.1 + 0.12 * r() : 0.4), [0, 1 - 2 * S.hang, 0])), th = handPath(q.at, d0, drop, stalk, j ? 5 : 2, 0.95), e = handAlong(th, 1);
      const len = each * (0.9 + 0.2 * r()) * S.long;
      out.thread.push(th);
      out.crown.push([e.at, drop]);
      out.fem.push({ line: handPath(e.at, mix(e.dir, drop, 0.7), unit(add(drop, [0.16 * (r() - 0.5), 0, 0.16 * (r() - 0.5)])), len, 6, 1), n: Math.max(5, Math.round(len / T.sac.step)) });
      out.bract.push({ at: q.at, az: az0 + side * 0.45, el: Math.asin(q.dir[1]), k: j / (n - 1) });
    }
    out.male.push({ line: handPath(tip.at, tip.dir, unit(add(tip.dir, [0, -1.6 * S.hang, 0])), (h.male[0] + (h.male[1] - h.male[0]) * r()) * S.long, 8, 1) });
    return out;
  }

  // The turned sedge's: its spikes crowd about the stem's top, each standing off it by `h.lean` on hardly a stalk, the last of four now and
  // then well below the rest; the male on a bare stalk above them, sometimes with a small one at its foot.
  function crowd(T, S, stem, i, r) {
    const out = { fem: [], male: [], thread: [], bract: [], crown: [] }, h = T.h, n = h.n[i % h.n.length], tip = backFrom(stem, 0), az0 = r() * TAU;
    const slant = (d, az, off) => { const f = handRing(d, az, 0); return unit(add(mul(d, Math.cos(off)), mul(f.r, Math.sin(off)))); };
    for (let j = 0; j < n; j++) {
      const q = backFrom(stem, (h.off[j] * (0.85 + 0.3 * r()) + (j > 2 && r() < 0.5 ? h.apart : 0)) * S.long), d = slant(q.dir, az0 + j * 2.4 + 0.5 * (r() - 0.5), h.lean[0] + (h.lean[1] - h.lean[0]) * r());
      const e = add(q.at, mul(d, h.stalk * (0.6 + 0.8 * r()) * S.long)), len = (h.len[0] + (h.len[1] - h.len[0]) * r()) * (j ? 1 : 0.85) * S.long;
      out.thread.push([q.at, e]);
      out.fem.push({ line: handPath(e, d, unit(add(d, [0, 0.35, 0])), len, 5, 1), n: Math.max(4, Math.round(len / T.sac.step)) });
      out.bract.push({ at: q.at, az: Math.atan2(d[2], d[0]) + 0.5 * (r() - 0.5), el: Math.asin(d[1]) - 0.25, k: Math.min(1, j / 3) });
    }
    const top = add(tip.at, mul(tip.dir, h.clear * (0.8 + 0.4 * r()) * S.long)), away = slant(tip.dir, r() * TAU, 0.16);
    out.thread.push([tip.at, top]);
    out.male.push({ line: handPath(top, tip.dir, away, (h.male[0] + (h.male[1] - h.male[0]) * r()) * S.long, 5, 1) });
    if (r() < h.second) { const d = slant(tip.dir, r() * TAU, 0.35); out.male.push({ share: 0.35, line: handPath(tip.at, d, d, h.male[0] * 0.45 * S.long, 4, 1) }); }
    return out;
  }

  // What a stage does: how high the stems stand (`up`), how long the spikes are of their full length (`long`), how large their sacs (`size`),
  // how plump (`fat`) and how far off the axis they stand (`stand`, a share); gone gold (`ripe`), then rust (`rust`, `streak` some before
  // others); the share of a spike bare from its tip (`shed`) and of the rest dropped here and there (`gaps`); the male's anthers (`anth`)
  // and how withered it is (`old`); how many of its sacs have bleached (`pale`); the stems and their bracts dead (`tan`), and the whole plant (`dry`).
  const YEAR = {
    leaf:   { up: 0 },
    bud:    { up: 0.72, young: 1, white: 0.1, long: 0.7, size: 0.62, fat: 0.8, stand: 0.55, hang: 0.25, ripe: 0, rust: 0, streak: 0, pale: 0, shed: 0, gaps: 0, anth: 0, old: 0 },
    flower: { up: 1, young: 1, white: 0.45, long: 1, size: 0.94, fat: 0.88, stand: 0.76, hang: 1, ripe: 0, rust: 0, streak: 0, pale: 0, shed: 0, gaps: 0, anth: 1, old: 0 },
    late:   { up: 1, young: 0.15, white: 0, long: 1, size: 1, fat: 1, stand: 1, hang: 1, ripe: 0, rust: 0, streak: 0, pale: 0, shed: 0, gaps: 0, anth: 0, old: 0.5 },
    seed:   { up: 1, young: 0, white: 0, long: 1, size: 1, fat: 1, stand: 1, hang: 1, ripe: 0.9, rust: 0, streak: 1, pale: 0.3, shed: 0.12, gaps: 0.02, anth: 0, old: 0.9 },
    rest:   { up: 1, young: 0, white: 0, long: 1, size: 1, fat: 0.9, stand: 1, hang: 1, ripe: 1, rust: 0.8, streak: 0.6, pale: 0.8, shed: 0.35, gaps: 0.08, anth: 0, old: 1, tan: true },
    dry:    { up: 0.97, young: 0, white: 0, long: 1, size: 0.95, fat: 0.8, stand: 1, hang: 1, ripe: 1, rust: 1, streak: 0.2, pale: 1, shed: 0.6, gaps: 0.25, anth: 0, old: 1, tan: true, dry: true },
  };

  const KINDS = {
    'carex pseudocyperus': {
      green: '#8cae3c', stages: YEAR, shoots: [15, 8], foot: 0.125, per: [6, 3], len: [0.72, 1.12], wid: 0.0104, el: [1.5, 1.22], arch: [1.0, 2.4], knee: [0.68, 0.52], fold: [0.34, 0.12], thatch: 14, culm: [[0.22, 0.6], [0.46, 0.5]],
      stems: [8, 7], rad: 0.0019, top: [0.98, 0.74], lean: [0.05, 0.22], end: -0.45, from: 0.6, head: hung, bracts: [0.42, 0.24, 0.0092, 0.0055], bend: [0.7, 1.3], tight: 0.42,
      h: { n: [4, 3, 4, 4, 3, 5, 3, 3], len: [0.034, 0.05], male: [0.05, 0.07], off: [0.003, 0.016, 0.036, 0.075, 0.1], thread: [0.003, 0.014, 0.026, 0.04, 0.046] },
      sac: { len: 0.006, wid: 0.0018, step: 0.0018, ranks: 11, step2: 5 / 11, axis: 0.0005, wind: 0.5, bow: 0, behind: 9, gape: 0.12, sides: 4, tall: 1, rings: [[0.31, 1.3]], close: 0.8, beak: [[0.47, 0.42]], part: 0.5,
             tone: [[0.75, 0.35], [1.7, 0.5], [1.4, 0.5], [4, 0.65]], stand: [[0, 2.2], [0.1, 1.68], [0.4, 1.5], [0.78, 1.3], [1, 0.3]] },
      mace: { rad: 0.0021, n: 210, scale: [0.0062, 0.0012], foot: 0.4, shag: 0.75, anthers: 70 },
      col: { crack: '#3f4a0c', crack2: '#5e3d16', crack0: '#7b8f1c', sac: '#94a31c', neck: '#bcc238', beak: '#d2cc78', tooth: '#d9b96c', lime: '#a3bd26', lime2: '#c6d64a', stigma: '#f6f4de', bare: '#c4a878', gold: '#e6b72c', gold2: '#f0d052', beak2: '#c08c48', rust: '#a4673a', rust2: '#c4905c', husk1: '#d2b184', husk2: '#e6d2ac', tooth2: '#dcc198',
             male: '#c6b955', maleTip: '#e9e2a6', maleLow: '#93883a', maleFoot: '#a9ab3c', male2: '#bf7f36', male3: '#e0ab62', male4: '#86521f', anther: '#ece2a8', thread: '#a9b04a', stem: '#8fa844' } },
    'carex retrorsa': {
      green: '#86b03a', stages: YEAR, shoots: [14, 8], foot: 0.14, per: [6, 3], len: [0.7, 1.1], wid: 0.0076, el: [1.5, 1.05], arch: [1.0, 2.5], knee: [0.64, 0.46], fold: [0.3, 0.1], thatch: 16, culm: [[0.25, 0.7], [0.52, 0.6]],
      stems: [10, 9], rad: 0.0014, top: [0.72, 0.5], lean: [0.08, 0.5], end: 1.0, from: 0.3, head: crowd, bracts: [0.52, 0.34, 0.0082, 0.0055], bend: [1.8, 3.0], tight: 0.26,
      h: { n: [4, 3, 4, 5, 3, 4, 3, 4, 4, 3], len: [0.028, 0.041], male: [0.032, 0.048], off: [0.002, 0.01, 0.02, 0.032, 0.05], apart: 0.035, lean: [0.35, 0.85], stalk: 0.003, clear: 0.018, second: 0.4 },
      sac: { len: 0.0077, wid: 0.0028, step: 0.0028, ranks: 8, step2: 3 / 8, axis: 0.0006, wind: 0.6, bow: 0.45, behind: 1.72, gape: 0.08, part: 0.42, sides: 7, tall: 1, rings: [[0.35, 1.16]], close: 0.75, beak: [[0.46, 0.56]],
             tone: [[0.75, 0.45], [2.1, 0.6], [2.6, 0.55], [4, 0.6]], stand: [[0, 2.3], [0.15, 1.95], [0.45, 1.72], [0.75, 1.42], [0.92, 0.95], [1, 0.3]] },
      mace: { rad: 0.0015, n: 100, scale: [0.0055, 0.0013], foot: 0.2, shag: 0.4, anthers: 40 },
      col: { crack: '#76802a', crack0: '#94cf38', crack2: '#8a6a24', sac: '#c6d44c', neck: '#b2d03e', beak: '#86ba2a', tooth: '#b9a550', lime: '#b2ee4c', lime2: '#c0f866', stigma: '#f3f6dc', bare: '#b59a6a',
             gold: '#e6cc3a', gold2: '#dbb236', beak2: '#b88a35', rust: '#8a5f33', rust2: '#a07445', husk1: '#cfa283', husk2: '#e0bea0', tooth2: '#8a6440',
             male: '#a5c060', maleTip: '#dbe3a4', maleLow: '#87a04c', maleFoot: '#90ae4a', male2: '#b89c68', male3: '#dcc79a', male4: '#7a5c3c', anther: '#e8e3a4', thread: '#8fb04a' } },
  };

  function colours(T) {
    if (!T.C) { T.C = { straw: handRgb('#c2ad7c'), husk: handRgb('#8f7552') }; for (const k in T.col) T.C[k] = handRgb(T.col[k]); }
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
    // keeps within the plant's width and off the ground. `skin`: its tint by how far along, `part` where it is not a leaf's green, `bract`: it
    // comes out of a stem, narrow at its foot.
    const blade = (at, az, el, len, wid, arch, knee, r, skin, part, bract, steps) => {
      const tight = bract ? T.tight * (0.6 + 0.8 * r()) : 0.42, turn = (x) => soft((x - knee + tight) / (2 * tight));
      for (let k = 0; k < 12; k++) {
        let run = 0, out = 0, y = at[1], low = 1;
        for (let i = 0; i < 12; i++) {
          const a = el - arch * turn((i + 0.5) / 12);
          run += Math.cos(a) * len / 12; y += Math.sin(a) * len / 12; out = Math.max(out, run); if (i > 3) low = Math.min(low, y);
        }
        if (low > 0.006 && Math.hypot(at[0] + Math.cos(az) * out, at[2] + Math.sin(az) * out) < Q.LIM * W) break;
        if (low <= 0.006) arch *= 0.9; else { len *= 0.94; el += (1.5 - el) * 0.16; }
      }
      const rows = B.n(steps || (bract ? 11 : 14), 3), cols = B.n(4, 1), P = part || B.leaf, base = P.pos.length / 3, sway = (r() - 0.5) * (steps ? 1.6 : 0.5), roll = (r() - 0.5) * 0.9, tw = (r() - 0.5) * 1.2;
      let c = at;
      for (let i = 0; i <= rows; i++) {
        // The steps are closer together where it turns over.
        const g = (t) => t - 0.09 * (Math.sin(TAU * (t - knee)) + Math.sin(TAU * knee)), x = g(i / rows), dirAt = (z) => handDir(az + sway * z * z, el - arch * turn(z));
        if (i) c = add(c, mul(dirAt((x + g((i - 1) / rows)) / 2), len * (x - g((i - 1) / rows))));
        const t = dirAt(x), s0 = [Math.sin(az + sway * x * x), 0, -Math.cos(az + sway * x * x)], s = _hdTurn(s0, t, roll * soft(x * 4) + tw * x), up = _hdCross(t, s);
        const w = wid * 0.5 * B.n(1, 1.6) * (x < 0.12 ? (bract ? 0.22 + 6.5 * x : 0.6 + 3.3 * x) : x < 0.6 ? 1 : Math.pow(Math.max(0, (1 - x) / 0.4), 0.62)), col = skin(x);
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
    const dead = (r) => { const c = lit(mul(mix(C.straw, C.husk, r()), 0.8 + 0.25 * r()), 0.35); return () => c; };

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
    // Last year's leaves, fallen over round the foot every way, some still held in the tuft.
    if (whole) for (let i = 0; i < T.thatch; i++) {
      const az = i * 2.39996 + 0.9 * rnd(), q = T.foot * W * (0.3 + 0.9 * rnd()), up = rnd() < 0.4;
      blade([Math.cos(az) * q, 0.006, Math.sin(az) * q], az + 2.6 * (rnd() - 0.5), up ? 1.1 + 0.3 * rnd() : 0.3 + 0.5 * rnd(), U * (0.14 + 0.26 * rnd()) * (up ? 1.4 : 1), T.wid * (0.55 + 0.4 * rnd()),
            (up ? 2.2 : 1) + 1.2 * rnd(), 0.3 + 0.35 * rnd(), rnd, dead(rnd), B.pig, false, 8);
    }
    if (!S.up) return;
    const many = o.v ? T.stems[1] : T.stems[0];
    for (let i = 0; i < many; i++) {
      const r = own(i), t = Math.sqrt((i + 0.5) / many), az = i * 2.39996 + 0.8 + 0.5 * r(), foot = [Math.cos(az) * T.foot * W * t * 0.7, 0, Math.sin(az) * T.foot * W * t * 0.7];
      // Upright from its foot, over in its last third; drawn out to the height it is to stand at.
      const high = H * S.up * (T.top[0] + (T.top[1] - T.top[0]) * t) * (0.95 + 0.08 * r()), e0 = 1.5708 - T.lean[0] - (T.lean[1] - T.lean[0]) * t, e1 = 1.4 + (T.end - 1.4) * S.hang, sway = 0.5 * (r() - 0.5);
      const peak = Math.max(...cane([0, 0, 0], az, 1, e0, e1, T.from, 18, sway).map((p) => p[1])), stem = cane(foot, az, high / peak, e0, e1, T.from, 18, sway), dry = S.tan;
      const wire = dry ? lit(C.straw, 0.2) : null;
      handTube(dry ? B.pig : B.leaf, whole ? stem : [0, 4, 8, 11, 14, 18].map((k) => stem[k]), (k) => T.rad * (1 - 0.45 * k), 3, dry ? wire : [0.86, 0.92, 0.78]);
      // The leaves up the stem: [how far up it, how long (of the plant's height)], turned a third of the way round from one to the next.
      T.culm.forEach(([k, l], j) => {
        const q = handAlong(stem, k * 0.9), z = az + 1 + j * 2.1 + r();
        blade(q.at, z, 1.25 + 0.2 * r(), U * l * (0.8 + 0.35 * r()), T.wid * (0.75 + 0.2 * r()), 1.0 + 1.1 * r(), 0.55, r, dry ? dead(r) : green(r), dry ? B.pig : null, true);
      });
      const head = T.head(T, S, stem, i, r);
      for (const b of head.bract) {
        const [l0, l1, w0, w1] = T.bracts, k = b.k;
        blade(b.at, b.az, b.el + 0.15 + 0.3 * r(), U * (l1 + (l0 - l1) * k) * (0.8 + 0.4 * r()), w1 + (w0 - w1) * k, T.bend[0] + (T.bend[1] - T.bend[0]) * r(), 0.55, r, dry ? dead(r) : green(r), dry ? B.pig : null, true);
      }
      if (!whole) {
        for (const f of head.fem) handTube(B.pig, [0, 0.5, 1].map((k) => handAlong(f.line, k).at), T.sac.len * 0.8, 3, lit(C.sac, 0.3));
        for (const m of head.male) handTube(B.pig, [0, 1].map((k) => handAlong(m.line, k).at), T.mace.rad, 3, lit(C.male, 0.3));
        continue;
      }
      for (const th of head.thread) handTube(B.pig, th, 0.00035, 3, dry ? wire : lit(C.thread, 0.3));
      for (const f of head.fem) brush(B, f.line, f.n, T.sac, S, C, r);
      // The bristles of a spike's lowest scales stand up round its thread.
      for (const [o, d] of head.crown) for (let k = 0; k < 5; k++) { const f = handRing(mul(d, -1), k * 1.3 + r(), 0.75 - 0.5 * r()); handSliver(B.pig, o, f.t, _hdCross(f.t, f.n), 0.007 + 0.005 * r(), 0.0005, 0, lit(dry ? C.straw : C.neck, 0.4), lit(dry ? C.straw : C.tooth, 0.5)); }
      for (const m of head.male) mace(B, m.line, m.share || 1, T.mace, S, C, r);
    }
  }
  for (const key in KINDS) KINDS[key].build = build;

  HAND_MODELS['carex pseudocyperus'] = Q.model('carex pseudocyperus', KINDS['carex pseudocyperus']);
  HAND_MODELS['carex retrorsa'] = Q.model('carex retrorsa', KINDS['carex retrorsa']);
})();

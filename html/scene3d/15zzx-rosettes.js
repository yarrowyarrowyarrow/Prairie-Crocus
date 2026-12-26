// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// Plants made by hand (V5.01, F369): three with their leaves at the root and a bare stalk of flowers over them. Read from
// iNaturalist photographs (their ids in brackets). The owner has reviewed none of them.
//
// SALINE SHOOTING STAR (Primula pauciflora), 0.2 m.
// * Some twenty spoon-shaped leaves from two or three crowns, three to four times as long as broad, drawn down into a
//   winged stalk, standing up and out (46351011, 366706943, 520475357).
// * Red-brown stalks, two to a crown, each with five to eight flowers on threads that arch over (46351011, 3335029). A
//   flower hangs head down: five magenta petals swept back, narrow and pointed, white at the foot; a yellow band with a wavy
//   maroon line; a beak of five near-black anthers, the style just past it (78311234, 201779383, 1030619).
// * As each sets seed its thread straightens: green eggs stand up, the withered flower dark violet at their tips (46351011,
//   3335029). The leaves yellow in July (600016766) and the plant is gone by August, but for straw stalks.
//
// PINK PYROLA (Pyrola asarifolia), 0.25 m.
// * Round leathery leaves, 4 to 5 cm, some a little heart-shaped, on red stalks, in loose rosettes a hand apart (544253664,
//   450429762, 336929421). They stay all winter, and bronze (276772473, 263976100).
// * One stalk to a rosette, pink-brown, its upper half hung with nine to fourteen flowers all round (402520791, 544253662):
//   nodding bowls of five round petals, pink outside and nearly white within, 1.3 cm; out of each a long bent style like a
//   small trunk (298382954, 163955716).
// * Then brown five-lobed pots, hanging, the trunk still on (8677899, 144273733).
//
// ROUND-LEAVED SUNDEW (Drosera rotundifolia), 0.1 m.
// * A rosette of round pads no wider than a fingernail on thin stalks (324648383, 69210256); each pad bristles with red hairs,
//   short and upright in the middle, long at the rim and lying out from it, a clear drop on the end of every one (61889240,
//   56021958, 60144135). Yellow-green where shaded, red in the sun (306390505, 47640268).
// * A red thread of a stalk, its tip curled over like a fern's (56021952), buds down the curl; one small white flower open
//   at the top of the bend (467434937). Later straight, a row of brown pods (96350791).
// * It winters as a tight green bud.
//
// Estimates: how many rosettes stand together, how many flowers are open at once.
// A blade drawn as rays from the end of its stalk out to its edge: for one as broad as it is long, or with lobes behind its
// stalk. `at` the stalk's end, `dir` toward its tip, `up` its face. q: {edge: half its outline from the tip round to the
// notch, [[across, along], ...] in metres from the stalk's end; rings; rise(x, y, f): how far over its own plane; tint(x, y,
// f, s): its colour; uv(x, y, s): [u, v] for the viewer's veins, or none; veins: [[j, bow, wide], ...] thin pale ribbons
// to edge j; veinTint}. The water arum, the coltsfoot and the geranium are drawn with it too.
function handRays(B, part, at, dir, up, q) {
  const add = _hdAdd, mul = _hdMul, unit = _hdUnit;
  const y = unit(dir), x = unit(_hdCross(up, y)), z = _hdCross(y, x), rings = q.rings, edge = q.edge, m = edge.length;
  const put = (px, py, s, f, lift) => add(add(add(at, mul(x, px * s)), mul(y, py)), mul(z, q.rise(px, py, f, s) + (lift || 0)));
  const vert = (px, py, s, f) => { const t = q.uv ? q.uv(px, py, s) : [9, 0]; _hdVert(part, put(px, py, s, f), q.tint(px, py, f, s), t[0], t[1]); };
  for (const s of [1, -1]) {
    const root = part.pos.length / 3; vert(0, 0, s, 0);
    const base = root + 1;
    for (const [ex, ey] of edge) for (let i = 1; i <= rings; i++) { const f = Math.pow(i / rings, 0.85); vert(ex * f, ey * f, s, f); }
    const tri = (c, d, e) => { if (s < 0) part.idx.push(c, d, e); else part.idx.push(c, e, d); };
    for (let j = 0; j < m - 1; j++) {
      const a = base + j * rings, b = a + rings; tri(root, b, a);
      for (let i = 0; i < rings - 1; i++) { tri(a + i, b + i, a + i + 1); tri(b + i, b + i + 1, a + i + 1); }
    }
    if (B.whole()) for (const [j, bow, w] of q.veins || []) {
      if (j === 0 && s < 0) continue;
      const v0 = part.pos.length / 3, [ex, ey] = edge[j], l = Math.hypot(ex, ey), nx = ey / l, ny = -ex / l;
      for (let i = 0; i <= 5; i++) {
        const t = 0.02 + 0.92 * i / 5, b = bow * l * Math.sin(Math.PI * Math.pow(t, 0.8)), px = ex * t + nx * b, py = ey * t + ny * b, half = (q.wide || 0.0006) * w * (1 - 0.7 * t);
        for (const d of [-1, 1]) _hdVert(part, put(px + d * half * nx, py + d * half * ny, s, t, 0.0005), q.veinTint, 9, 0);
      }
      for (let i = 0; i < 5; i++) { const e = v0 + i * 2; tri(e, e + 1, e + 2); tri(e + 1, e + 3, e + 2); }
    }
  }
}
// Broad leaves that keep out of one another. `make(turn, tall)` is the leaf turned so far about its foot, its stalk so many times
// as long: {at, dir, up, L, foot, tip, half(v), sag(u, v), stalk}, in shares of its length L: where its outline begins and ends
// along it, half its breadth at v, how far it stands over its own plane. The nearest place to its own where neither it nor its
// stalk runs through anything in `set` is taken, or the one that runs through least, and put in the set. A thing with no L is a
// stalk alone. (The water arum's leaves went through one another, eighteen pairs of them, and no one saw it until some were yellow.)
function handClear(set, make) {
  const add = _hdAdd, sub = _hdSub, mul = _hdMul, dot = _hdDot;
  const frame = (q) => {
    q.lines = [q.stalk];
    if (!q.L) return q;
    q.y = _hdUnit(q.dir); q.x = _hdUnit(_hdCross(q.up, q.y)); q.z = _hdCross(q.y, q.x);
    const rows = Array.from({ length: 7 }, (_, i) => { const v = q.foot + (q.tip - q.foot) * (0.04 + 0.153 * i), h = q.half(v); return [-0.94, -0.47, 0, 0.47, 0.94].map((a) => add(add(add(q.at, mul(q.x, a * h * q.L)), mul(q.y, v * q.L)), mul(q.z, q.sag(a * h, v) * q.L))); });
    q.lines.push(...rows, ...[0, 1, 2, 3, 4].map((j) => rows.map((r) => r[j]))); q.mid = rows[3][2];
    return q;
  };
  // Where a point is about a blade: how far over its face, and whether its outline holds it.
  const about = (b, p) => { const d = sub(p, b.at), u = dot(d, b.x) / b.L, v = dot(d, b.y) / b.L; return [dot(d, b.z) / b.L - b.sag(u, v), v > b.foot && v < b.tip && Math.abs(u) < b.half(v)]; };
  // How often a thing's lines go through a blade; its stalk's counts for four.
  const through = (b, q) => {
    if (!b.L) return 0;
    const apart = q.L && _hdLen(sub(b.mid, q.mid)) > 0.75 * (b.L + q.L);
    let k = 0;
    (q.lines || [q.stalk]).forEach((w, j) => { for (let i = 1, was = j && apart ? null : about(b, w[0]); was && i < w.length; i++) { const now = about(b, w[i]); if (was[0] * now[0] < 0 && about(b, _hdLerp(w[i - 1], w[i], was[0] / (was[0] - now[0])))[1]) k += j ? 1 : 4; was = now; } });
    return k;
  };
  const spots = [1, 1.14, 0.86, 1.3, 0.7].flatMap((tall) => [0, 0.2, -0.2, 0.4, -0.4, 0.65, -0.65, 0.95, -0.95, 1.3, -1.3, 1.7, -1.7].map((turn) => [turn, tall, Math.abs(turn) + 2 * Math.abs(tall - 1)])).sort((p, q) => p[2] - q[2]);
  let best = null, least = 1e9;
  for (const [turn, tall] of spots) {
    const q = frame(make(turn, tall));
    let k = 0;
    for (const b of set) if (k < least) k += through(b, q) + through(q, b);
    if (k < least) { least = k; best = q; }
    if (!least) break;
  }
  set.push(best);
  return best;
}
// A petal (or a leaf) as a surface things can be laid on: handSheet's own shape, given back as a function: at(x, u, lift),
// x along it and u across, 0 to 1 and -1 to 1. Its veins, its spots. sp: {len, wid, profile, bend, cup, twist}, each a
// number or a function of x. handSkin draws it, and handVein a line on it.
function handSurface(o, t, n, sp) {
  const add = _hdAdd, sub = _hdSub, mul = _hdMul, unit = _hdUnit;
  const N = 20, fn = (v) => (typeof v === 'function' ? v : () => v || 0), bend = fn(sp.bend), cup = fn(sp.cup), twist = fn(sp.twist);
  t = unit(t); const s = unit(_hdCross(n, t)), m = _hdCross(t, s), line = [o.slice()], dirAt = (x) => { const a = bend(x); return add(mul(t, Math.cos(a)), mul(m, Math.sin(a))); };
  for (let i = 1; i <= N; i++) line.push(add(line[i - 1], mul(dirAt((i - 0.5) / N), sp.len / N)));
  return (x, u, lift) => {
    const g = Math.min(N - 1e-6, Math.max(0, x * N)), i = Math.floor(g), c = _hdLerp(line[i], line[i + 1], g - i), a = bend(x), tw = twist(x), flat = add(mul(t, -Math.sin(a)), mul(m, Math.cos(a)));
    const sd = add(mul(s, Math.cos(tw)), mul(flat, Math.sin(tw))), up = sub(mul(flat, Math.cos(tw)), mul(s, Math.sin(tw))), w = sp.wid * 0.5 * sp.profile(x), ph = cup(x), curved = Math.abs(ph) > 1e-4;
    const across = curved ? w * Math.sin(u * ph) / ph : w * u, rise = (curved ? w * (1 - Math.cos(u * ph)) / ph : 0) + (sp.relief ? sp.relief(x, u) * w : 0) + (lift || 0);
    return add(c, add(mul(sd, across), mul(up, rise)));
  };
}
function handSkin(part, at, rows, cols, col, back, uv) {
  const base = part.pos.length / 3;
  for (let i = 0; i <= rows; i++) for (let j = 0; j <= cols; j++) { const x = i / rows, u = -1 + 2 * j / cols, t = uv ? uv(x, u) : [9, 0]; _hdVert(part, at(x, u), col(x, u), t[0], t[1], back ? back(x, u) : null); }
  for (let i = 0; i < rows; i++) for (let j = 0; j < cols; j++) { const a = base + i * (cols + 1) + j, b = a + 1, e = a + cols + 1; part.idx.push(a, e, b, b, e, e + 1); }
}
// A line laid on such a surface, from [x, u] to [x, u], `half` as wide as that at its start and drawn to nothing.
function handVein(part, at, a, b, half, n, col, wid) {
  const base = part.pos.length / 3;
  for (let i = 0; i <= n; i++) { const k = i / n, x = a[0] + (b[0] - a[0]) * k, u = a[1] + (b[1] - a[1]) * k, w = half / (wid * 0.5 * Math.max(0.12, 1)) * (1 - 0.75 * k); for (const d of [-1, 1]) _hdVert(part, at(x, u + d * w, 0.00022), col, 9, 0); }
  for (let i = 0; i < n; i++) { const e = base + i * 2; part.idx.push(e, e + 2, e + 1, e + 1, e + 2, e + 3); }
}

(function () {
  const add = _hdAdd, sub = _hdSub, mul = _hdMul, unit = _hdUnit, lit = handLit, mix = handMix, TAU = 6.2832, GOLD = 2.39996;
  const C = {}, hex = (h) => C[h] || (C[h] = handRgb(h)), own = (h, through) => lit(hex(h), through == null ? 0.15 : through);
  const near = (c, by, rnd) => mul(c, 1 - by + 2 * by * rnd());
  const line = (part, pts, r0, r1, sides, c) => handTube(part, pts, (k) => r0 + (r1 - r0) * k, sides, c, 0);

  // The yellow of a leaf going over, on this plant's green.
  const pale = (t, much) => [t * (1 + 0.85 * much), t * (1 + 0.24 * much), t * (1 - 0.4 * much)];

  // ── Saline Shooting Star ───────────────────────────────────────────────────
  function shootingstar(B, o) {
    const { rnd, H, stage } = o, dead = stage === 'dry', s = Math.min(1.1, H / 0.2), crowns = 3, spoon = (x) => (x < 0.7 ? 0.13 + 0.87 * Math.pow(Math.sin(1.5708 * x / 0.7), 2.6) : Math.sqrt(Math.max(0, 1 - Math.pow((x - 0.7) / 0.305, 2.3))));
    for (let c = 0; c < crowns; c++) {
      const a0 = c * GOLD + 0.8 * rnd(), foot = [Math.cos(a0) * 0.02 * s, 0.002, Math.sin(a0) * 0.02 * s], n = B.n(8, 4);
      for (let i = 0; !dead && i < n; i++) {
        const k = i / (n - 1), az = a0 + i * GOLD + 0.4 * rnd(), el = 0.34 + 0.62 * k + 0.22 * rnd(), len = (0.094 - 0.026 * k) * (0.82 + 0.34 * rnd()) * s * (stage === 'leaf' ? 0.8 : 1), wid = len * (0.23 + 0.045 * rnd()), t = 0.84 + 0.24 * rnd(), old = stage === 'seed' ? 0.35 + 0.65 * rnd() : rnd() < 0.05 ? 0.6 : 0, ph = rnd() * 6, dir = handDir(az, el);
        const at = handSurface(add(foot, [Math.cos(az) * 0.004, 0, Math.sin(az) * 0.004]), dir, _hdTurn(handDir(az, el + 1.5708), dir, 0.5 * (rnd() - 0.5)), { len: len, wid: wid, profile: spoon, cup: 0.4, bend: (x) => 0.1 - (0.5 + 0.25 * (i % 3) / 2) * x * x, twist: (x) => 0.3 * (k - 0.5) * x, relief: (x, u) => Math.abs(u) * (0.12 + 0.09 * Math.sin(9 * x + ph)) });
        // (Smooth and dull, a little folded: one pale midrib, and no other line on it.)
        handSkin(B.leaf, at, B.n(12, 3), B.n(4, 2), (x, u) => { const v = t * (0.9 + 0.1 * x + 0.04 * u * u); return x < 0.16 && !old ? [v * 1.12, v * 1.02, v * 0.95] : pale(v, old); });
        if (B.whole()) handVein(B.leaf, at, [0.03, 0], [0.88, 0], 0.0011 * s, 5, mul(pale(t, old), 1.5), wid);
      }
      if (stage === 'leaf') continue;
      for (let e = 0, m = B.n(2, 1); e < m; e++) {
        const az = a0 + e * 2.6 + rnd(), long = H * (0.72 + 0.2 * rnd()), pts = handPath(foot, handDir(az, 1.22 + 0.16 * rnd()), handDir(az, 1.42), long, B.n(6, 2), 1), up = handAlong(pts, 1), red = own(dead ? '#a58a62' : stage === 'seed' ? '#9a7a4c' : '#8c4a3c', 0.2), low = own(dead ? '#a58a62' : '#9a9a5a', 0.2);
        handTube(B.pig, pts, (k) => (0.0014 - 0.0004 * k) * s, B.n(6, 3), (k) => lit(mix(low, red, k * 2.4), 0.2), 0);
        for (let j = 0, q = B.n(5 + ((c + e) % 3) * 1.5 | 0, 4); j < q; j++) {
          const share = (j + 0.5) / q, open = stage === 'flower' ? (share < 0.34 ? 3 : share < 0.88 ? 1 : 0) : stage === 'full' ? (share < 0.34 ? 1 : share < 0.7 ? 3 : 2) : 2, r = handRing(up.dir, j * GOLD + 0.4 * rnd(), 0.42 + 0.3 * rnd()), out = unit([r.r[0], 0, r.r[2]]);
          // A flower's thread arches over; when its seed is set the thread stands straight again.
          const hang = open === 1 ? unit(add(mul(out, 0.45 + 0.5 * rnd()), [0, -0.75, 0])) : open ? unit(add(mul(out, 0.22), [0, 1, 0])) : unit(add(out, [0, -0.5, 0]));
          const ped = handPath(up.at, r.t, hang, (open === 1 ? 0.034 : open ? 0.03 : 0.018) * (0.82 + 0.36 * rnd()) * s, B.n(6, 2), open === 1 ? 1.25 : 0.7), end = handAlong(ped, 1);
          line(B.pig, ped, 0.0006 * s, 0.00055 * s, B.n(4, 3), red);
          if (open === 1) shooter(B, end.at, unit(add(end.dir, mul(hang, 1.5))), s * (0.9 + 0.2 * rnd()), rnd);
          else if (open === 3) tuft(B, end.at, end.dir, s, rnd);
          else if (open) egg(B, end.at, end.dir, s, dead ? 2 : stage === 'seed' ? 1 : 0, rnd);
          else { handLathe(B.pig, end.at, end.dir, handEgg(0.0095 * s, 0.0021 * s, B.n(5, 2), 0.9, 0.9), B.n(7, 3), (k) => lit(mix(hex('#7c6a48'), hex('#b5559c'), k * 1.8), 0.3)); }
        }
      }
    }
  }
  // A flower that is over: its petals dried to a ragged violet tuft, a strip or two of it hanging, its thread straight again.
  function tuft(B, c, d, s, rnd) {
    handLathe(B.pig, c, d, [[0, 0.0008 * s], [0.0018 * s, 0.0021 * s], [0.0036 * s, 0.0019 * s]], B.n(7, 3), () => own('#6f4b3e', 0.2));
    for (let j = 0, m = B.n(10, 3); j < m; j++) {
      const hangs = j % 4 === 1, husk = j % 5 === 3, g = handRing(d, j * GOLD, hangs ? 0.8 + 0.5 * rnd() : 0.08 + 0.6 * rnd()), dark = husk ? hex('#9c8f7c') : mix(hex('#332c60'), hex('#5f4d9c'), rnd()), curl = hangs ? -1.3 - 1.2 * rnd() : 1.7 * (rnd() - 0.5), turn = 2.8 * (rnd() - 0.5);
      handSheet(B.pig, add(c, mul(d, 0.0026 * s)), g.t, g.n, { len: (0.0095 + 0.0055 * rnd()) * s, wid: (husk ? 0.0018 : 0.0034) * s, rows: B.n(5, 2), cols: 2, profile: handOutline(0.4, 0.5, 0.9, 0.9), cup: 1.1, bend: (x) => curl * x, twist: (x) => turn * x, col: (x) => lit(mix(dark, hex(husk ? '#d8ccaa' : '#8b80bb'), 0.6 * x), 0.3) });
    }
  }
  // One flower, from the end of its thread `c`, its beak along `a`.
  function shooter(B, c, a, s, rnd) {
    const back = mul(a, -1), turn = rnd() * TAU, R = 0.0023 * s, wide = 0.2 + 0.72 * rnd(), hue = rnd(), top = mix(hex('#d23c96'), hex('#b84db0'), hue), tip = mul(top, 0.94), white = hex('#fbeef4');
    handLathe(B.pig, sub(c, mul(a, 0.0032 * s)), a, [[0, 0.0007 * s], [0.0016 * s, 0.0019 * s], [0.0034 * s, 0.0024 * s]], B.n(8, 3), () => own('#6f4b3e', 0.2));
    for (let j = 0; j < 5; j++) {
      const g = handRing(back, turn + (j + 0.5) / 5 * TAU, 0.45);
      if (B.whole()) handKite(B.pig, add(c, mul(g.r, R * 0.9)), g.t, _hdCross(g.t, g.n), 0.0042 * s, 0.0017 * s, 0.35, own('#75523f'), own('#8a7a4a'));
      const r = handRing(back, turn + j / 5 * TAU, wide + 0.14 * rnd()), l = 0.0172 * s * (0.92 + 0.16 * rnd()), v = 0.93 + 0.14 * rnd();
      handSheet(B.pig, add(c, add(mul(r.r, R), mul(a, 0.0006 * s))), r.t, mul(r.n, -1), { len: l, wid: 0.0071 * s, rows: B.n(8, 2), cols: B.n(4, 1), profile: handOutline(0.54, 0.36, 0.72, 0.9), cup: 0.55, bend: (x) => -0.35 + 0.75 * x, twist: (x) => 0.5 * x * (j % 2 ? 1 : -0.4),
        col: (x, u) => lit(mul(x < 0.07 ? mix(white, top, 0.55) : mix(top, tip, x), v * (1 - 0.09 * (1 - Math.abs(u)))), 0.7), back: (x, u) => mul(x < 0.07 ? mix(white, top, 0.5) : top, v * (0.9 - 0.08 * (1 - Math.abs(u)))) });
    }
    // The mouth: a pale rim close against the petals, one wavy maroon line, then a yellow tube as long as the beak it holds.
    const y0 = hex('#f7c52c'), dark = hex('#2b1a30'), whole = B.whole(), Ly = 0.0058 * s;
    handLathe(B.pig, add(c, mul(a, 0.0003 * s)), a, whole ? [[0, R * 1.02], [0.0005 * s, R * 1.2], [0.0016 * s, R * 1.2], [0.0024 * s, R * 1.04], [0.0042 * s, R * 0.9], [Ly, R * 0.74], [Ly + 0.0003 * s, R * 0.5]] : [[0, R * 1.1], [Ly, R * 0.74], [Ly + 0.0003 * s, R * 0.4]], B.n(14, 4), (k) => lit(k < 0.06 ? white : k > 0.5 ? mul(y0, 0.95) : y0, 0.35));
    if (whole) { const wave = []; for (let i = 0; i <= 20; i++) wave.push(add(add(c, mul(a, (0.0014 + 0.00036 * Math.sin(i / 2 * Math.PI)) * s)), mul(handRing(a, turn + i / 20 * TAU, 0).r, R * 1.21))); handTube(B.pig, wave, 0.00027 * s, 3, own('#961f2e', 0.2), 0); }
    // The beak: five near-black anthers shut on each other to one point, the seams between them showing.
    if (!whole) handLathe(B.pig, add(c, mul(a, Ly)), a, [[0, R * 0.5], [0.0062 * s, R * 0.12]], 4, () => own('#2b1a30', 0.05));
    else for (let j = 0; j < 5; j++) { const g = handRing(a, turn + (j + 0.5) / 5 * TAU, -0.11); handLathe(B.pig, add(add(c, mul(a, Ly)), mul(g.r, R * 0.36)), g.t, [[0, R * 0.29], [0.0022 * s, R * 0.31], [0.0048 * s, R * 0.19], [0.0064 * s, R * 0.05]], 6, (k, w) => lit(mul(dark, Math.sin(w) > 0 ? 1.6 : 0.8), 0.05)); }
    if (whole) handSliver(B.pig, add(c, mul(a, Ly + 0.0056 * s)), a, _hdPerp(a), 0.0036 * s, 0.0007 * s, 0, own('#7d3a55'), own('#c98a7a'));
  }
  // A seed vessel standing up, what is left of its flower on the end. age 0 green, 1 ripe, 2 straw and open.
  function egg(B, c, d, s, age, rnd) {
    const body = [['#9db05f', '#b9c17e'], ['#a8854e', '#c7a86a'], ['#8b6a45', '#b1946a']][age], len = 0.0116 * s;
    for (let j = 0; j < 5 && B.whole(); j++) { const g = handRing(d, j / 5 * TAU, 0.75); handKite(B.pig, c, g.t, _hdCross(g.t, g.n), 0.0036 * s, 0.0015 * s, 0.4, own(body[0]), own('#8a5a44')); }
    handLathe(B.pig, c, d, age === 2 ? [[0, 0.001 * s], [0.002 * s, 0.0025 * s], [0.007 * s, 0.0027 * s], [len, 0.0019 * s]] : handEgg(len, 0.0027 * s, B.n(6, 2), 0.86, 0.72), B.n(8, 3), (k) => lit(mix(hex(body[0]), hex(body[1]), k), 0.2));
    if (age < 2) handSliver(B.pig, add(c, mul(d, len * 0.96)), d, _hdPerp(d), (0.0045 + 0.002 * rnd()) * s, 0.0006 * s, 0, own('#8d7a4c'), own('#6a4a3a'));      // (the thread it was fertilised by)
  }

  // ── Pink Pyrola ────────────────────────────────────────────────────────────
  // Half the outline of its leaf, from the tip round to the notch.
  const ROUND = (n) => { const out = []; for (let i = 0; i <= n; i++) { const t = Math.PI * 0.985 * Math.pow(i / n, 0.95); out.push([0.5 * Math.pow(Math.sin(t), 0.84), 0.47 + 0.53 * Math.cos(t)]); } out[0][0] = 0; return out; };
  function coin(B, at, dir, up, L, wide, tint, rnd) {
    const ph = rnd() * 6, cup = 0.03 + 0.09 * rnd(), nod = 0.04 + 0.1 * rnd(), n = B.n(18, 5), edge = ROUND(n).map(([x, y], i) => { const w = 1 + (i ? 0.012 * Math.cos(i * 3.1) : 0); return [x * L * wide * w, y * L * w]; });
    handRays(B, B.leaf, at, dir, up, { edge: edge, rings: B.n(4, 1), rise: (x, y) => x * x / L * cup * 2.6 + L * (0.05 * Math.sin(Math.max(0, y) / L * 3.1) - nod * y * y / L / L) + x * 0.04 * Math.sin(ph + y / L * 7), tint: (x, y, f) => mul(tint, (0.92 + 0.1 * f)),
      uv: (x, y, s) => { const e = y / L, h = 0.5 * L * wide * Math.sqrt(Math.max(0.05, 1 - Math.pow((e - 0.46) / 0.56, 2))); return [s * Math.min(1, x / h), 0.04 + 0.6 * Math.max(0, e)]; } });
  }
  function pyrola(B, o) {
    const { rnd, H, W, stage } = o, s = Math.min(1.1, H / 0.25), rosettes = 5, winter = stage === 'dry';
    for (let c = 0; c < rosettes; c++) {
      const a0 = c * GOLD + 0.6 * rnd(), R = W * 0.35 * Math.sqrt((c + 0.15) / rosettes), foot = [Math.cos(a0) * R, 0.003, Math.sin(a0) * R], n = B.n(c ? 6 : 7, 3);
      // (Its blades lie nearly flat and over one another, their stalks mostly hidden.)
      for (let i = 0; i < n; i++) {
        const k = i / (n - 1), az = a0 + i * GOLD + 0.3 * rnd(), l = (0.018 + 0.016 * rnd()) * s * (1 - 0.35 * k), pts = handPath(foot, handDir(az, 0.55 + 0.4 * k), handDir(az, 0.1 + 0.2 * k), l, B.n(4, 1), 1), e = handAlong(pts, 1), t = 0.84 + 0.3 * rnd(), L = (0.043 + 0.011 * rnd() - 0.009 * k) * s;
        line(B.pig, pts, 0.0011 * s, 0.0009 * s, B.n(5, 3), own(i % 3 ? '#a04a44' : '#93703f', 0.25));
        const el = 0.03 + 0.14 * k + 0.09 * rnd(), old = !winter && c && i === 0 && rnd() < 0.4 ? 0.7 : 0, dir = handDir(az + 0.4 * (rnd() - 0.5), el);
        coin(B, e.at, dir, _hdTurn(handDir(az, el + 1.5708), dir, 0.18 * (rnd() - 0.5)), L, 0.96 + 0.12 * rnd(), winter ? [t * 1.16, t * 0.8, t * 0.86] : old ? pale(t, old) : [t, t, t], rnd);
      }
      if (stage === 'leaf' || c === 2 || (c > 2 && !B.whole())) continue;
      const az = a0 + 2.2, tall = H * (0.86 + 0.16 * rnd()), pts = handPath(foot, handDir(az, 1.3 + 0.1 * rnd()), handDir(az + 2.4, 1.36), tall, B.n(9, 3), 1), stem = own(winter ? '#6e4a38' : ['#b87868', '#9d8a58', '#c08070'][c % 3], 0.25), m = B.n(15 + c, 6);
      handTube(B.pig, pts, (k) => (0.0012 - 0.0005 * k) * s, B.n(6, 3), (k) => (winter ? stem : lit(mix(hex('#a4865a'), stem, k * 2), 0.2)), 0);
      for (let i = 0; i < m; i++) {
        const x = i / (m - 1), y = stage === 'seed' || winter ? (Math.floor(i / 3) * 3 + 0.5 * (i % 3)) / (m - 1) : x, at = handAlong(pts, 0.56 + 0.44 * Math.pow(y, 0.95)), r = handRing(at.dir, i * GOLD, 1.2), out = unit([r.r[0], 0, r.r[2]]), full = stage === 'flower' ? (x < 0.74 ? 1 : 0) : stage === 'bud' ? (x < 0.3 ? 1 : 0) : stage === 'full' ? (x > 0.42 ? 1 : 2) : 2;
        const drop = unit(add(mul(out, 0.75), [0, full ? -0.72 : -0.95, 0])), ped = handPath(at.at, r.t, drop, (0.0068 - 0.0026 * x) * s, B.n(3, 1), 1), e = handAlong(ped, 1);
        line(B.pig, ped, 0.0006 * s, 0.0006 * s, B.n(4, 3), stem);
        if (B.whole()) handKite(B.pig, at.at, unit(add(r.t, [0, -0.3, 0])), _hdCross(r.t, r.n), 0.0055 * s, 0.0014 * s, 0.4, own(winter ? '#6e4a38' : '#b98a70'), own(winter ? '#6e4a38' : '#a8604e'));
        if (full === 1) bowl(B, e.at, drop, s * (0.94 + 0.14 * rnd()), rnd, x);
        else if (full === 2) pot(B, e.at, drop, s, winter ? 2 : stage === 'seed' ? 1 : 0, rnd);
        else { const b = (0.0031 - 0.0011 * Math.max(0, x - 0.6) * 2) * s; handLathe(B.pig, sub(e.at, mul(drop, 0.0004)), drop, handEgg(b * 2, b, B.n(6, 3), 0.95, 0.52), B.n(10, 4), (k, w) => lit(mul(mix(hex('#b8487a'), hex('#e39ab4'), k * 0.9), 1 + 0.08 * Math.sin(w * 5)), 0.4)); }
      }
      // Its tip: a tuft of bracts.
      const e = handAlong(pts, 1); for (let j = 0; j < 3 && B.whole(); j++) { const g = handRing(e.dir, j * 2.1, 0.4); handKite(B.pig, e.at, g.t, _hdCross(g.t, g.n), 0.004 * s, 0.0014 * s, 0.4, stem, stem); }
    }
  }
  // One flower: a nodding open cup of five round-ended petals, `a` the way it looks. high: how far up the stalk it hangs.
  function bowl(B, c, a, s, rnd, high) {
    // White at the foot of a petal, rose over its outer half and down its edges, deepest in the top flowers.
    const turn = rnd() * TAU, inn = hex('#fdf2f4'), ground = hex('#fbecef'), rose = mix(hex('#ea9ab6'), hex('#d65f8b'), 0.1 + 0.55 * high + 0.35 * rnd()), flush = (x, u) => Math.max(0, Math.min(1, (x + 0.34 * Math.abs(u) - 0.38) / 0.52));
    for (let j = 0; j < 5; j++) {
      const g = handRing(a, turn + (j + 0.5) / 5 * TAU, 1.75), r0 = handRing(a, turn + j / 5 * TAU, 0), loose = 0.16 * rnd() + 0.2 * Math.max(0, -r0.r[1]), r = handRing(a, turn + j / 5 * TAU, 1.36 + 0.5 * loose);
      if (B.whole()) handKite(B.pig, sub(c, mul(a, 0.0005 * s)), handRing(a, turn + (j + 0.5) / 5 * TAU, 1.42).t, _hdCross(g.t, g.n), 0.0024 * s, 0.0018 * s, 0.35, own('#b98a72'), own('#b0605a'));
      handSheet(B.pig, add(c, mul(r.r, 0.0009 * s)), r.t, r.n, { len: 0.0088 * s, wid: 0.0076 * s, rows: B.n(8, 2), cols: B.n(6, 2), profile: (x) => (x < 0.62 ? 0.32 + 0.68 * Math.pow(Math.sin(1.5708 * x / 0.62), 1.1) : Math.sqrt(Math.max(0, 1 - Math.pow((x - 0.62) / 0.4, 2.5)))), cup: (x) => 1.0 - 0.15 * x, bend: (x) => (1.02 - loose) * (1 - Math.exp(-3.4 * x)),
        col: (x, u) => lit(mix(inn, rose, 0.62 * flush(x, u)), 0.75), back: (x, u) => mix(ground, rose, 0.96 * flush(x, u)) });
    }
    handLathe(B.pig, c, a, handEgg(0.0034 * s, 0.0019 * s, B.n(4, 2), 0.8, 0.6), B.n(8, 3), () => own('#a9b46a', 0.25));
    if (!B.whole()) return;
    for (let j = 0; j < 9; j++) { const g = handRing(a, turn + 0.4 * j - 1.6, 0.55 + 0.12 * (j % 3)); handKite(B.pig, add(c, mul(g.r, 0.0012 * s)), g.t, _hdCross(g.t, g.n), 0.0046 * s, 0.0011 * s, 0.72, own('#e9cbb8', 0.4), own('#b2485a', 0.3)); }
    trunk(B, c, a, s, '#e8b9ae', '#c9d08a');
  }
  // The style, bent down and then up at its end like a small trunk.
  function trunk(B, c, a, s, h0, h1) {
    const side = unit(add([0, -1, 0], mul(a, 0.2))), up = unit(add(a, mul(side, -0.15))), pts = handPath(add(c, mul(a, 0.0026 * s)), unit(add(side, mul(a, 0.45))), up, 0.0102 * s, 6, 1.2), e = handAlong(pts, 1);
    handTube(B.pig, pts, (k) => (0.0004 + 0.00016 * k * k) * s, 5, (k) => lit(mix(hex(h0), hex(h1), k), 0.4), 0);
    handLathe(B.pig, e.at, e.dir, [[0, 0.0009 * s], [0.0004 * s, 0.001 * s], [0.0008 * s, 0]], 6, () => own(h1, 0.3));
  }
  function pot(B, c, a, s, age, rnd) {
    const h = [['#8f9a55', '#a88a5c'], ['#74493b', '#95674f'], ['#5b3b2a', '#7d5539']][age], n = B.n(5, 2), prof = handEgg(0.0044 * s, 0.0036 * s, n, 0.8, 0.55);
    handLathe(B.pig, c, a, prof, B.n(10, 4), (k, w) => lit(mul(mix(hex(h[0]), hex(h[1]), k), Math.sin(w * 5) > 0.3 ? 1.12 : 0.86), 0.12));
    if (!B.whole()) return;
    for (let j = 0; j < 5; j++) { const g = handRing(a, j / 5 * TAU, 1.35); handKite(B.pig, c, g.t, _hdCross(g.t, g.n), 0.0042 * s, 0.002 * s, 0.35, own(h[0]), own(h[1])); }
    trunk(B, c, a, s * 0.72, h[1], h[0]);
  }

  // ── Round-leaved Sundew ────────────────────────────────────────────────────
  function sundew(B, o) {
    const { rnd, H, W, stage } = o, s = Math.min(1.15, H / 0.1), rosettes = 5, sleep = stage === 'rest';
    for (let c = 0; c < rosettes; c++) {
      const a0 = c * GOLD + rnd(), R = W * 0.34 * Math.sqrt((c + 0.1) / rosettes), foot = [Math.cos(a0) * R, 0.002, Math.sin(a0) * R], n = B.n(9, 5), sun = rnd();
      if (sleep) { winterbud(B, foot, s, rnd); continue; }
      for (let i = 0; i < n; i++) {
        const k = i / (n - 1), az = a0 + i * GOLD + 0.4 * rnd(), el = 0.24 + 0.95 * k * k + 0.24 * rnd(), l = (0.029 - 0.011 * k) * (0.76 + 0.44 * rnd()) * s * (stage === 'leaf' ? 0.72 : 1), pts = handPath(foot, handDir(az, el + 0.12), handDir(az, el + 0.05), l, B.n(4, 1), 1), e = handAlong(pts, 1), rosy = stage === 'seed' ? 0.6 + 0.4 * rnd() : sun > 0.8 ? 0.5 + 0.4 * rnd() : 0.05 + 0.28 * rnd();
        // (In summer the pad is amber to yellow-green and only its hairs are red; the pad reddens as the year goes over.)
        handTube(B.leaf, pts, (x) => (0.00055 + 0.0004 * x) * s, B.n(5, 3), (x) => mix([1.25, 1.0, 0.62], [1.6, 0.36, 1.0], Math.min(1, rosy + 0.3 - 0.35 * x)), 0);
        if (k > 0.86) { pad(B, e.at, e.dir, handDir(az, el + 1.25), 0.0029 * s, rosy, rnd, true); continue; }
        const face = _hdTurn(handDir(az, el + 1.6 - 1.05 * rnd()), e.dir, 1.1 * (rnd() - 0.5));
        pad(B, e.at, e.dir, face, (0.0044 + 0.001 * rnd()) * s, rosy, rnd, false);
      }
      if (stage === 'leaf' || c === 3) continue;
      stalk(B, foot, a0 + 1.1, H * (0.9 + 0.22 * rnd()), stage, s, rnd);
      if (c === 0 && B.whole()) stalk(B, foot, a0 + 3.6, H * (0.74 + 0.1 * rnd()), stage, s, rnd);
    }
  }
  // A pad and its hairs, each with its drop. rosy: how red the pad itself is. shut: a young one, still a half-closed cup.
  function pad(B, at, dir, up, r, rosy, rnd, shut) {
    const z = unit(up), y = unit(sub(dir, mul(z, _hdDot(dir, z)))), x = _hdCross(z, y), mid = add(at, mul(y, r * 0.82)), P = B.leaf, whole = B.whole(), deep = shut ? 1.9 : 1, body = mix([1.02, 1.08, 0.78], [1.62, 0.98, 0.4], rnd());
    const col = (f, a) => { const spot = whole && Math.sin(a * 7 + f * 19) > 0.35 ? 0.2 : 0; return mul(mix(body, [1.8, 0.2, 1.45], Math.min(1, rosy * (0.6 + 0.4 * f) + 0.32 * f * f + spot)), 0.94 + 0.08 * f); };
    handLathe(P, sub(mid, mul(z, r * 0.24)), z, [[0, 0], [r * 0.03, r * 0.62], [r * 0.2 * deep, r * 1.03], [r * 0.33 * deep, r * (shut ? 0.88 : 1)], [r * 0.28 * deep, r * 0.62], [r * 0.2, 0]], B.n(16, 6), (f, a) => col(1 - 2 * Math.abs(f - 0.5), a));      // (reddest at its rim)
    // Half of its hairs stand on the rim and lie out from it, nearly as long as the pad is wide to its middle; the rest are
    // short and upright, all over it.
    const n = B.n(shut ? 44 : 86, 7), brim = whole ? (shut ? 24 : 48) : 7;
    for (let i = 0; i < n; i++) {
      const out = i < brim, f = out ? 0.9 + 0.1 * rnd() : 0.86 * Math.sqrt((i - brim + 0.6) / (n - brim)), a = out ? i / brim * TAU + 0.14 * rnd() : i * GOLD, q = add(mul(x, Math.cos(a)), mul(y, Math.sin(a)));
      const lean = (out ? 1.02 + 0.62 * rnd() : 0.75 * f * f + 0.2 * rnd()) * (shut ? 0.45 : 1), t = unit(add(mul(z, Math.cos(lean)), mul(q, Math.sin(lean)))), l = r * (out ? 0.72 + 0.42 * rnd() : 0.24 + 0.24 * f * f);
      const p0 = add(add(mid, mul(q, r * f * (shut ? 0.88 : 0.98))), mul(z, r * (0.04 + (shut ? 0.32 : 0.06) * f))), p1 = add(p0, mul(t, l)), w = _hdPerp(t);
      if (whole) hair(B.pig, p0, p1, w, out ? 0.0005 : 0.00044, out ? 0.00026 : 0.00022, own('#b3203a', 0.45), own('#d2334d', 0.6)); else handSliver(B.pig, p0, t, w, l, out ? 0.00055 : 0.0004, 0, own('#bb2440', 0.5), own('#d63a52', 0.6));
      if (whole) drop(B, p1, t, out ? 0.00034 + 0.00009 * rnd() : 0.00025 + 0.00007 * rnd(), out ? 5 : 3);
    }
  }
  // A hair that keeps some of its width to its end: a sliver comes to a point, and its drop would hang in the air.
  function hair(P, a, b, side, w0, w1, c0, c1) {
    const at = P.pos.length / 3; for (const [p, w, c] of [[a, w0, c0], [b, w1, c1]]) for (const d of [-0.5, 0.5]) _hdVert(P, add(p, mul(side, d * w)), c, 9, 0);
    P.idx.push(at, at + 2, at + 1, at + 1, at + 2, at + 3);
  }
  // A hair's end: a red knob in a clear bead, a fourteenth as wide as the pad. The bead takes the knob's red, and the sky is
  // one white spark on the side that looks up.
  function drop(B, c, t, r, m) {
    const P = B.pig, base = P.pos.length / 3, u = _hdPerp(t), v = _hdCross(t, u), red = hex('#c92f4a'), sky = hex('#fff4f3'), of = (d) => lit(mix(red, sky, Math.pow(Math.max(0, 0.5 + 0.5 * d[1]), 4)), 0.85);
    _hdVert(P, sub(c, mul(t, r)), of(mul(t, -1)), 9, 0); for (let j = 0; j < m; j++) { const a = j / m * TAU, q = add(mul(u, Math.cos(a)), mul(v, Math.sin(a))); _hdVert(P, add(c, mul(q, r)), of(q), 9, 0); } _hdVert(P, add(c, mul(t, r)), of(t), 9, 0);
    for (let j = 0; j < m; j++) { const a = base + 1 + j, b = base + 1 + (j + 1) % m; P.idx.push(base, b, a, base + 1 + m, a, b); }
  }
  // The flower stalk: straight below, its end curled over, and what it carries in one row along the outside.
  function stalk(B, foot, az, tall, stage, s, rnd) {
    const old = stage === 'seed', curl = old ? 0.12 : stage === 'full' ? 1.2 : 2.6, pts = handPath(foot, handDir(az, 1.5), handDir(az, 1.42), tall * 0.72, B.n(5, 2), 1), top = handAlong(pts, 1), n = B.n(10, 3), len = tall * (old ? 0.3 : 0.27);
    let p = top.at; const side = handDir(az, 0), arm = [p.slice()];
    for (let i = 1; i <= n; i++) { const k = i / n, a = 1.42 - curl * Math.pow(k, 1.2) * (0.85 + 0.25 * k); p = add(p, mul(add(mul(side, Math.cos(a)), [0, Math.sin(a), 0]), len / n)); arm.push(p); }
    const red = own(old ? '#6b3a2a' : '#9c3f34', 0.2), green = own(old ? '#6b3a2a' : '#a8934a', 0.25), all = pts.concat(arm.slice(1));
    handTube(B.pig, all, (k) => (0.0006 - 0.00018 * k) * s, B.n(5, 3), (k) => lit(mix(red, green, (k - 0.55) * 1.8), 0.2), 0);
    const m = B.n(8, 3), bend = old ? 9 : stage === 'full' ? 0.62 : 0.3;
    for (let i = 0; i < m; i++) {
      const k = 0.06 + 0.94 * i / (m - 1), q = handAlong(arm, k), out = unit(add(_hdTurn(q.dir, _hdCross(side, [0, 1, 0]), -1.05), mul(q.dir, 0.6))), at = add(q.at, mul(out, 0.0012 * s)), d = unit(add(out, mul(q.dir, 0.7)));
      line(B.pig, [q.at, at], 0.0004 * s, 0.0004 * s, 3, green);
      if (!old && Math.abs(k - bend) < 0.5 / m + 0.02) { whitestar(B, add(at, mul(d, 0.002 * s)), unit(add(d, [0, 0.4, 0])), s, rnd); continue; }
      const pod = old || k < bend, l = (pod ? 0.0052 : 0.0044 - 0.0016 * k) * s;
      handLathe(B.pig, at, d, handEgg(l, l * 0.35, B.n(5, 2), 0.88, 0.75), B.n(7, 3), (x) => lit(mix(hex(old ? '#4a2c20' : '#a0ab5a'), hex(old ? '#7a5238' : pod ? '#8a6a44' : '#c5cd8a'), x), 0.2));
    }
  }
  function whitestar(B, c, a, s, rnd) {
    const turn = rnd() * TAU, W0 = hex('#fdfdfa');
    for (let j = 0; j < 5; j++) { const r = handRing(a, turn + j / 5 * TAU, 1.2); handSheet(B.pig, c, r.t, r.n, { len: 0.0047 * s, wid: 0.003 * s, rows: B.n(6, 2), cols: B.n(4, 2), profile: handOutline(0.62, 0.22, 0.5, 0.9), cup: 0.5, bend: [0, 0.3], col: (x) => lit(mix(hex('#dfe6b8'), W0, x * 4), 0.75) }); }
    handLathe(B.pig, c, a, handEgg(0.0026 * s, 0.0016 * s, 3, 0.9, 0.6), B.n(7, 4), () => own('#c0cb62', 0.3));
    for (let j = 0; j < 5 && B.whole(); j++) { const g = handRing(a, turn + (j + 0.5) / 5 * TAU, 0.5); handSliver(B.pig, c, g.t, g.n, 0.0032 * s, 0.0007 * s, 1, own('#f4f4e6', 0.5), own('#f3e9a2', 0.5)); }
  }
  function winterbud(B, foot, s, rnd) {
    handLathe(B.pig, foot, [0, 1, 0], handEgg(0.007 * s, 0.0032 * s, B.n(5, 3), 0.8, 0.7), B.n(8, 4), (k) => lit(mix(hex('#6d6a34'), hex('#8f9a48'), k), 0.2));
    for (let i = 0, m = B.n(7, 3); i < m; i++) { const az = i * GOLD, l = 0.016 * s * (0.7 + 0.5 * rnd()); line(B.pig, [foot, add(foot, [Math.cos(az) * l, 0.0014, Math.sin(az) * l])], 0.0005, 0.0004, 3, own('#3f2b22')); handStar(B.pig, add(foot, [Math.cos(az) * l, 0.002, Math.sin(az) * l]), [0, 1, 0], az, 6, [0.0032 * s, 0.0008], [0.0018 * s, 0], own('#4a3227'), own('#5c4032')); }
  }

  const died = (p, month) => typeof diedBack === 'function' && diedBack(p, month), young = (p) => (p.opacity == null ? 1 : p.opacity) < 0.25;
  const phase = (p, month, start, end) => handPhase(month, p.bloom_start || start, p.bloom_end || end);
  const stage = (p, month) => { if (died(p, month)) return 'dry'; if (young(p)) return 'leaf'; const ph = phase(p, month, 5, 6); return ph < -2.5 ? 'dry' : ph < 0 ? 'leaf' : ph < 0.99 ? 'flower' : ph <= 1 ? 'full' : ph < 2.5 ? 'seed' : 'dry'; };
  HAND_MODELS['primula pauciflora'] = { key: 'primula pauciflora', variants: 2, leaf: '#5d7c49', skin: 'glaucous', stage: stage, rises: { leaf: true }, card: { texel: 0.002 }, build: shootingstar };
  HAND_MODELS['pyrola asarifolia'] = { key: 'pyrola asarifolia', variants: 2, leaf: '#4f8438', card: { texel: 0.002 }, build: pyrola,
    stage: (p, month) => { if (died(p, month)) return 'dry'; if (young(p)) return 'leaf'; const ph = phase(p, month, 6, 8); return ph < -2.5 ? 'dry' : ph < 0 ? 'leaf' : ph < 0.01 ? 'bud' : ph < 0.99 ? 'flower' : ph <= 1 ? 'full' : ph < 4.5 ? 'seed' : 'dry'; } };
  HAND_MODELS['drosera rotundifolia'] = { key: 'drosera rotundifolia', variants: 2, leaf: '#a3a345', card: { texel: 0.0016 }, build: sundew,
    stage: (p, month) => { if (died(p, month)) return 'rest'; if (young(p)) return 'leaf'; const ph = phase(p, month, 7, 8); return ph < -3.5 || ph > 3.5 ? 'rest' : ph < 0 ? 'leaf' : ph < 0.99 ? 'flower' : ph <= 1 ? 'full' : 'seed'; } };
})();

// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── How a tree or a shrub branches (V4.67, F369) ────────────────────────────
//
// The owner, on Silverberry: "Should look more branched and like a shrub"; on
// Balsam Poplar: "Tree form is too skinny at maturity" ("I think the trunk and
// limbs"); and of eighteen woody plants reviewed, eleven were ticked for their
// habit. Until V4.67 a shrub was straight stems from one spot, each with
// straight branches off it and nothing that forked: poles under a haze.
//
// **This works from the leaves back to the ground.** A crown's leafy ends are
// set out first, evenly over the outline the catalogue records (`_hbEnds`).
// Each stem is given the ends nearest its own line. Then a stem that carries
// many goes toward the middle of them, forks, and each arm goes on toward the
// middle of its share, and so on until an arm carries one (`_hbAxis`). So the
// outline is met by construction, no part of a crown is bare because chance
// sent no branch there, and there is a fork wherever wood divides. Wood is as
// thick as the ends beyond it ask: the pipe rule, whose power is worked out
// from what the stem is at the ground and what a twig is at its end.
//
// A row says how a species does it, in numbers read off photographs of whole
// plants and bare branches (docs/plans/V4.67-how-they-branch.md says which):
//
//   stems   times the recorded number of stems, where photographs show another
//   foot    how far apart they stand at the ground, a share of the crown's radius
//   uneven  how unequal they are, 0 to 1
//   thick   times the thickness the pipe estimate gives (WOODY_PIPE, TRUNK_PIPE)
//   rise    how much steeper a stem sets out than it goes on
//   first   how far toward the middle of its ends a stem goes before it forks
//   fork    the same for the forks after it: [by the foot, by the ends]
//   share   what the lesser arm takes of the ends: [by the foot, by the ends];
//           a half is an even fork, less is a leader with side branches
//   angle   how wide an arm leaves, radians
//   part    how much the other turns away from it: 0 runs straight on, 1 an even Y
//   pair    side branches leave in twos, opposite
//   crook   how far a branch wanders sideways between forks, a share of its length
//   up      how much its ends turn to the sky; `droop`, how far they then hang
//   fill    how far in from the outline ends are found, a share of its radius
//   lobe    how deep the outline's hollows are, the same
//   clump   how far what one branch carries draws together, away from its
//           neighbour's: the gaps in a crown, large between limbs and small
//           between twigs
//   jut     how far a branch's share stands out of the outline or short of it
//   wand    the share of ends that have run up past the rest
// and a tree's, whose trunk runs on up through its crown:
//   limbs   how many main limbs one trunk has when grown
//   limb    how steeply the lowest and the topmost leave it, radians up
//   bole    how much of its girth the trunk loses by its lowest limb
//
// Every number is an estimate and a stated one (P9). A species with no row
// takes its growth form's.

const HABIT_FORMS = {
  clump:   { foot: 0.15, uneven: 0.55, thick: 1.1, rise: 0.35, first: 0.34, fork: [0.46, 0.55], share: [0.3, 0.44], angle: 0.55, part: 0.45, crook: 0.1, up: 0.7, droop: 0, fill: 0.5, lobe: 0.12, clump: 0.1, jut: 0.22, wand: 0.1 },
  thicket: { foot: 0.42, uneven: 0.5, thick: 1, rise: 0.4, first: 0.3, fork: [0.44, 0.55], share: [0.3, 0.42], angle: 0.6, part: 0.4, crook: 0.12, up: 0.8, droop: 0, fill: 0.55, lobe: 0.12, clump: 0.1, jut: 0.22, wand: 0.1 },
  arching: { foot: 0.16, uneven: 0.4, thick: 1, rise: 0.8, first: 0.4, fork: [0.4, 0.5], share: [0.24, 0.36], angle: 0.7, part: 0.2, crook: 0.1, up: 0.5, droop: 0.25, fill: 0.5, lobe: 0.12, clump: 0.1, jut: 0.2, wand: 0.12 },
  mat:     { foot: 0.2, uneven: 0.4, thick: 1, rise: 0, first: 0.35, fork: [0.4, 0.5], share: [0.28, 0.4], angle: 0.7, part: 0.3, crook: 0.12, up: 0.7, droop: 0, fill: 0.5, lobe: 0.12, clump: 0.08, jut: 0.15, wand: 0.05 },
  tree:    { uneven: 0.4, thick: 1.15, rise: 0, first: 0.36, fork: [0.42, 0.52], share: [0.28, 0.42], angle: 0.6, part: 0.35, crook: 0.09, up: 0.5, droop: 0, fill: 0.5, lobe: 0.12, clump: 0.12, jut: 0.25, wand: 0.06,
             limbs: 24, limb: [0.45, 0.95], bole: 0.2 },
};

// By species over its genus.
const HABITS = {
  'elaeagnus commutata': { foot: 0.5, uneven: 0.8, thick: 1.15, share: [0.24, 0.36], angle: 0.7, part: 0.3, crook: 0.14, up: 1, fill: 0.65, clump: 0.14, jut: 0.3 },
  'amelanchier alnifolia': { foot: 0.2, uneven: 0.9, share: [0.26, 0.4], angle: 0.42, part: 0.35, crook: 0.06, up: 1.3, clump: 0.14, jut: 0.3, wand: 0.18 },
  'cornus sericea': { foot: 0.2, uneven: 0.6, rise: 0, share: [0.4, 0.5], angle: 0.5, part: 0.9, crook: 0.05, up: 1, clump: 0.12, jut: 0.25 },
  viburnum: { foot: 0.18, pair: true, share: [0.4, 0.5], angle: 0.7, crook: 0.05, up: 0.8, clump: 0.12, jut: 0.25 },
  symphoricarpos: { foot: 0.25, pair: true, rise: 0.6, share: [0.4, 0.55], angle: 0.85, crook: 0.16, up: 0.6, droop: 0.3, fill: 0.55 },
  'salix discolor': { foot: 0.25, uneven: 0.9, share: [0.25, 0.4], angle: 0.5, crook: 0.12, up: 1.1, clump: 0.16, jut: 0.35, wand: 0.15 },
  'prunus virginiana': { foot: 0.18, uneven: 0.8, share: [0.26, 0.4], angle: 0.55, up: 0.8, clump: 0.14, jut: 0.3 },
  dasiphora: { foot: 0.12, share: [0.35, 0.45], angle: 0.5, crook: 0.12, up: 0.6, fill: 0.7, clump: 0.08, jut: 0.15, wand: 0.12 },
  rosa: { foot: 0.5, rise: 0.8, share: [0.22, 0.34], angle: 0.8, up: 0.7, droop: 0.25, fill: 0.6, clump: 0.12, jut: 0.3, wand: 0.2 },
};

const HABIT_PER_END = 5;                 // leafy branch ends to each twig that is drawn

const _hbLen = (a) => Math.hypot(a[0], a[1], a[2]);
const _hbDot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];

// The row a plant branches by: its species' over its genus's over its form's.
// None in Stylised, or for a plant told to be drawn by the general rules (a
// picture tool's switch), whose skeleton is the older one.
function woodyHabitFor(p) {
  const d = p && p.drawn;
  if (!d || p.by_rule || HABIT_FORMS.off) return null;
  const sp = (p.species || '').toLowerCase(), key = sp.indexOf(' ') > 0 ? sp : ((p.genus || '') + ' ' + sp).toLowerCase();
  const base = HABIT_FORMS[d.body === 'crown' ? 'tree' : d.form] || HABIT_FORMS.clump;
  return Object.assign({}, base, HABITS[key.split(' ')[0]] || {}, HABITS[key] || {});
}

// ── the leafy ends ──────────────────────────────────────────────────────────

// `n` ends over the crown, from the bottom of its outline to the top a golden
// angle apart, which is even whatever the outline; each a little out of its
// place, some of them inside. `h`: how long a leafy branch end is, whose leaves
// stand past its twig's end and so make the outline.
function _hbEnds(G, hb, n, h) {
  const { H, R } = G.P, rng = G.rng, K = 48, acc = [0], out = [];
  const wide = (t) => R * (G.env(_wdClamp(t, 0, 1)) || 0);       // (just under its lowest leaf an outline is no number)
  for (let i = 0; i < K; i++) {
    const a = wide((i + 0.02) / K), b = wide((i + 0.98) / K);
    acc.push(acc[i] + (a + b) / 2 * Math.hypot(b - a, H / K));
  }
  // Hollows in the outline: three slow waves across the crown.
  const waves = [0, 1, 2].map(() => ({ v: _lbUnit([rng() - 0.5, (rng() - 0.5) * 0.8, rng() - 0.5]), f: 2.4 + 2.6 * rng(), at: rng() * 6.283 }));
  const turn = rng() * 6.283, gap = Math.sqrt(6.283 * acc[K] / n);
  for (let i = 0, k = 0; i < n; i++) {
    const want = acc[K] * (i + 0.2 + 0.6 * rng()) / n;
    while (k < K - 1 && acc[k + 1] < want) k++;
    const t = (k + (want - acc[k]) / Math.max(1e-9, acc[k + 1] - acc[k])) / K, r = wide(t);
    const a = turn + i * 2.39996 + (rng() - 0.5) * 0.8 * gap / Math.max(r, gap), cs = Math.cos(a), sn = Math.sin(a);
    const slope = (wide(t + 0.03) - wide(t - 0.03)) / (0.06 * H), l = Math.hypot(1, slope), nr = 1 / l, ny = -slope / l;
    let w = 0;
    for (const o of waves) w += Math.cos(o.f * (o.v[0] * cs * r + o.v[1] * (t - 0.5) * H + o.v[2] * sn * r) / R + o.at) / 3;
    const deep = (hb.fill * Math.pow(rng(), 1.7) + hb.lobe * (0.5 - 0.5 * w)) * Math.min(r, 0.5 * H);
    const y = ny + hb.up * (0.7 + 0.6 * rng()) - hb.droop * r / R;
    const d = _lbUnit([cs * nr + (rng() - 0.5) * 0.35, y, sn * nr + (rng() - 0.5) * 0.35]);
    const s = Math.max(0, r - nr * deep), far = ((rng() < hb.wand ? 0.9 * rng() : 0) - 0.6) * h;             // (its leaves reach past its twig)
    const b = [cs * s + d[0] * far, t * H - ny * deep + d[1] * far, sn * s + d[2] * far];
    b[1] = Math.max(b[1], G.floor);
    out.push({ b, d });
  }
  return out;
}

// ── the branches ────────────────────────────────────────────────────────────

// The path from `a`, setting out along `d0`, to `b`, arriving along `d1`, as
// `k` more points of `pts`, thinning evenly to `r`.
function _hbBend(pts, rs, a, d0, b, d1, r, k) {
  const L = _hbLen(_lbAdd(b, a, -1)), r0 = rs[rs.length - 1];
  for (let j = 1; j <= k; j++) {
    const s = j / k, s2 = s * s, s3 = s2 * s, p = [0, 0, 0];
    for (let x = 0; x < 3; x++) {
      p[x] = (2 * s3 - 3 * s2 + 1) * a[x] + (s3 - 2 * s2 + s) * L * d0[x] + (3 * s2 - 2 * s3) * b[x] + (s3 - s2) * L * d1[x];
    }
    pts.push(p); rs.push(r0 + (r - r0) * s);
  }
}

// A round stem through `pts`, `rs` thick, its rings carried along it without a
// twist (`_crTube` turns each to the compass, which a stem that leans past 25
// degrees and back would wring).
function _hbTube(B, pts, rs, sides, shade) {
  const n = pts.length, base = B.pos.length / 3;
  let along = woodStart(B), u = null;                                 // 02f-bark.js
  for (let i = 0; i < n; i++) {
    const t = _lbUnit(_lbAdd(pts[Math.min(n - 1, i + 1)], pts[Math.max(0, i - 1)], -1));
    if (!u) u = _lbUnit(_lbCross(t, Math.abs(t[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0]));
    u = _lbUnit(_lbAdd(u, t, -_hbDot(u, t)));
    const v = _lbCross(t, u);
    if (i) along += woodGirths(pts[i - 1], pts[i], rs[i - 1], rs[i]);
    for (let k = 0; k < sides; k++) {
      const a = k * 6.2832 / sides, cs = Math.cos(a), sn = Math.sin(a), c = shade * (0.88 + 0.12 * cs);
      B.pos.push(pts[i][0] + (u[0] * cs + v[0] * sn) * rs[i], pts[i][1] + (u[1] * cs + v[1] * sn) * rs[i], pts[i][2] + (u[2] * cs + v[2] * sn) * rs[i]);
      B.col.push(c, c, c); B.wd.push(cs, sn, along, rs[i]);
    }
  }
  for (let i = 0; i < n - 1; i++) {
    for (let k = 0; k < sides; k++) {
      const a = base + i * sides + k, b = base + i * sides + (k + 1) % sides;
      B.idx.push(a, b, a + sides, b, b + sides, a + sides);
    }
  }
}

// One axis's wood: round while it is thick enough to be seen round, then a
// strip that faces the eye (02f-bark.js).
function _hbWood(G, pts, rs) {
  const shade = 0.6 + 0.32 * _wdClamp(pts[pts.length - 1][1] / G.P.H, 0, 1);
  let i = 0;
  while (i < pts.length && rs[i] >= G.tube) i++;
  if (i > 1) {
    const m = Math.min(pts.length, i + 1), r = rs[0];
    _hbTube(G.S, pts.slice(0, m), rs.slice(0, m), r > 0.09 ? 12 : r > 0.04 ? 9 : r > 0.018 ? 6 : r > 0.009 ? 5 : 4, shade);
    i = m - 1;
  } else i = 0;
  for (; i < pts.length - 1; i++) woodStrip(G.S, pts[i], pts[i + 1], rs[i], rs[i + 1], shade);
  if (G.canes) for (let k = 0; k < pts.length - 1; k++) if (rs[k] > 1.7 * G.twig) G.canes.push({ a: pts[k], b: pts[k + 1], ra: rs[k], rb: rs[k + 1] });    // for its prickles (22e-woodybark.js)
}

// `q`, brought back inside the outline if it has wandered out of it.
function _hbInside(G, q) {
  const { H, R } = G.P, r = Math.hypot(q[0], q[2]), most = 0.92 * R * Math.max(0.25, G.env(_wdClamp(q[1] / H, 0, 1)) || 0);
  if (r > most) { q[0] *= most / r; q[2] *= most / r; }
}

const _hbMid = (Q) => {
  const c = [0, 0, 0];
  for (const q of Q) { c[0] += q.b[0]; c[1] += q.b[1]; c[2] += q.b[2]; }
  return [c[0] / Q.length, c[1] / Q.length, c[2] / Q.length];
};

// The ends `Q` seen from `at` along `d`, shared between the arm that leaves
// and what goes on: cut across the way they are most spread. Returns the arms
// as [ends, which way it lies across `d`], the first the one that goes on.
function _hbPart(G, Q, at, d, share, pair) {
  const u = _lbUnit(_lbCross(d, Math.abs(d[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0])), w = _lbCross(d, u);
  const v = Q.map((q) => { const e = _lbUnit(_lbAdd(q.b, at, -1)); return [_hbDot(e, u), _hbDot(e, w), q]; });
  let mu = 0, mw = 0, uu = 0, ww = 0, uw = 0;
  for (const e of v) { mu += e[0] / v.length; mw += e[1] / v.length; }
  for (const e of v) { uu += (e[0] - mu) ** 2; ww += (e[1] - mw) ** 2; uw += (e[0] - mu) * (e[1] - mw); }
  const f = 0.5 * Math.atan2(2 * uw, uu - ww) + (G.rng() - 0.5) * 0.5, cs = Math.cos(f), sn = Math.sin(f), e = _lbMix(u, w, cs, sn);
  v.sort((x, y) => (x[0] - y[0]) * cs + (x[1] - y[1]) * sn);
  const n = v.length, k = _wdClamp(Math.round(n * share), 1, n - 1), of = (l) => l.map((x) => x[2]);
  if (pair && n > 3 && k >= 2) {
    const h = k >> 1;
    return [[of(v.slice(h, n - h)), null], [of(v.slice(n - h)), e], [of(v.slice(0, h)), _lbMix(e, e, -1, 0)]];
  }
  // The arm is whichever side leaves the rest more nearly ahead.
  const off = (l) => Math.hypot(l.reduce((s, x) => s + x[0], 0), l.reduce((s, x) => s + x[1], 0)) / l.length;
  const high = v.slice(n - k), low = v.slice(0, k), hi = off(v.slice(0, n - k)) <= off(v.slice(k));
  return hi ? [[of(v.slice(0, n - k)), null], [of(high), e]] : [[of(v.slice(k)), null], [of(low), _lbMix(e, e, -1, 0)]];
}

// What one arm carries, drawn together about its own middle and moved out or in
// along the arm, by how large a part of what forked it is.
function _hbGather(G, hb, Q, at, part) {
  if (Q.length < 3) return;
  const m = _hbMid(Q), k = hb.clump * Math.min(1, 2 - 2 * part);
  let wide = 0;
  for (const q of Q) wide += _hbLen(_lbAdd(q.b, m, -1)) / Q.length;
  const o = _lbUnit(_lbAdd(m, at, -1)), j = hb.jut * wide * (2 * G.rng() - 1) * Math.min(1, 2 - 2 * part);
  for (const q of Q) for (let x = 0; x < 3; x++) q.b[x] += (m[x] - q.b[x]) * k + o[x] * j;
  for (const q of Q) q.b[1] = Math.max(q.b[1], G.floor);
}

// One stem or limb from `at` along `d` that ends in the leafy ends `Q`, with
// everything it carries. `all`: how many ends the whole stem has, which says
// how far along its forking a fork is.
function _hbAxis(G, hb, at, d, Q, all) {
  const { H } = G.P, rng = G.rng, much = Math.log(Math.max(2, all)), todo = [{ at, d, Q, first: hb.first }];
  while (todo.length) {
    const x = todo.pop(), pts = [x.at], rs = [G.girth(x.Q.length)];
    let here = x.at, dir = x.d, set = x.Q, first = x.first;
    while (set.length > 1) {
      const lv = Math.log(set.length) / much, c = _hbMid(set), to = _lbAdd(c, here, -1), far = Math.max(1e-3, _hbLen(to));
      const f = first || hb.fork[1] + (hb.fork[0] - hb.fork[1]) * lv;
      const go = _lbUnit(_lbMix(dir, to, 0.45, 0.55 / far)), run = far * f * (0.72 + 0.56 * rng());
      first = 0;
      const u = _lbUnit(_lbCross(go, Math.abs(go[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0])), w = _lbCross(go, u), a = rng() * 6.283;
      const side = _lbMix(u, w, Math.cos(a), Math.sin(a)), end = _lbAdd(_lbAdd(here, go, run), side, run * hb.crook * (0.5 + rng()));
      end[1] = Math.max(end[1], Math.min(here[1], 0.03 * H));
      _hbInside(G, end);
      const on = _lbUnit(_lbMix(go, _lbUnit(_lbAdd(c, end, -1)), 0.5, 0.5));
      const [rest, ...arms] = _hbPart(G, set, end, on, hb.share[1] + (hb.share[0] - hb.share[1]) * lv, hb.pair);
      for (const [ends] of [rest, ...arms]) _hbGather(G, hb, ends, end, ends.length / set.length);
      const r = G.girth(rest[0].length), k = rs[rs.length - 1] >= G.tube ? _wdClamp(Math.round(run / (0.07 * H)), 1, 3) : run > 0.12 * H ? 2 : 1;
      _hbBend(pts, rs, here, dir, end, on, r, k);
      const th = hb.angle * (0.8 + 0.4 * rng());
      for (const [ends, e] of arms) todo.push({ at: end, d: _lbUnit(_lbMix(on, e, Math.cos(th), Math.sin(th))), Q: ends, first: 0 });
      const back = arms.length === 1 ? th * hb.part : 0;
      dir = back ? _lbUnit(_lbMix(on, arms[0][1], Math.cos(back), -Math.sin(back))) : on;
      here = end; set = rest[0];
    }
    // To its own end: a bend to where the leafy shoot starts, and the shoot,
    // which turns some of the way from how it was reached to where it points.
    const q = set[0], way = _lbAdd(q.b, here, -1), gap = _hbLen(way), r1 = G.girth(1);
    if (gap > 1.3 * G.shoot) {
      const d = _lbUnit(_lbMix(_lbUnit(way), q.d, 0.55, 0.45)), a = _lbAdd(q.b, d, -G.shoot);
      _hbBend(pts, rs, here, dir, a, d, r1, gap > 0.1 * H + G.shoot ? 2 : 1);
      here = a;
    }
    pts.push(q.b); rs.push(r1 * 0.45);
    G.shoots.push({ a: here, b: q.b });
    _hbWood(G, pts, rs);
  }
}

// How thick wood is that carries `n` ends: a twig at one, and `r` at `many`.
function _hbGirth(twig, r, many) {
  const g = _wdClamp(Math.log(Math.max(1.5, r / twig)) / Math.log(Math.max(2, many)), 0.25, 0.75);
  return (n) => twig * Math.pow(n, g);
}

// To each of the lines ({at, d, w}: from a point, along a direction, `w` how
// much it reaches for) the ends nearest it.
function _hbDeal(ends, lines) {
  const sets = lines.map(() => []);
  for (const q of ends) {
    let best = 0, least = Infinity;
    lines.forEach((l, i) => {
      const v = _lbAdd(q.b, l.at, -1), s = Math.max(0, _hbDot(v, l.d)), off = _hbLen(_lbAdd(v, l.d, -s)) / l.w;
      if (off < least) { least = off; best = i; }
    });
    sets[best].push(q);
  }
  return sets;
}

// A shrub's stems, from the ground (in place of 03d-woody.js `_woodyStems`).
function _hbShrub(G, hb) {
  const P = G.P, rng = G.rng, { H, R } = P, N = _wdClamp(Math.round(P.stems * (hb.stems || 1)), 1, WOODY_STEMS_MAX);
  const h = P.sprig ? P.sprig.h * P.gain : 0.08 * H, many = Math.max(N * 2, Math.round(P.cards / HABIT_PER_END));
  G.twig = P.sprig ? 1.15 * (sprigRowFor(G.p).twig || { r: 0.0014 }).r : 0.0016;
  G.shoot = 0.85 * h; G.floor = 0.02 * H + 0.12 * h;
  const ends = _hbEnds(G, hb, many, h), rot = rng() * 6.283, lines = [];
  const thick = hb.thick * WOODY_PIPE * Math.sqrt(R * H / N);
  G.girth = _hbGirth(G.twig, _wdClamp(thick, 0.0015, 0.12), many / N);
  for (let i = 0; i < N; i++) {
    const fr = Math.sqrt((i + (N < 6 ? 0.12 : 0.5)) / N), a = rot + i * 2.39996 + (rng() - 0.5) * 0.5, cs = Math.cos(a), sn = Math.sin(a);
    const at = [cs * R * hb.foot * fr, 0, sn * R * hb.foot * fr], out = 0.78 * R * G.env(0.68) * fr;
    lines.push({ at, d: _lbUnit([cs * out - at[0], 0.68 * H, sn * out - at[2]]), w: 1 + hb.uneven * (rng() * 1.6 - 0.8) });
  }
  _hbDeal(ends, lines).forEach((Q, i) => {
    if (!Q.length) return;
    const l = lines[i];
    _hbAxis(G, hb, l.at, _lbUnit([l.d[0], l.d[1] + hb.rise, l.d[2]]), Q, Q.length);
  });
}

window.woodyHabitFor = woodyHabitFor;

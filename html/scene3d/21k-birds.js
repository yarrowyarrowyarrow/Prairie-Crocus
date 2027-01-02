// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// Design principle P5 (make the invisible ecology visible) and P9 — see
// docs/DESIGN_PHILOSOPHY.md
//
// ── A bird, put together (V5.38, F118) ──────────────────────────────────────
//
// The rest of 21j-birdbody.js: what of a bird is not feather (its bill in two halves, its
// eyes with a spark in them, its legs, its toes and claws, the twig they close on), and the
// figure itself, as 07-wildlife.js wants one: its two poses, its two wings on their joints,
// how they beat, and how wide it is. All of it from `app.look` (src/bird_forms.py), in
// centimetres.

// A tube of any outline: `rings` of as many corners each, closed round; `colour(i, j)` of corner j of ring i.
function bdLoft(P, rings, colour, shine, open) {
  const n = rings.length, k = rings[0].length, from = P.pos.length / 3, mid = rings.map((r) => r.reduce((s, p) => _bdAdd(s, p, 1 / k), [0, 0, 0]));
  for (let i = 0; i < n; i++) for (let j = 0; j < k; j++) {
    const a = rings[i][(j + 1) % k], b = rings[i][(j + k - 1) % k], c = rings[Math.min(n - 1, i + 1)][j], d = rings[Math.max(0, i - 1)][j], out = _inSub(rings[i][j], mid[i]);
    let v = _inUnit(_inCross(_inSub(a, b), _inSub(c, d)), _inUnit(out, [0, 1, 0]));
    if (_bdDot(v, out) < 0) v = [-v[0], -v[1], -v[2]];
    _inPut(P, rings[i][j], v, colour(i, j), typeof shine === 'function' ? shine(i, j) : shine);
  }
  for (let i = 0; i + 1 < n; i++) for (let j = 0; j < k; j++) { const m = (j + 1) % k, a = from + i * k; _bdQuad(P, a + j, a + m, a + k + j, a + k + m); }
  for (const i of open ? [] : [0, n - 1]) {                     // its two ends
    const way = _inUnit(_inSub(mid[i], mid[i ? i - 1 : 1]), [0, 0, 1]), c = _inPut(P, mid[i], way, colour(i, 0), typeof shine === 'function' ? shine(i, 0) : shine);
    for (let j = 0; j < k; j++) _bdFace(P, c, from + i * k + j, from + i * k + (j + 1) % k);
  }
}

// ── the bill ────────────────────────────────────────────────────────────────
// `look.bill`: long, deep and wide at its root; c, low (the lower half's colour), tip [colour, from], cere (a hawk's, over
// its root), lip (its cutting edges); curve (how far its point falls, as a share of its length), hook (the upper half's over
// the lower), full (0 a dagger, 1 a seed-eater's cone), spoon (how much wider it grows toward its end), flat (how much
// thinner), cross (its tips pass each other), dip (how far it points down), up (how far over the middle of the face it roots).
function bdBill(P, skin, look, flying) {
  const b = look.bill, q0 = skin.ring(skin.ofU(0), flying), root = [(q0.T[0] + q0.B[0]) / 2, (q0.T[1] + q0.B[1]) / 2], dip = b.dip || 0;
  const F = [0, -Math.sin(dip), -Math.cos(dip)], V = [0, Math.cos(dip), -Math.sin(dip)], O = _bdAdd([0, root[1] + (b.up || 0), -root[0]], F, -0.16 * b.long), long = b.long * 1.16;
  const Q = [0, 0.14, 0.28, 0.42, 0.56, 0.69, 0.8, 0.89, 0.955, 1], full = b.full || 0, taper = (q) => _bdLerp(Math.pow(Math.max(0, 1 - q), 0.9), Math.pow(Math.max(0, 1 - Math.pow(q, 2.3)), 0.85), full);
  const broad = (q) => (b.spoon ? (0.86 + b.spoon * _plSoft(0.4, 0.85, q)) * Math.pow(Math.max(0, 1 - Math.pow(Math.max(0, (q - 0.8) / 0.2), 2.4)), 0.5) : taper(q)) + 0.035;
  const top = inRgb(b.c), low = inRgb(b.low || b.c), tip = b.tip && inRgb(b.tip[0]), from = b.tip ? b.tip[1] : 1, cere = b.cere && inRgb(b.cere), lip = b.lip && inRgb(b.lip), dark = inMix(top, [0.004, 0.003, 0.003], 0.75);
  const half = (way) => {
    const reach = way > 0 ? 1 : b.hook ? 0.84 : b.cross ? 0.94 : 0.95, deep = b.deep * (way > 0 ? 0.58 : 0.42);
    const rings = Q.map((q) => {
      const fall = -(b.curve || 0) * b.long * q * q - (way > 0 ? (b.hook || 0) * b.deep * Math.pow(Math.max(0, (q - 0.58) / 0.42), 2) : 0) + (b.cross && way < 0 ? 0.3 * b.deep * Math.pow(Math.max(0, (q - 0.5) / 0.5), 2) : 0) - (b.cross && way > 0 ? 0.36 * b.deep * Math.pow(Math.max(0, (q - 0.5) / 0.5), 2) : 0);
      const aside = b.cross ? way * 0.3 * b.wide * _plSoft(0.5, 1, q) : 0, w = b.wide / 2 * broad(q) * (way > 0 ? 1 : 0.9), d = deep * (taper(q) * (1 - (b.flat || 0) * _plSoft(0.1, 0.6, q)) + 0.04), M = _bdAdd(_bdAdd(O, F, long * reach * q), V, fall);
      const ring = [];
      for (let i = 0; i <= 6; i++) { const a = i / 6 * Math.PI, c = Math.cos(a), s = Math.pow(Math.sin(a), 0.85); ring.push([M[0] + aside + c * w, M[1] + V[1] * way * s * d, M[2] + V[2] * way * s * d]); }
      ring.push([M[0] + aside - w * 0.45, M[1] - way * 0.02 * d, M[2]], [M[0] + aside + w * 0.45, M[1] - way * 0.02 * d, M[2]]);
      return ring;
    });
    bdLoft(P, rings, (i, j) => { const c0 = way > 0 ? top : low, c = cere && way > 0 ? inMix(cere, c0, _plSoft(0.3, 0.36, Q[i])) : c0, k = tip ? inMix(c, tip, _plSoft(from - 0.08, from + 0.08, Q[i])) : c; return j === 0 || j === 6 ? (lip || inMix(k, dark, 0.45)) : j > 6 ? dark : inShade(k, 0.9 + 0.2 * Math.sin(j / 6 * Math.PI)); }, [0.38, 0]);
  };
  half(1); half(-1);
  if (b.nostril !== false) for (const s of [1, -1]) {
    const q = 0.3, M = _bdAdd(_bdAdd(O, F, long * q), V, -(b.curve || 0) * b.long * q * q + b.deep * 0.58 * taper(q) * 0.55), w = b.wide / 2 * broad(q) * 0.8;
    inBall(P, [s * w, M[1], M[2]], [b.wide * 0.05, b.deep * 0.055, b.long * 0.07], [0.006, 0.005, 0.005], IN_MATT, 0, 6);
  }
}

// ── an eye ──────────────────────────────────────────────────────────────────
// `look.eye`: at [forward, up] on the head, in heads; r; iris (or none: dark through); lid, its rim; pupil (a share); ahead:
// how far it looks forward instead of out, and x, how far it is from the middle of the face, in heads (an owl's).
function bdEye(P, skin, look, flying, side) {
  const e = look.eye, h = look.head, spot = e.x ? skin.front(e.x * h[2], h[1] + e.at[1] * h[2]) : skin.aside(h[0] + e.at[0] * h[2], h[1] + e.at[1] * h[2], 0);
  if (!spot) return null;
  const p = skin.point(spot.u, spot.a, flying, side), n = _inUnit(_bdAdd(skin.normal(spot.u, spot.a, flying, side), [0, 0, -1], e.ahead || 0.12)), r = e.r;
  const c = _bdAdd(p, n, -r * (e.sunk == null ? 0.42 : e.sunk)), t = _inUnit(_bdAdd([0, 0, -1], n, -_bdDot([0, 0, -1], n)), [0, 0, -1]), u = _inUnit(_inCross(n, t)), up = u[1] < 0 ? [-u[0], -u[1], -u[2]] : u;
  const pupil = [0.006, 0.005, 0.005], iris = e.iris ? inRgb(e.iris) : inRgb('#1d110b'), hole = e.iris ? (e.pupil || 0.55) : 0.62, lid = inRgb(e.lid || '#17120f'), edge = 1.25, k = 16;
  const ring = (at, colour, shine, out) => { const from = P.pos.length / 3; for (let j = 0; j < k; j++) { const b = j / k * Math.PI * 2, d = _bdAdd(_bdAdd([0, 0, 0], t, Math.cos(b)), up, Math.sin(b)), m = _inUnit(_bdAdd(_bdAdd([0, 0, 0], n, Math.cos(at)), d, Math.sin(at))); _inPut(P, _bdAdd(c, m, r * (out || 1)), m, colour, shine); } return from; };
  const join = (a, b) => { for (let j = 0; j < k; j++) { const i = (j + 1) % k; _bdQuad(P, a + j, a + i, b + j, b + i); } };
  const mid = _inPut(P, _bdAdd(c, n, r), n, pupil, IN_EYE), inner = Math.asin(Math.min(0.95, hole * Math.sin(edge))), a = ring(inner, pupil, IN_EYE);
  for (let j = 0; j < k; j++) _bdFace(P, mid, a + j, a + (j + 1) % k);
  const b = ring(inner, iris, IN_EYE), d = ring((inner + edge) / 2, inMix(iris, [1, 1, 1], e.iris ? 0.06 : 0.02), IN_EYE), f = ring(edge, inShade(iris, 0.55), IN_EYE);
  join(b, d); join(d, f);
  const w = e.lid_wide == null ? 0.2 : e.lid_wide, g = ring(edge, lid, IN_MATT, 1.03), o = ring(edge + 0.16, lid, IN_MATT, 1.06 + w * 0.5), z = ring(edge + 0.5, inShade(lid, 0.9), IN_MATT, 1.0 + w);
  join(g, o); join(o, z);
  const lit = P.lit, s = _inUnit([0, 1, 2].map((i) => n[i] * 0.8 + up[i] * 0.5 + t[i] * 0.3)), x = _inUnit(_inCross(s, up)), y = _inCross(s, x);        // the spark: the sky in it, by day and by night
  P.lit = 0.85; const core = _inPut(P, _bdAdd(c, s, r * 1.03), s, [1, 1, 1], IN_EYE), rim = P.pos.length / 3;
  for (let j = 0; j < 7; j++) { const q = j / 7 * Math.PI * 2; _inPut(P, _bdAdd(_bdAdd(_bdAdd(c, s, r * 1.015), x, Math.cos(q) * r * 0.17), y, Math.sin(q) * r * 0.17), s, [0.9, 0.94, 1], IN_EYE); }
  for (let j = 0; j < 7; j++) _bdFace(P, core, rim + j, rim + (j + 1) % 7);
  P.lit = lit;
  return { p: p, n: n };
}

// ── legs, toes, and what they hold ──────────────────────────────────────────
// `look.legs`: r, toe, claw, c, claw_c; heel [f, y] and foot [f, y], apart (half the way from foot to foot); knee, where a long
// leg comes out of the feathers; on: 'twig' (the toes close on it), 'ground' (they lie flat), 'trunk' (two up the stem and two
// down it, and the tail against it). `look.perch`: r, c, tilt: the twig itself, the bird's own, for the plant it sits in has
// not one just there.
// The stem a woodpecker clings to runs from under its feet to the tip of its tail. A place on it: `s` up it, `a` round it.
function bdStem(look, tailTip) {
  const [f, y] = look.legs.foot, d = _inUnit([0, y - tailTip[1], -(f - -tailTip[2])], [0, 0.7, -0.7]), n = d[2] < 0 ? [0, -d[2], d[1]] : [0, d[2], -d[1]], R = look.perch.r;
  const mid = _bdAdd([0, y, -f], n, -R);
  return { d: d, n: n, r: R, at: (s, a, out) => { const h = R + (out || 0); return [Math.sin(a) * h, mid[1] + d[1] * s + n[1] * Math.cos(a) * h, mid[2] + d[2] * s + n[2] * Math.cos(a) * h]; } };
}
// Who walks has each leg for itself (`one`: whose side; `dyed`: the colour of a place on the sheet, for its feathers are then
// of the leg's own drawing); where it hangs from is given back.
function bdLegs(P, C, skin, look, stem, one, dyed) {
  const l = look.legs, c = inRgb(l.c), dark = inRgb(l.claw_c || '#1c1816'), perch = look.perch, grip = l.on === 'twig' ? perch.r : 0, S = [0.55, 0], slant = Math.tan(perch.tilt || 0);
  const scales = (i) => inShade(c, i % 2 ? 0.86 : 1.04), tr = l.r * 0.72;
  let top;
  for (const s of one ? [one] : [1, -1]) {
    const heel = [s * l.apart * 1.02, l.heel[1], -l.heel[0]], base = l.foot[1];                       // (`foot`: where its sole is)
    const foot = l.on === 'trunk' ? stem.at(0, s * l.apart / stem.r, l.r) : [s * l.apart, base + (grip ? slant * s * l.apart : 0) + l.r * 1.1, -l.foot[0]];
    const shank = [0, 0.12, 0.3, 0.5, 0.7, 0.88, 1].map((t) => _bdAdd(heel, _inSub(foot, heel), t));
    inLimb(P, shank, [1.5, 1.05, 0.95, 0.92, 0.95, 1.05, 1.5].map((k) => l.r * k), 6, shank.map((_, i) => scales(i)), S);
    // the feathered part above the heel, and of a long leg the bare one between
    const mid = skin.ring(skin.ofS(look.neck + 3), false), end = l.knee ? [heel[0], l.knee[1], -l.knee[0]] : heel, k0 = 0.72;
    top = [s * l.apart * 1.05, _bdLerp(end[1], (mid.T[1] + mid.B[1]) / 2, k0), _bdLerp(end[2], -(mid.T[0] + mid.B[0]) / 2, k0)];
    if (l.knee) inLimb(P, [heel, _bdAdd(heel, _inSub(end, heel), 0.5), _bdAdd(heel, _inSub(end, heel), 1.1)], [1.5 * l.r, 1.1 * l.r, 1.3 * l.r], 6, c, S);
    const spot = skin.aside(-end[2] - 0.1 * skin.body, end[1] + 0.45 * skin.body, look.neck + 1), u = spot ? spot.u : 0.8, thick = l.thigh || 0.34, D = dyed ? P : C, from = D.pos.length / 3, k = 9, T = [0, 0.35, 0.7, 1], own = P.lit;
    if (dyed) P.lit = PLUME.lit * (own > INSECT.lit ? PLUME.night : 1);
    T.forEach((t, i) => {
      const m = _bdAdd(top, _inSub(end, top), t), r = Math.max(l.r * 1.25, skin.body * thick * (1 - 0.78 * Math.pow(t, 1.2)));
      for (let j = 0; j <= k; j++) { const a = j / k * Math.PI * 2, [x, v] = _BD_COAT(Math.min(0.97, u - 0.05 + 0.035 * i), 0.66 + 0.14 * Math.sin(a * 2)), p = [m[0] + Math.cos(a) * r, m[1], m[2] + Math.sin(a) * r * 1.15], n = _inUnit([Math.cos(a), 0.25, Math.sin(a)]); if (dyed) _inPut(P, p, n, dyed(x, v), [0.85, 0]); else _bdPut(C, p, n, x, v, [0.85, 0]); }
    });
    P.lit = own;
    for (let i = 0; i + 1 < T.length; i++) for (let j = 0; j < k; j++) { const a = from + i * (k + 1) + j; _bdQuad(D, a, a + 1, a + k + 1, a + k + 2); }
    // the toes: three ahead and one behind, or two and two: [how far aside, ahead or back, how long]
    const toes = l.toes === 'two' ? [[-0.5, 1, 1], [0.55, 1, 0.92], [-0.35, -1, 0.9], [0.6, -1, 0.7]] : [[-1, 1, 0.86], [0, 1, 1], [1, 1, 0.84], [0.1, -1, 0.72]], web = [];
    for (const [spread, way, size] of toes) {
      const L = l.toe * size, pts = [];
      let tip;
      if (l.on === 'twig') {                                     // round it: `a` from its top forward, or back
        const R = grip + tr, mid = base - grip, most = Math.min(way > 0 ? 2.5 : 2.2, L / R), x = (i) => foot[0] + spread * l.toe * 0.3 * Math.min(1, i / 2.5), at = (a, r, i) => [x(i), mid + slant * x(i) + Math.cos(a) * r, -(l.foot[0] + way * Math.sin(a) * r)], far = l.claw / R;
        for (let i = 0; i <= 5; i++) pts.push(at(most * i / 5, R, i));
        tip = [at(most + 0.1 + far * 0.45, R + tr * 0.9, 5), at(most + 0.1 + far * 0.95, R - tr * 0.1, 5)];
      } else if (l.on === 'trunk') {                             // up it, or down it, and out to its sides
        const a0 = s * l.apart / stem.r, at = (t, out) => stem.at(way * L * t * 0.86, a0 + s * spread * L * t * 0.55 / stem.r * (way > 0 ? 1 : 1.2), out);
        for (let i = 0; i <= 5; i++) pts.push(at(i / 5, tr * (1 + 0.5 * Math.sin(i / 5 * Math.PI))));
        tip = [at(1 + 0.5 * l.claw / L, tr * 1.3), at(1 + 0.95 * l.claw / L, 0)];
      } else {
        const turn = spread * (way > 0 ? 0.5 : 0.25) + s * 0.1, d = [Math.sin(turn), 0, -Math.cos(turn) * way], at = (t, y) => [foot[0] + d[0] * L * t, base + y, foot[2] + d[2] * L * t];
        for (let i = 0; i <= 5; i++) pts.push(at(i / 5, tr * (1 + 0.5 * Math.sin(i / 5 * Math.PI)) + (i ? 0 : l.r * 0.3)));
        tip = [at(1 + 0.6 * l.claw / L, tr), at(1 + l.claw / L, tr * 0.1)];
        if (way > 0) web.push(pts);
      }
      inLimb(P, pts, [1.2, 1, 1.05, 0.95, 0.95, 0.75].map((q) => tr * q), 5, pts.map((_, i) => scales(i)), S);
      inLimb(P, [pts[5], ...tip], [tr * 0.72, tr * 0.45, tr * 0.08], 5, dark, [0.35, 0]);
    }
    if (l.web) for (const [A, B] of [[web[0], web[1]], [web[1], web[2]]]) for (const w of [1, -1]) {      // the skin between a swimmer's toes
      const q0 = P.pos.length / 3;
      for (let i = 0; i <= 5; i++) { const m = [(A[i][0] + B[i][0]) / 2, base + tr * 0.55, (A[i][2] + B[i][2]) / 2 + (i === 5 ? 0.12 * l.toe : 0)]; for (const q of [[A[i][0], base + tr * 0.6, A[i][2]], m, [B[i][0], base + tr * 0.6, B[i][2]]]) _inPut(P, q, [0, w, 0], inShade(c, 0.9), S); }
      for (let i = 0; i < 5; i++) for (let j = 0; j < 2; j++) { const a = q0 + i * 3 + j; _bdQuad(P, a, a + 1, a + 3, a + 4); }
    }
  }
  return top;
}
// Wood as thick as a pencil has bark: ridges down it that break off and begin again, dark between them. The cracks go in and
// nothing stands out of its round, so that what holds it holds it. Where an end is `broken` it is jagged, and pale inside.
function bdBark(P, pts, rs, c, roll, broken) {
  const n = pts.length, k = rs[Math.floor(n / 2)] > 0.8 ? 18 : 12, born = Array.from({ length: k }, roll), wood = inMix(c, [0.56, 0.42, 0.27], 0.7), deep = [], rings = [], ways = [];
  let u = Math.abs(pts[1][1] - pts[0][1]) > 0.7 * _inLen(_inSub(pts[1], pts[0])) ? [1, 0, 0] : [0, 1, 0];
  for (let i = 0; i < n; i++) {
    const t = _inUnit(_inSub(pts[Math.min(n - 1, i + 1)], pts[Math.max(0, i - 1)]), [0, 1, 0]), out = i === 0 && broken[0] ? -1 : i === n - 1 && broken[1] ? 1 : 0;
    u = _inUnit(_bdAdd(u, t, -_bdDot(u, t)), [1, 0, 0]);
    const v = _inCross(t, u);
    deep.push(born.map((b, j) => (j % 2 && (i + Math.floor(b * 5)) % 5 ? 0.4 + 0.6 * b : 0))); ways.push([t, out]);
    rings.push(born.map((b, j) => { const a = (j + 0.6 * (roll() - 0.5)) / k * Math.PI * 2, r = rs[i] * (1 - 0.09 * deep[i][j] - 0.02 * roll()); return _bdAdd(_bdAdd(_bdAdd(pts[i], u, Math.cos(a) * r), v, Math.sin(a) * r), t, out * rs[i] * 0.8 * roll()); }));
  }
  bdLoft(P, rings, (i, j) => inShade(c, (1.08 - 0.5 * deep[i][j]) * (0.9 + 0.2 * born[j])), IN_MATT, true);
  for (const i of [0, n - 1]) if (ways[i][1]) {
    const way = inShade(ways[i][0], ways[i][1]), m = _bdAdd(pts[i], way, 0.1 * rs[i]), from = P.pos.length / 3, mid = _inPut(P, m, way, inShade(wood, 0.8), IN_MATT);
    for (const [to, tone] of [[0.55, 1], [0, 0.72]]) rings[i].forEach((p) => _inPut(P, _bdAdd(p, _inSub(m, p), to), way, inShade(wood, tone * (0.9 + 0.2 * roll())), IN_MATT));
    for (let j = 0; j < k; j++) { const q = (j + 1) % k; _bdFace(P, mid, from + 1 + j, from + 1 + q); _bdQuad(P, from + 1 + j, from + 1 + q, from + 1 + k + j, from + 1 + k + q); }
  }
}
// A songbird on the ground (V5.41): its body tips down until its tail is clear of it, and its legs go down to there with their
// toes flat. `P` has its feathers, as it sits at `pitch`.
function bdStands(P, skin, look, pitch) {
  const l = look.legs, most = 0.35 * (l.heel[1] - l.foot[1]);          // (so much longer a leg is than it looks on a twig, drawn up into its feathers)
  for (const to of [0.27, 0.2, 0.13, 0.06, 0]) {
    const c = Math.cos(to - pitch), s = Math.sin(to - pitch);
    let low = Infinity;
    for (let i = 0; i < P.pos.length; i += 3) low = Math.min(low, P.pos[i + 1] * c - P.pos[i + 2] * s);
    if (to && low < l.foot[1] - most) continue;
    const W = inPen(), foot = [l.foot[0], Math.min(l.foot[1], low - 0.08)];
    bdLegs(W, bdPen(), skin, Object.assign({}, look, { legs: Object.assign({}, l, { on: 'ground', heel: [l.heel[0] * c - l.heel[1] * s, l.heel[1] * c + l.heel[0] * s], foot: foot }) }));
    return { mesh: inMesh(_bdTurned(W, -to), 'stands'), pitch: to, foot: foot };
  }
}
// Its twig comes up out of the plant at one end, runs level under its feet, and thins out to a bud at the other. `way`: where
// that is on the plant's own wood (21l-perches.js, V5.41), {at, d: how the wood runs there, r, c}; or it comes from nowhere in particular.
function bdTwig(P, look, stem, way) {
  const q = look.perch, [f, y] = look.legs.foot, L = q.long, t = Math.tan(q.tilt || 0), c = way ? way.c : inRgb(q.c), roll = inDice(23), pts = [], rs = [], cs = [], s = way && way.at[0] > 0 ? -1 : 1;
  const put = (p, r) => { pts.push(p); rs.push(q.r * r); cs.push(inShade(c, 0.9 + 0.16 * roll())); }, at = (x, d, back) => [s * x * L, y - q.r + t * s * x * L + d * L, -f + back * L];
  const bow = ([a, b, e, d], k) => { const m = 1 - k; return a.map((v, i) => m * m * m * v + 3 * m * m * k * b[i] + 3 * m * k * k * e[i] + k * k * k * d[i]); };
  const from = at(-0.26, 0, 0), far = way ? _inLen(_inSub(way.at, from)) : 0, n = way ? Math.round(Math.max(6, Math.min(14, far / (0.18 * L)))) : 8;
  const low = way ? [from, _bdAdd(from, [-s, -s * t, 0], 0.3 * far), _bdAdd(way.at, _inUnit(_bdAdd(way.d, _inSub(from, way.at), 1 / (far || 1))), 0.35 * far), way.at] : [[-0.26, 0], [-0.52, 0], [-0.76, -0.1], [-1.06, -0.48]];
  if (stem) for (let i = 0; i <= 19; i++) { const k = -1.5 + 2.4 * i / 19, up = Math.max(0, k - 0.3), p = stem.at(k * L, 0, -stem.r); put([0.07 * L * up * up, p[1], p[2]], (1 - 0.34 * _plSoft(0.2, 0.9, k) + 0.12 * _plSoft(-0.8, -1.5, k)) * (k > -0.9 && k < 0.3 ? 1 : 0.95 + 0.1 * roll())); }
  else {
    for (let i = n; i >= 1; i--) { const k = i / n, b = bow(low, k); put(way ? b : at(b[0], b[1], 0.16 * k * k), way ? _bdLerp(1, way.r / q.r, k) : i === n ? 0.7 : 1 + 0.1 * (roll() - 0.5)); }
    for (let i = 0; i <= 3; i++) put(at(-0.26 + 0.52 * i / 3, 0, 0), 1);                                          // (straight and even where it is held)
    for (let i = 1; i <= 6; i++) { const k = i / 6; put(at(0.26 + 0.74 * k, 0.1 * k * k + 0.012 * (i % 2), -0.08 * k * k), 1 - 0.68 * Math.pow(k, 1.2)); }
  }
  if (stem || q.r > 0.4) bdBark(P, pts, rs, c, roll, [!way, !!stem]); else inLimb(P, pts, rs, 9, cs, IN_MATT);
  const bud = (p, d, r) => inLimb(P, [_bdAdd(p, d, -r), _bdAdd(p, d, 0.9 * r), _bdAdd(p, d, 2.4 * r), _bdAdd(p, d, 3.6 * r)], [0.75 * r, 1.15 * r, 0.8 * r, 0.1 * r], 6, inShade(inMix(c, [0.16, 0.05, 0.03], 0.45), 0.9), IN_SILK);
  for (const [i, x, up, back, long] of stem ? [[15, 0.34, 0.5, -0.8, 0.28], [3, -0.8, 0.5, 0.2, 0.22]] : [[n + 6, 0.8, 0.42, -0.35, 0.3], [n + 8, 0.75, -0.25, 0.5, 0.16], [n >> 1, way ? 0.7 : -0.85, 0.3, 0.3, 0.2]]) {
    const a = pts[i], d = _inUnit([s * x, up, back]), r = Math.min(rs[i] * 0.62, q.r * 0.5), e = _bdAdd(_bdAdd(a, d, long * L), [0, 1, 0], 0.16 * long * L);
    inLimb(P, [a, _bdAdd(a, d, long * L * 0.5), e], [r, r * 0.8, r * 0.55], 6, inShade(c, 0.95), IN_MATT); bud(e, _inUnit(_inSub(e, a)), r * 0.62);
  }
  if (!stem) bud(pts[pts.length - 1], _inUnit(_inSub(pts[pts.length - 1], pts[pts.length - 2])), q.r * 0.34);
}
// In the air: a songbird's feet lie closed under its tail; a crane's legs trail behind it.
function bdFeetUp(P, skin, look) {
  const l = look.legs, c = inRgb(l.c), dark = inRgb(l.claw_c || '#1c1816'), at = skin.u(look.neck + (l.trail ? 3.2 : 3.6)), S = [0.55, 0];
  for (const s of [1, -1]) {
    const p = skin.point(at, Math.PI * 0.88, true, s), long = l.trail ? 1.1 * Math.hypot(l.heel[0] - l.foot[0], l.heel[1] - l.foot[1]) : l.toe * 0.9, x = Math.min(Math.abs(p[0]), l.apart) * s, hip = [x, p[1] + 0.02 * skin.body, p[2]];
    const pts = [0, 0.33, 0.66, 1].map((t) => [x, hip[1] - 0.05 * skin.body * Math.sin(t * Math.PI), hip[2] + long * t]);
    inLimb(P, pts, [1.1, 1, 1, 1.1].map((k) => l.r * k), 5, c, S);
    for (const o of [-1, 0, 1]) { const e = pts[3], L = l.toe * (l.trail ? 0.9 : 0.55); inLimb(P, [e, [e[0] + o * L * 0.12, e[1] - 0.05 * L, e[2] + L * 0.6], [e[0] + o * L * 0.14, e[1] - 0.16 * L, e[2] + L]], [l.r * 0.72, l.r * 0.6, l.r * 0.12], 4, [c, dark], S); }
  }
}

// ── the figure ──────────────────────────────────────────────────────────────
function _bdTurned(P, by) {                // everything drawn with this pen, turned about the joint of its wings' line
  const c = Math.cos(by), s = Math.sin(by);
  for (const A of [P.pos, P.nor]) for (let i = 0; i < A.length; i += 3) { const y = A[i + 1], z = A[i + 2]; A[i + 1] = y * c - z * s; A[i + 2] = y * s + z * c; }
  return P;
}
// The colour of a place on the sheet, as light: the mean of a few dots of it.
function _bdDyed(mat) {
  const px = mat.map.image.data, W = PLUME.w, H = PLUME.h, c = new THREE.Color();
  return (u, v) => {
    const x0 = Math.min(W - 3, Math.max(2, Math.round(u * W))), y0 = Math.min(H - 3, Math.max(2, Math.round(v * H))), sum = [0, 0, 0];
    for (let y = y0 - 2; y <= y0 + 2; y++) for (let x = x0 - 2; x <= x0 + 2; x++) { const i = 4 * (y * W + x); c.setRGB(px[i] / 255, px[i + 1] / 255, px[i + 2] / 255, THREE.SRGBColorSpace); sum[0] += c.r / 25; sum[1] += c.g / 25; sum[2] += c.b / 25; }
    return sum;
  };
}
// Who walks takes steps (V5.38): a foot stands where it is while the body goes over it, and is then carried ahead of it. What
// turns the legs is the ground gone over and no clock, so nothing slides and who stands still stands on both.
const BIRD_STEP = { far: 0.4, lift: 0.13, eases: 7 };      // how far ahead of the hip a foot is set down, and how high it is carried, in legs; how soon it is under way, a second
function birdSteps(o, dt) {
  const s = o.userData.step, p = o.position;
  if (!s) return;
  const far = s.x === null ? 0 : Math.hypot(p.x - s.x, p.z - s.z) / o.scale.x, reach = s.legs[0].long * BIRD_STEP.far;
  s.x = p.x; s.z = p.z;
  s.on += ((far > 1e-4 ? 1 : 0) - s.on) * Math.min(1, dt * BIRD_STEP.eases);
  s.at = (s.at + Math.min(far, reach) / (4 * reach)) % 1;
  for (const l of s.legs) {
    const q = (s.at + (l.sign > 0 ? 0 : 0.5)) % 1, up = q >= 0.5, r = up ? 2 * q - 1 : 2 * q, x = up ? -Math.cos(r * Math.PI) : 1 - 2 * r;      // from 1 ahead to 1 behind, then over the ground again
    const a = Math.asin(Math.sin(l.lean) + BIRD_STEP.far * x * s.on) - l.lean, c = Math.cos(a), d = Math.sin(a);
    l.pivot.rotation.x = a;
    l.pivot.position.y = l.hip[1] + l.foot[1] * (1 - c) + l.foot[2] * d + Math.max(-d * l.ahead, d * l.behind) + (up ? Math.sin(r * Math.PI) * BIRD_STEP.lift * l.long * s.on : 0);      // (the lowest of it, a toe's end, on the ground)
  }
}
function makeBird(app) {
  const look = app.look, skin = birdSkin(look), mat = birdCoat(look, skin), g = new THREE.Group(), walks = look.legs.on === 'ground';
  const tailAt = (flying) => { const q = skin.ring(skin.ofS(skin.end), flying); return [0, (q.T[1] + q.B[1]) / 2, -(q.T[0] + q.B[0]) / 2]; };
  const tail = (P, flying) => {
    const a = flying && !look.hover ? 0.03 : (look.tail.dir || 0), back = [0, Math.sin(a), Math.cos(a)], up = [0, Math.cos(a), -Math.sin(a)];
    bdTail(P, look, _bdAdd(tailAt(flying), back, -0.25 * look.tail.long), back, up, flying);
  };
  const dress = (P, flying) => { bdPlumes(P, skin, flying, look); bdBristles(P, skin, flying, look); if (look.eye.brow) for (const s of [1, -1]) bdBrow(P, skin, flying, look, s); };
  const folds = [], air = [];
  let twig = null, holds = null, stands = null, lean = 0;          // what is shown by itself (21l-perches.js); and how far its stem leans over
  const pose = (flying, draw, turn) => {
    const P = bdPen(), Q = inPen(), W = inPen(), L = inPen(), one = new THREE.Group();
    draw(P, Q, W, L);
    one.add(bdMesh(_bdTurned(P, turn), mat, 'coat'), inMesh(_bdTurned(Q, turn), 'parts'));
    if (W.idx.length) one.add(twig = inMesh(_bdTurned(W, turn), 'twig'));
    if (L.idx.length) { one.add(holds = inMesh(_bdTurned(L, turn), 'holds'), stands.mesh); stands.mesh.visible = false; }
    g.add(one); return one;
  };
  if (!look.hover) folds.push(pose(false, (P, Q, W, L) => {
    const plate = bdPlate(look, skin);
    bdCoat(P, skin, false, look); tail(P, false);
    for (const s of [1, -1]) bdFold(P, look, skin, plate, s);
    bdFluff(P, skin, false, look, 260, 7); dress(P, false);
    bdBill(Q, skin, look, false); for (const s of [1, -1]) bdEye(Q, skin, look, false, s);
    const d = look.tail.dir, end = tailAt(false), stem = look.legs.on === 'trunk' ? bdStem(look, [0, end[1] + Math.sin(d) * 0.72 * look.tail.long, end[2] + Math.cos(d) * 0.72 * look.tail.long]) : null;
    if (stem) lean = Math.atan2(-stem.d[2], stem.d[1]);
    if (app.stands && look.legs.on === 'twig') stands = bdStands(P, skin, look, app.perch_pitch == null ? _PERCH_PITCH : app.perch_pitch);
    if (!walks) bdLegs(stands ? L : Q, P, skin, look, stem); if (stem || look.legs.on === 'twig') bdTwig(W, look, stem);
  }, walks ? 0 : -(app.perch_pitch == null ? _PERCH_PITCH : app.perch_pitch)));
  const legs = [], l = look.legs;
  if (walks) for (const s of [1, -1]) {                            // who walks swings each of its own from the hip
    const Q = inPen(), hip = bdLegs(Q, null, skin, look, null, s, _bdDyed(mat)), foot = _inSub([s * l.apart, l.foot[1], -l.foot[0]], hip), pivot = new THREE.Group();
    let ahead = 0, behind = 0;                                     // how far its toes reach, either way
    for (let i = 0; i < Q.pos.length; i++) Q.pos[i] -= hip[i % 3];
    for (let i = 0; i < Q.pos.length; i += 3) if (Q.pos[i + 1] < foot[1] + l.r) { const z = foot[2] - Q.pos[i + 2]; ahead = Math.max(ahead, z); behind = Math.max(behind, -z); }
    pivot.position.set(hip[0], hip[1], hip[2]); pivot.add(inMesh(Q, 'parts')); folds[0].add(pivot);
    legs.push({ pivot: pivot, sign: s, hip: hip, foot: foot, long: Math.hypot(foot[1], foot[2]), lean: Math.atan2(-foot[2], -foot[1]), ahead: ahead, behind: behind });
  }
  air.push(pose(true, (P, Q) => {
    bdCoat(P, skin, true, look); tail(P, true); bdFluff(P, skin, true, look, 120, 9); dress(P, true);
    bdBill(Q, skin, look, true); for (const s of [1, -1]) bdEye(Q, skin, look, true, s);
    bdFeetUp(Q, skin, look);
  }, 0));
  // the wings, each on its joint at the shoulder
  const wings = [], q = skin.ring(skin.ofS(skin.shoulder), true), x = q.w * 0.62, at = [x, _bdLerp(q.B[1], q.T[1], look.wing.high || 0.74), -_bdLerp(q.B[0], q.T[0], look.wing.high || 0.74)];
  for (const s of [-1, 1]) {
    const P = bdPen(), pivot = new THREE.Group(); pivot.position.set(at[0] * s, at[1], at[2]);
    bdWing(P, look, look.span / 2 - x, s); pivot.add(bdMesh(P, mat, 'wing')); g.add(pivot); wings.push({ pivot: pivot, sign: s });
  }
  if (twig) g.userData.sits = { own: [twig, holds, stands && stands.mesh].filter(Boolean), twig: twig, holds: holds, stands: stands, lean: lean, span: look.span, perch: look.perch, legs: { on: look.legs.on, foot: look.legs.foot } };
  if (walks) g.userData.step = { legs: legs, at: 0.25, on: 0, x: null, z: null };
  Object.assign(g.userData, { wings: wings, folds: folds, air: air, long: { x: look.span }, flap: Object.assign({}, look.hover ? BIRD.hover : BIRD.flap), anim: look.hover ? 'hover' : app.anim || 'perch' });
  g.scale.setScalar(0.01);                                          // (its look is in centimetres: its own size, where nobody says one)
  return g;
}
// The looks a bird wears that nothing else does, its feathers and a hummingbird's wing with the beat seen through it
// (18-flight.js): the graphics card is asked for them before a door is entered (28ga-links.js).
let _bdAhead = null;
function birdLooks() {
  if (_bdAhead) return _bdAhead;
  const t = new THREE.DataTexture(new Uint8Array([128, 128, 128, 255]), 1, 1); t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true;
  const coat = plumeLook({ map: t }, PLUME.lit), thin = Object.assign(coat.clone(), { transparent: true, depthWrite: false });
  for (const m of [coat, thin]) m.userData.kept = true;
  return (_bdAhead = [coat, thin]);
}

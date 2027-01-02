// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings. Do not add ES
// `import`/`export` here.
//
// Design principle P13 — see docs/DESIGN_PHILOSOPHY.md
//
// ── The leafy ends of a tree's or a shrub's branches (V4.64, F369) ──────────
//
// A crown is cards, each an end of a branch, as many as its triangles buy.
// Until V4.64 what was on a card was a painted shoot of six leaves, enlarged
// until the crown was covered: a saskatoon's leaves were drawn 12 cm long. A
// card is now as large as it was and holds as much of the branch as that is:
// a twig, its side shoots, and a leaf at every node, all at their true size.
//
// Four things, in order:
//
//   * a branch end **built** leaf by leaf (`sprigBuild`), from a row of what
//     the species' photographs show (22c-leafrows.js);
//   * how large an end a crown needs (`woodySprigFor`), so that the cards its
//     triangles buy cover it with nothing drawn larger than life;
//   * its **photograph** (`woodySprigLook`): colour on one sheet and which way
//     each leaf faces on another, by the made herbs' own camera
//     (15ia-handcards.js). Taken again for each month that changes its leaves;
//   * how a card **wears** it (`applySprigLook`): the sun falls on each leaf of
//     a card by how that leaf lies, comes through it from behind, and glints.
//
// **Leaves hang the way things fall.** All of a real shoot's do, together, and
// it is most of what makes a crown one thing. A card lies at any angle, so an
// end is built four times over, each time with the ground in another direction
// (SPRIG_HANGS), and a card takes the one whose ground is nearest its own.
//
// A branch end's frame: its foot at the origin, its twig up +y, and +z the
// side its leaves turn to the light. Metres, at life.
//
// Everything but the photograph is pure (tests/test_woody_sprays.py runs it
// under Node): the sizes a crown is planned by do not wait on a renderer.

const SPRIG = {
  tile: [384, 512],          // texels one branch end is photographed at. A saskatoon's is 42 cm long at the
                             // default Detail: 0.8 mm a texel, what a screen shows at an arm's length
  step: 1.16,                // the lengths an end may have go up by this much: a shrub part grown and one grown share
  most: 0.95,                // the longest, metres
  cover: 1.1,                // how many times over the leaves drawn are to cover a crown's shell, where its triangles
                             // buy that. One in full leaf is not seen through. (WOODY_COVER, 03d-woody.js, is what a
                             // crown of painted sprays is asked for)
  seen: 0.77,                // how much of a card a person sees, on the mean, lying and turning as they do
  turn: 0.8,                 // how far a card seen from its side turns about its twig to the eye (radians)
  over: 0.3,                 // and it goes over from one face to the other while the eye is this near its edge (a cosine, each side of it)
  slim: [0.25, 0.45],        // and one whose twig points at the eye draws in to its foot: from where its length is this much foreshortened, to where it is gone
  thin: [0.15, 0.4],         // and one edge-on to the eye the same: by how much of its width is seen
  many: [0.3, 0.9],          // from where a pixel is this many leaves wide to where it is the second, cards come to be drawn by chance
  crisp: 3,                  // and how nearly each is then wholly in a pixel or wholly out
  fine: 7,                   // texels of leaf a step of its outline may be
  dark: 0.62,                // how much darker a leaf is with nothing but leaves close over it
  inner: 0.34,               // and how much darker an end is at its foot, which is inside the crown, than at its tip
  room: 0.6,                 // the share of the sheet's scale that white is written at (as HAND_CARD's)
  petal: 0.78,               // the share of the light behind a photographed petal that comes through it (as `handLit` near the eye)
  keep: 72,                  // megabytes kept of what the standing scene does not wear
};
// Which way is down, in the frame of an end: its shoot climbing steeply, a
// little less, lying level, and drooping. A crown's own cards were counted.
const SPRIG_HANGS = [[0.12, -0.84, -0.53], [-0.42, -0.42, -0.8], [0.5, 0.02, -0.87], [-0.1, 0.5, -0.86]];

// ── what an end is written into ─────────────────────────────────────────────
function _spNew() {
  return { leaf: { pos: [], at: [], own: [], idx: [] }, wood: { pos: [], nrm: [], col: [], idx: [] },
           ends: [], twigs: [], leaves: [], n: 0 };
}

// Half a blade's outline from its foot to its tip, [[across, along], …] in
// shares of its length: the smooth one, toothed where `o.teeth` says (a side),
// each tooth pointing on toward the tip. `fine` texels to a step.
function sprigOutline(o, texels) {
  if (o.shape) return o.shape;                          // one drawn by hand: a lobed leaf's
  const half = o.wide / 2, body = handOutline(o.peak, o.foot, o.tip, o.base), point = o.point || 0;
  // A drawn-out tip: the blade closes at 1 less it, and a narrow taper runs on.
  const out = (y) => Math.max(y < 1 - point ? body(y / (1 - point)) : 0,
                              point && y > 1 - 3.2 * point ? 0.3 * Math.pow((1 - y) / (3.2 * point), 1.25) : 0);
  const plain = Math.max(5, Math.min(14, Math.round(texels / SPRIG.fine))), pts = [];
  const add = (y, dx) => pts.push([Math.max(0.002, half * out(y) + (dx || 0)), y]);
  const teeth = Math.min(o.teeth || 0, Math.floor(texels / 5)), y0 = o.from == null ? 0.08 : o.from;
  if (teeth < 3) {
    for (let i = 0; i <= plain; i++) add(i / plain);
  } else {
    const low = Math.max(1, Math.round(plain * y0)), run = (0.985 - y0) / teeth;
    for (let i = 0; i < low; i++) add(y0 * i / low);
    for (let k = 0; k < teeth; k++) {
      const deep = o.bite * (o.twice && k % 3 ? 0.55 : 1) * Math.min(1, 1.6 * out(y0 + run * k));
      add(y0 + run * k, -deep * 0.5); add(y0 + run * (k + 0.84), deep * 0.5);
    }
  }
  if (pts[pts.length - 1][1] < 1) pts.push([0.002, 1]);
  return pts;
}

// One blade, `len` long, from `from` along `d`, its upper side to `n`. `o`: a
// leaf's row; `own`: [its own tone and turn, how new it is]. The two halves
// meet at a crease and are written apart, so that each takes its own light.
function sprigBlade(B, from, d, n, len, o, pts, own, bend) {
  const L = B.leaf, s = _hdCross(d, n), cols = o.shape ? 3 : 2, odd = own[0] * 13.7 % 1;
  if (o.other && own[0] * 7.3 % 1 < o.other[1]) pts = o.other[0];
  const rise = bend.rise, droop = Math.abs(bend.droop) < 1e-3 ? 1e-3 : bend.droop, P = L.pos, A = L.at, O = L.own;
  // (What is the whole blade's is worked out once: a crown's pictures are a hundred thousand of these.)
  const sinRise = Math.sin(rise), cosRise = Math.cos(rise), cosFold = Math.cos(bend.fold), sinFold = Math.sin(bend.fold);
  const ruled = o.ruled == null ? 0.35 : o.ruled, skew = o.skew || 0, lower = odd > 0.5 ? 1 : -1, [f0, f1, f2] = from, [d0, d1, d2] = d, [n0, n1, n2] = n, [s0, s1, s2] = s, [own0, own1] = own;
  let wide = -Infinity;
  for (let i = 0; i < pts.length; i++) if (pts[i][0] > wide) wide = pts[i][0];
  for (let side = 1; side >= -1; side -= 2) {
    const base = P.length / 3, unlike = o.other || o.lobe ? 1 + side * 0.24 * (odd - 0.5) : 1;       // (a lobed leaf's two sides are never the same)
    let t = 0;
    for (let i = 0; i < pts.length; i++) {
      const x0 = pts[i][0], y0 = pts[i][1];
      t = Math.max(t, pts[i].length > 2 ? pts[i][2] : Math.min(1, y0 - x0 * ruled));
      for (let j = 0; j <= cols; j++) {
        const k = j / cols, x = side * x0 * k * unlike, y = t + (y0 - t) * k - (skew && side === lower && y0 < 0.25 ? skew * k * (1 - 4 * y0) : 0);
        const a = rise - droop * y, ca = Math.cos(a), sa = Math.sin(a), ax = Math.abs(x), u = ax / wide;
        const along = (sinRise - sa) / droop, lift = (ca - cosRise) / droop;
        const tw = bend.twist * y, ct = Math.cos(tw), st = Math.sin(tw);
        // Off the midrib: out by its fold, bent back down toward the margin, and ruffled there.
        const out = x * cosFold, up = ax * sinFold - bend.cup * ax * u
          + (o.wave ? o.wave * u * u * Math.sin(y * 9 + bend.ph + (x > 0 ? 1.4 : 0)) : 0);
        const oo = out * ct - up * st, uu = out * st + up * ct;
        P.push(f0 + len * (d0 * along + n0 * lift + s0 * oo + (n0 * ca - d0 * sa) * uu),
               f1 + len * (d1 * along + n1 * lift + s1 * oo + (n1 * ca - d1 * sa) * uu),
               f2 + len * (d2 * along + n2 * lift + s2 * oo + (n2 * ca - d2 * sa) * uu));
        A.push(x, y, k); O.push(own0, own1, 1);
      }
    }
    const w = cols + 1;
    for (let i = 0; i + 1 < pts.length; i++) {
      for (let j = 0; j < cols; j++) {
        const a = base + i * w + j, b = a + 1, e = a + w, f = e + 1;
        if (side > 0) L.idx.push(a, b, e, b, f, e); else L.idx.push(a, e, b, b, e, f);
      }
    }
  }
  B.n++;
}

// A twig, or a leaf's stalk: a round of `sides` through `pts`, its colour from
// `c0` at its foot to `c1` at its end. Lit by its facing, so it needs no shade.
function sprigTwig(B, pts, r0, r1, c0, c1, sides) {
  const W = B.wood, base = W.pos.length / 3, n = pts.length;
  let u = null;
  for (let i = 0; i < n; i++) {
    const t = _hdUnit(_hdSub(pts[Math.min(n - 1, i + 1)], pts[Math.max(0, i - 1)]));
    u = u ? _hdUnit(_hdSub(u, _hdMul(t, _hdDot(u, t)))) : _hdPerp(t);
    const v = _hdCross(t, u), k = n > 1 ? i / (n - 1) : 0, r = r0 + (r1 - r0) * k, c = handMix(c0, c1, k);
    for (let j = 0; j < sides; j++) {
      const a = j * 6.2832 / sides, m = _hdAdd(_hdMul(u, Math.cos(a)), _hdMul(v, Math.sin(a)));
      W.pos.push(pts[i][0] + m[0] * r, pts[i][1] + m[1] * r, pts[i][2] + m[2] * r);
      W.nrm.push(m[0], m[1], m[2]); W.col.push(c[0], c[1], c[2]);
    }
  }
  for (let i = 0; i + 1 < n; i++) {
    for (let j = 0; j < sides; j++) {
      const a = base + i * sides + j, b = base + i * sides + (j + 1) % sides;
      W.idx.push(a, b, a + sides, b, b + sides, a + sides);
    }
  }
}

// A winter bud: an egg on its twig, darker at its foot.
function _spBud(B, at, dir, len, wid, col) {
  const pts = [0, 0.3, 0.65, 1].map((k) => _hdAdd(at, _hdMul(dir, len * k)));
  const W = B.wood, base = W.pos.length / 3, u = _hdPerp(dir), v = _hdCross(dir, u), rs = [0.55, 1, 0.72, 0.05];
  pts.forEach((q, i) => {
    for (let j = 0; j < 5; j++) {
      const a = j * 6.2832 / 5, m = _hdAdd(_hdMul(u, Math.cos(a)), _hdMul(v, Math.sin(a))), k = 0.75 + 0.35 * i / 3;
      W.pos.push(q[0] + m[0] * rs[i] * wid / 2, q[1] + m[1] * rs[i] * wid / 2, q[2] + m[2] * rs[i] * wid / 2);
      const nn = _hdUnit(_hdAdd(m, _hdMul(dir, (i - 1) * 0.5)));
      W.nrm.push(nn[0], nn[1], nn[2]); W.col.push(col[0] * k, col[1] * k, col[2] * k);
    }
  });
  for (let i = 0; i < 3; i++) {
    for (let j = 0; j < 5; j++) {
      const a = base + i * 5 + j, b = base + i * 5 + (j + 1) % 5;
      W.idx.push(a, b, a + 5, b, b + 5, a + 5);
    }
  }
}

// The prickles along a twig (a gooseberry's, a wild rose's): `K` as the row's
// `twig.prickles`, {every, len: [least, most], wide, col}, each a sliver out
// from the bark and a little back. (`twig.spines`, the longer ones under a bud;
// `few` there is the share of the buds that bear one, a hawthorn's.)
function _spPrickles(B, pts, r, K, rnd) {
  const W = B.wood, c = handRgb(K.col), long = pts.reduce((s, q, i) => s + (i ? _hdLen(_hdSub(q, pts[i - 1])) : 0), 0);
  for (let y = K.every * rnd(); y < long; y += K.every * (0.6 + 0.8 * rnd())) {
    const q = handAlong(pts, y / long), u = _hdPerp(q.dir), v = _hdCross(q.dir, u), a = 6.2832 * rnd(), len = K.len[0] + (K.len[1] - K.len[0]) * Math.pow(rnd(), 1.6);
    _spPrick(W, q, _hdAdd(_hdMul(u, Math.cos(a)), _hdMul(v, Math.sin(a))), r, len, K.wide, c);
  }
}
function _spPrick(W, q, out, r, len, wide, c) {
  const base = W.pos.length / 3, tip = _hdAdd(q.at, _hdAdd(_hdMul(out, r + len), _hdMul(q.dir, -0.18 * len)));
  for (const p of [_hdAdd(q.at, _hdAdd(_hdMul(out, 0.8 * r), _hdMul(q.dir, wide))), _hdAdd(q.at, _hdAdd(_hdMul(out, 0.8 * r), _hdMul(q.dir, -wide))), tip]) {
    W.pos.push(p[0], p[1], p[2]); W.nrm.push(out[0], out[1], out[2]); W.col.push(c[0], c[1], c[2]);
  }
  W.idx.push(base, base + 1, base + 2, base, base + 2, base + 1);
}

// ── one leaf on its shoot ───────────────────────────────────────────────────
// From the node `q` of a shoot running `a`, on the side `r` of it. `E` is the
// end being built: its row, the way down `g`, its random. `k`: its size, as a
// share of the species' own; `fresh`: how new it is, 0 to 1 at the shoot's tip.
function _spLeaf(B, E, q, a, r, k, fresh) {
  const { row, g } = E, rnd = E.chance, o = row.leaf, L = E.L * k, up = _hdMul(g, -1);
  // (Under 0: one of last year's going over, by how far. The photograph's shader reads it.)
  if (row.aged && fresh <= 0 && rnd() < row.aged[0]) fresh = -0.35 - 0.6 * rnd();
  const lean = row.lean + (rnd() - 0.5) * 0.4;
  const d0 = _hdUnit(_hdAdd(_hdMul(a, Math.cos(lean)), _hdMul(r, Math.sin(lean))));
  // Its weight: a new leaf stands, a grown one hangs from its stalk; and in the frost, where a row says so, all of them.
  const d = _hdUnit(_hdAdd(d0, _hdMul(g, (E.limp || row.weight) * (0.5 + 0.7 * rnd()) * (E.limp ? 1 : 1 - 0.6 * fresh))));
  const st = L * row.stalk * (0.8 + 0.4 * rnd());
  let from = q;
  if (st > 0.0008) {
    const m = _hdAdd(q, _hdMul(_hdUnit(_hdAdd(d0, _hdMul(d, 0.3))), st * 0.55));
    from = _hdAdd(m, _hdMul(d, st * 0.45));
    sprigTwig(B, [q, m, from], Math.max(0.0005, L * 0.011), Math.max(0.0004, L * 0.009), E.stalk, E.stalk, 3);
  }
  // Its upper side to the light: the sky, and the open side of the crown.
  let n = _hdAdd(_hdMul(up, row.light), [(rnd() - 0.5) * row.stray, (rnd() - 0.5) * row.stray, 0.5 + (rnd() - 0.5) * row.stray * 0.6]);
  n = _hdSub(n, _hdMul(d, _hdDot(n, d)));
  n = _hdLen(n) < 1e-3 ? _hdPerp(d) : _hdUnit(n);
  if (rnd() < row.flip) n = _hdTurn(n, d, 1.9 + 2.2 * rnd());         // turned, by wind or stalk, to show its back
  const own = [rnd(), fresh], bend = () => ({ rise: o.rise || 0, droop: o.droop * (0.55 + 0.9 * rnd()), twist: (rnd() - 0.5) * 0.5,
                                              fold: Math.min(1.35, o.fold * (0.7 + 0.6 * rnd()) + E.shut), cup: o.cup || 0, ph: rnd() * 6.283 });
  B.leaves.push({ at: from, d: d, n: n, len: L, own: own });
  if (!row.parts) { sprigBlade(B, from, d, n, L, o, E.pts, own, bend()); return; }
  // A divided leaf: leaflets in pairs up a midrib, and the last at its end.
  const P = row.parts, s = _hdCross(d, n), rib = L * P.end, arc = o.droop * 0.5;
  const along = (y) => _hdAdd(from, _hdAdd(_hdMul(d, y * L), _hdMul(n, -arc * y * y * L * 0.5)));
  sprigTwig(B, [from, along(P.end * 0.5), along(P.end)], Math.max(0.0005, L * 0.009), Math.max(0.0003, L * 0.006), E.stalk, E.rib, 3);
  for (const [y, ang, size] of P.pairs) {
    for (const side of [1, -1]) {
      const w = ang + (rnd() - 0.5) * 0.25, out = _hdUnit(_hdAdd(_hdMul(d, Math.cos(w)), _hdMul(s, side * Math.sin(w))));
      const ld = P.hang ? _hdUnit(_hdAdd(out, _hdMul(g, P.hang))) : out;
      const ln = _hdUnit(_hdAdd(n, _hdMul(s, -side * (0.18 + 0.3 * rnd()))));
      const lift = _hdUnit(_hdSub(ln, _hdMul(ld, _hdDot(ln, ld))));
      sprigBlade(B, along(y + (rnd() - 0.5) * 0.012), ld, lift, L * P.len * size * (0.9 + 0.2 * rnd()), o, E.pts, [own[0] * 0.75 + 0.25 * rnd(), fresh], bend());
    }
  }
  sprigBlade(B, along(P.end), d, n, L * P.len * (P.last || 1), o, E.pts, own, bend());
}

// ── a branch end ────────────────────────────────────────────────────────────
// `row` (22c-leafrows.js), its leaf `L` metres long, the whole end `h` long,
// the ground `g`, and a seed. `how`: {leafy: false for the same twigs with
// their buds, size: the share of itself a leaf has grown to, shut: how far it
// is still folded (radians), cold: true for an evergreen's leaves hung as they
// hang in the frost, px: texels its length is to be seen at}. The
// twigs are one run of chance and the leaves another, so every season's are
// the same twigs.
function sprigBuild(row, L, h, g, seed, how) {
  how = how || {};
  if (row.needled) return needledBuild(row, L, h, g, seed, how);            // 22g-conifers.js
  const rnd = mulberry32(seed), B = _spNew(), pair = row.per === 2, px = how.px || SPRIG.tile[1];
  const E = { row, L: L * (how.size || 1), g, rnd, chance: mulberry32(seed + 104729), leafy: how.leafy !== false, shut: how.shut || 0,
              pts: sprigOutline(row.leaf, L * (row.parts ? row.parts.len : 1) * px / h), limp: how.cold ? row.hang : 0,
              stalk: handRgb(row.stalkCol || row.twig.col), rib: handRgb(row.ribCol || row.stalkCol || row.twig.col) };
  const thorn = mulberry32(seed + 52361);
  const tw = row.twig, young = handRgb((E.leafy && tw.green) || tw.col), old = handRgb(tw.old || tw.col), budCol = handRgb(row.bud.col || tw.old || tw.col);
  const reach = L * (1 + row.stalk) * 0.72, top = Math.max(h * 0.4, h - reach), half = h * row.aspect / 2;
  const nodesOf = (pts, from, to, gap, len, fresh) => {
    // A leaf, or a pair, at every node of a shoot.
    const n = Math.max(1, Math.round((to - from) * len / gap)), turn = rnd() * 6.283;
    for (let j = 0; j <= n; j++) {
      const t = from + (to - from) * (n ? j / n : 1), q = handAlong(pts, t), last = j === n;
      const k = (0.68 + 0.32 * Math.sin(Math.PI * Math.min(1, 0.18 + 0.72 * t))) * (0.82 + 0.3 * rnd()) * (last ? 0.8 : 1);
      const young = fresh * Math.max(0, (t - 0.55) / 0.45);
      for (let i = 0; i < row.per; i++) {
        // Alternate leaves stand to two sides or go round; pairs turn a quarter at each node.
        const az = pair ? turn * 0.12 + j * Math.PI / 2 + i * Math.PI : (row.ranks === 2 ? j * Math.PI + (rnd() - 0.5) * 0.7 : turn + j * 2.39996);
        spot(q, az, k, young, last && !pair);
      }
      if (last && row.bud.end && !E.leafy) _spBud(B, q.at, q.dir, row.bud.end[0] * (0.85 + 0.3 * E.chance()), row.bud.end[1], budCol);
      if (tw.spines && !(tw.spines.few && thorn() > tw.spines.few)) {            // one long one under each bud, or three; or a thorn at a `few`
        const u = _hdPerp(q.dir), v = _hdCross(q.dir, u), S = tw.spines;
        for (let i = 0; i < S.each; i++) {
          const a = (row.ranks === 2 ? j * Math.PI : turn + j * 2.39996) + (i - (S.each - 1) / 2) * 1.0;
          _spPrick(B.wood, { at: _hdAdd(q.at, _hdMul(q.dir, -0.0015)), dir: q.dir }, _hdAdd(_hdMul(u, Math.cos(a)), _hdMul(v, Math.sin(a))), tw.r, S.len * (0.75 + 0.5 * thorn()), S.wide, handRgb(S.col));
        }
      }
    }
  };
  // The side of a shoot at `az` round it, brought level by how its leaves twist to the light.
  const spot = (q, az, k, young, onward) => {
    const a = q.dir, X = _hdUnit(_hdSub([1, 0, 0], _hdMul(a, a[0]))), Z = _hdCross(a, X);
    let r = _hdAdd(_hdMul(X, Math.cos(az)), _hdMul(Z, Math.sin(az)));
    const up = _hdMul(g, -1), lift = _hdDot(r, up);
    r = _hdAdd(r, _hdMul(up, -lift * row.flat));
    // Leaves stand before the twig that bears them, on the side the light comes from.
    r = _hdAdd(r, [0, 0, row.fore]);
    r = _hdSub(r, _hdMul(a, _hdDot(r, a)));
    r = _hdLen(r) < 0.15 ? X : _hdUnit(r);
    if (!E.leafy) {
      const bd = _hdUnit(_hdAdd(a, _hdMul(r, row.bud.lean == null ? 0.7 : row.bud.lean)));
      if (row.bud.len) _spBud(B, _hdAdd(q.at, _hdMul(r, tw.r * 0.7)), onward ? a : bd, row.bud.len * (onward ? 1.25 : 0.85 + 0.3 * E.chance()), row.bud.wid, budCol);
      return;
    }
    _spLeaf(B, E, q.at, a, onward ? _hdMul(r, 0.4) : r, k, young);
  };
  const shoot = (from, dir, len, r, bearing, fresh) => {
    // A shoot turns up to the light as it goes, a little crooked at its nodes.
    const toward = _hdUnit(_hdAdd(dir, _hdMul(g, -(row.climb == null ? 0.25 : row.climb))));
    const pts = handPath(from, dir, toward, len, 6, 1).map((q, i) => (i ? _hdAdd(q, [(rnd() - 0.5) * tw.zig * len, 0, (rnd() - 0.5) * tw.zig * len]) : q));
    const first = B.wood.idx.length;
    sprigTwig(B, pts, r, Math.max(0.0005, r * 0.55), fresh ? young : old, young, 4);
    if (tw.prickles) _spPrickles(B, pts, r, tw.prickles, thorn);
    if (bearing) nodesOf(pts, len > 3 * row.gap ? row.bare || 0.14 : 0.35, 1, row.gap, len, fresh);
    const e = pts[pts.length - 1];
    B.ends.push([e[0], e[1], e[2], ..._hdUnit(_hdSub(e, pts[pts.length - 2]))]);
    // The shoot itself, for what may be photographed in its place (22k-woodyparts.js): from where, and which of the wood it is.
    B.twigs[B.ends.length - 1] = { from: from, idx: [first, B.wood.idx.length] };
    return pts;
  };
  // Its own twig: last year's wood below, this year's growth above.
  const main = [];
  for (let i = 0; i <= 8; i++) {
    const t = i / 8;
    main.push([(rnd() - 0.5) * tw.zig * h * 1.2 * (i ? 1 : 0), top * t, (rnd() - 0.5) * tw.zig * h * (i ? 1 : 0)]);
  }
  sprigTwig(B, main, tw.r * 1.5, tw.r * 0.7, old, young, 5);
  if (tw.prickles) _spPrickles(B, main, tw.r * 1.1, tw.prickles, thorn);
  B.ends.push([...main[8], ..._hdUnit(_hdSub(main[8], main[7]))]);
  // Side shoots, longest a little under half way up, shorter to both ends.
  const side = row.side, n = Math.max(0, Math.floor((top * 0.84) / side));
  let lastSide = 0.1;
  for (let j = 0; j < n; j++) {
    const t = Math.min(0.9, (0.1 * top + side * (j + 0.4 + 0.3 * (rnd() - 0.5))) / top), q = handAlong(main, t);
    const env = Math.pow(Math.sin(Math.PI * (0.16 + 0.74 * t)), 0.8);
    for (let i = 0; i < (pair ? 2 : 1); i++) {
      const left = pair ? i : j % 2, ang = row.angle * (0.82 + 0.36 * rnd());
      const az = (left ? Math.PI : 0) + (rnd() - 0.5) * 1.5 + (pair && j % 2 ? 0.9 : 0);
      const len = Math.max(0, (half * env - reach * 0.75) / Math.max(0.35, Math.sin(ang))) * (0.7 + 0.45 * rnd());
      const dir = _hdUnit(_hdAdd(_hdMul(q.dir, Math.cos(ang)), _hdAdd(_hdMul([1, 0, 0], Math.sin(ang) * Math.cos(az)), _hdMul([0, 0, 1], Math.sin(ang) * Math.sin(az)))));
      if (len > row.gap * 1.1) shoot(q.at, dir, len, tw.r * 0.9, true, 1);
      else if (row.spur) _spSpur(B, E, q.at, dir, spot);
      else {
        const k = 0.85 + 0.2 * rnd();
        if (E.leafy) _spLeaf(B, E, q.at, q.dir, _hdUnit(_hdSub(dir, _hdMul(q.dir, _hdDot(dir, q.dir)))), k, 0);
      }
    }
    lastSide = t;
  }
  // On old wood leaves come from spurs; past the last side shoot, from every node.
  if (row.spur) {
    for (let y = row.spurGap * (0.6 + 0.6 * rnd()), j = 0; y < top * lastSide; y += row.spurGap * (0.7 + 0.6 * rnd()), j++) {
      const q = handAlong(main, y / top), az = j * 2.39996 + rnd();
      _spSpur(B, E, q.at, _hdUnit([Math.cos(az), 0.5, Math.sin(az) * 0.8 + 0.25]), spot);
    }
  } else if (n && !row.tuft) nodesOf(main, 0.12, lastSide, row.gap * 1.4, top, 0);
  nodesOf(main, n ? lastSide : 0.1, 1, row.gap, top, 1);
  return B;
}

// A spur: a few millimetres of old wood and a tuft of leaves at its end.
function _spSpur(B, E, at, dir, spot) {
  const { row, rnd } = E, len = row.gap * (0.3 + 0.4 * rnd()) + 0.003, tip = _hdAdd(at, _hdMul(dir, len));
  sprigTwig(B, [at, tip], row.twig.r * 0.9, row.twig.r * 0.8, handRgb(row.twig.old || row.twig.col), handRgb(row.twig.old || row.twig.col), 4);
  const turn = rnd() * 6.283, many = row.spur + Math.round((rnd() - 0.5) * 2), n = E.leafy ? many : 1;
  for (let i = 0; i < n; i++) spot({ at: tip, dir: dir }, turn + i * 6.2832 / n, 0.62 + 0.42 * E.chance(), 0, !E.leafy);
  B.ends.push([tip[0], tip[1], tip[2], dir[0], dir[1], dir[2]]);
}

// ── its shade, and how much of it a person sees ─────────────────────────────
// The end seen from its open side on a grid of `N` rows: the nearest thing in
// each square. By it every leaf is darkened by what lies over it (`own`'s
// third number), and the grid says how much of the card is leaf. Returns
// {box: [left, right, bottom, top], leaf: square metres of leaf seen,
// cover: of anything, as a share of the box, tone: the mean of the shade}.
function sprigShade(B, L, N, row) {
  const dark = row && row.dark != null ? row.dark : SPRIG.dark, inner = row && row.inner != null ? row.inner : SPRIG.inner;
  let x0 = 0, x1 = 0, y0 = 0, y1 = 0;
  for (const { pos } of [B.leaf, B.wood]) {
    for (let i = 0; i < pos.length; i += 3) {
      const x = pos[i], y = pos[i + 1];
      if (x < x0) x0 = x; else if (x > x1) x1 = x;
      if (y < y0) y0 = y; else if (y > y1) y1 = y;
    }
  }
  const pad = 0.012 * (y1 - y0);
  x0 -= pad; x1 += pad; y1 += pad;
  const c = (y1 - y0) / N, cols = Math.max(4, Math.ceil((x1 - x0) / c)), Z = new Float32Array(N * cols).fill(-9), is = new Uint8Array(N * cols);
  for (const [M, what] of [[B.leaf, 1], [B.wood, 2]]) {
    const p = M.pos, f = M.idx, n = p.length / 3, X = new Float64Array(n), Y = new Float64Array(n);
    for (let i = 0; i < n; i++) { X[i] = (p[3 * i] - x0) / c; Y[i] = (p[3 * i + 1] - y0) / c; }
    for (let i = 0; i < f.length; i += 3) {
      const a = f[i], b = f[i + 1], d = f[i + 2], ax = X[a], ay = Y[a], ex = X[b] - ax, ey = Y[b] - ay, gx = X[d] - ax, gy = Y[d] - ay;
      // The squares whose middles it could cover: most are smaller than a square, and cover none.
      const lx = Math.min(ax, X[b], X[d]), hx = Math.max(ax, X[b], X[d]), ly = Math.min(ay, Y[b], Y[d]), hy = Math.max(ay, Y[b], Y[d]);
      const u0 = Math.max(0, Math.floor(lx)), u1 = Math.min(cols - 1, Math.floor(hx)), v0 = Math.max(0, Math.floor(ly)), v1 = Math.min(N - 1, Math.floor(hy));
      if ((u0 === u1 && (u0 + 0.5 < lx || u0 + 0.5 > hx)) || (v0 === v1 && (v0 + 0.5 < ly || v0 + 0.5 > hy))) continue;
      const det = ex * gy - gx * ey;
      if (Math.abs(det) < 1e-9) continue;
      const az = p[3 * a + 2], ez = p[3 * b + 2] - az, gz = p[3 * d + 2] - az;
      for (let v = v0; v <= v1; v++) {
        const qy = v + 0.5 - ay;
        for (let u = u0; u <= u1; u++) {
          const qx = u + 0.5 - ax, w1 = (qx * gy - gx * qy) / det, w2 = (ex * qy - qx * ey) / det;
          if (w1 < 0 || w2 < 0 || w1 + w2 > 1) continue;
          const z = az + w1 * ez + w2 * gz, at = v * cols + u;
          if (z > Z[at]) { Z[at] = z; is[at] = what; }
        }
      }
    }
  }
  let leaf = 0, any = 0;
  for (let i = 0; i < is.length; i++) { if (is[i]) any++; if (is[i] === 1) leaf++; }
  // How much stands over a point: looked for in two rings, half a leaf's width and a leaf's off.
  const P = B.leaf.pos, own = B.leaf.own, NX = new Float64Array(14), NY = new Float64Array(14), far = new Float64Array(14), clear = 0.06 * L;
  for (let i = 0; i < 14; i++) { const r = i < 6 ? 0.22 : 0.5, a = i < 6 ? i * 6.2832 / 6 + r : (i - 6) * 6.2832 / 8 + r; NX[i] = Math.cos(a) * r * L / c; NY[i] = Math.sin(a) * r * L / c; far[i] = 0.55 * (r * L) + 1e-6; }
  const ring = 0.51 * L / c;                       // (nowhere farther off than this is looked at, so most points need not ask whether they are on the grid)
  let sum = 0, many = 0;
  for (let i = 0; i < P.length; i += 3) {
    const u = (P[i] - x0) / c, v = (P[i + 1] - y0) / c, z = P[i + 2], inside = u >= ring && v >= ring && u + ring < cols && v + ring < N;
    let over = 0;
    for (let k = 0; k < 14; k++) {
      const a = u + NX[k], b = v + NY[k];
      if (!inside && !(a >= 0 && b >= 0 && a < cols && b < N)) continue;
      const up = Z[(b | 0) * cols + (a | 0)] - z - clear;
      if (up > 0) over += up < far[k] ? up / far[k] : 1;
    }
    const shade = own[i + 2] = (1 - dark * Math.min(1, 1.8 * over / 14)) * (1 - inner * Math.pow(1 - Math.min(1, P[i + 1] / (0.8 * y1)), 1.3));
    if (u >= 0 && v >= 0 && u < cols && v < N && z > Z[(v | 0) * cols + (u | 0)] - 0.03 * L) { sum += shade; many++; }
  }
  return { box: [x0, x1, y0, y1], leaf: leaf * c * c, cover: any / is.length, tone: many ? sum / many : 1 };
}

// ── as it is photographed ───────────────────────────────────────────────────
// (22f-spraylook.js.) A built end's two pieces, `dx` metres along, as the numbers
// the graphics card is sent: [{leaf: is it its leaves, attrs: [[name, numbers, how
// many each]], index}].
function sprigPieces(B, dx) {
  const out = [];
  for (const [M, leaf] of [[B.leaf, true], [B.wood, false]]) {
    if (!M.idx.length) continue;
    const pos = new Float32Array(M.pos), idx = pos.length / 3 > 65535 ? new Uint32Array(M.idx) : new Uint16Array(M.idx);
    for (let i = 0; i < pos.length; i += 3) pos[i] += dx;
    // (Needles say which way they face: outward from their twig.)
    const attrs = [['position', pos, 3], ['normal', M.nrm ? new Float32Array(M.nrm) : _hdNormals(pos, idx), 3]];
    if (leaf) attrs.push(['aAt', new Float32Array(M.at), 3], ['aOwn', new Float32Array(M.own), 3]);
    else attrs.push(['aCol', new Float32Array(M.col), 3]);
    out.push({ leaf: leaf, attrs: attrs, index: idx });
  }
  return out;
}
// One of the four ends of `sp` ({row, L, h, seed}) for its photograph, `how` it is
// this month (sprigBuild); and its pieces, once whatever takes the place of a twig
// has (22k-woodyparts.js), for a leaf is shaded by the wood that is over it.
function sprigEnd(sp, i, how) { return sprigBuild(sp.row, sp.L, sp.h, _hdUnit(SPRIG_HANGS[i]), sp.seed + 31 * i, how); }
function sprigEndPieces(sp, B, i) {
  sprigShade(B, sp.L * (sp.row.parts ? sp.row.parts.len : 1), 128, sp.row);
  return sprigPieces(B, i * sprigApart(sp));
}
const sprigApart = (sp) => 4 * sp.h * sp.row.aspect + 1;       // metres from one to the next, before the one camera

// ── how large an end a crown needs ──────────────────────────────────────────
const _SPRIGS = new Map();                 // species, leaf and length -> its four ends
function _spAt(key, row, L, k) {
  const full = key + '|' + L + '|' + k;
  let sp = _SPRIGS.get(full);
  if (sp) return sp;
  const h = 0.1 * Math.pow(SPRIG.step, k), seed = 7919 + hashPid(key) % 100000;
  const tiles = SPRIG_HANGS.map((g, i) => {
    const B = sprigBuild(row, L, h, _hdUnit(g), seed + 31 * i, { px: 40 }), S = sprigShade(B, L * (row.parts ? row.parts.len : 1), 96, row);
    return { g: _hdUnit(g), box: S.box, leaf: S.leaf, cover: S.cover, tone: S.tone, ends: B.ends, n: B.n };
  });
  const mean = (f) => tiles.reduce((s, t) => s + f(t), 0) / tiles.length;
  sp = { key: full, row, L, h, k, seed, tiles, leaf: mean((t) => t.leaf), cover: mean((t) => t.cover), leaves: mean((t) => t.n) };
  _SPRIGS.set(full, sp);
  return sp;
}

// The branch end for a crown of `area` square metres that `n` cards are to
// cover: the shortest that will, at life size. `drawn`: the scene's block.
// Null for what this does not make (needles; a species drawn by rule), and on
// graphics that cannot take the pictures: those crowns wear painted sprays.
function woodySprigFor(p, area, n) {
  const row = typeof sprigRowFor === 'function' && SPRIG.on !== false ? sprigRowFor(p) : null, d = p && p.drawn;
  if (row && window.woodySpraysCan && !woodySpraysCan()) return null;
  if (!row || !d || !(n > 0)) return null;
  const L = Math.max(0.006, d.leaf_m), key = row.key;
  const rung = (h) => Math.log(h / 0.1) / Math.log(SPRIG.step), last = Math.floor(rung(SPRIG.most));
  // No shorter than a shoot of a few leaves; and a first guess, at four tenths covered.
  const least = Math.ceil(rung(Math.max(0.05, L * (1 + row.stalk) * (row.least || 2.6))));
  let k = Math.max(least, Math.min(last, Math.floor(rung(Math.sqrt(SPRIG.cover * area / (n * SPRIG.seen * 0.4 * row.aspect))))));
  const needs = (sp) => SPRIG.cover * area / (sp.leaf * SPRIG.seen);
  let sp = _spAt(key, row, L, k);
  while (needs(sp) > n && k < last) sp = _spAt(key, row, L, ++k);
  while (k > least) {
    const less = _spAt(key, row, L, k - 1);
    if (needs(less) > n) break;
    sp = less; k--;
  }
  return sp;
}

// Low down a leafy end lies along the ground and not in it, where its picture
// was cut off along a straight line (V4.67): it rises from where it starts by a
// quarter of its length at least, and its leaves are the more level the less
// room there is under its twig. `at` where it starts, `T` along it, `N` the side
// its leaves turn to the light, `k` how large it is. Returns the two it is to
// have: the same ones, higher up.
function _spLie(sp, at, T, N, k) {
  if (sp.half == null) sp.half = Math.max(...sp.tiles.map((t) => Math.max(-t.box[0], t.box[1])));
  const half = k * sp.half, h = k * sp.h, turf = 0.02;
  if (at[1] > half + h) return [T, N];
  const rise = Math.min(0.9, 0.25 - (at[1] - turf) / h), flat = () => _lbLen2(T[0], T[2]);
  if (T[1] < rise && flat() > 0.05) {
    const l = Math.sqrt(1 - rise * rise) / flat();
    T = [T[0] * l, rise, T[2] * l];
    N = _lbUnit(_lbAdd(N, T, -(N[0] * T[0] + N[1] * T[1] + N[2] * T[2])));
  }
  const S = _lbCross(T, N), l = flat(), room = Math.max(0, Math.min(at[1], at[1] + T[1] * h) - turf) / half;
  if (Math.abs(S[1]) <= room || l < 0.05) return [T, N];
  // Its sides: one level, one up, and as much of the second as there is room for.
  const x = [-T[2] / l, 0, T[0] / l], y = _lbCross(x, T), s = Math.min(1, room / l) * Math.sign(S[1]), c = Math.sqrt(1 - s * s);
  return [T, _lbCross(_lbMix(x, y, (x[0] * S[0] + x[2] * S[2]) < 0 ? -c : c, s), T)];
}

// One card of a crown: at `at` along `T`, its leaves' light on the side `N`,
// `k` times life size. Written into the crown's leaves, its ends with them.
function woodySprigCard(G, sp, at, T, N, k, shade, rng) {
  [T, N] = _spLie(sp, at, T, N, k);
  const F = G.F, S = _lbCross(T, N), d0 = -S[1], d1 = -T[1], d2 = -N[1];
  // The end whose leaves hang most as this card's would, turned over left to
  // right where that is nearer; now and then the next best, so no two in a row match.
  // (Written without making a thing to throw away: a wood has a million cards, V4.86.)
  let i = -1, m = 0, best = 0, i2 = -1, m2 = 0, next = 0;
  for (let j = 0; j < sp.tiles.length; j++) {
    const g = sp.tiles[j].g;
    for (let s = 1; s > -2; s -= 2) {
      const fit = g[0] * s * d0 + g[1] * d1 + g[2] * d2;
      if (i < 0 || fit > best) { i2 = i; m2 = m; next = best; i = j; m = s; best = fit; } else if (i2 < 0 || fit > next) { i2 = j; m2 = s; next = fit; }
    }
  }
  if (i2 >= 0 && next > best - 0.35 && rng() < 0.4) { i = i2; m = m2; }
  const tile = sp.tiles[i], x0 = tile.box[0], x1 = tile.box[1], y0 = tile.box[2], y1 = tile.box[3], base = F.pos.length / 3, u0 = (i % 2) / 2, v0 = Math.floor(i / 2) / 2;
  const hue = (rng() - 0.5) * 0.12, red = shade * (1 + hue), blue = shade * (1 - 1.3 * hue);
  const put = (x, y, z) => [at[0] + k * (S[0] * x * m + T[0] * y + N[0] * z), at[1] + k * (S[1] * x * m + T[1] * y + N[1] * z), at[2] + k * (S[2] * x * m + T[2] * y + N[2] * z)];
  for (let c = 0; c < 4; c++) {                    // (0, 0), (1, 0), (1, 1), (0, 1)
    const u = c === 1 || c === 2 ? 1 : 0, v = c > 1 ? 1 : 0, x = x0 + (x1 - x0) * u, y = y0 + (y1 - y0) * v;
    F.pos.push(at[0] + k * (S[0] * x * m + T[0] * y + N[0] * 0), at[1] + k * (S[1] * x * m + T[1] * y + N[1] * 0), at[2] + k * (S[2] * x * m + T[2] * y + N[2] * 0));
    F.col.push(red, shade, blue); F.uv.push(u0 + u / 2, v0 + v / 2); F.along.push(T[0], T[1], T[2], m); F.side.push(k * x * m, k * y);
  }
  // Wound so that its front is always the side its leaves turn to the light.
  if (m > 0) F.idx.push(base, base + 1, base + 2, base, base + 2, base + 3);
  else F.idx.push(base, base + 2, base + 1, base, base + 3, base + 2);
  // Where a flower or a fruit may go (03d-woody.js woodySites): its own twig's
  // end. The others' are in `tile.ends`; with all of them counted, a share of a
  // crown's ends was all on the few cards that stand furthest out.
  const e = tile.ends[0];
  // (`root`: where on the wood that twig starts, for the one a part near the eye brings with it; `T` and `N`, how
  // its card lies, which a part further off goes in with: 22k-woodyparts.js.)
  G.tips.push(put(e[0], e[1], e[2]));
  G.feet.push(Object.assign(put(e[0] - e[3] * 0.06, e[1] - e[4] * 0.06, e[2] - e[5] * 0.06), { root: at.slice(), T: T, N: N }));
}

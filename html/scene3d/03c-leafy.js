// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html — it shares the global scope
// with its siblings (THREE and friends are globals set by the
// bootstrap). Do not add ES `import`/`export` here.
//
// Design principle P5 — see docs/DESIGN_PHILOSOPHY.md
//
// A wildflower drawn from its own numbers (V3.48, F268).
//
// The baked herb figures are seven shapes in three leaf sizes, stretched to a
// plant's height and width. Read against photographs of the region's natives,
// 112 plants had leaves the wrong size, 87 the wrong outline and 44 the wrong
// kind of body. Where somebody has read a plant's leaf and habit numbers
// (src/herb_habit.py writes a `drawn` block with body 'leafy'), this chunk
// builds the plant from them, in metres: the leaf at its length and outline,
// set on the stem as its arrangement says, on as many stems as it carries.
// One body is built for a species and placed for each plant of it.
//
// What nothing records, and is derived here as a stated estimate: how far
// apart the leaves sit (INTERNODE, a multiple of the leaf's length), how many
// leaves a whorl has (WHORL), how many a rosette holds (from its
// circumference), how the leaves are held, and a compound leaf's leaflet
// count. A plant carries more leaves than a budget allows, so the count is
// cut to LEAFY_BUDGET, simplest leaves first, then leaves a stem, then stems.

// The forms (src/herb_habit.py FORMS; tests/test_herb_habit.py holds them equal).
const LEAFY_FORMS = ['stems', 'colony', 'rosette', 'tuft', 'mat', 'umbrella', 'fronds'];
// Triangles one plant may spend, by detail level. Stylised draws none of these.
const LEAFY_BUDGET = [0, 1800, 3200];
// Leaf spacing up a stem, as a multiple of the leaf's length.
const INTERNODE = { alternate: 0.22, opposite: 0.75, whorled: 1.0 };
// How far the outermost stem of a clump leans from upright, in radians, by habit.
const SPLAY = { erect: 0.14, clump: 0.3, ferny: 0.26, colony: 0.04 };
const WHORL = 4;
// Where a stem's side branches leave it, as shares of its height. Each ends in
// a flower cluster, as the stem's own tip does, so a stem carries one more
// cluster than it has forks (src/herb_habit.py TIPS_PER_STEM; a test holds
// the two equal).
const FORKS = { branched_above: [0.56, 0.64, 0.72],
                branched_throughout: [0.3, 0.38, 0.46, 0.54, 0.62, 0.7, 0.78] };
// Leaves whose blade stands off on a stalk: longer than the blade at the
// ground (STALK_BASAL), a third of it on a stem (STALK_STEM).
const _LONG_STALKED = { cordate: 1, reniform: 1, orbicular: 1, palmately_lobed: 1,
                        trifoliate: 1, compound_palmate: 1, ternate: 1, sagittate: 1 };
const STALK_BASAL = 1.2, STALK_STEM = 0.3;
// How far out a branch above reaches, as a share of the plant's height and
// never past its outline (V3.67, an estimate read off the asters' photographs).
const BRANCH_OPEN = 0.25;
// A ternate leaf this long is divided twice, and its stalks droop by about this
// much (a share of straight down mixed in), both estimates (V3.65).
const TERNATE_TWICE_M = 0.1, TERNATE_DROOP = 0.15;
const _stalkAtGround = (shape) => (_LONG_STALKED[shape] ? STALK_BASAL : 0);
// Where along its length a simple leaf is widest: the one cross-section a
// leaf drawn as a kite keeps.
const _PEAK_T = { lanceolate: 0.3, linear: 0.5, strap: 0.5, ovate: 0.38,
                  elliptic: 0.5, obovate: 0.66, spatulate: 0.72, orbicular: 0.5,
                  cordate: 0.3, reniform: 0.36, sagittate: 0.2, needle: 0.3,
                  awl: 0.2, scale: 0.3 };

// ── a geometry being written ────────────────────────────────────────────────
function _lbNew() { return { pos: [], col: [], idx: [], tips: [] }; }
const _lbAdd = (a, b, k) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k];
const _lbMix = (a, b, ca, cb) => [a[0] * ca + b[0] * cb, a[1] * ca + b[1] * cb,
                                  a[2] * ca + b[2] * cb];
// How long a line is, in the plane and in space: Math.hypot to the last bit, as the browser works it out (scaled by
// the largest, and summed with what each sum lost put back). By its name that costs ten times as much, and a wood
// asks for it by the million (V4.86).
function _lbLen2(x, y) {
  x = Math.abs(x); y = Math.abs(y);
  const m = x > y ? x : y;
  if (!(m > 0)) return x + y;
  const p = x / m, q = y / m;
  return Math.sqrt(p * p + q * q) * m;
}
function _lbLen(x, y, z) {
  x = Math.abs(x); y = Math.abs(y); z = Math.abs(z);
  const m = x > y ? (x > z ? x : z) : y > z ? y : z;
  if (!(m > 0)) return x + y + z;
  const p = x / m, q = y / m, r = z / m, pp = p * p, qq = q * q, s = pp + qq;
  return Math.sqrt(s + (r * r - ((s - pp) - qq))) * m;
}
function _lbUnit(v) {
  const n = _lbLen(v[0], v[1], v[2]) || 1;
  return [v[0] / n, v[1] / n, v[2] / n];
}
const _lbCross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2],
                            a[0] * b[1] - a[1] * b[0]];

// A simple leaf's half-width at `t` along it, 0 to 1 of the widest. The lance
// outline here is widest below the middle and narrows to both ends; the herb
// forms' `lance` profile is widest at the base, a triangle.
function _lbProfile(shape, t) {
  if (shape === 'lanceolate') return Math.pow(Math.sin(Math.PI * Math.pow(t, 0.6)), 0.9);
  return _leafWidth(shape, t);                    // 03-herbs.js
}

// One flat blade from `A` along `T`, `S` across it, `L` long and `W` wide,
// bending away from the sky by `droop` radians over its length. `segs` 1 is a
// kite of two triangles: base, widest point, tip.
function _lbBlade(B, A, T, S, L, W, shape, segs, droop, shade) {
  let N = _lbCross(T, S);
  if (N[1] < 0) N = [-N[0], -N[1], -N[2]];
  const base = B.pos.length / 3;
  // Where each vertex is on the leaf, for its veins and fold (01c-leaves.js,
  // V4.34): across from -1 to 1, along from 0 to 1 (2 to 3: veins along it).
  const uvs = B.uvs || (B.uvs = []), v0 = typeof LEAF_PARALLEL !== 'undefined' && LEAF_PARALLEL[shape] ? 2 : 0;
  if (segs <= 1) {                       // base, the two sides at the widest, tip
    const dn = droop * 0.5, tip = _lbAdd(_lbAdd(A, T, L * Math.cos(dn)), N, -L * Math.sin(dn));
    const m = _lbAdd(_lbAdd(A, T, L * (_PEAK_T[shape] || 0.4)), N, -L * Math.sin(dn) * 0.3);
    B.pos.push(A[0], A[1], A[2], m[0] - S[0] * W / 2, m[1] - S[1] * W / 2, m[2] - S[2] * W / 2,
               m[0] + S[0] * W / 2, m[1] + S[1] * W / 2, m[2] + S[2] * W / 2,
               tip[0], tip[1], tip[2]);
    for (let i = 0; i < 12; i++) B.col.push(shade);
    const pk = _PEAK_T[shape] || 0.4;
    uvs.push(base, 0, v0, base + 1, -1, v0 + pk, base + 2, 1, v0 + pk, base + 3, 0, v0 + 1);
    B.idx.push(base, base + 1, base + 2, base + 1, base + 3, base + 2);
    return tip;
  }
  const ts = Array.from({ length: segs + 1 }, (_, i) => i / segs);
  let c = A, t = T, prev = 0;
  for (const tt of ts) {
    const dt = tt - prev;
    if (dt > 0) {
      c = _lbAdd(c, t, L * dt);
      if (droop) {
        const a = droop * dt, cs = Math.cos(a), sn = Math.sin(a);
        const t2 = _lbUnit(_lbMix(t, N, cs, -sn));
        N = _lbUnit(_lbMix(N, t, cs, sn));
        t = t2;
      }
    }
    const w = 0.5 * W * (tt <= 0 ? 0.12 : tt >= 1 ? 0.03 : _lbProfile(shape, tt));
    B.pos.push(c[0] - S[0] * w, c[1] - S[1] * w, c[2] - S[2] * w,
               c[0] + S[0] * w, c[1] + S[1] * w, c[2] + S[2] * w);
    B.col.push(shade, shade, shade, shade, shade, shade);
    uvs.push(B.pos.length / 3 - 2, -1, v0 + tt, B.pos.length / 3 - 1, 1, v0 + tt);
    prev = tt;
  }
  for (let i = 0; i < ts.length - 1; i++) {
    const a = base + i * 2;
    B.idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2);
  }
  return c;                                        // the tip
}

// One leaf of any outline. `L` is the blade's length; `lod` 0 to 2 is how much
// is spent on it. A divided leaf is its parts, each a blade in the leaf's plane.
function _lbLeaf(B, A, T, S, L, shape, lod, droop, shade) {
  const segs = lod >= 2 ? 4 : (lod === 1 ? 2 : 1);
  const part = (a, at, len, ratio, shp, sg) => {
    const cs = Math.cos(a), sn = Math.sin(a);
    _lbBlade(B, at, _lbMix(T, S, cs, sn), _lbMix(T, S, -sn, cs), len, len * ratio,
             shp, sg || 1, 0, shade);
  };
  const at = (f) => _lbAdd(A, T, L * f);
  const rib = (len) => _lbBlade(B, A, T, S, len, Math.max(0.0016, L * 0.02),
                                'linear', 1, 0, shade * 0.9);
  switch (shape) {
    case 'palmately_lobed': {          // a maple's leaf: lobes fanned from the stalk
      const n = lod ? 5 : 3;
      for (let i = 0; i < n; i++) {
        const a = (i / (n - 1) - 0.5) * 2.3;
        part(a, A, L * (1 - 0.36 * Math.abs(a) / 1.15), 0.5, 'elliptic', lod >= 2 ? 2 : 1);
      }
      return;
    }
    case 'lobed':                      // an oak's: lobes down both sides of a midrib
    case 'pinnatifid': {               // cut nearly to the midrib, the lobes narrow
      const fine = shape === 'pinnatifid';
      _lbBlade(B, A, T, S, L, L * (fine ? 0.12 : 0.3), 'elliptic', Math.min(2, segs),
               droop, shade);
      const pairs = fine ? (lod ? 4 : 3) : (lod ? 3 : 2);
      for (let k = 1; k <= pairs; k++) {
        const f = 0.1 + 0.72 * k / (pairs + 0.5);
        const len = L * (fine ? 0.3 : 0.34) * (1 - 0.4 * f);
        part(0.95, at(f), len, fine ? 0.3 : 0.55, 'elliptic');
        part(-0.95, at(f), len, fine ? 0.3 : 0.55, 'elliptic');
      }
      return;
    }
    case 'compound_pinnate': {         // leaflets in pairs along a stalk, one at the end
      const pairs = lod ? 4 : 3;
      const len = L * Math.min(0.36, 1.5 / (2 * pairs + 1));
      rib(L * 0.9);
      for (let k = 0; k < pairs; k++) {
        const f = 0.14 + 0.66 * k / Math.max(1, pairs - 1);
        part(1.05, at(f), len, 0.45, 'elliptic');
        part(-1.05, at(f), len, 0.45, 'elliptic');
      }
      part(0, at(0.86), len * 1.1, 0.45, 'elliptic');
      return;
    }
    case 'trifoliate':                 // three leaflets from one point
      for (const a of [0, 1.05, -1.05]) part(a, A, L * 0.62, 0.62, 'obovate', lod >= 2 ? 2 : 1);
      return;
    case 'compound_palmate': {         // a lupine's: narrow leaflets in a fan
      const n = lod ? 7 : 5;
      for (let i = 0; i < n; i++)
        part((i / (n - 1) - 0.5) * 2.7, A, L * 0.6, 0.24, 'elliptic');
      return;
    }
    case 'bipinnate': {                // a yarrow's: divided, and divided again
      const pairs = lod ? 6 : 5;
      rib(L * 0.92);
      for (let k = 0; k <= pairs; k++) {
        const f = 0.1 + 0.8 * k / pairs, len = L * 0.24 * (1 - 0.6 * Math.abs(f - 0.35));
        for (const a of (k === pairs ? [0] : [1.0, -1.0])) {
          part(a, at(f), len, 0.42, 'lanceolate');
          if (lod >= 2) {              // the second division
            const cs = Math.cos(a), sn = Math.sin(a);
            const mid = _lbAdd(at(f), _lbMix(T, S, cs, sn), len * 0.45);
            part(a + 0.8, mid, len * 0.45, 0.35, 'lanceolate');
            part(a - 0.8, mid, len * 0.45, 0.35, 'lanceolate');
          }
        }
      }
      return;
    }
    case 'ternate': {                  // a columbine's: three stalks of three leaflets
      // A big one (a meadow-rue's, a baneberry's, a sarsaparilla's, from
      // TERNATE_TWICE_M) divides in threes and in threes again, each stalk
      // drooping, so the leaf is a dome of small leaflets and not one flat
      // plate of nine (V3.65). How far each stalk droops is an estimate.
      // No two stalks droop alike and no two leaflets face the same way: all
      // level, a big leaf was a disc seen edge on.
      const big = L >= TERNATE_TWICE_M, twice = lod && big;
      let k = Math.abs(A[0] * 7919 + A[1] * 104729 + A[2] * 1299709) % 1000;
      const rnd = () => ((k = (k * 9301 + 49297) % 233280) / 233280);
      const tern = (A0, D, Sd, len, again) => {
        for (const a of [0, 0.95, -0.95]) {
          const cs = Math.cos(a), sn = Math.sin(a);
          const fall = big ? TERNATE_DROOP * (0.3 + 1.4 * rnd()) : 0;
          const d = _lbUnit(_lbAdd(_lbMix(D, Sd, cs, sn), [0, -1, 0], fall));
          const sd = _lbUnit(_lbMix(Sd, D, cs, -sn));
          const end = _lbAdd(A0, d, len * 0.42);
          _lbBlade(B, A0, d, sd, len * 0.42, Math.max(0.0014, L * 0.016), 'linear', 1, 0, shade * 0.9);
          if (again) { tern(end, d, sd, len * 0.5, false); continue; }
          if (!lod) { part2(d, sd, 0, end, len * 0.42, 0.8); continue; }
          for (const b of [0, 0.9, -0.9]) part2(d, sd, b, end, len * 0.36, 0.75);
        }
      };
      const part2 = (D, Sd, b, at0, len, ratio) => {
        const cs = Math.cos(b), sn = Math.sin(b), Tl = _lbMix(D, Sd, cs, sn);
        let Sl = _lbMix(D, Sd, -sn, cs);
        if (big) {                     // rolled about its own midrib
          const r = (rnd() - 0.5) * 1.6, up = _lbUnit(_lbCross(Tl, Sl));
          Sl = _lbUnit(_lbMix(Sl, up, Math.cos(r), Math.sin(r)));
        }
        _lbBlade(B, at0, Tl, Sl, len, len * ratio, 'obovate', 1, 0, shade * (big ? 0.88 + 0.24 * rnd() : 1));
      };
      tern(A, T, S, L, twice);
      return;
    }
    default:
      _lbBlade(B, A, T, S, L, leafWidthFor(shape, L), shape, segs, droop, shade);
  }
}

// What one leaf of `shape` costs at `lod`, in triangles: counted off a leaf
// actually built, so the budget cannot drift from the builder.
const _LEAF_COST = new Map();
function leafyLeafCost(shape, lod, L) {
  const big = shape === 'ternate' && (L == null || L >= TERNATE_TWICE_M);   // divided twice
  const key = shape + '|' + lod + (big ? '|big' : '');
  let c = _LEAF_COST.get(key);
  if (c == null) {
    const B = _lbNew();
    _lbLeaf(B, [0, 0, 0], [0, 1, 0], [1, 0, 0], big ? 1 : 0.05, shape, lod, 0, 1);
    c = B.idx.length / 3;
    _LEAF_COST.set(key, c);
  }
  return c;
}

// A stem through `pts`, three-sided, `r0` thick at its foot and `r1` at its tip.
function _lbTube(B, pts, r0, r1, shade) {
  const base = B.pos.length / 3, n = pts.length;
  let along = B.wd ? woodStart(B) : 0, was = r0;             // a woody stem's own (02f-bark.js)
  for (let i = 0; i < n; i++) {
    const d = _lbUnit(_lbAdd(pts[Math.min(n - 1, i + 1)], pts[Math.max(0, i - 1)], -1));
    const u = _lbUnit(_lbCross(d, Math.abs(d[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0]));
    const v = _lbCross(d, u), r = r0 + (r1 - r0) * i / Math.max(1, n - 1);
    if (B.wd && i) { along += woodGirths(pts[i - 1], pts[i], was, r); was = r; }
    for (let k = 0; k < 3; k++) {
      const a = k * 2.0944, cs = Math.cos(a) * r, sn = Math.sin(a) * r;
      B.pos.push(pts[i][0] + u[0] * cs + v[0] * sn, pts[i][1] + u[1] * cs + v[1] * sn,
                 pts[i][2] + u[2] * cs + v[2] * sn);
      B.col.push(shade, shade, shade);
      if (B.wd) B.wd.push(Math.cos(a), Math.sin(a), along, r);
    }
  }
  for (let i = 0; i < n - 1; i++) {
    for (let k = 0; k < 3; k++) {
      const a = base + i * 3 + k, b = base + i * 3 + (k + 1) % 3;
      B.idx.push(a, b, a + 3, b, b + 3, a + 3);
    }
  }
  // (A woody one is closed at its tip: with the eye at a twig's end it was a pipe, dark inside, V5.17.)
  if (B.wd) B.idx.push(base + 3 * n - 3, base + 3 * n - 2, base + 3 * n - 1);
}

// A leaf set on a stem or at the ground: out at bearing `az`, rising `elev`
// radians from level, on a stalk where its outline has one.
function _lbSet(B, at, az, elev, L, shape, lod, rng, shade, stalk) {
  const hx = Math.cos(az), hz = Math.sin(az);
  let T = [hx * Math.cos(elev), Math.sin(elev), hz * Math.cos(elev)];
  const roll = (rng() - 0.5) * 0.5;
  let S = _lbUnit(_lbMix([-hz, 0, hx], _lbCross(T, [-hz, 0, hx]), Math.cos(roll), Math.sin(roll)));
  let A = at;
  const st = (stalk == null ? _stalkAtGround(shape) : stalk) * L;
  if (st > 0.004) {
    A = _lbBlade(B, at, T, S, st, Math.max(0.0014, L * 0.018), 'linear', 1, 0, shade * 0.88);
    // The blade is held flatter than the stalk that carries it.
    const e2 = elev * 0.35;
    T = [hx * Math.cos(e2), Math.sin(e2), hz * Math.cos(e2)];
    S = _lbUnit(_lbCross(_lbCross(T, [-hz, 0, hx]), T));
  }
  const slim = (LEAF_WIDTH_RATIO[shape] || 0.4) < 0.3;
  _lbLeaf(B, A, T, S, L * (0.85 + rng() * 0.3), shape, lod, slim ? 0.55 : 0.3,
          shade * (0.92 + rng() * 0.14));
}

// ── what the flowers need of the stem ───────────────────────────────────────
// `top`: how much of a stem's top, in metres, its flower cluster takes (no
// leaves there). `rays`: the width of a flat cluster's fan of stalks, or 0.
function _leafyBloom(p, H) {
  if (!p || !p.bloom_start) return { top: H * 0.04, rays: 0 };
  // Flowers that hang carry their own stalks (15f-nodding.js, V3.67c): no fan.
  if (p.drawn && p.drawn.hangs) return { top: H * 0.06, rays: 0 };
  if (typeof floretsApply !== 'function' || !floretsApply(p)) return { top: H * 0.1, rays: 0 };
  const arch = FLORET_ARCHITECTURES.indexOf(p.flower_arch) >= 0 ? p.flower_arch : 'cyme';
  const reach = _inflorescence(p, arch, _drawnFlorets(p.florets_per_head), H).reach;
  if (arch === 'head' || arch === 'solitary') return { top: reach * 0.6 + 0.01, rays: 0 };
  if (arch === 'corymb' || arch === 'umbel' || arch === 'cyme') {
    // A cluster read much tighter than its florets would spread (a pussytoes'
    // heads, an onion's globe, V3.67b) has no wider a fan of stalks than read.
    const w = (p.head_width_cm || 0) / 100, fan = w && w < reach * 0.5 ? w : reach;
    return { top: reach * 0.5 + 0.01, rays: fan > 0.03 ? fan : 0 };
  }
  return { top: reach * 1.1 + 0.01, rays: 0 };
}

// A stem's top: its tip noted for the flowers, and under a flat cluster the
// fan of stalks that carries it. `down`, the points the stem was drawn through
// below its tip, nearest first, down to where it stands: the way a flower's
// stalk leaves the stem it is on (V4.41, F363, 15i-backs.js stalkFrom).
function _lbTip(B, tip, bloom, rng, shade, down) {
  if (down) tip.down = down;
  B.tips.push(tip);
  if (!bloom.rays) return;
  const node = [tip[0], tip[1] - bloom.rays * 0.5, tip[2]];
  for (let i = 0; i < 5; i++) {
    const a = i * 1.2566 + rng() * 0.6, r = bloom.rays * 0.36;
    const end = [tip[0] + Math.cos(a) * r, tip[1] - bloom.rays * 0.04, tip[2] + Math.sin(a) * r];
    const T = _lbUnit(_lbAdd(end, node, -1));
    _lbBlade(B, node, T, _lbUnit(_lbCross(T, [0, 1, 0])), _lbLen2(r, bloom.rays * 0.46),
             0.0022, 'linear', 1, 0, shade);
  }
}

// ── the plan: what the budget buys ──────────────────────────────────────────
function _leafyPlan(d, bloom, budget) {
  const H = Math.max(0.03, d.mature_h), R = Math.max(0.03, d.mature_w / 2);
  const L = Math.max(0.004, d.leaf_m), shape = d.leaf_shape;
  const W = _LONG_STALKED[shape] || isCompoundShape(shape) || shape === 'ternate'
    || shape === 'palmately_lobed' ? L * 0.9 : leafWidthFor(shape, L);
  const perNode = d.arrangement === 'opposite' ? 2 : (d.arrangement === 'whorled' ? WHORL : 1);
  const gap = L * (INTERNODE[d.arrangement] || INTERNODE.alternate);
  const P = { H, R, L, W, shape, perNode, form: d.form, stems: Math.max(1, d.stems), budget,
              nodes: 0, basal: 0, groups: 1, lod: 2, branching: d.branching,
              habit: d.habit, forkLeaves: 2, bladeW: d.blade_m || 0, hangs: !!d.hangs };
  // An umbrella's or a fern's fronds (03h-leafyforms.js): the plainer leaves where the budget is low.
  if (d.form === 'umbrella' || d.form === 'fronds') return Object.assign(P, { lod: budget >= 3000 ? 2 : 1 });
  const leafy = d.form === 'stems' || d.form === 'colony';
  if (leafy) {
    // The recorded count where somebody counted; else the spacing estimate.
    P.nodes = d.nodes > 0 ? Math.min(80, d.nodes)
      : Math.max(2, Math.min(40, Math.round((H * 0.9 - Math.min(bloom.top, H * 0.35)) / gap)));
    if (d.basal) P.basal = Math.max(5, Math.min(14, Math.round(Math.PI * L / (W * 0.6))));
  } else if (d.form === 'mat' && (!d.basal || L < 0.026)) {
    // (V3.67b: a carpet of rosettes of leaves under 2.6 cm, the pussytoes',
    // is drawn as shoots too: one rosette at a time the budget covered a
    // third of its ground in specks.)
    // Sprigs a few leaves long, as many as cover the ground.
    P.sprig = Math.min(R * 0.6, Math.max(0.04, L * 3));
    P.nodes = Math.max(2, Math.min(12, Math.round(P.sprig / gap)));
    P.shoots = Math.max(8, Math.min(70, Math.round(1.6 * R * R / (P.sprig * P.sprig * 0.5))));
  } else {
    // Rosettes and tufts: as many as fill the ground the plant covers, each
    // with the leaves that go round it.
    // A crown carries a stalk or two, and no more crowns than the ground holds.
    const rr = d.form === 'tuft' ? L * 0.55 : L * (0.9 + _stalkAtGround(shape));
    const fit = Math.max(1, Math.round(0.75 * (R / rr) * (R / rr)));
    P.groups = d.form === 'mat' ? Math.min(40, fit)
      : Math.max(1, Math.min(7, fit, Math.ceil(P.stems / 2)));
    P.basal = d.form === 'tuft' ? Math.max(8, Math.min(26, Math.round(10 + 40 * rr)))
      : Math.max(5, Math.min(24, Math.round(Math.PI * rr / (W * 0.5))));
    P.rr = rr;
  }
  const stemTris = (leafy ? 12 : 12) + (bloom.rays ? 10 : 0);
  const tips = leafy ? (FORKS[P.branching] || []).length + 1 : 1;
  const cost = () => {
    const leaf = leafyLeafCost(shape, P.lod, L) + (_LONG_STALKED[shape] ? 2 : 0);
    let n = P.stems * (stemTris * (1 + (tips - 1) * 0.6) + (tips - 1) * P.forkLeaves * leaf);
    if (leafy) n += P.stems * P.nodes * perNode * leaf
      + (d.form === 'colony' ? 2 * P.stems : 1) * (P.basal ? 1 : 0) * Math.max(1, d.form === 'colony' ? 1 : P.basal) * leaf;
    else if (P.shoots) n += P.shoots * 2;                 // leaves as cards (_leafyMat)
    else n += (d.form === 'mat' ? 36 : 0) + P.groups * P.basal * leaf;
    return n;
  };
  // Cut to the budget: plainer leaves, then fewer of them, then fewer stems.
  for (let guard = 0; guard < 60 && cost() > budget; guard++) {
    if (P.lod > 0) P.lod--;
    else if (leafy && P.nodes > 4) P.nodes = Math.max(4, Math.floor(P.nodes * 0.85));
    else if (leafy && tips > 1 && P.forkLeaves > 1) P.forkLeaves = 1;
    else if (P.shoots && P.nodes > 3) P.nodes--;
    else if (P.shoots && P.shoots > 10) P.shoots = Math.max(10, Math.floor(P.shoots * 0.85));
    else if (!leafy && !P.shoots && P.basal > 5) P.basal = Math.max(5, Math.floor(P.basal * 0.85));
    else if (!leafy && !P.shoots && P.groups > 3) P.groups = Math.max(3, Math.floor(P.groups * 0.85));
    else if (P.stems > 5) P.stems = Math.max(5, Math.floor(P.stems * 0.85));
    // A leaf of many parts on a plant of many stems: fewer still, before fewer stems.
    else if (leafy && P.nodes > 2) P.nodes--;
    else if (leafy && tips > 1 && P.forkLeaves > 0) P.forkLeaves = 0;
    else if (P.stems > 3) P.stems--;
    else break;
  }
  return P;
}

// ── the forms ───────────────────────────────────────────────────────────────

// Leafy stems, from one crown (`stems`) or spread over the ground (`colony`).
function _leafyStems(B, P, bloom, rng) {
  const { H, R, L } = P, colony = P.form === 'colony';
  // The crown the stems rise from: a few centimetres, wider with more stems.
  const crown = colony ? R * 0.82 : Math.min(R * 0.5, 0.005 + 0.014 * Math.sqrt(P.stems));
  const splay = SPLAY[colony ? 'colony' : P.habit] || SPLAY.erect;
  const rot = rng() * 6.283;
  const rStem = Math.max(0.0008, Math.min(0.0045, H * 0.0022));
  for (let i = 0; i < P.stems; i++) {
    const fr = Math.sqrt((i + 0.5) / P.stems), a = i * 2.39996 + rot;
    const hi = H * (i === 0 ? 1 : 1 - 0.24 * fr * (0.4 + 0.6 * rng()));
    const bx = Math.cos(a) * crown * fr, bz = Math.sin(a) * crown * fr;
    const lean = crown * fr + Math.tan(splay * fr * (0.7 + 0.6 * rng())) * hi;
    const tx = Math.cos(a) * lean, tz = Math.sin(a) * lean;
    const top = hi - (bloom.rays ? bloom.rays * 0.5 : 0);
    const at = (t) => [bx + (tx - bx) * Math.pow(t, 1.5), top * t, bz + (tz - bz) * Math.pow(t, 1.5)];
    const shade = 0.56 + rng() * 0.1;
    _lbTube(B, [at(0), at(0.5), at(1)], rStem, rStem * 0.55, shade);
    _lbTip(B, [tx, hi, tz], bloom, rng, shade, [at(1), at(0.5), at(0)]);
    if (P.basal && colony)
      for (let k = 0; k < 2; k++)
        _lbSet(B, [bx, 0.004, bz], a + 2 + k * 2.6 + rng(), 0.9, L, P.shape, P.lod, rng, 0.52);
    // Leaves from just above the ground to under the flowers; a big leaf
    // from higher, or it lies on the ground (V3.65, an estimate).
    const y0 = Math.max(P.basal ? 0.14 : 0.07, Math.min(0.4, 0.6 * L / hi)) * hi;
    const y1 = Math.max(y0 + 0.01, hi - Math.min(bloom.top, hi * 0.35) - 0.005);
    if (window.noteStemPath) noteStemPath(P, at, top, y0, y1, hi, a);   // 03g-stemleaves.js
    const whorlAt = P.perNode >= WHORL && colony;      // one whorl, at the top
    const nodes = whorlAt ? 1 : P.nodes;
    for (let j = 0; j < nodes; j++) {
      const f = whorlAt ? 1 : (nodes === 1 ? 0.5 : j / (nodes - 1));
      const p0 = at((y0 + (y1 - y0) * f) / top);
      const size = whorlAt ? L
        : L * (P.basal ? 0.8 - 0.3 * f : 0.72 + 0.28 * Math.sin(Math.PI * Math.min(1, 0.15 + f)));
      const az0 = a + (P.perNode > 1 ? j * (Math.PI / P.perNode) : j * 2.39996);
      for (let k = 0; k < P.perNode; k++)
        _lbSet(B, p0, az0 + k * 6.2832 / P.perNode,
               (whorlAt ? 0.15 + rng() * 0.15 : 0.25 + 0.5 * f + (rng() - 0.5) * 0.25)
                 + (L >= TERNATE_TWICE_M && P.shape === 'ternate' ? 0.3 : 0),   // held up, not a skirt
               size, P.shape, P.lod, rng, 0.46 + 0.28 * f, _LONG_STALKED[P.shape] ? STALK_STEM : 0);
    }
    // Side branches, each to a tip of its own.
    (FORKS[P.branching] || []).forEach((f0, n) => {
      const p0 = at(f0), ba = a + n * 2.39996 + rng();
      // A plant branched above opens into a wide top to its outline, which is
      // where its flowers are (V3.67): at 0.12 of its height the top was no
      // wider than the stems and an aster read as a column.
      const out = P.branching === 'branched_above'
        ? Math.max(hi * 0.12, Math.min(hi * BRANCH_OPEN, R * 0.85))
        : hi * 0.22 * (1 - 0.6 * f0);
      const tipY = hi * (f0 + (1 - f0) * (0.72 + 0.2 * rng()));
      const end = [p0[0] + Math.cos(ba) * out, tipY - (bloom.rays ? bloom.rays * 0.5 : 0),
                   p0[2] + Math.sin(ba) * out];
      const mid = [(p0[0] + end[0]) / 2 + Math.cos(ba) * out * 0.2, (p0[1] + end[1]) / 2,
                   (p0[2] + end[2]) / 2 + Math.sin(ba) * out * 0.2];
      _lbTube(B, [p0, mid, end], rStem * 0.5, rStem * 0.3, shade);
      _lbTip(B, [end[0], tipY, end[2]], bloom, rng, shade,
             [end, mid, p0].concat(f0 > 0.5 ? [at(0.5), at(0)] : [at(0)]));
      if (window.noteBranchPath) noteBranchPath(P, p0, end, ba);    // 03g-stemleaves.js
      for (let k = 0; k < P.forkLeaves; k++)
        _lbSet(B, k ? mid : _lbMix(p0, mid, 0.5, 0.5), ba + k * 2.4, 0.55, L * 0.5,
               P.shape, P.lod, rng, 0.8, 0);
    });
  }
  if (P.basal && !colony) _leafyRosette(B, P, [0, 0, 0], P.basal, L * 1.2, crown + 0.005, rng);
}

// The rosettes, tufts, umbrellas and fronds: 03h-leafyforms.js (V3.67b).

// A mat of leafy shoots (V3.65). Until V3.65 a solid mound stood in for the
// leaves no budget could draw one by one, and every mat read as a green plate
// with sprigs round its edge (bog cranberry, bearberry, twinflower, bedstraw,
// brooklime, field chickweed). Now its leaves are cut-out cards of its own
// leafy shoots (03d-woody.js _wdSpray), as a shrub's are, lying nearly flat
// over the ground along trailing runners and heaped a little over the root,
// with the ground showing where a mat is thin. `C` takes the cards.
// What nothing records, and is a stated estimate: how much of its ground a
// mat covers (MAT_COVER, overlaps counted), how far larger than life its
// shoots may be drawn to cover it on the budget (MAT_GAIN_MAX), and how deep
// it lies.
const MAT_COVER = 1.1;
const MAT_GAIN_MAX = 2.5;
// A whorled sprawler (a bedstraw) covers less of its ground, so its trailing
// shoots read one by one, the share of MAT_COVER; and lies deeper, its leafy
// stems up to this share of its height (V3.67c, both estimates).
const MAT_WHORL_COVER = 0.6, MAT_WHORL_DEEP = 0.55;
function _leafyMat(B, P, bloom, rng, C) {
  const { R, L, H } = P, rot = rng() * 6.283, ends = [];
  // A mat of whorled leaves wears its whorls (a bedstraw's, 03h-leafyforms.js, V3.67b).
  const sp = (P.perNode >= 3 && !/needle|awl|scale/.test(P.shape) && window.whorlSpray && whorlSpray(P.shape))
    || _wdSpray(P.shape, P.perNode);                                 // 03d-woody.js
  const whorls = sp !== _wdSpray(P.shape, P.perNode);                  // a bedstraw's
  // As deep as a few leaves are long, and never more than 40% of its height,
  // which is mostly its flower stalks (also an estimate). A whorled sprawler's
  // height is its leafy stems' (V3.67c): MAT_WHORL_DEEP of it, the flowers on
  // short stalks over them.
  const thick = Math.max(0.008, Math.min(H * (whorls ? MAT_WHORL_DEEP : 0.4), L * 3, 0.06));
  const lift = (f) => 0.0015 + thick * Math.max(0, 1 - f * f) * 0.8;   // the outer runners on the ground
  // The runners: thin stems from the root outward, lying on the mat. A whorl
  // card carries its own stem, and bare runners past it read as grass (V3.67c).
  for (let i = 0; i < (whorls ? 0 : P.shoots); i++) {
    const f = Math.sqrt((i + 0.5) / P.shoots), a0 = rot + i * 2.39996;
    const sx = Math.cos(a0) * R * 0.85 * f, sz = Math.sin(a0) * R * 0.85 * f;
    const a = a0 + (rng() - 0.5) * 1.2, len = P.sprig * (0.7 + 0.6 * rng());
    const at = (t) => [sx + Math.cos(a) * len * t, lift(f) + thick * 0.2 * t, sz + Math.sin(a) * len * t];
    const T = _lbUnit(_lbAdd(at(1), at(0), -1));
    _lbBlade(B, at(0), T, _lbUnit(_lbCross(T, [0, 1, 0])), len, 0.0025, 'linear', 1, 0, 0.42);
    ends.push(at(1));
  }
  for (let i = 0; i < P.stems; i++) {
    // A whorled sprawler flowers from inside its leaves, not off its runners' ends.
    const f = Math.sqrt((i + 0.5) / P.stems) * 0.55, a = rot + 1.3 + i * 2.39996;
    const e = whorls ? [Math.cos(a) * R * f, lift(f) * 0.6, Math.sin(a) * R * f]
      : ends[(i * (ends.length % 7 ? 7 : 1)) % ends.length];
    _leafyStalk(B, P, [e[0], e[1], e[2]], (H - e[1]) * (i ? 0.8 + 0.2 * rng() : 1), 0.01, bloom, rng);
  }
  // The leafy shoots: as many as cover the mat, on what the budget leaves.
  const card = sp.w * sp.h * L * L * (sp.leafCover || sp.cover);
  let n = Math.ceil(MAT_COVER * (whorls ? MAT_WHORL_COVER : 1) * Math.PI * R * R / Math.max(1e-6, card));
  const room = Math.max(60, Math.floor((P.budget - B.idx.length / 3) / 2));
  const gain = n > room ? Math.min(MAT_GAIN_MAX, Math.sqrt(n / room)) : 1;
  n = Math.min(room, Math.ceil(n / (gain * gain)));
  const w = sp.w * L * gain, h = sp.h * L * gain;
  for (let i = 0; i < n; i++) {
    const f = Math.sqrt((i + 0.5) / n), a0 = rot + i * 2.39996 + (rng() - 0.5) * 0.3;
    const r = Math.max(0, R - h * 0.6) * f;
    const at = [Math.cos(a0) * r, lift(f) + rng() * thick * 0.3, Math.sin(a0) * r];
    // Outward along a runner, a little up, a little either way.
    const k = 0.85 + 0.3 * rng(), a = a0 + (rng() - 0.5) * 1.6;
    // A whorled sprawler's shoots ascend (V3.67c), their tips under 0.72 of its
    // height, where its flower stalks rise from.
    let up = whorls ? 0.3 + 0.4 * rng() : 0.12 + 0.3 * rng() * (1 - f);
    if (whorls) {
      const room = Math.max(0.02, (0.72 * H - at[1]) / (0.75 * h * k));
      up = Math.min(up, room / Math.sqrt(Math.max(1e-4, 1 - Math.min(0.95, room) ** 2)));
    }
    const T = _lbUnit([Math.cos(a), up, Math.sin(a)]);
    const S = _lbUnit(_lbCross([0, 1, 0], T));
    _wdCard(C, _lbAdd(at, T, -h * 0.25 * k), T, S, w * k, h * k, 0.6 + 0.32 * rng());
  }
  C.cut = sp;
  C.gain = gain;
}

// ── the body ────────────────────────────────────────────────────────────────

// What makes two plants' bodies the same geometry: the species' own numbers
// (not this plant's place, height or width) and how its flowers are carried.
function leafyKeyFor(p) {
  const d = p && p.drawn;
  if (STYLISED || !d || d.body !== 'leafy' || LEAFY_FORMS.indexOf(d.form) < 0) return null;
  const b = _leafyBloom(p, d.mature_h);
  return ['leafy', d.form, d.mature_h, d.mature_w, d.stems, d.leaf_m, d.leaf_shape,
          d.arrangement, d.branching, d.habit, d.nodes || 0, d.basal ? 1 : 0, b.top.toFixed(3),
          b.rays.toFixed(3), d.blade_m || 0, d.hangs ? 1 : 0].join('|');
}

// The body for the plants sharing `key`, in the unit frame every herb is placed
// in (base at 0, height 1, `unitHalfWidth` wide), `v` one of its random builds.
function buildLeafyGeo(p, v) {
  const d = p.drawn, bloom = _leafyBloom(p, d.mature_h);
  const P = _leafyPlan(d, bloom, LEAFY_BUDGET[Math.max(1, Math.min(2, QUALITY))]);
  const rng = mulberry32(hashPid((p.genus || '') + (p.species || '') + d.form) + 131 * v);
  const B = _lbNew(), C = Object.assign(_lbNew(), { uv: [] });
  if (P.form === 'stems' || P.form === 'colony') {
    _leafyStems(B, P, bloom, rng);
    if (window.leafyStemCards) leafyStemCards(C, P, rng);           // V3.66
  }
  else if (window.leafyForm && leafyForm[P.form]) leafyForm[P.form](B, P, bloom, rng);
  else if (P.form === 'tuft') _leafyTufts(B, P, bloom, rng);
  else if (P.form === 'mat' && P.shoots) _leafyMat(B, P, bloom, rng, C);
  else _leafyRosettes(B, P, bloom, rng);
  // Into the unit frame, keeping the proportions it was built at.
  let top = 0, half = 0;
  for (let i = 0; i < B.pos.length; i += 3) {
    top = Math.max(top, B.pos[i + 1]);
    half = Math.max(half, Math.abs(B.pos[i]), Math.abs(B.pos[i + 2]));
  }
  for (const t of B.tips) top = Math.max(top, t[1]);
  for (let i = 0; i < C.pos.length; i += 3) {
    top = Math.max(top, C.pos[i + 1]);
    half = Math.max(half, Math.abs(C.pos[i]), Math.abs(C.pos[i + 2]));
  }
  const s = 1 / Math.max(1e-3, top);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(B.pos.map(x => x * s), 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(B.col, 3));
  if (B.uvs && B.uvs.length) {
    // 9 across: not a leaf (a stem, an underlay), and drawn as before.
    const uv = new Float32Array(B.pos.length / 3 * 2).fill(9);
    for (let i = 0; i < B.uvs.length; i += 3) {
      uv[B.uvs[i] * 2] = B.uvs[i + 1]; uv[B.uvs[i] * 2 + 1] = B.uvs[i + 2];
    }
    g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  }
  g.setIndex(B.idx);
  g.computeVertexNormals();
  // The frame is as wide as the plant is recorded to spread, whatever the body
  // fills of it, so a plant is placed at one scale up and across: three erect
  // stems are not pulled out to the ground they were spaced for.
  g.userData.unitHalfWidth = Math.max(1e-3, d.mature_w / 2 / Math.max(1e-3, d.mature_h));
  g.userData.bodyHalfWidth = half * s;
  // Where the flowers go: the stem tips, tallest first (15b-anchors.js).
  g.userData.tips = B.tips.map(t => ({ x: t[0] * s, y: t[1] * s, z: t[2] * s,
                                      down: t.down && t.down.map((q) => [q[0] * s, q[1] * s, q[2] * s]) }))
    .sort((a, b) => b.y - a.y);
  g.userData.leafy = { triangles: (B.idx.length + C.idx.length) / 3, plan: P,
                       cards: C.idx.length / 6, gain: C.gain || 1 };
  // A mat's leafy shoots: one more mesh in the same frame, cut to its leaves.
  if (C.idx.length) {
    const cg = new THREE.BufferGeometry();
    cg.setAttribute('position', new THREE.Float32BufferAttribute(C.pos.map(x => x * s), 3));
    cg.setAttribute('color', new THREE.Float32BufferAttribute(C.col, 3));
    cg.setAttribute('uv', new THREE.Float32BufferAttribute(C.uv, 2));
    cg.setIndex(C.idx);
    cg.computeVertexNormals();
    g.userData.cards = cg;
    g.userData.cut = C.cut;
  }
  return g;
}

// The instanced mesh of a mat's leafy shoots for `total` plants of `arch`, or
// null (04-quality.js buildHerbLayer places it as it places the body).
function leafyCardsMesh(arch, total, surf) {
  const cg = arch.userData && arch.userData.cards;
  if (!cg) return null;
  const cut = arch.userData.cut;
  const mesh = instancedMesh(cg, total, surfaceMaterial(MAT_PRESETS.herbLeaf, surf, true, cut));
  mesh.customDepthMaterial = cut.depth;
  mesh.userData.part = 'mat_cards';
  return mesh;
}

window.leafyKeyFor = leafyKeyFor;
window.leafyCardsMesh = leafyCardsMesh;
window.buildLeafyGeo = buildLeafyGeo;

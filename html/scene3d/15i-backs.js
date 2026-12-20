// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// Design principle P5 (perception is constructed, not received) and P13 — see
// docs/DESIGN_PHILOSOPHY.md
//
// ── A flower has a back (V4.41, F363) ───────────────────────────────────────
//
// Step 4 of the road to 9.8 (docs/plans/V4.35-the-road-to-9.8-for-flowers.md):
// from below and from the side, which is where a bee and a walker see most
// flowers, a flower was the underside of its petals on a wire. Photographed
// before this chunk (docs/plans/V4.41-a-flower-has-a-back.md): a
// blanketflower from below was a flat orange disc with its stem running into
// the middle of its face, and its centre, a dome open underneath, showed as a
// red ring; four of a sneezeweed's five heads to a cluster hung in the air
// beside the stem; a prairie coneflower was a daisy, its column a dome.
//
// So, under every head and solitary flower 15-florets.js draws, in the
// flower's own frame (1.0 across, its face up +Y, its petals' bases at the
// origin), and so at its place, size and tilt:
//
//   * a composite's INVOLUCRE: the cup of overlapping bracts the head sits
//     in, two rows of them, deeper under a head with no rays (a thistle is
//     mostly its cup);
//   * a CALYX under a solitary flower whose petals have green sepals behind
//     them (CALYX_GENERA), a sepal between each two petals;
//   * a NECK under all of them, the stalk thickening into the flower.
//
// And the join: a flower stands on its neck's foot (backDepth), on the stem
// tip it was put on. A flower that is not on a stem's tip is given a stalk:
// the rest of a spray from the stem below the tip, where the stem was drawn
// (stalkFrom: the body notes the points, 03c-leafy.js; for an archetype's
// body, which notes none, the line from the tip to its crown); a flower with
// no body under it from the ground, a scape; one on a shrub's twig from the
// twig. A disc whose shape is its name is drawn in that shape (DISC_PROFILE,
// discProfileGeometry).
//
// What nothing records, and is a stated estimate here, the same for every
// species (P9): the cup's depth and rim, how many bracts, a sepal's length and
// spread, the neck, how steeply a stalk rises and how thick it is. Which
// genera have a calyx, which head is no composite's and which disc is not a
// dome are botanical description keyed by genus, as the bodies are; F364
// records them as characters if the owner says the catalogue may (V4.35's
// question `draw`). No control (the owner, V4.16).

// Genera whose showy parts are petals with green sepals behind them. Where the
// showy parts ARE the sepals or tepals (Anemone, Pulsatilla, Clematis,
// Aquilegia, the lilies, Iris, a lady's-slipper, a pond lily) or bracts (a
// bunchberry), a calyx would be invented: they get the neck alone, as does a
// genus not named here, because unknown is not a calyx.
const CALYX_GENERA = new Set(['dryas', 'rubus', 'potentilla', 'fragaria', 'viola',
                              'lysimachia', 'campanula', 'rosa', 'geum', 'linum']);
// A head that is no composite's: a bergamot's is a whorl of two-lipped flowers
// over leafy bracts, which are not a cup (F364's `bracts`).
const NOT_A_COMPOSITE = new Set(['monarda']);
// A disc whose shape is its name: the column of a prairie coneflower, the cone
// of a purple coneflower, the ball of a sneezeweed. Every other disc is the
// dome 15g-petals.js draws. Only genera the catalogue has: a black-eyed
// Susan's cone waits for a Rudbeckia (tests/test_flower_backs.py).
const DISC_PROFILE = { ratibida: 'column', echinacea: 'cone', helenium: 'globe' };
// Where each disc meets the rays, as a radius in the flower's frame.
const DISC_FOOT = { dome: 0.2, cone: 0.15, column: 0.095, globe: 0.17 };

// The sizes, in the flower's frame (1.0 across; a petal is 0.5 long).
const BACK = {
  cup: 0.12,        // an involucre's depth under a rayed head, at most
  bare: 0.42,       // under a head with no rays
  rim: 0.02,        // how far the cup's rim stands past the disc's foot
  waist: 0.05,      // the cup's foot, where the neck begins
  neck: 0.08,       // the neck under a cup
  foot: 0.026,      // the neck's foot: about the stem it stands on
  bracts: [0, 9, 13],    // bracts in each of the cup's two rows, by tier
  sepal: 0.3,       // a sepal's length
  spread: 0.38,     // how far a sepal is held below the petals, radians
  receptacle: 0.05, // the cup a calyx sits on
  calyxNeck: 0.08,
  plainNeck: 0.08,
};
// A spray's head is held on a stalk that rises at least this steeply (rise
// over run, tan 40°) from the stem below its tip; a stalk is this share of
// its flower's width thick, within [STALK_R[1], STALK_R[2]] metres.
const STALK_RISE = 0.84;
const STALK_R = [0.024, 0.0006, 0.0035];
// Triangles the scene's flowers' backs may spend above the plain cup, at
// Balanced and at Lifelike: given out as the petals' are, the kinds with
// fewest flowers first (15g-petals.js petalTiers), from a budget of their own
// so the petals' tiers are what they were.
const BACK_BUDGET = [0, 40000, 110000];

// ── which back, which disc ──────────────────────────────────────────────────

// What is under flower `p` drawn as `arch`: 'involucre', 'calyx' or 'neck';
// '' for a cluster's florets, which are not drawn here (F389).
function flowerBack(p, arch) {
  const genus = String((p && p.genus) || '').toLowerCase();
  if (arch === 'head') return NOT_A_COMPOSITE.has(genus) ? 'neck' : 'involucre';
  if (arch === 'solitary') return CALYX_GENERA.has(genus) ? 'calyx' : 'neck';
  return '';
}

function discProfile(p, arch) {
  if (arch !== 'head') return 'dome';
  return DISC_PROFILE[String((p && p.genus) || '').toLowerCase()] || 'dome';
}

function _cupRim(profile) { return (DISC_FOOT[profile] || DISC_FOOT.dome) + BACK.rim; }
function _cupDepth(petals, profile) {
  return petals > 0 ? Math.min(BACK.cup, _cupRim(profile) * 0.8) : BACK.bare;
}

// From the petals' bases down to the neck's foot, in the flower's frame: how
// far up its own axis a flower stands from where it is attached.
function backDepth(kind, petals, profile) {
  if (kind === 'involucre') return _cupDepth(petals, profile) + BACK.neck;
  if (kind === 'calyx') return BACK.receptacle + BACK.calyxNeck;
  return kind === 'neck' ? BACK.plainNeck : 0;
}

// ── the shapes, as plain arrays (the test builds them under Node) ───────────

function _ring(S, r, y, seg, v) {
  const at = S.pos.length / 3;
  for (let i = 0; i < seg; i++) {
    const a = (i / seg) * Math.PI * 2;
    S.pos.push(Math.cos(a) * r, y, Math.sin(a) * r);
    S.col.push(v, v, v);
  }
  return at;
}
function _band(S, a, b, seg) {
  for (let i = 0; i < seg; i++) {
    const j = (i + 1) % seg;
    S.idx.push(a + i, a + j, b + i, a + j, b + j, b + i);
  }
}
// Rings [radius, height, shade] from the top down, joined into one surface.
function _lathe(S, rings, seg) {
  let prev = -1;
  for (const [r, y, v] of rings) {
    const cur = _ring(S, r, y, seg, v);
    if (prev >= 0) _band(S, prev, cur, seg);
    prev = cur;
  }
}

// The involucre's cup at `t`, 1 at its rim and 0 at its waist.
function _cupR(petals, profile, t) {
  const rim = _cupRim(profile), bulge = petals > 0 ? 0 : 0.25;
  return BACK.waist + (rim - BACK.waist) * Math.pow(t, 0.7) * (1 + bulge * Math.sin(Math.PI * t));
}
function _cupY(petals, profile, t) { return -0.004 - _cupDepth(petals, profile) * (1 - t); }

// A bract or a sepal: a pointed blade along `at(u)` (u from 0, its base, to 1,
// its tip), `half(u)` wide each side across `side`, its midrib standing
// `keel` out along `out` where it has three vertices across.
function _blade(S, segs, across, at, half, side, out, keel, shade) {
  const base = S.pos.length / 3;
  for (let s = 0; s <= segs; s++) {
    const u = s / segs, p = at(u), w = half(u);
    const cols = across === 3 ? [-1, 0, 1] : [-1, 1];
    for (const c of cols) {
      const k = c === 0 ? keel * (1 - u) : 0;
      S.pos.push(p[0] + side[0] * w * c + out[0] * k, p[1] + out[1] * k,
                 p[2] + side[2] * w * c + out[2] * k);
      const v = shade(u);
      S.col.push(v, v, v);
    }
  }
  const n = across;
  for (let s = 0; s < segs; s++) {
    for (let c = 0; c < n - 1; c++) {
      const a = base + s * n + c, b = a + 1, d = a + n, e = d + 1;
      S.idx.push(a, d, b, b, d, e);
    }
  }
}

// The back of one kind of flower, in its frame: {pos, col, idx}, `col` three
// components to a vertex, read by applyLeafLight as shade (01c-leaves.js).
function backShape(kind, petals, profile, tier) {
  const S = { pos: [], col: [], idx: [] };
  const t = Math.max(0, Math.min(2, tier | 0));
  const seg = [5, 8, 12][t];
  if (kind === 'involucre') {
    const D = _cupDepth(petals, profile), bands = [1, 2, 4][t];
    const rings = [];
    for (let k = 0; k <= bands; k++) {
      const u = 1 - k / bands;
      rings.push([_cupR(petals, profile, u), _cupY(petals, profile, u), 0.5 + 0.32 * u]);
    }
    if (t) rings.push([BACK.waist * 0.55 + BACK.foot * 0.45, -D - BACK.neck * 0.45, 0.6]);
    rings.push([BACK.foot, -D - BACK.neck, 0.7]);
    _lathe(S, rings, seg);
    const nb = BACK.bracts[t];
    // Two rows, the outer shorter and between the inner, overlapping as
    // shingles do; each blade stands a little off the cup, its tip free.
    for (const row of nb ? [0, 1] : []) {
      const t0 = row ? 0.16 : 0, t1 = row ? 1.03 : 0.74;
      const wide = (2 * Math.PI * _cupR(petals, profile, 0.6) / nb) * (row ? 0.66 : 0.6);
      for (let i = 0; i < nb; i++) {
        const a = ((i + (row ? 0.5 : 0)) / nb) * Math.PI * 2, ca = Math.cos(a), sa = Math.sin(a);
        const at = (u) => {
          const tt = t0 + (t1 - t0) * u, tc = Math.min(1, tt);
          const r = _cupR(petals, profile, tc) + 0.004 + (row ? 0 : 0.004) + (row ? 0.032 : 0.018) * u * u;
          const y = _cupY(petals, profile, tc) + Math.max(0, tt - 1) * D;
          return [ca * r, y, sa * r];
        };
        _blade(S, t >= 2 ? 3 : 2, t >= 2 ? 3 : 2, at,
               (u) => (u >= 1 ? 0.0 : wide * Math.pow(Math.sin(Math.PI * (0.15 + 0.85 * u)), 0.7)),
               [-sa, 0, ca], [ca, 0, sa], 0.004,
               (u) => (0.62 + 0.33 * u) * (row ? 1 : 0.92));
      }
    }
  } else if (kind === 'calyx') {
    _lathe(S, [[0.066, -0.004, 0.62], [0.045, -BACK.receptacle, 0.55],
               [BACK.foot, -BACK.receptacle - BACK.calyxNeck, 0.68]], seg);
    const n = Math.max(4, Math.min(10, petals || 5));
    const wide = Math.min(0.085, (2 * Math.PI * 0.14 / n) * 0.42), L = BACK.sepal;
    const cs = Math.cos(BACK.spread), sn = Math.sin(BACK.spread);
    for (let i = 0; i < n; i++) {
      // Between two petals: a petal points along i/n of the turn.
      const a = ((i + 0.5) / n) * Math.PI * 2, ca = Math.cos(a), sa = Math.sin(a);
      const at = (u) => {
        const r = 0.045 + L * u * cs, y = -0.012 - L * u * sn + 0.05 * L * u * u;
        return [ca * r, y, sa * r];
      };
      _blade(S, [1, 2, 3][t], t >= 2 ? 3 : 2, at,
             (u) => wide * Math.pow(Math.sin(Math.PI * (0.2 + 0.74 * u)), 0.8) * (u >= 1 ? 0.25 : 1),
             [-sa, 0, ca], [0, -1, 0], 0.006, (u) => 0.66 + 0.26 * u);
    }
  } else if (kind === 'neck') {
    const rings = [[0.05, 0, 0.66]];
    if (t) rings.push([0.036, -0.03, 0.6]);
    rings.push([BACK.foot, -BACK.plainNeck, 0.68]);
    _lathe(S, rings, seg);
  }
  return S;
}

// A disc in profile, in the frame 15g-petals.js's dome is in: RGBA, four
// components, so the leaf light leaves it alone as pigment. Its florets stand
// proud in spirals, the ring where they are opening brighter, the closed top a
// shade paler. No dearer at a tier than the petals' budget counts a centre
// (15g-petals.js PETAL_COST, over the old dome), so that budget stays true.
function discProfileShape(profile, tier) {
  const t = Math.max(0, Math.min(2, tier == null ? 1 : tier | 0));
  const seg = [8, 10, 16][t], rings = [4, 5, 8][t];
  // [radius, height] at s, 0 at the disc's foot and 1 at its top.
  const shape = {
    column: (s) => [0.09 * (s < 0.86 ? 1 : Math.sqrt(Math.max(0, 1 - Math.pow((s - 0.86) / 0.14, 2)))),
                    -0.01 + 0.5 * s],
    cone: (s) => [0.15 * Math.pow(Math.max(0, 1 - Math.pow(s, 1.7)), 0.9), -0.01 + 0.24 * s],
    globe: (s) => {
      const th = Math.PI * 0.82 * (1 - s);
      return [0.17 * Math.sin(th), 0.11 + 0.17 * Math.cos(th)];
    },
  }[profile];
  const pos = [], col = [], idx = [];
  if (!shape) return { pos, col, idx };
  let k = 7121 + seg;
  const rnd = () => ((k = (k * 1664525 + 1013904223) >>> 0) / 4294967296);
  // The open florets' ring a third of the way up a column or a cone (they
  // open from the foot), round the middle of a ball.
  const open = profile === 'globe' ? 0.5 : 0.34;
  for (let j = 0; j < rings; j++) {
    // A column's rings close up toward its rounded top.
    const s = profile === 'column' ? Math.sin((j / rings) * Math.PI / 2) : j / rings;
    const [r, y] = shape(s);
    for (let i = 0; i < seg; i++) {
      const a = (i / seg) * Math.PI * 2 + j * 0.4;
      const bump = 1 + (t >= 2 ? 0.07 : 0.04) * (((i + j) & 1) ? 1 : -0.4);
      pos.push(Math.cos(a) * r * bump, y, Math.sin(a) * r * bump);
      const ring = Math.exp(-Math.pow((s - open) / 0.16, 2));
      const v = (0.72 + 0.34 * ring + 0.14 * s) * (0.88 + 0.24 * rnd()) * (((i + j) & 1) ? 1.06 : 0.92);
      col.push(v, v, v * (0.92 + 0.08 * s), 1);
    }
  }
  const [, top] = shape(1);
  pos.push(0, top, 0); col.push(0.95, 0.95, 0.92, 1);
  for (let j = 0; j < rings - 1; j++) {
    for (let i = 0; i < seg; i++) {
      const a = j * seg + i, b = j * seg + (i + 1) % seg;
      idx.push(a, a + seg, b, b, a + seg, b + seg);
    }
  }
  const apex = rings * seg, last = (rings - 1) * seg;
  for (let i = 0; i < seg; i++) idx.push(last + i, apex, last + (i + 1) % seg);
  return { pos, col, idx };
}

// ── what the backs cost, and which detail each kind gets ────────────────────

const _BACK_TRIS = new Map();
function backTriangles(kind, petals, profile, tier) {
  const key = kind + '|' + petals + '|' + profile + '|' + tier;
  let n = _BACK_TRIS.get(key);
  if (n == null) { n = backShape(kind, petals, profile, tier).idx.length / 3; _BACK_TRIS.set(key, n); }
  return n;
}

// `buckets`: [{count, kind, petals, profile}] (flowers of one kind); their
// tiers in order, the kinds with fewest flowers first, within `budget`
// triangles above the plain back. Pure: the test runs it under Node.
function backTiers(buckets, budget) {
  const extra = (b, tier) => b.count * Math.max(0, backTriangles(b.kind, b.petals, b.profile, tier)
                                                 - backTriangles(b.kind, b.petals, b.profile, 0));
  const order = buckets.map((b, i) => i).sort((x, y) => extra(buckets[x], 2) - extra(buckets[y], 2));
  const tiers = buckets.map(() => 0);
  let left = budget;
  for (const i of order) {
    if (!buckets[i].kind || !buckets[i].count) continue;
    const fine = extra(buckets[i], 2), mid = extra(buckets[i], 1);
    if (fine <= left) { tiers[i] = 2; left -= fine; }
    else if (mid <= left) { tiers[i] = 1; left -= mid; }
  }
  return tiers;
}

// ── the join ────────────────────────────────────────────────────────────────

// Where a stalk leaves the stem for a head of a spray: on the stem below its
// tip `T`, walking down the points the stem was drawn through (`down`,
// nearest first, the anchor's: 15b-anchors.js; straight down where the body
// did not say), to the first place from which the stalk rises to the head's
// foot `F` at least STALK_RISE, at least half a head below the tip, and never
// below `floorY`. Points are {x, y, z}. Pure: the test runs it under Node.
function stalkFrom(T, down, F, size, floorY) {
  const top = Math.min(F.y, T.y) - size * 0.5;
  const path = [T].concat(down && down.length ? down : [{ x: T.x, y: floorY, z: T.z }]);
  const rises = (B) => B.y <= top
    && F.y - B.y >= STALK_RISE * Math.hypot(F.x - B.x, F.z - B.z);
  const along = (A, C, t) => ({ x: A.x + (C.x - A.x) * t, y: A.y + (C.y - A.y) * t,
                                z: A.z + (C.z - A.z) * t });
  for (let k = 0; k + 1 < path.length; k++) {
    const A = path[k], C = path[k + 1];
    // Where this stretch of the stem meets the floor, if it does.
    const end = C.y < floorY && A.y > C.y ? Math.max(0, (A.y - floorY) / (A.y - C.y)) : 1;
    const STEPS = 12;
    for (let i = 1; i <= STEPS; i++) {
      const t = end * i / STEPS;
      if (!rises(along(A, C, t))) continue;
      // The first place along it, to a fraction of a step.
      let lo = end * (i - 1) / STEPS, hi = t;
      for (let n = 0; n < 12; n++) {
        const mid = (lo + hi) / 2;
        if (rises(along(A, C, mid))) hi = mid; else lo = mid;
      }
      return along(A, C, hi);
    }
    if (end < 1) return along(A, C, end);
  }
  return path[path.length - 1];
}

// A flower's axis: the way its face looks, from the tilt and spin it is drawn
// with (15-florets.js, Euler YXZ).
function flowerAxis(tilt, spin) {
  const st = Math.sin(tilt);
  return [st * Math.sin(spin), Math.cos(tilt), st * Math.cos(spin)];
}

function stalkRadius(size) {
  return Math.max(STALK_R[1], Math.min(STALK_R[2], size * STALK_R[0]));
}

// ── into the scene ──────────────────────────────────────────────────────────

const _BACK_GEO = new Map();
function backGeometry(kind, petals, profile, tier) {
  const key = kind + '|' + petals + '|' + profile + '|' + tier;
  let g = _BACK_GEO.get(key);
  if (!g) {
    const S = backShape(kind, petals, profile, tier);
    g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(S.pos, 3));
    g.setAttribute('color', new THREE.Float32BufferAttribute(S.col, 3));
    g.setIndex(S.idx);
    g.computeVertexNormals();
    _BACK_GEO.set(key, g);
  }
  return g;
}

const _PROFILE_GEO = new Map();
function discProfileGeometry(profile, tier) {
  const key = profile + '|' + (tier == null ? 1 : tier);
  let g = _PROFILE_GEO.get(key);
  if (!g) {
    const S = discProfileShape(profile, tier);
    g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(S.pos, 3));
    g.setAttribute('color', new THREE.Float32BufferAttribute(S.col, 4));
    g.setIndex(S.idx);
    g.computeVertexNormals();
    _PROFILE_GEO.set(key, g);
  }
  return g;
}

// A unit stalk: up +Y from 0 to 1, radius 1 at its foot and 0.85 at its top,
// five-sided and open (its ends are inside a stem and a neck).
let _STALK_GEO = null;
function _stalkGeometry() {
  if (_STALK_GEO) return _STALK_GEO;
  const S = { pos: [], col: [], idx: [] };
  _lathe(S, [[0.85, 1, 0.66], [1, 0, 0.58]], 5);
  _STALK_GEO = new THREE.BufferGeometry();
  _STALK_GEO.setAttribute('position', new THREE.Float32BufferAttribute(S.pos, 3));
  _STALK_GEO.setAttribute('color', new THREE.Float32BufferAttribute(S.col, 3));
  _STALK_GEO.setIndex(S.idx);
  _STALK_GEO.computeVertexNormals();
  return _STALK_GEO;
}

// The green of a flower's back and stalks is the plant's own (bodyColor, the
// instance colour), lit as a leaf is: the light through it from behind, the
// vertex shade as shade (01c-leaves.js).
let _BACK_MAT = null;
function backMaterial() {
  if (_BACK_MAT) return _BACK_MAT;
  _BACK_MAT = new THREE.MeshStandardMaterial({ roughness: 0.78, metalness: 0,
                                               side: THREE.DoubleSide, vertexColors: true });
  _BACK_MAT.onBeforeCompile = (shader) => {
    if (typeof applyLeafLight === 'function') applyLeafLight(shader, LEAF_TRANSLUCENCY.herbLeaf);
  };
  _BACK_MAT.customProgramCacheKey = () => 'flowerback';
  return _BACK_MAT;
}

// The backs of one kind of flower, at the flowers' own transforms
// ([x, y, z, tilt, spin, scale] six to a flower, 15-florets.js).
function addFlowerBacks(geo, xf, col, names, ids) {
  const count = xf.length / 6;
  if (!count) return null;
  const mesh = instancedMesh(geo, count, backMaterial(), false);
  const q = new THREE.Quaternion(), e = new THREE.Euler();
  const v = new THREE.Vector3(), s = new THREE.Vector3(), m = new THREE.Matrix4();
  const c = new THREE.Color();
  for (let i = 0; i < count; i++) {
    const o = i * 6, sc = xf[o + 5];
    e.set(xf[o + 3], xf[o + 4], 0, 'YXZ');
    q.setFromEuler(e);
    m.compose(v.set(xf[o], xf[o + 1], xf[o + 2]), q, s.set(sc, sc, sc));
    mesh.setMatrixAt(i, m);
    mesh.setColorAt(i, c.setRGB(col[i * 3], col[i * 3 + 1], col[i * 3 + 2]));
  }
  mesh.instanceMatrix.needsUpdate = true;
  if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  mesh.userData.pick = names;
  mesh.userData.pickId = ids;
  mesh.userData.part = 'flower_back';
  plantsGroup.add(mesh);
  return mesh;
}

// The stalks: [ax, ay, az, bx, by, bz, r] seven to a stalk, foot to top.
function addFlowerStalks(st, col, names, ids) {
  const count = st.length / 7;
  if (!count) return null;
  const mesh = instancedMesh(_stalkGeometry(), count, backMaterial(), false);
  const up = new THREE.Vector3(0, 1, 0), d = new THREE.Vector3();
  const q = new THREE.Quaternion(), v = new THREE.Vector3(), s = new THREE.Vector3();
  const m = new THREE.Matrix4(), c = new THREE.Color();
  for (let i = 0; i < count; i++) {
    const o = i * 7;
    d.set(st[o + 3] - st[o], st[o + 4] - st[o + 1], st[o + 5] - st[o + 2]);
    const len = d.length() || 1e-4;
    q.setFromUnitVectors(up, d.multiplyScalar(1 / len));
    m.compose(v.set(st[o], st[o + 1], st[o + 2]), q, s.set(st[o + 6], len, st[o + 6]));
    mesh.setMatrixAt(i, m);
    mesh.setColorAt(i, c.setRGB(col[i * 3], col[i * 3 + 1], col[i * 3 + 2]));
  }
  mesh.instanceMatrix.needsUpdate = true;
  if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  mesh.userData.pick = names;
  mesh.userData.pickId = ids;
  mesh.userData.part = 'flower_stalk';
  plantsGroup.add(mesh);
  return mesh;
}

if (typeof window !== 'undefined') {
  window.flowerBack = flowerBack;
  window.discProfile = discProfile;
  window.backDepth = backDepth;
  window.backTiers = backTiers;
  window.stalkFrom = stalkFrom;
}
if (typeof module !== 'undefined') {
  module.exports = { flowerBack, discProfile, backDepth, backShape, discProfileShape,
                     backTiers, backTriangles, stalkFrom, flowerAxis, stalkRadius,
                     BACK, BACK_BUDGET, CALYX_GENERA, NOT_A_COMPOSITE, DISC_PROFILE,
                     DISC_FOOT, STALK_RISE };
}

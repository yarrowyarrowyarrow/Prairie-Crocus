// html/scene3d/02p-tufts.js — grass that stands up out of its ground (V5.12, F431).
//
// Part of the Prairie Crocus 3D viewer: a classic script sharing the global
// scope with its siblings (see any chunk's header). No ES import or export.
//
// A lawn is a square of grass photographed from above and that is enough, for it
// is mown. Native lawn and wild ground are not: from across a yard what says so is
// that they stand, and that their edge is blades and not a line. So over the
// photographed ground stand bunches of the same grass, cut-out pictures as a hedge's
// shoots are (`sprigs`, 02i-uprights.js): two crossed to a bunch, thickest along the
// edge, and none where something else lies over the ground or stands on it.
//
//   buildTufts(group, sc)   every bunch of one grass in one mesh
//
// How tall they stand is a stated estimate (P9): a hand for a native lawn, that is
// cut once a year or never; a knee for ground left wild. No kind of grass is named
// by it, and nothing counts them. Stylised has none.

// `tall`: the least and most a bunch stands; `per` to a square metre; `rim` between
// one and the next along the edge; `light` what a card that faces the sky by no part of it
// lacks beside the ground it stands on; `most` in a yard, or a big meadow would be all
// that is drawn: past that they stand farther apart.
const TUFTS = {
  young_meadow: { of: 'tuft_bunch', tall: [0.07, 0.17], wide: 1.45, per: 40, rim: 0.09, light: [1.0, 1.13, 0.97] },
  meadow: { of: 'tuft_prairie', tall: [0.16, 0.46], wide: 1.3, per: 24, rim: 0.15, light: [0.76, 0.93, 0.68] },
  most: [0, 3200, 6400],
};
// The ground's own two: asleep from the frost until it greens up (_siteAsleep, 02c-site.js).
const tuftsOf = (kind, month) => TUFTS[kind] && TUFTS[kind].of + (seasonSnow(month) || /dormant|waking/.test(seasonGround(month)) ? '_asleep' : '');

function _tuftArea(ring) { let a = 0; for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) a += (ring[j][0] + ring[i][0]) * (ring[i][1] - ring[j][1]) / 2; return Math.abs(a); }

// Where nothing of `s` is seen, for something else lies or stands there: (x, y) -> whether.
function _tuftTaken(sc, s) {
  const rank = (k) => (SURFACE_LOOK[k] || SURFACE_LOOK.custom).rank, mine = rank(s.kind), boxed = (ring, reach) => { const xs = ring.map((p) => p[0]), ys = ring.map((p) => p[1]); return [Math.min(...xs) - reach, Math.min(...ys) - reach, Math.max(...xs) + reach, Math.max(...ys) + reach]; };
  const rings = [...(sc.surfaces || []).filter((o) => o !== s && rank(o.kind) >= mine && o.ring && o.ring.length > 2).map((o) => o.ring), ...(sc.buildings || []).filter((b) => b.kind !== 'canopy' && b.ring && b.ring.length > 2).map((b) => b.ring)].map((r) => [r, boxed(r, 0)]);
  const lines = (sc.lines || []).filter((l) => (l.points || []).length > 1).map((l) => [l.points, (l.kind === 'strip' ? l.width_m || 1.2 : l.width_m || 0.12) / 2 + 0.05]).map(([p, w]) => [p, w, boxed(p, w)]);
  const things = (sc.structures || []).map((o) => [o.x, o.y, Math.max(o.size_m || 0.3, o.width_m || 0) * 0.55 + 0.04]);
  return (x, y) => {
    for (const [r, b] of rings) if (x > b[0] && y > b[1] && x < b[2] && y < b[3] && _inRing(x, y, r)) return true;
    for (const [a, b, r] of things) if (Math.hypot(x - a, y - b) < r) return true;
    for (const [p, w, b] of lines) if (x > b[0] && y > b[1] && x < b[2] && y < b[3]) for (let i = 0; i + 1 < p.length; i++) {
      const dx = p[i + 1][0] - p[i][0], dy = p[i + 1][1] - p[i][1], t = Math.max(0, Math.min(1, ((x - p[i][0]) * dx + (y - p[i][1]) * dy) / (dx * dx + dy * dy || 1)));
      if (Math.hypot(x - p[i][0] - dx * t, y - p[i][1] - dy * t) < w) return true;
    }
    return false;
  };
}

// Every bunch of `s`: [x, y, how tall, which way its first picture faces, which of the four].
function tuftsIn(sc, s, share) {
  const row = TUFTS[s.kind], ring = s.ring, area = _tuftArea(ring), taken = _tuftTaken(sc, s), rng = mulberry32((Math.round(ring[0][0] * 100) * 7919) ^ Math.round(ring[0][1] * 100) ^ 0x5a17), out = [];
  const xs = ring.map((p) => p[0]), ys = ring.map((p) => p[1]), x0 = Math.min(...xs), y0 = Math.min(...ys), w = Math.max(...xs) - x0, h = Math.max(...ys) - y0, many = Math.round(area * row.per * share);
  const put = (x, y, big) => { if (!taken(x, y)) out.push([x, y, (row.tall[0] + (row.tall[1] - row.tall[0]) * Math.pow(rng(), 1.3)) * big, rng() * Math.PI, Math.floor(rng() * 4)]); };
  // Even enough that no bare patch is left, and not a grid: each in a cell of its own.
  const cell = Math.sqrt(1 / (row.per * share)), nx = Math.ceil(w / cell), ny = Math.ceil(h / cell);
  if (many > 0) for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const x = x0 + (i + rng()) * cell, y = y0 + (j + rng()) * cell; if (_inRing(x, y, ring)) put(x, y, 1); }
  // Along its edge, closer and lower, some of them past it: where what was sown ends nothing ends in a line.
  const step = row.rim / Math.max(0.25, share);
  for (let i = 0; i < ring.length; i++) {
    const [ax, ay] = ring[i], [bx, by] = ring[(i + 1) % ring.length], l = Math.hypot(bx - ax, by - ay) || 1e-6;
    for (let t = step * rng(); t < l; t += step * (0.5 + rng())) { const off = (rng() - 0.5) * 0.3; put(ax + (bx - ax) * t / l - (by - ay) / l * off, ay + (by - ay) * t / l + (bx - ax) / l * off, 0.55 + 0.35 * rng()); }
  }
  return out;
}

// Their cards: two to a bunch, crossed, each `wide` times as wide as it is tall.
function tuftCards(tufts, size, wide, terrain) {
  const n = tufts.length * 2, pos = new Float32Array(n * 12), nor = new Float32Array(n * 12), tan = new Float32Array(n * 12), face = new Float32Array(n * 16), ix = new Uint32Array(n * 6), c = size / 2; let k = 0;
  for (const [x, y, tall, az, cell] of tufts) for (const turn of [0, 1.35 + (cell % 2) * 0.4]) {
    const a = az + turn, tx = Math.cos(a), tz = Math.sin(a), g = groundHeightAt(x, y, terrain) - tall * 0.03, its = turn ? (cell + 1) % 4 : cell;
    for (const [p, q] of [[-0.5, 0], [0.5, 0], [0.5, 1], [-0.5, 1]]) {
      const v = k * 4 + (p > 0 ? 1 : 0) + (q ? (p > 0 ? 1 : 3) : 0);
      pos.set([x + tx * p * tall * wide, g + q * tall, -y + tz * p * tall * wide], v * 3); nor.set([-tz, 0.05, tx], v * 3); tan.set([tx, 0, tz], v * 3);
      face.set([(its % 2 + 0.5 + p * 0.98) * c, ((its >> 1) + 0.005 + q * 0.985) * c, q * tall + 0.1, 1.65], v * 4);
    }
    ix.set([k * 4, k * 4 + 1, k * 4 + 2, k * 4, k * 4 + 2, k * 4 + 3], k * 6); k++;
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); geo.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(n * 8), 2));
  geo.setAttribute('aFace', new THREE.BufferAttribute(face, 4)); geo.setAttribute('aTan', new THREE.BufferAttribute(tan, 3)); geo.setIndex(new THREE.BufferAttribute(ix, 1));
  return geo;
}

function buildTufts(group, sc) {
  if (typeof QUALITY === 'undefined' || QUALITY === 0 || typeof uprightMat !== 'function') return 0;
  const all = (sc.surfaces || []).filter((s) => TUFTS[s.kind] && TUFTS[s.kind].of && s.ring && s.ring.length > 2), want = all.reduce((n, s) => n + _tuftArea(s.ring) * TUFTS[s.kind].per, 0), share = Math.min(1, TUFTS.most[QUALITY] / Math.max(1, want)), by = {}; let n = 0;
  for (const s of all) { const of = tuftsOf(s.kind, sc.month); (by[of] = by[of] || { kind: s.kind, tufts: [] }).tufts.push(...tuftsIn(sc, s, share)); }
  for (const of in by) {
    const { kind, tufts } = by[of], ground = seasonGround(sc.month), turned = seasonSnow(sc.month) ? null : GROUND_TINT.meadow[ground], tint = TUFTS[kind].light.map((v, i) => v * (turned ? turned[i] : 1)), mat = tufts.length && uprightMat(of, 'sprigs', tint, false);
    if (!mat) continue;
    const mesh = new THREE.Mesh(tuftCards(tufts, GROUND_OF[of].size, TUFTS[kind].wide, sc.terrain || null), mat);
    mesh.name = 'tufts:' + kind; mesh.receiveShadow = true; mesh.renderOrder = 1; mesh.userData.count = tufts.length;
    group.add(mesh); n += tufts.length;
  }
  return n;
}

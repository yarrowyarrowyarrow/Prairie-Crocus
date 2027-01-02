// html/scene3d/02p-tufts.js — grass that stands up out of its ground (V5.12, F431).
//
// Part of the Prairie Crocus 3D viewer: a classic script sharing the global
// scope with its siblings (see any chunk's header). No ES import or export.
//
// Native lawn and wild ground are not mown: from across a yard what says so is that they
// stand, and that their edge is blades and not a line. So over the photographed ground
// stand bunches of the same grass, cut-out pictures as a hedge's shoots are (`sprigs`,
// 02i-uprights.js), each at its own turn and before another, so that what is seen is one
// sward: higher here and lower there, lowest at its edge, and none where something else
// lies over the ground or stands on it.
//
//   buildTufts(group, sc)   all of one grass in one mesh
//
// And nobody mows right up to a post: at the foot of what stands on your lawn, a bench,
// a barrel, a fence, the grass is a few fingers longer (`FEET`), which is most of what
// says that a thing stands there and was not set down on a picture of grass. Where that
// is, is worked out here (`tuftsAtFeet`); it is drawn as blades (02r-blades.js).
//
// How tall they stand is a stated estimate (P9): a hand for a native lawn, that is
// cut once a year or never; a knee for ground left wild. No kind of grass is named
// by it, and nothing counts them. Stylised has none.

// `tall`: the least and most a bunch stands; `per` to a square metre; `past`: how far outside its line the last of it stands;
// `rim`: the share of its height that it has there; `deep`: how much of the light the rest of it keeps from its foot;
// `light` what a card that faces the sky by no part of it lacks beside the ground it stands on, `cured` the same over snow;
// `most` in a yard, or a big meadow would be all that is drawn: past that they stand farther apart.
const TUFTS = {
  young_meadow: { of: 'sward_bunch', tall: [0.075, 0.2], per: 150, past: 0.1, rim: 0.72, deep: 0.68, light: [1.26, 1.35, 1.2], cured: [0.9, 0.9, 0.92] },
  meadow: { of: 'sward_prairie', tall: [0.18, 0.52], per: 46, past: 0.16, rim: 0.6, deep: 0.85, light: [1.36, 1.46, 1.34], cured: [1.16, 1.18, 1.42] },
  most: [0, 9000, 20000],
};
// How it takes the light, as UPRIGHT_LOOK's rows: another green by the clump, as no two seeds are the same.
Object.assign(UPRIGHT_LOOK, {
  young_meadow: { vary: [0.3, 0.24, 0.75], shine: 0.012, glow: 0.3, face: true, flat: true, fine: true, sways: true },
  meadow: { vary: [0.32, 0.28, 0.85], shine: 0.012, glow: 0.3, face: true, flat: true, fine: true, sways: true },
});
// The ground's own two: asleep from the frost until it greens up (_siteAsleep, 02c-site.js).
const tuftsOf = (kind, month) => TUFTS[kind] && TUFTS[kind].of + (seasonSnow(month) || /dormant|waking/.test(seasonGround(month)) ? '_asleep' : '');

function _tuftArea(ring) { let a = 0; for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) a += (ring[j][0] + ring[i][0]) * (ring[i][1] - ring[j][1]) / 2; return Math.abs(a); }

const _tuftBox = (ring, reach) => { const xs = ring.map((p) => p[0]), ys = ring.map((p) => p[1]); return [Math.min(...xs) - reach, Math.min(...ys) - reach, Math.max(...xs) + reach, Math.max(...ys) + reach]; };
// Where nothing of `s` is seen, for something else lies or stands there: (x, y) -> whether.
function _tuftTaken(sc, s) {
  const rank = (k) => (SURFACE_LOOK[k] || SURFACE_LOOK.custom).rank, mine = rank(s.kind), over = _tuftLines(sc);
  const rings = [...(sc.surfaces || []).filter((o) => o !== s && rank(o.kind) >= mine && o.ring && o.ring.length > 2).map((o) => o.ring), ...(sc.buildings || []).filter((b) => b.kind !== 'canopy' && b.ring && b.ring.length > 2).map((b) => b.ring)].map((r) => [inRingOf(r), _tuftBox(r, 0)]);
  // (Under a pergola it grows up to the posts, and in a cabana there is a floor: 02y-shelter.js, V5.21.)
  const walked = typeof shelterRooms === 'function'; if (walked) for (const r of shelterRooms(sc)) rings.push([inRingOf(r), _tuftBox(r, 0)]);
  const things = (sc.structures || []).filter((o) => !(walked && SHELTERS.has(o.struct_id))).map((o) => [o.x, o.y, Math.max(o.size_m || 0.3, o.width_m || 0) * 0.55 + 0.04]).concat(walked ? shelterFeet(sc) : []), near = byMetre(rings, ([, b]) => b);
  return (x, y) => {
    for (const [has, b] of near(x, y)) if (x > b[0] && y > b[1] && x < b[2] && y < b[3] && has(x, y)) return true;
    for (const [a, b, r] of things) if (Math.hypot(x - a, y - b) < r) return true;
    return over(x, y);
  };
}
// Or a path, a fence, a wall, the mulch round a tree, or a swale's stones: up its banks grows what grows round it (V5.21).
function _tuftLines(sc) {
  const stream = typeof onStreams === 'function' ? onStreams(sc) : null;
  const lines = (sc.lines || []).filter((l) => (l.points || []).length > 1 && !(stream && l.look === 'swale' && l.sunk_m > 0)).map((l) => [l.points, (l.kind === 'strip' ? l.width_m || 1.2 : l.width_m || 0.12) / 2 + 0.05]).map(([p, w]) => [p, w, _tuftBox(p, w)]), runs = byMetre(lines, ([, , b]) => b), rounds = byMetre(sc.mulch_rings || [], ([a, b, r]) => [a - r, b - r, a + r, b + r]);
  return (x, y) => {
    if (stream && stream(x, y)) return true;
    for (const [a, b, r] of rounds(x, y)) if (Math.hypot(x - a, y - b) < r) return true;
    for (const [p, w, b] of runs(x, y)) if (x > b[0] && y > b[1] && x < b[2] && y < b[3]) for (let i = 0; i + 1 < p.length; i++) {
      const dx = p[i + 1][0] - p[i][0], dy = p[i + 1][1] - p[i][1], t = Math.max(0, Math.min(1, ((x - p[i][0]) * dx + (y - p[i][1]) * dy) / (dx * dx + dy * dy || 1)));
      if (Math.hypot(x - p[i][0] - dx * t, y - p[i][1] - dy * t) < w) return true;
    }
    return false;
  };
}

// Every bunch of `s`: [x, y, how tall, which way it runs, which of the pictures, how far it goes back from there and on (shares
// of its half), how much of the light its neighbours keep from its foot].
function tuftsIn(sc, s, share) {
  const row = TUFTS[s.kind], as = GROUND_OF[row.of], ring = s.ring, taken = _tuftTaken(sc, s), rng = mulberry32((Math.round(ring[0][0] * 100) * 7919) ^ Math.round(ring[0][1] * 100) ^ 0x5a17), out = [], many = as.cols * as.rows, wide = as.rows / as.cols;
  const xs = ring.map((p) => p[0]), ys = ring.map((p) => p[1]), x0 = Math.min(...xs), y0 = Math.min(...ys), w = Math.max(...xs) - x0, h = Math.max(...ys) - y0;
  // Higher here and lower there, by the step and by the hand, and in no pattern (V5.12: two waves crossing were combed rows).
  const slow = groundWave(77, 16), quick = groundWave(78, 16), patch = (x, y) => Math.min(1, Math.max(0, 0.5 + 1.5 * (0.62 * slow(x / 19.2, y / 19.2) + 0.38 * quick((x + 0.6 * y) / 6.1, (y - 0.6 * x) / 6.1) - 0.5)));
  const put = (x, y, big, a) => {
    if (taken(x, y)) return;
    const tall = (row.tall[0] + (row.tall[1] - row.tall[0]) * Math.min(1, 0.25 + 0.75 * patch(x, y)) * (0.55 + 0.45 * rng())) * big, half = tall * wide / 2, dx = Math.cos(a), dy = Math.sin(a);
    // As far each way as nothing else lies or stands.
    const goes = (way) => { for (let k = 1; k <= 4; k++) { const d = way * half * k / 4; if (taken(x + dx * d, y + dy * d)) return (k - 1) / 4 + 0.1; } return 1; };
    out.push([x, y, tall, a, Math.floor(rng() * many), goes(-1), goes(1), row.deep * Math.min(1, 0.2 + 1.4 * (big - 0.42))]);
  };
  // Even enough that no bare patch is left, and not a grid: each in a cell of its own. It stands right up to its line, for a
  // mower goes along it, and for a hand beyond there is less and less: a third of a metre out, it was tufts pasted round it.
  const cell = Math.sqrt(1 / (row.per * share)), past = row.past * (/asleep/.test(tuftsOf(s.kind, sc.month)) ? 0.5 : 1), nx = Math.ceil((w + 2 * past) / cell), ny = Math.ceil((h + 2 * past) / cell);
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
    const x = x0 - past + (i + rng()) * cell, y = y0 - past + (j + rng()) * cell, a = rng() * Math.PI, luck = rng(), in_ = _inRing(x, y, ring), off = _lieOff(ring, x, y, true) * (in_ ? -1 : 1);
    if (off > past * (0.25 + 0.75 * patch(x * 1.7, y * 1.7)) || off > 0 && luck < 0.35 + 0.6 * off / past) continue;
    put(x, y, off < -0.35 ? 1 : row.rim + (1 - row.rim) * Math.min(1, Math.max(0, (past - off) / (0.35 + past))), a);
  }
  return out;
}

// Their cards: one to a bunch, as wide as its picture is to its height; half of them the other way about. `uv` says, for the
// wind (grassSways, 01b-surface.js), how high over its foot a corner is and how far along the card's own way from its middle.
function tuftCards(tufts, of, terrain) {
  const n = tufts.length, pos = new Float32Array(n * 12), nor = new Float32Array(n * 12), tan = new Float32Array(n * 12), face = new Float32Array(n * 16), uv = new Float32Array(n * 8), ix = new Uint32Array(n * 6), cw = of.size / of.cols, ch = of.size / of.rows, wide = of.rows / of.cols; let k = 0;
  for (const [x, y, tall, a, own, back, on, deep] of tufts) {
    const tx = Math.cos(a), tz = -Math.sin(a), half = tall * wide / 2, turn = k % 2 ? -1 : 1, u0 = (own % of.cols + 0.5) * cw, v0 = Math.floor(own / of.cols) * ch, at = (d) => groundHeightAt(x + tx * d, y - tz * d, terrain) - tall * 0.03, ga = at(-half * back), gb = at(half * on);
    for (const [q, p, g, c] of [[0, -back, ga, 0], [0, on, gb, 1], [1, on, gb, 2], [1, -back, ga, 3]]) {
      const v = k * 4 + c;
      pos.set([x + tx * p * half, g + q * tall, -y + tz * p * half], v * 3); nor.set([-tz, 0.05, tx], v * 3); tan.set([tx * turn, 0, tz * turn], v * 3); uv.set([q * tall, turn * p * half], v * 2);
      face.set([u0 + turn * p * cw * (0.5 - SWARD_GAP * 0.7), v0 + (SWARD_GAP * 0.9 + q * (1 - 1.7 * SWARD_GAP)) * ch, 1 - deep * (1 - q), 1.78], v * 4);
    }
    ix.set([k * 4, k * 4 + 1, k * 4 + 2, k * 4, k * 4 + 2, k * 4 + 3], k * 6); k++;
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  geo.setAttribute('aFace', new THREE.BufferAttribute(face, 4)); geo.setAttribute('aTan', new THREE.BufferAttribute(tan, 3)); geo.setIndex(new THREE.BufferAttribute(ix, 1));
  return geo;
}

// ── the grass at a thing's foot ─────────────────────────────────────────────

// `tall`: along a line, `foot`: round a leg, a post or a trunk; `low`: what of a thing is lower than this is its foot; `cell`: how near one
// clump comes to the next; `most` in a yard.
const FEET = { tall: [0.035, 0.1], foot: [0.05, 0.16], stream: [0.05, 0.2], low: 0.09, cell: 0.05, most: 8000 };
// What a mower's wheel goes along and its blade does not reach: grass stands there, and leans over the edge.
const EDGED = /^(flagstone|pavers|concrete|asphalt|gravel|deck)$/, EDGE_MOST = 2600;
// Whether a yard has any: something of ours standing, a fence, a wall or bare ground, with a lawn drawn round it.
const hasFeet = (sc) => (sc.surfaces || []).some((s) => s.kind === 'lawn') && ((sc.structures || []).length || sc.surfaces.some((s) => EDGED.test(s.kind) || s.shore_m > 0) || (sc.lines || []).some((l) => l.floor_m > 0) || (sc.lines || []).some((l) => l.kind === 'fence' || l.kind === 'wall') || sc.surfaces.some((s) => s.kind === 'bare') || treesByFoot(sc).length);
// The trees with a trunk to mow round, [x, y, how far out its foot is]: as thick as its height makes it (03e-crowns.js), and it flares.
const treesByFoot = (sc) => (sc.plants || []).filter((p) => p.plant_type === 'tree' && p.height_m > 2.5 && standing(p)).map((p) => [p.x, p.y, 1.5 * TRUNK_PIPE * Math.round(p.height_m)]);

// The foot of a model's part, as places along its lowest edges, `[x, z, …]` as it was made; kept with it.
function _tuftFoot(part) {
  if (part.foot) return part.foot;
  const P = part.pos, I = part.idx, seen = new Set(), out = [];
  for (let i = 0; i < I.length; i += 3) for (let k = 0; k < 3; k++) {
    const a = 3 * I[i + k], b = 3 * I[i + (k + 1) % 3];
    if (Math.min(P[a + 1], P[b + 1]) > FEET.low) continue;
    const n = Math.max(1, Math.ceil(Math.hypot(P[b] - P[a], P[b + 2] - P[a + 2]) / 0.03));
    for (let j = 0; j < n; j++) {
      const t = j / n; if (P[a + 1] + (P[b + 1] - P[a + 1]) * t > FEET.low) continue;
      const x = P[a] + (P[b] - P[a]) * t, z = P[a + 2] + (P[b + 2] - P[a + 2]) * t, key = Math.round(x * 50) * 4096 + Math.round(z * 50);
      if (!seen.has(key)) { seen.add(key); out.push(x, z); }
    }
  }
  return part.foot = new Float32Array(out);
}

// Places along `ring` and a little in from it, thick here and thin there, [x, y, how tall of what it may be].
function _tuftRim(ring, rng) {
  const out = []; let run = 0;
  for (let i = 0; i < ring.length; i++) {
    const [ax, ay] = ring[i], [bx, by] = ring[(i + 1) % ring.length], l = Math.hypot(bx - ax, by - ay) || 1e-6; let nx = (by - ay) / l, ny = -(bx - ax) / l;
    if (!_inRing((ax + bx) / 2 + nx * 0.02, (ay + by) / 2 + ny * 0.02, ring)) { nx = -nx; ny = -ny; }
    const put = (t, d, big) => out.push([ax + (bx - ax) * t / l + nx * d, ay + (by - ay) * t / l + ny * d, big]), deep = (t) => 0.03 + 0.1 * Math.pow(0.5 + 0.5 * Math.sin((run + t) * 3.7 + 1.9 * Math.sin((run + t) * 1.3)), 2);
    // The lawn's own edge, that comes in over the line here and there; and past it, now and then, a tuft that has
    // seeded itself. (One blade here and one there, all over it alike, stood in it as pins do.)
    for (let t = 0.02 * rng(); t < l; t += 0.008 + 0.026 * rng()) { const u = rng(); put(t, deep(t) * u - 0.05, 0.75 - 0.45 * u); }
    for (let t = 0.3 * rng(); t < l; t += 0.18 + 0.75 * rng()) { const at = 0.06 + 0.34 * Math.pow(rng(), 1.6), many = 3 + Math.floor(rng() * 9), wide = 0.012 + 0.0045 * many; for (let k = 0; k < many; k++) { const a = rng() * 6.283, r = wide * Math.sqrt(rng()); put(t + r * Math.cos(a), at + r * Math.sin(a), 0.35 + 0.5 * (1 - r / wide)); } }
    run += l;
  }
  return out;
}

// Whether one of a path's stones lies at (x, y) or so near that a clump there would come up through it, where they lie as
// themselves (02t-laid.js); null where none does.
function flagsOver(sc) {
  const flags = (sc.surfaces || []).filter((s) => typeof flagsLie === 'function' && flagsLie(s, sc.month)).flatMap((s) => flagsIn(s.ring)).map((f) => { const r = typeof ringOut === 'function' ? ringOut(f, 0.034) : f; return [inRingOf(r), _tuftBox(r, 0)]; }), near = flags.length ? byMetre(flags, ([, b]) => b) : null;
  return near && ((x, y) => near(x, y).some(([has, b]) => x > b[0] && y > b[1] && x < b[2] && y < b[3] && has(x, y)));
}

// Places along the outside of everything that is laid, `each` metres apart on the whole and never evenly, [x, y, x and y a
// hand's breadth out from there]: what grows there is asked of that second place.
function _tuftEdges(sc, rng) {
  // (A pond's stones end in no line either: there it is spread wider.)
  const laid = (sc.surfaces || []).filter((s) => (EDGED.test(s.kind) || s.shore_m > 0) && s.ring && s.ring.length > 2).map((s) => (s.shore_m > 0 && typeof ringOut === 'function' ? { ring: ringOut(s.ring, s.shore_m * 0.44), wide: 0.2 } : { ring: s.ring, wide: 0.028 })), out = [];
  const round = laid.reduce((n, s) => n + s.ring.reduce((l, p, i) => l + Math.hypot(p[0] - s.ring[(i + 1) % s.ring.length][0], p[1] - s.ring[(i + 1) % s.ring.length][1]), 0), 0), each = Math.max(0.042, round / EDGE_MOST);
  // (A path's stones lie out over the line it was drawn to, by up to a hand at its ends: there it stands beside the stone.)
  const on = flagsOver(sc), past = (p) => { if (on) for (let k = 0; k < 12 && on(p[0], p[1]); k++) { p[0] += p[5] * 0.014; p[1] += p[6] * 0.014; } return p; };
  for (const { ring, wide } of laid) {
    let run = 0;
    for (let i = 0; i < ring.length; i++) {
      const [ax, ay] = ring[i], [bx, by] = ring[(i + 1) % ring.length], l = Math.hypot(bx - ax, by - ay) || 1e-6; let nx = (by - ay) / l, ny = -(bx - ax) / l;
      if (_inRing((ax + bx) / 2 + nx * 0.02, (ay + by) / 2 + ny * 0.02, ring)) { nx = -nx; ny = -ny; }
      for (let t = each * rng(); t < l; t += each * (0.35 + 1.3 * rng())) { const d = wide * rng() - 0.2 * wide, x = ax + (bx - ax) * t / l, y = ay + (by - ay) * t / l; out.push(past([x + nx * d, y + ny * d, x + nx * 0.07, y + ny * 0.07, run + t, nx, ny])); }
      run += l;
    }
  }
  return out;
}

// Every clump at every foot, [x, y, how tall]: beside what touches the ground, where a lawn is what is seen there. More of
// it on one side than on the other and none at some feet: a hedge of it round every post is a border and not neglect.
function tuftsAtFeet(sc) {
  if (!hasFeet(sc) || typeof thingFor !== 'function') return [];
  const lies = _gdLies(sc), rng = mulberry32(0x3f17), out = [], c = FEET.cell, tall = (big, of = FEET.tall) => of[0] + (of[1] - of[0]) * big * Math.pow(rng(), 1.5);
  const put = (x, y, big, of) => { if (_gdTopAt(lies, x, y) === 'lawn') out.push([x, y, tall(big, of)]); }, patch = (x, y) => 0.5 + 0.5 * Math.sin(x * 5.3 + 2.1 * Math.sin(y * 3.7)) * Math.sin(y * 4.9 + 1.7 * Math.sin(x * 2.9));
  for (const s of sc.structures || []) {
    const list = s.struct_id === 'fire_pit' || s.on_wall ? null : thingFor(s), on = new Set(), by = new Set();      // (nothing grows against a fire, nor on a doorstep)
    for (const t of list || []) { const e = t.at.elements, f = _tuftFoot(t.part); for (let i = 0; i < f.length; i += 2) on.add(Math.floor((e[0] * f[i] + e[8] * f[i + 1] + e[12]) / c) + ',' + Math.floor(-(e[2] * f[i] + e[10] * f[i + 1] + e[14]) / c)); }
    for (const k of on) { const [i, j] = k.split(',').map(Number); for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) { const q = (i + a) + ',' + (j + b); if (!on.has(q)) by.add(q); } }
    for (const k of by) { const [i, j] = k.split(',').map(Number), x = (i + 0.1 + 0.8 * rng()) * c, y = (j + 0.1 + 0.8 * rng()) * c, p = patch(x, y); if (rng() < 0.5 + 0.5 * p) for (let q = 1 + Math.round(p); q--;) put(x + 0.02 * q, y - 0.02 * q, 0.4 + 0.6 * p, FEET.foot); }
  }
  for (const l of sc.lines || []) if (l.kind === 'fence' || l.kind === 'wall' || l.kind === 'hedge') for (let i = 0; i + 1 < (l.points || []).length; i++) {
    const [ax, ay] = l.points[i], dx = l.points[i + 1][0] - ax, dy = l.points[i + 1][1] - ay, long = Math.hypot(dx, dy) || 1, half = (l.width_m || 0.1) / 2 * (l.kind === 'hedge' ? 0.84 : 1);
    for (let t = c * rng(); t < long; t += c * (0.3 + 0.7 * rng())) {
      const off = (rng() < 0.5 ? -1 : 1) * (half + 0.005 + 0.09 * rng() * rng()), x = ax + (dx * t - dy * off) / long, y = ay + (dy * t + dx * off) / long, p = patch(x * 0.55, y * 0.55);
      if (rng() < 0.2 + 0.8 * p) put(x, y, 0.25 + 0.75 * p);
    }
  }
  for (const l of sc.lines || []) if (l.kind === 'fence' && (l.points || []).length > 1) for (const [x, y] of _stops(l.points, 2.4)) for (let i = 0; i < 18; i++) { const a = rng() * 6.283, d = 0.055 + 0.05 * rng(); put(x + d * Math.cos(a), y + d * Math.sin(a), 0.4 + 0.6 * rng(), FEET.foot); }
  const mulched = (sc.mulch_rings || []);
  for (const [x, y, r] of treesByFoot(sc)) if (_gdTopAt(lies, x, y) === 'lawn' && !mulched.some((m) => Math.hypot(m[0] - x, m[1] - y) < 0.3)) for (let i = 0, n = 50 + 400 * r; i < n; i++) {
    const a = rng() * 6.283, d = r + 0.13 * rng() * rng(), px = x + d * Math.cos(a), py = y + d * Math.sin(a), p = patch(px * 2, py * 2); if (rng() < 0.4 + 0.6 * p) put(px, py, 0.4 + 0.6 * p, FEET.foot);
  }
  for (const [x, y, k] of firesOnLawn(sc)) for (let i = 0; i < 190; i++) { const a = rng() * 6.283, d = k * (0.6 + 0.24 * rng()), px = x + d * Math.cos(a), py = y + d * Math.sin(a); if (rng() < 0.25 + 0.75 * patch(px, py)) put(px, py, 0.5 * patch(px, py)); }
  // Down in a swale no mower gets near the stones, and up its banks the grass stands long for a foot or so (V5.21).
  for (const l of sc.lines || []) if (l.kind === 'strip' && l.floor_m > 0) for (let i = 0; i + 1 < (l.points || []).length; i++) {
    const [ax, ay] = l.points[i], dx = l.points[i + 1][0] - ax, dy = l.points[i + 1][1] - ay, long = Math.hypot(dx, dy) || 1;
    for (let t = 0.05 * rng(); t < long; t += 0.012 + 0.034 * rng()) { const far = Math.pow(rng(), 1.7), off = (rng() < 0.5 ? -1 : 1) * (l.floor_m / 2 - 0.04 + 0.42 * far), x = ax + (dx * t - dy * off) / long, y = ay + (dy * t + dx * off) / long, p = patch(x * 0.6, y * 0.6); if (rng() < 0.3 + 0.7 * p - 0.3 * far && _gdTopAt(lies, x, y) === 'lawn') out.push([x, y, tall((0.25 + 0.75 * p) * (1 - 0.6 * far), FEET.stream)]); }
  }
  for (const [x, y, ox, oy, run] of _tuftEdges(sc, rng)) { const p = 0.5 + 0.5 * Math.sin(run * 2.3 + 1.9 * Math.sin(run * 0.8)); if (_gdTopAt(lies, ox, oy) === 'lawn' && rng() < 0.45 + 0.55 * p) out.push([x, y, tall(0.12 + 0.5 * p)]); }
  // And what comes up at the edge of ground that is kept bare: grass has no line it stops at.
  for (const s of sc.surfaces || []) if (s.kind === 'bare' && s.ring && s.ring.length > 2) for (const [x, y, big] of _tuftRim(s.ring, rng)) out.push([x, y, tall(big)]);
  return out.length > FEET.most ? out.filter((_, i) => Math.floor(i * FEET.most / out.length) !== Math.floor((i + 1) * FEET.most / out.length)) : out;
}

function buildTufts(group, sc) {
  if (typeof QUALITY === 'undefined' || QUALITY === 0 || typeof uprightMat !== 'function') return 0;
  const all = (sc.surfaces || []).filter((s) => TUFTS[s.kind] && TUFTS[s.kind].of && s.ring && s.ring.length > 2), want = all.reduce((n, s) => n + _tuftArea(s.ring) * TUFTS[s.kind].per, 0), share = Math.min(1, TUFTS.most[QUALITY] / Math.max(1, want)); let n = 0;
  for (const kind of new Set(all.map((s) => s.kind))) {
    const of = tuftsOf(kind, sc.month), { cards, count } = lieKept('tufts|' + of + '|' + QUALITY, () => { const tufts = all.filter((s) => s.kind === kind).flatMap((s) => tuftsIn(sc, s, share)); return { cards: tuftCards(tufts, GROUND_OF[of], sc.terrain || null), count: tufts.length }; });
    const ground = seasonGround(sc.month), turned = seasonSnow(sc.month) ? null : GROUND_TINT.meadow[ground], tint = seasonSnow(sc.month) ? TUFTS[kind].cured : TUFTS[kind].light.map((v, i) => v * (turned ? turned[i] : 1)), mat = count && uprightMat(of, kind, tint, false);
    if (!mat) continue;
    const mesh = new THREE.Mesh(cards.clone(), mat);
    mesh.name = 'tufts:' + kind; mesh.receiveShadow = true; mesh.renderOrder = 1; mesh.userData.count = count;
    group.add(mesh); n += count;
  }
  return n;
}

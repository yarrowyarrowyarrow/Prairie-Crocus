// html/scene3d/02w-wildwalk.js — the ground of a wild landscape, as it lies and as it stands (V5.14, F500).
//
// Part of the Prairie Crocus 3D viewer: a classic script sharing the global
// scope with its siblings (see any chunk's header). No ES import or export.
//
// src/wild_ground.py says what the ground of each of the seven is, and 02v-wildsquares.js
// what it is built of. Here is how each lies and is lit, as rows of the tables every ground
// has, and the one thing a yard has not: grass that is not in a ring somebody drew but goes
// on, thick where a person walks and thinner toward the haze (buildWildSward).
//
//   openGround(sc)            is 02c-site.js's: which ground goes on to the horizon
//   buildWildSward(group, sc) all that stands on it, in one mesh, after 02p-tufts.js's
//   wildLow(sc)               how tall it may be at a place (02r-blades.js asks too)
//
// It is lower where something low grows, by that plant's own height when grown and never by
// the year: a crocus in grass to the knee was not there to be seen. It is thinner under a
// crown, and none stands in water or on ground that has none.
//
// Nothing here is a plant of the community, and none of it is counted or named (P9).

const _wwOpen = (base, blobs) => ({ rank: 0, tile: 9, base, soft: true, turns: true, meadow: 0xffffff, open: true, blobs: [[26, 24, 56, blobs, 0.12, 0.14]] });
const _wwFloor = (base, blobs, specks) => ({ rank: 1, tile: 2.4, base, soft: true, wild: true, blobs: [[30, 8, 20, blobs, 0.16, 0.22]], specks: [620, specks, 0.5, 1.6] });
Object.assign(SURFACE_LOOK, {
  parkland: _wwOpen('#8c9a66', ['150,160,108', '122,138,86']),
  mixedgrass: _wwOpen('#a7a27c', ['178,170,134', '148,150,112']),
  foothills: _wwOpen('#97a07c', ['168,170,132', '128,142,108']),
  streamside: _wwOpen('#6f8c4a', ['128,158,88', '92,122,62']),
  sedge_meadow: _wwOpen('#849c50', ['148,172,92', '110,136,66']),
  forest: _wwOpen('#6d6a41', ['110,124,66', '118,96,66']),
  mountain: _wwOpen('#8f7d58', ['160,138,100', '122,128,82']),
  // (Ranked as they lie: what grew, what fell on it, and soil where neither is.)
  moss: _wwFloor('#7f8f45', ['146,162,82', '106,124,56'], 'rgba(170,184,100,0.5)'),
  leaf_floor: _wwFloor('#8b775e', ['166,146,120', '110,92,72'], 'rgba(196,178,150,0.55)'),
  needle_floor: _wwFloor('#8a6a49', ['160,128,92', '104,78,52'], 'rgba(190,156,112,0.55)'),
  bare_soil: _wwFloor('#a3937a', ['186,170,142', '146,130,106'], 'rgba(120,104,82,0.5)'),
});
// `pasts`: how much lighter the grass that stands on it is than it, measured, in leaf and asleep: past where any stands, from
// WILD_PAST[0] metres to [1], the ground is that much lighter, or it went dark there, all round the horizon.
const WILD_PAST = [26, 43];
// `stage`: out to the haze, as the lawn round a yard is. The hue goes with the step more than a lawn's does: no two
// bunches are of one seed.
const _wwLit = (of, more) => Object.assign({ of, asleep: of + '_asleep', vary: [0.16, 0.24, 0.55], shine: 0.03, glow: 0.35, stage: true }, more);
Object.assign(GROUND_LOOK, {
  parkland: _wwLit('parkland', { turf: [2.1, 0.2, 1.3, 0.34], pasts: [[1.13, 1.2, 0.97, ...WILD_PAST], [1.4, 1.38, 1.08, ...WILD_PAST]] }),
  mixedgrass: _wwLit('mixedgrass', { vary: [0.14, 0.22, 0.4], glow: 0.25, turf: [1.5, 0.11, 1.2, 0.14], pasts: [[0.99, 1.03, 0.87, ...WILD_PAST], [1.09, 1.04, 0.83, ...WILD_PAST]] }),
  foothills: _wwLit('foothills', { vary: [0.18, 0.24, 0.45], turf: [2.6, 0.24, 1.4, 0.32], pasts: [[1.15, 1.26, 1.04, ...WILD_PAST], [1.41, 1.4, 1.09, ...WILD_PAST]] }),
  streamside: _wwLit('streamside', { vary: [0.16, 0.26, 0.6], glow: 0.42, turf: [2.6, 0.3, 1.3, 0.42], pasts: [[1.25, 1.32, 1, ...WILD_PAST], [1.57, 1.53, 1.1, ...WILD_PAST]] }),
  sedge_meadow: _wwLit('sedge_meadow', { vary: [0.16, 0.26, 0.6], glow: 0.42, turf: [2.4, 0.26, 1.3, 0.4], pasts: [[1.17, 1.25, 0.95, ...WILD_PAST], [1.44, 1.41, 1.03, ...WILD_PAST]] }),
  forest: _wwLit('forest', { vary: [0.14, 0.34, 0.4], glow: 0.12, turf: [2.2, 0.1, 1.1, 0.1], pasts: [[0.76, 1.05, 0.78, ...WILD_PAST], [0.98, 1.05, 0.79, ...WILD_PAST]] }),
  mountain: _wwLit('mountain', { vary: [0.14, 0.34, 0.4], glow: 0.1, turf: [2.2, 0.09, 1.1, 0.1], pasts: [[0.84, 1.04, 0.79, ...WILD_PAST], [1.07, 1.1, 0.98, ...WILD_PAST]] }),
  moss: { of: 'moss', vary: [0.12, 0.24, 0.5], shine: 0.02, glow: 0.12, cut: true, shore: true, soft: 1.3, rag: 1.5 },
  leaf_floor: { of: 'leaf_floor', vary: [0.08, 0.18, 0.2], shine: 0.02, glow: 0.04, cut: true, shore: true, soft: 1.7, rag: 0.9 },
  needle_floor: { of: 'needle_floor', vary: [0.08, 0.2, 0.16], shine: 0.02, glow: 0, cut: true, shore: true, soft: 1.4, rag: 0.9 },
  bare_soil: { of: 'crust', tint: [0.72, 0.74, 0.68], vary: [0.13, 0.2, 0.06], shine: 0.01, glow: 0, cut: true, shore: true, soft: 1.0, rag: 1.5 },
});
// (Each month's own square is its own colour; in spring what the winter bleached has a little green in it.)
for (const [kind, waking] of Object.entries({ parkland: [0.94, 1.0, 0.92], mixedgrass: [0.97, 1.0, 0.98], foothills: [0.95, 1.0, 0.95], streamside: [0.9, 1.0, 0.86], sedge_meadow: [0.94, 1.0, 0.9], forest: [1, 1, 1], mountain: [1, 1, 1] }))
  GROUND_TINT[kind] = { waking };

// What stands on each, as TUFTS says it; `per` where a person walks. One is as wide as it is high, and there are a tenth as
// many to a square metre as in a yard's meadow, for they go on to where the haze begins: the square they stand on is of the
// same grass, so that what is seen between two is more of it. `thick`: what grows in patches, and the share of the ground they have.
Object.assign(TUFTS, {
  parkland: { of: 'sward_parkland', tall: [0.26, 0.56], per: 6, deep: 0.8, light: [1.34, 1.42, 1.32], cured: [1.16, 1.18, 1.3] },
  mixedgrass: { of: 'sward_mixedgrass', tall: [0.13, 0.33], per: 10, deep: 0.6, light: [1.24, 1.28, 1.22], cured: [1.1, 1.12, 1.2] },
  foothills: { of: 'sward_foothills', tall: [0.28, 0.54], per: 6, deep: 0.8, light: [1.32, 1.38, 1.32], cured: [1.16, 1.18, 1.3] },
  streamside: { of: 'sward_streamside', tall: [0.42, 0.9], per: 5, deep: 0.85, light: [1.36, 1.44, 1.3], cured: [1.16, 1.18, 1.3] },
  sedge_meadow: { of: 'sward_sedge_meadow', tall: [0.36, 0.74], per: 5.5, deep: 0.85, light: [1.36, 1.44, 1.3], cured: [1.16, 1.18, 1.3] },
  forest: { of: 'sward_forest', tall: [0.12, 0.4], per: 9, thick: 0.6, deep: 0.55, light: [1.2, 1.26, 1.18], cured: [1, 1, 1] },
  mountain: { of: 'sward_mountain', tall: [0.09, 0.3], per: 9, thick: 0.52, deep: 0.55, light: [1.2, 1.26, 1.18], cured: [1, 1, 1] },
});
const _wwUp = { vary: [0.3, 0.26, 0.55], shine: 0.012, glow: 0.3, face: true, flat: true, fine: true, wild: true, haze: true, sways: true };
for (const kind of ['parkland', 'mixedgrass', 'foothills', 'streamside', 'sedge_meadow', 'forest', 'mountain']) UPRIGHT_LOOK[kind] = _wwUp;
// And its blades within a few steps of the eye: `each`, how far one bunch is from the next, for a grass that grows in them;
// `some`, the share of the ground that has any.
const _wwNear = [0.88, 0.92, 0.86];                        // (as light as the ground they stand in, which here is not a mown one)
Object.assign(BLADES.kinds, {
  parkland: { tall: [0.14, 0.42], wide: 1.5, light: _wwNear, lean: 1.0, dry: 0.28, seed: 0.26 },
  mixedgrass: { tall: [0.06, 0.23], wide: 1.0, light: _wwNear, lean: 1.3, dry: 0.42, seed: 0.24, each: 0.17, some: 0.8 },
  foothills: { tall: [0.16, 0.44], wide: 1.2, light: _wwNear, lean: 1.0, dry: 0.38, seed: 0.16, each: 0.24 },
  streamside: { tall: [0.22, 0.66], wide: 1.8, light: _wwNear.map((v) => 0.9 * v), lean: 0.9, dry: 0.09, seed: 0.1 },
  sedge_meadow: { tall: [0.2, 0.58], wide: 1.6, light: _wwNear.map((v) => 0.9 * v), lean: 1.0, dry: 0.18, seed: 0.06 },
  forest: { tall: [0.04, 0.15], wide: 1.4, light: _wwNear, lean: 1.2, dry: 0.2, seed: 0, some: 0.12 },
  mountain: { tall: [0.04, 0.15], wide: 1.2, light: _wwNear, lean: 1.2, dry: 0.34, seed: 0.05, some: 0.3 },
});
_BL_KINDS.push(...Object.keys(BLADES.kinds).filter((k) => !_BL_KINDS.includes(k)));

// By Detail, how many there may be in all (a walk has a tenth of a yard's plants, and more grass than a yard's meadow), how far
// out it stands as thick as where a person walks, how thick it is at the far end beside that, and how much larger each is;
// how far any does; at a floor's middle, how many of them there are and how high; at a water's edge, how many to a metre of
// it and how much higher. `snow`: over how many metres they come to an end in winter, before the snow does that they stand
// in (02j-snow.js): past it the ground is white, and grass on it was a brown hoop round the horizon.
const WILD = { most: [0, 12000, 19000], near: [0, 11, 17], far: 42, thin: [1, 0.16, 0.26], big: [1, 1.8, 1.6], floor: [0.22, 0.6], moss: [0.5, 0.6], rim: [7, 1.16], open: 0.34, back: 1.3, snow: 9 };

// Those of a scene that nothing hides while they are small: [x, y, how far from it grass is kept down, to how high]. By
// what each is when grown, so that the ground is one ground all year and every year.
function _wwLows(sc) {
  return (sc.plants || []).filter((p) => !p.recruit && !/tree/.test(p.plant_type || '')).map((p) => [p.x, p.y, 0.16 + (p.mature_canopy_m || p.canopy_m || 0.3) / 2, WILD.open * Math.max(0.09, p.mature_height_m || p.height_m || 0.3)]);
}
// (x, y) -> how tall grass may stand there: half of what grows there, and as it goes from it more and more.
function wildLow(sc) {
  const lows = _wwLows(sc), near = byMetre(lows, ([x, y, r]) => [x - r - WILD.back, y - r - WILD.back, x + r + WILD.back, y + r + WILD.back]);
  return (x, y) => { let most = 9; for (const [a, b, r, h] of near(x, y)) { const d = Math.hypot(x - a, y - b) - r; if (d < WILD.back) { const t = Math.max(0, d) / WILD.back; most = Math.min(most, h + t * t * 0.9); } } return most; };
}

// Everything that stands on the open ground of `sc`, as tuftsIn gives a drawn meadow's.
function wildTufts(sc, kind, share, snow) {
  const row = TUFTS[kind], as = GROUND_OF[row.of], many = as.cols * as.rows, b = sc.bounds, cx = (b.min_x + b.max_x) / 2, cy = (b.min_y + b.max_y) / 2, rng = mulberry32(0x3b17 + kind.length * 97), out = [];
  const lies = (sc.surfaces || []).filter((s) => s.ring && s.ring.length > 2).map((s) => ({ kind: s.kind, ring: s.ring, has: inRingOf(s.ring), soft: (GROUND_LOOK[s.kind] || {}).soft || 0.3, shore: s.shore_m || 0, box: _tuftBox(s.ring, 0) })), at = byMetre(lies, (s) => s.box);
  const low = wildLow(sc), slow = groundWave(77, 16), quick = groundWave(78, 16), patch = (x, y) => Math.min(1, Math.max(0, 0.5 + 1.5 * (0.62 * slow(x / 19.2, y / 19.2) + 0.38 * quick((x + 0.6 * y) / 6.1, (y - 0.6 * x) / 6.1) - 0.5)));
  const put = (x, y, big, chance) => {
    let some = chance, tall = big;
    for (const s of at(x, y)) if (s.has(x, y)) {
      const in_ = Math.min(1, _lieOff(s.ring, x, y, true) / s.soft);
      if (s.kind === 'water') { if (in_ > 0.4) return; } else if (s.kind === 'bare_soil') some *= 1 - in_;
      else { const [q, h] = s.kind === 'moss' ? WILD.moss : WILD.floor; some *= 1 + (q - 1) * in_; tall *= 1 + (h - 1) * in_; }
    }
    if (some < 1 && rng() > some) return;
    if (row.thick && rng() > Math.min(1, Math.max(0.05, (patch(x, y) - 1 + row.thick) * 3.2))) return;
    const high = Math.min(low(x, y), (row.tall[0] + (row.tall[1] - row.tall[0]) * Math.min(1, 0.25 + 0.75 * patch(x, y)) * (0.55 + 0.45 * rng())) * tall);
    out.push([x, y, high, rng() * Math.PI, Math.floor(rng() * many), 1, 1, row.deep * Math.min(1, 0.45 + 0.55 * high / row.tall[1])]);
  };
  const near = WILD.near[QUALITY], big = WILD.big[QUALITY], cell = Math.sqrt(1 / (row.per * share)), n = Math.ceil(WILD.far / cell), box = sc.focus || b;
  const under = (x, y) => (snow ? (SNOW_LIES.beyond - SNOW_LIES.fade - Math.max(box.min_x - x, x - box.max_x, box.min_y - y, y - box.max_y)) / WILD.snow : 1);
  for (let j = -n; j < n; j++) for (let i = -n; i < n; i++) {
    const x = cx + (i + rng()) * cell, y = cy + (j + rng()) * cell, r = Math.hypot(x - cx, y - cy); if (r > WILD.far || (snow && rng() > under(x, y))) continue;
    const [chance, s] = _wwThick(r);
    put(x, y, 1 + (big - 1) * (snow ? 0 : s), chance);
  }
  // Along water it is thickest, and leans out over it.
  for (const s of lies) if (s.kind === 'water') {
    const ring = s.shore ? ringOut(s.ring, s.shore * 0.5) : s.ring;
    for (let i = 0; i < ring.length; i++) {
      const [ax, ay] = ring[i], [bx, by] = ring[(i + 1) % ring.length], l = Math.hypot(bx - ax, by - ay); if (Math.hypot(ax - cx, ay - cy) > WILD.far || (snow && rng() > 0.7 * under(ax, ay))) continue;
      for (let t = rng() / WILD.rim[0]; t < l; t += (0.4 + 1.2 * rng()) / (WILD.rim[0] * share)) { const lean = 0.3 * rng() - 0.06, nx = (by - ay) / l, ny = -(bx - ax) / l, out_ = s.has((ax + bx) / 2 + nx * 0.05, (ay + by) / 2 + ny * 0.05) ? -1 : 1, x = ax + (bx - ax) * t / l + nx * lean * out_, y = ay + (by - ay) * t / l + ny * lean * out_; put(x, y, WILD.rim[1] * (0.7 + 0.4 * rng()), 1); }
    }
  }
  return out;
}
// How thick it stands `r` metres from the middle, beside where a person walks, and how far out that is, 0 to 1.
function _wwThick(r) {
  const t = Math.min(1, Math.max(0, (r - WILD.near[QUALITY]) / (WILD.far - WILD.near[QUALITY]))), s = t * t * (3 - 2 * t);
  return [Math.max(0, 1 + (WILD.thin[QUALITY] - 1) * Math.sqrt(t) * (1 + 0.2 * s) - 0.12 * s), s];
}
// How much ground that would be as thick as at the middle, in square metres.
function _wwArea() { let sum = 0; for (let r = 0.25; r < WILD.far; r += 0.5) sum += Math.PI * r * _wwThick(r)[0]; return sum; }

// How light what stands of `kind` is this month, over the square it is on.
function wildTone(kind, month) {
  const snow = seasonSnow(month), turned = (!snow && (GROUND_TINT[kind] || {})[seasonGround(month)]) || [1, 1, 1];
  return (snow ? TUFTS[kind].cured : TUFTS[kind].light).map((v, i) => v * turned[i]);
}

function buildWildSward(group, sc) {
  const kind = openGround(sc);
  if (!kind || !TUFTS[kind] || kind === 'quiet_lawn' || typeof uprightMat !== 'function') return 0;
  const of = tuftsOf(kind, sc.month), snow = seasonSnow(sc.month), share = Math.min(1, WILD.most[QUALITY] / (_wwArea() * TUFTS[kind].per));
  const { cards, count } = lieKept(['wild', of, QUALITY, snow, JSON.stringify(_wwLows(sc).map((v) => v.map((q) => Math.round(q * 100))))].join('|'), () => { const tufts = wildTufts(sc, kind, share, snow); return { cards: tuftCards(tufts, GROUND_OF[of], sc.terrain || null), count: tufts.length }; });
  const mat = count && uprightMat(of, kind, wildTone(kind, sc.month), false);
  if (!mat) return 0;
  const mesh = new THREE.Mesh(cards.clone(), mat);
  mesh.name = 'tufts:' + kind; mesh.receiveShadow = true; mesh.renderOrder = 1; mesh.userData.count = count;
  group.add(mesh);
  return count;
}

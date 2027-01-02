// html/scene3d/02d-kinds.js — what each drawn kind adds at its outline (V3.73,
// F280's third increment).
//
// src/scene_kinds.py and src/scene_site.py decide; this chunk only draws, after
// 02c-site.js, whose surfaces, ribbons and boxes it uses (02c-site.js was at
// 507 of its 520 lines). V3.72 drew the Yard palette's kinds plainly; here:
//
//   * a look per chosen surface (the owner's Q6): flagstone, pavers, gravel,
//     wood chips, stepping stones, concrete, and a deck's boards. Texture,
//     never geometry (V2.29), each painted by sitePattern;
//   * a raised bed's soil is what stands in it stands on: siteRiseAt, which
//     terrainHeightAt (02-plants.js) adds to the bare ground, so plants,
//     flowers, fruit, animals and the walker are lifted and nothing else;
//   * a pond's shore, a rain garden's and a swale's floor, a rock garden's
//     rocks (kindExtrasSteps), and a board or chain link fence (buildFenceKind).
//
// Every size is one stated estimate in Python, and no depth is said of any water
// (P9). Since V5.12 (F431) a rain garden and a swale lie lower than what is round
// them, a rock garden a little higher (02n-lie.js), and a deck is one step up.

Object.assign(SURFACE_LOOK, {
  flagstone:       { rank: 5, tile: 2.0, base: '#8a857a', hard: true, pattern: 'flags',
                     stones: ['#b9ab93', '#a79f8e', '#c4b8a0', '#9d9585'] },
  pavers:          { rank: 5, tile: 1.2, base: '#6f665e', hard: true, pattern: 'bond',
                     stones: ['#a3958a', '#978a7f', '#ab9e92'] },
  // V4.28: crushed stone in tan, its stones drawn one by one. The pale grey it
  // was read as concrete from across a yard (the owner: "gravel not concrete").
  gravel:          { rank: 5, tile: 1.2, base: '#9d8e72', hard: true, pattern: 'grit',
                     stones: ['#cbbd9f', '#b3a385', '#9a8a6e', '#d9cdb3', '#857660', '#bfae8e'],
                     blobs: [[18, 10, 26, ['128,114,92', '184,170,142'], 0.22, 0.32]] },
  wood_chips:      { rank: 5, tile: 2.0, base: '#94714f', soft: true,
                     blobs: [[30, 6, 14, ['150,112,76', '178,140,100'], 0.2, 0.3]],
                     specks: [900, 'rgba(70,48,30,0.5)', 0.8, 2.2] },
  stepping_stones: { rank: 5, tile: 1.6, base: '#7c9c62', hard: true, pattern: 'stones',
                     stones: ['#aaa498', '#b8b0a1'],
                     blobs: [[30, 10, 24, ['134,164,104', '108,142,88'], 0.14, 0.22]] },
  concrete:        { rank: 6, tile: 3.0, base: '#c3c1ba', hard: true, joints: 2,
                     specks: [500, 'rgba(140,138,130,0.35)', 0.4, 1.0] },
  // V5.37: a driveway of it; and one of gravel in winter, when a path of it is left under the snow (layAs).
  asphalt:         { rank: 6, tile: 4.0, base: '#9b9b97', hard: true,
                     specks: [500, 'rgba(96,96,92,0.45)', 0.4, 1.0] },
  gravel_drive:    { rank: 5, tile: 1.2, base: '#9d8e72', hard: true },
  // Not a kind's own look: a pond's shore and a wet kind's floor.
  shore:           { rank: 5, tile: 1.0, base: '#968e82', hard: true, pattern: 'pebbles',
                     stones: ['#b3aa9c', '#857d72', '#a49b8d', '#c2baad'] },
  rain_floor:      { rank: 4, tile: 2.0, base: '#4a4834', soft: true,
                     blobs: [[26, 8, 20, ['70,72,48', '58,60,42'], 0.2, 0.3]],
                     specks: [300, 'rgba(110,130,80,0.45)', 0.5, 1.2] },
  // V5.12 (F431): a swale is mown like the lawn it is dug in, with stones where the water runs.
  swale:           Object.assign({}, SURFACE_LOOK.lawn, { rank: 3 }),
  river:           { rank: 4, tile: 1.0, base: '#8f877b', hard: true, pattern: 'pebbles',
                     stones: ['#b3aa9c', '#857d72', '#a49b8d', '#c2baad', '#7b7975'] },
});

// ── the painters ────────────────────────────────────────────────────────────

function _pick(rng, list) { return list[Math.floor(rng() * list.length) % list.length]; }

// Draw `paint(ox, oy)` at each of the nine offsets, so a shape crossing the
// tile's edge wraps onto the opposite one.
function _wrapped(s, paint) {
  for (const ox of [-s, 0, s]) for (const oy of [-s, 0, s]) paint(ox, oy);
}

function sitePattern(g, look, s, rng) {
  const stones = look.stones || ['#999'];
  if (look.pattern === 'flags') {
    // Irregular stones: a jittered 4 x 4 lattice on a torus, each cell drawn
    // a little smaller than itself so the mortar shows between.
    const n = 4, c = s / n, k = [];
    for (let i = 0; i < n; i++) {
      k.push([]);
      for (let j = 0; j < n; j++)
        k[i].push([(rng() - 0.5) * c * 0.5, (rng() - 0.5) * c * 0.5]);
    }
    const at = (i, j) => [i * c + k[i % n][j % n][0], j * c + k[i % n][j % n][1]];
    for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
      const q = [at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)];
      const mx = q.reduce((a, p) => a + p[0], 0) / 4, my = q.reduce((a, p) => a + p[1], 0) / 4;
      g.fillStyle = _pick(rng, stones);
      _wrapped(s, (ox, oy) => {
        g.beginPath();
        q.forEach(([x, y], v) => {
          const px = mx + (x - mx) * 0.9 + ox, py = my + (y - my) * 0.9 + oy;
          if (v) g.lineTo(px, py); else g.moveTo(px, py);
        });
        g.closePath(); g.fill();
      });
    }
  } else if (look.pattern === 'bond') {
    // Pavers in a running bond: each row half a paver along from the last.
    const rows = 8, per = 4, h = s / rows, w = s / per;
    for (let r = 0; r < rows; r++)
      for (let b = -1; b <= per; b++) {
        g.fillStyle = _pick(rng, stones);
        g.fillRect(b * w + (r % 2) * w / 2 + 1.5, r * h + 1.5, w - 3, h - 3);
      }
  } else if (look.pattern === 'boards') {
    // A deck's boards, one way, each a little different, with a butt joint.
    const n = 8, w = s / n;
    for (let b = 0; b < n; b++) {
      const v = Math.round((rng() - 0.5) * 24);
      g.fillStyle = 'rgba(' + (150 + v) + ',' + (118 + v) + ',' + (88 + v) + ',0.55)';
      g.fillRect(b * w + 1, 0, w - 2, s);
      g.fillStyle = 'rgba(70,52,36,0.8)';
      g.fillRect(b * w, 0, 1.5, s);
      g.fillRect(b * w, rng() * s, w, 1.5);
    }
  } else if (look.pattern === 'stones') {
    // Stepping stones in the lawn: two to a tile, offset.
    for (const [fx, fy] of [[0.27, 0.3], [0.73, 0.78]]) {
      g.fillStyle = _pick(rng, stones);
      g.beginPath();
      g.ellipse(fx * s, fy * s, s * 0.19, s * 0.14, rng() * Math.PI, 0, Math.PI * 2);
      g.fill();
      g.strokeStyle = 'rgba(80,78,70,0.6)'; g.lineWidth = 2; g.stroke();
    }
  } else if (look.pattern === 'grit') {
    // Crushed stone: small five-sided stones, each with a shadow to one side,
    // wrapped only where one crosses the tile's edge.
    for (let i = 0; i < 1500; i++) {
      const x = rng() * s, y = rng() * s, r = 1.2 + rng() * 2.4, a0 = rng() * Math.PI * 2;
      const q = [];
      for (let v = 0; v < 5; v++) {
        const a = a0 + v * Math.PI * 0.4, rr = r * (0.7 + rng() * 0.5);
        q.push([Math.cos(a) * rr, Math.sin(a) * rr]);
      }
      const col = _pick(rng, stones), m = r * 1.3 + 1;
      for (const ox of [-s, 0, s]) for (const oy of [-s, 0, s]) {
        if ((ox && (x + ox < -m || x + ox > s + m)) || (oy && (y + oy < -m || y + oy > s + m))) continue;
        for (const [d, fill] of [[0.9, 'rgba(58,50,38,0.38)'], [0, col]]) {
          g.fillStyle = fill; g.beginPath();
          q.forEach(([px, py], v) => {
            if (v) g.lineTo(x + px + d + ox, y + py + d + oy); else g.moveTo(x + px + d + ox, y + py + d + oy);
          });
          g.closePath(); g.fill();
        }
      }
    }
  } else if (look.pattern === 'pebbles') {
    for (let i = 0; i < 260; i++) {
      const x = rng() * s, y = rng() * s, r = 3 + rng() * 6;
      g.fillStyle = _pick(rng, stones);
      _wrapped(s, (ox, oy) => {
        g.beginPath(); g.arc(x + ox, y + oy, r, 0, Math.PI * 2); g.fill();
      });
    }
  }
}

// ── a pond's water, and a raised bed's soil ─────────────────────────────────────────────────────

let SITE_RISES = [], SITE_WATERS = [];

function setSiteRises(surfaces, sc) {
  SITE_RISES = sc && typeof shelterFloors === 'function' ? shelterFloors(sc) : [];          // (02y-shelter.js, V5.21)
  SITE_WATERS = (surfaces || []).filter((s) => s.kind === 'water' && s.ring && s.ring.length >= 3);
  for (const s of surfaces || []) {
    if (!(s.lift_m > 0) || !s.ring || s.ring.length < 3) continue;
    const xs = s.ring.map(p => p[0]), ys = s.ring.map(p => p[1]);
    // On its soil's own sheet, which hides what is lower (_surfaceMesh).
    const look = SURFACE_LOOK[s.kind] || SURFACE_LOOK.custom;
    const rise = { ring: s.ring, lift: s.lift_m + _SITE_LIFT_M * (look.rank + 1), x0: Math.min(...xs),
                   x1: Math.max(...xs), y0: Math.min(...ys), y1: Math.max(...ys) };
    // A deck goes over what was dug under it, so there it stands the higher (V5.21).
    if (s.edge === 'boards' && typeof liesOn === 'function') { const on = liesOn(s), t = (sc || {}).terrain || null; rise.over = (x, y) => on(x, y, t) - groundHeightAt(x, y, t); rise.deck = !!s.level; }      // (`deck`: 02ya-deck.js, V5.42)
    SITE_RISES.push(rise);
  }
}

function _inRing(x, y, ring) {
  let hit = false;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const [xi, yi] = ring[i], [xj, yj] = ring[j];
    if ((yi > y) !== (yj > y) && x < xi + (y - yi) * (xj - xi) / (yj - yi)) hit = !hit;
  }
  return hit;
}
// (x, y) -> those of `list` whose box, `[x0, y0, x1, y1]` by `boxOf`, reaches the metre that place is in: worked out once
// for each metre somebody asks about. A park has two hundred areas, and every length of grass asked all of them (V5.12).
function byMetre(list, boxOf) {
  const boxes = list.map(boxOf), kept = new Map();
  return (x, y) => {
    const i = Math.floor(x), j = Math.floor(y), key = i * 65536 + j; let some = kept.get(key);
    if (!some) kept.set(key, some = list.filter((_, n) => { const b = boxes[n]; return b[0] <= i + 1 && b[2] >= i && b[1] <= j + 1 && b[3] >= j; }));
    return some;
  };
}
// (x, y) -> whether it is in `ring`: _inRing's own answer, asked only of the stretches a line due east from that metre crosses.
function inRingOf(ring) {
  const kept = new Map();
  return (x, y) => {
    const i = Math.floor(x), j = Math.floor(y), key = i * 65536 + j; let some = kept.get(key), hit = false;
    if (!some) { some = []; for (let q = 0, p = ring.length - 1; q < ring.length; p = q++) { const [xi, yi] = ring[q], [xj, yj] = ring[p]; if (Math.max(xi, xj) > i - 1e-6 && Math.max(yi, yj) >= j - 1e-6 && Math.min(yi, yj) <= j + 1 + 1e-6) some.push([xi, yi, xj, yj]); } kept.set(key, some); }
    for (const [xi, yi, xj, yj] of some) if ((yi > y) !== (yj > y) && x < xi + (y - yi) * (xj - xi) / (yj - yi)) hit = !hit;
    return hit;
  };
}

// How far a raised bed's soil stands over the ground at (x, y), or a floor: 0 elsewhere. `outside`: what the floor itself
// stands on.
function siteRiseAt(x, y, outside) {
  let lift = 0;
  for (const r of SITE_RISES)
    if (x >= r.x0 && x <= r.x1 && y >= r.y0 && y <= r.y1 && !(outside && r.floor) && _inRing(x, y, r.ring))
      lift = Math.max(lift, r.floor ? r.floor(x, y) : r.over ? r.lift + r.over(x, y) : r.lift);
  return lift;
}

// The drawn pond (x, y) is in, or null; and whether what reaches `room` metres
// each way from there lies all on its water: a pad does not lie on the stones
// round it (23-pond.js), and they cover half their width of its edge.
function siteWaterOf(x, y) { return SITE_WATERS.find((s) => _inRing(x, y, s.ring)) || null; }
function siteAfloat(x, y, room, pond) {
  const d = room + (pond.shore_m || 0) / 2;
  return _inRing(x - d, y, pond.ring) && _inRing(x + d, y, pond.ring)
      && _inRing(x, y - d, pond.ring) && _inRing(x, y + d, pond.ring);
}

// ── where a seedling may stand (V5.25, F556) ────────────────────────────────

// What spreads comes up round itself (spreadPlacements, 04-quality.js), and for years it
// did so on the front walk as well. A place is asked for first: not one that is walked on,
// under water or in a building, nor past the outline, where nobody has recorded what grows;
// and in a lawn, which is mown, only beside a parent that stands in it.
// `SEEDBED(p)` -> (x, y) -> whether one of p's may stand there.
let SEEDBED = null;
const _seedMown = (kind) => /lawn$/.test(kind || '');
const _seedNever = (kind) => kind === 'water' || kind === 'wood_chips' || (kind !== 'rock' && !!(SURFACE_LOOK[kind] || {}).hard);
function setSeedbed(sc) {
  const make = () => {
    const lies = _gdLies(sc), inside = sc.boundary && sc.boundary.length > 2 ? inRingOf(sc.boundary) : null;
    const over = (x, y) => (b) => x >= b.x0 && x <= b.x1 && y >= b.y0 && y <= b.y1 && b.in(x, y);
    const kindAt = (x, y) => (lies.tops(x, y).find(over(x, y)) || { kind: lies.open }).kind;       // (a swale is as mown as what it is dug in)
    return (p) => {
      const mown = _seedMown(kindAt(p.x, p.y)), out = !inside || !inside(p.x, p.y);
      return (x, y) => {
        if ((!out && !inside(x, y)) || lies.roofs(x, y).some(over(x, y))) return false;
        const kind = kindAt(x, y);
        return !_seedNever(kind) && (mown || !_seedMown(kind));
      };
    };
  };
  SEEDBED = typeof lieKept === 'function' && SITE_SHAPES.made ? lieKept('seedbed' + JSON.stringify(sc.boundary || 0), make) : make();
}

// ── shores, floors and rocks ────────────────────────────────────────────────

function _rock(x, y, r, terrain) {
  const rng = mulberry32((Math.round(x * 100) * 7919) ^ Math.round(y * 100));
  const geo = new THREE.DodecahedronGeometry(r, 0);
  geo.scale(1 + (rng() - 0.5) * 0.3, 0.55 + rng() * 0.2, 1 + (rng() - 0.5) * 0.3);
  geo.rotateY(rng() * Math.PI * 2);
  geo.translate(x, groundHeightAt(x, y, terrain) + r * 0.2, -y);   // bedded in
  return geo;
}

function* kindExtrasSteps(group, sc) {
  const t = sc.terrain || null, m = sc.month, rocks = [], lies = typeof buildDamp === 'function' && QUALITY > 0;
  for (const s of sc.surfaces || []) {
    if (s.shore_m && !buried(sc, s) && s.ring && s.ring.length >= 3 && !(typeof buildShore === 'function' && buildShore(group, s, t, m)))      // V4.83
      for (const ring of _ribbonRings(s.ring.concat([s.ring[0]]), s.shore_m))
        _surfaceMesh(group, ring, 'shore', siteMat('shore', m), t, 'shore');
    if (s.floor && !(lies && buildDamp(group, s, t, m)))
      _surfaceMesh(group, s.floor, 'rain_floor', siteMat('rain_floor', m), t, 'floor');
    if (s.edge === 'boards' && s.lift_m > 0 && s.ring && s.ring.length >= 3 && typeof deckEdge === 'function') _deckBoards(group, s, t, m);      // V5.12
    rocks.push(...(s.rocks || []));
  }
  _mulchRings(group, sc.mulch_rings, t, m);       // V3.76
  if (typeof buildScorch === 'function') buildScorch(group, sc);     // V5.12, 02n-lie.js
  yield;
  if (typeof buildTufts === 'function') buildTufts(group, sc);       // V5.12, 02p-tufts.js
  if (typeof buildWildSward === 'function') buildWildSward(group, sc);       // V5.14, 02w-wildwalk.js
  if (typeof buildHorizon === 'function') buildHorizon(group, sc);          // and what is past it, 02x-horizon.js
  yield;
  if (typeof buildBlades === 'function') buildBlades(group, sc);     // V5.12, 02r-blades.js
  yield;
  if (typeof buildLoose === 'function') buildLoose(group, sc);       // V5.12, 02s-loose.js
  yield;
  for (const ln of sc.lines || [])
    if (ln.kind === 'strip' && ln.floor_m && !(group.userData.dug && group.userData.dug.has(ln)))
      for (const ring of _ribbonRings(ln.points || [], ln.floor_m))
        _surfaceMesh(group, ring, ln.look === 'swale' ? 'river' : 'rain_floor', siteMat(ln.look === 'swale' ? 'river' : 'rain_floor', m), t, 'floor');
  const edge = typeof edgeStones === 'function' ? edgeStones(sc) : [];
  const laid = typeof rocksLaid === 'function' ? rocksLaid(group, rocks.concat(edge), t) : null;           // V5.12, 02m-things.js
  if (laid && !rocks.length) laid.name = 'stones';
  if (!rocks.length) return;
  const geos = laid ? null : rocks.map(([x, y, r]) => _rock(x, y, r, t));
  const mesh = laid || new THREE.Mesh(geos.length === 1 ? geos[0] : mergeGeometries(geos, false),
    new THREE.MeshStandardMaterial({ color: seasonSnow(m) ? 0xd8dbe0 : 0x6f6a62,
                                     roughness: 0.95, flatShading: true }));
  mesh.name = 'rocks';
  mesh.userData.count = rocks.length;
  if (laid) return;
  mesh.castShadow = mesh.receiveShadow = true;
  group.add(mesh);
}
function _deckBoards(group, s, terrain, month) {
  if (s.level) deckDark(group, s, terrain, month);
  const { geos, mat } = s.level ? deckBuilt(s, terrain, seasonSnow(month)) : s.spans ? bridgeEdge(s, terrain, seasonSnow(month)) : deckEdge(s.ring, s.lift_m, terrain, seasonSnow(month), liesOn(s));
  if (!geos.length) return;
  const mesh = new THREE.Mesh(geos.length === 1 ? geos[0] : mergeGeometries(geos, false), mat || new THREE.MeshStandardMaterial({ color: 0x8a6a4c, roughness: 1 }));
  mesh.name = 'deck_edge'; mesh.castShadow = mesh.receiveShadow = true;
  group.add(mesh);
}

// ── fences by kind ──────────────────────────────────────────────────────────

const _FENCE_KIND = {
  board:      { post: 0.1, colour: 0x8c7356, panel: 0x977c5e, see: 1 },
  chain_link: { post: 0.05, colour: 0x9aa0a4, panel: 0x9aa0a4, see: 0.3 },
};

// A board fence (posts and a closed panel) or a chain link fence (thin posts,
// a top rail and a see-through mesh). A rail fence, and a fence of no kind,
// stay 02c-site.js's posts and three rails: returns false for those.
function buildFenceKind(group, ln, terrain, month) {
  const k = _FENCE_KIND[ln.fence_kind];
  const pts = ln.points || [];
  if (!k || pts.length < 2) return false;
  const h = ln.height_m || 1.2, frame = [], panel = [], snow = seasonSnow(month);
  const posts = _stops(pts, 2.4);
  // Boards that are boards, and a mesh that is wire (V4.82, 02i-uprights.js).
  const real = typeof uprightMat === 'function' && QUALITY > 0, wood = real && k.see === 1 ? uprightMat('boards', 'boards', UP_WOOD.panel, snow) : null, wire = real && k.see < 1;
  for (const [x, y] of posts) {
    const r = k.post / 2;
    frame.push(wood ? uprightBox(x - r, y, x + r, y, terrain, 0, h + 0.05, k.post, true, x + y)
      : wire ? uprightPole([x, groundHeightAt(x, y, terrain), -y], [x, groundHeightAt(x, y, terrain) + h + 0.05, -y], r)
        : _boxBetween(x - r, y, x + r, y, terrain, 0, h + 0.05, k.post));
  }
  for (let i = 0; i + 1 < posts.length; i++) {
    const [ax, ay] = posts[i], [bx, by] = posts[i + 1], up = (x, y) => [x, groundHeightAt(x, y, terrain) + h - 0.02, -y];
    if (k.see < 1) frame.push(wire ? uprightPole(up(ax, ay), up(bx, by), 0.02) : _boxBetween(ax, ay, bx, by, terrain, h - 0.04, 0.04, 0.04));
    panel.push(wood ? uprightBox(ax, ay, bx, by, terrain, 0.04, h - 0.08, 0.03, true, i * 2.4) : _boxBetween(ax, ay, bx, by, terrain, 0.04, h - 0.08, k.see < 1 ? 0.01 : 0.03));
    if (wire) uprightWire(panel[i], Math.hypot(bx - ax, by - ay), h - 0.08);
  }
  const add = (geos, mat, name) => {
    const mesh = new THREE.Mesh(geos.length === 1 ? geos[0] : mergeGeometries(geos, false), mat);
    mesh.name = name;
    mesh.castShadow = k.see === 1;
    mesh.receiveShadow = true;
    group.add(mesh);
  };
  add(frame, wood ? uprightMat('boards', 'boards', UP_WOOD.post, snow) : new THREE.MeshStandardMaterial({ color: k.colour, roughness: wire ? 0.55 : 0.9, metalness: wire ? 0.5 : 0 }),
      'fences:' + ln.fence_kind);
  add(panel, wood || (wire ? wireMat(k.panel) : new THREE.MeshStandardMaterial({ color: k.panel, roughness: 0.9,
      transparent: k.see < 1, opacity: k.see, depthWrite: k.see === 1 })),
      'fence-panels:' + ln.fence_kind);
  return true;
}

// ── an existing hedge's green (V3.75) ───────────────────────────────────────
// By what it is (src/yard_kinds.py's HEDGE_KINDS): bare and twiggy with its
// leaves down, except the cedar, which keeps them.
const HEDGE_LOOK = {
  cotoneaster: { green: 0x3f6b3c }, caragana: { green: 0x7b9446 },
  lilac: { green: 0x5c8048 }, cedar: { green: 0x35593f, evergreen: true },
  other: { green: 0x58794a },
};
function hedgeColour(key, month) {
  const look = HEDGE_LOOK[key] || HEDGE_LOOK.other;
  return (!look.evergreen && seasonLeavesDown(month)) ? 0x6f6a55 : look.green;
}

// ── a door, a downspout, a spigot on a building's wall (V3.76) ──────────────
// Python stands each one out from the wall by half its doorstep, splash block
// or reach (src/wall_objects.py) and says which way is out (facing_deg); this
// stands it against the wall. No models: a plain panel, a pipe, a tap.
const _WALL_OBJ = { door: 0x6b5443, downspout: 0xa9b0b4, spigot: 0x8f969b };
function buildWallObject(group, s, month) {
  const colour = _WALL_OBJ[s.struct_id];
  if (colour === undefined) return false;
  const f = ((s.facing_deg != null ? s.facing_deg : 0) * Math.PI) / 180;
  const ox = Math.sin(f), oy = Math.cos(f);              // out of the building
  const back = (s.width_m || 0.3) / 2;                   // to the wall face
  const wx = s.x - ox * back, wy = s.y - oy * back;
  const g0 = groundHeightAt(wx, wy, lastTerrain);
  const parts = [], mat = new THREE.MeshStandardMaterial({ color: colour, roughness: 0.8 });
  const box = (w, h, d, up, out) => {
    const b = new THREE.BoxGeometry(w, h, d);
    b.translate(0, up + h / 2, out);
    parts.push(b);
  };
  if (s.struct_id === 'door') {
    box(s.size_m || 0.9, 2.05, 0.06, 0, 0.04);                       // the door
    box((s.size_m || 0.9) + 0.2, 0.15, 0.06, 2.05, 0.04);            // its head
    box((s.size_m || 0.9) + 0.3, 0.18, 0.9, 0, 0.45);                // the step
  } else if (s.struct_id === 'downspout') {
    // Up to the eavestrough over this wall (V4.15, 02c-site.js's _EAVES), its
    // top bent out under the overhang to meet it; on a wall with none, to
    // three quarters of the building's height, as before.
    const eave = _eaveOver(wx, wy);
    const top = eave ? Math.max(1.0, eave.h - g0 - 0.2)
                     : Math.max(2.4, (s.wall_h_m || 3) * 0.75);
    box(0.08, top - 0.15, 0.08, 0.15, 0.08);                         // the pipe
    if (eave) box(0.08, 0.08, eave.d, top - 0.08, eave.d / 2);       // to the trough
    if (eave) box(0.08, 0.2, 0.08, top - 0.08, eave.d);              // into it
    box(0.08, 0.08, 0.35, 0.12, 0.25);                               // the elbow
    box(0.3, 0.05, 0.6, 0, 0.35);                                    // splash block
  } else {
    box(0.06, 0.06, 0.12, 0.5, 0.06);                                // the tap
    box(0.04, 0.12, 0.04, 0.44, 0.1);                                // its spout
  }
  const geo = mergeGeometries(parts, false);
  geo.rotateY(Math.atan2(ox, -oy));                     // local +z, out
  const mesh = new THREE.Mesh(geo, mat);
  mesh.position.set(wx, g0, -wy);
  mesh.castShadow = mesh.receiveShadow = true;
  mesh.name = 'wall:' + s.struct_id;
  mesh.userData.structId = s.struct_id;
  group.add(mesh);
  return true;
}

// The eave line a downspout at the wall point (wx, wy) climbs to: the nearest
// within a metre and a half that runs past it, {h, d} with d how far out from
// the wall it is; null when none (a flat roof, a drawn box).
function _eaveOver(wx, wy) {
  let best = null;
  for (const e of (typeof _EAVES !== 'undefined' ? _EAVES : [])) {
    const dx = e.bx - e.ax, dy = e.by - e.ay, len = Math.hypot(dx, dy) || 1;
    const t = ((wx - e.ax) * dx + (wy - e.ay) * dy) / len;
    if (t < -0.1 || t > len + 0.1) continue;
    const d = Math.abs((wx - e.ax) * dy - (wy - e.ay) * dx) / len;
    if (d < 1.5 && (!best || d < best.d)) best = { h: e.h, d };
  }
  return best;
}

// ── a ring of mulch under a plant (V3.76, src/mulch_rings.py) ───────────────
// One draped disc a ring, all in one mesh in the mulch's own look, a little
// over the lawn and under a bed.
function _mulchRings(group, rings, terrain, month) {
  if (!rings || !rings.length) return;
  const look = SURFACE_LOOK.mulch, geos = [];
  for (const [x, y, r] of rings) {
    const ring = [];
    for (let i = 0; i < 16; i++) {
      const a = 2 * Math.PI * i / 16;
      ring.push([x + r * Math.cos(a), y + r * Math.sin(a)]);
    }
    geos.push(drapedShape(ring, terrain, _SITE_LIFT_M * (look.rank + 1), look.tile));
  }
  const mesh = new THREE.Mesh(geos.length === 1 ? geos[0] : mergeGeometries(geos, false),
                              siteMat('mulch', month));
  mesh.name = 'mulch-rings';
  mesh.renderOrder = SITE_ORDER + look.rank - 0.5;
  mesh.userData.count = rings.length;
  mesh.receiveShadow = true;
  group.add(mesh);
}

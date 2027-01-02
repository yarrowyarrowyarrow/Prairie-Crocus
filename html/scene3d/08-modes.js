// Part of the Prairie Crocus 3D viewer, split out of the former
// single html/scene3d.html <script> (V2.24). Loaded as an ordered
// CLASSIC script by the bootstrap in scene3d.html — it shares the
// global scope with its siblings (THREE/OrbitControls/mergeGeometries
// are globals set by the bootstrap), so load ORDER is dependency
// order. Do not add ES `import`/`export` here.

// ── Third-person "Walk the garden" (V2.12) ───────────────────────────────────
// A walking human avatar with a follow camera, strolling among the wildlife.
// Parallel to bee mode; when off, OrbitControls owns the camera as before.
let walkMode = false;
let walkAvatar = null;
let walkYaw = 0, walkPitch = 0.22;       // camera orbit around the walker
let walkFacing = 0;                       // avatar heading (eased toward motion)
const walkKeys = new Set();
let walkDragging = false, walkLastX = 0, walkLastY = 0;
let walkPrevT = 0, walkStride = 0;
let walkObstacles = [];                    // {x, z, r} trunks, {ring} building walls, {seg, r} lines
// How far behind the walker the camera follows. The wheel moves it (V3.38,
// F255): walk mode turns OrbitControls off, which is what owned the wheel,
// and this was a constant, so the owner's "use the scroll wheel to zoom out
// or in" did nothing while walking.
const _WALK_DIST_MIN = 2, _WALK_DIST_MAX = 30;
let _walkDist = 6.5;
const _WALKER_R = 0.35;                     // the walker's body radius

// Solid things the walker shouldn't pass through: tree/tall-shrub trunks and
// building footprints (as bounding circles). Rebuilt on scene push while walking
// so it tracks growth/season. You can still stroll *under* a canopy — only the
// trunk blocks — so the garden stays explorable.
function buildWalkObstacles() {
  walkObstacles = [];
  const sc = lastSceneObj;
  if (!sc) return;
  for (const p of (sc.plants || []).filter(takesRoom)) {
    const h = p.height_m || 0;
    if (p.plant_type === 'tree') walkObstacles.push({ x: p.x, z: -p.y, r: 0.45 });
    else if (p.plant_type === 'shrub' && h > 1.2) walkObstacles.push({ x: p.x, z: -p.y, r: 0.4 });
  }
  // A building stops him at its walls (V3.43). It was a circle reaching 90% of
  // the way to its farthest corner: a 10.8 x 12 m house on a 15 m lot closed
  // both side yards, and there was no way from the front yard to the back. A
  // drawn tree canopy is not a wall: he walks under it, as under any crown.
  for (const b of sc.buildings || []) {
    const ring = b.ring || [];
    if (ring.length >= 3 && b.kind !== 'canopy' && !(b.part === 'porch' && b.own !== false))      // (up onto your own porch: 02qa-doors.js)
      walkObstacles.push({ ring: ring.map((pt) => [pt[0], -pt[1]]) });
  }
  // A fence, a wall or a hedge stops him too (V3.99, F310): he walked through
  // the review lot's back fence and its hedge. Each run of a line is a
  // segment as wide as it is drawn. A swale's strip lies on the ground and a
  // raised bed's frame is stepped over onto its soil, so neither is one.
  for (const ln of sc.lines || []) {
    if (!_WALK_LINES.has(ln.kind) || !((ln.height_m || 0) >= _WALK_LINE_MIN_M)) continue;
    const r = Math.max(0.05, (ln.width_m || 0.1) / 2), pts = ln.points || [];
    for (let i = 1; i < pts.length; i++)
      walkObstacles.push({ seg: [pts[i - 1][0], -pts[i - 1][1], pts[i][0], -pts[i][1]], r, fence: ln.kind === 'fence' });
  }
  // Nor does he walk through what stands in a yard (V4.98): he waded across the fire pit.
  for (const s of sc.structures || []) {
    const wide = !s.on_wall && _WALK_THINGS[s.struct_id];
    if (wide) walkObstacles.push({ x: s.x, z: -s.y, r: wide * (s.size_m || 1) });
  }
  if (typeof benchWalls === 'function') walkObstacles.push(...benchWalls());          // V4.98, 20d-bench.js
  if (typeof shelterWalls === 'function') walkObstacles.push(...shelterWalls(sc));    // V5.21, 02y-shelter.js
}
// How far each reaches from its middle, over the size the map gives it, as it is drawn (V4.98). The things of
// src/yard_kinds.py that nothing is planted in; a bench is its own chunk's. tests/test_walk_walls.py holds the list to it.
const _WALK_THINGS = { bee_hotel: 0.4, native_bee_log: 0.35, snag: 0.25, brush_pile: 0.4, compost_bin: 0.5, rain_barrel: 0.45, fire_pit: 0.28 };
const _WALK_LINES = new Set(['fence', 'wall', 'hedge']);
const _WALK_LINE_MIN_M = 0.4;

// The stage the walker and the flyer keep to (V3.99, F310): the scene's
// bounds (floored at ±25 m) and a margin. Past its edge a spring draws them
// back, so a held key slows to a stop a step or so past it rather than at a
// wall; before, the walker had a hard clamp 20 m out and the flyer nothing.
// `p` is a THREE.Vector3 in the viewer's axes, changed in place.
const _STAGE_PAD_M = 8, _STAGE_PULL = 8;
function keepOnStage(p, dt) {
  if (!lastBounds) return;
  const b = lastBounds, k = 1 - Math.exp(-_STAGE_PULL * dt);
  const lo = [b.min_x - _STAGE_PAD_M, -b.max_y - _STAGE_PAD_M];
  const hi = [b.max_x + _STAGE_PAD_M, -b.min_y + _STAGE_PAD_M];
  if (p.x < lo[0]) p.x += (lo[0] - p.x) * k; else if (p.x > hi[0]) p.x -= (p.x - hi[0]) * k;
  if (p.z < lo[1]) p.z += (lo[1] - p.z) * k; else if (p.z > hi[1]) p.z -= (p.z - hi[1]) * k;
}
// How high the flyer may go: the tallest thing on the stage and 25 m more.
let _ceilingFor = null, _ceilingM = 40;
function stageCeiling() {
  const sc = lastSceneObj;
  if (sc && sc !== _ceilingFor) {
    _ceilingFor = sc;
    let top = 0;
    for (const p of (sc.plants || []).filter(takesRoom)) top = Math.max(top, p.height_m || 0);
    for (const b of sc.buildings || []) top = Math.max(top, b.height_m || 0);
    _ceilingM = top + 25;
  }
  return _ceilingM;
}
// The nearest point on a ring's edge to (x, z), how far it is, and whether
// (x, z) is inside the ring.
function ringNearest(ring, x, z) {
  let best = null, inside = false;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const [ax, az] = ring[j], [bx, bz] = ring[i];
    if ((az > z) !== (bz > z) && x < (bx - ax) * (z - az) / (bz - az) + ax) inside = !inside;
    const ex = bx - ax, ez = bz - az;
    const t = Math.max(0, Math.min(1, ((x - ax) * ex + (z - az) * ez) / (ex * ex + ez * ez || 1)));
    const qx = ax + ex * t, qz = az + ez * t, d = Math.hypot(x - qx, z - qz);
    if (!best || d < best.d) best = { x: qx, z: qz, d };
  }
  return { x: best.x, z: best.z, d: best.d, inside };
}
// ── Solid things, for the animals too (V2.46) ────────────────────────────────
//
// Author's report: *"The guy doesn't go through trees or buildings now but the
// creatures still do."* Exactly right — `walkObstacles` was built for the
// walker, built ONLY while walking, and never consulted by `animateWildlife`,
// so every bird crossed the yard straight through the house.
//
// Two things a flying animal needs that a walker does not:
//
//   · **A height.** A bird flying over the roof is not colliding with it, and a
//     bee at 3 m clears the fence. A walker is always at ground level, so
//     `walkObstacles` never needed one; a critter list without one would bounce
//     swifts off buildings they are legitimately above.
//   · **An exemption for the thing it is heading for.** A chickadee's whole
//     route is *perch in that tree*. Blanket collision would push it out of
//     every tree it was sent to and leave it circling the trunk forever, which
//     is a worse bug than the one being fixed.
//
// Trees block at the TRUNK, not the canopy — a bird lands in foliage, it does
// not bounce off it — which is the same call `buildWalkObstacles` makes and for
// the same reason.
let critterObstacles = [];              // {x, z, r, top}, and of a house its walls: {ring, …}, r to its farthest corner

function buildCritterObstacles() {
  critterObstacles = [];
  const sc = lastSceneObj;
  if (!sc) return;
  for (const p of sc.plants || []) {
    const h = p.height_m || 0, tree = p.plant_type === 'tree';
    if ((!tree && (p.plant_type !== 'shrub' || h <= 1.2)) || !standing(p)) continue;
    critterObstacles.push({ x: p.x, z: -p.y, r: tree ? 0.32 : 0.3, top: terrainHeightAt(p.x, p.y, lastTerrain) + Math.max(1, h) });
  }
  for (const b of typeof wholeHouses === 'function' ? wholeHouses(sc) : sc.buildings || []) {
    const ring = b.ring || [];
    if (ring.length < 3) continue;
    let cx = 0, cy = 0;
    for (const pt of ring) { cx += pt[0]; cy += pt[1]; }
    cx /= ring.length; cy /= ring.length;
    let r = 0;
    for (const pt of ring) r = Math.max(r, Math.hypot(pt[0] - cx, pt[1] - cy));
    // Nothing flies through a house: it is its walls (V5.30; 18b-ways.js says how they find the way past
    // it, and why it is no circle any more). A crown that was drawn as a building is a tree.
    const top = terrainHeightAt(cx, cy, lastTerrain) + (b.height_m || 4);
    critterObstacles.push(b.kind === 'canopy' ? { x: cx, z: -cy, r: 0.32, top } : { x: cx, z: -cy, r, top, ring: ring.map((pt) => [pt[0], -pt[1]]) });
  }
  if (typeof deckSolids === 'function') critterObstacles.push(...deckSolids(sc));         // V5.42, 02ya-deck.js
}

// Push a flying/walking animal out of anything solid it has entered, in place
// on `pos`. `target` is where it is trying to get to; obstacles that overlap
// the target are skipped, because that is the plant it was sent to.
function resolveCritterCollision(pos, radius, target) {
  if (!critterObstacles.length) return;
  const rad = radius || 0.05;
  for (let pass = 0; pass < 2; pass++) {
    for (const o of critterObstacles) {
      if (pos.y > o.top) continue;                 // clearing it from above
      if (o.ring) {                                // a house: a hand's breadth off its wall, unless it is going to what stands there
        if (Math.hypot(pos.x - o.x, pos.z - o.z) > o.r + rad + 0.2) continue;
        const to = target && ringNearest(o.ring, target.x, target.z), q = ringNearest(o.ring, pos.x, pos.z);
        const off = rad + (to ? Math.min(0.2, to.d) : 0.2), k = (q.inside ? -1 : 1) * off / (q.d || 1e-4);
        if (!(to && to.inside) && (q.inside || q.d < off)) { pos.x = q.x + (pos.x - q.x) * k; pos.z = q.z + (pos.z - q.z) * k; }
        continue;
      }
      if (target) {
        const tx = target.x - o.x, tz = target.z - o.z;
        // Its destination is inside/against this obstacle → it belongs there.
        if (tx * tx + tz * tz < (o.r + 0.7) * (o.r + 0.7)) continue;
      }
      const dx = pos.x - o.x, dz = pos.z - o.z;
      const rr = o.r + rad;
      const d2 = dx * dx + dz * dz;
      if (d2 < rr * rr) {
        const d = Math.sqrt(d2) || 1e-4;
        pos.x = o.x + (dx / d) * rr;
        pos.z = o.z + (dz / d) * rr;
      }
    }
  }
}

// Where the bee's camera can start (V3.37). beeSpawn (06-fly.js) puts it 6 m
// south of the design's centre, 1.6 m up, which is an ordinary place for a
// shrub; from inside one the view is its stems as two dark walls. The walker
// had the same fault and was moved off trunks in V2.46; a camera at shrub height
// needs the whole crown cleared, so this steps south from `z`, away from the
// design, until it is clear of every crown taller than the bee flies and every
// building, and returns that z.
function clearOfCrowns(x, z) {
  const sc = lastSceneObj || {};
  const solid = (sc.plants || []).filter((p) => standing(p) && (p.height_m || 0) > 1.2)
    .map((p) => ({ x: p.x, z: -p.y, r: (p.canopy_m || 1) / 2 + 0.6 }));
  for (const b of sc.buildings || []) {
    const ring = b.ring || [];
    if (ring.length < 3) continue;
    const cx = ring.reduce((s, pt) => s + pt[0], 0) / ring.length;
    const cy = ring.reduce((s, pt) => s + pt[1], 0) / ring.length;
    const r = Math.max(...ring.map((pt) => Math.hypot(pt[0] - cx, pt[1] - cy)));
    solid.push({ x: cx, z: -cy, r: r + 0.6 });
  }
  for (let step = 0; step < 200; step++, z += 0.5) {
    if (!solid.some((o) => Math.hypot(x - o.x, z - o.z) < o.r)) break;
  }
  return z;
}

// Push a proposed (x,z) out of any obstacle it lands inside (a couple of passes
// so a corner between two trunks still resolves). Returns [x, z].
function resolveWalkCollision(x, z) {
  for (let pass = 0; pass < 2; pass++) {
    for (const o of walkObstacles) {
      if (o.open) continue;            // a fence he is on his way through (fenceStep, 20-walker.js)
      if (o.seg) {                     // a fence, wall or hedge: off to its side
        const [ax, az, bx, bz] = o.seg, ex = bx - ax, ez = bz - az;
        const t = Math.max(0, Math.min(1, ((x - ax) * ex + (z - az) * ez) / (ex * ex + ez * ez || 1)));
        const qx = ax + ex * t, qz = az + ez * t, rr = o.r + _WALKER_R;
        let dx = x - qx, dz = z - qz, d = Math.hypot(dx, dz);
        if (d >= rr) continue;
        if (d < 1e-4) {                // on the line itself: either side will do
          const len = Math.hypot(ex, ez) || 1;
          dx = -ez / len; dz = ex / len; d = 1;
        }
        x = qx + dx / d * rr; z = qz + dz / d * rr;
        continue;
      }
      if (o.ring) {                    // a wall: out through it, or back off it
        const q = ringNearest(o.ring, x, z);
        if (!q.inside && q.d >= _WALKER_R) continue;
        const k = (q.inside ? -1 : 1) * _WALKER_R / (q.d || 1e-4);
        x = q.x + (x - q.x) * k; z = q.z + (z - q.z) * k;
        continue;
      }
      const dx = x - o.x, dz = z - o.z;
      const rr = o.r + _WALKER_R;
      const d2 = dx * dx + dz * dz;
      if (d2 < rr * rr) {
        const d = Math.sqrt(d2) || 1e-4;
        x = o.x + (dx / d) * rr;
        z = o.z + (dz / d) * rr;
      }
    }
  }
  return [x, z];
}

// The walker's BODY and his net are built in 20-walker.js (split out at
// V2.46b when this file hit its ceiling). The line the split follows: this
// file is how walk mode BEHAVES — state, input, the step, the camera; that
// one is what the person and his kit are MADE OF. Nothing there is called
// from the animation loop, which is the property that matters after the
// 19-roster.js regression — see _loopFault below.

function groundAt(x, z) { return terrainHeightAt(x, -z, lastTerrain); }

// The turn of the walker's body for a heading (V4.29, F343). A heading is a
// bearing clockwise from north, as walkYaw is and as the step's forward is
// built from it, (sin h, 0, −cos h). The gardener faces −z (20b-gardener.js),
// and three.js turns an object anticlockwise, seen from above, for a positive
// rotation.y: at rotation r his front is (−sin r, 0, −cos r). So the turn is
// the heading's negative. Until V4.29 it was the heading itself, which
// mirrored him east for west: walking east he faced west, and only due north
// and due south came out right (the owner: "facing backwards from the
// direction he is heading").
function walkerTurn(heading) {
  return -heading;
}

// What the camera follows, from his feet. (A view that comes out of his eyes on a bench leaves it there, 20d-bench.js.)
const _walkAim = new THREE.Vector3(0, 1.5, 0), _WALK_AIM = new THREE.Vector3(0, 1.5, 0);

function walkSpawn() {
  if (typeof benchLeave === 'function') benchLeave();
  let cx = lastBounds ? (lastBounds.min_x + lastBounds.max_x) / 2 : 0;
  let cz = lastBounds ? -(lastBounds.min_y + lastBounds.max_y) / 2 : 0;
  walkYaw = 0;
  // In a yard he starts where a neighbour stands, facing the planting (V3.43,
  // scene.views): the centre of the stage is inside the house on most lots. A
  // walk through a wild community has no street and keeps its centre, which
  // its layout leaves clear for him (src/reference_layout.py).
  const st = lastViews && lastViews.street;
  if (st) {
    cx = st.eye[0]; cz = -st.eye[1];
    walkYaw = Math.atan2(st.look[0] - st.eye[0], st.look[1] - st.eye[1]);
  }
  [cx, cz] = roomToStand(cx, cz);
  walkAvatar.position.set(cx, groundAt(cx, cz), cz);
  walkPitch = 0.22; walkFacing = walkYaw;
  walkAvatar.rotation.y = walkerTurn(walkYaw);
  walkPrevT = 0;
}

// Where he can stand at or near (x, z) (V3.99, F310). The neighbour's spot
// is worked out clear of trunks and buildings in Python (scene_views), but not
// of a fence, a hedge or a shrub that has grown into it: from inside one he
// could only be pushed out sideways by the first step. The nearest clear spot
// on rings out to 8 m, else where the obstacles push him.
function _blocked(x, z) {
  const [rx, rz] = resolveWalkCollision(x, z);
  return Math.hypot(rx - x, rz - z) > 1e-3;
}
function roomToStand(x, z) {
  if (!_blocked(x, z)) return [x, z];
  for (let r = 0.5; r <= 8; r += 0.5) {
    const n = Math.max(8, Math.round(r * 8));
    for (let i = 0; i < n; i++) {
      const a = i / n * Math.PI * 2, px = x + Math.cos(a) * r, pz = z + Math.sin(a) * r;
      if (!_blocked(px, pz)) return [px, pz];
    }
  }
  return resolveWalkCollision(x, z);
}

// ── Where the flyer starts, and the walls that stop it (V4.01, F317) ─────────
//
// The owner: *"For one you can fly through buildings which shouldn't happen.
// You also should start in the front yard not an arbitrary point (you start in
// the neighbour yard in the example)."* beeSpawn put it 6 m south of the
// stage's centre, which on the worked example is 16 m outside the lot facing
// a garage, its nearest flower 17 m off; only the ground and the stage's edge
// stopped it. Now it starts at
// the front of the yard, where the neighbour's line of sight (scene.views.
// street, the walker's start) meets the outline, facing the flower in bloom
// nearest there; and a building's walls stop it below the roof, which it
// crosses by flying up. Trees and shrubs stay open to it, as a crown is to a bee.

// Where the street view's line of sight enters the outline, in scene metres:
// the front of the yard. The eye when the line never enters it; null with no
// street (a walk through a wild community keeps its centre).
function frontOfYard() {
  const st = lastViews && lastViews.street;
  if (!st) return null;
  const ring = (lastSceneObj && lastSceneObj.boundary) || [];
  const [ex, ey] = st.eye, dx = st.look[0] - ex, dy = st.look[1] - ey;
  const len = Math.hypot(dx, dy) || 1;
  for (let s = 0; ring.length >= 3 && s <= len; s += 0.25) {
    const x = ex + dx / len * s, y = ey + dy / len * s;
    if (ringNearest(ring, x, y).inside) return [x, y];
  }
  return [ex, ey];
}

// Each building as the flyer meets it, in scene metres: its ring, its walls'
// height and its top, and a gable's ridge line (a point and the normal to it)
// with its half-width, or a roof of several parts' faces, as 02c-site.js draws
// them. Built once a scene. The rain lands on them too (28e-rain.js).
let _flySolidsFor = null, _flySolids = [];
function flySolids() {
  const sc = lastSceneObj;
  if (sc === _flySolidsFor) return _flySolids;
  _flySolidsFor = sc; _flySolids = [];
  for (const b of (sc && sc.buildings) || []) {
    const ring = b.ring || [], roof = b.roof || {};
    if (ring.length < 3 || b.kind === 'canopy') continue;
    const s = { ring, top: houseLevel(b, lastTerrain) + Math.max(0.3, b.height_m || 3) };
    s.wall = s.top;
    if ((roof.form === 'gable' || roof.form === 'hip') && roof.ridge && roof.rise_m > 0) {
      const [[ax, ay], [bx, by]] = roof.ridge, len = Math.hypot(bx - ax, by - ay) || 1;
      s.wall = s.top - roof.rise_m;
      s.ridge = [ax, ay, -(by - ay) / len, (bx - ax) / len];
      s.half = ring.reduce((t, [x, y]) =>
        t + Math.abs((x - ax) * s.ridge[2] + (y - ay) * s.ridge[3]), 0) / ring.length;
      // A hip (V4.17) falls toward its ends too: [middle x, y, along x, y, half run, hip].
      if (roof.form === 'hip')
        s.hip = [(ax + bx) / 2, (ay + by) / 2, (bx - ax) / len, (by - ay) / len, len / 2,
                 Math.min(roof.hip_m || s.half, len / 2)];
    } else if (roof.faces && roof.faces.length) {       // several parts (V5.13)
      s.wall = s.top - roof.rise_m; s.faces = roof.faces;
    }
    if (b.part === 'porch') s.under = s.wall - 0.25;     // one flies in under its roof (V5.36)
    _flySolids.push(s);
  }
  return _flySolids;
}
// How high a building's roof is over (x, y): across a gable the ridge falls
// to the walls; anywhere else it is the top.
function roofAt(s, x, y) {
  if (s.faces) return s.wall + Math.max(0, roofFacesAt(s.faces, x, y) || 0);
  if (!s.ridge) return s.top;
  const [ax, ay, vx, vy] = s.ridge, off = Math.abs((x - ax) * vx + (y - ay) * vy);
  let h = s.top - (s.top - s.wall) * off / (s.half || 1);
  if (s.hip) {
    const [mx, my, ux, uy, run, hip] = s.hip;
    const past = Math.abs((x - mx) * ux + (y - my) * uy) - (run - hip);
    if (past > 0) h = Math.min(h, s.top - (s.top - s.wall) * past / (hip || 1));
  }
  return Math.max(s.wall, h);
}
// Keep the flyer out of every building, in place on `p` (a THREE.Vector3 in
// the viewer's axes). It is moved the shorter way out: up, when it has come
// down onto a roof, which is then a floor; sideways, when it has flown at a
// wall, which stops it. True when a wall did, so the autopilot can climb, but
// not at the wall of a bed it is flying to (`aim`, within 1.5 m of the wall).
const _FLY_SIDE_M = 0.5, _FLY_OVER_M = 0.4;    // past the eaves' overhang
function keepOutOfBuildings(p, aim) {
  let walled = false;
  for (const s of flySolids()) {
    const x = p.x, y = -p.z, q = ringNearest(s.ring, x, y);
    if (!q.inside && q.d >= _FLY_SIDE_M) continue;
    if (p.y < s.under + 0.2) { if (q.inside && p.y > s.under - 0.1) p.y = s.under - 0.1; continue; }
    const roof = roofAt(s, q.inside ? x : q.x, q.inside ? y : q.z) + _FLY_OVER_M;
    if (p.y >= roof) continue;
    if (roof - p.y <= (q.inside ? q.d + _FLY_SIDE_M : _FLY_SIDE_M - q.d)) { p.y = roof; continue; }
    const k = (q.inside ? -1 : 1) * _FLY_SIDE_M / (q.d || 1e-4);
    p.x = q.x + (x - q.x) * k; p.z = -(q.z + (y - q.z) * k);
    walled = walled || !aim || ringNearest(s.ring, aim.x, -aim.z).d > 1.5;
  }
  return walled;
}
// Is (x, y) at height `h` inside a building or the crown of a plant taller
// than that? Where the flyer may not start.
function _flyBlocked(x, y, h) {
  for (const s of flySolids()) {
    const q = ringNearest(s.ring, x, y);
    if ((q.inside || q.d < _FLY_SIDE_M) && h < roofAt(s, x, y) + _FLY_OVER_M && !(h < s.under)) return true;
  }
  return ((lastSceneObj && lastSceneObj.plants) || []).some((p) => standing(p)
    && terrainHeightAt(p.x, p.y, lastTerrain) + (p.height_m || 0) > h - 0.2
    && Math.hypot(p.x - x, p.y - y) < (p.canopy_m || 0.6) / 2 + 0.3);
}
// Where the flyer starts and looks (`flowers`: the beacons' positions, the
// viewer's axes): at the front of the yard, at least _FLY_START_M short of the
// flower in bloom nearest it and level with it, else 1.6 m up facing the
// street view's look; the nearest clear spot on rings out to 8 m. Null with
// no street: beeSpawn keeps its own start.
const _FLY_START_M = 2.5;
function flyStart(flowers) {
  const front = frontOfYard(), st = lastViews && lastViews.street;
  if (!front) return null;
  let [x, y] = front, aim = null, d = Infinity;
  for (const f of flowers || []) {
    const fd = Math.hypot(f.x - x, -f.z - y);
    if (fd < d) { d = fd; aim = f; }
  }
  if (aim && d < _FLY_START_M) {             // back off it, toward the street
    let ux = x - aim.x, uy = y + aim.z, n = Math.hypot(ux, uy);
    if (n < 1e-3) { ux = st.eye[0] - st.look[0]; uy = st.eye[1] - st.look[1]; n = Math.hypot(ux, uy) || 1; }
    x = aim.x + ux / n * _FLY_START_M; y = -aim.z + uy / n * _FLY_START_M;
  }
  const g = terrainHeightAt(x, y, lastTerrain);
  const h = aim ? Math.max(g + 1.0, aim.y) : g + 1.6;
  search: for (let r = 0; r <= 8 && _flyBlocked(x, y, h); r += 0.5) {
    const n = Math.max(8, Math.round(r * 8));
    for (let i = 0; i < n; i++) {
      const a = i / n * Math.PI * 2, px = x + Math.cos(a) * r, py = y + Math.sin(a) * r;
      if (!_flyBlocked(px, py, h)) { x = px; y = py; break search; }
    }
  }
  const tx = aim ? aim.x : st.look[0], tz = aim ? aim.z : -st.look[1];
  const dist = Math.hypot(tx - x, tz + y) || 1;
  const pitch = aim ? Math.max(-0.4, Math.min(0.3, Math.atan2(aim.y - h, dist))) : -0.05;
  return { x, y: h, z: -y, yaw: Math.atan2(tx - x, -(tz + y)), pitch };
}

function setWalkHintUI(on) {
  const h = document.getElementById('bee-hint');
  if (!h) return;
  h.style.display = on ? 'block' : 'none';
  const sits = on && typeof benchHint === 'function' && benchHint();       // V4.98, 20d-bench.js
  if (sits) h.innerHTML = sits;
  else if (on) h.innerHTML = '🚶 <b>Walk the garden</b>: WASD / arrows to walk · '
    + 'right-drag to look around · scroll to zoom · '
    + (typeof benchHintWalking === 'function' ? benchHintWalking() : '')
    + '<b>left-click a plant</b> to see who uses it · <b>Esc</b>&nbsp;back&nbsp;to&nbsp;Look'
    // V2.46: the net is held, and it has a reach. Say so here, because
    // "I clicked the butterfly and nothing happened" is otherwise the
    // first thing that happens. V2.46c: and it no longer asks you to hit a
    // 34 mm moving target — walk up, and the ringed one is the one you get.
    + (window.__permaEditVerb === 'net'
       ? ' · 🥅 <b>net out</b>: walk within ' + NET_REACH_M + ' m of an insect '
         + 'until a ring appears round it, then left-click anywhere to swing'
       : '');
}

function enterWalkMode() {
  controls.enabled = false;
  _setCameraRange(_ORBIT_NEAR, _ORBIT_FAR);                 // (Look sees nearer things from close by: eyeRange, 01-core.js)
  if (!walkAvatar) { walkAvatar = makeWalker(); scene.add(walkAvatar); }
  walkAvatar.visible = true;
  // The walker is built lazily, so the Net verb may already have been on
  // before he existed (V2.46). Re-read it rather than trusting a setter that
  // ran against nothing.
  setWalkerNet(window.__permaEditVerb === 'net');
  buildWalkObstacles();
  walkSpawn();
  if (wildlifeGroup) wildlifeGroup.visible = true;
  setWalkHintUI(true);
  if (typeof benchEnter === 'function') benchEnter();       // a bench that was clicked in Look
}

function exitWalkMode(ease) {
  walkKeys.clear(); walkDragging = false;
  if (typeof benchLeave === 'function') benchLeave();
  if (walkAvatar) walkAvatar.visible = false;
  // No arm, no reach, no ring (V2.46c).
  if (typeof hideReachRing === 'function') hideReachRing();
  setWalkHintUI(false);
  controls.enabled = true;
  // Back to the overview, as a move when a person asked (V3.99, F309).
  const back = () => { if (lastBounds) frameCamera(frameBox()); else controls.update(); };
  if (typeof moveCamera === 'function') moveCamera(back, ease); else back();
}

function walkStep(t) {
  const dt = walkPrevT ? Math.min(0.05, (t - walkPrevT) / 1000) : 0.016;
  walkPrevT = t;
  // He turns to a bench, sits on it, gets up from it: his pose and the view are its own (V4.98, 20d-bench.js).
  if (typeof benchStep === 'function' && benchStep(t, dt)) return;
  // Movement is relative to the camera's horizontal facing (walkYaw).
  const fwd = new THREE.Vector3(Math.sin(walkYaw), 0, -Math.cos(walkYaw));
  const right = new THREE.Vector3(Math.cos(walkYaw), 0, Math.sin(walkYaw));
  const move = new THREE.Vector3();
  if (walkKeys.has('KeyW') || walkKeys.has('ArrowUp'))    move.add(fwd);
  if (walkKeys.has('KeyS') || walkKeys.has('ArrowDown'))  move.addScaledVector(fwd, -1);
  if (walkKeys.has('KeyD') || walkKeys.has('ArrowRight')) move.add(right);
  if (walkKeys.has('KeyA') || walkKeys.has('ArrowLeft'))  move.addScaledVector(right, -1);
  const to = typeof benchWay === 'function' ? benchWay() : null;           // or the way to a bench
  if (to) move.set(to.x, 0, to.z);
  const moving = move.lengthSq() > 0, running = walkKeys.has('ShiftLeft');
  if (moving) {
    move.normalize();
    // A brisk walk and, with Shift, a run (V4.14, F328): 3.5 and 7 m/s were
    // a jog and a sprint, and a walking figure at 3.5 m/s skates. The stride
    // advances by the ground covered over the stride he was recorded with
    // (strideOf, 20b-gardener.js), so the feet keep pace with the ground:
    // 2.0 m/s is 137 steps a minute, somebody walking briskly (V4.98).
    const speed = Math.min(running ? 5.0 : 2.0, to ? to.left / dt : Infinity);
    walkAvatar.position.addScaledVector(move, speed * dt);
    walkStride += (2 * Math.PI) * speed * dt
      / (typeof strideOf === 'function' ? strideOf(running) : 1.4);
    // Ease the avatar's heading toward its travel direction.
    const target = Math.atan2(move.x, -move.z);
    let d = (target - walkFacing + Math.PI * 3) % (Math.PI * 2) - Math.PI;
    walkFacing += d * Math.min(1, dt * 10);
  }
  // Don't walk through trunks or the house.
  const [rx, rz] = resolveWalkCollision(walkAvatar.position.x, walkAvatar.position.z);
  walkAvatar.position.x = rx; walkAvatar.position.z = rz;
  // On the stage: past its edge a spring draws him back (V3.99, F310). Then
  // the walls again, so the spring cannot draw him into one.
  keepOnStage(walkAvatar.position, dt);
  const [sx, sz] = resolveWalkCollision(walkAvatar.position.x, walkAvatar.position.z);
  walkAvatar.position.x = sx; walkAvatar.position.z = sz;
  if (typeof fenceStep === 'function') fenceStep(moving ? move : null, dt);
  // Up a step in a few frames, and not in one (V5.42): a deck's stairs are seven of them.
  const on = groundAt(walkAvatar.position.x, walkAvatar.position.z), up = on - walkAvatar.position.y;
  walkAvatar.position.y = Math.abs(up) > 1.5 ? on : walkAvatar.position.y + Math.max(-7 * dt, Math.min(4 * dt, up));
  walkAvatar.rotation.y = walkerTurn(walkFacing);
  // The walk: hips, knees, arms, the bob and the net's swing (V4.14, F328),
  // in 20b-gardener.js, which loads after the loop starts, hence the guard.
  if (typeof poseWalker === 'function') {
    poseWalker(walkAvatar, walkStride, moving, running, dt, t);
  }
  // Ring whatever the net would catch right now (V2.46c, 20-walker.js). Guarded
  // for load order — 20-walker.js loads after this chunk, and this runs from the
  // animation loop. See TestTheRenderLoopSurvivesItself.
  if (typeof updateReachRing === 'function') updateReachRing();

  // Follow camera: orbit behind the walker at (walkYaw, walkPitch).
  const head = walkAvatar.position.clone().add(_walkAim.lerp(_WALK_AIM, Math.min(1, dt * 4)));
  const cp = Math.cos(walkPitch);
  const cam = new THREE.Vector3(-Math.sin(walkYaw) * cp, Math.sin(walkPitch), Math.cos(walkYaw) * cp);
  const desired = head.clone().addScaledVector(cam, typeof shelterClear === 'function' ? shelterClear(head, cam, _walkDist) : _walkDist);
  const gy = groundAt(desired.x, desired.z) + 0.4;
  if (desired.y < gy) desired.y = gy;          // don't clip through terrain
  camera.position.lerp(desired, Math.min(1, dt * 8));
  camera.lookAt(head);
}

addEventListener('keydown', (e) => {
  if (!walkMode) return;
  if (_BEE_MOVE_CODES.has(e.code) || e.code === 'ShiftLeft') {
    walkKeys.add(e.code); e.preventDefault();
  }
});
addEventListener('keyup', (e) => { walkKeys.delete(e.code); });
renderer.domElement.addEventListener('pointerdown', (e) => {
  if (!walkMode) return;
  // RIGHT button, since V2.45 — the camera verb is the right button
  // everywhere (01-core.js), and the left button is reserved for actions.
  // Looking around while walking is a camera move, and it used to be on the
  // left, which meant every attempt to plant something also swung your head.
  if (e.button !== 2) return;
  walkDragging = true; walkLastX = e.clientX; walkLastY = e.clientY;
});
addEventListener('pointerup', () => { walkDragging = false; });
// Each notch of a mouse wheel (deltaY about 100) is about 16% nearer or
// farther; a trackpad's small deltas move it smoothly. Not passive, so the
// page does not scroll as well.
renderer.domElement.addEventListener('wheel', (e) => {
  if (!walkMode) return;
  e.preventDefault();
  if (typeof benchWheel === 'function' && benchWheel(e.deltaY || 0)) return;          // out of his eyes, or into them
  _walkDist = walkZoom(_walkDist, e.deltaY || 0);
}, { passive: false });
function walkZoom(dist, deltaY) {
  const next = dist * Math.exp(deltaY * 0.0015);
  return Math.max(_WALK_DIST_MIN, Math.min(_WALK_DIST_MAX, next));
}
renderer.domElement.addEventListener('pointermove', (e) => {
  if (!walkMode || !walkDragging) return;
  const dx = e.clientX - walkLastX, dy = e.clientY - walkLastY;
  walkLastX = e.clientX; walkLastY = e.clientY;
  if (typeof benchDrag === 'function' && benchDrag(dx, dy)) return;                   // looking out of his own eyes
  walkYaw -= dx * 0.005;
  walkPitch = Math.max(-0.2, Math.min(1.2, walkPitch + dy * 0.004));
});

// `ease`: leaving moves the camera back rather than cutting (the window's
// button passes it; a probe does not, and reads the camera at once).
window.permaSetWalkMode = function (on, ease) {
  const want = !!on;
  if (want === walkMode) return;
  walkMode = want;
  if (walkMode) enterWalkMode(); else exitWalkMode(!!ease);
};

// ── Cinematic flyover (V2.13) ────────────────────────────────────────────────
// A hands-free "watch the lawn become habitat" tour: a slow way round the yard
// (its course is worked out in 29-camera.js, V5.13), letterbox bars and a
// lower-third caption, while the host advances the growth year / season / time
// of day underneath it.
let cinematic = false;
// The Flyover gives the camera back (V3.99, F309). It used to hold the camera
// until it was switched off, then snap to the overview. Now a hand on the
// camera (a right drag, the wheel: 29-camera.js) holds the orbit while the
// years go on playing, and CINE_HAND_MS after it lets go the orbit picks up
// from where the camera is; Space pauses the whole tour, the years with it
// (the window's timer, told through the bridge); and leaving it leaves the
// camera where it is.
const CINE_HAND_MS = 4000;
let _cineHand = 0;            // 0: orbiting; Infinity: held; else resume at
let _cinePaused = false, _cinePrevT = 0;
function setCinematicCaption(big, sub) {
  const cap = document.getElementById('cine-cap');
  if (!cap) return;
  cap.querySelector('.big').textContent = big || '';
  cap.querySelector('.sub').textContent = sub || '';
  cap.style.display = (big || sub) ? 'block' : 'none';
}
// The words of the beat whose picture is on its way: the loop below puts them up with the frame that first shows it.
// Asked for by the window once it had been shown, they were seconds behind on a computer long over a frame (V5.13).
let _cineNext = null;
window.permaCineNext = function (year, month, big, sub) { _cineNext = { year, month, big, sub }; };
function cineNextUp(sc) {
  const n = _cineNext;
  if (!n || !cinematic || !sc || sc.part || sc.year !== n.year || sc.month !== n.month) return;
  _cineNext = null;
  setCinematicCaption(n.big, n.sub);
}
// What the keys do, in the bottom letterbox bar.
function cineHint() {
  const bar = document.getElementById('cine-bottom');
  if (!bar) return;
  bar.innerHTML = !cinematic ? '' : '<span class="cine-hint">' + (_cinePaused
    ? 'Paused · press Space to go on · drag with the right button to look around'
    : 'Press Space to pause · drag with the right button to look around') + '</span>'
    // The way out (V4.18, F308): the window's strip is hidden while the
    // Flyover plays, so the picture carries its exit, as Esc does.
    + '<button id="cine-exit" type="button">Leave the Flyover (Esc)</button>';
  const exit = document.getElementById('cine-exit');
  if (exit) exit.onclick = cineLeave;
}
// Leave the Flyover as Esc does: the window stops it and shows its strip.
function cineLeave() {
  if (typeof _bridge !== 'undefined' && _bridge && _bridge.backToLook) _bridge.backToLook();
  else window.permaSetCinematic(false);
}
function cineHandOn() { _cineHand = Infinity; }
function cineHandOff() {
  if (_cineHand === Infinity) _cineHand = performance.now() + CINE_HAND_MS;
}
function cinePaused() { return _cinePaused; }
function setCinePaused(on) {
  _cinePaused = !!on && cinematic;
  _cineHand = 0;
  if (!_cinePaused) cineFromHere();                                // 29-camera.js
  if (typeof _bridge !== 'undefined' && _bridge && _bridge.flyoverPaused)
    _bridge.flyoverPaused(_cinePaused);
  cineHint();
}
window.permaSetCinematic = function (on) {
  const want = !!on;
  if (want === cinematic) return;
  cinematic = want;
  document.body.classList.toggle('cinematic', cinematic);
  showTip('');
  _cineHand = 0; _cinePaused = false; _cinePrevT = 0; _cineNext = null;
  // To where its course begins, as a move.
  if (cinematic) moveCamera(cineOpen, true); else setCinematicCaption('', '');
  cineHint();
};
// The host sets the lower-third caption for the current beat ("Year 5", "October").
// ── camera presets (V2.33, F69) ─────────────────────────────────────────────
// The docent's beats have carried a `camera` field since V2.13 and nothing has
// ever read it. These are the four it names, plus the one the roadmap calls
// F77 — the neighbour's-eye view, which is the honest test of whether a design
// survives socially and costs nothing once presets exist at all (P13).
// eye = at head height on the ground; otherwise a point at [x, y, z] scaled off
// the design's own size, so a preset frames a 6 m bed and a 40 m lot alike.
const _CAMERA_PRESETS = {
  overview:  { pos: (g) => [g.cx + g.r * 0.9, g.r * 0.85, g.cz + g.r * 1.1],
               look: (g) => [g.cx, 0, g.cz] },
  // Three-quarter, lower and closer than the overview: the designer's angle.
  orbit:     { pos: (g) => [g.cx + g.r * 0.78, g.r * 0.44, g.cz + g.r * 0.78],
               look: (g) => [g.cx, 0, g.cz] },
  // Inside the planting, at eye height, looking across it.
  walk:      { eye: (g) => [g.cx - g.w * 0.18, 1.6, g.cz + g.d * 0.22],
               look: (g) => [g.cx, 1.4, g.cz] },
  // F77 — the neighbour's-eye view: standing on the frontage at eye height,
  // looking in. Not the designer's orbit but the view that actually decides
  // whether this planting gets a complaint or a question about where to buy the
  // seeds. The south edge, because that is the street side of a north-facing
  // prairie lot far more often than not.
  sidewalk:  { eye: (g) => [g.cx, 1.65, -(g.b.min_y) + Math.max(4, g.d * 0.28)],
               look: (g) => [g.cx, 1.5, g.cz] },
};

let _presetHome = null;          // the place 'here' kept, for 'back' (V5.13, F485)
window.permaSetCameraPreset = function (name) {
  if (name === 'here') { _presetHome = [camera.position.clone(), controls.target.clone()]; return; }
  if (name === 'back') {
    if (!_presetHome) return;
    if (typeof endCameraMove === 'function') endCameraMove();
    camera.position.copy(_presetHome[0]); controls.target.copy(_presetHome[1]);
    controls.update(); _presetHome = null; return;
  }
  const b = frameBox();          // the design, not the 50 m stage (V3.43)
  const P = _CAMERA_PRESETS[name] || _CAMERA_PRESETS.overview;
  if (!b) return;
  // A cut ends a glide in flight (29-camera.js, loaded later; V4.23).
  if (typeof endCameraMove === 'function') endCameraMove();
  // Where a neighbour stands (scene.views, src/scene_views.py), and for `walk`
  // a few steps on from there into the yard. The formulas below stood the
  // sidewalk camera 22 m outside a 37 m lot with a trunk in front of it.
  const st = lastViews && lastViews.street;
  if (st && (name === 'sidewalk' || name === 'walk')) {
    const [ex, ey] = st.eye, [lx, ly] = st.look, len = Math.hypot(lx - ex, ly - ey) || 1;
    const ux = (lx - ex) / len, uy = (ly - ey) / len, inYard = name === 'walk';
    const px = inYard ? lx - ux * Math.min(3, len) : ex, py = inYard ? ly - uy * Math.min(3, len) : ey;
    const tx = inYard ? lx + ux * 4 : lx, ty = inYard ? ly + uy * 4 : ly;
    camera.position.set(px, groundAt(px, -py) + 1.65, -py);
    controls.target.set(tx, groundAt(tx, -ty) + (inYard ? 1.0 : st.up || 1.0), -ty);      // up: to a tall house's eaves
    controls.update();
    return;
  }
  const w = b.max_x - b.min_x, d = b.max_y - b.min_y;
  const g = { b, w, d, r: Math.max(w, d) * 0.75,
              cx: (b.min_x + b.max_x) / 2, cz: -(b.min_y + b.max_y) / 2 };
  const p = P.eye ? P.eye(g) : P.pos(g);
  // An eye-height preset sits on the terrain rather than at an absolute height.
  camera.position.set(p[0], P.eye ? groundAt(p[0], p[2]) + p[1] : p[1], p[2]);
  const t = P.look(g);
  controls.target.set(t[0], t[1], t[2]);
  controls.update();
};

window.permaSetCinematicCaption = function (big, sub) {
  if (cinematic) setCinematicCaption(big, sub);
};
// Its step along the course. Since V3.99 it blends toward the place it should
// be at (about a second to close most of the way) instead of being set there, so
// starting the Flyover, or taking it up again after a hand or a pause, never
// jumps.
function cineStep(t) {
  // (A slow computer's frames are long: held to a tenth of a second each, the way
  // round fell behind the years and seasons it is flown for. V5.13, F470.)
  const dt = _cinePrevT ? Math.min(0.5, (t - _cinePrevT) / 1000) : 0.016;
  _cinePrevT = t;
  if (_cinePaused) return;
  if (_cineHand) {
    if (t < _cineHand) return;                  // held, or letting go
    _cineHand = 0;
    cineFromHere();
  }
  cineGo(t, dt);
}

addEventListener('resize', () => {
  const [w, h] = viewSize();                                // 01-core.js
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  if (renderer.getPixelRatio() !== viewRatio()) renderer.setPixelRatio(viewRatio());        // and maybe on another screen
  renderer.setSize(w, h);
});

// How often a frame is drawn. None while the window is hidden; some thirty a
// second while nobody stirs, so that the wind in the leaves neither works a weak
// graphics card hard nor drains a laptop; and as often as the screen can show
// them while something is being moved: the view, a slider, a walk.
//
// A frame can only be drawn on one of the screen's own ticks. Until V4.86 the
// limits were 33.33 and 16.67 ms, which are two ticks and one of the commonest
// screen there is, to the microsecond: whether a frame was let through was
// chance, so a quiet view had frames 33 and 50 ms apart (23 a second) and a walk
// 17 and 33 (38). It never looked smooth, on any computer, and 23 is so near what
// 28-adapt.js calls slow that it drew the owner's park plainer on a graphics
// card four fifths idle. These two lie between the ticks of any screen, and a
// view being moved was held to thirty, which it no longer is.
const PACE = {
  lively: 9.5,               // ms: each tick up to 100 a second, every other one of a quicker screen's (60 to 100)
  quiet: 26,                 // ms: 25 to 38 a second
  after: 900,                // ms a view goes on being drawn so after it last moved
};
function frameDue(since, lively) { return since >= (lively ? PACE.lively : PACE.quiet); }
let _lastFrame = 0, _livelyTill = 0;
// Something moves, or will in a moment: `ms` from now at the least.
function stayLively(ms) { _livelyTill = Math.max(_livelyTill, performance.now() + (ms || PACE.after)); }
controls.addEventListener('change', () => stayLively());
for (const what of ['pointerdown', 'wheel', 'keydown', 'resize', 'visibilitychange']) addEventListener(what, () => stayLively(), { capture: true, passive: true });
// The time between frames, the last hundred of them (28-adapt.js).
const _gaps = new Float32Array(100);
let _gapNo = 0;
// A page that nobody sees yet is given no frames, and takes its steps its `own` (V4.88, 28h-quick.js takeSteps).
let viewLoop = null, _rafAt = 0, _viewNo = 0;                    // (and how often the view has been drawn)
renderer.setAnimationLoop(viewLoop = (t, own) => {
  if (!own) _rafAt = t;
  // V2.45b: 60 fps whenever there is WILDLIFE to watch, not just in the
  // first-person modes. The 30 fps cap was set before anything in the
  // scene beat its wings, and at 30 fps a wingbeat cannot be shown at
  // all — six frames per cycle is roughly where repeating motion starts
  // reading as motion, which at 30 fps caps out at 5 Hz, below almost
  // every bird here. See src/flight_model.VISIBLE_HZ.
  // V3.84: and only while one is in view (animalInView, 28-adapt.js, later).
  const watching = wildlifeGroup && wildlifeGroup.visible
    && (typeof animalInView === 'function' ? animalInView(t) : true);
  const lively = beeMode || walkMode || cinematic || watching || t < _livelyTill
    || (typeof growing === 'function' && growing()) || (typeof _tweens !== 'undefined' && _tweens.length > 0)   // a year's growth, a plant set down
    || (typeof quickBusyAt === 'function' && quickBusyAt() === Infinity);      // a scene on its way: every tick is one more to make it in
  if ((document.hidden && !own) || !frameDue(t - _lastFrame, lively)) return;
  _gaps[_gapNo++ % _gaps.length] = t - _lastFrame;
  _lastFrame = t;
  // EVERY step below is inside the try, and `renderer.render` is outside it.
  // See _loopFault: a throw in here used to end the viewer permanently.
  try {
    // V4.86, 28h-quick.js: the scene the sliders ask for. True where this frame is better spent on making it.
    if (typeof stepOffer === 'function' && stepOffer(performance.now())) return;
    windUniforms.uTime.value = clock.getElapsedTime();
    if (beeMode) beeStep(t);
    else if (walkMode) walkStep(t);
    else { if (cinematic) cineStep(t); controls.update(); keepAboveGround(); eyeRange(); }   // dolly, then auto-orbit
    animateWildlife(t);             // ambient life (no-op when the group is hidden)
    // The garden answers the walker: plants lean, insects lift (V4.14, F328).
    // After the creatures move, so a lifted insect is drawn from where its
    // round put it this frame. 20c-brush.js loads after this chunk: guarded.
    if (typeof stepBrush === 'function') stepBrush(t);
    critShadowsNow();               // after the last of them that moves an animal
    // A flower cluster near the eye is drawn as its flowers (V4.35, F360).
    // After the brush, whose lean its card carries. 15h-clusters.js: guarded.
    if (typeof stepNearBlooms === 'function') stepNearBlooms(t);
    if (typeof stepHandModels === 'function') stepHandModels(t);   // V4.48, 15j-byhand.js
    if (typeof stepWoodyParts === 'function') stepWoodyParts(t);   // V4.57, 22k-woodyparts.js
    if (typeof stepBlades === 'function') stepBlades(t);           // V5.12, 02r-blades.js
    if (typeof stepRain === 'function') stepRain(t);    // V4.15, 28e-rain.js
    // In this garden's ring round a creature follows it (V4.06). `typeof`-
    // guarded because stepGarden lives in 28b-garden.js, which loads AFTER
    // this chunk — see the note on _loopFault, and tests/test_creature_scale.py
    // TestTheRenderLoopSurvivesItself, which checks this rule mechanically.
    if (typeof stepGarden === 'function') stepGarden(t);
    // 10-inspect.js loads after this chunk, and the loop is already running by
    // then — same forward-reference hazard as wildlifeGroup in 01-core.js.
    if (typeof stepThreads === 'function') stepThreads(t);   // food-web threads
    // V4.10 (F323): the trails, the camera following a creature, its round on
    // the card (10c-rounds.js, also later than this chunk).
    if (typeof stepRounds === 'function') stepRounds(t);
    // V4.12 (F311): a year's growth eased in (05b-grow.js).
    if (typeof stepGrowth === 'function') stepGrowth(t);
    // V2.44 edit animations. Same `typeof` guard and same reason: 17-anim.js
    // loads after this chunk and the loop is already running by then. These
    // tweens own the bridge callback that performs the edit, so a frame that
    // skipped them would drop the user's action, not just its animation.
    if (typeof stepTweens === 'function') stepTweens(t);
    updatePrecip(t);                // falling snow in winter (no-op otherwise)
    stepTip();                      // the name beside the pointer, while it is still true (V5.13)
    if (typeof stepPrograms === 'function' && stepPrograms(performance.now())) return;   // V4.86, 28ga-links.js: its programs are on their way
  } catch (err) {
    _loopFault(err);
  }
  if (own && typeof ownFrame === 'function' && !ownFrame()) return;   // 28h-quick.js: the graphics card has the last one yet
  const come = typeof newcomersWait === 'function' && newcomersWait(performance.now());   // V4.90, 28ga-links.js: what is new to it waits for its program
  const warmed = typeof standWarm === 'function' && standWarm();   // V4.88, 28i-stands.js: the graphics card is given a lot of the month on its way
  if (_cineNext) cineNextUp(lastSceneObj);                         // the Flyover's words, in the first frame that shows their month (F482)
  if (!(typeof softFrame === 'function' && softFrame(t))) renderer.render(scene, camera);      // V5.45, 28p-soft.js: in Fly, what is behind the flower ahead is soft
  _viewNo++;
  if (warmed) warmed();
  if (typeof stepLooks === 'function') stepLooks();                // V5.30, 10d-cometo.js: from where can the animal be seen that the view goes to?
  if (come) come();
});

// ── Why the loop is wrapped (V2.46b) ────────────────────────────────────────
//
// A single throw inside the animation callback used to kill the viewer stone
// dead — not for one frame, forever. three.js's WebGLAnimation is:
//
//     function onAnimationFrame(time, frame) {
//       animationLoop(time, frame);
//       context.requestAnimationFrame(onAnimationFrame);   // ← AFTER the call
//     }
//
// so the re-schedule never happens if the callback throws. You get exactly one
// cleared frame and then nothing, which on screen is a **blank sky-coloured
// window with a perfectly correct HUD sitting on top of it** — because the HUD
// is DOM and was written before the loop ever ran. It reads like "the scene
// failed to build", which is the opposite of what happened.
//
// That is precisely how it shipped in V2.46: splitting 19-roster.js out of
// 07-wildlife.js moved `stepSpotlight` from a chunk that loads BEFORE this one
// to a chunk that loads after, and the unguarded call threw `ReferenceError`
// on the first frame. The `typeof` guard above is the specific fix; this
// wrapper is the general one, because the cost of the failure mode is wildly
// out of proportion to the mistake that causes it.
//
// `renderer.render` stays OUTSIDE the try on purpose: if a step function is
// broken, the right outcome is a scene that still draws (frozen, but visible
// and inspectable), not a black window.
let _loopFaults = 0;
function _loopFault(err) {
  _loopFaults += 1;
  // Report the first few and then go quiet — a per-frame fault would otherwise
  // produce sixty console lines a second and bury its own first occurrence.
  if (_loopFaults <= 3) {
    console.error('scene3d: animation step failed —', err);
    window._pinglog && window._pinglog('animation step failed: ' + err);
  }
}

// How many frames have faulted, for a person asking "is the viewer actually
// running?". Zero is the healthy answer.
window.permaLoopFaults = function () { return _loopFaults; };

// ── Scale rule (V2.35) ──────────────────────────────────────────────────────
// A 10 cm / 1 m rule standing at the origin, for the flower-tuning bench.
//
// "Is that bloom really 7 cm across?" is the question the whole floral-morphology
// pass turns on, and until now the only way to answer it was to believe the
// number. A render with nothing of known size in it gives the eye no purchase:
// every plant looks plausible next to every other plant, because they are all
// scaled by the same wrong factor if the factor is wrong. One object of known
// height fixes that, and it is why field botanists put a ruler in the photo.
//
// Alternating 10 cm bands to 1 m, planted at the design origin. Deliberately
// NOT part of the scene contract — it is a measuring instrument, not something
// the design contains, and it must never appear in a presentation still.
let scaleRule = null;

window.permaSetScaleRule = function (on) {
  if (!scene) return;
  if (scaleRule) { scene.remove(scaleRule); scaleRule = null; }
  if (!on) return;
  scaleRule = new THREE.Group();
  const light = new THREE.MeshBasicMaterial({ color: 0xf4f4ec });
  const dark = new THREE.MeshBasicMaterial({ color: 0x1d2a1d });
  for (let i = 0; i < 10; i++) {
    const band = new THREE.Mesh(
      new THREE.CylinderGeometry(0.012, 0.012, 0.1, 8), i % 2 ? dark : light);
    band.position.set(0, 0.05 + i * 0.1, 0);
    scaleRule.add(band);
  }
  // A 10 cm disc at the foot, so the horizontal scale reads too — a bloom's
  // diameter is the number being judged, and a vertical rule alone answers
  // only half of it.
  const disc = new THREE.Mesh(new THREE.RingGeometry(0.049, 0.05, 32), light);
  disc.rotation.x = -Math.PI / 2;
  disc.position.y = 0.002;
  scaleRule.add(disc);
  scene.add(scaleRule);
};

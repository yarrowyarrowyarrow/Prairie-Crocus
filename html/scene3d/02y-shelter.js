// html/scene3d/02y-shelter.js — a pergola and a cabana, to walk into and to sit in (V5.21, F528).
//
// Part of the Prairie Crocus 3D viewer: a classic script sharing the global
// scope with its siblings (see any chunk's header). No ES import or export.
// Design principle P11 — see docs/DESIGN_PHILOSOPHY.md: a garden is made to be
// sat in, and where a person stays when it rains is under a roof.
//
// Whatever stood in a yard until V5.21 was gone round. These two are gone into, so the
// rest of the viewer asks here, and is answered in the outline the map gives each of
// them, turned as it is turned. They are drawn by 02m-things.js.
//
//   thingFoot(s, terrain)   how high a placed thing stands (any of them)
//   shelterRing(s)          its outline, back edge first: [x east, y north] a corner
//   shelterRooms(sc)        the outlines of what has a floor and a roof: no grass comes
//                           up through it, and no snow lies in it
//   shelterFeet(sc)         the posts that stand in the grass, [x, y, r]
//   shelterFloors(sc)       that floor, for whoever stands on it (SITE_RISES, 02d-kinds.js)
//   shelterWalls(sc)        what he cannot walk through (buildWalkObstacles, 08-modes.js)
//   shelterSeats(sc)        its own bench, as those of 20d-bench.js are
//   shelterWay(b, …)        how he comes to that from where he is: in by the open side
//   shelterClear(at, way, d) how far off the view may be of who is in it, up to its walls and its roof
//   shelterRoofAt(sc, x, y) how high its roof is there, for the rain (28e-rain.js)
//
// The numbers are those it was built with (tools/yard_things/shelter.py;
// tests/test_shelter.py holds the two equal).

const SHELTER = {
  post: 0.14,              // m, square: the pergola's stand in its corners, the cabana's inside its walls
  third: 5.2,              // m long, past which a pergola has a pair in the middle too
  board: 0.021,            // m thick, a cabana's walls
  floor: 0.12,             // m over the ground
  seat: 0.36,              // m from the back wall to the middle line of who sits on its bench
  low: 2.075, slope: 0.17, // its rafters' lower edge at the back wall, and how they rise to the front
  thick: 0.19,             // m of roof over that, to the top of its seams
  eave: [0.22, 0.22, 0.4], // m it hangs over at the sides, behind and in front
  sunk: 0.07,              // m of its frame that the ground may come up to, on a slope
};
const SHELTERS = new Set(['pergola', 'cabana']);
const _shOf = (sc, id) => ((sc && sc.structures) || []).filter((s) => s && (id ? s.struct_id === id : SHELTERS.has(s.struct_id)));
function _shSize(s) { const F = FURNITURE[s.struct_id]; return [Math.max(1, s.size_m || F.size_m), Math.max(1, s.width_m || F.width_m)]; }
// A place on it, `x` along it and `z` to its front, as [east, north].
function _shAt(s, x, z) {
  const t = s.bearing_deg == null ? 0 : (90 - s.bearing_deg) * Math.PI / 180, c = Math.cos(t), d = Math.sin(t);
  return [s.x + x * c + z * d, s.y + x * d - z * c];
}
function shelterRing(s) { const [L, W] = _shSize(s); return [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([x, z]) => _shAt(s, x * L / 2, z * W / 2)); }
function shelterRooms(sc) { return _shOf(sc, 'cabana').map(shelterRing).concat(porchRooms(sc)); }      // and a porch's (V5.36, 02qa-doors.js)

function _shPosts(s) {
  const [L, W] = _shSize(s), room = s.struct_id === 'cabana', a = L / 2 - SHELTER.post / 2 - (room ? SHELTER.board : 0), b = W / 2 - SHELTER.post / 2 - (room ? SHELTER.board : 0);
  return [[-a, b], [a, b], [a, -b], [-a, -b], ...(!room && L > SHELTER.third ? [[0, b], [0, -b]] : [])].map(([x, z]) => _shAt(s, x, z));
}
function shelterFeet(sc) { return _shOf(sc, 'pergola').flatMap((s) => _shPosts(s).map(([x, y]) => [x, y, 0.16])); }

// It stands as high as the ground is in the middle of it, and on a slope as high as its highest corner, but for what its
// frame hides: nobody's lawn comes up through a floor. What is then open under it is its piers'.
function thingFoot(s, terrain) {
  if (!SHELTERS.has(s.struct_id)) return terrainHeightAt(s.x, s.y, terrain);
  const at = [[s.x, s.y], ...shelterRing(s)].map(([x, y]) => groundHeightAt(x, y, terrain) + siteRiseAt(x, y, true));
  return Math.max(at[0], Math.max(...at) - SHELTER.sunk);
}
function shelterFloors(sc) {
  return _shOf(sc, 'cabana').map((s) => {
    const ring = shelterRing(s), xs = ring.map((p) => p[0]), ys = ring.map((p) => p[1]); let level = null;
    // (Its own height is asked for when somebody first stands there: the ground has been shaped by then.)
    return { ring, x0: Math.min(...xs), x1: Math.max(...xs), y0: Math.min(...ys), y1: Math.max(...ys),
             floor: (x, y) => (level === null ? (level = thingFoot(s, sc.terrain || null) + SHELTER.floor) : level) - groundHeightAt(x, y, sc.terrain || null) };
  }).concat(porchFloors(sc), deckFloors(sc));
}

// In the walker's axes, x and z = -y: each post, and a cabana's three walls. Its front is open.
function shelterWalls(sc) {
  const out = porchPosts(sc).concat(deckWalls(sc));      // (and a deck's railing, V5.42)
  for (const s of _shOf(sc)) {
    const room = s.struct_id === 'cabana', posts = _shPosts(s);
    for (const [x, y] of room ? posts.slice(0, 2) : posts) out.push({ x, z: -y, r: SHELTER.post * 0.7 });
    if (room) { const r = shelterRing(s); for (const [p, q] of [[r[3], r[0]], [r[0], r[1]], [r[1], r[2]]]) out.push({ seg: [p[0], -p[1], q[0], -q[1]], r: 0.05 }); }
  }
  return out;
}
// He sits on it as on any other, and looks out of the open side. Clicked from there alone: `room`.
function shelterSeats(sc) {
  return _shOf(sc, 'cabana').map((s) => {
    const t = s.bearing_deg == null ? 0 : (90 - s.bearing_deg) * Math.PI / 180, [L, W] = _shSize(s), [x, y] = _shAt(s, 0, SHELTER.seat - W / 2);
    return { x, z: -y, y: thingFoot(s, sc.terrain || null) + SHELTER.floor, turn: t, front: [Math.sin(t), Math.cos(t)], side: [Math.cos(t), -Math.sin(t)],
             long: Math.max(0.8, L - 0.3), deep: 0.5, high: FURNITURE.bench.height_m, room: { half: L / 2, door: W - SHELTER.seat } };
  });
}
// Where he goes first, as [along the bench, ahead of it], he being `mine` along and `ahead` of it: nowhere, when he is in it.
function shelterWay(b, mine, ahead, along) {
  const { half, door } = b.room, open = Math.max(0, half - 0.7), past = (mine < 0 ? -1 : 1) * (half + 0.7), way = [];
  if (Math.abs(mine) < half && ahead > -SHELTER.seat && ahead < door) return way;
  if (ahead < -SHELTER.seat && Math.abs(mine) < half + 0.6) way.push([past, -SHELTER.seat - 0.6]);       // from behind it, past its corner
  if (ahead < door) way.push([past, door + 0.6]);                                                          // along its side
  way.push([Math.max(-open, Math.min(open, along)), door + 0.3]);
  return way;
}
// From `at` along the unit vector `way`, both in the viewer's axes, for as much of `d` as nothing is in between.
function shelterClear(at, way, d) {
  d = porchClear(at, way, d);
  for (const s of _shOf(lastSceneObj, 'cabana')) {
    const [L, W] = _shSize(s), t = s.bearing_deg == null ? 0 : (90 - s.bearing_deg) * Math.PI / 180, c = Math.cos(t), k = Math.sin(t);
    const own = (e, n) => [e * c + n * k, e * k - n * c], [x, z] = own(at.x - s.x, -at.z - s.y), [ux, uz] = own(way.x, -way.z);
    if (Math.abs(x) > L / 2 || Math.abs(z) > W / 2) continue;
    const y = at.y - thingFoot(s, lastTerrain), out = uz > 0 ? (W / 2 - z) / uz : Infinity;                // (past the open side there are no walls)
    for (const far of [ux ? ((ux > 0 ? L : -L) / 2 - x) / ux : Infinity, uz < 0 ? (-W / 2 - z) / uz : Infinity]) if (far < out) d = Math.min(d, Math.max(0, far - 0.25));
    const up = way.y - SHELTER.slope * uz, roof = up > 0 ? (SHELTER.low + (z + W / 2) * SHELTER.slope - y) / up : Infinity;
    if (z + uz * roof < W / 2 + SHELTER.eave[2]) d = Math.min(d, Math.max(0, roof - 0.2));
  }
  return d;
}
function shelterRoofAt(sc, x, y) {
  for (const s of _shOf(sc, 'cabana')) {
    const [L, W] = _shSize(s), [ox, oy] = _shAt(s, 0, 0), [ax, ay] = _shAt(s, 1, 0), [bx, by] = _shAt(s, 0, 1), dx = x - ox, dy = y - oy;
    const along = dx * (ax - ox) + dy * (ay - oy), z = dx * (bx - ox) + dy * (by - oy), [side, back, front] = SHELTER.eave;
    if (Math.abs(along) < L / 2 + side && z > -W / 2 - back && z < W / 2 + front) return thingFoot(s, sc.terrain || null) + SHELTER.low + (z + W / 2) * SHELTER.slope + SHELTER.thick;
  }
  return null;
}

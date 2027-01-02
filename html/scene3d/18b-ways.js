// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC script by
// the bootstrap in scene3d.html (the list is scene3d/chunks.js); it shares the
// global scope with its siblings, so load ORDER is dependency order. Do not add
// ES `import`/`export` here.
//
// ── The way past a house (V5.30, F569) ──────────────────────────────────────
//
// An animal goes from one plant of its round to the next, and between the two stands the
// house as often as not. A house was a circle about its corners that pushed the animal out
// again (V2.46), and that went wrong twice. Two neighbours' circles overlap, and whoever
// came into the notch between them stayed there for good, flying on the spot: in its first
// minute that was seven of the 22 animals of the example yard in July. And a plant by a
// wall lay inside the circle, so whoever was on its way there went through the house.
//
//   * **A house is its walls** (buildCritterObstacles, 08-modes.js), as it is to the walker.
//   * **Before it sets off an animal looks for the way** (wayPast): the shortest one round
//     the corners, or over the roof where that is shorter for one that flies. A garden
//     insect keeps low and a bird does not mind: that is what `climbs` says, an estimate.
//   * **Over a fence, a wall or a hedge it goes over the top**, and not through the boards.
//   * critterAim says what it heads for now: a corner, or at last the plant itself. What
//     takes much longer than it should is looked for anew from where the animal is.

const WAYS = {
  out: 0.4,                              // m: how far off a corner it goes round it
  over: 0.35, before: 0.5,               // m: and how far above a roof or a fence it passes, and how far before it it is up there
  low: 0.5,                              // m above the ground, at least, on a way round
  climbs: { insect: 2.2, flier: 0.8, hover: 0.8, perch: 0.5, soar: 0.2, walk: 0, ground: 0 },        // so many metres of the way a metre up, or down, is worth; 0: it does not fly
};

// Where the way from p to q goes through a ring of [x, z]: [in, out], as shares of the way; or null. To a plant that
// stands a little way inside an outline there is no out, and that is no wall to who goes there.
function wayThrough(ring, p, q) {
  const dx = q.x - p.x, dz = q.z - p.z;
  let lo = Infinity, hi = -Infinity;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const ax = ring[j][0] - p.x, az = ring[j][1] - p.z, ex = ring[i][0] - ring[j][0], ez = ring[i][1] - ring[j][1], D = dx * ez - dz * ex;
    if (Math.abs(D) < 1e-9) continue;
    const s = (ax * ez - az * ex) / D, t = (ax * dz - az * dx) / D;
    if (s > 0 && s < 1 && t >= 0 && t <= 1) { lo = Math.min(lo, s); hi = Math.max(hi, s); }
  }
  return lo < hi ? [lo, hi] : null;
}
function wayInside(ring, x, z) {
  let is = false;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const [ax, az] = ring[j], [bx, bz] = ring[i];
    if ((az > z) !== (bz > z) && x < (bx - ax) * (z - az) / (bz - az) + ax) is = !is;
  }
  return is;
}
// The places to go round a house by: so far out from each corner that juts out.
function wayCorners(ring, out) {
  const n = ring.length, C = [];
  let area = 0;
  for (let i = 0, j = n - 1; i < n; j = i++) area += ring[j][0] * ring[i][1] - ring[i][0] * ring[j][1];
  const s = area < 0 ? -1 : 1;           // which way round it was drawn
  for (let i = 0; i < n; i++) {
    const a = ring[(i + n - 1) % n], b = ring[i], c = ring[(i + 1) % n];
    const ux = b[0] - a[0], uz = b[1] - a[1], vx = c[0] - b[0], vz = c[1] - b[1], u = Math.hypot(ux, uz), v = Math.hypot(vx, vz);
    if (u < 1e-6 || v < 1e-6 || s * (ux * vz - uz * vx) < 0.02 * u * v) continue;
    const mx = s * (uz / u + vz / v), mz = -s * (ux / u + vx / v), k = Math.min(2 * out / (mx * mx + mz * mz), 2 * out);
    C.push({ x: b[0] + k * mx, z: b[1] + k * mz });
  }
  return C;
}

// From a to b ({x, y, z}): the places to go by, in their order, and none where nothing is in the way. `walls`: {houses: [{ring, top}],
// lines: [[x, z, x, z, top]]}. `climbs`: WAYS.climbs. `ground(x, z)`: how high the ground is there.
function wayPast(a, b, walls, climbs, ground) {
  const far = (p, q) => Math.hypot(q.x - p.x, q.z - p.z), mix = (p, q, s) => ({ x: p.x + (q.x - p.x) * s, y: p.y + (q.y - p.y) * s, z: p.z + (q.z - p.z) * s });
  // Over what lies from `s` to `t` of the way from p to q, at the height y: up before it, and down when it is behind.
  const across = (p, q, over, y) => over.flatMap(([s, t]) => [s - WAYS.before / (far(p, q) || 1e-6), t + WAYS.before / (far(p, q) || 1e-6)]).sort((s, t) => s - t)
    .map((s) => ({ ...mix(p, q, Math.max(0, Math.min(1, s))), y, over: true }));
  const houses = walls.houses.filter((h) => h.top > Math.min(a.y, b.y));                            // (it flies over the others whichever way it goes)
  const hit = [];
  for (const h of houses) {
    const t = wayThrough(h.ring, a, b);
    if (t && Math.min(mix(a, b, t[0]).y, mix(a, b, t[1]).y) < h.top + 0.1) hit.push([t[0], t[1], h.top]);
  }
  let way = [];
  if (hit.length) {
    // Round: the shortest way from corner to corner (A*).
    const N = [a, b], free = (p, q) => !houses.some((h) => wayThrough(h.ring, p, q));
    for (const h of houses) for (const p of h.corners || (h.corners = wayCorners(h.ring, WAYS.out))) if (!walls.houses.some((o) => o !== h && wayInside(o.ring, p.x, p.z))) N.push(p);
    const cost = N.map(() => Infinity), of = [], done = [];
    cost[0] = 0;
    for (;;) {
      let i = -1;
      for (let k = 0; k < N.length; k++) if (!done[k] && cost[k] < Infinity && (i < 0 || cost[k] + far(N[k], b) < cost[i] + far(N[i], b))) i = k;
      if (i < 0 || i === 1) break;
      done[i] = true;
      for (let k = 1; k < N.length; k++) {
        const c = cost[i] + far(N[i], N[k]);
        if (!done[k] && c < cost[k] && free(N[i], N[k])) { cost[k] = c; of[k] = i; }
      }
    }
    const L = far(a, b) || 1e-6, top = Math.max(...hit.map((t) => t[2])) + WAYS.over;
    if (climbs > 0 && L + climbs * (Math.max(0, top - a.y) + Math.max(0, top - b.y)) < cost[1]) {                 // over the roof
      way = across(a, b, [[Math.min(...hit.map((t) => t[0])), Math.max(...hit.map((t) => t[1]))]], top);
    } else if (cost[1] < Infinity) {
      for (let i = of[1]; i > 0; i = of[i]) way.unshift({ x: N[i].x, z: N[i].z, y: a.y + (b.y - a.y) * cost[i] / cost[1] });
      for (const p of way) p.y = climbs > 0 ? Math.max(p.y, ground(p.x, p.z) + WAYS.low) : ground(p.x, p.z);
    }
  }
  if (!(climbs > 0) || !walls.lines.length) return way;
  const all = [a, ...way, b], out = [];
  for (let i = 1; i < all.length; i++) {
    const p = all[i - 1], q = all[i], dx = q.x - p.x, dz = q.z - p.z, over = [];
    let high = -Infinity;
    for (const [x0, z0, x1, z1, top] of walls.lines) {
      const ex = x1 - x0, ez = z1 - z0, D = dx * ez - dz * ex;
      if (Math.abs(D) < 1e-9) continue;
      const s = ((x0 - p.x) * ez - (z0 - p.z) * ex) / D, t = ((x0 - p.x) * dz - (z0 - p.z) * dx) / D;
      if (s > 0 && s < 1 && t >= 0 && t <= 1 && mix(p, q, s).y < top + 0.15) { over.push([s, s]); high = Math.max(high, top); }
    }
    out.push(...across(p, q, over, high + WAYS.over));
    if (i < all.length - 1) out.push(all[i]);
  }
  return out;
}

// The walls of the yard that stands, in the viewer's metres.
let _waysOf = null, _waysNow = null;
function waysNow() {
  if (_waysOf === critterObstacles && _waysNow) return _waysNow;
  const lines = [], sc = lastSceneObj || {};
  for (const l of sc.lines || []) {
    if (!_WALK_LINES.has(l.kind) || !(l.height_m > 0)) continue;
    const P = l.points || [];
    for (let i = 1; i < P.length; i++) lines.push([P[i - 1][0], -P[i - 1][1], P[i][0], -P[i][1], terrainHeightAt((P[i - 1][0] + P[i][0]) / 2, (P[i - 1][1] + P[i][1]) / 2, lastTerrain) + l.height_m]);
  }
  _waysOf = critterObstacles;
  return (_waysNow = { houses: critterObstacles.filter((o) => o.ring), lines });
}

// What an animal that is on its way to `to` heads for now: a place by which it gets past a wall, and then `to` itself.
// Nothing, when it has looked for the way again and again and does not get there: it is better off at its next plant.
function critterAim(c, to, dt) {
  const at = c.pos, W = waysNow();
  let w = c.way;
  if (!w || w.ri !== c.ri || w.of !== W || (w.left -= dt) < 0) {
    const tries = w && w.ri === c.ri && w.of === W ? w.tries + 1 : 0;
    if (tries > 2) { c.way = null; return null; }
    const by = wayPast(at, to, W, WAYS.climbs[c.goes ? 'insect' : c.anim] ?? 1, (x, z) => terrainHeightAt(x, -z, lastTerrain));
    let long = 0, p = at;
    for (const q of [...by, to]) { long += Math.hypot(q.x - p.x, q.y - p.y, q.z - p.z); p = q; }
    w = c.way = { ri: c.ri, of: W, by, tries, left: 6 + 2.5 * long / ((_WILD_MOVE[c.anim] || _WILD_MOVE.flier).spd * c.speed) };
  }
  while (w.by.length) {
    const p = w.by[0], q = w.by[1] || to, d = Math.hypot(p.x - at.x, p.z - at.z);
    if (p.over ? d > 0.5 || (c.goes && at.y < p.y - 0.3) : d > 0.6 && !(d < 1.6 && !W.houses.some((h) => at.y < h.top && wayThrough(h.ring, at, q)))) break;
    w.by.shift();
  }
  return w.by[0] || to;
}

// A stem in its way (V5.41). `resolveCritterCollision` sends an animal straight out of what it has walked into, and of a step into
// the middle of a stem that leaves nothing: a grouse stood with its breast to a dogwood, and before a hedge until it gave up. So it
// goes along it with what is left of its step, from (x, z), and by the same hand until it is past: two stems side by side would send
// it from one to the other. And who is inside of one comes out of it about as fast as it goes, and not in one frame. True, and
// `way` is where it went, when something was in its way.
function wayRound(c, x, z, step, to, dt, way) {
  const at = c.pos, px = x + step * way.x, pz = z + step * way.z;
  let nx = at.x - px, nz = at.z - pz, n = Math.hypot(nx, nz);
  if (n < 1e-6 || step <= 0) { if (c.hand && (c.handFor -= dt) <= 0) c.hand = 0; return false; }
  for (let i = 0; i < 3 && n > 1e-6; i++) {
    nx /= n; nz /= n;
    if (!c.hand) { const along = nx * way.z - nz * way.x; c.hand = Math.abs(along) > 0.05 ? Math.sign(along) : c.seed % 2 ? 1 : -1; }
    const tx = -nz * c.hand, tz = nx * c.hand, left = step - ((at.x - x) * tx + (at.z - z) * tz);
    if (left < 1e-6) break;
    const qx = at.x + left * tx, qz = at.z + left * tz;
    at.x = qx; at.z = qz; resolveCritterCollision(at, c.bodyR, to);
    nx = at.x - qx; nz = at.z - qz; n = Math.hypot(nx, nz);
  }
  c.handFor = 0.5;
  const dx = at.x - x, dz = at.z - z, d = Math.hypot(dx, dz), k = Math.min(1, 1.4 * step / (d || 1));
  at.x = x + k * dx; at.z = z + k * dz;
  if (d > 1e-6) way.set(dx / d, 0, dz / d);
  return true;
}

if (typeof module !== 'undefined') module.exports = { WAYS, wayThrough, wayInside, wayCorners, wayPast, wayRound };

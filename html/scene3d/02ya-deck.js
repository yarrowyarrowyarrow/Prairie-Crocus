// html/scene3d/02ya-deck.js — a deck that stands at a height (V5.42, F344).
//
// Part of the Prairie Crocus 3D viewer: a classic script sharing the global
// scope with its siblings (see any chunk's header). No ES import or export.
//
// A deck was a mat of boards a hand over the lawn, whatever it is in the yard (the owner,
// 17 December 2026: "I want the platform to be raised"). How high it is a person says by the
// steps up to it (`deck_cm`, src/yard_kinds.py). Where its stairs go, which of its edges are
// open and where the house has a door out to it are src/decks.py's. Worked out here is what
// the viewer alone knows, for the ground is shaped here: how high its floor is, how many
// steps that makes, and where one could fall off it.
//
//   deckLevel(s, terrain)      how high its floor is: liesOn (02n-lie.js) asks, and all that is on it asks there
//   deckBuilt(s, …)            what carries it, its railing and its stairs, in one drawing (_deckBoards, 02d-kinds.js)
//   deckDark(group, s, …)      the dark under its floor, and the bare ground there
//   deckSteps(s, terrain)      its stairs: [[from, to (m out), how high], …]
//   deckRails(s, terrain)      where its railing runs: [[x, y], …] each
//   deckFloors, deckWalls(sc)  what one goes up by, and what he cannot walk through (02y-shelter.js)
//   deckSolids(sc)             what an animal goes round, or over (buildCritterObstacles, 08-modes.js)
//   deckSnow, deckKept(sc)     its stairs as snow lies on them, and the way in that is shovelled (02j-snow.js, 02qa-doors.js)
//   deckFloorAt(at, terrain)   how high one stands out of a place in a wall, or null where no such deck is
//   deckWindows(bld, …)        a house's windows, up with the floor that is in there
//   deckDoor, glassDoor, glassDoorPlain     the door out to it
//
// One of these is a scene's surface with `level` (src/scene_kinds.py). A deck of one step
// lies with the ground as it did, and deckEdge (02n-lie.js) closes it in.
//
// Heights and lengths are in metres, and estimates that look like a deck here: src/decks.py
// says where the two that were read are from. Nothing is told of what may be built.
const DECK = {
  least: 0.12,                                            // its floor over the highest of the ground under it
  joist: 0.19, beam: 0.2, post: 0.14, in: 0.24, apart: 2.4, each_joist: 0.5,      // the boards round what carries its floor, the beam under them, and its posts: how thick, how far in from the edge, how far from one to the next at most; and from joist to joist
  falls: 0.6, high: 0.92, from: 1.8, stem: 0.09, back: 0.07,     // a railing: from what drop there is one, how high its cap is, from post to post, how thick they are, and how far in they stand
  bar: 0.034, each: 0.125, cap: 0.135,                    // its bars, from one to the next, and how wide its cap is
  hand: 3,                                                // as many treads, which is four steps up, have a handrail
  hop: 0.42,                                              // up or down an open edge as high as this he goes as it is, and by the stairs where it is higher
  tread: 0.036, nose: 0.022, most: 9,                     // how thick a tread is, how far it stands out over the next, and the most there are
  inside: 0.3,                                            // where the floor of a house is else, over its level (FLOOR_M, src/scene_house.py)
};
const _dkOf = (sc) => ((sc && sc.surfaces) || []).filter((s) => s.level && s.lift_m > 0 && (s.ring || []).length > 2);

// ── how high ────────────────────────────────────────────────────────────────

// As high as it was said to be over the middle of the ground under it, and clear of the highest of that.
function deckLevel(s, terrain) {
  if (!terrain) return Math.max(s.lift_m, DECK.least);
  const at = [], n = s.ring.length;
  s.ring.forEach(([x, y], i) => { const [p, q] = s.ring[(i + 1) % n], m = Math.max(1, Math.ceil(Math.hypot(p - x, q - y) / 0.8)); for (let k = 0; k < m; k++) at.push(landHeightAt(x + (p - x) * k / m, y + (q - y) * k / m, terrain)); });
  const lo = Math.min(...at), hi = Math.max(...at);
  return Math.max((lo + hi) / 2 + s.lift_m, hi + DECK.least);
}
// Where one stands on it.
function _dkTop(s, terrain) { return deckLevel(s, terrain) + _SITE_LIFT_M * (SURFACE_LOOK.deck.rank + 1); }
// How high one stands out of a place in a wall, `[x, y, out x, out y]`, where such a deck is before it.
function deckFloorAt(at, terrain) {
  const [x, y] = _drAt(at, 0, 0.3), r = SITE_RISES.find((q) => q.deck && x >= q.x0 && x <= q.x1 && y >= q.y0 && y <= q.y1 && _inRing(x, y, q.ring));
  return r ? groundHeightAt(x, y, terrain) + r.lift + r.over(x, y) : null;
}

// ── its edges and its stairs ────────────────────────────────────────────────

// The way out over an edge of it, and how far (x, y) is from a stretch.
function _dkOut(ax, ay, bx, by, ring) {
  const l = Math.hypot(bx - ax, by - ay) || 1e-6, nx = (by - ay) / l, ny = -(bx - ax) / l;
  return _inRing((ax + bx) / 2 + nx * 0.05, (ay + by) / 2 + ny * 0.05, ring) ? [-nx, -ny] : [nx, ny];
}
function _dkOff(x, y, [ax, ay], [bx, by]) { const dx = bx - ax, dy = by - ay, k = Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy || 1))); return Math.hypot(x - ax - dx * k, y - ay - dy * k); }
// What one would step down to at a place: the ground, or another deck.
function _dkDown(x, y, terrain) { return groundHeightAt(x, y, terrain) + siteRiseAt(x, y, true); }

// How far one would fall off each open stretch of its edge, every half metre of it: [[[x, y], drop], …] each.
function _dkFalls(s, terrain) {
  const top = _dkTop(s, terrain);
  return (s.open || []).map(([ax, ay, bx, by]) => {
    const out = _dkOut(ax, ay, bx, by, s.ring), m = Math.max(2, Math.ceil(Math.hypot(bx - ax, by - ay) / 0.5));
    return Array.from({ length: m + 1 }, (_, k) => { const x = ax + (bx - ax) * k / m, y = ay + (by - ay) * k / m; return [[x, y], top - _dkDown(x + out[0] * 0.3, y + out[1] * 0.3, terrain)]; });
  });
}
const _dkRailed = (falls) => Math.max(...falls.map((f) => f[1])) > DECK.falls;
// Where there is a railing: along what of its edge is open and falls away more than `falls` anywhere. One run goes on
// round a corner; it ends a post's half width short of a wall and of the stairs.
function deckRails(s, terrain) {
  const falls = _dkFalls(s, terrain), runs = [], near = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1]) < 0.03;
  for (const [i, [ax, ay, bx, by]] of (s.open || []).entries()) {
    if (!_dkRailed(falls[i])) continue;
    const out = _dkOut(ax, ay, bx, by, s.ring);
    const last = runs[runs.length - 1], side = { a: [ax, ay], b: [bx, by], out };
    if (last && near(last[last.length - 1].b, side.a)) last.push(side); else runs.push([side]);
  }
  // (Its edges begin somewhere: what ends where the first begins goes before it.)
  if (runs.length > 1 && near(runs[runs.length - 1][runs[runs.length - 1].length - 1].b, runs[0][0].a)) runs[0].unshift(...runs.pop());
  const turn = (p, u, v) => { const k = DECK.back / Math.max(0.3, 1 + u[0] * v[0] + u[1] * v[1]); return [p[0] - (u[0] + v[0]) * k, p[1] - (u[1] + v[1]) * k]; };
  return runs.map((run) => {
    const n = run.length, shut = n > 2 && near(run[n - 1].b, run[0].a), end = (p, side, way) => { const l = Math.hypot(side.b[0] - side.a[0], side.b[1] - side.a[1]) || 1, k = way * DECK.stem / 2 / l; return [p[0] - side.out[0] * DECK.back + (side.b[0] - side.a[0]) * k, p[1] - side.out[1] * DECK.back + (side.b[1] - side.a[1]) * k]; };
    const pts = [shut ? turn(run[0].a, run[n - 1].out, run[0].out) : end(run[0].a, run[0], 1)];
    for (let i = 1; i < n; i++) pts.push(turn(run[i].a, run[i - 1].out, run[i].out));
    pts.push(shut ? pts[0].slice() : end(run[n - 1].b, run[n - 1], -1));
    return pts;
  });
}

// As many as the ground before it asks for: nobody's step is more than a door's is (DOORS, 02qa-doors.js).
function deckSteps(s, terrain) {
  if (!s.stairs) return [];
  const at = s.stairs, half = at[4] / 2 - 0.1, top = _dkTop(s, terrain), { rise, tread } = DOORS, foot = (out) => Math.min(...[-half, 0, half].map((t) => _dkDown(..._drAt(at, t, out), terrain)));
  let n = 0, up = 0; for (; n < DECK.most; n++) { up = top - foot(n * tread + 0.08); if (up <= (n + 1) * rise + 0.02) break; }
  return Array.from({ length: n }, (_, k) => [k * tread, (k + 1) * tread, top - (k + 1) * up / (n + 1)]);
}

// ── what is built ───────────────────────────────────────────────────────────

function deckBuilt(s, terrain, snow) {
  const { geos, mat, inset } = deckEdge(s.ring, s.lift_m, terrain, snow, liesOn(s), DECK.joist), top = _dkTop(s, terrain), low = top - 0.04 - DECK.joist, ground = ([x, y]) => groundHeightAt(x, y, terrain);
  // A board from `a` to `b`, `[x, y]` each, its under side at `za` and at `zb`, `h` high and `w` thick: on end, `stand`. What
  // is near the ground is darker there (`aFace`, 02i-uprights.js), so each says how far over it the board is.
  const board = (a, b, za, zb, h, w, n, stand) => {
    const on = (x, y) => (Math.abs(x - a[0]) + Math.abs(y - a[1]) < 1e-6 ? za : zb), g = mat ? uprightBox(a[0], a[1], b[0], b[1], terrain, 0, h, w, !!stand, n, on) : _boxBetween(a[0], a[1], b[0], b[1], terrain, 0, h, w, 0, on), f = g.attributes.aFace;
    if (f) { const up = za - ground(a); for (let i = 0; i < f.count; i++) f.setZ(i, f.getZ(i) + up); }
    geos.push(g); return g;
  };
  const stood = [], post = ([x, y], [ux, uy], from, to, w, n) => { if (to - from < 0.03 || stood.some((p) => Math.hypot(p[0] - x, p[1] - y) < w && p[2] === w)) return; stood.push([x, y, w]); board([x - ux * w / 2, y - uy * w / 2], [x + ux * w / 2, y + uy * w / 2], from, from, to - from, w, n, true); };
  const way = (a, b) => { const l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1e-6; return [(b[0] - a[0]) / l, (b[1] - a[1]) / l, l]; }, mix = (a, b, k) => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k];

  // Its posts stand under the sides away from the house, for that is where the beam is: along the wall the house carries it.
  // One by itself has them under its two long sides.
  const edge = inset(0), rim = inset(DECK.in), n = edge.length, free = [...(s.open || []).map(([ax, ay, bx, by]) => [(ax + bx) / 2, (ay + by) / 2]), ...(s.stairs ? [s.stairs] : [])];
  const sides = edge.map((p, i) => { const q = edge[(i + 1) % n], [ux, uy, l] = way(p, q); return { l, out: [uy, -ux], open: free.some(([x, y]) => _dkOff(x, y, p, q) < 0.05) }; });
  const held = sides.some((e) => !e.open), long = sides.reduce((a, b) => (b.l > a.l ? b : a)), back = held ? sides.reduce((a, e) => (e.open ? a : [a[0] + e.out[0] * e.l, a[1] + e.out[1] * e.l]), [0, 0]) : long.out, size = Math.hypot(...back) || 1;
  sides.forEach((e, i) => {
    const k = (e.out[0] * back[0] + e.out[1] * back[1]) / size; if (!e.open || (held ? k > -0.5 : Math.abs(k) < 0.5)) return;
    const a = rim[i], b = rim[(i + 1) % n], u = way(a, b), m = Math.max(1, Math.ceil(u[2] / DECK.apart)), at = Array.from({ length: m + 1 }, (_, j) => mix(a, b, j / m)), beam = low - Math.max(...at.map(ground)) > DECK.beam + 0.16 ? DECK.beam : 0, past = DECK.in - 0.08;
    if (beam) board([a[0] - u[0] * past, a[1] - u[1] * past], [b[0] + u[0] * past, b[1] + u[1] * past], low - beam, low - beam, beam, 0.115, 4 * i);
    at.forEach((p, j) => post(p, u, ground(p) - 0.05, low - beam, DECK.post, i + j));
  });

  // What its floor lies on, as one sees it from beside a high one: joists from the house out to the beam.
  const [jx, jy] = size < 0.3 ? long.out : back.map((v) => v / size), rows = inset(0.07), us = rows.map(([x, y]) => y * jx - x * jy), lo = Math.min(...us), wide = Math.max(...us) - lo, joists = Math.max(1, Math.round(wide / DECK.each_joist));
  for (let j = 1; j < joists; j++) {
    const u = lo + wide * j / joists, cuts = [];
    rows.forEach(([x, y], i) => { const [p, q] = rows[(i + 1) % n], a = us[i], c = us[(i + 1) % n]; if ((a > u) !== (c > u)) { const t = (u - a) / (c - a); cuts.push((x + (p - x) * t) * jx + (y + (q - y) * t) * jy); } });
    cuts.sort((a, c) => a - c);
    for (let i = 0; i + 1 < cuts.length; i += 2) if (cuts[i + 1] - cuts[i] > 0.1) { const at = (v) => [v * jx - u * jy, v * jy + u * jx]; board(at(cuts[i]), at(cuts[i + 1]), low + 0.01, low + 0.01, DECK.joist - 0.015, 0.038, j); }
  }

  // From one post of a railing to the next: two rails and the bars between them, over a floor that is at `za` and at `zb`.
  const bars = (a, b, za, zb, i) => {
    const [ux, uy, l] = way(a, b), under = DECK.high - 0.038, m = Math.max(1, Math.round((l - DECK.stem) / DECK.each)), h = DECK.bar / 2;
    board(a, b, za + under - 0.089, zb + under - 0.089, 0.089, 0.038, i); board(a, b, za + 0.08, zb + 0.08, 0.089, 0.038, i + 2);
    for (let j = 1; j < m; j++) { const t = DECK.stem / 2 + (l - DECK.stem) * j / m, p = mix(a, b, t / l), z = za + (zb - za) * t / l; board([p[0] - ux * h, p[1] - uy * h], [p[0] + ux * h, p[1] + uy * h], z + 0.12, z + 0.12, under - 0.16, DECK.bar, i + j, true); }
  };
  deckRails(s, terrain).forEach((pts, r) => {
    for (let i = 0; i + 1 < pts.length; i++) {
      const a = pts[i], b = pts[i + 1], [ux, uy, l] = way(a, b), m = Math.max(1, Math.ceil(l / DECK.from)), past = DECK.cap / 2, turns = pts.length > 2 && Math.hypot(pts[0][0] - pts[pts.length - 1][0], pts[0][1] - pts[pts.length - 1][1]) < 1e-6;
      for (let j = 0; j <= m; j++) { post(mix(a, b, j / m), [ux, uy], top, top + DECK.high - 0.038, DECK.stem, r + i + j); if (j) bars(mix(a, b, (j - 1) / m), mix(a, b, j / m), top, top, 5 * i + j); }
      // At a corner one cap runs over the end of the next.
      const from = i || turns ? past : -DECK.stem / 2 - 0.01, to = i + 2 < pts.length || turns ? past : DECK.stem / 2 + 0.01;
      board([a[0] + ux * from, a[1] + uy * from], [b[0] + ux * to, b[1] + uy * to], top + DECK.high - 0.038, top + DECK.high - 0.038, 0.038, DECK.cap, 3 * i + 1);
    }
  });

  // Its stairs: treads of two boards, closed behind, between two boards on edge.
  const steps = deckSteps(s, terrain); if (!steps.length) return { geos, mat };
  const at = s.stairs, w = at[4], P = (t, out) => _drAt(at, t, out), m = (top - steps[0][2]) / DOORS.tread, last = steps.length * DOORS.tread, noses = (out) => top - m * Math.max(0, out), half = w / 2 - 0.04;
  steps.forEach(([from, to, z], k) => {
    const d = (to + DECK.nose - from - 0.008) / 2, down = k + 1 < steps.length ? steps[k + 1][2] : Math.min(ground(P(-half, to)), ground(P(half, to))) - 0.04;
    for (const c of [from + d / 2, from + 1.5 * d + 0.008]) board(P(-half, c), P(half, c), z - DECK.tread, z - DECK.tread, DECK.tread, d, 2 * k + (c > from + d ? 1 : 0));
    board(P(-half, to - 0.012), P(half, to - 0.012), down, down, z - DECK.tread - down, 0.02, k + 3);
  });
  for (const e of [-1, 1]) {
    // (Cut plumb at both its ends, its upper edge along the noses.)
    const t = e * (w / 2 - 0.02), a = P(t, 0.03), b = P(t, last + 0.03), g = board(a, b, 0, 0, 1, 0.04, 6 + e), p = g.attributes.position, f = g.attributes.aFace, foot = ground(b) - 0.05, hi = [noses(0.03) + 0.02, noses(last + 0.03) + 0.02], lo = [hi[0] - 0.3, Math.max(hi[1] - 0.3, foot)];
    for (let i = 0; i < p.count; i++) { const k = Math.hypot(p.getX(i) - a[0], -p.getZ(i) - a[1]) > last / 2 ? 1 : 0, up = p.getY(i) > 0.5; p.setY(i, up ? hi[k] : lo[k]); if (f) f.setXYZW(i, f.getX(i), up ? hi[k] - lo[k] : 0, (up ? hi[k] : lo[k]) - foot, 0); }
    g.computeVertexNormals();
  }
  if (steps.length >= DECK.hand) for (const e of [-1, 1]) {
    const t = e * (w / 2 + DECK.stem / 2), a = P(t, -DECK.back), to = last - 0.06, b = P(t, to), u = way(a, b), under = DECK.high - 0.038, end = P(t, to + 0.13), z = noses(to);
    post(a, u, top, top + under, DECK.stem, 1); post(b, u, ground(b) - 0.04, z + under, DECK.stem, 2); bars(a, b, top, z, 7 + e);
    board(P(t, -DECK.back + 0.03), end, top + under, noses(to + 0.13) + under, 0.038, DECK.cap * 0.72, 9 + e);
  }
  return { geos, mat };
}

// Its floor from below, where no sun comes: between the joists it is dark. And nothing grows under one: bare ground, and
// dark, as round a fire (02n-lie.js).
function deckDark(group, s, terrain, month) {
  const geo = drapedShape(s.ring, null, _dkTop(s, terrain) - 0.036, 1), ix = geo.index, mat = SITE_MATS.under_deck || (SITE_MATS.under_deck = new THREE.MeshStandardMaterial({ color: 0x4d3d2e, roughness: 1 }));
  for (let i = 0; i < ix.count; i += 3) { const a = ix.getX(i); ix.setX(i, ix.getX(i + 1)); ix.setX(i + 1, a); }
  geo.computeVertexNormals(); const mesh = new THREE.Mesh(geo, mat); mesh.name = 'deck_under'; group.add(mesh);
  if (typeof QUALITY === 'undefined' || QUALITY === 0 || seasonSnow(month)) return;
  _surfaceMesh(group, s.ring, 'scorch', siteMat('scorch', month), terrain, 'under-deck');
}

// ── who comes to it ─────────────────────────────────────────────────────────

const _dkRow = (ring, more) => { const xs = ring.map((p) => p[0]), ys = ring.map((p) => p[1]); return Object.assign({ ring, x0: Math.min(...xs), x1: Math.max(...xs), y0: Math.min(...ys), y1: Math.max(...ys) }, more); };
// Its stairs, as SITE_RISES has them (02d-kinds.js). How high each tread is is asked when somebody first stands there: the
// ground has been shaped by then.
function deckFloors(sc) {
  const t = (sc && sc.terrain) || null;
  return _dkOf(sc).filter((s) => s.stairs).map((s) => {
    const at = s.stairs, half = at[4] / 2, far = DECK.most * DOORS.tread; let steps = null;
    return _dkRow([[-half, 0], [half, 0], [half, far], [-half, far]].map(([a, b]) => _drAt(at, a, b)), { floor: (x, y) => {
      const z = (x - at[0]) * at[2] + (y - at[1]) * at[3], on = (steps = steps || deckSteps(s, t)).find((r) => z >= r[0] && z < r[1]);
      return on ? Math.max(0, on[2] - groundHeightAt(x, y, t)) : 0;
    } });
  });
}
// In the walker's axes, x and z = -y: its railing, its handrails, and an edge without one that is higher than a hop.
function deckWalls(sc) {
  const t = (sc && sc.terrain) || null, out = [], run = (p, q, r) => out.push({ seg: [p[0], -p[1], q[0], -q[1]], r: r || DECK.stem / 2 });
  for (const s of _dkOf(sc)) {
    for (const f of _dkFalls(s, t)) if (!_dkRailed(f)) for (let i = 1; i < f.length; i++) if (Math.max(f[i - 1][1], f[i][1]) > DECK.hop) run(f[i - 1][0], f[i][0], 0.02);
    for (const pts of deckRails(s, t)) for (let i = 1; i < pts.length; i++) run(pts[i - 1], pts[i]);
    const n = deckSteps(s, t).length; if (n >= DECK.hand) for (const e of [-1, 1]) { const k = e * (s.stairs[4] + DECK.stem) / 2; run(_drAt(s.stairs, k, -DECK.back), _drAt(s.stairs, k, n * DOORS.tread)); }
  }
  return out;
}
// As a house is to them (18b-ways.js), but no higher than its floor: what comes through the air goes over it, and between the
// bars of its railing. (A hand over it, or what walks would be on top of it with one step.)
function deckSolids(sc) {
  const t = (sc && sc.terrain) || null;
  return _dkOf(sc).map((s) => { const n = s.ring.length, x = s.ring.reduce((a, p) => a + p[0], 0) / n, y = s.ring.reduce((a, p) => a + p[1], 0) / n; return { x, z: -y, r: Math.max(...s.ring.map((p) => Math.hypot(p[0] - x, p[1] - y))), top: _dkTop(s, t) + 0.1, ring: s.ring.map((p) => [p[0], -p[1]]) }; });
}
// What of them snow lies on: the floor, and each tread as a little deck of its own, at a height of its own, where less
// lies, for it is trodden.
function deckSnow(sc) {
  const t = (sc && sc.terrain) || null;
  return _dkOf(sc).flatMap((s) => { const half = s.stairs ? s.stairs[4] / 2 - 0.05 : 0; return [s, ...deckSteps(s, t).map(([from, to, z]) => ({ ring: [[-half, from + 0.01], [half, from + 0.01], [half, to + DECK.nose], [-half, to + DECK.nose]].map(([a, b]) => _drAt(s.stairs, a, b)), edge: 'boards', level: true, lift_m: 0.005, at: z - 0.005, thin: 0.3 }))]; });
}
// Where your own front door is on one, its stairs are the way in: shovelled, and the ground before them.
function deckKept(sc, doors) {
  return _dkOf(sc).filter((s) => s.stairs && doors.some((d) => _inRing(..._drAt(d.at, 0, 0.3), s.ring))).map((s) => { const half = s.stairs[4] / 2 + 0.1, far = deckSteps(s, sc.terrain || null).length * DOORS.tread + 0.8; return [[-half, -0.05], [half, -0.05], [half, far], [-half, far]].map(([a, b]) => _drAt(s.stairs, a, b)); });
}

// ── the house behind it ─────────────────────────────────────────────────────

// A house's windows as they are drawn: behind a deck they go up with the floor that is in there (`floors`, src/decks.py),
// as far as the wall goes, and one that is left no height is not there.
function deckWindows(bld, level, wallTop, terrain) {
  const up = new Map(), all = bld.windows || [];
  for (const [x, y, nx, ny, which] of bld.floors || []) { const at = deckFloorAt([x, y, nx, ny], terrain); if (at !== null) for (const i of which) up.set(i, at - level - DECK.inside); }
  return !up.size ? bld.windows : all.flatMap((w, i) => {
    const by = up.get(i) || 0, sill = w[5] + by, head = Math.min(w[6] + by, wallTop - level - 0.25);
    return by < 0.02 ? [w] : head - sill < 0.6 ? [] : [[...w.slice(0, 5), sill, head]];
  });
}
// Where a door at a deck stands over its house's level, and how high it is: on that deck's floor and under the wall's top.
// The one out to the garden is there only where both leave it a door's height; the front door is always somewhere.
function deckDoor(d, h, terrain) {
  const floor = deckFloorAt(d.at, terrain), room = h.wallTop - h.hi - 0.1, sill = floor === null ? null : floor + 0.015 - h.hi;
  if (d.kind === 'garden') return sill === null || sill < -0.05 || room - sill < 1.8 ? null : [sill, Math.min(d.h, room - sill)];
  const at = Math.max(0, Math.min(sill === null ? d.sill || DECK.inside : sill, room - 1.85));
  return [at, Math.min(d.h, room - at)];
}
// Two panes in a white frame, one of which slides, or where there is little wall one. `wood`, `glass`: houseDressed's.
function glassDoor(d, h, [sill, high], trim, wood, glass) {
  const put = _drPut(d.at, h.hi + sill), W = d.w, c = 0.085, s = 0.062, two = W > 1.3, leaf = two ? W / 2 + s / 2 : W, bar = (w, tall, x, y, z0, z1, tone, sees) => wood.push(put(_hsBox(w, tall, z1 - z0, x, y, (z0 + z1) / 2, tone || trim, sees || 1)));
  for (const e of [-1, 1]) bar(c, high + 0.01, e * (W / 2 + c / 2), high / 2, 0, 0.062);
  bar(W + 2 * c + 0.03, c + 0.02, 0, high + c / 2 + 0.01, 0, 0.066); bar(W + 2 * c + 0.07, 0.018, 0, high + c + 0.028, 0, 0.09);
  bar(W, 0.028, 0, 0.014, 0, 0.08, [0.3, 0.3, 0.31], 0.9);                                                    // what it runs on
  for (const e of two ? [-1, 1] : [0]) {
    const x = e * (W - leaf) / 2, z = e > 0 ? 0.052 : 0.034, foot = 0.03, tall = high - foot - 0.01, pane = _hsPane(leaf - 2 * s, tall - 0.11 - s, foot + 0.11 + (tall - 0.11 - s) / 2, z - 0.018, 0.99, DOORS.lamp);
    for (const q of [-1, 1]) bar(s, tall, x + q * (leaf - s) / 2, foot + tall / 2, 0, z, null, 0.9);
    bar(leaf - 2 * s, 0.11, x, foot + 0.055, 0, z, null, 0.85); bar(leaf - 2 * s, s, x, foot + tall - s / 2, 0, z, null, 0.7);
    pane.translate(x, 0, 0); glass.push(put(pane));
  }
  bar(0.022, 0.2, W / 2 - s / 2, 1, 0.05, 0.085, [0.05, 0.05, 0.053]);                                        // what it is opened by
}
function glassDoorPlain(d, h, [sill, high], b) {
  const trims = [], panes = [], w = d.w / 2, put = _drPut(d.at, h.hi + sill);
  _drBoard(panes, -w, w, 0, high, 0.035); _drBoard(trims, -w, w, 0, 0.11, 0.045); if (d.w > 1.3) _drBoard(trims, -0.04, 0.04, 0, high, 0.05);
  _drBoard(trims, -w - 0.1, -w + 0.05, 0, high, 0.065); _drBoard(trims, w - 0.05, w + 0.1, 0, high, 0.065); _drBoard(trims, -w - 0.1, w + 0.1, high - 0.05, high + 0.1, 0.07);
  b.trims.push(put(_faces(trims))); b.panes.push(put(_faces(panes)));
}

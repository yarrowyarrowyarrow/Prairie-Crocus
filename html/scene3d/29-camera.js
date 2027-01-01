// html/scene3d/29-camera.js — the camera moves, it does not cut (V3.99, F309).
//
// Part of the Prairie Crocus 3D viewer: a classic script sharing the global
// scope with its siblings (see any chunk's header). No ES import or export.
//
// Design principle P13 (a native planting has to be loved to survive: the
// view it is shown in should not jolt the person looking) — see
// docs/DESIGN_PHILOSOPHY.md.
//
// V3.98's outside review (2.1, 2.3): every named view and Reset view put the
// camera in one frame, a cut of 50 m from the street to above, and leaving
// Walk or a flight snapped back to the overview. Here:
//
// * **moveCamera(place, ease)**: `place` puts the camera where it has always
//   put it. With `ease` that move is captured (from, to) and replayed over
//   about half a second, rising a little on a long one, so the street to above
//   goes over the house rather than through it. Without `ease` it is placed at
//   once, which is what the stills, the before/after page and every probe ask
//   for: each places the camera and reads it back in the same breath. Only the
//   window's buttons pass `ease` (src/map3d_js.py).
// * **A hand on the camera ends a move**: OrbitControls' 'start' (a right or
//   middle drag, the wheel). **So does a cut** (endCameraMove, V4.23): a
//   preset placed at once while a glide was still in flight was carried off
//   by the glide's later steps.
// * **R is Reset view** while the picture has the keyboard, in every mode, as
//   the button: it re-spawns the walker or the flyer there. R on the 2D map is
//   Turn, and acts only while the map has focus (src/keyboard_help.py): this
//   is another window, and the same rule (WCAG 2.1.4, active only on focus).
// * **Space pauses the Flyover**, and the keys it needs are said in its
//   letterbox (cineHint, 08-modes.js).
//
// Of what is here only the Flyover's step runs in the render loop (cineGo, by
// 08-modes.js); the moves ride 17-anim.js's tweens.

const _EASE_MIN_MS = 450, _EASE_MAX_MS = 650;
let _camMove = 0;            // the move in flight; a newer one, or a hand, ends it
let _moveEnds = [];          // [eye, pivot] where it began and where it ends: the ground may come meanwhile
function moveEnds() { return _moveEnds; }                  // (settleOrbitOnGround, 01-core.js)

function _easeInOut(k) {
  return k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
}

// How long a move of `metres` takes: half a second, a little longer for a long
// one (the review asked for 450 to 650 ms).
function easeMs(metres) {
  return Math.round(Math.min(_EASE_MAX_MS, _EASE_MIN_MS + Math.max(0, metres) * 3));
}

function moveCamera(place, ease) {
  // Somewhere else is asked for: an animal whose card is open is let go of (V5.30, 10c-rounds.js), or the eye was drawn back to it.
  if (typeof following === 'function' && following()) stopFollowing();
  // Walking and flying own the camera every frame: their own steps place it.
  if (!ease || walkMode || beeMode || typeof addTween !== 'function') {
    _camMove++; place(); return;
  }
  const p0 = camera.position.clone(), t0 = controls.target.clone();
  place();               // which may itself place through moveCamera, at once
  const tok = ++_camMove;
  const p1 = camera.position.clone(), t1 = controls.target.clone();
  const far = p0.distanceTo(p1);
  if (far + t0.distanceTo(t1) < 0.05) return;
  const lift = Math.min(12, far * 0.18);
  _moveEnds = [[p0, t0], [p1, t1]];
  camera.position.copy(p0); controls.target.copy(t0); controls.update();
  addTween(easeMs(far), (k) => {
    if (tok !== _camMove || walkMode || beeMode) return;
    const e = _easeInOut(k);
    camera.position.lerpVectors(p0, p1, e);
    camera.position.y += Math.sin(Math.PI * e) * lift;
    controls.target.lerpVectors(t0, t1, e);
    controls.update();
  });
}

// A cut ends any move in flight (V4.23). The before/after page and the still
// place their camera at once (permaSetCameraPreset, 08-modes.js) and take the
// picture 450 ms later; opened with a plant's page over the map, the 3D had
// just begun its glide to that plant (V4.22), and the glide's later steps took
// the camera back there: the first panel was a close-up of one plant.
function endCameraMove() { _camMove++; }

// The plant chosen on the map (V4.22, the last of F308; src/scene3d_chosen.py):
// the camera goes to it, from the south-east and a little above, at a distance
// its height sets, and its card opens. `t` is {plant_id, x, y, h} in scene
// metres (y north; world z = -y); the pivot is on the ground under it.
window.permaLookAtPlant = function (t, ease) {
  if (!t || !isFinite(t.x) || !isFinite(t.y)) return;
  const h = Math.max(0.4, Number(t.h) || 1);
  const r = Math.max(3, h * 2.6);
  moveCamera(() => {
    const g = terrainHeightAt(t.x, t.y, lastTerrain), y = g + h * 0.45;
    controls.target.set(t.x, y, -t.y);
    camera.position.set(t.x + r * 0.55, y + r * 0.5, -t.y + r * 0.75);
    controls.update();
  }, !!ease);
  if (typeof openCard === 'function' && DOSSIER.plants) {
    if (typeof resetCardTrail === 'function') resetCardTrail();
    if (DOSSIER.plants[String(t.plant_id)]) openCard('plant', t.plant_id, true);
    else wantCard('plant', t.plant_id);
  }
};

// A hand on the camera: the move stops where it is, and the Flyover's orbit
// waits for the hand to let go (08-modes.js).
controls.addEventListener('start', () => {
  _camMove++;
  if (cinematic && typeof cineHandOn === 'function') cineHandOn();
});
controls.addEventListener('end', () => {
  if (cinematic && typeof cineHandOff === 'function') cineHandOff();
});

// ── The Flyover's way round the yard (V5.13, F452, F470) ────────────────────
//
// It was a turntable: round the middle of the lot at thirty degrees, as far off
// as a long lot needs from its end (57 m for a yard of 46 by 19), begun from the
// south-east. On a street of houses that is a neighbour's blank wall for half of
// each round, with the garden small behind it, and Year 1 and Year 25 looked
// much alike.
//
// Now it goes as somebody would who flew it by hand. `cineCourse` asks, from
// every ten degrees, what would fill the picture best: the whole yard, or the
// half of it or the bed on that side (`_cineHolds`), and from which of four
// heights: how much of its planting an eye there would see past the houses and
// the trees already here, and how large. So it is close to the front garden
// while it is before the house, and to the back one behind it; it goes higher to
// look over a roof, over the ones it crosses (`_cineLift`), lingers where there
// is much to see and is quickly past what hides it. It begins where the years,
// which are most of the tour's story, are seen best, and is on the other side of
// the house by the time the seasons have turned. As the trees grow it makes room
// for them.
//
// While the summer shower falls it stands where most of the roof's water is seen
// (`cineRain`), and goes back after: on a real lot of eleven metres the shower had
// come as it passed behind the neighbour's roofs, with the downspouts on the
// other side of them.
const CINE = {
  half: 31,                                // seconds for half the way round: the years and the seasons on a quick computer, 20 and 11
  linger: 0.65, hurry: 2.4,                // its pace where most is seen, and where least
  step: 10,                                // degrees between two places looked from
  ups: [30, 36, 42, 48],                   // how high the eye stands over what it looks at, degrees
  low: 0.01,                               // what a degree more must earn: a garden is prettiest from low
  over: 0.5,                               // what a plant seen over a roof is worth: the roof is in the picture too
  years: 7,                                // the places passed while it grows
  spots: 140,                              // plants looked for, at the most
  tree: 4,                                 // metres: as tall as this it hides what is behind it
  tall: 2.5, crown: 0.55,                  // metres over the yard that stay in the picture, and how much of a tree
  wide: 0.93, high: 0.78,                  // the part of the picture it fills: the bars, and a little air
  near: 15,                                // metres: no nearer than this, so that a small bed is seen in its yard
  apart: 4, some: 0.1,                     // metres between two beds looked at by themselves, and how much of the planting one is
  roof: 2.5, most: 26,                     // metres it keeps over a roof, and the highest it climbs to look over one
  cross: 6, sway: 11,                      // seconds to the shower's water and back; degrees it moves to either side there
  stay: 0.3,                               // what the far side of the house must show more of, to be gone to for it
};
let _course = null;                        // what cineCourse worked out, and where on it we are

// What may fill the picture: a box of the ground with what stands in it, as the
// points that must stay between the bars (`pts`: from its middle at x, y; x east,
// y up, z south) and the `spots` looked for in it, each [x, y, height, worth].
function _cineHold(b, spots, trees, tall) {
  const x = (b.min_x + b.max_x) / 2, y = (b.min_y + b.max_y) / 2, w = (b.max_x - b.min_x) / 2, d = (b.max_y - b.min_y) / 2, pts = [];
  for (const sx of [-w, w]) for (const sz of [-d, d]) pts.push([sx, 0, sz], [sx, tall, sz]);
  for (const t of trees) if (Math.abs(t[0] - x) <= w && Math.abs(t[1] - y) <= d) pts.push([t[0] - x, t[2], y - t[1]]);
  return { x, y, long: Math.max(w, d), pts, spots };
}
const _cineBox = (spots, air) => ({ min_x: Math.min(...spots.map((s) => s[0])) - air, max_x: Math.max(...spots.map((s) => s[0])) + air,
                                    min_y: Math.min(...spots.map((s) => s[1])) - air, max_y: Math.max(...spots.map((s) => s[1])) + air });
// All of it; a long yard's two halves; and every bed, or clump of them, that
// stands apart from the others.
function _cineHolds(box, spots, trees, tall) {
  const holds = [_cineHold(box, spots, trees, tall)], part = (some) => {
    if (some.length && some.length >= CINE.some * spots.length) holds.push(_cineHold(_cineBox(some, 1), some, trees, tall));
  };
  const w = box.max_x - box.min_x, d = box.max_y - box.min_y, k = d > w ? 1 : 0, mid = k ? (box.min_y + box.max_y) / 2 : (box.min_x + box.max_x) / 2;
  if (Math.max(w, d) > 1.4 * Math.min(w, d)) for (const side of [1, -1]) part(spots.filter((s) => (s[k] - mid) * side > 0));
  const left = new Set(spots), beds = [];
  while (left.size) {
    const bed = [left.values().next().value];
    left.delete(bed[0]);
    for (let i = 0; i < bed.length; i++) for (const s of left) {
      if (Math.hypot(s[0] - bed[i][0], s[1] - bed[i][1]) < CINE.apart) { bed.push(s); left.delete(s); }
    }
    beds.push(bed);
  }
  beds.sort((a, b) => b.length - a.length).slice(0, 4).forEach(part);
  return holds;
}

// What is to be seen and what stands in the way, in metres. All that stands in the
// way is in a circle, `r` about `x, y`: a crown, of a tree already here or of a
// plant that has grown as tall, fills it, from its bare trunk up; a house has its
// `ring` in it, from the ground.
function _cineYard(box) {
  const s = lastSceneObj || {}, walls = [], low = [], trees = [];
  for (const b of s.buildings || []) {
    if ((b.ring || []).length < 3) continue;
    const g = terrainHeightAt(b.ring[0][0], b.ring[0][1], lastTerrain), n = b.ring.length;
    const x = b.ring.reduce((t, q) => t + q[0], 0) / n, y = b.ring.reduce((t, q) => t + q[1], 0) / n;
    walls.push({ x, y, r: Math.max(...b.ring.map((q) => Math.hypot(q[0] - x, q[1] - y))), ring: b.ring,
                 foot: -Infinity, top: g + (b.height_m || 0) });
  }
  for (const p of s.plants || []) {
    if (!isFinite(p.x) || !isFinite(p.y) || !standing(p)) continue;
    const g = terrainHeightAt(p.x, p.y, lastTerrain), h = p.height_m || 0.5, r = (p.canopy_m || 0) / 2;
    if (h < CINE.tree) { low.push([p.x, p.y, g + h / 2, 1]); continue; }
    walls.push({ x: p.x, y: p.y, r, foot: g + h * (p.crown_clear > 0 ? p.crown_clear : 0.2), top: g + h * 0.95 });
    trees.push([p.x, p.y, h * CINE.crown]);
  }
  const each = Math.max(1, Math.ceil(low.length / CINE.spots));
  return { walls, holds: _cineHolds(box, low.filter((_p, i) => i % each === 0), trees, CINE.tall) };
}
// The roof's water instead (28e-rain.js): each pipe and every step of its run, a
// short run's counting for as much as a long one's.
function _cineWater(walls) {
  const spots = [];
  for (const w of WATER) {
    const pts = waterRoute(w), run = pts.slice(0, 1);
    for (let i = 1; i < pts.length; i++) {
      const [ax, ay] = pts[i - 1], [bx, by] = pts[i], n = Math.max(1, Math.round(Math.hypot(bx - ax, by - ay) / 0.8));
      for (let k = 1; k <= n; k++) run.push([ax + (bx - ax) * k / n, ay + (by - ay) * k / n]);
    }
    run.forEach(([x, y], i) => spots.push([x, y, terrainHeightAt(x, y, lastTerrain) + (i ? 0.05 : 1.5), 1 / run.length]));
  }
  return { walls, holds: spots.length ? _cineHolds(_cineBox(spots, 1), spots, [], 3) : [] };
}

// Is a plant seen: 1 in the open, CINE.over over a roof or a tree, 0 behind it.
// The line falls towards the plant: it is blocked where it crosses a wall below
// the height of the roof, or a crown between its lowest branches and its top.
// (A park has two hundred crowns, and this is asked twenty thousand times of all
// of them: the circle first, which nearly every one of them is out of at once.)
function _cineSeen(ex, ey, eh, spot, walls) {
  const dx = spot[0] - ex, dy = spot[1] - ey, len = dx * dx + dy * dy, fall = spot[2] - eh;
  let seen = 1;
  for (const w of walls) {
    const cx = w.x - ex, cy = w.y - ey, off = dx * cy - dy * cx, in2 = w.r * w.r * len - off * off;
    if (in2 <= 0) continue;
    const mid = (cx * dx + cy * dy) / len, half = Math.sqrt(in2) / len;
    if (mid - half >= 1 || mid + half <= 0) continue;
    const r = w.ring;
    for (let i = 0, j = r ? r.length - 1 : 0, n = r ? r.length : 2; i < n; j = i++) {
      let t = i ? mid + half : mid - half;
      if (r) {
        const wx = r[i][0] - r[j][0], wy = r[i][1] - r[j][1], den = dx * wy - dy * wx;
        if (!den) continue;
        const qx = r[j][0] - ex, qy = r[j][1] - ey, u = (qx * dy - qy * dx) / den;
        if (!(u >= 0 && u <= 1)) continue;
        t = (qx * wy - qy * wx) / den;
      }
      if (!(t > 0 && t < 1)) continue;
      const at = eh + fall * t;
      if (at < w.top && at > w.foot) return 0;
      if (at >= w.top) seen = CINE.over;
    }
  }
  return seen;
}

// Where the eye stands at an azimuth (degrees from the south, towards the east)
// and a height, so that all a hold has is in the picture: how `far` it is from the
// point it looks at, `x, y`, which lies on the line through the hold's middle, on
// or off towards the eye. The nearest such place there is, CINE.near at the least.
function cineFit(hold, az, up, aspect) {
  const a = THREE.MathUtils.degToRad(az), e = THREE.MathUtils.degToRad(up);
  const v = Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)) * CINE.high;
  const h = Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)) * Math.max(0.3, aspect) * CINE.wide;
  const sa = Math.sin(a), ca = Math.cos(a), se = Math.sin(e), ce = Math.cos(e);
  let best = null;
  for (let i = 0; i <= 16; i++) {
    const on = (i % 2 ? 1 : -1) * Math.ceil(i / 2) / 20 * hold.long;   // the look point, away from the eye: the middle first
    let far = CINE.near;
    for (const [px, py, pz] of hold.pts) {
      const x = px + sa * on, z = pz + ca * on;                // seen from the look point
      const near = (x * sa + z * ca) * ce + py * se;           // towards the eye
      const side = Math.abs(x * ca - z * sa), rise = Math.abs(py * ce - (x * sa + z * ca) * se);
      far = Math.max(far, near + side / h, near + rise / v);
    }
    if (!best || far < best.far - 1e-6) best = { up, far, x: hold.x - sa * on, y: hold.y + ca * on };
  }
  return best;
}
function _cinePlace(az, p) {                                   // {eye, look} of a place on the course
  const a = THREE.MathUtils.degToRad(az), e = THREE.MathUtils.degToRad(p.up), flat = Math.cos(e) * p.far;
  const look = new THREE.Vector3(p.x, terrainHeightAt(p.x, p.y, lastTerrain), -p.y);
  return { look, eye: new THREE.Vector3(look.x + Math.sin(a) * flat, look.y + Math.sin(e) * p.far + (p.lift || 0), look.z + Math.cos(a) * flat) };
}
// How much higher the eye has to be, to go over the roofs and not through them, and
// to see over them what it looks at: a roof crossed low is all there is to see.
function _cineLift(eye, look, walls) {
  const x = eye.x, y = -eye.z, dx = look.x - x, dy = -look.z - y, len = dx * dx + dy * dy || 1;
  let need = -Infinity;
  for (const w of walls) {
    const ring = w.ring, far = ring && ((w.x - x) * dy - (w.y - y) * dx) ** 2 / len;
    if (!ring || (far > (w.r + 7) ** 2)) continue;
    let off = _inRing(x, y, ring) ? 0 : Infinity;              // 02d-kinds.js
    for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
      const [ax, ay] = ring[j], ex = ring[i][0] - ax, ey = ring[i][1] - ay, den = dx * ey - dy * ex;
      const t = Math.min(1, Math.max(0, ((x - ax) * ex + (y - ay) * ey) / (ex * ex + ey * ey || 1)));
      off = Math.min(off, Math.hypot(x - ax - ex * t, y - ay - ey * t));
      if (!den) continue;
      const u = ((ax - x) * dy - (ay - y) * dx) / den, s = ((ax - x) * ey - (ay - y) * ex) / den;
      if (u >= 0 && u <= 1 && s > 0 && s < 0.98) need = Math.max(need, Math.min(look.y + CINE.most, (w.top + 0.5 - look.y * s) / (1 - s)));
    }
    need = Math.max(need, w.top + CINE.roof - 1.3 * Math.max(0, off - 1));
  }
  return Math.max(0, need - eye.y);
}

// The whole course: what fills the picture at each place, at the height that shows
// most of it, eased from one to the next; and where it is best to begin, and which
// way round. `falls`: how much less a thing is worth farther off (the water is to
// be seen to its end more than it is to be seen large).
function cineCourse(yard, aspect, falls = 2) {
  const { holds, walls } = yard, n = 360 / CINE.step;
  const worth = (hold, az, up) => {
    const { eye } = _cinePlace(az, cineFit(hold, az, up, aspect));
    let seen = 0;
    for (const s of hold.spots) {
      seen += s[3] * _cineSeen(eye.x, -eye.z, eye.y, s, walls)
        / ((eye.x - s[0]) ** 2 + (eye.z + s[1]) ** 2 + (eye.y - s[2]) ** 2) ** (falls / 2);
    }
    // The sun of a summer's midday is in the south: from there the flowers face it.
    return seen * (1 - CINE.low * (up - CINE.ups[0])) * (1 + 0.08 * Math.cos(THREE.MathUtils.degToRad(az)));
  };
  const round = (list, i, of) => [-2, -1, 0, 1, 2].reduce((s, k) => s + of(list[(i + k + n) % n]), 0) / 5;
  const each = holds.map((hold) => Array.from({ length: n }, (_x, i) => {
    let best = { up: CINE.ups[0], v: 0 };
    for (const up of CINE.ups) { const v = worth(hold, i * CINE.step, up); if (v > best.v * 1.02) best = { up, v }; }
    return best;
  }));
  // (By what five places together show, or it would go in to a bed and out again.)
  const at = each[0].map((_p, i) => each.map((list, h) => ({ h, up: list[i].up, v: round(list, i, (p) => p.v) }))
    .reduce((a, b) => b.v > a.v * 1.05 ? b : a));
  const mean = at.reduce((s, p) => s + p.v, 0) / n || 1;
  const fits = at.map((p, i) => cineFit(holds[p.h], i * CINE.step, round(at, i, (q) => q.up), aspect));
  const places = fits.map((p, i) => ({ up: p.up, x: round(fits, i, (q) => q.x), y: round(fits, i, (q) => q.y), far: round(fits, i, (q) => q.far),
    pace: round(at, i, (q) => Math.min(CINE.hurry, Math.max(CINE.linger, mean / (q.v || 1e-9)))) }));
  const lifts = places.map((p, i) => { const { eye, look } = _cinePlace(i * CINE.step, p); return _cineLift(eye, look, walls); });
  const lifted = lifts.map((_v, i) => Math.max(lifts[(i + n - 1) % n], lifts[i], lifts[(i + 1) % n]));
  places.forEach((p, i) => { p.lift = round(lifted, i, (v) => v); });
  let begin = { v: -1, i: 0, way: 1 };
  for (let i = 0; i < n; i++) for (const way of [1, -1]) {
    let v = 0;
    for (let k = 0; k <= n / 2; k++) v += at[(i + way * k + n) % n].v * (k ? (k < CINE.years ? 1 : 0.35) : 3);
    if (v > begin.v * 1.001) begin = { v, i, way };
  }
  let secs = 0;                                                // half the way round, at a degree a second
  for (let k = 0; k < n / 2; k++) secs += CINE.step / places[(begin.i + begin.way * k + n) % n].pace;
  return { of: lastSceneObj, walls, aspect, places, az: begin.i * CINE.step, way: begin.way, turn: secs / CINE.half, seen: at.map((p) => p.v) };
}
// Where it is now on its course, between two of the places.
function _cineHere(c) {
  const f = (((c.az % 360) + 360) % 360) / CINE.step, i = Math.floor(f) % c.places.length, k = f - Math.floor(f);
  const p = c.places[i], q = c.places[(i + 1) % c.places.length], mix = (key) => p[key] + (q[key] - p[key]) * k;
  return Object.assign(_cinePlace(c.az, { up: mix('up'), far: mix('far'), x: mix('x'), y: mix('y'), lift: mix('lift') }), { pace: mix('pace') });
}
function cineOpen() {
  const box = frameBox();
  _course = box ? cineCourse(_cineYard(box), camera.aspect) : null;
  if (!_course) return;
  const { eye, look } = _cineHere(_course);
  camera.position.copy(eye); controls.target.copy(look);
  controls.update();
}
// Taken up again after a hand on the camera or a pause: from where it is, as far
// off and as high as the hand left it, round what it looks at.
function cineFromHere() {
  if (!_course) return;
  const d = new THREE.Vector3().subVectors(camera.position, controls.target);
  _course.hand = { look: controls.target.clone(), flat: Math.max(1, Math.hypot(d.x, d.z)), y: d.y };
  _course.az = THREE.MathUtils.radToDeg(Math.atan2(d.x, d.z));
}
// The shower begins, or has ended (28e-rain.js): to where most of its water is seen,
// and back to where the tour was. Not from under somebody's hand.
function cineRain(on) {
  if (!cinematic || !_course || _course.hand) return;
  const water = on && WATER.length ? _cineWater(_course.walls) : null;
  if (water && water.holds.length) {
    const c = _course.rain = cineCourse(water, camera.aspect, 1);
    const worth = c.seen.map((v, i) => v * (1 - CINE.stay * (1 - Math.cos(THREE.MathUtils.degToRad(i * CINE.step - _course.az))) / 2));
    c.az = c.mid = worth.indexOf(Math.max(...worth)) * CINE.step;
  } else if (_course.rain) _course.rain = null;
  else return;
  // The way there, in one arc over the roofs between.
  const go = _course.go = { eye: camera.position.clone(), look: controls.target.clone(), done: 0, arc: 0 }, to = _cineHere(_course.rain || _course);
  for (let w = 0.1; w < 0.95; w += 0.1) {
    const eye = go.eye.clone().lerp(to.eye, w), look = go.look.clone().lerp(to.look, w);
    go.arc = Math.max(go.arc, _cineLift(eye, look, _course.walls) / (4 * w * (1 - w)));
  }
  go.arc = Math.min(go.arc, CINE.most);
}
// One frame of it (08-modes.js, cineStep). It breathes a little, in and out, so
// that it never feels like a turntable.
function cineGo(t, dt) {
  if (!_course) return;
  // Another year stands, with taller trees; or the window has another shape.
  if (!_course.hand && (_course.of !== lastSceneObj || Math.abs(camera.aspect - _course.aspect) > 0.02)) {
    const { az, way, turn, rain, go } = _course, box = frameBox();
    if (box) _course = Object.assign(cineCourse(_cineYard(box), camera.aspect), { az, way, turn, rain, go });
  }
  const k = 1 - Math.exp(-1.6 * dt), breath = 1.03 + 0.03 * Math.sin(t * 0.00035), c = _course, h = c.hand;
  let to;
  if (h) {
    const a = THREE.MathUtils.degToRad(c.az);
    to = { pace: 1, look: h.look, eye: new THREE.Vector3(h.look.x + Math.sin(a) * h.flat, h.look.y + h.y, h.look.z + Math.cos(a) * h.flat) };
  } else {
    to = _cineHere(c.rain || c);
    to.eye.sub(to.look).multiplyScalar(breath).add(to.look);
    if (c.go) {
      const g = c.go, w = THREE.MathUtils.smoothstep(g.done += dt / CINE.cross, 0, 1);
      to.eye.lerpVectors(g.eye, to.eye, w); to.look.lerpVectors(g.look, to.look, w);
      to.eye.y += g.arc * 4 * w * (1 - w);
      if (g.done >= 1) c.go = null;
    }
  }
  if (c.rain) c.rain.az = c.rain.mid + CINE.sway * Math.sin((c.rain.age = (c.rain.age || 0) + dt) * 0.33);
  else c.az += c.turn * to.pace * c.way * dt;
  camera.position.lerp(to.eye, k);
  controls.target.lerp(to.look, k);
}

// ── The wheel goes to what the pointer is on (V5.13, F439) ──────────────────
//
// It went to the middle of the yard, whatever was pointed at, and the pan that
// would have brought a flower there is on the middle button, which few people
// try and no trackpad has. OrbitControls can follow the pointer, but goes a
// share of the way to its *pivot*: past a plant that is nearer, and for ever
// short of one that is farther off. So where a turn of the wheel begins, the
// pivot is first set as far off as what the pointer is on, along the line the
// eye already looks: nothing in the picture moves, and each notch then takes
// the eye the same share of the way there, never through it. Turning the view
// afterwards goes round that plant. Over the sky it is the middle, as it was.
// While the picture follows an animal it is that animal (V5.30, 10d-cometo.js):
// what the pointer is on is the ground beyond it as often as not.
const WHEEL_REST_MS = 350, WHEEL_SAME_PX = 12;
const _wheel = { at: -1e9, x: 0, y: 0 };
const _wheelRay = new THREE.Raycaster(), _wheelTo = new THREE.Vector3();

// How far off what is seen at a point of the picture is, in metres: a plant, a
// house or a fence, the ground. 0 for the sky.
function eyeTo(clientX, clientY) {
  const rect = renderer.domElement.getBoundingClientRect(), stands = [];
  _wheelRay.setFromCamera(new THREE.Vector2(((clientX - rect.left) / rect.width) * 2 - 1,
    -((clientY - rect.top) / rect.height) * 2 + 1), camera);
  const walk = (o) => {
    if (o === plantsGroup || !o.visible) return;
    if (o.isMesh && !o.isInstancedMesh) stands.push(o);
    for (const c of o.children) walk(c);
  };
  if (designGroup) walk(designGroup);
  const plant = scenePick(clientX, clientY), solid = _wheelRay.intersectObjects(stands, false)[0];
  const at = typeof groundPointAt === 'function' && groundPointAt(clientX, clientY);
  let d = Math.min(plant && plant.d > 0 ? plant.d : Infinity, solid ? solid.distance : Infinity);
  if (at) d = Math.min(d, camera.position.distanceTo(_wheelTo.set(at.x, at.h, -at.y)));
  return d < 400 ? d : 0;
}

renderer.domElement.addEventListener('wheel', (e) => {
  if (!controls.enabled || walkMode || beeMode) return;      // theirs is the walker's distance
  if (typeof following === 'function' && following()) { controls.zoomToCursor = false; _wheel.at = -1e9; return; }
  const now = performance.now(), moved = Math.hypot(e.clientX - _wheel.x, e.clientY - _wheel.y);
  if (now - _wheel.at > WHEEL_REST_MS || moved > WHEEL_SAME_PX) {
    const d = cinematic ? 0 : eyeTo(e.clientX, e.clientY);   // (the Flyover's orbit is round the yard)
    controls.zoomToCursor = d > 0;
    if (d > 0) controls.target.copy(camera.position).addScaledVector(camera.getWorldDirection(_wheelTo), d);
    _wheel.x = e.clientX; _wheel.y = e.clientY;
  }
  _wheel.at = now;
}, { capture: true, passive: true });                        // before OrbitControls' own

function _typingIn(target) {
  const tag = (target && target.tagName) || '';
  return /^(INPUT|TEXTAREA|SELECT)$/.test(tag) || !!(target && target.isContentEditable);
}

// Which of the window's doors is open (V4.03, F327): look, walk or fly. Esc
// goes back to Look from Walk or Fly, and stops the Flyover; the window does
// the leaving (bridge.backToLook), as it does for its own buttons.
let viewerDoor = 'look';
window.permaSetDoor = function (name) {
  viewerDoor = (name === 'walk' || name === 'fly') ? name : 'look';
};

addEventListener('keydown', (e) => {
  if (e.ctrlKey || e.metaKey || e.altKey || e.repeat || _typingIn(e.target)) return;
  if (e.code === 'KeyR') {
    window.permaResetView(true);
    e.preventDefault();
  } else if (e.code === 'Space' && cinematic && typeof setCinePaused === 'function') {
    setCinePaused(!cinePaused());
    e.preventDefault();
  } else if (e.code === 'Escape' && !e.defaultPrevented
             && (viewerDoor !== 'look' || cinematic)) {
    if (typeof _bridge !== 'undefined' && _bridge && _bridge.backToLook) _bridge.backToLook();
    e.preventDefault();
  }
});

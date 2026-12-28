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

function _easeInOut(k) {
  return k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
}

// How long a move of `metres` takes: half a second, a little longer for a long
// one (the review asked for 450 to 650 ms).
function easeMs(metres) {
  return Math.round(Math.min(_EASE_MAX_MS, _EASE_MIN_MS + Math.max(0, metres) * 3));
}

function moveCamera(place, ease) {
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

// ── The Flyover's way round the yard (V5.13, F452) ──────────────────────────
//
// It was a turntable: round the middle of the lot at thirty degrees, as far off
// as a long lot needs from its end (57 m for a yard of 46 by 19), begun from the
// south-east. On a street of houses that is a neighbour's blank wall for half of
// each round, with the garden small behind it, and Year 1 and Year 25 looked
// much alike.
//
// Now it goes as somebody would who flew it by hand. `cineCourse` looks, from
// every ten degrees and four heights, at how much of the planting an eye there
// would see past the houses and the trees already here, and keeps the best height
// for each: low where the garden lies open, higher to look over a roof. Each is as
// near as the whole yard, and the trees in it, allow between the two dark bars: as
// they grow the camera makes room. It begins where the years, which are most of
// the tour's story, are seen best, lingers where there is much to see, and passes
// a neighbour's roof quickly.
const CINE = {
  half: 50,                                // seconds for half the way round: the front and the back, in the tour's minute
  linger: 0.65, hurry: 1.7,                // its pace where most is seen, and where least
  step: 10,                                // degrees between two places looked from
  ups: [30, 36, 42, 48],                   // how high the eye stands over the yard, degrees
  low: 0.01,                               // what a degree more must earn: a garden is prettiest from low
  over: 0.5,                               // what a plant seen over a roof is worth: the roof is in the picture too
  years: 7,                                // the places passed while it grows
  spots: 140,                              // plants looked for, at the most
  tree: 4,                                 // metres: as tall as this it hides what is behind it
  tall: 2.5, crown: 0.55,                  // metres over the yard that stay in the picture, and how much of a tree
  wide: 0.93, high: 0.78,                  // the part of the picture it fills: the bars, and a little air
};
let _course = null;                        // what cineCourse worked out, and where on it we are

// What is to be seen, what stands in the way, and what must stay in the picture
// (`hold`: from the middle of the box, x east, y up, z south), in metres. All that
// stands in the way is in a circle, `r` about `x, y`: a crown, of a tree already
// here or of a plant that has grown as tall, fills it, from its bare trunk up; a
// house has its `ring` in it, from the ground.
function _cineYard(box) {
  const s = lastSceneObj || {}, w = (box.max_x - box.min_x) / 2, d = (box.max_y - box.min_y) / 2;
  const cx = (box.min_x + box.max_x) / 2, cy = (box.min_y + box.max_y) / 2, hold = [], walls = [], low = [];
  for (const x of [-w, w]) for (const z of [-d, d]) hold.push([x, 0, z], [x, CINE.tall, z]);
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
    if (h < CINE.tree) { low.push([p.x, p.y, g + h / 2]); continue; }
    walls.push({ x: p.x, y: p.y, r, foot: g + h * (p.crown_clear > 0 ? p.crown_clear : 0.2), top: g + h * 0.95 });
    if (Math.abs(p.x - cx) <= w && Math.abs(p.y - cy) <= d) hold.push([p.x - cx, h * CINE.crown, cy - p.y]);
  }
  const each = Math.max(1, Math.ceil(low.length / CINE.spots));
  return { hold, walls, spots: low.filter((_p, i) => i % each === 0) };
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
// and a height over the yard, so that all it is to `hold` is in the picture: how
// `far` it is from the point it looks at, and how far `on` from the yard's middle
// that point lies, away from the eye. The nearest such place there is.
function cineFit(box, hold, az, up, aspect) {
  const a = THREE.MathUtils.degToRad(az), e = THREE.MathUtils.degToRad(up);
  const v = Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)) * CINE.high;
  const h = Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)) * Math.max(0.3, aspect) * CINE.wide;
  const sa = Math.sin(a), ca = Math.cos(a), se = Math.sin(e), ce = Math.cos(e);
  const long = Math.max(box.max_x - box.min_x, box.max_y - box.min_y) / 2;
  let best = null;
  for (let i = -8; i <= 8; i++) {
    const on = i / 20 * long;                                  // the look point, away from the eye
    let far = 6;
    for (const [px, py, pz] of hold) {
      const x = px + sa * on, z = pz + ca * on;                // seen from the look point
      const near = (x * sa + z * ca) * ce + py * se;           // towards the eye
      const side = Math.abs(x * ca - z * sa), rise = Math.abs(py * ce - (x * sa + z * ca) * se);
      far = Math.max(far, near + side / h, near + rise / v);
    }
    if (!best || far < best.far) best = { up, far, on };
  }
  return best;
}
function _cinePlace(box, az, p) {                              // {eye, look} of a place on the course
  const a = THREE.MathUtils.degToRad(az), e = THREE.MathUtils.degToRad(p.up);
  const cx = (box.min_x + box.max_x) / 2, cz = -(box.min_y + box.max_y) / 2;
  const x = cx - Math.sin(a) * p.on, z = cz - Math.cos(a) * p.on;
  const look = new THREE.Vector3(x, terrainHeightAt(x, -z, lastTerrain), z);
  const flat = Math.cos(e) * p.far;
  return { look, eye: new THREE.Vector3(x + Math.sin(a) * flat, look.y + Math.sin(e) * p.far, z + Math.cos(a) * flat) };
}

// The whole course: what is seen from each place, at the height that shows most,
// eased from one to the next; and where it is best to begin, and which way round.
function cineCourse(box, aspect) {
  const { hold, spots, walls } = _cineYard(box), n = 360 / CINE.step;
  const worth = (az, up) => {
    const { eye } = _cinePlace(box, az, cineFit(box, hold, az, up, aspect));
    let seen = 0;
    for (const s of spots) {
      seen += _cineSeen(eye.x, -eye.z, eye.y, s, walls)
        / ((eye.x - s[0]) ** 2 + (eye.z + s[1]) ** 2 + (eye.y - s[2]) ** 2);
    }
    // The sun of a summer's midday is in the south: from there the flowers face it.
    return seen * (1 - CINE.low * (up - CINE.ups[0])) * (1 + 0.08 * Math.cos(THREE.MathUtils.degToRad(az)));
  };
  const at = [];
  for (let i = 0; i < n; i++) {
    let best = { up: CINE.ups[0], v: 0 };
    for (const up of CINE.ups) { const v = worth(i * CINE.step, up); if (v > best.v * 1.02) best = { up, v }; }
    at.push(best);
  }
  const eased = (of) => at.map((_p, i) => [-2, -1, 0, 1, 2].reduce((s, k) => s + of(at[(i + k + n) % n]), 0) / 5);
  const mean = at.reduce((s, p) => s + p.v, 0) / n || 1;
  const pace = eased((p) => Math.min(CINE.hurry, Math.max(CINE.linger, mean / (p.v || 1e-9))));
  const places = eased((p) => p.up).map((up, i) => Object.assign(cineFit(box, hold, i * CINE.step, up, aspect), { pace: pace[i] }));
  let begin = { v: -1, i: 0, way: 1 };
  for (let i = 0; i < n; i++) for (const way of [1, -1]) {
    let v = 0;
    for (let k = 0; k <= n / 2; k++) v += at[(i + way * k + n) % n].v * (k ? (k < CINE.years ? 1 : 0.35) : 3);
    if (v > begin.v * 1.001) begin = { v, i, way };
  }
  let secs = 0;                                                // half the way round, at a degree a second
  for (let k = 0; k < n / 2; k++) secs += CINE.step / places[(begin.i + begin.way * k + n) % n].pace;
  return { of: lastSceneObj, box, aspect, places, az: begin.i * CINE.step, way: begin.way, turn: secs / CINE.half };
}
// Where it is now on its course, between two of the places.
function _cineHere(c) {
  const f = (((c.az % 360) + 360) % 360) / CINE.step, i = Math.floor(f) % c.places.length, k = f - Math.floor(f);
  const p = c.places[i], q = c.places[(i + 1) % c.places.length], mix = (key) => p[key] + (q[key] - p[key]) * k;
  return Object.assign(_cinePlace(c.box, c.az, { up: mix('up'), far: mix('far'), on: mix('on') }), { pace: mix('pace') });
}
function cineOpen() {
  const box = frameBox();
  _course = box ? cineCourse(box, camera.aspect) : null;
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
// One frame of it (08-modes.js, cineStep). It breathes a little, in and out, so
// that it never feels like a turntable.
function cineGo(t, dt) {
  if (!_course) return;
  // Another year stands, with taller trees; or the window has another shape.
  if (!_course.hand && (_course.of !== lastSceneObj || Math.abs(camera.aspect - _course.aspect) > 0.02)) {
    const { az, way, turn } = _course;
    _course = Object.assign(cineCourse(frameBox() || _course.box, camera.aspect), { az, way, turn });
  }
  const k = 1 - Math.exp(-1.6 * dt), breath = 1.03 + 0.03 * Math.sin(t * 0.00035), h = _course.hand;
  let to;
  if (h) {
    const a = THREE.MathUtils.degToRad(_course.az);
    to = { pace: 1, look: h.look, eye: new THREE.Vector3(h.look.x + Math.sin(a) * h.flat, h.look.y + h.y, h.look.z + Math.cos(a) * h.flat) };
  } else {
    to = _cineHere(_course);
    to.eye.sub(to.look).multiplyScalar(breath).add(to.look);
  }
  _course.az += _course.turn * to.pace * _course.way * dt;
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

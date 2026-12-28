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
// Nothing here runs in the render loop: the moves ride 17-anim.js's tweens.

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

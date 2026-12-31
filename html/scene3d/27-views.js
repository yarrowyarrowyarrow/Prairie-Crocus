// html/scene3d/27-views.js — the named viewpoints and the moment in words
// (V3.44, F261).
//
// The V3.43 review's finding 13: no named viewpoints. The window's short
// toolbar offers three (src/scene3d_stops.py: From the street, From the house,
// From above), and each is decided once in Python and only drawn here, so the
// orbit, the stills and the walker cannot disagree about where the street is
// (scene.views, src/scene_views.py).
//
// A new chunk because 08-modes.js, where the camera presets live, has eleven
// lines left. Nothing here runs in the render loop except through the `typeof`
// guards at its two callers (01-core.js: hudText; 07-wildlife.js: the speed
// bar), so a fault here cannot stop the picture (08-modes.js: _loopFault).

// ── where to look from ──────────────────────────────────────────────────────

// How high the eye is, and how high it looks, standing at the house wall.
const _HOUSE_EYE_M = 1.65, _HOUSE_LOOK_M = 0.6;

function _viewFromHouse() {
  const h = lastViews && lastViews.house;
  if (!h) return false;
  const [ex, ey] = h.eye, [lx, ly] = h.look;
  camera.position.set(ex, groundAt(ex, -ey) + _HOUSE_EYE_M, -ey);
  controls.target.set(lx, groundAt(lx, -ly) + _HOUSE_LOOK_M, -ly);
  controls.update();
  return true;
}

// Straight down on the design, north at the top, high enough to hold all of
// it at the window's shape. A hair south of the centre: looking exactly down
// leaves "up" undefined, and from the south the top of the picture is north.
//
// Clear of the words over the picture (V5.13): they stand at its top left, and
// a yard longer from north to south than from east to west reached under them,
// with its back garden. Such a one is given the picture below them.
function _viewFromAbove() {
  const b = frameBox();
  if (!b) return false;
  const w = b.max_x - b.min_x, d = b.max_y - b.min_y;
  const cx = (b.min_x + b.max_x) / 2, cz = -(b.min_y + b.max_y) / 2;
  const half = Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)), [vw, vh] = viewSize();
  // How high, when the top `over` pixels are not the yard's.
  const high = (over) => Math.max(d / 2 / (1 - over / vh), w / 2 / Math.max(0.2, camera.aspect)) / half * 1.08;
  const words = document.getElementById('hud').getBoundingClientRect();
  let over = 0;
  if (words.height > 0 && words.bottom < vh / 2) {
    const px = vh / 2 / (half * high(0));                      // pixels to a metre
    if (vh / 2 - d / 2 * px < words.bottom && vw / 2 - w / 2 * px < words.right) over = words.bottom;
  }
  const h = high(over), up = over / 2 * (half * h) / (vh / 2);   // the picture's middle, north of the yard's
  const g = groundAt(cx, cz);
  camera.position.set(cx, g + h, cz - up + h * 0.004);
  controls.target.set(cx, g, cz - up);
  controls.update();
  return true;
}

// 'street' | 'house' | 'above' | 'whole'. A view the scene cannot give (no
// building in the outline) is the whole yard too, which is never wrong.
// `ease` (the window's buttons, V3.99, F309): move there over half a second
// (moveCamera, 29-camera.js) instead of cutting.
function _showView(name) {
  if (name === 'street') { window.permaSetCameraPreset('sidewalk'); return; }
  if (name === 'house' && _viewFromHouse()) return;
  if (name === 'above' && _viewFromAbove()) return;
  window.permaResetView();
}
window.permaShowView = function (name, ease) {
  if (!frameBox()) return;
  if (typeof moveCamera === 'function') moveCamera(() => _showView(name), !!ease);
  else _showView(name);
};

// ── the moment, in the toolbar's words ──────────────────────────────────────
// src/scene3d_stops.py:when_words, held equal by tests/test_scene3d_stops.py.
// "Fifth summer", and "Fifth year" in the months a yard is not in its summer.
const _YEAR_WORDS = ['First', 'Second', 'Third', 'Fourth', 'Fifth', 'Sixth',
  'Seventh', 'Eighth', 'Ninth', 'Tenth', 'Eleventh', 'Twelfth', 'Thirteenth',
  'Fourteenth', 'Fifteenth', 'Sixteenth', 'Seventeenth', 'Eighteenth',
  'Nineteenth', 'Twentieth', 'Twenty-first', 'Twenty-second', 'Twenty-third',
  'Twenty-fourth', 'Twenty-fifth'];
const _COLD_MONTHS = [11, 12, 1, 2, 3];

function whenWords(year, month) {
  const y = Math.round(Number(year) || 0);
  if (y <= 0) return 'Fully grown';
  const unit = _COLD_MONTHS.includes(Number(month) || 7) ? 'year' : 'summer';
  return y <= _YEAR_WORDS.length ? _YEAR_WORDS[y - 1] + ' ' + unit : 'Year ' + y;
}

// ── are the animals what is being looked at? ────────────────────────────────
// The speed bar (07-wildlife.js) sat over every picture. It is for looking at
// an animal, so it shows while one is the subject: walking among them, flying
// as one, Identify, an animal's card open, or In this garden's animals
// (28b-garden.js, loaded later, hence the guard; V4.06).
function animalsAreSubject() {
  return !!(walkMode || beeMode || wildLabelsOn
    || (selection && selection.type === 'fauna')
    || (typeof gardenShowsAnimals === 'function' && gardenShowsAnimals()));
}

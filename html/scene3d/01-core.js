// Part of the Prairie Crocus 3D viewer, split out of the former
// single html/scene3d.html <script> (V2.24). Loaded as an ordered
// CLASSIC script by the bootstrap in scene3d.html — it shares the
// global scope with its siblings (THREE/OrbitControls/mergeGeometries
// are globals set by the bootstrap), so load ORDER is dependency
// order. Do not add ES `import`/`export` here.

const SKY = 0xcfe3f2, GROUND = 0x8aa86f;

// ── wind + time ─────────────────────────────────────────────────────────────
const clock = new THREE.Clock();
// Wind (V2.33, F68). Shared by reference into every plant material, so one
// assignment per scene reaches them all. Defaults are the pre-F68 look: the old
// hard-coded (1.0, 0.7) diagonal at unit amplitude, which is what a site with no
// known wind still gets.
const windUniforms = {
  uTime: { value: 0 },
  uWindDir: { value: new THREE.Vector2(0.82, 0.57) },
  uWindAmp: { value: 1.0 },
  uGust: { value: 0.35 },
  uWindLean: { value: 0 },                 // 1 where the site's wind is known: what grows leans the way it goes (01b-surface.js)
  // A 0-255 coverage grid of the design's own wind shadow, rasterised
  // Python-side (src/wind_scene.py) because a vertex shader cannot test
  // point-in-polygon. One shared texture sampled by world XZ — no per-instance
  // attribute, and it works for baked and procedural plants alike.
  uShelter: { value: null },
  uShelterRect: { value: new THREE.Vector4(0, 0, 1, 1) },
  uHasShelter: { value: 0 },
};

// ── seeded PRNG (mulberry32) ────────────────────────────────────────────────
function mulberry32(a) {
  return function() {
    a |= 0; a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
}

function hashPid(pid) {
  if (pid == null) return 0;
  if (typeof pid === 'number') return Math.abs(pid);
  let h = 0; const s = String(pid);
  for (let i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) | 0;
  return Math.abs(h);
}

// ── seasonal color modifier ─────────────────────────────────────────────────
const _skyCol = new THREE.Color(SKY);
// What a declining plant fades toward: dry straw, witherColor's own colour.
// Until V3.43 it was the sky, and a struggling plant was drawn as a pale ghost.
const _dryCol = new THREE.Color(0x8a7a3c);
// A plant the scene still draws (V3.43): not shaded out (`health_state`), not a
// short-lived kind past its years (`gone`, src/scene_contract.py). Everything
// that walks the scene's plants asks this, so nothing is an obstacle, a click
// or a bee's flower after it has gone.
function standing(p) {
  return !p.gone && p.health_state !== 'dead';
}
// Or will as soon as it is made (V4.93, 28n-waves.js): it is in no picture yet, but nobody is put where it will be.
function takesRoom(p) { return standing(p) || p.gone === 'coming'; }

// `fallHex` (V2.29) is the species' own autumn colour from the seed data
// (schema v47 fall_color) — an aspen's clear yellow, a dogwood's red, a
// tamarack's gold. Empty means either an evergreen or a species that does not
// colour up, and the generic amber is used, which is what every plant got
// before there was any data to do better with.
const _FALL_GENERIC = '#d4a030';
function seasonalColor(hex, foliageType, month, fallHex) {
  const c = new THREE.Color(hex || '#66bb6a');
  const ft = (foliageType || '').toLowerCase();
  if (ft === 'evergreen') {
    if (month >= 11 || month <= 2) c.multiplyScalar(0.85);
    return c;
  }
  if (ft === 'deciduous' || ft === 'semi-evergreen') {
    if (month >= 4 && month <= 5)
      c.lerp(new THREE.Color('#c8e06a'), 0.3);
    else if (month >= 9 && month <= 10)
      // A species with a recorded autumn colour goes most of the way to it;
      // without one it takes the old generic amber shift.
      c.lerp(new THREE.Color(fallHex || _FALL_GENERIC), fallHex ? 0.8 : 0.55);
    else if (month >= 11 || month <= 3)
      c.set('#8b7355');
    return c;
  }
  if (month >= 11 || month <= 3) c.lerp(new THREE.Color('#a09060'), 0.5);
  return c;
}

let renderer;
// ── When there is no WebGL (V3.84, F267) ────────────────────────────────────
// Chromium keeps a list of graphics drivers it will not use, and with the
// driver on it WebGL is off: the 3D view showed only an error. The app passes
// the way it is drawing in the address (src/graphics_flow.query), and the
// error screen offers the next way to try; a button asks Python by setting the
// page's title, because the bridge is not up when this fails. Choosing
// restarts the app (src/graphics_mode.py holds the switches).
const GRAPHICS_WORDS = {
  card: 'Try the graphics card anyway',
  software: 'Draw without the graphics card (slower)',
  auto: 'Use the graphics card as before',
};
window.permaAskGraphics = function (mode) {
  document.title = 'prairie-crocus:graphics:' + mode + ':' + Date.now();
};
// No inline handlers in this page's markup (V4.44, F388): its policy refuses
// them. A button that asks for a way of drawing says which in data-graphics,
// and a photograph that may be missing says in data-gone what goes with it
// ("figure", else the picture alone). On the document, in the capture phase,
// so a message written again, a card rebuilt or a handler that stops the
// click on its way up changes nothing; and set before the renderer is tried,
// since the graphics buttons are the screen shown when it fails.
document.addEventListener('click', function (ev) {
  const b = ev.target && ev.target.closest
    ? ev.target.closest('button[data-graphics]') : null;
  if (b) window.permaAskGraphics(b.dataset.graphics);
}, true);
document.addEventListener('error', function (ev) {
  const img = ev.target;
  if (!img || img.tagName !== 'IMG' || !img.dataset || !img.dataset.gone) return;
  const gone = img.dataset.gone === 'figure' ? img.closest('figure') : img;
  if (gone) gone.remove();
}, true);
function bootGraphicsHtml(params) {
  const mode = params.get('graphics') || 'auto';
  const win = (params.get('os') || '') === 'win'
    || (!params.get('os') && /Windows/.test(navigator.userAgent));
  const offer = mode === 'auto' ? (win ? ['card', 'software'] : ['card'])
    : mode === 'card' ? (win ? ['software', 'auto'] : ['auto']) : ['auto'];
  const why = {
    auto: 'This computer\'s graphics are not available to the 3D view: its '
      + 'driver may be one the browser inside the app will not use, or this '
      + 'is a virtual machine or a remote desktop.',
    card: 'Even with the driver\'s block lifted, this computer gives the 3D '
      + 'view no graphics.',
    software: 'Even drawn without the graphics card, the 3D view could not '
      + 'start.',
  }[mode] || '';
  const buttons = offer.map((m) => '<button type="button" class="gfx-ask" '
    + 'data-graphics="' + m + '">' + GRAPHICS_WORDS[m]
    + '</button>').join(' ');
  const undone = params.get('undone') ? 'The way of drawing you chose last '
    + 'time did not start, so it is drawn as before. ' : '';
  return '<b>3D needs WebGL</b><br>' + undone + why + ' The map and '
    + 'everything else still work.<br><br>' + buttons + '<br><br><span style="font-size:12px">'
    + 'Choosing one starts the app again.</span>';
}

try {
  // preserveDrawingBuffer lets the yard-photo bake read the canvas back with
  // toDataURL after an off-axis render (V1.65); negligible cost at this scale.
  renderer = new THREE.WebGLRenderer({ antialias: true,
                                       preserveDrawingBuffer: true });
} catch (e) {
  window.permaRenderer = { webgl: false, name: '', software: false };
  window.permaBootError = bootGraphicsHtml(new URLSearchParams(location.search));
  window.permaFatal(window.permaBootError);
  throw e;
}
// Cap the pixel ratio so 4K / Retina panels don't render 4× the fragments on
// modest GPUs (the visual gain past ~1.5× is negligible here).
let viewRatioMost = 1.5;                 // (less where 28-adapt.js turns it down)
function viewRatio() { return Math.min(window.devicePixelRatio, viewRatioMost); }
renderer.setPixelRatio(viewRatio());
// One made ready before its window was ever shown has no size yet, nor its screen's scale (V4.88,
// src/scene3d_early_flow.py): it is drawn at a usual one until the window says (08-modes.js).
function viewSize() { return [innerWidth || 1200, innerHeight || 760]; }
renderer.setSize(...viewSize());
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
// Filmic tone mapping (V2.12): rolls highlights off gently and deepens the
// greens — the single biggest step away from the old flat, clipped look.
// Light intensities below are tuned for it.
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.15;
document.body.appendChild(renderer.domElement);

// ── What the browser loses is said again (V4.86) ────────────────────────────
//
// In the app's own window the browser sometimes drops the page's depth test in
// the middle of a frame. It goes on answering that the test is on, and for that
// reason throws away every "on" three.js says after it, so from then on
// whatever is drawn last is in front: the sky over the ground, a house seen
// through its own front, for as many frames as it takes something to switch the
// test for a reason of its own. (Seen on Linux, Qt 6.12 over Mesa, which Qt says
// it does not support: 14 frames of 128. V4.80 did it too. Never in a browser by
// itself, and nobody has looked for it on Windows.)
//
// Off and then on does reach it. So a frame begins with that, and its picture
// does again once its shadows are drawn. It goes through three.js's own record
// of what is set, and ends as three.js thinks it is: where nothing was lost,
// nothing changes.
function sayDepthAgain() {
  const st = renderer.state;
  st.buffers.depth.setTest(false); st.buffers.depth.setTest(true);
  st.buffers.depth.setMask(false); st.buffers.depth.setMask(true);
  // Which sides are left out is lost with it; every material says its own.
  st.disable(renderer.getContext().CULL_FACE); st.setFlipSided(true); st.setFlipSided(false);
}

// ── A picture nothing shows through (V4.86) ─────────────────────────────────
//
// three.js always asks for a canvas that can be seen through, whatever it is
// told, and the browser lays it over the page. A plant drawn from its picture
// writes how much of itself is there at each edge (alphaToCoverage: that is what
// softens it), and that stayed in the canvas: a dot a third see-through, on a
// page of #cfe3f2. So every far plant wore a pale outline and every crown was
// salted with white, worst by night, from V4.56 on. The owner, 24 December 2026:
// *"I also dislike the white/light border the plants have from a distance"*.
// None of our own pictures had it: they are read from the canvas, and a JPEG has
// nothing behind it.
//
// So when a frame is drawn its dots are made solid, all at once, and their
// colours are left as they are.
const _clearWas = new THREE.Color();
function closeTheCanvas() {
  const gl = renderer.getContext(), st = renderer.state.buffers.color;
  st.setClear(0, 0, 0, 1);
  gl.colorMask(false, false, false, true);
  gl.clear(gl.COLOR_BUFFER_BIT);
  st.setMask(false); st.setMask(true);   // (three.js keeps its own record of the mask: this says it whatever that was)
  renderer.setClearColor(renderer.getClearColor(_clearWas), renderer.getClearAlpha());   // and what it clears with
}
{
  const draw = renderer.render;
  let shadows = null;
  renderer.render = function (...of) {
    if (renderer.shadowMap !== shadows) {   // three.js makes another for a card that came back
      shadows = renderer.shadowMap;
      const cast = shadows.render;
      shadows.render = function (...what) { if (typeof castShadows === 'function') castShadows(cast, this, what); else cast.apply(this, what); sayDepthAgain(); };
    }
    sayDepthAgain();
    draw.apply(this, of);
    if (!renderer.getRenderTarget()) closeTheCanvas();
  };
}

const scene = new THREE.Scene();
scene.matrixAutoUpdate = false;           // it is nowhere but here, or all that stands in it is placed again in every frame (01f-still.js)
// The gradient sky dome (below) is the backdrop; fog blends the ground plane
// into its horizon band. Both colours track the sun via updateAtmosphere.
scene.fog = new THREE.Fog(0xeaf2f8, 380, 1500);

const camera = new THREE.PerspectiveCamera(50, viewSize()[0] / viewSize()[1], 0.1, 4000);
camera.position.set(45, 38, 55);

const controls = new OrbitControls(camera, renderer.domElement);
// Never go underground: as low as what it turns about, and lower where the ground
// under the eye lies lower. A person at the street looks up, at a tall house or at a
// yard above the road; held level with what they look at, their eyes were up to a
// metre too high (V5.13, F506).
const _LEVEL = Math.PI / 2 - 0.02, _MOST_UP = Math.PI / 2 + 0.35;
// How near the eye may come, as it comes near to what it looks at (V5.31, F571). It stayed
// half a metre over the ground and saw nothing nearer than ten centimetres. An insect on a low
// flower is as large as it is now, when somebody comes near, and it takes a hand's breadth to
// look at one. From three quarters of a metre off and farther both are what they were.
// `far`: how far the eye is from what it looks at, m.
function eyeSees(far) { return Math.max(0.01, Math.min(0.1, 0.2 * far)); }        // nothing nearer than this is drawn
function eyeStands(far) { return Math.min(0.5, 0.05 + 0.6 * far); }               // over the ground
controls.minDistance = 0.025;
function eyeFloorAt(x, z, far) {         // the lowest it goes there: over the snow as well
  const snow = typeof snowTopAt === 'function' ? snowTopAt(x, -z) + 0.05 : 0;
  return terrainHeightAt(x, -z, lastTerrain) + Math.max(eyeStands(far), snow);
}
function eyeRange() {                    // in Look, once a frame (08-modes.js) and for a picture (05-flowers.js); Walk and Fly have their own
  if (walkMode || beeMode) return;
  const near = eyeSees(camera.position.distanceTo(controls.target));
  if (Math.abs(near - camera.near) > 0.02 * near) _setCameraRange(near, camera.far);         // 06-fly.js
}
controls.maxPolarAngle = _LEVEL;
const _orbitUpdate = controls.update;
controls.update = function (dt) {
  if (typeof terrainHeightAt === 'function' && typeof lastTerrain !== 'undefined') {
    const p = camera.position, far = p.distanceTo(controls.target);
    const floor = eyeFloorAt(p.x, p.z, far) - controls.target.y;
    const low = far > 0.01 ? Math.acos(Math.max(-1, Math.min(1, floor / far))) : _LEVEL;
    controls.maxPolarAngle = Math.min(_MOST_UP, Math.max(_LEVEL, low));
  }
  return _orbitUpdate.call(controls, dt);
};
controls.target.set(0, 0, 0);
// LEFT IS THE ACTION BUTTON. RIGHT IS THE CAMERA. (V2.45, user feedback:
// *"I want the L click to be the action button (catch, plant, remove, identify,
// etc.) the R button should be the rotate the view (camera control) button"*.)
//
// V2.37 made left PAN — the Google Earth convention — back when a left click
// only opened an information card, so the two verbs sharing a button cost
// nothing. V2.43/V2.44 gave the left button real work (plant, pull, net), and
// a gesture that both pans the view and puts a tree in the ground is a gesture
// you cannot use confidently. So left drops its camera verb entirely.
//
// Panning keeps two homes so it is never unreachable: the middle button, and
// the arrow keys (below) for anyone on a trackpad without one.
controls.mouseButtons = {
  LEFT: null,                    // reserved for actions — see 16-editing.js
  MIDDLE: THREE.MOUSE.PAN,
  RIGHT: THREE.MOUSE.ROTATE
};
// Arrow-key panning, so the middle button is a convenience rather than a
// requirement. Safe to bind globally: walk mode disables `controls` outright
// and takes the arrow keys for walking (08-modes.js).
controls.keys = { LEFT: 'ArrowLeft', UP: 'ArrowUp',
                  RIGHT: 'ArrowRight', BOTTOM: 'ArrowDown' };
controls.listenToKeyEvents(window);
// Right-drag is now a camera gesture in EVERY mode, so the browser's context
// menu has to stay out of the way in every mode. OrbitControls suppresses it
// only while it is enabled — and walk mode and bee mode both disable it, which
// is exactly where a right-drag would otherwise pop a menu mid-look.
renderer.domElement.addEventListener('contextmenu', (e) => e.preventDefault());
// Put the camera in the scene graph so objects parented to it (the bee avatar in
// "fly as a bee" mode) are traversed and rendered. Harmless for normal rendering.
scene.add(camera);

// Hover → name (V1.99; wildlife V2.12): raycast the ambient creatures first
// (so you can tell what a bug is — "Bumble bee · nectar on Wild Bergamot"), then
// fall back to the instanced plant meshes (each carries userData.pick = [name
// per instance]). Throttled; flower point-sprites aren't pickable.
const CASTS_ONLY = 1;                    // the layer of what is drawn for its shadow and not for the picture (V4.92, 01f-still.js)
function pickingRay() { const r = new THREE.Raycaster(); r.layers.enable(CASTS_ONLY); return r; }      // (a click finds that too)
const _ray = pickingRay();
const _ptr = new THREE.Vector2();
let _lastPick = 0;
// The name beside the pointer is of what was under it when it last moved. Where
// the picture moves on under a pointer that rests, it goes: another design's 3D
// had "Shrubby Cinquefoil" in the middle of every view (V5.13). stepTip, from
// the loop, sees a camera that moved and a yard that was swapped.
const _tip = { up: false, from: new THREE.Vector3(), turned: new THREE.Quaternion(), yard: null };
function showTip(html) {
  const tip = document.getElementById('plant-tip');
  if (tip) { if (html) tip.innerHTML = html; tip.style.display = html ? 'block' : 'none'; }
  _tip.up = !!(tip && html);
  if (_tip.up) { _tip.from.copy(camera.position); _tip.turned.copy(camera.quaternion); _tip.yard = designGroup; }
}
function stepTip() {
  if (_tip.up && (_tip.yard !== designGroup || _tip.from.distanceToSquared(camera.position) > 4e-4
      || _tip.turned.angleTo(camera.quaternion) > 0.004)) showTip('');
}
// Forward-declared here (the FIRST chunk) though it's built in 07-wildlife.js:
// the pointermove handler just below reads wildlifeGroup, and can fire while
// chunks 02–07 are still async-loading. Declaring it in 07 left a window where
// the binding didn't exist yet → "wildlifeGroup is not defined" latched the
// error overlay and blanked the scene. Same convention as plantsGroup/scene.
let wildlifeGroup = null;
const _REL_WORDS = { nectar: 'sips nectar at', pollen: 'gathers pollen at',
  larval_host: 'lays eggs on', fruit_food: 'eats fruit of', seed_food: 'eats seed of',
  cover: 'shelters in', nesting: 'nests in' };
function _critterAt(object) {
  let o = object;
  while (o) { if (o.userData && o.userData.critterInfo) return o.userData.critterInfo; o = o.parent; }
  return null;
}
// The ONE scene pick, shared by the hover tip here and the click-to-learn card
// in 10-inspect.js. They used to be two near-identical raycasters that had
// drifted apart — one filtered on `userData.pick` (names) and the other on
// `userData.pickId` (dossier keys), so a mesh could be hoverable and not
// clickable. Returns {type:'fauna'|'plant', info|key, name} or null.
//
// TOLERANCE. A single exact ray against alpha-tested leaf ribbons means a small
// herb or a groundcover leaf is a few tens of pixels of hittable geometry at
// orbit distance, and clicks on it simply do nothing — the reported "sometimes
// I press a plant and it does not select". So the pick is a short spiral of
// sample rays: dead centre first (an exact hit always wins), then two rings of
// four. Picking is not per-frame work, so the extra casts are free, and keeping
// the offsets small means it forgives a near miss without ever selecting a
// plant that isn't under the cursor.
const _PICK_RINGS = [0, 7, 14];       // CSS px from the pointer
const _PICK_SPOKES = 4;
function _pickOffsets() {
  const out = [[0, 0]];
  for (let i = 1; i < _PICK_RINGS.length; i++) {
    const rad = _PICK_RINGS[i];
    for (let s = 0; s < _PICK_SPOKES; s++) {
      const a = (s / _PICK_SPOKES) * Math.PI * 2 + (i === 2 ? Math.PI / 4 : 0);
      out.push([Math.cos(a) * rad, Math.sin(a) * rad]);
    }
  }
  return out;
}
const _PICK_OFFSETS = _pickOffsets();

function scenePick(clientX, clientY, opts) {
  const wantPlants = !opts || opts.plants !== false;
  const rect = renderer.domElement.getBoundingClientRect();
  // Gather once, not per sample ray.
  const critters = [];
  if (wildlifeGroup && wildlifeGroup.visible) {
    wildlifeGroup.traverse(o => { if (o.isMesh && _critterAt(o)) critters.push(o); });
  }
  const plants = [];
  if (wantPlants && plantsGroup) {
    plantsGroup.traverse(o => {
      if (o.isInstancedMesh && (o.userData.pick || o.userData.pickId)) plants.push(o);
    });
  }
  for (const [dx, dy] of _PICK_OFFSETS) {
    const exact = !dx && !dy;              // under the pointer itself; `d`: how far from the eye (V4.98, for 20d-bench.js)
    _ptr.x = ((clientX + dx - rect.left) / rect.width) * 2 - 1;
    _ptr.y = -((clientY + dy - rect.top) / rect.height) * 2 + 1;
    _ray.setFromCamera(_ptr, camera);
    // Creatures first — they sit in front of the plants they're using, and a
    // click that lands on a bee should be about the bee.
    if (critters.length) {
      const ch = _ray.intersectObjects(critters, false);
      if (ch.length) {
        const info = _critterAt(ch[0].object);
        if (info && info.name) return { type: 'fauna', key: info.name, info, exact, d: ch[0].distance };
      }
    }
    if (plants.length) {
      const hits = _ray.intersectObjects(plants, false);
      for (const h of hits) {
        const ud = h.object.userData;
        const id = ud.pickId && ud.pickId[h.instanceId];
        const nm = ud.pick && ud.pick[h.instanceId];
        if (id != null || nm) return { type: 'plant', key: id, name: nm || '', exact, d: h.distance, mesh: h.object, nth: h.instanceId };
      }
    }
  }
  return null;
}

renderer.domElement.addEventListener('pointermove', (ev) => {
  const tip = document.getElementById('plant-tip');
  if (!tip) return;
  tip.style.left = ev.clientX + 'px'; tip.style.top = ev.clientY + 'px';
  const now = performance.now();
  if (now - _lastPick < 45) return;             // throttle the raycast
  _lastPick = now;
  const hit = scenePick(ev.clientX, ev.clientY);
  let html = '';
  if (typeof benchUnder === 'function' && benchUnder(ev.clientX, ev.clientY, hit)) html = benchWords();
  else if (hit && hit.type === 'fauna') {
    const info = hit.info;
    const verb = _REL_WORDS[info.rel] || 'uses';
    html = '🐾 <b>' + esc(info.name) + '</b>'
      + (info.on ? ' · ' + verb + ' ' + esc(info.on) : '')
      // V2.45: the wingbeat, banded and labelled with its basis. A number
      // nobody can see teaches nothing (P5), and "measured" vs "estimated" is
      // a distinction the tip has to keep (P9).
      + (info.beat ? '<br><span style="opacity:.75">' + esc(info.beat) + '</span>' : '')
      // V2.46c: how big it really is, and whether the screen is exaggerating.
      // This replaced a "Creatures: x3" dropdown — a control that told you the
      // whole scene was magnified but not which animals or by how much. Per
      // creature, only when it matters, with the real measurement in it.
      + (info.size ? '<br><span style="opacity:.75">' + esc(info.size) + '</span>' : '');
  } else if (hit) {
    html = esc(hit.name);   // a design file's own words: text, never markup (V4.32)
  }
  showTip(html);
});
// 'mouseleave', never 'pointerleave': the app's own window sends the page no
// such event, and a name was left standing at the picture's edge (F521).
renderer.domElement.addEventListener('mouseleave', () => showTip(''));

const hemi = new THREE.HemisphereLight(0xdfeefc, 0x5d6e51, 0.9);
scene.add(hemi);
const sun = new THREE.DirectionalLight(0xfff4d6, 2.4);
sun.castShadow = true;
// 1024 is plenty: the crisp per-plant grounding comes from the cheap contact-
// shadow discs, not this map — halving it lightens the shadow pass for weak GPUs.
sun.shadow.mapSize.set(1024, 1024);
// Acne/peter-panning tune for a metre-scale scene with thin foliage shells.
sun.shadow.bias = -0.0003;
sun.shadow.normalBias = 0.02;
scene.add(sun, sun.target);

// ── sky dome + time-of-day atmosphere (V2.12) ───────────────────────────────
// A cheap BackSide sphere with a zenith→horizon gradient and an analytic sun
// disc/halo, replacing the flat background colour. updateAtmosphere() slides
// the palette between noon and golden hour from the sun's altitude, and keeps
// the fog + key light in step — so the "Time of day" slider now changes the
// whole mood of the scene, not just the shadow angle.
const skyU = {
  uZenith:  { value: new THREE.Color(0x7fb3e0) },
  uHorizon: { value: new THREE.Color(0xeaf2f8) },
  uSunDir:  { value: new THREE.Vector3(0, 1, 0) },
  uSunGlow: { value: new THREE.Color(0xfff2cc) },
  uGlowAmt: { value: 0.3 },
  // A shower's cloud, how far it has closed, and where it has blown to (28e-rain.js, V5.13).
  uClouds:  { value: 0 },
  uCloudMap: { value: null },
  uCloudGo: { value: new THREE.Vector2() },
};
const skyDome = new THREE.Mesh(
  new THREE.SphereGeometry(2600, 32, 15),
  new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: skyU,
    vertexShader: [
      'varying vec3 vDir;',
      'void main() {',
      '  vDir = normalize(position);',
      '  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);',
      '}',
    ].join('\n'),
    fragmentShader: [
      'varying vec3 vDir;',
      'uniform vec3 uZenith; uniform vec3 uHorizon; uniform vec3 uSunGlow;',
      'uniform vec3 uSunDir; uniform float uGlowAmt;',
      'uniform float uClouds; uniform sampler2D uCloudMap; uniform vec2 uCloudGo;',
      'void main() {',
      '  float h = clamp(vDir.y, 0.0, 1.0);',
      '  float t = pow(1.0 - h, 2.2);',                 // haze thickens low
      '  vec3 col = mix(uZenith, uHorizon, t);',
      '  float s = clamp(dot(normalize(vDir), normalize(uSunDir)), 0.0, 1.0);',
      '  col += uSunGlow * (pow(s, 350.0) * 1.1 + pow(s, 24.0) * uGlowAmt);',
      '  if (uClouds > 0.0) {',                          // a low ceiling, its folds closer together toward the horizon
      '    vec2 p = normalize(vDir).xz / (h + 0.16);',
      '    vec4 broad = texture2D(uCloudMap, p * 0.034 + uCloudGo), fold = texture2D(uCloudMap, p * 0.11 + uCloudGo * 1.8);',
      '    float heavy = smoothstep(0.28, 0.78, broad.r * 0.62 + fold.r * 0.26 + fold.b * 0.12);',
      '    col *= 1.0 + uClouds * smoothstep(0.02, 0.3, h) * mix(0.2, -0.25, heavy);',
      '  }',
      '  gl_FragColor = vec4(col, 1.0);',
      '}',
    ].join('\n'),
  }));
skyDome.name = 'sky';
scene.add(skyDome);

// Noon ↔ low-sun palettes; t is driven from the sun's altitude in setSun.
const _ATM = {
  zenNoon: new THREE.Color(0x7fb3e0), zenLow: new THREE.Color(0x54719f),
  horNoon: new THREE.Color(0xeaf2f8), horLow: new THREE.Color(0xf5c88e),
  sunNoon: new THREE.Color(0xfff4d6), sunLow: new THREE.Color(0xffb45e),
};
// How many of a house's lamps are on, 0 to 1: the first as the sun comes within 6 degrees of the
// horizon, all that are lit at all by night (02q-house.js, V5.49).
const houseLamps = { value: 0 };
function updateAtmosphere(altDeg) {
  const t = Math.pow(Math.max(0, Math.min(1, altDeg / 30)), 0.65);  // 1 = high sun
  skyU.uZenith.value.copy(_ATM.zenLow).lerp(_ATM.zenNoon, t);
  skyU.uHorizon.value.copy(_ATM.horLow).lerp(_ATM.horNoon, t);
  skyU.uSunGlow.value.copy(_ATM.sunLow).lerp(_ATM.sunNoon, t);
  skyU.uGlowAmt.value = 0.25 + 0.55 * (1 - t);         // bigger halo when low
  sun.color.copy(_ATM.sunLow).lerp(_ATM.sunNoon, t);
  sun.intensity = 1.5 + 0.9 * t;                       // softer key when low
  hemi.intensity = 0.55 + 0.35 * t;
  houseLamps.value = Math.max(0, Math.min(1, (6 - altDeg) / 7));
  _hazeOfSky();                                        // ground melts into haze
}
// The dome writes its colours as they are and all else through the screen's own
// curve, so the haze in the sky's colour came out lighter than the sky: a white
// band along the horizon by day and a blue one by night, seen since the ground
// there is a lawn (V4.97).
function _hazeOfSky() { scene.fog.color.copy(skyU.uHorizon.value).convertSRGBToLinear(); }

// ── Night (V2.12) ────────────────────────────────────────────────────────────
// A moonlit render for when the sun is down: a deep sky, a moon disc high in the
// sky feeding the "sun" glow + a dim cool key light, a field of stars, and lower
// exposure. Toggled from permaSetScene via the contract's is_night flag.
let sceneNight = false;
let moonMesh = null, starField = null;
const _NIGHT = {
  zen: new THREE.Color(0x0b1430), hor: new THREE.Color(0x243a5a),
  moon: new THREE.Color(0xdfe6f2),
};
function ensureNightSky() {
  if (starField) return;
  // Stars: a Points field on the inside of a large sphere (upper hemisphere).
  const N = 500, pos = new Float32Array(N * 3);
  const rng = mulberry32(90210);
  for (let i = 0; i < N; i++) {
    const u = rng(), v = rng() * 0.75;              // bias to the upper sky
    const th = u * Math.PI * 2, ph = Math.acos(1 - v);
    const R = 2400;
    pos[i * 3] = Math.sin(ph) * Math.cos(th) * R;
    pos[i * 3 + 1] = Math.cos(ph) * R;
    pos[i * 3 + 2] = Math.sin(ph) * Math.sin(th) * R;
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  starField = new THREE.Points(g, new THREE.PointsMaterial({
    color: 0xeaf0ff, size: 7, sizeAttenuation: true, transparent: true,
    opacity: 0.9, depthWrite: false, fog: false }));
  starField.name = 'stars'; starField.visible = false;
  scene.add(starField);
  if (!GLOW_TEX) GLOW_TEX = makeGlowTexture();
  // A crisp moon disc as a camera-facing sprite (so it never goes edge-on).
  const mc = document.createElement('canvas'); mc.width = mc.height = 64;
  const mg = mc.getContext('2d');
  mg.fillStyle = '#eef1f7'; mg.beginPath(); mg.arc(32, 32, 30, 0, Math.PI * 2); mg.fill();
  const moonTex = new THREE.CanvasTexture(mc);
  const moonGroup = new THREE.Group();
  const disc = new THREE.Sprite(new THREE.SpriteMaterial({ map: moonTex,
    transparent: true, depthWrite: false, fog: false }));
  disc.scale.setScalar(220);
  const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: GLOW_TEX,
    color: 0xcfe0ff, transparent: true, opacity: 0.5, depthWrite: false,
    blending: THREE.AdditiveBlending, fog: false }));
  halo.scale.setScalar(560);
  moonGroup.add(halo, disc);
  moonMesh = moonGroup; moonMesh.name = 'moon'; moonMesh.visible = false;
  scene.add(moonMesh);
}
function setNight() {
  sceneNight = true;
  houseLamps.value = 1;
  ensureNightSky();
  const moonDir = new THREE.Vector3(0.35, 0.86, 0.37).normalize();
  skyU.uZenith.value.copy(_NIGHT.zen);
  skyU.uHorizon.value.copy(_NIGHT.hor);
  skyU.uSunDir.value.copy(moonDir);       // the "sun" glow becomes the moon glow
  skyU.uSunGlow.value.copy(_NIGHT.moon);
  skyU.uGlowAmt.value = 0.12;
  _hazeOfSky();
  // Dim, cool moonlight from the moon's direction — enough to read the foliage
  // as silhouettes with a hint of colour, but unmistakably night.
  sun.color.set(0xaec4ee); sun.intensity = 0.6;
  hemi.color.set(0x3a4c70); hemi.groundColor.set(0x141c2a); hemi.intensity = 0.5;
  sun.position.copy(moonDir).multiplyScalar(300); sun.target.position.set(0, 0, 0);
  renderer.toneMappingExposure = 1.0;
  moonMesh.position.copy(moonDir).multiplyScalar(1900); moonMesh.visible = true;
  starField.visible = true;
}
// (Whatever sceneNight says: permaSetScene has set it by the time it asks, and
// until V4.86 a day built after a night kept the moon and the stars.)
function setDay() {
  sceneNight = false;
  hemi.color.set(0xdfeefc); hemi.groundColor.set(0x5d6e51);
  renderer.toneMappingExposure = 1.15;
  if (moonMesh) moonMesh.visible = false;
  if (starField) starField.visible = false;
}

// Everything rebuilt per scene push lives under one group.
let designGroup = null;
let lastOrigin = null;      // {lat, lng} for the legacy permaSetPlants hook
let lastMonth = 6;          // last scene month, for the legacy permaSetPlants hook
let lastYear = 0;           // last scene year, for the legacy permaSetPlants hook
let lastTerrain = null;     // last scene terrain, for the legacy permaSetPlants hook
let plantsGroup = null;     // sub-group holding plant instanced meshes
let framedOrigin = null;    // origin the camera was last auto-framed on
let lastBounds = null;      // last scene bounds: the stage, floored at ±25 m
// The design's own extent and where to stand (scene.focus / scene.views,
// src/scene_views.py, V3.43). Every camera was placed from `bounds` until then,
// so an 11 x 8 m yard was about 1% of the opening picture.
let lastFocus = null, lastViews = null;
function frameBox() { return lastFocus || lastBounds; }

function sunVector(azDeg, altDeg) {
  // azimuth CW from north; scene: north = -z, east = +x.
  const az = azDeg * Math.PI / 180, alt = altDeg * Math.PI / 180;
  return new THREE.Vector3(
    Math.sin(az) * Math.cos(alt),    // east
    Math.sin(alt),                   // up
    -Math.cos(az) * Math.cos(alt),   // north → -z
  );
}

function setSun(azDeg, altDeg) {
  const v = sunVector(azDeg, altDeg);
  skyU.uSunDir.value.copy(v);          // sun disc + halo in the sky dome
  updateAtmosphere(altDeg);
  // Round the target, which 01e-light.js's fitShadowToYard puts at the yard's
  // centre (V3.53); the origin until a scene has said where the yard is.
  sun.position.copy(sun.target.position).addScaledVector(v, 300);
}
setSun(180, 55);   // sane default until the host pushes the real sun

// Resize the sun's shadow frustum to the scene — always safe to re-run.
function fitShadow(bounds) {
  const w = bounds.max_x - bounds.min_x, d = bounds.max_y - bounds.min_y;
  const r = Math.max(w, d) * 0.75;
  const cam = sun.shadow.camera;
  cam.left = -r; cam.right = r; cam.top = r; cam.bottom = -r;
  cam.near = 1; cam.far = 900;
  cam.updateProjectionMatrix();
}

// Point the camera + orbit target at the design. Only called on the first
// scene or when a different design is opened — never on a slider re-push — so
// the user's own orbit/zoom is preserved across Year/season changes.
function frameCamera(bounds) {
  if (!bounds) return;
  const w = bounds.max_x - bounds.min_x, d = bounds.max_y - bounds.min_y;
  const r = Math.max(w, d) * 0.75;
  const cx = (bounds.min_x + bounds.max_x) / 2;
  const cz = -(bounds.min_y + bounds.max_y) / 2;
  const gy = terrainHeightAt(cx, -cz, lastTerrain);    // the pivot is ON the ground
  controls.target.set(cx, gy, cz);
  camera.position.set(cx + r * 0.9, gy + r * 0.85, cz + r * 1.1);
  controls.update();
}

// The orbit on a slope (V3.04). The terrain's heights are metres above the
// site's lowest point, and maxPolarAngle only kept the camera above the plane
// through its pivot, so with the pivot at 0 an orbit turned low went into the
// hill on the uphill side, where the one-sided ground vanishes and the sky
// shows through. The pivot sits on the ground (frameCamera, and here when the
// terrain arrives after the first push, carrying the view with it), and the
// render loop keeps the camera half a metre above the ground under it.
function groundKey(t) {
  return t ? [t.base_m, t.rows, t.cols, t.min_x, t.min_y, t.max_x, t.max_y].join() : '';
}
// A person's eye is not carried with it (V5.13, F506): who stands at the street, where
// the window opens, stands on the ground there, and looks a metre or two over the
// ground of the yard. What they looked at was put ON that ground, a second after a yard
// had opened whose ground came from the network, and the eye went down after it, to
// the height of a knee. `was` is the ground until now; a move under way settles too.
const _STANDS_M = 3;                     // an eye lower than this over the ground is a person's
function settleOrbitOnGround(was) {
  const rose = (p) => landHeightAt(p.x, -p.z, lastTerrain) - landHeightAt(p.x, -p.z, was);
  const views = [[camera.position, controls.target]];
  if (typeof moveEnds === 'function') views.push(...moveEnds());        // 29-camera.js
  for (const [eye, pivot] of views) {
    const stands = eye.y - terrainHeightAt(eye.x, -eye.z, was) < _STANDS_M;
    eye.y += rose(stands ? eye : pivot);
    pivot.y += rose(pivot);
  }
  controls.update();
}
function keepAboveGround() {
  const g = eyeFloorAt(camera.position.x, camera.position.z, camera.position.distanceTo(controls.target));
  if (camera.position.y < g) camera.position.y = g;
}

function fadeToward(hex, opacity) {
  // opacity < 1 is a declining plant since V3.43: toward dry straw, not sky.
  const c = new THREE.Color(hex || '#66bb6a');
  return c.lerp(_dryCol, 1 - Math.max(0, Math.min(1, opacity ?? 1)));
}

// The line at the top left, in plain words (V3.43). It read "Year 0 · 367 plants
// · 4 structure footprint(s)": year 0 is the design fully grown, and the count
// included the trees already there and every plant that had died. It is the
// moment and the plants that stand, and no more: what the years had taken stood
// beside it until V5.13, with a list behind a button (F498; the owner: "I want
// it to feel less cluttered").
const _HUD_MONTHS = ['', 'January', 'February', 'March', 'April', 'May', 'June',
  'July', 'August', 'September', 'October', 'November', 'December'];
function hudText(sc) {
  const n = (k, one, many) => k + ' ' + (k === 1 ? one : many);
  let here = 0;
  for (const p of sc.plants || []) if (p.plant_id != null && standing(p)) here++;   // null: nobody placed it
  // The toolbar's own words for the year (27-views.js, V3.44).
  const when = typeof whenWords === 'function' ? whenWords(sc.year, sc.month)
    : (sc.year ? 'Year ' + sc.year : 'Fully grown');
  const parts = ['<b>' + when + '</b>',
                 _HUD_MONTHS[sc.month] || '', here ? n(here, 'plant', 'plants') : ''];
  // Planted over several years (V4.37, src/planting_years.py): what this
  // year's planting was, and what has not gone in yet.
  const st = sc.stage;
  if (st && st.year > 0 && st.year <= st.years) {
    parts.push('year ' + st.year + ' of ' + st.years + ' of planting');
    if (st.waiting) parts.push(st.waiting.toLocaleString('en') + ' still to go in');
  }
  return parts.filter(Boolean).join(' &nbsp;·&nbsp; ');
}

// Succession health (src/succession_engine.py): as the growing overstory shades
// an understory plant past its sun tolerance, its `health` falls 1 → 0 and we
// blend the foliage toward a dry straw-brown so it reads as *withered* rather
// than merely faded. Dead plants (health_state === 'dead') are dropped upstream
// in buildPlants, so this handles the healthy→declining transition. Takes and
// returns a THREE.Color (slots between seasonalColor and fadeColor).
function witherColor(col, health) {
  const h = Math.max(0, Math.min(1, health ?? 1));
  if (h >= 0.85) return col;
  return col.clone().lerp(new THREE.Color(0x8a7a3c), (0.85 - h) / 0.85 * 0.9);
}

// ── What falls (V2.24; redrawn V5.13, F434) ─────────────────────────────────
// Snow through the winter months, and rain while a shower lasts (28e-rain.js).
//
// Snow matches the snowy ground: a single-moment WINTER view of a prairie yard is
// snowy, so showing snow then is honest (P9). Rain is weather, not season: it falls
// in the Flyover's shower, which says what it is, and nowhere else.
//
// What is seen of either in the air is its depth: a few drops near the eye, large,
// soft and quick across the view, and behind them more and more, finer and fainter,
// until they are a haze. So each falls in three depths (`FALLS`, and RAIN's), and each
// depth is a box of drops ahead of the eye. The box goes with the eye, and the drops do
// not: one left behind at this side comes in at that one, so whoever walks or turns goes
// through them. The graphics card moves them all; the page says how far they have
// fallen and nothing more. (Until V5.13 it moved 1,400 flakes itself, one to
// every three hundred cubic metres, and carried them about with the camera.)
//
//   fallingDepth(d)                 one depth: d.n drops in a box d.box [across, high] m,
//                                   d.wide m across, never under d.least pixels
//   fallingGoes(mesh, by, much, t)  each frame: `by` [x, y, z] m farther, `much` of them (0 to 1)
const FALLS = {
  snow: {
    fall: 0.95, sway: 0.16,            // metres a second, and to either side as it comes
    depths: [
      { n: 1400, box: [13, 9], wide: 0.03, least: 2, most: 18, alpha: 0.6 },
      { n: 11000, box: [40, 24], wide: 0.045, least: 2, most: 8, alpha: 0.9 },
      { n: 16000, box: [120, 60], wide: 0.09, least: 1.8, most: 4, alpha: 0.85 },
    ],
  },
};
const _FALL_VERT = `attribute vec4 aDrop;
uniform vec3 uMid, uBox, uGone, uLong; uniform vec2 uView; uniform float uWide, uLeast, uMost, uMuch, uSway, uNow, uFocal;
varying vec2 vAt; varying float vMuch, vSky;
void main() {
  // Each has a pace of its own, and stands in the world: the box is what goes with the eye.
  float own = fract( aDrop.w * 13.7 ), turn = 6.2832 * fract( aDrop.w * 57.3 );
  vec3 p = aDrop.xyz * uBox + uGone * ( 0.8 + 0.4 * own );
  p = mod( p - uMid + 0.5 * uBox, uBox ) + uMid - 0.5 * uBox;
  vec3 edge = abs( p - uMid ) / ( 0.5 * uBox );
  p.xz += uSway * vec2( sin( uNow * ( 0.7 + own ) + turn ), cos( uNow * ( 0.55 + 0.8 * own ) + turn * 1.7 ) );
  vec4 a = viewMatrix * vec4( p, 1.0 ), b = viewMatrix * vec4( p - uLong * ( 0.75 + 0.5 * own ), 1.0 );
  vMuch = step( aDrop.w, uMuch ) * ( 1.0 - smoothstep( 0.78, 1.0, max( edge.x, max( edge.y, edge.z ) ) ) );
  vAt = vec2( position.x, position.y ); vSky = normalize( p - cameraPosition ).y;
  if ( vMuch <= 0.0 || a.z > - 0.35 || b.z > - 0.35 ) { gl_Position = vec4( 2.0, 2.0, 2.0, 1.0 ); return; }
  vec4 A = projectionMatrix * a, B = projectionMatrix * b;
  float half_ = uWide * uFocal / A.w, drawn = clamp( half_, uLeast, uMost );
  // One finer than a pixel is drawn a pixel wide and as much fainter.
  vMuch *= sqrt( min( 1.0, half_ / drawn ) ) * smoothstep( 0.35, 1.4, A.w );
  vec2 run = B.xy / B.w * uView - A.xy / A.w * uView; float long_ = length( run );
  vec2 up = long_ > 0.01 ? run / long_ : vec2( 0.0, 1.0 ), side = vec2( - up.y, up.x );
  vec4 at = mix( A, B, position.y );
#ifdef FALLS_ROUND
  at = A; at.xy += ( side * position.x + up * ( position.y * 2.0 - 1.0 ) ) * drawn / uView * A.w;
  vMuch *= 0.78 + 0.22 * sin( uNow * ( 2.0 + 3.0 * own ) + turn );            // it turns over as it comes
#else
  at.xy += ( side * position.x * drawn + up * ( position.y * 2.0 - 1.0 ) * uLeast ) / uView * at.w;
#endif
  gl_Position = at;
}`;
const _FALL_FRAG = `uniform vec3 uTint; uniform float uAlpha;
varying vec2 vAt; varying float vMuch, vSky;
void main() {
#ifdef FALLS_ROUND
  float there = smoothstep( 1.0, 0.25, length( vec2( vAt.x, vAt.y * 2.0 - 1.0 ) ) );
  vec3 col = uTint * mix( 1.0, 0.86, smoothstep( 0.0, 0.2, vSky ) );          // against the sky a flake is the darker of the two
#else
  float there = ( 1.0 - vAt.x * vAt.x ) * smoothstep( 0.0, 0.3, vAt.y ) * smoothstep( 1.0, 0.35, vAt.y );
  vec3 col = uTint;
#endif
  gl_FragColor = vec4( col, there * vMuch * uAlpha );
}`;
const _fallAhead = new THREE.Vector3(), FALLING = [];      // (every depth there is, of snow and of rain: made once)
function fallingDepth(d, round) {
  const geo = new THREE.InstancedBufferGeometry(), rng = mulberry32(7001 + d.n);
  geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0]), 3));
  geo.setIndex([0, 1, 2, 0, 2, 3]);
  geo.setAttribute('aDrop', new THREE.InstancedBufferAttribute(Float32Array.from({ length: d.n * 4 }, () => rng()), 4));
  geo.instanceCount = d.n;
  const u = { uMid: { value: new THREE.Vector3() }, uBox: { value: new THREE.Vector3(d.box[0], d.box[1], d.box[0]) }, uGone: { value: new THREE.Vector3() },
    uLong: { value: new THREE.Vector3() }, uView: { value: new THREE.Vector2(1, 1) }, uFocal: { value: 1 }, uWide: { value: d.wide / 2 }, uLeast: { value: d.least / 2 }, uMost: { value: d.most / 2 },
    uMuch: { value: 1 }, uSway: { value: 0 }, uNow: { value: 0 }, uTint: { value: new THREE.Color(1, 1, 1) }, uAlpha: { value: d.alpha } };
  const mesh = new THREE.Mesh(geo, new THREE.ShaderMaterial({ uniforms: u, vertexShader: _FALL_VERT, fragmentShader: _FALL_FRAG,
    defines: round ? { FALLS_ROUND: 1 } : {}, transparent: true, depthWrite: false, fog: false, side: THREE.DoubleSide }));
  mesh.frustumCulled = false; mesh.renderOrder = 60;          // over all that stands
  mesh.raycast = () => {};
  mesh.userData = { u, box: d.box, on: d.n };
  FALLING.push(mesh);
  return mesh;
}
function fallingGoes(mesh, by, much, t) {
  const { u, box } = mesh.userData, el = renderer.domElement;
  // Ahead of the eye, but for a little of it: what is behind is not seen.
  camera.getWorldDirection(_fallAhead);
  u.uMid.value.copy(camera.position).addScaledVector(_fallAhead, 0.42 * Math.min(box[0], box[1] * 1.6));
  u.uGone.value.x += by[0]; u.uGone.value.y += by[1]; u.uGone.value.z += by[2];
  if (u.uGone.value.lengthSq() > 4e8) u.uGone.value.set(0, 0, 0);         // (after six hours of it)
  u.uView.value.set(el.width / 2, el.height / 2);
  u.uFocal.value = el.height / 2 * camera.projectionMatrix.elements[5];
  u.uNow.value = (t / 1000) % 3600; u.uMuch.value = much;
  mesh.visible = much > 0;
}

let precipGroup = null, _precipLast = 0;
function ensurePrecip() {
  if (precipGroup) return precipGroup;
  precipGroup = new THREE.Group();
  precipGroup.name = 'falling-snow';
  for (const d of FALLS.snow.depths) precipGroup.add(fallingDepth(d, true));
  precipGroup.visible = false;
  scene.add(precipGroup);
  return precipGroup;
}

function updatePrecip(t) {
  // Winter months only, and only once a real scene is up (sceneMonth /
  // lastSceneObj are set by permaSetScene in a later chunk — read at call time).
  const snowing = (typeof lastSceneObj !== 'undefined' && lastSceneObj)
    && seasonSnow(sceneMonth);                 // 01d-season.js
  if (!snowing) { if (precipGroup) precipGroup.visible = false; return; }
  const group = ensurePrecip(), S = FALLS.snow;
  group.visible = true;
  const dt = _precipLast ? Math.min(0.1, Math.max(0, t - _precipLast) / 1000) : 0.016;
  _precipLast = t;
  // It goes the way the wind does, as far as the design says there is one (windUniforms).
  const w = windUniforms.uWindDir.value, amp = 0.35 * Math.min(1.6, windUniforms.uWindAmp.value) * dt;
  for (const mesh of group.children) {
    const u = mesh.userData.u;
    u.uSway.value = S.sway;
    u.uTint.value.setRGB(...(sceneNight ? [0.5, 0.56, 0.68] : [0.98, 0.99, 1]));
    fallingGoes(mesh, [w.x * amp, -S.fall * dt, w.y * amp], 1, t);
  }
}

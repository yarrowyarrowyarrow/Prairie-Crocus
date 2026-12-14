// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings, so load ORDER is dependency
// order. Do not add ES `import`/`export` here.

// ── The rain moment (V4.15, F330) ───────────────────────────────────────────
// Design principle P5 (perception is constructed: make invisible ecology
// visible) — see docs/DESIGN_PHILOSOPHY.md.
//
// Look's 🌧 Rain: a shower of about fifteen seconds over the yard, and the water
// off the roof coming down each downspout and running where Design › Water
// says it runs. Where it goes is Python's (src/runoff.py, traced on the City's
// heights in the Water page's worker, handed over as src/scene_water.py's
// items by window.permaSetWater); this decides nothing about it. A downspout
// whose way is not known (too flat, no heights) pools where it lands and says
// so: no path is invented for it (P9). One with a rain barrel at its foot
// fills that first, so its water starts later. Each is numbered at its foot,
// with the Water page's own sentence in a note at the left.
//
// Drawn on demand and gone when it ends: nothing here runs unless it rains.
// stepRain is called from the render loop (08-modes.js, typeof-guarded: this
// chunk loads later).

let WATER = [];               // the items (src/scene_water.py)
let _rain = null;             // the shower under way: its meshes and clock

const RAIN = {
  seconds: 15,                // how long it rains
  fade: 1.2,                  // and fades out over
  streaks: 2200,              // streaks in the box round the view
  box: 34,                    // metres across that box
  high: 16,                   // metres it falls from
  fall: 9,                    // metres a second (a shower's drops: 6 to 9)
  streak: 0.45,               // metres a streak is long
  start: 1.5,                 // seconds before the roof's water reaches the ground
  barrel: 3.5,                // more, while a barrel at the foot fills
  run: 1.2,                   // metres a second the water runs over the ground
  drops: 10,                  // bright drops along each run
  pool: 0.9,                  // metres a pool's radius grows to
};

const _RAIN_CSS = [
  '#rain-tint { position: absolute; inset: 0; pointer-events: none; z-index: 4;',
  '  background: rgba(70,84,100,.0); transition: background 1.2s; }',
  'body.raining #rain-tint { background: rgba(70,84,100,.20); }',
  '#rain-note { position: absolute; left: 12px; bottom: 72px; z-index: 9; display: none;',
  '  max-width: 380px; background: rgba(20,27,32,.88); color: #e8eef2; border-radius: 8px;',
  '  padding: 8px 11px; font-family: system-ui, sans-serif; font-size: 13px; line-height: 1.4; }',
  'body.raining #rain-note { display: block; }',
  '#rain-note b { color: #9fd3ff; }',
  '#rain-note ul { margin: 4px 0 0; padding-left: 16px; }',
].join('\n');

function _rainDom() {
  if (document.getElementById('rain-note')) return;
  const css = document.createElement('style');
  css.textContent = _RAIN_CSS;
  document.head.appendChild(css);
  const tint = document.createElement('div');
  tint.id = 'rain-tint';
  const note = document.createElement('div');
  note.id = 'rain-note';
  note.setAttribute('role', 'status');
  document.body.appendChild(tint);
  document.body.appendChild(note);
}

// What the note says: one line a downspout, in the Water page's words
// (_esc is 06-fly.js's).
// Downspouts that say the same are said once, with their numbers.
function rainNoteHtml(items) {
  if (!items.length)
    return '<b>Rain.</b> No downspout is drawn, so where the roof\'s water goes ' +
           'is not shown: place a downspout on a wall of the house.';
  const said = new Map();
  items.forEach((w, i) => {
    const words = w.words || 'Where it runs is not known.';
    if (!said.has(words)) said.set(words, []);
    said.get(words).push(i + 1);
  });
  const nums = (ns) => ns.length === 1 ? String(ns[0])
    : ns.slice(0, -1).join(', ') + ' and ' + ns[ns.length - 1];
  return '<b>Rain: where the roof\'s water goes</b><ul>' +
    [...said].map(([words, ns]) => '<li><b>' + nums(ns) + '</b>: ' + _esc(words) + '</li>').join('') +
    '</ul>';
}

// The points a downspout's water passes, in the scene's metres: down the pipe
// to the splash block, out to where it lands, then its run.
function waterRoute(w) {
  const pts = [w.spout, w.start].concat(w.path || []);
  const out = [];
  for (const p of pts) {
    const last = out[out.length - 1];
    if (!last || Math.hypot(p[0] - last[0], p[1] - last[1]) > 0.05) out.push(p);
  }
  return out;
}

// Each point's distance along the route, metres.
function routeLengths(pts) {
  const out = [0];
  for (let i = 1; i < pts.length; i++)
    out.push(out[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  return out;
}

// Where along the route `s` metres from its start lies, [x, y].
function routeAt(pts, lens, s) {
  if (pts.length === 1) return pts[0];
  s = Math.max(0, Math.min(lens[lens.length - 1], s));
  let i = 1;
  while (i < lens.length - 1 && lens[i] < s) i++;
  const seg = lens[i] - lens[i - 1] || 1, k = (s - lens[i - 1]) / seg;
  return [pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * k,
          pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * k];
}

// On whatever is there: a deck, a raised bed, the ground (terrainHeightAt).
function _onGround(x, y, up) {
  return new THREE.Vector3(x, terrainHeightAt(x, y, lastTerrain) + up, -y);
}

function _numberSprite(n) {
  const c = document.createElement('canvas');
  c.width = c.height = 64;
  const g = c.getContext('2d');
  g.fillStyle = '#1f6fb2'; g.beginPath(); g.arc(32, 32, 28, 0, Math.PI * 2); g.fill();
  g.strokeStyle = '#ffffff'; g.lineWidth = 4; g.stroke();
  g.fillStyle = '#ffffff'; g.font = 'bold 34px system-ui, sans-serif';
  g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(String(n), 32, 34);
  // Hidden behind a wall as anything at the foot of one is.
  const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(c),
    transparent: true }));
  sp.scale.set(0.55, 0.55, 1);
  sp.renderOrder = 5;
  return sp;
}

function _streaks() {
  const n = RAIN.streaks, pos = new Float32Array(n * 6), seed = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) {
    seed[i * 3] = (Math.random() - 0.5) * RAIN.box;
    seed[i * 3 + 1] = Math.random() * RAIN.high;
    seed[i * 3 + 2] = (Math.random() - 0.5) * RAIN.box;
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const lines = new THREE.LineSegments(geo, new THREE.LineBasicMaterial({
    color: 0xc9d6e2, transparent: true, opacity: 0.5, depthWrite: false }));
  lines.frustumCulled = false;
  lines.userData.seed = seed;
  lines.name = 'rain';
  return lines;
}

// One downspout's water: the run as a tube that grows, drops along it, and a
// pool where it lands when its way is not known (or at the end of a run that
// pools or is caught).
function _waterOf(w, n, group) {
  const pts = waterRoute(w), lens = routeLengths(pts), total = lens[lens.length - 1];
  const mat = new THREE.MeshStandardMaterial({ color: 0x3f8fd8, roughness: 0.1,
    metalness: 0.1, transparent: true, opacity: 0.75 });
  const it = { w, pts, lens, total, delay: RAIN.start + (w.barrels ? RAIN.barrel : 0),
               tube: null, drops: null, pool: null, mat };
  if (pts.length > 1) {
    const path = new THREE.CurvePath();
    for (let i = 1; i < pts.length; i++)
      path.add(new THREE.LineCurve3(_onGround(pts[i - 1][0], pts[i - 1][1], 0.06),
                                    _onGround(pts[i][0], pts[i][1], 0.06)));
    const segs = Math.max(4, Math.min(400, Math.round(total * 4)));
    const tube = new THREE.Mesh(new THREE.TubeGeometry(path, segs, 0.07, 6, false), mat);
    tube.geometry.setDrawRange(0, 0);
    tube.name = 'water-run';
    group.add(tube);
    it.tube = tube;
    const drops = new THREE.InstancedMesh(new THREE.SphereGeometry(0.06, 8, 6),
      new THREE.MeshBasicMaterial({ color: 0xbfe3ff }), RAIN.drops);
    drops.count = 0;
    drops.frustumCulled = false;
    drops.name = 'water-drops';
    group.add(drops);
    it.drops = drops;
  }
  const end = w.path && w.path.length ? pts[pts.length - 1] : w.start;
  const pools = !w.path || !w.path.length || w.ends === 'pools' || w.ends === 'caught';
  if (pools) {
    const pool = new THREE.Mesh(new THREE.CircleGeometry(0.5, 24), mat);
    pool.rotation.x = -Math.PI / 2;
    pool.position.copy(_onGround(end[0], end[1], 0.03));
    pool.scale.setScalar(0.001);
    pool.name = 'water-pool';
    group.add(pool);
    it.pool = pool;
  }
  const label = _numberSprite(n);
  label.position.copy(_onGround(w.start[0], w.start[1], 0.9));
  group.add(label);
  return it;
}

// Start (or stop) the shower.
function startRain(on) {
  stopRain();
  if (on === false) return;
  _rainDom();
  const group = new THREE.Group();
  group.name = 'rain-moment';
  scene.add(group);
  const streaks = _streaks();
  group.add(streaks);
  const items = WATER.map((w, i) => _waterOf(w, i + 1, group));
  document.getElementById('rain-note').innerHTML = rainNoteHtml(WATER);
  document.body.classList.add('raining');
  _rain = { group, streaks, items, t0: null };
}

function stopRain() {
  if (!_rain) return;
  scene.remove(_rain.group);
  _rain.group.traverse((o) => {
    if (o.geometry) o.geometry.dispose();
    if (o.material) { if (o.material.map) o.material.map.dispose(); o.material.dispose(); }
  });
  _rain = null;
  document.body.classList.remove('raining');
}

// One frame of it: the streaks fall round the view, the water runs out. `t` is
// the render loop's, in milliseconds.
function stepRain(t) {
  if (!_rain) return;
  if (_rain.t0 === null) _rain.t0 = t;
  const age = (t - _rain.t0) / 1000, left = RAIN.seconds - age;
  if (left < -RAIN.fade) { stopRain(); return; }
  const fadeK = left < 0 ? 1 + left / RAIN.fade : 1;
  // The streaks: in a box round where the camera looks, falling and wrapping.
  const c = walkMode ? camera.position : controls.target;
  const seed = _rain.streaks.userData.seed, pos = _rain.streaks.geometry.attributes.position;
  const g0 = groundHeightAt(c.x, -c.z, lastTerrain), drop = age * RAIN.fall;
  for (let i = 0, n = RAIN.streaks; i < n; i++) {
    const y = g0 + ((seed[i * 3 + 1] - drop) % RAIN.high + RAIN.high) % RAIN.high;
    const x = c.x + seed[i * 3], z = c.z + seed[i * 3 + 2];
    pos.array.set([x, y, z, x + 0.03, y + RAIN.streak, z], i * 6);
  }
  pos.needsUpdate = true;
  _rain.streaks.material.opacity = 0.5 * fadeK;
  // The water: each run grows from its downspout at a walk's pace.
  const m = new THREE.Matrix4();
  for (const it of _rain.items) {
    const run = Math.max(0, age - it.delay) * RAIN.run;
    it.mat.opacity = 0.75 * fadeK;
    if (it.tube) {
      const idx = it.tube.geometry.index.count;
      const k = it.total > 0 ? Math.min(1, run / it.total) : 1;
      it.tube.geometry.setDrawRange(0, Math.floor(idx * k / 6) * 6);
      const shown = Math.min(run, it.total);
      it.drops.count = shown > 0.2 ? RAIN.drops : 0;
      for (let i = 0; i < it.drops.count; i++) {
        const s = shown > 0 ? ((age * RAIN.run * 1.6) + i * shown / RAIN.drops) % shown : 0;
        const [x, y] = routeAt(it.pts, it.lens, s);
        m.makeTranslation(x, terrainHeightAt(x, y, lastTerrain) + 0.1, -y);
        it.drops.setMatrixAt(i, m);
      }
      it.drops.instanceMatrix.needsUpdate = true;
    }
    if (it.pool) {
      const reach = it.tube ? Math.max(0, run - it.total) : run;
      it.pool.scale.setScalar(Math.max(0.001, Math.min(RAIN.pool, reach * 0.35) / 0.5));
    }
  }
}

window.permaSetWater = function (items) {
  WATER = Array.isArray(items) ? items : [];
};
window.permaRain = function (on) { startRain(on !== false); };

// A new scene (another design, or the yard edited) ends the shower: its water
// was traced on the yard as it was.
(function () {
  const setScene = window.permaSetScene;
  if (typeof setScene !== 'function') return;
  window.permaSetScene = function () {
    stopRain();
    return setScene.apply(this, arguments);
  };
})();

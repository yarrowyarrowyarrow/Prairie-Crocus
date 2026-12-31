// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC script by
// the bootstrap in scene3d.html (the list is scene3d/chunks.js); it shares the
// global scope with its siblings, so load ORDER is dependency order. Do not add
// ES `import`/`export` here.

// ── Creatures with somewhere to go (V4.10, F323) ────────────────────────────
// Design principle P3 (relationships matter more than components) — see
// docs/DESIGN_PHILOSOPHY.md.
//
// The owner: *"The bugs fly around from plant to plant but it is seemingly
// arbitrary, so the lines going from plant to bug are not the most useful."*
// Python now gives each creature a round of the plantings that feed it this
// month, each stop named (src/scene_wildlife.py `foraging_round`, `stops`).
// This chunk makes the round visible:
//
//  * a TRAIL of the last TRAIL_MS behind each creature, fading to nothing, so a
//    line on screen means "it just came from there";
//  * a creature's card (from the picture, the drawer or a link) makes the
//    camera FOLLOW it in Look, keeping the person's angle and distance; a pan
//    (the left drag), the card's *Stop following*, Esc or ✕ lets go;
//  * the card lists the plants on its ROUND, the one it is at (or flying to)
//    marked, refreshed as it goes.
//
// `stepRounds` is called from the animation loop through a typeof guard
// (08-modes.js), after the threads.

const TRAIL_MS = 2500;          // how long a trail remembers
const TRAIL_POINTS = 32;        // samples along it
const TRAIL_ALPHA = 0.5;        // its opacity at the creature, fading to 0 behind
const TRAIL_JUMP_M = 3.0;       // a step longer than this is a re-placement, not flight
const FOLLOW_EASE = 3.0;        // 1/s: how fast the camera catches up

let trailGroup = null;
const _trails = new Map();      // critter obj -> {line, pts: [{x,y,z,t}], last}
let _followOff = false;         // the person let go of this creature
let _followKey = null;          // the selection the flag above is about
let _roundsT = 0, _roundsLast = 0;
const _rAt = new THREE.Vector3();

// ── the trail ───────────────────────────────────────────────────────────────

function _trailFor(obj) {
  let tr = _trails.get(obj);
  if (tr) return tr;
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(TRAIL_POINTS * 3), 3));
  geo.setAttribute('color', new THREE.BufferAttribute(new Float32Array(TRAIL_POINTS * 4), 4));
  geo.setDrawRange(0, 0);
  const line = new THREE.Line(geo, new THREE.LineBasicMaterial({
    vertexColors: true, transparent: true, depthWrite: false }));
  line.frustumCulled = false;     // its points move; the bound would go stale
  line.renderOrder = 5;
  trailGroup.add(line);
  tr = { line: line, pts: [], last: 0 };
  _trails.set(obj, tr);
  return tr;
}

// The points a trail keeps at time t: the samples younger than TRAIL_MS, a new
// one every TRAIL_MS / TRAIL_POINTS, and none across a jump. Pure, for the test.
function trailPoints(pts, p, t) {
  const prev = pts[pts.length - 1];
  if (prev) {
    const d = Math.hypot(p.x - prev.x, p.y - prev.y, p.z - prev.z);
    if (d > TRAIL_JUMP_M) pts.length = 0;
  }
  if (!pts.length || t - pts[pts.length - 1].t >= TRAIL_MS / TRAIL_POINTS) {
    pts.push({ x: p.x, y: p.y, z: p.z, t: t });
  }
  while (pts.length && (t - pts[0].t > TRAIL_MS || pts.length > TRAIL_POINTS)) pts.shift();
  return pts;
}

// How opaque the i-th of n points is, oldest first: nothing at the tail.
function trailAlpha(i, n) {
  return n < 2 ? 0 : TRAIL_ALPHA * Math.pow(i / (n - 1), 1.5);
}

function _drawTrail(tr) {
  const pos = tr.line.geometry.attributes.position;
  const col = tr.line.geometry.attributes.color;
  const n = tr.pts.length;
  for (let i = 0; i < n; i++) {
    const q = tr.pts[i];
    pos.setXYZ(i, q.x, q.y, q.z);
    col.setXYZW(i, 1.0, 0.95, 0.78, trailAlpha(i, n));
  }
  pos.needsUpdate = true; col.needsUpdate = true;
  tr.line.geometry.setDrawRange(0, n);
}

function stepTrails(t) {
  if (typeof wildlifeCritters === 'undefined' || typeof scene === 'undefined') return;
  if (!trailGroup) { trailGroup = new THREE.Group(); scene.add(trailGroup); }
  trailGroup.visible = !!(wildlifeGroup && wildlifeGroup.visible);
  // A new push replaces the creatures: their old trails go with them.
  const live = new Set(wildlifeCritters.map((c) => c.obj));
  for (const [obj, tr] of _trails) {
    if (live.has(obj)) continue;
    trailGroup.remove(tr.line);
    tr.line.geometry.dispose(); tr.line.material.dispose();
    _trails.delete(obj);
  }
  if (!trailGroup.visible) return;
  for (const c of wildlifeCritters) {
    const tr = _trailFor(c.obj);
    c.obj.getWorldPosition(_rAt);
    trailPoints(tr.pts, _rAt, t);
    _drawTrail(tr);
  }
}

// ── following a creature ────────────────────────────────────────────────────

// The creature an open card is about, if the picture draws it.
function followedCritter() {
  if (typeof selection === 'undefined' || !selection || selection.type !== 'fauna') return null;
  if (typeof wildlifeCritters === 'undefined' || !wildlifeGroup || !wildlifeGroup.visible) return null;
  for (const c of wildlifeCritters) {
    const info = c.obj && c.obj.userData.critterInfo;
    if (info && info.name === selection.key) return c;
  }
  return null;
}

// Is the camera following one now? Not in Walk, Fly, the tour or the
// cinematic orbit, which own the camera; not once the person let go.
function following() {
  if (_followOff) return false;
  if ((typeof beeMode !== 'undefined' && beeMode) ||
      (typeof walkMode !== 'undefined' && walkMode) ||
      (typeof cinematic !== 'undefined' && cinematic)) return false;
  return !!followedCritter();
}

function stopFollowing() { _followOff = true; _renderRound(true); }

function _stepFollow(dt) {
  if (!following() || typeof controls === 'undefined') return;
  const c = followedCritter();
  c.obj.getWorldPosition(_rAt);
  // Move the target and the camera together: the person's angle and distance
  // stay theirs, and the wheel and the rotate drag go on working.
  const k = Math.min(1, dt * FOLLOW_EASE);
  const dx = (_rAt.x - controls.target.x) * k;
  const dy = (_rAt.y - controls.target.y) * k;
  const dz = (_rAt.z - controls.target.z) * k;
  controls.target.x += dx; controls.target.y += dy; controls.target.z += dz;
  camera.position.x += dx; camera.position.y += dy; camera.position.z += dz;
}

// A pan is the left drag (01-core.js, V2.37): the person is looking somewhere
// else, so the camera lets go. A rotate (right) or the wheel keeps following.
(function () {
  if (typeof renderer === 'undefined' || !renderer.domElement) return;
  let down = null;
  renderer.domElement.addEventListener('pointerdown', (e) => {
    down = e.button === 0 ? { x: e.clientX, y: e.clientY } : null;
  });
  renderer.domElement.addEventListener('pointermove', (e) => {
    if (!down || !following()) return;
    if (Math.abs(e.clientX - down.x) > 4 || Math.abs(e.clientY - down.y) > 4) {
      down = null;
      stopFollowing();
    }
  });
  addEventListener('pointerup', () => { down = null; });
})();

// ── the card's round ────────────────────────────────────────────────────────

// The words of a round: each plant once, in the order it goes, the one it is
// at or flying to marked. Pure, for the test. `stops` is critterInfo.stops,
// `at` the route index it is at or heading to, `dwelling` whether it is there.
function roundWords(stops, at, dwelling) {
  const out = [];
  const seen = new Map();
  (stops || []).forEach((s, k) => {
    if (!s) return;
    const key = String(s.id) + '|' + (s.name || '');
    let row = seen.get(key);
    if (!row) {
      row = { id: s.id, name: s.name || '', rel: s.rel || '', count: 0, now: '' };
      seen.set(key, row);
      out.push(row);
    }
    row.count += 1;
    if (k === at) row.now = dwelling ? 'here now' : 'on its way';
  });
  return out;
}

function _roundHtml(c) {
  const info = c.obj.userData.critterInfo;
  const rows = roundWords(info.stops, c.ri, c.dwell > 0);
  if (!rows.length) return '';
  const rel = (typeof REL_WORDS_SHORT !== 'undefined') ? REL_WORDS_SHORT : {};
  let h = '<div class="isec">its round here</div><ul class="ilist round">';
  for (const r of rows) {
    h += '<li class="prow' + (r.now ? ' now' : '') + '" data-open-plant="' + esc(r.id)
      + '" tabindex="0"><b>' + esc(r.name) + (r.count > 1 ? ' ×' + r.count : '') + '</b>'
      + '<span class="how">' + esc(r.now || rel[r.rel] || '') + '</span></li>';
  }
  h += '</ul>';
  if (following()) {
    h += '<button class="lightbtn" data-stop-follow>📍 Following it · Stop</button>';
  }
  return h;
}

// Kept in a box of its own at the card's top, after the head, and rewritten
// only when its words change, so a hover or a focus inside it survives.
function _renderRound(force) {
  const card = (typeof inspectCard === 'function') ? inspectCard() : null;
  if (!card || card.style.display === 'none') return;
  const c = followedCritter();
  let box = card.querySelector('.round-box');
  const html = c ? _roundHtml(c) : '';
  if (!html) { if (box) box.remove(); return; }
  if (!box) {
    box = document.createElement('div');
    box.className = 'round-box';
    const after = card.querySelector('.ihead') || card.querySelector('h3') || null;
    if (after && after.parentNode === card) after.after(box);
    else card.appendChild(box);
  }
  if (force || box.getAttribute('data-html') !== html) {
    box.innerHTML = html;
    box.setAttribute('data-html', html);
  }
}

(function () {
  if (typeof document === 'undefined') return;
  const card = document.getElementById('inspect-card');
  if (!card) return;
  card.addEventListener('click', (ev) => {
    const t = ev.target.closest && ev.target.closest('[data-stop-follow]');
    if (!t) return;
    ev.preventDefault();
    stopFollowing();
  });
  const st = document.createElement('style');
  st.textContent = '#inspect-card .round li.now b { color: #ffe89a; }'
    + '#inspect-card .round li.now .how { color: #ffe89a; }';
  document.head.appendChild(st);
})();

// ── each frame ──────────────────────────────────────────────────────────────

function stepRounds(t) {
  const dt = _roundsLast ? Math.min(0.1, (t - _roundsLast) / 1000) : 0;
  _roundsLast = t;
  // A new card is a new creature to follow, whatever the last one was told.
  const key = (typeof selection !== 'undefined' && selection) ? selection.type + ':' + selection.key : null;
  if (key !== _followKey) { _followKey = key; _followOff = false; }
  stepTrails(t);
  _stepFollow(dt);
  if (t - _roundsT >= 200) { _roundsT = t; _renderRound(false); }
}

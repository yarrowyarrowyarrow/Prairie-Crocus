// Part of the Prairie Crocus 3D viewer, split out of the former
// single html/scene3d.html <script> (V2.24). Loaded as an ordered
// CLASSIC script by the bootstrap in scene3d.html — it shares the
// global scope with its siblings (THREE/OrbitControls/mergeGeometries
// are globals set by the bootstrap), so load ORDER is dependency
// order. Do not add ES `import`/`export` here.

// ── Click to inspect (V2.29) ────────────────────────────────────────────────
// Until now the only thing you could learn from the 3D view was a name on
// hover; the app's sourced ecology — documented plant↔fauna edges, bee nesting
// habits, flight seasons, bloom and fruit windows, keystone and specialist
// status — never reached the place where you can see the plant. Clicking one
// now opens a card built from exactly that data (src/scene_dossier.py, pushed
// via permaSetDossier), and draws the food-web threads from it to every animal
// in the scene that uses it.
//
// The card is rendered here rather than in Qt because the 3D bridge is
// one-directional by design (no QWebChannel): the content arrives with the
// scene, so a click needs no round trip and works in walk / fly / bee modes.

let DOSSIER = { plants: {}, fauna: {} };
let selection = null;             // {type:'plant'|'fauna', key, x, y}
let threadGroup = null;
let _cardMoment = '';             // what of the moment the card shows (V4.23)

function inspectCard() { return document.getElementById('inspect-card'); }

// ── the food-web threads ────────────────────────────────────────────────────
// P3/P10 made literal: the edge between a plant and an animal becomes a drawn
// object. From a plant, one thread to each creature in the scene that uses it;
// from a creature, one to each of its plants here.
function clearThreads() {
  if (!threadGroup) return;
  scene.remove(threadGroup);
  threadGroup.traverse((o) => {
    if (o.geometry) o.geometry.dispose();
    if (o.material && o.material.map) o.material.map.dispose();
    if (o.material) o.material.dispose();
  });
  threadGroup = null;
}

function critterAnchors() {
  const out = [];
  if (!wildlifeGroup) return out;
  for (const c of wildlifeGroup.children) {
    const info = c.userData && c.userData.critterInfo;
    if (info) out.push({ obj: c, info: info });
  }
  return out;
}

// A thread is a shallow arc, so several from one plant read as separate strands
// instead of a star of straight lines.
function threadCurve(a, b) {
  const mid = a.clone().lerp(b, 0.5);
  mid.y += Math.max(0.6, a.distanceTo(b) * 0.22);
  return new THREE.QuadraticBezierCurve3(a, mid, b);
}

// Since V5.30 a thread begins a little way off its animal and is all there some of the animal's own lengths on: from across
// the yard that is nothing, and from beside it nothing lies over the animal and the flower it is on. It goes where the
// animal goes, in every frame, and the one to the plant the animal is on is not drawn: it is there.
const THREAD_CLEAR = [1.2, 3.6];  // of its own lengths: to here nothing, and from there on all of it
const THREAD_SHARE = 0.25;        // but never more than this of a thread: a grouse is long and its plant may be near
const THREAD_POINTS = 27;

// How far along a thread is clear of its animal, [to here nothing, from here on all of it]: `L` the animal's length (m), `away`
// how fast the thread leaves it (m, for the whole of the way). Pure, for the test.
function threadClear(L, away) {
  const k = away > 0 ? Math.min(THREAD_SHARE, THREAD_CLEAR[1] * L / away) : 0;
  return [k * THREAD_CLEAR[0] / THREAD_CLEAR[1], k];
}

// `q`: {obj: the animal, at: its plant's place, round: it is the animal's card, label, along: how far along from the animal the
// label is}, and now its line and its sprite.
function addThread(group, q) {
  const geo = new THREE.BufferGeometry(), seen = new Float32Array(4 * THREAD_POINTS).fill(1);
  if (drawnSizeOf(q.obj) > 0) seen[3] = seen[7] = 0;
  geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(3 * THREAD_POINTS), 3));
  geo.setAttribute('color', new THREE.BufferAttribute(seen, 4));
  q.line = new THREE.Line(geo, new THREE.LineBasicMaterial({
    color: 0xffe89a, vertexColors: true, transparent: true, opacity: 0.85, depthTest: false }));
  q.line.renderOrder = 6;
  q.line.frustumCulled = false;     // its points move; the bound would go stale
  group.add(q.line);
  if (q.label) {
    const sp = q.sprite = makeTextSprite();
    setSpriteText(sp, q.label);
    sp.renderOrder = 7;
    // setSpriteText only records the texture's aspect — the caller owns the
    // world size, and leaving it at the default 1×1 renders an unreadable white
    // slab. Same distance-scaled sizing as the wildlife labels (07-wildlife.js)
    // so a thread stays legible up close and shrinks out of the way from orbit.
    sp.userData.threadLabel = true;
    sp.userData.labelText = q.label;
    group.add(sp);
  }
  threadGoes(q);
  if (q.sprite) scaleThreadLabel(q.sprite);
  return q;
}

const _thP = new THREE.Vector3();
function threadGoes(q) {
  const arc = threadCurve(q.obj.position, q.at), pos = q.line.geometry.attributes.position;
  const [none, all] = threadClear(drawnSizeOf(q.obj), 2 * arc.v1.distanceTo(arc.v0));
  for (let i = 0; i < THREAD_POINTS; i++) {
    arc.getPoint(i < 2 ? i * none : all + (1 - all) * (i - 2) / (THREAD_POINTS - 3), _thP);
    pos.setXYZ(i, _thP.x, _thP.y, _thP.z);
  }
  pos.needsUpdate = true;
  const c = q.round ? _roundOf(q.obj) : null, at = c && c.dwell > 0 ? c.route[c.ri] : null;
  q.line.visible = !(at && Math.hypot(at.x - q.at.x, at.z - q.at.z) < 0.02);
  if (q.sprite) { arc.getPoint(q.along, q.sprite.position); q.sprite.position.y += 0.25; }
}

function scaleThreadLabel(sp) {
  const d = camera.position.distanceTo(sp.position);
  const hh = 0.012 * Math.max(1.5, d);
  sp.scale.set((sp.userData.aspect || 4) * hh, hh, 1);
  sp.material.opacity = Math.max(0.15, Math.min(0.95, (26 - d) / 14));
}

function plantWorldPos(pid) {
  const sc = lastSceneObj;
  if (!sc) return null;
  for (const p of (sc.plants || []).filter(standing)) {
    if (p.plant_id === pid) {
      const gy = terrainHeightAt(p.x, p.y, lastTerrain);
      return new THREE.Vector3(p.x, gy + Math.max(0.3, (p.height_m || 1) * 0.6),
                               -p.y);
    }
  }
  return null;
}

// Since V4.10 (F323) the threads follow the creatures' rounds: a plant's go to
// every creature whose round takes in that plant, from the planting it visits,
// so they say who is using this plant now; a creature's go to each stop on its
// round. A creature with no round (an old push) falls back on its anchor.
function _roundOf(obj) {
  if (typeof wildlifeCritters === 'undefined') return null;
  for (const c of wildlifeCritters) if (c.obj === obj) return c;
  return null;
}

function threadsWanted() {
  const out = [], crits = selection ? critterAnchors() : [];
  // Stagger where each label sits along its thread. Animals cluster on the
  // plant they use, so labels pinned to the midpoint pile into one unreadable
  // slab — walking them apart down the curve keeps a busy plant legible.
  // Since V4.09 (F314, 10b-labels.js) the ones that still collide on screen
  // are hidden, the nearest winning, and the same words are said once.
  const along = () => 0.3 + (out.length % 5) * 0.13;
  if (selection && selection.type === 'plant') {
    const pid = selection.key;
    for (const c of crits) {
      const stops = c.info.stops || [];
      const k = stops.findIndex((s) => s && s.rel && s.id === pid);
      const r = _roundOf(c.obj);
      let at = null, rel = c.info.rel;
      if (k >= 0 && r && r.route[k]) { at = r.route[k]; rel = stops[k].rel; }
      else if (!stops.length && c.info.onId === pid) at = plantWorldPos(pid);
      if (at) out.push({ obj: c.obj, at: at.clone(), round: false, along: 1 - along(), label: (REL_WORDS_SHORT[rel] || '') + ' ' + c.info.name });
    }
    return out;
  }
  // From a creature: a thread to each plant on ITS round in this design.
  for (const c of crits) {
    if (c.info.name !== selection.key) continue;
    const stops = c.info.stops || [];
    const r = _roundOf(c.obj);
    const seen = new Set();
    if (stops.length && r) {
      stops.forEach((s, k) => {
        if (!s || !r.route[k]) return;
        const at = r.route[k];
        const key = at.x.toFixed(2) + ',' + at.z.toFixed(2);
        if (seen.has(key)) return;
        seen.add(key);
        out.push({ obj: c.obj, at: at.clone(), round: true, along: along(), label: (REL_WORDS_SHORT[s.rel] || '') + ' ' + s.name });
      });
    } else {
      const at = plantWorldPos(c.info.onId);
      if (at) out.push({ obj: c.obj, at: at, round: false, along: along(), label: (REL_WORDS_SHORT[c.info.rel] || '') + ' ' + c.info.on });
    }
  }
  return out;
}

function buildThreads(want) {
  clearThreads();
  const all = want || threadsWanted();
  if (!all.length) return;
  threadGroup = new THREE.Group();
  for (const q of all) addThread(threadGroup, q);
  threadGroup.userData.threads = all;
  scene.add(threadGroup);
}

const REL_WORDS_SHORT = {
  nectar: 'nectar', pollen: 'pollen', larval_host: 'caterpillar host',
  fruit_food: 'fruit', seed_food: 'seed', cover: 'cover', nesting: 'nest',
};

// ── the card ────────────────────────────────────────────────────────────────

function esc(s) {
  return String(s == null ? '' : s).replace(/[&<>"]/g, (c) => (
    { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
}

function chips(list, cls) {
  if (!list || !list.length) return '';
  return '<div class="chips">' + list.map(
    (b) => '<span class="chip ' + (cls || '') + '">' + esc(b) + '</span>').join('') + '</div>';
}

// The months on a card (bloom, fruit, flying, here) are 28c-months.js's
// `seasonBar` since V4.08 (F322): each a button that opens its month, from
// rows Python sends (src/card_months.py). Until then this file read the
// months out of words ("May–Jul") and drew a row for any words at all, so a
// flight season recorded as "unknown" drew an empty row that said "never".

// Size at years 1/5/15/25 as proportional bars — "when does this stop looking
// like a twig?", the question the year slider exists to answer (P4). The row
// of the year on screen is marked from the scene's own year (V4.45, F383):
// the cards no longer come with each year, so the window keeps one set while
// the same plants stand, and cardMoment (below) draws an open card again when
// the year moves.
function sceneYear() {
  return Number((typeof lastSceneObj !== 'undefined' && lastSceneObj
                 && lastSceneObj.year) || 0);
}

function growthStrip(entry) {
  const t = entry.timeline || [];
  if (!t.length) return '';
  const maxH = Math.max.apply(null, t.map((r) => r.height_m).concat([0.1]));
  const year = sceneYear();
  let html = '<div class="grow"><div class="ghead">size over time</div>';
  for (const r of t) {
    const pct = Math.max(3, Math.round((r.height_m / maxH) * 100));
    html += '<div class="growrow' + (r.year === year ? ' gnow' : '') + '">'
      + '<span class="gy">yr ' + r.year + '</span>'
      + '<span class="gbar"><i style="width:' + pct + '%"></i></span>'
      + '<span class="gv">' + r.height_m.toFixed(1) + ' m tall · '
      + r.canopy_m.toFixed(1) + ' m wide</span></div>';
  }
  return html + '</div>';
}

// The species' own photo, above the card, with its credit ALWAYS beneath it.
// The photo is an open-licensed iNaturalist observation, and the licence is only
// honoured if the person who made it is named — so the credit is not optional
// styling, and the dossier refuses to send a photo it cannot attribute
// (scene_dossier._photo). `key` is an opaque cache handle served by the app's
// own loopback route; no remote URL ever reaches this page. If the file has gone
// missing, collapse to no photo rather than showing a broken frame.
function photoBlock(e) {
  const p = e.photo;
  if (!p || !p.key || !p.credit) return '';
  // Not loading="lazy": the card is built only when it opens, so the image is in
  // view the moment it exists — deferring it just delays the photo the user is
  // looking at (and never resolves at all under a headless virtual clock).
  return '<figure class="iphoto"><img src="/__image?k=' + encodeURIComponent(p.key)
    + '" alt="' + esc(e.name) + '" decoding="async" data-gone="figure">'
    + '<figcaption>' + esc(p.credit) + '</figcaption></figure>';
}

// The cards themselves (what a plant's and an animal's card say, the links
// between them and the trail back) are in 25-cards.js since V3.39.

function showCard(entry) {
  const card = inspectCard();
  if (!card) return;
  card.innerHTML = '<button id="inspect-close" title="Close">×</button>'
    + cardHtml(entry);
  card.style.display = 'block';
  card.scrollTop = 0;
  _cardMoment = cardMoment();           // the moment it shows (V4.23, below)
  document.body.classList.add('card-open');
  const btn = document.getElementById('inspect-close');
  if (btn) btn.addEventListener('click', clearSelection);
}

function clearSelection() {
  selection = null;
  resetCardTrail();
  clearThreads();
  const card = inspectCard();
  if (card) { card.style.display = 'none'; card.innerHTML = ''; }
  document.body.classList.remove('card-open');
  // What the card lit goes out (28b-garden.js, loaded later; V4.06).
  if (typeof gardenCardClosed === 'function') gardenCardClosed();
}

// ── picking ─────────────────────────────────────────────────────────────────

// Picking itself lives in 01-core.js as `scenePick` — one implementation shared
// with the hover tip, which had drifted into a near-duplicate raycaster with a
// different mesh filter. It also carries the hit tolerance that makes small
// plants clickable at all.

// A click is only an inspect click when the pointer didn't travel — otherwise
// every camera drag that happens to end on a plant would open a card. That test
// is ALSO what makes this work while flying or walking: in both first-person
// modes the mouse only turns the camera, so a click that doesn't drag is
// unambiguously "tell me about this". It used to bail out on `beeMode`
// entirely, which cost the educational card exactly where a user is closest to
// the plants.
let _downX = 0, _downY = 0, _downT = 0;
renderer.domElement.addEventListener('pointerdown', (e) => {
  _downX = e.clientX; _downY = e.clientY; _downT = performance.now();
});
renderer.domElement.addEventListener('pointerup', (e) => {
  // Left button only. Since V2.37 left is the PAN verb (01-core.js), so an
  // unfiltered handler would open a plant card on the tail of any small drag,
  // and the right button now rotates — neither gesture means "tell me about
  // this".
  if (e.button !== 0) return;
  if (Math.abs(e.clientX - _downX) > 4 || Math.abs(e.clientY - _downY) > 4) return;
  if (performance.now() - _downT > 700) return;
  // V2.43: while the trowel is out, a click means "plant here" or "pull that",
  // not "tell me about this" — see 16-editing.js. Checked as a global because
  // that chunk loads after this one and cannot intercept a listener that is
  // already registered.
  if (window.__permaEditMode) return;
  const hit = scenePick(e.clientX, e.clientY);
  if (typeof benchClick === 'function' && benchClick(e, hit)) return;      // to sit down on (V4.98, 20d-bench.js)
  if (!hit) { clearSelection(); return; }
  const entry = hit.type === 'fauna'
    ? DOSSIER.fauna[hit.key] : DOSSIER.plants[String(hit.key)];
  // A hit we have no dossier entry for is NOT a miss — keep whatever card is
  // open rather than closing it out from under the user, which is what a
  // near-miss used to do.
  if (!entry) { wantCard(hit.type, hit.key); return; }
  resetCardTrail();      // a card opened from the scene starts a new trail
  selection = hit;
  showCard(entry);
  buildThreads();
});

// Esc closes an open card first; only the next Esc goes back to Look
// (29-camera.js reads defaultPrevented, V4.03).
addEventListener('keydown', (e) => {
  if (e.key === 'Escape' && selection) { clearSelection(); e.preventDefault(); }
});

// Which threads there are is asked eight times a second (a push brings other
// animals, the year other plants) and they are made anew only when it is others:
// until V5.30 every one of them was, its words painted again, and hung behind an
// animal in flight. Where they are is the animal's place in every frame.
let _threadT = 0;
function stepThreads(t) {
  if (!selection || !threadGroup) return;
  if (t - _threadT >= 120) {
    _threadT = t;
    const want = threadsWanted(), are = threadGroup.userData.threads;
    if (want.length !== are.length || want.some((q, i) => q.obj !== are[i].obj || q.label !== are[i].label || !q.at.equals(are[i].at))) buildThreads(want);
    if (!threadGroup) return;
  }
  for (const q of threadGroup.userData.threads) threadGoes(q);
  // The labels re-scale every frame (they track the camera), and then the ones
  // that collide are hidden (F314), so a new label never shows for a frame
  // before the rule has seen it.
  for (const o of threadGroup.children) {
    if (o.userData && o.userData.threadLabel) scaleThreadLabel(o);
  }
  if (typeof declutterThreadLabels === 'function') declutterThreadLabels(threadGroup);
}

// ── measurement hook (V2.29) ────────────────────────────────────────────────
// The median and largest instance scale of one InstancedMesh (its matrices'
// first column), for permaMeasure's per-part report below.
function _instanceScales(o) {
  const m = new THREE.Matrix4(), s = [];
  for (let i = 0; i < o.count; i++) {
    o.getMatrixAt(i, m);
    s.push(Math.hypot(m.elements[0], m.elements[1], m.elements[2]));
  }
  if (!s.length) return {};
  s.sort((a, b) => a - b);
  return { s_med: +s[s.length >> 1].toFixed(4), s_max: +s[s.length - 1].toFixed(4) };
}

// Reports the world-space bounding box the built plants actually occupy, per
// species. This is a diagnostic, not a control: it is the only way to check the
// *composition* of archetype geometry x instance transform, which is exactly
// what was silently wrong for two releases — the assets were correct, the
// instancing was correct in isolation, and together they stretched every tree by
// up to 4.2x. tests/test_scene3d_render.py asserts the measured height/width
// against what the scene asked for; it is also the quickest answer to "why does
// this tree look wrong" when iterating by hand.
//
// Not a permaSet* name on purpose: nothing in map3d_js drives it (the bridge
// contract test would flag it), the same way window.glb* is invisible there.
window.permaMeasure = function () {
  const out = { plants: {}, groups: 0, verts: [], parts: [] };
  if (!plantsGroup) return out;
  const box = new THREE.Box3();
  const tmp = new THREE.Box3();
  plantsGroup.updateMatrixWorld(true);
  plantsGroup.traverse((o) => {
    if (!o.geometry) return;
    // Plant geometry only. The contact-shadow discs live in this group too and
    // are deliberately 1.35x the canopy, so counting them reported every tree
    // and shrub as exactly 35% too wide — a measurement artefact that would
    // have made the render guard cry wolf on every single woody species.
    // userData.pick is the reliable marker: it is set on plant meshes and
    // nothing else.
    if (!o.userData || !o.userData.pick) return;
    // InstancedMesh's own computeBoundingBox folds in every instance matrix;
    // a plain Mesh only has the geometry box. Handle both explicitly rather
    // than relying on which three.js version does what inside setFromObject.
    if (o.isInstancedMesh) {
      o.computeBoundingBox();
      if (!o.boundingBox) return;
      tmp.copy(o.boundingBox);
    } else {
      if (!o.geometry.boundingBox) o.geometry.computeBoundingBox();
      if (!o.geometry.boundingBox) return;
      tmp.copy(o.geometry.boundingBox);
    }
    tmp.applyMatrix4(o.matrixWorld);
    box.union(tmp);
    // The archetype's own vertex count. Bounds alone cannot show that a species'
    // recorded leaf outline actually selected a different baked variant — two
    // variants of one form are shaped to the SAME aspect on purpose, so they
    // differ in their mesh, not their box.
    const pos = o.geometry.getAttribute && o.geometry.getAttribute('position');
    if (pos) out.verts.push(pos.count);
    // Per-mesh, because a plant is built from several (a shrub's canes and its
    // foliage are separate InstancedMeshes) and "the plant looks wrong" is
    // usually ONE of them being the wrong size, empty, or not reaching the top —
    // none of which the union box above can show.
    //
    // Report `top` and `base`, not only the height: the bare-shrub regression
    // was foliage that stopped partway UP a full-height plant, and a part's
    // height alone cannot distinguish that from a part that legitimately spans
    // less (a vase shrub's leaves start above its bare lower canes). Measuring
    // the extent instead of the top is what made the first read of that bug
    // look like a partial fix.
    //
    // And the instances' own scale (V2.88), because a part can span the right
    // extent while every piece of it is the wrong size: each floret in a raceme
    // was drawn at the size of the whole raceme, 4-15x too big, and no box could
    // show it. A floret is built 1.0 across, so its scale IS its drawn diameter.
    out.parts.push(Object.assign({
      part: o.userData.part || '',
      verts: pos ? pos.count : 0,
      n: o.isInstancedMesh ? o.count : 1,
      w: +Math.max(tmp.max.x - tmp.min.x, tmp.max.z - tmp.min.z).toFixed(3),
      h: +(tmp.max.y - tmp.min.y).toFixed(3),
      base: +tmp.min.y.toFixed(3),
      top: +tmp.max.y.toFixed(3),
      // Where it is, not only how big (V2.89): a vine's leaves have to be ON
      // the shrub beside it, which a width cannot show.
      x0: +tmp.min.x.toFixed(3), x1: +tmp.max.x.toFixed(3),
    }, o.isInstancedMesh ? _instanceScales(o) : {}));
    out.groups++;
  });
  out.verts.sort((a, b) => a - b);
  // How much of the frame the camera is actually giving the design. "The plant
  // looks wrong" is sometimes "the plant is 4% of the viewport", which no amount
  // of geometry measuring can show — and `camera` is a const in a classic script,
  // so a probe page cannot reach it any other way.
  if (typeof camera !== "undefined" && controls) {
    const dist = camera.position.distanceTo(controls.target);
    out.view = {
      dist_m: +dist.toFixed(2),
      fov: camera.fov,
      // The world height the frame spans at the orbit target.
      visible_h_m: +(2 * dist * Math.tan(camera.fov * Math.PI / 360)).toFixed(2),
    };
  }
  if (out.groups) {
    out.height_m = +(box.max.y - box.min.y).toFixed(3);
    out.width_m = +Math.max(box.max.x - box.min.x,
                            box.max.z - box.min.z).toFixed(3);
  }
  return out;
};

// Does every mesh the viewer builds actually put PIXELS on the screen?
//
// Three separate V2.29 bugs were invisible to every geometry-level check because
// the geometry was right and the image was wrong: shrub foliage that stopped
// partway up the plant, an aster's leaves detached from their stems, and — the
// one this exists for — shrub leaves that were built, budgeted, sized, placed and
// then NOT DRAWN, because the rebuild changed them from closed icosahedra to flat
// ribbons while their material stayed single-sided. Backface culling deleted the
// whole family's foliage in midsummer and no assertion could see it.
//
// So: hide one mesh, re-render, count the pixels that changed. A mesh carrying
// thousands of vertices that changes almost nothing is being culled, occluded, or
// drawn transparent — all bugs. Returns [{verts, n, pixels}] per plant mesh.
//
// Not a permaSet* name, same as permaMeasure: nothing in map3d_js drives it.
window.permaVisibility = function () {
  const out = [];
  if (!plantsGroup || !renderer) return out;
  const gl = renderer.getContext();
  const w = gl.drawingBufferWidth, h = gl.drawingBufferHeight;
  const shot = () => {
    renderer.render(scene, camera);
    const buf = new Uint8Array(w * h * 4);
    gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, buf);
    return buf;
  };
  const meshes = [];
  plantsGroup.traverse((o) => {
    if (o.geometry && o.userData && o.userData.pick) meshes.push(o);
  });
  const base = shot();
  for (const m of meshes) {
    m.visible = false;
    const off = shot();
    m.visible = true;
    let changed = 0;
    for (let i = 0; i < base.length; i += 4) {
      if (base[i] !== off[i] || base[i + 1] !== off[i + 1]
          || base[i + 2] !== off[i + 2]) changed++;
    }
    const pos = m.geometry.getAttribute && m.geometry.getAttribute('position');
    out.push({ verts: pos ? pos.count : 0,
               n: m.isInstancedMesh ? m.count : 1, pixels: changed });
  }
  renderer.render(scene, camera);          // leave the canvas as we found it
  return out;
};

// ── host hook ───────────────────────────────────────────────────────────────
// Pushed by src/scene3d_window.py when what the cards say changes: another
// year, other plants, another place, a photo come (V4.23; until then with
// every scene). Re-selecting after a push keeps the card live.
window.permaSetDossier = function (d) {
  DOSSIER = d && d.plants ? d : { plants: {}, fauna: {} };
  cardsCame();
  // The roster's count and links read the cards (V3.39, 19-roster.js).
  if (typeof updateRoster === 'function' && wildLabelsOn) updateRoster();
  redrawCard();
};

// The cards follow the picture (V4.86, src/scene3d_settle_flow.py): a plant
// or an animal clicked in the moment between has its card as soon as it is
// here, and not if it comes after they have gone on.
const CARD_WAITS = 6000;                 // ms
let _cardWanted = null;                  // {type, key, at}
function wantCard(type, key) { _cardWanted = { type: type, key: key, at: performance.now() }; }
function cardsCame() {
  const w = _cardWanted;
  _cardWanted = null;
  if (w && !selection && performance.now() - w.at < CARD_WAITS && typeof openCard === 'function') openCard(w.type, w.key, true);
}

// The open card drawn again, where the person had scrolled it and with the
// folds they had opened (V4.23). Each push drew it afresh at its top with its
// folds shut, under the hand reading it, as the Flyover or a slider went on.
function redrawCard() {
  if (!selection) return;
  const entry = selection.type === 'fauna'
    ? DOSSIER.fauna[selection.key] : DOSSIER.plants[String(selection.key)];
  if (!entry) { clearSelection(); return; }
  const card = inspectCard();
  const top = card ? card.scrollTop : 0;
  const opened = new Set();
  const folds = () => (card ? [...card.querySelectorAll('details')] : [])
    .map((d, i) => [d, d.className + ' ' + i]);
  for (const [d, k] of folds()) if (d.open) opened.add(k);
  showCard(entry);
  for (const [d, k] of folds()) if (opened.has(k)) d.open = true;
  if (card) card.scrollTop = top;
  buildThreads();
}

// What a card shows of the moment on screen: the year marked on its size over
// time (growthStrip, V4.45), the month marked now on its rows (28c-months.js)
// and the creatures out, first among a plant's animals (25-cards.js). The
// cards no longer come with a month's scene, nor since V4.45 with a year's, so
// the creatures, which come last with each one, draw the card again for it.
function cardMoment() {
  const month = (typeof lastSceneObj !== 'undefined' && lastSceneObj
                 && lastSceneObj.month) || 0;
  const out = typeof outNowNames === 'function' ? [...outNowNames()].sort() : [];
  return sceneYear() + '|' + month + '|' + out.join('|');
}
function cardFollows() {
  if (selection && cardMoment() !== _cardMoment) redrawCard();
}
(function () {
  const setWildlife = window.permaSetWildlife;
  if (typeof setWildlife !== 'function') return;
  window.permaSetWildlife = function () {
    const r = setWildlife.apply(this, arguments);
    cardFollows();
    return r;
  };
})();

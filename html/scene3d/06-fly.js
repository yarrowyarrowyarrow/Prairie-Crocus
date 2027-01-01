// Part of the Prairie Crocus 3D viewer, split out of the former
// single html/scene3d.html <script> (V2.24). Loaded as an ordered
// CLASSIC script by the bootstrap in scene3d.html — it shares the
// global scope with its siblings (THREE/OrbitControls/mergeGeometries
// are globals set by the bootstrap), so load ORDER is dependency
// order. Do not add ES `import`/`export` here.

// ── "Fly as a bee" first-person mode (F37 increment 2; V2.12 nectar run) ────
// A low fly camera + bee-vision overlay + glowing nectar beacons over the
// chosen bee's floral-host plants. V2.12 turns the flight into a game: brush
// a glowing flower to collect its nectar (sparkle burst + HUD counter, F =
// autopilot to the nearest unvisited flower). Purely additive: when beeMode
// is off nothing here runs and OrbitControls owns the camera as before.
let beeMode = false;
let beeKind = 'bee';                     // 'bee' | 'butterfly' | 'moth' — picks the avatar
let beeApp = null;                       // avatar appearance spec (styles the flyer)
let beeTargetIds = new Set();            // String(plant_id) of the adult nectar plants
let beeHostIds = new Set();              // String(plant_id) of larval host plants (leps)
let beeLabel = '';                       // display name of the chosen creature (HUD)
let beeFeeds = true;                     // false of an adult known not to feed: a silk moth (V5.30)
let beaconGroup = null;
let beeBeacons = [];                     // [{key,pid,name,pos,phase,visited}], drawn by 06d-markers.js
let beeHosts = [];                       // [{key,pid,pos,phase}] caterpillar-host markers
let beeVisited = new Set();              // beacon keys collected this run
let beeKinds = new Set();                // and the kinds they are of, as plant ids
let beeLights = 'all';                   // which of them are lit: 'all', 'one' of each kind, 'none' (V5.27, F565)
let beeLamps = [];                       // the flower lit of each kind, while it is 'one'
let beeLit = new Set();                  // the keys of the ones that are, flowers and caterpillars' plants
let beeBursts = [];                      // live sparkle bursts [{pts,vel,t0}]
let beeAuto = null;                      // autopilot target {key,pos} | null
let tourMode = false;                    // seasonal auto-tour (host advances the month)
let sceneMonth = 6;                      // current scene month — bloom-gating + HUD
let beeMsg = '', beeMsgUntil = 0;        // transient HUD line ("nectar collected!")
let beeHudAt = 0;                        // last HUD refresh (throttled)
let beeGraceUntil = 0;                   // no collection right after spawning
let beeAvatar = null;                    // the visible flyer, parented to camera
let beeAvatarKind = '';                  // which kind the current avatar was built for
let beeBank = 0;                         // eased roll for a bit of life on turns
const beeVel = new THREE.Vector3();      // smoothed velocity (m/s) — glide, not stop
const beeKeys = new Set();
let beeYaw = 0, beePitch = -0.05;        // radians; yaw 0 → looking north (−z)
let beeDragging = false, beeLastX = 0, beeLastY = 0;
let beePrevT = 0;
let beeHandAt = 0;                       // a move key or a drag, last (V3.99)
const TOUR_HOLD_MS = 4000;               // the tour waits this long after it
const BEE_SPEED = 4.0;                    // flyer cruise (m/s) — an unhurried bee (was 7)
let beeNameSprite = null, beeNameText = '';   // floating flower-name label on approach
const _MONTHS3 = ['', 'January', 'February', 'March', 'April', 'May', 'June',
                  'July', 'August', 'September', 'October', 'November', 'December'];

// A small floating text label (canvas → sprite) used to name the flower the
// flyer is approaching. One reusable sprite; its texture is rebuilt only when
// the text changes.
function makeTextSprite() {
  const s = new THREE.Sprite(new THREE.SpriteMaterial({
    transparent: true, depthWrite: false, depthTest: false }));
  s.renderOrder = 999;
  return s;
}
function setSpriteText(sprite, text) {
  const pad = 10, fs = 40;
  const cv = document.createElement('canvas');
  const ctx = cv.getContext('2d');
  ctx.font = '600 ' + fs + 'px system-ui, sans-serif';
  const w = Math.ceil(ctx.measureText(text).width) + pad * 2;
  const h = fs + pad * 2;
  cv.width = w; cv.height = h;
  const g = cv.getContext('2d');
  g.font = '600 ' + fs + 'px system-ui, sans-serif';
  g.textBaseline = 'middle';
  g.fillStyle = 'rgba(20,30,22,0.86)';
  const r = 12;
  g.beginPath();
  g.moveTo(r, 0); g.arcTo(w, 0, w, h, r); g.arcTo(w, h, 0, h, r);
  g.arcTo(0, h, 0, 0, r); g.arcTo(0, 0, w, 0, r); g.closePath(); g.fill();
  g.fillStyle = '#eafaea'; g.fillText(text, pad, h / 2 + 1);
  const tex = new THREE.CanvasTexture(cv);
  if (THREE.SRGBColorSpace) tex.colorSpace = THREE.SRGBColorSpace;
  if (sprite.material.map) sprite.material.map.dispose();
  sprite.material.map = tex; sprite.material.needsUpdate = true;
  sprite.userData.aspect = w / h;   // scale is set per-frame from the view distance
}

// Is a plant in bloom for the current scene month? Drives bloom-gated nectar
// beacons (V2.12 fix — nectar was collectable even out of bloom).
function inBloomNow(p) {
  const bs = p.bloom_start || 0, be = p.bloom_end || 0;
  return bs > 0 && sceneMonth >= bs && sceneMonth <= be;
}

const _esc = (s) => String(s).replace(/[&<>"]/g,
  (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

// The flyer's body (`makeBeeAvatar`, `makeButterflyAvatar`) is 06c-flyer.js's
// since V4.34 (F357): this file is how the flight behaves, that one what the
// insect is made of. Both are called from `ensureAvatar`, at run time.

// (Re)build the avatar for the current beeKind + appearance and park it
// low-forward of the camera. Cached by a signature so switching creatures
// rebuilds, but a same-creature re-push doesn't.
function ensureAvatar() {
  const sig = beeKind + '|' + (beeApp ? JSON.stringify(beeApp) : '');
  if (beeAvatar && beeAvatarKind === sig) return;
  if (beeAvatar) { camera.remove(beeAvatar); disposeObject(beeAvatar); }
  beeAvatar = beeKind === 'bee' ? makeBeeAvatar(beeApp)
            : makeButterflyAvatar(beeKind === 'moth', beeApp);
  beeAvatar.position.set(0, beeKind === 'bee' ? -0.42 : -0.86,
                            beeKind === 'bee' ? -1.1 : -1.5);
  _sizeAvatarToLife();
  if (typeof figureJoined === 'function') figureJoined(beeAvatar, beeAvatar.userData.wings.map((w) => w.pivot));   // (V4.92)
  beeAvatarKind = sig;
  camera.add(beeAvatar);
}

// ── The pilot is the right size now (V2.46c / F110) ─────────────────────────
//
//     *"The fly as a bee/butterfly mode will need to be altered to be the
//     appropriate size relative to the flora."*
//
// The same V2.12-constant error V2.46 fixed for the ambient creatures, still
// sitting in the one view where it is most obvious. `makeButterflyAvatar` ends
// `scale.setScalar(0.46)` and the result was parked 1.5 m in front of the
// camera: about half a metre of butterfly, against coneflower heads that are
// correctly 7 cm. Nothing about the world was wrong. The pilot was thirty times
// too big for it, and a world seen past a thirty-times-oversized body reads as
// a model railway.
//
// Both numbers now come from the animal. The distance is a MULTIPLE OF ITS OWN
// SIZE, which is what makes this self-correcting: a hawkmoth and a sweat bee
// end up framed the same way without a per-species table, and re-measuring a
// species in the bench moves its avatar with it.
// A butterfly's and a moth's were 1.0 and 1.1 wingspans while they were seen
// edge on (V4.34): seen onto their backs that is a windscreen, so they stand
// off twice as far, a third of the view's width.
const _AVATAR_STANDOFF = { bee: 2.6, butterfly: 2.2, moth: 2.2 };

// …with a floor, because proportionality alone puts the smallest animals
// through the near plane. A Western Tailed-Blue is 22.5 mm across, so a strict
// 1.0x standoff parks its wingtips ~11 mm from the eye — 1 mm clear of a 10 mm
// near plane, and the idle bob is bigger than that. 28 mm doubles the margin
// and costs the tiniest leps a slightly smaller apparent size, which is honest:
// they ARE the tiniest.
const _AVATAR_MIN_STANDOFF = 0.028;

// How far down the view it rides, as a share of the half-height (0.78 until
// V4.34 put it clear of the hint along the bottom), and how far it is tipped
// to show its back, in radians. Both are choices about a picture, not
// measurements of an animal.
const _AVATAR_DROP = 0.5;
const _AVATAR_PITCH = 0.7;

function _sizeAvatarToLife() {
  const size = beeApp && beeApp.real_size;
  if (!beeAvatar || !size || !(size.true_m > 0)) return;   // older scene: leave it
  // The avatar's own axis, same convention as the ambient creatures: a bee is
  // measured nose-to-sting down Z, a lep across the wings on X.
  const axis = size.axis || (beeKind === 'bee' ? 'z' : 'x');
  beeAvatar.updateMatrixWorld(true);
  // A body length is the body's: not its antennae or its trailing legs
  // (`core`, 06c-flyer.js, V4.34).
  const box = new THREE.Box3().setFromObject(beeAvatar.userData.core || beeAvatar);
  if (box.isEmpty()) return;
  const s = box.getSize(new THREE.Vector3());
  const have = axis === 'x' ? s.x : (axis === 'y' ? s.y : s.z);
  if (!(have > 1e-6)) return;
  // LIFE size, not the ambient creatures' floored size: you are not looking at
  // this animal across the yard, you are it, and the whole point is the
  // proportion between it and the flower in front of it.
  const m = size.true_m;
  beeAvatar.scale.multiplyScalar(m / have);
  const stand = Math.max(_AVATAR_MIN_STANDOFF,
                         (_AVATAR_STANDOFF[beeKind] || 1.5) * m);
  // ── Drop it from the FRUSTUM, not from a made-up fraction ─────────────────
  //
  //     *"The bee I am supposed to be is hardly visible."*
  //
  // V2.46c parked it at `y = -0.55 * standoff`. The bottom of the view at
  // distance d is `-d * tan(fov/2)` — with the viewer's 50° fov that is
  // -0.466d, so -0.55d put the whole animal BELOW THE SCREEN. It was not too
  // small; it was off the bottom edge. (The pre-V2.46 numbers happened to work:
  // -0.42/1.1 is -0.38d, inside the frustum.)
  //
  // Deriving it from the camera means it cannot be wrong again, and it tracks
  // any future fov change for free.
  beeAvatar.position.set(0, -_viewHalfHeight(stand) * _AVATAR_DROP, -stand);
  beeAvatar.userData.standoff = stand;
  beeAvatar.userData.dropRatio = (_viewHalfHeight(stand) * _AVATAR_DROP) / stand;
  // Seen onto its back (V4.34, F357). The eye is level and behind, so the
  // animal was seen tail first, its wings edge on: the one view in which a
  // bumblebee's bands and a butterfly's wings cannot be told. Tipped nose up
  // by _AVATAR_PITCH its back turns to the eye, as if seen from above and
  // behind, where a chase view sits; its back is what a person knows it by.
  beeAvatar.rotation.x = _AVATAR_PITCH;
}

// Half the visible height at distance `d`, in world units.
function _viewHalfHeight(d) {
  return d * Math.tan((camera.fov * Math.PI / 180) / 2);
}

// A 13 mm body sitting 34 mm from the eye does not survive a 0.1 m near plane,
// so bee mode gets its own. Restored on exit — a global change would cost the
// orbit view depth precision it has no reason to pay for.
//
// **ONLY `near` MOVES.** V2.46c also pulled `far` in to 2000 to claw back some
// depth precision, and that was a plain bug with a spectacular symptom: the sky
// is a dome of **radius 2600** (`skyDome`, 01-core.js), so a 2000 far plane
// clips the entire sky away and leaves the void behind it —
//
//     *"Bee mode has a giant black blob in the background."*
//
// I picked a far plane without looking at what was in the scene. `far` now
// matches the orbit view exactly, and `_SKY_RADIUS` is asserted against it in
// tests/test_creature_scale.py so the next person to tune this has to notice.
//
// The remaining trade, stated honestly: 0.008/4000 is a 500,000:1 depth ratio
// against the default 40,000:1. On a 24-bit buffer that is real and would show
// as shimmer on distant coplanar surfaces. The alternative — a logarithmic
// depth buffer — is a renderer-construction flag that would require every
// custom shader in the viewer (the sky dome, plantMaterial, the wind sway) to
// include three-js's logdepth chunks, which is a much larger change than this
// mode deserves.
const _BEE_NEAR = 0.008, _BEE_FAR = 4000;
const _ORBIT_NEAR = 0.1, _ORBIT_FAR = 4000;

function _setCameraRange(near, far) {
  camera.near = near; camera.far = far;
  camera.updateProjectionMatrix();
}

function disposeObject(root) {
  root.traverse(o => {
    if (o.geometry) o.geometry.dispose();
    if (o.material) for (const m of (Array.isArray(o.material) ? o.material : [o.material]))
      m && m.dispose();
    // An instanced mesh (the flyer's coat of hair, V4.34) holds its own buffers.
    if (o.isInstancedMesh) o.dispose();
  });
}
const _BEE_MOVE_CODES = new Set([
  'KeyW', 'KeyA', 'KeyS', 'KeyD', 'KeyQ', 'KeyE',
  'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'Space', 'ShiftLeft']);

function groundAtCamera() {
  // terrainHeightAt expects (x_east, y_north); world z = −y_north. Over the snow (V4.83).
  const x = camera.position.x, y = -camera.position.z;
  return terrainHeightAt(x, y, lastTerrain) + (typeof snowTopAt === 'function' ? snowTopAt(x, y) : 0);
}

// Soft radial glow sprite texture, shared by beacons + sparkle bursts.
let GLOW_TEX = null;
function makeGlowTexture() {
  const s = 64, cv = document.createElement('canvas');
  cv.width = cv.height = s;
  const g = cv.getContext('2d');
  const grd = g.createRadialGradient(s / 2, s / 2, 0, s / 2, s / 2, s / 2);
  grd.addColorStop(0, 'rgba(255,255,255,1)');
  grd.addColorStop(0.35, 'rgba(255,255,255,.55)');
  grd.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = grd; g.fillRect(0, 0, s, s);
  const t = new THREE.CanvasTexture(cv);
  if (THREE.SRGBColorSpace) t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

// A thin soft ring, the halo round a flower in bloom (V3.99, F312).
let HALO_TEX = null;
function makeHaloTexture() {
  const s = 128, cv = document.createElement('canvas');
  cv.width = cv.height = s;
  const g = cv.getContext('2d');
  g.strokeStyle = 'rgba(255,255,255,1)';
  g.shadowColor = 'rgba(255,255,255,0.9)'; g.shadowBlur = 10;
  g.lineWidth = 5;
  g.beginPath(); g.arc(s / 2, s / 2, s * 0.36, 0, Math.PI * 2); g.stroke();
  const t = new THREE.CanvasTexture(cv);
  if (THREE.SRGBColorSpace) t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

function dropMarkers() {
  if (!beaconGroup) return;
  scene.remove(beaconGroup);
  beaconGroup.traverse(o => {
    // Sprites share one three.js-internal geometry — never dispose that.
    if (o.geometry && !o.isSprite) o.geometry.dispose();
    if (o.material) o.material.dispose();    // GLOW_TEX itself is shared & kept
  });
  beaconGroup = null;
}
function disposeBeacons() {
  dropMarkers();
  beeBeacons = [];
  beeHosts = [];
  beeLamps = [];
}

// Nectar beacons (V2.12): a small warm core, a soft glow, and since V3.99 a
// halo, a thin ring facing the flyer, in place of the 2.6 m light beam that
// stood over each one (F312: over a planted bed the beams were a fence of
// white posts taller than the shrubs, and the glows washed the bed white). A
// ring reads as a target across the lot and stays the flower's size. BLOOM-GATED: a plant only beacons in the months it
// actually flowers (the V2.12 fix — nectar used to be collectable year-round).
// Butterflies/moths also get low green "caterpillar nursery" markers over their
// larval host plants (present-gated, never collectable).
function rebuildBeacons() {
  disposeBeacons();
  if (!beeMode || !lastSceneObj) { updateBeeHud(); return; }
  if (beeTargetIds.size === 0 && beeHostIds.size === 0) { updateBeeHud(); return; }
  for (const p of (lastSceneObj.plants || [])) {
    if ((p.opacity ?? 1) < 0.25) continue;     // not yet present this year
    const pid = String(p.plant_id);
    const x = p.x, wy = p.y, z = -wy;
    const gy = terrainHeightAt(x, wy, lastTerrain);
    const isNectar = beeTargetIds.has(pid) && inBloomNow(p);   // BLOOM-GATED
    if (isNectar) {
      const top = gy + Math.max(0.4, p.height_m || 0.6) + 0.35;
      const pos = new THREE.Vector3(x, top, z);
      const key = pid + '@' + x + ',' + wy;
      beeBeacons.push({ key, pid, name: p.common_name || 'flower', pos,
                        phase: (hashPid(p.plant_id) % 100) / 16, visited: beeVisited.has(key) });
    } else if (beeHostIds.has(pid)) {
      // Caterpillar host: a low green faceted marker + soft green glow. (Skip if
      // this plant is also a live nectar beacon this month — that took priority.)
      const top = gy + Math.min(1.4, Math.max(0.35, (p.height_m || 0.6) * 0.6));
      const pos = new THREE.Vector3(x, top, z);
      beeHosts.push({ key: pid + '@' + x + ',' + wy, pid, pos, phase: (hashPid(p.plant_id) % 100) / 16 });
    }
  }
  // A vanished autopilot target (its bloom ended on a month change) is dropped.
  if (beeAuto && !beeBeacons.some(b => b.key === beeAuto.key)) beeAuto = null;
  lightBeacons();
  updateBeeHud();
}

// ── Which of them are lit (V5.27, F565) ─────────────────────────────────────
//
//     *"As an insect I would like the option to toggle between all appropriate
//     flowers being illuminated, one of each kind, or none lit up."*
//
// The Fly door's list (src/scene3d_lights_flow.py). **It is the light alone
// that changes**: what the insect drinks from, and where, is beeBeacons
// whatever is lit. One of each kind is the nearest to where the flight starts,
// or to where the flyer was when it was asked for, and it stays that one: a
// light that was always on the nearest would run along the bed with the flyer.
// What it makes for and counts is then the kinds (soughtFlowers).
const BEE_APART = 1;                     // m between two that are lit, where the kind has one that far off
function oneOfEach(all, lit) {
  const kinds = new Map(), eye = camera.position;
  for (const b of all) {
    if (!kinds.has(b.pid)) kinds.set(b.pid, []);
    kinds.get(b.pid).push({ b, d: beeLit.has(b.key) ? -1 : b.pos.distanceTo(eye) });   // one that is lit stays so
  }
  for (const kind of kinds.values()) kind.sort((p, q) => p.d - q.d);
  const chosen = [];
  for (const kind of [...kinds.values()].sort((p, q) => p[0].d - q[0].d)) {
    const { b } = kind.find((e) => e.d < 0 || lit.every((l) => l.pos.distanceTo(e.b.pos) >= BEE_APART)) || kind[0];
    chosen.push(b); lit.push(b);
  }
  return chosen;
}
// The lit one of a kind is done once any flower of the kind was drunk from; on the tour, in the month it is in.
function beeLamp(b) {
  return { key: b.key, pid: b.pid, name: b.name, pos: b.pos, phase: b.phase,
           get visited() { return tourMode ? tourSeen.ids.has(b.pid) : beeKinds.has(b.pid); } };
}
function lightBeacons() {
  dropMarkers();
  let flowers = beeBeacons, hosts = beeHosts;
  if (beeLights === 'none') { flowers = []; hosts = []; }
  if (beeLights === 'one') {
    const lit = [];
    flowers = beeLamps = oneOfEach(beeBeacons, lit).map(beeLamp);
    hosts = oneOfEach(beeHosts, lit);
    beeLit = new Set(lit.map((b) => b.key));
  } else { beeLamps = []; beeLit = new Set(); }
  beaconGroup = flyMarkers(flowers, hosts);                    // 06d-markers.js
  scene.add(beaconGroup);
}
window.permaSetBeeLights = function (which) {
  const want = which === 'one' || which === 'none' ? which : 'all';
  if (want === beeLights) return;
  beeLights = want;
  if (!beeMode) return;
  beeAuto = null;                        // it was on its way to one that may not be lit
  lightBeacons();
  updateBeeHud();
};
// What a flight makes for, and counts: its flowers, or with one of each kind lit, the kinds.
function soughtFlowers() { return beeLights === 'one' ? beeLamps : beeBeacons; }
function nectarCount() {
  const all = soughtFlowers();
  return { got: all.filter((b) => b.visited).length, total: all.length };
}

function collectBeacon(b, t) {
  b.visited = true;
  beeKinds.add(b.pid);
  markerDrunk();
  beeVisited.add(b.key);
  spawnBurst(b.pos, t);
  if (beeAuto && beeAuto.key === b.key) beeAuto = null;
  if (typeof tourCollected === 'function') tourCollected(b);   // 06b-tour.js
  const { got, total } = nectarCount();
  if (got < total) {                       // else the standard line celebrates
    beeMsg = '🌼 <b>' + _esc(b.name) + '</b>: nectar collected!';
    beeMsgUntil = t + 2000;
  } else { beeMsg = ''; beeMsgUntil = 0; }
  updateBeeHud(t);
}

// A short-lived sparkle burst where the nectar was collected.
function spawnBurst(pos, t) {
  const n = 26, arr = new Float32Array(n * 3), vel = [];
  for (let i = 0; i < n; i++) {
    arr[i * 3] = pos.x; arr[i * 3 + 1] = pos.y; arr[i * 3 + 2] = pos.z;
    const th = Math.random() * Math.PI * 2, ph = Math.acos(2 * Math.random() - 1);
    const sp = 0.8 + Math.random() * 1.6;
    vel.push(new THREE.Vector3(Math.sin(ph) * Math.cos(th) * sp,
                               Math.cos(ph) * sp * 0.8 + 0.6,
                               Math.sin(ph) * Math.sin(th) * sp));
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(arr, 3));
  const pts = new THREE.Points(geo, clampPointSize(new THREE.PointsMaterial({
    map: GLOW_TEX, color: 0xffe28a, size: 0.16, transparent: true,
    blending: THREE.AdditiveBlending, depthWrite: false,
    sizeAttenuation: true }), 72));
  scene.add(pts);
  beeBursts.push({ pts, vel, t0: t });
}

function stepBursts(t, dt) {
  for (let i = beeBursts.length - 1; i >= 0; i--) {
    const b = beeBursts[i], age = (t - b.t0) / 900;
    if (age >= 1) {
      scene.remove(b.pts); b.pts.geometry.dispose(); b.pts.material.dispose();
      beeBursts.splice(i, 1);
      continue;
    }
    const pos = b.pts.geometry.attributes.position;
    for (let k = 0; k < b.vel.length; k++) {
      b.vel[k].y -= 2.2 * dt;                          // a little gravity
      pos.setXYZ(k, pos.getX(k) + b.vel[k].x * dt,
                    pos.getY(k) + b.vel[k].y * dt,
                    pos.getZ(k) + b.vel[k].z * dt);
    }
    pos.needsUpdate = true;
    b.pts.material.opacity = 1 - age;
  }
}
function clearBursts() {
  for (const b of beeBursts) {
    scene.remove(b.pts); b.pts.geometry.dispose(); b.pts.material.dispose();
  }
  beeBursts = [];
}

// ── nectar HUD ──────────────────────────────────────────────────────────────
const _ARROWS = ['↑', '↗', '→', '↘', '↓', '↙', '←', '↖'];

function nearestUnvisited(among) {
  let best = null, bd = Infinity;
  for (const b of among || beeBeacons) {
    if (b.visited) continue;
    const d = camera.position.distanceTo(b.pos);
    if (d < bd) { bd = d; best = b; }
  }
  return best ? { b: best, d: bd } : null;
}

const _CREATURE_ICON = { bee: '🐝', butterfly: '🦋', moth: '🌙' };
// What is lit, until the first is drunk from (V3.78, F282; for what is lit, V5.27).
const _BEE_LIT_WORDS = {
  all: '✨ The glowing orbs are its flowers in bloom now: fly into one to drink. ',
  one: '✨ One of each kind it drinks from is lit: fly into one to drink. ',
  none: 'Its flowers in bloom are not lit: fly into one to drink. ',
};

function updateBeeHud(t) {
  const h = document.getElementById('bee-hint');
  if (!h || !beeMode) return;
  if (beeMsg && (t ?? performance.now()) < beeMsgUntil) { h.innerHTML = beeMsg; return; }
  const icon = _CREATURE_ICON[beeKind] || '🐝';
  const who = _esc(beeLabel) || 'this pollinator';
  const controls = 'WASD fly · Q/E up-down · right-drag to look · left-click a plant to learn'
    + ' · <b>H</b>&nbsp;folds&nbsp;this&nbsp;away · <b>Esc</b>&nbsp;back&nbsp;to&nbsp;Look';
  const hostHint = beeHosts.length && beeLights !== 'none' ? ' · 🌿 green = caterpillar host' : '';
  const { got, total } = nectarCount(), kinds = beeLights === 'one';

  // Seasonal tour: the month, its kinds in flower and how many are visited.
  if (tourMode && typeof tourHud === 'function') { tourPut(h, tourHud(icon, who, hostHint)); return; }
  h.classList.remove('acts');      // only the tour's empty month takes the mouse

  if (!total) {
    // No collectable nectar THIS MONTH. Distinguish "not in bloom now" from
    // "adult doesn't feed" (the few it is known of) from "no flower on record"
    // and from "no plants for it at all".
    if (beeTargetIds.size > 0) {
      h.innerHTML = icon + ' <b>' + who + '</b>: nothing it drinks from is in bloom in '
        + _MONTHS3[sceneMonth] + '. Try <b>🌸 Tour its year</b> or the Season list.'
        + hostHint;
    } else if (beeHostIds.size > 0) {
      h.innerHTML = icon + ' <b>' + who + (beeFeeds ? '</b>: no flower is on record as its food' : '</b> doesn\'t feed as an adult')
        + (beeLights === 'none' ? '. ' : '. The 🌿 green markers are its caterpillar host plants. ') + controls;
    } else {
      h.innerHTML = icon + ' <b>' + who + '</b>: no plants for it in this design yet · '
        + controls;
    }
    return;
  }
  if (got >= total) {
    h.innerHTML = '🎉 <b>All ' + total + (kinds ? ' kind' : ' bloom') + (total === 1 ? '' : 's')
      + ' visited!</b> This design feeds ' + who + ' in ' + _MONTHS3[sceneMonth]
      + '.' + hostHint;
    return;
  }
  // Relative bearing to the nearest unvisited flower → an 8-way arrow.
  const nu = nearestUnvisited(soughtFlowers());
  const dx = nu.b.pos.x - camera.position.x, dz = nu.b.pos.z - camera.position.z;
  const brg = Math.atan2(dx, -dz) - beeYaw;
  const idx = ((Math.round(brg / (Math.PI / 4)) % 8) + 8) % 8;
  h.innerHTML = (got ? '' : _BEE_LIT_WORDS[beeLights])
    + icon + ' <b>' + (kinds ? 'Kinds of flower ' : 'Nectar ') + got + '/' + total + '</b> · nearest '
    + Math.max(1, Math.round(nu.d)) + ' m ' + _ARROWS[idx] + ' · ' + controls
    + ' · <b>F</b> = fly me there' + hostHint;
}

// The overlay tint is a bee-specific "UV goggles" cue; butterflies/moths get a
// plain soft vignette instead (no false claim about their colour vision).
function setBeeVisionUI(on) {
  const v = document.getElementById('bee-vision');
  const h = document.getElementById('bee-hint');
  if (v) {
    v.style.display = on ? 'block' : 'none';
    v.style.background = beeKind === 'bee' ? '' :
      'radial-gradient(ellipse 84% 84% at center,' +
      ' rgba(0,0,0,0) 58%, rgba(20,28,40,.40) 100%)';
  }
  if (h) h.style.display = on ? 'block' : 'none';
}

// Spawn at the front of the yard facing its nearest flower in bloom (V4.01,
// F317: flyStart, 08-modes.js); with no street, near the design's centre
// facing the nearest target. Also the bee-mode Reset view.
function beeSpawn() {
  const at = typeof flyStart === 'function' ? flyStart(beeBeacons.map((b) => b.pos)) : null;
  beeVel.set(0, 0, 0);
  beeAuto = null;
  beeGraceUntil = performance.now() + 800;
  if (at) { camera.position.set(at.x, at.y, at.z); beeYaw = at.yaw; beePitch = at.pitch; return; }
  if (lastBounds) {
    const cx = (lastBounds.min_x + lastBounds.max_x) / 2;
    const cz = -(lastBounds.min_y + lastBounds.max_y) / 2;
    camera.position.set(cx, 0, clearOfCrowns(cx, cz + 6));   // 08-modes.js
  }
  beeYaw = 0; beePitch = -0.05;
  camera.position.y = groundAtCamera() + 1.6;   // flower-and-a-bit height
  const nu = nearestUnvisited();
  if (nu) beeYaw = Math.atan2(nu.b.pos.x - camera.position.x,
                              -(nu.b.pos.z - camera.position.z));
}

function enterBeeMode() {
  controls.enabled = false;
  beeVisited.clear(); beeKinds.clear();   // every flight is a fresh nectar run
  beeMsg = ''; beeMsgUntil = 0;
  beePrevT = 0;
  ensureAvatar();
  beeAvatar.visible = true;
  setBeeVisionUI(true);
  if (!beeNameSprite) { beeNameSprite = makeTextSprite(); scene.add(beeNameSprite); }
  beeNameSprite.visible = false; beeNameText = '';
  _setCameraRange(_BEE_NEAR, _BEE_FAR);
  // ── You are not alone down here (V2.46c / F110) ──────────────────────────
  //
  //     *"I would like to see other fauna and maybe the human character
  //     walking the scene too when in bug mode."*
  //
  // This line used to read `wildlifeGroup.visible = false`, with the comment
  // *"focus on the flown creature"*. That was the right call when the ambient
  // creatures were cat-sized and would have filled the view — and it is the
  // wrong one now that they are honest, because a bee's-eye view of other
  // pollinators working the same patch IS the lesson (P3, P10: the design is a
  // network and you are inside it).
  if (wildlifeGroup) wildlifeGroup.visible = true;
  // …and at LIFE size, not the human-view visibility floor, so another bee is
  // the size you are when you fly up to it (V2.46d).
  if (typeof setCritterLifeSize === 'function') setCritterLifeSize(true);
  // And the walker, because he is the only object of KNOWN size in the whole
  // scene — which is what makes the new proportions legible rather than merely
  // correct. Exactly the argument behind the V2.35 scale rule.
  _showWalkerForScale(true);
  rebuildBeacons();
  beeSpawn();
  if (beeLights === 'one') { beeLit.clear(); lightBeacons(); }   // the nearest to where it starts
  updateBeeHud();
}

// Stand the walk avatar in the middle of the design so a bee has something of
// known height to be small next to. He is built lazily by walk mode, so this
// may have to build him — and it must not disturb walk mode if that is what
// owns him, hence the `walkMode` check on the way back out.
function _showWalkerForScale(on) {
  if (typeof makeWalker !== 'function') return;       // 20-walker.js absent
  if (!on) {
    if (walkAvatar && !walkMode) walkAvatar.visible = false;
    return;
  }
  if (!walkAvatar) { walkAvatar = makeWalker(); scene.add(walkAvatar); }
  if (walkMode) return;                               // walk mode is driving him
  let cx = lastBounds ? (lastBounds.min_x + lastBounds.max_x) / 2 : 0;
  let cz = lastBounds ? -(lastBounds.min_y + lastBounds.max_y) / 2 : 0;
  // He was reported *"floating and in a tree"* — both halves of that were the
  // same shortcut: dropping him at the bounding-box centre and hoping.
  //
  //   · IN A TREE, because the centre of a design is a perfectly ordinary place
  //     for a tree to be. `walkObstacles` solves this and is built ONLY while
  //     walking, so in bee mode it was an empty list — build it here.
  //   · FLOATING, because `terrainHeightAt` is sampled at the ORIGINAL centre,
  //     and once collision moves him the ground under him is somewhere else.
  //     Resolve first, sample second.
  if (typeof buildWalkObstacles === 'function') buildWalkObstacles();
  if (typeof resolveWalkCollision === 'function') {
    const [rx, rz] = resolveWalkCollision(cx, cz);
    cx = rx; cz = rz;
  }
  walkAvatar.position.set(cx, terrainHeightAt(cx, -cz, lastTerrain), cz);
  walkAvatar.rotation.y = 0;
  walkAvatar.visible = true;
  if (typeof setWalkerNet === 'function') setWalkerNet(false);
}

function exitBeeMode(ease) {
  beeKeys.clear();
  beeDragging = false;
  beeAuto = null;
  tourMode = false;
  clearBursts();
  if (beeAvatar) beeAvatar.visible = false;
  if (beeNameSprite) beeNameSprite.visible = false;
  setBeeVisionUI(false);
  rebuildBeacons();                 // beeMode is false now → clears the beacons
  _setCameraRange(_ORBIT_NEAR, _ORBIT_FAR);
  if (wildlifeGroup) wildlifeGroup.visible = true;   // wildlife returns in orbit
  // Back to a human's eyes, so the floor comes back with them.
  if (typeof setCritterLifeSize === 'function') setCritterLifeSize(false);
  _showWalkerForScale(false);
  controls.enabled = true;
  // Back to a sensible orbit, as a move when a person asked (V3.99).
  const back = () => { if (lastBounds) frameCamera(frameBox()); else controls.update(); };
  if (typeof moveCamera === 'function') moveCamera(back, ease); else back();
}

// F = autopilot: glide to the nearest unvisited flower (any move key cancels).
function startBeeAutopilot() {
  const nu = nearestUnvisited(soughtFlowers());
  if (!nu) return;
  beeAuto = { key: nu.b.key, pos: nu.b.pos.clone() };
  beeMsg = '🐝 Flying you to <b>' + _esc(nu.b.name) + '</b>…';
  beeMsgUntil = performance.now() + 1400;
  updateBeeHud();
}

// Shortest-arc angle step, capped at maxStep — the autopilot's easing turn.
function _turnToward(a, b, maxStep) {
  let d = (b - a) % (Math.PI * 2);
  if (d > Math.PI) d -= Math.PI * 2;
  if (d < -Math.PI) d += Math.PI * 2;
  return a + Math.max(-maxStep, Math.min(maxStep, d));
}

// ── The garden's edge (V5.33, F574) ─────────────────────────────────────────
//
// W held took the flyer 25 m past the side of a city lot, out over the
// neighbours' roofs, before the stage's spring had it (keepOnStage,
// 08-modes.js), and the way back was the person's to find. Now a flight
// forwards turns round a little past the garden's own edge (frameBox: what is
// drawn, planted and built, and two metres) and goes over it again, for as long
// as the key is held: the loop that an insect flies. Nobody is turned who
// hovers there to look about, who turns the view themselves, or who backs off
// to take in the whole of it. For them the stage is what it was.
const HOME_PAST_M = 2, HOME_TURN = 1.7;  // metres past that box; radians a second
let beeHomeward = 0, beeSwing = 0;       // which way it is turning round (-1, 0, 1); how fast, eased
// Which way it turns at (x, z), flying towards `yaw`, and 0 where it need not.
// `side` is the way it is turning already: on until it looks at the garden.
function homeSide(x, z, yaw, box, side) {
  const ox = x - Math.max(box.min_x, Math.min(box.max_x, x)), oz = z + Math.max(box.min_y, Math.min(box.max_y, -z));
  const to = Math.atan2((box.min_x + box.max_x) / 2 - x, (box.min_y + box.max_y) / 2 + z) - yaw, d = Math.atan2(Math.sin(to), Math.cos(to));
  const out = Math.hypot(ox, oz);
  if (side) return out > 0 && Math.abs(d) > 0.3 ? side : 0;
  return out > HOME_PAST_M && ox * Math.sin(yaw) - oz * Math.cos(yaw) > 0.05 * out ? (d < 0 ? -1 : 1) : 0;      // (who follows its edge is left to it)
}
// Turns the heading, where it is to be turned; how far it leans into it, as a strafe does.
function turnHome(t, dt) {
  const box = frameBox(), p = camera.position, ahead = beeKeys.has('KeyW') || beeKeys.has('ArrowUp');
  const side = box && ahead && !beeAuto && !beeDragging ? homeSide(p.x, p.z, beeYaw, box, beeHomeward) : 0;
  if (side && !beeHomeward && t > beeMsgUntil) {
    beeMsg = '🌼 The garden ends here: back over it you go';
    beeMsgUntil = t + 2500; updateBeeHud(t);
  }
  beeHomeward = side;
  if (beeAuto || beeDragging) beeSwing = 0;                  // somebody else has the heading
  else beeSwing += (side * HOME_TURN * Math.cos(beePitch) - beeSwing) * (1 - Math.exp(-6 * dt));
  beeYaw += beeSwing * dt;
  return beeSwing / HOME_TURN;
}

function beeStep(t) {
  const dt = beePrevT ? Math.min(0.05, (t - beePrevT) / 1000) : 0.016;
  beePrevT = t;

  if (walkAvatar && walkAvatar.visible && typeof poseWalker === 'function') poseWalker(walkAvatar, 0, false, false, dt, t);        // he stands there, for scale

  if (beeKeys.size || beeDragging) beeHandAt = t;
  if (beeAuto && beeKeys.size) beeAuto = null;   // manual input takes over
  // Seasonal tour: one flower of each kind in bloom, then the next month
  // (V4.01, F319: 06b-tour.js). A hand on the keys holds it until TOUR_HOLD_MS
  // after the last (V3.99): it took the bee back the moment a key was up.
  if (tourMode && t - beeHandAt > TOUR_HOLD_MS && typeof tourStep === 'function') tourStep(t);
  const want = new THREE.Vector3();
  let strafe = turnHome(t, dt);
  if (beeAuto) {
    // Ease yaw/pitch toward the target flower and fly at it, slowing on approach.
    const d = new THREE.Vector3().subVectors(beeAuto.pos, camera.position);
    const dist = d.length();
    if (dist < 1.2) beeAuto = null;              // collection radius takes it
    else {
      beeYaw = _turnToward(beeYaw, Math.atan2(d.x, -d.z), 1.9 * dt);
      beePitch = _turnToward(beePitch,
        Math.asin(Math.max(-1, Math.min(1, d.y / dist))), 1.3 * dt);
      // Ease right down as it nears the flower so the arrival reads, not blurs.
      want.copy(d).normalize().multiplyScalar(Math.min(BEE_SPEED, 1.1 + dist * 0.7));
    }
  }
  const cp = Math.cos(beePitch), sp = Math.sin(beePitch);
  const dir = new THREE.Vector3(Math.sin(beeYaw) * cp, sp, -Math.cos(beeYaw) * cp);
  if (!beeAuto && want.lengthSq() === 0) {
    const right = new THREE.Vector3().crossVectors(dir, _yAxis).normalize();
    if (beeKeys.has('KeyW') || beeKeys.has('ArrowUp'))    want.add(dir);
    if (beeKeys.has('KeyS') || beeKeys.has('ArrowDown'))  want.addScaledVector(dir, -1);
    if (beeKeys.has('KeyD') || beeKeys.has('ArrowRight')) { want.add(right); strafe += 1; }
    if (beeKeys.has('KeyA') || beeKeys.has('ArrowLeft'))  { want.addScaledVector(right, -1); strafe -= 1; }
    if (beeKeys.has('KeyE') || beeKeys.has('Space'))      want.y += 1;
    if (beeKeys.has('KeyQ') || beeKeys.has('ShiftLeft'))  want.y -= 1;
    if (want.lengthSq() > 0) want.normalize().multiplyScalar(BEE_SPEED);
  }
  // Smoothed velocity: the bee glides and settles instead of stopping dead.
  beeVel.lerp(want, 1 - Math.exp(-6 * dt));
  camera.position.addScaledVector(beeVel, dt);
  camera.position.y += Math.sin(t * 0.004) * 0.006;   // gentle idle bob
  const g = groundAtCamera() + 0.3;                   // never sink below ground
  if (camera.position.y < g) camera.position.y = g;
  // A wall stops it and a roof is a floor; the autopilot climbs over (F317).
  if (typeof keepOutOfBuildings === 'function'
      && keepOutOfBuildings(camera.position, beeAuto && beeAuto.pos)) {
    if (beeAuto) camera.position.y += 3 * dt;
    else if (t > beeMsgUntil) {
      beeMsg = '🧱 A wall: <b>E</b> flies you up and over the roof';
      beeMsgUntil = t + 2500; updateBeeHud(t);
    }
  }
  // Kept on the stage, and under a ceiling (V3.99, F310: 08-modes.js).
  if (typeof keepOnStage === 'function') {
    keepOnStage(camera.position, dt);
    const top = stageCeiling();
    if (camera.position.y > top) camera.position.y -= (camera.position.y - top) * (1 - Math.exp(-8 * dt));
  }
  camera.lookAt(camera.position.x + dir.x,
                camera.position.y + dir.y,
                camera.position.z + dir.z);
  // Bank into strafes — fully on the bee, softly on the camera for flight feel.
  beeBank += ((-0.35 * strafe) - beeBank) * Math.min(1, dt * 6);
  camera.rotateZ(beeBank * 0.35);

  // Animate the visible flyer: wingbeat (per-kind rate/amplitude) + a hover bob.
  if (beeAvatar && beeAvatar.visible) {
    // Was a third inline copy of the wingbeat formula (07-wildlife.js has the
    // real one, 09-models.js the flap params). It missed the V2.36 skewed
    // stroke, which matters most HERE — this is the wing you are looking
    // straight at while flying as the animal. flapWings is a global from
    // 07-wildlife.js; it loads after this file but the call is inside the
    // frame loop, so it is defined by the time this runs.
    flapWings(beeAvatar, t);
    // Bob in proportion to the animal, not by a fixed 3 cm — which on a
    // 13 mm bee was a two-body-length pogo (V2.46c). The rest position is the
    // frustum-derived one from _sizeAvatarToLife, not a second copy of it.
    const _st = beeAvatar.userData.standoff;
    beeAvatar.position.y = _st
      ? -(beeAvatar.userData.dropRatio || 0.38) * _st + Math.sin(t * 0.006) * _st * 0.05
      : (beeKind === 'bee' ? -0.42 : -0.86) + Math.sin(t * 0.006) * 0.03;
    beeAvatar.rotation.z = beeBank;
  }

  // Nectar collection: brush a glowing flower to collect it. A short grace
  // window after spawning stops a flower under the spawn point from being
  // collected before the player has even moved.
  if (t > beeGraceUntil)
    for (const b of beeBeacons)
      if (!b.visited && camera.position.distanceTo(b.pos) < 1.25) collectBeacon(b, t);
  stepBursts(t, dt);

  // Reveal the flower's name as the flyer approaches it: a floating label over
  // the nearest unvisited bloom within ~3.5 m (the flower the flyer is heading
  // for). The collect callout still names it on arrival.
  if (beeNameSprite) {
    const nu = nearestUnvisited();
    if (nu && nu.d < 4.0) {
      if (beeNameText !== nu.b.name) { beeNameText = nu.b.name; setSpriteText(beeNameSprite, nu.b.name); }
      // Constant on-screen size: world height scales with the view distance so
      // the label reads the same near or far (never fills the screen up close).
      const hh = 0.052 * Math.max(1.2, nu.d);
      beeNameSprite.scale.set((beeNameSprite.userData.aspect || 4) * hh, hh, 1);
      beeNameSprite.position.set(nu.b.pos.x, nu.b.pos.y + 0.45 + hh * 0.6, nu.b.pos.z);
      beeNameSprite.material.opacity = Math.max(0, Math.min(1, (4.0 - nu.d) / 1.6));
      beeNameSprite.visible = true;
    } else {
      beeNameSprite.visible = false;
    }
  }

  // The glows pulse and the cores float; everything melts away as the bee
  // arrives. Each marker works that out for itself (06d-markers.js).
  markersNow(t, dt);

  if (t - beeHudAt > 200) { beeHudAt = t; updateBeeHud(t); }
}

addEventListener('keydown', (e) => {
  if (!beeMode) return;
  if (e.code === 'KeyF') { startBeeAutopilot(); e.preventDefault(); return; }
  if (_BEE_MOVE_CODES.has(e.code)) { beeKeys.add(e.code); e.preventDefault(); }
});
addEventListener('keyup', (e) => { beeKeys.delete(e.code); });
renderer.domElement.addEventListener('pointerdown', (e) => {
  if (!beeMode) return;
  // RIGHT button since V2.45 — same reasoning as walk mode in 08-modes.js:
  // the camera verb is the right button everywhere, the left is for actions.
  if (e.button !== 2) return;
  beeDragging = true; beeLastX = e.clientX; beeLastY = e.clientY;
});
addEventListener('pointerup', () => { beeDragging = false; });
renderer.domElement.addEventListener('pointermove', (e) => {
  if (!beeMode || !beeDragging) return;
  beeAuto = null;                                  // drag-look takes over
  beeYaw += (e.clientX - beeLastX) * 0.005;
  beePitch = Math.max(-1.4, Math.min(1.4, beePitch - (e.clientY - beeLastY) * 0.005));
  beeLastX = e.clientX; beeLastY = e.clientY;
});

window.permaSetBeeMode = function (on, ease) {
  const want = !!on;
  if (want === beeMode) return;
  beeMode = want;
  if (beeMode) enterBeeMode(); else exitBeeMode(!!ease);
};
// Set the chosen pollinator's plants + avatar kind. ``ids`` are adult nectar
// plants (bloom-gated beacons); ``hostIds`` are larval hosts (butterflies/moths)
// shown as green nursery markers; ``kind`` picks the flying avatar; ``feeds`` is
// false of an adult known not to feed.
window.permaSetBeeTargets = function (ids, label, kind, hostIds, appearance, feeds) {
  beeTargetIds = new Set((ids || []).map(String));
  beeHostIds = new Set((hostIds || []).map(String));
  beeLabel = String(label || '');
  beeApp = appearance || null;
  beeFeeds = feeds !== false;
  const k = (kind === 'butterfly' || kind === 'moth') ? kind : 'bee';
  beeKind = k;
  if (beeMode) { ensureAvatar(); beeAvatar.visible = true; setBeeVisionUI(true); }
  beeVisited.clear(); beeKinds.clear(); beeLit.clear();   // a new creature starts a fresh nectar run
  beeAuto = null;
  rebuildBeacons();
};

// Reset view — registered for BOTH callers (the 3D window's "Reset view"
// button and the sprite gallery); before V2.12 this hook was never defined,
// so the button silently did nothing. In fly mode it re-spawns the flyer.
// `ease` (the button and the R key, V3.99): as a move (29-camera.js).
window.permaResetView = function (ease) {
  if (beeMode) { beeSpawn(); updateBeeHud(); return; }
  if (walkMode) { walkSpawn(); return; }
  const whole = () => { if (lastBounds) frameCamera(frameBox()); };
  if (typeof moveCamera === 'function') moveCamera(whole, !!ease); else whole();
};


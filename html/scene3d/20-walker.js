// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html — it shares the global scope
// with its siblings, so load ORDER is dependency order. Do not add ES
// `import`/`export` here.

// ── The person in the scene, and what he is carrying (V2.46b split) ─────────
//
// Split out of 08-modes.js when that file reached its 600-line ceiling — the
// held net (V2.46) was the growth that did it. The line the split follows:
// **08 is how walk mode behaves** (state, keys, the per-frame step, the follow
// camera); **this file is what the walker and his kit are made of**.
//
// `walkAvatar`, `walkMode`, `_cmat` and `terrainHeightAt` are declared in
// earlier chunks and shared through the classic-script global scope.
//
// LOAD-ORDER NOTE, and it is the whole reason this seam was chosen over the
// obvious one: **nothing in here is called from the animation loop.**
// `makeWalker` runs from `enterWalkMode`, the net helpers from 16-editing.js
// and 17-anim.js at click time — all long after every chunk has loaded. Moving
// `walkStep` here instead would have put a loop callee in a chunk that loads
// after the loop is registered, which is exactly the mistake that blanked the
// viewer in V2.46 (see `_loopFault` in 08-modes.js, and
// tests/test_creature_scale.TestTheRenderLoopSurvivesItself).

// The walker himself is 20b-gardener.js's since V4.14 (F328): `makeWalker`,
// and `poseWalker`, his movements. This file keeps his kit: the net and what it
// catches.

// ── The net, held (V2.46) ────────────────────────────────────────────────────
//
// Author: *"I want to be able to … catch a bug in a net the guy holds, to make
// it more like a game."* Until then the net was a hoop that flew in from the
// camera on a click — a cursor effect, not a tool anybody was carrying.
//
// Sized to a real aerial net: a 40 cm hoop on a metre of handle (V4.13, F329:
// the owner's figure). That number MEANS something: since the creatures are
// drawn life size, an 8 cm swallowtail is genuinely a fifth of the hoop.
const NET_HOOP_R = 0.20;
const NET_HANDLE_L = 1.0;
// The bag is twice the hoop's width deep, as an aerial net's is: deep enough
// that a flick of the wrist folds it over the hoop and shuts the insect in.
const NET_BAG_L = 0.78;

// A net that looks like a net (V4.13, F329; it was V2.46d's lathe). The
// owner: *"The net should look like a bug net."* A screenshot showed why it
// did not: the hoop was square to the handle, threaded on it like a ring on
// a stick, and the bag stood straight out past it like a windsock of frosted
// plastic. A real aerial net differs in three ways, and each is here:
//
//   * **The handle joins the rim.** The hoop lies in the handle's plane, its
//     lowest point at the handle's end, with a ferrule over the joint.
//   * **The bag hangs.** Its mouth is the hoop; it falls away on the side
//     gravity pulls, its rings shrinking and sagging toward the ground, so a
//     net held out forward has its bag drooping under the hoop.
//   * **It is mesh.** A pale grid on a faint fill, drawn on a canvas: you see
//     the weave up close and the far wall through the near one, and at a
//     distance it mips to the white haze a net is from across a garden.
//
// It is made standing on the end of its handle, and hangs from his hand, so
// that his arm carries it: 20b-gardener.js lays it in his fist so that it points
// as NET_HELD says while his arm holds it out, and a swing is one more turn of his
// shoulder. Gravity in its bag is worked out for that pose, at rest.
const NET_HELD = new THREE.Quaternion().setFromEuler(new THREE.Euler(-1.05, 0, -0.18));   // out ahead of him (-z) and up, a little to the side
const NET_GRIP_M = 0.08;                   // his fist is so far up the handle
function makeNet() {
  const net = new THREE.Group();
  const wood = _cmat('#a1794c', { flat: true });
  const grip = _cmat('#3f4a52', { flat: true });
  const rim = new THREE.MeshStandardMaterial({ color: 0xd8dee2, roughness: 0.45,
                                               metalness: 0.55, flatShading: true });

  const handle = new THREE.Mesh(
    new THREE.CylinderGeometry(0.014, 0.021, NET_HANDLE_L, 8), wood);
  handle.position.y = NET_HANDLE_L / 2;
  const butt = new THREE.Mesh(new THREE.CylinderGeometry(0.023, 0.023, 0.14, 8), grip);
  butt.position.y = 0.07;
  const ferrule = new THREE.Mesh(
    new THREE.CylinderGeometry(0.017, 0.017, 0.09, 8), rim);
  ferrule.position.y = NET_HANDLE_L - 0.02;

  // In the handle's plane (a torus is drawn in XY): its lowest point is the
  // handle's end.
  const hoop = new THREE.Mesh(
    new THREE.TorusGeometry(NET_HOOP_R, 0.0065, 6, 40), rim);
  hoop.position.y = NET_HANDLE_L + NET_HOOP_R;

  // Held out and forward rather than shouldered: the mouth of the net is what
  // the user is aiming, so it has to be where they can see it.
  const down = new THREE.Vector3(0, -1, 0).applyQuaternion(NET_HELD.clone().invert());

  const bag = new THREE.Mesh(netBagGeometry(hoop.position, down),
                             netMeshMaterial());
  bag.renderOrder = 2;                 // after the solid parts, being see-through
  net.add(handle, butt, ferrule, hoop, bag);
  for (const o of [handle, butt, ferrule, hoop]) o.castShadow = true;
  net.userData.bag = bag;
  figureJoined(net, []);               // 07d-figures.js: one drawing of all but the bag, which is seen through
  return net;
}

// The bag: rings from the hoop's mouth to a closed bottom, each smaller and
// further along the hoop's axis on gravity's side, and sagging toward
// `down` the deeper it is. Exported for the test that measures it.
const NET_BAG_PROFILE = [1.00, 0.995, 0.97, 0.93, 0.87, 0.79, 0.69, 0.58,
                         0.46, 0.34, 0.22, 0.12, 0.05, 0.0];
function netBagGeometry(centre, down) {
  const R = NET_HOOP_R, L = NET_BAG_L, SEG = 28;
  const axis = new THREE.Vector3(0, 0, down.z >= 0 ? 1 : -1);  // the hoop's normal
  const sag = down.clone().sub(axis.clone().multiplyScalar(down.dot(axis)));
  const pos = [], uv = [], idx = [];
  const rings = NET_BAG_PROFILE.length;
  for (let i = 0; i < rings; i++) {
    const d = i / (rings - 1);
    const r = R * NET_BAG_PROFILE[i];
    // Out along the axis at first, then more and more down: a bag that
    // hangs from its mouth, not a cone.
    const off = axis.clone().multiplyScalar(L * (0.62 * d - 0.12 * d * d))
      .add(sag.clone().multiplyScalar(L * 0.55 * d * d));
    for (let k = 0; k <= SEG; k++) {
      const a = (k / SEG) * Math.PI * 2;
      pos.push(centre.x + off.x + r * Math.cos(a),
               centre.y + off.y + r * Math.sin(a),
               centre.z + off.z);
      uv.push(k / SEG, d);
    }
  }
  for (let i = 0; i < rings - 1; i++) {
    for (let k = 0; k < SEG; k++) {
      const a = i * (SEG + 1) + k, b = a + SEG + 1;
      idx.push(a, b, a + 1, a + 1, b, b + 1);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
}

// A pale grid on a faint fill: about 1.5 cm cells, the weave of a real net.
let _netTex = null;
function netMeshMaterial() {
  if (!_netTex && typeof document !== 'undefined') {
    const c = document.createElement('canvas');
    c.width = c.height = 64;
    const x = c.getContext('2d');
    if (x) {
      x.fillStyle = 'rgba(244,248,240,0.16)';
      x.fillRect(0, 0, 64, 64);
      x.fillStyle = 'rgba(250,252,248,0.9)';
      for (let i = 0; i < 64; i += 8) { x.fillRect(i, 0, 1.5, 64); x.fillRect(0, i, 64, 1.5); }
      _netTex = new THREE.CanvasTexture(c);
      _netTex.wrapS = _netTex.wrapT = THREE.RepeatWrapping;
      _netTex.repeat.set(10, 6);
      _netTex.anisotropy = 4;
      if (THREE.SRGBColorSpace) _netTex.colorSpace = THREE.SRGBColorSpace;
    }
  }
  return new THREE.MeshStandardMaterial({
    color: 0xffffff, map: _netTex, roughness: 0.95, transparent: true,
    side: THREE.DoubleSide, depthWrite: false });
}

// Show/hide the net in his hand. Safe before the walker exists — the mode can
// be set while the window is still in the orbit view.
function setWalkerNet(on) {
  if (!walkAvatar || !walkAvatar.userData.net) return;
  walkAvatar.userData.net.visible = !!on && !(typeof benchOn === 'function' && benchOn());          // (both his hands are free on a bench)
}

function walkerHasNet() {
  return !!(walkMode && walkAvatar && walkAvatar.userData.net
            && walkAvatar.userData.net.visible);
}

// How far he can reach with it. A creature further than this is not caught —
// you walk up to it, which is the whole difference between a net and a click
// (P11: the body knows things the screen does not). 5 m since V4.01 (F318),
// the owner's figure: *"The catch a bug feature is too hard and it should work
// to catch whatever insect is nearest with say 5 meters."* It was 3 m.
const NET_REACH_M = 5.0;

// How far the LATCHED target may drift before it is genuinely gone. See
// netTarget: the ring and the click must not be two independent queries.
const NET_KEEP_M = 6.0;

// What a net is for: insects (V4.01, F318). It caught the nearest creature of
// any kind, so a chickadee in reach beat a bee, and nobody nets a bird.
const NET_KINDS = new Set(['bee', 'butterfly', 'moth', 'fly', 'beetle']);
function netCatches(o) {
  const info = o && o.userData && o.userData.critterInfo;
  return !!(info && info.name && o.visible && NET_KINDS.has(info.kind));
}

function walkerCanReach(worldPos) {
  if (!walkAvatar || !worldPos) return false;
  const dx = worldPos.x - walkAvatar.position.x;
  const dz = worldPos.z - walkAvatar.position.z;
  const dy = worldPos.y - (walkAvatar.position.y + 1.4);
  return dx * dx + dz * dz + dy * dy <= NET_REACH_M * NET_REACH_M;
}

// ── What the net would actually catch (V2.46c) ──────────────────────────────
//
//     *"Catching the bugs is impossible with the way it is set up, make it
//     easier. If I am within range of a bug and click while holding the net,
//     not clicking on the bug because it is tiny and too kind of too fast
//     moving honestly."*
//
// Correct, and the shipped design was indefensible once the sizes were right.
// V2.46 required a RAYCAST HIT on the creature — so catching a leafcutter bee
// meant landing the cursor on a 34 mm object moving at a metre a second on a
// wandering path. Making the creatures honestly small made that target four
// times smaller. Two fixes that had to arrive together.
//
// **You swing the net, you do not click the animal.** In reach + click = catch.
// That is also what a net IS: you sweep it through the air where the insect is,
// which is precisely why real people can catch insects they could never touch.
//
// Nearest wins outright rather than nearest-to-the-cursor: aiming is the thing
// that was impossible, so requiring even approximate aim brings the problem
// back in a milder form. If two creatures are in arm's reach, getting the other
// one is not a failure — that is a net.
function critterInReach() {
  const n = nearestInsect();
  return n && n.d <= NET_REACH_M ? n.o : null;
}
// The nearest insect out in the yard, at any distance, and how far it is from
// the walker's hand: what the net would catch, and what a miss points to.
function nearestInsect() {
  if (!walkAvatar || typeof wildlifeCritters === 'undefined') return null;
  let best = null, bestD = Infinity;
  for (const c of wildlifeCritters) {
    const o = c && c.obj;
    if (!netCatches(o)) continue;
    const dx = o.position.x - walkAvatar.position.x;
    const dz = o.position.z - walkAvatar.position.z;
    const dy = o.position.y - (walkAvatar.position.y + 1.4);
    const d2 = dx * dx + dz * dz + dy * dy;
    if (d2 < bestD) { bestD = d2; best = o; }
  }
  return best ? { o: best, d: Math.sqrt(bestD) } : null;
}

// What a swing that caught nothing says, in the 3D window (V4.01, F318): how
// far the insect clicked on is, or the nearest one and which way, or that none
// is out. *"Not catching anything feelings bad and like something is broken."*
// The miss went to the main window's status bar, behind this one.
function netMissText(aimed) {
  const info = aimed && aimed.userData && aimed.userData.critterInfo;
  if (info && info.name && !netCatches(aimed))
    return '🥅 The net is for insects: the <b>' + _esc(info.name) + '</b> goes free.';
  const n = info && info.name ? null : nearestInsect();
  const o = n ? n.o : aimed;
  if (!o || !walkAvatar) return '🥅 No insect is out in the yard just now.';
  const dx = o.position.x - walkAvatar.position.x, dz = o.position.z - walkAvatar.position.z;
  const d = n ? n.d : Math.hypot(dx, dz);
  const arrow = _ARROWS[((Math.round((Math.atan2(dx, -dz) - walkYaw) / (Math.PI / 4)) % 8) + 8) % 8];
  return '🥅 ' + (n ? 'Nothing within ' + NET_REACH_M + ' m. Nearest insect: ' : '')
    + '<b>' + _esc(o.userData.critterInfo.name) + '</b>, ' + Math.max(1, Math.round(d))
    + ' m ' + arrow + ': walk toward it until a ring appears round it, then swing.';
}

// A line in the 3D window for a few seconds, where the mode's hint is (V4.01,
// F318); then the hint comes back. In the fly view it is the HUD's message.
// Python's lines (a catch, a planting) arrive through window.permaSay.
let _sayTimer = 0;
function viewerSay(html, ms) {
  const h = document.getElementById('bee-hint');
  if (!h || !html) return;
  if (beeMode) { beeMsg = html; beeMsgUntil = performance.now() + (ms || 4500); updateBeeHud(); return; }
  h.style.display = 'block'; h.innerHTML = html;
  clearTimeout(_sayTimer);
  _sayTimer = setTimeout(() => {
    if (beeMode) return;
    if (walkMode) setWalkHintUI(true); else h.style.display = 'none';
  }, ms || 4500);
}
window.permaSay = function (text) { viewerSay(_esc(String(text || ''))); };

// ── Through a fence (V5.13, F445) ───────────────────────────────────────────
//
// A yard in town is fenced all round its back, and a fence on the map has no gate: nobody is asked where
// theirs is. So the half of the yard where most of the planting is could not be walked into at all (a use test
// of four Edmonton lots). No gate is drawn, for nobody said where it is; but whoever goes on walking at a fence
// is through it in the time it takes to open one. A wall and a hedge stop him as before.
const FENCE_OPENS_S = 0.6;
let _fenceFor = 0, _fenceTold = false;
// How far (x, z) is from the middle of a run of fence, and the way to it.
function _toFence(o, x, z) {
  const [ax, az, bx, bz] = o.seg, ex = bx - ax, ez = bz - az;
  const t = Math.max(0, Math.min(1, ((x - ax) * ex + (z - az) * ez) / (ex * ex + ez * ez || 1)));
  const dx = ax + ex * t - x, dz = az + ez * t - z, d = Math.hypot(dx, dz) || 1e-6;
  return { d, x: dx / d, z: dz / d };
}
// From walkStep, once he has been held off all that stops him. `way`: where he is walking, a unit vector, or null.
function fenceStep(way, dt) {
  const p = walkAvatar.position, at = [];
  for (const o of walkObstacles) {
    if (!o.fence) continue;
    const to = _toFence(o, p.x, p.z), clear = o.r + _WALKER_R;
    if (o.open) { if (to.d >= clear) o.open = false; continue; }          // he is past it: it shuts behind him
    if (way && to.d < clear + 0.03 && way.x * to.x + way.z * to.z > 0.6) at.push(o);
  }
  if (!at.length) { _fenceFor = 0; return; }
  if (!_fenceFor && !_fenceTold) viewerSay('🚪 Keep walking: you go through the fence, as by a gate.', 2500);
  _fenceFor += dt;
  if (_fenceFor < FENCE_OPENS_S) return;
  for (const o of at) o.open = true;
  _fenceFor = 0; _fenceTold = true;
}

// ── The one the ring is on, not "whatever is in reach right now" ────────────
//
//     *"I caught a bird once but often the circle shows up and I click to swing
//     but I don't catch anything."*
//
// Exactly the symptom of a race, and it was one. `updateReachRing` asked
// `critterInReach()` every frame and the click asked it AGAIN — two independent
// queries about a creature moving at a metre or two a second. Between the frame
// that drew the ring and the pointerup a few hundred milliseconds later, the
// animal could be a few centimetres past 2.4 m, and the click would report
// "nothing in reach" about the very creature the user was looking at a ring
// around.
//
// So the ring LATCHES its target and the click takes that one. The grace radius
// is deliberately wider than the reach: once you have committed to a swing, an
// animal drifting out of arm's length mid-swing is caught, which is both fairer
// and closer to what a net does.
function netTarget() {
  if (_reachOn && _reachOn.parent && walkAvatar) {
    const dx = _reachOn.position.x - walkAvatar.position.x;
    const dz = _reachOn.position.z - walkAvatar.position.z;
    const dy = _reachOn.position.y - (walkAvatar.position.y + 1.4);
    if (dx * dx + dz * dz + dy * dy <= NET_KEEP_M * NET_KEEP_M) return _reachOn;
  }
  return critterInReach();
}

// ── "That one." ─────────────────────────────────────────────────────────────
//
// The other half of "impossible": with no feedback, you cannot tell whether
// you are close enough, so a click that does nothing is indistinguishable from
// a broken button. A ring follows whatever `critterInReach` currently returns,
// so the answer to *"can I catch that?"* is on screen before you try — and it
// doubles as the thing that teaches the reach exists at all.
let _reachRing = null, _reachOn = null;

function _ensureReachRing() {
  if (_reachRing) return _reachRing;
  const g = new THREE.RingGeometry(0.10, 0.13, 24).rotateX(-Math.PI / 2);
  const m = new THREE.MeshBasicMaterial({
    color: 0xffe082, transparent: true, opacity: 0.9,
    depthTest: false, side: THREE.DoubleSide });
  _reachRing = new THREE.Mesh(g, m);
  _reachRing.renderOrder = 998;
  _reachRing.visible = false;
  scene.add(_reachRing);
  return _reachRing;
}

// Called every frame from walkStep. Cheap: one pass over a list that is at most
// a couple of dozen long.
function updateReachRing() {
  const want = walkerHasNet() ? critterInReach() : null;
  _reachOn = want;
  if (!want) { if (_reachRing) _reachRing.visible = false; return; }
  const ring = _ensureReachRing();
  ring.visible = true;
  // Sit it just under the creature and scale it to the creature, so it frames
  // a bee without swallowing a bird.
  const size = (typeof drawnSizeOf === 'function') ? drawnSizeOf(want) : 0;
  const r = Math.max(1, (size || 0.05) * 9);
  ring.scale.setScalar(r);
  ring.position.set(want.position.x, want.position.y - (size || 0.03) * 1.2,
                    want.position.z);
  // A slow pulse — a static ring on a moving animal reads as scene furniture.
  const k = 1 + 0.10 * Math.sin(performance.now() * 0.006);
  ring.scale.multiplyScalar(k);
}

function hideReachRing() {
  if (_reachRing) _reachRing.visible = false;
  _reachOn = null;
}

// One swing of the arm the net is on. Additive: `walkStep` writes the walk
// cycle into that pivot every frame, so the swing rides on top of it rather
// than fighting it (which is what a direct rotation write would do).
function swingNet(ms) {
  if (!walkAvatar) return;
  const dur = ms || 460;
  const t0 = performance.now();
  const tick = () => {
    const k = Math.min(1, (performance.now() - t0) / dur);
    // Up and over: a quick cock backwards, then the sweep through.
    walkAvatar.userData.netSwing =
      k < 0.3 ? -1.1 * (k / 0.3) : -1.1 + 2.3 * ((k - 0.3) / 0.7);
    if (k < 1) requestAnimationFrame(tick);
    else walkAvatar.userData.netSwing = 0;
  };
  tick();
}

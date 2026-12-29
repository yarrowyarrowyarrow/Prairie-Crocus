// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// ── A bench to sit on (V4.98, F406) ─────────────────────────────────────────
// Design principle P11 — see docs/DESIGN_PHILOSOPHY.md: a garden is made to be
// sat in, and what it is from its bench, 1.2 m up, cannot be read off a plan.
//
// The owner, 26 December 2026: "being able to sit on a bench and see that point of
// view would be cool." A click on a bench, or E beside one, and he goes to it,
// turns round and sits down; and the view goes round behind him and into his own
// eyes. There the right button looks about, the wheel goes out of him and in again,
// and any key that walks gets him up. Whatever the sliders do goes on: a season can
// be sat through. Clicked in Look, a bench opens the Walk door (bridge.walkAsked)
// and he is sitting on it.
//
// There is no button and no setting for it (the owner, V4.16: "less options"): the
// pointer over a bench says what a click does, and so does Walk's hint.
//
// WHERE THINGS ARE. He is the walker's group (`walkAvatar`), and it stays where he
// stands before he sits down, `stand` in front of the middle of the bench, with his back to
// it: his movements carry him back onto the seat and out of it again (20b-gardener.js).
// A bench is drawn by 02e-furniture.js, its front toward its own +z.
//
// walkStep (08-modes.js) asks benchStep first, every frame; while he only walks to a bench
// it is still walkStep that takes him there, by benchWay.

const BENCH = {
  stand: 0.40,             // m from the bench's middle line to where he stands: as near as he can come (08-modes.js, _WALKER_R and `wall`)
  wall: 0.05,              // m to each side of that line that he cannot walk through
  end: 0.38,               // m he sits from the bench's end, at the least: clear of its arm
  near: 1.7,               // m from a bench within which E sits down
  far: 14,                 // m: he walks to one so near, and is sitting on any other
  stuck: 0.8,              // s without coming nearer, until he is there all the same
  turn: 1.45, down: 1.3, up: 1.45,          // how much quicker than he was recorded
  into: 0.3,               // of sitting down, until the view begins to go to him
  side: 2.3, above: 1.15, below: 1.2,       // rad he can look to each side of straight ahead, up and down
  eyes: 2.0, out: 0.9, fly: 1.1,            // s the view takes: into his eyes, out of him, and for a bench far off that much more
  rest: 7,                 // s he sits until he crosses his ankles, when he is looked at
};
const _bn = {
  on: null,                // the bench he goes to, sits on or gets up from
  phase: '',               // 'go', 'turn', 'down', 'sit', 'up'
  at: 0,                   // s of it gone by
  along: 0, way: [],       // where on the bench; and the points he goes by
  least: 0, slow: 0,       // the nearest he has come to the next of them, and for how long he has come no nearer
  from: 0, by: 0,          // the heading a turn began at, and how far it goes
  view: null, dist: 0,     // the view's move that is going on; how far out of him it is
  out: false,              // he is looked at, not looked out of
  held: new Set(),         // the keys that were down when he was sent there
  asked: null, took: null, said: false,
  of: null, all: [],       // the benches of this scene
};

// ── the benches ─────────────────────────────────────────────────────────────
function benches() {
  const sc = lastSceneObj;
  if (_bn.of === sc) return _bn.all;
  _bn.of = sc;
  _bn.all = ((sc && sc.structures) || []).filter((s) => s && s.struct_id === 'bench').map((s) => {
    const turn = s.bearing_deg == null ? 0 : (90 - s.bearing_deg) * Math.PI / 180, F = FURNITURE.bench;
    return { x: s.x, z: -s.y, y: terrainHeightAt(s.x, s.y, lastTerrain), turn: turn,
             front: [Math.sin(turn), Math.cos(turn)], side: [Math.cos(turn), -Math.sin(turn)],       // [x, z] of its front, and of its own +x
             long: Math.max(0.8, s.size_m || F.size_m), deep: Math.max(0.4, s.width_m || F.width_m), high: F.height_m };
  }).concat(sc && typeof shelterSeats === 'function' ? shelterSeats(sc) : []);          // (and a cabana's own: 02y-shelter.js)
  return _bn.all;
}
// What he cannot walk through, for buildWalkObstacles.
function benchWalls() {
  return benches().map((b) => ({ r: BENCH.wall, seg: [b.x - b.side[0] * b.long / 2, b.z - b.side[1] * b.long / 2, b.x + b.side[0] * b.long / 2, b.z + b.side[1] * b.long / 2] }));
}
// The point `along` it and `ahead` of its middle line.
function _bnPoint(b, along, ahead) { return [b.x + b.side[0] * along + b.front[0] * ahead, b.z + b.side[1] * along + b.front[1] * ahead]; }
function _bnAlong(b, v) { const most = Math.max(0, b.long / 2 - BENCH.end); return Math.max(-most, Math.min(most, v)); }
// The heading of somebody who sits on it: a bearing, as walkFacing is (walkerTurn, 08-modes.js).
function _bnHeading(b) { return Math.PI - b.turn; }
function _bnWrap(a) { return a - 2 * Math.PI * Math.round(a / (2 * Math.PI)); }

// ── under the pointer ───────────────────────────────────────────────────────
// Where the pointer's own ray meets a bench: {b, along, d}, the nearest; null where none, or behind a building.
function benchAt(clientX, clientY) {
  const all = benches();
  if (!all.length) return null;
  const rect = renderer.domElement.getBoundingClientRect();
  _ptr.x = ((clientX - rect.left) / rect.width) * 2 - 1;
  _ptr.y = -((clientY - rect.top) / rect.height) * 2 + 1;
  _ray.setFromCamera(_ptr, camera);
  const o = _ray.ray.origin, r = _ray.ray.direction;
  let best = null;
  for (const b of all) {
    const dx = o.x - b.x, dz = o.z - b.z;                                 // the ray, as the bench has it
    const from = [dx * b.side[0] + dz * b.side[1], o.y - b.y, dx * b.front[0] + dz * b.front[1]];
    const way = [r.x * b.side[0] + r.z * b.side[1], r.y, r.x * b.front[0] + r.z * b.front[1]];
    const lo = [-b.long / 2, 0, -b.deep / 2 - 0.04], hi = [b.long / 2, b.high, b.deep / 2];
    let a = 0, z = Infinity;
    for (let i = 0; i < 3; i++) {
      const p = (lo[i] - from[i]) / (way[i] || 1e-12), q = (hi[i] - from[i]) / (way[i] || 1e-12);
      a = Math.max(a, Math.min(p, q)); z = Math.min(z, Math.max(p, q));
    }
    if (b.room && way[2] > 0) continue;                                   // (from behind it is a wall)
    if (a <= z && (!best || a < best.d)) best = { b: b, d: a, along: from[0] + way[0] * a };
  }
  return best && !_bnHidden(o, r, best.d) ? best : null;
}
// Does a building stand between? (flySolids, 08-modes.js: as the flyer meets it.)
function _bnHidden(o, r, d) {
  const solid = typeof flySolids === 'function' ? flySolids() : [];
  if (!solid.length) return false;
  for (let s = 0.25; s < d; s += 0.25) {
    const x = o.x + r.x * s, y = -(o.z + r.z * s), h = o.y + r.y * s;
    if (solid.some((b) => h < b.top && ringNearest(b.ring, x, y).inside && h < roofAt(b, x, y))) return true;
  }
  return false;
}
// The bench a click here would be about, `hit` being what scenePick (01-core.js) finds there: a plant or an animal in front of it goes
// first, and one that is only near the pointer does not. Null while something else has the button (a trowel, the flight, a Flyover).
function benchUnder(clientX, clientY, hit) {
  if (beeMode || cinematic || window.__permaEditMode || (hit && hit.exact && hit.type === 'fauna')) return null;
  const at = benchAt(clientX, clientY);
  if (!at || (hit && hit.exact && hit.d < at.d) || (_bn.on === at.b && _bn.phase === 'sit')) return null;
  return at;
}
function benchWords() { return '🪑 <b>Bench</b><br><span style="opacity:.75">Click to sit down and look out from it</span>'; }
// From 10-inspect.js, before it opens a card. True when the click was about a bench.
function benchClick(e, hit) {
  const at = benchUnder(e.clientX, e.clientY, hit);
  if (!at) return false;
  _bn.took = e;
  if (walkMode) { benchGo(at.b, at.along); return true; }
  _bn.asked = { b: at.b, along: at.along, till: performance.now() + 6000 };
  if (typeof _bridge !== 'undefined' && _bridge && _bridge.walkAsked) _bridge.walkAsked();
  else window.permaSetWalkMode(true);
  return true;
}
function benchTook(e) { return !!e && _bn.took === e; }

// ── to it, and from it ──────────────────────────────────────────────────────
function benchOn() { return !!_bn.on; }
function benchSits() { return _bn.phase === 'sit'; }

function benchGo(b, along) {
  if (_bn.on === b && (_bn.phase === 'turn' || _bn.phase === 'down')) { _bnSeated(); return; }            // (a second click: at once, then)
  if (_bn.on && _bn.phase !== 'go') return;
  along = _bnAlong(b, along);
  const p = walkAvatar.position, dx = p.x - b.x, dz = p.z - b.z, to = _bnPoint(b, along, BENCH.stand);
  if (Math.hypot(to[0] - p.x, to[1] - p.z) > BENCH.far) { benchTake(b, along); return; }
  const mine = dx * b.side[0] + dz * b.side[1], ahead = dx * b.front[0] + dz * b.front[1];
  _bn.on = b; _bn.along = along; _bn.way = [to]; _bn.phase = 'go'; _bn.at = 0; _bn.least = Infinity; _bn.slow = 0; _bn.out = true; _bn.held = new Set(walkKeys);
  if (b.room) _bn.way.unshift(...shelterWay(b, mine, ahead, along).map(([on, off]) => _bnPoint(b, on, off)));    // (02y-shelter.js: in by its open side)
  else if (ahead < 0.35) _bn.way.unshift(_bnPoint(b, (mine < 0 ? -1 : 1) * (b.long / 2 + 0.5), 0.3));           // from behind it, round its nearer end
}
// He is sitting on it already: from Look, or one that is far off. The view goes there from wherever it is.
function benchTake(b, along) {
  _bn.on = b; _bn.along = _bnAlong(b, along); _bn.way = []; _bn.held = new Set(walkKeys);
  _bnSeated();
  _bnLook(false, BENCH.eyes + BENCH.fly * Math.min(1, camera.position.distanceTo(walkAvatar.position) / 20));
}
function _bnPlace() {
  const b = _bn.on, [x, z] = _bnPoint(b, _bn.along, BENCH.stand);
  walkAvatar.position.set(x, b.y, z);
  walkFacing = _bnHeading(b);
  walkAvatar.rotation.y = walkerTurn(walkFacing);
}
function _bnSeated() {
  _bnPlace();
  _bnPhase('sit');
  const man = walkAvatar.userData.man;
  if (man) { man.at.sit = 0; manStep(man, { sit: 1 }, 1); }
  if (_bn.out || !_bn.view) _bnLook(false, BENCH.eyes);
}
function _bnPhase(name) {
  _bn.phase = name; _bn.at = 0;
  if (typeof setWalkerNet === 'function') setWalkerNet(name === '' && window.__permaEditVerb === 'net');        // both his hands are free on a bench
  if (name === 'sit' || name === 'up' || name === '') { clearTimeout(_sayTimer); setWalkHintUI(walkMode); }
}
function benchUp() {
  if (!_bn.on || _bn.phase === 'up') return;
  if (_bn.phase === 'go' || _bn.phase === 'turn') { _bn.on = null; _bnPhase(''); return; }
  const man = walkAvatar.userData.man, down = _bn.phase === 'down' && man ? Math.min(1, _bn.at * BENCH.down / man.long.sitdown) : 1;
  _bnPhase('up');
  if (_bn.on.room) walkYaw = _bnHeading(_bn.on);                                   // (he goes out, and not into the wall)
  if (man) _bn.at = (1 - down) * man.long.standup / BENCH.up;                      // (he had not sat down yet: from as far as he was)
  _bnLook(true, BENCH.out + 0.4);
}
// Whatever he was at, he is not any more: the door is left, or he is put somewhere else.
function benchLeave() {
  const was = _bn.on;
  _bn.on = _bn.view = null; _bn.phase = ''; _bn.way = []; _bn.out = false; _bn.said = false;
  if (!walkAvatar) return;
  _bnHead(true);
  if (!was) return;
  _setCameraRange(_ORBIT_NEAR, _ORBIT_FAR);
  const man = walkAvatar.userData.man;
  if (man) { man.stood = 0; manStep(man, { stand: 1 }, 1); }
  if (!walkMode) return;
  setWalkerNet(window.__permaEditVerb === 'net');
  setWalkHintUI(true);
}
// The Walk door has just been opened (enterWalkMode): for a bench that was clicked in Look?
function benchEnter() {
  const a = _bn.asked;
  _bn.asked = null;
  const b = a && performance.now() < a.till && _bnSame(a.b);
  if (b) benchTake(b, a.along);
}

// ── a frame ─────────────────────────────────────────────────────────────────
// Is he walked by a key? Not by one that was held already when he was sent to the bench, until it has been let go.
const _BENCH_WALKS = ['KeyW', 'KeyA', 'KeyS', 'KeyD', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight'];
function _bnKeys() {
  for (const c of _bn.held) if (!walkKeys.has(c)) _bn.held.delete(c);
  return _BENCH_WALKS.some((c) => walkKeys.has(c) && !_bn.held.has(c));
}

// The way he is to go this frame, on his way to a bench: {x, z, left}, a direction and how many metres of it; null when a person walks him.
// What is round and in the way, the fire pit in a ring of benches, he goes past on the side he is nearer to.
function benchWay() {
  if (_bn.phase !== 'go') return null;
  const p = walkAvatar.position, [x, z] = _bn.way[0], d = Math.hypot(x - p.x, z - p.z) || 1e-6;
  let ux = (x - p.x) / d, uz = (z - p.z) / d, by = null, soon = Infinity;
  for (const o of walkObstacles) {
    if (o.x == null) continue;
    const ox = o.x - p.x, oz = o.z - p.z, on = ox * ux + oz * uz, off = oz * ux - ox * uz, r = o.r + _WALKER_R + 0.12;       // (`off`: to his right)
    if (on > 0 && on < Math.min(d, r + 1.5) && Math.abs(off) < r && on < soon) { soon = on; by = [ox + uz * (off < 0 ? -r : r), oz - ux * (off < 0 ? -r : r)]; }
  }
  if (by) { const l = Math.hypot(by[0], by[1]) || 1e-6; ux = by[0] / l; uz = by[1] / l; }
  return { x: ux, z: uz, left: d };
}
// From walkStep, before anything of its own. True when this frame of him, and of the view, is done.
function benchStep(t, dt) {
  if (_bn.on && !benches().includes(_bn.on)) _bnAgain();
  if (!_bn.on) { _bnSay(); return false; }
  const b = _bn.on, man = walkAvatar.userData.man;
  if (_bn.phase === 'go') {
    if (_bnKeys()) { benchUp(); return false; }
    const w = benchWay();
    if (w.left < _bn.least - 0.12) { _bn.least = w.left; _bn.slow = 0; } else _bn.slow += dt;
    if (w.left < 0.05 && _bn.way.length > 1) { _bn.way.shift(); _bn.least = Infinity; _bn.slow = 0; return false; }
    if (w.left >= 0.05 && _bn.slow < BENCH.stuck) return false;                    // walkStep takes him on
    if (w.left > 0.6 || _bn.way.length > 1) { benchTake(b, _bn.along); return benchStep(t, dt); }          // no way there on foot: he is there, then
    _bn.from = walkFacing; _bn.by = _bnWrap(_bnHeading(b) - walkFacing);
    _bnLook(true, 1.0);                                                            // (the view is this chunk's from here on)
    _bnPhase(Math.abs(_bn.by) > 0.35 ? 'turn' : 'down');
  }
  if ((_bn.phase === 'turn' || _bn.phase === 'down' || _bn.phase === 'sit') && _bnKeys()) { benchUp(); if (!_bn.on) return false; }
  _bn.at += dt;
  const p = walkAvatar.position, [x, z] = _bnPoint(b, _bn.along, BENCH.stand), k = 1 - Math.exp(-6 * dt);
  p.x += (x - p.x) * k; p.z += (z - p.z) * k;
  const wants = {};
  if (_bn.phase === 'turn') {
    // Half a turn, as it was recorded, or as much of it as he needs; to his right when the heading grows.
    const name = _bn.by > 0 ? 'right' : 'left', long = man ? man.long[name] : 2.4;
    const s = Math.min(1, _bn.at * BENCH.turn / (long * (0.45 + 0.55 * Math.abs(_bn.by) / Math.PI)));
    const turns = man ? man.turns[name] : [0, 1], i = s * (turns.length - 1), j = Math.min(turns.length - 2, Math.floor(i));
    walkFacing = _bn.from + _bn.by * (turns[j] + (turns[j + 1] - turns[j]) * (i - j));
    p.y = groundAt(p.x, p.z);
    if (man) man.at[name] = s * long;
    wants[name] = 1;
    if (s >= 1) _bnPhase('down');
  } else {
    walkFacing += _bnWrap(_bnHeading(b) - walkFacing) * k;
    const long = man ? man.long[_bn.phase === 'up' ? 'standup' : 'sitdown'] : 2.8;
    if (_bn.phase === 'down') {
      const s = Math.min(1, _bn.at * BENCH.down / long);
      p.y = groundAt(p.x, p.z) + (b.y - groundAt(p.x, p.z)) * s;
      if (man) man.at.sitdown = s * long;
      wants.sitdown = 1;
      if (s > BENCH.into && _bn.out) _bnLook(false, BENCH.eyes);
      if (s >= 1) { if (man) man.at.sit = 0; _bnPhase('sit'); }
    } else if (_bn.phase === 'sit') {
      p.y = b.y;
      if (man) { manOn(man, 'sit', dt); manOn(man, 'rest', dt); }
      // Looked at from outside he makes himself comfortable; what he looks out of himself with is kept still.
      wants[_bn.out && _bn.at > BENCH.rest ? 'rest' : 'sit'] = 1;
      if (!_bn.out) _bn.at = Math.min(_bn.at, BENCH.rest - 2);
    } else if (_bn.phase === 'up') {
      const s = Math.min(1, _bn.at * BENCH.up / long);
      p.y = b.y + (groundAt(p.x, p.z) - b.y) * s;
      if (man) man.at.standup = s * long;
      wants.standup = 1;
      if (s >= 1 || (s > 0.86 && _bnKeys())) { _bn.on = null; _bn.along = 0; _bnPhase(''); if (man) man.stood = 0; }
    }
  }
  walkAvatar.rotation.y = walkerTurn(walkFacing);
  if (man) { manHolds(walkAvatar, man, dt); manStep(man, wants, dt, _bn.phase === 'sit' ? 3 : 12); }
  if (typeof hideReachRing === 'function') hideReachRing();
  _bnView(dt);
  _walkAim.copy(_bnE).sub(walkAvatar.position);                                    // what walkStep's own camera goes on from
  return true;
}
// The bench of the scene that stands which `was` is, in one that stood before.
function _bnSame(was) { return benches().find((b) => Math.hypot(b.x - was.x, b.z - was.z) < 0.02 && Math.abs(_bnWrap(b.turn - was.turn)) < 0.02) || null; }
// Another scene: the same bench in it, or he is on his feet.
function _bnAgain() {
  const same = _bnSame(_bn.on);
  if (same) _bn.on = same; else { const p = walkAvatar.position.clone(); benchLeave(); walkAvatar.position.copy(p); }
}

// ── the view ────────────────────────────────────────────────────────────────
// It is always so far out of him (`dist`), behind him along the way it looks (walkYaw, walkPitch: as walkStep's own), and
// at nought it is his own eyes. A move of it goes from wherever the camera is to where those say, so whoever looks about
// meanwhile only moves the end of it.
const _bnV = new THREE.Vector3(), _bnE = new THREE.Vector3(), _bnH = new THREE.Vector3(), _bnQ = new THREE.Quaternion(), _bnM = new THREE.Matrix4();
const _bnUp = new THREE.Vector3(0, 1, 0), _bnNo = new THREE.Quaternion();
const _bnSoft = (v) => v * v * v * (v * (6 * v - 15) + 10);
// From what it looks at back to where it is, for a heading and how far down it looks.
function _bnBack(yaw, pitch, out) { const c = Math.cos(pitch); return out.set(-Math.sin(yaw) * c, Math.sin(pitch), Math.cos(yaw) * c); }
// The middle of his eyes when he looks that way: they go round with his head, on the top of his neck.
function _bnEyes(yaw, pitch, out) {
  const man = walkAvatar.userData.man, head = man && man.bones.Head;
  if (head && manEyes(man, out)) {
    _bnH.setFromMatrixPosition(head.matrixWorld);
    const up = out.y - _bnH.y, on = Math.hypot(out.x - _bnH.x, out.z - _bnH.z), c = Math.cos(pitch), s = Math.sin(pitch), go = on * c + up * s;
    return out.set(_bnH.x + Math.sin(yaw) * go, _bnH.y + up * c - on * s, _bnH.z - Math.cos(yaw) * go);
  }
  const p = walkAvatar.position, up = _bn.phase === 'sit' ? 1.22 : 1.62, on = _bn.phase === 'sit' ? -0.36 : 0.1;                  // he has not come: where they would be
  return out.set(p.x + Math.sin(walkFacing) * on, p.y + up, p.z - Math.cos(walkFacing) * on);
}
// The view goes out of him, or into his eyes, in `s` seconds.
function _bnLook(out, s) {
  const b = _bn.on, ahead = _bnHeading(b);
  _bn.out = out;
  if (out) { _walkDist = Math.max(2.6, _walkDist); walkPitch = Math.max(0.16, Math.min(1.0, walkPitch)); }
  else { walkYaw = ahead; walkPitch = 0.05; }
  _bnEyes(walkYaw, walkPitch, _bnE);
  const back = _bnV.copy(camera.position).sub(_bnE), d = Math.max(1e-4, back.length());
  const near = d < 0.15, pitch = near ? walkPitch : Math.asin(Math.max(-1, Math.min(1, back.y / d))), yaw = near ? walkYaw : Math.atan2(-back.x, back.z);
  // How the camera looks now, over how it would from there if it looked at him.
  _bnM.lookAt(_bnBack(yaw, pitch, _bnH), _bnE.set(0, 0, 0), _bnUp);
  _bnQ.setFromRotationMatrix(_bnM);
  _bn.view = { s: Math.max(0.05, s), at: 0, yaw: walkYaw - _bnWrap(walkYaw - yaw), pitch: pitch, dist: near ? 0 : d, off: camera.quaternion.clone().multiply(_bnQ.invert()) };
  _bn.dist = near ? 0 : d;
  if (typeof stayLively === 'function') stayLively(1000 * s);
}
function _bnView(dt) {
  const v = _bn.view, want = _bn.out ? _walkDist : 0;
  let yaw = walkYaw, pitch = walkPitch, off = null;
  if (v) {
    v.at += dt;
    const k = Math.min(1, v.at / v.s), e = _bnSoft(k);
    yaw = v.yaw + (walkYaw - v.yaw) * e; pitch = v.pitch + (walkPitch - v.pitch) * e;
    _bn.dist = v.dist + (want - v.dist) * e;
    off = _bnNo.identity().slerp(v.off, 1 - _bnSoft(Math.min(1, k * 1.6)));
    if (k >= 1) _bn.view = null;
  } else _bn.dist += (want - _bn.dist) * (1 - Math.exp(-8 * dt));
  if (_bn.dist < 0.004) _bn.dist = 0;
  const back = _bnBack(yaw, pitch, _bnV);
  _bnEyes(yaw, pitch, _bnE);
  _bnE.y += 0.1 * Math.min(1, _bn.dist / 1.5);                          // (from outside, a little over his head)
  const far = typeof shelterClear === 'function' ? shelterClear(_bnE, back, _bn.dist) : _bn.dist;
  camera.position.copy(_bnE).addScaledVector(back, far);
  if (far > 0.6) camera.position.y = Math.max(camera.position.y, groundAt(camera.position.x, camera.position.z) + 0.3);
  _bnM.lookAt(camera.position, _bnH.copy(camera.position).sub(back), _bnUp);
  camera.quaternion.setFromRotationMatrix(_bnM);
  if (off) camera.quaternion.premultiply(off);
  const mine = far < 0.42, near = mine ? 0.045 : _ORBIT_NEAR;       // his own head is not in the way of his eyes
  _bnHead(!mine);
  if (camera.near !== near) _setCameraRange(near, _ORBIT_FAR);
}
// His head is drawn, or only throws its shadow, hat and all (CASTS_ONLY, 01-core.js).
function _bnHead(seen) {
  const man = walkAvatar.userData.man;
  if (man && man.head) man.head.layers.set(seen ? 0 : CASTS_ONLY);
}

// ── the hand on the mouse and the keys (08-modes.js asks) ───────────────────
// The right button, from his eyes: he looks where it is dragged to, as in the flight. True when that was it.
function benchDrag(dx, dy) {
  if (!_bn.on || _bn.out) return false;
  const ahead = _bnHeading(_bn.on);
  walkYaw = ahead + Math.max(-BENCH.side, Math.min(BENCH.side, walkYaw + dx * 0.004 - ahead));
  walkPitch = Math.max(-BENCH.above, Math.min(BENCH.below, walkPitch + dy * 0.004));
  return true;
}
// The wheel: out of him, and into his eyes again from as near as it goes.
function benchWheel(deltaY) {
  if (_bn.phase !== 'sit' && _bn.phase !== 'down') return false;
  if (!_bn.out) {
    if (deltaY > 0 && !_bn.view) { _walkDist = 2.6; if (_bn.on.room) walkYaw = _bnHeading(_bn.on) + Math.PI; _bnLook(true, BENCH.out); setWalkHintUI(true); }       // (with a wall behind him he is seen from in front)
    return true;
  }
  if (deltaY < 0 && _walkDist <= _WALK_DIST_MIN + 0.05) { _bnLook(false, BENCH.out + 0.3); setWalkHintUI(true); return true; }
  return false;
}
function _bnNearest() {
  const p = walkAvatar.position;
  let best = null;
  for (const b of benches()) {
    const dx = p.x - b.x, dz = p.z - b.z, along = _bnAlong(b, dx * b.side[0] + dz * b.side[1]), [x, z] = _bnPoint(b, along, 0.2), d = Math.hypot(p.x - x, p.z - z);
    if (b.room && shelterWay(b, dx * b.side[0] + dz * b.side[1], dx * b.front[0] + dz * b.front[1], along).length > 1) continue;                    // (a wall between)
    if (d < BENCH.near && (!best || d < best.d)) best = { b: b, along: along, d: d };
  }
  return best;
}
addEventListener('keydown', (e) => {
  if (!walkMode || !walkAvatar || e.code !== 'KeyE' || e.repeat || e.ctrlKey || e.metaKey || e.altKey) return;
  if (typeof _typingIn === 'function' && _typingIn(e.target)) return;
  if (_bn.on) { if (_bn.phase !== 'up') benchUp(); return; }
  const at = _bnNearest();
  if (at) benchGo(at.b, at.along);
});
// Beside a bench for the first time since the door was opened: what can be done there.
function _bnSay() {
  if (_bn.said || !walkMode || window.__permaEditMode || !_bnNearest()) return;
  _bn.said = true;
  if (typeof viewerSay === 'function') viewerSay('🪑 Press <b>E</b>, or click the bench, to sit down.', 5000);
}
// Walk's hint while he sits, and what it says of benches when he does not.
function benchHint() {
  if (_bn.phase !== 'sit') return '';
  return _bn.out
    ? '🪑 <b>On the bench</b> — right-drag to go round him · scroll in to look out of his eyes · <b>W A S D</b> or <b>E</b> to get up · <b>Esc</b>&nbsp;back&nbsp;to&nbsp;Look'
    : '🪑 <b>On the bench</b> — right-drag to look around · scroll out to see him sit · <b>W A S D</b> or <b>E</b> to get up · <b>Esc</b>&nbsp;back&nbsp;to&nbsp;Look';
}
function benchHintWalking() { return benches().length ? '<b>click a bench</b> to sit on it · ' : ''; }

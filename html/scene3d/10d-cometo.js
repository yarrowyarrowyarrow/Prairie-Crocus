// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC script by
// the bootstrap in scene3d.html (the list is scene3d/chunks.js); it shares the
// global scope with its siblings, so load ORDER is dependency order. Do not add
// ES `import`/`export` here.
//
// ── Coming to an animal, and staying with it (V5.30, F568) ──────────────────
//
// The picture follows the animal whose card is open (V4.10; 10c-rounds.js says which that
// is and when it lets go). It did so from wherever the person stood, and the window opens
// at the street, where a bee is three dots tall: fifty turns of the wheel stood between its
// name in the list and seeing what it is. So:
//
//   * **One chosen by its NAME is come near to** (comeToIt: the rows of a list or a card),
//     until it is a ninth of the picture's height long. One clicked in the picture is
//     followed from where the person stands, as before: they were looking at it.
//   * **From a side that nothing stands before** (lookFrom): the person's own if that is
//     open, and one that its flower faces; not through a crown, a fence or a house.
//   * **Nor through the leaf beside it**, and which side that is only the picture knows: a
//     crown's leaves are painted on cards, and the wind has all of them over. A bee on a low
//     flower of a full bed was behind leaves half the time. So before the eye goes anywhere
//     the place is looked at from there, in pictures 24 dots wide, two after a frame
//     (stepLooks), and the best side it may be seen from is the one that is gone to
//     (comeChosen). Once a second it is looked at from where the eye is as well, for leaves
//     are drawn whole only when the eye is near, and the animal turns up on another flower.
//   * **Where it settles next the eye goes round to the open side of that**, until the person
//     takes the camera (the right button, the wheel). From then on angle and distance are theirs.
//   * **The wheel goes to the animal** (29-camera.js). It went to what the pointer was on,
//     which beside a bee is the ground behind it, and the following then carried the eye as
//     far away from the bee as that was.
//   * **From close by it is as large as it is** (V5.31, 07-wildlife.js), so the eye comes to a
//     hand's breadth of a bee, and draws back while she flies to the next plant, or she would be
//     out of the picture before it had turned.
//   * **A view that is asked for lets go of it** (moveCamera): the eye was drawn back to it.
//   * **With one that never sits, a bat on its round, it goes along** (V5.49, comeAlong): on the outside of the round and a
//     little lower, so its tree is behind it and never before it, and it turns as the round does and not by jerks.

const COMES = {
  s: 0.9, turns: 0.9,                    // seconds to come to it; and to go round where it sits next, so many more for each radian
  share: 1 / 9, least: 0.1,              // of the picture's height, how long it is then; and no nearer than this, m
  off: 0.33, back: 2.5,                  // m: from no nearer than this the eye goes along with one that flies; and 1/s, how fast it draws back
  ease: 3, leash: 0.15,                  // 1/s: how fast the eye catches up. Twice as fast when it is this share of the distance out of the middle, and so on
  jump: 3,                               // m: a longer step than this is no flight (TRAIL_JUMP_M), and it is come to anew
  hid: 4, worth: 0.5,                    // what it costs to be hidden, beside what a turn does (comeSides); and how much better another side has to be, once the eye is there
  whole: 0.85, open: 0.6, looks: 1,      // so much of it to be seen is all there is (its feet are in the flower); so much is enough to stay; and s between two looks whether it is
  faces: (k) => 3 * Math.max(0, 0.45 - k),       // what it costs that the flower faces away: `k`, the cosine between the way it faces and the way to the eye
  // A bird on its perch: all of it can be seen, from where nothing is before it, and the best from its side and a little from in front.
  bird: { whole: 1, open: 0.8, hid: 8, faces: (k) => 1.2 * Math.abs(k - 0.4) },
  with: 2, wait: 0.8, most: 3,           // m: nearer than this the eye is with it; s: no longer than this for the pictures; and no more turns than this about one place
  dots: 24, atonce: 2,                   // how wide a picture is, and how many are taken after a frame
  along: { up: -0.32, share: 1 / 5, ease: 1.8, asks: 0.4, sides: [0, 0.5, -0.5, 1, -1, 1.6, -1.6], turn: 0.5 },        // a bat's: how high over it, rad; how wide it is, of the picture's height (one sees it from its side); 1/s, how fast it turns with the round; s between two thoughts of what stands there; the sides it may go along on, and what a radian away from the outside costs
};
// Which sides are tried: so high over the place, and so far round from the person's own, either way, in radians.
const _COME_SIDES = [[0.6, 0], [1.05, 0], [0.25, 0], [0.6, Math.PI], [1.05, Math.PI]];
for (const [e, round] of [[0.6, [0.45, 0.9, 1.4, 1.9, 2.5]], [1.05, [0.7, 1.5, 2.4]], [0.25, [0.6, 1.2]]]) for (const t of round) _COME_SIDES.push([e, t], [e, -t]);
// A bird on its perch is looked at from its side, and not from over it as a bee on a flower is: through a crown one sees in
// from beside it, and not down through all its leaves (V5.41).
const _COME_BIRD = [[0.25, 0], [0.6, 0], [0.08, 0], [0.25, Math.PI]];
for (const [e, round] of [[0.25, [0.45, 0.9, 1.4, 1.9, 2.5]], [0.08, [0.6, 1.2, 1.9, 2.6]], [0.6, [0.7, 1.5, 2.4]]]) for (const t of round) _COME_BIRD.push([e, t], [e, -t]);

let _coming = null;                      // {c, key, s, aim, last, near}: the animal the eye is with
let _comeTo = null;                      // the name of the one that is to be come near to

// A name was clicked (25-cards.js, 28b-garden.js, 28d-journal.js).
function comeToIt(name) { _comeTo = name; _followOff = false; }

const _comeSmooth = (s) => s * s * (3 - 2 * s), _comeLen = (o) => Math.hypot(o.x, o.y, o.z);
// From one way to the eye to another, `k` of the way: round, and not through what is looked at.
function comeBetween(a, b, k) {
  const la = _comeLen(a) || 1e-6, lb = _comeLen(b) || 1e-6, far = la * Math.pow(lb / la, k);
  const ea = Math.asin(Math.max(-1, Math.min(1, a.y / la))), eb = Math.asin(Math.max(-1, Math.min(1, b.y / lb))), e = ea + (eb - ea) * k;
  const aa = Math.atan2(a.x, a.z), turn = Math.atan2(b.x, b.z) - aa, az = aa + Math.atan2(Math.sin(turn), Math.cos(turn)) * k;
  return { x: Math.sin(az) * Math.cos(e) * far, y: Math.sin(e) * far, z: Math.cos(az) * Math.cos(e) * far };
}

// ── from which side ─────────────────────────────────────────────────────────

// What could stand between a place and an eye `d` from it: bodies, that one sees through (`w`: how much they hide; what
// their leaves do the pictures say), and walls, [x, z, x, z, their top]. Estimates of each outline.
function standsRound(at, d) {
  const sc = (typeof lastSceneObj !== 'undefined' && lastSceneObj) || {}, bodies = [], walls = [];
  const by = (x, z, r) => Math.hypot(x - at.x, z - at.z) < d + r, land = (x, z) => terrainHeightAt(x, -z, lastTerrain);
  for (const p of sc.plants || []) {
    const r = Math.max(0.05, (p.canopy_m || 0.3) / 2), woody = p.plant_type === 'tree' || p.plant_type === 'shrub';
    if (by(p.x, -p.y, r) && standing(p)) bodies.push({ x: p.x, z: -p.y, r, y: land(p.x, -p.y), h: bodyHeightOf(p), from: p.plant_type === 'tree' ? p.crown_clear || 0.2 : 0, w: woody ? 0.3 : 0.18 });
  }
  const run = (pts, top, shut) => {
    for (let i = shut ? 0 : 1; i < pts.length; i++) {
      const a = pts[(i || pts.length) - 1], b = pts[i], q = ringNearest([[a[0], -a[1]], [b[0], -b[1]]], at.x, at.z);
      if (q.d < d) walls.push([a[0], -a[1], b[0], -b[1], top(a, b)]);
    }
  };
  for (const b of sc.buildings || []) {
    if ((b.ring || []).length < 3) continue;
    const x = b.ring.reduce((s, q) => s + q[0], 0) / b.ring.length, z = -b.ring.reduce((s, q) => s + q[1], 0) / b.ring.length;
    if (b.kind !== 'canopy') { run(b.ring, () => land(x, z) + (b.height_m || 4), true); continue; }
    const r = b.ring.reduce((s, q) => s + Math.hypot(q[0] - x, -q[1] - z), 0) / b.ring.length;      // (a tree that was there before)
    if (by(x, z, r)) bodies.push({ x, z, r, y: land(x, z), h: b.height_m || 6, from: 0.3, w: 0.3 });
  }
  for (const l of sc.lines || []) if (_WALK_LINES.has(l.kind) && l.height_m > 0) run(l.points || [], (a) => land(a[0], -a[1]) + l.height_m, false);
  return { bodies, walls };
}
// Whether a point is inside one: a crown is an egg, all else is a hump on the ground.
function _inBody(b, x, y, z) {
  const u = (y - b.y) / b.h, out = ((x - b.x) ** 2 + (z - b.z) ** 2) / (b.r * b.r);
  if (b.from > 0) { const m = (1 + b.from) / 2; return out + ((u - m) / (1 - m)) ** 2 < 1; }
  return u >= 0 && out + Math.max(0, 2 * u - 1) ** 2 < 1;
}
// How little is to be seen of a place from an eye at `o` from it: 0 where nothing stands between them.
function comeHidden(at, o, round) {
  let hid = 0;
  for (const b of round.bodies) {
    let n = 0;
    for (let i = 0; i < 8; i++) { const k = 0.12 + 0.11 * i; if (_inBody(b, at.x + k * o.x, at.y + k * o.y, at.z + k * o.z)) n++; }
    hid += b.w * (3 * n / 8 + (_inBody(b, at.x + o.x, at.y + o.y, at.z + o.z) ? 1.5 : 0));          // (and with the eye among the leaves there is nothing else)
  }
  for (const [ax, az, bx, bz, top] of round.walls) {                                                // the two cross in the plan, and not over its top
    const ex = bx - ax, ez = bz - az, D = o.x * ez - o.z * ex;
    if (Math.abs(D) < 1e-9) continue;
    const s = ((ax - at.x) * ez - (az - at.z) * ex) / D, t = ((ax - at.x) * o.z - (az - at.z) * o.x) / D;
    if (s > 0 && s < 1.15 && t > -0.02 && t < 1.02 && at.y + s * o.y < top + 0.05) hid += 50;
  }
  return hid;
}
// The sides a place could be seen from, the one to go to first if all were open: {x, y, z} from there, `d` long, and what
// each costs: how far the eye has to go round, its flower facing away, what stands between (`round`). `up` is the way the
// flower faces, and `o` where the eye is now, from there. `stays`: it has come, and the first of them is where it is. `list`:
// those that are tried, the one that is liked the best first. `want`: what it costs that it faces away (a flower, or a bird:
// `up` is then the way its bill points).
function comeSides(at, up, o, d, round, ground, stays, list = _COME_SIDES, want = COMES) {
  const az = Math.atan2(o.x, o.z), el = Math.asin(Math.max(-1, Math.min(1, o.y / (_comeLen(o) || 1e-6))));
  const side = (a, e, turned) => {
    const c = Math.cos(e) * d, q = { x: Math.sin(a) * c, y: Math.sin(e) * d, z: Math.cos(a) * c };
    q.y = Math.max(q.y, ground(at.x + q.x, at.z + q.z) + eyeStands(d) - at.y);                       // (keepAboveGround, 01-core.js)
    const faces = (q.x * up.x + q.y * up.y + q.z * up.z) / _comeLen(q);
    q.cost = 0.35 * turned + want.faces(faces) + comeHidden(at, q, round);
    return q;
  };
  const all = list.map(([e, t]) => side(az + t, e, Math.abs(t) + 1.2 * Math.abs(e - list[0][0]))).sort((a, b) => a.cost - b.cost);
  if (stays) all.unshift(side(az, el, 0));
  return all;
}
// Which of them, as far as they have been looked at (`seen`: how much of it is to be seen from each, 0 to 1): its number,
// and null while one that nobody has looked from could still be better. `now`: there is no time for another look. `want`:
// how much of it is all there is, and is enough, and what it costs to be hidden.
function comeChosen(sides, seen, stays, now, want = COMES) {
  if (stays && seen[0] >= want.open) return 0;
  const any = !now || seen.some((v) => v !== undefined);
  let best = null, least = Infinity, could = Infinity;
  sides.forEach((q, i) => {
    const plain = q.cost - (stays && !i ? COMES.worth : 0);
    if (any && seen[i] === undefined) { could = Math.min(could, plain); return; }
    const cost = plain + (any ? want.hid * Math.max(0, want.whole - seen[i]) : 0);
    if (cost < least) { least = cost; best = i; }
  });
  return !now && could < least ? null : best;
}

// ── what is to be seen from there ───────────────────────────────────────────
// All that stands there is drawn as it is on the screen, but for the animal. Then the animal alone, in one colour: green
// all over, and yellow where nothing was nearer. So the red of a picture over its green is how much is to be seen. While
// it is still on its way the eye is moved to it as if it sat there already: what is near in a picture goes by the eye.
// The picture says that it is the screen (`isXRRenderTarget`), or each surface of the yard would be asked for a second
// program, for the colours of a picture that is none.
let _cmEye = null;
function comeLooks() {                   // (28ga-links.js asks for their program before anybody needs it)
  if (!_cmEye) _cmEye = { looks: [[0x00ff00, false], [0xffff00, true]].map(([color, depthTest]) => new THREE.MeshBasicMaterial({ color, depthTest, depthWrite: false, fog: false, toneMapped: false, side: THREE.DoubleSide })) };
  return _cmEye.looks;
}
function _cmStage() {
  comeLooks();
  if (_cmEye.rt) return _cmEye;
  const rt = new THREE.WebGLRenderTarget(COMES.atonce * COMES.dots, COMES.dots, { samples: 4, generateMipmaps: false }), stage = new THREE.Scene();
  rt.texture.internalFormat = 'RGBA8'; rt.texture.colorSpace = renderer.outputColorSpace; rt.scissorTest = true;
  stage.matrixWorldAutoUpdate = false;
  return Object.assign(_cmEye, { rt, stage, cam: new THREE.PerspectiveCamera(10, 1, 0.1, 10), there: new THREE.Vector3(), middle: new THREE.Vector3() });
}
// After a frame (08-modes.js), while all stands as it was drawn: the next looks that somebody waits for.
function stepLooks() {
  const w = _coming, a = w && w.near && w.near.asks;
  if (!a || a.failed || a.next >= a.sides.length || (a.stays && a.next && a.seen[0] === undefined)) return;      // (from where it is first, and mostly that is all)
  const r = renderer, c = w.c, o = c.obj, info = r.info.render, was = { target: r.getRenderTarget(), colour: r.getClearColor(new THREE.Color()), alpha: r.getClearAlpha(), auto: r.autoClear,
    shadows: r.shadowMap.autoUpdate, world: scene.matrixWorldAutoUpdate, shown: o.visible, calls: info.calls, triangles: info.triangles, points: info.points, lines: info.lines };
  try {
    const { rt, stage, cam, looks, there, middle } = _cmStage(), D = COMES.dots, first = a.next, many = a.stays && !first ? 1 : Math.min(COMES.atonce, a.sides.length - first);
    o.getWorldPosition(_rAt); _comeWhere(c);
    there.copy(_comeSits(c) ? _rAt : _cmP);
    r.shadowMap.autoUpdate = r.autoClear = scene.matrixWorldAutoUpdate = false;
    r.setClearColor(0x000000, 0);
    stage.children = [o];                                                                             // (it stays where it is: it is only drawn from here)
    for (let i = 0; i < many; i++) {
      const q = a.sides[first + i], L = _comeLong(c, _comeLen(q));
      if (typeof critterSeenFrom === 'function') { critterSeenFrom(o, _comeLen(q)); o.updateMatrixWorld(true); }      // as large as it will be from there
      cam.position.set(there.x + q.x, there.y + q.y, there.z + q.z); middle.copy(there).addScaledVector(_cmU, c.perch ? 0 : 0.25 * L);
      const far = cam.position.distanceTo(middle);
      cam.near = eyeSees(far); cam.far = far + 2 * L; cam.fov = 2 * Math.asin(Math.min(0.9, 0.6 * L / far)) * 180 / Math.PI;
      cam.lookAt(middle); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
      rt.viewport.set(i * D, 0, D, D); rt.scissor.copy(rt.viewport);
      rt.isXRRenderTarget = true; r.setRenderTarget(rt); r.clear();
      o.visible = false; r.render(scene, cam); o.visible = true;
      cam.position.add(_rAt).sub(there); cam.updateMatrixWorld();
      rt.isXRRenderTarget = false; r.clear(true, false, false);
      for (const look of looks) { stage.overrideMaterial = look; r.render(stage, cam); }
    }
    a.next += many;
    const dots = new Uint8Array(4 * many * D * D), read = r.readRenderTargetPixelsAsync(rt, 0, 0, many * D, D, dots), gl = r.getContext();
    gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null);                                                       // or the next one to read a picture at once could not
    read.then(() => {
      for (let i = 0; i < many; i++) {
        let red = 0, green = 0;
        for (let y = 0; y < D; y++) for (let x = i * D; x < (i + 1) * D; x++) { const k = 4 * (y * many * D + x); red += dots[k]; green += dots[k + 1]; }
        if (green) a.seen[first + i] = red / green; else a.failed = true;
      }
    }, () => { a.failed = true; });
  } catch (e) {
    a.failed = true;
    console.warn('[scene3d] no look at it: ' + e);
  } finally {
    o.visible = was.shown; if (_cmEye.stage) _cmEye.stage.children = [];
    if (typeof critterSeenFrom === 'function') { critterSeenFrom(o, camera.position.distanceTo(o.position)); o.updateMatrixWorld(true); }
    r.setRenderTarget(was.target); r.setClearColor(was.colour, was.alpha); r.autoClear = was.auto; r.shadowMap.autoUpdate = was.shadows; scene.matrixWorldAutoUpdate = was.world;
    info.calls = was.calls; info.triangles = was.triangles; info.points = was.points; info.lines = was.lines;    // (26-perf.js reads the frame's)
  }
}

// ── each frame ──────────────────────────────────────────────────────────────
const _cmP = new THREE.Vector3(), _cmU = new THREE.Vector3(), _cmY = new THREE.Vector3(0, 1, 0);
const _handMoves = () => (typeof _camMove === 'number' ? _camMove : 0);                              // 29-camera.js counts them
// Where it is going to sit, or sits (_cmP), and the way that faces (_cmU). A name for it: another name, another place.
function _comeWhere(c) {
  const g = c.goes, sits = c.perch && c.perch.seat;
  _cmU.set(0, 1, 0);
  if (sits) _cmU.set(0, 0, -1).applyAxisAngle(_cmY, sits.yaw || 0);                                 // (a bird, as it sits there: 21l-perches.js)
  if (g && g.seat && typeof seatNow === 'function') seatNow(g.seat, _cmP, _cmU);
  else if (c.route && c.route[c.ri] && !(c.dwell > 0)) _cmP.copy(c.to || c.route[c.ri]); else _cmP.copy(_rAt);      // (`to`: a bird's shoot, 21l-perches.js)
  return c.ri + '|' + (g ? g.n + (g.seat ? '' : '?') : '');
}
const _comeSits = (c) => (c.goes ? c.goes.at === 'sit' : c.dwell > 0);
// The way to the eye that is with an animal, from near by, or null. One that is looked at keeps to the flowers on that
// side of its plant (21g-seats.js), and stays longer on each (21h-goings.js): a bee that goes round to the back of its
// plant every three seconds is never seen, however quickly the eye goes after it.
const _cmTo = new THREE.Vector3();
function comeEye(c) {
  if (!_coming || _coming.c !== c || !following()) return null;
  const far = _cmTo.subVectors(camera.position, controls.target).length();
  return far > 1e-6 && far < Math.max(COMES.with, c.perch && _coming.near ? 1.1 * _coming.near.far : 0) ? _cmTo.divideScalar(far) : null;      // (a large bird is with somebody from farther off)
}
// How long it is drawn from so far off, m: an insect is the smaller, the nearer the eye is (07-wildlife.js). A bird that
// perches has its wings folded: it is as long as from its bill to its tail, and not as they are wide (V5.41).
function _comeLong(c, far) {
  if (c.perch && typeof _pcLong === 'function' && c.obj.userData.sits) return _pcLong(c.obj);
  const size = c.obj.userData && c.obj.userData.lifeSize;
  return (size && typeof critterSizeAt === 'function' ? critterSizeAt(size, far) : drawnSizeOf(c.obj)) || 0.03;
}
// How far off: as near as makes it that share of the picture, and never farther than the person already is.
function _comeFar(c, now) {
  const all = 2 * (c.obj.userData && c.obj.userData.flies ? COMES.along.share : COMES.share) * Math.tan((camera.fov || 50) * Math.PI / 360);
  let far = COMES.with;
  for (let i = 0; i < 12; i++) far = Math.max(COMES.least, _comeLong(c, far) / all);                 // (as long as it is from there, and so on)
  return Math.min(now, far);
}

// Whether the eye is to go round, and which way: asked as soon as it is known where the animal goes next, and once in a
// while where it sits, whether it can be seen there.
function _comeTurns(c, n, o, dt) {
  const at = _comeWhere(c), seat = c.goes ? c.goes.seat : null;
  n.look = seat === n.seat ? n.look - dt : 0; n.seat = seat;                                         // (the plant has come whole, and its flowers are elsewhere)
  if (at !== n.at) { n.at = at; n.turns = 0; n.asks = null; } else if (!n.asks && !(_comeSits(c) && n.s >= 1 && n.look <= 0 && n.turns < COMES.most)) return;
  if (!n.asks) {
    n.asks = { sides: comeSides(_cmP, _cmU, n.come ? n.to : o, n.far, standsRound(_cmP, 1.2 * n.far), (x, z) => terrainHeightAt(x, -z, lastTerrain), n.come, ...(c.perch ? [_COME_BIRD, COMES.bird] : [])),
               seen: [], next: 0, t: 0, stays: n.come, failed: typeof renderer === 'undefined' || !renderer.readRenderTargetPixelsAsync };
    if (typeof stayLively === 'function') stayLively(1000);
  }
  const a = n.asks, i = comeChosen(a.sides, a.seen, a.stays, a.failed || a.t > COMES.wait, c.perch ? COMES.bird : COMES);
  a.t += dt;
  if (i === null) return;
  n.asks = null; n.look = COMES.looks;
  if (a.stays && !i) return;
  const q = a.sides[i], turn = Math.atan2(q.x, q.z) - Math.atan2(o.x, o.z), E = camera.position;
  n.from = n.o || o; n.to = q; n.s = 0; n.turns++;
  n.lift = n.come ? 0 : Math.min(8, 0.18 * Math.hypot(_cmP.x + q.x - E.x, _cmP.z + q.z - E.z));     // over what is on the way
  n.T = COMES.s + (n.come ? COMES.turns * Math.abs(Math.atan2(Math.sin(turn), Math.cos(turn))) : 0);
  n.come = true;
}

// One that never sits: the eye goes along on the outside of its round, or to one side of that where something stands.
function comeAlong(c, n, o, dt) {
  const A = COMES.along, R = c.route, x = R.reduce((s, p) => s + p.x, 0) / R.length, z = R.reduce((s, p) => s + p.z, 0) / R.length, out = Math.atan2(_rAt.x - x, _rAt.z - z);
  const way = (az) => ({ x: Math.sin(az) * Math.cos(A.up) * n.far, y: Math.sin(A.up) * n.far, z: Math.cos(az) * Math.cos(A.up) * n.far });
  if (!n.come) { Object.assign(n, { come: true, from: o, s: 0, T: 1.6 * COMES.s, az: out, aside: 0, asked: 0 }); n.lift = Math.min(8, 0.18 * _comeLen({ x: o.x, y: 0, z: o.z })); }
  if ((n.asked -= dt) <= 0) {
    n.asked = A.asks;
    const round = standsRound(_rAt, 1.2 * n.far), cost = (a) => comeHidden(_rAt, way(out + a), round) + A.turn * Math.abs(a) + 0.15 * Math.abs(a - n.aside);
    n.aside = A.sides.reduce((a, b) => (cost(b) < cost(a) ? b : a));
  }
  const off = out + n.aside - n.az;
  n.az += Math.atan2(Math.sin(off), Math.cos(off)) * (1 - Math.exp(-A.ease * dt));
  n.to = way(n.az);
}

function _stepFollow(dt) {
  if (!following() || typeof controls === 'undefined') {
    _coming = null;
    if (typeof wildlifeDue === 'undefined' || !wildlifeDue) _comeTo = null;         // (one that is still being made is come near to when it is there: 28p-animals.js)
    return;
  }
  const c = followedCritter(), T = controls.target, E = camera.position;
  c.obj.getWorldPosition(_rAt);
  let o = { x: E.x - T.x, y: E.y - T.y, z: E.z - T.z }, w = _coming;
  const named = _comeTo === selection.key, same = w && w.key === selection.key;
  _comeTo = null;
  if (named || !same || w.c !== c || Math.hypot(_rAt.x - w.last.x, _rAt.y - w.last.y, _rAt.z - w.last.z) > COMES.jump) {
    const near = named || (same && w.near && w.near.hand === _handMoves());
    w = _coming = { c, key: selection.key, s: 0, aim: { x: T.x, y: T.y, z: T.z }, last: { x: 0, y: 0, z: 0 },
                    near: near ? { hand: _handMoves(), far: _comeFar(c, _comeLen(o)), at: null, s: 1, T: COMES.s, from: o, to: o, o: null, back: 0, lift: 0, come: false, look: 0, turns: 0, seat: null, asks: null } : null };
    if (typeof stayLively === 'function') stayLively(1500);
  }
  w.last.x = _rAt.x; w.last.y = _rAt.y; w.last.z = _rAt.z;
  if (w.near && w.near.hand !== _handMoves()) w.near = null;                                         // the camera is the person's
  const n = w.near;
  if (n && c.obj.userData.flies) comeAlong(c, n, o, dt);
  else if (n) { _comeTurns(c, n, o, dt); if (!n.come) return; }                                      // it does not set out before it knows where to
  // What is looked at: over to the animal, and then with it. The farther out of the middle it is, the faster, or a bee
  // seen from half a metre flies out of the picture.
  w.s = Math.min(1, w.s + dt / COMES.s);
  const k = _comeSmooth(w.s), out = Math.hypot(_rAt.x - T.x, _rAt.y - T.y, _rAt.z - T.z);
  const q = w.s < 1 ? 1 : Math.min(1, dt * COMES.ease * (1 + (out / (COMES.leash * (_comeLen(o) || 1))) ** 2));
  const a = w.s < 1 ? w.aim : T, m = w.s < 1 ? k : q;
  const to = { x: a.x + (_rAt.x - a.x) * m, y: a.y + (_rAt.y - a.y) * m, z: a.z + (_rAt.z - a.z) * m };
  // … and from where.
  if (n) {
    n.s = Math.min(1, n.s + dt / n.T);
    n.o = o = comeBetween(n.from, n.to, _comeSmooth(n.s));
    n.back += ((c.goes && c.goes.at === 'air' ? 1 : 0) - n.back) * (1 - Math.exp(-COMES.back * dt));
    const off = 1 + n.back * Math.max(0, COMES.off / n.far - 1);
    o = { x: o.x * off, y: o.y * off, z: o.z * off };
  } else {                                                                                           // the wheel stops before it is through it
    const L = drawnSizeOf(c.obj) || 0.03, least = 0.8 * L + Math.min(0.1, 2.5 * L), l = _comeLen(o);
    if (l > 1e-6 && l < least) { o.x *= least / l; o.y *= least / l; o.z *= least / l; }
  }
  T.x = to.x; T.y = to.y; T.z = to.z;
  E.x = to.x + o.x; E.y = to.y + o.y + (n ? n.lift * Math.sin(Math.PI * _comeSmooth(n.s)) : 0); E.z = to.z + o.z;
  if (n) {
    E.y = Math.max(E.y, eyeFloorAt(E.x, E.z, _comeLen(o)));
    if (camera.lookAt) camera.lookAt(T.x, T.y, T.z);
  }
}

if (typeof module !== 'undefined') module.exports = { COMES, comeBetween, comeHidden, comeSides, comeChosen };

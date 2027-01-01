// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings (THREE and friends are
// globals set by the bootstrap). Do not add ES `import`/`export` here.
//
// ── What an insect does (V5.30, F568) ───────────────────────────────────────
//
// 07-wildlife.js hands every insect to insectGoes, once a frame. It sits on a flower or a
// leaf of its plant (21g-seats.js finds where) with its wings folded, goes on to another
// flower of that plant, and then to the next plant of its round, which Python gave it. A
// bird, a bat and a mouse move as they did, over there.
//
//   * **Its way through the air is steered, not drawn beforehand**: round a house and over a
//     fence by 18b-ways.js, off a trunk as it goes, and down on a flower that is moving.
//   * **`c.dwell` above 0 says it is at its plant**, to the card, the trail and whoever
//     walks by, also while it hops from flower to flower there.
//   * **How long it stays and how many flowers it works is its kind's habit** (GOES): an
//     estimate, and a lively one, so that something happens while somebody looks.
//   * **Chance has a seed** (seatChance): the same moment drawn twice is the same picture (F69).

// flowers: of one plant, the fewest and the most.  stay: s on each.  busy, turn: how quickly and how far round it turns there.
const GOES = {
  bee: { flowers: [2, 4], stay: 3.2, busy: 1.5, turn: 0.9 }, wasp: { flowers: [1, 3], stay: 3.6, busy: 1.2, turn: 0.7 },
  fly: { flowers: [1, 3], stay: 5, busy: 0.8, turn: 0.6 }, butterfly: { flowers: [1, 2], stay: 5, busy: 0.4, turn: 0.35 },
  moth: { flowers: [1, 2], stay: 6, busy: 0.4, turn: 0.3 }, beetle: { flowers: [1, 1], stay: 30, busy: 0.3, turn: 0.8 },
  bug: { flowers: [1, 1], stay: 34, busy: 0.25, turn: 0.6 }, grasshopper: { flowers: [1, 1], stay: 22, busy: 0.15, turn: 0.3 },
  ant: { flowers: [1, 1], stay: 1e9, busy: 0.9, turn: 1.6 }, crowd: { flowers: [1, 1], stay: 1e9, busy: 0, turn: 0 },              // (these for good)
};
const GOES_SEATED = 0.72;                // of ten animals so many sit when a scene opens, and the others are coming
const GOES_LANDS = 0.45;                 // m from its flower: from there it comes down
const GOES_WATCHED = 1.7;                // so many times as long on a flower while somebody is with it (comeEye, 10d-cometo.js), or it is off before it has been seen
const _HOVERS = new Set(['hawkmoth', 'clearhawk', 'beefly']);                                      // they feed without sitting down
const _HANGS = new Set(['hoverfly', 'slimhover', 'wandhover', 'dronefly', 'furryhover', 'wasphover', 'woodhover']);      // they stand in the air

// How a butterfly or a moth flies (V2.36): six ways out of the field guides, by lepidoptera_attributes.flight_style.
//   rate  how fast the wander evolves      side  metres/s of sideways weave
//   lift  metres of vertical wander        roll  radians of bank into the weave
const _FLIGHT_STYLE = {
  fluttery: { rate: 1.00, side: 0.85, lift: 0.30, roll: 0.55 },  // whites, sulphurs
  erratic:  { rate: 1.55, side: 1.25, lift: 0.38, roll: 0.75 },  // blues, crescents
  darting:  { rate: 2.10, side: 0.70, lift: 0.16, roll: 0.35 },  // skippers
  gliding:  { rate: 0.45, side: 0.45, lift: 0.22, roll: 0.30 },  // monarchs, swallowtails
  bobbing:  { rate: 0.80, side: 0.40, lift: 0.55, roll: 0.25 },  // fritillaries, satyrs
  hovering: { rate: 1.30, side: 0.22, lift: 0.10, roll: 0.12 },  // sphinx, clearwings
};
const _FLIES_STRAIGHT = { rate: 1.1, side: 0.14, lift: 0.04, roll: 0 };                            // the others
// Two wander channels of ±1, three sines each. Their rates share no multiple, so nothing is seen to repeat, and the faster
// ones are smaller: a change of direction comes when nobody expects it, which is what makes a butterfly hard to catch.
function _wander3(t, ph, rate) {
  const s = t * 0.001 * rate;
  return {
    a: (Math.sin(s * 1.00 + ph) * 0.60 +
        Math.sin(s * 2.37 + ph * 2.1) * 0.28 +
        Math.sin(s * 4.11 + ph * 3.7) * 0.12),
    b: (Math.cos(s * 0.83 + ph * 1.4) * 0.60 +
        Math.cos(s * 1.94 + ph * 2.8) * 0.28 +
        Math.cos(s * 3.62 + ph * 0.6) * 0.12),
  };
}

const _gT = new THREE.Vector3(), _gU = new THREE.Vector3(), _gF = new THREE.Vector3(), _gX = new THREE.Vector3(), _gB = new THREE.Vector3(), _gW = new THREE.Vector3();
const _gM = new THREE.Matrix4(), _gQ = new THREE.Quaternion(), _gE = new THREE.Euler(0, 0, 0, 'YXZ');
const _goesGround = (x, z) => terrainHeightAt(x, -z, lastTerrain) + (typeof snowTopAt === 'function' ? snowTopAt(x, -z) : 0);
const _goesSmooth = (u) => { const s = Math.min(1, Math.max(0, u)); return s * s * (3 - 2 * s); };

// ── what it is after ────────────────────────────────────────────────────────
// The plant of the stop it is at: {id, rel}. (A list from before V4.10 names one plant, and no round.)
function _goesStop(c) {
  const i = c.obj.userData.critterInfo;
  return i.stops.length ? i.stops[c.ri] : { id: i.onId, rel: i.rel };
}
// Nectar, pollen, fruit and seeds are where the flowers are; who lays eggs, hides or nests is on a leaf; a dragonfly is on the lookout.
function _goesFor(c, rel) {
  if (c.form === 'dragonfly' || c.form === 'damselfly') return 'tip';
  return c.anim === 'still' || rel === 'larval_host' || rel === 'cover' || rel === 'nesting' ? 'leaf' : 'flower';
}
function _goesSeat(c, g, from, like) {
  const stop = _goesStop(c);
  return stop ? seatFor(c, stop.id, c.route[c.ri], _goesFor(c, stop.rel), g.n, from, like) : null;
}
const _goesStay = (c, g) => g.is.stay * (0.6 + 0.8 * seatChance(c.seed, g.n, 2)) * (typeof comeEye === 'function' && comeEye(c) ? GOES_WATCHED : 1);
const _goesMore = (c, g) => { const [a, b] = g.is.flowers; return a - 1 + Math.floor((b - a + 1) * seatChance(c.seed, g.n, 4)); };

// ── how it sits ─────────────────────────────────────────────────────────────
// Where it sits now (P) and how it is turned (Q): its feet on the seat, upright on the whole and leaning with the flower,
// its nose uphill where that is steep. One that feeds in the air hangs before the flower instead.
function _goesSits(c, g, t, P, Q) {
  const w = _wander3(t, c.wanderPh, g.is.busy), yaw = g.face + w.a * g.is.turn, hangs = g.hovers;
  if (g.seat) seatNow(g.seat, P, _gU); else { P.copy(g.ground); _gU.set(0, 1, 0); }
  const lean = hangs ? 0 : c.obj.userData.pose ? Math.min(0.8, 0.8 - 0.45 * _gU.y) : 0.8;            // (one with its wings up stays upright, but not on a spike)
  _gU.multiplyScalar(lean); _gU.y += 1 - lean; _gU.normalize();
  _gF.set(-Math.sin(yaw) * _gU.y, 1.5 * (1 - _gU.y), -Math.cos(yaw) * _gU.y);
  _gF.addScaledVector(_gU, -_gF.dot(_gU)).normalize();
  P.addScaledVector(_gF, g.L * (0.07 * w.b - (hangs ? 0.95 : 0))).addScaledVector(_gU, g.L * (hangs ? 0.1 + 0.05 * w.a : -0.03));
  _gB.copy(_gF).negate();
  Q.setFromRotationMatrix(_gM.makeBasis(_gX.crossVectors(_gU, _gB), _gU, _gB));
}
// How it is turned in the air: its nose where it is going, up as it climbs and down as it sinks. By and by: on a spike it
// sat with its nose to the sky.
function _goesTurns(o, g, yaw, roll, dt) {
  const d = Math.atan2(Math.sin(yaw - g.yaw), Math.cos(yaw - g.yaw)), up = Math.atan2(g.v.y, Math.hypot(g.v.x, g.v.z) + 0.4);
  g.yaw += d * Math.min(1, dt * 9);
  g.nose += (Math.max(-0.5, Math.min(0.5, up * 0.7)) - g.nose) * Math.min(1, dt * 7);
  o.quaternion.slerp(_gQ.setFromEuler(_gE.set(g.nose, g.yaw, roll)), Math.min(1, dt * 12));
}

// ── from one thing to the next ──────────────────────────────────────────────
function _goesDown(c, g) {               // it has come down
  g.at = 'sit'; g.left = _goesStay(c, g); g.slip.set(0, 0, 0);
}
// It comes down to its seat from where it is, as fast as it is going, and takes T seconds to slow down.
function _goesLand(c, g, T, towards) {
  g.at = 'land'; g.s = 0; g.T = T; g.from.copy(c.pos); g.v0.copy(g.v);
  const stop = _goesStop(c);
  g.hovers = _HOVERS.has(c.form) && !!stop && g.seat.on === 'flower';
  g.face = critterHeading(towards.x - c.pos.x, towards.z - c.pos.z) + (seatChance(c.seed, g.n, 5) - 0.5) * (g.hovers ? 0.3 : 1.4);
}
function _goesOn(c, g) {                 // done with this flower
  const o = c.obj;
  g.n++;
  if (g.more > 0) {                      // … and on to another one of this plant's
    const s = _goesSeat(c, g, o.position);
    if (s === undefined) { g.n--; return; }
    g.more--;
    if (!s) { g.left = _goesStay(c, g); return; }
    g.seat = s; seatNow(s, _gT, _gU);
    g.v.copy(_gU).multiplyScalar(0.3);
    _goesLand(c, g, Math.max(0.4, Math.min(1.2, _gT.distanceTo(c.pos) / 0.4)), _gT);
    return;
  }
  c.ri = (c.ri + 1) % c.route.length;
  g.more = _goesMore(c, g);
  _goesUp(c, g);
}
function _goesUp(c, g) {                 // off, to the plant at c.ri
  g.at = 'air'; g.seat = null; g.hovers = false; g.look = 0; g.since = 0; g.y0 = c.pos.y; g.by = c.way = null;
  g.v.set(0, 0.35, 0);
  g.hang = _HANGS.has(c.form) && seatChance(c.seed, g.n, 6) < 0.5 ? 0.8 + 1.8 * seatChance(c.seed, g.n, 8) : 0;
}

function _goesNew(c) {
  const o = c.obj, kind = o.userData.critterInfo.kind, V = () => new THREE.Vector3();
  return { at: 'new', is: GOES[c.anim === 'still' ? 'crowd' : kind] || GOES.bee, walks: c.anim === 'crawl' || c.anim === 'still', seat: null, n: 0, left: 0, more: 0, look: 0, since: 9, hang: 0,
    face: 0, yaw: o.rotation.y, nose: 0, s: 0, T: 1, y0: 0, far: 1, hovers: false, L: 0.03, r: c.shadow ? c.shadow.scale.x / (drawnSizeOf(o) || 0.03) : 0, wall: 0, v: V(), v0: V(), from: V(), slip: V(), ground: V() };
}
// Where it is when somebody first looks: on its flower, or a little way off and coming. It is not drawn until that is known.
function _goesBegin(c, g, t) {
  const o = c.obj, first = seatChance(c.seed, 0, 3), s = g.walks || first < GOES_SEATED ? _goesSeat(c, g) : null;
  if (s === undefined) { o.visible = false; return false; }
  o.visible = true;
  g.face = g.yaw = 2 * Math.PI * seatChance(c.seed, 0, 5); g.more = _goesMore(c, g);
  if (!s && !g.walks) {                  // … somewhere on its way from the plant before this one
    const to = c.route[c.ri], of = c.route[(c.ri + c.route.length - 1) % c.route.length], k = 0.35 + 0.5 * seatChance(c.seed, 0, 9);
    c.pos.set(of.x + (to.x - of.x) * k, Math.max(of.y, to.y) + 0.25, of.z + (to.z - of.z) * k);
    if (typeof resolveCritterCollision === 'function') resolveCritterCollision(c.pos, c.bodyR, to);
    _goesUp(c, g); g.hang = 0; g.v.set(0, 0, 0);
    g.yaw = critterHeading(to.x - of.x || 1e-3, to.z - of.z); o.quaternion.setFromEuler(_gE.set(0, g.yaw, 0));
    return true;
  }
  g.seat = s;
  const at = c.route[c.ri], a = 2 * Math.PI * first, r = 0.15 + 0.2 * seatChance(c.seed, 0, 6);      // no plant to be seen yet: one that walks is beside its foot
  g.ground.set(at.x + r * Math.cos(a), 0, at.z + r * Math.sin(a)); g.ground.y = _goesGround(g.ground.x, g.ground.z);
  g.hovers = !!s && _HOVERS.has(c.form) && s.on === 'flower';
  _goesDown(c, g); g.look = 1; _goesSits(c, g, t, c.pos, o.quaternion);
  g.left *= 0.05 + 0.95 * seatChance(c.seed, 0, 7);
  return true;
}

// ── sitting, coming down, in the air ────────────────────────────────────────
function _goesRests(c, g, dt, t, now) {
  const o = c.obj;
  if (g.seat ? !g.seat.stands() : (g.look -= dt) <= 0 || now) {                // another plant is drawn there than the one it sat on
    const s = _goesSeat(c, g, null, g.seat ? o.position : null);
    if (s && g.seat && !now) {
      seatNow(s, _gT);
      if (_gT.distanceTo(o.position) > 0.12) { g.seat = s; g.v.set(0, 0.2, 0); _goesLand(c, g, Math.max(0.5, _gT.distanceTo(o.position) / 0.5), _gT); return; }
      _goesSits(c, g, t, _gW, _gQ); g.slip.add(_gW); g.seat = s;
      _goesSits(c, g, t, _gW, _gQ); g.slip.sub(_gW);
    } else if (s) g.seat = s;
    else if (s === null && g.seat) { if (g.walks) { g.seat = null; g.ground.set(o.position.x, _goesGround(o.position.x, o.position.z), o.position.z); } else _goesUp(c, g); }
    g.look = 1;
  }
  if (now) g.slip.set(0, 0, 0); else g.slip.multiplyScalar(Math.exp(-9 * dt));
  _goesSits(c, g, t, c.pos, _gQ); c.pos.add(g.slip);
  o.quaternion.slerp(_gQ, now ? 1 : Math.min(1, 12 * dt));                     // (half way up a spike its nose can go either way round)
  g.v.set(0, 0, 0); g.yaw = o.rotation.y; g.nose = 0;
  if ((g.left -= dt) <= 0 && g.at === 'sit') _goesOn(c, g);
}
function _goesLands(c, g, dt, t, now) {
  const o = c.obj;
  if (!g.seat.stands()) {
    const s = _goesSeat(c, g, null, seatNow(g.seat, _gT).clone());
    if (s) g.seat = s; else if (s === null) { _goesUp(c, g); return; }
  }
  const s = g.s = now ? 1 : Math.min(1, g.s + dt / g.T), a = _goesSmooth(s), T = g.T;
  _goesSits(c, g, t, _gT, _gQ);
  // From here with the speed it has (v0), to there and coming straight down on it, slowly: one cubic.
  _gW.copy(c.pos);
  c.pos.copy(g.from).lerp(_gT, a).addScaledVector(g.v0, s * (1 - s) * (1 - s) * T).addScaledVector(_gU, 0.12 * s * s * (1 - s) * T);
  if (dt > 0) g.v.subVectors(c.pos, _gW).divideScalar(dt);
  o.quaternion.slerp(_gQ, now ? 1 : dt / ((1 - s) * T + dt || 1));              // (as it will sit, by the time it does)
  if (s >= 1) _goesDown(c, g);
}
function _goesFlies(c, g, dt, t) {
  const o = c.obj, info = o.userData.critterInfo, scales = info.kind === 'butterfly' || info.kind === 'moth', fs = scales ? _FLIGHT_STYLE[info.flight] || _FLIGHT_STYLE.fluttery : _FLIES_STRAIGHT;
  g.since += dt;
  if (!(g.seat && g.seat.stands()) && (g.look -= dt) <= 0) {                   // which flower, as soon as there is one
    const s = _goesSeat(c, g, null, g.seat ? seatNow(g.seat, _gT).clone() : null);
    if (s !== undefined) { g.seat = s; g.look = 0.5; }
  }
  if (g.seat) seatNow(g.seat, _gT, _gU); else _gT.copy(c.route[c.ri]);
  const by = typeof critterAim === 'function' ? critterAim(c, _gT, dt) : _gT, last = by === _gT;                // … or a corner that it goes round first (18b-ways.js)
  if (!by) { c.ri = (c.ri + 1) % c.route.length; g.n++; _goesUp(c, g); return; }
  const dx = by.x - c.pos.x, dz = by.z - c.pos.z, flat = Math.hypot(dx, dz), dist = Math.hypot(dx, by.y - c.pos.y, dz), here = Math.max(1e-4, flat);
  if (g.by !== by) { g.by = by; g.y0 = c.pos.y; g.far = Math.max(0.5, flat); }
  const fast = _WILD_MOVE.flier.spd * c.speed * (g.walks ? 0.7 : 1), wob = _wander3(t, c.wanderPh, fs.rate), open = Math.min(1, last ? flat / 0.6 : 1, g.since / 0.5);
  const waits = last && !g.seat && flat < 0.25, still = g.hang > 0;
  if (waits) {                                                                 // there is no flower to be seen: it stands over the place, and looks again
    if (c.dwell <= 0) g.left = _goesStay(c, g);
    if ((g.left -= dt) <= 0) { c.ri = (c.ri + 1) % c.route.length; g.n++; _goesUp(c, g); }
  }
  if (still) g.hang -= dt;
  // Faster away from both ends, over what stands between them, and never into the ground.
  const p = Math.min(1, flat / g.far), high = info.kind === 'grasshopper' ? Math.min(1.3, 0.35 * g.far) : Math.min(0.35, 0.12 * g.far);
  const ground = _goesGround(c.pos.x, c.pos.z), dip = typeof boundOffset === 'function' ? boundOffset(c, t) : 0;
  const y = still ? g.y0 + 0.14 : Math.max(ground + 0.08, by.y + (g.y0 - by.y) * p + 4 * high * p * (1 - p) + (wob.b * fs.lift + dip) * open);
  const pace = still ? 0 : waits ? 2 * flat : fast * (last || by.over ? Math.min(1, 0.3 + dist / 0.8) : 1), side = wob.a * fs.side * (still ? 0.2 : open) * (1 - 0.8 * g.wall), k = Math.min(1, dt * 5);
  g.v.x += (dx / here * pace - dz / here * side - g.v.x) * k;
  g.v.z += (dz / here * pace + dx / here * side - g.v.z) * k;
  g.v.y += (Math.max(-1.2, Math.min(1.2, (y - c.pos.y) * 3)) - g.v.y) * Math.min(1, dt * 7);
  c.pos.addScaledVector(g.v, dt);
  // Not through the house, nor a trunk. What it flies up from can be inside one's reach: then it is out of it by and by.
  if (typeof resolveCritterCollision === 'function') {
    _gW.copy(c.pos);
    resolveCritterCollision(c.pos, c.bodyR, _gT);
    const off = _gW.distanceTo(c.pos), most = 1.5 * fast * dt;
    if (off > most) c.pos.lerpVectors(_gW, c.pos, most / off);
    g.wall = off > 1e-5 ? 1 : g.wall * Math.exp(-dt / 1.5);                    // (along a wall it flies straighter, and not flat against it)
  }
  c.pos.y = Math.max(c.pos.y, ground + 0.03);
  _goesTurns(o, g, Math.hypot(g.v.x, g.v.z) > 0.05 ? critterHeading(g.v.x, g.v.z) : g.yaw, wob.a * fs.roll * open, dt);
  if (g.at === 'air' && last && g.seat && !still && dist < GOES_LANDS) _goesLand(c, g, Math.max(0.4, Math.min(1.5, 2 * dist / Math.max(0.3, g.v.length()))), _gT);
}

// One insect, one frame. `now`: for a picture, which waits for nobody.
function insectGoes(c, dt, t, now) {
  const o = c.obj, g = c.goes || (c.goes = _goesNew(c));
  if (typeof critterSeenFrom === 'function') critterSeenFrom(o, camera.position.distanceTo(o.position));      // (so large from there, 07-wildlife.js)
  g.L = drawnSizeOf(o) || 0.03;
  if (g.at === 'new' && !_goesBegin(c, g, t)) { if (c.shadow) c.shadow.scale.set(0, 1, 0); return; }
  if (g.at === 'sit') _goesRests(c, g, dt, t, now);
  else if (g.at === 'land') _goesLands(c, g, dt, t, now);
  else _goesFlies(c, g, dt, t);
  o.position.copy(c.pos);
  const sits = g.at === 'sit', up = !sits || g.hovers || !!(c._lift && c._lift.k > 0.08);           // (_lift: somebody came too near, 20c-brush.js)
  const there = sits || c.route.length < 2 || (g.at === 'land' && c.dwell > 0) || (g.at === 'air' && !g.seat && g.since > 0.5 && Math.hypot(c.route[c.ri].x - c.pos.x, c.route[c.ri].z - c.pos.z) < 0.3);
  c.dwell = there ? Math.max(0.01, g.left + g.more * g.is.stay) : 0;
  _wingState(o, up);
  if (up) flapWings(o, t, typeof beatGain === 'function' ? beatGain(c, t) : 1, c.wanderPh, true);
  else if (o.userData.pose) restWings(o, t, c.wanderPh, now ? 1 : Math.min(1, 9 * dt));
  if (!c.shadow) return;
  const r = up ? g.r * g.L : 0;            // (its shadow is as much smaller as it is)
  c.shadow.scale.set(r, 1, r);
  if (up) c.shadow.position.set(c.pos.x, _goesGround(c.pos.x, c.pos.z) + 0.02, c.pos.z);
}

// Every one where it belongs, for a picture (05-flowers.js permaSnapshot).
function insectsNow() {
  if (!wildlifeGroup || !wildlifeGroup.visible) return;
  seatsAfresh(Infinity);
  for (const c of wildlifeCritters) if (INSECT_KINDS.has(c.obj.userData.critterInfo.kind)) insectGoes(c, 0, _wildClock, true);
  critShadowsNow();
}

if (typeof module !== 'undefined') module.exports = { GOES, _FLIGHT_STYLE, _wander3, _goesFor };

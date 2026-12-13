// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings, so load ORDER is dependency
// order. Do not add ES `import`/`export` here.

// ── The gardener (V4.14, F328) ──────────────────────────────────────────────
// Design principle P11 (the body and the site know things the screen does
// not) and P13 (a native planting has to be loved to survive) — see
// docs/DESIGN_PHILOSOPHY.md.
//
// The owner's notes on the 3D preview: *"The walker more human, interacting
// with the garden."* The V3.100 review: *"no face and no hands"*, a tapered
// prism torso, a faceted ball for a head, slab arms. YD9: one well-made
// gardener first.
//
// Built here in code from shaped parts, not modelled in Blender (the plan
// says why: no Blender where it was made), and drawn to a person's
// proportions: 1.75 m, a head an eighth of that, the hip at half, the knee at
// a quarter and a bit. What makes a figure read as a person at a garden's
// distance is mostly three things, and each has its own joint here:
//
//   * **a face**: eyes, brows, a nose, ears, a mouth, hair under a sun hat;
//   * **hands**: gardening gloves with a thumb and four fingers, curled;
//   * **elbows and knees**, so the walk can be a walk: the knee folds
//     through the swing and straightens to take the step, the arms swing
//     opposite the legs with the elbows a little bent, the body rises over
//     the planted foot and dips between steps, the shoulders turn against
//     the hips. A stick figure with hinged hips swings like a pair of
//     compasses, which is what the old one did.
//
// Faces −z, as every walker has (walkFacing in 08-modes.js turns him).
// `makeWalker` is called when walk mode or the fly view first wants him;
// `poseWalker` from walkStep (08-modes.js), through a typeof guard, since
// this chunk loads after the loop is running. The net is 20-walker.js's,
// held in the right glove.

const GARDENER = {
  height: 1.75,
  hip: 0.91,            // hip joint above the soles
  thigh: 0.42,          // hip to knee
  shin: 0.41,           // knee to ankle
  shoulder: 1.43,       // shoulder joint
  shoulderX: 0.205,     // half the shoulders' width, joint to joint
  upperArm: 0.29,       // shoulder to elbow
  forearm: 0.25,        // elbow to wrist
  skin: '#c68e6a',
  shirt: '#6f8f5a',     // a sage work shirt
  trousers: '#4a4f57',
  boots: '#5a3d2b',
  gloves: '#c9a46a',    // leather gardening gloves
  hat: '#d8c08a',       // straw
  hatBand: '#5f4b32',
  hair: '#5b4334',
};

// The pose the net is held in (20-walker.js asks, to hang its bag right): the
// shoulder forward and the elbow bent, so the net is out where he can see it.
const GARDENER_HOLD = { shoulder: 0.42, elbow: 0.55 };

function _gm(hex, flat) {
  return _cmat(hex, { flat: !!flat });
}

// A limb between two joints: a capsule along −y from its pivot.
function _limb(len, r, mat) {
  const geo = THREE.CapsuleGeometry
    ? new THREE.CapsuleGeometry(r, Math.max(0.01, len - 2 * r), 4, 10)
    : new THREE.CylinderGeometry(r, r * 0.9, len, 10);
  const m = new THREE.Mesh(geo, mat);
  m.position.y = -len / 2;
  return m;
}

// A glove: a palm, a thumb across it, four fingers curled toward it. Built
// hanging from the wrist, palm facing in (toward the body's midline: `side`
// is +1 for his right hand).
function _glove(side, mat) {
  const g = new THREE.Group();
  const palm = new THREE.Mesh(new THREE.BoxGeometry(0.032, 0.09, 0.085), mat);
  palm.position.y = -0.05;
  g.add(palm);
  for (let f = 0; f < 4; f++) {
    const finger = new THREE.Group();
    finger.position.set(0, -0.095, -0.03 + f * 0.02);
    const seg = _limb(0.075 - (f === 3 ? 0.015 : 0), 0.0095, mat);
    finger.add(seg);
    finger.rotation.z = -side * 0.55;           // curled in, toward the palm
    g.add(finger);
  }
  const thumb = new THREE.Group();
  thumb.position.set(-side * 0.012, -0.035, -0.04);
  thumb.add(_limb(0.06, 0.011, mat));
  thumb.rotation.set(0.5, 0, -side * 0.35);     // forward and in, across it
  g.add(thumb);
  // A cuff, the glove's gauntlet over the wrist.
  const cuff = new THREE.Mesh(new THREE.CylinderGeometry(0.042, 0.038, 0.05, 10), mat);
  cuff.position.y = 0.01;
  g.add(cuff);
  return g;
}

function _head(G) {
  const head = new THREE.Group();
  const skin = _gm(G.skin);
  const dark = _gm('#2b2320');
  const skull = new THREE.Mesh(new THREE.SphereGeometry(0.1, 20, 16), skin);
  skull.scale.set(0.86, 1.12, 0.98);
  head.add(skull);
  // The jaw, narrower and forward: a face is longer than it is wide.
  const jaw = new THREE.Mesh(new THREE.SphereGeometry(0.075, 16, 12), skin);
  jaw.scale.set(0.95, 0.85, 1.0);
  jaw.position.set(0, -0.05, -0.02);
  head.add(jaw);
  for (const s of [-1, 1]) {
    // Eyes the size eyes are: a ball of 12 mm showing, not a cartoon's.
    const eyeWhite = new THREE.Mesh(new THREE.SphereGeometry(0.0105, 10, 8), _gm('#ece6dc'));
    eyeWhite.scale.set(1.25, 0.62, 0.5);
    eyeWhite.position.set(s * 0.033, 0.01, -0.09);
    const iris = new THREE.Mesh(new THREE.SphereGeometry(0.0052, 8, 6), dark);
    iris.position.set(s * 0.033, 0.01, -0.0948);
    const brow = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.007, 0.01), _gm(G.hair));
    brow.position.set(s * 0.035, 0.036, -0.093);
    brow.rotation.z = -s * 0.12;
    const ear = new THREE.Mesh(new THREE.SphereGeometry(0.022, 10, 8), skin);
    ear.scale.set(0.45, 1.0, 0.75);
    ear.position.set(s * 0.088, 0.0, 0.0);
    head.add(eyeWhite, iris, brow, ear);
  }
  const nose = new THREE.Mesh(new THREE.ConeGeometry(0.014, 0.04, 8), skin);
  nose.rotation.x = -Math.PI / 2 - 0.35;
  nose.position.set(0, -0.012, -0.104);
  const mouth = new THREE.Mesh(new THREE.BoxGeometry(0.034, 0.006, 0.01), _gm('#8a5446'));
  mouth.position.set(0, -0.058, -0.09);
  // Hair at the back and sides, under the hat.
  // A cap of the sphere tipped back: its front edge at the hairline, its
  // back edge at the nape.
  const hair = new THREE.Mesh(
    new THREE.SphereGeometry(0.104, 18, 12, 0, Math.PI * 2, 0, Math.PI * 0.5),
    _gm(G.hair));
  hair.scale.set(0.9, 1.1, 1.02);
  hair.rotation.x = 0.75;                        // swept back, off the face
  hair.position.set(0, 0.012, 0.004);
  head.add(nose, mouth, hair);
  // A wide-brimmed straw sun hat with a band: the gardener's silhouette.
  const crown = new THREE.Mesh(new THREE.CylinderGeometry(0.085, 0.1, 0.09, 18), _gm(G.hat));
  crown.position.y = 0.105;
  const band = new THREE.Mesh(new THREE.CylinderGeometry(0.101, 0.101, 0.022, 18), _gm(G.hatBand));
  band.position.y = 0.075;
  const brim = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.23, 0.012, 28), _gm(G.hat));
  brim.position.y = 0.064;
  brim.rotation.x = 0.06;                        // a little down at the front
  head.add(crown, band, brim);
  return head;
}

function makeWalker() {
  const G = GARDENER;
  const g = new THREE.Group();
  const body = new THREE.Group();                // bobs and leans over the feet
  g.add(body);
  const shirt = _gm(G.shirt), trousers = _gm(G.trousers), boots = _gm(G.boots);
  const skin = _gm(G.skin), gloves = _gm(G.gloves);

  // The torso, turned on a lathe: waist, chest, shoulders, flattened front
  // to back, so it reads as a body from the side as well as the front.
  const prof = [[0.135, 0.0], [0.15, 0.08], [0.165, 0.2], [0.18, 0.32],
                [0.182, 0.41], [0.16, 0.465], [0.1, 0.49], [0.05, 0.5]];
  const torso = new THREE.Mesh(new THREE.LatheGeometry(
    prof.map(([r, y]) => new THREE.Vector2(r, y)), 18), shirt);
  torso.scale.set(1.08, 1, 0.68);
  torso.position.y = G.hip + 0.07;
  const chest = new THREE.Group();               // turns against the hips
  chest.add(torso);
  body.add(chest);
  const belt = new THREE.Mesh(new THREE.CylinderGeometry(0.142, 0.142, 0.04, 18),
                              _gm('#3a2c22'));
  belt.scale.set(1.05, 1, 0.7);
  belt.position.y = G.hip + 0.08;
  const hips = new THREE.Mesh(new THREE.SphereGeometry(0.15, 16, 10), trousers);
  hips.scale.set(1.05, 0.62, 0.72);
  hips.position.y = G.hip + 0.03;
  body.add(belt, hips);
  const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.052, 0.09, 10), skin);
  neck.position.y = G.shoulder + 0.07;
  const head = _head(G);
  head.position.y = G.shoulder + 0.18;
  chest.add(neck, head);

  const legs = [], arms = [];
  for (const s of [-1, 1]) {
    // Leg: hip → knee → ankle, a boot under it.
    const hipPivot = new THREE.Group();
    hipPivot.position.set(0.095 * s, G.hip, 0);
    hipPivot.add(_limb(G.thigh, 0.072, trousers));
    const knee = new THREE.Group();
    knee.position.y = -G.thigh;
    knee.add(_limb(G.shin, 0.056, trousers));
    const boot = new THREE.Group();
    boot.position.y = -G.shin;
    const sole = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.075, 0.26), boots);
    sole.position.set(0, -0.045, -0.055);
    const toe = new THREE.Mesh(new THREE.SphereGeometry(0.052, 10, 8), boots);
    toe.scale.set(0.95, 0.72, 1.0);
    toe.position.set(0, -0.05, -0.17);
    boot.add(sole, toe);
    knee.add(boot);
    hipPivot.add(knee);
    body.add(hipPivot);
    legs.push({ pivot: hipPivot, knee: knee, boot: boot, sign: s });

    // Arm: shoulder → elbow → wrist, a rolled sleeve, a glove.
    const shoulder = new THREE.Group();
    shoulder.position.set(G.shoulderX * s, G.shoulder, 0);
    // The shoulder's round, inside the shirt's line, not a pad on top of it.
    const deltoid = new THREE.Mesh(new THREE.SphereGeometry(0.05, 12, 10), shirt);
    deltoid.position.set(-s * 0.008, -0.03, 0);
    shoulder.add(deltoid, _limb(G.upperArm, 0.046, shirt));
    const elbow = new THREE.Group();
    elbow.position.y = -G.upperArm;
    const cuff = new THREE.Mesh(new THREE.CylinderGeometry(0.048, 0.046, 0.05, 10), shirt);
    cuff.position.y = -0.02;                      // the rolled sleeve, below the elbow
    elbow.add(cuff, _limb(G.forearm, 0.038, skin));
    const hand = _glove(s, gloves);
    hand.position.y = -G.forearm;
    elbow.add(hand);
    shoulder.add(elbow);
    chest.add(shoulder);
    arms.push({ pivot: shoulder, elbow: elbow, hand: hand, sign: s });
  }
  g.userData.legs = legs;
  g.userData.arms = arms;
  g.userData.body = body;
  g.userData.chest = chest;
  g.userData.head = head;
  g.userData.walk = 0;                           // 0 standing … 1 walking

  // The net in his right glove (V2.46), hidden until the Net verb is on.
  const right = arms.find((a) => a.sign === 1);
  if (right && typeof makeNet === 'function') {
    const net = makeNet(GARDENER_HOLD.shoulder + GARDENER_HOLD.elbow);
    net.visible = false;
    right.hand.add(net);
    g.userData.net = net;
    g.userData.netArm = right.pivot;
    g.userData.netSwing = 0;
  }
  return g;
}

// ── The walk (poseWalker, from walkStep) ────────────────────────────────────
//
// `stride` is walkStep's phase, two steps a cycle; `moving` whether a key is
// down; `running` with Shift. The figures are a walking adult's, read off
// the gait cycle every physiotherapy text draws: the hip about ±20°, the
// knee folding to about 60° in the swing and near straight at the heel
// strike, the arms about ±20° opposite the legs with the elbow at 15–30°,
// the pelvis lowest in double support.
const GAIT = {
  hip: 0.4, hipRun: 0.6,        // rad, each way
  knee: 1.0, kneeRun: 1.5,      // rad, the most it folds in the swing
  arm: 0.34, armRun: 0.7,
  elbow: 0.22, elbowRun: 1.1,   // the bend held, rad
  bob: 0.035,                   // m, the dip in double support
  twist: 0.09,                  // rad, the shoulders against the hips
};

// The ground one gait cycle (two steps) covers, in metres: each step is the
// chord the legs make at the hips' widest, and a run adds a flight between
// steps. walkStep advances the phase by this, so the feet do not skate.
function strideOf(running) {
  const leg = GARDENER.thigh + GARDENER.shin + 0.08;
  const step = 2 * leg * Math.sin(running ? GAIT.hipRun : GAIT.hip);
  return 2 * step * (running ? 1.35 : 1.0);
}

// One limb's angles at a phase: the numbers the test reads.
function gaitAngles(phase, w, running) {
  const hipA = running ? GAIT.hipRun : GAIT.hip;
  const kneeA = running ? GAIT.kneeRun : GAIT.knee;
  const hip = hipA * Math.sin(phase) * w;
  // The knee folds while the leg swings forward (the hip angle rising),
  // most in mid-swing, and is nearly straight as the heel comes down.
  const swing = Math.max(0, Math.cos(phase));
  const knee = -(0.06 + kneeA * Math.pow(swing, 1.6)) * w;
  // The foot stays flat-ish: the ankle takes back part of the hip and knee.
  const ankle = -(hip + knee) * 0.55;
  return { hip: hip, knee: knee, ankle: ankle };
}

function poseWalker(av, stride, moving, running, dt, t) {
  if (!av || !av.userData.legs || !av.userData.body) return false;
  const u = av.userData;
  // Ease into and out of the walk, so stopping is not a freeze mid-step.
  u.walk += ((moving ? 1 : 0) - u.walk) * Math.min(1, (dt || 0.016) * 6);
  const w = u.walk;
  for (const L of u.legs) {
    const ph = stride + (L.sign > 0 ? 0 : Math.PI);
    const a = gaitAngles(ph, w, running);
    L.pivot.rotation.x = a.hip;
    L.knee.rotation.x = a.knee;
    L.boot.rotation.x = a.ankle;
  }
  const armA = running ? GAIT.armRun : GAIT.arm;
  const elbowA = running ? GAIT.elbowRun : GAIT.elbow;
  const holding = !!(u.net && u.net.visible);
  for (const A of u.arms) {
    // Each arm swings with the opposite leg.
    const ph = stride + (A.sign > 0 ? Math.PI : 0);
    if (holding && A.sign === 1) {
      A.pivot.rotation.set(GARDENER_HOLD.shoulder + 0.05 * Math.sin(stride) * w
                           + (u.netSwing || 0), 0, 0);
      A.elbow.rotation.x = GARDENER_HOLD.elbow;
      continue;
    }
    A.pivot.rotation.set(armA * Math.sin(ph) * w, 0, A.sign * 0.06);
    A.elbow.rotation.x = 0.12 + elbowA * w * (0.6 + 0.4 * Math.max(0, Math.sin(ph)));
  }
  // The body dips in double support and rises over the planted foot, leans
  // into the walk, and the shoulders turn against the hips.
  const c = Math.abs(Math.cos(stride));
  u.body.position.y = -GAIT.bob * (1 - c) * w * (running ? 1.6 : 1);
  u.body.rotation.x = -(running ? 0.12 : 0.04) * w;
  u.chest.rotation.y = GAIT.twist * Math.sin(stride) * w;
  // Standing, he breathes and looks about a little.
  const tt = (t || 0) / 1000;
  u.chest.scale.set(1, 1 + 0.008 * Math.sin(tt * 1.6) * (1 - w), 1);
  if (u.head) u.head.rotation.y = 0.25 * Math.sin(tt * 0.31) * (1 - w);
  return true;
}

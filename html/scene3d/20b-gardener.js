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
  eyes: '#5d4a36',
};

// The pose the net is held in (20-walker.js asks, to hang its bag right): the
// shoulder forward and the elbow bent, so the net is out where he can see it.
const GARDENER_HOLD = { shoulder: 0.42, elbow: 0.55 };

function _gm(hex, flat) {
  return _cmat(hex, { flat: !!flat });
}

// ── A body, lofted (V4.34, F356) ────────────────────────────────────────────
//
// V4.14's gardener had a face, hands and knees, and was still a jointed
// mannequin: every limb one capsule, so a thigh was as thick at the knee as
// at the hip, and each joint showed as a pinch between two rounded ends. The
// owner, again: *"the human that walks"* is among what is furthest from real.
//
// A body is not cylinders. Each part here is LOFTED through cross-sections up
// its length, every section an ellipse with its own width, its own depth to
// the front and to the back, and its own centre: a thigh that tapers to the
// knee, a calf that swells behind the shin, a chest deeper in front than the
// waist under it, shoulders that slope to the neck. A joint is a ball of the
// limb's own girth at the pivot, so a bent knee is a knee and not a gap.
//
// `secs`: [{y, rx, rz, rf?, x?, z?}] bottom to top or top to bottom. `rx` is
// the half-width, `rz` the half-depth behind the centre and `rf` in front of
// it (he faces −z); `x`, `z` move the centre. Smooth-shaded, closed at both
// ends.
function _loft(secs, mat, seg) {
  seg = seg || 16;
  if (secs[0].y > secs[secs.length - 1].y) secs = secs.slice().reverse();
  const pos = [], idx = [];
  for (const s of secs) {
    for (let i = 0; i < seg; i++) {
      const a = (i / seg) * Math.PI * 2, cz = Math.sin(a);
      pos.push((s.x || 0) + Math.cos(a) * s.rx, s.y,
               (s.z || 0) + cz * (cz < 0 ? (s.rf == null ? s.rz : s.rf) : s.rz));
    }
  }
  const n = secs.length;
  for (let r = 0; r < n - 1; r++) {
    for (let i = 0; i < seg; i++) {
      const a = r * seg + i, b = r * seg + (i + 1) % seg, c = a + seg, d = b + seg;
      idx.push(a, c, b, b, c, d);
    }
  }
  // The two ends, each a fan about its section's centre.
  for (const [r, up] of [[0, false], [n - 1, true]]) {
    const s = secs[r], at = pos.length / 3;
    pos.push(s.x || 0, s.y, (s.z || 0) + ((s.rz - (s.rf == null ? s.rz : s.rf)) / 2));
    for (let i = 0; i < seg; i++) {
      const a = r * seg + i, b = r * seg + (i + 1) % seg;
      if (up) idx.push(at, b, a); else idx.push(at, a, b);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(idx);
  g.computeVertexNormals();
  const m = new THREE.Mesh(g, mat);
  m.castShadow = true;
  return m;
}

function _ball(r, mat, sx, sy, sz) {
  const m = new THREE.Mesh(new THREE.SphereGeometry(r, 16, 12), mat);
  if (sx != null) m.scale.set(sx, sy, sz);
  m.castShadow = true;
  return m;
}

// A finger: two joints, each bent a little more than the one before, as a
// relaxed hand's are. Hangs along −y from its knuckle.
function _finger(len, r, mat, curl) {
  const f = new THREE.Group();
  const a = _loft([{ y: 0, rx: r, rz: r }, { y: -len * 0.55, rx: r * 0.92, rz: r * 0.92 }], mat, 8);
  const tip = new THREE.Group();
  tip.position.y = -len * 0.55;
  tip.add(_ball(r * 0.92, mat));
  const b = _loft([{ y: 0, rx: r * 0.92, rz: r * 0.92 },
                   { y: -len * 0.4, rx: r * 0.8, rz: r * 0.8 },
                   { y: -len * 0.45, rx: r * 0.45, rz: r * 0.45 }], mat, 8);
  tip.add(b);
  tip.rotation.z = curl;
  f.add(a, tip);
  return f;
}

// A glove: a palm thicker at the heel of the hand, a thumb across it, four
// fingers of their own lengths curled toward it, and a gauntlet over the
// wrist. Built hanging from the wrist, palm facing in (toward the body's
// midline: `side` is +1 for his right hand).
function _glove(side, mat) {
  const g = new THREE.Group();
  const palm = _loft([{ y: 0.0, rx: 0.017, rz: 0.03 },
                      { y: -0.03, rx: 0.018, rz: 0.04 },
                      { y: -0.075, rx: 0.015, rz: 0.043 },
                      { y: -0.095, rx: 0.011, rz: 0.04 }], mat, 12);
  g.add(palm);
  const lens = [0.07, 0.08, 0.074, 0.058];       // index … little
  for (let f = 0; f < 4; f++) {
    const finger = _finger(lens[f], 0.0092 - (f === 3 ? 0.0012 : 0), mat, -side * 0.5);
    finger.position.set(0, -0.092, -0.031 + f * 0.0205);
    finger.rotation.z = -side * (0.32 + f * 0.05);   // curled in, toward the palm
    finger.rotation.x = (f - 1.5) * 0.05;            // and a little fanned
    g.add(finger);
  }
  const thumb = _finger(0.058, 0.0108, mat, -side * 0.3);
  thumb.position.set(-side * 0.01, -0.03, -0.04);
  thumb.rotation.set(0.6, 0, -side * 0.4);           // forward and in, across it
  g.add(thumb);
  // The gauntlet, wider at its open end, a seam's welt round it.
  const cuff = _loft([{ y: 0.055, rx: 0.036, rz: 0.04 }, { y: 0.03, rx: 0.033, rz: 0.037 },
                      { y: -0.005, rx: 0.026, rz: 0.034 }], mat, 12);
  const welt = new THREE.Mesh(new THREE.TorusGeometry(0.038, 0.004, 6, 16), mat);
  welt.rotation.x = Math.PI / 2;
  welt.scale.set(0.95, 1.05, 1);
  welt.position.y = 0.055;
  g.add(cuff, welt);
  return g;
}

// The head as a head: one surface shaped from a ball, not a ball with a
// second ball for a jaw. For a direction (x, y, z) out from its centre the
// skull is widest above the ears and deepest behind them, the face is flatter
// than the back, the jaw narrows from the cheekbones to a chin that comes
// forward, the brow stands over two shallow sockets, and the temples are a
// little hollow. Each of those is one term below, in metres.
function _headShape(x, y, z) {
  let rx = 0.077, ry = 0.118, rz = 0.094;
  if (z > 0) rz *= 1.06;                              // the back of the skull
  else rz *= 0.93;                                    // a face is flatter
  if (y > 0) { rx *= 1 + 0.03 * y; }                  // the cranium, a little wider
  else {
    const t = -y;                                     // 0 at the eyes … 1 at the chin
    rx *= 1 - 0.36 * Math.pow(t, 1.5);                // jaw narrowing to the chin
    if (z > 0) rz *= 1 - 0.42 * Math.pow(t, 1.3);     // the skull's base into the neck
    ry *= 1 - 0.07 * (z > 0 ? z : 0);                 // the nape higher than the chin
  }
  let px = x * rx, py = y * ry, pz = z * rz;
  if (z < 0) {
    const f = -z;
    // The chin and the mouth's muzzle come forward of the eyes' plane.
    const chin = Math.exp(-Math.pow((y + 0.82) / 0.2, 2)) * Math.exp(-Math.pow(x / 0.4, 2));
    pz -= 0.011 * chin * f;
    const muzzle = Math.exp(-Math.pow((y + 0.5) / 0.22, 2)) * Math.exp(-Math.pow(x / 0.34, 2));
    pz -= 0.006 * muzzle * f;
    // The brow ridge, over …
    const brow = Math.exp(-Math.pow((y - 0.2) / 0.1, 2)) * Math.exp(-Math.pow(x / 0.7, 2));
    pz -= 0.004 * brow * f;
    // … the two sockets.
    for (const s of [-1, 1]) {
      const d = Math.hypot((x - s * 0.37) / 0.2, (y - 0.03) / 0.13);
      pz += 0.008 * Math.exp(-d * d) * f;
    }
    // Cheekbones.
    for (const s of [-1, 1]) {
      const d = Math.hypot((x - s * 0.62) / 0.22, (y + 0.2) / 0.18);
      px += s * 0.003 * Math.exp(-d * d);
    }
  }
  return [px, py, pz];
}

function _skull(mat, grow) {
  const g = new THREE.SphereGeometry(1, 36, 28);
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const v = _headShape(p.getX(i), p.getY(i), p.getZ(i));
    p.setXYZ(i, v[0] * (grow || 1), v[1] * (grow || 1), v[2] * (grow || 1));
  }
  g.computeVertexNormals();
  const m = new THREE.Mesh(g, mat);
  m.castShadow = true;
  return m;
}

// A thin curved strip of something (a brow, a lip's line): a tube through
// three points.
function _arc(pts, r, mat) {
  const curve = new THREE.CatmullRomCurve3(pts.map((q) => new THREE.Vector3(q[0], q[1], q[2])));
  return new THREE.Mesh(new THREE.TubeGeometry(curve, 10, r, 6, false), mat);
}

// Straw, woven: rings round the hat and the strands across them, on a canvas.
let _STRAW = null;
function _strawTexture() {
  if (_STRAW) return _STRAW;
  const s = 128, cv = document.createElement('canvas');
  cv.width = cv.height = s;
  const c = cv.getContext('2d');
  c.fillStyle = '#dcc48e'; c.fillRect(0, 0, s, s);
  for (let y = 0; y < s; y += 8) {
    for (let x = 0; x < s; x += 8) {
      const odd = ((x + y) / 8) & 1;
      c.fillStyle = odd ? 'rgba(120,92,44,0.28)' : 'rgba(255,244,210,0.3)';
      c.fillRect(x, y + 1, 8, 3);
      c.fillStyle = 'rgba(96,72,34,0.22)';
      c.fillRect(x + (odd ? 0 : 4), y, 1, 8);
    }
    c.fillStyle = 'rgba(90,66,30,0.3)';
    c.fillRect(0, y + 7, s, 1);
  }
  _STRAW = new THREE.CanvasTexture(cv);
  _STRAW.wrapS = _STRAW.wrapT = THREE.RepeatWrapping;
  _STRAW.repeat.set(18, 9);
  if ('colorSpace' in _STRAW) _STRAW.colorSpace = THREE.SRGBColorSpace;
  return _STRAW;
}

function _head(G) {
  const head = new THREE.Group();
  const skin = _gm(G.skin);
  const hairM = _gm(G.hair);
  head.add(_skull(skin));
  for (const s of [-1, 1]) {
    // An eye is a ball in a socket, most of it behind the lids: the white, an
    // iris with a pupil in it, a lid over the top third and a lash line.
    const eye = new THREE.Group();
    eye.position.set(s * 0.0305, 0.006, -0.0665);
    eye.add(_ball(0.0118, _cmat('#efeae2')));
    // Caps of the ball itself, so they lie on it from any side.
    const cap = (r, half, mat) => {
      const m = new THREE.Mesh(new THREE.SphereGeometry(r, 16, 5, 0, Math.PI * 2, 0, half), mat);
      m.rotation.x = -Math.PI / 2;                // the cap's pole to the front
      return m;
    };
    const iris = cap(0.01192, 0.5, _cmat(G.eyes));
    const pupil = cap(0.01202, 0.21, _cmat('#14100e'));
    const glint = new THREE.Mesh(new THREE.SphereGeometry(0.0011, 6, 4),
                                 new THREE.MeshBasicMaterial({ color: 0xffffff }));
    glint.position.set(-0.0022, 0.0026, -0.0118);
    const lid = new THREE.Mesh(
      new THREE.SphereGeometry(0.0128, 14, 8, 0, Math.PI * 2, 0, Math.PI * 0.36), skin);
    lid.rotation.x = -0.2;                        // over the top of the eye, to the front
    const under = new THREE.Mesh(
      new THREE.SphereGeometry(0.0126, 14, 6, 0, Math.PI * 2, Math.PI * 0.76, Math.PI * 0.24), skin);
    under.rotation.x = 0.1;
    const lash = _arc([[-0.0108, 0.0022, -0.0072], [0, 0.0072, -0.0108], [0.0108, 0.0022, -0.0072]],
                      0.0009, _cmat('#2b2320'));
    eye.add(iris, pupil, glint, lid, under, lash);
    head.add(eye);
    // A brow: thicker toward the nose, thinning and falling to the temple.
    const brow = _arc([[s * 0.012, 0.027, -0.0885], [s * 0.032, 0.0315, -0.0865],
                       [s * 0.052, 0.0245, -0.0745]], 0.0026, hairM);
    brow.scale.y = 0.8;
    head.add(brow);
    // An ear: the rim, the hollow inside it, the lobe.
    const ear = new THREE.Group();
    ear.position.set(s * 0.0775, -0.006, 0.006);
    const rim = new THREE.Mesh(new THREE.TorusGeometry(0.02, 0.0062, 8, 16), skin);
    rim.scale.set(0.72, 1.12, 0.5);
    const bowl = _ball(0.0185, _cmat('#a8715a'), 0.5, 1.0, 0.24);
    const lobe = _ball(0.0085, skin, 0.9, 1.0, 0.6);
    lobe.position.set(0, -0.024, 0);
    ear.add(rim, bowl, lobe);
    ear.rotation.y = s * (Math.PI / 2 - 0.42);    // standing a little off the head
    ear.rotation.z = -s * 0.1;
    head.add(ear);
  }
  // The nose: a bridge from between the brows, widening to the tip, the two
  // wings of the nostrils beside it.
  const nose = _loft([{ y: 0.03, rx: 0.0075, rz: 0.004, rf: 0.004, z: -0.087 },
                      { y: 0.008, rx: 0.0088, rz: 0.004, rf: 0.0105, z: -0.089 },
                      { y: -0.016, rx: 0.0115, rz: 0.004, rf: 0.019, z: -0.09 },
                      { y: -0.028, rx: 0.0125, rz: 0.004, rf: 0.0225, z: -0.09 },
                      { y: -0.036, rx: 0.0105, rz: 0.004, rf: 0.0135, z: -0.09 }], skin, 12);
  head.add(nose);
  for (const s of [-1, 1]) {
    const wing = _ball(0.0072, skin, 1.0, 0.8, 1.0);
    wing.position.set(s * 0.0128, -0.0295, -0.0965);
    head.add(wing);
  }
  // The mouth: an upper lip with its bow, a fuller lower one, the line
  // between them turned up a little at the corners. He likes it out here.
  const lipM = _cmat('#a9705f');
  const upper = _arc([[-0.021, -0.0575, -0.0855], [-0.008, -0.0545, -0.0965], [0, -0.0558, -0.0985],
                      [0.008, -0.0545, -0.0965], [0.021, -0.0575, -0.0855]], 0.0024, lipM);
  upper.scale.y = 0.75;
  upper.position.y = -0.0142;
  const lower = _arc([[-0.017, -0.0595, -0.0865], [0, -0.0645, -0.0972], [0.017, -0.0595, -0.0865]],
                     0.0032, lipM);
  lower.scale.y = 0.8;
  lower.position.y = -0.0125;
  const seam = _arc([[-0.0225, -0.0585, -0.0865], [0, -0.0612, -0.0995], [0.0225, -0.0585, -0.0865]],
                    0.0011, _cmat('#5f3a33'));
  head.add(upper, lower, seam);
  // Hair: over the skull behind the hairline and down to the nape, close at
  // the sides in front of the ears. The hat covers the crown.
  const hairG = new THREE.SphereGeometry(1, 36, 28);
  {
    const p = hairG.attributes.position, keep = [];
    const ix = hairG.index.array;
    const inHair = (i) => {
      const x = p.getX(i), y = p.getY(i), z = p.getZ(i);
      if (y < -0.52) return false;                              // the nape's edge
      if (z < -0.52 && y < 0.62) return false;                  // the face
      if (z < -0.05 && y < 0.02 && Math.abs(x) < 0.97) return false;   // in front of the ear
      if (Math.abs(x) > 0.86 && y < 0.16 && y > -0.3 && z < 0.35) return false;  // the ear itself
      return true;
    };
    for (let t = 0; t < ix.length; t += 3) {
      if (inHair(ix[t]) && inHair(ix[t + 1]) && inHair(ix[t + 2])) keep.push(ix[t], ix[t + 1], ix[t + 2]);
    }
    for (let i = 0; i < p.count; i++) {
      const v = _headShape(p.getX(i), p.getY(i), p.getZ(i));
      // Thicker at the back and over the top than at the temples.
      const k = 1.045 + 0.03 * Math.max(0, p.getZ(i));
      p.setXYZ(i, v[0] * k, v[1] * k, v[2] * k);
    }
    hairG.setIndex(keep);
    hairG.computeVertexNormals();
  }
  head.add(new THREE.Mesh(hairG, hairM));
  // A wide-brimmed straw sun hat: the crown and the brim one turned surface,
  // the brim dipping front and back, a band round the crown.
  const straw = _gm(G.hat);
  straw.map = _strawTexture();
  straw.color.set('#ffffff');
  straw.emissive.set(G.hat).multiplyScalar(0.18);
  straw.side = THREE.DoubleSide;
  const hp = [[0.232, 0.052], [0.2, 0.06], [0.15, 0.068], [0.108, 0.074], [0.098, 0.082],
              [0.094, 0.12], [0.088, 0.158], [0.07, 0.172], [0.04, 0.168], [0.0, 0.164]];
  const hatG = new THREE.LatheGeometry(hp.map(([r, y]) => new THREE.Vector2(r, y)), 36);
  {
    const p = hatG.attributes.position;           // the brim's dip, front and back
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), z = p.getZ(i), r = Math.hypot(x, z);
      if (r > 0.11) p.setY(i, p.getY(i) - 0.03 * Math.pow((r - 0.11) / 0.12, 1.4) * (z * z) / (r * r)
                                       + 0.012 * Math.pow((r - 0.11) / 0.12, 1.4) * (x * x) / (r * r));
    }
    hatG.computeVertexNormals();
  }
  const hat = new THREE.Mesh(hatG, straw);
  hat.castShadow = true;
  hat.scale.set(0.96, 1, 1.06);
  hat.rotation.x = 0.07;                          // a little down at the front
  hat.position.set(0, 0.014, 0.004);
  const band = new THREE.Mesh(new THREE.CylinderGeometry(0.0965, 0.1, 0.026, 28, 1, true),
                              _gm(G.hatBand));
  band.scale.set(0.96, 1, 1.06);
  band.rotation.x = 0.07;
  band.position.set(0, 0.11, 0.011);
  head.add(hat, band);
  return head;
}

function makeWalker() {
  const G = GARDENER;
  const g = new THREE.Group();
  const body = new THREE.Group();                // bobs and leans over the feet
  g.add(body);
  const shirt = _gm(G.shirt), trousers = _gm(G.trousers), boots = _gm(G.boots);
  const skin = _gm(G.skin), gloves = _gm(G.gloves);
  const leather = _gm('#3a2c22'), sole = _gm('#2a211c');
  const trim = _cmat(G.shirt);
  trim.color.multiplyScalar(0.88);               // a seam, a placket: the cloth doubled

  // The trunk in two lofts, as it is clothed: the pelvis in the trousers, the
  // chest in the shirt. Deeper in front at the chest, behind at the seat.
  const H = G.hip;
  const pelvis = _loft([{ y: H - 0.115, rx: 0.07, rz: 0.062, rf: 0.058 },
                        { y: H - 0.075, rx: 0.15, rz: 0.108, rf: 0.092 },
                        { y: H - 0.02, rx: 0.17, rz: 0.122, rf: 0.098 },
                        { y: H + 0.05, rx: 0.168, rz: 0.118, rf: 0.1 },
                        { y: H + 0.11, rx: 0.153, rz: 0.104, rf: 0.1 }], trousers, 20);
  body.add(pelvis);
  const chest = new THREE.Group();               // turns against the hips
  const torso = _loft([{ y: H + 0.085, rx: 0.156, rz: 0.106, rf: 0.103 },
                       { y: H + 0.14, rx: 0.151, rz: 0.1, rf: 0.1 },
                       { y: H + 0.21, rx: 0.152, rz: 0.1, rf: 0.102 },
                       { y: H + 0.3, rx: 0.166, rz: 0.108, rf: 0.112 },
                       { y: H + 0.39, rx: 0.181, rz: 0.116, rf: 0.123 },
                       { y: H + 0.46, rx: 0.184, rz: 0.115, rf: 0.116 },
                       { y: H + 0.515, rx: 0.178, rz: 0.104, rf: 0.096 },
                       { y: H + 0.552, rx: 0.126, rz: 0.09, rf: 0.076 },
                       { y: H + 0.578, rx: 0.07, rz: 0.066, rf: 0.056 }], shirt, 24);
  chest.add(torso);
  body.add(chest);
  // The shirt's front: a placket with its buttons, a pocket, and a collar
  // open at the throat.
  const placket = _loft([{ y: H + 0.1, rx: 0.014, rz: 0, rf: 0.105 },
                         { y: H + 0.21, rx: 0.014, rz: 0, rf: 0.1045 },
                         { y: H + 0.3, rx: 0.014, rz: 0, rf: 0.1145 },
                         { y: H + 0.39, rx: 0.014, rz: 0, rf: 0.1255 },
                         { y: H + 0.46, rx: 0.014, rz: 0, rf: 0.1185 },
                         { y: H + 0.5, rx: 0.014, rz: 0, rf: 0.105 }], trim, 8);
  chest.add(placket);
  const button = _cmat('#e6dcc4');
  for (const [y, z] of [[0.15, 0.1035], [0.25, 0.109], [0.35, 0.122], [0.44, 0.123]]) {
    const b = new THREE.Mesh(new THREE.CylinderGeometry(0.0062, 0.0062, 0.003, 10), button);
    b.rotation.x = Math.PI / 2;
    b.position.set(0, H + y, -z - 0.001);
    chest.add(b);
  }
  const pocket = new THREE.Mesh(new THREE.BoxGeometry(0.07, 0.075, 0.004), trim);
  pocket.position.set(0.092, H + 0.375, -0.111);
  pocket.rotation.y = -0.42;
  pocket.rotation.x = -0.03;
  chest.add(pocket);
  for (const s of [-1, 1]) {                     // the collar's two points
    const wingG = new THREE.BufferGeometry();
    wingG.setAttribute('position', new THREE.Float32BufferAttribute([
      0.01 * s, 0.556, -0.082,  0.074 * s, 0.562, -0.062,  0.06 * s, 0.502, -0.1,
      0.012 * s, 0.496, -0.106], 3));
    wingG.setIndex(s > 0 ? [0, 1, 2, 0, 2, 3] : [0, 2, 1, 0, 3, 2]);
    wingG.computeVertexNormals();
    const wing = new THREE.Mesh(wingG, trim);
    wing.material.side = THREE.DoubleSide;
    wing.position.y = H;
    chest.add(wing);
  }
  // The belt, over where the shirt goes into the trousers, and its buckle.
  const belt = _loft([{ y: H + 0.073, rx: 0.16, rz: 0.11, rf: 0.106 },
                      { y: H + 0.112, rx: 0.158, rz: 0.108, rf: 0.105 }], leather, 20);
  const buckle = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.034, 0.008),
                                _cmat('#b9b3a4', { metal: true }));
  buckle.position.set(0, H + 0.092, -0.107);
  body.add(belt, buckle);
  // The neck, leaning forward to the head as a neck does, and the hollow of
  // the throat in the open collar.
  const neck = _loft([{ y: G.shoulder + 0.045, rx: 0.056, rz: 0.058, rf: 0.05, z: 0.008 },
                      { y: G.shoulder + 0.1, rx: 0.05, rz: 0.054, rf: 0.047, z: 0.002 },
                      { y: G.shoulder + 0.15, rx: 0.052, rz: 0.058, rf: 0.046, z: -0.004 }], skin, 14);
  const head = _head(G);
  head.position.set(0, G.shoulder + 0.2, -0.012);
  chest.add(neck, head);

  const legs = [], arms = [];
  for (const s of [-1, 1]) {
    // Leg: hip → knee → ankle, a boot under it. The thigh tapers to the
    // knee; the calf is behind the shin and a third of the way down it.
    const hipPivot = new THREE.Group();
    hipPivot.position.set(0.092 * s, G.hip, 0);
    hipPivot.add(_loft([{ y: 0.04, rx: 0.07, rz: 0.09, rf: 0.08, x: s * 0.006 },
                        { y: -0.04, rx: 0.086, rz: 0.094, rf: 0.086 },
                        { y: -0.17, rx: 0.078, rz: 0.084, rf: 0.08 },
                        { y: -0.31, rx: 0.064, rz: 0.066, rf: 0.066 },
                        { y: -G.thigh, rx: 0.058, rz: 0.058, rf: 0.06 }], trousers, 16));
    const knee = new THREE.Group();
    knee.position.y = -G.thigh;
    knee.add(_ball(0.059, trousers, 1, 1, 1.02));
    knee.add(_loft([{ y: 0, rx: 0.057, rz: 0.058, rf: 0.058 },
                    { y: -0.1, rx: 0.058, rz: 0.07, rf: 0.05 },
                    { y: -0.2, rx: 0.053, rz: 0.064, rf: 0.046 },
                    { y: -0.32, rx: 0.047, rz: 0.052, rf: 0.045 },
                    { y: -G.shin + 0.035, rx: 0.05, rz: 0.056, rf: 0.05 }], trousers, 16));
    // A work boot: the shaft the trouser leg falls over, the foot longer
    // than it is wide and lower at the toe, a sole with a heel under it.
    const boot = new THREE.Group();
    boot.position.y = -G.shin;
    boot.add(_loft([{ y: 0.075, rx: 0.044, rz: 0.05, rf: 0.044 },
                    { y: 0.0, rx: 0.045, rz: 0.052, rf: 0.047 },
                    { y: -0.04, rx: 0.046, rz: 0.056, rf: 0.05 }], boots, 14));
    const foot = _loft([{ y: -0.072, rx: 0.028, rz: 0.012, rf: 0.02, z: -0.04 },
                        { y: -0.058, rx: 0.043, rz: 0.04, rf: 0.026, z: -0.04 },
                        { y: -0.01, rx: 0.048, rz: 0.058, rf: 0.026, z: -0.04 },
                        { y: 0.06, rx: 0.05, rz: 0.04, rf: 0.026, z: -0.04 },
                        { y: 0.13, rx: 0.053, rz: 0.026, rf: 0.026, z: -0.04 },
                        { y: 0.18, rx: 0.049, rz: 0.024, rf: 0.026, z: -0.04 },
                        { y: 0.207, rx: 0.03, rz: 0.014, rf: 0.02, z: -0.042 }], boots, 14);
    foot.geometry.rotateX(-Math.PI / 2);           // loft's y → forward, its z → up
    const tread = _loft([{ y: -0.076, rx: 0.03, rz: 0.004, rf: 0.014, z: -0.066 },
                         { y: -0.058, rx: 0.046, rz: 0.004, rf: 0.014, z: -0.066 },
                         { y: 0.06, rx: 0.053, rz: 0.004, rf: 0.014, z: -0.066 },
                         { y: 0.14, rx: 0.056, rz: 0.004, rf: 0.012, z: -0.068 },
                         { y: 0.19, rx: 0.05, rz: 0.004, rf: 0.011, z: -0.069 },
                         { y: 0.212, rx: 0.03, rz: 0.004, rf: 0.009, z: -0.07 }], sole, 14);
    tread.geometry.rotateX(-Math.PI / 2);
    boot.add(foot, tread);
    knee.add(boot);
    hipPivot.add(knee);
    hipPivot.rotation.y = -s * 0.1;                // the feet a little turned out
    body.add(hipPivot);
    legs.push({ pivot: hipPivot, knee: knee, boot: boot, sign: s });

    // Arm: shoulder → elbow → wrist, a rolled sleeve, a glove. The shoulder
    // is round under the shirt; the forearm thickest below the elbow and
    // flat at the wrist.
    const shoulder = new THREE.Group();
    shoulder.position.set(G.shoulderX * s, G.shoulder, 0);
    shoulder.add(_loft([{ y: 0.012, rx: 0.012, rz: 0.018, x: -s * 0.034 },
                        { y: 0.006, rx: 0.03, rz: 0.038, x: -s * 0.026 },
                        { y: -0.012, rx: 0.046, rz: 0.052, x: -s * 0.012 },
                        { y: -0.05, rx: 0.053, rz: 0.057 },
                        { y: -0.17, rx: 0.046, rz: 0.05 },
                        { y: -G.upperArm, rx: 0.042, rz: 0.044 }], shirt, 14));
    const elbow = new THREE.Group();
    elbow.position.y = -G.upperArm;
    elbow.add(_ball(0.043, shirt));
    // The rolled sleeve, a thick ring just below the elbow.
    const roll = new THREE.Mesh(new THREE.TorusGeometry(0.041, 0.011, 8, 18), trim);
    roll.rotation.x = Math.PI / 2;
    roll.position.y = -0.045;
    elbow.add(roll);
    elbow.add(_loft([{ y: -0.02, rx: 0.039, rz: 0.041 },
                     { y: -0.08, rx: 0.039, rz: 0.042 },
                     { y: -0.17, rx: 0.031, rz: 0.034 },
                     { y: -G.forearm + 0.01, rx: 0.023, rz: 0.029 }], skin, 12));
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
  // Whatever turns, and the net, which comes and goes: the rest is one drawing between two of them (07d-figures.js, V4.92).
  const turns = [body, chest, head, ...legs.flatMap((l) => [l.pivot, l.knee, l.boot]), ...arms.flatMap((a) => [a.pivot, a.elbow])];
  if (g.userData.net) turns.push(g.userData.net);
  if (typeof figureJoined === 'function') figureJoined(g, turns);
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
  sway: 0.016,                  // m, the hips over the planted foot
  tip: 0.025,                   // rad, the pelvis dropping on the swing side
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
  // The weight goes over the planted foot (V4.34): the hips a little to that
  // side and tipped, as they are in anybody's walk.
  u.body.position.x = -GAIT.sway * Math.sin(stride) * w;
  u.body.rotation.z = GAIT.tip * Math.sin(stride) * w;
  u.chest.rotation.y = GAIT.twist * Math.sin(stride) * w;
  // Standing, he breathes and looks about a little.
  const tt = (t || 0) / 1000;
  u.chest.scale.set(1, 1 + 0.008 * Math.sin(tt * 1.6) * (1 - w), 1);
  if (u.head) u.head.rotation.y = 0.25 * Math.sin(tt * 0.31) * (1 - w);
  return true;
}

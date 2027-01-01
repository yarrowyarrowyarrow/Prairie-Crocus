// Part of the Prairie Crocus 3D viewer. Loaded as an ordered CLASSIC
// script by the bootstrap in scene3d.html (the list is scene3d/chunks.js) —
// it shares the global scope with its siblings, so load ORDER is dependency
// order. Do not add ES `import`/`export` here.

// ── The insect you fly as, built as an insect (V4.34, F357) ─────────────────
// Design principle P5 (perception is constructed, not received: make the
// invisible ecology visible) — see docs/DESIGN_PHILOSOPHY.md.
//
// The owner, 19 December 2026: *"the insect you fly as"* is among what is
// furthest from real. Photographed close (docs/plans/V4.34), the bee was six
// spheres in a row with two clear discs for wings and two sticks for
// antennae; the butterfly a black capsule on four flat circles. Both were
// drawn in V2.12 to be seen an arm's length away and a thumb high, and the
// fly view has since put the camera two body lengths behind them, life size,
// among flowers drawn petal by petal.
//
// So each is built here from the parts a person would name with one in hand.
//
// A BEE: a head wider than it is long with a compound eye down each side, the
// three simple eyes between them, elbowed antennae (a scape, then the
// flagellum bent forward) and mandibles; a round thorax in a coat of hair; a
// waist; an abdomen of six overlapping plates, each its own colour where the
// species' bands are recorded (`band_colours`, schema v58) and each in its
// own hair; two pairs of wings, the fore long and the hind short behind it,
// clear membrane with the veins a bee's wing has; six jointed legs, the hind
// pair with the flat plate pollen is carried on.
//
// A BUTTERFLY or MOTH: forewings that are triangles and hindwings that are
// fans, cut to the species' recorded outline (`wing_shape`: rounded, broad,
// narrow, angular, falcate, tailed), painted with veins, a dark margin with
// its row of pale spots, and the marks of its genus (`wings`, 06ca-lepwings.js;
// its record's `wing_pattern` where nobody has looked at the genus); a
// furred body in three parts; clubbed antennae on a butterfly, feathered on a
// moth; a coiled tongue; legs.
//
// What is recorded is drawn as recorded. What nothing records (how many hairs,
// where exactly a vein forks, the place of each spot) is a stated estimate
// here, the same for every species, and never a claim about one of them (P9).
//
// The contract 06-fly.js and 07-wildlife.js hold, unchanged: the body lies
// along z with the head at −z; `userData.wings` is [{pivot, sign}] and
// `userData.flap` the beat flapWings reads; the group's own scale is set
// last. New: `userData.core` is what is measured for life size (a bee's body
// without its antennae and legs, which are not part of a body length).
//
// These are the one you fly as. The insects of the yard are built by their form
// (21b-insects.js to 21f-scalewings.js, V5.30); a butterfly's wings are the same
// painter's in both (06ca-lepwings.js). `lod` 0 is the same animal with a tenth of
// the hair.

const FLYER = {
  hairs: 3000,           // on a bumblebee's head, thorax and abdomen, drawn
  hairsFar: 260,         // … at `lod` 0, seen from across the yard
  hairLen: 0.13,         // in the unit frame below, where a thorax is 0.5 across
};

function _flyMat(hex, opts) {
  opts = opts || {};
  const c = new THREE.Color(hex);
  return new THREE.MeshStandardMaterial(Object.assign({
    color: c, roughness: 0.78, metalness: 0.0,
    // Lit, and lifted a little so the flyer reads with the sun behind it.
    emissive: c.clone().multiplyScalar(0.22), emissiveIntensity: 0.6,
  }, opts));
}

// An ellipsoid.
function _flyBall(rx, ry, rz, mat, seg) {
  const m = new THREE.Mesh(new THREE.SphereGeometry(1, seg || 18, (seg || 18) * 0.7 | 0), mat);
  m.scale.set(rx, ry, rz);
  return m;
}

// A tube through points, tapering from r0 to r1.
function _flyTube(pts, r0, r1, mat, sides) {
  const curve = new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(p[0], p[1], p[2])));
  const n = Math.max(4, pts.length * 3), k = sides || 6;
  const g = new THREE.TubeGeometry(curve, n, 1, k, false);
  // TubeGeometry is one radius; pull each ring in to its own.
  const pos = g.attributes.position, c = new THREE.Vector3();
  for (let i = 0; i <= n; i++) {
    curve.getPointAt(i / n, c);
    const r = r0 + (r1 - r0) * (i / n);
    for (let j = 0; j <= k; j++) {
      const a = i * (k + 1) + j;
      pos.setXYZ(a, c.x + (pos.getX(a) - c.x) * r, c.y + (pos.getY(a) - c.y) * r,
                 c.z + (pos.getZ(a) - c.z) * r);
    }
  }
  g.computeVertexNormals();
  return new THREE.Mesh(g, mat);
}

// A coat of hair over an ellipsoid: `n` fine tapering hairs standing out from
// the surface and laid back toward the tail, each a little off its
// neighbour's colour. `colourAt(x, y, z)` is the hair colour at a point (a
// tergite's own); `keep(x, y, z)` leaves a place bare. One instanced mesh.
const _FLY_HAIR_GEO = (function () {
  const g = new THREE.ConeGeometry(1, 1, 3, 1, true);
  g.translate(0, 0.5, 0);                         // its root at the origin, up +y
  // Dark at the root and pale at the tip, as a coat of hair is: the tips
  // catch the light and the roots are in each other's shade.
  const p = g.attributes.position, col = [];
  for (let i = 0; i < p.count; i++) { const v = 0.5 + 0.7 * p.getY(i); col.push(v, v, v); }
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  return g;
})();
let _FLY_HAIR_MAT = null;
function _flyHair(centre, radii, n, len, colourAt, keep, seed) {
  if (!_FLY_HAIR_MAT) {
    _FLY_HAIR_MAT = new THREE.MeshStandardMaterial({ roughness: 1.0, metalness: 0.0,
      vertexColors: true, emissive: 0x2a2416, emissiveIntensity: 0.35 });
  }
  const mesh = new THREE.InstancedMesh(_FLY_HAIR_GEO, _FLY_HAIR_MAT, n);
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0);
  const d = new THREE.Vector3(), p = new THREE.Vector3(), s = new THREE.Vector3();
  const c = new THREE.Color();
  let k = (seed || 7) >>> 0;
  const rnd = () => ((k = (k * 1664525 + 1013904223) >>> 0) / 4294967296);
  let made = 0;
  for (let i = 0; i < n; i++) {
    // Evenly over the ball (a Fibonacci lattice), then shaken.
    const y = 1 - 2 * ((i + 0.5) / n), r = Math.sqrt(Math.max(0, 1 - y * y));
    const a = i * 2.39996 + rnd() * 0.5;
    const ux = Math.cos(a) * r, uy = y, uz = Math.sin(a) * r;
    if (keep && !keep(ux, uy, uz)) continue;
    p.set(centre[0] + ux * radii[0], centre[1] + uy * radii[1], centre[2] + uz * radii[2]);
    // Out along the surface's normal, and laid back toward the tail.
    d.set(ux / radii[0], uy / radii[1], uz / radii[2]).normalize();
    d.z += 0.55 + rnd() * 0.3; d.y += 0.12; d.x += (rnd() - 0.5) * 0.4;
    d.normalize();
    q.setFromUnitVectors(up, d);
    const L = len * (0.65 + 0.7 * rnd());
    s.set(L * 0.07, L, L * 0.07);
    m.compose(p, q, s);
    mesh.setMatrixAt(made, m);
    c.set(colourAt(ux, uy, uz));
    const j = 0.82 + rnd() * 0.36;                 // no two hairs one colour
    mesh.setColorAt(made, c.multiplyScalar(j));
    made++;
  }
  mesh.count = made;
  mesh.instanceMatrix.needsUpdate = true;
  if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  return mesh;
}

// ── a wing's membrane, painted ──────────────────────────────────────────────

// A bee's wing on a canvas: clear membrane, a dark thick front edge with its
// stigma, and the veins that close the cells behind it. The outline is the
// canvas's alpha. `fore`: the long front wing, else the short hind one.
// Root at the left middle, tip at the right.
const _BEE_WING_TEX = {};
function _beeWingTexture(fore, tint) {
  const key = (fore ? 'f' : 'h') + (tint || 'clear');
  if (_BEE_WING_TEX[key]) return _BEE_WING_TEX[key];
  const W = 256, H = 96, cv = document.createElement('canvas');
  cv.width = W; cv.height = H;
  const g = cv.getContext('2d');
  // The outline: narrow at the root, widest two thirds out, a rounded tip.
  const out = () => {
    g.beginPath();
    g.moveTo(4, H * 0.5);
    if (fore) {
      g.bezierCurveTo(W * 0.3, H * 0.3, W * 0.62, H * 0.06, W * 0.86, H * 0.1);
      g.bezierCurveTo(W * 0.99, H * 0.16, W * 1.0, H * 0.5, W * 0.93, H * 0.7);
      g.bezierCurveTo(W * 0.78, H * 0.98, W * 0.5, H * 0.92, W * 0.3, H * 0.76);
      g.bezierCurveTo(W * 0.16, H * 0.66, W * 0.06, H * 0.58, 4, H * 0.5);
    } else {
      g.bezierCurveTo(W * 0.25, H * 0.24, W * 0.6, H * 0.14, W * 0.84, H * 0.26);
      g.bezierCurveTo(W * 0.98, H * 0.36, W * 0.98, H * 0.6, W * 0.84, H * 0.76);
      g.bezierCurveTo(W * 0.6, H * 0.96, W * 0.28, H * 0.86, 4, H * 0.5);
    }
    g.closePath();
  };
  out();
  const body = tint === 'smoky' ? 'rgba(74,62,50,0.5)'
    : tint === 'amber' ? 'rgba(196,150,74,0.4)' : 'rgba(214,226,232,0.22)';
  g.fillStyle = body; g.fill();
  g.save(); g.clip();
  // A sheen across the membrane, as a wing in the sun has.
  const sh = g.createLinearGradient(0, 0, W, H);
  sh.addColorStop(0.0, 'rgba(255,255,255,0.0)');
  sh.addColorStop(0.45, 'rgba(255,255,255,0.26)');
  sh.addColorStop(0.6, 'rgba(190,230,255,0.12)');
  sh.addColorStop(1.0, 'rgba(255,255,255,0.0)');
  g.fillStyle = sh; g.fillRect(0, 0, W, H);
  const vein = (pts, w) => {
    g.lineWidth = w; g.beginPath(); g.moveTo(pts[0] * W, pts[1] * H);
    for (let i = 2; i < pts.length; i += 2) g.lineTo(pts[i] * W, pts[i + 1] * H);
    g.stroke();
  };
  g.strokeStyle = 'rgba(46,34,24,0.92)'; g.lineCap = 'round'; g.lineJoin = 'round';
  if (fore) {
    vein([0.02, 0.5, 0.3, 0.3, 0.6, 0.12, 0.84, 0.12], 3.4);          // the front edge
    vein([0.02, 0.52, 0.3, 0.42, 0.52, 0.34, 0.66, 0.3], 2.2);        // the long vein behind it
    vein([0.02, 0.54, 0.26, 0.6, 0.44, 0.66, 0.6, 0.74], 2.0);        // the hind long vein
    vein([0.3, 0.42, 0.34, 0.6], 1.6);                                // cross veins, closing cells
    vein([0.44, 0.37, 0.46, 0.66], 1.6);
    vein([0.52, 0.34, 0.6, 0.5, 0.6, 0.74], 1.6);
    vein([0.66, 0.3, 0.74, 0.44, 0.7, 0.62, 0.6, 0.74], 1.5);         // the outer cells
    vein([0.66, 0.3, 0.8, 0.26, 0.9, 0.3], 1.5);                      // the marginal cell
    vein([0.74, 0.44, 0.86, 0.42, 0.9, 0.3], 1.4);
    vein([0.6, 0.5, 0.74, 0.44], 1.4);
    vein([0.46, 0.5, 0.6, 0.5], 1.4);
    // The stigma, the dark spot on the front edge.
    g.fillStyle = 'rgba(40,28,18,0.95)';
    g.beginPath(); g.ellipse(W * 0.64, H * 0.14, W * 0.045, H * 0.055, -0.1, 0, Math.PI * 2); g.fill();
  } else {
    vein([0.02, 0.5, 0.3, 0.32, 0.62, 0.22, 0.82, 0.28], 2.8);
    vein([0.02, 0.52, 0.34, 0.5, 0.56, 0.52, 0.76, 0.6], 1.9);
    vein([0.02, 0.54, 0.28, 0.66, 0.5, 0.76], 1.7);
    vein([0.34, 0.5, 0.36, 0.34], 1.4);
    vein([0.56, 0.52, 0.6, 0.24], 1.4);
    vein([0.34, 0.5, 0.4, 0.7], 1.3);
  }
  g.restore();
  out();
  g.strokeStyle = 'rgba(60,46,34,0.55)'; g.lineWidth = 1.2; g.stroke();
  const t = new THREE.CanvasTexture(cv);
  if ('colorSpace' in t) t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  _BEE_WING_TEX[key] = t;
  return t;
}

// A flat wing `len` long and `wid` wide lying in the XZ plane, its root at the
// origin and its tip out along +x; the texture's left middle at the root.
// Cut in strips so it can cup a little, as a wing under load does.
function _wingPlate(len, wid, cup) {
  const g = new THREE.PlaneGeometry(len, wid, 6, 2);
  g.rotateX(-Math.PI / 2);                        // into XZ, its face up
  g.translate(len / 2, 0, 0);
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const t = p.getX(i) / len;
    p.setY(i, (cup || 0) * len * t * t);
  }
  g.computeVertexNormals();
  return g;
}

// ── the bee ─────────────────────────────────────────────────────────────────

const _DEF_BEE_APP = { fuzz: '#d99b26', dark: '#201a14', bands: 2,
                       shape: 'round', size: 1.0, metallic: false };

// The abdomen: six plates, each overlapping the one behind, widest at the
// second and third and drawn in to the tip. One surface, coloured plate by
// plate. `cols`: a colour for each tergite, front to back.
function _beeAbdomen(shp, cols, z0, len) {
  const rings = 37, seg = 20, pos = [], col = [], idx = [];
  const rx = 0.55 * shp[0], ry = 0.55 * shp[1];
  const c = new THREE.Color();
  for (let r = 0; r < rings; r++) {
    const t = r / (rings - 1);
    // The outline down its length: out from the waist fast, back in slowly.
    let w = Math.pow(Math.sin(Math.PI * Math.pow(t, 0.62)), 0.72);
    if (t < 0.04) w = Math.max(w, 0.34);                      // the waist is not a point
    // Each plate's rear edge stands a little proud of the next plate.
    const f = (t * 6) % 1, plate = Math.min(5, Math.floor(t * 6));
    w *= 1 + 0.035 * f - 0.02 * (f < 0.12 ? 1 : 0);
    c.set(cols[plate]);
    // The rear edge of a plate is paler and the seam under it darker, which
    // is what makes six plates read as six.
    const shade = f < 0.1 ? 0.55 : (f > 0.88 ? 1.12 : 1.0);
    for (let i = 0; i < seg; i++) {
      const a = (i / seg) * Math.PI * 2;
      // A little flat underneath.
      const sy = Math.sin(a) < 0 ? 0.86 : 1.0;
      pos.push(Math.cos(a) * rx * w, Math.sin(a) * ry * w * sy - 0.03, z0 + t * len);
      // Paler under the belly.
      const under = Math.sin(a) < -0.5 ? 0.85 : 1.0;
      col.push(c.r * shade * under, c.g * shade * under, c.b * shade * under);
    }
  }
  for (let r = 0; r < rings - 1; r++) {
    for (let i = 0; i < seg; i++) {
      const a = r * seg + i, b = r * seg + (i + 1) % seg;
      idx.push(a, b, a + seg, b, b + seg, a + seg);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
}

// One leg: thigh, shin and foot from a hip under the thorax, trailing as a
// flying bee's do. `plate`: the hind leg's wide flat shin.
function _beeLeg(side, z, reach, mat, plate, pollen) {
  const g = new THREE.Group();
  const hip = [0.2 * side, -0.3, z];
  const knee = [hip[0] + 0.3 * side * reach, hip[1] - 0.12, z + 0.12 * reach];
  const ankle = [knee[0] + 0.06 * side, knee[1] - 0.36 * reach, z + 0.42 * reach];
  const toe = [ankle[0] - 0.02 * side, ankle[1] - 0.18 * reach, z + 0.72 * reach];
  g.add(_flyTube([hip, knee], 0.04, 0.032, mat, 5));
  g.add(_flyTube([knee, ankle], plate ? 0.04 : 0.03, plate ? 0.05 : 0.022, mat, 5));
  g.add(_flyTube([ankle, toe], 0.02, 0.009, mat, 4));
  if (plate) {
    // The shin of the hind leg is a flat plate fringed with hair: the basket.
    const flat = _flyBall(0.045, 0.2 * reach, 0.085, mat, 8);
    flat.position.set((knee[0] + ankle[0]) / 2, (knee[1] + ankle[1]) / 2, (knee[2] + ankle[2]) / 2);
    flat.rotation.x = -0.75;
    g.add(flat);
    if (pollen) {
      const load = _flyBall(0.1, 0.17 * reach, 0.11, _flyMat('#e8a623', { roughness: 1.0 }), 10);
      load.position.copy(flat.position);
      load.position.x += 0.06 * side;
      load.rotation.x = -0.75;
      g.add(load);
    }
  }
  return g;
}

// The colour of each of the six plates of a bee's abdomen, front to back.
// The species' own tergite colours where they are recorded (`band_colours`,
// T1 to T6), spread over the six where fewer were given; with no record, the
// old count of bands: that many plates in the hair colour, every other one
// from the front, the rest the body's own. Pure: the test runs it under Node.
function beePlates(app) {
  const rec = Array.isArray(app.band_colours) && app.band_colours.length ? app.band_colours : null;
  const plates = [];
  for (let i = 0; i < 6; i++) {
    if (rec) plates.push(rec[Math.min(rec.length - 1, Math.floor(i * rec.length / 6))]);
    else {
      const nb = Math.max(0, Math.min(3, app.bands | 0));
      plates.push(i % 2 === 0 && i / 2 < nb ? app.fuzz : app.dark);
    }
  }
  // A cuckoo bee's tail is its one bright mark.
  if (app.cuckoo && !rec) plates[5] = app.fuzz;
  return plates;
}

function makeBeeAvatar(app, lod) {
  app = Object.assign({}, _DEF_BEE_APP, app || {});
  const near = lod == null ? 1 : lod;             // 1 the one you fly as, 0 an ambient one
  const g = new THREE.Group();
  const core = new THREE.Group();                 // what a body length is measured on
  g.add(core);
  const met = app.metallic ? { metalness: 0.75, roughness: 0.3 } : {};
  const dark = _flyMat(app.dark, Object.assign({ roughness: 0.6 }, met));
  const fuzzCol = app.fuzz;
  // Body shape: abdomen elongation + girth by growth form.
  const shp = app.shape === 'slender' ? [0.8, 0.78, 1.7]
            : app.shape === 'stout'   ? [1.0, 0.94, 1.2]
            : [0.94, 0.9, 1.45];                                  // round
  // How hairy: a cuckoo bee is nearly bare (it is the field mark), a metallic
  // sweat or mason bee thinly haired, a bumblebee a coat.
  const coat = app.cuckoo ? 0.08 : app.metallic ? 0.3
             : app.shape === 'slender' ? 0.5 : 1.0;

  // The thorax, and the plate on its back between the wings.
  // Under a coat the body is seen only between the hairs, as the coat's own
  // deep shade; a bare bee shows its plate.
  const under = _flyMat('#' + new THREE.Color(app.dark).lerp(
    new THREE.Color(fuzzCol).multiplyScalar(0.55), 0.75 * coat).getHexString(),
    Object.assign({ roughness: 0.9 }, met));
  const thorax = _flyBall(0.5, 0.46, 0.54, under, 20);
  core.add(thorax);
  if (coat > 0.5) {
    // The bare disc between the wings, where a bee's back is rubbed shiny.
    const disc = _flyBall(0.2, 0.05, 0.22, dark, 12);
    disc.position.set(0, 0.425, 0.02);
    core.add(disc);
  }
  // The head: wider than long, flat front to back, the face turned down.
  const head = new THREE.Group();
  head.position.set(0, -0.05, -0.66);
  head.rotation.x = 0.38;
  head.add(_flyBall(0.36, 0.33, 0.2, dark, 18));
  const eyeM = new THREE.MeshStandardMaterial({ color: 0x15110d, roughness: 0.18,
                 metalness: 0.2, emissive: 0x060504 });
  for (const s of [-1, 1]) {
    // A compound eye down each side of the face.
    const eye = _flyBall(0.115, 0.25, 0.15, eyeM, 14);
    eye.position.set(0.285 * s, 0.03, -0.03);
    eye.rotation.z = -s * 0.2;
    head.add(eye);
    // Mandibles, folded under the face.
    const jaw = _flyTube([[0.13 * s, -0.27, -0.06], [0.09 * s, -0.36, -0.12], [0.01 * s, -0.4, -0.13]],
                         0.045, 0.022, dark, 5);
    head.add(jaw);
    // An antenna: the scape up and out from the face, then the flagellum,
    // elbowed forward and down.
    const ant = _flyTube([[0.085 * s, 0.08, -0.17], [0.16 * s, 0.24, -0.3], [0.2 * s, 0.3, -0.36],
                          [0.26 * s, 0.27, -0.56], [0.3 * s, 0.17, -0.74]], 0.024, 0.019, dark, 5);
    head.add(ant);
  }
  // The three simple eyes on the crown.
  for (const [x, y] of [[0, 0.27], [-0.07, 0.25], [0.07, 0.25]]) {
    const o = _flyBall(0.028, 0.028, 0.028, eyeM, 6);
    o.position.set(x, y, -0.11);
    head.add(o);
  }
  // The face below the antennae (the clypeus) and the tongue under it.
  const face = _flyBall(0.15, 0.12, 0.06, dark, 10);
  face.position.set(0, -0.13, -0.17);
  head.add(face);
  if (near) {
    head.add(_flyTube([[0, -0.3, -0.1], [0, -0.44, -0.04], [0, -0.52, 0.08]], 0.03, 0.012,
                      _flyMat('#6a3a22'), 5));
  }
  core.add(head);

  // The abdomen, plate by plate.
  //
  // `band_colours` (V2.36, schema v58) is this species' OWN tergite colours,
  // T1..T6, already resolved to hex by src/scene_wildlife.py: the field every
  // bumblebee key is written in. Each plate takes its own, front to back, so
  // B. huntii's orange midriff and B. terricola's yellow one are different
  // bees. With no record the old count of bands stands in: that many plates
  // in the hair colour, from the front, the rest the body's own.
  const plates = beePlates(app);
  const z0 = 0.36, len = shp[2] * 0.89;
  const abM = _flyMat('#ffffff', Object.assign({ vertexColors: true, roughness: 0.55 }, met));
  abM.emissive.set(0x18140e);
  core.add(new THREE.Mesh(_beeAbdomen(shp, plates, z0, len), abM));

  // The coat. On the thorax the hair colour (a bumblebee's thorax band is
  // its first colour), bare on the disc between the wings where a bee's back
  // is rubbed shiny; on the abdomen each plate's own.
  const n = Math.round((near ? FLYER.hairs : FLYER.hairsFar) * coat);
  if (n > 4) {
    g.add(_flyHair([0, 0, 0], [0.5, 0.46, 0.54], Math.round(n * 0.42), FLYER.hairLen * 1.25,
                   () => fuzzCol,
                   (x, y, z) => !(y > 0.93 && Math.abs(z) < 0.25) && y > -0.8, 11));
    g.add(_flyHair([0, -0.03, z0 + len * 0.47], [0.55 * shp[0], 0.55 * shp[1], len * 0.5],
                   Math.round(n * 0.46), FLYER.hairLen * (app.shape === 'round' ? 1.0 : 0.6),
                   (x, y, z) => plates[Math.max(0, Math.min(5, Math.floor((z * 0.5 + 0.5) * 6)))],
                   (x, y, z) => y > -0.6, 23));
    g.add(_flyHair([0, -0.05, -0.66], [0.34, 0.3, 0.2], Math.round(n * 0.12), FLYER.hairLen * 0.7,
                   () => fuzzCol, (x, y, z) => y > 0.1 || y < -0.5, 37));
  }

  // Legs: three pairs, trailing.
  const legs = new THREE.Group();
  const scopaHind = app.scopa === 'hind_leg' && !app.cuckoo;
  for (const s of [-1, 1]) {
    legs.add(_beeLeg(s, -0.24, 0.72, dark, false));
    legs.add(_beeLeg(s, 0.02, 0.86, dark, false));
    legs.add(_beeLeg(s, 0.24, 1.08, dark, !app.cuckoo, scopaHind));
  }
  g.add(legs);
  // A leafcutter's pollen is under her abdomen, not on her legs.
  if (app.scopa === 'abdomen') {
    const brush = _flyBall(0.42 * shp[0], 0.12, len * 0.36, _flyMat('#e8a623', { roughness: 1.0 }), 10);
    brush.position.set(0, -0.44 * shp[1], z0 + len * 0.5);
    core.add(brush);
  }

  // Wings: on each side a long fore wing and a short hind wing behind it,
  // hooked together in flight, so they beat as one on one pivot.
  const tint = app.wing_tint || 'clear';
  const wingM = (fore) => new THREE.MeshStandardMaterial({
    map: _beeWingTexture(fore, tint), transparent: true, alphaTest: 0.02,
    side: THREE.DoubleSide, depthWrite: false, roughness: 0.25, metalness: 0.0,
    emissive: 0x9fb4c4, emissiveIntensity: 0.12 });
  const wings = [];
  for (const s of [-1, 1]) {
    const pivot = new THREE.Group();
    pivot.position.set(0.17 * s, 0.37, -0.06);
    const fore = new THREE.Mesh(_wingPlate(1.62, 0.6, 0.05), wingM(true));
    const hind = new THREE.Mesh(_wingPlate(1.12, 0.46, 0.04), wingM(false));
    // Swept back from straight out: the fore wing 34 degrees, the hind 58.
    if (s < 0) { fore.scale.x = -1; hind.scale.x = -1; }
    fore.rotation.y = -s * 0.6;
    hind.rotation.y = -s * 1.0;
    hind.position.set(0.02 * s, -0.012, 0.16);
    pivot.add(fore, hind); g.add(pivot);
    wings.push({ pivot, sign: s });
  }
  g.userData.wings = wings;
  g.userData.core = core;
  g.userData.flap = { base: 0.2, amp: 0.75, speed: 0.09 };   // fast bee flutter
  g.scale.setScalar(0.2 * (0.82 + 0.32 * (app.size || 1)));
  return g;
}

// ── the butterfly, the moth ─────────────────────────────────────────────────

// A wing as a plate `w` out from the body and `d` front to back, lying in XZ, its root at the
// origin, and its picture the place `box` of a look's sheet (06ca-lepwings.js). Cupped. Until
// V5.30 the picture lay back to front on it: the apex of a monarch was behind her.
function _lepWingPlate(w, d, rootV, box) {
  const g = new THREE.PlaneGeometry(w, d, 5, 4);
  g.rotateX(-Math.PI / 2);
  const uv = g.attributes.uv;                       // its v runs from the back (0) to the front (1), as a sheet's does
  for (let i = 0; i < uv.count; i++) uv.setXY(i, box[0] + 0.5 * uv.getX(i), 1 - box[1] - 0.5 * (1 - uv.getY(i)));
  g.translate(w / 2, 0, d * (0.5 - rootV));
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const t = p.getX(i) / w;
    p.setY(i, 0.06 * w * t * t - 0.02 * w * Math.pow(Math.abs(p.getZ(i)) / d, 2));
  }
  g.computeVertexNormals();
  return g;
}

// A butterfly (or moth) riding low-forward of the camera. Colours, outline
// and pattern from the species' record (schema v58), the table of its genus
// behind it (src/lep_looks.py); its body in the colours of the one that flies in
// the yard (_lepBody, 21f-scalewings.js; V5.30: every one of them was the same brown).
function makeButterflyAvatar(moth, app, lod) {
  app = app || {};
  const near = lod == null ? 1 : lod;
  const g = new THREE.Group();
  const skipper = app.build === 'skipper';
  const own = typeof _lepBody === 'function' ? _lepBody(Object.assign({}, app, { kind: moth ? 'moth' : 'butterfly' })) : {};
  const bodyHex = own.thorax || (moth ? '#4a3d2e' : '#2a2320');
  const made = new Map(), skin = (hex) => { if (!made.has(hex)) made.set(hex, _flyMat(hex, { roughness: 0.9 })); return made.get(hex); };
  const bodyM = skin(bodyHex), abdM = skin(own.abdomen || bodyHex), legM = skin(own.legs || bodyHex), feelM = skin(own.feel || bodyHex);
  const stout = moth || skipper ? 1.45 : 1.0;      // a moth's body is the thicker
  // A body in three: the head, a furred thorax, a long abdomen in segments.
  const thorax = _flyBall(0.085 * stout, 0.085 * stout, 0.17, bodyM, 14);
  const head = _flyBall(0.062 * stout, 0.06 * stout, 0.06, bodyM, 12);
  head.position.set(0, 0.012, -0.2);
  g.add(thorax, head);
  const abd = new THREE.Group();
  for (let i = 0; i < 6; i++) {
    const t = i / 5, r = 0.062 * stout * (1 - 0.62 * t * t);
    const seg = _flyBall(r, r, 0.062, abdM, 10);
    seg.position.set(0, -0.012 - 0.01 * t, 0.17 + i * 0.082);
    abd.add(seg);
  }
  g.add(abd);
  const eyeM = new THREE.MeshStandardMaterial({ color: 0x1a140f, roughness: 0.2, metalness: 0.15 });
  for (const s of [-1, 1]) {
    const eye = _flyBall(0.034 * stout, 0.04 * stout, 0.04, eyeM, 10);
    eye.position.set(0.045 * s * stout, 0.016, -0.215);
    g.add(eye);
    if (moth) {
      // A moth's antenna: a feather, the shaft and its comb.
      const shaft = [[0.03 * s, 0.05, -0.24], [0.1 * s, 0.11, -0.36], [0.19 * s, 0.13, -0.5]];
      g.add(_flyTube(shaft, 0.008, 0.004, feelM, 4));
      const comb = _flyBall(0.026, 0.005, 0.15, skin(own.feelend || '#7a6a50'), 8);
      comb.position.set(0.11 * s, 0.105, -0.37);
      comb.rotation.set(0.25, -s * 0.6, s * 0.3);
      g.add(comb);
    } else {
      // A butterfly's: a fine shaft out and forward, ending in a club.
      const tip = skipper ? [0.2 * s, 0.1, -0.5] : [0.15 * s, 0.17, -0.6];
      g.add(_flyTube([[0.028 * s, 0.05, -0.24], [0.08 * s, 0.13, -0.4], tip], 0.007, 0.006, feelM, 4));
      const club = _flyBall(0.016, 0.016, 0.034, skin(own.feelend || bodyHex), 6);
      club.position.set(tip[0], tip[1], tip[2]);
      club.rotation.y = -s * 0.3;
      g.add(club);
    }
    // Legs, drawn up under the thorax in flight.
    for (const z of [-0.08, 0.0, 0.08]) {
      g.add(_flyTube([[0.04 * s, -0.06, z], [0.11 * s, -0.13, z + 0.03], [0.08 * s, -0.2, z + 0.1]],
                     0.009, 0.005, legM, 4));
    }
  }
  // The tongue, coiled under the head.
  if (near) {
    const coil = new THREE.Mesh(new THREE.TorusGeometry(0.026, 0.006, 5, 12, Math.PI * 1.6), bodyM);
    coil.position.set(0, -0.04, -0.24);
    coil.rotation.y = Math.PI / 2;
    g.add(coil);
  }
  // The thorax and the head in fur.
  const furN = Math.round((near ? 900 : 90) * (moth ? 1.4 : 1));
  const coat = own.hair || app.edge || bodyHex, pale = own.stripes;      // (a sphinx has two, along its back)
  g.add(_flyHair([0, 0, 0], [0.085 * stout, 0.085 * stout, 0.17], furN, 0.045 * stout,
                 (x) => (pale && Math.abs(Math.abs(x) - 0.45) < 0.11 ? pale : coat), (x, y, z) => y > -0.5, 51));
  if (moth) {
    g.add(_flyHair([0, -0.02, 0.38], [0.058 * stout, 0.058 * stout, 0.24], Math.round(furN * 0.6),
                   0.04, () => own.hairab || coat, null, 67));
  }

  // A wing = a fore and a hind plate on one pivot at the body's side, so the
  // pair beats about the body's long axis. The fore wing reaches forward of
  // its root and the hind wing back, overlapping under it.
  const wingM = lepSheet(Object.assign({}, app, { kind: moth ? 'moth' : 'butterfly' }));
  const fw = moth ? 0.86 : (skipper ? 0.7 : 0.92), fd = moth ? 0.5 : (skipper ? 0.52 : 0.72);
  const hw = moth ? 0.6 : (skipper ? 0.52 : 0.68), hd = moth ? 0.5 : (skipper ? 0.5 : 0.72);
  const wings = [];
  for (const s of [-1, 1]) {
    const pivot = new THREE.Group();
    pivot.position.set(0.04 * s, 0.03, 0);
    const fore = new THREE.Mesh(_lepWingPlate(fw, fd, 0.62, [0, 0]), wingM);
    const hind = new THREE.Mesh(_lepWingPlate(hw, hd, 0.2, [0.5, 0]), wingM);
    if (s < 0) { fore.scale.x = -1; hind.scale.x = -1; }
    fore.position.set(0, 0.004, -0.07);
    hind.position.set(0, 0, 0.07);
    // A moth holds its fore wings swept back over the hind ones.
    if (moth) { fore.rotation.y = -s * 0.42; hind.rotation.y = -s * 0.2; }
    pivot.add(hind, fore);
    g.add(pivot);
    wings.push({ pivot, sign: s });
  }
  g.userData.wings = wings;
  // Rest angled downward so the wings frame the lower view rather than fill it;
  // moths beat faster + shallower, butterflies a big slow graceful flap.
  // `skew` > 0.5 = a long unhurried lift then a snap down, which is what a
  // lepidopteran beat actually looks like; 0.5 is the symmetric sine every
  // other taxon keeps. See flapWings in 07-wildlife.js.
  // V2.45b: amplitude roughly doubled. The authored sweep was ~60 deg,
  // centred near horizontal — so a butterfly read as a flat cut-out
  // gliding along even while the maths was moving its wings correctly.
  // A real lepidopteran brings its wings from near-vertical above the
  // body to near-vertical below: ~140 deg, and the up-position is what
  // makes the shape recognisable at any distance.
  // `hold` (V2.46) is where the wings sit through a GLIDE: a shallow V a little
  // above horizontal, held still. It is not `base` — base is the bottom of the
  // downstroke, and parking a sailing monarch there reads as a dead butterfly.
  g.userData.flap = moth ? { base: -0.75, amp: 1.55, speed: 0.055, skew: 0.58, hold: 0.10 }
                         : { base: -1.05, amp: 2.20, speed: 0.028, skew: 0.64, hold: 0.18 };
  g.scale.setScalar(moth ? 0.42 : 0.46);
  return g;
}

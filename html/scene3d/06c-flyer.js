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
// its row of pale spots, and what its record says is on the wing
// (`wing_pattern`: veined, spotted, banded, checkered, mottled, eyespots); a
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
// `makeBeeCritter` and `makeButterflyCritter` (21-critters.js) call these for
// an ambient creature when the baked model is missing, with `lod` 0: the same
// animal with a tenth of the hair.

const FLYER = {
  hairs: 3000,           // on a bumblebee's head, thorax and abdomen, drawn
  hairsFar: 260,         // … on an ambient one, seen from across the yard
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

// A wing's outline, root at (0, 0.5) of a unit square, by the recorded shape.
// Returns the points of the fore wing and of the hind wing, each a closed
// path the painter fills, with x out from the body and y back (0 the front).
function _lepOutline(shape, moth) {
  const S = shape || (moth ? 'broad' : 'rounded');
  // Fore wing: the front edge out to the apex, the outer edge back down to
  // the hind corner, the hind edge home.
  const fore = {
    rounded: [[0.02, 0.62], [0.3, 0.2], [0.7, 0.04], [0.92, 0.1], [0.99, 0.3], [0.9, 0.62],
              [0.68, 0.86], [0.36, 0.9], [0.1, 0.78]],
    broad:   [[0.02, 0.62], [0.28, 0.16], [0.66, 0.02], [0.95, 0.06], [1.0, 0.34], [0.94, 0.7],
              [0.7, 0.94], [0.34, 0.95], [0.1, 0.8]],
    narrow:  [[0.02, 0.6], [0.34, 0.3], [0.74, 0.14], [0.97, 0.16], [0.99, 0.3], [0.84, 0.5],
              [0.56, 0.7], [0.3, 0.76], [0.1, 0.72]],
    angular: [[0.02, 0.62], [0.3, 0.2], [0.72, 0.03], [0.99, 0.04], [0.9, 0.3], [0.96, 0.46],
              [0.8, 0.7], [0.62, 0.82], [0.34, 0.9], [0.1, 0.78]],
    falcate: [[0.02, 0.62], [0.3, 0.2], [0.7, 0.03], [1.0, 0.0], [0.9, 0.2], [0.86, 0.46],
              [0.82, 0.7], [0.62, 0.86], [0.34, 0.9], [0.1, 0.78]],
  };
  fore.tailed = fore.angular;
  const hind = {
    rounded: [[0.02, 0.2], [0.3, 0.06], [0.62, 0.08], [0.86, 0.26], [0.92, 0.52], [0.8, 0.8],
              [0.56, 0.96], [0.3, 0.92], [0.12, 0.7], [0.04, 0.4]],
    broad:   [[0.02, 0.18], [0.32, 0.04], [0.68, 0.06], [0.92, 0.24], [0.98, 0.54], [0.84, 0.84],
              [0.56, 0.98], [0.28, 0.94], [0.1, 0.7], [0.03, 0.4]],
    narrow:  [[0.02, 0.24], [0.3, 0.12], [0.6, 0.14], [0.8, 0.28], [0.82, 0.5], [0.66, 0.72],
              [0.44, 0.82], [0.24, 0.76], [0.1, 0.58], [0.04, 0.4]],
    angular: [[0.02, 0.2], [0.3, 0.06], [0.62, 0.08], [0.88, 0.22], [0.86, 0.46], [0.94, 0.6],
              [0.76, 0.78], [0.62, 0.98], [0.44, 0.88], [0.28, 0.9], [0.12, 0.7], [0.04, 0.4]],
    tailed:  [[0.02, 0.2], [0.3, 0.06], [0.62, 0.08], [0.86, 0.24], [0.9, 0.5], [0.8, 0.7],
              [0.72, 0.8], [0.74, 1.0], [0.62, 0.98], [0.58, 0.84], [0.4, 0.86], [0.2, 0.78],
              [0.08, 0.56], [0.03, 0.36]],
  };
  hind.falcate = hind.rounded;
  return { fore: fore[S] || fore.rounded, hind: hind[S] || hind.rounded };
}

function _lepPath(g, pts, W, H) {
  g.beginPath();
  const n = pts.length;
  // A closed smooth curve through the points (midpoint quadratics), which
  // keeps a corner where the points crowd and a curve where they do not.
  const mx = (a, b) => [(a[0] + b[0]) / 2 * W, (a[1] + b[1]) / 2 * H];
  let m0 = mx(pts[n - 1], pts[0]);
  g.moveTo(m0[0], m0[1]);
  for (let i = 0; i < n; i++) {
    const p = pts[i], m = mx(p, pts[(i + 1) % n]);
    g.quadraticCurveTo(p[0] * W, p[1] * H, m[0], m[1]);
  }
  g.closePath();
}

// A lepidopteran wing, painted: the ground colour shading paler to the root,
// the veins fanning from a cell near the root, a dark margin with a row of
// pale spots in it, and what the record says is on the wing.
const _LEP_WING_TEX = {};
function _lepWingTexture(which, app, moth) {
  const base = which === 'fore' ? (app.fore || (moth ? '#b8a274' : '#e6912f'))
                                : (app.hind || (moth ? '#9c8763' : '#d8701f'));
  const edge = app.edge || (moth ? '#5c4a30' : '#2a1c10');
  const pattern = app.wing_pattern || (moth ? 'mottled' : 'veined');
  const key = [which, base, edge, pattern, app.wing_shape || '', app.eyespots || 0,
               moth ? 'm' : 'b'].join('|');
  if (_LEP_WING_TEX[key]) return _LEP_WING_TEX[key];
  const W = 256, H = 256, cv = document.createElement('canvas');
  cv.width = W; cv.height = H;
  const g = cv.getContext('2d');
  const pts = _lepOutline(app.wing_shape, moth)[which];
  const root = pts[0];
  const cB = new THREE.Color(base), cE = new THREE.Color(edge);
  // A THREE.Color is held linear; a canvas is painted in sRGB.
  const css = (c, a) => {
    const v = c.clone().convertLinearToSRGB();
    return 'rgba(' + Math.round(v.r * 255) + ',' + Math.round(v.g * 255) + ','
      + Math.round(v.b * 255) + ',' + (a == null ? 1 : a) + ')';
  };
  let k = 0;
  for (let i = 0; i < key.length; i++) k = (k * 31 + key.charCodeAt(i)) >>> 0;
  const rnd = () => ((k = (k * 1664525 + 1013904223) >>> 0) / 4294967296);
  _lepPath(g, pts, W, H);
  g.save(); g.clip();
  // The ground: the wing's colour, a shade deeper toward the body and a
  // shade brighter in the middle of the wing.
  const rx = root[0] * W, ry = root[1] * H;
  const grd = g.createRadialGradient(rx, ry, 4, rx, ry, W * 1.02);
  const deep = cB.clone().multiplyScalar(0.72), bright = cB.clone().lerp(new THREE.Color('#ffffff'), 0.12);
  grd.addColorStop(0.0, css(deep)); grd.addColorStop(0.28, css(cB));
  grd.addColorStop(0.62, css(bright)); grd.addColorStop(1.0, css(cB));
  g.fillStyle = grd; g.fillRect(0, 0, W, H);
  // The scales' grain: a fine speckle, so the colour is not one flat fill.
  for (let i = 0; i < 1400; i++) {
    g.fillStyle = rnd() < 0.5 ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.06)';
    g.fillRect(rnd() * W, rnd() * H, 1.5, 1.5);
  }
  // Where each vein ends on the outer edge: at the outline's own points
  // beyond the root.
  const ends = pts.slice(2, pts.length - 1);
  const cell = [root[0] + (which === 'fore' ? 0.3 : 0.26), root[1] + (which === 'fore' ? -0.12 : 0.14)];
  // Which of the two recorded colours is the darker says how a band lies. A
  // pale wing with a dark second colour (a tiger swallowtail) is striped in
  // it from the front edge and bordered in it; a dark wing with a paler one
  // (an admiral, a mourning cloak, a cecropia) carries that colour as a band
  // set in from its outer edge.
  const lum = (c) => 0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b;
  const darkGround = lum(cB) < lum(cE) * 0.8;
  // The outer edge as a path, drawn in toward the root by `k`.
  const outerPath = (k) => {
    const at = (q) => [(root[0] + (q[0] - root[0]) * k) * W, (root[1] + (q[1] - root[1]) * k) * H];
    g.beginPath();
    const from = which === 'fore' ? 1 : 2;
    const a0 = at(pts[from]);
    g.moveTo(a0[0], a0[1]);
    for (let i = from + 1; i < pts.length - 1; i++) {
      const a = at(pts[i]), b = at(pts[i + 1]);
      g.quadraticCurveTo(a[0], a[1], (a[0] + b[0]) / 2, (a[1] + b[1]) / 2);
    }
  };
  if (pattern === 'banded' && !darkGround && which === 'fore') {
    g.strokeStyle = css(cE, 0.95); g.lineCap = 'round';
    const a = pts[0], b = pts[3];                  // the root, the apex
    for (const [f, w, reach] of [[0.2, 0.07, 0.95], [0.42, 0.06, 0.8], [0.6, 0.05, 0.5], [0.76, 0.04, 0.34]]) {
      const x = a[0] + (b[0] - a[0]) * f;
      g.lineWidth = W * w;
      g.beginPath(); g.moveTo(x * W, 0);
      g.lineTo((x - 0.1) * W, reach * H); g.stroke();
    }
  }
  if (pattern === 'banded' && !darkGround && which === 'hind') {
    g.strokeStyle = css(cE, 0.95); g.lineWidth = W * 0.05; g.lineCap = 'round';
    g.beginPath(); g.moveTo(0.3 * W, 0.04 * H); g.lineTo(0.42 * W, 0.8 * H); g.stroke();
  }
  if (pattern === 'checkered' || pattern === 'spotted') {
    // Rows of dark marks between the veins (a fritillary's, a checkerspot's).
    g.fillStyle = css(cE, 0.85);
    const rows = pattern === 'checkered' ? [0.3, 0.46, 0.62, 0.76] : [0.4, 0.62];
    for (const f of rows) {
      for (let i = 0; i < ends.length - 1; i++) {
        const a = ends[i], b = ends[i + 1];
        const ex = (a[0] + b[0]) / 2, ey = (a[1] + b[1]) / 2;
        const x = (root[0] + (ex - root[0]) * f) * W, y = (root[1] + (ey - root[1]) * f) * H;
        const r = W * (pattern === 'checkered' ? 0.026 : 0.034) * (0.7 + 0.6 * rnd());
        g.beginPath(); g.ellipse(x, y, r * 1.25, r, rnd() * 3, 0, Math.PI * 2); g.fill();
      }
    }
  }
  if (pattern === 'mottled') {
    // A moth's bark: wavy cross lines and blotches in the margin's colour.
    for (let j = 0; j < 5; j++) {
      const f = 0.24 + j * 0.15;
      g.strokeStyle = css(cE, 0.34 + 0.2 * rnd()); g.lineWidth = 2 + rnd() * 3.5;
      g.beginPath();
      for (let i = 0; i <= 24; i++) {
        const a = -1.5 + (i / 24) * 3.0, wob = 1 + 0.07 * Math.sin(i * 1.9 + j * 2.3);
        const x = rx + Math.cos(a) * W * f * wob, y = ry + Math.sin(a) * H * f * wob;
        if (i) g.lineTo(x, y); else g.moveTo(x, y);
      }
      g.stroke();
    }
    for (let i = 0; i < 26; i++) {
      g.fillStyle = css(rnd() < 0.5 ? cE : bright, 0.16 + 0.14 * rnd());
      g.beginPath();
      g.ellipse(rnd() * W, rnd() * H, 5 + rnd() * 16, 3 + rnd() * 9, rnd() * 3, 0, Math.PI * 2);
      g.fill();
    }
  }
  // The margin: along the outer edge. On a pale wing it is the dark second
  // colour, with its row of pale spots; on a dark wing the rim is the wing's
  // own colour deepened, and the paler colour is the band inside it.
  g.lineJoin = 'round';
  const outer = (w, style) => { g.strokeStyle = style; g.lineWidth = w; outerPath(1); g.stroke(); };
  if (darkGround) {
    outer(W * 0.1, css(cB.clone().multiplyScalar(0.5), 0.9));
    if (pattern === 'banded') {
      g.strokeStyle = css(cE, 0.96); g.lineWidth = W * 0.09; g.lineCap = 'butt';
      outerPath(0.8); g.stroke();
    } else {
      g.strokeStyle = css(cE, 0.8); g.lineWidth = W * 0.022; outerPath(0.985); g.stroke();
    }
  } else if (pattern !== 'plain' || !moth) {
    outer(W * (moth ? 0.07 : 0.15), css(cE, moth ? 0.55 : 0.94));
    if (!moth) {
      // The row of pale spots a butterfly's dark border carries.
      g.fillStyle = css(new THREE.Color('#fff6e2'), 0.92);
      for (let i = 0; i < ends.length - 1; i++) {
        for (const f of [0.3, 0.7]) {
          const a = ends[i], b = ends[i + 1];
          const ex = a[0] + (b[0] - a[0]) * f, ey = a[1] + (b[1] - a[1]) * f;
          const x = (ex - (ex - root[0]) * 0.055) * W, y = (ey - (ey - root[1]) * 0.055) * H;
          g.beginPath(); g.arc(x, y, W * 0.011, 0, Math.PI * 2); g.fill();
        }
      }
    }
  }
  if (which === 'fore' && !moth && !darkGround && pattern !== 'plain') {
    // The front edge, dark from the root to the apex.
    g.strokeStyle = css(cE, 0.9); g.lineWidth = W * 0.05;
    g.beginPath(); g.moveTo(pts[0][0] * W, pts[0][1] * H);
    g.quadraticCurveTo(pts[1][0] * W, pts[1][1] * H, pts[2][0] * W, pts[2][1] * H);
    g.lineTo(pts[3][0] * W, pts[3][1] * H); g.stroke();
  }
  // The veins: a closed cell near the root, and from it a vein to each point
  // of the outer edge. Dark and bold on a veined wing (a monarch's), a faint
  // line on any other, because a wing has them whatever is painted over.
  const bold = pattern === 'veined';
  g.strokeStyle = css(cE, bold ? 0.92 : 0.3);
  g.lineCap = 'round';
  const line = (a, b, w) => {
    g.lineWidth = w; g.beginPath(); g.moveTo(a[0] * W, a[1] * H); g.lineTo(b[0] * W, b[1] * H); g.stroke();
  };
  const vw = bold ? W * 0.02 : W * 0.006;
  line(root, cell, vw * 1.1);
  const c2 = [cell[0] - 0.06, cell[1] + (which === 'fore' ? 0.16 : -0.14)];
  line(root, c2, vw * 1.1); line(cell, c2, vw * 0.8);
  ends.forEach((e, i) => line(i < ends.length / 2 ? cell : c2, e, vw * (0.75 + 0.25 * (i % 2))));
  // Eyespots, where the record counts them: a ring, a dark pupil, a light.
  const eyes = pattern === 'eyespots' ? Math.max(1, Math.min(4, (app.eyespots | 0) || 2)) : 0;
  for (let i = 0; i < eyes; i++) {
    const onFore = which === 'fore', want = onFore ? Math.ceil(eyes / 2) : Math.floor(eyes / 2);
    if (i >= want) break;
    const e = ends[Math.min(ends.length - 1, 1 + i * 2)];
    const x = (root[0] + (e[0] - root[0]) * 0.74) * W, y = (root[1] + (e[1] - root[1]) * 0.74) * H;
    const r = W * 0.06;
    g.fillStyle = css(new THREE.Color('#f0d890')); g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill();
    g.fillStyle = css(new THREE.Color('#14100e')); g.beginPath(); g.arc(x, y, r * 0.66, 0, Math.PI * 2); g.fill();
    g.fillStyle = css(new THREE.Color('#9fc4ea')); g.beginPath(); g.arc(x - r * 0.15, y - r * 0.15, r * 0.24, 0, Math.PI * 2); g.fill();
  }
  // The body's fur runs onto the wing at its root.
  const fr = g.createRadialGradient(rx, ry, 0, rx, ry, W * 0.2);
  fr.addColorStop(0, css(cE.clone().lerp(cB, 0.3), 0.85)); fr.addColorStop(1, css(cE, 0));
  g.fillStyle = fr; g.fillRect(0, 0, W, H);
  g.restore();
  const t = new THREE.CanvasTexture(cv);
  if ('colorSpace' in t) t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  _LEP_WING_TEX[key] = t;
  return t;
}

// A wing as a plate `w` out from the body and `d` front to back, lying in XZ,
// the texture's root corner at the origin (its u out, its v back). Cupped.
function _lepWingPlate(w, d, rootV) {
  const g = new THREE.PlaneGeometry(w, d, 5, 4);
  g.rotateX(-Math.PI / 2);
  // PlaneGeometry's uv has v up; ours runs front (0) to back (1).
  const uv = g.attributes.uv;
  for (let i = 0; i < uv.count; i++) uv.setY(i, 1 - uv.getY(i));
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
// and pattern from the species' record (schema v58), the name-keyed table
// behind it (src/scene_wildlife.py).
function makeButterflyAvatar(moth, app, lod) {
  app = app || {};
  const near = lod == null ? 1 : lod;
  const g = new THREE.Group();
  const skipper = app.build === 'skipper';
  const bodyHex = moth ? '#4a3d2e' : '#2a2320';
  const bodyM = _flyMat(bodyHex, { roughness: 0.9 });
  const stout = moth || skipper ? 1.45 : 1.0;      // a moth's body is the thicker
  // A body in three: the head, a furred thorax, a long abdomen in segments.
  const thorax = _flyBall(0.085 * stout, 0.085 * stout, 0.17, bodyM, 14);
  const head = _flyBall(0.062 * stout, 0.06 * stout, 0.06, bodyM, 12);
  head.position.set(0, 0.012, -0.2);
  g.add(thorax, head);
  const abd = new THREE.Group();
  for (let i = 0; i < 6; i++) {
    const t = i / 5, r = 0.062 * stout * (1 - 0.62 * t * t);
    const seg = _flyBall(r, r, 0.062, bodyM, 10);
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
      g.add(_flyTube(shaft, 0.008, 0.004, bodyM, 4));
      const comb = _flyBall(0.026, 0.005, 0.15, _flyMat('#7a6a50', { roughness: 1 }), 8);
      comb.position.set(0.11 * s, 0.105, -0.37);
      comb.rotation.set(0.25, -s * 0.6, s * 0.3);
      g.add(comb);
    } else {
      // A butterfly's: a fine shaft out and forward, ending in a club.
      const tip = skipper ? [0.2 * s, 0.1, -0.5] : [0.15 * s, 0.17, -0.6];
      g.add(_flyTube([[0.028 * s, 0.05, -0.24], [0.08 * s, 0.13, -0.4], tip], 0.007, 0.006, bodyM, 4));
      const club = _flyBall(0.016, 0.016, 0.034, bodyM, 6);
      club.position.set(tip[0], tip[1], tip[2]);
      club.rotation.y = -s * 0.3;
      g.add(club);
    }
    // Legs, drawn up under the thorax in flight.
    for (const z of [-0.08, 0.0, 0.08]) {
      g.add(_flyTube([[0.04 * s, -0.06, z], [0.11 * s, -0.13, z + 0.03], [0.08 * s, -0.2, z + 0.1]],
                     0.009, 0.005, bodyM, 4));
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
  const furCol = new THREE.Color(app.edge || bodyHex).lerp(new THREE.Color(bodyHex), 0.5);
  g.add(_flyHair([0, 0, 0], [0.085 * stout, 0.085 * stout, 0.17], furN, 0.045 * stout,
                 () => furCol, (x, y, z) => y > -0.5, 51));
  if (moth) {
    g.add(_flyHair([0, -0.02, 0.38], [0.058 * stout, 0.058 * stout, 0.24], Math.round(furN * 0.6),
                   0.04, () => furCol, null, 67));
  }

  // A wing = a fore and a hind plate on one pivot at the body's side, so the
  // pair beats about the body's long axis. The fore wing reaches forward of
  // its root and the hind wing back, overlapping under it.
  const wingM = (which) => new THREE.MeshStandardMaterial({
    map: _lepWingTexture(which, app, moth), transparent: true, alphaTest: 0.5,
    side: THREE.DoubleSide, roughness: 0.85, metalness: 0.0,
    emissive: 0xffffff, emissiveMap: _lepWingTexture(which, app, moth), emissiveIntensity: 0.1 });
  const fw = moth ? 0.86 : (skipper ? 0.7 : 0.92), fd = moth ? 0.5 : (skipper ? 0.52 : 0.72);
  const hw = moth ? 0.6 : (skipper ? 0.52 : 0.68), hd = moth ? 0.5 : (skipper ? 0.5 : 0.72);
  const wings = [];
  for (const s of [-1, 1]) {
    const pivot = new THREE.Group();
    pivot.position.set(0.04 * s, 0.03, 0);
    const fore = new THREE.Mesh(_lepWingPlate(fw, fd, 0.62), wingM('fore'));
    const hind = new THREE.Mesh(_lepWingPlate(hw, hd, 0.2), wingM('hind'));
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

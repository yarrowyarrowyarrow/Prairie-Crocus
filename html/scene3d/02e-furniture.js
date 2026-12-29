// html/scene3d/02e-furniture.js — the placed objects the viewer draws itself
// (V4.29): a bench (F345), and the fire pit as a steel fire ring (F348); since
// V5.21 a pergola and a cabana (F528). All four have a model of their own by now
// (02m-things.js, tools/yard_things): these are what stands there until it has
// come, and where it cannot be read.
//
// The owner, 18 December 2026, on the park: "The benches looking proper as well
// as making the fire ring [an] actual metal fire pit would elevate the design."
// The park's benches were Custom areas, flat patches in the 3D, and the fire
// pit was a Blender model of a ring of stones with two crossed logs. Neither
// has a model now: each is a few plain solids, drawn at the size the map gives
// it and turned to its bearing as glbStructure turns a model (09-models.js).
// buildStructures (05-flowers.js) asks here first, so this chunk loads before
// it. The sizes are the catalogue's (viewer_drawn in src/db/structures.py),
// which the shade map casts at; tests/test_furniture.py holds the two equal.
//
// Local frame, as a model's: x along the long side (the bearing), y up, and a
// bench's front on +z, so it faces to the bearing's right. The map draws its
// back, the other long edge, heavier (05b-yard.js).

const FURNITURE = {
  bench: { size_m: 1.8, width_m: 0.6, height_m: 0.85, seat_m: 0.45 },
  fire_pit: { size_m: 2.0, height_m: 0.45, ring_m: 1.0, wall_m: 0.36 },
  pergola: { size_m: 3.6, width_m: 3.0, height_m: 2.6 },
  cabana: { size_m: 3.6, width_m: 2.6, height_m: 2.75 },
};

// One solid, its shadows on, added to `g`.
function _furniturePart(g, geo, mat, name, x, y, z) {
  const m = new THREE.Mesh(geo, mat);
  m.position.set(x, y, z);
  m.name = name;
  m.castShadow = m.receiveShadow = true;
  g.add(m);
  return m;
}

// A park bench: four seat slats and three back slats of cedar on two end
// frames of dark steel, each a front leg, a rear leg that leans back into the
// back's upright, a rail under the seat and an arm. A bench longer than 2.2 m
// has a third frame in its middle, without an arm. The seat's top is at
// seat_m, the back's at height_m, the front edge on +z.
function furnitureBench(s) {
  const F = FURNITURE.bench;
  const L = Math.max(0.8, s.size_m || F.size_m);
  const D = Math.max(0.4, s.width_m || F.width_m);
  const g = new THREE.Group();
  const wood = new THREE.MeshStandardMaterial({ color: 0x9a6a43, roughness: 0.82 });
  const iron = new THREE.MeshStandardMaterial({ color: 0x27302a, roughness: 0.45, metalness: 0.6 });
  const lean = 0.21;                               // the back's lean, radians
  const front = D / 2 - 0.03, seatBack = -D / 2 + 0.15;
  // The seat: four slats, front to back, with gaps between.
  const slat = (front - seatBack - 3 * 0.02) / 4;
  for (let i = 0; i < 4; i++) {
    _furniturePart(g, new THREE.BoxGeometry(L, 0.035, slat), wood, 'seat',
                   0, F.seat_m - 0.0175, front - slat / 2 - i * (slat + 0.02));
  }
  // The back: three slats on the lean, the top one's top at height_m.
  for (let i = 0; i < 3; i++) {
    const y = F.seat_m + 0.11 + i * 0.105;
    const b = _furniturePart(g, new THREE.BoxGeometry(L, 0.08, 0.03), wood, 'back',
                             0, y, seatBack - 0.03 - (y - F.seat_m) * Math.tan(lean));
    b.rotation.x = -lean;
  }
  // The frames: at each end, and in the middle of a long bench.
  const ends = [-(L / 2 - 0.1), L / 2 - 0.1];
  if (L > 2.2) ends.push(0);
  ends.forEach((x, k) => {
    const legZ = front - 0.04;
    _furniturePart(g, new THREE.BoxGeometry(0.05, F.seat_m, 0.05), iron, 'frame',
                   x, F.seat_m / 2, legZ);
    // The rear leg runs from the ground behind the seat up the back's lean.
    const rear = _furniturePart(g, new THREE.BoxGeometry(0.05, F.height_m, 0.05), iron,
                                'frame', x, F.height_m / 2,
                                seatBack - 0.05 - (F.height_m / 2 - F.seat_m) * Math.tan(lean) * 0.5);
    rear.rotation.x = -lean * 0.5;
    _furniturePart(g, new THREE.BoxGeometry(0.05, 0.04, front - seatBack + 0.04), iron,
                   'frame', x, F.seat_m - 0.055, (front + seatBack) / 2);
    if (k < 2) {                                   // the arms, at the ends only
      const armY = F.seat_m + 0.21;
      _furniturePart(g, new THREE.BoxGeometry(0.04, armY - F.seat_m, 0.04), iron,
                     'frame', x, (armY + F.seat_m) / 2, legZ);
      _furniturePart(g, new THREE.BoxGeometry(0.06, 0.03, front - seatBack + 0.02), iron,
                     'frame', x, armY, (front + seatBack) / 2);
    }
  });
  return g;
}

// The fire pit: a steel fire ring with a rolled lip, as a City park has, a bed
// of ash and three split logs in it, and a cooking grate on a post, swung half
// over the fire. The ring's width follows the footprint the map draws (half
// of it, so the rest is the clearance round a fire); its height does not.
// The grate's post is the tallest part, at height_m.
function furnitureFirePit(s) {
  const F = FURNITURE.fire_pit;
  const k = Math.max(0.5, (s.size_m || F.size_m) / F.size_m);
  const R = F.ring_m / 2 * k, H = F.wall_m, t = 0.015, lip = 0.05;
  const g = new THREE.Group();
  // Weathered steel, rust-brown. The viewer has no environment to reflect,
  // and at a metalness of 0.7 the ring was drawn near black.
  const steel = new THREE.MeshStandardMaterial({
    color: 0x5b4636, roughness: 0.6, metalness: 0.35, side: THREE.DoubleSide });
  // The ring and its lip, turned from one cross-section.
  const profile = [[R - t, 0], [R - t, H], [R + lip, H], [R + lip, H - 0.035],
                   [R, H - 0.035], [R, 0], [R - t, 0]]
    .map(([x, y]) => new THREE.Vector2(x, y));
  _furniturePart(g, new THREE.LatheGeometry(profile, 48), steel, 'steel', 0, 0, 0);
  _furniturePart(g, new THREE.CylinderGeometry(R - t, R - t, 0.08, 40),
                 new THREE.MeshStandardMaterial({ color: 0x6b6560, roughness: 1 }),
                 'ash', 0, 0.04, 0);
  const bark = new THREE.MeshStandardMaterial({ color: 0x4f3b2b, roughness: 0.95 });
  for (let i = 0; i < 3; i++) {
    const log = _furniturePart(g, new THREE.CylinderGeometry(0.05, 0.06, 1.15 * R, 7),
                               bark, 'logs', 0, 0.13 + 0.045 * i, 0);
    log.rotation.set(0.08 * (i - 1), i * Math.PI / 3 + 0.4, Math.PI / 2);
  }
  // The grate: its post just outside the ring, the grate over the near half.
  const postX = R + lip + 0.04;
  _furniturePart(g, new THREE.CylinderGeometry(0.022, 0.022, F.height_m, 10), steel,
                 'steel', postX, F.height_m / 2, 0);
  const gw = 0.6 * k, gd = 0.4 * k, gy = F.height_m - 0.04, gx = postX - 0.04 - gw / 2;
  for (const z of [-gd / 2, gd / 2]) {
    _furniturePart(g, new THREE.BoxGeometry(gw, 0.012, 0.012), steel, 'steel', gx, gy, z);
  }
  for (let i = 0; i <= 8; i++) {
    _furniturePart(g, new THREE.BoxGeometry(0.008, 0.008, gd), steel, 'steel',
                   gx - gw / 2 + i * gw / 8, gy, 0);
  }
  return g;
}

// A pergola as plain solids: four posts, a beam over each pair, and rafters.
function furniturePergola(s) {
  const F = FURNITURE.pergola, L = Math.max(1, s.size_m || F.size_m), W = Math.max(1, s.width_m || F.width_m), H = F.height_m, g = new THREE.Group();
  const wood = new THREE.MeshStandardMaterial({ color: 0x8f6a48, roughness: 0.85 });
  for (const x of [-L / 2 + 0.07, L / 2 - 0.07]) for (const z of [-W / 2 + 0.07, W / 2 - 0.07]) _furniturePart(g, new THREE.BoxGeometry(0.14, H - 0.2, 0.14), wood, 'frame', x, (H - 0.2) / 2, z);
  for (const z of [-W / 2 + 0.07, W / 2 - 0.07]) _furniturePart(g, new THREE.BoxGeometry(L + 0.6, 0.18, 0.2), wood, 'frame', 0, H - 0.24, z);
  for (let i = 0, n = Math.max(2, Math.round(L / 0.44)); i <= n; i++) _furniturePart(g, new THREE.BoxGeometry(0.038, 0.14, W + 0.8), wood, 'frame', -L / 2 + L * i / n, H - 0.07, 0);
  return g;
}

// A cabana as plain solids: a floor, three walls, two posts at its open front (+z) and a roof that falls to the back.
function furnitureCabana(s) {
  const F = FURNITURE.cabana, L = Math.max(1, s.size_m || F.size_m), W = Math.max(1, s.width_m || F.width_m), H = F.height_m, g = new THREE.Group();
  const wood = new THREE.MeshStandardMaterial({ color: 0x9a7350, roughness: 0.85 }), steel = new THREE.MeshStandardMaterial({ color: 0x555b5e, roughness: 0.5, metalness: 0.3 });
  _furniturePart(g, new THREE.BoxGeometry(L, 0.12, W), wood, 'seat', 0, 0.06, 0);
  _furniturePart(g, new THREE.BoxGeometry(L, 1.98, 0.04), wood, 'frame', 0, 1.11, -W / 2 + 0.02);
  for (const x of [-L / 2 + 0.02, L / 2 - 0.02]) _furniturePart(g, new THREE.BoxGeometry(0.04, 1.98, W), wood, 'frame', x, 1.11, 0);
  for (const x of [-L / 2 + 0.09, L / 2 - 0.09]) _furniturePart(g, new THREE.BoxGeometry(0.14, 2.3, 0.14), wood, 'frame', x, 1.27, W / 2 - 0.09);
  _furniturePart(g, new THREE.BoxGeometry(L - 0.1, 0.04, 0.46), wood, 'seat', 0, 0.55, -W / 2 + 0.4);
  const deep = W + 0.66, roof = _furniturePart(g, new THREE.BoxGeometry(L + 0.46, 0.1, deep), steel, 'roof', 0, H - 0.28, 0.09);
  roof.rotation.x = -Math.atan2(0.46, deep);
  return g;
}

// A bench is seventeen solids and the fire ring eighteen, and the graphics card
// was told of every one: the example park's twelve benches were a fifth of all
// it drew in a frame, and again for their shadows (V4.92, F400). So what is of
// one look is one mesh, wherever in the yard it stands. `made`: each one's own
// group, standing where it stands.
function furnitureJoined(group, made) {
  const by = new Map();
  for (const g of made) {
    g.updateMatrixWorld(true);
    g.traverse((o) => {
      if (!o.isMesh) return;
      const m = o.material, look = [o.name, m.color.getHex(), m.roughness, m.metalness, m.side].join('|');
      o.geometry.applyMatrix4(o.matrixWorld);
      if (!by.has(look)) by.set(look, []);
      by.get(look).push(o);
    });
  }
  for (const all of by.values()) {
    _furniturePart(group, all.length > 1 ? mergeGeometries(all.map((o) => o.geometry), false) : all[0].geometry, all[0].material, all[0].name, 0, 0, 0);
  }
}

// What buildStructures draws for `s` (a scene structure record), or null for
// an object that has a model or a box: turned to its bearing as
// glbStructure turns a model.
function furnitureFor(s) {
  const make = s && { bench: furnitureBench, fire_pit: furnitureFirePit, pergola: furniturePergola, cabana: furnitureCabana }[s.struct_id];
  if (!make) return null;
  const g = make(s);
  if (s.bearing_deg != null) g.rotation.y = (90 - s.bearing_deg) * Math.PI / 180;
  return g;
}

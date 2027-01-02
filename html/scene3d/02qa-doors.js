// html/scene3d/02qa-doors.js — a garage door, a front door and a porch (V5.36, F580).
//
// Part of the Prairie Crocus 3D viewer: a classic script sharing the global
// scope with its siblings (see any chunk's header). No ES import or export.
//
// Until V5.36 a house with its garage built on was one block as high as its ridge, with
// windows over where the cars go in, and no way in at all. src/scene_parts.py now says which
// part of it is how high, and src/house_doors.py where its doors are, by rule and never from
// a record (P9). What is drawn of that is here:
//
//   * a garage door of four sections, pressed into panels, with lights along the top;
//   * your own front door, the very one a placed door is drawn as (html/assets/things/door.glb),
//     so that there is one door in the viewer and not two;
//   * the steps up to it, as many as the ground asks for;
//   * a porch: a floor, posts, the beam they carry and a ceiling. One walks up onto it
//     (02y-shelter.js asks here), and no snow lies there.
//
// A neighbour's stays quiet and a house nobody is known to own plain (F331), in the one colour
// of its trim and the one of its glass: no more drawings than it had.
//
//   doorsPlain(h, look, terrain, b)      those of a quiet or a plain house, and Stylised's: into b.trims and b.panes
//   doorsDressed(h, group, { trim, below, wood, glass, stone })   your own: the tones and the lists of 02q-house.js
//   doorThings(group)                    your own front door's model, for 05-flowers.js to lay with the rest
//   doorwaysKept(sc)                     the ground before each, which people keep clear of snow
//   porchRooms, porchFloors, porchPosts, porchClear   what 02y-shelter.js asks of a porch
//
// `h` is a house of buildBuildings (02c-site.js). Heights are in metres, estimates all:
const DOORS = {
  sections: 4, cell: 0.62,        // of a garage door, and about how wide one of its panels is
  face: 0.034, casing: 0.11,      // how far its face stands off the wall's, and the board round it
  lip: 0.42, slab: 0.45,          // the concrete a garage's floor shows before its door, and the most under it
  rise: 0.2, tread: 0.3,          // the most a step goes up, and how deep it is
  landing: 0.9, side: 0.2,        // before a front door, and how far past it on each side
  post: 0.14, beam: 0.2,          // a porch's
  lamp: 0.3,                      // when the one behind a glass door is put on, as a window's (02q-house.js)
};

// The frame of a wall: x along it, to the right as one looks at it, y up from `foot`, z out.
function _drPut([x, y, nx, ny], foot) {
  const turn = Math.atan2(nx, -ny);
  return (g) => { g.rotateY(turn); g.translate(x, foot, -y); return g; };
}
// A place of it in the yard: `t` along, `out` from it.
function _drAt([x, y, nx, ny], t, out) { return [x - ny * t + nx * out, y + nx * t + ny * out]; }
function _drGround(at, half, out, terrain, of = Math.min) { return of(...[-half, 0, half].map((t) => groundHeightAt(..._drAt(at, t, out), terrain))); }

// Where a garage door stands and how high it is: on the highest of the ground before it, that none of it is buried where
// the ground runs across (its floor shows under the other end, `slab` at most), and under its wall's top.
function _drGarageFoot(d, terrain) { return Math.min(_drGround(d.at, d.w / 2, 0.1, terrain, Math.max), _drGround(d.at, d.w / 2, 0.1, terrain) + DOORS.slab); }
function _drGarage(d, h, terrain) {
  const foot = _drGarageFoot(d, terrain);
  return [foot, Math.max(1.6, Math.min(d.h, h.wallTop - foot - 0.14))];
}
// What one goes up by, from the ground to `top`, at a place on a wall or a porch's edge: [[from, to (m out), how high], …],
// the landing first where there is one. Nobody's step is more than `rise`.
function doorStairs(at, half, top, landing, terrain) {
  const { rise, tread } = DOORS;
  let n = 0, up = 0;
  for (; n < 9; n++) { up = top - _drGround(at, half, landing + n * tread + 0.08, terrain); if (up <= (n + 1) * rise + 0.02) break; }
  const out = landing ? [[0, landing, top]] : [], each = up / (n + 1);
  for (let k = 1; k <= n; k++) out.push([landing + (k - 1) * tread, landing + k * tread, top - k * each]);
  return out;
}
// The stairs of a house's front door, or null where there is a porch before it; and of a porch.
// (Nor where it opens on to a deck that stands at a height: 02ya-deck.js, V5.42.)
function _drFront(d, level, terrain) { return d.porch || d.deck ? null : doorStairs(d.at, d.w / 2 + DOORS.side, level + d.sill - 0.012, DOORS.landing, terrain); }
function _drPorch(bld, level, terrain) { return bld.step ? doorStairs(bld.step, 0.65, level + bld.floor, 0, terrain) : []; }

// ── in one colour ───────────────────────────────────────────────────────────

// What is seen of a board on a wall: its face, its two edges, its top and its foot.
function _drBoard(tris, x0, x1, y0, y1, z) {
  const p = [[x0, y0, 0], [x1, y0, 0], [x1, y1, 0], [x0, y1, 0], [x0, y0, z], [x1, y0, z], [x1, y1, z], [x0, y1, z]];
  for (const [a, b, c, d] of [[4, 5, 6, 7], [5, 1, 2, 6], [0, 4, 7, 3], [7, 6, 2, 3], [0, 1, 5, 4]]) tris.push([p[a], p[b], p[c]], [p[a], p[c], p[d]]);
}
function doorsPlain(h, look, terrain, b) {
  const bld = h.bld, blocks = (at, half, treads) => {
    for (const [z0, z1, top] of treads) {
      const ring = [[-half, z0], [half, z0], [half, z1], [-half, z1]].map(([t, z]) => _drAt(at, t, z)), foot = Math.min(...ring.map((p) => groundHeightAt(p[0], p[1], terrain))) - 0.05;
      b.trims.push(_extruded(ring, foot, top - foot));
    }
  };
  for (const d of bld.doors || []) {
    const trims = [], panes = [], w = d.w / 2;
    if (d.kind === 'garage') {
      const [foot, high] = _drGarage(d, h, terrain), c = DOORS.casing, n = Math.max(2, Math.round(d.w / 1.15)), each = (d.w - 0.3) / n;
      _drBoard(trims, -w, w, 0, high, 0.03);
      _drBoard(trims, -w - c, -w, 0, high, 0.07); _drBoard(trims, w, w + c, 0, high, 0.07); _drBoard(trims, -w - c, w + c, high, high + c, 0.07);
      // The joints of its sections, and its lights: all that says from the street what it is.
      for (let k = 1; k < DOORS.sections; k++) _drBoard(panes, -w, w, high * k / 4 - 0.009, high * k / 4 + 0.009, 0.034);
      for (let k = 0; k < n; k++) _drBoard(panes, -w + 0.15 + each * (k + 0.09), -w + 0.15 + each * (k + 0.91), high * 0.805, high * 0.935, 0.036);
      b.trims.push(_drPut(d.at, foot)(_faces(trims))); b.panes.push(_drPut(d.at, foot)(_faces(panes)));
      continue;
    }
    const at = d.deck ? deckDoor(d, h, terrain) : [d.sill, d.h]; if (!at) continue;
    if (d.kind === 'garden') { glassDoorPlain(d, h, at, b); continue; }
    const [sill, tall] = at, put = _drPut(d.at, h.hi + sill), stairs = _drFront(d, h.hi, terrain);
    // A storm door before it, glass in a frame: dark from top to foot it was a hole in the wall.
    _drBoard(panes, -w, w, 0, tall, 0.035); _drBoard(trims, -w, w, 0, 0.2, 0.045); _drBoard(trims, -w, w, tall * 0.42, tall * 0.42 + 0.1, 0.045);
    _drBoard(trims, -w - 0.1, -w + 0.06, 0, tall, 0.065); _drBoard(trims, w - 0.06, w + 0.1, 0, tall, 0.065); _drBoard(trims, -w - 0.1, w + 0.1, tall - 0.06, tall + 0.1, 0.07);
    b.trims.push(put(_faces(trims))); b.panes.push(put(_faces(panes)));
    if (stairs) blocks(d.at, w + DOORS.side, stairs);
  }
  if (!h.open) return;
  const top = h.hi + bld.floor, turn = _drTurn(h.ring);
  b.trims.push(_extruded(h.ring, h.lo - 0.05, top - h.lo + 0.05), _faces(_drCeiling(h)));
  if (bld.step) blocks(bld.step, 0.65, _drPorch(bld, h.hi, terrain));
  _drFrame(h, top, turn, (w, high, d, x, y, z, a) => { const g = new THREE.BoxGeometry(w, high, d); g.rotateY(a); g.translate(x, y + high / 2, -z); b.trims.push(g); });
}
// Which way a porch is turned: along its first wall.
function _drTurn(ring) { return Math.atan2(ring[1][1] - ring[0][1], ring[1][0] - ring[0][0]); }
// A porch's posts and what they carry, each handed to `box` (width, height, depth, x east, height of its foot, y north, turn).
function _drFrame(h, top, turn, box) {
  const { post, beam } = DOORS, under = h.wallTop - beam;
  for (const [x, y] of h.bld.posts || []) box(post, under - top, post, x, top, y, turn);
  for (const [ax, ay, bx, by] of h.bld.beams || []) box(Math.hypot(bx - ax, by - ay) + post, beam, post, (ax + bx) / 2, under, (ay + by) / 2, Math.atan2(by - ay, bx - ax));
}

// ── your own ────────────────────────────────────────────────────────────────

// Faces in the things' paint: four corners each, against the clock as they are seen, and how much of the sky each sees.
class _DrPaint {
  constructor() { this.pos = []; this.uv = []; this.col = []; }
  quad(a, b, c, d, tone, sees) {
    for (const p of [a, b, c, a, c, d]) { this.pos.push(...p); this.uv.push(p[0] + p[2], p[1]); this.col.push(...tone, sees); }
  }
  // A frame between two outlines of four corners, the outer one first.
  ring(o, i, tone, sees) { for (let k = 0; k < 4; k++) { const n = (k + 1) % 4; this.quad(o[k], o[n], i[n], i[k], tone, sees); } }
  geo() {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(this.uv, 2)); g.setAttribute('color', new THREE.Float32BufferAttribute(this.col, 4));
    g.computeVertexNormals();
    return g;
  }
}
const _drRect = (x0, x1, y0, y1, in_, z) => [[x0 + in_, y0 + in_, z], [x1 - in_, y0 + in_, z], [x1 - in_, y1 - in_, z], [x0 + in_, y1 - in_, z]];

// A garage door, `W` wide and `H` high, its middle at nought: four sections, each pressed into panels (a groove round a
// raised field), and the top one a row of lights.
function _drSections(W, H, put, tone, wood, glass) {
  const f = new _DrPaint(), z = DOORS.face, rows = DOORS.sections, cols = Math.max(3, Math.round(W / DOORS.cell)), a = W / cols, b = H / rows, dark = tone.map((v) => v * 0.3);
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
    const x0 = -W / 2 + c * a, y0 = r * b + 0.005, y1 = (r + 1) * b - 0.005, cell = _drRect(x0, x0 + a, y0, y1, 0, z), side = 0.045, lit = r === rows - 1, over = _drRect(x0, x0 + a, y0, y1, side + (lit ? 0.03 : 0), z);
    f.ring(cell, over, tone, 1);
    if (lit) {
      const inner = _drRect(x0, x0 + a, y0, y1, side + 0.036, z - 0.016), w = inner[1][0] - inner[0][0], h = inner[2][1] - inner[1][1];
      f.ring(over, inner, tone, 0.6);
      const g = _hsPane(w, h, (inner[0][1] + inner[2][1]) / 2, z - 0.014, 0.99); g.translate(x0 + a / 2, 0, 0); glass.push(put(g));
    } else {
      const low = _drRect(x0, x0 + a, y0, y1, side + 0.014, z - 0.012), field = _drRect(x0, x0 + a, y0, y1, side + 0.046, z + 0.001);
      f.ring(over, low, tone, 0.62); f.ring(low, field, tone, 0.86); f.quad(...field, tone, 1);
    }
  }
  // The dark between two sections, and the rubber along its foot.
  for (let r = 1; r < rows; r++) f.quad([-W / 2, r * b - 0.005, z - 0.01], [W / 2, r * b - 0.005, z - 0.01], [W / 2, r * b + 0.005, z - 0.01], [-W / 2, r * b + 0.005, z - 0.01], dark, 0.5);
  wood.push(put(f.geo()), put(_hsBox(W, 0.03, 0.05, 0, 0.012, 0.02, [0.02, 0.02, 0.021], 0.8)));
  wood.push(put(_hsBox(0.13, 0.022, 0.018, 0, b + 0.075, z + 0.012, [0.03, 0.03, 0.032], 1)));           // what it is lifted by
}

// A block of concrete as the foundation's mesh has its faces: `ring` in the yard, its top at `top`, its sides down to `foot`.
function _drBlock(ring, top, foot, high) {
  const f = new _HsFaces(), n = ring.length, V = ([x, y], z) => new THREE.Vector3(x, z, -y), X = new THREE.Vector3(1, 0, 0);
  const way = ring.reduce((s, p, i) => { const q = ring[(i + 1) % n]; return s + p[0] * q[1] - q[0] * p[1]; }, 0) > 0 ? ring : ring.slice().reverse();
  for (const t of THREE.ShapeUtils.triangulateShape(way.map((p) => new THREE.Vector2(p[0], p[1])), [])) {
    const p = t.map((i) => way[i]); if ((p[1][0] - p[0][0]) * (p[2][1] - p[0][1]) - (p[1][1] - p[0][1]) * (p[2][0] - p[0][0]) < 0) p.reverse();
    f.tri(p.map((q) => V(q, top)), _HS_UP, p, X, high);
  }
  way.forEach((p, i) => {
    const q = way[(i + 1) % n], l = Math.hypot(q[0] - p[0], q[1] - p[1]); if (l < 1e-6) return;
    const t = new THREE.Vector3((q[0] - p[0]) / l, 0, -(q[1] - p[1]) / l), m = new THREE.Vector3((q[1] - p[1]) / l, 0, (q[0] - p[0]) / l), at = [[0, 0], [l, 0], [l, top - foot], [0, top - foot]], v = [V(p, foot), V(q, foot), V(q, top), V(p, top)];
    f.tri([v[0], v[1], v[2]], m, [at[0], at[1], at[2]], t, high); f.tri([v[0], v[2], v[3]], m, [at[0], at[2], at[3]], t, high);
  });
  return f.geo();
}

function doorsDressed(h, group, { trim, below, wood, glass, stone }) {
  const bld = h.bld, terrain = lastTerrain, high = (p) => p.y - h.lo;
  const block = (at, x0, x1, z0, z1, top) => {
    const ring = [[x0, z0], [x1, z0], [x1, z1], [x0, z1]].map(([t, z]) => _drAt(at, t, z)), foot = Math.min(...ring.map((p) => groundHeightAt(p[0], p[1], terrain)));
    stone.push(_drBlock(ring, top, foot - 0.15, high));
  };
  const stairs = (at, half, treads) => treads.forEach(([z0, z1, top]) => block(at, -half, half, z0, z1, top));
  for (const d of bld.doors || []) {
    if (d.kind === 'garage') {
      const [foot, tall] = _drGarage(d, h, terrain), put = _drPut(d.at, foot), c = DOORS.casing, w = d.w / 2, cap = (wide, y, high_, out) => wood.push(put(_hsBox(wide, high_, out, 0, y, out / 2, trim, 1)));
      _drSections(d.w, tall, put, trim.map((v) => v * 0.97), wood, glass);
      for (const s of [-1, 1]) wood.push(put(_hsBox(c, tall + 0.01, 0.072, s * (w + c / 2), tall / 2, 0.036, trim, 1)));
      cap(d.w + 2 * c + 0.03, tall + c / 2 + 0.012, c + 0.02, 0.076); cap(d.w + 2 * c + 0.08, tall + c + 0.03, 0.02, 0.1);
      block(d.at, -w - c, w + c, 0, DOORS.lip, foot + 0.02);
      continue;
    }
    const at = d.deck ? deckDoor(d, h, terrain) : [d.sill, d.h]; if (!at) continue;
    if (d.kind === 'garden') { glassDoor(d, h, at, trim, wood, glass); _hsShines(group, [...d.at, d.w, at[0], at[0] + at[1]], h.hi, DOORS.lamp, 0.85); continue; }
    const treads = _drFront(d, h.hi, terrain); if (treads) stairs(d.at, d.w / 2 + DOORS.side, treads);
    (group.userData.doors = group.userData.doors || []).push([d.deck ? Object.assign({}, d, { h: at[1] }) : d, h.hi + at[0]]);
  }
  if (!h.open) return;
  const top = h.hi + bld.floor, turn = _drTurn(h.ring), { post } = DOORS;
  stone.push(_drBlock(h.ring, top, h.lo - 0.1, high));
  if (bld.step) stairs(bld.step, 0.65, _drPorch(bld, h.hi, terrain));
  const box = (w, tall, d, x, y, z, a) => {
    const g = _hsBox(w, tall, d, 0, 0, 0, trim, 1), c = g.attributes.color; for (let i = 12; i < 16; i++) c.setXYZW(i, ...below, 0.9);      // (its under side)
    g.rotateY(a); g.translate(x, y + tall / 2, -z); wood.push(g);
  };
  _drFrame(h, top, turn, box);
  for (const [x, y] of bld.posts || []) { box(post + 0.07, 0.15, post + 0.07, x, top, y, turn); box(post + 0.05, 0.05, post + 0.05, x, h.wallTop - DOORS.beam - 0.05, y, turn); }
  const f = new _DrPaint(); for (const [a, b, c] of _drCeiling(h)) f.quad(a, b, c, c, below, 0.8);
  wood.push(f.geo());
}
// A porch's ceiling, at its eaves: triangles that face down.
function _drCeiling(h) {
  const y = h.wallTop - 0.03, c = h.ring.map(([a, b]) => [a, y, -b]);
  return THREE.ShapeUtils.triangulateShape(h.ring.map((p) => new THREE.Vector2(p[0], p[1])), []).map(([i, j, k]) => {
    const e = (c[j][0] - c[i][0]) * (c[k][2] - c[i][2]) - (c[j][2] - c[i][2]) * (c[k][0] - c[i][0]);
    return e < 0 ? [c[k], c[j], c[i]] : [c[i], c[j], c[k]];
  });
}

// Your own front door as a placed one is drawn, but for its step: the rows thingsJoined lays (02m-things.js).
function doorThings(group) {
  const spec = THINGS.told && THINGS.told.things.door, parts = spec && THINGS.made.get('door'), out = [];
  for (const [d, sill] of (parts && group.userData.doors) || []) {
    const [x, y, nx, ny] = d.at, wide = spec.width_m, s = { struct_id: 'door', on_wall: true, x: x + nx * wide / 2, y: y + ny * wide / 2, facing_deg: Math.atan2(nx, ny) * 180 / Math.PI, size_m: d.w, width_m: wide };
    // It is made with its sill 0.18 up, where its step ends; and under a low porch it is a lower door.
    const made = 0.18, k = Math.min(1, d.h / 2.05), at = groundHeightAt(x, y, lastTerrain);
    for (const row of _tgOnWall(s, spec, doorFaces(parts.filter((p) => p.look !== 'concrete')))) {
      const up = new THREE.Matrix4().makeScale(1, k, 1).setPosition(0, sill - made * k - at * k, 0);
      out.push(Object.assign(row, { id: 'front door', at: up.multiply(row.at) }));      // (a placed one is 'door')
    }
  }
  return out;
}

// A door's model without its back, for one that is on a house: no one is in there but the view of a man who has the door
// behind him, and it hid him.
const _drFaces = new Map();
function doorOnHouse(s) { return ((lastSceneObj && lastSceneObj.buildings) || []).some((b) => b.kind !== 'canopy' && (b.ring || []).length > 2 && ringNearest(b.ring, s.x, s.y).d < (s.width_m || 1)); }
function doorFaces(parts) {
  return parts.map((p) => {
    if (p.group !== 'leaf' && p.group !== 'lock') return p;           // (its casing stays, as a window's does)
    if (!_drFaces.has(p)) {
      const at = (i) => p.pos.subarray(3 * i, 3 * i + 3), keep = [];
      for (let t = 0; t < p.idx.length; t += 3) {
        const [a, b, c] = [at(p.idx[t]), at(p.idx[t + 1]), at(p.idx[t + 2])], u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], v = [c[0] - a[0], c[1] - a[1], c[2] - a[2]];
        const n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
        if (n[2] > -0.7 * Math.hypot(...n)) keep.push(p.idx[t], p.idx[t + 1], p.idx[t + 2]);
      }
      _drFaces.set(p, Object.assign({}, p, { idx: new Uint32Array(keep) }));
    }
    return _drFaces.get(p);
  });
}

// ── who comes to them ───────────────────────────────────────────────────────

const _drMine = (sc) => ((sc && sc.buildings) || []).filter((b) => b.own !== false && b.kind !== 'canopy' && (b.ring || []).length > 2);
const porchesOf = (sc) => _drMine(sc).filter((b) => b.part === 'porch');
// Each building once, whatever it was cut into: its whole outline, as high as its highest part. An animal goes round it.
function wholeHouses(sc) {
  const out = new Map();
  for (const b of (sc && sc.buildings) || []) {
    const key = b.outline ? String(b.outline) : out.size, was = out.get(key);
    if (!was) out.set(key, { ring: b.outline || b.ring || [], height_m: b.height_m || 4, kind: b.kind }); else was.height_m = Math.max(was.height_m, b.height_m || 0);
  }
  return [...out.values()];
}
// The ground before your own doors, kept clear of snow: a ring for each.
function doorwaysKept(sc) {
  const out = [], add = (at, half, far) => out.push([[-half, -0.05], [half, -0.05], [half, far], [-half, far]].map(([t, z]) => _drAt(at, t, z))), terrain = (sc && sc.terrain) || null;
  for (const b of _drMine(sc)) {
    const level = (b.doors || b.step) && houseLevel(b, terrain);
    for (const d of b.doors || []) {
      const steps = d.kind === 'front' && _drFront(d, level, terrain);
      if (d.kind === 'garage') add(d.at, d.w / 2 + 0.3, 0.9); else if (steps) add(d.at, d.w / 2 + 0.4, steps[steps.length - 1][1] + 0.5);
    }
    if (b.step) { const steps = _drPorch(b, level, terrain); add(b.step, 0.8, (steps.length ? steps[steps.length - 1][1] : 0) + 0.6); }
  }
  return out.concat(deckKept(sc, _drMine(sc).flatMap((b) => (b.doors || []).filter((d) => d.deck && d.kind === 'front'))));
}
function porchRooms(sc) { return porchesOf(sc).map((b) => b.ring); }
// What one stands on: a porch's floor, the steps up to it or to a door, and the step a placed door has, as `SITE_RISES` has
// them (02d-kinds.js). How high each is is asked when somebody first stands there: the ground has been shaped by then.
const _DR_PLACED = { half: 0.61, deep: 0.9, high: 0.17, wide: 1.2 };      // m, as its model has it (html/assets/things/door.glb)
function porchFloors(sc) {
  const out = [], terrain = (sc && sc.terrain) || null, once = (f) => { let v = null; return () => (v === null ? (v = f()) : v); }, add = (ring, floor) => {
    const xs = ring.map((p) => p[0]), ys = ring.map((p) => p[1]);
    out.push({ ring, x0: Math.min(...xs), x1: Math.max(...xs), y0: Math.min(...ys), y1: Math.max(...ys), floor });
  };
  for (const b of _drMine(sc)) {
    const level = once(() => houseLevel(b, terrain)), stairs = (at, half, of) => {
      const treads = once(of), far = DOORS.landing + 9 * DOORS.tread;
      add([[-half, 0], [half, 0], [half, far], [-half, far]].map(([t, z]) => _drAt(at, t, z)), (x, y) => {
        const z = (x - at[0]) * at[2] + (y - at[1]) * at[3], on = treads().find((t) => z >= t[0] && z < t[1]);
        return on ? Math.max(0, on[2] - groundHeightAt(x, y, terrain)) : 0;
      });
    };
    if (b.part === 'porch') add(b.ring, (x, y) => level() + b.floor - groundHeightAt(x, y, terrain));
    if (b.step) stairs(b.step, 0.65, () => _drPorch(b, level(), terrain));
    for (const d of b.doors || []) {
      if (d.kind === 'front' && !d.porch && !d.deck) stairs(d.at, d.w / 2 + DOORS.side, () => _drFront(d, level(), terrain));
      if (d.kind !== 'garage') continue;
      const w = d.w / 2 + DOORS.casing, foot = once(() => _drGarageFoot(d, terrain)); add([[-w, 0], [w, 0], [w, DOORS.lip], [-w, DOORS.lip]].map(([t, z]) => _drAt(d.at, t, z)), (x, y) => Math.max(0, foot() + 0.02 - groundHeightAt(x, y, terrain)));
    }
  }
  for (const s of (sc && sc.structures) || []) if (s.struct_id === 'door' && s.facing_deg != null) {
    const f = s.facing_deg * Math.PI / 180, nx = Math.sin(f), ny = Math.cos(f), back = (s.width_m || 0.3) / 2, at = [s.x - nx * back, s.y - ny * back, nx, ny], half = _DR_PLACED.half * (Math.max(0.6, s.size_m || 0.9) + 0.3) / _DR_PLACED.wide;
    // (None where it is up on a deck: that is its step.)
    const foot = once(() => (deckFloorAt(at, terrain) === null ? groundHeightAt(at[0], at[1], terrain) : -99)); add([[-half, 0], [half, 0], [half, _DR_PLACED.deep], [-half, _DR_PLACED.deep]].map(([t, z]) => _drAt(at, t, z)), (x, y) => Math.max(0, foot() + _DR_PLACED.high - groundHeightAt(x, y, terrain)));
  }
  return out;
}
// In the walker's axes, x and z = -y: the posts he goes between. (The house's own walls are walls: buildWalkObstacles.)
function porchPosts(sc) { return porchesOf(sc).flatMap((b) => (b.posts || []).map(([x, y]) => ({ x, z: -y, r: DOORS.post * 0.7 }))); }
// shelterClear's answer for who is on a porch (02y-shelter.js): the view stays under its ceiling, until it is out past the
// eaves. A house's wall behind him is no more in the way than anywhere else: from inside there is none.
function porchClear(at, way, d) {
  if (!(way.y > 0)) return d;
  const x = at.x, y = -at.z, ux = way.x, uy = -way.z;
  for (const b of porchesOf(lastSceneObj)) {
    if (!_inRing(x, y, b.ring)) continue;
    const up = (houseLevel(b, lastTerrain) + b.height_m - ((b.roof || {}).rise_m || 0.2) - DOORS.beam - at.y) / way.y;
    let gone = Infinity, out = false;
    b.ring.forEach(([ax, ay], i) => {
      const [bx, by] = b.ring[(i + 1) % b.ring.length], ex = bx - ax, ey = by - ay, den = ux * ey - uy * ex; if (Math.abs(den) < 1e-9) return;
      const t = ((ax - x) * ey - (ay - y) * ex) / den, k = ((ax - x) * uy - (ay - y) * ux) / den; if (t <= 0 || k < 0 || k > 1 || t > gone) return;
      const px = x + ux * t, py = y + uy * t; gone = t;
      out = (b.beams || []).some(([p, q, r, s]) => { const l = (r - p) ** 2 + (s - q) ** 2 || 1, m = Math.max(0, Math.min(1, ((px - p) * (r - p) + (py - q) * (s - q)) / l)); return Math.hypot(px - p - m * (r - p), py - q - m * (s - q)) < 0.3; });
    });
    if (!out || up < gone + 0.5) d = Math.min(d, Math.max(0, up - 0.2));
  }
  return d;
}

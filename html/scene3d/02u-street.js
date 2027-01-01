// html/scene3d/02u-street.js — a street, as one piece of asphalt (V5.13, F476).
//
// Part of the Prairie Crocus 3D viewer: a classic script sharing the global
// scope with its siblings (see any chunk's header). No ES import or export.
//
// What a scan recorded of a street is a line, and how wide its kind of road is.
// Each stretch of each line was a rectangle with a gutter down both its sides, so
// a crescent was a fan of planks, a crossing had curbs across it, and grass stood
// all over it, since whoever asked what lies at a place was never told of it.
// src/scene_roads.py works out the one shape they are, and this lays it, each of
// these over the last, in one mesh:
//
//   asphalt    all of it, plain;
//   tracks     where the wheels run, with the tar at its joints;
//   kerbs      a gutter just inside every outline, and none across a road;
//
// and the sidewalk after it: the yard's own stretch, and how that goes on. Under the sidewalk, since V5.37, the
// strips a driveway goes on by to the road (src/scene_drives.py), and where a drive or a path of the yard ends
// against either, a hand's breadth of concrete in under it: it lies a little over the lawn and they do not, and
// from low down a line of grass showed between the two.
//
//   streetLies(sc)          [[kind, ring], …]: what of a scene's ground is asphalt and
//                           what is sidewalk, for whoever asks: grass, snow, fallen leaves
//   streetKerbs(sc)         the outlines of its asphalt, closed
//   streetLengths(line, …)  a line as wide as it is, in lengths
//   streetSteps(group, sc)  lays it all (02c-site.js)
//
// A street nobody recorded is one straight strip (`road`), and one that could not
// be worked out, or is from before V5.13, is its lines (`roads`): both as they were.

const STREET = {
  longest: 26, most: 12,        // of one length: metres, and stretches of its line
  lane: 5.2,                    // no wider, and one car goes there at a time: one pair of wheels (KERBED_M, src/scene_roads.py)
  gutter: 0.76, bank: 0.95,     // how far in from a kerb its own strip goes: the gutter and the grit along it; and what a plough leaves there
  // What `aRun`'s third number says besides half a road's width (02h-groundlook.js). Under 0 it is that too, without a gutter.
  kerb: 100,                    // metres along a kerb, this less how far in from it, this
  plain: 1000,                  // a place, and no marks
};

// ── what lies where ─────────────────────────────────────────────────────────

const _STREET_LIES = new WeakMap();                         // by the scene's own street, which nobody changes
function streetLies(sc) {
  const s = sc && sc.street; if (!s) return [];
  if (!_STREET_LIES.has(s)) {
    const roads = s.asphalt || (s.roads || []).flatMap((r) => _ribbonRings(r.points || [], r.width_m || 8)).concat([s.road]);
    const walks = (s.walks || []).flatMap((w) => streetLengths(w.points, w.width_m / 2, w.width_m / 2).map((l) => l.ring));
    _STREET_LIES.set(s, roads.map((r) => ['road', r]).concat([s.sidewalk, ...walks, ...(s.crossings || []).map((c) => c.ring)].map((r) => ['sidewalk', r])).filter(([, r]) => r && r.length > 2));
  }
  return _STREET_LIES.get(s);
}
function streetKerbs(sc) {
  const s = (sc && sc.street) || {};
  return s.asphalt ? s.kerbs || [] : streetLies(sc).filter(([kind]) => kind === 'road').map(([, ring]) => ring);
}

// ── a line, laid ────────────────────────────────────────────────────────────

// A line `left` wide to its left and `right` to its right, in lengths: [{ring, line, from, long, ends}], what of the line
// each is, how far along it begins, and how its two ends slant: they meet on the line across each corner. `most`:
// stretches to a length; one that is laid is one stretch (cut across a bend, the marks on it would run straight over).
// A line that ends where it began is shut.
function streetLengths(points, left, right, most) {
  const pts = [], a0 = points[0], z = points[points.length - 1], shut = points.length > 3 && Math.hypot(a0[0] - z[0], a0[1] - z[1]) < 0.005;
  points.forEach((p, i) => {
    if (i) { const q = points[i - 1], n = Math.ceil(Math.hypot(p[0] - q[0], p[1] - q[1]) / STREET.longest); for (let k = 1; k < n; k++) pts.push([q[0] + (p[0] - q[0]) * k / n, q[1] + (p[1] - q[1]) * k / n]); }
    pts.push(p);
  });
  const n = pts.length - 1, ways = [], out = [];
  for (let i = 0; i < n; i++) { const dx = pts[i + 1][0] - pts[i][0], dy = pts[i + 1][1] - pts[i][1], l = Math.hypot(dx, dy) || 1e-6; ways.push([dx / l, dy / l, l]); }
  if (n < 1) return out;
  const across = pts.map((_, i) => {
    const a = ways[i ? i - 1 : shut ? n - 1 : 0], b = ways[i < n ? i : shut ? 0 : n - 1], l = Math.hypot(a[1] + b[1], a[0] + b[0]) || 1, nx = -(a[1] + b[1]) / l, ny = (a[0] + b[0]) / l;
    const k = Math.min(1.6, 1 / Math.max(0.3, ny * b[0] - nx * b[1]));
    return [nx * k, ny * k];
  });
  for (let i = 0, from = 0; i < n;) {
    const one = [], other = []; let j = i, run = 0;
    while (j < n && j - i < (most || STREET.most) && (j === i || run + ways[j][2] <= STREET.longest)) run += ways[j++][2];
    for (let k = i; k <= j; k++) { const [x, y] = pts[k], [ox, oy] = across[k]; one.push([x + ox * left, y + oy * left]); other.unshift([x - ox * right, y - oy * right]); }
    const slant = (k, [ux, uy]) => { const [x, y] = across[k]; return (x * ux + y * uy) / (y * ux - x * uy); };
    out.push({ ring: one.concat(other), line: pts.slice(i, j + 1), from, long: run, ends: [slant(i, ways[i]), slant(j, ways[j - 1])] });
    from += run; i = j;
  }
  return out;
}

// (x, y) -> how far along its line a stretch is there, and how far to the left of it (or, under 0, to the right). Its two
// ends slant, and it is as long at each side of a bend as in the middle: so the next begins with what this one stopped with.
function _streetAlong({ line: [[ax, ay], [bx, by]], from, long, ends: [k0, k1] }) {
  const ux = (bx - ax) / long, uy = (by - ay) / long;
  return (x, y) => {
    const dx = x - ax, dy = y - ay, off = ux * dy - uy * dx, t = (dx * ux + dy * uy - k0 * off) / Math.max(1e-3, long + (k1 - k0) * off);
    return [from + long * Math.min(1, Math.max(0, t)), off];
  };
}

// What a place of a driveway's strip has for its marks: slabs twice a sidewalk's in length, for a car's weight, and the
// same joint down both its sides. Under 0, half its width says that it is a drive's: no snow is left along its sides, for
// one of them is the middle of the drive (02h-groundlook.js).
function crossingRun({ at: [x0, y0, ux, uy], width_m: w }) {
  return (x, y) => [((x - x0) * ux + (y - y0) * uy) / 2, (y - y0) * ux - (x - x0) * uy, -w / 2];
}

// ── the street, laid ────────────────────────────────────────────────────────

// What of one kind is laid, in its order, as one geometry. `marked`: its material has marks of its own to be told where they go.
function* _streetLaid(street, kind, terrain, marked, winter) {
  const look = SURFACE_LOOK[kind], up = _SITE_LIFT_M * (look.rank + 1), parts = [];
  const lay = function* (ring, run) {                       // `run`: what aRun says at a place of it
    const geo = drapedShape(ring, terrain, up, look.tile);
    if (marked) {
      const pos = geo.attributes.position, at = new Float32Array(pos.count * 3);
      for (let i = 0; i < pos.count; i++) at.set(run(pos.getX(i), -pos.getZ(i)), i * 3);
      geo.setAttribute('aRun', new THREE.BufferAttribute(at, 3));
    }
    if (geo.attributes.position.count) parts.push(geo); else geo.dispose();
    if (parts.length % 24 === 0) yield;
  };
  const line = function* (points, left, right, run, from = 0) {
    let on = from;
    for (const l of streetLengths(points, left, right, 1)) { l.from += from; const at = _streetAlong(l); on = l.from + l.long; yield* lay(l.ring, (x, y) => run(...at(x, y))); }
    return on;
  };
  if (kind === 'sidewalk') {
    for (const c of street.crossings || []) yield* lay(c.ring, crossingRun(c));
    if (street.sidewalk && street.sidewalk.length > 2) {
      const geo = drapedShape(street.sidewalk, terrain, up, look.tile);
      if (marked) groundRun(geo, street.sidewalk, 0);
      parts.push(geo);
    }
    for (const { points, width_m: w } of street.walks || []) yield* line(points, w / 2, w / 2, (s, d) => [s, d, w / 2]);
  } else {
    for (const ring of street.asphalt) yield* lay(ring, (x, y) => [x, y, STREET.plain]);
    if (marked) {
      let from = 0;                                         // (or every one of them would have its tar in the same places)
      for (const { points, width_m: w } of street.tracks || []) from = yield* line(points, w / 2 - 0.3, w / 2 - 0.3, (s, d) => [s, d, w > STREET.lane ? -w / 2 : -0.01], from);
      for (const ring of street.kerbs || []) yield* line(ring.concat([ring[0]]), winter ? STREET.bank : STREET.gutter, 0, (s, d) => [s, STREET.kerb - Math.abs(d), STREET.kerb]);
    }
  }
  const geo = parts.length > 1 ? mergeGeometries(parts, false) : parts[0] || null;
  if (parts.length > 1) for (const p of parts) p.dispose();
  return geo;
}

function* streetSteps(group, sc) {
  const street = sc.street, t = sc.terrain || null, m = sc.month;
  if (!street) return;
  _streetRun = 0;
  // It runs far past the stage: it fades into the haze with the ground (V3.99, F313, 02-plants.js), or it stood out of
  // it as a hard strip. Its looks are only the street's, so they are patched.
  const mats = ['road', 'sidewalk'].map((kind) => [kind, stageGround(siteMat(kind, m), sc.bounds)]), stone = mats[1][1];
  const saying = (mesh, run) => {                           // its slabs lie as `run` says
    const pos = mesh.geometry.attributes.position, at = new Float32Array(pos.count * 3);
    for (let i = 0; i < pos.count; i++) at.set(run(pos.getX(i), -pos.getZ(i)), i * 3);
    if (mesh.material.defines && mesh.material.defines.GD_RUN) mesh.geometry.setAttribute('aRun', new THREE.BufferAttribute(at, 3));
    return mesh;
  };
  for (const { kind, ring } of street.lips || []) {         // over the lawn, and under all that is drawn
    const road = kind === 'road', lip = _surfaceMesh(group, ring, kind, mats[road ? 0 : 1][1], t, 'street:lip');
    if (lip) saying(lip, road ? (x, y) => [x, y, STREET.plain] : () => [0.75, 0, 50]).renderOrder = SITE_ORDER + SURFACE_LOOK.lawn.rank + 0.45;
  }
  _streetRun = 0;
  if (!street.asphalt) {
    const drives = street.crossings || [], lies = streetLies(sc).filter(([, ring]) => !drives.some((c) => c.ring === ring));
    const laid = (kind, mat) => { for (const [k, ring] of lies) if (k === kind) _surfaceMesh(group, ring, kind, mat, t, 'street:' + kind); };
    laid(...mats[0]);
    const on = _streetRun;
    for (const c of drives) saying(_surfaceMesh(group, c.ring, 'sidewalk', stone, t, 'street:crossing'), crossingRun(c));
    _streetRun = on;
    laid(...mats[1]);
    return;
  }
  const made = SITE_SHAPES.made, winter = _winter(m);
  for (const [kind, mat] of mats) {
    // Where it lies is the yard's and not the month's (lieKept, 02n-lie.js), but for how far a plough's bank comes in.
    const marked = !!(mat.defines && mat.defines.GD_RUN < 3), key = ['street', kind, marked, winter].join('|');
    let geo = made && made.get(key);
    if (!geo) { geo = yield* _streetLaid(street, kind, t, marked, winter); if (made && geo) made.set(key, geo); }
    if (!geo) continue;
    const mesh = new THREE.Mesh(made ? geo.clone() : geo, mat);
    mesh.name = 'street:' + kind; mesh.receiveShadow = true;
    mesh.renderOrder = SITE_ORDER + SURFACE_LOOK[kind].rank + Math.min(0.4, group.children.length * 1e-3);
    group.add(mesh);
  }
}
